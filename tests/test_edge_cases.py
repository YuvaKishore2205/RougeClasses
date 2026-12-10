"""Boundary and invalid-input tests."""

import pandas as pd
import pytest

from src.intelligence.performance import (
    calculate_performance,
    validate_performance_input,
    get_student_attempts,
)

from src.intelligence.readiness import (
    calculate_student_readiness,
)

from src.intelligence.learning_priorities import (
    student_learning_priorities,
)

from src.data.processed_store import (
    load_processed_attempts,
)


@pytest.fixture(scope="module")
def dataframe():

    return load_processed_attempts()


@pytest.fixture
def sample(dataframe):

    return dataframe.head(10).copy(deep=True)


def set_response(dataframe, status):

    result = dataframe.copy(deep=True)

    result["response_status"] = status

    result["is_correct"] = status == "correct"

    result["is_incorrect"] = status == "incorrect"

    result["is_skipped"] = status == "skipped"

    result["is_attempted"] = status != "skipped"

    marks = {
        "correct": 4,
        "incorrect": -1,
        "skipped": 0,
    }

    result["marks_awarded"] = marks[status]

    result["marks_lost"] = (
        result["max_marks"]
        - result["marks_awarded"]
    )

    result["score_fraction"] = (
        result["marks_awarded"]
        / result["max_marks"]
    )

    return result


def test_all_correct(sample):

    selected = set_response(sample, "correct")

    metrics = calculate_performance(selected)

    assert metrics.accuracy == 100

    assert metrics.miss_rate == 0

    assert metrics.score == 40

    assert metrics.marks_lost == 0


def test_all_incorrect(sample):

    selected = set_response(sample, "incorrect")

    metrics = calculate_performance(selected)

    assert metrics.accuracy == 0

    assert metrics.miss_rate == 100

    assert metrics.score == -10

    assert metrics.score_percentage == -25


def test_all_skipped(sample):

    selected = set_response(sample, "skipped")

    metrics = calculate_performance(selected)

    assert metrics.attempted == 0

    assert metrics.skipped == 10

    assert metrics.accuracy is None

    assert metrics.skip_rate == 100

    assert metrics.miss_rate == 100

    assert metrics.score == 0


def test_empty_dataframe(sample):

    metrics = calculate_performance(
        sample.iloc[0:0]
    )

    assert metrics.total_questions == 0

    assert metrics.score == 0

    assert metrics.accuracy is None


def test_duplicate_attempt(sample):

    invalid = pd.concat(
        [sample, sample.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError):

        validate_performance_input(invalid)


def test_negative_time(sample):

    sample.loc[
        sample.index[0],
        "time_taken_seconds",
    ] = -10

    with pytest.raises(ValueError):

        validate_performance_input(sample)


def test_missing_marks(sample):

    sample.loc[
        sample.index[0],
        "marks_awarded",
    ] = pd.NA

    with pytest.raises(ValueError):

        validate_performance_input(sample)


def test_invalid_maximum_marks(sample):

    sample.loc[
        sample.index[0],
        "max_marks",
    ] = 0

    with pytest.raises(ValueError):

        validate_performance_input(sample)


def test_conflicting_response_flags(sample):

    sample.loc[
        sample.index[0],
        ["is_correct", "is_incorrect"],
    ] = True

    with pytest.raises(ValueError):

        validate_performance_input(sample)


def test_unknown_student(dataframe):

    with pytest.raises(ValueError):

        get_student_attempts(
            dataframe,
            "UNKNOWN_STUDENT",
        )


def test_first_assessment_readiness(dataframe):

    student_id = dataframe["student_id"].iloc[0]

    result = calculate_student_readiness(
        dataframe,
        student_id,
        through_test_number=1,
    )

    assert result.readiness_score is None

    assert result.evidence_status == (
        "insufficient_history"
    )


def test_perfect_student_priorities(dataframe):

    student_id = dataframe["student_id"].iloc[0]

    selected = dataframe.loc[
        dataframe["student_id"].eq(student_id)
    ]

    selected = set_response(selected, "correct")

    result = student_learning_priorities(
        selected,
        student_id,
    )

    assert result["priorities"].empty


def test_input_not_modified(sample):

    original = sample.copy(deep=True)

    calculate_performance(sample)

    pd.testing.assert_frame_equal(
        sample,
        original,
    )