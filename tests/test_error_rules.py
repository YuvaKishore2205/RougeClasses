
"""Unit tests for independent Error DNA rules."""

import pandas as pd
import pytest

from src.intelligence.error_dna_config import (
    ErrorDNAConfig,
    SUPPORTED_ERROR_CATEGORIES,
)

from src.intelligence.error_rules import (
    conceptual_gap_rule,
    procedural_slip_rule,
    time_pressure_rule,
    careless_misread_rule,
    evaluate_error_hypotheses,
    rank_hypotheses,
)


@pytest.fixture
def evidence():

    return pd.Series({

        "response_status": "incorrect",

        "difficulty": "medium",

        "prior_topic_accuracy": 0.30,

        "prior_topic_incorrect": 8,

        "prior_chapter_accuracy": 0.50,

        "time_ratio": 1.80,

        "position_fraction": 0.40,

        "cumulative_time_ratio": 1.10,

        "evidence_history_sufficient": True,

        "evidence_weak_topic": True,

        "evidence_strong_topic": False,

        "evidence_repeated_errors": True,

        "evidence_strong_chapter": False,

        "evidence_unusually_fast": False,

        "evidence_normal_time": False,

        "evidence_unusually_slow": True,

        "evidence_late_position": False,

        "evidence_elevated_cumulative_time": False,

        "evidence_easy_question": False,

        "evidence_non_hard_question": True,

        "evidence_is_error": True,
    })


def make_strong_history(row):

    result = row.copy()

    result["prior_topic_accuracy"] = 0.90

    result["prior_topic_incorrect"] = 1

    result["prior_chapter_accuracy"] = 0.80

    result["evidence_weak_topic"] = False

    result["evidence_strong_topic"] = True

    result["evidence_repeated_errors"] = False

    result["evidence_strong_chapter"] = True

    return result


@pytest.mark.unit
def test_conceptual_gap(evidence):

    result = conceptual_gap_rule(evidence)

    assert result.eligible

    assert result.score == pytest.approx(1.0)


@pytest.mark.unit
def test_conceptual_gap_without_slow_time(evidence):

    evidence["evidence_unusually_slow"] = False

    result = conceptual_gap_rule(evidence)

    assert result.score == pytest.approx(0.80)


@pytest.mark.unit
def test_conceptual_gap_requires_history(evidence):

    evidence["evidence_history_sufficient"] = False

    result = conceptual_gap_rule(evidence)

    assert not result.eligible

    assert result.score == 0


@pytest.mark.unit
def test_conceptual_gap_requires_repeated_errors(evidence):

    evidence["evidence_repeated_errors"] = False

    result = conceptual_gap_rule(evidence)

    assert not result.eligible


@pytest.mark.unit
def test_procedural_slip(evidence):

    row = make_strong_history(evidence)

    row["time_ratio"] = 1.0

    row["evidence_normal_time"] = True

    row["evidence_unusually_slow"] = False

    result = procedural_slip_rule(row)

    assert result.eligible

    assert result.score == pytest.approx(1.0)


@pytest.mark.unit
def test_procedural_slip_requires_normal_time(evidence):

    row = make_strong_history(evidence)

    result = procedural_slip_rule(row)

    assert not result.eligible


@pytest.mark.unit
def test_careless_misread(evidence):

    row = make_strong_history(evidence)

    row["difficulty"] = "easy"

    row["time_ratio"] = 0.30

    row["evidence_easy_question"] = True

    row["evidence_unusually_fast"] = True

    row["evidence_unusually_slow"] = False

    result = careless_misread_rule(row)

    assert result.eligible

    assert result.score == pytest.approx(1.0)


@pytest.mark.unit
def test_fast_wrong_alone_is_not_carelessness(evidence):

    evidence["evidence_unusually_fast"] = True

    result = careless_misread_rule(evidence)

    assert not result.eligible


@pytest.mark.unit
def test_careless_rule_excludes_hard_questions(evidence):

    row = make_strong_history(evidence)

    row["difficulty"] = "hard"

    row["evidence_non_hard_question"] = False

    row["evidence_unusually_fast"] = True

    result = careless_misread_rule(row)

    assert not result.eligible


