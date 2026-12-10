"""Student Error DNA dashboard tab."""

import json

import streamlit as st

from src.ui.components import card_header

from src.ui.formatters import (
    format_number,
    format_percentage,
    humanize_label,
)

from src.ui.error_dna_charts import (
    error_distribution_chart,
    error_confidence_chart,
)


def render_student_error_dna(report) -> None:

    analysis = report.performance.error_dna

    if analysis is None:

        st.info("Error DNA analysis is unavailable.")
        return

    summary = analysis["summary"]

    st.subheader("Error DNA intelligence")

    st.caption(
        "Possible explanations inferred from historical "
        "performance and observable response patterns."
    )

    columns = st.columns(4)

    columns[0].metric(
        "Missed questions",
        format_number(summary["total_errors"]),
    )

    columns[1].metric(
        "Supported hypotheses",
        format_number(summary["classified_errors"]),
    )

    columns[2].metric(
        "Insufficient evidence",
        format_number(summary["insufficient_evidence"]),
    )

    columns[3].metric(
        "Classification coverage",
        format_percentage(
            summary["classification_coverage"]
        ),
    )

    if summary["total_errors"] == 0:

        st.success("No incorrect or skipped questions.")
        return

    left, right = st.columns([1.5, 1])

    with left:

        with st.container(border=True):
            card_header("Error hypothesis distribution")

            st.plotly_chart(
                error_distribution_chart(
                    analysis["distribution"]
                ),
                use_container_width=True,
                key="error_dna_distribution",
            )

    with right:

        with st.container(border=True):
            card_header("Evidence strength")

            st.plotly_chart(
                error_confidence_chart(summary),
                use_container_width=True,
                key="error_dna_confidence",
            )

    st.info(
        "Evidence strength is a heuristic score, "
        "not a probability that an error cause is correct."
    )

    st.subheader("Recurring error hotspots")

    hotspots = analysis["hotspots"]

    if hotspots.empty:

        st.caption(
            "No recurring hotspots meet the evidence threshold."
        )

    else:

        st.dataframe(
            hotspots,
            use_container_width=True,
            hide_index=True,
        )

    st.subheader("Explore supporting evidence")

    examples = analysis["evidence_examples"]

    if examples.empty:

        st.info(
            "No sufficiently supported error examples."
        )

    else:

        categories = sorted(
            examples["error_category"].unique()
        )

        category = st.selectbox(
            "Error hypothesis",
            categories,
            format_func=humanize_label,
            key="error_example_category",
        )

        selected = examples.loc[
            examples["error_category"].eq(category)
        ]

        for row in selected.itertuples(index=False):

            with st.expander(
                f"{row.subject} / {row.topic} "
                f"— Assessment {row.test_number}"
            ):

                st.write(
                    "**Attempt reference:**",
                    row.attempt_uid,
                )

                st.write(
                    "**Response:**",
                    humanize_label(row.response_status),
                )

                st.write(
                    "**Evidence strength:**",
                    humanize_label(
                        row.error_confidence_level
                    ),
                )

                st.write(row.error_explanation)

                hypotheses = json.loads(
                    row.error_hypotheses_json
                )

                st.json(hypotheses, expanded=False)

    with st.expander("Error distribution by subject"):

        st.dataframe(
            analysis["by_subject"],
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Limitations and additional data"):

        st.markdown(
            "- Trick or pattern blindness requires "
            "question-pattern evidence.\n"
            "- Missing prerequisites require a "
            "verified prerequisite map.\n"
            "- Faculty review is necessary to confirm "
            "inferred error causes."
        )

        for limitation in analysis["limitations"]:

            st.caption(limitation)