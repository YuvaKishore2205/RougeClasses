
"""Tests for processed dataset persistence and provenance."""

import json
import shutil

import pandas as pd
import pytest

from src.config import RAW_DATA_DIR, DATASET_FILES
from src.data.loader import load_all_datasets
from src.data.preprocessor import build_intelligence_dataset
from src.data.quality_report import capture_fingerprints
from src.data.processed_store import (
    ProcessedDataError,
    save_processed_dataset,
    build_preprocessing_report,
    save_preprocessing_report,
    load_preprocessing_report,
    load_processed_attempts,
    verify_processed_freshness,
    restore_processed_types,
)


@pytest.fixture(scope="module")
def prepared_dataset():

    datasets = load_all_datasets()

    return build_intelligence_dataset(datasets)


@pytest.fixture
def stored_dataset(tmp_path, prepared_dataset):

    dataframe, stages = prepared_dataset

    raw_dir = tmp_path / "raw"

    raw_dir.mkdir()

    for source in DATASET_FILES.values():

        shutil.copy2(
            RAW_DATA_DIR / source.name,
            raw_dir / source.name,
        )

    csv_path = tmp_path / "enriched_attempts.csv"

    report_path = tmp_path / "preprocessing_report.json"

    fingerprints = capture_fingerprints(raw_dir)

    save_processed_dataset(
        dataframe,
        csv_path,
    )

    report = build_preprocessing_report(
        dataframe,
        stages,
        fingerprints,
        csv_path,
    )

    save_preprocessing_report(
        report,
        report_path,
    )

    return {
        "dataframe": dataframe,
        "csv": csv_path,
        "report_path": report_path,
        "report": report,
        "raw": raw_dir,
    }


@pytest.mark.integration
def test_processed_files_created(stored_dataset):

    assert stored_dataset["csv"].is_file()

    assert stored_dataset["report_path"].is_file()


@pytest.mark.integration
def test_report_metadata(stored_dataset):

    report = load_preprocessing_report(
        stored_dataset["report_path"]
    )

    assert report["status"] == "READY"

    assert report["dataset"]["rows"] == 22500

    assert report["dataset"]["columns"] == 54

    assert report["dataset"]["unique_attempt_uids"] == 22500


@pytest.mark.integration
def test_csv_round_trip(stored_dataset):

    restored = load_processed_attempts(
        dataset_path=stored_dataset["csv"],
        report_path=stored_dataset["report_path"],
        raw_data_dir=stored_dataset["raw"],
    )

    pd.testing.assert_frame_equal(
        stored_dataset["dataframe"].reset_index(drop=True),
        restored.reset_index(drop=True),
        check_dtype=False,
        check_exact=False,
        rtol=1e-9,
        atol=1e-9,
    )


@pytest.mark.integration
def test_restored_feature_types(stored_dataset):

    restored = load_processed_attempts(
        stored_dataset["csv"],
        stored_dataset["report_path"],
        stored_dataset["raw"],
    )

    assert str(restored["attempt_uid"].dtype) == "string"

    assert str(restored["is_fast"].dtype) == "boolean"

    assert str(restored["test_number"].dtype) == "Int64"

    assert str(restored["time_ratio"].dtype) == "Float64"

    assert pd.api.types.is_datetime64_any_dtype(
        restored["test_date"]
    )


@pytest.mark.integration
def test_fresh_dataset(stored_dataset):

    verify_processed_freshness(
        stored_dataset["report"],
        stored_dataset["csv"],
        stored_dataset["raw"],
    )


@pytest.mark.integration
def test_modified_raw_dataset_rejected(stored_dataset):

    path = stored_dataset["raw"] / "students.csv"

    with path.open("a", encoding="utf-8") as file:

        file.write("\n")

    with pytest.raises(
        ProcessedDataError,
        match="Raw datasets changed",
    ):

        verify_processed_freshness(
            stored_dataset["report"],
            stored_dataset["csv"],
            stored_dataset["raw"],
        )


@pytest.mark.integration
def test_modified_processed_dataset_rejected(stored_dataset):

    with stored_dataset["csv"].open(
        "a",
        encoding="utf-8",
    ) as file:

        file.write("\n")

    with pytest.raises(
        ProcessedDataError,
        match="fingerprint mismatch",
    ):

        verify_processed_freshness(
            stored_dataset["report"],
            stored_dataset["csv"],
            stored_dataset["raw"],
        )


@pytest.mark.integration
def test_missing_processed_dataset(stored_dataset):

    stored_dataset["csv"].unlink()

    with pytest.raises(ProcessedDataError):

        verify_processed_freshness(
            stored_dataset["report"],
            stored_dataset["csv"],
            stored_dataset["raw"],
        )


@pytest.mark.unit
def test_missing_report(tmp_path):

    with pytest.raises(ProcessedDataError):

        load_preprocessing_report(
            tmp_path / "missing.json"
        )


@pytest.mark.unit
def test_outdated_schema(tmp_path):

    path = tmp_path / "report.json"

    path.write_text(
        json.dumps({
            "schema_version": "0.0.1",
            "status": "READY",
        }),
        encoding="utf-8",
    )

    with pytest.raises(ProcessedDataError):

        load_preprocessing_report(path)


@pytest.mark.unit
def test_invalid_report_status(tmp_path):

    from src.config import PROCESSED_DATA_SCHEMA_VERSION

    path = tmp_path / "report.json"

    path.write_text(
        json.dumps({
            "schema_version": PROCESSED_DATA_SCHEMA_VERSION,
            "status": "FAILED",
        }),
        encoding="utf-8",
    )

    with pytest.raises(ProcessedDataError):

        load_preprocessing_report(path)


@pytest.mark.integration
def test_invalid_boolean_rejected(prepared_dataset):

    dataframe, _ = prepared_dataset

    modified = dataframe.astype("string")

    modified.loc[
        modified.index[0],
        "is_correct",
    ] = "invalid"

    with pytest.raises(ProcessedDataError):

        restore_processed_types(modified)
