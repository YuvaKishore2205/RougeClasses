
"""Difficulty-adjusted assessment timing features."""

import numpy as np
import pandas as pd

from src.config import (
    FAST_TIME_RATIO_THRESHOLD,
    UNUSUALLY_FAST_TIME_RATIO_THRESHOLD,
    UNUSUALLY_SLOW_TIME_RATIO_THRESHOLD,
)
from src.data.preprocessing_contracts import (
    require_columns,
    validate_record_preservation,
)
from src.data.preprocessing_models import PreprocessingError
from src.data.relationships import (
    RelationshipError,
    build_expected_time_lookup,
)


TIMING_FEATURE_COLUMNS = (
    "expected_time_seconds",
    "time_ratio",
    "is_fast",
    "is_slow",
    "is_unusually_fast",
    "is_unusually_slow",
)


class TimingFeatureError(PreprocessingError):
    """Raised when timing feature generation fails."""


def validate_recorded_time(
    series: pd.Series,
) -> pd.Series:
    """Validate recorded response durations."""

    numeric = pd.to_numeric(
        series,
        errors="coerce",
    ).astype("Float64")

    finite = np.isfinite(
        numeric.to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    if not finite.all():

        raise TimingFeatureError(
            "Recorded time contains missing "
            "or non-finite values."
        )

    if numeric.lt(0).any():

        raise TimingFeatureError(
            "Recorded time cannot be negative."
        )

    return numeric


def add_expected_time(
    dataframe: pd.DataFrame,
    questions: pd.DataFrame,
) -> pd.DataFrame:
    """Map verified difficulty-level time references."""

    require_columns(
        dataframe,
        ("difficulty",),
        "Expected time generation",
    )

    if "expected_time_seconds" in dataframe.columns:

        raise TimingFeatureError(
            "Expected time feature already exists."
        )

    result = dataframe.copy(deep=True)

    try:

        lookup = build_expected_time_lookup(
            questions
        )

    except RelationshipError as exc:

        raise TimingFeatureError(
            f"Invalid timing reference: {exc}"
        ) from exc

    result["expected_time_seconds"] = (
        result["difficulty"]
        .map(lookup)
        .astype("Float64")
    )

    expected = result["expected_time_seconds"]

    if expected.isna().any():

        raise TimingFeatureError(
            "Missing expected time for difficulty."
        )

    if expected.le(0).any():

        raise TimingFeatureError(
            "Expected time must be positive."
        )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def add_time_ratio(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate actual-to-expected response time."""

    require_columns(
        dataframe,
        (
            "time_taken_seconds",
            "expected_time_seconds",
        ),
        "Time ratio generation",
    )

    if "time_ratio" in dataframe.columns:

        raise TimingFeatureError(
            "Time ratio already exists."
        )

    result = dataframe.copy(deep=True)

    actual = validate_recorded_time(
        result["time_taken_seconds"]
    )

    expected = pd.to_numeric(
        result["expected_time_seconds"],
        errors="coerce",
    ).astype("Float64")

    finite = np.isfinite(
        expected.to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    if (
        not finite.all()
        or expected.le(0).any()
    ):

        raise TimingFeatureError(
            "Expected time must be finite and positive."
        )

    result["time_ratio"] = (
        actual / expected
    ).astype("Float64")

    ratio_finite = np.isfinite(
        result["time_ratio"].to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    if not ratio_finite.all():

        raise TimingFeatureError(
            "Calculated time ratio is non-finite."
        )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def add_timing_indicators(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Generate nullable timing classification flags."""

    require_columns(
        dataframe,
        (
            "time_ratio",
            "is_attempted",
        ),
        "Timing indicator generation",
    )

    result = dataframe.copy(deep=True)

    indicator_columns = (
        "is_fast",
        "is_slow",
        "is_unusually_fast",
        "is_unusually_slow",
    )

    existing = set(
        indicator_columns
    ).intersection(result.columns)

    if existing:

        raise TimingFeatureError(
            f"Timing indicators already exist: {existing}"
        )

    attempted = result[
        "is_attempted"
    ].astype("boolean")

    if attempted.isna().any():

        raise TimingFeatureError(
            "Attempt indicators cannot be missing."
        )

    ratio = pd.to_numeric(
        result["time_ratio"],
        errors="coerce",
    ).astype("Float64")

    finite = np.isfinite(
        ratio.to_numpy(
            dtype=float,
            na_value=np.nan,
        )
    )

    if (
        not finite.all()
        or ratio.lt(0).any()
    ):

        raise TimingFeatureError(
            "Invalid time ratio."
        )

    conditions = {
        "is_fast": ratio.le(
            FAST_TIME_RATIO_THRESHOLD
        ),

        "is_slow": ratio.gt(
            FAST_TIME_RATIO_THRESHOLD
        ),

        "is_unusually_fast": ratio.le(
            UNUSUALLY_FAST_TIME_RATIO_THRESHOLD
        ),

        "is_unusually_slow": ratio.ge(
            UNUSUALLY_SLOW_TIME_RATIO_THRESHOLD
        ),
    }

    for column, condition in conditions.items():

        result[column] = (
            condition
            .astype("boolean")
            .where(attempted, pd.NA)
        )

    attempted_rows = result.loc[attempted]

    exclusive = (
        attempted_rows["is_fast"].astype("Int64")
        + attempted_rows["is_slow"].astype("Int64")
    )

    if not exclusive.eq(1).all():

        raise TimingFeatureError(
            "Fast and slow classifications "
            "are not mutually exclusive."
        )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def add_timing_features(
    dataframe: pd.DataFrame,
    questions: pd.DataFrame,
) -> pd.DataFrame:
    """Generate all six timing intelligence features."""

    result = add_expected_time(
        dataframe,
        questions,
    )

    result = add_time_ratio(result)

    result = add_timing_indicators(result)

    validate_record_preservation(
        dataframe,
        result,
    )

    return result
