
"""Tests for safe enrichment and scoring features."""

import pandas as pd
import pytest

from src.data.enrichment import (
    EnrichmentError,
    enrich_attempt_context,
    enrich_student_context,
    enrich_test_context,
)
from src.data.identity import add_attempt_identity
from src.features.response_features import (
    ResponseFeatureError,
    add_response_and_scoring_features,
    add_response_features,
    add_scoring_features,
)


@pytest.fixture
def enrichment_data():

    attempts = pd.DataFrame({
        "attempt_id": ["A001"] * 3,
        "question_id": ["Q0001"] * 3,
        "test_id": ["T001"] * 3,
        "student_id": ["S001"] * 3,
        "exam_track": ["JEE"] * 3,
        "test_date": pd.to_datetime(
            ["2026-10-05"] * 3
        ),
        "question_order": [1, 2, 3],
        "response_status": [
            "correct",
            "incorrect",
            "skipped",
        ],
        "is_correct": [True, False, False],
        "is_skipped": [False, False, True],
        "max_marks": [4, 4, 4],
        "marks_awarded": [4, -1, 0],
    })

    students = pd.DataFrame({
        "student_id": ["S001"],
        "exam_track": ["JEE"],
        "student_name": ["Synthetic Student"],
        "batch_id": ["JEE-A"],
        "baseline_level": ["developing"],
        "enrollment_month": ["2026-06"],
    })

    tests = pd.DataFrame({
        "test_id": ["T001"],
        "student_id": ["S001"],
        "exam_track": ["JEE"],
        "test_date": pd.to_datetime(
            ["2026-10-05"]
        ),
        "test_number": [1],
        "test_type": ["diagnostic"],
        "questions_in_test": [3],
    })

    return (
        add_attempt_identity(attempts),
        students,
        tests,
    )


@pytest.mark.unit
def test_student_enrichment(enrichment_data):

    attempts, students, _ = enrichment_data

    result = enrich_student_context(
        attempts,
        students,
    )

    assert len(result) == 3

    assert result["batch_id"].tolist() == [
        "JEE-A",
        "JEE-A",
        "JEE-A",
    ]

    assert len(result.columns) == (
        len(attempts.columns) + 4
    )


@pytest.mark.unit
def test_test_enrichment(enrichment_data):

    attempts, _, tests = enrichment_data

    result = enrich_test_context(
        attempts,
        tests,
    )

    assert result["test_number"].tolist() == [
        1, 1, 1
    ]

    assert result["questions_in_test"].tolist() == [
        3, 3, 3
    ]

    assert len(result.columns) == (
        len(attempts.columns) + 3
    )


@pytest.mark.unit
def test_complete_context_enrichment(enrichment_data):

    attempts, students, tests = enrichment_data

    result = enrich_attempt_context(
        attempts,
        students,
        tests,
    )

    assert len(result) == len(attempts)

    assert len(result.columns) == (
        len(attempts.columns) + 7
    )

    assert result["attempt_uid"].is_unique


@pytest.mark.unit
def test_original_values_preserved(enrichment_data):

    attempts, students, tests = enrichment_data

    result = enrich_attempt_context(
        attempts,
        students,
        tests,
    )

    pd.testing.assert_frame_equal(
        result[list(attempts.columns)],
        attempts,
    )


@pytest.mark.unit
def test_duplicate_student_reference_rejected(
    enrichment_data,
):

    attempts, students, _ = enrichment_data

    duplicate = pd.concat(
        [students, students],
        ignore_index=True,
    )

    with pytest.raises(EnrichmentError):

        enrich_student_context(
            attempts,
            duplicate,
        )


@pytest.mark.unit
def test_duplicate_test_reference_rejected(
    enrichment_data,
):

    attempts, _, tests = enrichment_data

    duplicate = pd.concat(
        [tests, tests],
        ignore_index=True,
    )

    with pytest.raises(EnrichmentError):

        enrich_test_context(
            attempts,
            duplicate,
        )


@pytest.mark.unit
def test_orphan_student_rejected(enrichment_data):

    attempts, students, _ = enrichment_data

    attempts.loc[0, "student_id"] = "UNKNOWN"

    with pytest.raises(EnrichmentError):

        enrich_student_context(
            attempts,
            students,
        )


@pytest.mark.unit
def test_student_track_mismatch(enrichment_data):

    attempts, students, _ = enrichment_data

    students.loc[0, "exam_track"] = "NEET"

    with pytest.raises(EnrichmentError):

        enrich_student_context(
            attempts,
            students,
        )


@pytest.mark.unit
def test_test_student_mismatch(enrichment_data):

    attempts, _, tests = enrichment_data

    tests.loc[0, "student_id"] = "S999"

    with pytest.raises(EnrichmentError):

        enrich_test_context(
            attempts,
            tests,
        )


