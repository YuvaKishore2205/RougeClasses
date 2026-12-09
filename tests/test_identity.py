
"""Tests for deterministic attempt identity generation."""

import pandas as pd
import pytest

from src.data.identity import (
    AttemptIdentityError,
    add_attempt_identity,
    build_attempt_uids,
    generate_attempt_uid,
    summarize_attempt_identity,
    validate_attempt_uids,
)
from src.data.preprocessing_models import (
    FeatureContractError,
    PreprocessingError,
)


@pytest.fixture
def identity_data():

    return pd.DataFrame({
        "attempt_id": [
            "A001",
            "A001",
            "A002",
        ],

        "question_id": [
            "Q0001",
            "Q0001",
            "Q0001",
        ],

        "test_id": [
            "T001",
            "T001",
            "T002",
        ],

        "question_order": [
            1,
            2,
            1,
        ],
    })


@pytest.mark.unit
def test_generate_single_uid():

    assert generate_attempt_uid(
        "T001", 15
    ) == "T001::Q015"


@pytest.mark.unit
def test_uid_is_deterministic():

    first = generate_attempt_uid(
        "T001", 15
    )

    second = generate_attempt_uid(
        "T001", 15
    )

    assert first == second


@pytest.mark.unit
def test_large_question_order():

    assert generate_attempt_uid(
        "T001", 1000
    ) == "T001::Q1000"


@pytest.mark.unit
def test_blank_test_id_rejected():

    with pytest.raises(AttemptIdentityError):

        generate_attempt_uid("", 1)


@pytest.mark.unit
def test_reserved_separator_rejected():

    with pytest.raises(AttemptIdentityError):

        generate_attempt_uid(
            "T001::INVALID", 1
        )


@pytest.mark.unit
def test_zero_question_order_rejected():

    with pytest.raises(AttemptIdentityError):

        generate_attempt_uid("T001", 0)


@pytest.mark.unit
def test_negative_question_order_rejected():

    with pytest.raises(AttemptIdentityError):

        generate_attempt_uid("T001", -1)


@pytest.mark.unit
def test_fractional_question_order_rejected():

    with pytest.raises(AttemptIdentityError):

        generate_attempt_uid("T001", 1.5)


@pytest.mark.unit
def test_boolean_question_order_rejected():

    with pytest.raises(AttemptIdentityError):

        generate_attempt_uid("T001", True)


@pytest.mark.unit
def test_vectorized_identity_generation(
    identity_data,
):

    result = build_attempt_uids(
        identity_data
    )

    assert result.tolist() == [
        "T001::Q001",
        "T001::Q002",
        "T002::Q001",
    ]

    assert str(result.dtype) == "string"


@pytest.mark.unit
def test_duplicate_composite_key_rejected(
    identity_data,
):

    duplicate = pd.concat(
        [
            identity_data,
            identity_data.iloc[[0]],
        ],
        ignore_index=True,
    )

    with pytest.raises(FeatureContractError):

        build_attempt_uids(duplicate)


@pytest.mark.unit
def test_normalized_key_collision_rejected():

    dataframe = pd.DataFrame({
        "test_id": ["T001", "T001"],
        "question_order": ["1", "01"],
    })

    with pytest.raises(FeatureContractError):

        build_attempt_uids(dataframe)


@pytest.mark.unit
def test_missing_test_id_rejected(
    identity_data,
):

    identity_data.loc[0, "test_id"] = None

    with pytest.raises(PreprocessingError):

        build_attempt_uids(identity_data)


@pytest.mark.unit
def test_missing_question_order_rejected(
    identity_data,
):

    identity_data.loc[0, "question_order"] = None

    with pytest.raises(PreprocessingError):

        build_attempt_uids(identity_data)


@pytest.mark.unit
def test_empty_dataframe_rejected(
    identity_data,
):

    with pytest.raises(AttemptIdentityError):

        build_attempt_uids(
            identity_data.iloc[0:0]
        )


@pytest.mark.unit
def test_add_identity_preserves_records(
    identity_data,
):

    result = add_attempt_identity(
        identity_data
    )

    assert len(result) == len(identity_data)

    assert len(result.columns) == (
        len(identity_data.columns) + 1
    )

    pd.testing.assert_frame_equal(
        result.drop(columns="attempt_uid"),
        identity_data,
    )


@pytest.mark.unit
def test_original_identifiers_preserved(
    identity_data,
):

    result = add_attempt_identity(
        identity_data
    )

    assert result["attempt_id"].equals(
        identity_data["attempt_id"]
    )

    assert result["question_id"].equals(
        identity_data["question_id"]
    )


@pytest.mark.unit
def test_identity_does_not_mutate_input(
    identity_data,
):

    original = identity_data.copy(deep=True)

    add_attempt_identity(identity_data)

    pd.testing.assert_frame_equal(
        identity_data,
        original,
    )


@pytest.mark.unit
def test_identity_is_idempotent(
    identity_data,
):

    first = add_attempt_identity(
        identity_data
    )

    second = add_attempt_identity(first)

    pd.testing.assert_frame_equal(
        first,
        second,
    )


@pytest.mark.unit
def test_identity_independent_of_row_order(
    identity_data,
):

    first = add_attempt_identity(
        identity_data
    )

    shuffled = identity_data.sample(
        frac=1,
        random_state=42,
    ).reset_index(drop=True)

    second = add_attempt_identity(
        shuffled
    )

    columns = [
        "test_id",
        "question_order",
        "attempt_uid",
    ]

    pd.testing.assert_frame_equal(
        first[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True),

        second[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True),
    )


@pytest.mark.unit
def test_corrupted_uid_rejected(
    identity_data,
):

    result = add_attempt_identity(
        identity_data
    )

    result.loc[0, "attempt_uid"] = "CORRUPTED"

    with pytest.raises(AttemptIdentityError):

        validate_attempt_uids(result)


@pytest.mark.unit
def test_duplicate_uid_rejected(
    identity_data,
):

    result = add_attempt_identity(
        identity_data
    )

    result.loc[1, "attempt_uid"] = (
        result.loc[0, "attempt_uid"]
    )

    with pytest.raises(AttemptIdentityError):

        validate_attempt_uids(result)


@pytest.mark.unit
def test_missing_uid_rejected(
    identity_data,
):

    result = add_attempt_identity(
        identity_data
    )

    result.loc[0, "attempt_uid"] = pd.NA

    with pytest.raises(AttemptIdentityError):

        validate_attempt_uids(result)


@pytest.mark.unit
def test_identity_summary(
    identity_data,
):

    result = add_attempt_identity(
        identity_data
    )

    summary = summarize_attempt_identity(
        result
    )

    assert summary["total_records"] == 3

    assert (
        summary["distinct_original_attempt_ids"]
        == 2
    )

    assert (
        summary["distinct_original_question_ids"]
        == 1
    )

    assert (
        summary["distinct_internal_attempt_uids"]
        == 3
    )

    assert (
        summary["duplicate_internal_attempt_uids"]
        == 0
    )

    assert summary["identity_coverage"] == 1.0
