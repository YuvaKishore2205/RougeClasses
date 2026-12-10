"""Verify intelligence reports across the complete dataset."""

import json
from time import perf_counter

from src.data.quality_report import (
    make_json_safe,
    save_json_report,
)

from src.config import PROCESSED_DATA_DIR

from src.services.intelligence_service import (
    StudentIntelligenceService,
)


def main() -> int:

    service = StudentIntelligenceService()

    students = service.list_students()

    results = []
    failures = []

    total_questions = 0
    total_correct = 0
    total_incorrect = 0
    total_skipped = 0
    total_score = 0.0

    started = perf_counter()

    for index, student in enumerate(
        students.itertuples(index=False),
        start=1,
    ):

        student_id = student.student_id

        start = perf_counter()

        try:

            report = service.generate_report(student_id)

            metrics = report.performance.overall_performance

            readiness = report.readiness[
                "current"
            ].readiness_score

            assert metrics.total_questions == 450

            assert metrics.tests_count == 5

            assert len(report.error_dna) == 450

            assert report.error_dna["attempt_uid"].is_unique

            assert (
                metrics.correct
                + metrics.incorrect
                + metrics.skipped
                == metrics.total_questions
            )

            assert readiness is not None

            assert 0 <= readiness <= 100

            assert len(report.recommendations) <= 3

            assert (
                len(report.learning_priorities)
                == len(report.recommendations)
            )

            expected_minutes = (
                360 if report.recommendations else 0
            )

            assert (
                report.study_plan.total_study_minutes
                == expected_minutes
            )

            json.dumps(
                make_json_safe(report.summary()),
                allow_nan=False,
            )

            total_questions += metrics.total_questions
            total_correct += metrics.correct
            total_incorrect += metrics.incorrect
            total_skipped += metrics.skipped
            total_score += metrics.score

            duration = round(
                perf_counter() - start,
                3,
            )

            results.append({
                "student_id": student_id,
                "exam_track": student.exam_track,
                "status": "PASSED",
                "readiness": readiness,
                "recommendation_count": len(
                    report.recommendations
                ),
                "execution_seconds": duration,
            })

            print(
                f"[{index}/{len(students)}] "
                f"{student_id} PASSED ({duration}s)"
            )

        except Exception as error:

            failures.append({
                "student_id": student_id,
                "error": str(error),
                "error_type": type(error).__name__,
            })

            print(
                f"[{index}/{len(students)}] "
                f"{student_id} FAILED: {error}"
            )

    actual = {
        "students": len(results),
        "questions": total_questions,
        "correct": total_correct,
        "incorrect": total_incorrect,
        "skipped": total_skipped,
        "score": total_score,
    }

    expected = {
        "students": 50,
        "questions": 22500,
        "correct": 8947,
        "incorrect": 11892,
        "skipped": 1661,
        "score": 23896,
    }

    aggregate_match = actual == expected

    duration = round(
        perf_counter() - started,
        3,
    )

    passed = not failures and aggregate_match

    verification = {
        "status": "PASSED" if passed else "FAILED",
        "students_verified": len(results),
        "failed_students": len(failures),
        "aggregate_match": aggregate_match,
        "actual": actual,
        "expected": expected,
        "total_execution_seconds": duration,
        "results": results,
        "failures": failures,
    }

    destination = (
        PROCESSED_DATA_DIR
        / "intelligence_verification.json"
    )

    save_json_report(
        verification,
        destination,
    )

    print("\n" + "=" * 60)

    print("INTELLIGENCE ENGINE VERIFICATION")

    print("Students passed:", len(results))
    print("Students failed:", len(failures))
    print("Aggregate match:", aggregate_match)
    print("Total execution time:", duration, "seconds")

    print("\nActual:", actual)
    print("Expected:", expected)

    print("\nReport saved:", destination)

    print("\nFINAL STATUS:", verification["status"])

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())