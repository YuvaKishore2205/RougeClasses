
"""Shared fixtures for RougeClasses automated tests."""

import shutil
from pathlib import Path

import pandas as pd
import pytest

from src.config import RAW_DATA_DIR
from src.data.loader import load_all_datasets


@pytest.fixture
def datasets():
    """Load independent datasets for each test."""

    required_files = [
        "students.csv",
        "tests.csv",
        "questions.csv",
        "attempts.csv",
    ]

    missing = [
        filename
        for filename in required_files
        if not (RAW_DATA_DIR / filename).is_file()
    ]

    if missing:
        pytest.skip(
            f"Supplied dataset unavailable: {missing}"
        )

    return load_all_datasets()


@pytest.fixture
def sample_dataframe():
    """Small independent synthetic dataframe."""

    return pd.DataFrame({
        "student_id": ["S001", "S002", "S003"],
        "score": [100, 150, 200],
    })


@pytest.fixture
def duplicate_attempts():
    """Distinct records with duplicate attempt IDs."""

    return pd.DataFrame({
        "attempt_id": ["A001", "A001", "A001"],
        "test_id": ["T001", "T001", "T001"],
        "question_order": [1, 2, 3],
        "marks_awarded": [4, -1, 0],
    })


@pytest.fixture
def temporary_raw_data(tmp_path):
    """Create independent copies of supplied CSV files."""

    destination = tmp_path / "raw"

    destination.mkdir()

    for filename in [
        "students.csv",
        "tests.csv",
        "questions.csv",
        "attempts.csv",
    ]:

        source = RAW_DATA_DIR / filename

        if not source.is_file():
            pytest.skip(
                f"Supplied dataset unavailable: {filename}"
            )

        shutil.copy2(
            source,
            destination / filename,
        )

    return destination


@pytest.fixture
def sample_file(tmp_path) -> Path:
    """Create a temporary CSV file."""

    file_path = tmp_path / "sample.csv"

    file_path.write_text(
        "student_id,score\nS001,100\n",
        encoding="utf-8",
    )

    return file_path
