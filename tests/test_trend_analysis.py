
"""Tests for assessment trend intelligence."""

import numpy as np
import pandas as pd
import pytest

from src.intelligence.performance_models import (
    PerformanceError,
)

from src.intelligence.trend_config import TrendConfig

from src.intelligence.trend_analysis import (
    calculate_metric_trend,
    classify_direction,
    classify_consistency,
    build_assessment_history,
    student_trend_analysis,
)


def make_history(values, metric="accuracy"):

    return pd.DataFrame({
        "test_number": range(1, len(values) + 1),
        metric: values,
    })


@pytest.mark.unit
@pytest.mark.parametrize(
    "values,direction",
    [
        ([20, 30, 40, 50, 60], "improving"),
        ([80, 70, 60, 50, 40], "declining"),
        ([50, 50, 50, 50, 50], "stable"),
        ([50, 51, 52, 51, 50], "stable"),
    ],
)
def test_trend_direction(values, direction):

    result = calculate_metric_trend(
        make_history(values),
        "accuracy",
    )

    assert result.direction == direction


@pytest.mark.unit
def test_linear_slope():

    result = calculate_metric_trend(
        make_history([20, 30, 40, 50, 60]),
        "accuracy",
    )

    assert result.slope_per_test == pytest.approx(10)


@pytest.mark.unit
def test_first_latest_change():

    result = calculate_metric_trend(
        make_history([20, 40, 60]),
        "accuracy",
    )

    assert result.absolute_change == 40


@pytest.mark.unit
def test_recent_change():

    result = calculate_metric_trend(
        make_history([20, 40, 60]),
        "accuracy",
    )

    assert result.recent_change == 20


@pytest.mark.unit
def test_recent_window():

    result = calculate_metric_trend(
        make_history([10, 20, 30, 40, 50]),
        "accuracy",
    )

    assert result.recent_mean == 45
    assert result.previous_mean == 25
    assert result.recent_mean_change == 20


@pytest.mark.unit
def test_insufficient_tests():

    result = calculate_metric_trend(
        make_history([20, 40]),
        "accuracy",
    )

    assert result.direction == "insufficient_evidence"


@pytest.mark.unit
def test_single_assessment():

    result = calculate_metric_trend(
        make_history([50]),
        "accuracy",
    )

    assert result.slope_per_test is None
    assert result.absolute_change == 0


@pytest.mark.unit
def test_missing_accuracy():

    result = calculate_metric_trend(
        make_history([20, np.nan, 60]),
        "accuracy",
    )

    assert result.observations == 2
    assert result.slope_per_test == pytest.approx(20)


@pytest.mark.unit
def test_latest_accuracy_missing():

    result = calculate_metric_trend(
        make_history([20, 40, 60, np.nan]),
        "accuracy",
    )

    assert result.latest_value is None
    assert result.absolute_change is None
    assert result.recent_change is None


@pytest.mark.unit
def test_all_missing_accuracy():

    result = calculate_metric_trend(
        make_history([np.nan] * 5),
        "accuracy",
    )

    assert result.observations == 0
    assert result.mean_value is None
    assert result.direction == "insufficient_evidence"


@pytest.mark.unit
def test_miss_rate_improvement():

    result = calculate_metric_trend(
        make_history(
            [80, 70, 60, 50, 40],
            "miss_rate",
        ),
        "miss_rate",
    )

    assert result.direction == "improving"
    assert result.best_value == 40
    assert result.absolute_change == -40


@pytest.mark.unit
def test_negative_score_percentage():

    result = calculate_metric_trend(
        make_history(
            [-25, -10, 0, 10, 20],
            "score_percentage",
        ),
        "score_percentage",
    )

    assert result.direction == "improving"


@pytest.mark.unit
def test_low_variability():

    assert classify_consistency(2, 5) == (
        "low_variability"
    )


@pytest.mark.unit
def test_high_variability():

    assert classify_consistency(20, 5) == (
        "high_variability"
    )


@pytest.mark.unit
def test_custom_threshold():

    config = TrendConfig(
        improvement_slope_threshold=5
    )

    assert classify_direction(
        3, 5, config
    ) == "stable"


@pytest.mark.unit
def test_duplicate_assessment():

    history = make_history([20, 40, 60])

    history["test_number"] = [1, 1, 2]

    with pytest.raises(PerformanceError):

        calculate_metric_trend(
            history,
            "accuracy",
        )


@pytest.mark.unit
def test_unsorted_assessments():

    history = make_history([20, 40, 60])

    history = history.iloc[::-1]

    result = calculate_metric_trend(
        history,
        "accuracy",
    )

    assert result.first_value == 20
    assert result.latest_value == 60


@pytest.mark.unit
def test_invalid_metric():

    with pytest.raises(PerformanceError):

        calculate_metric_trend(
            make_history([20, 40, 60]),
            "unknown",
        )


@pytest.mark.unit
def test_invalid_configuration():

    with pytest.raises(ValueError):

        TrendConfig(minimum_tests=1)


@pytest.mark.integration
def test_actual_student_history(datasets):

    from src.data.preprocessor import (
        build_intelligence_dataset,
    )

    dataframe, _ = build_intelligence_dataset(
        datasets
    )

    student_id = dataframe["student_id"].iloc[0]

    history = build_assessment_history(
        dataframe,
        student_id,
    )

    assert len(history) == 5

    assert history["total_questions"].sum() == 450

    assert history["test_number"].tolist() == [
        1, 2, 3, 4, 5
    ]


@pytest.mark.integration
def test_actual_historical_cutoff(datasets):

    from src.data.preprocessor import (
        build_intelligence_dataset,
    )

    dataframe, _ = build_intelligence_dataset(
        datasets
    )

    student_id = dataframe["student_id"].iloc[0]

    result = student_trend_analysis(
        dataframe,
        student_id,
        through_test_number=3,
    )

    assert result["tests_analyzed"] == 3

    assert result["history"][
        "total_questions"
    ].sum() == 270
