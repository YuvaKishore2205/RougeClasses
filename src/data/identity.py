
"""Deterministic identity generation for assessment attempts."""

import pandas as pd

from src.data.normalization import (
    normalize_identifier,
    normalize_integer,
)
from src.data.preprocessing_contracts import (
    require_columns,
    validate_composite_identity,
    validate_record_preservation,
)
from src.data.preprocessing_models import (
    PreprocessingError,
)


IDENTITY_COLUMN = "attempt_uid"

IDENTITY_SEPARATOR = "::"

QUESTION_PREFIX = "Q"

QUESTION_ORDER_WIDTH = 3

IDENTITY_VERSION = "1.0.0"


class AttemptIdentityError(PreprocessingError):
    """Raised when an attempt identity is invalid."""


def generate_attempt_uid(
    test_id: str,
    question_order: int,
) -> str:
    """Generate a deterministic identifier for one attempt."""

    if not isinstance(test_id, str):

        raise AttemptIdentityError(
            "Test ID must be a string."
        )

    if not test_id.strip():

        raise AttemptIdentityError(
            "Test ID cannot be empty."
        )

    if IDENTITY_SEPARATOR in test_id:

        raise AttemptIdentityError(
            "Test ID contains the reserved separator."
        )

    if (
        isinstance(question_order, bool)
        or not isinstance(question_order, int)
    ):

        raise AttemptIdentityError(
            "Question order must be an integer."
        )

    if question_order < 1:

        raise AttemptIdentityError(
            "Question order must be positive."
        )

    formatted_order = str(
        question_order
    ).zfill(QUESTION_ORDER_WIDTH)

    return (
        f"{test_id}"
        f"{IDENTITY_SEPARATOR}"
        f"{QUESTION_PREFIX}"
        f"{formatted_order}"
    )


def build_attempt_uids(
    dataframe: pd.DataFrame,
) -> pd.Series:
    """Generate identifiers for all assessment attempts."""

    require_columns(
        dataframe,
        ("test_id", "question_order"),
        "Attempt UID generation",
    )

    if dataframe.empty:

        raise AttemptIdentityError(
            "Cannot generate identities for empty data."
        )

    test_ids = normalize_identifier(
        dataframe["test_id"]
    )

    question_orders = normalize_integer(
        dataframe["question_order"]
    )

    invalid_separator = test_ids.str.contains(
        IDENTITY_SEPARATOR,
        regex=False,
        na=False,
    )

    if invalid_separator.any():

        raise AttemptIdentityError(
            "Test IDs contain the reserved separator."
        )

    if question_orders.le(0).any():

        raise AttemptIdentityError(
            "Question order must be positive."
        )

    normalized_keys = pd.DataFrame({
        "test_id": test_ids,
        "question_order": question_orders,
    })

    validate_composite_identity(
        normalized_keys
    )

    formatted_orders = (
        question_orders
        .astype("string")
        .str.zfill(QUESTION_ORDER_WIDTH)
    )

    identifiers = (
        test_ids
        + IDENTITY_SEPARATOR
        + QUESTION_PREFIX
        + formatted_orders
    ).astype("string")

    identifiers.name = IDENTITY_COLUMN

    if identifiers.isna().any():

        raise AttemptIdentityError(
            "Generated identifiers contain missing values."
        )

    if not identifiers.is_unique:

        raise AttemptIdentityError(
            "Generated attempt identifiers are not unique."
        )

    return identifiers


def validate_attempt_uids(
    dataframe: pd.DataFrame,
) -> None:
    """Verify existing internal attempt identifiers."""

    require_columns(
        dataframe,
        (
            "test_id",
            "question_order",
            IDENTITY_COLUMN,
        ),
        "Attempt UID validation",
    )

    actual = dataframe[IDENTITY_COLUMN]

    if str(actual.dtype) != "string":

        raise AttemptIdentityError(
            "Attempt UID column must use string dtype."
        )

    if actual.isna().any():

        raise AttemptIdentityError(
            "Attempt UID column contains missing values."
        )

    if not actual.is_unique:

        raise AttemptIdentityError(
            "Attempt UID column contains duplicates."
        )

    expected = build_attempt_uids(
        dataframe
    )

    if not actual.equals(expected):

        mismatch = (
            actual.ne(expected)
            .fillna(True)
        )

        raise AttemptIdentityError(
            "Attempt UID values do not match their "
            "composite identities. "
            f"Affected rows: {int(mismatch.sum())}"
        )


def add_attempt_identity(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Add a verified internal attempt identity column."""

    result = dataframe.copy(deep=True)

    if IDENTITY_COLUMN in result.columns:

        validate_attempt_uids(result)

        return result

    result[IDENTITY_COLUMN] = build_attempt_uids(
        result
    )

    validate_attempt_uids(result)

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def summarize_attempt_identity(
    dataframe: pd.DataFrame,
) -> dict:
    """Return aggregate identity quality information."""

    require_columns(
        dataframe,
        (
            "attempt_id",
            "question_id",
            "test_id",
            "question_order",
            IDENTITY_COLUMN,
        ),
        "Attempt identity summary",
    )

    validate_attempt_uids(dataframe)

    return {
        "identity_version": IDENTITY_VERSION,

        "total_records": len(dataframe),

        "distinct_original_attempt_ids": int(
            dataframe["attempt_id"].nunique()
        ),

        "distinct_original_question_ids": int(
            dataframe["question_id"].nunique()
        ),

        "distinct_internal_attempt_uids": int(
            dataframe[IDENTITY_COLUMN].nunique()
        ),

        "duplicate_internal_attempt_uids": int(
            dataframe[IDENTITY_COLUMN]
            .duplicated()
            .sum()
        ),

        "missing_internal_attempt_uids": int(
            dataframe[IDENTITY_COLUMN]
            .isna()
            .sum()
        ),

        "duplicate_composite_keys": int(
            dataframe.duplicated(
                subset=[
                    "test_id",
                    "question_order",
                ]
            ).sum()
        ),

        "identity_coverage": (
            dataframe[IDENTITY_COLUMN].nunique()
            / len(dataframe)
        ),
    }
