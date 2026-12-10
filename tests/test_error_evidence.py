
"""Tests for Error DNA evidence extraction."""

import pandas as pd
import pytest

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.error_evidence import (
    EVIDENCE_COLUMNS,
    extract_error_evidence,
)

from src.intelligence.error_dna_models import (
    EvidenceValidationError,
)


@pytest.fixture(scope="module")
def attempts():

    dataframe = load_processed_attempts()

    student_id = dataframe["student_id"].iloc[0]

    return dataframe.loc[
        dataframe["student_id"].eq(student_id)
    ].copy()


@pytest.fixture(scope="module")
def evidence(attempts):

    return extract_error_evidence(attempts)


@pytest.mark.integration
def test_record_preservation(attempts, evidence):

    assert len(attempts) == len(evidence)

    assert evidence["attempt_uid"].is_unique


@pytest.mark.integration
def test_evidence_columns(evidence):

    assert set(EVIDENCE_COLUMNS).issubset(
        evidence.columns
    )


@pytest.mark.integration
def test_original_data_preserved(attempts, evidence):

    pd.testing.assert_frame_equal(
        attempts,
        evidence[list(attempts.columns)],
    )


@pytest.mark.integration
def test_boolean_evidence(evidence):

    for column in EVIDENCE_COLUMNS:

        if column.startswith("evidence_"):

            assert pd.api.types.is_bool_dtype(
                evidence[column]
            )

            assert evidence[column].notna().all()


@pytest.mark.integration
def test_first_assessment_no_history(evidence):

    first = evidence.loc[
        evidence["test_number"].eq(1)
    ]

    assert not first[
        "evidence_history_sufficient"
    ].any()


@pytest.mark.integration
def test_first_assessment_no_chapter_history(evidence):

    first = evidence.loc[
        evidence["test_number"].eq(1)
    ]

    assert first["prior_chapter_accuracy"].isna().all()


@pytest.mark.integration
def test_weak_and_strong_mutually_exclusive(evidence):

    assert not (
        evidence["evidence_weak_topic"]
        & evidence["evidence_strong_topic"]
    ).any()


@pytest.mark.integration
def test_skipped_timing_not_available(evidence):

    skipped = evidence.loc[
        evidence["is_skipped"]
    ]

    assert not skipped[
        "evidence_timing_available"
    ].any()


@pytest.mark.integration
def test_skipped_not_unusually_fast(evidence):

    skipped = evidence.loc[
        evidence["is_skipped"]
    ]

    assert not skipped[
        "evidence_unusually_fast"
    ].any()


@pytest.mark.integration
def test_cumulative_expected_time(evidence):

    expected = evidence.groupby(
        "test_id"
    )["expected_time_seconds"].sum()

    actual = evidence.groupby(
        "test_id"
    )["cumulative_expected_time_seconds"].max()

    pd.testing.assert_series_equal(
        expected,
        actual,
        check_names=False,
        check_dtype=False,
    )


@pytest.mark.integration
def test_cumulative_ratio(evidence):

    expected = (
        evidence["cumulative_time_seconds"]
        / evidence["cumulative_expected_time_seconds"]
    )

    pd.testing.assert_series_equal(
        expected,
        evidence["cumulative_time_ratio"],
        check_names=False,
    )


@pytest.mark.integration
def test_error_indicator(evidence):

    expected = (
        evidence["is_incorrect"]
        | evidence["is_skipped"]
    )

    pd.testing.assert_series_equal(
        expected,
        evidence["evidence_is_error"],
        check_names=False,
    )


@pytest.mark.integration
def test_duplicate_identity_rejected(attempts):

    duplicate = pd.concat(
        [attempts, attempts.iloc[:1]],
        ignore_index=True,
    )

    with pytest.raises(EvidenceValidationError):

        extract_error_evidence(duplicate)


@pytest.mark.integration
def test_invalid_expected_time(attempts):

    invalid = attempts.copy()

    invalid.loc[
        invalid.index[0],
        "expected_time_seconds",
    ] = 0

    with pytest.raises(EvidenceValidationError):

        extract_error_evidence(invalid)


@pytest.mark.integration
def test_invalid_position(attempts):

    invalid = attempts.copy()

    invalid["position_fraction"] = 1.5

    with pytest.raises(EvidenceValidationError):

        extract_error_evidence(invalid)


@pytest.mark.integration
def test_incomplete_session_rejected(attempts):

    incomplete = attempts.iloc[1:].copy()

    with pytest.raises(EvidenceValidationError):

        extract_error_evidence(incomplete)


@pytest.mark.integration
def test_shuffled_records_stable(attempts, evidence):

    shuffled = attempts.sample(
        frac=1,
        random_state=42,
    )

    actual = extract_error_evidence(shuffled)

    columns = ["attempt_uid", *EVIDENCE_COLUMNS]

    pd.testing.assert_frame_equal(
        evidence[columns].sort_values(
            "attempt_uid"
        ).reset_index(drop=True),

        actual[columns].sort_values(
            "attempt_uid"
        ).reset_index(drop=True),
    )
