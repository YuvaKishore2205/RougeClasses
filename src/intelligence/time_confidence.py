"""Difficulty-adjusted response timing intelligence."""

import numpy as np
import pandas as pd

from src.intelligence.performance import (
    get_student_attempts,
    safe_percentage,
    safe_mean,
    safe_median,
    validate_performance_input,
)

from src.intelligence.performance_models import (
    PerformanceError,
)

from src.intelligence.time_confidence_config import (
    QUADRANTS,
    TIMING_CATEGORIES,
    CATEGORY_LABELS,
    CATEGORY_INTERPRETATIONS,
    DEFAULT_TIME_CONFIDENCE_CONFIG,
    TimeConfidenceConfig,
)


QUADRANT_COLUMN = "time_confidence_quadrant"



def classify_time_confidence(
    dataframe: pd.DataFrame,
    config: TimeConfidenceConfig = (
        DEFAULT_TIME_CONFIDENCE_CONFIG
    ),
) -> pd.DataFrame:

    """Classify responses using difficulty-adjusted timing evidence."""

    validate_performance_input(dataframe)

    result = dataframe.copy(deep=True)

    # --------------------------------------------------
    # Validate required timing columns
    # --------------------------------------------------

    required = {
        "expected_time_seconds",
        "time_taken_seconds",
        "time_ratio",
        "is_attempted",
        "is_correct",
        "is_incorrect",
        "is_skipped",
    }

    missing = required - set(result.columns)

    if missing:
        raise PerformanceError(
            f"Missing timing columns: {sorted(missing)}"
        )

    # --------------------------------------------------
    # Normalize timing values
    # --------------------------------------------------

    ratio = pd.to_numeric(
        result["time_ratio"],
        errors="coerce",
    )

    expected = pd.to_numeric(
        result["expected_time_seconds"],
        errors="coerce",
    )

    actual = pd.to_numeric(
        result["time_taken_seconds"],
        errors="coerce",
    )

    # --------------------------------------------------
    # Validate finite timing values
    # --------------------------------------------------

    finite_ratio = pd.Series(
        np.isfinite(
            ratio.to_numpy(
                dtype=float,
                na_value=np.nan,
            )
        ),
        index=result.index,
    )

    finite_expected = pd.Series(
        np.isfinite(
            expected.to_numpy(
                dtype=float,
                na_value=np.nan,
            )
        ),
        index=result.index,
    )

    finite_actual = pd.Series(
        np.isfinite(
            actual.to_numpy(
                dtype=float,
                na_value=np.nan,
            )
        ),
        index=result.index,
    )

    # --------------------------------------------------
    # Derive timing availability
    # --------------------------------------------------

    available = (
        result["is_attempted"].fillna(False)
        & finite_ratio
        & finite_expected
        & finite_actual
        & ratio.gt(0).fillna(False)
        & expected.gt(0).fillna(False)
        & actual.gt(0).fillna(False)
    ).fillna(False).astype("boolean")

    # Derived intelligence feature.
    # Does not modify the processed dataset schema.

    result["timing_available"] = available

    # --------------------------------------------------
    # Verify stored timing ratios
    # --------------------------------------------------

    if available.any():

        calculated = (
            actual.loc[available]
            / expected.loc[available]
        )

        if not np.allclose(
            calculated.to_numpy(dtype=float),
            ratio.loc[available].to_numpy(dtype=float),
            rtol=1e-6,
            atol=1e-8,
        ):
            raise PerformanceError(
                "Stored timing ratios are inconsistent."
            )

    # --------------------------------------------------
    # Fast and slow response classification
    # --------------------------------------------------

    fast = (
        available
        & ratio.le(config.fast_threshold).fillna(False)
    )

    slow = (
        available
        & ratio.gt(config.fast_threshold).fillna(False)
    )

    correct = result["is_correct"]

    incorrect = result["is_incorrect"]

    skipped = result["is_skipped"]

    # --------------------------------------------------
    # Time-Confidence quadrant classification
    # --------------------------------------------------

    conditions = [
        skipped,
        fast & correct,
        slow & correct,
        fast & incorrect,
        slow & incorrect,
    ]

    choices = [
        "skipped",
        "fast_correct",
        "slow_correct",
        "fast_incorrect",
        "slow_incorrect",
    ]

    result[QUADRANT_COLUMN] = pd.Series(
        np.select(
            [
                condition.to_numpy(
                    dtype=bool,
                    na_value=False,
                )
                for condition in conditions
            ],
            choices,
            default="timing_unavailable",
        ),
        index=result.index,
        dtype="string",
    )

    # --------------------------------------------------
    # Human-readable labels
    # --------------------------------------------------

    result["quadrant_label"] = (
        result[QUADRANT_COLUMN]
        .map(CATEGORY_LABELS)
        .astype("string")
    )

    result["quadrant_interpretation"] = (
        result[QUADRANT_COLUMN]
        .map(CATEGORY_INTERPRETATIONS)
        .astype("string")
    )

    return result



