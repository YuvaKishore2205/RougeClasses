
"""Schema-level data quality validation engine."""

import json

import numpy as np
import pandas as pd

from src.config import EXPECTED_DATASET_SHAPES
from src.data.loader import DatasetBundle
from src.data.schemas import DatasetSchema, get_schema
from src.data.validation_models import (
    Severity,
    ValidationIssue,
    ValidationReport,
)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_examples(
    dataframe: pd.DataFrame,
    mask: pd.Series,
    columns: list[str],
    limit: int = 5,
) -> list[dict]:
    """Return a small, JSON-compatible issue sample."""

    available_columns = [
        column
        for column in columns
        if column in dataframe.columns
    ]

    if not available_columns:
        return []

    sample = (
        dataframe.loc[
            mask.fillna(False),
            available_columns,
        ]
        .drop_duplicates()
        .head(limit)
    )

    return json.loads(
        sample.to_json(
            orient="records",
            date_format="iso",
        )
    )


def missing_mask(
    series: pd.Series,
) -> pd.Series:
    """Detect null values and whitespace-only strings."""

    text = series.astype("string")

    return (
        series.isna()
        | text.str.strip().eq("").fillna(False)
    )


def add_issue(
    report: ValidationReport,
    dataset: str,
    check_name: str,
    severity: Severity,
    message: str,
    affected_rows: int = 0,
    columns: list[str] | None = None,
    examples: list[dict] | None = None,
) -> None:
    """Create and register a validation issue."""

    report.add_issue(
        ValidationIssue(
            dataset=dataset,
            check_name=check_name,
            severity=severity,
            message=message,
            affected_rows=int(affected_rows),
            columns=columns or [],
            examples=examples or [],
        )
    )


# ==================================================
# SCHEMA VALIDATION
# ==================================================

def validate_columns(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
) -> bool:
    """Validate required and unexpected columns."""

    report.record_check()

    actual_columns = set(dataframe.columns)
    required_columns = set(schema.required_columns)

    missing_columns = sorted(
        required_columns - actual_columns
    )

    unexpected_columns = sorted(
        actual_columns - required_columns
    )

    if missing_columns:
        add_issue(
            report=report,
            dataset=schema.name,
            check_name="missing_columns",
            severity=Severity.CRITICAL,
            message=(
                f"Missing required columns: "
                f"{missing_columns}"
            ),
            columns=missing_columns,
        )

    if unexpected_columns:
        add_issue(
            report=report,
            dataset=schema.name,
            check_name="unexpected_columns",
            severity=Severity.WARNING,
            message=(
                f"Unexpected columns: "
                f"{unexpected_columns}"
            ),
            columns=unexpected_columns,
        )

    return not missing_columns


# ==================================================
# DATASET DIMENSIONS
# ==================================================

def validate_shape(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
) -> None:
    """Compare dataset dimensions with the supplied snapshot."""

    report.record_check()

    actual_shape = dataframe.shape

    report.dataset_shapes[schema.name] = {
        "rows": actual_shape[0],
        "columns": actual_shape[1],
    }

    expected_shape = EXPECTED_DATASET_SHAPES.get(
        schema.name
    )

    if dataframe.empty:
        add_issue(
            report=report,
            dataset=schema.name,
            check_name="empty_dataset",
            severity=Severity.CRITICAL,
            message="Dataset contains no records.",
        )

    if (
        expected_shape is not None
        and actual_shape != expected_shape
    ):
        add_issue(
            report=report,
            dataset=schema.name,
            check_name="unexpected_shape",
            severity=Severity.WARNING,
            message=(
                f"Expected snapshot shape "
                f"{expected_shape}, "
                f"observed {actual_shape}."
            ),
        )


# ==================================================
# MISSING VALUE VALIDATION
# ==================================================

def validate_missing_values(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
) -> None:
    """Identify missing mandatory and nullable values."""

    for column in schema.required_columns:

        if column not in dataframe.columns:
            continue

        report.record_check()

        mask = missing_mask(dataframe[column])
        count = int(mask.sum())

        if count == 0:
            continue

        is_nullable = (
            column in schema.nullable_columns
        )

        severity = (
            Severity.INFO
            if is_nullable
            else Severity.ERROR
        )

        message = (
            f"Nullable column '{column}' contains "
            f"{count} missing values. "
            "Contextual validity requires further checks."
            if is_nullable
            else
            f"Required column '{column}' contains "
            f"{count} missing values."
        )

        add_issue(
            report=report,
            dataset=schema.name,
            check_name="missing_values",
            severity=severity,
            message=message,
            affected_rows=count,
            columns=[column],
        )


