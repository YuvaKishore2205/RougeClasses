"""Student Time-Confidence dashboard tab."""

import streamlit as st

from src.ui.components import card_header

from src.ui.formatters import (
    format_number,
    format_percentage,
)

from src.ui.time_confidence_charts import (
    time_confidence_matrix,
    timing_distribution_chart,
)


def render_student_time_confidence(report) -> None:

    analysis = report.performance.time_confidence

    indicators = analysis["indicators"]

    distribution = analysis["distribution"]

    st.subheader("Time-Confidence Matrix")

    st.caption(
        "Response correctness compared with "
        "difficulty-adjusted expected response time."
    )

    columns = st.columns(4)

    columns[0].metric(
        "Timed attempts",
        format_number(indicators["timed_attempts"]),
    )

    columns[1].metric(
        "Timing coverage",
        format_percentage(indicators["timing_coverage"]),
    )

    columns[2].metric(
        "Fast correct",
        format_number(indicators["fast_correct"]),
    )

    columns[3].metric(
        "Slow incorrect",
        format_number(indicators["slow_incorrect"]),
    )

    if indicators["timed_attempts"] == 0:

        st.info("No valid timed attempts available.")

    else:

        left, right = st.columns(2)

        with left:

            with st.container(border=True):
                card_header("Time-Confidence quadrant")

                st.plotly_chart(
                    time_confidence_matrix(distribution),
                    use_container_width=True,
                    key="student_timing_matrix",
                )

        with right:

            with st.container(border=True):
                card_header("Quadrant distribution")

                st.plotly_chart(
                    timing_distribution_chart(distribution),
                    use_container_width=True,
                    key="student_timing_distribution",
                )

    st.caption(
        f"Fast threshold: {analysis['fast_threshold']:.2f} "
        "times expected response time."
    )

    left, right = st.columns(2)

    left.metric(
        "Skipped",
        format_number(indicators["skipped"]),
    )

    right.metric(
        "Timing unavailable",
        format_number(indicators["timing_unavailable"]),
    )

    st.subheader("Timing interpretation")

    st.dataframe(
        distribution[
            [
                "label",
                "count",
                "percentage_of_questions",
                "median_time_ratio",
                "interpretation",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

    level = st.selectbox(
        "Explore timing by",
        ["Subject", "Chapter", "Difficulty", "Assessment"],
        key="timing_breakdown_level",
    )

    mapping = {
        "Subject": "by_subject",
        "Chapter": "by_chapter",
        "Difficulty": "by_difficulty",
        "Assessment": "by_test",
    }

    st.dataframe(
        analysis[mapping[level]],
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "Response time is an observable behavioral signal. "
        "It does not directly measure psychological confidence "
        "or establish the cause of an incorrect response."
    )