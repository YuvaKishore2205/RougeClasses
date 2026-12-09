
"""Safe contextual enrichment of assessment attempts."""

import pandas as pd

from src.data.identity import validate_attempt_uids
from src.data.preprocessing_contracts import (
    require_columns,
    validate_record_preservation,
)
from src.data.preprocessing_models import PreprocessingError
from src.data.relationships import (
    RelationshipError,
    safe_many_to_one_merge,
)


STUDENT_CONTEXT_COLUMNS = (
    "student_name",
    "batch_id",
    "baseline_level",
    "enrollment_month",
)

TEST_CONTEXT_COLUMNS = (
    "test_number",
    "test_type",
    "questions_in_test",
)

CONTEXT_COLUMNS = (
    STUDENT_CONTEXT_COLUMNS
    + TEST_CONTEXT_COLUMNS
)


class EnrichmentError(PreprocessingError):
    """Raised when contextual enrichment fails."""


def reject_existing_columns(
    dataframe: pd.DataFrame,
    columns: tuple[str, ...],
) -> None:
    """Prevent accidental feature overwriting."""

    existing = set(columns).intersection(
        dataframe.columns
    )

    if existing:

        raise EnrichmentError(
            "Context columns already exist: "
            f"{sorted(existing)}"
        )


def verify_join_integrity(
    original: pd.DataFrame,
    enriched: pd.DataFrame,
) -> None:
    """Verify identity and source-value preservation."""

    if len(original) != len(enriched):

        raise EnrichmentError(
            "Row count changed during enrichment."
        )

    validate_attempt_uids(enriched)

    validate_record_preservation(
        original,
        enriched,
    )

    try:

        pd.testing.assert_frame_equal(
            original.reset_index(drop=True),

            enriched[list(original.columns)]
            .reset_index(drop=True),
        )

    except AssertionError as exc:

        raise EnrichmentError(
            "Original assessment values changed "
            "during enrichment."
        ) from exc


def verify_reference_context(
    dataframe: pd.DataFrame,
    reference_column: str,
    source_column: str,
) -> None:
    """Verify that joined context matches source context."""

    matches = dataframe[reference_column].eq(
        dataframe[source_column]
    ).fillna(False)

    if not matches.all():

        raise EnrichmentError(
            f"Context mismatch: {source_column}. "
            f"Affected rows: {int((~matches).sum())}"
        )


def enrich_student_context(
    attempts: pd.DataFrame,
    students: pd.DataFrame,
) -> pd.DataFrame:
    """Attach verified student-level metadata."""

    validate_attempt_uids(attempts)

    require_columns(
        attempts,
        ("student_id", "exam_track"),
        "Student enrichment",
    )

    require_columns(
        students,
        (
            "student_id",
            "exam_track",
            *STUDENT_CONTEXT_COLUMNS,
        ),
        "Student reference",
    )

    reject_existing_columns(
        attempts,
        (
            *STUDENT_CONTEXT_COLUMNS,
            "_student_exam_track",
        ),
    )

    reference = students[
        [
            "student_id",
            "exam_track",
            *STUDENT_CONTEXT_COLUMNS,
        ]
    ].copy()

    reference = reference.rename(
        columns={
            "exam_track": "_student_exam_track"
        }
    )

    try:

        result = safe_many_to_one_merge(
            attempts,
            reference,
            on="student_id",
        )

    except RelationshipError as exc:

        raise EnrichmentError(
            f"Student enrichment failed: {exc}"
        ) from exc

    verify_reference_context(
        result,
        "_student_exam_track",
        "exam_track",
    )

    result = result.drop(
        columns="_student_exam_track"
    )

    verify_join_integrity(
        attempts,
        result,
    )

    return result


def enrich_test_context(
    attempts: pd.DataFrame,
    tests: pd.DataFrame,
) -> pd.DataFrame:
    """Attach verified assessment-session metadata."""

    validate_attempt_uids(attempts)

    require_columns(
        attempts,
        (
            "test_id",
            "student_id",
            "exam_track",
            "test_date",
        ),
        "Test enrichment",
    )

    require_columns(
        tests,
        (
            "test_id",
            "student_id",
            "exam_track",
            "test_date",
            *TEST_CONTEXT_COLUMNS,
        ),
        "Test reference",
    )

    reject_existing_columns(
        attempts,
        (
            *TEST_CONTEXT_COLUMNS,
            "_test_student_id",
            "_test_exam_track",
            "_test_date",
        ),
    )

    reference = tests[
        [
            "test_id",
            "student_id",
            "exam_track",
            "test_date",
            *TEST_CONTEXT_COLUMNS,
        ]
    ].copy()

    reference = reference.rename(
        columns={
            "student_id": "_test_student_id",
            "exam_track": "_test_exam_track",
            "test_date": "_test_date",
        }
    )

    try:

        result = safe_many_to_one_merge(
            attempts,
            reference,
            on="test_id",
        )

    except RelationshipError as exc:

        raise EnrichmentError(
            f"Test enrichment failed: {exc}"
        ) from exc

    comparisons = {
        "_test_student_id": "student_id",
        "_test_exam_track": "exam_track",
        "_test_date": "test_date",
    }

    for reference_column, source_column in (
        comparisons.items()
    ):

        verify_reference_context(
            result,
            reference_column,
            source_column,
        )

    result = result.drop(
        columns=list(comparisons)
    )

    verify_join_integrity(
        attempts,
        result,
    )

    return result


def enrich_attempt_context(
    attempts: pd.DataFrame,
    students: pd.DataFrame,
    tests: pd.DataFrame,
) -> pd.DataFrame:
    """Add all seven contextual assessment features."""

    result = enrich_student_context(
        attempts,
        students,
    )

    result = enrich_test_context(
        result,
        tests,
    )

    context = result[
        list(CONTEXT_COLUMNS)
    ]

    if context.isna().any().any():

        raise EnrichmentError(
            "Enriched context contains missing values."
        )

    for column in CONTEXT_COLUMNS:

        if (
            context[column]
            .astype("string")
            .str.strip()
            .eq("")
            .fillna(False)
            .any()
        ):

            raise EnrichmentError(
                f"Empty contextual value: {column}"
            )

    verify_join_integrity(
        attempts,
        result,
    )

    return result