# ==================================================
# EXACT DUPLICATE VALIDATION
# ==================================================

def validate_duplicate_rows(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
) -> None:
    """Identify completely duplicated records."""

    report.record_check()

    duplicate_mask = dataframe.duplicated(
        keep=False
    )

    affected_count = int(
        duplicate_mask.sum()
    )

    redundant_count = int(
        dataframe.duplicated().sum()
    )

    if affected_count > 0:
        add_issue(
            report=report,
            dataset=schema.name,
            check_name="duplicate_rows",
            severity=Severity.ERROR,
            message=(
                f"{affected_count} rows belong to "
                f"duplicate groups; "
                f"{redundant_count} are redundant copies."
            ),
            affected_rows=affected_count,
            columns=list(dataframe.columns),
            examples=get_examples(
                dataframe,
                duplicate_mask,
                list(schema.primary_key),
            ),
        )


# ==================================================
# IDENTIFIER VALIDATION
# ==================================================

def validate_key(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
    key_columns: tuple[str, ...],
    key_type: str,
    severity: Severity,
) -> None:
    """Validate completeness and uniqueness of a key."""

    if not key_columns:
        return

    if not all(
        column in dataframe.columns
        for column in key_columns
    ):
        return

    report.record_check()

    columns = list(key_columns)

    null_mask = pd.Series(
        False,
        index=dataframe.index,
    )

    for column in columns:
        null_mask |= missing_mask(
            dataframe[column]
        )

    if null_mask.any():
        add_issue(
            report=report,
            dataset=schema.name,
            check_name=f"missing_{key_type}",
            severity=severity,
            message=(
                f"{key_type} contains missing values."
            ),
            affected_rows=int(null_mask.sum()),
            columns=columns,
        )

    duplicate_mask = (
        dataframe.duplicated(
            subset=columns,
            keep=False,
        )
        & ~null_mask
    )

    if duplicate_mask.any():

        unique_count = (
            dataframe.loc[~null_mask, columns]
            .drop_duplicates()
            .shape[0]
        )

        add_issue(
            report=report,
            dataset=schema.name,
            check_name=f"duplicate_{key_type}",
            severity=severity,
            message=(
                f"{key_type} contains duplicate values. "
                f"Distinct complete keys: {unique_count}."
            ),
            affected_rows=int(
                duplicate_mask.sum()
            ),
            columns=columns,
            examples=get_examples(
                dataframe,
                duplicate_mask,
                columns,
            ),
        )


def validate_identifiers(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
) -> None:
    """Validate primary and candidate keys."""

    # Student and test identifiers are essential
    # for reliable relational joins.

    primary_severity = (
        Severity.CRITICAL
        if schema.name in ("students", "tests")
        else Severity.ERROR
    )

    validate_key(
        dataframe=dataframe,
        schema=schema,
        report=report,
        key_columns=schema.primary_key,
        key_type="primary_key",
        severity=primary_severity,
    )

    # Candidate attempt key must be reliable
    # before question-level analysis can proceed.

    validate_key(
        dataframe=dataframe,
        schema=schema,
        report=report,
        key_columns=schema.candidate_key,
        key_type="candidate_key",
        severity=Severity.CRITICAL,
    )


# ==================================================
# NUMERICAL VALIDATION
# ==================================================

def validate_numeric_types(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
) -> None:
    """Detect invalid numeric and integer values."""

    columns = (
        schema.integer_columns
        + schema.numeric_columns
    )

    for column in columns:

        if column not in dataframe.columns:
            continue

        report.record_check()

        original = dataframe[column]

        converted = pd.to_numeric(
            original,
            errors="coerce",
        )

        finite_mask = pd.Series(
            np.isfinite(
                converted.to_numpy(
                    dtype=float,
                    na_value=np.nan,
                )
            ),
            index=dataframe.index,
        )

        invalid_mask = (
            ~missing_mask(original)
            & ~finite_mask
        )

        if column in schema.integer_columns:

            valid_numeric = converted.where(
                finite_mask
            )

            fractional_mask = (
                valid_numeric.notna()
                & valid_numeric.mod(1).ne(0)
            ).fillna(False)

            invalid_mask |= fractional_mask

        if invalid_mask.any():

            expected_type = (
                "integer"
                if column in schema.integer_columns
                else "numeric"
            )

            add_issue(
                report=report,
                dataset=schema.name,
                check_name="invalid_numeric_type",
                severity=Severity.ERROR,
                message=(
                    f"Column '{column}' contains "
                    f"invalid {expected_type} values."
                ),
                affected_rows=int(
                    invalid_mask.sum()
                ),
                columns=[column],
                examples=get_examples(
                    dataframe,
                    invalid_mask,
                    [column],
                ),
            )


