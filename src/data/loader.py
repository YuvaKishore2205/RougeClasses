
"""Reusable dataset loading utilities for RougeClasses."""

import logging
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.config import (
    CSV_ENCODING,
    DATASET_FILES,
    RAW_DATA_DIR,
)
from src.data.schemas import get_schema


logger = logging.getLogger(__name__)


# ==================================================
# CUSTOM EXCEPTIONS
# ==================================================

class DataLoadingError(Exception):
    """Base exception for dataset loading failures."""


class DatasetNotFoundError(DataLoadingError):
    """Raised when a required dataset file is missing."""


class DatasetReadError(DataLoadingError):
    """Raised when a dataset cannot be read."""


class EmptyDatasetError(DataLoadingError):
    """Raised when a dataset contains no records."""


# ==================================================
# DATASET CONTAINER
# ==================================================

@dataclass
class DatasetBundle:
    """Container holding all four assessment datasets."""

    students: pd.DataFrame
    tests: pd.DataFrame
    questions: pd.DataFrame
    attempts: pd.DataFrame

    def as_dict(self) -> dict[str, pd.DataFrame]:
        """Return datasets as a dictionary."""

        return {
            "students": self.students,
            "tests": self.tests,
            "questions": self.questions,
            "attempts": self.attempts,
        }

    def get(self, dataset_name: str) -> pd.DataFrame:
        """Retrieve a dataset by its registered name."""

        datasets = self.as_dict()

        if dataset_name not in datasets:
            raise ValueError(
                f"Unknown dataset: {dataset_name}"
            )

        return datasets[dataset_name]

    def shapes(self) -> dict[str, tuple[int, int]]:
        """Return the dimensions of every dataset."""

        return {
            name: dataframe.shape
            for name, dataframe in self.as_dict().items()
        }

    def copy(self) -> "DatasetBundle":
        """Create independent copies of all DataFrames."""

        return DatasetBundle(
            students=self.students.copy(deep=True),
            tests=self.tests.copy(deep=True),
            questions=self.questions.copy(deep=True),
            attempts=self.attempts.copy(deep=True),
        )


# ==================================================
# SINGLE DATASET LOADER
# ==================================================

def load_dataset(
    dataset_name: str,
    data_dir: Path | str = RAW_DATA_DIR,
) -> pd.DataFrame:
    """Load one registered CSV dataset.

    Loading preserves source values wherever practical.
    Validation and preprocessing are handled separately.
    """

    schema = get_schema(dataset_name)

    data_dir = Path(data_dir)

    filename = DATASET_FILES[dataset_name].name

    file_path = data_dir / filename

    # Check file existence.

    if not file_path.is_file():
        raise DatasetNotFoundError(
            f"Required dataset not found: {file_path}"
        )

    logger.info(
        "Loading dataset: %s",
        dataset_name,
    )

    try:
        # Read the header first so missing columns can
        # be investigated later by the validator.

        header = pd.read_csv(
            file_path,
            nrows=0,
            encoding=CSV_ENCODING,
        )

        # Preserve identifiers and textual values.
        # Do not force numeric conversion at this stage.

        dtype_mapping = {
            column: "string"
            for column in schema.string_columns
            if column in header.columns
        }

        dataframe = pd.read_csv(
            file_path,
            encoding=CSV_ENCODING,
            dtype=dtype_mapping,
            keep_default_na=False,
            na_values=[""],
            low_memory=False,
            on_bad_lines="error",
        )

    except pd.errors.EmptyDataError as exc:
        raise EmptyDatasetError(
            f"Dataset is empty: {file_path}"
        ) from exc

    except (
        pd.errors.ParserError,
        UnicodeDecodeError,
        OSError,
        ValueError,
    ) as exc:
        raise DatasetReadError(
            f"Failed to read dataset '{dataset_name}': "
            f"{exc}"
        ) from exc

    if dataframe.empty:
        raise EmptyDatasetError(
            f"Dataset contains no records: {file_path}"
        )

    logger.info(
        "Loaded %s: %d rows, %d columns",
        dataset_name,
        dataframe.shape[0],
        dataframe.shape[1],
    )

    return dataframe


# ==================================================
# INDIVIDUAL DATASET LOADERS
# ==================================================

def load_students(
    data_dir: Path | str = RAW_DATA_DIR,
) -> pd.DataFrame:
    """Load student records."""

    return load_dataset("students", data_dir)


def load_tests(
    data_dir: Path | str = RAW_DATA_DIR,
) -> pd.DataFrame:
    """Load assessment sessions."""

    return load_dataset("tests", data_dir)


def load_questions(
    data_dir: Path | str = RAW_DATA_DIR,
) -> pd.DataFrame:
    """Load question metadata."""

    return load_dataset("questions", data_dir)


def load_attempts(
    data_dir: Path | str = RAW_DATA_DIR,
) -> pd.DataFrame:
    """Load question-level student attempts."""

    return load_dataset("attempts", data_dir)


# ==================================================
# COMPLETE DATASET LOADER
# ==================================================

def load_all_datasets(
    data_dir: Path | str = RAW_DATA_DIR,
) -> DatasetBundle:
    """Load all required datasets into one container."""

    logger.info("Loading RougeClasses datasets")

    bundle = DatasetBundle(
        students=load_students(data_dir),
        tests=load_tests(data_dir),
        questions=load_questions(data_dir),
        attempts=load_attempts(data_dir),
    )

    logger.info("All datasets loaded successfully")

    return bundle
