"""
config.py — Centralised settings loaded from .env

All service modules import from here instead of calling os.getenv directly.
This makes it trivial to see and change every tunable in one place.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    val = os.getenv(key, "").strip()
    if not val:
        raise EnvironmentError(
            f"Missing required environment variable: {key}\n"
            f"Copy .env.example to .env and set {key}."
        )
    return val


# ── OpenRouter ─────────────────────────────────────────────────────────────────
OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL: str = "https://openrouter.ai/api/v1/chat/completions"
MODEL_NAME: str = os.getenv("MODEL_NAME", "google/gemma-4-26b-a4b-it:free")

# ── LLM behaviour ─────────────────────────────────────────────────────────────
TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.1"))
TIMEOUT: int = int(os.getenv("TIMEOUT", "90"))
MAX_RETRIES: int = 2

# ── PDF extraction ─────────────────────────────────────────────────────────────
MAX_WORDS: int = int(os.getenv("MAX_WORDS", "800"))
OCR_DPI: int = 150
MIN_CHARS: int = 30

# ── Windows-specific paths (edit if needed) ────────────────────────────────────
TESSERACT_CMD: str = os.getenv(
    "TESSERACT_CMD", r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
POPPLER_PATH: str = os.getenv(
    "POPPLER_PATH", r"C:\poppler-25.12.0\Library\bin"
)
