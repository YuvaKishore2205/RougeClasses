
"""Tests for timing and assessment position features."""

import pandas as pd
import pytest

from src.features.position_features import (
    PositionFeatureError,
    add_cumulative_recorded_time,
    add_position_features,
    add_relative_position,
)
from src.features.timing_features import (
    TimingFeatureError,
    add_expected_time,
    add_time_ratio,
    add_timing_features,
    add_timing_indicators,
    validate_recorded_time,
)


@pytest.fixture
def questions():

    return pd.DataFrame({
        "difficulty": [
            "easy",
            "medium",
            "hard",
        ],
        "expected_time_seconds": [
            45,
            75,
            110,
        ],
    })


@pytest.fixture
def attempts():

    return pd.DataFrame({
        "test_id": [
            "T001",
            "T001",
            "T001",
            "T002",
            "T002",
            "T002",
        ],

        "question_order": [
            1, 2, 3,
            1, 2, 3,
        ],

        "questions_in_test": [3] * 6,

        "difficulty": [
            "easy",
            "medium",
            "hard",
            "easy",
            "medium",
            "hard",
        ],

        "time_taken_seconds": [
            45,
            150,
            55,
            20,
            75,
            165,
        ],

        "is_attempted": pd.array(
            [
                True,
                True,
                True,
                True,
                False,
                True,
            ],
            dtype="boolean",
        ),
    })


@pytest.mark.unit
def test_expected_time_mapping(attempts, questions):

    result = add_expected_time(
        attempts,
        questions,
    )

    assert result[
        "expected_time_seconds"
    ].tolist() == [
        45.0, 75.0, 110.0,
        45.0, 75.0, 110.0,
    ]


@pytest.mark.unit
def test_unknown_difficulty(attempts, questions):

    attempts.loc[0, "difficulty"] = "unknown"

    with pytest.raises(TimingFeatureError):

        add_expected_time(
            attempts,
            questions,
        )


@pytest.mark.unit
def test_conflicting_expected_time(attempts, questions):

    extra = pd.DataFrame({
        "difficulty": ["easy"],
        "expected_time_seconds": [60],
    })

    conflicting = pd.concat(
        [questions, extra],
        ignore_index=True,
    )

    with pytest.raises(TimingFeatureError):

        add_expected_time(
            attempts,
            conflicting,
        )


@pytest.mark.unit
def test_time_ratio(attempts, questions):

    result = add_time_ratio(
        add_expected_time(
            attempts,
            questions,
        )
    )

    assert result.loc[0, "time_ratio"] == 1.0

    assert result.loc[1, "time_ratio"] == 2.0

    assert result.loc[2, "time_ratio"] == 0.5


@pytest.mark.unit
@pytest.mark.parametrize(
    "value",
    [-1, float("inf"), float("nan"), "invalid"],
)
def test_invalid_recorded_time(value):

    with pytest.raises(TimingFeatureError):

        validate_recorded_time(
            pd.Series([value])
        )


@pytest.mark.unit
def test_zero_recorded_time_allowed():

    result = validate_recorded_time(
        pd.Series([0])
    )

    assert result.iloc[0] == 0


@pytest.mark.unit
def test_zero_expected_time_rejected(attempts):

    attempts["expected_time_seconds"] = 0

    with pytest.raises(TimingFeatureError):

        add_time_ratio(attempts)


@pytest.mark.unit
def test_fast_slow_boundary(attempts, questions):

    result = add_timing_features(
        attempts,
        questions,
    )

    assert bool(result.loc[0, "is_fast"])

    assert not bool(result.loc[0, "is_slow"])


@pytest.mark.unit
def test_unusually_fast_boundary(attempts, questions):

    result = add_timing_features(
        attempts,
        questions,
    )

    assert result.loc[2, "time_ratio"] == 0.5

    assert bool(
        result.loc[2, "is_unusually_fast"]
    )


@pytest.mark.unit
def test_unusually_slow_boundary(attempts, questions):

    result = add_timing_features(
        attempts,
        questions,
    )

    assert result.loc[5, "time_ratio"] == 1.5

    assert bool(
        result.loc[5, "is_unusually_slow"]
    )


@pytest.mark.unit
def test_skipped_indicators_missing(attempts, questions):

    result = add_timing_features(
        attempts,
        questions,
    )

    columns = [
        "is_fast",
        "is_slow",
        "is_unusually_fast",
        "is_unusually_slow",
    ]

    assert result.loc[4, columns].isna().all()

    assert result.loc[4, "time_ratio"] == 1.0


