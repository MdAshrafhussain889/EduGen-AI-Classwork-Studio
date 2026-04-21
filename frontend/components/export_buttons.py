"""
frontend/components/export_buttons.py
Reusable export download-button row (JSON / PDF / TXT).
"""

import streamlit as st

from utils.export import export_json, export_pdf, export_txt


def render_export_buttons(result: dict, meta: dict, prefix: str = "") -> None:
    """
    Render a three-column row of download buttons.

    Parameters
    ----------
    result : dict
        The generated questions payload from the AI.
    meta : dict
        Must contain keys: filename, subject, class_level, difficulty, question_type.
    prefix : str
        Unique key prefix to avoid Streamlit widget-key collisions.
    """
    fname = meta["filename"].rsplit(".", 1)[0]
    kw = {k: meta[k] for k in ["subject", "class_level", "difficulty", "question_type"]}
    kw["filename"] = meta["filename"]

    e1, e2, e3 = st.columns(3)
    with e1:
        st.download_button(
            "Download JSON",
            data=export_json(result, **kw),
            file_name=f"{fname}_classwork.json",
            mime="application/json",
            use_container_width=True,
            key=f"json_{prefix}",
        )
    with e2:
        st.download_button(
            "Download PDF",
            data=export_pdf(result, **kw),
            file_name=f"{fname}_classwork.pdf",
            mime="application/pdf",
            use_container_width=True,
            key=f"pdf_{prefix}",
        )
    with e3:
        st.download_button(
            "Download TXT",
            data=export_txt(result, **kw),
            file_name=f"{fname}_classwork.txt",
            mime="text/plain",
            use_container_width=True,
            key=f"txt_{prefix}",
        )
