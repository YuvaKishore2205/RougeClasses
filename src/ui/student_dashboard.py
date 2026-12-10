"""Complete student intelligence dashboard."""

import streamlit as st

from src.ui.service_provider import (
    get_data_signature,
    get_student_service,
    get_student_report,
)

from src.ui.student_filters import (
    render_student_filters,
)

from src.ui.student_performance import (
    render_student_performance,
)

from src.ui.student_academics import (
    render_student_academics,
)

from src.ui.student_error_dna import (
    render_student_error_dna,
)

from src.ui.student_time_confidence import (
    render_student_time_confidence,
)

from src.ui.student_readiness import (
    render_student_readiness,
)

from src.ui.student_actions import (
    render_student_actions,
)

from src.ui.student_components import (
    render_report_limitations,
)

from src.ui.formatters import (
    format_number,
    format_percentage,
    format_score,
)

from src.ui.report_downloads import (
    render_student_downloads,
)


def render_student_dashboard() -> None:

    st.title("Student Intelligence")

    st.caption(
        "Understand performance. Identify gaps. "
        "Plan improvement."
    )

    signature = get_data_signature()

    service = get_student_service(signature)

    filters = render_student_filters(service)

    if filters is None:
        return

    with st.spinner(
        "Generating student intelligence..."
    ):

        report = get_student_report(
            signature,
            filters["student_id"],
            filters["through_test_number"],
            filters["daily_study_minutes"],
        )

    profile = report.performance.profile

    st.divider()

    st.subheader(profile.student_name)

    st.caption(
        f"{profile.student_id} | "
        f"{profile.exam_track} | "
        f"{profile.batch_id} | "
        f"Through assessment "
        f"{report.through_test_number}"
    )

    latest = report.performance.latest_performance

    readiness = report.readiness[
        "current"
    ].readiness_score

    columns = st.columns(4)

    columns[0].metric(
        "Readiness index",
        format_number(readiness, 1),
    )

    columns[1].metric(
        "Latest score",
        format_score(
            latest.score,
            latest.max_score,
        ),
    )

    columns[2].metric(
        "Latest accuracy",
        format_percentage(latest.accuracy),
    )

    columns[3].metric(
        "Learning priorities",
        len(report.learning_priorities),
    )

    st.divider()

    tabs = st.tabs([
        "Performance",
        "Academic gaps",
        "Error DNA",
        "Time-Confidence",
        "Readiness",
        "Action plan",
    ])

    renderers = [
        render_student_performance,
        render_student_academics,
        render_student_error_dna,
        render_student_time_confidence,
        render_student_readiness,
        render_student_actions,
    ]

    for tab, renderer in zip(tabs, renderers):

        with tab:

            renderer(report)

    st.divider()

    render_student_downloads(report)

    render_report_limitations(
        report.limitations
    )