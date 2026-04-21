"""
frontend/pages/dashboard.py
Page 3 — Analytics Dashboard.
"""

import streamlit as st

from database.db import get_stats

from components.ui_helpers import page_hero, stat_card
from services.app_state import DIFF_COLORS


def render() -> None:
    """Render the full Dashboard page."""
    page_hero(
        "Analytics",
        "Dashboard",
        "Insights into your worksheet generation activity and usage patterns.",
    )

    stats = get_stats()

    # ── KPI cards ──────────────────────────────────────────────────────────────
    s1, s2, s3 = st.columns(3)
    with s1:
        stat_card("📚", stats["total"], "Total Generations")
    with s2:
        stat_card("🏆", stats["most_used_subject"], "Top Subject", "font-size:1.55rem;")
    with s3:
        stat_card("🕐", len(stats["recent"]), "Recent Sessions")

    st.markdown("<div style='height:1rem;'></div>", unsafe_allow_html=True)

    # ── Charts ─────────────────────────────────────────────────────────────────
    import pandas as pd

    try:
        import altair as alt
        _use_altair = True
    except ImportError:
        _use_altair = False

    ch1, ch2 = st.columns(2)

    with ch1:
        st.markdown(
            '<div class="section-card"><div class="sc-title">'
            '<span class="sc-icon">📊</span>Usage by Subject</div></div>',
            unsafe_allow_html=True,
        )
        if stats["by_subject"]:
            df_s = pd.DataFrame(
                list(stats["by_subject"].items()), columns=["Subject", "Count"]
            )
            if _use_altair:
                chart = (
                    alt.Chart(df_s)
                    .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, color="#1E73BE")
                    .encode(
                        x=alt.X("Subject:N", sort="-y", axis=alt.Axis(labelAngle=-30)),
                        y=alt.Y("Count:Q", axis=alt.Axis(tickMinStep=1)),
                        tooltip=["Subject", "Count"],
                    )
                    .properties(height=260)
                    .configure_axis(labelFontSize=12, titleFontSize=13)
                    .configure_view(strokeWidth=0)
                )
                st.altair_chart(chart, use_container_width=True)
            else:
                st.bar_chart(df_s.set_index("Subject"), color="#1E73BE")
        else:
            st.info("No data yet.")

    with ch2:
        st.markdown(
            '<div class="section-card"><div class="sc-title">'
            '<span class="sc-icon">🎯</span>Usage by Difficulty</div></div>',
            unsafe_allow_html=True,
        )
        if stats["by_difficulty"]:
            df_d = pd.DataFrame(
                list(stats["by_difficulty"].items()), columns=["Difficulty", "Count"]
            )
            if _use_altair:
                chart2 = (
                    alt.Chart(df_d)
                    .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
                    .encode(
                        x=alt.X(
                            "Difficulty:N",
                            sort=["easy", "medium", "hard"],
                            axis=alt.Axis(labelAngle=0),
                        ),
                        y=alt.Y("Count:Q", axis=alt.Axis(tickMinStep=1)),
                        color=alt.Color(
                            "Difficulty:N",
                            scale=alt.Scale(
                                domain=list(DIFF_COLORS.keys()),
                                range=list(DIFF_COLORS.values()),
                            ),
                            legend=None,
                        ),
                        tooltip=["Difficulty", "Count"],
                    )
                    .properties(height=260)
                    .configure_axis(labelFontSize=12, titleFontSize=13)
                    .configure_view(strokeWidth=0)
                )
                st.altair_chart(chart2, use_container_width=True)
            else:
                st.bar_chart(df_d.set_index("Difficulty"), color="#F5A623")
        else:
            st.info("No data yet.")

    # ── Recent activity table ──────────────────────────────────────────────────
    st.markdown("<div style='margin-top:0.8rem;'>", unsafe_allow_html=True)
    st.markdown(
        '<div class="section-card"><div class="sc-title">'
        '<span class="sc-icon">🕐</span>Recent Activity</div></div>',
        unsafe_allow_html=True,
    )
    if stats["recent"]:
        df_r = pd.DataFrame(stats["recent"])[
            ["id", "filename", "subject", "difficulty", "question_type", "created_at"]
        ].rename(
            columns={
                "id":            "#",
                "filename":      "File",
                "subject":       "Subject",
                "difficulty":    "Difficulty",
                "question_type": "Type",
                "created_at":    "Date",
            }
        )
        st.dataframe(df_r, use_container_width=True, hide_index=True)
    else:
        st.info("No generations yet.")
    st.markdown("</div>", unsafe_allow_html=True)
