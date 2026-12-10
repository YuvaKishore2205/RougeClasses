"""Inspect the unified student intelligence service."""

import json

from src.services.student_service import (
    StudentPerformanceService,
)


def main() -> int:

    service = StudentPerformanceService()

    students = service.list_students()

    print("Total students:", len(students))

    for track in ("JEE", "NEET"):

        track_students = service.list_students(
            exam_track=track
        )

        student_id = track_students.iloc[0][
            "student_id"
        ]

        report = service.generate_report(
            student_id
        )

        print("\n" + "=" * 80)

        print(f"{track} STUDENT REPORT")

        print(
            json.dumps(
                report.summary(),
                indent=2,
                allow_nan=False,
            )
        )

        print("\nASSESSMENT HISTORY")

        print(
            report.assessment_history[
                [
                    "test_number",
                    "score",
                    "accuracy",
                    "miss_rate",
                ]
            ].round(2).to_string(index=False)
        )

        print("\nTOP LEARNING GAPS")

        weaknesses = report.diagnostics[
            "topics"
        ]["weaknesses"]

        print(
            weaknesses[
                [
                    "subject",
                    "chapter",
                    "topic",
                    "accuracy",
                    "priority_score",
                ]
            ].round(2).to_string(index=False)
        )

        print("\nTIME-CONFIDENCE DISTRIBUTION")

        print(
            report.time_confidence["distribution"][
                [
                    "quadrant",
                    "count",
                    "percentage_of_questions",
                ]
            ].round(2).to_string(index=False)
        )

        historical = service.generate_report(
            student_id,
            through_test_number=3,
        )

        print("\nHISTORICAL CUTOFF VERIFICATION")

        print(
            "Full report:",
            report.overall_performance.total_questions,
        )

        print(
            "Historical report:",
            historical.overall_performance.total_questions,
        )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())