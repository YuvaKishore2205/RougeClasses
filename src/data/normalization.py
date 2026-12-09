
"""Reusable data normalization utilities."""

import numpy as np
import pandas as pd

from src.data.preprocessing_models import (
    PreprocessingError,
)


def normalize_string(
    series: pd.Series,
    strip: bool = True,
    nullable: bool = False,
) -> pd.Series:
    """Normalize text while preserving missing values."""

    result = series.astype("string")

    if strip:
        result = result.str.strip()

    blank_mask = (
        result.str.strip()
        .eq("")
        .fillna(False)
    )

    result = result.mask(
        blank_mask,
        pd.NA,
    )

    if not nullable and result.isna().any():

        raise PreprocessingError(
            f"{series.name}: missing required text values."
        )

    return result


def normalize_identifier(
    series: pd.Series,
) -> pd.Series:
    """Preserve original identifier text."""

    result = series.astype("string")

    missing = (
        result.isna()
        | result.str.strip()
        .eq("")
        .fillna(False)
    )

    if missing.any():

        raise PreprocessingError(
            f"{series.name}: missing identifier values."
        )

    return result


def normalize_category(
    series: pd.Series,
    allowed_values: tuple[str, ...],
) -> pd.Series:
    """Normalize categories to canonical values."""

    result = normalize_string(series)

    canonical_mapping = {
        value.casefold(): value
        for value in allowed_values
    }

    normalized = (
        result.str.casefold()
        .map(canonical_mapping)
        .astype("string")
    )

    invalid = normalized.isna()

    if invalid.any():

        invalid_values = (
            result[invalid]
            .drop_duplicates()
            .head(5)
            .tolist()
        )

        raise PreprocessingError(
            f"{series.name}: invalid categories: "
            f"{invalid_values}"
        )

    return normalized


def normalize_numeric(
    series: pd.Series,
    nullable: bool = False,
) -> pd.Series:
    """Convert values into nullable floating-point numbers."""

    converted = pd.to_numeric(
        series,
        errors="coerce",
    )

    invalid = (
        series.notna()
        & converted.isna()
    )

    if invalid.any():

        raise PreprocessingError(
            f"{series.name}: "
            f"{int(invalid.sum())} invalid numeric values."
        )

    result = converted.astype("Float64")

    finite = pd.Series(
        np.isfinite(
            result.to_numpy(
                dtype=float,
                na_value=np.nan,
            )
        ),
        index=result.index,
    )

    non_finite = (
        result.notna()
        & ~finite
    )

    if non_finite.any():

        raise PreprocessingError(
            f"{series.name}: non-finite numeric values."
        )

    if not nullable and result.isna().any():

        raise PreprocessingError(
            f"{series.name}: missing numeric values."
        )

    return result


def normalize_integer(
    series: pd.Series,
    nullable: bool = False,
) -> pd.Series:
    """Normalize integer values without silent truncation."""

    numeric = normalize_numeric(
        series,
        nullable=nullable,
    )

    fractional = (
        numeric.notna()
        & numeric.mod(1)
        .ne(0)
        .fillna(False)
    )

    if fractional.any():

        raise PreprocessingError(
            f"{series.name}: fractional values "
            "found in an integer column."
        )

    try:

        return numeric.astype("Int64")

    except (TypeError, ValueError, OverflowError) as exc:

        raise PreprocessingError(
            f"{series.name}: integer conversion failed."
        ) from exc


def normalize_boolean(
    series: pd.Series,
    nullable: bool = False,
) -> pd.Series:
    """Normalize supported Boolean representations."""

    mapping = {
        "true": True,
        "false": False,
        "1": True,
        "0": False,
        "1.0": True,
        "0.0": False,
    }

    text = (
        series.astype("string")
        .str.strip()
        .str.lower()
    )

    result = (
        text.map(mapping)
        .astype("boolean")
    )

    invalid = (
        series.notna()
        & result.isna()
    )

    if invalid.any():

        raise PreprocessingError(
            f"{series.name}: invalid Boolean values."
        )

    if not nullable and result.isna().any():

        raise PreprocessingError(
            f"{series.name}: missing Boolean values."
        )

    return result


def normalize_date(
    series: pd.Series,
    nullable: bool = False,
) -> pd.Series:
    """Convert assessment dates to datetime values."""

    result = pd.to_datetime(
        series,
        format="%Y-%m-%d",
        errors="coerce",
    )

    invalid = (
        series.notna()
        & result.isna()
    )

    if invalid.any():

        raise PreprocessingError(
            f"{series.name}: invalid date values."
        )

    if not nullable and result.isna().any():

        raise PreprocessingError(
            f"{series.name}: missing date values."
        )

    return result.astype("datetime64[ns]")


def normalize_option(
    series: pd.Series,
    nullable: bool = False,
) -> pd.Series:
    """Normalize multiple-choice answer options."""

    result = normalize_string(
        series,
        nullable=nullable,
    ).str.upper()

    invalid = (
        result.notna()
        & ~result.isin(
            ["A", "B", "C", "D"]
        )
    )

    if invalid.any():

        raise PreprocessingError(
            f"{series.name}: invalid answer options."
        )

    return result
