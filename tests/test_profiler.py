
"""Unit tests for dataset profiling."""

import hashlib

import pandas as pd
import pytest

from src.data.profiler import (
    calculate_sha256,
    profile_dataframe,
    profile_file,
)


pytestmark = pytest.mark.unit


def test_sha256_matches_reference(sample_file):

    expected = hashlib.sha256(
        sample_file.read_bytes()
    ).hexdigest()

    actual = calculate_sha256(sample_file)

    assert actual == expected

    assert len(actual) == 64


def test_sha256_changes_after_modification(
    sample_file,
):
    original = calculate_sha256(sample_file)

    sample_file.write_text(
        "student_id,score\nS001,101\n",
        encoding="utf-8",
    )

    modified = calculate_sha256(sample_file)

    assert original != modified


@pytest.mark.parametrize(
    "chunk_size",
    [1, 16, 1024, 65536],
)
def test_hash_independent_of_chunk_size(
    sample_file,
    chunk_size,
):
    expected = calculate_sha256(sample_file)

    actual = calculate_sha256(
        sample_file,
        chunk_size=chunk_size,
    )

    assert actual == expected


def test_invalid_chunk_size_rejected(sample_file):

    with pytest.raises(ValueError):

        calculate_sha256(
            sample_file,
            chunk_size=0,
        )


def test_missing_file_rejected(tmp_path):

    with pytest.raises(FileNotFoundError):

        profile_file(
            tmp_path / "missing.csv"
        )


def test_file_metadata(sample_file):

    result = profile_file(sample_file)

    assert result["filename"] == "sample.csv"

    assert result["size_bytes"] > 0

    assert len(result["sha256"]) == 64


def test_dataframe_shape(sample_dataframe):

    result = profile_dataframe(
        sample_dataframe,
        "students",
    )

    assert result["rows"] == 3

    assert result["columns"] == 2

    assert result["exact_duplicate_rows"] == 0


def test_missing_values_detected():

    dataframe = pd.DataFrame({
        "student_id": ["S1", "S2", "S3", "S4"],
        "value": [None, "", "   ", "valid"],
    })

    result = profile_dataframe(
        dataframe,
        "students",
    )

    assert result["total_missing_values"] == 3


def test_exact_duplicate_rows_detected():

    dataframe = pd.DataFrame({
        "student_id": ["S1", "S1", "S2"],
        "score": [100, 100, 200],
    })

    result = profile_dataframe(
        dataframe,
        "students",
    )

    assert result["exact_duplicate_rows"] == 1


def test_duplicate_identifier_statistics(
    duplicate_attempts,
):
    result = profile_dataframe(
        duplicate_attempts,
        "attempts",
    )

    key = result["primary_key"]

    assert key["distinct_values"] == 1

    assert key["duplicate_rows_affected"] == 3

    assert key["excess_duplicate_records"] == 2

    assert not key["is_unique"]

    assert result["exact_duplicate_rows"] == 0


def test_composite_key_integrity(
    duplicate_attempts,
):
    result = profile_dataframe(
        duplicate_attempts,
        "attempts",
    )

    assert result["composite_key"]["is_unique"]


def test_duplicate_composite_key_detected(
    duplicate_attempts,
):
    duplicate_attempts.loc[
        1,
        "question_order",
    ] = 1

    result = profile_dataframe(
        duplicate_attempts,
        "attempts",
    )

    assert not result[
        "composite_key"
    ]["is_unique"]


def test_empty_dataframe():

    dataframe = pd.DataFrame(
        columns=["student_id", "score"]
    )

    result = profile_dataframe(
        dataframe,
        "students",
    )

    assert result["rows"] == 0

    assert result["columns"] == 2

    assert result["total_missing_values"] == 0

    assert result["column_profiles"][
        "score"
    ]["missing_percentage"] is None
