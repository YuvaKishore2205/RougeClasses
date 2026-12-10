"""Batch performance and student comparison analytics."""

import pandas as pd

from src.intelligence.performance import (
    calculate_performance,
    validate_performance_input,
)

from src.intelligence.batch_config import (
    DEFAULT_BATCH_CONFIG,
)


CHAPTER_KEYS = [
    "subject",
    "chapter",
]


def filter_batch_attempts(
    dataframe: pd.DataFrame,
    exam_track: str,
    batch_id: str | None = None,
    through_test_number: int | None = None,
) -> pd.DataFrame:

    if exam_track not in ("JEE", "NEET"):
        raise ValueError("Invalid exam track.")

    result = dataframe.loc[
        dataframe["exam_track"].eq(exam_track)
    ].copy()

    if batch_id is not None:

        result = result.loc[
            result["batch_id"].eq(batch_id)
        ]

    if through_test_number is not None:

        result = result.loc[
            result["test_number"].le(
                through_test_number
            )
        ]

    if result.empty:
        raise ValueError("No matching batch records.")

    validate_performance_input(result)

    return result.copy()


def build_student_comparison(
    dataframe: pd.DataFrame,
    config=DEFAULT_BATCH_CONFIG,
) -> pd.DataFrame:

    records = []

    for student_id, group in dataframe.groupby(
        "student_id",
        observed=True,
    ):

        metrics = calculate_performance(group)

        latest = group.loc[
            group["test_number"].eq(
                group["test_number"].max()
            )
        ]

        latest_metrics = calculate_performance(latest)

        records.append({
            "student_id": student_id,
            "student_name": group["student_name"].iloc[0],
            "exam_track": group["exam_track"].iloc[0],
            "batch_id": group["batch_id"].iloc[0],
            **metrics.to_dict(),
            "latest_score": latest_metrics.score,
            "latest_max_score": latest_metrics.max_score,
            "latest_accuracy": latest_metrics.accuracy,
            "latest_test_number": int(
                group["test_number"].max()
            ),
            "has_sufficient_evidence": (
                metrics.total_questions
                >= config.minimum_student_questions
                and metrics.tests_count
                >= config.minimum_student_tests
            ),
        })

    result = pd.DataFrame(records)

    if result.empty:
        return result

    result["batch_percentile"] = float("nan")

    eligible = result["has_sufficient_evidence"]

    if eligible.sum() >= 2:

        result.loc[
            eligible,
            "batch_percentile",
        ] = (
            result.loc[
                eligible,
                "score_percentage",
            ]
            .rank(method="average", pct=True)
            .mul(100)
        )

    return result.sort_values(
        ["score_percentage", "student_id"],
        ascending=[False, True],
    ).reset_index(drop=True)


def build_batch_summary(
    dataframe: pd.DataFrame,
    comparison: pd.DataFrame,
) -> dict:

    metrics = calculate_performance(dataframe)

    return {
        **metrics.to_dict(),
        "batch_count": int(
            dataframe["batch_id"].nunique()
        ),
        "mean_student_accuracy": (
            comparison["accuracy"].mean()
        ),
        "median_student_accuracy": (
            comparison["accuracy"].median()
        ),
        "mean_student_score_percentage": (
            comparison["score_percentage"].mean()
        ),
        "students_with_sufficient_evidence": int(
            comparison[
                "has_sufficient_evidence"
            ].sum()
        ),
    }


def build_batch_history(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    records = []

    for number, group in dataframe.groupby(
        "test_number",
        observed=True,
    ):

        metrics = calculate_performance(group)

        records.append({
            "test_number": int(number),
            **metrics.to_dict(),
        })

    return pd.DataFrame(records).sort_values(
        "test_number"
    ).reset_index(drop=True)


def build_student_chapter_performance(
    dataframe: pd.DataFrame,
    minimum_questions: int = 5,
) -> pd.DataFrame:

    records = []

    keys = [
        "student_id",
        "student_name",
        "subject",
        "chapter",
    ]

    for values, group in dataframe.groupby(
        keys,
        observed=True,
    ):

        metrics = calculate_performance(group)

        records.append({
            **dict(zip(keys, values)),
            **metrics.to_dict(),
            "has_sufficient_evidence": (
                metrics.total_questions
                >= minimum_questions
            ),
        })

    return pd.DataFrame(records)


def build_chapter_heatmap(
    chapter_performance: pd.DataFrame,
    metric: str = "miss_rate",
) -> pd.DataFrame:

    if metric not in ("miss_rate", "accuracy"):
        raise ValueError("Unsupported heatmap metric.")

    result = chapter_performance.copy()

    result["chapter_label"] = (
        result["subject"].astype(str)
        + " / "
        + result["chapter"].astype(str)
    )

    result.loc[
        ~result["has_sufficient_evidence"],
        metric,
    ] = float("nan")

    return result.pivot(
        index="student_id",
        columns="chapter_label",
        values=metric,
    ).sort_index()