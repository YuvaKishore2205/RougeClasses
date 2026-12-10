
"""Data Quality analytical workspace."""

import json

import pandas as pd
import streamlit as st

from src.data.quality_report import render_markdown_report
from src.services.data_quality_service import (
    DataQualityService,
)
from src.ui.charts import (
    dataset_inventory_chart,
    expected_time_chart,
    validation_severity_chart,
)
from src.ui.components import (
    empty_state,
    format_number,
    metric_card,
    page_header,
    section_header,
    status_banner,
)


def render_summary(report: dict) -> None:
    """Render dataset summary metrics."""

    datasets = report["datasets"]

    columns = st.columns(4)

    metrics = [
        (
            "Students",
            datasets["students"]["dataframe"]["rows"],
            "Synthetic student profiles",
            "users",
        ),
        (
            "Test sessions",
            datasets["tests"]["dataframe"]["rows"],
            "Diagnostic assessments",
            "clipboard",
        ),
        (
            "Attempt records",
            datasets["attempts"]["dataframe"]["rows"],
            "Question-level responses",
            "layers",
        ),
        (
            "Analytics blockers",
            len(report["analytics_blockers"]),
            "Blocking validation issues",
            "alert",
        ),
    ]

    for column, metric in zip(columns, metrics):

        with column:

            metric_card(
                label=metric[0],
                value=format_number(metric[1]),
                description=metric[2],
                icon=metric[3],
            )


def render_analytical_status(
    report: dict,
    freshness: dict,
) -> None:
    """Explain analytical eligibility."""

    if not freshness["is_current"]:

        status_banner(
            title="Report is outdated",
            description=(
                "These results describe a previous dataset "
                "snapshot. Regenerate the report before "
                "performing analytics."
            ),
            status="error",
        )

        return

    scope = report["analytical_scope"]

    if not scope["can_proceed"]:

        status_banner(
            title="Analytics blocked",
            description=(
                "Blocking validation issues must be resolved "
                "before supported analytics can proceed."
            ),
            status="error",
        )

    elif scope["status"] == "PROCEED_WITH_LIMITATIONS":

        status_banner(
            title="Proceed with limitations",
            description=(
                "Supported analytical operations are available. "
                "Review the documented source-data limitations."
            ),
            status="warning",
        )

    else:

        status_banner(
            title="Analytics permitted",
            description=(
                "The current report permits supported "
                "analytical operations."
            ),
            status="success",
        )


def render_inventory(report: dict) -> None:
    """Display dataset inventory and completeness."""

    section_header(
        "Dataset inventory",
        "Record counts, missing values and exact duplicates.",
    )

    records = []

    for name, profile in report["datasets"].items():

        dataframe = profile["dataframe"]

        records.append({
            "Dataset": name.title(),
            "Rows": dataframe["rows"],
            "Columns": dataframe["columns"],
            "Missing values": dataframe[
                "total_missing_values"
            ],
            "Exact duplicates": dataframe[
                "exact_duplicate_rows"
            ],
        })

    inventory = pd.DataFrame(records)

    st.dataframe(
        inventory,
        hide_index=True,
        use_container_width=True,
    )

    st.plotly_chart(
        dataset_inventory_chart(inventory),
        use_container_width=True,
        key="quality_inventory_chart",
    )

    section_header(
        "Column-level completeness",
        "Inspect individual fields within each dataset.",
    )

    selected_dataset = st.selectbox(
        "Select dataset",
        options=list(report["datasets"]),
        format_func=str.title,
        key="quality_selected_dataset",
    )

    profile = report["datasets"][
        selected_dataset
    ]["dataframe"]

    columns = []

    for name, values in (
        profile["column_profiles"].items()
    ):

        columns.append({
            "Column": name,
            "Data type": values["dtype"],
            "Missing": values["missing_count"],
            "Missing %": values[
                "missing_percentage"
            ],
            "Distinct values": values[
                "distinct_non_null_values"
            ],
        })

    st.dataframe(
        pd.DataFrame(columns),
        hide_index=True,
        use_container_width=True,
        column_config={
            "Missing %": st.column_config.NumberColumn(
                format="%.2f%%",
            ),
        },
    )

    if selected_dataset == "attempts":

        st.caption(
            "Missing selected options can represent skipped "
            "questions rather than data corruption. "
            "Semantic validation checks this distinction."
        )