@pytest.mark.unit
def test_test_date_mismatch(enrichment_data):

    attempts, _, tests = enrichment_data

    tests.loc[0, "test_date"] = pd.Timestamp(
        "2026-10-06"
    )

    with pytest.raises(EnrichmentError):

        enrich_test_context(
            attempts,
            tests,
        )


@pytest.mark.unit
def test_missing_context_rejected(enrichment_data):

    attempts, students, tests = enrichment_data

    students.loc[0, "batch_id"] = None

    with pytest.raises(EnrichmentError):

        enrich_attempt_context(
            attempts,
            students,
            tests,
        )


@pytest.mark.unit
def test_existing_context_column_rejected(
    enrichment_data,
):

    attempts, students, _ = enrichment_data

    attempts["batch_id"] = "EXISTING"

    with pytest.raises(EnrichmentError):

        enrich_student_context(
            attempts,
            students,
        )


@pytest.mark.unit
def test_response_features(enrichment_data):

    attempts, _, _ = enrichment_data

    result = add_response_features(attempts)

    assert result["is_attempted"].tolist() == [
        True, True, False
    ]

    assert result["is_incorrect"].tolist() == [
        False, True, False
    ]


@pytest.mark.unit
def test_scoring_features(enrichment_data):

    attempts, _, _ = enrichment_data

    result = add_scoring_features(attempts)

    assert result["marks_lost"].tolist() == [
        0.0, 5.0, 4.0
    ]

    assert result["score_fraction"].tolist() == [
        1.0, -0.25, 0.0
    ]


@pytest.mark.unit
def test_invalid_response_status(enrichment_data):

    attempts, _, _ = enrichment_data

    attempts.loc[0, "response_status"] = "unknown"

    with pytest.raises(ResponseFeatureError):

        add_response_features(attempts)


@pytest.mark.unit
def test_inconsistent_response_flags(enrichment_data):

    attempts, _, _ = enrichment_data

    attempts.loc[0, "is_correct"] = False

    with pytest.raises(ResponseFeatureError):

        add_response_features(attempts)


@pytest.mark.unit
def test_zero_max_marks_rejected(enrichment_data):

    attempts, _, _ = enrichment_data

    attempts.loc[0, "max_marks"] = 0

    with pytest.raises(ResponseFeatureError):

        add_scoring_features(attempts)


@pytest.mark.unit
def test_invalid_awarded_marks_rejected(
    enrichment_data,
):

    attempts, _, _ = enrichment_data

    attempts.loc[0, "marks_awarded"] = 999

    with pytest.raises(ResponseFeatureError):

        add_scoring_features(attempts)


@pytest.mark.unit
def test_nonfinite_marks_rejected(enrichment_data):

    attempts, _, _ = enrichment_data

    attempts["marks_awarded"] = (
        attempts["marks_awarded"].astype(float)
    )

    attempts.loc[0, "marks_awarded"] = float("inf")

    with pytest.raises(ResponseFeatureError):

        add_scoring_features(attempts)


@pytest.mark.unit
def test_scoring_conservation(enrichment_data):

    attempts, _, _ = enrichment_data

    result = add_scoring_features(attempts)

    assert (
        result["marks_awarded"].sum()
        + result["marks_lost"].sum()
        == result["max_marks"].sum()
    )


@pytest.mark.unit
def test_all_skipped_responses(enrichment_data):

    attempts, _, _ = enrichment_data

    attempts["response_status"] = "skipped"
    attempts["is_correct"] = False
    attempts["is_skipped"] = True
    attempts["marks_awarded"] = 0

    result = add_response_and_scoring_features(
        attempts
    )

    assert result["is_attempted"].sum() == 0

    assert result["is_incorrect"].sum() == 0

    assert result["marks_lost"].sum() == 12


@pytest.mark.unit
def test_input_dataframes_unchanged(enrichment_data):

    attempts, students, tests = enrichment_data

    originals = [
        dataframe.copy(deep=True)
        for dataframe in enrichment_data
    ]

    contextual = enrich_attempt_context(
        attempts,
        students,
        tests,
    )

    add_response_and_scoring_features(contextual)

    for actual, expected in zip(
        enrichment_data,
        originals,
    ):

        pd.testing.assert_frame_equal(
            actual,
            expected,
        )


@pytest.mark.integration
def test_complete_enrichment_workflow(enrichment_data):

    attempts, students, tests = enrichment_data

    contextual = enrich_attempt_context(
        attempts,
        students,
        tests,
    )

    result = add_response_and_scoring_features(
        contextual
    )

    assert len(result) == len(attempts)

    assert len(result.columns) == (
        len(attempts.columns) + 11
    )

    assert result["attempt_uid"].is_unique

    assert result["is_attempted"].sum() == 2

    assert result["marks_awarded"].sum() == 3

    assert result["marks_lost"].sum() == 9
