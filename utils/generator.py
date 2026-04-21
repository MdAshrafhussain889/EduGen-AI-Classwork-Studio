"""
utils/generator.py — Bridge between Streamlit frontend and backend services.

Handles:
- PDF / image / plain-text input
- Calls existing backend services directly (no HTTP)
- Returns structured result dict
- Automatic retry with backoff on 429 rate-limit errors
"""

import io
import logging
import os
import sys
import time
from pathlib import Path

# ── Make backend importable from any working directory ────────────────────────
_BACKEND = str(Path(__file__).resolve().parents[1] / "backend")
if _BACKEND not in sys.path:
    sys.path.insert(0, _BACKEND)

from app.services.pdf_service import process_pdf
from app.services.llm_service import call_llm
from app.services.prompt_service import build_type_specific_prompt

logger = logging.getLogger(__name__)

# Question types the backend supports
ALL_TYPES = ["mcq", "fill_blank", "true_false", "short_answer", "long_answer"]

# Map display names to internal keys
TYPE_MAP = {
    "MCQ": "mcq",
    "Short Answer": "short_answer",
    "Fill in the Blanks": "fill_blank",
    "True / False": "true_false",
    "Long Answer": "long_answer",
    "Mixed (All Types)": "mixed",
}

DIFFICULTY_MAP = {
    "Easy": "easy",
    "Medium": "medium",
    "Hard": "hard",
}


def extract_text_from_upload(uploaded_file) -> str:
    """
    Extract plain text from a Streamlit UploadedFile.
    Supports: PDF, TXT, plain text content.
    Images are not supported directly (require OCR setup).
    """
    name = uploaded_file.name.lower()
    raw_bytes = uploaded_file.read()

    if name.endswith(".pdf"):
        return process_pdf(io.BytesIO(raw_bytes))
    elif name.endswith(".txt"):
        return raw_bytes.decode("utf-8", errors="replace")
    else:
        # Try to decode as text regardless of extension
        try:
            return raw_bytes.decode("utf-8", errors="replace")
        except Exception:
            raise ValueError(f"Unsupported file type: {uploaded_file.name}")


def generate_questions(
    text: str,
    question_type_display: str,
    num_questions: int,
    difficulty_display: str,
) -> dict:
    """
    Generate questions from text.

    Args:
        text: Extracted chapter text
        question_type_display: Display name from TYPE_MAP keys
        num_questions: How many questions per type
        difficulty_display: Display name from DIFFICULTY_MAP keys

    Returns:
        Result dict with keys: chapter_summary, questions, counts, total_questions
        OR a dict with key 'error' on failure.
    """
    difficulty = DIFFICULTY_MAP.get(difficulty_display, "medium")
    q_type_key = TYPE_MAP.get(question_type_display, "mixed")

    if q_type_key == "mixed":
        return _generate_all_types(text, num_questions, difficulty)
    else:
        return _generate_single_type(text, q_type_key, num_questions, difficulty)


def _is_rate_limit_error(result: dict) -> bool:
    """Return True if the error dict signals a 429 / rate-limit response."""
    msg = result.get("error", "").lower()
    return "rate limit" in msg or "429" in msg or "rate-limited" in msg


def _call_with_retry(
    user_prompt: str,
    system_prompt: str,
    qtype: str,
    max_retries: int = 4,
    base_delay: float = 8.0,
) -> dict:
    """
    Call the LLM with exponential backoff on 429 rate-limit errors.

    Waits: 8s → 16s → 32s → 64s between retries.
    Any other error is returned immediately without retrying.
    """
    for attempt in range(1, max_retries + 1):
        result = call_llm(user_prompt, system_prompt)

        if "error" not in result:
            return result  # success

        if _is_rate_limit_error(result):
            if attempt < max_retries:
                wait = base_delay * (2 ** (attempt - 1))   # 8, 16, 32, 64 s
                logger.warning(
                    f"Rate-limited on '{qtype}' attempt {attempt}/{max_retries}. "
                    f"Retrying in {wait:.0f}s…"
                )
                time.sleep(wait)
            else:
                logger.error(f"Rate limit persists for '{qtype}' after {max_retries} attempts.")
                return result  # give up, return the error
        else:
            # Non-rate-limit error — no point retrying
            return result

    return result  # unreachable, but satisfies type checker


def _generate_single_type(
    text: str, q_type: str, num_questions: int, difficulty: str
) -> dict:
    """Generate questions for a single type, with rate-limit retry."""
    system_prompt, user_prompt = build_type_specific_prompt(
        q_type, num_questions, text, difficulty
    )
    result = _call_with_retry(user_prompt, system_prompt, q_type)
    if "error" in result:
        return result
    return _normalise(result)


def _generate_all_types(
    text: str, num_questions: int, difficulty: str
) -> dict:
    """
    Generate questions for all 5 types sequentially.

    Each type gets up to 4 attempts with exponential backoff on 429s.
    If ALL types fail, returns an error dict.
    If SOME succeed, returns partial results so the user gets something useful.
    """
    all_questions = []
    chapter_summary = ""
    failed_types = []

    for qtype in ALL_TYPES:
        logger.info(f"Generating {qtype}…")
        system_prompt, user_prompt = build_type_specific_prompt(
            qtype, num_questions, text, difficulty
        )
        result = _call_with_retry(user_prompt, system_prompt, qtype)

        if "error" in result:
            logger.warning(f"Failed '{qtype}': {result['error']}")
            failed_types.append(qtype)
            continue

        batch = _normalise(result)
        if not chapter_summary:
            chapter_summary = batch.get("chapter_summary", "")
        all_questions.extend(batch.get("questions", []))

    if not all_questions:
        return {
            "error": (
                "No questions could be generated. "
                "The model may still be rate-limited — please wait 30–60 seconds and try again. "
                "You can also switch MODEL_NAME to 'openrouter/auto' in your .env file."
            )
        }

    # Re-number IDs sequentially
    for idx, q in enumerate(all_questions, 1):
        q["id"] = idx

    counts = {t: 0 for t in ALL_TYPES}
    for q in all_questions:
        if q["type"] in counts:
            counts[q["type"]] += 1

    result_dict = {
        "chapter_summary": chapter_summary,
        "questions": all_questions,
        "counts": counts,
        "total_questions": len(all_questions),
    }

    # Surface a warning if some types were skipped (partial success)
    if failed_types:
        result_dict["warning"] = (
            f"Rate limit hit — the following types were skipped and not generated: "
            f"{', '.join(failed_types)}. Try again in a moment for a complete set."
        )

    return result_dict


def _normalise(data: dict) -> dict:
    """Ensure consistent question structure."""
    questions = data.get("questions", [])
    normalised = []

    for idx, q in enumerate(questions, 1):
        q_type = q.get("type", q.get("question_type", "short_answer")).lower()
        options = q.get("options", [])

        if q_type == "true_false" and not options:
            options = ["True", "False"]
        elif q_type not in ("mcq", "true_false"):
            options = []

        normalised.append({
            "id": idx,
            "type": q_type,
            "question": q.get("question", "").strip(),
            "options": options,
            "answer": q.get("answer", q.get("correct_answer", "")).strip(),
            "explanation": q.get("explanation", "").strip(),
        })

    data["questions"] = normalised
    data.setdefault("chapter_summary", "")
    data["total_questions"] = len(normalised)
    return data
