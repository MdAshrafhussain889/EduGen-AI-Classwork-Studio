"""
classwork.py — FastAPI Router

Changes from original:
  - Difficulty validation now returns a clear 400 with accepted values listed
  - Error messages reference OpenRouter context where relevant
  - All routes, HTTP verbs, and parameter names preserved exactly
"""

import io
import logging

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.services.classwork_service import generate_classwork
from app.services.pdf_service import process_pdf

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
VALID_DIFFICULTIES = {"easy", "medium", "hard"}


@router.post(
    "/classwork",
    summary="Generate classwork questions from a PDF chapter",
    response_description="JSON with chapter summary and generated questions",
)
async def generate_classwork_api(
    file: UploadFile = File(..., description="PDF file (max 10 MB)"),
    num_questions: int = Form(..., ge=1, le=15, description="Number of questions (1–15)"),
    difficulty: str = Form(..., description="easy | medium | hard"),
):
    # ── Validate difficulty early for a clear user error ──────────────────────
    if difficulty.lower() not in VALID_DIFFICULTIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid difficulty '{difficulty}'. Must be one of: easy, medium, hard.",
        )

    # ── File type check ───────────────────────────────────────────────────────
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    contents = await file.read()

    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(contents) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="File too large. Maximum allowed size is 10 MB.",
        )

    logger.info(
        f"Request — file: {file.filename}, size: {len(contents) // 1024} KB, "
        f"questions: {num_questions}, difficulty: {difficulty}"
    )

    # ── PDF processing ─────────────────────────────────────────────────────────
    try:
        pdf_file = io.BytesIO(contents)
        text = process_pdf(pdf_file)
    except RuntimeError as e:
        # Raised by pdf_service for known OCR/poppler failures
        logger.error(f"PDF processing failed: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"PDF processing unexpected error: {e}")
        raise HTTPException(status_code=422, detail=f"PDF processing error: {str(e)}")

    if not text.strip():
        raise HTTPException(
            status_code=422,
            detail=(
                "Could not extract any text from the PDF. "
                "Ensure the file is not corrupted or password-protected."
            ),
        )

    # ── Question generation ───────────────────────────────────────────────────
    try:
        result = generate_classwork(text, num_questions, difficulty)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Generation error: {str(e)}")

    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    return result
