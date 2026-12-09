
"""Service layer for data quality operations."""

from pathlib import Path

from src.config import (
    DOCS_DIR,
    RAW_DATA_DIR,
    VALIDATION_REPORT_PATH,
)
from src.data.loader import load_all_datasets
from src.data.quality_report import (
    build_quality_report,
    capture_fingerprints,
    check_report_freshness,
    load_json_report,
    save_json_report,
    save_markdown_report,
)


MARKDOWN_REPORT_PATH = (
    DOCS_DIR / "DATA_QUALITY_REPORT.md"
)


class DataQualityService:

    """Coordinate validation report operations."""

    def __init__(
        self,
        raw_data_dir: Path = RAW_DATA_DIR,
        json_report_path: Path = VALIDATION_REPORT_PATH,
        markdown_report_path: Path = MARKDOWN_REPORT_PATH,
    ):

        self.raw_data_dir = Path(raw_data_dir)

        self.json_report_path = Path(
            json_report_path
        )

        self.markdown_report_path = Path(
            markdown_report_path
        )

    def report_exists(self) -> bool:
        """Check whether a saved report exists."""

        return self.json_report_path.is_file()

    def get_report(self) -> dict | None:
        """Load the saved report, if available."""

        if not self.report_exists():
            return None

        return load_json_report(
            self.json_report_path
        )

    def get_freshness(self, report: dict) -> dict:
        """Check whether a report matches current data."""

        return check_report_freshness(
            report,
            self.raw_data_dir,
        )

    def regenerate_report(self) -> dict:
        """Run the complete validation pipeline."""

        fingerprints = capture_fingerprints(
            self.raw_data_dir
        )

        datasets = load_all_datasets(
            self.raw_data_dir
        )

        report = build_quality_report(
            datasets=datasets,
            raw_data_dir=self.raw_data_dir,
            expected_fingerprints=fingerprints,
        )

        freshness = self.get_freshness(report)

        if not freshness["is_current"]:

            raise RuntimeError(
                "Source files changed during validation."
            )

        save_json_report(
            report,
            self.json_report_path,
        )

        save_markdown_report(
            report,
            self.markdown_report_path,
        )

        return report

    def get_analytics_eligibility(self) -> dict:
        """Determine whether analytics may safely proceed."""

        try:

            report = self.get_report()

            if report is None:

                return {
                    "can_proceed": False,
                    "status": "REPORT_MISSING",
                    "reason": (
                        "Generate a data quality report first."
                    ),
                }

            freshness = self.get_freshness(report)

            if not freshness["is_current"]:

                return {
                    "can_proceed": False,
                    "status": "REPORT_STALE",
                    "reason": (
                        "Source data has changed or is missing. "
                        "Regenerate the validation report."
                    ),
                }

            scope = report["analytical_scope"]

            return {
                "can_proceed": scope["can_proceed"],
                "status": scope["status"],
                "reason": (
                    "Validation report is current."
                    if scope["can_proceed"]
                    else "Blocking validation issues exist."
                ),
            }

        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
        ) as exc:

            return {
                "can_proceed": False,
                "status": "REPORT_ERROR",
                "reason": str(exc),
            }
