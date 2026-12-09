
"""Inspect contextual and scoring enrichment."""

import logging

import pandas as pd

from src.data.enrichment import CONTEXT_COLUMNS
from src.data.loader import (
    DataLoadingError,
    load_all_datasets,
)
from src.data.preprocessing_models import PreprocessingError
from src.data.preprocessor import (
    normalize_datasets,
    prepare_attempt_identity,
    prepare_enriched_attempts,
)
from src.features.response_features import (
    RESPONSE_FEATURE_COLUMNS,
    SCORING_FEATURE_COLUMNS,
)


def main() -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )

    print("=" * 65)
    print("ROUGECLASSES SAFE DATASET ENRICHMENT")
    print("=" * 65)

    try:

        original = load_all_datasets()

        normalized, _ = normalize_datasets(
            original
        )

        identified, _ = prepare_attempt_identity(
            normalized
        )

        enriched, stages = prepare_enriched_attempts(
            normalized,
            identified,
        )

    except (
        DataLoadingError,
        PreprocessingError,
    ) as exc:

        print(f"Enrichment failed: {exc}")

        return 1

    print("\nDATASET SHAPES")

    print("Original:", original.attempts.shape)
    print("Identified:", identified.shape)
    print("Enriched:", enriched.shape)

    print("\nGENERATED FEATURES")

    new_columns = [
        *CONTEXT_COLUMNS,
        *RESPONSE_FEATURE_COLUMNS,
        *SCORING_FEATURE_COLUMNS,
    ]

    for column in new_columns:

        print(
            f"{column:25} "
            f"{str(enriched[column].dtype):12} "
            f"Missing: {enriched[column].isna().sum()}"
        )

    print("\nRESPONSE SUMMARY")

    print("Correct:", enriched["is_correct"].sum())
    print("Incorrect:", enriched["is_incorrect"].sum())
    print("Skipped:", enriched["is_skipped"].sum())
    print("Attempted:", enriched["is_attempted"].sum())

    print("\nSCORING SUMMARY")

    print(
        "Maximum possible marks:",
        enriched["max_marks"].sum(),
    )

    print(
        "Awarded marks:",
        enriched["marks_awarded"].sum(),
    )

    print(
        "Marks lost:",
        enriched["marks_lost"].sum(),
    )

    print(
        "Mean score fraction:",
        round(enriched["score_fraction"].mean(), 6),
    )

    print("\nBATCH DISTRIBUTION")

    batch_summary = (
        enriched.groupby(
            ["exam_track", "batch_id"],
            observed=True,
        )
        .agg(
            students=("student_id", "nunique"),
            attempts=("attempt_uid", "size"),
            score=("marks_awarded", "sum"),
        )
        .reset_index()
    )

    print(
        batch_summary.to_string(index=False)
    )

    print("\nRESPONSE AND SCORING FEATURES")

    print(
        enriched.groupby(
            "response_status",
            observed=True,
        )[
            [
                "marks_awarded",
                "marks_lost",
                "score_fraction",
            ]
        ].mean().to_string()
    )

    print("\nINTEGRITY CHECKS")

    print(
        "Unique attempt UIDs:",
        enriched["attempt_uid"].nunique(),
    )

    print(
        "Duplicate attempt UIDs:",
        enriched["attempt_uid"].duplicated().sum(),
    )

    print(
        "Missing contextual values:",
        enriched[list(CONTEXT_COLUMNS)]
        .isna().sum().sum(),
    )

    print("\nEXECUTION STAGES")

    print(
        pd.DataFrame([
            stage.to_dict()
            for stage in stages
        ]).to_string(index=False)
    )

    print("\nDataset enrichment completed successfully.")

    print("No direct question ID join was performed.")

    print("No raw files were modified.")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
