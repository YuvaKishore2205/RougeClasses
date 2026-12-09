
"""Tests for leakage-safe historical features."""

import pandas as pd
import pytest

from src.data.identity import add_attempt_identity
from src.features.historical_features import (
    HistoricalFeatureError,
    add_historical_features,
    HISTORICAL_FEATURE_COLUMNS,
)


@pytest.fixture
def attempts():

    dataframe = pd.DataFrame({
        "test_id": [
            "T001", "T001",
            "T002", "T002",
            "T003", "T003",
        ],
        "question_order": [1, 2] * 3,
        "student_id": ["S001"] * 6,
        "exam_track": ["JEE"] * 6,
        "test_number": [1, 1, 2, 2, 3, 3],
        "test_date": pd.to_datetime([
            "2026-10-01",
            "2026-10-01",
            "2026-10-08",
            "2026-10-08",
            "2026-10-15",
            "2026-10-15",
        ]),
        "subject": ["Physics"] * 6,
        "chapter": ["Mechanics"] * 6,
        "topic": ["Motion"] * 6,
        "is_attempted": [
            True, True, True,
            False, True, True,
        ],
        "is_correct": [
            True, False, True,
            False, False, True,
        ],
        "is_incorrect": [
            False, True, False,
            False, True, False,
        ],
        "is_skipped": [
            False, False, False,
            True, False, False,
        ],
        "marks_awarded": [4, -1, 4, 0, -1, 4],
        "max_marks": [4] * 6,
    })

    return add_attempt_identity(dataframe)


@pytest.mark.unit
def test_first_test_has_no_history(attempts):

    result = add_historical_features(attempts)

    first = result[result["test_number"].eq(1)]

    assert first["prior_topic_questions"].eq(0).all()

    assert first["prior_topic_accuracy"].isna().all()

    assert first["prior_test_count"].eq(0).all()


@pytest.mark.unit
def test_topic_history_counts(attempts):

    result = add_historical_features(attempts)

    row = result.iloc[4]

    assert row["prior_topic_questions"] == 4
    assert row["prior_topic_attempted"] == 3
    assert row["prior_topic_correct"] == 2
    assert row["prior_topic_incorrect"] == 1
    assert row["prior_topic_skipped"] == 1
    assert row["prior_topic_tests"] == 2


@pytest.mark.unit
def test_topic_accuracy(attempts):

    result = add_historical_features(attempts)

    assert result.iloc[4][
        "prior_topic_accuracy"
    ] == pytest.approx(2 / 3)


@pytest.mark.unit
def test_topic_miss_rate(attempts):

    result = add_historical_features(attempts)

    assert result.iloc[4][
        "prior_topic_miss_rate"
    ] == pytest.approx(0.5)


@pytest.mark.unit
def test_subject_accuracy(attempts):

    result = add_historical_features(attempts)

    assert result.iloc[4][
        "prior_subject_accuracy"
    ] == pytest.approx(2 / 3)


@pytest.mark.unit
def test_prior_mean_score(attempts):

    result = add_historical_features(attempts)

    expected = ((3 / 8) + (4 / 8)) / 2

    assert result.iloc[4][
        "prior_mean_score_fraction"
    ] == pytest.approx(expected)


@pytest.mark.unit
def test_current_test_excluded(attempts):

    result = add_historical_features(attempts)

    second = result[result["test_number"].eq(2)]

    assert second["prior_topic_questions"].eq(2).all()

    assert second["prior_topic_correct"].eq(1).all()


@pytest.mark.unit
def test_future_data_does_not_change_history(attempts):

    original = add_historical_features(attempts)

    modified = attempts.copy(deep=True)

    future = modified["test_number"].eq(3)

    modified.loc[future, "is_correct"] = True
    modified.loc[future, "is_incorrect"] = False
    modified.loc[future, "marks_awarded"] = 4

    updated = add_historical_features(modified)

    columns = list(HISTORICAL_FEATURE_COLUMNS)

    pd.testing.assert_frame_equal(
        original[columns],
        updated[columns],
    )


@pytest.mark.unit
def test_history_is_independent_of_shuffle(attempts):

    original = add_historical_features(attempts)

    shuffled = add_historical_features(
        attempts.sample(
            frac=1,
            random_state=42,
        )
    )

    columns = [
        "attempt_uid",
        *HISTORICAL_FEATURE_COLUMNS,
    ]

    pd.testing.assert_frame_equal(
        original[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True),

        shuffled[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True),
    )


@pytest.mark.unit
def test_all_skipped_history(attempts):

    first = attempts["test_number"].eq(1)

    attempts.loc[first, "is_attempted"] = False
    attempts.loc[first, "is_correct"] = False
    attempts.loc[first, "is_incorrect"] = False
    attempts.loc[first, "is_skipped"] = True
    attempts.loc[first, "marks_awarded"] = 0

    result = add_historical_features(attempts)

    row = result.iloc[2]

    assert pd.isna(row["prior_topic_accuracy"])

    assert row["prior_topic_miss_rate"] == 1.0


@pytest.mark.unit
def test_new_topic_has_no_history(attempts):

    attempts.loc[
        attempts["test_number"].eq(3),
        "topic",
    ] = "Energy"

    result = add_historical_features(attempts)

    assert result.iloc[4]["prior_topic_questions"] == 0

    assert not bool(
        result.iloc[4]["has_topic_history"]
    )


@pytest.mark.unit
def test_insufficient_history(attempts):

    result = add_historical_features(attempts)

    assert not result[
        "has_sufficient_topic_history"
    ].any()


@pytest.mark.unit
def test_student_history_isolated(attempts):

    second = attempts.copy(deep=True)

    second["student_id"] = "S002"

    second["test_id"] = second["test_id"] + "-B"

    second = add_attempt_identity(
        second.drop(columns="attempt_uid")
    )

    combined = pd.concat(
        [attempts, second],
        ignore_index=True,
    )

    result = add_historical_features(combined)

    assert result.loc[
        result["test_number"].eq(2),
        "prior_topic_questions",
    ].eq(2).all()


@pytest.mark.unit
def test_invalid_test_number(attempts):

    attempts.loc[0, "test_number"] = 0

    with pytest.raises(HistoricalFeatureError):
        add_historical_features(attempts)


@pytest.mark.unit
def test_input_unchanged(attempts):

    original = attempts.copy(deep=True)

    add_historical_features(attempts)

    pd.testing.assert_frame_equal(
        attempts,
        original,
    )


@pytest.mark.integration
def test_historical_feature_count(attempts):

    result = add_historical_features(attempts)

    assert len(result) == len(attempts)

    assert len(result.columns) == (
        len(attempts.columns) + 14
    )

    assert result["attempt_uid"].is_unique
