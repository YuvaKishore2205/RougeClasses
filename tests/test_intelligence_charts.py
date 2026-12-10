"""Tests for intelligence dashboard charts."""

import pandas as pd
import pytest

from src.ui.error_dna_charts import (
    error_distribution_chart,
    error_confidence_chart,
)

from src.ui.time_confidence_charts import (
    time_confidence_matrix,
    timing_distribution_chart,
)

from src.ui.readiness_charts import (
    readiness_gauge,
    readiness_history_chart,
)


@pytest.fixture
def error_distribution():

    return pd.DataFrame({
        "error_category": [
            "conceptual_gap",
            "insufficient_evidence",
        ],
        "label": [
            "Conceptual gap",
            "Insufficient evidence",
        ],
        "count": [20, 30],
        "percentage_of_errors": [40.0, 60.0],
        "marks_lost": [100, 150],
    })


@pytest.fixture
def timing_distribution():

    return pd.DataFrame({
        "quadrant": [
            "fast_correct",
            "slow_correct",
            "fast_incorrect",
            "slow_incorrect",
            "skipped",
            "timing_unavailable",
        ],
        "label": [
            "Fast correct",
            "Slow correct",
            "Fast incorrect",
            "Slow incorrect",
            "Skipped",
            "Timing unavailable",
        ],
        "count": [30, 20, 15, 20, 10, 5],
    })


def test_error_distribution(error_distribution):

    figure = error_distribution_chart(
        error_distribution
    )

    assert sum(figure.data[0].x) == 50


def test_error_confidence():

    figure = error_confidence_chart({
        "low_confidence_errors": 5,
        "moderate_confidence_errors": 10,
        "high_confidence_errors": 15,
    })

    assert sum(figure.data[0].y) == 30


def test_timing_matrix(timing_distribution):

    figure = time_confidence_matrix(
        timing_distribution
    )

    assert len(figure.layout.shapes) == 4


def test_timing_distribution(timing_distribution):

    figure = timing_distribution_chart(
        timing_distribution
    )

    assert sum(figure.data[0].y) == 100


@pytest.mark.parametrize(
    "score",
    [0, 25, 50, 75, 100],
)
def test_readiness_gauge(score):

    figure = readiness_gauge(score)

    assert figure.data[0].value == score


@pytest.mark.parametrize(
    "score",
    [-1, 101],
)
def test_invalid_readiness(score):

    with pytest.raises(ValueError):

        readiness_gauge(score)


def test_readiness_history():

    history = pd.DataFrame({
        "test_number": [1, 2, 3],
        "readiness_score": [None, 45, 60],
    })

    figure = readiness_history_chart(history)

    assert len(figure.data[0].x) == 3

    assert not figure.data[0].connectgaps