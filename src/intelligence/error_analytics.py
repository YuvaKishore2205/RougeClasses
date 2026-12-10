
"""Student and academic Error DNA analytics."""

import pandas as pd

from src.intelligence.error_dna import (
    ErrorDNAEngine,
)

from src.intelligence.error_dna_config import (
    DEFAULT_ERROR_DNA_CONFIG,
    ERROR_CATEGORIES,
    ERROR_LABELS,
    SUPPORTED_ERROR_CATEGORIES,
    UNSUPPORTED_CATEGORY_REASONS,
    ErrorDNAConfig,
)

from src.intelligence.error_dna_models import (
    ErrorDNAError,
)

from src.intelligence.performance import (
    get_student_attempts,
    safe_percentage,
)


def validate_classified_data(
    dataframe: pd.DataFrame,
) -> None:

    required = {
        "attempt_uid",
        "response_status",
        "error_category",
        "error_confidence_score",
        "error_confidence_level",
        "error_evidence_status",
        "marks_lost",
    }

    missing = required - set(dataframe.columns)

    if missing:

        raise ErrorDNAError(
            f"Missing classification columns: {sorted(missing)}"
        )

    if not dataframe["attempt_uid"].is_unique:

        raise ErrorDNAError(
            "Duplicate classified attempt identities."
        )

    allowed = (
        *ERROR_CATEGORIES,
        "not_applicable",
    )

    if not dataframe["error_category"].isin(allowed).all():

        raise ErrorDNAError(
            "Unknown Error DNA category."
        )

    if not dataframe["response_status"].isin(
        ["correct", "incorrect", "skipped"]
    ).all():

        raise ErrorDNAError("Invalid response status.")

    correct = dataframe["response_status"].eq("correct")

    if not dataframe["error_category"].eq(
        "not_applicable"
    ).eq(correct).all():

        raise ErrorDNAError(
            "Classification applicability mismatch."
        )


