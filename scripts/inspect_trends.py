
"""Inspect student assessment trends."""

import pandas as pd

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.trend_analysis import (
    student_trend_analysis,
)


def main() -> int:

    dataframe = load_processed_attempts()

    for track in ("JEE", "NEET"):

        student_id = sorted(
            dataframe.loc[
                dataframe["exam_track"].eq(track),
                "student_id",
            ].unique()
        )[0]

        result = student_trend_analysis(
            dataframe,
            student_id,
        )

        print("\n" + "=" * 80)

        print(f"{track} TREND ANALYSIS | {student_id}")

        print("\nASSESSMENT HISTORY")

        columns = [
            "test_number",
            "test_date",
            "score",
            "score_percentage",
            "accuracy",
            "attempt_rate",
            "miss_rate",
        ]

        print(
            result["history"][columns]
            .round(2)
            .to_string(index=False)
        )

        print("\nOVERALL TRENDS")

        trends = pd.DataFrame([
            trend.to_dict()
            for trend in result["trends"].values()
        ])

        columns = [
            "metric",
            "first_value",
            "latest_value",
            "absolute_change",
            "slope_per_test",
            "direction",
            "consistency",
        ]

        print(
            trends[columns]
            .round(2)
            .to_string(index=False)
        )

        print("\nSUBJECT TRENDS")

        print(
            result["subject_trends"][
                ["subject", *columns]
            ].round(2).to_string(index=False)
        )

        print(
            "\nAssessments analyzed:",
            result["tests_analyzed"],
        )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
