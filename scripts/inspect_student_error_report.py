
"""Inspect integrated student Error DNA reports."""

import json

from src.services.student_service import (
    StudentPerformanceService,
)


def main() -> int:

    service = StudentPerformanceService()

    for track in ("JEE", "NEET"):

        students = service.list_students(
            exam_track=track
        )

        student_id = students.iloc[0]["student_id"]

        report = service.generate_report(
            student_id
        )

        print("\n" + "=" * 70)

        print(track, "STUDENT INTELLIGENCE REPORT")

        print(
            json.dumps(
                report.summary(),
                indent=2,
                allow_nan=False,
            )
        )

        print("\nERROR DNA DISTRIBUTION")

        print(
            report.error_dna["distribution"][
                [
                    "label",
                    "count",
                    "percentage_of_errors",
                ]
            ].round(2).to_string(index=False)
        )

        print("\nERROR HOTSPOTS")

        print(
            report.error_dna["hotspots"]
            .round(2)
            .to_string(index=False)
        )

        historical = service.generate_report(
            student_id,
            through_test_number=3,
        )

        print("\nHISTORICAL VERIFICATION")

        print(
            "Full report questions:",
            report.error_dna["summary"]["total_questions"],
        )

        print(
            "Historical report questions:",
            historical.error_dna["summary"]["total_questions"],
        )

        assert (
            historical.error_dna[
                "classified_attempts"
            ]["test_number"].max() == 3
        )

        assert (
            report.error_dna["summary"]["total_errors"]
            == report.overall_performance.incorrect
            + report.overall_performance.skipped
        )

    print("\nSTUDENT ERROR DNA INTEGRATION PASSED")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
