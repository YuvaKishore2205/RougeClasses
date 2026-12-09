
"""Execute RougeClasses data quality validation."""

import logging

from src.data.loader import (
    DataLoadingError,
    load_all_datasets,
)
from src.data.validation_models import (
    Severity,
    ValidationReport,
)
from src.data.validator import validate_all_datasets


def print_report(
    report: ValidationReport,
) -> None:
    """Display validation results in the terminal."""

    print("\n" + "=" * 70)
    print("ROUGECLASSES - DATA QUALITY REPORT")
    print("=" * 70)

    print("\nDATASET INVENTORY")
    print("-" * 70)

    for name, shape in report.dataset_shapes.items():

        print(
            f"{name:<12} "
            f"{shape['rows']:>8,} rows | "
            f"{shape['columns']:>2} columns"
        )

    print("\nVALIDATION SUMMARY")
    print("-" * 70)

    for key, value in report.summary().items():
        print(
            f"{key.replace('_', ' ').title():<25}"
            f"{value}"
        )

    print("\nDETECTED ISSUES")
    print("-" * 70)

    severity_order = {
        Severity.CRITICAL: 0,
        Severity.ERROR: 1,
        Severity.WARNING: 2,
        Severity.INFO: 3,
    }

    sorted_issues = sorted(
        report.issues,
        key=lambda issue: severity_order[
            issue.severity
        ],
    )

    if not sorted_issues:
        print("No validation issues detected.")

    for index, issue in enumerate(
        sorted_issues,
        start=1,
    ):

        print(
            f"\n{index}. "
            f"[{issue.severity.value}] "
            f"{issue.dataset.upper()}"
        )

        print(f"   Check: {issue.check_name}")
        print(f"   Message: {issue.message}")

        print(
            f"   Affected rows: "
            f"{issue.affected_rows:,}"
        )

        if issue.columns:
            print(
                f"   Columns: "
                f"{', '.join(issue.columns)}"
            )

        if issue.examples:
            print(
                f"   Examples: "
                f"{issue.examples}"
            )

    print("\n" + "=" * 70)
    print(f"FINAL STATUS: {report.status}")
    print("=" * 70)

    print(
        f"ANALYTICS STATUS: "
        f"{report.analytics_status}"
    )

    print(
        "Scope: schema, relationship, response, "
        "scoring and timing validation."
    )

    if report.can_proceed and report.has_errors:
        print(
            "Analytics may proceed with documented "
            "identifier limitations."
        )


def main() -> int:
    """Load datasets and execute validation."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )

    try:
        datasets = load_all_datasets()

    except DataLoadingError as exc:
        print(f"Dataset loading failed: {exc}")
        return 1

    report = validate_all_datasets(
        datasets
    )

    print_report(report)

    if not report.can_proceed:
        return 2

    if report.has_errors:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
