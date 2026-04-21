"""
frontend/components/question_renderer.py
Renders individual question cards and grouped question lists.
"""

import streamlit as st

from services.app_state import BADGE_MAP


def render_question(q: dict) -> None:
    """Render a single question card with options, answer and explanation."""
    qtype     = q.get("type", "")
    opts_html = "".join(
        f'<div class="q-option">&#9675; &nbsp;{o}</div>'
        for o in q.get("options", [])
    )
    exp_html  = (
        f'<div class="q-explain">{q["explanation"]}</div>'
        if q.get("explanation")
        else ""
    )
    badge_cls = BADGE_MAP.get(qtype, "badge-mcq")

    st.markdown(
        f"""
        <div class="q-card">
            <span class="badge {badge_cls}">{qtype.replace('_', ' ')}</span>
            <div class="q-num">Q{q['id']}.</div>
            <div class="q-text">{q['question']}</div>
            {opts_html}
            <div class="q-answer">Answer: &nbsp;{q['answer']}</div>
            {exp_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_questions_list(questions: list[dict]) -> None:
    """Render a full list of questions, inserting a divider when the type changes."""
    current_type = None
    for q in questions:
        qtype = q.get("type", "")
        if qtype != current_type:
            current_type = qtype
            st.markdown(
                f'<div class="type-divider">'
                f'<span>{qtype.replace("_", " ").upper()}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
        render_question(q)
