
"""Verify Phase 3 outputs and generate documentation."""

from datetime import datetime, timezone

from src.config import DOCS_DIR
from src.data.processed_store import (
    load_processed_attempts,
    load_preprocessing_report,
)
from src.data.preprocessing_contracts import (
    validate_enriched_attempt_contract,
)
from src.data.quality_report import atomic_write_text
from src.features.feature_registry import FEATURES


def main() -> int:

    dataframe = load_processed_attempts()

    report = load_preprocessing_report()

    validate_enriched_attempt_contract(dataframe)

    checks = {
        "Expected dataset shape":
            dataframe.shape == (22500, 54),

        "Unique attempt identifiers":
            dataframe["attempt_uid"].is_unique,

        "Student count":
            dataframe["student_id"].nunique() == 50,

        "Assessment count":
            dataframe["test_id"].nunique() == 250,

        "Correct response count":
            dataframe["is_correct"].sum() == 8947,

        "Incorrect response count":
            dataframe["is_incorrect"].sum() == 11892,

        "Skipped response count":
            dataframe["is_skipped"].sum() == 1661,

        "Historical first-test exposure":
            dataframe.loc[
                dataframe["test_number"].eq(1),
                "prior_topic_questions",
            ].eq(0).all(),

        "Registered features":
            len(FEATURES) == 35,

        "Processed report ready":
            report["status"] == "READY",
    }

    print("=" * 65)

    print("ROUGECLASSES PHASE 3 VERIFICATION")

    print("=" * 65)

    for name, passed in checks.items():

        print(
            f"{'PASS' if passed else 'FAIL':6} | {name}"
        )

    passed_count = sum(
        bool(value)
        for value in checks.values()
    )

    status = (
        "PASSED"
        if passed_count == len(checks)
        else "FAILED"
    )

    lines = [
        "# Preprocessing Verification Report",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        f"Status: **{status}**",
        "",
        "## Dataset Summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Records | {len(dataframe):,} |",
        f"| Columns | {len(dataframe.columns)} |",
        f"| Engineered features | {len(FEATURES)} |",
        f"| Students | {dataframe['student_id'].nunique()} |",
        f"| Assessments | {dataframe['test_id'].nunique()} |",
        "",
        "## Verification Checks",
        "",
        "| Check | Result |",
        "|---|---|",
    ]

    for name, passed in checks.items():

        lines.append(
            f"| {name} | {'PASS' if passed else 'FAIL'} |"
        )

    lines.extend([
        "",
        "## Preprocessing Stages",
        "",
        "| Stage | Input rows | Output rows |",
        "|---|---:|---:|",
    ])

    for stage in report["stages"]:

        lines.append(
            f"| {stage['name']} "
            f"| {stage['input_rows']} "
            f"| {stage['output_rows']} |"
        )

    lines.extend([
        "",
        "## Feature Inventory",
        "",
        "| Feature | Group | Type | Missing |",
        "|---|---|---|---:|",
    ])

    for feature in FEATURES:

        missing = dataframe[feature.name].isna().sum()

        lines.append(
            f"| {feature.name} "
            f"| {feature.group} "
            f"| {feature.dtype} "
            f"| {missing} |"
        )

    lines.extend([
        "",
        "## Limitations",
        "",
    ])

    for limitation in report["limitations"]:

        lines.append(f"- {limitation}")

    lines.extend([
        "",
        "Historical features use previous assessments only.",
        "",
        "Timing indicators are heuristic evidence.",
        "",
        "Cumulative recorded time is not actual elapsed exam time.",
        "",
        "This report describes synthetic assessment data.",
    ])

    destination = DOCS_DIR / "PREPROCESSING_REPORT.md"

    atomic_write_text(
        destination,
        "\n".join(lines) + "\n",
    )

    print(f"\nChecks passed: {passed_count}/{len(checks)}")

    print(f"Status: {status}")

    print(f"Report: {destination}")

    return 0 if status == "PASSED" else 1


if __name__ == "__main__":

    raise SystemExit(main())
