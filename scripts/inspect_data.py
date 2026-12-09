
"""Inspect the supplied RougeClasses assessment datasets."""

import logging

from src.config import EXPECTED_DATASET_SHAPES
from src.data.loader import (
    DataLoadingError,
    load_all_datasets,
)


def configure_logging() -> None:
    """Configure console logging."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s | %(message)s",
    )


def main() -> int:
    """Load and inspect all assessment datasets."""

    configure_logging()

    print("=" * 65)
    print("ROUGECLASSES - DATASET INSPECTION")
    print("=" * 65)

    try:
        datasets = load_all_datasets()

    except DataLoadingError as exc:
        print(f"\nLoading failed: {exc}")
        return 1

    for name, dataframe in datasets.as_dict().items():

        print("\n" + "-" * 65)
        print(f"DATASET: {name.upper()}")
        print("-" * 65)

        rows, columns = dataframe.shape

        print(f"Rows: {rows:,}")
        print(f"Columns: {columns}")

        expected_shape = EXPECTED_DATASET_SHAPES.get(name)

        print(f"Expected shape: {expected_shape}")

        if dataframe.shape == expected_shape:
            print("Snapshot shape: MATCH")
        else:
            print("Snapshot shape: DIFFERENT")

        print("\nColumn names:")

        for column in dataframe.columns:
            print(f"  - {column}")

        print("\nData types:")
        print(dataframe.dtypes.to_string())

        print("\nMissing values:")

        missing_values = dataframe.isna().sum()
        missing_values = missing_values[
            missing_values > 0
        ]

        if missing_values.empty:
            print("  No missing values detected.")
        else:
            print(missing_values.to_string())

        print("\nExact duplicate rows:")
        print(int(dataframe.duplicated().sum()))

        memory_mb = (
            dataframe.memory_usage(deep=True).sum()
            / (1024 ** 2)
        )

        print(f"\nMemory usage: {memory_mb:.2f} MB")

    print("\n" + "=" * 65)
    print("DATASET INSPECTION COMPLETED")
    print("Full data validation is not performed yet.")
    print("=" * 65)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
