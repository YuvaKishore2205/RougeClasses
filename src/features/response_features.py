
"""Response and scoring feature engineering."""

import numpy as np
import pandas as pd

from src.config import (
    INCORRECT_MARKS,
    RESPONSE_STATUSES,
    SKIPPED_MARKS,
)
from src.data.normalization import normalize_boolean
from src.data.preprocessing_contracts import (
    require_columns,
    validate_record_preservation,
)
from src.data.preprocessing_models import PreprocessingError


RESPONSE_FEATURE_COLUMNS = (
    "is_attempted",
    "is_incorrect",
)

SCORING_FEATURE_COLUMNS = (
    "marks_lost",
    "score_fraction",
)


class ResponseFeatureError(PreprocessingError):
    """Raised when response feature generation fails."""


def add_response_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Generate response indicators from validated statuses."""

    require_columns(
        dataframe,
        (
            "response_status",
            "is_correct",
            "is_skipped",
        ),
        "Response feature generation",
    )

    result = dataframe.copy(deep=True)

    existing = set(
        RESPONSE_FEATURE_COLUMNS
    ).intersection(result.columns)

    if existing:

        raise ResponseFeatureError(
            f"Response features already exist: {existing}"
        )

    status = result["response_status"]

    invalid = (
        status.isna()
        | ~status.isin(RESPONSE_STATUSES)
    )

    if invalid.any():

        raise ResponseFeatureError(
            "Invalid response status encountered."
        )

    correct = status.eq("correct").astype("boolean")

    skipped = status.eq("skipped").astype("boolean")

    incorrect = status.eq("incorrect").astype("boolean")

    if not normalize_boolean(
        result["is_correct"]
    ).eq(correct).all():

        raise ResponseFeatureError(
            "Correctness flags do not match response status."
        )

    if not normalize_boolean(
        result["is_skipped"]
    ).eq(skipped).all():

        raise ResponseFeatureError(
            "Skipped flags do not match response status."
        )

    result["is_attempted"] = (
        ~skipped
    ).astype("boolean")

    result["is_incorrect"] = incorrect

    response_count = (
        correct.astype("Int64")
        + incorrect.astype("Int64")
        + skipped.astype("Int64")
    )

    if not response_count.eq(1).all():

        raise ResponseFeatureError(
            "Response categories are not mutually exclusive."
        )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def add_scoring_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Generate scoring opportunity and normalized score."""

    require_columns(
        dataframe,
        (
            "response_status",
            "max_marks",
            "marks_awarded",
        ),
        "Scoring feature generation",
    )

    result = dataframe.copy(deep=True)

    existing = set(
        SCORING_FEATURE_COLUMNS
    ).intersection(result.columns)

    if existing:

        raise ResponseFeatureError(
            f"Scoring features already exist: {existing}"
        )

    max_marks = pd.to_numeric(
        result["max_marks"],
        errors="coerce",
    ).astype("Float64")

    awarded = pd.to_numeric(
        result["marks_awarded"],
        errors="coerce",
    ).astype("Float64")

    for name, series in {
        "max_marks": max_marks,
        "marks_awarded": awarded,
    }.items():

        finite = np.isfinite(
            series.to_numpy(
                dtype=float,
                na_value=np.nan,
            )
        )

        if not finite.all():

            raise ResponseFeatureError(
                f"Invalid numeric values: {name}"
            )

    if max_marks.le(0).any():

        raise ResponseFeatureError(
            "Maximum marks must be positive."
        )

    status = result["response_status"]

    if (
        status.isna()
        | ~status.isin(RESPONSE_STATUSES)
    ).any():

        raise ResponseFeatureError(
            "Invalid response status."
        )

    expected = pd.Series(
        SKIPPED_MARKS,
        index=result.index,
        dtype="Float64",
    )

    correct = status.eq("correct")

    incorrect = status.eq("incorrect")

    expected.loc[correct] = max_marks.loc[correct]

    expected.loc[incorrect] = INCORRECT_MARKS

    if not awarded.eq(expected).all():

        raise ResponseFeatureError(
            "Awarded marks are inconsistent "
            "with the scoring policy."
        )

    result["marks_lost"] = (
        max_marks - awarded
    ).astype("Float64")

    result["score_fraction"] = (
        awarded / max_marks
    ).astype("Float64")

    if result["marks_lost"].lt(0).any():

        raise ResponseFeatureError(
            "Marks lost cannot be negative."
        )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def add_response_and_scoring_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Generate all four response and scoring features."""

    result = add_response_features(
        dataframe
    )

    result = add_scoring_features(
        result
    )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result
