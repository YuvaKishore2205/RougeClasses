
"""Extract observable evidence for Error DNA hypotheses."""

import numpy as np
import pandas as pd

from src.intelligence.error_dna_config import (
    DEFAULT_ERROR_DNA_CONFIG,
    ErrorDNAConfig,
)

from src.intelligence.error_dna_models import (
    EvidenceValidationError,
)

from src.intelligence.time_confidence import (
    classify_time_confidence,
)

from src.intelligence.performance_models import (
    PerformanceError,
)

REQUIRED_EVIDENCE_COLUMNS = (
    "attempt_uid",
    "student_id",
    "test_id",
    "test_number",
    "question_order",
    "subject",
    "chapter",
    "topic",
    "difficulty",
    "response_status",
    "is_attempted",
    "is_incorrect",
    "is_skipped",
    "time_taken_seconds",
    "expected_time_seconds",
    "time_ratio",
    "timing_available",
    "position_fraction",
    "cumulative_time_seconds",
    "prior_topic_attempted",
    "prior_topic_incorrect",
    "prior_topic_tests",
    "prior_topic_accuracy",
    "prior_chapter_accuracy",
)


EVIDENCE_COLUMNS = (
    "cumulative_expected_time_seconds",
    "cumulative_time_ratio",
    "evidence_history_sufficient",
    "evidence_weak_topic",
    "evidence_strong_topic",
    "evidence_repeated_errors",
    "evidence_strong_chapter",
    "evidence_timing_available",
    "evidence_unusually_fast",
    "evidence_normal_time",
    "evidence_unusually_slow",
    "evidence_late_position",
    "evidence_elevated_cumulative_time",
    "evidence_easy_question",
    "evidence_non_hard_question",
    "evidence_is_error",
)


def validate_evidence_input(
    dataframe: pd.DataFrame,
) -> None:

    missing = set(REQUIRED_EVIDENCE_COLUMNS) - set(
        dataframe.columns
    )

    if missing:
        raise EvidenceValidationError(
            f"Missing evidence columns: {sorted(missing)}"
        )

    if (
        dataframe["attempt_uid"].isna().any()
        or dataframe["attempt_uid"].duplicated().any()
    ):
        raise EvidenceValidationError(
            "Invalid attempt identity."
        )

    if dataframe.duplicated(
        ["test_id", "question_order"]
    ).any():
        raise EvidenceValidationError(
            "Duplicate assessment position."
        )

    for column in (
        "prior_topic_accuracy",
        "prior_chapter_accuracy",
    ):

        values = dataframe[column].dropna()

        if not values.between(0, 1).all():
            raise EvidenceValidationError(
                f"Invalid historical accuracy: {column}"
            )

    for column in (
        "prior_topic_attempted",
        "prior_topic_incorrect",
        "prior_topic_tests",
    ):

        values = dataframe[column]

        if (
            values.isna().any()
            or values.lt(0).any()
            or values.mod(1).ne(0).any()
        ):
            raise EvidenceValidationError(
                f"Invalid historical counts: {column}"
            )

    if (
        dataframe["prior_topic_incorrect"]
        > dataframe["prior_topic_attempted"]
    ).any():
        raise EvidenceValidationError(
            "Historical incorrect count exceeds attempts."
        )

    position = dataframe["position_fraction"]

    if (
        position.isna().any()
        or not position.between(0, 1).all()
        or position.le(0).any()
    ):
        raise EvidenceValidationError(
            "Invalid assessment position."
        )

    if not dataframe["response_status"].isin(
        ["correct", "incorrect", "skipped"]
    ).all():
        raise EvidenceValidationError(
            "Invalid response status."
        )

    for column in (
        "is_attempted",
        "is_incorrect",
        "is_skipped",
        "timing_available",
    ):

        if (
            not pd.api.types.is_bool_dtype(dataframe[column])
            or dataframe[column].isna().any()
        ):
            raise EvidenceValidationError(
                f"Invalid Boolean evidence column: {column}"
            )

    if not dataframe["is_incorrect"].eq(
        dataframe["response_status"].eq("incorrect")
    ).all():
        raise EvidenceValidationError(
            "Inconsistent incorrect-response indicator."
        )

    if not dataframe["is_skipped"].eq(
        dataframe["response_status"].eq("skipped")
    ).all():
        raise EvidenceValidationError(
            "Inconsistent skipped-response indicator."
        )

    if not dataframe["is_attempted"].eq(
        ~dataframe["is_skipped"]
    ).all():
        raise EvidenceValidationError(
            "Inconsistent attempted-response indicator."
        )


