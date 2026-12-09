
"""Dataset profiling and content fingerprinting."""

import hashlib
from pathlib import Path

import pandas as pd


PRIMARY_KEYS = {
    "students": "student_id",
    "tests": "test_id",
    "questions": "question_id",
    "attempts": "attempt_id",
}


def calculate_sha256(
    file_path: Path,
    chunk_size: int = 65536,
) -> str:
    """Calculate a file fingerprint without loading it entirely."""

    file_path = Path(file_path)

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    hasher = hashlib.sha256()

    with file_path.open("rb") as file:

        while chunk := file.read(chunk_size):
            hasher.update(chunk)

    return hasher.hexdigest()


def profile_file(file_path: Path) -> dict:
    """Collect file-level metadata."""

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    return {
        "filename": file_path.name,
        "size_bytes": file_path.stat().st_size,
        "sha256": calculate_sha256(file_path),
    }


def profile_dataframe(
    dataframe: pd.DataFrame,
    dataset_name: str,
) -> dict:
    """Collect structural statistics for a dataset."""

    row_count = len(dataframe)

    column_profiles = {}

    for column in dataframe.columns:

        series = dataframe[column]

        missing = (
            series.isna()
            | series.astype("string")
            .str.strip()
            .eq("")
            .fillna(False)
        )

        missing_count = int(missing.sum())

        column_profiles[column] = {
            "dtype": str(series.dtype),
            "missing_count": missing_count,
            "missing_percentage": (
                missing_count / row_count * 100
                if row_count
                else None
            ),
            "distinct_non_null_values": int(
                series.loc[~missing].nunique()
            ),
        }

    profile = {
        "dataset": dataset_name,
        "rows": row_count,
        "columns": len(dataframe.columns),
        "column_names": list(dataframe.columns),
        "memory_bytes": int(
            dataframe.memory_usage(deep=True).sum()
        ),
        "exact_duplicate_rows": int(
            dataframe.duplicated().sum()
        ),
        "total_missing_values": sum(
            column["missing_count"]
            for column in column_profiles.values()
        ),
        "column_profiles": column_profiles,
    }

    primary_key = PRIMARY_KEYS.get(dataset_name)

    if primary_key in dataframe.columns:

        values = dataframe[primary_key]

        missing_keys = (
            values.isna()
            | values.astype("string")
            .str.strip()
            .eq("")
            .fillna(False)
        )

        non_missing = values.loc[~missing_keys]

        profile["primary_key"] = {
            "column": primary_key,
            "distinct_values": int(
                non_missing.nunique()
            ),
            "missing_values": int(
                missing_keys.sum()
            ),
            "duplicate_rows_affected": int(
                non_missing.duplicated(
                    keep=False
                ).sum()
            ),
            "excess_duplicate_records": int(
                non_missing.duplicated().sum()
            ),
            "is_unique": bool(
                not missing_keys.any()
                and non_missing.is_unique
            ),
        }

    if dataset_name == "attempts":

        composite_key = [
            "test_id",
            "question_order",
        ]

        if all(
            key in dataframe.columns
            for key in composite_key
        ):

            key_frame = dataframe[composite_key]

            missing_composite = (
                key_frame.isna()
                | key_frame.astype("string")
                .apply(lambda col: col.str.strip().eq(""))
                .fillna(False)
            ).any(axis=1)

            duplicates = key_frame.duplicated(
                keep=False
            )

            profile["composite_key"] = {
                "columns": composite_key,
                "missing_rows": int(
                    missing_composite.sum()
                ),
                "duplicate_rows_affected": int(
                    duplicates.sum()
                ),
                "is_unique": bool(
                    not duplicates.any()
                    and not missing_composite.any()
                ),
            }

    return profile


def profile_all_datasets(
    datasets,
    raw_data_dir: Path,
) -> dict:
    """Profile all loaded datasets and their source files."""

    raw_data_dir = Path(raw_data_dir)

    profiles = {}

    for name, dataframe in datasets.as_dict().items():

        file_path = raw_data_dir / f"{name}.csv"

        profiles[name] = {
            "file": profile_file(file_path),
            "dataframe": profile_dataframe(
                dataframe,
                name,
            ),
        }

    return profiles
