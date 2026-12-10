"""Reusable student dashboard components."""

import pandas as pd
import streamlit as st

from src.ui.formatters import (
    format_number,
    format_percentage,
    format_score,
    format_duration,
    humanize_label,
)


def render_performance_metrics(metrics) -> None:

    columns = st.columns(4)

    columns[0].metric(
        "Score",
        format_score(
            metrics.score,
            metrics.max_score,
        ),
        help="Total awarded marks and maximum possible marks.",
    )

    columns[1].metric(
        "Accuracy",
        format_percentage(metrics.accuracy),
        help="Correct answers divided by attempted questions.",
    )

    columns[2].metric(
        "Attempt rate",
        format_percentage(metrics.attempt_rate),
        help="Attempted questions divided by total questions.",
    )

    columns[3].metric(
        "Miss rate",
        format_percentage(metrics.miss_rate),
        help="Incorrect and skipped questions divided by total.",
    )


def render_response_metrics(metrics) -> None:

    columns = st.columns(4)

    columns[0].metric(
        "Correct",
        format_number(metrics.correct),
    )

    columns[1].metric(
        "Incorrect",
        format_number(metrics.incorrect),
    )

    columns[2].metric(
        "Skipped",
        format_number(metrics.skipped),
    )

    columns[3].metric(
        "Avg. attempt time",
        format_duration(metrics.average_attempt_time),
    )


def render_academic_table(
    dataframe: pd.DataFrame,
) -> None:

    if dataframe.empty:

        st.info("No academic performance data available.")

        return

    preferred_columns = [
        "subject",
        "chapter",
        "topic",
        "difficulty",
        "total_questions",
        "correct",
        "incorrect",
        "skipped",
        "score",
        "accuracy",
        "attempt_rate",
        "miss_rate",
        "evidence_status",
    ]

    available = [
        column
        for column in preferred_columns
        if column in dataframe.columns
    ]

    display = dataframe[available].copy()

    display.columns = [
        humanize_label(column)
        for column in display.columns
    ]

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Accuracy": st.column_config.NumberColumn(
                format="%.1f%%",
            ),
            "Attempt Rate": st.column_config.NumberColumn(
                format="%.1f%%",
            ),
            "Miss Rate": st.column_config.NumberColumn(
                format="%.1f%%",
            ),
        },
    )


def render_empty_state(
    title: str,
    description: str,
) -> None:

    with st.container(border=True):

        st.markdown(f"**{title}**")

        st.caption(description)


def render_report_limitations(
    limitations,
) -> None:

    with st.expander("Interpretation and limitations"):

        for limitation in limitations:

            st.markdown(f"- {limitation}")