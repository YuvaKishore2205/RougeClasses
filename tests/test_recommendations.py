import json

import pytest

from src.data.processed_store import load_processed_attempts

from src.intelligence.recommendations import (
    choose_strategy,
    generate_student_recommendations,
)

from src.intelligence.recommendation_rules import (
    STRATEGIES,
    get_recommendation_strategy,
)


@pytest.fixture
def evidence():

    return {
        "total_errors": 10,
        "supported_error_counts": {},
        "skip_rate": 10,
        "slow_correct_rate": 20,
        "timed_correct_count": 5,
    }


@pytest.mark.parametrize(
    "category",
    [
        "conceptual_gap",
        "procedural_slip",
        "time_pressure",
        "careless_misread",
    ],
)
def test_supported_strategy(evidence, category):

    evidence["supported_error_counts"] = {category: 6}

    assert choose_strategy(evidence)[0] == category


def test_weak_support(evidence):

    evidence["supported_error_counts"] = {
        "conceptual_gap": 1
    }

    assert choose_strategy(evidence)[0] == (
        "insufficient_evidence"
    )


def test_conflicting_evidence(evidence):

    evidence["supported_error_counts"] = {
        "conceptual_gap": 5,
        "procedural_slip": 5,
    }

    assert choose_strategy(evidence)[0] == (
        "insufficient_evidence"
    )


def test_high_skip_rate(evidence):

    evidence["skip_rate"] = 40

    assert choose_strategy(evidence)[0] == "high_skip_rate"


def test_slow_correct(evidence):

    evidence["slow_correct_rate"] = 70

    assert choose_strategy(evidence)[0] == "slow_correct"


def test_small_timing_sample(evidence):

    evidence["slow_correct_rate"] = 100
    evidence["timed_correct_count"] = 1

    assert choose_strategy(evidence)[0] == (
        "insufficient_evidence"
    )


def test_unknown_strategy():

    assert get_recommendation_strategy("unknown") == (
        STRATEGIES["insufficient_evidence"]
    )


@pytest.mark.integration
def test_student_recommendations():

    dataframe = load_processed_attempts()

    result = generate_student_recommendations(
        dataframe,
        dataframe["student_id"].iloc[0],
    )

    assert result["recommendation_count"] <= 3

    for recommendation in result["recommendations"]:

        assert recommendation.strategy in STRATEGIES
        assert recommendation.actions
        assert recommendation.reason
        assert recommendation.suggested_minutes > 0

        json.dumps(
            recommendation.to_dict(),
            allow_nan=False,
        )