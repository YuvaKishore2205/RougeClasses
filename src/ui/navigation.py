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
            """
            <div class="brand-container">
                <div class="brand-name">RougeClasses</div>
                <div class="brand-subtitle">INTELLIGENCE</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")

        st.caption("WORKSPACE")

        selected_page = st.radio(
            "Navigation",
            options=PAGES,
            key="active_page",
            label_visibility="collapsed",
        )

        st.markdown("---")

        st.caption("DATA ENVIRONMENT")

        st.markdown("Synthetic assessment dataset")

        st.caption(
            "Educational diagnostic prototype"
        )

        st.markdown("---")

        st.caption(f"Version {APP_VERSION}")

    return selected_page