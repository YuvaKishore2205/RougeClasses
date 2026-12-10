"""Generate final quality assurance documentation."""

import json

from datetime import datetime, timezone

from src.config import (
    DOCS_DIR,
    PROCESSED_DATA_DIR,
)


def load_report(filename):

    path = PROCESSED_DATA_DIR / filename

    if not path.exists():

        raise FileNotFoundError(
            f"Required report missing: {path}"
        )

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def generate_testing_report():

    audit = load_report(
        "test_audit_report.json"
    )

    benchmark = load_report(
        "benchmark_report.json"
    )

    summary = audit["summary"]

    generated_at = datetime.now(
        timezone.utc
    ).isoformat()

    lines = [
        "# RougeClasses — Testing and Quality Assurance",
        "",
        f"Generated: {generated_at}",
        "",
        "## 1. Testing Strategy",
        "",
        "The application uses automated unit, regression, "
        "edge-case, integration, temporal isolation and "
        "Streamlit smoke tests.",
        "",
        "## 2. Automated Test Results",
        "",
        "| Metric | Result |",
        "|---|---:|",
    ]

    for key, value in summary.items():

        label = key.replace("_", " ").title()

        lines.append(
            f"| {label} | {value} |"
        )

    lines.extend([
        "",
        "## 3. Module-Level Results",
        "",
        "| Module | Passed | Failed | Errors | Skipped |",
        "|---|---:|---:|---:|---:|",
    ])

    for module, result in sorted(
        audit["modules"].items()
    ):

        lines.append(
            f"| {module} "
            f"| {result['passed']} "
            f"| {result['failed']} "
            f"| {result['errors']} "
            f"| {result['skipped']} |"
        )

    lines.extend([
        "",
        "## 4. Unsuccessful Tests",
        "",
    ])

    if audit["unsuccessful_tests"]:

        for result in audit["unsuccessful_tests"]:

            lines.append(
                f"- {result['module']}::"
                f"{result['test']} "
                f"({result['status']})"
            )

    else:

        lines.append(
            "No failures or errors recorded in the audit."
        )

    lines.extend([
        "",
        "## 5. Benchmark Environment",
        "",
    ])

    for key, value in benchmark[
        "environment"
    ].items():

        lines.append(
            f"- {key.title()}: {value}"
        )

    lines.extend([
        "",
        "## 6. Dataset Coverage",
        "",
    ])

    for key, value in benchmark[
        "dataset"
    ].items():

        lines.append(
            f"- {key.replace('_', ' ').title()}: {value}"
        )

    lines.extend([
        "",
        "## 7. Execution-Time Benchmarks",
        "",
        "| Operation | Runs | Min (s) | Median (s) | Max (s) |",
        "|---|---:|---:|---:|---:|",
    ])

    for result in benchmark["timings"]:

        lines.append(
            f"| {result['operation']} "
            f"| {result['repetitions']} "
            f"| {result['minimum_seconds']} "
            f"| {result['median_seconds']} "
            f"| {result['maximum_seconds']} |"
        )

    lines.extend([
        "",
        "## 8. Memory Benchmarks",
        "",
        "| Operation | Peak traced Python memory (MiB) |",
        "|---|---:|",
    ])

    for result in benchmark["memory"]:

        lines.append(
            f"| {result['operation']} "
            f"| {result['peak_python_memory_mib']} |"
        )

    lines.extend([
        "",
        "## 9. Testing Scope",
        "",
        "- Dataset shape and record conservation.",
        "- Composite attempt identity.",
        "- Scoring and response consistency.",
        "- Missing values and invalid inputs.",
        "- Historical assessment isolation.",
        "- Student and batch report integration.",
        "- Report serialization and exports.",
        "- Dashboard startup and navigation.",
        "",
        "## 10. Limitations",
        "",
        "- Automated tests verify implementation behavior, "
        "not educational validity.",
        "- Error DNA has no faculty-labelled ground truth.",
        "- Readiness is a heuristic, not a calibrated prediction.",
        "- Synthetic data cannot establish real-world effectiveness.",
        "- Smoke tests do not replace manual usability testing.",
    ])

    lines.extend(
        f"- {limitation}"
        for limitation in benchmark["limitations"]
    )

    lines.extend([
        "",
        "## 11. Reproduction Commands",
        "",
        "```powershell",
        "python -m pytest -v --junitxml="
        "data/processed/pytest_results.xml",
        "python -m scripts.audit_test_suite",
        "python -m scripts.benchmark_engine",
        "python -m scripts.generate_final_testing_report",
        "```",
        "",
        "## 12. Final Assessment",
        "",
        f"Automated testing status: **{summary['status']}**.",
        "",
        "Release readiness additionally requires manual "
        "dashboard verification and deliverable review.",
    ])

    DOCS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination = DOCS_DIR / "TESTING_REPORT.md"

    destination.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(f"Testing report generated: {destination}")


if __name__ == "__main__":

    generate_testing_report()