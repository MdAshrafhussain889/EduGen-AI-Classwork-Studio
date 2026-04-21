"""
database/db.py — SQLite Database Manager for Classwork Generator

Handles all database operations:
- Initialise schema on first run
- Save generated results
- Query history
- Delete records
"""

import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# ── Database location ──────────────────────────────────────────────────────────
DB_DIR = Path(__file__).parent
DB_PATH = DB_DIR / "classwork.db"


def get_connection() -> sqlite3.Connection:
    """Return a DB connection with row_factory so rows behave like dicts."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables if they don't exist. Safe to call on every startup."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS generations (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                filename      TEXT    NOT NULL DEFAULT 'manual_input',
                subject       TEXT    NOT NULL DEFAULT 'General',
                class_level   TEXT    NOT NULL DEFAULT 'Unknown',
                difficulty    TEXT    NOT NULL,
                question_type TEXT    NOT NULL DEFAULT 'mixed',
                num_questions INTEGER NOT NULL,
                output_text   TEXT,
                output_json   TEXT,
                created_at    TEXT    NOT NULL
            )
        """)
        conn.commit()
    logger.info(f"Database initialised at {DB_PATH}")


def save_generation(
    filename: str,
    subject: str,
    class_level: str,
    difficulty: str,
    question_type: str,
    num_questions: int,
    output_json: dict,
) -> int:
    """
    Persist a generation result.

    Returns the new row ID.
    """
    output_text = _json_to_plain_text(output_json)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO generations
                (filename, subject, class_level, difficulty, question_type,
                 num_questions, output_text, output_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                filename,
                subject,
                class_level,
                difficulty,
                question_type,
                num_questions,
                output_text,
                json.dumps(output_json, ensure_ascii=False),
                created_at,
            ),
        )
        conn.commit()
        row_id = cursor.lastrowid
    logger.info(f"Saved generation id={row_id}")
    return row_id


def get_all_generations() -> list[dict]:
    """Return all rows, newest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM generations ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def get_generation_by_id(record_id: int) -> Optional[dict]:
    """Return a single row or None."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM generations WHERE id = ?", (record_id,)
        ).fetchone()
    return dict(row) if row else None


def delete_generation(record_id: int) -> bool:
    """Delete a record. Returns True if a row was actually deleted."""
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM generations WHERE id = ?", (record_id,)
        )
        conn.commit()
    deleted = cursor.rowcount > 0
    if deleted:
        logger.info(f"Deleted generation id={record_id}")
    return deleted


def get_stats() -> dict:
    """Return dashboard analytics."""
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM generations").fetchone()[0]

        subject_row = conn.execute(
            """
            SELECT subject, COUNT(*) AS cnt
            FROM generations
            GROUP BY subject
            ORDER BY cnt DESC
            LIMIT 1
            """
        ).fetchone()

        recent = conn.execute(
            """
            SELECT id, filename, subject, difficulty, question_type, created_at
            FROM generations
            ORDER BY created_at DESC
            LIMIT 5
            """
        ).fetchall()

        by_subject = conn.execute(
            """
            SELECT subject, COUNT(*) AS cnt
            FROM generations
            GROUP BY subject
            ORDER BY cnt DESC
            """
        ).fetchall()

        by_difficulty = conn.execute(
            """
            SELECT difficulty, COUNT(*) AS cnt
            FROM generations
            GROUP BY difficulty
            """
        ).fetchall()

    return {
        "total": total,
        "most_used_subject": subject_row["subject"] if subject_row else "—",
        "recent": [dict(r) for r in recent],
        "by_subject": {r["subject"]: r["cnt"] for r in by_subject},
        "by_difficulty": {r["difficulty"]: r["cnt"] for r in by_difficulty},
    }


# ── Internal helpers ───────────────────────────────────────────────────────────

def _json_to_plain_text(data: dict) -> str:
    """Convert a generation result dict to a plain-text representation."""
    lines = []
    summary = data.get("chapter_summary", "")
    if summary:
        lines += ["CHAPTER SUMMARY", "=" * 40, summary, ""]

    for q in data.get("questions", []):
        lines.append(f"Q{q['id']}. [{q['type'].upper()}] {q['question']}")
        for opt in q.get("options", []):
            lines.append(f"   {opt}")
        lines.append(f"Answer: {q['answer']}")
        if q.get("explanation"):
            lines.append(f"Explanation: {q['explanation']}")
        lines.append("")

    return "\n".join(lines)
