"""Summarize automated test execution results."""

import json
import xml.etree.ElementTree as ET

from src.config import PROCESSED_DATA_DIR


def audit_test_suite():

    source = PROCESSED_DATA_DIR / "pytest_results.xml"

    if not source.exists():

        raise FileNotFoundError(
            "Run pytest with --junitxml first."
        )

    root = ET.parse(source).getroot()

    cases = root.findall(".//testcase")

    summary = {
        "total_tests": len(cases),
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "total_test_seconds": 0.0,
    }

    modules = {}

    unsuccessful = []

    for case in cases:

        module = case.get("classname", "unknown")
        name = case.get("name", "unknown")
        duration = float(case.get("time", 0))

        summary["total_test_seconds"] += duration

        if case.find("error") is not None:

            status = "errors"

        elif case.find("failure") is not None:

            status = "failed"

        elif case.find("skipped") is not None:

            status = "skipped"

        else:

            status = "passed"

        summary[status] += 1

        if module not in modules:

            modules[module] = {
                "passed": 0,
                "failed": 0,
                "errors": 0,
                "skipped": 0,
            }

        modules[module][status] += 1

        if status in ("failed", "errors"):

            unsuccessful.append({
                "module": module,
                "test": name,
                "status": status,
            })

    executed = (
        summary["total_tests"]
        - summary["skipped"]
    )

    summary["pass_rate"] = (
        round(summary["passed"] / executed * 100, 2)
        if executed
        else None
    )

    summary["total_test_seconds"] = round(
        summary["total_test_seconds"],
        2,
    )

    summary["status"] = (
        "PASSED"
        if executed
        and not summary["failed"]
        and not summary["errors"]
        and not summary["skipped"]
        else "REVIEW_REQUIRED"
    )

    report = {
        "summary": summary,
        "modules": modules,
        "unsuccessful_tests": unsuccessful,
    }

    destination = (
        PROCESSED_DATA_DIR
        / "test_audit_report.json"
    )

    destination.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print(json.dumps(summary, indent=2))

    print(f"\nReport saved: {destination}")

    return report


if __name__ == "__main__":

    report = audit_test_suite()

    if report["summary"]["status"] != "PASSED":
        raise SystemExit(1)