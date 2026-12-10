
"""Readiness trend and historical isolation tests."""

import pandas as pd
import pytest

from src.data.processed_store import load_processed_attempts

from src.intelligence.readiness_trends import (
    classify_readiness_change,
    student_readiness_analysis,
    build_readiness_history,
    summarize_readiness_trend,
)


@pytest.fixture(scope="module")
def attempts():

    dataframe = load_processed_attempts()

    student_id = dataframe["student_id"].iloc[0]

    return dataframe.loc[
        dataframe["student_id"].eq(student_id)
    ].copy()


@pytest.fixture(scope="module")
def student_id(attempts):

    return attempts["student_id"].iloc[0]


@pytest.fixture(scope="module")
def analysis(attempts, student_id):

    return student_readiness_analysis(
        attempts,
        student_id,
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    "change,expected",
    [
        (10, "improving"),
        (5, "improving"),
        (4.99, "stable"),
        (0, "stable"),
        (-4.99, "stable"),
        (-5, "declining"),
        (None, "insufficient_evidence"),
    ],
)
def test_change_classification(change, expected):

    assert classify_readiness_change(change) == expected


@pytest.mark.unit
def test_empty_history():

    history = pd.DataFrame({
        "test_number": [],
        "readiness_score": [],
    })

    result = summarize_readiness_trend(history)

    assert result["available_scores"] == 0
    assert result["trend"] == "insufficient_evidence"


@pytest.mark.unit
def test_single_available_score():

    history = pd.DataFrame({
        "test_number": [1, 2],
        "readiness_score": [None, 50],
    })

    result = summarize_readiness_trend(history)

    assert result["overall_change"] is None
    assert result["latest_score"] == 50


@pytest.mark.integration
def test_history_length(analysis):

    assert len(analysis["history"]) == 5


@pytest.mark.integration
def test_first_assessment_unavailable(analysis):

    assert pd.isna(
        analysis["history"].iloc[0]["readiness_score"]
    )


@pytest.mark.integration
def test_available_scores(analysis):

    assert analysis["trend"]["available_scores"] == 4


@pytest.mark.integration
def test_current_score_matches_history(analysis):

    assert (
        analysis["current"].readiness_score
        == analysis["trend"]["latest_score"]
    )


@pytest.mark.integration
def test_historical_isolation(
    attempts,
    student_id,
    analysis,
):

    historical = build_readiness_history(
        attempts,
        student_id,
        through_test_number=3,
    )

    expected = analysis["history"].iloc[:3]

    pd.testing.assert_frame_equal(
        historical.reset_index(drop=True),
        expected.reset_index(drop=True),
    )


@pytest.mark.integration
def test_future_data_removal(
    attempts,
    student_id,
):

    full = build_readiness_history(
        attempts,
        student_id,
        through_test_number=3,
    )

    truncated = attempts.loc[
        attempts["test_number"].le(3)
    ]

    historical = build_readiness_history(
        truncated,
        student_id,
    )

    pd.testing.assert_frame_equal(
        full,
        historical,
    )


@pytest.mark.integration
def test_contribution_conservation(analysis):

    factors = analysis["factors"]

    assert round(
        factors["contribution"].sum(),
        2,
    ) == analysis["current"].readiness_score


@pytest.mark.integration
def test_maximum_contribution(analysis):

    assert analysis["factors"][
        "maximum_contribution"
    ].sum() == pytest.approx(100)


@pytest.mark.integration
def test_gap_conservation(analysis):

    gap = analysis["factors"][
        "contribution_gap"
    ].sum()

    assert round(gap, 2) == pytest.approx(
        100 - analysis["current"].readiness_score
    )


@pytest.mark.integration
def test_component_change_conservation(analysis):

    change = analysis["component_changes"][
        "contribution_change"
    ].sum()

    assert change == pytest.approx(
        analysis["trend"]["overall_change"],
        abs=0.02,
    )


@pytest.mark.integration
def test_factors_sorted(analysis):

    assert analysis["factors"][
        "contribution_gap"
    ].is_monotonic_decreasing
