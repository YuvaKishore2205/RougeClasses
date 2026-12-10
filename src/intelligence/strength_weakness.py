
"""Evidence-backed academic strengths and weaknesses."""

import numpy as np
import pandas as pd

from src.intelligence.academic_analytics import (
    student_academic_breakdown,
)

from src.intelligence.performance_config import (
    DEFAULT_PERFORMANCE_CONFIG,
    PerformanceConfig,
)

from src.intelligence.diagnostic_config import (
    DEFAULT_DIAGNOSTIC_CONFIG,
    DiagnosticConfig,
)

from src.intelligence.performance_models import (
    PerformanceError,
)


REQUIRED_COLUMNS = (
    "total_questions",
    "attempted",
    "correct",
    "incorrect",
    "skipped",
    "accuracy",
    "attempt_rate",
    "miss_rate",
    "error_rate",
    "marks_lost",
    "tests_count",
    "has_sufficient_evidence",
)


def validate_diagnostic_input(
    dataframe: pd.DataFrame,
) -> None:

    missing = set(REQUIRED_COLUMNS) - set(
        dataframe.columns
    )

    if missing:

        raise PerformanceError(
            f"Missing diagnostic columns: {sorted(missing)}"
        )

    required_non_null = [
        column
        for column in REQUIRED_COLUMNS
        if column not in ("accuracy", "error_rate")
    ]

    if dataframe[
        required_non_null
    ].isna().any().any():

        raise PerformanceError(
            "Missing required diagnostic values."
        )

    for column in (
        "accuracy",
        "attempt_rate",
        "miss_rate",
        "error_rate",
    ):

        values = dataframe[column].dropna()

        if not values.between(0, 100).all():

            raise PerformanceError(
                f"Invalid percentage: {column}"
            )

    if dataframe["marks_lost"].lt(0).any():

        raise PerformanceError(
            "Marks lost cannot be negative."
        )

    if not np.isfinite(
        dataframe["marks_lost"].to_numpy(dtype=float)
    ).all():

        raise PerformanceError(
            "Non-finite marks lost."
        )

    if not pd.api.types.is_bool_dtype(
        dataframe["has_sufficient_evidence"]
    ):

        raise PerformanceError(
            "Evidence indicator must be Boolean."
        )

    if (
        dataframe["has_sufficient_evidence"]
        & (
            dataframe["accuracy"].isna()
            | dataframe["error_rate"].isna()
        )
    ).any():

        raise PerformanceError(
            "Eligible groups require defined accuracy."
        )


def classify_academic_group(
    row: pd.Series,
    config: DiagnosticConfig = DEFAULT_DIAGNOSTIC_CONFIG,
) -> str:

    if not bool(row["has_sufficient_evidence"]):

        return "insufficient_evidence"

    accuracy = float(row["accuracy"])

    miss_rate = float(row["miss_rate"])

    attempt_rate = float(row["attempt_rate"])

    if (
        accuracy >= config.strength_accuracy
        and miss_rate <= config.strength_maximum_miss_rate
        and attempt_rate >= config.strength_minimum_attempt_rate
    ):

        return "strength"

    if (
        accuracy <= config.weakness_accuracy
        or miss_rate >= config.weakness_miss_rate
    ):

        return "learning_gap"

    return "needs_attention"


def calculate_priority_scores(
    dataframe: pd.DataFrame,
    config: DiagnosticConfig = DEFAULT_DIAGNOSTIC_CONFIG,
) -> pd.Series:

    validate_diagnostic_input(dataframe)

    if dataframe.empty:

        return pd.Series(
            index=dataframe.index,
            dtype="Float64",
            name="priority_score",
        )

    total_lost = float(
        dataframe["marks_lost"].sum()
    )

    if total_lost > 0:

        loss_share = (
            dataframe["marks_lost"] / total_lost
        )

    else:

        loss_share = pd.Series(
            0.0,
            index=dataframe.index,
        )

    scores = 100 * (
        config.miss_rate_weight
        * dataframe["miss_rate"].div(100)

        + config.marks_lost_weight
        * loss_share

        + config.error_rate_weight
        * dataframe["error_rate"].div(100)
    )

    scores = scores.astype("Float64")

    scores = scores.where(
        dataframe["has_sufficient_evidence"],
        pd.NA,
    )

    scores.name = "priority_score"

    return scores


def build_evidence_summary(
    row: pd.Series,
) -> str:

    questions = int(row["total_questions"])

    attempted = int(row["attempted"])

    tests = int(row["tests_count"])

    correct = int(row["correct"])

    incorrect = int(row["incorrect"])

    skipped = int(row["skipped"])

    accuracy = (
        f"{float(row['accuracy']):.1f}%"
        if pd.notna(row["accuracy"])
        else "undefined"
    )

    return (
        f"{questions} questions across {tests} assessments; "
        f"{attempted} attempted, "
        f"{correct} correct, "
        f"{incorrect} incorrect, "
        f"{skipped} skipped. "
        f"Accuracy: {accuracy}; "
        f"miss rate: {float(row['miss_rate']):.1f}%; "
        f"marks lost: {float(row['marks_lost']):.0f}."
    )


