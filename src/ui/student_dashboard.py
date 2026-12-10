"""Student intelligence dashboard orchestration."""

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

from src.ui.student_components import (
    render_report_limitations,
)

from src.ui.student_error_dna import (
    render_student_error_dna,
)

from src.ui.student_time_confidence import (
    render_student_time_confidence,
)


def render_student_dashboard() -> None:

    st.title("Student Intelligence")

    st.caption(
        "Understand performance, learning gaps and next actions."
    )

    signature = get_data_signature()

    service = get_student_service(signature)

    filters = render_student_filters(service)

    if filters is None:
        return

    with st.spinner("Generating student intelligence..."):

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
        f"Through assessment {report.through_test_number}"
    )

    tabs = st.tabs([
        "Performance",
        "Academic gaps",
        "Error DNA",
        "Time-Confidence",
    ])

    with tabs[0]:
        render_student_performance(report)

    with tabs[1]:
        render_student_academics(report)

    with tabs[2]:
        render_student_error_dna(report)

    with tabs[3]:
        render_student_time_confidence(report)

    render_report_limitations(report.limitations)