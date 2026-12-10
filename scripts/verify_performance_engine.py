"""Verify performance intelligence across all students."""

from time import perf_counter

from src.services.student_service import (
    StudentPerformanceService,
)


def main() -> int:

    started = perf_counter()

    service = StudentPerformanceService()

    students = service.list_students()

    total_questions = 0

    total_score = 0.0

    total_correct = 0

    total_incorrect = 0

    total_skipped = 0

    total_marks_lost = 0.0

    failures = []

    print("VERIFYING PERFORMANCE INTELLIGENCE")

    for _, student in students.iterrows():

        student_id = student["student_id"]

        try:

            report = service.generate_report(
                student_id
            )

            metrics = report.overall_performance

            assert metrics.total_questions == 450

            assert metrics.tests_count == 5

            assert (
                metrics.correct
                + metrics.incorrect
                + metrics.skipped
                == metrics.total_questions
            )

            assert (
                report.time_confidence[
                    "distribution"
                ]["count"].sum()
                == metrics.total_questions
            )

            total_questions += metrics.total_questions

            total_score += metrics.score

            total_correct += metrics.correct

            total_incorrect += metrics.incorrect

            total_skipped += metrics.skipped

            total_marks_lost += metrics.marks_lost

            print(
                f"[PASS] {student_id} | "
                f"{student['exam_track']} | "
                f"{metrics.total_questions} records"
            )

        except Exception as error:

            failures.append(
                (student_id, str(error))
            )

            print(
                f"[FAIL] {student_id}: {error}"
            )

    print("\nVERIFICATION SUMMARY")

    print("Students:", len(students))

    print("Passed:", len(students) - len(failures))

    print("Failed:", len(failures))

    print("Questions:", total_questions)

    print("Correct:", total_correct)

    print("Incorrect:", total_incorrect)

    print("Skipped:", total_skipped)

    print("Total score:", total_score)

    print("Marks lost:", total_marks_lost)

    print(
        "Duration:",
        round(perf_counter() - started, 2),
        "seconds",
    )

    if failures:

        return 1

    expected = {
        "students": 50,
        "questions": 22500,
        "correct": 8947,
        "incorrect": 11892,
        "skipped": 1661,
        "score": 23896,
        "marks_lost": 66104,
    }

    actual = {
        "students": len(students),
        "questions": total_questions,
        "correct": total_correct,
        "incorrect": total_incorrect,
        "skipped": total_skipped,
        "score": total_score,
        "marks_lost": total_marks_lost,
    }

    if actual != expected:

        print("\nDataset reference verification failed.")

        print("Expected:", expected)

        print("Actual:", actual)

        return 1

    print("\nPHASE 4 VERIFICATION PASSED")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())