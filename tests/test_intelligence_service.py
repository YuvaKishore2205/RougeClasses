"""Unified intelligence service integration tests."""

import json

import pandas as pd
import pytest

from src.data.processed_store import load_processed_attempts

from src.data.quality_report import make_json_safe

from src.intelligence.study_plan_config import StudyPlanConfig

from src.intelligence.performance_models import PerformanceError

from src.services.intelligence_service import (
    StudentIntelligenceService,
)

from src.services.intelligence_models import (
    StudentIntelligenceReport,
)


@pytest.fixture(scope="module")
def dataframe():

    return load_processed_attempts()


@pytest.fixture(scope="module")
def service(dataframe):

    return StudentIntelligenceService(dataframe)


@pytest.fixture(scope="module")
def student_id(service):

    return service.list_students().iloc[0]["student_id"]


@pytest.fixture(scope="module")
def report(service, student_id):

    return service.generate_report(student_id)


@pytest.mark.integration
def test_report_type(report):

    assert isinstance(
        report,
        StudentIntelligenceReport,
    )


@pytest.mark.integration
def test_student_count(service):

    assert len(service.list_students()) == 50


@pytest.mark.integration
@pytest.mark.parametrize("track", ["JEE", "NEET"])
def test_track_report(service, track):

    student_id = service.list_students(
        exam_track=track
    ).iloc[0]["student_id"]

    result = service.generate_report(student_id)

    assert result.performance.profile.exam_track == track

    assert result.performance.overall_performance.total_questions == 450


@pytest.mark.integration
def test_performance_conservation(report):

    metrics = report.performance.overall_performance

    assert (
        metrics.correct
        + metrics.incorrect
        + metrics.skipped
        == metrics.total_questions
    )


@pytest.mark.integration
def test_error_dna_conservation(report):

    assert len(report.error_dna) == 450

    assert report.error_dna["attempt_uid"].is_unique


@pytest.mark.integration
def test_readiness_bounds(report):

    score = report.readiness["current"].readiness_score

    assert score is not None

    assert 0 <= score <= 100


@pytest.mark.integration
def test_priority_count(report):

    assert len(report.learning_priorities) <= 3


@pytest.mark.integration
def test_recommendation_alignment(report):

    assert len(report.recommendations) == len(
        report.learning_priorities
    )

    expected = list(
        report.learning_priorities["topic"]
    )

    actual = [
        item.topic
        for item in report.recommendations
    ]

    assert actual == expected


@pytest.mark.integration
def test_study_plan_budget(report):

    expected = 360 if report.recommendations else 0

    assert report.study_plan.total_study_minutes == expected


@pytest.mark.integration
def test_custom_study_budget(service, student_id):

    result = service.generate_report(
        student_id,
        study_config=StudyPlanConfig(
            daily_study_minutes=120
        ),
    )

    expected = 240 if result.recommendations else 0

    assert result.study_plan.total_study_minutes == expected


@pytest.mark.integration
def test_historical_cutoff(service, student_id):

    result = service.generate_report(
        student_id,
        through_test_number=3,
    )

    assert result.through_test_number == 3

    assert len(result.error_dna) == 270

    assert result.readiness[
        "current"
    ].assessments_used == (1, 2, 3)

    assert result.error_dna["test_number"].max() == 3


@pytest.mark.integration
def test_first_assessment(service, student_id):

    result = service.generate_report(
        student_id,
        through_test_number=1,
    )

    assert len(result.error_dna) == 90

    assert result.readiness[
        "current"
    ].readiness_score is None

    assert result.learning_priorities.empty

    assert not result.recommendations

    assert not result.study_plan.sessions


@pytest.mark.integration
def test_unknown_student(service):

    with pytest.raises(PerformanceError):

        service.generate_report("UNKNOWN_STUDENT")


@pytest.mark.integration
def test_json_serialization(report):

    json.dumps(
        make_json_safe(report.summary()),
        allow_nan=False,
    )


@pytest.mark.integration
def test_report_limitations(report):

    assert report.limitations


@pytest.mark.integration
def test_input_not_modified(dataframe, student_id):

    original = dataframe.copy(deep=True)

    service = StudentIntelligenceService(dataframe)

    service.generate_report(student_id)

    pd.testing.assert_frame_equal(
        dataframe,
        original,
    )


@pytest.mark.integration
def test_historical_isolation(
    dataframe,
    service,
    student_id,
):

    full = service.generate_report(
        student_id,
        through_test_number=3,
    )

    truncated = dataframe.loc[
        dataframe["test_number"].le(3)
    ].copy()

    historical = StudentIntelligenceService(
        truncated
    ).generate_report(student_id)

    assert (
        full.readiness["current"].to_dict()
        == historical.readiness["current"].to_dict()
    )

    pd.testing.assert_frame_equal(
        full.learning_priorities,
        historical.learning_priorities,
    )

    assert full.recommendations == historical.recommendations

    assert (
        full.study_plan.to_dict()
        == historical.study_plan.to_dict()
    )