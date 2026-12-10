"""Batch overview dashboard."""

import streamlit as st

from src.ui.components import (
    card_header,
    metric_card,
    section_header,
)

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

    section_header(
        "Batch performance",
        "Aggregate metrics across the selected exam track and assessment cutoff.",
    )

    columns = st.columns(4)

    with columns[0]:
        metric_card(
            label="Students",
            value=str(summary["students_count"]),
            icon="users",
        )

    with columns[1]:
        metric_card(
            label="Assessments",
            value=str(summary["tests_count"]),
            icon="clipboard",
        )

    with columns[2]:
        metric_card(
            label="Question Records",
            value=format_number(summary["total_questions"]),
            icon="layers",
        )

    with columns[3]:
        metric_card(
            label="Batch Accuracy",
            value=format_percentage(summary["accuracy"]),
            icon="target",
        )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    columns = st.columns(4)

    with columns[0]:
        metric_card(
            label="Total Score",
            value=format_score(summary["score"], summary["max_score"]),
            icon="activity",
        )

    with columns[1]:
        metric_card(
            label="Miss Rate",
            value=format_percentage(summary["miss_rate"]),
            icon="alert",
        )

    with columns[2]:
        metric_card(
            label="Mean Student Accuracy",
            value=format_percentage(summary["mean_student_accuracy"]),
            icon="check",
        )

    with columns[3]:
        metric_card(
            label="Faculty Review",
            value=str(summary["faculty_review_students"]),
            description="Students flagged for attention",
            icon="users",
        )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        card_header(
            "Batch assessment trends",
            meta="Aggregated across available students per test",
        )

        st.plotly_chart(
            assessment_trend_chart(
                report.assessment_history
            ),
            use_container_width=True,
            key="teacher_assessment_trends",
        )

    with st.container(border=True):
        card_header("Assessment history", meta="Test-wise summary")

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