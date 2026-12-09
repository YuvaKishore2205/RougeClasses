
"""Inspect assessment timing and position features."""

import logging

import pandas as pd

from src.data.loader import (
    DataLoadingError,
    load_all_datasets,
)
from src.data.preprocessing_models import PreprocessingError
from src.data.preprocessor import (
    normalize_datasets,
    prepare_attempt_identity,
    prepare_enriched_attempts,
    prepare_timing_attempts,
)
from src.features.position_features import (
    POSITION_FEATURE_COLUMNS,
)
from src.features.timing_features import (
    TIMING_FEATURE_COLUMNS,
)


def main() -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )

    print("=" * 65)
    print("ROUGECLASSES TIMING FEATURE ENGINEERING")
    print("=" * 65)

    try:

        original = load_all_datasets()

        normalized, _ = normalize_datasets(
            original
        )

        identified, _ = prepare_attempt_identity(
            normalized
        )

        enriched, _ = prepare_enriched_attempts(
            normalized,
            identified,
        )

        result, stages = prepare_timing_attempts(
            normalized,
            enriched,
        )

    except (
        DataLoadingError,
        PreprocessingError,
    ) as exc:

        print(f"Timing generation failed: {exc}")

        return 1

    print("\nDATASET SHAPES")

    print("Enriched:", enriched.shape)
    print("Timing enriched:", result.shape)

    print("\nEXPECTED TIME REFERENCES")

    print(
        result.groupby(
            "difficulty",
            observed=True,
        )["expected_time_seconds"]
        .unique()
        .to_string()
    )

    print("\nGENERATED FEATURES")

    for column in (
        *TIMING_FEATURE_COLUMNS,
        *POSITION_FEATURE_COLUMNS,
    ):

        print(
            f"{column:28} "
            f"{str(result[column].dtype):12} "
            f"Missing: {result[column].isna().sum()}"
        )

    attempted = result.loc[
        result["is_attempted"]
    ]

    print("\nATTEMPTED RESPONSE TIMING")

    print("Attempted:", len(attempted))

    print("Fast:", attempted["is_fast"].sum())

    print("Slow:", attempted["is_slow"].sum())

    print(
        "Unusually fast:",
        attempted["is_unusually_fast"].sum(),
    )

    print(
        "Unusually slow:",
        attempted["is_unusually_slow"].sum(),
    )

    print("\nTIMING RATIO DISTRIBUTION")

    print(
        attempted["time_ratio"]
        .describe()
        .to_string()
    )

    print("\nASSESSMENT POSITION DISTRIBUTION")

    print(
        result["position_band"]
        .value_counts()
        .reindex(
            ["early", "middle", "late"],
            fill_value=0,
        )
        .to_string()
    )

    print("\nTIMING BY DIFFICULTY")

    print(
        attempted.groupby(
            "difficulty",
            observed=True,
        ).agg(
            attempts=("attempt_uid", "size"),
            mean_time=("time_taken_seconds", "mean"),
            mean_ratio=("time_ratio", "mean"),
            fast_rate=("is_fast", "mean"),
        ).round(4).to_string()
    )

    print("\nTIMING BY RESPONSE STATUS")

    print(
        result.groupby(
            "response_status",
            observed=True,
        ).agg(
            records=("attempt_uid", "size"),
            mean_time=("time_taken_seconds", "mean"),
            mean_ratio=("time_ratio", "mean"),
        ).round(4).to_string()
    )

    print("\nCUMULATIVE TIME CONSERVATION")

    total_time = result.groupby(
        "test_id",
        observed=True,
    )["time_taken_seconds"].sum()

    cumulative = result.groupby(
        "test_id",
        observed=True,
    )["cumulative_time_seconds"].max()

    matches = (
        total_time.astype(float)
        .sub(cumulative.astype(float))
        .abs()
        .lt(1e-8)
    )

    print("Tests checked:", len(matches))
    print("Matching totals:", matches.sum())

    print("\nEXECUTION STAGES")

    print(
        pd.DataFrame([
            stage.to_dict()
            for stage in stages
        ]).to_string(index=False)
    )

    print("\nINTEGRITY CHECKS")

    print(
        "Unique attempt UIDs:",
        result["attempt_uid"].nunique(),
    )

    print(
        "Duplicate attempt UIDs:",
        result["attempt_uid"].duplicated().sum(),
    )

    print(
        "All attempted answers classified:",
        attempted["is_fast"].sum()
        + attempted["is_slow"].sum()
        == len(attempted),
    )

    print(
        "\nTiming feature engineering completed."
    )

    print(
        "Timing classifications are heuristic indicators."
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
