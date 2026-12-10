"""Application overview dashboard."""

import streamlit as st

from src.ui.service_provider import (
    get_data_signature,
    get_processed_data,
)


def render_overview() -> None:

    st.title("Overview")

    st.caption(
        "Assessment intelligence for JEE and NEET coaching."
    )

    dataframe = get_processed_data(
        get_data_signature()
    )

    columns = st.columns(4)

    columns[0].metric(
        "Students",
        dataframe["student_id"].nunique(),
    )

    columns[1].metric(
        "Assessments",
        dataframe["test_id"].nunique(),
    )

    columns[2].metric(
        "Question-level records",
        f"{len(dataframe):,}",
    )

    columns[3].metric(
        "Batches",
        dataframe["batch_id"].nunique(),
    )

    st.divider()

    st.subheader("Intelligence workspace")

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader("Student Intelligence")

            st.write(
                "Understand individual performance, "
                "learning gaps, readiness and recommended actions."
            )

            st.caption(
                "Performance · Error DNA · Readiness · Study plan"
            )

    with right:

        with st.container(border=True):

            st.subheader("Teacher Intelligence")

            st.write(
                "Compare students within an exam track "
                "and identify academic areas requiring attention."
            )

            st.caption(
                "Batch analytics · Heatmaps · Faculty review"
            )

    st.divider()

    st.subheader("Dataset coverage")

    coverage = (
        dataframe.groupby(
            ["exam_track", "batch_id"],
            observed=True,
        )
        .agg(
            students=("student_id", "nunique"),
            assessments=("test_id", "nunique"),
            records=("attempt_uid", "count"),
        )
        .reset_index()
    )

    st.dataframe(
        coverage,
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "This prototype uses synthetic assessment data. "
        "Analytical hypotheses are not confirmed student diagnoses."
    )