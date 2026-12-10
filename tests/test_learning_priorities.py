import pandas as pd
import pytest

from src.data.processed_store import load_processed_attempts
from src.intelligence.learning_priorities import (
    student_learning_priorities,
)


@pytest.fixture(scope="module")
def attempts():
    return load_processed_attempts()


@pytest.fixture(scope="module")
def result(attempts):
    return student_learning_priorities(
        attempts,
        attempts["student_id"].iloc[0],
    )


def test_maximum_priorities(result):
    assert len(result["priorities"]) <= 3


def test_priority_order(result):
    assert result["priorities"][
        "priority_score"
    ].is_monotonic_decreasing


def test_priority_bounds(result):
    assert result["priorities"][
        "priority_score"
    ].between(0, 100).all()


def test_sufficient_evidence(result):
    assert result["priorities"][
        "has_sufficient_evidence"
    ].all()


def test_unique_topics(result):
    assert not result["priorities"].duplicated(
        ["exam_track", "subject", "chapter", "topic"]
    ).any()


def test_recurrence_bounds(result):
    assert result["candidates"][
        "recurrence_rate"
    ].between(0, 100).all()


def test_marks_lost_share(result):
    candidates = result["candidates"]

    expected = 100 if candidates["marks_lost"].sum() else 0

    assert candidates["marks_lost_share"].sum() == (
        pytest.approx(expected)
    )


def test_historical_isolation(attempts):

    student_id = attempts["student_id"].iloc[0]

    full = student_learning_priorities(
        attempts, student_id, 3
    )

    truncated = student_learning_priorities(
        attempts.loc[attempts["test_number"].le(3)],
        student_id,
    )

    pd.testing.assert_frame_equal(
        full["priorities"],
        truncated["priorities"],
    )