"""Chapter-level batch learning gap heatmaps."""

import streamlit as st

from src.ui.teacher_charts import (
    chapter_heatmap_chart,
)


def render_teacher_heatmap(report) -> None:

    st.subheader("Chapter performance heatmap")

    metric = st.radio(
        "Performance metric",
        ["Miss rate", "Accuracy"],
        horizontal=True,
        key="teacher_heatmap_metric",
    )

    if metric == "Miss rate":

        matrix = report.miss_rate_heatmap

        metric_key = "miss_rate"

    else:

        matrix = report.accuracy_heatmap

        metric_key = "accuracy"

    subjects = sorted(
        report.chapter_performance[
            "subject"
        ].unique().tolist()
    )

    subject = st.selectbox(
        "Subject",
        ["All subjects", *subjects],
        key="teacher_heatmap_subject",
    )

    if subject != "All subjects":

        selected_columns = [
            column
            for column in matrix.columns
            if column.startswith(
                f"{subject} / "
            )
        ]

        matrix = matrix[selected_columns]

    if matrix.empty:

        st.info("No matching chapter records.")

        return

    st.plotly_chart(
        chapter_heatmap_chart(
            matrix,
            metric_key,
        ),
        use_container_width=True,
        key="teacher_chapter_heatmap",
    )

    st.caption(
        "Blank cells indicate missing or "
        "insufficient evidence. "
        "At least five questions per student-chapter "
        "combination are required."
    )

    st.subheader("Chapter-level performance")

    chapters = report.chapter_performance

    if subject != "All subjects":

        chapters = chapters.loc[
            chapters["subject"].eq(subject)
        ]

    st.dataframe(
        chapters[
            [
                "subject",
                "chapter",
                "total_questions",
                "accuracy",
                "miss_rate",
                "affected_students",
                "affected_student_percentage",
                "has_sufficient_evidence",
            ]
        ],
        hide_index=True,
        use_container_width=True,
    )