@pytest.mark.unit
def test_time_pressure(evidence):

    evidence["position_fraction"] = 0.90

    evidence["cumulative_time_ratio"] = 1.40

    evidence["evidence_late_position"] = True

    evidence["evidence_elevated_cumulative_time"] = True

    result = time_pressure_rule(evidence)

    assert result.eligible

    assert result.score == pytest.approx(0.65)


@pytest.mark.unit
def test_time_pressure_requires_cumulative_evidence(evidence):

    evidence["evidence_late_position"] = True

    result = time_pressure_rule(evidence)

    assert not result.eligible


@pytest.mark.unit
def test_time_pressure_skipped_response(evidence):

    evidence["response_status"] = "skipped"

    evidence["position_fraction"] = 0.90

    evidence["cumulative_time_ratio"] = 1.40

    evidence["evidence_late_position"] = True

    evidence["evidence_elevated_cumulative_time"] = True

    result = time_pressure_rule(evidence)

    assert result.eligible

    assert result.score == pytest.approx(0.85)


@pytest.mark.unit
def test_skipped_not_conceptual_gap(evidence):

    evidence["response_status"] = "skipped"

    result = conceptual_gap_rule(evidence)

    assert not result.eligible


@pytest.mark.unit
def test_correct_response_has_no_hypotheses(evidence):

    evidence["response_status"] = "correct"

    assert evaluate_error_hypotheses(evidence) == ()


@pytest.mark.unit
def test_all_supported_hypotheses_evaluated(evidence):

    results = evaluate_error_hypotheses(evidence)

    assert len(results) == 4

    assert {
        result.category
        for result in results
    } == set(SUPPORTED_ERROR_CATEGORIES)


@pytest.mark.unit
def test_scores_are_bounded(evidence):

    results = evaluate_error_hypotheses(evidence)

    assert all(
        0 <= result.score <= 1
        for result in results
    )


@pytest.mark.unit
def test_rank_excludes_ineligible_hypotheses(evidence):

    ranked = rank_hypotheses(
        evaluate_error_hypotheses(evidence)
    )

    assert len(ranked) == 1

    assert ranked[0].category == "conceptual_gap"


@pytest.mark.unit
def test_competing_hypotheses_preserved(evidence):

    evidence["position_fraction"] = 0.90

    evidence["cumulative_time_ratio"] = 1.40

    evidence["evidence_late_position"] = True

    evidence["evidence_elevated_cumulative_time"] = True

    ranked = rank_hypotheses(
        evaluate_error_hypotheses(evidence)
    )

    assert len(ranked) == 2

    assert ranked[0].category == "conceptual_gap"

    assert ranked[1].category == "time_pressure"


@pytest.mark.unit
def test_rule_weights_sum_to_one(evidence):

    results = evaluate_error_hypotheses(evidence)

    for result in results:

        assert sum(
            signal.weight
            for signal in result.signals
        ) == pytest.approx(1.0)


@pytest.mark.unit
def test_hypothesis_serialization(evidence):

    result = conceptual_gap_rule(evidence)

    serialized = result.to_dict()

    assert serialized["category"] == "conceptual_gap"

    assert len(serialized["signals"]) == 4


@pytest.mark.unit
def test_invalid_accuracy_thresholds():

    with pytest.raises(ValueError):

        ErrorDNAConfig(
            weak_topic_accuracy=0.90
        )


@pytest.mark.unit
def test_invalid_timing_thresholds():

    with pytest.raises(ValueError):

        ErrorDNAConfig(
            unusually_fast_ratio=2.0
        )


@pytest.mark.unit
def test_invalid_confidence_thresholds():

    with pytest.raises(ValueError):

        ErrorDNAConfig(
            minimum_hypothesis_score=1.5
        )


@pytest.mark.unit
def test_input_unchanged(evidence):

    original = evidence.copy(deep=True)

    evaluate_error_hypotheses(evidence)

    pd.testing.assert_series_equal(
        evidence,
        original,
    )
