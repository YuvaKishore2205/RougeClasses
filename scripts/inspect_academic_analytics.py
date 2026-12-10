
"""Inspect subject, chapter and topic analytics."""

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.performance import (
    get_student_attempts,
)

from src.intelligence.academic_analytics import (
    student_academic_breakdown,
    sort_by_performance,
    verify_group_conservation,
)


DISPLAY_METRICS = [
    "total_questions",
    "attempted",
    "correct",
    "incorrect",
    "skipped",
    "score",
    "accuracy",
    "miss_rate",
    "evidence_status",
]


def main() -> int:

    dataframe = load_processed_attempts()

    for track in ("JEE", "NEET"):

        students = dataframe.loc[
            dataframe["exam_track"].eq(track),
            "student_id",
        ].unique()

        student_id = sorted(students)[0]

        attempts = get_student_attempts(
            dataframe,
            student_id,
        )

        breakdown = student_academic_breakdown(
            dataframe,
            student_id,
        )

        print("\n" + "=" * 80)

        print(
            f"{track} ACADEMIC ANALYTICS | {student_id}"
        )

        print("=" * 80)

        subjects = breakdown["subjects"]

        print("\nSUBJECT PERFORMANCE")

        print(
            subjects[
                ["subject", *DISPLAY_METRICS]
            ].round(2).to_string(index=False)
        )

        chapters = sort_by_performance(
            breakdown["chapters"],
            metric="miss_rate",
            ascending=False,
        )

        print("\nCHAPTER PERFORMANCE")

        print(
            chapters[
                [
                    "subject",
                    "chapter",
                    *DISPLAY_METRICS,
                ]
            ].round(2).to_string(index=False)
        )

        topics = sort_by_performance(
            breakdown["topics"],
            metric="miss_rate",
            ascending=False,
            sufficient_only=True,
        )

        print("\nTOP 10 TOPICS BY MISS RATE")

        print(
            topics[
                [
                    "subject",
                    "chapter",
                    "topic",
                    *DISPLAY_METRICS,
                ]
            ].head(10).round(2).to_string(index=False)
        )

        print("\nDIFFICULTY PERFORMANCE")

        print(
            breakdown["difficulty"][
                [
                    "difficulty",
                    *DISPLAY_METRICS,
                ]
            ].round(2).to_string(index=False)
        )

        print("\nGROUP CONSERVATION")

        for name, grouped in breakdown.items():

            verify_group_conservation(
                attempts,
                grouped,
            )

            print(
                f"{name}: PASS | "
                f"{len(grouped)} groups | "
                f"{grouped['total_questions'].sum()} records"
            )

    print("\nAcademic analytics inspection completed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
