"""Evidence-backed learning priority ranking."""

import pandas as pd

from src.intelligence.performance import get_student_attempts

from src.intelligence.academic_analytics import (
    calculate_grouped_performance,
)

from src.intelligence.priority_config import (
    DEFAULT_PRIORITY_CONFIG,
    PriorityConfig,
)


TOPIC_KEYS = [
    "exam_track",
    "subject",
    "chapter",
    "topic",
]


def calculate_topic_recurrence(
    attempts: pd.DataFrame,
    config: PriorityConfig = DEFAULT_PRIORITY_CONFIG,
) -> pd.DataFrame:

    sessions = calculate_grouped_performance(
        attempts,
        TOPIC_KEYS + ["test_id"],
    )

    sessions["poor_session"] = sessions["miss_rate"].ge(
        config.recurring_miss_threshold
    )

    recurrence = sessions.groupby(
        TOPIC_KEYS,
        observed=True,
    ).agg(
        observed_tests=("test_id", "nunique"),
        poor_tests=("poor_session", "sum"),
    ).reset_index()

    recurrence["recurrence_rate"] = (
        recurrence["poor_tests"]
        / recurrence["observed_tests"]
        * 100
    )

    return recurrence


def build_priority_candidates(
    attempts: pd.DataFrame,
    config: PriorityConfig = DEFAULT_PRIORITY_CONFIG,
) -> pd.DataFrame:

    topics = calculate_grouped_performance(
        attempts,
        TOPIC_KEYS,
    )

    recurrence = calculate_topic_recurrence(
        attempts,
        config,
    )

    topics = topics.merge(
        recurrence,
        on=TOPIC_KEYS,
        how="left",
        validate="one_to_one",
    )

    total_lost = topics["marks_lost"].sum()

    topics["marks_lost_share"] = (
        topics["marks_lost"] / total_lost * 100
        if total_lost > 0
        else 0.0
    )

    topics["has_sufficient_evidence"] = (
        topics["total_questions"].ge(config.minimum_questions)
        & topics["tests_count"].ge(config.minimum_tests)
    )

    topics["eligible"] = (
        topics["has_sufficient_evidence"]
        & topics["miss_rate"].ge(
            config.minimum_topic_miss_rate
        )
    )

    topics["priority_score"] = (
        topics["miss_rate"] * config.miss_rate_weight
        + topics["marks_lost_share"] * config.marks_lost_weight
        + topics["recurrence_rate"] * config.recurrence_weight
    )

    topics["priority_score"] = topics[
        "priority_score"
    ].where(topics["eligible"])

    return topics


def select_learning_priorities(
    candidates: pd.DataFrame,
    config: PriorityConfig = DEFAULT_PRIORITY_CONFIG,
) -> pd.DataFrame:

    result = candidates.loc[
        candidates["eligible"]
    ].copy()

    result = result.sort_values(
        [
            "priority_score",
            "marks_lost",
            "total_questions",
            "subject",
            "chapter",
            "topic",
        ],
        ascending=[False, False, False, True, True, True],
    ).head(config.maximum_priorities)

    result = result.reset_index(drop=True)

    result.insert(
        0,
        "priority_rank",
        range(1, len(result) + 1),
    )

    result["priority_reason"] = [
        (
            f"{row.miss_rate:.1f}% miss rate across "
            f"{row.total_questions} questions; "
            f"{row.marks_lost:.0f} associated marks lost; "
            f"poor performance in {row.poor_tests}/"
            f"{row.observed_tests} observed assessments."
        )
        for row in result.itertuples(index=False)
    ]

    return result


def student_learning_priorities(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: PriorityConfig = DEFAULT_PRIORITY_CONFIG,
) -> dict:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    candidates = build_priority_candidates(
        attempts,
        config,
    )

    priorities = select_learning_priorities(
        candidates,
        config,
    )

    return {
        "student_id": student_id,
        "through_test_number": int(
            attempts["test_number"].max()
        ),
        "candidates": candidates,
        "priorities": priorities,
        "total_topics": len(candidates),
        "eligible_topics": int(candidates["eligible"].sum()),
        "insufficient_evidence_topics": int(
            (~candidates["has_sufficient_evidence"]).sum()
        ),
        "limitations": [
            "Priority scores are heuristic rankings.",
            "Associated marks lost are not guaranteed recoverable marks.",
            "Recurrence depends on observed assessment exposure.",
        ],
    }