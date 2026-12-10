
"""Unit tests for performance analytics."""

import pandas as pd
import pytest

from src.intelligence.performance import (
    calculate_performance,
    calculate_student_performance,
    calculate_test_performance,
    calculate_latest_performance,
    filter_attempts,
    safe_percentage,
)

from src.intelligence.performance_models import (
    PerformanceError,
)


@pytest.fixture
def attempts():

    return pd.DataFrame({
        "attempt_uid": ["A1", "A2", "A3", "A4", "A5"],
        "student_id": ["S1"] * 5,
        "test_id": ["T1", "T1", "T1", "T2", "T2"],
        "test_number": [1, 1, 1, 2, 2],
        "exam_track": ["JEE"] * 5,
        "subject": [
            "Physics",
            "Physics",
            "Chemistry",
            "Physics",
            "Chemistry",
        ],
        "is_correct": [
            True, False, False, True, False
        ],
        "is_incorrect": [
            False, True, False, False, True
        ],
        "is_skipped": [
            False, False, True, False, False
        ],
        "is_attempted": [
            True, True, False, True, True
        ],
        "marks_awarded": [4, -1, 0, 4, -1],
        "max_marks": [4] * 5,
        "time_taken_seconds": [40, 80, 20, 60, 100],
        "time_ratio": [0.8, 1.6, 0.4, 1.2, 2.0],
    })


@pytest.mark.unit
def test_response_counts(attempts):

    result = calculate_performance(attempts)

    assert result.total_questions == 5
    assert result.attempted == 4
    assert result.correct == 2
    assert result.incorrect == 2
    assert result.skipped == 1


@pytest.mark.unit
def test_score(attempts):

    result = calculate_performance(attempts)

    assert result.score == 6
    assert result.max_score == 20
    assert result.marks_lost == 14


@pytest.mark.unit
def test_percentages(attempts):

    result = calculate_performance(attempts)

    assert result.accuracy == 50
    assert result.attempt_rate == 80
    assert result.skip_rate == 20
    assert result.error_rate == 50
    assert result.miss_rate == 60
    assert result.score_percentage == 30


@pytest.mark.unit
def test_time_metrics(attempts):

    result = calculate_performance(attempts)

    assert result.total_time_seconds == 300
    assert result.attempted_time_seconds == 280
    assert result.average_attempt_time == 70
    assert result.average_correct_time == 50
    assert result.average_incorrect_time == 90
    assert result.mean_time_ratio == pytest.approx(1.4)


@pytest.mark.unit
def test_all_skipped(attempts):

    result = calculate_performance(
        attempts.loc[attempts["is_skipped"]]
    )

    assert result.accuracy is None
    assert result.error_rate is None
    assert result.average_attempt_time is None
    assert result.attempt_rate == 0
    assert result.skip_rate == 100
    assert result.miss_rate == 100
    assert result.score == 0


@pytest.mark.unit
def test_all_correct(attempts):

    result = calculate_performance(
        attempts.loc[attempts["is_correct"]]
    )

    assert result.accuracy == 100
    assert result.score_percentage == 100
    assert result.marks_lost == 0


@pytest.mark.unit
def test_negative_score(attempts):

    result = calculate_performance(
        attempts.loc[attempts["is_incorrect"]]
    )

    assert result.score == -2
    assert result.score_percentage == -25
    assert result.accuracy == 0


@pytest.mark.unit
def test_empty_dataset(attempts):

    result = calculate_performance(
        attempts.iloc[:0]
    )

    assert result.total_questions == 0
    assert result.score == 0
    assert result.accuracy is None
    assert result.attempt_rate is None


@pytest.mark.unit
def test_student_performance(attempts):

    result = calculate_student_performance(
        attempts, "S1"
    )

    assert result.total_questions == 5
    assert result.tests_count == 2


@pytest.mark.unit
def test_test_performance(attempts):

    result = calculate_test_performance(
        attempts, "T1"
    )

    assert result.total_questions == 3
    assert result.score == 3


@pytest.mark.unit
def test_latest_performance(attempts):

    result = calculate_latest_performance(
        attempts, "S1"
    )

    assert result.total_questions == 2
    assert result.score == 3


@pytest.mark.unit
def test_historical_cutoff(attempts):

    result = calculate_student_performance(
        attempts,
        "S1",
        through_test_number=1,
    )

    assert result.total_questions == 3
    assert result.tests_count == 1


@pytest.mark.unit
def test_filter_subject(attempts):

    result = filter_attempts(
        attempts,
        subject="Physics",
    )

    assert len(result) == 3


@pytest.mark.unit
def test_unknown_student(attempts):

    with pytest.raises(PerformanceError):

        calculate_student_performance(
            attempts, "UNKNOWN"
        )


@pytest.mark.unit
def test_unknown_test(attempts):

    with pytest.raises(PerformanceError):

        calculate_test_performance(
            attempts, "UNKNOWN"
        )


@pytest.mark.unit
def test_duplicate_attempt_rejected(attempts):

    modified = pd.concat([
        attempts,
        attempts.iloc[:1],
    ])

    with pytest.raises(PerformanceError):

        calculate_performance(modified)


@pytest.mark.unit
def test_missing_column_rejected(attempts):

    with pytest.raises(PerformanceError):

        calculate_performance(
            attempts.drop(columns="marks_awarded")
        )


@pytest.mark.unit
def test_invalid_response_flags(attempts):

    attempts.loc[0, "is_incorrect"] = True

    with pytest.raises(PerformanceError):

        calculate_performance(attempts)


@pytest.mark.unit
def test_negative_time_rejected(attempts):

    attempts.loc[0, "time_taken_seconds"] = -1

    with pytest.raises(PerformanceError):

        calculate_performance(attempts)


@pytest.mark.unit
def test_missing_timing_ratio(attempts):

    attempts["time_ratio"] = float("nan")

    result = calculate_performance(attempts)

    assert result.mean_time_ratio is None


@pytest.mark.unit
def test_safe_percentage():

    assert safe_percentage(5, 10) == 50

    assert safe_percentage(0, 0) is None


@pytest.mark.unit
def test_input_unchanged(attempts):

    original = attempts.copy(deep=True)

    calculate_performance(attempts)

    pd.testing.assert_frame_equal(
        attempts, original
    )
