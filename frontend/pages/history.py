"""
frontend/pages/history.py
Page 2 — Generation History.
"""

import json

import streamlit as st

from database.db import get_all_generations, get_generation_by_id, delete_generation
from utils.export import export_json, export_pdf

from components.export_buttons import render_export_buttons
from components.question_renderer import render_questions_list
from components.ui_helpers import page_hero, empty_state


def render() -> None:
    """Render the full History page."""
    page_hero(
        "Records",
        "Generation History",
        "Browse, view, re-download or delete your previous worksheets.",
    )

    records = get_all_generations()

    if not records:
        empty_state(
            "📭",
            "No generations yet",
            "Go to <strong>Generate</strong> to create your first worksheet!",
        )
        return

    # ── Filter bar ─────────────────────────────────────────────────────────────
    f1, f2, f3, f4, f5 = st.columns([2.5, 1.2, 1.2, 1.2, 0.9])

    with f1:
        search = st.text_input(
            "Search",
            placeholder="Filter by filename or subject…",
            label_visibility="collapsed",
        )
    with f2:
        diff_filter = st.selectbox(
            "Difficulty",
            ["All Difficulties", "easy", "medium", "hard"],
            label_visibility="collapsed",
        )
    with f3:
        all_subjects = sorted({r["subject"] for r in records})
        subject_filter = st.selectbox(
            "Subject",
            ["All Subjects"] + all_subjects,
            label_visibility="collapsed",
        )
    with f4:
        all_qtypes = sorted({r["question_type"] for r in records})
        qtype_filter = st.selectbox(
            "Type",
            ["All Types"] + all_qtypes,
            label_visibility="collapsed",
        )
    with f5:
        st.markdown("<div style='padding-top:2px;'>", unsafe_allow_html=True)
        if st.button("Refresh", use_container_width=True):
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Apply filters ──────────────────────────────────────────────────────────
    filtered = records
    if search:
        q_l      = search.lower()
        filtered = [r for r in filtered if q_l in r["filename"].lower() or q_l in r["subject"].lower()]
    if diff_filter != "All Difficulties":
        filtered = [r for r in filtered if r["difficulty"] == diff_filter]
    if subject_filter != "All Subjects":
        filtered = [r for r in filtered if r["subject"] == subject_filter]
    if qtype_filter != "All Types":
        filtered = [r for r in filtered if r["question_type"] == qtype_filter]

    st.markdown(
        f'<div style="color:#64748B;font-size:0.8rem;margin:0.4rem 0 0.9rem;">'
        f'Showing <strong>{len(filtered)}</strong> of {len(records)} records</div>',
        unsafe_allow_html=True,
    )

    # ── Detail view ────────────────────────────────────────────────────────────
    if "view_id" in st.session_state:
        rec = get_generation_by_id(st.session_state["view_id"])
        if rec:
            _render_detail(rec)
            st.stop()

    # ── List view ──────────────────────────────────────────────────────────────
    for rec in filtered:
        _render_list_row(rec)


# ── Private helpers ────────────────────────────────────────────────────────────

def _render_detail(rec: dict) -> None:
    """Render the full detail view for a single record."""
    result_json = json.loads(rec["output_json"])
    meta = {
        "filename":      rec["filename"],
        "subject":       rec["subject"],
        "class_level":   rec["class_level"],
        "difficulty":    rec["difficulty"].capitalize(),
        "question_type": rec["question_type"],
    }

    bc_col, _ = st.columns([1, 5])
    with bc_col:
        if st.button("Back", use_container_width=True):
            del st.session_state["view_id"]
            st.rerun()

    st.markdown(
        f"""
        <div class="section-card" style="margin-bottom:1rem;">
            <div style="font-family:'Playfair Display',serif;font-size:1.2rem;
                        font-weight:700;color:#0B1D3A;">📄 {rec['filename']}</div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;">
                <span class="badge badge-mcq">{rec['subject']}</span>
                <span class="badge badge-fill_blank">{rec['class_level']}</span>
                <span class="badge badge-true_false">{rec['difficulty'].capitalize()}</span>
                <span class="badge badge-short_answer">{rec['question_type']}</span>
                <span style="color:#64748B;font-size:0.77rem;align-self:center;
                             margin-left:auto;">{rec['created_at']}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if result_json.get("chapter_summary"):
        st.markdown(
            f'<div class="summary-box">📖 {result_json["chapter_summary"]}</div>',
            unsafe_allow_html=True,
        )

    render_questions_list(result_json.get("questions", []))

    st.markdown("<div style='margin-top:1rem;'>", unsafe_allow_html=True)
    render_export_buttons(result_json, meta, prefix=f"hist_{rec['id']}")
    st.markdown("</div>", unsafe_allow_html=True)


def _render_list_row(rec: dict) -> None:
    """Render a single history row with View / JSON / PDF / Delete actions."""
    rj = json.loads(rec["output_json"])
    meta_dl = {
        "filename":      rec["filename"],
        "subject":       rec["subject"],
        "class_level":   rec["class_level"],
        "difficulty":    rec["difficulty"].capitalize(),
        "question_type": rec["question_type"],
    }
    kw = {k: meta_dl[k] for k in ["subject", "class_level", "difficulty", "question_type"]}
    kw["filename"] = meta_dl["filename"]

    c_info, c_view, c_json, c_pdf, c_del = st.columns([4.5, 1, 1.1, 1.1, 0.8])

    with c_info:
        st.markdown(
            f"""
            <div class="history-row">
                <div class="history-fn">📄 {rec['filename'][:50]}</div>
                <div class="history-meta">
                    {rec['subject']} &nbsp;·&nbsp; {rec['class_level']} &nbsp;·&nbsp;
                    {rec['difficulty'].capitalize()} &nbsp;·&nbsp;
                    {rec['question_type']} &nbsp;·&nbsp; {rec['created_at']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c_view:
        if st.button("View", key=f"v_{rec['id']}", use_container_width=True):
            st.session_state["view_id"] = rec["id"]
            st.rerun()
    with c_json:
        st.download_button(
            "JSON",
            data=export_json(rj, **kw),
            file_name=f"record_{rec['id']}.json",
            mime="application/json",
            key=f"j_{rec['id']}",
            use_container_width=True,
        )
    with c_pdf:
        st.download_button(
            "PDF",
            data=export_pdf(rj, **kw),
            file_name=f"record_{rec['id']}.pdf",
            mime="application/pdf",
            key=f"p_{rec['id']}",
            use_container_width=True,
        )
    with c_del:
        if st.button("Delete", key=f"d_{rec['id']}", use_container_width=True):
            delete_generation(rec["id"])
            st.rerun()

    st.markdown("<div style='height:3px;'></div>", unsafe_allow_html=True)
