
"""Assessment progression and trend intelligence."""

import numpy as np
import pandas as pd

from src.intelligence.academic_analytics import (
    calculate_grouped_performance,
)

from src.intelligence.performance import (
    get_student_attempts,
)

from src.intelligence.performance_models import (
    PerformanceError,
)

from src.intelligence.trend_config import (
    DEFAULT_TREND_CONFIG,
    TrendConfig,
)

from src.intelligence.trend_models import MetricTrend


TREND_METRICS = (
    "score_percentage",
    "accuracy",
    "attempt_rate",
    "miss_rate",
)


def build_assessment_history(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
) -> pd.DataFrame:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    history = calculate_grouped_performance(
        attempts,
        [
            "test_id",
            "test_number",
            "test_date",
        ],
    )

    if history["test_number"].duplicated().any():

        raise PerformanceError(
            "Ambiguous assessment sequence."
        )

    history = history.sort_values(
        "test_number",
        kind="stable",
    ).reset_index(drop=True)

    if not history["test_date"].is_monotonic_increasing:

        raise PerformanceError(
            "Assessment dates are out of order."
        )

    for metric in TREND_METRICS:

        history[f"{metric}_change"] = (
            history[metric].diff()
        )

    return history


def classify_direction(
    slope: float | None,
    observations: int,
    config: TrendConfig = DEFAULT_TREND_CONFIG,
) -> str:

    if observations < config.minimum_tests or slope is None:

        return "insufficient_evidence"

    if slope >= config.improvement_slope_threshold:

        return "improving"

    if slope <= config.decline_slope_threshold:

        return "declining"

    return "stable"


def classify_consistency(
    standard_deviation: float | None,
    observations: int,
    config: TrendConfig = DEFAULT_TREND_CONFIG,
) -> str:

    if (
        observations < config.minimum_tests
        or standard_deviation is None
    ):

        return "insufficient_evidence"

    if (
        standard_deviation
        <= config.stable_variability_threshold
    ):

        return "low_variability"

    if (
        standard_deviation
        >= config.high_variability_threshold
    ):

        return "high_variability"

    return "moderate_variability"


def calculate_metric_trend(
    history: pd.DataFrame,
    metric: str,
    config: TrendConfig = DEFAULT_TREND_CONFIG,
) -> MetricTrend:

    if metric not in TREND_METRICS:

        raise PerformanceError(
            f"Unsupported trend metric: {metric}"
        )

    required = {"test_number", metric}

    if not required.issubset(history.columns):

        raise PerformanceError(
            "Missing trend analysis columns."
        )

    if history["test_number"].isna().any():

        raise PerformanceError(
            "Missing assessment sequence."
        )

    if history["test_number"].duplicated().any():

        raise PerformanceError(
            "Duplicate assessment sequence."
        )

    ordered = history.sort_values(
        "test_number"
    ).reset_index(drop=True)

    values = pd.to_numeric(
        ordered[metric],
        errors="raise",
    )

    valid = values.notna()

    x = ordered.loc[
        valid, "test_number"
    ].to_numpy(dtype=float)

    y = values.loc[valid].to_numpy(dtype=float)

    if not np.isfinite(y).all():

        raise PerformanceError(
            "Non-finite trend metric."
        )

    if (
        not np.isfinite(x).all()
        or (x < 1).any()
        or (x != np.floor(x)).any()
    ):

        raise PerformanceError(
            "Invalid assessment sequence."
        )

    count = len(y)

    first = None
    latest = None
    best = None
    worst = None
    mean = None
    change = None
    recent_change = None
    slope = None
    deviation = None
    recent_mean = None
    previous_mean = None
    recent_mean_change = None

    # Preserve actual first and latest assessment semantics.

    if not values.empty:

        if pd.notna(values.iloc[0]):
            first = float(values.iloc[0])

        if pd.notna(values.iloc[-1]):
            latest = float(values.iloc[-1])

    if first is not None and latest is not None:

        change = latest - first

    if count:

        best = float(y.max())
        worst = float(y.min())
        mean = float(y.mean())

        if metric == "miss_rate":
            best, worst = worst, best

    if count >= 2:

        slope = float(
            np.polyfit(x, y, 1)[0]
        )

        deviation = float(
            np.std(y, ddof=0)
        )

    if (
        len(values) >= 2
        and pd.notna(values.iloc[-1])
        and pd.notna(values.iloc[-2])
    ):

        recent_change = float(
            values.iloc[-1] - values.iloc[-2]
        )

    window = config.recent_window

    recent_values = values.iloc[-window:]

    if (
        len(recent_values) == window
        and recent_values.notna().all()
    ):

        recent_mean = float(
            recent_values.mean()
        )

    previous_values = values.iloc[
        -(2 * window):-window
    ]

    if (
        len(previous_values) == window
        and previous_values.notna().all()
    ):

        previous_mean = float(
            previous_values.mean()
        )

    if (
        recent_mean is not None
        and previous_mean is not None
    ):

        recent_mean_change = (
            recent_mean - previous_mean
        )

    # Lower miss rate represents improvement.

    directional_slope = slope

    if metric == "miss_rate" and slope is not None:

        directional_slope = -slope

    direction = classify_direction(
        directional_slope,
        count,
        config,
    )

    consistency = classify_consistency(
        deviation,
        count,
        config,
    )

    return MetricTrend(
        metric=metric,
        observations=count,
        first_value=first,
        latest_value=latest,
        best_value=best,
        worst_value=worst,
        mean_value=mean,
        absolute_change=change,
        recent_change=recent_change,
        slope_per_test=slope,
        standard_deviation=deviation,
        recent_mean=recent_mean,
        previous_mean=previous_mean,
        recent_mean_change=recent_mean_change,
        direction=direction,
        consistency=consistency,
        evidence_status=(
            "sufficient"
            if count >= config.minimum_tests
            else "insufficient_evidence"
        ),
    )


def calculate_all_trends(
    history: pd.DataFrame,
    config: TrendConfig = DEFAULT_TREND_CONFIG,
) -> dict[str, MetricTrend]:

    return {
        metric: calculate_metric_trend(
            history,
            metric,
            config,
        )
        for metric in TREND_METRICS
    }


def build_subject_trends(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: TrendConfig = DEFAULT_TREND_CONFIG,
) -> pd.DataFrame:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    history = calculate_grouped_performance(
        attempts,
        [
            "exam_track",
            "subject",
            "test_id",
            "test_number",
            "test_date",
        ],
    )

    records = []

    for (track, subject), group in history.groupby(
        ["exam_track", "subject"],
        observed=True,
        sort=True,
    ):

        for metric in TREND_METRICS:

            trend = calculate_metric_trend(
                group,
                metric,
                config,
            )

            records.append({
                "exam_track": track,
                "subject": subject,
                **trend.to_dict(),
            })

    return pd.DataFrame(records)


def student_trend_analysis(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: TrendConfig = DEFAULT_TREND_CONFIG,
) -> dict:

    history = build_assessment_history(
        dataframe,
        student_id,
        through_test_number,
    )

    trends = calculate_all_trends(
        history,
        config,
    )

    subject_trends = build_subject_trends(
        dataframe,
        student_id,
        through_test_number,
        config,
    )

    return {
        "student_id": student_id,
        "tests_analyzed": len(history),
        "through_test_number": int(
            history["test_number"].max()
        ),
        "history": history,
        "trends": trends,
        "subject_trends": subject_trends,
    }
