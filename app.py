"""RougeClasses Intelligence application entry point."""

import streamlit as st

from src.config import APP_NAME

from src.ui.styling import apply_styles

from src.ui.state import initialize_state

from src.ui.navigation import render_navigation

from src.ui.overview import render_overview

from src.ui.student_dashboard import (
    render_student_dashboard,
)

from src.ui.teacher_dashboard import (
    render_teacher_dashboard,
)

from src.ui.data_quality import render_data_quality

from src.ui.methodology import render_methodology

from src.ui.service_provider import get_quality_service

from src.data.processed_store import ProcessedDataError

from src.ui.error_handling import render_safely


st.set_page_config(
    page_title=APP_NAME,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:

    initialize_state()

    apply_styles()

    page = render_navigation()

    if page == "Data Quality":

        render_data_quality()

        return

    if page == "Methodology":

        render_methodology()

        return

    eligibility = (
        get_quality_service()
        .get_analytics_eligibility()
    )

    if not eligibility["can_proceed"]:

        st.error(
            "Analytics are currently unavailable."
        )

        st.write(eligibility["reason"])

        st.info(
            "Visit the Data Quality page to investigate."
        )

        return

    try:

        if page == "Overview":

            render_overview()

        elif page == "Student Intelligence":

           render_safely(render_student_dashboard)

        elif page == "Teacher Intelligence":

            render_safely(render_teacher_dashboard)

    except ProcessedDataError as error:

        st.error("Processed assessment data is unavailable.")

        st.write(str(error))

        st.code(
            "python -m scripts.prepare_data",
            language="powershell",
        )


if __name__ == "__main__":
    main()