def render_integrity(report: dict) -> None:
    """Display identifier and relationship integrity."""

    section_header(
        "Identifier integrity",
        "Original identifiers and validated alternative keys.",
    )

    records = []

    for name, profile in report["datasets"].items():

        key = profile["dataframe"].get(
            "primary_key"
        )

        if not key:
            continue

        records.append({
            "Dataset": name.title(),
            "Identifier": key["column"],
            "Distinct": key["distinct_values"],
            "Missing": key["missing_values"],
            "Duplicate rows": key[
                "duplicate_rows_affected"
            ],
            "Status": (
                "Passed"
                if key["is_unique"]
                else "Failed"
            ),
        })

    st.dataframe(
        pd.DataFrame(records),
        hide_index=True,
        use_container_width=True,
    )

    composite = report["datasets"]["attempts"][
        "dataframe"
    ].get("composite_key")

    if composite:

        status_banner(
            title="Composite attempt key",
            description=(
                f"Columns: {', '.join(composite['columns'])}. "
                f"Unique: {composite['is_unique']}. "
                f"Missing rows: {composite['missing_rows']}. "
                "Duplicate rows: "
                f"{composite['duplicate_rows_affected']}."
            ),
            status=(
                "success"
                if composite["is_unique"]
                else "error"
            ),
        )

    st.divider()

    section_header(
        "Relationship risks",
        "Potential consequences of unsafe dataset joins.",
    )

    risk = report["relationship_risks"][
        "question_id_join"
    ]

    columns = st.columns(3)

    with columns[0]:

        metric_card(
            "Original attempts",
            format_number(
                risk["original_attempt_rows"]
            ),
        )

    with columns[1]:

        metric_card(
            "Estimated joined rows",
            format_number(
                risk["estimated_join_rows"]
            ),
        )

    with columns[2]:

        multiplier = risk["row_multiplier"]

        metric_card(
            "Row multiplication",
            (
                f"{multiplier:,.1f}x"
                if multiplier is not None
                else "Unavailable"
            ),
        )

    if not risk["direct_join_allowed"]:

        status_banner(
            title="Direct question-ID join prohibited",
            description=(
                "The current pipeline does not permit direct "
                "question-ID joins. Attempt metadata and "
                "verified difficulty references are used "
                "within the supported analytical scope."
            ),
            status="error",
        )


def render_issues(report: dict) -> None:
    """Display filterable validation issues."""

    section_header(
        "Validation issues",
        "Inspect structural and semantic validation results.",
    )

    severity_counts = report["severity_counts"]

    if severity_counts:

        st.plotly_chart(
            validation_severity_chart(
                severity_counts
            ),
            use_container_width=True,
            key="quality_severity_chart",
        )

    issues = report["validation_issues"]

    if not issues:

        empty_state(
            "No validation issues",
            "The saved report contains no recorded issues.",
        )

        return

    dataframe = pd.DataFrame([
        {
            "Dataset": issue.get("dataset", ""),
            "Check": issue.get("check_name", ""),
            "Severity": issue.get("severity", ""),
            "Description": issue.get("message", ""),
        }
        for issue in issues
    ])

    columns = st.columns(2)

    with columns[0]:

        selected_severities = st.multiselect(
            "Severity",
            options=sorted(
                dataframe["Severity"].unique()
            ),
            key="quality_severity_filter",
        )

    with columns[1]:

        selected_datasets = st.multiselect(
            "Dataset",
            options=sorted(
                dataframe["Dataset"].unique()
            ),
            key="quality_dataset_filter",
        )

    filtered = dataframe.copy()

    if selected_severities:

        filtered = filtered[
            filtered["Severity"].isin(
                selected_severities
            )
        ]

    if selected_datasets:

        filtered = filtered[
            filtered["Dataset"].isin(
                selected_datasets
            )
        ]

    st.caption(
        f"Showing {len(filtered)} of "
        f"{len(dataframe)} validation issues."
    )

    st.dataframe(
        filtered,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Description": st.column_config.TextColumn(
                width="large"
            ),
        },
    )

    st.divider()

    section_header("Analytical blockers")

    blockers = report["analytics_blockers"]

    if not blockers:

        status_banner(
            title="No recorded analytics blockers",
            description=(
                "The saved validation report contains no "
                "blocking issues for supported analytics."
            ),
            status="success",
        )

    else:

        for blocker in blockers:

            status_banner(
                title=str(
                    blocker.get(
                        "check_name",
                        "Validation blocker",
                    )
                ),
                description=str(
                    blocker.get("message", "")
                ),
                status="error",
            )


def render_references(report: dict) -> None:
    """Display verified analytical reference values."""

    section_header(
        "Difficulty-based timing references",
        "Reference values verified from question metadata.",
    )

    references = report["verified_references"].get(
        "expected_time_seconds_by_difficulty"
    )

    if not references:

        empty_state(
            "Timing references unavailable",
            "Resolve reference validation issues first.",
        )

        return

    columns = st.columns(3)

    for column, difficulty in zip(
        columns,
        ["easy", "medium", "hard"],
    ):

        with column:

            seconds = references.get(difficulty)

            metric_card(
                label=difficulty.title(),
                value=(
                    f"{seconds} s"
                    if seconds is not None
                    else "Unavailable"
                ),
                description="Expected response time",
            )

    st.plotly_chart(
        expected_time_chart(references),
        use_container_width=True,
        key="quality_timing_chart",
    )

    st.caption(
        "These are supplied difficulty-level reference times, "
        "not independently validated optimal response times "
        "or measurements of student confidence."
    )


