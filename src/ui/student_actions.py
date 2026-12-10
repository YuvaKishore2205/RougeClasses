"""Personalized recommendations and study plan UI."""

import pandas as pd
import streamlit as st

from src.ui.student_charts import (
    learning_priority_chart,
)

from src.ui.formatters import (
    format_number,
    humanize_label,
)


def render_learning_priorities(report) -> None:

    st.subheader("Top learning priorities")

    priorities = report.learning_priorities

    if priorities.empty:

        st.info(
            "No topics currently meet the "
            "minimum priority evidence requirements."
        )

        return

    st.plotly_chart(
        learning_priority_chart(priorities),
        use_container_width=True,
        key="student_learning_priorities",
    )

    for row in priorities.itertuples(index=False):

        with st.container(border=True):

            st.markdown(
                f"**Priority {row.priority_rank} "
                f"— {row.topic}**"
            )

            st.caption(
                f"{row.subject} / {row.chapter}"
            )

            columns = st.columns(3)

            columns[0].metric(
                "Priority score",
                f"{row.priority_score:.1f}",
            )

            columns[1].metric(
                "Miss rate",
                f"{row.miss_rate:.1f}%",
            )

            columns[2].metric(
                "Associated marks lost",
                format_number(row.marks_lost),
            )

            st.write(row.priority_reason)


def render_recommendations(report) -> None:

    st.subheader("Personalized recommendations")

    if not report.recommendations:

        st.info(
            "Recommendations require sufficiently "
            "supported learning priorities."
        )

        return

    for recommendation in report.recommendations:

        with st.container(border=True):

            st.markdown(
                f"### {recommendation.priority_rank}. "
                f"{recommendation.topic}"
            )

            st.caption(
                f"{recommendation.subject} / "
                f"{recommendation.chapter}"
            )

            st.markdown(
                f"**{recommendation.title}**"
            )

            st.write(recommendation.reason)

            st.markdown("**Recommended actions**")

            for action in recommendation.actions:

                st.markdown(f"- {action}")

            left, right = st.columns(2)

            left.metric(
                "Practice target",
                recommendation.practice_questions,
            )

            right.metric(
                "Suggested practice duration",
                f"{recommendation.suggested_minutes} min",
            )

            st.markdown("**Success criteria**")

            st.write(
                recommendation.success_criteria
            )

            if recommendation.faculty_review_required:

                st.warning(
                    "Faculty review is recommended."
                )

            with st.expander("Supporting evidence"):

                st.json(recommendation.evidence)


def render_study_plan(report) -> None:

    plan = report.study_plan

    st.subheader("Personalized 48-hour study plan")

    if not plan.sessions:

        st.info(
            "A targeted study plan cannot be generated "
            "without eligible learning priorities."
        )

        return

    columns = st.columns(3)

    columns[0].metric(
        "Planning horizon",
        f"{plan.horizon_hours} hours",
    )

    columns[1].metric(
        "Active study time",
        f"{plan.total_study_minutes / 60:.1f} hours",
    )

    columns[2].metric(
        "Additional breaks",
        f"{plan.total_break_minutes} min",
    )

    day_columns = st.columns(2)

    for day, column in enumerate(
        day_columns,
        start=1,
    ):

        sessions = [
            session
            for session in plan.sessions
            if session.day == day
        ]

        with column:

            st.markdown(
                f"### Day {day} — "
                + (
                    "Learn and revise"
                    if day == 1
                    else "Apply and reassess"
                )
            )

            minutes = sum(
                session.duration_minutes
                for session in sessions
            )

            st.caption(
                f"{minutes} minutes of active study"
            )

            for session in sessions:

                with st.container(border=True):

                    st.caption(
                        f"SESSION {session.session_number}"
                    )

                    st.markdown(
                        f"**{session.topic}**"
                    )

                    st.write(
                        humanize_label(
                            session.activity_type
                        )
                    )

                    st.caption(
                        f"{session.subject} · "
                        f"{session.duration_minutes} minutes"
                    )

                    st.write(session.instructions)

                    with st.expander("Expected outcome"):

                        st.write(
                            session.expected_outcome
                        )

                    if session.break_after_minutes:

                        st.caption(
                            f"Break: "
                            f"{session.break_after_minutes} min"
                        )

    st.subheader("Learning objectives")

    for objective in plan.objectives:

        st.markdown(f"- {objective}")

    sessions = pd.DataFrame(
        plan.to_dict()["sessions"]
    )

    st.download_button(
        "Download study schedule (CSV)",
        data=sessions.to_csv(index=False),
        file_name=(
            f"{report.student_id}_"
            f"assessment_{report.through_test_number}_"
            "study_plan.csv"
        ),
        mime="text/csv",
        key="download_student_study_plan",
    )

    st.caption(
        "Practice targets are suggested goals. "
        "The allocated study sessions may differ "
        "from individual recommendation durations."
    )

    with st.expander("Study plan limitations"):

        for limitation in plan.limitations:

            st.markdown(f"- {limitation}")


def render_student_actions(report) -> None:

    render_learning_priorities(report)

    st.divider()

    render_recommendations(report)

    st.divider()

    render_study_plan(report)