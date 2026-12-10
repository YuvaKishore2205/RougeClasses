
"""Sensitivity analysis for Error DNA heuristics."""

from dataclasses import asdict, replace

import pandas as pd

from src.intelligence.error_dna import (
    ErrorDNAEngine,
)

from src.intelligence.error_dna_config import (
    DEFAULT_ERROR_DNA_CONFIG,
    ERROR_CATEGORIES,
)

from src.intelligence.error_analytics import (
    calculate_error_summary,
    summarize_error_distribution,
)


def build_sensitivity_configs() -> dict:

    balanced = DEFAULT_ERROR_DNA_CONFIG

    conservative = replace(
        balanced,
        minimum_history_attempts=8,
        minimum_history_tests=3,
        weak_topic_accuracy=0.35,
        strong_topic_accuracy=0.85,
        minimum_hypothesis_score=0.70,
        minimum_winner_margin=0.20,
        elevated_cumulative_time_ratio=1.30,
    )

    permissive = replace(
        balanced,
        minimum_history_attempts=3,
        minimum_history_tests=1,
        weak_topic_accuracy=0.45,
        strong_topic_accuracy=0.70,
        minimum_hypothesis_score=0.55,
        minimum_winner_margin=0.10,
        elevated_cumulative_time_ratio=1.10,
    )

    return {
        "balanced": balanced,
        "conservative": conservative,
        "permissive": permissive,
    }


def compare_classifications(
    baseline: pd.DataFrame,
    candidate: pd.DataFrame,
) -> dict:

    columns = [
        "attempt_uid",
        "response_status",
        "error_category",
    ]

    merged = baseline[columns].merge(
        candidate[columns],
        on="attempt_uid",
        how="outer",
        suffixes=("_baseline", "_candidate"),
        validate="one_to_one",
        indicator=True,
    )

    if not merged["_merge"].eq("both").all():

        raise ValueError(
            "Classification identities do not match."
        )

    if not merged["response_status_baseline"].eq(
        merged["response_status_candidate"]
    ).all():

        raise ValueError(
            "Response statuses do not match."
        )

    errors = merged.loc[
        merged["response_status_baseline"].ne("correct")
    ]

    unchanged = errors["error_category_baseline"].eq(
        errors["error_category_candidate"]
    )

    total = len(errors)

    return {
        "total_errors": total,

        "unchanged": int(unchanged.sum()),

        "changed": int((~unchanged).sum()),

        "agreement_percentage": (
            float(unchanged.mean() * 100)
            if total else None
        ),

        "changed_percentage": (
            float((~unchanged).mean() * 100)
            if total else None
        ),
    }


def classification_transition_matrix(
    baseline: pd.DataFrame,
    candidate: pd.DataFrame,
) -> pd.DataFrame:

    columns = ["attempt_uid", "error_category"]

    merged = baseline[columns].merge(
        candidate[columns],
        on="attempt_uid",
        suffixes=("_baseline", "_candidate"),
        validate="one_to_one",
    )

    errors = merged.loc[
        merged["error_category_baseline"].ne(
            "not_applicable"
        )
    ]

    matrix = pd.crosstab(
        errors["error_category_baseline"],
        errors["error_category_candidate"],
    )

    return matrix.reindex(
        index=ERROR_CATEGORIES,
        columns=ERROR_CATEGORIES,
        fill_value=0,
    )


def run_sensitivity_analysis(
    dataframe: pd.DataFrame,
) -> dict:

    configurations = build_sensitivity_configs()

    baseline = ErrorDNAEngine(
        configurations["balanced"]
    ).classify(dataframe)

    summaries = []

    distributions = []

    comparisons = []

    transitions = {}

    for name, config in configurations.items():

        classified = (
            baseline
            if name == "balanced"
            else ErrorDNAEngine(config).classify(dataframe)
        )

        summary = calculate_error_summary(classified)

        summaries.append({
            "configuration": name,
            **summary,
        })

        distribution = summarize_error_distribution(
            classified
        )

        distribution.insert(
            0,
            "configuration",
            name,
        )

        distributions.append(distribution)

        comparison = compare_classifications(
            baseline,
            classified,
        )

        comparisons.append({
            "configuration": name,
            **comparison,
        })

        transitions[name] = (
            classification_transition_matrix(
                baseline,
                classified,
            )
        )

    return {
        "configurations": {
            name: asdict(config)
            for name, config in configurations.items()
        },

        "summary": pd.DataFrame(summaries),

        "distribution": pd.concat(
            distributions,
            ignore_index=True,
        ),

        "comparison": pd.DataFrame(comparisons),

        "transition_matrices": transitions,

        "limitations": [
            "Agreement measures stability, not accuracy.",
            "Configurations are heuristic scenarios.",
            "No verified error-cause labels are available.",
            "Multiple thresholds change simultaneously.",
        ],
    }