def render_limitations(report: dict) -> None:
    """Display supported scope and limitations."""

    scope = report["analytical_scope"]

    section_header(
        "Analytical scope",
        "Understand what the available data can support.",
    )

    columns = st.columns(2)

    with columns[0]:

        st.markdown("**Supported operations**")

        operations = scope["supported_operations"]

        if operations:

            for operation in operations:

                st.write(
                    operation.replace(
                        "_", " "
                    ).capitalize()
                )

        else:

            st.write("Analytics blocked.")

    with columns[1]:

        st.markdown("**Unsupported operations**")

        for operation in scope[
            "unsupported_operations"
        ]:

            st.write(
                operation.replace(
                    "_", " "
                ).capitalize()
            )

    st.caption(
        "Supported operations describe data eligibility, "
        "not necessarily features already implemented."
    )

    st.divider()

    section_header("Limitations and mitigations")

    for limitation in scope["limitations"]:

        title = limitation["code"].replace(
            "_", " "
        ).title()

        with st.expander(title):

            st.markdown("**Limitation**")

            st.write(
                limitation["description"]
            )

            st.markdown("**Mitigation**")

            st.write(
                limitation["mitigation"]
            )


def render_provenance(
    report: dict,
    freshness: dict,
) -> None:
    """Display report provenance and exports."""

    section_header(
        "Report provenance",
        "Dataset fingerprints and reproducibility information.",
    )

    st.write(
        "Generated:",
        report["generated_at_utc"],
    )

    st.write(
        "Report schema:",
        report["report_schema_version"],
    )

    st.write(
        "Data classification:",
        report["data_classification"],
    )

    if freshness["is_current"]:

        status_banner(
            title="Report matches source files",
            description=(
                "All current dataset fingerprints match "
                "the saved validation report."
            ),
            status="success",
        )

    else:

        status_banner(
            title="Report freshness check failed",
            description=(
                "The saved report cannot establish "
                "current analytical eligibility."
            ),
            status="error",
        )

        st.json(freshness)

    records = []

    for name, profile in report["datasets"].items():

        records.append({
            "Dataset": name.title(),
            "Filename": profile["file"]["filename"],
            "Size (bytes)": profile["file"]["size_bytes"],
            "SHA-256": profile["file"]["sha256"],
        })

    st.dataframe(
        pd.DataFrame(records),
        hide_index=True,
        use_container_width=True,
    )

    st.divider()

    section_header(
        "Export quality reports",
        "Download the saved analytical snapshot.",
    )

    if not freshness["is_current"]:

        st.warning(
            "Regenerate the report before exporting "
            "current validation results."
        )

    columns = st.columns(2)

    with columns[0]:

        st.download_button(
            label="Download JSON report",
            data=json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
                allow_nan=False,
            ),
            file_name="validation_report.json",
            mime="application/json",
            use_container_width=True,
            disabled=not freshness["is_current"],
        )

    with columns[1]:

        st.download_button(
            label="Download Markdown report",
            data=render_markdown_report(report),
            file_name="DATA_QUALITY_REPORT.md",
            mime="text/markdown",
            use_container_width=True,
            disabled=not freshness["is_current"],
        )


def render_data_quality() -> None:
    """Render the complete Data Quality workspace."""

    page_header(
        title="Data Quality",
        description=(
            "Source integrity, validation results and "
            "analytical eligibility."
        ),
        eyebrow="DATA FOUNDATION / VALIDATION",
    )

    service = DataQualityService()

    if st.button(
        "Run data validation",
        type="primary",
        key="run_data_validation",
    ):

        try:

            with st.spinner(
                "Validating and profiling datasets..."
            ):

                service.regenerate_report()

            st.success(
                "Validation report regenerated. "
                "Review analytical eligibility below."
            )

        except Exception as exc:

            st.error(
                f"Validation failed: {exc}"
            )

            return

    try:

        report = service.get_report()

        if report is None:

            empty_state(
                title="No validation report available",
                description=(
                    "Run data validation to generate "
                    "the first quality report."
                ),
            )

            return

        freshness = service.get_freshness(report)

        render_summary(report)

        render_analytical_status(
            report,
            freshness,
        )

        st.divider()

        tabs = st.tabs([
            "Inventory",
            "Integrity",
            "Validation issues",
            "Timing references",
            "Limitations",
            "Provenance",
        ])

        with tabs[0]:
            render_inventory(report)

        with tabs[1]:
            render_integrity(report)

        with tabs[2]:
            render_issues(report)

        with tabs[3]:
            render_references(report)

        with tabs[4]:
            render_limitations(report)

        with tabs[5]:
            render_provenance(
                report,
                freshness,
            )

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
    ) as exc:

        st.error(
            "Unable to display the validation report. "
            "Regenerate the report and check its structure."
        )

        with st.expander("Technical details"):

            st.code(str(exc))
