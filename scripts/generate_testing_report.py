
"""Generate testing documentation from actual pytest results."""

from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RESULTS_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "pytest_results.xml"
)

REPORT_PATH = (
    PROJECT_ROOT
    / "docs"
    / "TESTING_REPORT.md"
)


def main():

    if not RESULTS_PATH.is_file():

        raise FileNotFoundError(
            "Run pytest with --junitxml first."
        )

    root = ET.parse(RESULTS_PATH).getroot()

    cases = root.findall(".//testcase")

    results = {
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
    }

    details = []

    for case in cases:

        if case.find("error") is not None:
            status = "errors"

        elif case.find("failure") is not None:
            status = "failed"

        elif case.find("skipped") is not None:
            status = "skipped"

        else:
            status = "passed"

        results[status] += 1

        details.append({
            "module": case.get("classname", ""),
            "test": case.get("name", ""),
            "status": status,
            "duration": case.get("time", "0"),
        })

    total = len(cases)

    pass_rate = (
        results["passed"] / total * 100
        if total
        else 0
    )

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    lines = [
        "# RougeClasses — Automated Testing Report",
        "",
        f"Report generated: {timestamp}",
        "",
        "## 1. Testing Strategy",
        "",
        "The project uses pytest for unit, regression,",
        "negative and integration testing.",
        "",
        "Tests use independent synthetic fixtures or",
        "freshly loaded copies of supplied datasets.",
        "",
        "## 2. Execution Summary",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Total tests | {total} |",
        f"| Passed | {results['passed']} |",
        f"| Failed | {results['failed']} |",
        f"| Errors | {results['errors']} |",
        f"| Skipped | {results['skipped']} |",
        f"| Pass rate | {pass_rate:.2f}% |",
        "",
        "## 3. Individual Test Results",
        "",
        "| Module | Test | Status | Duration (s) |",
        "|---|---|---|---:|",
    ]

    for item in details:

        lines.append(
            f"| {item['module']} | "
            f"{item['test']} | "
            f"{item['status']} | "
            f"{item['duration']} |"
        )

    lines.extend([
        "",
        "## 4. Limitations",
        "",
        "- Passing tests do not prove complete correctness.",
        "- Test pass rate is not code coverage.",
        "- Dataset-specific tests require the supplied CSVs.",
        "- Diagnostic accuracy requires independent labels.",
        "- Results reflect the most recent saved XML run.",
        "",
        "## 5. Reproduction",
        "",
        "```powershell",
        "python -m pytest -v "
        "--junitxml=data/processed/pytest_results.xml",
        "python -m scripts.generate_testing_report",
        "```",
        "",
    ])

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    REPORT_PATH.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print("Total tests:", total)

    print("Results:", results)

    print(f"Pass rate: {pass_rate:.2f}%")

    print("Report:", REPORT_PATH)


if __name__ == "__main__":
    main()
