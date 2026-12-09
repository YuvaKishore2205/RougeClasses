
"""Storage and retrieval of intelligence-ready datasets."""

import json
import os
import tempfile

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import (
    ENRICHED_ATTEMPTS_PATH,
    PREPROCESSING_REPORT_PATH,
    PROCESSED_DATA_SCHEMA_VERSION,
    RAW_DATA_DIR,
)
from src.data.profiler import calculate_sha256
from src.data.quality_report import (
    atomic_write_text,
    capture_fingerprints,
)
from src.data.preprocessing_models import PreprocessingError
from src.data.preprocessor import validate_final_dataset


STRING_COLUMNS = (
    "attempt_uid",
    "attempt_id",
    "test_id",
    "student_id",
    "exam_track",
    "question_id",
    "subject",
    "chapter",
    "topic",
    "difficulty",
    "correct_option",
    "selected_option",
    "response_status",
    "student_name",
    "batch_id",
    "baseline_level",
    "enrollment_month",
    "test_type",
    "position_band",
)

BOOLEAN_COLUMNS = (
    "is_correct",
    "is_skipped",
    "is_attempted",
    "is_incorrect",
    "is_fast",
    "is_slow",
    "is_unusually_fast",
    "is_unusually_slow",
    "has_topic_history",
    "has_sufficient_topic_history",
)

INTEGER_COLUMNS = (
    "question_order",
    "test_number",
    "questions_in_test",
    "prior_topic_questions",
    "prior_topic_attempted",
    "prior_topic_correct",
    "prior_topic_incorrect",
    "prior_topic_skipped",
    "prior_topic_tests",
    "prior_subject_questions",
    "prior_test_count",
)

FLOAT_COLUMNS = (
    "time_taken_seconds",
    "max_marks",
    "marks_awarded",
    "marks_lost",
    "score_fraction",
    "expected_time_seconds",
    "time_ratio",
    "position_fraction",
    "cumulative_time_seconds",
    "prior_topic_accuracy",
    "prior_topic_miss_rate",
    "prior_subject_accuracy",
    "prior_mean_score_fraction",
)


class ProcessedDataError(PreprocessingError):
    """Raised when processed dataset storage fails."""


