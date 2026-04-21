"""
frontend/components/ui_helpers.py
Small, reusable HTML/markdown helper functions used across multiple pages.
"""

import streamlit as st


def page_hero(badge: str, title: str, subtitle: str = "") -> None:
    """Render the gradient hero banner at the top of each page."""
    sub_html = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(
        f"""
        <div class="page-hero">
            <div class="hero-badge">{badge}</div>
            <h1>{title}</h1>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_card_title(icon: str, label: str) -> None:
    """Render a white card with a title row (icon + label)."""
    st.markdown(
        f'<div class="section-card">'
        f'<div class="sc-title"><span class="sc-icon">{icon}</span>{label}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def stat_card(icon: str, value: str | int, label: str, value_style: str = "") -> None:
    """Render a KPI stat card."""
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-icon">{icon}</div>
            <div class="stat-num" style="{value_style}">{value}</div>
            <div class="stat-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def success_banner(total_questions: int, record_id: int) -> None:
    """Green success banner shown after generation."""
    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,#ECFDF5,#D1FAE5);
                    border:1px solid #6EE7B7;border-radius:12px;
                    padding:13px 18px;display:flex;align-items:center;
                    gap:12px;margin:0.8rem 0;">
            <span style="font-size:1.4rem;">✅</span>
            <div>
                <div style="font-weight:700;color:#065F46;font-size:0.92rem;">
                    Generated {total_questions} questions successfully!
                </div>
                <div style="color:#047857;font-size:0.77rem;">
                    Saved as record #{record_id} — scroll down to view
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def file_loaded_badge(name: str, size_kb: float) -> None:
    """Blue info strip shown when a file is successfully loaded."""
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:10px;background:#EFF6FF;
                    border:1px solid #BFDBFE;border-radius:10px;
                    padding:10px 14px;margin-top:6px;">
            <span style="font-size:1.3rem;">📄</span>
            <div>
                <div style="font-weight:600;color:#1E3A6E;font-size:0.87rem;">{name}</div>
                <div style="color:#64748B;font-size:0.74rem;">{size_kb} KB</div>
            </div>
            <span class="badge badge-short_answer"
                  style="margin-left:auto;margin-bottom:0;">Loaded</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def word_count_hint(word_count: int) -> None:
    """Show word-count feedback beneath the paste-text area."""
    ok    = word_count >= 50
    color = "#065F46" if ok else "#92400E"
    icon  = "✅" if ok else "⚠️"
    note  = "— ready" if ok else "— need at least 50"
    st.markdown(
        f'<div style="font-size:0.78rem;color:{color};margin-top:3px;">'
        f'{icon} {word_count} words {note}</div>',
        unsafe_allow_html=True,
    )


def diff_mode_badge(difficulty: str, bg_map: dict, text_map: dict) -> None:
    """Inline coloured pill showing current difficulty mode."""
    st.markdown(
        f'<span style="background:{bg_map[difficulty]};color:{text_map[difficulty]};'
        f'border-radius:20px;padding:3px 12px;font-size:0.75rem;font-weight:700;'
        f'display:inline-block;">{difficulty} Mode Active</span>',
        unsafe_allow_html=True,
    )


def mixed_estimate_info(num_questions: int) -> None:
    """Info box estimating total questions for Mixed (All Types)."""
    estimated = num_questions * 5
    st.markdown(
        f'<div style="background:#EFF6FF;border:1px solid #BFDBFE;border-radius:8px;'
        f'padding:7px 12px;font-size:0.78rem;color:#1E3A6E;margin-top:4px;">'
        f'Estimated <strong>{estimated}</strong> total questions '
        f'(5 types × {num_questions})</div>',
        unsafe_allow_html=True,
    )


def question_type_pills(counts: dict, badge_map: dict, total: int) -> None:
    """Row of coloured pills summarising question-type counts."""
    pills = ""
    for qtype, cnt in counts.items():
        if cnt:
            bc = badge_map.get(qtype, "badge-mcq")
            pills += (
                f'<span class="badge {bc}" style="font-size:0.76rem;padding:5px 13px;">'
                f'{qtype.replace("_", " ").title()}: {cnt}</span>'
            )
    st.markdown(
        f'<div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:1.2rem;">{pills}'
        f'<span style="margin-left:auto;color:#64748B;font-size:0.8rem;align-self:center;">'
        f'Total: <strong>{total}</strong></span></div>',
        unsafe_allow_html=True,
    )


def summary_box(text: str) -> None:
    """Blue chapter-summary box."""
    st.markdown(
        f'<div class="summary-box"><strong>Chapter Summary</strong>'
        f'<br><br>{text}</div>',
        unsafe_allow_html=True,
    )


def empty_state(icon: str, title: str, subtitle: str) -> None:
    """Centered empty-state placeholder card."""
    st.markdown(
        f"""
        <div style="text-align:center;padding:4rem 2rem;background:#FFFFFF;
                    border-radius:16px;border:1px solid #E8EDF5;">
            <div style="font-size:3.5rem;margin-bottom:1rem;">{icon}</div>
            <div style="font-family:'Playfair Display',serif;font-size:1.3rem;
                        color:#0B1D3A;font-weight:700;">{title}</div>
            <div style="color:#64748B;margin-top:6px;font-size:0.88rem;">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