@pytest.mark.unit
def test_fast_slow_mutually_exclusive(attempts, questions):

    result = add_timing_features(
        attempts,
        questions,
    )

    attempted = result.loc[
        result["is_attempted"]
    ]

    counts = (
        attempted["is_fast"].astype(int)
        + attempted["is_slow"].astype(int)
    )

    assert counts.eq(1).all()


@pytest.mark.unit
def test_all_skipped_responses(attempts, questions):

    attempts["is_attempted"] = False

    result = add_timing_features(
        attempts,
        questions,
    )

    assert result["is_fast"].isna().all()

    assert result["is_slow"].isna().all()


@pytest.mark.unit
def test_missing_attempt_indicator():

    dataframe = pd.DataFrame({
        "time_ratio": [1.0],
        "is_attempted": pd.array(
            [pd.NA],
            dtype="boolean",
        ),
    })

    with pytest.raises(TimingFeatureError):

        add_timing_indicators(dataframe)


@pytest.mark.unit
def test_position_fraction(attempts):

    result = add_relative_position(attempts)

    assert result.loc[
        0, "position_fraction"
    ] == pytest.approx(1 / 3)

    assert result.loc[
        1, "position_fraction"
    ] == pytest.approx(2 / 3)

    assert result.loc[
        2, "position_fraction"
    ] == 1.0


@pytest.mark.unit
def test_position_bands(attempts):

    result = add_relative_position(attempts)

    assert result["position_band"].tolist() == [
        "early",
        "middle",
        "late",
        "early",
        "middle",
        "late",
    ]


@pytest.mark.unit
def test_question_order_exceeds_test_size(attempts):

    attempts.loc[2, "question_order"] = 4

    with pytest.raises(PositionFeatureError):

        add_relative_position(attempts)


@pytest.mark.unit
def test_invalid_test_size(attempts):

    attempts["questions_in_test"] = 0

    with pytest.raises(PositionFeatureError):

        add_relative_position(attempts)


@pytest.mark.unit
def test_inconsistent_test_size(attempts):

    attempts.loc[0, "questions_in_test"] = 4

    with pytest.raises(PositionFeatureError):

        add_relative_position(attempts)


@pytest.mark.unit
def test_cumulative_recorded_time(attempts):

    result = add_cumulative_recorded_time(
        attempts
    )

    assert result[
        "cumulative_time_seconds"
    ].tolist() == [
        45.0,
        195.0,
        250.0,
        20.0,
        95.0,
        260.0,
    ]


@pytest.mark.unit
def test_cumulative_time_resets_per_test(attempts):

    result = add_cumulative_recorded_time(
        attempts
    )

    assert result.loc[
        3, "cumulative_time_seconds"
    ] == 20.0


@pytest.mark.unit
def test_cumulative_time_preserves_row_order(attempts):

    shuffled = attempts.sample(
        frac=1,
        random_state=42,
    )

    result = add_cumulative_recorded_time(
        shuffled
    )

    assert result.index.equals(
        shuffled.index
    )


@pytest.mark.unit
def test_cumulative_time_independent_of_shuffle(attempts):

    first = add_cumulative_recorded_time(
        attempts
    )

    second = add_cumulative_recorded_time(
        attempts.sample(
            frac=1,
            random_state=42,
        )
    )

    columns = [
        "test_id",
        "question_order",
        "cumulative_time_seconds",
    ]

    pd.testing.assert_frame_equal(
        first[columns]
        .sort_values(
            ["test_id", "question_order"]
        )
        .reset_index(drop=True),

        second[columns]
        .sort_values(
            ["test_id", "question_order"]
        )
        .reset_index(drop=True),
    )


@pytest.mark.unit
def test_original_values_preserved(attempts, questions):

    original = attempts.copy(deep=True)

    timed = add_timing_features(
        attempts,
        questions,
    )

    result = add_position_features(timed)

    pd.testing.assert_frame_equal(
        attempts,
        original,
    )

    pd.testing.assert_frame_equal(
        result[list(original.columns)],
        original,
    )


@pytest.mark.integration
def test_complete_timing_pipeline(attempts, questions):

    timed = add_timing_features(
        attempts,
        questions,
    )

    result = add_position_features(timed)

    assert len(result) == len(attempts)

    assert len(result.columns) == (
        len(attempts.columns) + 9
    )

    assert result["time_ratio"].notna().all()

    assert result["position_band"].notna().all()

    assert result[
        "cumulative_time_seconds"
    ].notna().all()