def get_error_records(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    validate_classified_data(dataframe)

    return dataframe.loc[
        dataframe["response_status"].isin(
            ["incorrect", "skipped"]
        )
    ].copy()


def summarize_error_distribution(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    errors = get_error_records(dataframe)

    total_errors = len(errors)

    classified_count = int(
        errors["error_category"].isin(
            SUPPORTED_ERROR_CATEGORIES
        ).sum()
    )

    records = []

    for category in ERROR_CATEGORIES:

        subset = errors.loc[
            errors["error_category"].eq(category)
        ]

        count = len(subset)

        confidence = subset[
            "error_confidence_score"
        ].dropna()

        records.append({

            "error_category": category,

            "label": ERROR_LABELS[category],

            "count": count,

            "percentage_of_errors": safe_percentage(
                count,
                total_errors,
            ),

            "percentage_of_classified": (
                safe_percentage(
                    count,
                    classified_count,
                )
                if category in SUPPORTED_ERROR_CATEGORIES
                else None
            ),

            "incorrect_count": int(
                subset["response_status"]
                .eq("incorrect").sum()
            ),

            "skipped_count": int(
                subset["response_status"]
                .eq("skipped").sum()
            ),

            "marks_lost": float(
                subset["marks_lost"].sum()
            ),

            "mean_evidence_score": (
                float(confidence.mean())
                if not confidence.empty
                else None
            ),

            "category_supported": (
                category in SUPPORTED_ERROR_CATEGORIES
            ),

            "requires_additional_data": (
                category in UNSUPPORTED_CATEGORY_REASONS
            ),
        })

    result = pd.DataFrame(records)

    if result["count"].sum() != total_errors:

        raise ErrorDNAError(
            "Error distribution conservation failed."
        )

    return result


def calculate_error_summary(
    dataframe: pd.DataFrame,
) -> dict:

    errors = get_error_records(dataframe)

    supported = errors.loc[
        errors["error_category"].isin(
            SUPPORTED_ERROR_CATEGORIES
        )
    ]

    counts = supported[
        "error_category"
    ].value_counts()

    dominant_categories = []

    if not counts.empty:

        maximum = counts.max()

        dominant_categories = sorted(
            counts.loc[counts.eq(maximum)].index.tolist()
        )

    return {

        "total_questions": len(dataframe),

        "total_errors": len(errors),

        "incorrect": int(
            errors["response_status"].eq("incorrect").sum()
        ),

        "skipped": int(
            errors["response_status"].eq("skipped").sum()
        ),

        "classified_errors": len(supported),

        "insufficient_evidence": int(
            errors["error_category"]
            .eq("insufficient_evidence").sum()
        ),

        "classification_coverage": safe_percentage(
            len(supported),
            len(errors),
        ),

        "high_confidence_errors": int(
            supported["error_confidence_level"]
            .eq("high").sum()
        ),

        "moderate_confidence_errors": int(
            supported["error_confidence_level"]
            .eq("moderate").sum()
        ),

        "low_confidence_errors": int(
            supported["error_confidence_level"]
            .eq("low").sum()
        ),

        "competing_hypotheses": int(
            errors["error_evidence_status"]
            .eq("competing_hypotheses").sum()
        ),

        "dominant_categories": dominant_categories,

        "total_marks_lost": float(
            errors["marks_lost"].sum()
        ),

        "classified_marks_lost": float(
            supported["marks_lost"].sum()
        ),
    }


def grouped_error_analytics(
    dataframe: pd.DataFrame,
    group_columns: list[str],
) -> pd.DataFrame:

    validate_classified_data(dataframe)

    if not group_columns:

        raise ErrorDNAError(
            "Grouping columns are required."
        )

    if not set(group_columns).issubset(
        dataframe.columns
    ):

        raise ErrorDNAError(
            "Missing error grouping columns."
        )

    if dataframe[group_columns].isna().any().any():

        raise ErrorDNAError(
            "Missing academic grouping values."
        )

    grouping = (
        group_columns[0]
        if len(group_columns) == 1
        else group_columns
    )

    records = []

    for keys, group in dataframe.groupby(
        grouping,
        observed=True,
        sort=True,
    ):

        if not isinstance(keys, tuple):

            keys = (keys,)

        summary = calculate_error_summary(group)

        counts = group[
            "error_category"
        ].value_counts()

        records.append({

            **dict(zip(group_columns, keys)),

            **summary,

            **{
                category: int(counts.get(category, 0))
                for category in SUPPORTED_ERROR_CATEGORIES
            },

            "error_rate": safe_percentage(
                summary["total_errors"],
                len(group),
            ),
        })

    return pd.DataFrame(records)


def identify_error_hotspots(
    dataframe: pd.DataFrame,
    minimum_errors: int = 3,
    limit: int = 10,
) -> pd.DataFrame:

    if minimum_errors < 1 or limit < 1:

        raise ValueError(
            "Minimum errors and limit must be positive."
        )

    errors = get_error_records(dataframe)

    supported = errors.loc[
        errors["error_category"].isin(
            SUPPORTED_ERROR_CATEGORIES
        )
    ]

    keys = [
        "subject",
        "chapter",
        "topic",
        "error_category",
    ]

    hotspots = supported.groupby(
        keys,
        observed=True,
    ).agg(

        error_count=("attempt_uid", "size"),

        assessments=("test_id", "nunique"),

        marks_lost=("marks_lost", "sum"),

        mean_evidence_score=(
            "error_confidence_score", "mean"
        ),

    ).reset_index()

    hotspots = hotspots.loc[
        hotspots["error_count"].ge(minimum_errors)
    ]

    return hotspots.sort_values(

        [
            "marks_lost",
            "error_count",
            "mean_evidence_score",
            *keys,
        ],

        ascending=[
            False, False, False,
            True, True, True, True,
        ],

    ).head(limit).reset_index(drop=True)


def select_evidence_examples(
    dataframe: pd.DataFrame,
    examples_per_category: int = 3,
) -> pd.DataFrame:

    if examples_per_category < 1:

        raise ValueError(
            "Examples per category must be positive."
        )

    errors = get_error_records(dataframe)

    supported = errors.loc[
        errors["error_category"].isin(
            SUPPORTED_ERROR_CATEGORIES
        )
    ]

    columns = [

        "attempt_uid",

        "test_number",

        "subject",

        "chapter",

        "topic",

        "difficulty",

        "response_status",

        "error_category",

        "error_confidence_score",

        "error_confidence_level",

        "error_explanation",

        "error_hypotheses_json",
    ]

    ordered = supported.sort_values(

        [
            "error_confidence_score",
            "test_number",
            "attempt_uid",
        ],

        ascending=[False, False, True],
    )

    return ordered.groupby(
        "error_category",
        observed=True,
    ).head(
        examples_per_category
    )[columns].reset_index(drop=True)


def student_error_dna_analysis(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> dict:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    engine = ErrorDNAEngine(config)

    classified = engine.classify(attempts)

    return {

        "student_id": student_id,

        "engine_version": engine.version,

        "summary": calculate_error_summary(
            classified
        ),

        "distribution": summarize_error_distribution(
            classified
        ),

        "by_subject": grouped_error_analytics(
            classified,
            ["subject"],
        ),

        "by_chapter": grouped_error_analytics(
            classified,
            ["subject", "chapter"],
        ),

        "by_topic": grouped_error_analytics(
            classified,
            ["subject", "chapter", "topic"],
        ),

        "by_test": grouped_error_analytics(
            classified,
            ["test_number", "test_id"],
        ),

        "hotspots": identify_error_hotspots(
            classified
        ),

        "evidence_examples": select_evidence_examples(
            classified
        ),

        "classified_attempts": classified,

        "unsupported_categories": dict(
            UNSUPPORTED_CATEGORY_REASONS
        ),

        "limitations": [

            "Error categories are hypotheses, "
            "not confirmed diagnoses.",

            "Confidence scores measure rule support, "
            "not calibrated probabilities.",

            "Classification coverage is not accuracy.",

            "Skipped questions do not independently "
            "establish conceptual weakness.",

            "Unsupported categories require additional data.",
        ],
    }
