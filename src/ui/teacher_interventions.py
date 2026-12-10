"""Faculty intervention and reteaching dashboard."""

import streamlit as st

from src.ui.teacher_charts import (
    reteaching_priority_chart,
)

from src.ui.formatters import (
    format_percentage,
)


def render_teacher_interventions(report) -> None:

    st.subheader("Recommended reteaching priorities")

    priorities = report.reteaching_priorities

    if priorities.empty:

        st.info(
            "No chapters meet the configured "
            "reteaching evidence requirements."
        )

    else:

        st.plotly_chart(
            reteaching_priority_chart(
                priorities
            ),
            use_container_width=True,
            key="teacher_reteaching_priorities",
        )

        for rank, row in enumerate(
            priorities.itertuples(index=False),
            start=1,
        ):

            with st.container(border=True):

                st.markdown(
                    f"### {rank}. {row.chapter}"
                )

                st.caption(row.subject)

                columns = st.columns(3)

                columns[0].metric(
                    "Miss rate",
                    format_percentage(
                        row.miss_rate
                    ),
                )

                columns[1].metric(
                    "Affected students",
                    f"{row.affected_students}/"
                    f"{row.eligible_students}",
                )

                columns[2].metric(
                    "Priority score",
                    f"{row.priority_score:.1f}",
                )

                st.write(
                    row.recommended_action
                )

    st.divider()

    st.subheader("Students requiring faculty attention")

    attention = report.faculty_attention

    statuses = [
        "faculty_review",
        "insufficient_evidence",
        "routine_monitoring",
    ]

    columns = st.columns(3)

    labels = [
        "Faculty review",
        "Insufficient evidence",
        "Routine monitoring",
    ]

    for column, status, label in zip(
        columns,
        statuses,
        labels,
    ):

        column.metric(
            label,
            int(
                attention["attention_status"]
                .eq(status)
                .sum()
            ),
        )

    status_filter = st.selectbox(
        "Attention status",
        ["All students", *statuses],
        format_func=lambda value: (
            value.replace("_", " ").title()
        ),
        key="teacher_attention_filter",
    )

    if status_filter != "All students":

        attention = attention.loc[
            attention["attention_status"].eq(
                status_filter
            )
        ]

    st.dataframe(
        attention[
            [
                "student_id",
                "student_name",
                "accuracy",
                "miss_rate",
                "skip_rate",
                "attention_status",
                "attention_reason",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "Faculty attention flags are screening "
        "indicators. Review student work and "
        "assessment context before taking action."
    )

    with st.expander("Intervention methodology"):

        st.markdown(
            """
            **Individual faculty review**

            - Accuracy at or below 40%.
            - Miss rate at or above 60%.
            - Skip rate at or above 25%.
            - Minimum 30 questions across two assessments.

            **Chapter reteaching**

            - Chapter miss rate at or above 50%.
            - At least 40% of eligible students affected.
            - Minimum 20 chapter questions.
            - At least three eligible students.
            - Evidence across two assessment numbers.

            These are configurable heuristic thresholds.
            """
        )