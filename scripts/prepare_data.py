
"""Generate the complete intelligence-ready dataset."""

import logging

from time import perf_counter

import pandas as pd

from src.config import (
    RAW_DATA_DIR,
    ENRICHED_ATTEMPTS_PATH,
    PREPROCESSING_REPORT_PATH,
    ensure_output_directories,
)
from src.data.loader import (
    DataLoadingError,
    load_all_datasets,
)
from src.data.preprocessing_models import PreprocessingError
from src.data.preprocessor import (
    build_intelligence_dataset,
)
from src.data.quality_report import (
    capture_fingerprints,
)
from src.data.processed_store import (
    build_preprocessing_report,
    save_processed_dataset,
    save_preprocessing_report,
    load_processed_attempts,
)


def main() -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )

    start = perf_counter()

    print("=" * 70)
    print("ROUGECLASSES INTELLIGENCE DATA PREPARATION")
    print("=" * 70)

    try:

        ensure_output_directories()

        fingerprints = capture_fingerprints(
            RAW_DATA_DIR
        )

        datasets = load_all_datasets()

        dataframe, stages = (
            build_intelligence_dataset(datasets)
        )

        if capture_fingerprints(
            RAW_DATA_DIR
        ) != fingerprints:

            raise PreprocessingError(
                "Raw datasets changed during preprocessing."
            )

        dataset_path = save_processed_dataset(
            dataframe,
            ENRICHED_ATTEMPTS_PATH,
        )

        report = build_preprocessing_report(
            dataframe,
            stages,
            fingerprints,
            dataset_path,
        )

        report_path = save_preprocessing_report(
            report,
            PREPROCESSING_REPORT_PATH,
        )

        restored = load_processed_attempts()

        pd.testing.assert_frame_equal(
            dataframe.reset_index(drop=True),
            restored.reset_index(drop=True),
            check_dtype=False,
            check_exact=False,
            rtol=1e-9,
            atol=1e-9,
        )

    except (
        DataLoadingError,
        PreprocessingError,
        OSError,
        ValueError,
        KeyError,
        AssertionError,
    ) as exc:

        print(f"\nPreprocessing failed: {exc}")

        return 1

    print("\nPIPELINE STAGES")

    print(
        pd.DataFrame([
            stage.to_dict()
            for stage in stages
        ]).to_string(index=False)
    )

    print("\nFINAL DATASET")

    print("Rows:", len(restored))
    print("Columns:", len(restored.columns))

    print(
        "Unique students:",
        restored["student_id"].nunique(),
    )

    print(
        "Unique tests:",
        restored["test_id"].nunique(),
    )

    print(
        "Unique attempt UIDs:",
        restored["attempt_uid"].nunique(),
    )

    print(
        "Duplicate attempt UIDs:",
        restored["attempt_uid"].duplicated().sum(),
    )

    print("\nGENERATED FILES")

    print(dataset_path)
    print(report_path)

    print(
        "\nCSV round-trip verification: PASSED"
    )

    print(
        "Execution time:",
        round(perf_counter() - start, 2),
        "seconds",
    )

    print(
        "\nIntelligence-ready dataset generated successfully."
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
