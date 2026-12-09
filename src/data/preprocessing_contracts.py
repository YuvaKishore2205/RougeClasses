
"""Input and output contracts for assessment preprocessing."""

import pandas as pd

from src.data.preprocessing_models import (
    FeatureContractError,
    RecordPreservationError,
)
from src.data.schemas import ATTEMPTS_SCHEMA
from src.features.feature_registry import (
    FEATURES,
    get_feature_names,
)


RAW_ATTEMPT_COLUMNS = tuple(
    ATTEMPTS_SCHEMA.required_columns
)

ENRICHED_ATTEMPT_COLUMNS = (
    RAW_ATTEMPT_COLUMNS
    + get_feature_names()
)

ATTEMPT_IDENTITY_COLUMNS = (
    "test_id",
    "question_order",
)


def require_columns(
    dataframe: pd.DataFrame,
    required_columns: tuple[str, ...],
    stage: str,
) -> None:
    """Reject missing or duplicate column names."""

    if dataframe.columns.duplicated().any():

        raise FeatureContractError(
            f"{stage}: duplicate column names detected."
        )

    missing = sorted(
        set(required_columns)
        - set(dataframe.columns)
    )

    if missing:

        raise FeatureContractError(
            f"{stage}: missing columns: {missing}"
        )


def validate_raw_attempt_contract(
    dataframe: pd.DataFrame,
) -> None:
    """Verify structural preprocessing prerequisites."""

    require_columns(
        dataframe,
        RAW_ATTEMPT_COLUMNS,
        "Raw attempt contract",
    )

    if dataframe.empty:

        raise FeatureContractError(
            "Raw attempt dataset is empty."
        )

    validate_composite_identity(dataframe)



def validate_composite_identity(
    dataframe: pd.DataFrame,
) -> None:
    """Verify complete and unique normalized attempt keys."""

    require_columns(
        dataframe,
        ATTEMPT_IDENTITY_COLUMNS,
        "Attempt identity contract",
    )

    keys = dataframe[
        list(ATTEMPT_IDENTITY_COLUMNS)
    ].copy()

    for column in ATTEMPT_IDENTITY_COLUMNS:

        missing = (
            keys[column].isna()
            | keys[column]
            .astype("string")
            .str.strip()
            .eq("")
            .fillna(False)
        )

        if missing.any():

            raise FeatureContractError(
                f"Missing composite key values: {column}"
            )

    keys["test_id"] = (
        keys["test_id"].astype("string")
    )

    try:

        orders = pd.to_numeric(
            keys["question_order"],
            errors="raise",
        )

        keys["question_order"] = (
            orders.astype("Int64")
        )

    except (
        ValueError,
        TypeError,
        OverflowError,
    ) as exc:

        raise FeatureContractError(
            "Question order must contain valid integers."
        ) from exc

    if keys["question_order"].isna().any():

        raise FeatureContractError(
            "Question order cannot be missing."
        )

    if keys["question_order"].le(0).any():

        raise FeatureContractError(
            "Question order must be positive."
        )

    duplicate_mask = keys.duplicated(
        keep=False
    )

    if duplicate_mask.any():

        raise FeatureContractError(
            "Composite attempt key is not unique. "
            f"Affected rows: {int(duplicate_mask.sum())}"
        )



def validate_record_preservation(
    original: pd.DataFrame,
    transformed: pd.DataFrame,
) -> None:
    """Verify preservation of original attempt identities."""

    if len(original) != len(transformed):

        raise RecordPreservationError(
            "Attempt row count changed during preprocessing. "
            f"Original: {len(original)}. "
            f"Transformed: {len(transformed)}."
        )

    validate_composite_identity(original)

    validate_composite_identity(transformed)

    def normalized_keys(frame):

        keys = frame[
            list(ATTEMPT_IDENTITY_COLUMNS)
        ].copy()

        keys["test_id"] = (
            keys["test_id"].astype("string")
        )

        keys["question_order"] = pd.to_numeric(
            keys["question_order"],
            errors="raise",
        ).astype("Int64")

        return pd.MultiIndex.from_frame(keys)

    original_keys = normalized_keys(original)

    transformed_keys = normalized_keys(transformed)

    missing_keys = original_keys.difference(
        transformed_keys
    )

    added_keys = transformed_keys.difference(
        original_keys
    )

    if len(missing_keys) or len(added_keys):

        raise RecordPreservationError(
            "Attempt identities changed. "
            f"Missing keys: {len(missing_keys)}. "
            f"Unexpected keys: {len(added_keys)}."
        )


def validate_feature_dtypes(
    dataframe: pd.DataFrame,
) -> None:
    """Verify engineered feature data types."""

    mismatches = []

    for feature in FEATURES:

        if feature.name not in dataframe.columns:
            continue

        actual_dtype = str(
            dataframe[feature.name].dtype
        )

        if actual_dtype != feature.dtype:

            mismatches.append(
                f"{feature.name}: expected "
                f"{feature.dtype}, got {actual_dtype}"
            )

    if mismatches:

        raise FeatureContractError(
            "Feature dtype mismatches: "
            + "; ".join(mismatches)
        )


def validate_feature_nullability(
    dataframe: pd.DataFrame,
) -> None:
    """Reject missing values in non-nullable features."""

    violations = []

    for feature in FEATURES:

        if feature.nullable:
            continue

        if feature.name not in dataframe.columns:
            continue

        series = dataframe[feature.name]

        missing = series.isna()

        if feature.dtype == "string":

            missing = (
                missing
                | series.str.strip()
                .eq("")
                .fillna(False)
            )

        if missing.any():

            violations.append(
                f"{feature.name}: "
                f"{int(missing.sum())} missing values"
            )

    if violations:

        raise FeatureContractError(
            "Non-nullable feature violations: "
            + "; ".join(violations)
        )


def validate_enriched_attempt_contract(
    dataframe: pd.DataFrame,
    original: pd.DataFrame | None = None,
) -> None:
    """Validate the final intelligence-ready dataset."""

    require_columns(
        dataframe,
        ENRICHED_ATTEMPT_COLUMNS,
        "Enriched attempt contract",
    )

    if dataframe.empty:

        raise FeatureContractError(
            "Enriched attempt dataset is empty."
        )

    validate_composite_identity(dataframe)

    validate_feature_dtypes(dataframe)

    validate_feature_nullability(dataframe)

    if not dataframe["attempt_uid"].is_unique:

        raise FeatureContractError(
            "Internal attempt identifiers are not unique."
        )

    if original is not None:

        validate_record_preservation(
            original,
            dataframe,
        )
