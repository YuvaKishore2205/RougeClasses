
"""Unit tests for Error DNA analytics."""

import pandas as pd
import pytest

from src.intelligence.error_analytics import (
    calculate_error_summary,
    summarize_error_distribution,
    grouped_error_analytics,
    identify_error_hotspots,
    get_error_records,
)

from src.intelligence.error_dna_models import (
    ErrorDNAError,
)


@pytest.fixture
def classified():

    return pd.DataFrame({

        "attempt_uid": [
            "A1", "A2", "A3", "A4", "A5", "A6"
        ],

        "test_id": [
            "T1", "T1", "T2", "T2", "T3", "T3"
        ],

        "subject": ["Physics"] * 6,

        "chapter": ["Mechanics"] * 6,

        "topic": ["Motion"] * 6,

        "response_status": [
            "correct",
            "incorrect",
            "incorrect",
            "skipped",
            "incorrect",
            "incorrect",
        ],

        "error_category": [
            "not_applicable",
            "conceptual_gap",
            "conceptual_gap",
            "time_pressure",
            "insufficient_evidence",
            "conceptual_gap",
        ],

        "error_confidence_score": [
            None, 0.85, 0.80, 0.85, None, 1.0
        ],

        "error_confidence_level": [
            "not_applicable",
            "high",
            "moderate",
            "high",
            "insufficient",
            "high",
        ],

        "error_evidence_status": [
            "not_applicable",
            "supported_hypothesis",
            "supported_hypothesis",
            "supported_hypothesis",
            "no_eligible_hypothesis",
            "supported_hypothesis",
        ],

        "marks_lost": [0, 5, 5, 4, 5, 5],
    })


@pytest.mark.unit
def test_error_filter(classified):

    assert len(get_error_records(classified)) == 5


@pytest.mark.unit
def test_distribution_conservation(classified):

    result = summarize_error_distribution(classified)

    assert result["count"].sum() == 5


@pytest.mark.unit
def test_percentage_conservation(classified):

    result = summarize_error_distribution(classified)

    assert result[
        "percentage_of_errors"
    ].sum() == pytest.approx(100)


@pytest.mark.unit
def test_classified_percentage(classified):

    result = summarize_error_distribution(classified)

    assert result[
        "percentage_of_classified"
    ].sum() == pytest.approx(100)


@pytest.mark.unit
def test_classification_coverage(classified):

    result = calculate_error_summary(classified)

    assert result["classification_coverage"] == 80


@pytest.mark.unit
def test_summary_counts(classified):

    result = calculate_error_summary(classified)

    assert result["total_questions"] == 6

    assert result["total_errors"] == 5

    assert result["classified_errors"] == 4

    assert result["insufficient_evidence"] == 1


@pytest.mark.unit
def test_dominant_category(classified):

    result = calculate_error_summary(classified)

    assert result["dominant_categories"] == [
        "conceptual_gap"
    ]


@pytest.mark.unit
def test_marks_lost(classified):

    result = calculate_error_summary(classified)

    assert result["total_marks_lost"] == 24

    assert result["classified_marks_lost"] == 19


@pytest.mark.unit
def test_confidence_counts(classified):

    result = calculate_error_summary(classified)

    assert result["high_confidence_errors"] == 3

    assert result["moderate_confidence_errors"] == 1


@pytest.mark.unit
def test_group_conservation(classified):

    result = grouped_error_analytics(
        classified,
        ["subject"],
    )

    assert result["total_questions"].sum() == 6

    assert result["total_errors"].sum() == 5


@pytest.mark.unit
def test_hotspots(classified):

    result = identify_error_hotspots(classified)

    assert len(result) == 1

    assert result.iloc[0]["error_count"] == 3

    assert result.iloc[0]["assessments"] == 3

    assert result.iloc[0]["marks_lost"] == 15


@pytest.mark.unit
def test_hotspot_minimum_support(classified):

    result = identify_error_hotspots(
        classified,
        minimum_errors=4,
    )

    assert result.empty


@pytest.mark.unit
def test_all_correct(classified):

    result = calculate_error_summary(
        classified.iloc[:1]
    )

    assert result["total_errors"] == 0

    assert result["classification_coverage"] is None

    assert result["dominant_categories"] == []


@pytest.mark.unit
def test_all_insufficient_evidence(classified):

    subset = classified.loc[
        classified["error_category"].eq(
            "insufficient_evidence"
        )
    ]

    result = calculate_error_summary(subset)

    assert result["classification_coverage"] == 0

    assert result["dominant_categories"] == []


@pytest.mark.unit
def test_unsupported_categories(classified):

    result = summarize_error_distribution(classified)

    unsupported = result.loc[
        result["requires_additional_data"]
    ]

    assert len(unsupported) == 2

    assert unsupported["count"].sum() == 0


@pytest.mark.unit
def test_duplicate_identity(classified):

    duplicate = pd.concat(
        [classified, classified.iloc[:1]]
    )

    with pytest.raises(ErrorDNAError):

        calculate_error_summary(duplicate)


@pytest.mark.unit
def test_missing_columns(classified):

    with pytest.raises(ErrorDNAError):

        calculate_error_summary(
            classified.drop(columns="error_category")
        )


@pytest.mark.unit
def test_input_unchanged(classified):

    original = classified.copy(deep=True)

    summarize_error_distribution(classified)

    pd.testing.assert_frame_equal(
        original,
        classified,
    )
