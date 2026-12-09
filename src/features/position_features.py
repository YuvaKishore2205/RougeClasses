
"""Relative assessment position and cumulative timing."""

import numpy as np
import pandas as pd

from src.config import (
    EARLY_POSITION_THRESHOLD,
    MIDDLE_POSITION_THRESHOLD,
)
from src.data.preprocessing_contracts import (
    require_columns,
    validate_composite_identity,
    validate_record_preservation,
)
from src.data.preprocessing_models import PreprocessingError
from src.features.timing_features import (
    validate_recorded_time,
)


POSITION_FEATURE_COLUMNS = (
    "position_fraction",
    "position_band",
    "cumulative_time_seconds",
)


class PositionFeatureError(PreprocessingError):
    """Raised when position feature generation fails."""


def validate_position_inputs(
    dataframe: pd.DataFrame,
) -> tuple[pd.Series, pd.Series]:
    """Validate question order and assessment size."""

    require_columns(
        dataframe,
        (
            "test_id",
            "question_order",
            "questions_in_test",
        ),
        "Position feature generation",
    )

    validate_composite_identity(dataframe)

    order = pd.to_numeric(
        dataframe["question_order"],
        errors="coerce",
    ).astype("Float64")

    total = pd.to_numeric(
        dataframe["questions_in_test"],
        errors="coerce",
    ).astype("Float64")

    for name, values in {
        "question_order": order,
        "questions_in_test": total,
    }.items():

        finite = np.isfinite(
            values.to_numpy(
                dtype=float,
                na_value=np.nan,
            )
        )

        if (
            not finite.all()
            or values.le(0).any()
            or values.mod(1).ne(0).any()
        ):

            raise PositionFeatureError(
                f"Invalid positive integer values: {name}"
            )

    if order.gt(total).any():

        raise PositionFeatureError(
            "Question order exceeds assessment size."
        )

    reference = pd.DataFrame({
        "test_id": dataframe["test_id"],
        "total": total,
    })

    inconsistent = (
        reference.groupby(
            "test_id",
            observed=True,
        )["total"]
        .nunique()
        .gt(1)
    )

    if inconsistent.any():

        raise PositionFeatureError(
            "Inconsistent assessment size within a test."
        )

    return order, total


def add_relative_position(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate relative question position and band."""

    result = dataframe.copy(deep=True)

    existing = {
        "position_fraction",
        "position_band",
    }.intersection(result.columns)

    if existing:

        raise PositionFeatureError(
            f"Position features already exist: {existing}"
        )

    order, total = validate_position_inputs(
        result
    )

    fraction = (
        order / total
    ).astype("Float64")

    result["position_fraction"] = fraction

    early = fraction.le(
        EARLY_POSITION_THRESHOLD
    )

    middle = (
        fraction.gt(EARLY_POSITION_THRESHOLD)
        & fraction.le(MIDDLE_POSITION_THRESHOLD)
    )

    result["position_band"] = pd.Series(
        np.select(
            [
                early.to_numpy(dtype=bool),
                middle.to_numpy(dtype=bool),
            ],
            [
                "early",
                "middle",
            ],
            default="late",
        ),
        index=result.index,
        dtype="string",
    )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def add_cumulative_recorded_time(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Calculate cumulative recorded time by question order."""

    require_columns(
        dataframe,
        (
            "test_id",
            "question_order",
            "time_taken_seconds",
        ),
        "Cumulative recorded time generation",
    )

    if "cumulative_time_seconds" in dataframe.columns:

        raise PositionFeatureError(
            "Cumulative time feature already exists."
        )

    validate_composite_identity(dataframe)

    result = dataframe.copy(deep=True)

    actual = validate_recorded_time(
        result["time_taken_seconds"]
    )

    working = pd.DataFrame({
        "test_id": result["test_id"].to_numpy(),

        "question_order": pd.to_numeric(
            result["question_order"]
        ).to_numpy(),

        "recorded_time": actual.to_numpy(
            dtype=float
        ),

        "_original_position": np.arange(
            len(result)
        ),
    })

    working = working.sort_values(
        ["test_id", "question_order"],
        kind="stable",
    )

    working["cumulative_time_seconds"] = (
        working.groupby(
            "test_id",
            sort=False,
            observed=True,
        )["recorded_time"]
        .cumsum()
    )

    working = working.sort_values(
        "_original_position"
    )

    result["cumulative_time_seconds"] = pd.array(
        working["cumulative_time_seconds"],
        dtype="Float64",
    )

    if not np.isfinite(
        result["cumulative_time_seconds"]
        .to_numpy(dtype=float)
    ).all():

        raise PositionFeatureError(
            "Cumulative recorded time is non-finite."
        )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def add_position_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Generate all three assessment position features."""

    result = add_relative_position(
        dataframe
    )

    result = add_cumulative_recorded_time(
        result
    )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result
