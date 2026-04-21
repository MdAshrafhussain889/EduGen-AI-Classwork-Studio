"""
frontend/streamlit_app.py — EduGen AI Classwork Studio
Entry-point only: page config, style injection, sidebar, page routing.

Run:  streamlit run frontend/streamlit_app.py
"""

# ── Bootstrap (path + env) must come before any project imports ───────────────
import services.app_state  # noqa: F401  — side-effect: sys.path + dotenv

import streamlit as st
from database.db import init_db

from styles.css import inject_styles
from components.sidebar import render_sidebar
import pages.generate  as page_generate
import pages.history   as page_history
import pages.dashboard as page_dashboard
import pages.settings  as page_settings

# ── Sidebar state — initialise BEFORE set_page_config ─────────────────────────
if "sidebar_state" not in st.session_state:
    st.session_state.sidebar_state = "expanded"

# ── App config ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="EduGen — AI Classwork Studio",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state=st.session_state.sidebar_state,
)

# ── One-time DB init ───────────────────────────────────────────────────────────
init_db()

# ── Styles ─────────────────────────────────────────────────────────────────────
inject_styles()

# ── Sidebar + navigation ───────────────────────────────────────────────────────
page = render_sidebar()

# ── Page routing ───────────────────────────────────────────────────────────────
_ROUTES = {
    "Generate":  page_generate.render,
    "History":   page_history.render,
    "Dashboard": page_dashboard.render,
    "Settings":  page_settings.render,
}

_ROUTES.get(page, page_generate.render)()
