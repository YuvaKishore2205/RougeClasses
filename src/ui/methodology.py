"""Intelligence methodology page."""

import streamlit as st

from src.config import DOCS_DIR


def render_methodology() -> None:

    st.title("Methodology")

    st.caption(
        "Understand how intelligence reports are generated."
    )

    path = DOCS_DIR / "INTELLIGENCE_METHODOLOGY.md"

    if not path.is_file():

        st.warning("Methodology document is unavailable.")

        return

    st.markdown(
        path.read_text(encoding="utf-8")
    )