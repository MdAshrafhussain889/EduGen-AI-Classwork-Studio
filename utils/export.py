"""
utils/export.py — Export helpers for JSON, PDF and TXT

All functions return bytes so Streamlit can call st.download_button directly.
"""

import io
import json
import logging
import textwrap
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


# ── JSON export ────────────────────────────────────────────────────────────────

def export_json(
    result: dict,
    subject: str,
    class_level: str,
    difficulty: str,
    question_type: str,
    filename: str = "upload",
) -> bytes:
    """Return a UTF-8 encoded JSON export with metadata wrapper."""
    export = {
        "metadata": {
            "tool": "Classwork Generator",
            "version": "2.0.0",
            "generated_at": datetime.now().isoformat(),
            "source_file": filename,
        },
        "settings": {
            "subject": subject,
            "class_level": class_level,
            "difficulty": difficulty,
            "question_type": question_type,
            "num_questions": result.get("total_questions", 0),
        },
        "chapter_summary": result.get("chapter_summary", ""),
        "questions": result.get("questions", []),
        "counts": result.get("counts", {}),
    }
    return json.dumps(export, indent=2, ensure_ascii=False).encode("utf-8")


# ── TXT export ─────────────────────────────────────────────────────────────────

def export_txt(
    result: dict,
    subject: str,
    class_level: str,
    difficulty: str,
    question_type: str,
    filename: str = "upload",
) -> bytes:
    """Return a UTF-8 encoded plain-text worksheet."""
    lines = [
        "=" * 60,
        "  CLASSWORK WORKSHEET",
        "=" * 60,
        f"  Subject    : {subject}",
        f"  Class      : {class_level}",
        f"  Difficulty : {difficulty.capitalize()}",
        f"  Type       : {question_type.replace('_', ' ').title()}",
        f"  Source     : {filename}",
        f"  Generated  : {datetime.now().strftime('%d %b %Y, %H:%M')}",
        "=" * 60,
        "",
    ]

    summary = result.get("chapter_summary", "")
    if summary:
        lines += ["CHAPTER SUMMARY", "-" * 40, summary, ""]

    questions = result.get("questions", [])
    current_type = None

    for q in questions:
        qtype = q.get("type", "")
        if qtype != current_type:
            current_type = qtype
            lines += ["", f"── {qtype.replace('_', ' ').upper()} ──", ""]

        lines.append(f"Q{q['id']}. {q['question']}")
        for opt in q.get("options", []):
            lines.append(f"     {opt}")
        lines.append(f"     Answer: {q['answer']}")
        if q.get("explanation"):
            # Wrap long explanations
            wrapped = textwrap.fill(q["explanation"], width=70, initial_indent="     Note: ", subsequent_indent="           ")
            lines.append(wrapped)
        lines.append("")

    lines += [
        "=" * 60,
        f"  Total Questions: {len(questions)}",
        "=" * 60,
    ]

    return "\n".join(lines).encode("utf-8")


# ── PDF export ─────────────────────────────────────────────────────────────────