def build_diagnostic_reason(
    row: pd.Series,
    config: DiagnosticConfig = DEFAULT_DIAGNOSTIC_CONFIG,
) -> str:

    classification = row["classification"]

    if classification == "insufficient_evidence":

        return (
            "Minimum analytical evidence requirements "
            "were not met. More assessment evidence is needed."
        )

    if classification == "strength":

        return (
            "Accuracy, attempt rate and miss rate meet "
            "the configured strength criteria."
        )

    if classification == "learning_gap":

        reasons = []

        if row["accuracy"] <= config.weakness_accuracy:

            reasons.append(
                "accuracy is at or below the weakness threshold"
            )

        if row["miss_rate"] >= config.weakness_miss_rate:

            reasons.append(
                "miss rate is at or above the weakness threshold"
            )

        return (
            "; ".join(reasons).capitalize()
            + ". Underlying cause requires further analysis."
        )

    return (
        "Performance does not meet strength criteria, "
        "but does not cross the learning-gap thresholds."
    )


def diagnose_academic_performance(
    dataframe: pd.DataFrame,
    config: DiagnosticConfig = DEFAULT_DIAGNOSTIC_CONFIG,
) -> pd.DataFrame:

    validate_diagnostic_input(dataframe)

    result = dataframe.copy(deep=True)

    if result.empty:

        result["classification"] = pd.Series(
            dtype="string"
        )

        result["priority_score"] = pd.Series(
            dtype="Float64"
        )

        result["evidence_summary"] = pd.Series(
            dtype="string"
        )

        result["diagnostic_reason"] = pd.Series(
            dtype="string"
        )

        return result

    result["classification"] = result.apply(
        classify_academic_group,
        axis=1,
        config=config,
    ).astype("string")

    result["priority_score"] = (
        calculate_priority_scores(
            result,
            config,
        )
    )

    # Strengths do not need remediation priorities.

    result.loc[
        result["classification"].eq("strength"),
        "priority_score",
    ] = pd.NA

    result["evidence_summary"] = result.apply(
        build_evidence_summary,
        axis=1,
    ).astype("string")

    result["diagnostic_reason"] = result.apply(
        build_diagnostic_reason,
        axis=1,
        config=config,
    ).astype("string")

    return result


def select_strengths(
    diagnostics: pd.DataFrame,
    limit: int = 3,
) -> pd.DataFrame:

    if limit < 1:

        raise PerformanceError(
            "Strength limit must be positive."
        )

    strengths = diagnostics.loc[
        diagnostics["classification"].eq("strength")
    ]

    return strengths.sort_values(
        [
            "accuracy",
            "miss_rate",
            "total_questions",
        ],
        ascending=[False, True, False],
        kind="stable",
    ).head(limit).reset_index(drop=True)


def select_weaknesses(
    diagnostics: pd.DataFrame,
    limit: int = 3,
) -> pd.DataFrame:

    if limit < 1:

        raise PerformanceError(
            "Weakness limit must be positive."
        )

    weaknesses = diagnostics.loc[
        diagnostics["classification"].eq(
            "learning_gap"
        )
    ]

    return weaknesses.sort_values(
        [
            "priority_score",
            "marks_lost",
            "total_questions",
        ],
        ascending=False,
        kind="stable",
    ).head(limit).reset_index(drop=True)


def select_attention_areas(
    diagnostics: pd.DataFrame,
    limit: int = 3,
) -> pd.DataFrame:

    if limit < 1:

        raise PerformanceError(
            "Attention limit must be positive."
        )

    attention = diagnostics.loc[
        diagnostics["classification"].eq(
            "needs_attention"
        )
    ]

    return attention.sort_values(
        ["priority_score", "marks_lost"],
        ascending=False,
        kind="stable",
    ).head(limit).reset_index(drop=True)


def summarize_diagnostics(
    diagnostics: pd.DataFrame,
) -> dict[str, int]:

    categories = (
        "strength",
        "learning_gap",
        "needs_attention",
        "insufficient_evidence",
    )

    counts = diagnostics[
        "classification"
    ].value_counts()

    return {
        category: int(counts.get(category, 0))
        for category in categories
    }


def student_strength_weakness_analysis(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    performance_config: PerformanceConfig = (
        DEFAULT_PERFORMANCE_CONFIG
    ),
    diagnostic_config: DiagnosticConfig = (
        DEFAULT_DIAGNOSTIC_CONFIG
    ),
) -> dict:

    breakdown = student_academic_breakdown(
        dataframe,
        student_id,
        through_test_number,
        performance_config,
    )

    results = {}

    for level in (
        "subjects",
        "chapters",
        "topics",
        "difficulty",
    ):

        diagnostics = diagnose_academic_performance(
            breakdown[level],
            diagnostic_config,
        )

        results[level] = {
            "diagnostics": diagnostics,

            "strengths": select_strengths(
                diagnostics,
                diagnostic_config.maximum_strengths,
            ),

            "weaknesses": select_weaknesses(
                diagnostics,
                diagnostic_config.maximum_weaknesses,
            ),

            "attention_areas": select_attention_areas(
                diagnostics,
                diagnostic_config.maximum_weaknesses,
            ),

            "summary": summarize_diagnostics(
                diagnostics
            ),
        }

    return {
        "student_id": student_id,
        "through_test_number": through_test_number,
        "levels": results,
    }
