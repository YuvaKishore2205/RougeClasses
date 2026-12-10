
"""Tests for Error DNA sensitivity analysis."""

import pandas as pd
import pytest

from src.intelligence.error_sensitivity import (
    build_sensitivity_configs,
    compare_classifications,
    classification_transition_matrix,
)


@pytest.fixture
def baseline():

    return pd.DataFrame({
        "attempt_uid": ["A1", "A2", "A3", "A4"],
        "response_status": [
            "correct",
            "incorrect",
            "incorrect",
            "skipped",
        ],
        "error_category": [
            "not_applicable",
            "conceptual_gap",
            "insufficient_evidence",
            "time_pressure",
        ],
    })


@pytest.mark.unit
def test_configuration_count():

    assert len(build_sensitivity_configs()) == 3


@pytest.mark.unit
def test_conservative_thresholds():

    configs = build_sensitivity_configs()

    assert (
        configs["conservative"].minimum_history_attempts
        > configs["balanced"].minimum_history_attempts
    )


@pytest.mark.unit
def test_permissive_thresholds():

    configs = build_sensitivity_configs()

    assert (
        configs["permissive"].minimum_hypothesis_score
        < configs["balanced"].minimum_hypothesis_score
    )


@pytest.mark.unit
def test_identical_classifications(baseline):

    result = compare_classifications(
        baseline,
        baseline,
    )

    assert result["agreement_percentage"] == 100

    assert result["changed"] == 0


@pytest.mark.unit
def test_changed_classification(baseline):

    candidate = baseline.copy()

    candidate.loc[
        2, "error_category"
    ] = "conceptual_gap"

    result = compare_classifications(
        baseline,
        candidate,
    )

    assert result["changed"] == 1

    assert result["unchanged"] == 2

    assert result["agreement_percentage"] == (
        pytest.approx(200 / 3)
    )


@pytest.mark.unit
def test_correct_responses_excluded(baseline):

    result = compare_classifications(
        baseline,
        baseline,
    )

    assert result["total_errors"] == 3


@pytest.mark.unit
def test_missing_identity_rejected(baseline):

    with pytest.raises(ValueError):

        compare_classifications(
            baseline,
            baseline.iloc[:-1],
        )


@pytest.mark.unit
def test_transition_matrix_conservation(baseline):

    matrix = classification_transition_matrix(
        baseline,
        baseline,
    )

    assert matrix.to_numpy().sum() == 3


@pytest.mark.unit
def test_shuffled_classifications(baseline):

    candidate = baseline.sample(
        frac=1,
        random_state=42,
    )

    result = compare_classifications(
        baseline,
        candidate,
    )

    assert result["agreement_percentage"] == 100


@pytest.mark.unit
def test_no_errors(baseline):

    correct = baseline.iloc[:1]

    result = compare_classifications(
        correct,
        correct,
    )

    assert result["agreement_percentage"] is None
