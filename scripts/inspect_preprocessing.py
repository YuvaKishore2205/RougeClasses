
"""Inspect normalized assessment datasets."""

import logging

import pandas as pd

from src.data.loader import (
    DataLoadingError,
    load_all_datasets,
)
from src.data.preprocessing_models import (
    PreprocessingError,
)
from src.data.preprocessor import normalize_datasets


def main() -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )

    print("=" * 65)

    print("ROUGECLASSES DATA NORMALIZATION")

    print("=" * 65)

    try:

        original = load_all_datasets()

        normalized, stages = normalize_datasets(
            original
        )

    except (
        DataLoadingError,
        PreprocessingError,
    ) as exc:

        print(f"Preprocessing failed: {exc}")

        return 1

    print("\nDATASET PRESERVATION")

    records = []

    for name, dataframe in (
        normalized.as_dict().items()
    ):

        records.append({
            "Dataset": name,
            "Original rows": len(
                original.get(name)
            ),
            "Normalized rows": len(dataframe),
            "Columns": len(dataframe.columns),
        })

    print(
        pd.DataFrame(records)
        .to_string(index=False)
    )

    print("\nATTEMPT DATA TYPES")

    dtype_comparison = pd.DataFrame({
        "Original": (
            original.attempts.dtypes
            .astype(str)
        ),
        "Normalized": (
            normalized.attempts.dtypes
            .astype(str)
        ),
    })

    print(dtype_comparison.to_string())

    print("\nRESPONSE DISTRIBUTION")

    print(
        normalized.attempts[
            "response_status"
        ].value_counts().to_string()
    )

    print("\nINTEGRITY CHECKS")

    attempts = normalized.attempts

    print(
        "Original attempt rows:",
        len(original.attempts),
    )

    print(
        "Normalized attempt rows:",
        len(attempts),
    )

    print(
        "Missing selected options:",
        attempts["selected_option"].isna().sum(),
    )

    print(
        "Skipped responses:",
        attempts["is_skipped"].sum(),
    )

    print(
        "Distinct original attempt IDs:",
        attempts["attempt_id"].nunique(),
    )

    print(
        "Distinct original question IDs:",
        attempts["question_id"].nunique(),
    )

    print(
        "Composite identity duplicates:",
        attempts.duplicated(
            subset=[
                "test_id",
                "question_order",
            ]
        ).sum(),
    )

    print(
        "Original total marks:",
        original.attempts[
            "marks_awarded"
        ].sum(),
    )

    print(
        "Normalized total marks:",
        attempts["marks_awarded"].sum(),
    )

    print("\nEXECUTION STAGES")

    stage_dataframe = pd.DataFrame([
        stage.to_dict()
        for stage in stages
    ])

    print(
        stage_dataframe.to_string(
            index=False
        )
    )

    print("\nNormalization completed successfully.")

    print(
        "No original CSV files were modified."
    )

    print(
        "Normalized data remains in memory."
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
