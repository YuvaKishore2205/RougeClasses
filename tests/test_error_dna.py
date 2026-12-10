
"""Tests for Error DNA hypothesis resolution."""

import json

import pytest

from src.intelligence.error_dna import (
    determine_confidence_level,
    resolve_hypotheses,
    result_to_record,
)

from src.intelligence.error_dna_models import (
    ErrorHypothesis,
    ErrorDNAError,
)


def hypothesis(
    category="conceptual_gap",
    score=0.85,
    eligible=True,
):

    return ErrorHypothesis(
        category=category,
        score=score,
        eligible=eligible,
        signals=(),
        explanation="Synthetic test evidence.",
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    "score,expected",
    [
        (0.0, "insufficient"),
        (0.59, "insufficient"),
        (0.60, "low"),
        (0.69, "low"),
        (0.70, "moderate"),
        (0.84, "moderate"),
        (0.85, "high"),
        (1.0, "high"),
    ],
)
def test_confidence_boundaries(score, expected):

    assert determine_confidence_level(score) == expected


@pytest.mark.unit
def test_invalid_score():

    with pytest.raises(ErrorDNAError):

        determine_confidence_level(1.5)


@pytest.mark.unit
def test_correct_response():

    result = resolve_hypotheses(
        "A1", "correct", ()
    )

    assert result.primary_category == "not_applicable"

    assert result.confidence_score is None


@pytest.mark.unit
def test_no_hypothesis():

    result = resolve_hypotheses(
        "A1", "incorrect", ()
    )

    assert result.primary_category == "insufficient_evidence"

    assert result.evidence_status == "no_eligible_hypothesis"


@pytest.mark.unit
def test_ineligible_hypothesis():

    result = resolve_hypotheses(
        "A1",
        "incorrect",
        (hypothesis(eligible=False),),
    )

    assert result.primary_category == "insufficient_evidence"


@pytest.mark.unit
def test_supported_hypothesis():

    result = resolve_hypotheses(
        "A1",
        "incorrect",
        (hypothesis(),),
    )

    assert result.primary_category == "conceptual_gap"

    assert result.confidence_level == "high"


@pytest.mark.unit
def test_below_threshold():

    result = resolve_hypotheses(
        "A1",
        "incorrect",
        (hypothesis(score=0.50),),
    )

    assert result.evidence_status == "below_score_threshold"


@pytest.mark.unit
def test_competing_hypotheses():

    result = resolve_hypotheses(
        "A1",
        "incorrect",
        (
            hypothesis(score=0.85),
            hypothesis("time_pressure", 0.80),
        ),
    )

    assert result.primary_category == "insufficient_evidence"

    assert result.evidence_status == "competing_hypotheses"


@pytest.mark.unit
def test_equal_scores():

    result = resolve_hypotheses(
        "A1",
        "incorrect",
        (
            hypothesis(score=0.85),
            hypothesis("time_pressure", 0.85),
        ),
    )

    assert result.primary_category == "insufficient_evidence"


@pytest.mark.unit
def test_exact_winner_margin():

    result = resolve_hypotheses(
        "A1",
        "incorrect",
        (
            hypothesis(score=0.85),
            hypothesis("time_pressure", 0.70),
        ),
    )

    assert result.primary_category == "conceptual_gap"

    assert result.alternative_category == "time_pressure"


@pytest.mark.unit
def test_skipped_time_pressure():

    result = resolve_hypotheses(
        "A1",
        "skipped",
        (hypothesis("time_pressure", 0.85),),
    )

    assert result.primary_category == "time_pressure"


@pytest.mark.unit
def test_invalid_response_status():

    with pytest.raises(ErrorDNAError):

        resolve_hypotheses("A1", "unknown", ())


@pytest.mark.unit
def test_hypotheses_preserved():

    hypotheses = (
        hypothesis(),
        hypothesis("time_pressure", 0.80),
    )

    result = resolve_hypotheses(
        "A1", "incorrect", hypotheses
    )

    assert result.hypotheses == hypotheses


@pytest.mark.unit
def test_serialization():

    result = resolve_hypotheses(
        "A1",
        "incorrect",
        (hypothesis(),),
    )

    record = result_to_record(result)

    decoded = json.loads(
        record["error_hypotheses_json"]
    )

    assert decoded[0]["category"] == "conceptual_gap"

    json.dumps(record, allow_nan=False)
