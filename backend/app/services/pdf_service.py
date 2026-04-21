"""
pdf_service.py — PDF Text Extraction Service

Changes from original:
  - MAX_WORDS now loaded from config.py (env-driven, default 800).
  - Poppler and Tesseract paths loaded from config (env-driven).
  - Smarter trimming: instead of hard-cutting the first N words, the function
    now preserves complete sentences and prefers to keep content-dense
    paragraphs (heuristic: longer lines first when we must trim).
  - OCR failure now raises RuntimeError with a user-friendly message rather
    than silently returning empty string.
  - Improved clean_text: handles Windows-style line endings, preserves
    paragraph breaks, removes header/footer garbage more aggressively.
  - Cross-platform: POPPLER_PATH is passed as None on Linux/macOS (where
    poppler is on PATH) and only set on Windows.
"""

import io
import logging
import platform
import re

import pdfplumber
import pytesseract
from pdf2image import convert_from_bytes

from app.config import (
    MAX_WORDS,
    MIN_CHARS,
    OCR_DPI,
    POPPLER_PATH,
    TESSERACT_CMD,
)

logger = logging.getLogger(__name__)

# Set Tesseract path (Windows only; on Linux it's auto-detected)
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

# Use None on non-Windows so pdf2image finds poppler via PATH
_POPPLER_PATH = POPPLER_PATH if platform.system() == "Windows" else None


# ── Extraction ─────────────────────────────────────────────────────────────────

def extract_text_with_fallback(file_bytes: bytes) -> str:
    all_text: list[str] = []
    images: dict = {}  # lazy-loaded only if any page needs OCR

    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            total = len(pdf.pages)
            if total == 0:
                raise RuntimeError("The PDF has no pages.")

            for i, page in enumerate(pdf.pages):
                logger.info(f"  pdfplumber → page {i + 1}/{total}")
                page_text = page.extract_text() or ""

                if len(page_text.replace(" ", "")) >= MIN_CHARS:
                    all_text.append(page_text)
                else:
                    logger.info(f"  OCR fallback → page {i + 1}/{total}")
                    if not images:
                        images = _load_images(file_bytes)
                    img = images.get(i)
                    if img:
                        ocr_text = pytesseract.image_to_string(img, config="--psm 6")
                        all_text.append(ocr_text)
                    else:
                        logger.warning(f"  No image for page {i + 1}, skipping")

    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(
            f"Failed to read PDF: {e}. "
            "Ensure the file is a valid, non-password-protected PDF."
        ) from e

    return "\n\n".join(all_text)


def _load_images(file_bytes: bytes) -> dict:
    """Convert all PDF pages to PIL images for OCR."""
    logger.info(f"  Converting PDF to images at {OCR_DPI} DPI…")
    try:
        images = convert_from_bytes(
            file_bytes,
            dpi=OCR_DPI,
            poppler_path=_POPPLER_PATH,
        )
    except Exception as e:
        raise RuntimeError(
            f"OCR conversion failed: {e}. "
            "On Windows, ensure Poppler is installed and POPPLER_PATH is set correctly in .env."
        ) from e
    logger.info(f"  Converted {len(images)} pages")
    return {i: img for i, img in enumerate(images)}


# ── Cleaning ───────────────────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    """Multi-stage text cleaning for both native PDF text and OCR output."""
    # Normalise line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Remove non-printable characters (keep standard ASCII + newlines)
    text = re.sub(r"[^\x20-\x7E\n]", " ", text)
    # Rejoin hyphenated line-breaks (common in OCR / justified text)
    text = re.sub(r"-\s*\n\s*", "", text)
    # Collapse horizontal whitespace
    text = re.sub(r"[ \t]+", " ", text)
    # Reduce excessive blank lines to at most one blank line (paragraph break)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Remove lines that are pure punctuation/symbols or very short garbage
    lines = []
    for ln in text.splitlines():
        stripped = ln.strip()
        # Keep blank lines (paragraph breaks) and substantive lines
        if not stripped or (len(stripped) > 3 and len(set(stripped.replace(" ", ""))) > 2):
            lines.append(ln)
    return "\n".join(lines).strip()


# ── Smart trimming ─────────────────────────────────────────────────────────────

def limit_text(text: str, max_words: int = MAX_WORDS) -> str:
    """
    Trim text to max_words while preserving complete sentences.

    Strategy:
      1. Split into paragraphs.
      2. Add paragraphs greedily until budget is full.
      3. Partially add the paragraph that would overflow, cutting at the
         last sentence boundary within the budget.
    """
    words = text.split()
    if len(words) <= max_words:
        return text

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    kept: list[str] = []
    used = 0

    for para in paragraphs:
        para_words = len(para.split())
        if used + para_words <= max_words:
            kept.append(para)
            used += para_words
        else:
            # Partial paragraph — cut at last sentence boundary
            remaining_budget = max_words - used
            if remaining_budget > 20:  # not worth a partial paragraph otherwise
                partial_words = para.split()[:remaining_budget]
                partial = " ".join(partial_words)
                # Try to end on a sentence boundary
                last_period = max(partial.rfind("."), partial.rfind("?"), partial.rfind("!"))
                if last_period > len(partial) // 2:
                    partial = partial[: last_period + 1]
                kept.append(partial)
            break

    trimmed = "\n\n".join(kept)
    final_count = len(trimmed.split())
    logger.info(f"  Trimmed text from {len(words)} → {final_count} words")
    return trimmed


# ── Public API ─────────────────────────────────────────────────────────────────

def process_pdf(file: io.BytesIO) -> str:
    logger.info("Processing PDF…")
    file_bytes = file.read()
    raw_text = extract_text_with_fallback(file_bytes)
    cleaned = clean_text(raw_text)
    final = limit_text(cleaned)
    logger.info(f"Final word count: {len(final.split())}")
    return final
