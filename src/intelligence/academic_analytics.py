
"""Hierarchical academic performance analytics."""

from dataclasses import fields

import pandas as pd

from src.intelligence.performance import (
    _calculate_metrics,
    validate_performance_input,
    get_student_attempts,
    filter_attempts,
)

from src.intelligence.performance_models import (
    PerformanceError,
    PerformanceMetrics,
)

from src.intelligence.performance_config import (
    ACADEMIC_GROUPS,
    DEFAULT_PERFORMANCE_CONFIG,
    PerformanceConfig,
)


METRIC_COLUMNS = [
    field.name
    for field in fields(PerformanceMetrics)
]


EVIDENCE_COLUMNS = [
    "has_sufficient_evidence",
    "evidence_status",
]


def validate_grouping_columns(
    dataframe: pd.DataFrame,
    group_columns: list[str],
) -> None:

    if not group_columns:
        raise PerformanceError(
            "At least one grouping column is required."
        )

    if len(set(group_columns)) != len(group_columns):
        raise PerformanceError(
            "Duplicate grouping columns."
        )

    missing = set(group_columns) - set(
        dataframe.columns
    )

    if missing:
        raise PerformanceError(
            f"Missing grouping columns: {sorted(missing)}"
        )

    if dataframe[group_columns].isna().any().any():
        raise PerformanceError(
            "Missing academic grouping values."
        )

    for column in group_columns:

        if dataframe[column].astype(
            "string"
        ).str.strip().eq("").any():

            raise PerformanceError(
                f"Empty grouping value: {column}"
            )


def calculate_grouped_performance(
    dataframe: pd.DataFrame,
    group_columns: list[str],
) -> pd.DataFrame:
    """Calculate performance metrics for academic groups."""

    validate_performance_input(dataframe)

    validate_grouping_columns(
        dataframe,
        group_columns,
    )

    records = []

    grouping = (
        group_columns[0]
        if len(group_columns) == 1
        else group_columns
    )

    for keys, group in dataframe.groupby(
        grouping,
        observed=True,
        sort=True,
    ):

        if not isinstance(keys, tuple):
            keys = (keys,)

        record = dict(
            zip(group_columns, keys)
        )

        metrics = _calculate_metrics(group)

        record.update(metrics.to_dict())

        records.append(record)

    return pd.DataFrame(
        records,
        columns=[
            *group_columns,
            *METRIC_COLUMNS,
        ],
    )


def add_evidence_indicators(
    dataframe: pd.DataFrame,
    minimum_questions: int,
    config: PerformanceConfig = DEFAULT_PERFORMANCE_CONFIG,
) -> pd.DataFrame:
    """Identify groups with minimum analytical support."""

    result = dataframe.copy()

    sufficient = (
        result["total_questions"].ge(
            minimum_questions
        )
        & result["attempted"].ge(
            config.minimum_attempted_questions
        )
        & result["tests_count"].ge(
            config.minimum_evidence_tests
        )
    )

    result["has_sufficient_evidence"] = (
        sufficient.astype("boolean")
    )

    result["evidence_status"] = (
        sufficient.map({
            True: "sufficient",
            False: "insufficient_evidence",
        }).astype("string")
    )

    return result


def academic_performance(
    dataframe: pd.DataFrame,
    level: str,
    config: PerformanceConfig = DEFAULT_PERFORMANCE_CONFIG,
) -> pd.DataFrame:

    if level not in ACADEMIC_GROUPS:
        raise PerformanceError(
            f"Unsupported academic level: {level}"
        )

    group_columns = list(
        ACADEMIC_GROUPS[level]
    )

    minimum_questions = {
        "subject": config.minimum_subject_questions,
        "chapter": config.minimum_chapter_questions,
        "topic": config.minimum_topic_questions,
        "difficulty": config.minimum_topic_questions,
    }[level]

    result = calculate_grouped_performance(
        dataframe,
        group_columns,
    )

    result = add_evidence_indicators(
        result,
        minimum_questions,
        config,
    )

    return result.sort_values(
        group_columns,
        kind="stable",
    ).reset_index(drop=True)


def subject_performance(
    dataframe: pd.DataFrame,
    config: PerformanceConfig = DEFAULT_PERFORMANCE_CONFIG,
) -> pd.DataFrame:

    return academic_performance(
        dataframe, "subject", config
    )


def chapter_performance(
    dataframe: pd.DataFrame,
    config: PerformanceConfig = DEFAULT_PERFORMANCE_CONFIG,
) -> pd.DataFrame:

    return academic_performance(
        dataframe, "chapter", config
    )


def topic_performance(
    dataframe: pd.DataFrame,
    config: PerformanceConfig = DEFAULT_PERFORMANCE_CONFIG,
) -> pd.DataFrame:

    return academic_performance(
        dataframe, "topic", config
    )


def difficulty_performance(
    dataframe: pd.DataFrame,
    config: PerformanceConfig = DEFAULT_PERFORMANCE_CONFIG,
) -> pd.DataFrame:

    return academic_performance(
        dataframe, "difficulty", config
    )


def student_academic_breakdown(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: PerformanceConfig = DEFAULT_PERFORMANCE_CONFIG,
) -> dict[str, pd.DataFrame]:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    return {
        "subjects": subject_performance(
            attempts, config
        ),

        "chapters": chapter_performance(
            attempts, config
        ),

        "topics": topic_performance(
            attempts, config
        ),

        "difficulty": difficulty_performance(
            attempts, config
        ),
    }


def get_chapter_topics(
    dataframe: pd.DataFrame,
    student_id: str,
    subject: str,
    chapter: str,
    through_test_number: int | None = None,
    config: PerformanceConfig = DEFAULT_PERFORMANCE_CONFIG,
) -> pd.DataFrame:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    filtered = filter_attempts(
        attempts,
        subject=subject,
        chapter=chapter,
    )

    return topic_performance(
        filtered,
        config,
    )


def sort_by_performance(
    dataframe: pd.DataFrame,
    metric: str = "accuracy",
    ascending: bool = True,
    sufficient_only: bool = False,
) -> pd.DataFrame:

    allowed_metrics = {
        "accuracy",
        "miss_rate",
        "score_percentage",
        "marks_lost",
        "attempt_rate",
        "skip_rate",
        "mean_time_ratio",
    }

    if metric not in allowed_metrics:
        raise PerformanceError(
            f"Unsupported ranking metric: {metric}"
        )

    if metric not in dataframe.columns:
        raise PerformanceError(
            f"Missing ranking metric: {metric}"
        )

    result = dataframe.copy()

    if sufficient_only:

        if "has_sufficient_evidence" not in result.columns:
            raise PerformanceError(
                "Missing evidence indicators."
            )

        result = result.loc[
            result["has_sufficient_evidence"]
        ]

    return result.sort_values(
        metric,
        ascending=ascending,
        na_position="last",
        kind="stable",
    ).reset_index(drop=True)


def verify_group_conservation(
    original: pd.DataFrame,
    grouped: pd.DataFrame,
) -> None:
    """Ensure grouped analytics preserve additive totals."""

    expected = _calculate_metrics(original)

    columns = (
        "total_questions",
        "attempted",
        "correct",
        "incorrect",
        "skipped",
        "score",
        "max_score",
        "marks_lost",
    )

    for column in columns:

        actual = float(grouped[column].sum())

        reference = float(
            getattr(expected, column)
        )

        if abs(actual - reference) > 1e-8:

            raise PerformanceError(
                f"Group conservation failed: {column}"
            )
