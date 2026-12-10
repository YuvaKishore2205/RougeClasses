"""Application-level error presentation."""

import logging

import streamlit as st


logger = logging.getLogger(__name__)


def render_safely(renderer) -> None:

    try:

        renderer()

    except FileNotFoundError:

        logger.exception("Required dataset file missing.")

        st.error(
            "A required dataset file is missing."
        )

        st.info(
            "Verify the raw dataset files and run "
            "python -m scripts.prepare_data."
        )

    except Exception:

        logger.exception(
            "Unexpected dashboard rendering failure."
        )

        st.error(
            "The dashboard could not be generated."
        )

        st.info(
            "Check the application terminal for technical "
            "details. Verify dataset freshness and "
            "intelligence service compatibility."
        )