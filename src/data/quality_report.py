
"""Generate persistent, reproducible data quality reports."""

import json
import math
import os
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.profiler import (
    calculate_sha256,
    profile_all_datasets,
)
from src.data.relationships import (
    build_expected_time_lookup,
    estimate_join_size,
    RelationshipError,
)
from src.data.validator import validate_all_datasets


REPORT_SCHEMA_VERSION = "1.0.0"

DATASET_NAMES = (
    "students",
    "tests",
    "questions",
    "attempts",
)


def make_json_safe(value):
    """Convert analytical values to strict JSON-compatible types."""

    if value is None or value is pd.NA or value is pd.NaT:
        return None

    if isinstance(value, np.generic):
        return make_json_safe(value.item())

    if isinstance(value, np.ndarray):
        return make_json_safe(value.tolist())

    if isinstance(value, float):
        return value if math.isfinite(value) else None

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Path):
        return str(value)

    if isinstance(value, dict):
        return {
            str(key): make_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [
            make_json_safe(item)
            for item in value
        ]

    if isinstance(value, (str, int, bool)):
        return value

    raise TypeError(
        f"Unsupported report value: {type(value).__name__}"
    )


def capture_fingerprints(
    raw_data_dir: Path,
) -> dict[str, str]:
    """Capture the current fingerprints of all source files."""

    raw_data_dir = Path(raw_data_dir)

    return {
        name: calculate_sha256(
            raw_data_dir / f"{name}.csv"
        )
        for name in DATASET_NAMES
    }


def build_analytical_scope(
    validation_report,
    profiles: dict,
) -> dict:
    """Describe supported operations and known limitations."""

    limitations = []

    question_key = profiles["questions"][
        "dataframe"
    ].get("primary_key", {})

    attempt_key = profiles["attempts"][
        "dataframe"
    ].get("primary_key", {})

    if not question_key.get("is_unique", False):

        limitations.append({
            "code": "unreliable_question_identity",
            "description": (
                "Original question identifiers are not unique."
            ),
            "mitigation": (
                "Use recorded attempt metadata and verified "
                "difficulty-level timing references."
            ),
        })

    if not attempt_key.get("is_unique", False):

        limitations.append({
            "code": "unreliable_attempt_identity",
            "description": (
                "Original attempt identifiers are not unique."
            ),
            "mitigation": (
                "Use the validated test_id and question_order "
                "composite key."
            ),
        })

    limitations.extend([
        {
            "code": "unverified_error_causes",
            "description": (
                "No faculty-confirmed Error DNA labels exist."
            ),
            "mitigation": (
                "Use transparent hypotheses and "
                "insufficient_evidence outcomes."
            ),
        },
        {
            "code": "limited_timing_context",
            "description": (
                "No verified remaining-time or question "
                "navigation history is available."
            ),
            "mitigation": (
                "Treat timing and question position as proxies."
            ),
        },
        {
            "code": "synthetic_dataset",
            "description": (
                "The supplied assessment data is synthetic."
            ),
            "mitigation": (
                "Do not claim real-world diagnostic validity."
            ),
        },
    ])

    supported_operations = [
        "student_score_calculation",
        "subject_performance",
        "chapter_performance",
        "topic_performance",
        "difficulty_adjusted_timing",
        "student_performance_trends",
        "same_track_batch_comparison",
        "heuristic_error_dna",
        "heuristic_readiness",
    ]

    return {
        "status": validation_report.analytics_status,
        "can_proceed": validation_report.can_proceed,
        "supported_operations": (
            supported_operations
            if validation_report.can_proceed
            else []
        ),
        "unsupported_operations": [
            "exact_question_identity_analysis",
            "independent_question_answer_verification",
            "confirmed_error_cause_diagnosis",
            "validated_exam_rank_prediction",
            "confirmed_student_confidence_measurement",
        ],
        "limitations": limitations,
    }


def build_quality_report(
    datasets,
    raw_data_dir: Path,
    expected_fingerprints: dict[str, str],
) -> dict:
    """Build a structured report for the validated datasets."""

    validation_report = validate_all_datasets(
        datasets
    )

    profiles = profile_all_datasets(
        datasets,
        raw_data_dir,
    )

    observed_fingerprints = {
        name: profile["file"]["sha256"]
        for name, profile in profiles.items()
    }

    if observed_fingerprints != expected_fingerprints:
        raise RuntimeError(
            "Source files changed during report generation. "
            "Reload the datasets and try again."
        )

    issues = [
        issue.to_dict()
        for issue in validation_report.issues
    ]

    # Remove row-level examples from persistent reports.
    for issue in issues:
        issue.pop("examples", None)

    blockers = [
        issue.to_dict()
        for issue in validation_report.analytics_blockers
    ]

    for blocker in blockers:
        blocker.pop("examples", None)

    severity_counts = {}

    for issue in validation_report.issues:

        severity = str(issue.severity.value)

        severity_counts[severity] = (
            severity_counts.get(severity, 0) + 1
        )

    expected_time_lookup = None

    if validation_report.can_proceed:

        try:
            expected_time_lookup = (
                build_expected_time_lookup(
                    datasets.questions
                )
            )

        except RelationshipError:
            expected_time_lookup = None

    estimated_join_rows = None

    if (
        "question_id" in datasets.attempts.columns
        and "question_id" in datasets.questions.columns
    ):

        estimated_join_rows = estimate_join_size(
            datasets.attempts,
            datasets.questions,
            "question_id",
        )

    attempt_count = len(datasets.attempts)

    join_multiplier = (
        estimated_join_rows / attempt_count
        if estimated_join_rows is not None
        and attempt_count > 0
        else None
    )

    report = {
        "report_schema_version": REPORT_SCHEMA_VERSION,
        "project": "RougeClasses Intelligence",
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "data_classification": "synthetic_assessment_data",
        "validation_summary": validation_report.summary(),
        "severity_counts": severity_counts,
        "datasets": profiles,
        "validation_issues": issues,
        "analytics_blockers": blockers,
        "analytical_scope": build_analytical_scope(
            validation_report,
            profiles,
        ),
        "relationship_risks": {
            "question_id_join": {
                "original_attempt_rows": attempt_count,
                "estimated_join_rows": estimated_join_rows,
                "row_multiplier": join_multiplier,
                "direct_join_allowed": False,
            },
        },
        "verified_references": {
            "expected_time_seconds_by_difficulty": (
                expected_time_lookup
            ),
        },
    }

    return make_json_safe(report)


def atomic_write_text(
    destination: Path,
    content: str,
) -> None:
    """Write a complete file before replacing the destination."""

    destination = Path(destination)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            suffix=".tmp",
            delete=False,
        ) as temporary_file:

            temporary_path = Path(
                temporary_file.name
            )

            temporary_file.write(content)

        os.replace(
            temporary_path,
            destination,
        )

    finally:

        if (
            temporary_path is not None
            and temporary_path.exists()
        ):
            temporary_path.unlink()


