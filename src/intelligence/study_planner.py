"""Generate personalized two-day study plans."""

from dataclasses import replace

from src.intelligence.recommendation_models import Recommendation

from src.intelligence.recommendations import (
    generate_student_recommendations,
)

from src.intelligence.study_plan_config import (
    DEFAULT_STUDY_PLAN_CONFIG,
    STUDY_PLAN_VERSION,
    StudyPlanConfig,
)

from src.intelligence.study_plan_models import (
    StudyPlan,
    StudySession,
)


def allocate_minutes(
    recommendations: list[Recommendation],
    total_minutes: int,
    minimum_minutes: int,
) -> list[int]:

    if not recommendations:
        return []

    count = len(recommendations)

    if total_minutes < count * minimum_minutes:
        raise ValueError("Insufficient study time.")

    remaining = total_minutes - count * minimum_minutes

    weights = [
        max(0.0, item.priority_score)
        for item in recommendations
    ]

    if sum(weights) == 0:
        weights = [1.0] * count

    exact = [
        remaining * weight / sum(weights)
        for weight in weights
    ]

    allocations = [
        minimum_minutes + int(value)
        for value in exact
    ]

    leftover = total_minutes - sum(allocations)

    order = sorted(
        range(count),
        key=lambda index: (
            -(exact[index] - int(exact[index])),
            index,
        ),
    )

    for index in order[:leftover]:
        allocations[index] += 1

    return allocations


def split_session(
    minutes: int,
    maximum_minutes: int,
) -> list[int]:

    if minutes < 0 or maximum_minutes <= 0:
        raise ValueError("Invalid session duration.")

    if minutes == 0:
        return []

    count = (
        minutes + maximum_minutes - 1
    ) // maximum_minutes

    base, extra = divmod(minutes, count)

    return [
        base + int(index < extra)
        for index in range(count)
    ]


def build_topic_sessions(
    recommendation: Recommendation,
    minutes: int,
    day: int,
    config: StudyPlanConfig,
) -> list[StudySession]:

    durations = split_session(
        minutes,
        config.maximum_session_minutes,
    )

    sessions = []

    for index, duration in enumerate(durations):

        if day == 1 and index == 0:

            activity = "revision_and_guided_practice"

            instructions = (
                f"Study {recommendation.topic}. "
                + " ".join(recommendation.actions[:2])
            )

        elif day == 1:

            activity = "targeted_practice"

            instructions = (
                "Complete targeted practice and review "
                "incorrect solutions. "
                + recommendation.actions[-1]
            )

        else:

            activity = "independent_practice_and_review"

            instructions = (
                f"Practice {recommendation.topic} independently. "
                "Record incorrect answers, solving time "
                "and unresolved difficulties."
            )

        sessions.append(
            StudySession(
                day=day,
                session_number=0,

                subject=recommendation.subject,
                chapter=recommendation.chapter,
                topic=recommendation.topic,

                priority_rank=recommendation.priority_rank,

                activity_type=activity,
                duration_minutes=duration,
                break_after_minutes=config.break_minutes,

                instructions=instructions,

                expected_outcome=(
                    "Complete the allocated activity and record "
                    "evidence of understanding or remaining gaps."
                ),
            )
        )

    return sessions


def build_reassessment(
    config: StudyPlanConfig,
) -> StudySession:

    return StudySession(
        day=2,
        session_number=0,

        subject="Mixed",
        chapter="Priority topics",
        topic="Reassessment",

        priority_rank=None,

        activity_type="reassessment",

        duration_minutes=config.reassessment_minutes,

        break_after_minutes=0,

        instructions=(
            "Complete a short mixed diagnostic quiz "
            "covering the prioritized topics. "
            "Record accuracy, skipped questions and solving time."
        ),

        expected_outcome=(
            "Compare practice results with earlier evidence "
            "and identify topics requiring further support."
        ),
    )


def finalize_daily_sessions(
    sessions: list[StudySession],
) -> list[StudySession]:

    return [
        replace(
            session,
            session_number=index + 1,
            break_after_minutes=(
                0 if index == len(sessions) - 1
                else session.break_after_minutes
            ),
        )
        for index, session in enumerate(sessions)
    ]


def build_study_plan(
    student_id: str,
    through_test_number: int,
    recommendations: list[Recommendation],
    config: StudyPlanConfig = DEFAULT_STUDY_PLAN_CONFIG,
) -> StudyPlan:

    selected = sorted(
        recommendations,
        key=lambda item: item.priority_rank,
    )[:config.maximum_topics]

    sessions = []

    if selected:

        for day in (1, 2):

            budget = config.daily_study_minutes

            if day == 2:
                budget -= config.reassessment_minutes

            allocations = allocate_minutes(
                selected,
                budget,
                config.minimum_topic_minutes_per_day,
            )

            daily_sessions = []

            for recommendation, minutes in zip(
                selected,
                allocations,
            ):

                daily_sessions.extend(
                    build_topic_sessions(
                        recommendation,
                        minutes,
                        day,
                        config,
                    )
                )

            if day == 2:

                daily_sessions.append(
                    build_reassessment(config)
                )

            sessions.extend(
                finalize_daily_sessions(daily_sessions)
            )

    objectives = tuple(
        f"{item.subject} — {item.topic}: "
        f"{item.success_criteria}"
        for item in selected
    )

    return StudyPlan(
        student_id=student_id,

        through_test_number=through_test_number,

        horizon_hours=48,

        daily_study_minutes=config.daily_study_minutes,

        total_study_minutes=sum(
            session.duration_minutes
            for session in sessions
        ),

        total_break_minutes=sum(
            session.break_after_minutes
            for session in sessions
        ),

        sessions=tuple(sessions),

        status=(
            "plan_available"
            if selected
            else "no_eligible_priorities"
        ),

        objectives=objectives,

        limitations=(
            "Study time is a configurable planning assumption.",
            "Practice targets are goals, not guaranteed outcomes.",
            "The engine does not supply verified practice questions.",
            "Faculty or students should select suitable practice material.",
            "Breaks are additional to active study time.",
        ),

        engine_version=STUDY_PLAN_VERSION,
    )


def generate_student_study_plan(
    dataframe,
    student_id: str,
    through_test_number: int | None = None,
    config: StudyPlanConfig = DEFAULT_STUDY_PLAN_CONFIG,
) -> StudyPlan:

    result = generate_student_recommendations(
        dataframe,
        student_id,
        through_test_number,
    )

    return build_study_plan(
        student_id,
        result["through_test_number"],
        result["recommendations"],
        config,
    )