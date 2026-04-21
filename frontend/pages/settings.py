"""
frontend/pages/settings.py
Page 4 — Settings (API key, model, database info, clear history).
"""

import os
from pathlib import Path

import streamlit as st

from database.db import get_all_generations, DB_PATH
from components.ui_helpers import page_hero


def render() -> None:
    """Render the full Settings page."""
    page_hero(
        "Configuration",
        "Settings",
        "Manage your API credentials, model selection and database.",
    )

    _render_api_key_card()
    _render_api_key_instructions()
    _render_model_card()
    _render_database_card()
    _render_clear_history()


# ── Private section renderers ──────────────────────────────────────────────────

def _render_api_key_card() -> None:
    current_key = os.getenv("OPENROUTER_API_KEY", "")
    masked      = ("●" * 20 + current_key[-6:]) if len(current_key) > 6 else "NOT SET"
    key_status  = (
        '<span class="info-pill">Active</span>'
        if current_key
        else '<span class="warn-pill">Missing</span>'
    )
    st.markdown(
        f"""
        <div class="settings-card">
            <h4>OpenRouter API Key</h4>
            <p style="color:#64748B;font-size:0.83rem;margin-bottom:10px;">
                Loaded from <code>.env</code> in the project root folder.
            </p>
            <div style="display:flex;align-items:center;gap:10px;background:#F8FAFC;
                        border:1px solid #E2E8F0;border-radius:10px;padding:10px 14px;">
                <span>🔐</span>
                <code style="flex:1;font-size:0.86rem;color:#0B1D3A;">{masked}</code>
                {key_status}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_api_key_instructions() -> None:
    st.info(
        """
**To configure your API key:**
1. Visit **[openrouter.ai/keys](https://openrouter.ai/keys)** — get a free key.
2. Open `.env` in the project root.
3. Set: `OPENROUTER_API_KEY=sk-or-v1-your-key-here`
4. Restart the Streamlit app.
        """
    )


def _render_model_card() -> None:
    model_name = os.getenv("MODEL_NAME", "openrouter/auto")
    st.markdown(
        f"""
        <div class="settings-card">
            <h4>Active Model</h4>
            <div style="display:flex;align-items:center;gap:10px;background:#F8FAFC;
                        border:1px solid #E2E8F0;border-radius:10px;padding:10px 14px;">
                <span>⚡</span>
                <code style="flex:1;color:#0B1D3A;">{model_name}</code>
            </div>
            <p style="color:#64748B;font-size:0.8rem;margin-top:8px;margin-bottom:0;">
                Change via <code>MODEL_NAME=...</code> in <code>.env</code>.<br>
                <strong>Recommended:</strong> <code>openrouter/auto</code> — routes to the
                best available free model and avoids single-provider rate limits.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_database_card() -> None:
    records    = get_all_generations()
    db_display = Path(DB_PATH).name          # filename only — no full OS path
    st.markdown(
        f"""
        <div class="settings-card">
            <h4>SQLite Database</h4>
            <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;
                        padding:10px 14px;margin-bottom:12px;">
                <code style="font-size:0.86rem;color:#0B1D3A;">{db_display}</code>
            </div>
            <div style="display:flex;gap:24px;align-items:center;">
                <div>
                    <div style="font-family:'Playfair Display',serif;font-size:2rem;
                                font-weight:900;color:#0B1D3A;">{len(records)}</div>
                    <div style="font-size:0.72rem;color:#64748B;text-transform:uppercase;
                                letter-spacing:0.7px;">Total Records</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_clear_history() -> None:
    if st.button("Clear All History", type="secondary"):
        st.session_state["confirm_clear"] = True

    if st.session_state.get("confirm_clear"):
        st.warning(
            "This action cannot be undone. "
            "All generation records will be permanently deleted."
        )
        col_yes, col_no, _ = st.columns([1, 1, 4])
        with col_yes:
            if st.button("Yes, delete all", key="confirm_yes"):
                from database.db import get_connection
                with get_connection() as conn:
                    conn.execute("DELETE FROM generations")
                    conn.commit()
                st.session_state.pop("confirm_clear", None)
                st.success("All history cleared.")
                st.rerun()
        with col_no:
            if st.button("Cancel", key="confirm_no"):
                st.session_state.pop("confirm_clear", None)
                st.rerun()