def export_pdf(
    result: dict,
    subject: str,
    class_level: str,
    difficulty: str,
    question_type: str,
    filename: str = "upload",
) -> bytes:
    """
    Return a PDF worksheet as bytes.

    Uses reportlab if available; falls back to a minimal PDF built manually
    so there is ZERO hard dependency on external packages beyond reportlab.
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import (
            HRFlowable,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )

        return _pdf_reportlab(
            result, subject, class_level, difficulty, question_type, filename
        )
    except ImportError:
        logger.warning("reportlab not installed — generating minimal PDF")
        return _pdf_minimal(
            result, subject, class_level, difficulty, question_type, filename
        )


def _pdf_reportlab(
    result: dict,
    subject: str,
    class_level: str,
    difficulty: str,
    question_type: str,
    filename: str,
) -> bytes:
    """Full-featured PDF using reportlab."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        HRFlowable,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    BLUE = colors.HexColor("#1a6faf")

    title_style = ParagraphStyle(
        "Title2",
        parent=styles["Title"],
        fontSize=18,
        textColor=BLUE,
        spaceAfter=6,
    )
    heading_style = ParagraphStyle(
        "SectionHead",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=BLUE,
        spaceBefore=10,
        spaceAfter=4,
    )
    normal = styles["Normal"]
    small = ParagraphStyle("Small", parent=normal, fontSize=8, textColor=colors.grey)

    story = []

    # ── Header ─────────────────────────────────────────────────────────────────
    story.append(Paragraph("📚 Classwork Worksheet", title_style))
    story.append(HRFlowable(width="100%", thickness=2, color=BLUE))
    story.append(Spacer(1, 0.3 * cm))

    # Meta table
    meta = [
        ["Subject:", subject, "Class:", class_level],
        ["Difficulty:", difficulty.capitalize(), "Type:", question_type.replace("_", " ").title()],
        ["Source:", filename, "Date:", datetime.now().strftime("%d %b %Y")],
    ]
    t = Table(meta, colWidths=[2.5 * cm, 6 * cm, 2.5 * cm, 6 * cm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 0), (0, -1), BLUE),
        ("TEXTCOLOR", (2, 0), (2, -1), BLUE),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.whitesmoke, colors.white]),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.lightgrey),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.5 * cm))

    # ── Summary ────────────────────────────────────────────────────────────────
    summary = result.get("chapter_summary", "")
    if summary:
        story.append(Paragraph("Chapter Summary", heading_style))
        story.append(Paragraph(summary, normal))
        story.append(Spacer(1, 0.4 * cm))

    # ── Questions ──────────────────────────────────────────────────────────────
    story.append(Paragraph("Questions", heading_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.lightgrey))
    story.append(Spacer(1, 0.3 * cm))

    questions = result.get("questions", [])
    current_type = None

    for q in questions:
        qtype = q.get("type", "")
        if qtype != current_type:
            current_type = qtype
            story.append(Spacer(1, 0.2 * cm))
            story.append(Paragraph(qtype.replace("_", " ").upper(), heading_style))

        # Question text
        q_text = f"<b>Q{q['id']}.</b> {q['question']}"
        story.append(Paragraph(q_text, normal))

        # Options (MCQ / T-F)
        for opt in q.get("options", []):
            story.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{opt}", normal))

        # Answer box
        ans_style = ParagraphStyle(
            "Ans", parent=normal, leftIndent=10,
            textColor=colors.HexColor("#166534"), fontSize=9
        )
        story.append(Paragraph(f"<b>Answer:</b> {q['answer']}", ans_style))

        # Explanation
        if q.get("explanation"):
            exp_style = ParagraphStyle(
                "Exp", parent=normal, leftIndent=10,
                textColor=colors.HexColor("#92400e"), fontSize=8,
                fontName="Helvetica-Oblique"
            )
            story.append(Paragraph(f"<i>Note: {q['explanation']}</i>", exp_style))

        story.append(Spacer(1, 0.2 * cm))

    # ── Footer ─────────────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=BLUE))
    story.append(
        Paragraph(
            f"Generated by Classwork Generator · {datetime.now().strftime('%d %b %Y, %H:%M')} · Total: {len(questions)} questions",
            small,
        )
    )

    doc.build(story)
    return buf.getvalue()


def _pdf_minimal(
    result: dict,
    subject: str,
    class_level: str,
    difficulty: str,
    question_type: str,
    filename: str,
) -> bytes:
    """
    Fallback: embed the TXT content as a single-stream PDF so the file is
    always downloadable even without reportlab.
    """
    txt = export_txt(result, subject, class_level, difficulty, question_type, filename).decode()
    # Escape special PDF chars
    safe = txt.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    lines = safe.split("\n")

    stream_lines = []
    y = 760
    stream_lines.append("BT")
    stream_lines.append("/F1 10 Tf")
    for line in lines:
        stream_lines.append(f"72 {y} Td")
        stream_lines.append(f"({line[:100]}) Tj")
        y -= 14
        if y < 40:
            y = 760
    stream_lines.append("ET")
    stream = "\n".join(stream_lines)
    stream_bytes = stream.encode("latin-1", errors="replace")

    pdf = (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n"
        + f"4 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode()
        + stream_bytes
        + b"\nendstream\nendobj\n"
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n"
        b"xref\ntrailer\n<< /Size 6 /Root 1 0 R >>\n%%EOF\n"
    )
    return pdf
