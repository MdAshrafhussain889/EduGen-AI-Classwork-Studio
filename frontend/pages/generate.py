"""
frontend/pages/generate.py
Page 1 — Generate Classwork.
"""

import os

import streamlit as st

from database.db import save_generation
from utils.generator import extract_text_from_upload, generate_questions, TYPE_MAP

from components.export_buttons import render_export_buttons
from components.question_renderer import render_questions_list
from components.ui_helpers import (
    page_hero,
    section_card_title,
    success_banner,
    file_loaded_badge,
    word_count_hint,
    diff_mode_badge,
    mixed_estimate_info,
    question_type_pills,
    summary_box,
)
from services.app_state import (
    MAX_FILE_MB,
    MAX_FILE_BYTES,
    SUBJECTS,
    CLASS_LEVELS,
    DIFF_BG,
    DIFF_TEXT,
    BADGE_MAP,
)


def render() -> None:
    """Render the full Generate page."""
    page_hero("AI-Powered Generation", "Generate Classwork")

    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    col_input, col_settings = st.columns([3, 2], gap="large")

    # ── Content Input ──────────────────────────────────────────────────────────
    with col_input:
        section_card_title("📄", "Content Input")

        input_method = st.radio(
            "Input method",
            ["Upload File (PDF / TXT)", "Paste Text"],
            horizontal=True,
            label_visibility="collapsed",
        )

        uploaded_file = None
        pasted_text   = ""

        if "Upload" in input_method:
            uploaded_file = st.file_uploader(
                "Upload",
                type=["pdf", "txt"],
                help=f"Max {MAX_FILE_MB} MB per file · PDF, TXT",
                label_visibility="collapsed",
            )
            if uploaded_file:
                if uploaded_file.size > MAX_FILE_BYTES:
                    st.error(
                        f"File exceeds the {MAX_FILE_MB} MB limit "
                        f"({round(uploaded_file.size / 1024 / 1024, 1)} MB). "
                        "Please upload a smaller file."
                    )
                    uploaded_file = None
                else:
                    file_loaded_badge(
                        uploaded_file.name,
                        round(uploaded_file.size / 1024, 1),
                    )
        else:
            pasted_text = st.text_area(
                "Text",
                height=220,
                placeholder="Paste your chapter content, lecture notes or any educational text here…",
                label_visibility="collapsed",
            )
            if pasted_text:
                word_count_hint(len(pasted_text.split()))

    # ── Question Settings ──────────────────────────────────────────────────────
    with col_settings:
        section_card_title("⚙️", "Question Settings")

        c1, c2 = st.columns(2)
        with c1:
            subject = st.selectbox("Subject", SUBJECTS)
        with c2:
            class_level = st.selectbox("Class / Grade", CLASS_LEVELS)

        difficulty = st.select_slider(
            "Difficulty Level",
            options=["Easy", "Medium", "Hard"],
            value="Medium",
        )
        diff_mode_badge(difficulty, DIFF_BG, DIFF_TEXT)

        question_type = st.selectbox("Question Type", list(TYPE_MAP.keys()))

        q_label = (
            "Questions per type"
            if question_type == "Mixed (All Types)"
            else "Number of Questions"
        )
        num_questions = st.slider(
            q_label,
            min_value=1,
            max_value=15,
            value=5,
            help="For Mixed type: count applies per question type",
        )

        if question_type == "Mixed (All Types)":
            mixed_estimate_info(num_questions)

    # ── Generate CTA ───────────────────────────────────────────────────────────
    st.markdown("<div style='margin:0.6rem 0;'>", unsafe_allow_html=True)
    g1, g2 = st.columns([1, 3])
    with g1:
        generate_btn = st.button(
            "Generate Questions", type="primary", use_container_width=True
        )
    with g2:
        if not api_key:
            st.markdown(
                '<div style="padding-top:6px;">'
                '<span class="warn-pill">Add OPENROUTER_API_KEY to .env first</span>'
                "</div>",
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Generation logic ───────────────────────────────────────────────────────
    if generate_btn:
        if "Upload" in input_method and uploaded_file is None:
            st.error("Please upload a PDF or TXT file first.")
            st.stop()
        if "Paste" in input_method and len(pasted_text.strip()) < 50:
            st.error("Please paste at least 50 characters of text.")
            st.stop()
        if not api_key:
            st.error("OPENROUTER_API_KEY is missing. Add it to `.env` and restart.")
            st.stop()

        with st.spinner(
            "Extracting text and generating questions… "
            "(rate limits may trigger automatic retries — please wait)"
        ):
            try:
                if "Upload" in input_method:
                    filename = uploaded_file.name
                    text     = extract_text_from_upload(uploaded_file)
                else:
                    filename = "manual_input.txt"
                    text     = pasted_text.strip()

                if len(text.split()) < 20:
                    st.error("Extracted text is too short. Provide richer content.")
                    st.stop()

                result = generate_questions(text, question_type, num_questions, difficulty)
            except Exception as exc:
                st.error(f"Error: {exc}")
                st.stop()

        if "error" in result:
            st.error(result["error"])
            st.stop()

        record_id = save_generation(
            filename=filename,
            subject=subject,
            class_level=class_level,
            difficulty=difficulty.lower(),
            question_type=question_type,
            num_questions=result.get("total_questions", num_questions),
            output_json=result,
        )

        st.session_state["last_result"] = result
        st.session_state["last_meta"] = {
            "filename":      filename,
            "subject":       subject,
            "class_level":   class_level,
            "difficulty":    difficulty,
            "question_type": question_type,
        }

        success_banner(result["total_questions"], record_id)
        if result.get("warning"):
            st.warning(result["warning"])

    # ── Results panel ──────────────────────────────────────────────────────────
    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        meta   = st.session_state["last_meta"]

        st.markdown("<div style='margin-top:1.8rem;'>", unsafe_allow_html=True)
        st.markdown(
            '<div style="display:flex;align-items:center;gap:10px;margin-bottom:1rem;">'
            '<div style="font-family:\'Playfair Display\',serif;font-size:1.3rem;'
            'font-weight:700;color:#0B1D3A;">Generated Questions</div></div>',
            unsafe_allow_html=True,
        )

        if result.get("chapter_summary"):
            summary_box(result["chapter_summary"])

        counts = result.get("counts", {})
        if counts:
            question_type_pills(counts, BADGE_MAP, result["total_questions"])

        render_questions_list(result.get("questions", []))

        st.markdown(
            '<div style="margin-top:1.8rem;margin-bottom:0.5rem;">'
            '<div style="font-family:\'Playfair Display\',serif;font-weight:700;'
            'font-size:1.1rem;color:#0B1D3A;">Export Worksheet</div>'
            '<div style="color:#64748B;font-size:0.8rem;margin-top:2px;">'
            "Download in your preferred format</div></div>",
            unsafe_allow_html=True,
        )
        render_export_buttons(result, meta, prefix="gen")

        st.markdown("<div style='margin-top:1.4rem;'>", unsafe_allow_html=True)
        if st.button("Start New Generation", key="new_gen"):
            for key in ("last_result", "last_meta"):
                st.session_state.pop(key, None)
            st.rerun()
        st.markdown("</div></div>", unsafe_allow_html=True)