def add_cumulative_timing_evidence(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    result = dataframe.copy(deep=True)

    expected = pd.to_numeric(
        result["expected_time_seconds"],
        errors="coerce",
    )

    actual = pd.to_numeric(
        result["time_taken_seconds"],
        errors="coerce",
    )

    if (
        expected.isna().any()
        or expected.le(0).any()
        or not np.isfinite(
            expected.to_numpy(dtype=float)
        ).all()
    ):
        raise EvidenceValidationError(
            "Invalid expected response times."
        )

    if (
        actual.isna().any()
        or actual.lt(0).any()
        or not np.isfinite(
            actual.to_numpy(dtype=float)
        ).all()
    ):
        raise EvidenceValidationError(
            "Invalid recorded response times."
        )

    working = pd.DataFrame({
        "_original_position": np.arange(len(result)),
        "test_id": result["test_id"].to_numpy(),
        "question_order": result["question_order"].to_numpy(),
        "expected": expected.to_numpy(dtype=float),
        "actual": actual.to_numpy(dtype=float),
    })

    working = working.sort_values(
        ["test_id", "question_order"],
        kind="stable",
    )

    grouped = working.groupby(
        "test_id",
        sort=False,
    )

    working["cumulative_expected"] = (
        grouped["expected"].cumsum()
    )

    working["cumulative_actual"] = (
        grouped["actual"].cumsum()
    )

    working = working.sort_values(
        "_original_position"
    )

    recorded_cumulative = pd.to_numeric(
        result["cumulative_time_seconds"],
        errors="coerce",
    )

    if not np.allclose(
        recorded_cumulative.to_numpy(
            dtype=float,
            na_value=np.nan,
        ),
        working["cumulative_actual"].to_numpy(
            dtype=float
        ),
        rtol=1e-6,
        atol=1e-8,
    ):
        raise EvidenceValidationError(
            "Stored cumulative timing is inconsistent. "
            "Provide complete assessment sessions."
        )

    result["cumulative_expected_time_seconds"] = (
        pd.array(
            working["cumulative_expected"],
            dtype="Float64",
        )
    )

    result["cumulative_time_ratio"] = (
        result["cumulative_time_seconds"]
        / result["cumulative_expected_time_seconds"]
    ).astype("Float64")

    return result


def add_prior_chapter_accuracy(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    """Calculate leakage-safe historical chapter accuracy."""

    required = {
        "student_id",
        "subject",
        "chapter",
        "test_number",
        "is_attempted",
        "is_correct",
    }

    missing = required - set(dataframe.columns)

    if missing:
        raise EvidenceValidationError(
            f"Missing chapter history columns: "
            f"{sorted(missing)}"
        )

    result = dataframe.copy(deep=True)

    group_columns = [
        "student_id",
        "subject",
        "chapter",
    ]

    test_columns = [
        *group_columns,
        "test_number",
    ]

    # Aggregate responses at chapter and assessment level.

    history = (
        result.groupby(
            test_columns,
            observed=True,
            sort=False,
        )
        .agg(
            chapter_attempted=("is_attempted", "sum"),
            chapter_correct=("is_correct", "sum"),
        )
        .reset_index()
    )

    history = history.sort_values(
        test_columns,
        kind="stable",
    )

    grouped = history.groupby(
        group_columns,
        observed=True,
        sort=False,
    )

    # Exclude the entire current assessment.

    history["prior_chapter_attempted"] = (
        grouped["chapter_attempted"].cumsum()
        - history["chapter_attempted"]
    )

    history["prior_chapter_correct"] = (
        grouped["chapter_correct"].cumsum()
        - history["chapter_correct"]
    )

    # Accuracy is undefined without previous attempts.

    denominator = history[
        "prior_chapter_attempted"
    ].replace(0, np.nan)

    history["prior_chapter_accuracy"] = (
        history["prior_chapter_correct"]
        / denominator
    ).astype("Float64")

    # Map historical accuracy back to original records.

    lookup = history.set_index(
        test_columns
    )["prior_chapter_accuracy"]

    keys = pd.MultiIndex.from_frame(
        result[test_columns]
    )

    result["prior_chapter_accuracy"] = pd.array(
        lookup.reindex(keys),
        dtype="Float64",
    )

    if len(result) != len(dataframe):
        raise EvidenceValidationError(
            "Chapter history changed record count."
        )

    return result



def extract_error_evidence(
    dataframe: pd.DataFrame,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> pd.DataFrame:

    """Extract observable evidence for Error DNA hypotheses."""

    # --------------------------------------------------
    # Stage 1: Prevent duplicate evidence extraction
    # --------------------------------------------------

    existing = set(EVIDENCE_COLUMNS).intersection(
        dataframe.columns
    )

    if existing:
        raise EvidenceValidationError(
            f"Evidence columns already exist: {sorted(existing)}"
        )

    # Preserve original input.

    working = dataframe.copy(deep=True)

    # Validate record identity before feature generation.

    if not working.columns.is_unique:

        raise EvidenceValidationError(
            "Duplicate column names."
        )

    if "attempt_uid" not in working.columns:

        raise EvidenceValidationError(
            "Missing internal attempt identifiers."
        )

    if (
        working["attempt_uid"].isna().any()
        or working["attempt_uid"].duplicated().any()
    ):

        raise EvidenceValidationError(
            "Invalid attempt identity."
        )

    # --------------------------------------------------
    # Stage 2: Generate timing availability
    # --------------------------------------------------

    if "timing_available" not in working.columns:

        try:

            classified = classify_time_confidence(
                working
            )

        except PerformanceError as exc:

            raise EvidenceValidationError(
                f"Invalid evidence input: {exc}"
            ) from exc

        working["timing_available"] = (
            classified["timing_available"]
        )

    # --------------------------------------------------
    # Stage 3: Generate historical chapter accuracy
    # --------------------------------------------------

    if "prior_chapter_accuracy" not in working.columns:

        working = add_prior_chapter_accuracy(
            working
        )

    # --------------------------------------------------
    # Stage 4: Validate complete evidence input
    # --------------------------------------------------

    validate_evidence_input(working)

    # --------------------------------------------------
    # Stage 5: Generate cumulative timing evidence
    # --------------------------------------------------

    result = add_cumulative_timing_evidence(
        working
    )

    # --------------------------------------------------
    # Stage 6: Historical evidence availability
    # --------------------------------------------------

    history_sufficient = (
        result["prior_topic_attempted"].ge(
            config.minimum_history_attempts
        )
        & result["prior_topic_tests"].ge(
            config.minimum_history_tests
        )
        & result["prior_topic_accuracy"].notna()
    )

    # --------------------------------------------------
    # Stage 7: Timing evidence availability
    # --------------------------------------------------

    ratio = pd.to_numeric(
        result["time_ratio"],
        errors="coerce",
    )

    finite_ratio = pd.Series(
        np.isfinite(
            ratio.to_numpy(
                dtype=float,
                na_value=np.nan,
            )
        ),
        index=result.index,
    )

    timing_available = (
        result["is_attempted"]
        & result["timing_available"]
        & finite_ratio
        & ratio.gt(0).fillna(False)
        & result["time_taken_seconds"].gt(0)
    )

    # --------------------------------------------------
    # Stage 8: Generate Error DNA evidence signals
    # --------------------------------------------------

    signals = {

        "evidence_history_sufficient": (
            history_sufficient
        ),

        "evidence_weak_topic": (
            history_sufficient
            & result["prior_topic_accuracy"].le(
                config.weak_topic_accuracy
            )
        ),

        "evidence_strong_topic": (
            history_sufficient
            & result["prior_topic_accuracy"].ge(
                config.strong_topic_accuracy
            )
        ),

        "evidence_repeated_errors": (
            history_sufficient
            & result["prior_topic_incorrect"].ge(
                config.minimum_prior_incorrect
            )
        ),

        "evidence_strong_chapter": (
            result["prior_chapter_accuracy"].ge(
                config.minimum_chapter_accuracy
            )
        ),

        "evidence_timing_available": (
            timing_available
        ),

        "evidence_unusually_fast": (
            timing_available
            & ratio.le(
                config.unusually_fast_ratio
            )
        ),

        "evidence_normal_time": (
            timing_available
            & ratio.between(
                config.normal_time_lower_ratio,
                config.normal_time_upper_ratio,
            )
        ),

        "evidence_unusually_slow": (
            timing_available
            & ratio.ge(
                config.unusually_slow_ratio
            )
        ),

        "evidence_late_position": (
            result["position_fraction"].gt(
                config.late_position_threshold
            )
        ),

        "evidence_elevated_cumulative_time": (
            result["cumulative_time_ratio"].ge(
                config.elevated_cumulative_time_ratio
            )
        ),

        "evidence_easy_question": (
            result["difficulty"].eq("easy")
        ),

        "evidence_non_hard_question": (
            result["difficulty"].isin(
                ["easy", "medium"]
            )
        ),

        "evidence_is_error": (
            result["is_incorrect"]
            | result["is_skipped"]
        ),
    }

    # --------------------------------------------------
    # Stage 9: Enforce Boolean evidence datatypes
    # --------------------------------------------------

    for column, values in signals.items():

        result[column] = (
            values.fillna(False).astype("boolean")
        )

    # --------------------------------------------------
    # Stage 10: Validate record preservation
    # --------------------------------------------------

    if len(result) != len(dataframe):
        raise EvidenceValidationError(
            "Evidence extraction changed record count."
        )

    pd.testing.assert_frame_equal(
        dataframe,
        result[list(dataframe.columns)],
    )

    return result



def summarize_evidence(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    records = []

    for column in EVIDENCE_COLUMNS:

        if not column.startswith("evidence_"):
            continue

        count = int(dataframe[column].sum())

        records.append({
            "signal": column,
            "supported_records": count,
            "total_records": len(dataframe),
            "percentage": (
                100 * count / len(dataframe)
                if len(dataframe)
                else None
            ),
        })

    return pd.DataFrame(records)
