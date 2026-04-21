"""
frontend/components/sidebar.py
Renders the left navigation sidebar and returns the selected page name.
"""

import streamlit as st


def render_sidebar() -> str:
    """
    Render the EduGen sidebar (logo, nav, API status, footer).

    Returns
    -------
    str
        The currently selected page name, e.g. "Generate".
    """
    with st.sidebar:
        # ── Logo / brand ───────────────────────────────────────────────────────
        st.markdown(
            """
            <div style="padding:1.8rem 1rem 0.6rem;text-align:center;">
                <div style="width:54px;height:54px;
                            background:linear-gradient(135deg,#F5A623,#E8930A);
                            border-radius:14px;margin:0 auto 10px;
                            display:flex;align-items:center;justify-content:center;
                            font-size:1.7rem;box-shadow:0 4px 16px rgba(245,166,35,0.38);">
                    🎓
                </div>
                <div style="font-family:'Playfair Display',serif;color:#FFFFFF;
                            font-size:1.15rem;font-weight:700;line-height:1.2;">EduGen</div>
                <div style="color:#475569;font-size:0.68rem;letter-spacing:1.4px;
                            text-transform:uppercase;margin-top:3px;">AI Classwork Studio</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<hr>", unsafe_allow_html=True)

        # ── Navigation ─────────────────────────────────────────────────────────
        page = st.radio(
            "nav",
            ["Generate", "History", "Dashboard", "Settings"],
            label_visibility="collapsed",
        )

        st.markdown("<hr>", unsafe_allow_html=True)

        # ── Footer ─────────────────────────────────────────────────────────────
        st.markdown(
            """
            <div style="position:absolute;bottom:1.5rem;left:0;right:0;
                        text-align:center;padding:0 1rem;">
                <div style="color:#334155;font-size:0.7rem;line-height:1.8;">
                    Powered by
                    <span style="color:#F5A623;font-weight:600;">OpenRouter AI</span><br>
                    <span style="opacity:0.35;color:#94A3B8;">© 2025 EduGen</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return page
