"""Inspect Time-Confidence intelligence."""

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.time_confidence import (
    classify_time_confidence,
    summarize_quadrants,
    student_time_confidence_analysis,
)


def main() -> int:

    dataframe = load_processed_attempts()

    classified = classify_time_confidence(
        dataframe
    )

    print("\nOVERALL TIME-CONFIDENCE DISTRIBUTION")

    summary = summarize_quadrants(classified)

    columns = [
        "quadrant",
        "count",
        "percentage_of_questions",
        "percentage_of_timed_attempts",
        "marks_lost",
    ]

    print(
        summary[columns]
        .round(2)
        .to_string(index=False)
    )

    for track in ("JEE", "NEET"):

        student_id = sorted(
            dataframe.loc[
                dataframe["exam_track"].eq(track),
                "student_id",
            ].unique()
        )[0]

        result = student_time_confidence_analysis(
            dataframe,
            student_id,
        )

        print(f"\n{track} STUDENT: {student_id}")

        print(
            result["distribution"][columns]
            .round(2)
            .to_string(index=False)
        )

        print("\nTIMING INDICATORS")

        for key, value in result["indicators"].items():

            print(f"{key}: {value}")

        print("\nSUBJECT TIMING ANALYTICS")

        print(
            result["by_subject"]
            .round(2)
            .to_string(index=False)
        )

    print("\nTotal classified:", len(classified))

    return 0


if __name__ == "__main__":

    raise SystemExit(main())