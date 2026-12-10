
"""Tests for hierarchical academic analytics."""

import pandas as pd
import pytest

from src.intelligence.performance_models import (
    PerformanceError,
)

from src.intelligence.performance_config import (
    PerformanceConfig,
)

from src.intelligence.academic_analytics import (
    calculate_grouped_performance,
    academic_performance,
    subject_performance,
    chapter_performance,
    topic_performance,
    difficulty_performance,
    student_academic_breakdown,
    get_chapter_topics,
    sort_by_performance,
    verify_group_conservation,
)


@pytest.fixture
def attempts():

    return pd.DataFrame({
        "attempt_uid": [
            f"A{i}" for i in range(1, 9)
        ],

        "student_id": ["S1"] * 8,

        "exam_track": ["JEE"] * 8,

        "test_id": ["T1"] * 4 + ["T2"] * 4,

        "test_number": [1] * 4 + [2] * 4,

        "subject": [
            "Physics", "Physics",
            "Chemistry", "Chemistry",
        ] * 2,

        "chapter": [
            "Mechanics", "Thermal",
            "Organic", "Organic",
        ] * 2,

        "topic": [
            "Basics", "Basics",
            "Reactions", "Reactions",
        ] * 2,

        "difficulty": [
            "easy", "hard",
            "medium", "easy",
        ] * 2,

        "is_correct": [
            True, False, True, False,
            True, False, False, False,
        ],

        "is_incorrect": [
            False, True, False, True,
            False, True, False, True,
        ],

        "is_skipped": [
            False, False, False, False,
            False, False, True, False,
        ],

        "is_attempted": [
            True, True, True, True,
            True, True, False, True,
        ],

        "marks_awarded": [
            4, -1, 4, -1,
            4, -1, 0, -1,
        ],

        "max_marks": [4] * 8,

        "time_taken_seconds": [
            40, 120, 70, 30,
            35, 130, 50, 20,
        ],

        "time_ratio": [
            0.9, 1.1, 0.9, 0.7,
            0.8, 1.2, 0.7, 0.4,
        ],
    })


@pytest.fixture
def config():

    return PerformanceConfig(
        minimum_subject_questions=2,
        minimum_chapter_questions=2,
        minimum_topic_questions=2,
        minimum_attempted_questions=1,
        minimum_evidence_tests=2,
    )


@pytest.mark.unit
def test_subject_groups(attempts):

    result = subject_performance(attempts)

    assert len(result) == 2

    assert result["total_questions"].sum() == 8


@pytest.mark.unit
def test_subject_accuracy(attempts):

    result = subject_performance(attempts)

    physics = result.loc[
        result["subject"].eq("Physics")
    ].iloc[0]

    assert physics["accuracy"] == 50

    assert physics["score"] == 6


@pytest.mark.unit
def test_chapter_groups(attempts):

    result = chapter_performance(attempts)

    assert len(result) == 3


@pytest.mark.unit
def test_identical_topic_names_remain_separate(attempts):

    result = topic_performance(attempts)

    basics = result.loc[
        result["topic"].eq("Basics")
    ]

    assert len(basics) == 2

    assert basics["chapter"].nunique() == 2


@pytest.mark.unit
def test_difficulty_groups(attempts):

    result = difficulty_performance(attempts)

    assert len(result) == 3

    assert result["total_questions"].sum() == 8


@pytest.mark.unit
def test_default_insufficient_evidence(attempts):

    result = topic_performance(attempts)

    assert not result[
        "has_sufficient_evidence"
    ].any()


@pytest.mark.unit
def test_sufficient_evidence(attempts, config):

    result = topic_performance(
        attempts, config
    )

    assert result[
        "has_sufficient_evidence"
    ].all()


@pytest.mark.unit
def test_single_test_insufficient_evidence(
    attempts, config
):

    result = topic_performance(
        attempts.loc[
            attempts["test_number"].eq(1)
        ],
        config,
    )

    assert not result[
        "has_sufficient_evidence"
    ].any()


@pytest.mark.unit
def test_group_conservation(attempts):

    for function in (
        subject_performance,
        chapter_performance,
        topic_performance,
        difficulty_performance,
    ):

        grouped = function(attempts)

        verify_group_conservation(
            attempts, grouped
        )


@pytest.mark.unit
def test_student_breakdown(attempts):

    result = student_academic_breakdown(
        attempts, "S1"
    )

    assert set(result) == {
        "subjects",
        "chapters",
        "topics",
        "difficulty",
    }


@pytest.mark.unit
def test_student_historical_cutoff(attempts):

    result = student_academic_breakdown(
        attempts,
        "S1",
        through_test_number=1,
    )

    assert result["subjects"][
        "total_questions"
    ].sum() == 4


@pytest.mark.unit
def test_chapter_topic_filter(attempts):

    result = get_chapter_topics(
        attempts,
        "S1",
        "Physics",
        "Mechanics",
    )

    assert len(result) == 1

    assert result.iloc[0]["topic"] == "Basics"

    assert result.iloc[0]["accuracy"] == 100


@pytest.mark.unit
def test_performance_sorting(attempts):

    result = sort_by_performance(
        topic_performance(attempts),
        metric="accuracy",
        ascending=True,
    )

    assert result["accuracy"].is_monotonic_increasing


@pytest.mark.unit
def test_sufficient_only_filter(attempts):

    result = sort_by_performance(
        topic_performance(attempts),
        sufficient_only=True,
    )

    assert result.empty


@pytest.mark.unit
def test_empty_grouped_data(attempts):

    result = subject_performance(
        attempts.iloc[:0]
    )

    assert result.empty

    assert "accuracy" in result.columns


@pytest.mark.unit
def test_missing_group_column(attempts):

    with pytest.raises(PerformanceError):

        chapter_performance(
            attempts.drop(columns="chapter")
        )


@pytest.mark.unit
def test_invalid_level(attempts):

    with pytest.raises(PerformanceError):

        academic_performance(
            attempts, "invalid"
        )


@pytest.mark.unit
def test_invalid_sort_metric(attempts):

    with pytest.raises(PerformanceError):

        sort_by_performance(
            subject_performance(attempts),
            metric="invalid",
        )


@pytest.mark.unit
def test_all_skipped_topic(attempts):

    subset = attempts.iloc[:2].copy()

    subset["is_correct"] = False
    subset["is_incorrect"] = False
    subset["is_skipped"] = True
    subset["is_attempted"] = False
    subset["marks_awarded"] = 0

    result = topic_performance(subset)

    assert result["accuracy"].isna().all()

    assert result["miss_rate"].eq(100).all()


@pytest.mark.unit
def test_track_isolation(attempts):

    second = attempts.copy()

    second["exam_track"] = "NEET"

    second["student_id"] = "S2"

    second["attempt_uid"] += "-B"

    second["test_id"] += "-B"

    combined = pd.concat(
        [attempts, second],
        ignore_index=True,
    )

    result = subject_performance(combined)

    assert len(result) == 4


@pytest.mark.unit
def test_custom_grouping(attempts):

    result = calculate_grouped_performance(
        attempts,
        ["test_id", "subject"],
    )

    assert len(result) == 4


@pytest.mark.unit
def test_input_unchanged(attempts):

    original = attempts.copy(deep=True)

    student_academic_breakdown(
        attempts, "S1"
    )

    pd.testing.assert_frame_equal(
        attempts, original
    )
