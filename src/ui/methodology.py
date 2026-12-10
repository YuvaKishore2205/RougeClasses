"""Intelligence methodology page."""

import streamlit as st

from src.config import DOCS_DIR
from src.ui.components import page_header, status_banner


def render_methodology() -> None:

    page_header(
        title="Methodology",
        description="Deterministic rules, heuristic indicators, and analytical boundaries used across reports.",
        context_items=[("Reference", "INTELLIGENCE_METHODOLOGY.md")],
    )

    path = DOCS_DIR / "INTELLIGENCE_METHODOLOGY.md"

    if not path.is_file():
        status_banner(
            title="Methodology document unavailable",
            description="Expected documentation file was not found in docs/.",
            status="warning",
        )
        return

    with st.container(border=True):
        st.markdown(path.read_text(encoding="utf-8"))
