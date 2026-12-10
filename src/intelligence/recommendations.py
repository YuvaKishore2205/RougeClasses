"""Generate personalized student learning recommendations."""

import pandas as pd

from src.intelligence.performance import get_student_attempts

from src.intelligence.learning_priorities import (
    student_learning_priorities,
)

from src.intelligence.error_dna import ErrorDNAEngine

from src.intelligence.recommendation_models import Recommendation

from src.intelligence.recommendation_rules import (
    get_recommendation_strategy,
)


SUPPORTED_STRATEGIES = (
    "conceptual_gap",
    "procedural_slip",
    "time_pressure",
    "careless_misread",
)

MINIMUM_ERROR_SUPPORT = 2
MINIMUM_ERROR_SHARE = 0.40
MINIMUM_CONFIDENCE_SCORE = 0.70

HIGH_SKIP_RATE = 30.0
SLOW_CORRECT_THRESHOLD = 50.0


def calculate_topic_evidence(
    attempts: pd.DataFrame,
) -> dict:

    errors = attempts.loc[
        attempts["is_incorrect"]
        | attempts["is_skipped"]
    ]

    supported = errors.loc[
        errors["error_category"].isin(SUPPORTED_STRATEGIES)
        & errors["error_confidence_score"].ge(
            MINIMUM_CONFIDENCE_SCORE
        )
    ]

    counts = supported["error_category"].value_counts()

    correct = attempts.loc[
        attempts["is_correct"]
        & attempts["time_ratio"].notna()
    ]

    slow_correct = int(
        correct["time_ratio"].gt(1.0).sum()
    )

    total = len(attempts)

    return {
        "total_questions": total,

        "total_errors": len(errors),

        "supported_error_counts": {
            str(category): int(count)
            for category, count in counts.items()
        },

        "skip_rate": (
            float(attempts["is_skipped"].sum() / total * 100)
            if total else None
        ),

        "slow_correct_count": slow_correct,

        "timed_correct_count": len(correct),

        "slow_correct_rate": (
            slow_correct / len(correct) * 100
            if len(correct) else None
        ),
    }


def choose_strategy(evidence: dict) -> tuple[str, str]:

    counts = evidence["supported_error_counts"]

    total_errors = evidence["total_errors"]

    ranked = sorted(
        counts.items(),
        key=lambda item: (-item[1], item[0]),
    )

    if ranked and total_errors:

        category, count = ranked[0]

        share = count / total_errors

        tied = (
            len(ranked) > 1
            and ranked[1][1] == count
        )

        if (
            not tied
            and count >= MINIMUM_ERROR_SUPPORT
            and share >= MINIMUM_ERROR_SHARE
        ):

            return category, (
                f"{count} of {total_errors} missed questions "
                f"support the {category.replace('_', ' ')} "
                "hypothesis at moderate or higher evidence strength."
            )

    skip_rate = evidence["skip_rate"]

    if skip_rate is not None and skip_rate >= HIGH_SKIP_RATE:

        return "high_skip_rate", (
            f"{skip_rate:.1f}% of questions were skipped. "
            "The underlying cause requires investigation."
        )

    slow_rate = evidence["slow_correct_rate"]

    if (
        slow_rate is not None
        and slow_rate >= SLOW_CORRECT_THRESHOLD
        and evidence["timed_correct_count"] >= 3
    ):

        return "slow_correct", (
            f"{slow_rate:.1f}% of timed correct answers "
            "exceeded their difficulty-adjusted expected time."
        )

    return "insufficient_evidence", (
        "The topic shows performance difficulties, "
        "but available evidence does not establish "
        "a dominant error hypothesis."
    )


def build_recommendation(
    priority,
    classified: pd.DataFrame,
) -> Recommendation:

    topic_attempts = classified.loc[
        classified["exam_track"].eq(priority.exam_track)
        & classified["subject"].eq(priority.subject)
        & classified["chapter"].eq(priority.chapter)
        & classified["topic"].eq(priority.topic)
    ]

    evidence = calculate_topic_evidence(topic_attempts)

    strategy, reason = choose_strategy(evidence)

    template = get_recommendation_strategy(strategy)

    evidence.update({
        "miss_rate": float(priority.miss_rate),
        "marks_lost": float(priority.marks_lost),
        "recurrence_rate": float(priority.recurrence_rate),
        "observed_tests": int(priority.observed_tests),
    })

    return Recommendation(
        priority_rank=int(priority.priority_rank),
        subject=str(priority.subject),
        chapter=str(priority.chapter),
        topic=str(priority.topic),
        priority_score=float(priority.priority_score),

        strategy=strategy,
        title=template["title"],
        reason=reason,

        evidence=evidence,
        actions=template["actions"],

        practice_questions=template["questions"],
        suggested_minutes=template["minutes"],
        success_criteria=template["success"],

        faculty_review_required=(
            strategy in (
                "conceptual_gap",
                "insufficient_evidence",
            )
        ),
    )


def generate_student_recommendations(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    *,
    priorities: pd.DataFrame | None = None,
    classified_attempts: pd.DataFrame | None = None,
) -> dict:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    if priorities is None:

        priority_result = student_learning_priorities(
            attempts,
            student_id,
        )

        priorities = priority_result["priorities"]

    recommendations = []

    if not priorities.empty:

        if classified_attempts is None:

            classified_attempts = (
                ErrorDNAEngine().classify(attempts)
            )

        if (
            set(classified_attempts["attempt_uid"])
            != set(attempts["attempt_uid"])
            or classified_attempts["attempt_uid"]
            .duplicated().any()
        ):
            raise ValueError(
                "Classified attempts do not match report scope."
            )

        for priority in priorities.itertuples(index=False):

            recommendations.append(
                build_recommendation(
                    priority,
                    classified_attempts,
                )
            )

    return {
        "student_id": student_id,

        "through_test_number": int(
            attempts["test_number"].max()
        ),

        "recommendations": recommendations,

        "recommendation_count": len(recommendations),

        "status": (
            "recommendations_available"
            if recommendations
            else "no_eligible_priorities"
        ),

        "limitations": [
            "Error categories are hypotheses, not confirmed causes.",
            "Practice targets are suggested learning objectives.",
            "Recommendations require student or faculty feedback.",
        ],
    }