# ==================================================
# DATE VALIDATION
# ==================================================

def validate_dates(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
) -> None:
    """Validate assessment dates."""

    for column in schema.date_columns:

        if column not in dataframe.columns:
            continue

        report.record_check()

        original = dataframe[column]

        converted = pd.to_datetime(
            original,
            format="%Y-%m-%d",
            errors="coerce",
        )

        invalid_mask = (
            ~missing_mask(original)
            & converted.isna()
        )

        if invalid_mask.any():
            add_issue(
                report=report,
                dataset=schema.name,
                check_name="invalid_date",
                severity=Severity.ERROR,
                message=(
                    f"Column '{column}' contains "
                    "invalid assessment dates."
                ),
                affected_rows=int(
                    invalid_mask.sum()
                ),
                columns=[column],
                examples=get_examples(
                    dataframe,
                    invalid_mask,
                    [column],
                ),
            )


# ==================================================
# CATEGORICAL VALIDATION
# ==================================================

def validate_categories(
    dataframe: pd.DataFrame,
    schema: DatasetSchema,
    report: ValidationReport,
) -> None:
    """Validate configured categorical values."""

    for (
        column,
        allowed_values,
    ) in schema.categorical_values.items():

        if column not in dataframe.columns:
            continue

        report.record_check()

        invalid_mask = (
            ~missing_mask(dataframe[column])
            & ~dataframe[column].isin(
                allowed_values
            )
        )

        if invalid_mask.any():
            add_issue(
                report=report,
                dataset=schema.name,
                check_name="invalid_category",
                severity=Severity.ERROR,
                message=(
                    f"Column '{column}' contains "
                    "unexpected categorical values. "
                    f"Allowed values: {allowed_values}."
                ),
                affected_rows=int(
                    invalid_mask.sum()
                ),
                columns=[column],
                examples=get_examples(
                    dataframe,
                    invalid_mask,
                    [column],
                ),
            )


# ==================================================
# SINGLE DATASET VALIDATION
# ==================================================

def validate_dataset(
    dataframe: pd.DataFrame,
    dataset_name: str,
    report: ValidationReport | None = None,
) -> ValidationReport:
    """Execute schema-level checks for one dataset."""

    if report is None:
        report = ValidationReport()

    schema = get_schema(dataset_name)

    validate_shape(
        dataframe,
        schema,
        report,
    )

    validate_columns(
        dataframe,
        schema,
        report,
    )

    validate_missing_values(
        dataframe,
        schema,
        report,
    )

    validate_duplicate_rows(
        dataframe,
        schema,
        report,
    )

    validate_identifiers(
        dataframe,
        schema,
        report,
    )

    validate_numeric_types(
        dataframe,
        schema,
        report,
    )

    validate_dates(
        dataframe,
        schema,
        report,
    )

    validate_categories(
        dataframe,
        schema,
        report,
    )

    return report


# ==================================================
# COMPLETE DATASET VALIDATION
# ==================================================


def validate_all_datasets(
    datasets: DatasetBundle,
) -> ValidationReport:
    """Execute schema and semantic validation."""

    from src.data.semantic_validator import (
        validate_semantics,
    )

    report = ValidationReport()

    for (
        dataset_name,
        dataframe,
    ) in datasets.as_dict().items():

        validate_dataset(
            dataframe=dataframe,
            dataset_name=dataset_name,
            report=report,
        )

    # Stop semantic processing when unresolved schema
    # errors make calculations unreliable.

    allowed_schema_errors = {
        ("questions", "duplicate_primary_key"),
        ("attempts", "duplicate_primary_key"),
    }

    blocking_schema_errors = [
        issue
        for issue in report.issues
        if issue.severity in (
            Severity.ERROR,
            Severity.CRITICAL,
        )
        and (
            issue.dataset,
            issue.check_name,
        ) not in allowed_schema_errors
    ]

    if blocking_schema_errors:
        add_issue(
            report,
            "all",
            "semantic_checks_skipped",
            Severity.INFO,
            "Semantic validation skipped due to "
            "unresolved schema violations.",
        )

        return report

    return validate_semantics(
        datasets,
        report,
    )

