
"""Generate JSON and Markdown data quality reports."""

import sys
from pathlib import Path

from src.data.loader import load_all_datasets
from src.data.quality_report import (
    build_quality_report,
    capture_fingerprints,
    check_report_freshness,
    save_json_report,
    save_markdown_report,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

JSON_REPORT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "validation_report.json"
)

MARKDOWN_REPORT_PATH = (
    PROJECT_ROOT
    / "docs"
    / "DATA_QUALITY_REPORT.md"
)


def print_summary(report: dict) -> None:
    """Print a compact terminal summary."""

    scope = report["analytical_scope"]

    print("\n" + "=" * 65)
    print("ROUGECLASSES — DATA QUALITY REPORT")
    print("=" * 65)

    print("\nDataset inventory:")

    for name, profile in report["datasets"].items():

        dataframe = profile["dataframe"]

        print(
            f"  {name:<12}"
            f"{dataframe['rows']:>8,} rows"
        )

    print("\nValidation issues:")

    for severity, count in (
        report["severity_counts"].items()
    ):

        print(
            f"  {severity.upper():<12}: {count}"
        )

    print(
        "\nAnalytics status:",
        scope["status"],
    )

    print(
        "Analytics permitted:",
        scope["can_proceed"],
    )

    print(
        "Blocking issues:",
        len(report["analytics_blockers"]),
    )

    print("\nGenerated reports:")
    print("  JSON:", JSON_REPORT_PATH)
    print("  Markdown:", MARKDOWN_REPORT_PATH)

    print("=" * 65)


def main() -> int:
    """Execute the report generation pipeline."""

    try:

        print("Fingerprinting source datasets...")

        source_fingerprints = capture_fingerprints(
            RAW_DATA_DIR
        )

        print("Loading datasets...")

        datasets = load_all_datasets()

        print("Validating and profiling datasets...")

        report = build_quality_report(
            datasets=datasets,
            raw_data_dir=RAW_DATA_DIR,
            expected_fingerprints=source_fingerprints,
        )

        freshness = check_report_freshness(
            report,
            RAW_DATA_DIR,
        )

        if not freshness["is_current"]:

            raise RuntimeError(
                "Source files changed during processing."
            )

        save_json_report(
            report,
            JSON_REPORT_PATH,
        )

        save_markdown_report(
            report,
            MARKDOWN_REPORT_PATH,
        )

        print_summary(report)

        if not report["analytical_scope"]["can_proceed"]:
            return 2

        return 0

    except Exception as exc:

        print(
            f"Report generation failed: {exc}",
            file=sys.stderr,
        )

        return 2


if __name__ == "__main__":
    raise SystemExit(main())
