"""Evidence-based faculty intervention heuristics."""

import pandas as pd

from src.intelligence.performance import (
    calculate_performance,
)

from src.intelligence.batch_config import (
    DEFAULT_BATCH_CONFIG,
)


def identify_faculty_attention(
    comparison: pd.DataFrame,
    config=DEFAULT_BATCH_CONFIG,
) -> pd.DataFrame:

    result = comparison.copy()

    flags = []
    statuses = []

    for row in result.itertuples(index=False):

        reasons = []

        if not row.has_sufficient_evidence:

            statuses.append("insufficient_evidence")

            flags.append(
                "Collect additional assessment evidence."
            )

            continue

        if (
            pd.notna(row.accuracy)
            and row.accuracy
            <= config.low_accuracy_threshold
        ):

            reasons.append(
                f"Low accuracy ({row.accuracy:.1f}%)"
            )

        if (
            row.miss_rate
            >= config.high_miss_rate_threshold
        ):

            reasons.append(
                f"High miss rate ({row.miss_rate:.1f}%)"
            )

        if (
            row.skip_rate
            >= config.high_skip_rate_threshold
        ):

            reasons.append(
                f"High skip rate ({row.skip_rate:.1f}%)"
            )

        if reasons:

            statuses.append("faculty_review")

            flags.append("; ".join(reasons))

        else:

            statuses.append("routine_monitoring")

            flags.append(
                "No configured attention threshold triggered."
            )

    result["attention_status"] = statuses
    result["attention_reason"] = flags

    return result


def identify_reteaching_priorities(
    dataframe: pd.DataFrame,
    student_chapters: pd.DataFrame,
    config=DEFAULT_BATCH_CONFIG,
) -> pd.DataFrame:

    records = []

    for (subject, chapter), group in dataframe.groupby(
        ["subject", "chapter"],
        observed=True,
    ):

        metrics = calculate_performance(group)

        chapter_students = student_chapters.loc[
            student_chapters["subject"].eq(subject)
            & student_chapters["chapter"].eq(chapter)
            & student_chapters["has_sufficient_evidence"]
        ]

        eligible_students = len(chapter_students)

        affected_students = int(
            chapter_students["miss_rate"].ge(
                config.reteaching_miss_rate
            ).sum()
        )

        affected_percentage = (
            affected_students / eligible_students * 100
            if eligible_students
            else None
        )

        sufficient = (
            metrics.total_questions
            >= config.minimum_chapter_questions
            and eligible_students
            >= config.minimum_chapter_students
            and group["test_number"].nunique()
            >= config.minimum_chapter_tests
        )

        priority = (
            sufficient
            and metrics.miss_rate
            >= config.reteaching_miss_rate
            and affected_percentage is not None
            and affected_percentage
            >= config.reteaching_affected_students
        )

        records.append({
            "subject": subject,
            "chapter": chapter,
            **metrics.to_dict(),
            "eligible_students": eligible_students,
            "affected_students": affected_students,
            "affected_student_percentage": (
                affected_percentage
            ),
            "has_sufficient_evidence": sufficient,
            "reteaching_recommended": priority,
            "priority_score": (
                0.60 * metrics.miss_rate
                + 0.40 * affected_percentage
                if sufficient
                and affected_percentage is not None
                else None
            ),
            "recommended_action": (
                "Review common errors, reteach the chapter "
                "and conduct a short diagnostic reassessment."
                if priority
                else "Continue monitoring or collect evidence."
            ),
        })

    result = pd.DataFrame(records)

    if result.empty:
        return result

    return result.sort_values(
        ["reteaching_recommended", "priority_score"],
        ascending=[False, False],
        na_position="last",
    ).reset_index(drop=True)