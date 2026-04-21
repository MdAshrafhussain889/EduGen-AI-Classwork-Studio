"""
llm_service.py — LLM Communication Service (OpenRouter)

Replaces the local Ollama streaming endpoint with the OpenRouter
/v1/chat/completions REST API.

Key design decisions:
  - Uses the chat-completions format (system + user messages) which gives
    gemma-4 far better instruction-following than a raw prompt string.
  - Single non-streaming POST — avoids SSE complexity and fits OpenRouter's
    free tier rate limits better.
  - Retry logic: up to MAX_RETRIES attempts on timeout / 5xx errors.
  - JSON parsing with bracket-repair fallback (same logic as original).

Public API (unchanged signatures):
  call_llm(prompt, system_prompt)  → dict
  call_llm_raw(prompt)             → str   (used by classwork_service)
"""

import json
import logging
import re
import time

import requests

from app.config import (
    MAX_RETRIES,
    MODEL_NAME,
    OPENROUTER_API_KEY,
    OPENROUTER_URL,
    TEMPERATURE,
    TIMEOUT,
)

logger = logging.getLogger(__name__)

_HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    # Optional but recommended by OpenRouter for free-tier routing
    "HTTP-Referer": "http://localhost:8000",
    "X-Title": "Classwork Generator API",
}


# ── Public: full pipeline ──────────────────────────────────────────────────────

def call_llm(user_prompt: str, system_prompt: str = "") -> dict:
    """POST to OpenRouter → parse JSON → return dict or error dict."""
    if not OPENROUTER_API_KEY:
        return {
            "error": (
                "OPENROUTER_API_KEY is not set. "
                "Add it to your .env file (see .env.example)."
            )
        }

    for attempt in range(1, MAX_RETRIES + 1):
        logger.info(f"OpenRouter call attempt {attempt}/{MAX_RETRIES} — {MODEL_NAME}")
        try:
            raw = _post(user_prompt, system_prompt)
            result = _parse_json(raw)
            if "error" not in result:
                return result
            # On parse error, retry once before giving up
            if attempt < MAX_RETRIES:
                logger.warning(f"JSON parse failed on attempt {attempt}, retrying…")
                time.sleep(1)
        except requests.exceptions.Timeout:
            logger.warning(f"Timeout on attempt {attempt} (>{TIMEOUT}s)")
            if attempt == MAX_RETRIES:
                return {
                    "error": (
                        f"OpenRouter request timed out after {TIMEOUT}s. "
                        "Try reducing MAX_WORDS in .env or retry later."
                    )
                }
            time.sleep(2)
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else "?"
            body = e.response.text[:300] if e.response is not None else ""
            logger.error(f"HTTP {status} from OpenRouter: {body}")
            if status == 401:
                return {"error": "Invalid OPENROUTER_API_KEY. Check your .env file."}
            if status == 429:
                return {"error": "OpenRouter rate limit reached. Wait a moment and retry."}
            if attempt == MAX_RETRIES:
                return {"error": f"OpenRouter HTTP {status}: {body}"}
            time.sleep(3)
        except Exception as e:
            logger.error(f"Unexpected LLM error: {e}")
            return {"error": str(e)}

    return {"error": "LLM call failed after all retries."}


def call_llm_raw(user_prompt: str, system_prompt: str = "") -> str:
    """Return raw text response. Used by classwork_service continuation pass."""
    if not OPENROUTER_API_KEY:
        logger.error("OPENROUTER_API_KEY not set")
        return ""
    try:
        return _post(user_prompt, system_prompt)
    except Exception as e:
        logger.error(f"LLM raw call error: {e}")
        return ""


# ── HTTP layer ─────────────────────────────────────────────────────────────────

def _post(user_prompt: str, system_prompt: str) -> str:
    """Single non-streaming POST to OpenRouter chat completions."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": TEMPERATURE,
        "max_tokens": 2048,
    }

    resp = requests.post(
        OPENROUTER_URL,
        headers=_HEADERS,
        json=payload,
        timeout=TIMEOUT,
    )
    resp.raise_for_status()

    data = resp.json()
    text = data["choices"][0]["message"]["content"]
    logger.info(f"Received {len(text)} chars from OpenRouter")
    return text


# ── JSON parsing ───────────────────────────────────────────────────────────────

def _parse_json(text: str) -> dict:
    """Extract, repair, and parse the first JSON object in LLM output."""
    # Remove markdown fences
    text = re.sub(r"```(?:json)?|```", "", text).strip()

    start = text.find("{")
    end = text.rfind("}") + 1

    if start == -1 or end == 0:
        return {"error": "No JSON object found in LLM response.", "raw_output": text[:500]}

    json_text = text[start:end]

    # Direct parse
    try:
        return json.loads(json_text)
    except json.JSONDecodeError as e:
        logger.warning(f"Initial JSON parse failed ({e}), attempting repair…")

    # Repair unclosed brackets (truncated responses)
    repaired = _repair_brackets(json_text)
    try:
        return json.loads(repaired)
    except json.JSONDecodeError as e:
        logger.error(f"JSON repair failed: {e}")
        return {
            "error": f"LLM returned invalid JSON after repair attempt: {e}",
            "raw_output": text[:1000],
        }


def _repair_brackets(text: str) -> str:
    """Close unclosed [ and { for truncated JSON."""
    text = text.rstrip().rstrip(",")
    open_sq = text.count("[") - text.count("]")
    open_cur = text.count("{") - text.count("}")
    text += "]" * max(open_sq, 0)
    text += "}" * max(open_cur, 0)
    return text
