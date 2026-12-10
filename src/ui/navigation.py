"""Application sidebar navigation."""

import streamlit as st

from src.config import APP_VERSION


PAGES = (
    "Overview",
    "Student Intelligence",
    "Teacher Intelligence",
    "Data Quality",
    "Methodology",
)


def render_navigation() -> str:

    with st.sidebar:

        st.markdown(
            '<div class="brand-container">'
            '<div class="brand-mark">RC</div>'
            "<div>"
            '<div class="brand-name">RougeClasses</div>'
            '<div class="brand-subtitle">Intelligence</div>'
            "</div>"
            "</div>"
            '<div class="rc-nav-section-label">Workspace</div>',
            unsafe_allow_html=True,
        )

        selected_page = st.radio(
            "Navigation",
            options=PAGES,
            key="active_page",
            label_visibility="collapsed",
        )

        st.markdown(
            '<div class="rc-sidebar-footer">'
            '<div class="rc-sidebar-footer-title">Synthetic Prototype</div>'
            '<div class="rc-sidebar-footer-meta">'
            "JEE &amp; NEET Diagnostic Engine<br/>"
            f"Version {APP_VERSION}"
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    return selected_page
