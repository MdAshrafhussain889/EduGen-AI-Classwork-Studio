"""
frontend/services/app_state.py
Bootstrap: sys.path setup, .env loading, shared constants.
Import this FIRST in streamlit_app.py before any project imports.
"""

import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

# ── Project root (one level above frontend/) ──────────────────────────────────
ROOT = Path(__file__).resolve().parents[2]

# ── Extend sys.path so all backend packages are importable ────────────────────
for _p in [str(ROOT), str(ROOT / "backend"), str(ROOT / "utils"), str(ROOT / "database")]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

# ── Load environment variables from project-root .env ─────────────────────────
load_dotenv(ROOT / ".env")

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)

# ── Shared constants ──────────────────────────────────────────────────────────
MAX_FILE_MB: int = 10
MAX_FILE_BYTES: int = MAX_FILE_MB * 1024 * 1024

NAV_PAGES: list[str] = ["Generate", "History", "Dashboard", "Settings"]

SUBJECTS: list[str] = [
    "Science", "Mathematics", "History", "Geography", "English",
    "Biology", "Chemistry", "Physics", "Economics", "Computer Science", "Other",
]

CLASS_LEVELS: list[str] = [f"Grade {i}" for i in range(1, 13)] + ["Undergraduate", "Other"]

DIFF_OPTIONS: list[str] = ["Easy", "Medium", "Hard"]

DIFF_BG: dict[str, str]   = {"Easy": "#D1FAE5", "Medium": "#FEF3C7", "Hard": "#FEE2E2"}
DIFF_TEXT: dict[str, str]  = {"Easy": "#065F46", "Medium": "#92400E", "Hard": "#991B1B"}
DIFF_COLORS: dict[str, str] = {"easy": "#22C55E", "medium": "#F5A623", "hard": "#EF4444"}

BADGE_MAP: dict[str, str] = {
    "mcq":          "badge-mcq",
    "short_answer": "badge-short_answer",
    "fill_blank":   "badge-fill_blank",
    "true_false":   "badge-true_false",
    "long_answer":  "badge-long_answer",
}
