import json

import pytest

from src.intelligence.recommendation_models import Recommendation

from src.intelligence.study_plan_config import StudyPlanConfig

from src.intelligence.study_planner import (
    allocate_minutes,
    split_session,
    build_study_plan,
)


@pytest.fixture
def recommendations():

    return [
        Recommendation(
            priority_rank=index + 1,
            subject="Physics",
            chapter="Mechanics",
            topic=f"Topic {index + 1}",
            priority_score=score,
            strategy="conceptual_gap",
            title="Concept revision",
            reason="Repeated performance difficulty.",
            evidence={},
            actions=("Revise concepts.", "Practice questions."),
            practice_questions=15,
            suggested_minutes=90,
            success_criteria="Answer 12 questions correctly.",
            faculty_review_required=True,
        )
        for index, score in enumerate([80, 60, 40])
    ]


@pytest.fixture
def plan(recommendations):

    return build_study_plan(
        "S1",
        5,
        recommendations,
    )


def test_allocation_conservation(recommendations):

    result = allocate_minutes(
        recommendations, 180, 15
    )

    assert sum(result) == 180


def test_priority_weighting(recommendations):

    result = allocate_minutes(
        recommendations, 180, 15
    )

    assert result[0] > result[1] > result[2]


def test_minimum_allocation(recommendations):

    result = allocate_minutes(
        recommendations, 90, 15
    )

    assert min(result) >= 15


def test_insufficient_budget(recommendations):

    with pytest.raises(ValueError):
        allocate_minutes(recommendations, 20, 15)


@pytest.mark.parametrize(
    "minutes",
    [15, 45, 46, 90, 91, 180],
)
def test_session_splitting(minutes):

    result = split_session(minutes, 45)

    assert sum(result) == minutes
    assert max(result) <= 45


def test_total_study_minutes(plan):

    assert plan.total_study_minutes == 360


def test_daily_budget(plan):

    for day in (1, 2):

        total = sum(
            session.duration_minutes
            for session in plan.sessions
            if session.day == day
        )

        assert total == 180


def test_session_duration(plan):

    assert all(
        0 < session.duration_minutes <= 45
        for session in plan.sessions
    )


def test_reassessment(plan):

    final = plan.sessions[-1]

    assert final.day == 2
    assert final.activity_type == "reassessment"
    assert final.duration_minutes == 30


def test_all_priorities_covered(plan):

    for day in (1, 2):

        ranks = {
            session.priority_rank
            for session in plan.sessions
            if session.day == day
        }

        assert {1, 2, 3}.issubset(ranks)


def test_breaks(plan):

    for day in (1, 2):

        sessions = [
            session
            for session in plan.sessions
            if session.day == day
        ]

        assert sessions[-1].break_after_minutes == 0

        assert all(
            session.break_after_minutes == 10
            for session in sessions[:-1]
        )


def test_empty_recommendations():

    plan = build_study_plan("S1", 5, [])

    assert plan.total_study_minutes == 0
    assert not plan.sessions
    assert plan.status == "no_eligible_priorities"


def test_custom_budget(recommendations):

    config = StudyPlanConfig(
        daily_study_minutes=120
    )

    plan = build_study_plan(
        "S1", 5, recommendations, config
    )

    assert plan.total_study_minutes == 240


def test_invalid_budget():

    with pytest.raises(ValueError):
        StudyPlanConfig(daily_study_minutes=10)


def test_serialization(plan):

    json.dumps(
        plan.to_dict(),
        allow_nan=False,
    )