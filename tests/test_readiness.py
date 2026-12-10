
"""Tests for the student readiness engine."""

from dataclasses import replace

import pandas as pd
import pytest

from src.intelligence.readiness_config import (
    DEFAULT_READINESS_CONFIG,
    ReadinessConfig,
)

from src.intelligence.readiness import (
    readiness_band,
    build_component,
    calculate_student_readiness,
)

from src.intelligence.readiness_models import ReadinessError


@pytest.fixture
def config():

    return replace(
        DEFAULT_READINESS_CONFIG,
        minimum_questions=1,
    )


@pytest.fixture
def attempts():

    rows = []

    for test_number in range(1, 6):

        for order in range(1, 5):

            correct = order <= 2
            skipped = order == 4
            incorrect = not correct and not skipped

            rows.append({
                "attempt_uid": f"T{test_number}Q{order}",
                "student_id": "S1",
                "test_id": f"T{test_number}",
                "test_number": test_number,
                "is_correct": correct,
                "is_incorrect": incorrect,
                "is_skipped": skipped,
                "is_attempted": not skipped,
                "marks_awarded": (
                    4 if correct else 0 if skipped else -1
                ),
                "max_marks": 4,
                "time_taken_seconds": 45,
                "time_ratio": 0.8,
            })

    return pd.DataFrame(rows)


@pytest.mark.unit
def test_default_weights():

    assert sum(
        DEFAULT_READINESS_CONFIG.weights.values()
    ) == pytest.approx(1)


@pytest.mark.unit
def test_invalid_weights():

    with pytest.raises(ValueError):
        ReadinessConfig(score_weight=0.90)


@pytest.mark.unit
@pytest.mark.parametrize(
    "score,expected",
    [
        (0, "foundation_support"),
        (39.99, "foundation_support"),
        (40, "developing"),
        (60, "progressing"),
        (80, "strong"),
        (100, "strong"),
    ],
)
def test_readiness_bands(score, expected):

    assert readiness_band(score) == expected


@pytest.mark.unit
def test_invalid_band_score():

    with pytest.raises(ReadinessError):
        readiness_band(101)


@pytest.mark.unit
def test_negative_score_clipped():

    result = build_component(
        "score", -10, 100, 0.45, "Test"
    )

    assert result.value == 0


@pytest.mark.unit
def test_missing_denominator():

    result = build_component(
        "accuracy", 0, 0, 0.30, "Test"
    )

    assert result.value is None


@pytest.mark.unit
def test_recent_assessment_window(attempts, config):

    result = calculate_student_readiness(
        attempts, "S1", config=config
    )

    assert result.assessments_used == (3, 4, 5)
    assert result.total_questions == 12


@pytest.mark.unit
def test_readiness_calculation(attempts, config):

    result = calculate_student_readiness(
        attempts, "S1", config=config
    )

    expected = (
        43.75 * 0.45
        + (200 / 3) * 0.30
        + 75 * 0.15
        + 100 * 0.10
    )

    assert result.readiness_score == round(expected, 2)


@pytest.mark.unit
def test_historical_cutoff(attempts, config):

    result = calculate_student_readiness(
        attempts, "S1", 2, config
    )

    assert result.assessments_used == (1, 2)


@pytest.mark.unit
def test_insufficient_history(attempts, config):

    result = calculate_student_readiness(
        attempts, "S1", 1, config
    )

    assert result.readiness_score is None
    assert result.evidence_status == "insufficient_history"


@pytest.mark.unit
def test_all_skipped(attempts, config):

    attempts["is_correct"] = False
    attempts["is_incorrect"] = False
    attempts["is_attempted"] = False
    attempts["is_skipped"] = True
    attempts["marks_awarded"] = 0

    result = calculate_student_readiness(
        attempts, "S1", config=config
    )

    assert result.readiness_score == 0


@pytest.mark.unit
def test_all_correct(attempts, config):

    attempts["is_correct"] = True
    attempts["is_incorrect"] = False
    attempts["is_attempted"] = True
    attempts["is_skipped"] = False
    attempts["marks_awarded"] = 4

    result = calculate_student_readiness(
        attempts, "S1", config=config
    )

    assert result.readiness_score == 100


@pytest.mark.unit
def test_missing_timing(attempts, config):

    attempts["time_ratio"] = float("nan")

    result = calculate_student_readiness(
        attempts, "S1", config=config
    )

    assert result.readiness_score is None
    assert result.evidence_status == "missing_component_evidence"


@pytest.mark.unit
def test_component_conservation(attempts, config):

    result = calculate_student_readiness(
        attempts, "S1", config=config
    )

    total = sum(
        component.contribution
        for component in result.components
    )

    assert result.readiness_score == round(total, 2)


@pytest.mark.unit
def test_input_unchanged(attempts, config):

    original = attempts.copy(deep=True)

    calculate_student_readiness(
        attempts, "S1", config=config
    )

    pd.testing.assert_frame_equal(
        attempts,
        original,
    )
