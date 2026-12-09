
"""Tests for relational safety and timing references."""

import pandas as pd
import pytest

from src.data.relationships import (
    RelationshipError,
    build_expected_time_lookup,
    estimate_join_size,
    safe_many_to_one_merge,
)


@pytest.mark.unit
def test_valid_many_to_one_merge():

    attempts = pd.DataFrame({
        "student_id": ["S1", "S1", "S2"],
        "marks": [4, -1, 4],
    })

    students = pd.DataFrame({
        "student_id": ["S1", "S2"],
        "batch_id": ["JEE-A", "JEE-B"],
    })

    result = safe_many_to_one_merge(
        attempts,
        students,
        on="student_id",
    )

    assert len(result) == len(attempts)

    assert result["batch_id"].tolist() == [
        "JEE-A",
        "JEE-A",
        "JEE-B",
    ]


@pytest.mark.unit
@pytest.mark.regression
def test_duplicate_reference_keys_rejected():

    attempts = pd.DataFrame({
        "student_id": ["S1", "S2"],
    })

    students = pd.DataFrame({
        "student_id": ["S1", "S1", "S2"],
        "batch_id": ["A", "B", "C"],
    })

    with pytest.raises(RelationshipError):

        safe_many_to_one_merge(
            attempts,
            students,
            on="student_id",
        )


@pytest.mark.unit
def test_join_size_estimation():

    left = pd.DataFrame({
        "question_id": ["Q1", "Q1", "Q2"],
    })

    right = pd.DataFrame({
        "question_id": ["Q1", "Q1", "Q1", "Q2"],
    })

    result = estimate_join_size(
        left,
        right,
        "question_id",
    )

    assert result == 7


@pytest.mark.unit
def test_consistent_expected_time_lookup():

    questions = pd.DataFrame({
        "difficulty": [
            "easy",
            "easy",
            "medium",
            "hard",
        ],
        "expected_time_seconds": [
            45,
            45,
            75,
            110,
        ],
    })

    result = build_expected_time_lookup(
        questions
    )

    assert result == {
        "easy": 45,
        "medium": 75,
        "hard": 110,
    }


@pytest.mark.unit
def test_conflicting_expected_times_rejected():

    questions = pd.DataFrame({
        "difficulty": [
            "easy",
            "easy",
            "medium",
            "hard",
        ],
        "expected_time_seconds": [
            45,
            60,
            75,
            110,
        ],
    })

    with pytest.raises(RelationshipError):

        build_expected_time_lookup(
            questions
        )


@pytest.mark.dataset
@pytest.mark.regression
def test_original_question_join_is_unsafe(
    datasets,
):
    estimated = estimate_join_size(
        datasets.attempts,
        datasets.questions,
        "question_id",
    )

    assert estimated == 8100000

    assert estimated > len(datasets.attempts)


@pytest.mark.dataset
def test_original_expected_time_references(
    datasets,
):
    result = build_expected_time_lookup(
        datasets.questions
    )

    assert result == {
        "easy": 45,
        "medium": 75,
        "hard": 110,
    }