def restore_processed_types(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Restore analytical datatypes after CSV loading."""

    result = dataframe.copy(deep=True)

    for column in STRING_COLUMNS:

        result[column] = result[column].astype(
            "string"
        )

    boolean_mapping = {
        "true": True,
        "false": False,
        "1": True,
        "0": False,
        "1.0": True,
        "0.0": False,
    }

    for column in BOOLEAN_COLUMNS:

        source = result[column].astype(
            "string"
        ).str.strip().str.lower()

        converted = source.map(
            boolean_mapping
        ).astype("boolean")

        invalid = source.notna() & converted.isna()

        if invalid.any():

            raise ProcessedDataError(
                f"Invalid Boolean values: {column}"
            )

        result[column] = converted

    for column in INTEGER_COLUMNS:

        result[column] = pd.to_numeric(
            result[column],
            errors="raise",
        ).astype("Int64")

    for column in FLOAT_COLUMNS:

        result[column] = pd.to_numeric(
            result[column],
            errors="raise",
        ).astype("Float64")

    result["test_date"] = pd.to_datetime(
        result["test_date"],
        errors="raise",
    )

    return result


def save_processed_dataset(
    dataframe: pd.DataFrame,
    destination: Path = ENRICHED_ATTEMPTS_PATH,
) -> Path:
    """Write processed CSV using atomic replacement."""

    destination = Path(destination)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            dir=destination.parent,
            suffix=".csv",
            delete=False,
        ) as temporary:

            temporary_path = Path(temporary.name)

        dataframe.to_csv(
            temporary_path,
            index=False,
            encoding="utf-8",
        )

        os.replace(
            temporary_path,
            destination,
        )

    finally:

        if (
            temporary_path is not None
            and temporary_path.exists()
        ):

            temporary_path.unlink()

    return destination


def build_preprocessing_report(
    dataframe: pd.DataFrame,
    stages: list,
    source_fingerprints: dict,
    dataset_path: Path,
) -> dict:
    """Create preprocessing metadata and provenance."""

    return {
        "schema_version": PROCESSED_DATA_SCHEMA_VERSION,

        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "status": "READY",

        "data_classification": "synthetic",

        "dataset": {
            "filename": dataset_path.name,
            "rows": len(dataframe),
            "columns": len(dataframe.columns),
            "column_names": dataframe.columns.tolist(),
            "sha256": calculate_sha256(dataset_path),
            "size_bytes": dataset_path.stat().st_size,
            "unique_attempt_uids": int(
                dataframe["attempt_uid"].nunique()
            ),
        },

        "source_fingerprints": source_fingerprints,

        "response_summary": {
            "correct": int(
                dataframe["is_correct"].sum()
            ),
            "incorrect": int(
                dataframe["is_incorrect"].sum()
            ),
            "skipped": int(
                dataframe["is_skipped"].sum()
            ),
            "attempted": int(
                dataframe["is_attempted"].sum()
            ),
        },

        "missing_values": {
            column: int(count)
            for column, count in (
                dataframe.isna().sum().items()
            )
        },

        "stages": [
            stage.to_dict()
            for stage in stages
        ],

        "limitations": [
            "Original question identifiers are not unique.",
            "Original attempt identifiers are not unique.",
            "Historical features exclude the current test.",
            "Timing indicators are heuristic.",
            "Error causes are not confirmed diagnoses.",
        ],
    }


def save_preprocessing_report(
    report: dict,
    destination: Path = PREPROCESSING_REPORT_PATH,
) -> Path:

    destination = Path(destination)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    atomic_write_text(
        destination,
        json.dumps(
            report,
            indent=2,
            allow_nan=False,
        ),
    )

    return destination


def load_preprocessing_report(
    report_path: Path = PREPROCESSING_REPORT_PATH,
) -> dict:

    report_path = Path(report_path)

    if not report_path.is_file():

        raise ProcessedDataError(
            "Preprocessing report missing. "
            "Run python -m scripts.prepare_data"
        )

    with report_path.open(
        encoding="utf-8"
    ) as file:

        report = json.load(file)

    if not isinstance(report, dict):

        raise ProcessedDataError(
            "Invalid preprocessing report."
        )

    if report.get("schema_version") != (
        PROCESSED_DATA_SCHEMA_VERSION
    ):

        raise ProcessedDataError(
            "Processed dataset schema is outdated."
        )

    if report.get("status") != "READY":

        raise ProcessedDataError(
            "Processed dataset is not ready."
        )

    return report


def verify_processed_freshness(
    report: dict,
    dataset_path: Path = ENRICHED_ATTEMPTS_PATH,
    raw_data_dir: Path = RAW_DATA_DIR,
) -> None:

    dataset_path = Path(dataset_path)

    if not dataset_path.is_file():

        raise ProcessedDataError(
            "Processed dataset missing."
        )

    actual_sources = capture_fingerprints(
        Path(raw_data_dir)
    )

    if actual_sources != report["source_fingerprints"]:

        raise ProcessedDataError(
            "Raw datasets changed. "
            "Regenerate processed data."
        )

    actual_hash = calculate_sha256(
        dataset_path
    )

    if actual_hash != report["dataset"]["sha256"]:

        raise ProcessedDataError(
            "Processed dataset fingerprint mismatch."
        )


def load_processed_attempts(
    dataset_path: Path = ENRICHED_ATTEMPTS_PATH,
    report_path: Path = PREPROCESSING_REPORT_PATH,
    raw_data_dir: Path = RAW_DATA_DIR,
) -> pd.DataFrame:
    """Load verified intelligence-ready assessment data."""

    report = load_preprocessing_report(
        report_path
    )

    verify_processed_freshness(
        report,
        dataset_path,
        raw_data_dir,
    )

    dataframe = pd.read_csv(
        dataset_path,
        dtype="string",
        keep_default_na=False,
        na_values=[""],
        encoding="utf-8",
    )

    expected_columns = report[
        "dataset"
    ]["column_names"]

    if dataframe.columns.tolist() != expected_columns:

        raise ProcessedDataError(
            "Processed dataset columns changed."
        )

    dataframe = restore_processed_types(
        dataframe
    )

    validate_final_dataset(
        dataframe,
        expected_rows=report["dataset"]["rows"],
    )

    verify_processed_freshness(
        report,
        dataset_path,
        raw_data_dir,
    )

    return dataframe
