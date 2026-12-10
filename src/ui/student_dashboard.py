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

    performance_tab, academic_tab = st.tabs(
        ["Performance", "Academic gaps"]
    )

    with performance_tab:
        render_student_performance(report)

    with academic_tab:
        render_student_academics(report)

    render_report_limitations(report.limitations)