
"""Safe dataset relationships and reference lookups."""

import numpy as np
import pandas as pd

from src.config import DIFFICULTY_LEVELS


class RelationshipError(ValueError):
    """Raised when a dataset relationship is unsafe."""


def safe_many_to_one_merge(
    left: pd.DataFrame,
    right: pd.DataFrame,
    on: str | list[str],
    suffixes: tuple[str, str] = ("", "_reference"),
) -> pd.DataFrame:
    """Merge records without allowing row multiplication."""

    keys = [on] if isinstance(on, str) else on

    for key in keys:
        if key not in left.columns:
            raise RelationshipError(
                f"Missing left join column: {key}"
            )

        if key not in right.columns:
            raise RelationshipError(
                f"Missing right join column: {key}"
            )

    for dataframe in (left, right):
        for key in keys:
            values = dataframe[key]

            missing = (
                values.isna()
                | values.astype("string")
                .str.strip()
                .eq("")
                .fillna(False)
            )

            if missing.any():
                raise RelationshipError(
                    f"Join key contains missing values: {key}"
                )

    if right.duplicated(subset=keys).any():
        raise RelationshipError(
            f"Reference keys are not unique: {keys}"
        )

    original_rows = len(left)

    try:
        merged = left.merge(
            right,
            on=keys,
            how="left",
            validate="many_to_one",
            suffixes=suffixes,
            indicator=True,
        )

    except pd.errors.MergeError as exc:
        raise RelationshipError(
            f"Unsafe merge: {exc}"
        ) from exc

    if len(merged) != original_rows:
        raise RelationshipError(
            "Merge unexpectedly changed the row count."
        )

    unmatched = merged["_merge"].ne("both")

    if unmatched.any():
        raise RelationshipError(
            f"Merge contains {int(unmatched.sum())} "
            "unmatched records."
        )

    return merged.drop(columns="_merge")


def build_expected_time_lookup(
    questions: pd.DataFrame,
) -> dict[str, float]:
    """Derive verified expected times by difficulty."""

    required = {
        "difficulty",
        "expected_time_seconds",
    }

    missing = required - set(questions.columns)

    if missing:
        raise RelationshipError(
            f"Missing timing columns: {sorted(missing)}"
        )

    reference = questions[
        ["difficulty", "expected_time_seconds"]
    ].copy()

    reference["expected_time_seconds"] = pd.to_numeric(
        reference["expected_time_seconds"],
        errors="coerce",
    )

    times = reference["expected_time_seconds"]

    valid = (
        times.notna()
        & np.isfinite(times)
        & times.gt(0)
    )

    if not valid.all():
        raise RelationshipError(
            "Expected times must be finite and positive."
        )

    if not reference["difficulty"].isin(
        DIFFICULTY_LEVELS
    ).all():
        raise RelationshipError(
            "Unexpected difficulty values in question metadata."
        )

    lookup = {}

    for difficulty in DIFFICULTY_LEVELS:

        values = reference.loc[
            reference["difficulty"].eq(difficulty),
            "expected_time_seconds",
        ].unique()

        if len(values) != 1:
            raise RelationshipError(
                f"Difficulty '{difficulty}' does not have "
                "one consistent expected-time value."
            )

        lookup[difficulty] = float(values[0])

    return lookup


def estimate_join_size(
    left: pd.DataFrame,
    right: pd.DataFrame,
    key: str,
) -> int:
    """Estimate inner join size without materializing it."""

    left_counts = left[key].value_counts(dropna=False)

    right_counts = right[key].value_counts(dropna=False)

    common = left_counts.to_frame("left_count").join(
        right_counts.to_frame("right_count"),
        how="inner",
    )

    return int(
        (
            common["left_count"]
            * common["right_count"]
        ).sum()
    )
