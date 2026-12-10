"""End-to-end intelligence report export tests."""

import json

import pytest

from src.services.intelligence_service import (
    StudentIntelligenceService,
)

from src.services.batch_service import (
    BatchIntelligenceService,
)

from src.services.student_export import (
    export_student_json,
    export_student_markdown,
)

from src.services.batch_export import (
    export_batch_json,
    export_batch_markdown,
)

from src.data.processed_store import (
    load_processed_attempts,
)


@pytest.fixture(scope="module")
def dataframe():

    return load_processed_attempts()


@pytest.fixture(scope="module")
def student_service(dataframe):

    return StudentIntelligenceService(dataframe)


@pytest.fixture(scope="module")
def batch_service(dataframe):

    return BatchIntelligenceService(dataframe)


@pytest.fixture(
    scope="module",
    params=["JEE", "NEET"],
)
def student_report(
    dataframe,
    student_service,
    request,
):

    student_id = dataframe.loc[
        dataframe["exam_track"].eq(request.param),
        "student_id",
    ].iloc[0]

    return student_service.generate_report(
        student_id,
        through_test_number=5,
    )


def test_student_json(student_report):

    payload = json.loads(
        export_student_json(student_report)
    )

    required_sections = {
        "profile",
        "overall_performance",
        "latest_performance",
        "assessment_history",
        "academic_breakdown",
        "diagnostics",
        "error_dna",
        "time_confidence",
        "readiness",
        "learning_priorities",
        "recommendations",
        "study_plan",
        "limitations",
    }

    assert required_sections.issubset(payload)

    assert (
        payload["overall_performance"]
        ["total_questions"] == 450
    )


def test_student_markdown(student_report):

    content = export_student_markdown(
        student_report
    )

    required_sections = [
        "Performance Summary",
        "Assessment History",
        "Academic Strengths and Gaps",
        "Error DNA",
        "Time-Confidence Matrix",
        "Readiness Index",
        "Learning Priorities",
        "Personalized Recommendations",
        "48-Hour Study Plan",
        "Limitations and Next Data Needed",
    ]

    for section in required_sections:

        assert section in content


def test_student_response_conservation(
    student_report,
):

    metrics = (
        student_report.performance
        .overall_performance
    )

    assert (
        metrics.correct
        + metrics.incorrect
        + metrics.skipped
        == metrics.total_questions
    )


def test_student_error_conservation(student_report):

    payload = json.loads(
        export_student_json(student_report)
    )

    metrics = payload["overall_performance"]

    distribution = payload["error_dna"]["distribution"]

    assert distribution is not None

    assert sum(
        row["count"] for row in distribution
    ) == (
        metrics["incorrect"]
        + metrics["skipped"]
    )


def test_student_timing_conservation(student_report):

    payload = json.loads(
        export_student_json(student_report)
    )

    distribution = payload[
        "time_confidence"
    ]["distribution"]

    assert sum(
        row["count"] for row in distribution
    ) == 450


def test_student_readiness_bounds(student_report):

    current = student_report.readiness["current"]

    assert current.readiness_score is not None

    assert 0 <= current.readiness_score <= 100


def test_study_plan_budget(student_report):

    plan = student_report.study_plan

    if plan.sessions:

        for day in (1, 2):

            minutes = sum(
                session.duration_minutes
                for session in plan.sessions
                if session.day == day
            )

            assert minutes == plan.daily_study_minutes

    else:

        assert plan.total_study_minutes == 0

        assert not student_report.recommendations


def test_recommendation_alignment(student_report):

    priorities = student_report.learning_priorities

    for recommendation in student_report.recommendations:

        matching = priorities.loc[
            priorities["subject"].eq(
                recommendation.subject
            )
            & priorities["chapter"].eq(
                recommendation.chapter
            )
            & priorities["topic"].eq(
                recommendation.topic
            )
        ]

        assert not matching.empty


@pytest.mark.parametrize("track", ["JEE", "NEET"])
def test_first_assessment_export(
    dataframe,
    student_service,
    track,
):

    student_id = dataframe.loc[
        dataframe["exam_track"].eq(track),
        "student_id",
    ].iloc[0]

    report = student_service.generate_report(
        student_id,
        through_test_number=1,
    )

    payload = json.loads(
        export_student_json(report)
    )

    assert (
        payload["readiness"]["current"]
        ["readiness_score"] is None
    )

    assert (
        payload["overall_performance"]
        ["total_questions"] == 90
    )

    assert export_student_markdown(report)


@pytest.mark.parametrize(
    "track,batch,students,questions",
    [
        ("JEE", "JEE-2027-A", 13, 5850),
        ("JEE", "JEE-2027-B", 12, 5400),
        ("NEET", "NEET-2027-A", 12, 5400),
        ("NEET", "NEET-2027-B", 13, 5850),
    ],
)
def test_batch_export(
    batch_service,
    track,
    batch,
    students,
    questions,
):

    report = batch_service.generate_report(
        track,
        batch,
        5,
    )

    payload = json.loads(
        export_batch_json(report)
    )

    assert payload["exam_track"] == track

    assert payload["batch_id"] == batch

    assert payload["summary"]["students_count"] == students

    assert payload["summary"]["total_questions"] == questions

    assert len(payload["student_comparison"]) == students

    assert len(payload["miss_rate_heatmap"]) == students

    assert len(payload["accuracy_heatmap"]) == students

    assert "Faculty Review" in export_batch_markdown(
        report
    )


@pytest.mark.parametrize("track", ["JEE", "NEET"])
def test_batch_first_assessment(
    batch_service,
    track,
):

    report = batch_service.generate_report(
        track,
        through_test_number=1,
    )

    assert report.summary["students_count"] == 25

    assert report.summary["total_questions"] == 2250

    assert report.reteaching_priorities.empty

    assert not report.faculty_attention[
        "attention_status"
    ].eq("faculty_review").any()