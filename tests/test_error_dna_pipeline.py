
"""Full-dataset Error DNA regression tests."""

import json

import pytest

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_dna import (
    ErrorDNAEngine,
)

from src.intelligence.error_analytics import (
    calculate_error_summary,
    summarize_error_distribution,
)

from src.intelligence.error_dna_config import (
    SUPPORTED_ERROR_CATEGORIES,
    UNSUPPORTED_ERROR_CATEGORIES,
)


@pytest.fixture(scope="module")
def classified():

    dataframe = load_processed_attempts()

    return ErrorDNAEngine().classify(dataframe)


@pytest.mark.integration
def test_dataset_record_count(classified):

    assert len(classified) == 22500


@pytest.mark.integration
def test_unique_attempt_identity(classified):

    assert classified["attempt_uid"].is_unique


@pytest.mark.integration
def test_correct_responses(classified):

    assert classified["error_category"].eq(
        "not_applicable"
    ).sum() == 8947


@pytest.mark.integration
def test_error_record_count(classified):

    summary = calculate_error_summary(classified)

    assert summary["total_errors"] == 13553


@pytest.mark.integration
def test_error_count_conservation(classified):

    summary = calculate_error_summary(classified)

    assert (
        summary["classified_errors"]
        + summary["insufficient_evidence"]
        == summary["total_errors"]
    )


@pytest.mark.integration
def test_unsupported_categories(classified):

    assert not classified["error_category"].isin(
        UNSUPPORTED_ERROR_CATEGORIES
    ).any()


@pytest.mark.integration
def test_distribution_conservation(classified):

    distribution = summarize_error_distribution(
        classified
    )

    assert distribution["count"].sum() == 13553

    assert distribution[
        "percentage_of_errors"
    ].sum() == pytest.approx(100)


@pytest.mark.integration
def test_marks_lost_conservation(classified):

    summary = calculate_error_summary(classified)

    assert summary["total_marks_lost"] == 66104


@pytest.mark.integration
def test_supported_confidence(classified):

    supported = classified.loc[
        classified["error_category"].isin(
            SUPPORTED_ERROR_CATEGORIES
        )
    ]

    assert supported[
        "error_confidence_score"
    ].between(0.60, 1.0).all()


@pytest.mark.integration
def test_unresolved_confidence(classified):

    unresolved = classified.loc[
        classified["error_category"].eq(
            "insufficient_evidence"
        )
    ]

    assert unresolved[
        "error_confidence_score"
    ].isna().all()


@pytest.mark.integration
def test_first_assessment_history_categories(classified):

    first = classified.loc[
        classified["test_number"].eq(1)
    ]

    assert not first["error_category"].isin([
        "conceptual_gap",
        "procedural_slip",
        "careless_misread",
    ]).any()


@pytest.mark.integration
def test_skipped_category_restrictions(classified):

    skipped = classified.loc[
        classified["is_skipped"]
    ]

    assert skipped["error_category"].isin([
        "time_pressure",
        "insufficient_evidence",
    ]).all()


@pytest.mark.integration
def test_explanations_present(classified):

    assert classified[
        "error_explanation"
    ].str.strip().ne("").all()


@pytest.mark.integration
def test_hypothesis_json(classified):

    errors = classified.loc[
        classified["evidence_is_error"]
    ]

    for value in errors["error_hypotheses_json"]:

        hypotheses = json.loads(value)

        assert len(hypotheses) == 4

        assert all(
            0 <= hypothesis["score"] <= 1
            for hypothesis in hypotheses
        )


@pytest.mark.integration
def test_summary_serialization(classified):

    summary = calculate_error_summary(classified)

    json.dumps(summary, allow_nan=False)
