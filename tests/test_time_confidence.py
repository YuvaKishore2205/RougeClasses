"""Tests for Time-Confidence intelligence."""

import pandas as pd
import pytest

from src.intelligence.performance_models import (
    PerformanceError,
)

from src.intelligence.time_confidence_config import (
    TimeConfidenceConfig,
)

from src.intelligence.time_confidence import (
    classify_time_confidence,
    summarize_quadrants,
    calculate_timing_indicators,
    grouped_time_confidence,
)


@pytest.fixture
def attempts():

    return pd.DataFrame({
        "attempt_uid": [
            "A1", "A2", "A3",
            "A4", "A5", "A6",
        ],

        "student_id": ["S1"] * 6,

        "test_id": ["T1"] * 6,

        "subject": [
            "Physics", "Physics",
            "Physics", "Chemistry",
            "Chemistry", "Chemistry",
        ],

        "is_correct": [
            True, True, False,
            False, False, True,
        ],

        "is_incorrect": [
            False, False, True,
            True, False, False,
        ],

        "is_skipped": [
            False, False, False,
            False, True, False,
        ],

        "is_attempted": [
            True, True, True,
            True, False, True,
        ],

        "marks_awarded": [
            4, 4, -1, -1, 0, 4,
        ],

        "max_marks": [4] * 6,

        "time_taken_seconds": [
            40, 100, 30, 120, 20, 0,
        ],

        "expected_time_seconds": [
            45, 75, 45, 110, 45, 45,
        ],

        "time_ratio": [
            40 / 45,
            100 / 75,
            30 / 45,
            120 / 110,
            20 / 45,
            float("nan"),
        ],

        "timing_available": [
            True, True, True,
            True, False, False,
        ],
    })


@pytest.mark.unit
def test_all_categories(attempts):

    result = classify_time_confidence(attempts)

    assert result[
        "time_confidence_quadrant"
    ].tolist() == [
        "fast_correct",
        "slow_correct",
        "fast_incorrect",
        "slow_incorrect",
        "skipped",
        "timing_unavailable",
    ]


@pytest.mark.unit
def test_exact_threshold(attempts):

    attempts.loc[0, "time_taken_seconds"] = 45

    attempts.loc[0, "time_ratio"] = 1.0

    result = classify_time_confidence(attempts)

    assert result.loc[
        0, "time_confidence_quadrant"
    ] == "fast_correct"


@pytest.mark.unit
def test_custom_threshold(attempts):

    config = TimeConfidenceConfig(
        fast_threshold=1.5
    )

    result = classify_time_confidence(
        attempts,
        config,
    )

    assert result.loc[
        1, "time_confidence_quadrant"
    ] == "fast_correct"


@pytest.mark.unit
def test_skipped_priority(attempts):

    attempts.loc[4, "timing_available"] = True

    result = classify_time_confidence(attempts)

    assert result.loc[
        4, "time_confidence_quadrant"
    ] == "skipped"


@pytest.mark.unit
def test_missing_ratio(attempts):

    attempts.loc[0, "time_ratio"] = float("nan")

    result = classify_time_confidence(attempts)

    assert result.loc[
        0, "time_confidence_quadrant"
    ] == "timing_unavailable"


@pytest.mark.unit
def test_invalid_expected_time(attempts):

    attempts.loc[0, "expected_time_seconds"] = 0

    result = classify_time_confidence(attempts)

    assert result.loc[
        0, "time_confidence_quadrant"
    ] == "timing_unavailable"


@pytest.mark.unit
def test_zero_response_time(attempts):

    attempts.loc[0, "time_taken_seconds"] = 0

    attempts.loc[0, "time_ratio"] = 0

    result = classify_time_confidence(attempts)

    assert result.loc[
        0, "time_confidence_quadrant"
    ] == "timing_unavailable"


@pytest.mark.unit
def test_inconsistent_ratio(attempts):

    attempts.loc[0, "time_ratio"] = 2.0

    with pytest.raises(PerformanceError):

        classify_time_confidence(attempts)


@pytest.mark.unit
def test_distribution_conservation(attempts):

    classified = classify_time_confidence(attempts)

    summary = summarize_quadrants(classified)

    assert summary["count"].sum() == 6

    assert summary["count"].tolist() == [1] * 6


@pytest.mark.unit
def test_percentage_conservation(attempts):

    classified = classify_time_confidence(attempts)

    summary = summarize_quadrants(classified)

    assert summary[
        "percentage_of_questions"
    ].sum() == pytest.approx(100)

    assert summary[
        "percentage_of_timed_attempts"
    ].sum() == pytest.approx(100)


@pytest.mark.unit
def test_marks_lost_conservation(attempts):

    classified = classify_time_confidence(attempts)

    summary = summarize_quadrants(classified)

    assert summary["marks_lost"].sum() == 14


@pytest.mark.unit
def test_timing_indicators(attempts):

    classified = classify_time_confidence(attempts)

    result = calculate_timing_indicators(
        classified
    )

    assert result["timed_attempts"] == 4

    assert result["attempted"] == 5

    assert result["timing_coverage"] == 80

    assert result["efficient_success_rate"] == 25

    assert result["fast_response_accuracy"] == 50

    assert result["slow_response_accuracy"] == 50


@pytest.mark.unit
def test_insufficient_evidence(attempts):

    classified = classify_time_confidence(attempts)

    result = calculate_timing_indicators(
        classified
    )

    assert result["evidence_status"] == (
        "insufficient_evidence"
    )


@pytest.mark.unit
def test_all_skipped(attempts):

    classified = classify_time_confidence(
        attempts.loc[attempts["is_skipped"]]
    )

    result = calculate_timing_indicators(
        classified
    )

    assert result["skipped"] == 1

    assert result["timed_attempts"] == 0

    assert result["efficient_success_rate"] is None


@pytest.mark.unit
def test_empty_dataframe(attempts):

    classified = classify_time_confidence(
        attempts.iloc[:0]
    )

    summary = summarize_quadrants(classified)

    assert summary["count"].sum() == 0

    assert summary[
        "percentage_of_questions"
    ].isna().all()


@pytest.mark.unit
def test_subject_grouping(attempts):

    classified = classify_time_confidence(attempts)

    grouped = grouped_time_confidence(
        classified,
        ["subject"],
    )

    assert len(grouped) == 2

    assert grouped["total_questions"].sum() == 6


@pytest.mark.unit
def test_missing_columns(attempts):

    with pytest.raises(PerformanceError):

        classify_time_confidence(
            attempts.drop(
                columns="expected_time_seconds"
            )
        )


@pytest.mark.unit
def test_invalid_configuration():

    with pytest.raises(ValueError):

        TimeConfidenceConfig(
            fast_threshold=0
        )


@pytest.mark.unit
def test_input_unchanged(attempts):

    original = attempts.copy(deep=True)

    classify_time_confidence(attempts)

    pd.testing.assert_frame_equal(
        attempts,
        original,
    )