def save_json_report(
    report: dict,
    destination: Path,
) -> Path:
    """Save a strict JSON report."""

    destination = Path(destination)

    content = json.dumps(
        make_json_safe(report),
        indent=2,
        ensure_ascii=False,
        allow_nan=False,
    )

    atomic_write_text(
        destination,
        content + "\n",
    )

    return destination


def load_json_report(
    report_path: Path,
) -> dict:
    """Load a previously generated quality report."""

    with Path(report_path).open(
        "r",
        encoding="utf-8",
    ) as file:

        report = json.load(file)

    if not isinstance(report, dict):
        raise ValueError(
            "Invalid quality report structure."
        )

    if (
        report.get("report_schema_version")
        != REPORT_SCHEMA_VERSION
    ):
        raise ValueError(
            "Unsupported quality report schema version."
        )

    return report


def check_report_freshness(
    report: dict,
    raw_data_dir: Path,
) -> dict:
    """Compare saved fingerprints with current source files."""

    raw_data_dir = Path(raw_data_dir)

    changed_files = []
    missing_files = []
    missing_fingerprints = []

    for name in DATASET_NAMES:

        file_path = raw_data_dir / f"{name}.csv"

        if not file_path.is_file():

            missing_files.append(file_path.name)
            continue

        saved_hash = (
            report.get("datasets", {})
            .get(name, {})
            .get("file", {})
            .get("sha256")
        )

        if not saved_hash:

            missing_fingerprints.append(
                file_path.name
            )
            continue

        current_hash = calculate_sha256(
            file_path
        )

        if current_hash != saved_hash:

            changed_files.append(
                file_path.name
            )

    schema_matches = (
        report.get("report_schema_version")
        == REPORT_SCHEMA_VERSION
    )

    is_current = (
        schema_matches
        and not changed_files
        and not missing_files
        and not missing_fingerprints
    )

    return {
        "is_current": is_current,
        "schema_matches": schema_matches,
        "changed_files": changed_files,
        "missing_files": missing_files,
        "missing_fingerprints": missing_fingerprints,
    }


def markdown_cell(value) -> str:
    """Escape values used inside Markdown tables."""

    return (
        str(value)
        .replace("|", r"\|")
        .replace("\n", " ")
        .replace("\r", " ")
    )


