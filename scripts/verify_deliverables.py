"""Verify technical assessment submission deliverables."""

import json

from datetime import datetime, timezone
from pathlib import Path

from src.config import PROJECT_ROOT, PROCESSED_DATA_DIR


REQUIRED_FILES = [
    "app.py",
    "README.md",
    "requirements.txt",
    ".gitignore",
    "docs/TECHNICAL_APPROACH.md",
    "docs/DATA_DICTIONARY.md",
    "docs/ASSUMPTIONS_AND_LIMITATIONS.md",
    "docs/ERROR_DNA_METHODOLOGY.md",
    "docs/INTELLIGENCE_METHODOLOGY.md",
    "docs/TESTING_REPORT.md",
    "docs/USER_GUIDE.md",
    "docs/REQUIREMENTS_TRACEABILITY.md",
    "scripts/generate_sample_reports.py",
    "tests/test_edge_cases.py",
    "sample_outputs/manifest.json",
    "data/processed/test_audit_report.json",
    "data/processed/benchmark_report.json",
]

REQUIRED_SCREENSHOTS = [
    "01_overview.png",
    "02_student_performance.png",
    "03_academic_gaps.png",
    "04_error_dna.png",
    "05_time_confidence.png",
    "06_readiness.png",
    "07_action_plan.png",
    "08_teacher_overview.png",
    "09_chapter_heatmap.png",
    "10_faculty_attention.png",
    "11_data_quality.png",
    "12_methodology.png",
]

STUDENT_REPORT_FILES = [
    "student_report.md",
    "student_report.json",
    "assessment_history.csv",
    "error_dna_distribution.csv",
    "time_confidence.csv",
    "learning_priorities.csv",
    "recommendations.csv",
    "study_plan.csv",
    "readiness_history.csv",
]

BATCH_REPORT_FILES = [
    "teacher_report.md",
    "teacher_report.json",
    "student_comparison.csv",
    "chapter_performance.csv",
    "miss_rate_heatmap.csv",
    "accuracy_heatmap.csv",
    "reteaching_priorities.csv",
    "faculty_attention.csv",
    "error_dna_distribution.csv",
    "time_confidence.csv",
]


def check_file(path):

    path = Path(path)

    if not path.is_file():
        return "MISSING"

    if path.stat().st_size == 0:
        return "EMPTY"

    if path.suffix.lower() == ".json":

        try:
            json.loads(path.read_text(encoding="utf-8"))

        except (ValueError, UnicodeError):
            return "INVALID_JSON"

    return "PASSED"


def verify_deliverables(root=PROJECT_ROOT):

    root = Path(root)

    checks = []

    def record(name, passed, details=""):

        checks.append({
            "check": name,
            "status": "PASSED" if passed else "FAILED",
            "details": details,
        })

    def verify_file(relative_path):

        status = check_file(root / relative_path)

        record(
            relative_path,
            status == "PASSED",
            status,
        )

    for filename in REQUIRED_FILES:
        verify_file(filename)

    for track in ("jee", "neet"):

        for filename in STUDENT_REPORT_FILES:

            verify_file(
                f"sample_outputs/student_reports/"
                f"{track}/{filename}"
            )

    for batch in ("jee-a", "jee-b", "neet-a", "neet-b"):

        for filename in BATCH_REPORT_FILES:

            verify_file(
                f"sample_outputs/batch_reports/"
                f"{batch}/{filename}"
            )

    for filename in REQUIRED_SCREENSHOTS:

        verify_file(
            f"sample_outputs/screenshots/{filename}"
        )

    manifest_path = (
        root / "sample_outputs/manifest.json"
    )

    if check_file(manifest_path) == "PASSED":

        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8")
        )

        summary = manifest.get("summary", {})

        expected = {
            "student_reports": 2,
            "batch_reports": 4,
            "batch_students_covered": 50,
            "batch_question_records": 22500,
        }

        for key, value in expected.items():

            actual = summary.get(key)

            record(
                f"Manifest: {key}",
                actual == value,
                f"Expected {value}; actual {actual}",
            )

    audit_path = (
        root / "data/processed/test_audit_report.json"
    )

    if check_file(audit_path) == "PASSED":

        audit = json.loads(
            audit_path.read_text(encoding="utf-8")
        )

        summary = audit.get("summary", {})

        record(
            "Automated testing status",
            summary.get("status") == "PASSED"
            and summary.get("passed", 0) > 0
            and summary.get("failed") == 0
            and summary.get("errors") == 0
            and summary.get("skipped") == 0,
            str(summary),
        )

    passed = sum(
        check["status"] == "PASSED"
        for check in checks
    )

    failed = len(checks) - passed

    return {
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_checks": len(checks),
        "passed": passed,
        "failed": failed,
        "status": (
            "PASSED" if failed == 0
            else "REVIEW_REQUIRED"
        ),
        "checks": checks,
        "manual_checks_remaining": [
            "Review report content and accuracy.",
            "Review screenshot content.",
            "Confirm authorized repository access.",
            "Complete demonstration video or live walkthrough.",
            "Confirm assessment submission instructions.",
        ],
    }


def main():

    report = verify_deliverables()

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination = (
        PROCESSED_DATA_DIR
        / "deliverables_verification.json"
    )

    destination.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("\nDELIVERABLES VERIFICATION")
    print("-" * 50)

    for check in report["checks"]:

        print(
            f"[{check['status']}] "
            f"{check['check']}"
        )

        if check["status"] == "FAILED":
            print(f"  {check['details']}")

    print("\nSUMMARY")

    for key in (
        "total_checks",
        "passed",
        "failed",
        "status",
    ):
        print(f"{key}: {report[key]}")

    print(f"\nReport saved: {destination}")

    if report["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":

    main()