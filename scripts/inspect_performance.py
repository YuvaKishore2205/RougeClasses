
"""Inspect core performance intelligence."""

import json

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.performance import (
    calculate_performance,
    calculate_student_performance,
    calculate_latest_performance,
    filter_attempts,
)


def print_metrics(title, metrics):

    print(f"\n{title}")
    print("-" * 60)

    print(
        json.dumps(
            metrics.to_dict(),
            indent=2,
            allow_nan=False,
        )
    )


def main() -> int:

    dataframe = load_processed_attempts()

    print_metrics(
        "OVERALL DATASET PERFORMANCE",
        calculate_performance(dataframe),
    )

    for track in ("JEE", "NEET"):

        subset = filter_attempts(
            dataframe,
            exam_track=track,
        )

        print_metrics(
            f"{track} PERFORMANCE",
            calculate_performance(subset),
        )

        student_id = sorted(
            subset["student_id"].unique()
        )[0]

        print_metrics(
            f"{track} STUDENT: {student_id}",
            calculate_student_performance(
                dataframe,
                student_id,
            ),
        )

        print_metrics(
            f"{student_id} LATEST ASSESSMENT",
            calculate_latest_performance(
                dataframe,
                student_id,
            ),
        )

    print("\nPerformance inspection completed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