def summarize_quadrants(
    classified: pd.DataFrame,
) -> pd.DataFrame:

    if QUADRANT_COLUMN not in classified.columns:

        raise PerformanceError(
            "Time-Confidence classification is missing."
        )

    if not classified[QUADRANT_COLUMN].isin(
        TIMING_CATEGORIES
    ).all():

        raise PerformanceError(
            "Unknown timing category."
        )

    total = len(classified)

    attempted = int(
        classified["is_attempted"].sum()
    )

    timed_attempts = int(
        classified[QUADRANT_COLUMN].isin(
            QUADRANTS
        ).sum()
    )

    records = []

    for category in TIMING_CATEGORIES:

        subset = classified.loc[
            classified[QUADRANT_COLUMN].eq(category)
        ]

        count = len(subset)

        records.append({
            "quadrant": category,

            "label": CATEGORY_LABELS[category],

            "count": count,

            "percentage_of_questions": (
                safe_percentage(count, total)
            ),

            "percentage_of_attempted": (
                safe_percentage(count, attempted)
                if category != "skipped"
                else None
            ),

            "percentage_of_timed_attempts": (
                safe_percentage(count, timed_attempts)
                if category in QUADRANTS
                else None
            ),

            "mean_time_seconds": safe_mean(
                subset["time_taken_seconds"]
            ),

            "median_time_ratio": (
                safe_median(subset["time_ratio"])
                if category in QUADRANTS
                else None
            ),

            "marks_lost": float(
                (
                    subset["max_marks"]
                    - subset["marks_awarded"]
                ).sum()
            ),

            "interpretation": (
                CATEGORY_INTERPRETATIONS[category]
            ),
        })

    summary = pd.DataFrame(records)

    if summary["count"].sum() != total:

        raise PerformanceError(
            "Timing category conservation failed."
        )

    return summary


def calculate_timing_indicators(
    classified: pd.DataFrame,
    config: TimeConfidenceConfig = (
        DEFAULT_TIME_CONFIDENCE_CONFIG
    ),
) -> dict:

    counts = (
        classified[QUADRANT_COLUMN]
        .value_counts()
        .to_dict()
    )

    fc = int(counts.get("fast_correct", 0))

    sc = int(counts.get("slow_correct", 0))

    fi = int(counts.get("fast_incorrect", 0))

    si = int(counts.get("slow_incorrect", 0))

    skipped = int(counts.get("skipped", 0))

    unavailable = int(
        counts.get("timing_unavailable", 0)
    )

    timed = fc + sc + fi + si

    attempted = timed + unavailable

    return {
        "total_questions": len(classified),

        "attempted": attempted,

        "timed_attempts": timed,

        "skipped": skipped,

        "timing_unavailable": unavailable,

        "fast_correct": fc,

        "slow_correct": sc,

        "fast_incorrect": fi,

        "slow_incorrect": si,

        "timing_coverage": safe_percentage(
            timed, attempted
        ),

        "efficient_success_rate": safe_percentage(
            fc, timed
        ),

        "fast_response_accuracy": safe_percentage(
            fc, fc + fi
        ),

        "slow_response_accuracy": safe_percentage(
            sc, sc + si
        ),

        "correct_response_efficiency": safe_percentage(
            fc, fc + sc
        ),

        "fast_incorrect_rate": safe_percentage(
            fi, timed
        ),

        "slow_incorrect_rate": safe_percentage(
            si, timed
        ),

        "evidence_status": (
            "sufficient"
            if timed >= config.minimum_timed_attempts
            else "insufficient_evidence"
        ),
    }


def grouped_time_confidence(
    classified: pd.DataFrame,
    group_columns: list[str],
    config: TimeConfidenceConfig = (
        DEFAULT_TIME_CONFIDENCE_CONFIG
    ),
) -> pd.DataFrame:

    if not group_columns:

        raise PerformanceError(
            "Grouping columns are required."
        )

    if not set(group_columns).issubset(
        classified.columns
    ):

        raise PerformanceError(
            "Missing timing grouping columns."
        )

    if classified[group_columns].isna().any().any():

        raise PerformanceError(
            "Missing timing group values."
        )

    records = []

    grouping = (
        group_columns[0]
        if len(group_columns) == 1
        else group_columns
    )

    for keys, group in classified.groupby(
        grouping,
        observed=True,
        sort=True,
    ):

        if not isinstance(keys, tuple):

            keys = (keys,)

        records.append({
            **dict(zip(group_columns, keys)),

            **calculate_timing_indicators(
                group,
                config,
            ),
        })

    columns = [
        *group_columns,
        *calculate_timing_indicators(
            classified.iloc[:0],
            config,
        ).keys(),
    ]

    return pd.DataFrame(
        records,
        columns=columns,
    )


def student_time_confidence_analysis(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: TimeConfidenceConfig = (
        DEFAULT_TIME_CONFIDENCE_CONFIG
    ),
) -> dict:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    classified = classify_time_confidence(
        attempts,
        config,
    )

    return {
        "student_id": student_id,

        "fast_threshold": config.fast_threshold,

        "distribution": summarize_quadrants(
            classified
        ),

        "indicators": calculate_timing_indicators(
            classified,
            config,
        ),

        "by_subject": grouped_time_confidence(
            classified,
            ["subject"],
            config,
        ),

        "by_chapter": grouped_time_confidence(
            classified,
            ["subject", "chapter"],
            config,
        ),

        "by_difficulty": grouped_time_confidence(
            classified,
            ["difficulty"],
            config,
        ),

        "by_test": grouped_time_confidence(
            classified,
            ["test_number", "test_id"],
            config,
        ),

        "classified_attempts": classified,
    }