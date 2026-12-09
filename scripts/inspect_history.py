
"""Inspect historical performance features."""

import logging

from src.data.loader import load_all_datasets
from src.data.preprocessor import (
    normalize_datasets,
    prepare_attempt_identity,
    prepare_enriched_attempts,
    prepare_timing_attempts,
    prepare_historical_attempts,
)
from src.features.historical_features import (
    HISTORICAL_FEATURE_COLUMNS,
)


def main() -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )

    datasets, _ = normalize_datasets(
        load_all_datasets()
    )

    identified, _ = prepare_attempt_identity(
        datasets
    )

    enriched, _ = prepare_enriched_attempts(
        datasets,
        identified,
    )

    timed, _ = prepare_timing_attempts(
        datasets,
        enriched,
    )

    result, _ = prepare_historical_attempts(
        timed
    )

    print("\nDATASET SHAPE")
    print(result.shape)

    print("\nHISTORICAL FEATURES")

    for column in HISTORICAL_FEATURE_COLUMNS:

        print(
            f"{column:35} "
            f"Missing: {result[column].isna().sum()}"
        )

    print("\nHISTORY BY TEST NUMBER")

    summary = result.groupby(
        "test_number",
        observed=True,
    ).agg(
        records=("attempt_uid", "size"),
        prior_tests=("prior_test_count", "mean"),
        mean_topic_exposure=(
            "prior_topic_questions", "mean"
        ),
        topic_history_rate=(
            "has_topic_history", "mean"
        ),
        sufficient_history_rate=(
            "has_sufficient_topic_history", "mean"
        ),
    )

    print(summary.round(4).to_string())

    first = result.loc[
        result["test_number"].eq(1)
    ]

    print("\nLEAKAGE CHECKS")

    print(
        "First-test records:",
        len(first),
    )

    print(
        "First-test historical exposure:",
        first["prior_topic_questions"].sum(),
    )

    print(
        "First-test accuracy undefined:",
        first["prior_topic_accuracy"].isna().all(),
    )

    print(
        "Unique attempt UIDs:",
        result["attempt_uid"].nunique(),
    )

    print(
        "Duplicate attempt UIDs:",
        result["attempt_uid"].duplicated().sum(),
    )

    print("\nHistorical feature generation completed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
