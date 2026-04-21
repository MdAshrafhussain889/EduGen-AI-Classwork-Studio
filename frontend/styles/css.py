"""
frontend/styles/css.py
All CSS definitions and font injection for EduGen.
"""

import streamlit as st

GOOGLE_FONTS_URL = (
    "https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900"
    "&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&display=swap"
)

APP_CSS = """
*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"], .main {
    background: #F4F7FB !important;
    font-family: 'DM Sans', sans-serif !important;
}

#MainMenu, footer, header, [data-testid="stToolbar"],
.stDeployButton, [data-testid="stDecoration"] {
    visibility: hidden;
    display: none;
}

/* ─── Hide Streamlit's auto-generated page navigation in sidebar ──────────── */
[data-testid="stSidebarNav"],
[data-testid="stSidebarNavItems"],
[data-testid="stSidebarNavSeparator"] {
    display: none !important;
}

/* ─── Hide ALL Streamlit default sidebar toggles completely ─────────────────
   This removes the "keyboard_do" arrow text and the default collapse button. */
button[kind="header"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapseButton"] button,
section[data-testid="stSidebar"] button[kind="header"] {
    display: none !important;
    visibility: hidden !important;
    pointer-events: none !important;
}

/* ─── Custom ☰ button — pure HTML <button id="edu-sidebar-toggle"> ──────────
   Injected via inject_styles(), styled with a direct ID selector.           */
#edu-sidebar-toggle {
    position: fixed;
    top: 14px;
    left: 14px;
    z-index: 99999;
    background: #F5A623;
    color: #0B1D3A;
    border: none;
    border-radius: 10px;
    padding: 8px 13px;
    font-size: 1.25rem;
    font-weight: 700;
    line-height: 1;
    cursor: pointer;
    box-shadow: 0 4px 14px rgba(0,0,0,0.20);
    transition: background 0.15s, box-shadow 0.15s;
}

#edu-sidebar-toggle:hover {
    background: #e79b14;
    box-shadow: 0 6px 18px rgba(0,0,0,0.26);
}

.block-container {
    padding: 0 2rem 3rem !important;
    max-width: 1380px !important;
}

/* ─── SIDEBAR ─────────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: #0B1D3A !important;
    border-right: none !important;
}

[data-testid="stSidebar"] * {
    color: #94A3B8 !important;
    font-family: 'DM Sans', sans-serif !important;
}

/* ─── PAGE HERO ───────────────────────────────────────────────────────────── */
.page-hero {
    background: linear-gradient(118deg, #0B1D3A 0%, #1E3A6E 58%, #1E73BE 100%);
    border-radius: 18px;
    padding: 2.4rem 2.8rem;
    margin-bottom: 1.8rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(11,29,58,0.24);
    color: white;
}

.page-hero::before {
    content: '';
    position: absolute;
    top: -70px; right: -50px;
    width: 230px; height: 230px;
    border-radius: 50%;
    background: rgba(245,166,35,0.1);
}

.page-hero::after {
    content: '';
    position: absolute;
    bottom: -50px; right: 130px;
    width: 150px; height: 150px;
    border-radius: 50%;
    background: rgba(30,115,190,0.15);
}

.hero-badge {
    display: inline-block;
    background: rgba(245,166,35,0.18);
    border: 1px solid rgba(245,166,35,0.42);
    color: #F5A623 !important;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 20px;
    margin-bottom: 10px;
}

.page-hero h1 {
    font-family: 'Playfair Display', serif !important;
    color: #FFFFFF !important;
    font-size: 2rem !important;
    margin: 0 0 0.4rem 0 !important;
    font-weight: 700 !important;
}

.page-hero p {
    color: rgba(255,255,255,0.68) !important;
    font-size: 0.92rem !important;
    margin: 0 !important;
}

/* ─── CARDS ───────────────────────────────────────────────────────────────── */
.section-card, .stat-card, .q-card, .settings-card, .history-row {
    background: #FFFFFF;
    border-radius: 16px;
    padding: 1.5rem 1.8rem;
    box-shadow: 0 2px 14px rgba(11,29,58,0.06);
    border: 1px solid #E8EDF5;
    margin-bottom: 1rem;
    transition: box-shadow 0.18s;
}

.section-card:hover, .stat-card:hover, .q-card:hover, .history-row:hover {
    box-shadow: 0 6px 24px rgba(11,29,58,0.1);
}

/* ─── BUTTONS ─────────────────────────────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #F5A623, #E8930A) !important;
    color: #0B1D3A !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.88rem !important;
    padding: 0.52rem 1.3rem !important;
    box-shadow: 0 3px 12px rgba(245,166,35,0.32) !important;
    transition: all 0.18s !important;
}

.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 5px 18px rgba(245,166,35,0.42) !important;
}

.stDownloadButton > button {
    background: #0B1D3A !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    box-shadow: 0 3px 10px rgba(11,29,58,0.18) !important;
}

/* ─── INPUTS ──────────────────────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    border-radius: 10px !important;
    border: 1.5px solid #E2E8F0 !important;
    background: #FAFBFD !important;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #1E73BE !important;
    box-shadow: 0 0 0 3px rgba(30,115,190,0.1) !important;
}

/* ─── QUESTION CARDS ──────────────────────────────────────────────────────── */
.q-card { position: relative; padding: 1.2rem 1.5rem; }

.q-num {
    font-size: 0.7rem; font-weight: 700; color: #94A3B8;
    text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 4px;
}

.q-text {
    font-size: 0.97rem; font-weight: 600; color: #0B1D3A;
    line-height: 1.5; margin-bottom: 10px;
}

.q-option {
    font-size: 0.88rem; color: #334155;
    padding: 5px 0 5px 8px;
    border-left: 2px solid #E2E8F0;
    margin-bottom: 4px;
}

.q-answer {
    margin-top: 10px; font-size: 0.83rem; font-weight: 600;
    color: #065F46; background: #ECFDF5;
    border-radius: 8px; padding: 6px 12px; display: inline-block;
}

.q-explain {
    margin-top: 8px; font-size: 0.82rem; color: #475569;
    background: #F8FAFC; border-left: 3px solid #1E73BE;
    border-radius: 0 8px 8px 0; padding: 7px 12px;
}

/* ─── BADGES ──────────────────────────────────────────────────────────────── */
.badge {
    display: inline-block; font-size: 0.7rem; font-weight: 700;
    letter-spacing: 0.5px; padding: 3px 10px; border-radius: 20px;
    text-transform: uppercase; margin-bottom: 8px;
}

.badge-mcq          { background: #EFF6FF; color: #1D4ED8; }
.badge-short_answer { background: #ECFDF5; color: #065F46; }
.badge-fill_blank   { background: #FFF7ED; color: #9A3412; }
.badge-true_false   { background: #F5F3FF; color: #5B21B6; }
.badge-long_answer  { background: #FFF1F2; color: #9F1239; }

/* ─── MISC ────────────────────────────────────────────────────────────────── */
.sc-title {
    font-family: 'DM Sans', sans-serif; font-weight: 700;
    font-size: 0.92rem; color: #0B1D3A;
    display: flex; align-items: center; gap: 6px;
}

.sc-icon { font-size: 1rem; }

.type-divider {
    display: flex; align-items: center; gap: 10px; margin: 1.5rem 0 0.8rem;
}

.type-divider span {
    font-size: 0.7rem; font-weight: 800; letter-spacing: 1.5px;
    text-transform: uppercase; color: #94A3B8; background: #F4F7FB;
    padding: 3px 10px; border-radius: 20px; border: 1px solid #E2E8F0;
}

.type-divider::before, .type-divider::after {
    content: ''; flex: 1; height: 1px; background: #E2E8F0;
}

.summary-box {
    background: #F0F9FF; border: 1px solid #BAE6FD; border-radius: 12px;
    padding: 1rem 1.2rem; font-size: 0.88rem; color: #0C4A6E;
    line-height: 1.65; margin-bottom: 1.2rem;
}

.stat-icon  { font-size: 1.4rem; margin-bottom: 6px; }
.stat-num   { font-family: 'Playfair Display', serif; font-size: 2.2rem; font-weight: 900; color: #0B1D3A; }
.stat-label { font-size: 0.75rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.6px; margin-top: 2px; }

.info-pill {
    display: inline-block; background: #ECFDF5; border: 1px solid #6EE7B7;
    color: #065F46; font-size: 0.75rem; font-weight: 600;
    padding: 4px 12px; border-radius: 20px;
}

.warn-pill {
    display: inline-block; background: #FFF7ED; border: 1px solid #FED7AA;
    color: #9A3412; font-size: 0.75rem; font-weight: 600;
    padding: 4px 12px; border-radius: 20px;
}

.history-fn   { font-weight: 600; color: #0B1D3A; font-size: 0.9rem; margin-bottom: 4px; }
.history-meta { font-size: 0.78rem; color: #64748B; }
"""


