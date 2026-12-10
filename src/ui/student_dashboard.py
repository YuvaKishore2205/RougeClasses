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

from src.ui.components import (
    metric_card,
    page_header,
)

from src.ui.report_downloads import (
    render_student_downloads,
)


def render_student_dashboard() -> None:

    page_header(
        title="Student Intelligence",
        description="Individual performance trends, Error DNA diagnostics, Time-Confidence patterns, and study priorities.",
    )

    signature = get_data_signature()

    service = get_student_service(signature)

    with st.container(border=True):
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

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="rc-page-header" style="margin-bottom: 14px;">'
        '<div class="rc-page-header-main">'
        f'<div class="rc-section-title" style="font-size: 18px;">{profile.student_name}</div>'
        f'<div class="rc-page-subtitle">{profile.student_id} · {profile.exam_track} · {profile.batch_id}</div>'
        "</div>"
        '<div class="rc-context-pills">'
        '<div class="rc-context-pill">'
        '<div class="rc-context-pill-label">Scope</div>'
        f'<div class="rc-context-pill-value">Through Assessment {report.through_test_number}</div>'
        "</div>"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    latest = report.performance.latest_performance

    readiness = report.readiness[
        "current"
    ].readiness_score

    columns = st.columns(4)

    with columns[0]:
        metric_card(
            label="Readiness Index",
            value=format_number(readiness, 1),
            description="Prototype heuristic (0–100)",
            icon="target",
        )

    with columns[1]:
        metric_card(
            label="Latest Score",
            value=format_score(latest.score, latest.max_score),
            description=f"Assessment {report.through_test_number}",
            icon="clipboard",
        )

    with columns[2]:
        metric_card(
            label="Latest Accuracy",
            value=format_percentage(latest.accuracy),
            description="Attempted questions only",
            icon="check",
        )

    with columns[3]:
        metric_card(
            label="Learning Priorities",
            value=str(len(report.learning_priorities)),
            description="Evidence-backed focus areas",
            icon="alert",
        )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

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