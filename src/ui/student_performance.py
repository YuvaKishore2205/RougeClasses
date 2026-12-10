"""Student performance dashboard tab."""

import streamlit as st

from src.ui.components import card_header

from src.ui.student_components import (
    render_performance_metrics,
    render_response_metrics,
)

from src.ui.student_charts import (
    assessment_trend_chart,
    response_distribution_chart,
    subject_performance_chart,
)

from src.ui.formatters import (
    format_percentage,
    humanize_label,
)


def render_student_performance(report) -> None:

    performance = report.performance

    st.subheader("Latest assessment")

    render_performance_metrics(
        performance.latest_performance
    )

    render_response_metrics(
        performance.latest_performance
    )

    st.divider()

    st.subheader("Cumulative performance")

    render_performance_metrics(
        performance.overall_performance
    )

    left, right = st.columns([2, 1])

    with left:

        with st.container(border=True):
            card_header("Assessment trends")

            st.plotly_chart(
                assessment_trend_chart(
                    performance.assessment_history
                ),
                use_container_width=True,
                key="student_assessment_trends",
            )

    with right:

        with st.container(border=True):
            card_header("Response distribution")

            st.plotly_chart(
                response_distribution_chart(
                    performance.overall_performance
                ),
                use_container_width=True,
                key="student_response_distribution",
            )

    st.subheader("Trend interpretation")

    columns = st.columns(3)

    for column, metric in zip(
        columns,
        [
            "score_percentage",
            "accuracy",
            "attempt_rate",
        ],
    ):

        trend = performance.trends[metric]

        with column:

            with st.container(border=True):

                st.caption(humanize_label(metric))

                st.markdown(
                    f"**{humanize_label(trend.direction)}**"
                )

                st.write(
                    "Latest:",
                    format_percentage(trend.latest_value),
                )

                change = trend.absolute_change

                st.write(
                    "Overall change:",
                    (
                        f"{change:+.1f} percentage points"
                        if change is not None
                        else "—"
                    ),
                )

                st.caption(
                    humanize_label(trend.evidence_status)
                )

    st.subheader("Subject performance")

    st.plotly_chart(
        subject_performance_chart(
            performance.academic_breakdown["subjects"]
        ),
        use_container_width=True,
        key="student_subject_performance",
    )

    with st.expander("Assessment history"):

        st.dataframe(
            performance.assessment_history,
            use_container_width=True,
            hide_index=True,
        )