def render_markdown_report(report: dict) -> str:
    """Render a human-readable data quality report."""

    scope = report["analytical_scope"]

    lines = [
        "# RougeClasses — Data Quality Report",
        "",
        f"Generated: {report['generated_at_utc']}",
        "",
        f"Report schema: {report['report_schema_version']}",
        "",
        "## 1. Executive Summary",
        "",
        f"**Analytical status:** {scope['status']}",
        "",
        f"**Analytics permitted:** {scope['can_proceed']}",
        "",
        "This report describes synthetic assessment data.",
        "Analytical eligibility does not establish that",
        "the original dataset is free from integrity defects.",
        "",
        "## 2. Dataset Inventory",
        "",
        "| Dataset | Rows | Columns | Missing | Exact duplicates |",
        "|---|---:|---:|---:|---:|",
    ]

    for name, profile in report["datasets"].items():

        frame = profile["dataframe"]

        lines.append(
            f"| {name} | {frame['rows']:,} | "
            f"{frame['columns']} | "
            f"{frame['total_missing_values']:,} | "
            f"{frame['exact_duplicate_rows']:,} |"
        )

    lines.extend([
        "",
        "## 3. Identifier Integrity",
        "",
        "| Dataset | Key | Distinct | Duplicate rows | Unique |",
        "|---|---|---:|---:|---|",
    ])

    for name, profile in report["datasets"].items():

        key = profile["dataframe"].get(
            "primary_key"
        )

        if key:

            lines.append(
                f"| {name} | {key['column']} | "
                f"{key['distinct_values']:,} | "
                f"{key['duplicate_rows_affected']:,} | "
                f"{key['is_unique']} |"
            )

    composite = report["datasets"]["attempts"][
        "dataframe"
    ].get("composite_key")

    if composite:

        lines.extend([
            "",
            "### Composite Attempt Key",
            "",
            f"- Columns: {', '.join(composite['columns'])}",
            f"- Unique: {composite['is_unique']}",
            f"- Missing rows: {composite['missing_rows']}",
            (
                "- Duplicate rows: "
                f"{composite['duplicate_rows_affected']}"
            ),
        ])

    lines.extend([
        "",
        "## 4. Validation Issues",
        "",
        "| Dataset | Check | Severity | Description |",
        "|---|---|---|---|",
    ])

    for issue in report["validation_issues"]:

        lines.append(
            "| "
            + " | ".join([
                markdown_cell(
                    issue.get("dataset", "")
                ),
                markdown_cell(
                    issue.get("check_name", "")
                ),
                markdown_cell(
                    issue.get("severity", "")
                ),
                markdown_cell(
                    issue.get("message", "")
                ),
            ])
            + " |"
        )

    lines.extend([
        "",
        "## 5. Analytical Blockers",
        "",
    ])

    if report["analytics_blockers"]:

        for blocker in report["analytics_blockers"]:

            lines.append(
                f"- {blocker.get('check_name')}: "
                f"{blocker.get('message')}"
            )

    else:

        lines.append(
            "No blocking issues for the supported analytical scope."
        )

    risk = report["relationship_risks"][
        "question_id_join"
    ]

    lines.extend([
        "",
        "## 6. Question Relationship Risk",
        "",
        f"- Original attempt rows: {risk['original_attempt_rows']}",
        f"- Estimated join rows: {risk['estimated_join_rows']}",
        f"- Row multiplier: {risk['row_multiplier']}",
        "- Direct question-ID join permitted: False",
        "",
        "## 7. Verified Timing References",
        "",
        "| Difficulty | Expected seconds |",
        "|---|---:|",
    ])

    lookup = report["verified_references"][
        "expected_time_seconds_by_difficulty"
    ]

    if lookup:

        for difficulty, seconds in lookup.items():

            lines.append(
                f"| {difficulty} | {seconds} |"
            )

    else:

        lines.append("| Unavailable | N/A |")

    lines.extend([
        "",
        "## 8. Supported Analytical Operations",
        "",
    ])

    for operation in scope["supported_operations"]:

        lines.append(
            f"- {operation.replace('_', ' ').capitalize()}"
        )

    if not scope["supported_operations"]:
        lines.append("- Analytics blocked.")

    lines.extend([
        "",
        "## 9. Unsupported Analytical Operations",
        "",
    ])

    for operation in scope["unsupported_operations"]:

        lines.append(
            f"- {operation.replace('_', ' ').capitalize()}"
        )

    lines.extend([
        "",
        "## 10. Limitations and Mitigations",
        "",
    ])

    for limitation in scope["limitations"]:

        lines.extend([
            f"### {limitation['code'].replace('_', ' ').title()}",
            "",
            limitation["description"],
            "",
            f"**Mitigation:** {limitation['mitigation']}",
            "",
        ])

    lines.extend([
        "## 11. Dataset Fingerprints",
        "",
        "| Dataset | SHA-256 |",
        "|---|---|",
    ])

    for name, profile in report["datasets"].items():

        lines.append(
            f"| {name} | `{profile['file']['sha256']}` |"
        )

    lines.extend([
        "",
        "## 12. Reproducibility",
        "",
        "Regenerate this report using:",
        "",
        "```powershell",
        "python -m scripts.generate_quality_report",
        "```",
        "",
    ])

    return "\n".join(lines)


def save_markdown_report(
    report: dict,
    destination: Path,
) -> Path:
    """Save the human-readable quality report."""

    destination = Path(destination)

    atomic_write_text(
        destination,
        render_markdown_report(report),
    )

    return destination