def inject_styles() -> None:
    """Inject Google Fonts, app CSS, and a custom ☰ sidebar toggle button."""
    # 1. Google Fonts
    st.markdown(
        f'<link href="{GOOGLE_FONTS_URL}" rel="stylesheet">',
        unsafe_allow_html=True,
    )
    # 2. App CSS
    st.markdown(f"<style>{APP_CSS}</style>", unsafe_allow_html=True)
    # 3. Pure-HTML ☰ button + JS — completely bypasses Streamlit's broken toggle
    st.markdown(
        """
        <button id="edu-sidebar-toggle" title="Toggle sidebar" onclick="
            (function() {
                var doc = window.parent.document;
                var sidebar = doc.querySelector('[data-testid=stSidebar]');
                var colBtn  = doc.querySelector('[data-testid=collapsedControl]');
                var expBtn  = doc.querySelector('[data-testid=stSidebarCollapseButton] button');
                if (!sidebar) return;
                var isOpen = sidebar.getAttribute('aria-expanded') !== 'false'
                             && !sidebar.classList.contains('st-emotion-cache-hidden')
                             && sidebar.offsetWidth > 50;
                if (isOpen && expBtn)  { expBtn.click(); }
                else if (!isOpen && colBtn) { colBtn.click(); }
            })()
        ">&#9776;</button>
        """,
        unsafe_allow_html=True,
    )
