
"""Core assessment performance analytics."""

import numpy as np
import pandas as pd

from src.intelligence.performance_models import (
    PerformanceError,
    PerformanceMetrics,
)


REQUIRED_COLUMNS = (
    "attempt_uid",
    "student_id",
    "test_id",
    "is_correct",
    "is_incorrect",
    "is_skipped",
    "is_attempted",
    "marks_awarded",
    "max_marks",
    "time_taken_seconds",
    "time_ratio",
)


def safe_percentage(
    numerator: float,
    denominator: float,
) -> float | None:

    if denominator == 0:
        return None

    return float(numerator / denominator * 100)


def safe_mean(series: pd.Series) -> float | None:

    values = series.dropna()

    if values.empty:
        return None

    return float(values.mean())


def safe_median(series: pd.Series) -> float | None:

    values = series.dropna()

    if values.empty:
        return None

    return float(values.median())


def validate_performance_input(
    dataframe: pd.DataFrame,
) -> None:

    missing = set(REQUIRED_COLUMNS) - set(
        dataframe.columns
    )

    if missing:
        raise PerformanceError(
            f"Missing performance columns: {sorted(missing)}"
        )

    if not dataframe.columns.is_unique:
        raise PerformanceError(
            "Duplicate column names."
        )

    required = [
        column for column in REQUIRED_COLUMNS
        if column != "time_ratio"
    ]

    if dataframe[required].isna().any().any():
        raise PerformanceError(
            "Required performance values are missing."
        )

    if not dataframe["attempt_uid"].is_unique:
        raise PerformanceError(
            "Duplicate internal attempt identifiers."
        )

    for column in (
        "attempt_uid",
        "student_id",
        "test_id",
    ):

        if dataframe[column].astype(
            "string"
        ).str.strip().eq("").any():

            raise PerformanceError(
                f"Empty identifier: {column}"
            )

    flag_columns = [
        "is_correct",
        "is_incorrect",
        "is_skipped",
        "is_attempted",
    ]

    for column in flag_columns:

        if not pd.api.types.is_bool_dtype(
            dataframe[column]
        ):

            raise PerformanceError(
                f"Expected Boolean column: {column}"
            )

    outcomes = (
        dataframe["is_correct"].astype(int)
        + dataframe["is_incorrect"].astype(int)
        + dataframe["is_skipped"].astype(int)
    )

    if not outcomes.eq(1).all():
        raise PerformanceError(
            "Response indicators are inconsistent."
        )

    if not dataframe["is_attempted"].eq(
        ~dataframe["is_skipped"]
    ).all():

        raise PerformanceError(
            "Attempt indicators are inconsistent."
        )

    numeric_columns = (
        "marks_awarded",
        "max_marks",
        "time_taken_seconds",
        "time_ratio",
    )

    for column in numeric_columns:

        if not pd.api.types.is_numeric_dtype(
            dataframe[column]
        ):

            raise PerformanceError(
                f"Expected numeric column: {column}"
            )

        values = dataframe[column].dropna()

        if not np.isfinite(
            values.to_numpy(dtype=float)
        ).all():

            raise PerformanceError(
                f"Invalid numeric values: {column}"
            )

    if dataframe["max_marks"].le(0).any():
        raise PerformanceError(
            "Maximum marks must be positive."
        )

    if dataframe["time_taken_seconds"].lt(0).any():
        raise PerformanceError(
            "Response time cannot be negative."
        )

    if dataframe["time_ratio"].dropna().lt(0).any():
        raise PerformanceError(
            "Time ratio cannot be negative."
        )

    if dataframe["marks_awarded"].gt(
        dataframe["max_marks"]
    ).any():

        raise PerformanceError(
            "Awarded marks exceed maximum marks."
        )


