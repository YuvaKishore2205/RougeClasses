"""Batch overview dashboard."""

import streamlit as st

from src.ui.student_charts import (
    assessment_trend_chart,
)

from src.ui.formatters import (
    format_percentage,
    format_score,
    format_number,
)


def render_teacher_overview(report) -> None:

    summary = report.summary

    st.subheader("Batch performance")

    columns = st.columns(4)

    columns[0].metric(
        "Students",
        summary["students_count"],
    )

    columns[1].metric(
        "Assessments",
        summary["tests_count"],
    )

    columns[2].metric(
        "Question records",
        format_number(
            summary["total_questions"]
        ),
    )

    columns[3].metric(
        "Batch accuracy",
        format_percentage(
            summary["accuracy"]
        ),
    )

    columns = st.columns(4)

    columns[0].metric(
        "Total score",
        format_score(
            summary["score"],
            summary["max_score"],
        ),
    )

    columns[1].metric(
        "Miss rate",
        format_percentage(
            summary["miss_rate"]
        ),
    )

    columns[2].metric(
        "Mean student accuracy",
        format_percentage(
            summary["mean_student_accuracy"]
        ),
    )

    columns[3].metric(
        "Faculty review",
        summary["faculty_review_students"],
    )

    st.subheader("Batch assessment trends")

    st.plotly_chart(
        assessment_trend_chart(
            report.assessment_history
        ),
        use_container_width=True,
        key="teacher_assessment_trends",
    )

    st.caption(
        "Each assessment point aggregates the "
        "available students at that test number."
    )

    st.subheader("Assessment history")

    st.dataframe(
        report.assessment_history[
            [
                "test_number",
                "students_count",
                "total_questions",
                "score_percentage",
                "accuracy",
                "attempt_rate",
                "miss_rate",
            ]
        ],
        hide_index=True,
        use_container_width=True,
    )