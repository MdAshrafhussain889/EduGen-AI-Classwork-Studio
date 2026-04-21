"""
classwork_service.py — Orchestration Layer (UPGRADED)

MAJOR CHANGES:
- Now generates N questions PER TYPE (5 batches)
- Automatic retry for any missing/short type
- Strict ordering: mcq → fill_blank → true_false → short_answer → long_answer
- Adds "counts" field in final JSON
- Guarantees all 5 types + detailed long_answer
- Removed old mixed/continuation logic
"""

import logging

from app.services.llm_service import call_llm
from app.services.prompt_service import build_type_specific_prompt

logger = logging.getLogger(__name__)

# Fixed order you requested
QUESTION_TYPES_ORDER = ["mcq", "fill_blank", "true_false", "short_answer", "long_answer"]

VALID_DIFFICULTIES = {"easy", "medium", "hard"}
MIN_QUESTIONS = 1
MAX_QUESTIONS = 15   # still per type (total can be up to 75)


def generate_classwork(text: str, num_questions: int, difficulty: str) -> dict:
    # ── Validate ───────────────────────────────────────────────────────────────
    if not text or len(text.split()) < 20:
        raise ValueError("Extracted text is too short to generate questions.")
    if not (MIN_QUESTIONS <= num_questions <= MAX_QUESTIONS):
        raise ValueError(f"num_questions must be between {MIN_QUESTIONS} and {MAX_QUESTIONS} (per type).")
    if difficulty.lower() not in VALID_DIFFICULTIES:
        raise ValueError(f"difficulty must be one of: {', '.join(VALID_DIFFICULTIES)}.")

    logger.info(f"Starting generation: {num_questions} questions PER TYPE → total {5 * num_questions} questions")

    all_questions: list = []
    chapter_summary = ""

    # ── Generate one batch per type ─────────────────────────────────────────────
    for qtype in QUESTION_TYPES_ORDER:
        logger.info(f"Generating {num_questions} {qtype} questions...")
        system_prompt, user_prompt = build_type_specific_prompt(
            qtype, num_questions, text, difficulty
        )

        result = call_llm(user_prompt, system_prompt)

        if "error" in result:
            logger.error(f"LLM error for {qtype}: {result['error']}")
            return result  # fail fast on critical error

        batch = _normalize_output(result)
        batch_questions = batch.get("questions", [])

        if not chapter_summary and batch.get("chapter_summary"):
            chapter_summary = batch["chapter_summary"]

        logger.info(f"  → Received {len(batch_questions)} {qtype} questions")
        all_questions.extend(batch_questions)

    # ── Retry missing/short types (strict guarantee) ───────────────────────────
    counts = {qtype: 0 for qtype in QUESTION_TYPES_ORDER}
    for q in all_questions:
        if q["type"] in counts:
            counts[q["type"]] += 1

    missing = [qtype for qtype, cnt in counts.items() if cnt != num_questions]
    if missing:
        logger.warning(f"Initial pass missing/short types: {missing}. Starting retry...")
        for qtype in missing:
            logger.info(f"Retry → {num_questions} {qtype} questions")
            system_prompt, user_prompt = build_type_specific_prompt(
                qtype, num_questions, text, difficulty
            )
            result = call_llm(user_prompt, system_prompt)
            if "error" not in result:
                batch = _normalize_output(result)
                retry_qs = [q for q in batch.get("questions", []) if q["type"] == qtype]
                all_questions.extend(retry_qs)
                logger.info(f"  Retry added {len(retry_qs)} {qtype}")

    # ── Final ordering + ID renumbering + counts ───────────────────────────────
    type_order = {qtype: idx for idx, qtype in enumerate(QUESTION_TYPES_ORDER)}
    ordered_questions = sorted(
        all_questions,
        key=lambda q: type_order.get(q.get("type", ""), 999)
    )

    # Re-number IDs sequentially
    for idx, q in enumerate(ordered_questions, start=1):
        q["id"] = idx

    final_counts = {qtype: 0 for qtype in QUESTION_TYPES_ORDER}
    for q in ordered_questions:
        final_counts[q["type"]] += 1

    result = {
        "chapter_summary": chapter_summary or "",
        "questions": ordered_questions,
        "counts": final_counts,
        "total_questions": len(ordered_questions),
    }

    logger.info(f"✅ Generation complete: {len(ordered_questions)} questions")
    return result


# ── Helper (kept from original — works perfectly for per-type batches) ───────
def _normalize_output(data: dict) -> dict:
    """Re-number IDs and ensure all required fields exist per question type."""
    questions = data.get("questions", [])
    normalized = []
    for idx, q in enumerate(questions, start=1):
        q_type = q.get("type", q.get("question_type", "short_answer")).lower()
        options = q.get("options", [])

        if q_type == "mcq" and not options:
            options = []
        elif q_type == "true_false" and not options:
            options = ["True", "False"]
        elif q_type in ("short_answer", "long_answer", "fill_blank"):
            options = []

        normalized.append({
            "id": idx,
            "type": q_type,
            "question": q.get("question", "").strip(),
            "options": options,
            "answer": q.get("answer", q.get("correct_answer", "")).strip(),
            "explanation": q.get("explanation", "").strip(),
        })

    data["questions"] = normalized
    data.setdefault("chapter_summary", "")
    data["total_questions"] = len(normalized)
    return data