def _calculate_metrics(
    dataframe: pd.DataFrame,
) -> PerformanceMetrics:
    """Calculate metrics for previously validated data."""

    total = len(dataframe)

    correct = int(dataframe["is_correct"].sum())

    incorrect = int(dataframe["is_incorrect"].sum())

    skipped = int(dataframe["is_skipped"].sum())

    attempted = int(dataframe["is_attempted"].sum())

    score = float(dataframe["marks_awarded"].sum())

    max_score = float(dataframe["max_marks"].sum())

    attempted_rows = dataframe.loc[
        dataframe["is_attempted"]
    ]

    correct_rows = dataframe.loc[
        dataframe["is_correct"]
    ]

    incorrect_rows = dataframe.loc[
        dataframe["is_incorrect"]
    ]

    return PerformanceMetrics(

        total_questions=total,

        attempted=attempted,

        correct=correct,

        incorrect=incorrect,

        skipped=skipped,

        score=score,

        max_score=max_score,

        marks_lost=max_score - score,

        accuracy=safe_percentage(
            correct, attempted
        ),

        attempt_rate=safe_percentage(
            attempted, total
        ),

        skip_rate=safe_percentage(
            skipped, total
        ),

        error_rate=safe_percentage(
            incorrect, attempted
        ),

        miss_rate=safe_percentage(
            incorrect + skipped, total
        ),

        score_percentage=safe_percentage(
            score, max_score
        ),

        total_time_seconds=float(
            dataframe["time_taken_seconds"].sum()
        ),

        attempted_time_seconds=float(
            attempted_rows["time_taken_seconds"].sum()
        ),

        average_attempt_time=safe_mean(
            attempted_rows["time_taken_seconds"]
        ),

        average_correct_time=safe_mean(
            correct_rows["time_taken_seconds"]
        ),

        average_incorrect_time=safe_mean(
            incorrect_rows["time_taken_seconds"]
        ),

        mean_time_ratio=safe_mean(
            attempted_rows["time_ratio"]
        ),

        median_time_ratio=safe_median(
            attempted_rows["time_ratio"]
        ),

        tests_count=int(
            dataframe["test_id"].nunique()
        ),

        students_count=int(
            dataframe["student_id"].nunique()
        ),
    )


def calculate_performance(
    dataframe: pd.DataFrame,
) -> PerformanceMetrics:
    """Calculate performance metrics for assessment records."""

    validate_performance_input(dataframe)

    return _calculate_metrics(dataframe)


def filter_attempts(
    dataframe: pd.DataFrame,
    student_id: str | None = None,
    exam_track: str | None = None,
    batch_id: str | None = None,
    test_id: str | None = None,
    subject: str | None = None,
    chapter: str | None = None,
    topic: str | None = None,
    difficulty: str | None = None,
    through_test_number: int | None = None,
) -> pd.DataFrame:
    """Filter assessment records without changing source data."""

    filters = {
        "student_id": student_id,
        "exam_track": exam_track,
        "batch_id": batch_id,
        "test_id": test_id,
        "subject": subject,
        "chapter": chapter,
        "topic": topic,
        "difficulty": difficulty,
    }

    mask = pd.Series(
        True,
        index=dataframe.index,
        dtype=bool,
    )

    for column, value in filters.items():

        if value is None:
            continue

        if column not in dataframe.columns:
            raise PerformanceError(
                f"Missing filter column: {column}"
            )

        mask &= dataframe[column].eq(
            value
        ).fillna(False)

    if through_test_number is not None:

        if through_test_number < 1:
            raise PerformanceError(
                "Test number must be positive."
            )

        if "test_number" not in dataframe.columns:
            raise PerformanceError(
                "Missing test_number column."
            )

        mask &= dataframe["test_number"].le(
            through_test_number
        ).fillna(False)

    return dataframe.loc[mask].copy()


def get_student_attempts(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
) -> pd.DataFrame:

    result = filter_attempts(
        dataframe,
        student_id=student_id,
        through_test_number=through_test_number,
    )

    if result.empty:
        raise PerformanceError(
            f"No assessment records for student: {student_id}"
        )

    return result


def calculate_student_performance(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
) -> PerformanceMetrics:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    return calculate_performance(attempts)


def calculate_test_performance(
    dataframe: pd.DataFrame,
    test_id: str,
) -> PerformanceMetrics:

    attempts = filter_attempts(
        dataframe,
        test_id=test_id,
    )

    if attempts.empty:
        raise PerformanceError(
            f"Assessment not found: {test_id}"
        )

    return calculate_performance(attempts)


def calculate_latest_performance(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
) -> PerformanceMetrics:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    if "test_number" not in attempts.columns:
        raise PerformanceError(
            "Missing assessment sequence."
        )

    latest_number = attempts["test_number"].max()

    latest = attempts.loc[
        attempts["test_number"].eq(latest_number)
    ]

    if latest["test_id"].nunique() != 1:
        raise PerformanceError(
            "Ambiguous latest assessment."
        )

    return calculate_performance(latest)
