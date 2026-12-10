"""Download controls for intelligence reports."""

import streamlit as st

from src.services.student_export import (
    export_student_json,
    export_student_markdown,
)

from src.services.batch_export import (
    export_batch_json,
    export_batch_markdown,
)


def render_student_downloads(report) -> None:

    profile = report.performance.profile

    prefix = (
        f"{profile.student_id}_"
        f"assessment_{report.through_test_number}"
    )

    with st.expander("Export student intelligence report"):

        columns = st.columns(3)

        columns[0].download_button(
            "Download JSON",
            data=export_student_json(report),
            file_name=f"{prefix}_report.json",
            mime="application/json",
            key="student_export_json",
        )

        columns[1].download_button(
            "Download Markdown",
            data=export_student_markdown(report),
            file_name=f"{prefix}_report.md",
            mime="text/markdown",
            key="student_export_markdown",
        )

        columns[2].download_button(
            "Download academic CSV",
            data=(
                report.performance
                .academic_breakdown["topics"]
                .to_csv(index=False)
            ),
            file_name=f"{prefix}_topics.csv",
            mime="text/csv",
            key="student_export_csv",
        )

        st.caption(
            "Reports contain synthetic student intelligence "
            "and associated evidence limitations."
        )


def render_batch_downloads(report) -> None:

    batch = report.batch_id or "all_batches"

    prefix = (
        f"{report.exam_track}_{batch}_"
        f"assessment_{report.through_test_number}"
    )

    with st.expander("Export teacher intelligence report"):

        columns = st.columns(3)

        columns[0].download_button(
            "Download JSON",
            data=export_batch_json(report),
            file_name=f"{prefix}_report.json",
            mime="application/json",
            key="teacher_export_json",
        )

        columns[1].download_button(
            "Download Markdown",
            data=export_batch_markdown(report),
            file_name=f"{prefix}_report.md",
            mime="text/markdown",
            key="teacher_export_markdown",
        )

        columns[2].download_button(
            "Download comparison CSV",
            data=report.student_comparison.to_csv(
                index=False
            ),
            file_name=f"{prefix}_comparison.csv",
            mime="text/csv",
            key="teacher_export_comparison",
        )

        columns = st.columns(3)

        columns[0].download_button(
            "Download miss-rate heatmap",
            data=report.miss_rate_heatmap.to_csv(),
            file_name=f"{prefix}_miss_rate.csv",
            mime="text/csv",
            key="teacher_export_miss_rate",
        )

        columns[1].download_button(
            "Download accuracy heatmap",
            data=report.accuracy_heatmap.to_csv(),
            file_name=f"{prefix}_accuracy.csv",
            mime="text/csv",
            key="teacher_export_accuracy",
        )

        columns[2].download_button(
            "Download faculty actions",
            data=report.faculty_attention.to_csv(
                index=False
            ),
            file_name=f"{prefix}_faculty_actions.csv",
            mime="text/csv",
            key="teacher_export_actions",
        )