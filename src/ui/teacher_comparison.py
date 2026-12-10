"""Same-track student comparison dashboard."""

import streamlit as st

from src.ui.teacher_charts import (
    student_comparison_chart,
)


def render_teacher_comparison(report) -> None:

    st.subheader("Student performance comparison")

    st.caption(
        "Comparisons are restricted to the selected "
        "exam track and cohort."
    )

    comparison = report.student_comparison

    st.plotly_chart(
        student_comparison_chart(comparison),
        use_container_width=True,
        key="teacher_student_comparison",
    )

    columns = [
        "student_id",
        "student_name",
        "batch_id",
        "total_questions",
        "score_percentage",
        "accuracy",
        "miss_rate",
        "skip_rate",
        "batch_percentile",
        "has_sufficient_evidence",
    ]

    st.dataframe(
        comparison[columns],
        use_container_width=True,
        hide_index=True,
        column_config={
            "score_percentage": (
                st.column_config.NumberColumn(
                    "Score %",
                    format="%.1f%%",
                )
            ),
            "accuracy": (
                st.column_config.NumberColumn(
                    "Accuracy",
                    format="%.1f%%",
                )
            ),
            "batch_percentile": (
                st.column_config.NumberColumn(
                    "Cohort percentile",
                    format="%.1f",
                )
            ),
        },
    )

    st.info(
        "Cohort percentiles describe relative "
        "performance in the selected group. "
        "They are not official examination percentiles."
    )