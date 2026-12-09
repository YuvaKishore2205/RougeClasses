
"""Tests for report serialization and freshness."""

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import pytest

from src.data.quality_report import (
    REPORT_SCHEMA_VERSION,
    atomic_write_text,
    capture_fingerprints,
    check_report_freshness,
    load_json_report,
    make_json_safe,
    save_json_report,
)


@pytest.fixture
def minimal_report():
    """Small independent report."""

    return {
        "report_schema_version": REPORT_SCHEMA_VERSION,
        "analytical_scope": {
            "can_proceed": True,
        },
    }


@pytest.fixture
def fingerprint_environment(tmp_path):
    """Independent temporary CSV files and report."""

    names = [
        "students",
        "tests",
        "questions",
        "attempts",
    ]

    for name in names:

        (tmp_path / f"{name}.csv").write_text(
            "id,value\n1,100\n",
            encoding="utf-8",
        )

    fingerprints = capture_fingerprints(
        tmp_path
    )

    report = {
        "report_schema_version": REPORT_SCHEMA_VERSION,
        "datasets": {
            name: {
                "file": {
                    "sha256": fingerprint,
                },
            }
            for name, fingerprint
            in fingerprints.items()
        },
    }

    return tmp_path, report


@pytest.mark.unit
@pytest.mark.parametrize(
    "value, expected",
    [
        (np.int64(50), 50),
        (np.float64(2.5), 2.5),
        (np.bool_(True), True),
        (np.nan, None),
        (np.inf, None),
        (-np.inf, None),
        (pd.NA, None),
        (pd.NaT, None),
        (None, None),
    ],
)
def test_json_safe_conversion(value, expected):

    assert make_json_safe(value) == expected


@pytest.mark.unit
def test_nested_json_conversion():

    original = {
        "records": np.int64(50),
        "values": [
            np.float64(10.5),
            np.nan,
            pd.NA,
        ],
    }

    expected = {
        "records": 50,
        "values": [10.5, None, None],
    }

    assert make_json_safe(original) == expected


@pytest.mark.unit
def test_datetime_serialization():

    timestamp = datetime(
        2026,
        1,
        1,
        tzinfo=timezone.utc,
    )

    assert make_json_safe(timestamp) == (
        "2026-01-01T00:00:00+00:00"
    )


@pytest.mark.unit
def test_strict_json_serialization():

    result = make_json_safe({
        "nan": np.nan,
        "infinity": np.inf,
    })

    encoded = json.dumps(
        result,
        allow_nan=False,
    )

    assert json.loads(encoded) == {
        "nan": None,
        "infinity": None,
    }


@pytest.mark.unit
def test_report_round_trip(
    tmp_path,
    minimal_report,
):
    destination = tmp_path / "report.json"

    save_json_report(
        minimal_report,
        destination,
    )

    loaded = load_json_report(destination)

    assert loaded == minimal_report


@pytest.mark.unit
def test_unsupported_schema_version(
    tmp_path,
    minimal_report,
):
    minimal_report[
        "report_schema_version"
    ] = "999.0.0"

    destination = tmp_path / "report.json"

    save_json_report(
        minimal_report,
        destination,
    )

    with pytest.raises(ValueError):

        load_json_report(destination)


@pytest.mark.unit
def test_invalid_report_structure(tmp_path):

    destination = tmp_path / "invalid.json"

    destination.write_text(
        "[]",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):

        load_json_report(destination)


@pytest.mark.unit
def test_atomic_file_replacement(tmp_path):

    destination = tmp_path / "report.txt"

    atomic_write_text(
        destination,
        "First report",
    )

    atomic_write_text(
        destination,
        "Updated report",
    )

    assert destination.read_text(
        encoding="utf-8"
    ) == "Updated report"

    assert not list(tmp_path.glob("*.tmp"))


@pytest.mark.unit
def test_current_report(
    fingerprint_environment,
):
    directory, report = fingerprint_environment

    result = check_report_freshness(
        report,
        directory,
    )

    assert result["is_current"]

    assert not result["changed_files"]


@pytest.mark.unit
def test_modified_dataset_detected(
    fingerprint_environment,
):
    directory, report = fingerprint_environment

    (directory / "attempts.csv").write_text(
        "id,value\n1,999\n",
        encoding="utf-8",
    )

    result = check_report_freshness(
        report,
        directory,
    )

    assert not result["is_current"]

    assert result["changed_files"] == [
        "attempts.csv"
    ]


@pytest.mark.unit
def test_missing_dataset_detected(
    fingerprint_environment,
):
    directory, report = fingerprint_environment

    (directory / "questions.csv").unlink()

    result = check_report_freshness(
        report,
        directory,
    )

    assert not result["is_current"]

    assert result["missing_files"] == [
        "questions.csv"
    ]


@pytest.mark.unit
def test_missing_fingerprint_detected(
    fingerprint_environment,
):
    directory, report = fingerprint_environment

    del report["datasets"]["students"][
        "file"
    ]["sha256"]

    result = check_report_freshness(
        report,
        directory,
    )

    assert not result["is_current"]

    assert result["missing_fingerprints"] == [
        "students.csv"
    ]
