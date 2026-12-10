"""Inspect complete student intelligence reports."""

import json
from time import perf_counter

from src.data.quality_report import make_json_safe

from src.services.intelligence_service import (
    StudentIntelligenceService,
)


def main():

    service = StudentIntelligenceService()

    for track in ("JEE", "NEET"):

        students = service.list_students(
            exam_track=track
        )

        student_id = students.iloc[0]["student_id"]

        start = perf_counter()

        report = service.generate_report(student_id)

        duration = perf_counter() - start

        print("\n" + "=" * 60)

        print("EXAM TRACK:", track)
        print("STUDENT:", student_id)
        print("ASSESSMENT CUTOFF:", report.through_test_number)

        print("\nPERFORMANCE")

        print(
            report.performance.overall_performance.to_dict()
        )

        print("\nERROR DNA")

        print(
            report.error_dna["error_category"]
            .value_counts()
            .to_string()
        )

        print("\nREADINESS")

        print(
            report.readiness["current"].readiness_score
        )

        print("\nLEARNING PRIORITIES")

        print(
            report.learning_priorities[
                ["priority_rank", "subject", "topic"]
            ].to_string(index=False)
        )

        print("\nRECOMMENDATIONS")

        for item in report.recommendations:
            print("-", item.topic, ":", item.title)

        print("\nSTUDY PLAN")

        print("Status:", report.study_plan.status)

        print(
            "Active study minutes:",
            report.study_plan.total_study_minutes,
        )

        print("\nExecution time:", round(duration, 3), "seconds")

        json.dumps(
            make_json_safe(report.summary()),
            allow_nan=False,
        )

        assert len(report.error_dna) == 450

        assert report.through_test_number == 5

        assert len(report.recommendations) <= 3

        assert (
            len(report.learning_priorities)
            == len(report.recommendations)
        )

    print("\nUNIFIED INTELLIGENCE VERIFICATION PASSED")


if __name__ == "__main__":
    main()