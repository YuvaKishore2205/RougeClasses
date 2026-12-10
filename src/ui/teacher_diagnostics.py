"""Batch-level Error DNA and timing intelligence."""

import streamlit as st

from src.ui.error_dna_charts import (
    error_distribution_chart,
    error_confidence_chart,
)

from src.ui.time_confidence_charts import (
    time_confidence_matrix,
    timing_distribution_chart,
)

from src.ui.formatters import (
    format_percentage,
    format_number,
)


def render_teacher_diagnostics(report) -> None:

    st.subheader("Batch Error DNA")

    analysis = report.error_dna

    summary = analysis["summary"]

    columns = st.columns(4)

    columns[0].metric(
        "Missed questions",
        format_number(
            summary["total_errors"]
        ),
    )

    columns[1].metric(
        "Supported hypotheses",
        format_number(
            summary["classified_errors"]
        ),
    )

    columns[2].metric(
        "Insufficient evidence",
        format_number(
            summary["insufficient_evidence"]
        ),
    )

    columns[3].metric(
        "Classification coverage",
        format_percentage(
            summary["classification_coverage"]
        ),
    )

    left, right = st.columns(2)

    with left:

        st.plotly_chart(
            error_distribution_chart(
                analysis["distribution"]
            ),
            use_container_width=True,
            key="teacher_error_distribution",
        )

    with right:

        st.plotly_chart(
            error_confidence_chart(summary),
            use_container_width=True,
            key="teacher_error_confidence",
        )

    st.subheader("Subject-level error patterns")

    st.dataframe(
        analysis["by_subject"],
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "These distributions summarize question-level "
        "error hypotheses, not the number of students "
        "with confirmed learning difficulties."
    )

    st.divider()

    st.subheader("Batch Time-Confidence Matrix")

    timing = report.time_confidence

    indicators = timing["indicators"]

    columns = st.columns(3)

    columns[0].metric(
        "Timed attempts",
        format_number(
            indicators["timed_attempts"]
        ),
    )

    columns[1].metric(
        "Timing coverage",
        format_percentage(
            indicators["timing_coverage"]
        ),
    )

    columns[2].metric(
        "Skipped",
        format_number(
            indicators["skipped"]
        ),
    )

    left, right = st.columns(2)

    with left:

        st.plotly_chart(
            time_confidence_matrix(
                timing["distribution"]
            ),
            use_container_width=True,
            key="teacher_timing_matrix",
        )

    with right:

        st.plotly_chart(
            timing_distribution_chart(
                timing["distribution"]
            ),
            use_container_width=True,
            key="teacher_timing_distribution",
        )

    st.caption(
        "Timing patterns are behavioral proxies "
        "and do not directly establish confidence."
    )