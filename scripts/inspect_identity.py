
"""Inspect generated assessment attempt identities."""

import logging

import pandas as pd

from src.data.identity import (
    summarize_attempt_identity,
    validate_attempt_uids,
)
from src.data.loader import (
    DataLoadingError,
    load_all_datasets,
)
from src.data.preprocessing_models import (
    PreprocessingError,
)
from src.data.preprocessor import (
    normalize_datasets,
    prepare_attempt_identity,
)


def main() -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )

    print("=" * 65)

    print("ROUGECLASSES ATTEMPT IDENTITY GENERATION")

    print("=" * 65)

    try:

        original = load_all_datasets()

        normalized, _ = normalize_datasets(
            original
        )

        identified, stage = prepare_attempt_identity(
            normalized
        )

        validate_attempt_uids(
            identified
        )

        summary = summarize_attempt_identity(
            identified
        )

    except (
        DataLoadingError,
        PreprocessingError,
    ) as exc:

        print(f"Identity generation failed: {exc}")

        return 1

    print("\nIDENTITY QUALITY SUMMARY")

    for name, value in summary.items():

        if name == "identity_coverage":

            print(f"{name:35} {value:.2%}")

        else:

            print(f"{name:35} {value}")

    print("\nSAMPLE GENERATED IDENTITIES")

    display_columns = [
        "attempt_id",
        "test_id",
        "question_order",
        "question_id",
        "attempt_uid",
    ]

    print(
        identified[display_columns]
        .head(10)
        .to_string(index=False)
    )

    print("\nDATASET SHAPES")

    print(
        "Original attempts:",
        original.attempts.shape,
    )

    print(
        "Normalized attempts:",
        normalized.attempts.shape,
    )

    print(
        "Identified attempts:",
        identified.shape,
    )

    print("\nEXECUTION STAGE")

    print(
        pd.DataFrame([
            stage.to_dict()
        ]).to_string(index=False)
    )

    print(
        "\nAttempt identity generation completed."
    )

    print(
        "Original identifiers remain unchanged."
    )

    print(
        "No raw files were modified."
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
