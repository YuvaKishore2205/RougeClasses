"""Complete teacher intelligence dashboard."""

import streamlit as st

from src.ui.service_provider import (
    get_data_signature,
    get_batch_service,
    get_batch_report,
)

from src.ui.teacher_filters import (
    render_teacher_filters,
)

from src.ui.teacher_overview import (
    render_teacher_overview,
)

from src.ui.teacher_comparison import (
    render_teacher_comparison,
)

from src.ui.teacher_heatmap import (
    render_teacher_heatmap,
)

from src.ui.teacher_diagnostics import (
    render_teacher_diagnostics,
)

from src.ui.teacher_interventions import (
    render_teacher_interventions,
)

from src.ui.student_components import (
    render_report_limitations,
)

from src.ui.components import page_header
from src.ui.report_downloads import (
    render_batch_downloads,
)


def render_teacher_dashboard() -> None:

    page_header(
        title="Teacher Intelligence",
        description="Track-level student comparison, chapter miss-rate heatmaps, and faculty intervention priorities.",
    )

    signature = get_data_signature()

    service = get_batch_service(signature)

    with st.container(border=True):
        filters = render_teacher_filters(service)

    with st.spinner(
        "Generating batch intelligence..."
    ):

        report = get_batch_report(
            signature,
            filters["exam_track"],
            filters["batch_id"],
            filters["through_test_number"],
        )

    batch_label = (
        report.batch_id
        or "All batches"
    )

    st.markdown(
        '<div class="rc-page-header" style="margin-top: 12px; margin-bottom: 12px;">'
        '<div class="rc-page-header-main">'
        f'<div class="rc-section-title" style="font-size: 18px;">{report.exam_track} — {batch_label}</div>'
        f'<div class="rc-page-subtitle">{report.summary["students_count"]} students included in cohort view</div>'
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

    tabs = st.tabs([
        "Batch overview",
        "Student comparison",
        "Chapter heatmap",
        "Error DNA & Timing",
        "Faculty actions",
    ])

    renderers = [
        render_teacher_overview,
        render_teacher_comparison,
        render_teacher_heatmap,
        render_teacher_diagnostics,
        render_teacher_interventions,
    ]

    for tab, renderer in zip(
        tabs,
        renderers,
    ):

        with tab:

            renderer(report)

    st.divider()

    render_batch_downloads(report)

    render_report_limitations(
        report.limitations
    )