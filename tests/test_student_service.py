"""Integration tests for student intelligence."""

import json

import pandas as pd
import pytest

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.performance_models import (
    PerformanceError,
)

from src.services.student_models import (
    StudentPerformanceReport,
)

from src.services.student_service import (
    StudentPerformanceService,
)


@pytest.fixture(scope="module")
def processed_attempts():

    return load_processed_attempts()


@pytest.fixture(scope="module")
def service(processed_attempts):

    return StudentPerformanceService(
        processed_attempts
    )


@pytest.fixture(scope="module")
def student_id(service):

    return service.list_students().iloc[0][
        "student_id"
    ]


@pytest.fixture(scope="module")
def report(service, student_id):

    return service.generate_report(student_id)


@pytest.mark.integration
def test_student_count(service):

    assert len(service.list_students()) == 50


@pytest.mark.integration
@pytest.mark.parametrize(
    "track",
    ["JEE", "NEET"],
)
def test_track_filter(service, track):

    students = service.list_students(
        exam_track=track
    )

    assert len(students) == 25

    assert students["exam_track"].eq(track).all()


@pytest.mark.integration
def test_batch_filter(service):

    students = service.list_students(
        batch_id="JEE-2027-A"
    )

    assert len(students) == 13

    assert students["batch_id"].eq(
        "JEE-2027-A"
    ).all()


@pytest.mark.integration
def test_student_profile(service, student_id):

    profile = service.get_student_profile(
        student_id
    )

    assert profile.student_id == student_id

    assert profile.exam_track in ("JEE", "NEET")


@pytest.mark.integration
def test_available_tests(service, student_id):

    tests = service.get_available_tests(
        student_id
    )

    assert len(tests) == 5

    assert tests["test_number"].tolist() == [
        1, 2, 3, 4, 5
    ]


@pytest.mark.integration
def test_report_type(report):

    assert isinstance(
        report,
        StudentPerformanceReport,
    )


@pytest.mark.integration
def test_overall_performance(report):

    assert (
        report.overall_performance.total_questions
        == 450
    )

    assert report.overall_performance.max_score == 1800


@pytest.mark.integration
def test_latest_performance(report):

    assert (
        report.latest_performance.total_questions
        == 90
    )

    assert report.latest_performance.max_score == 360


@pytest.mark.integration
def test_assessment_history(report):

    assert len(report.assessment_history) == 5

    assert report.assessment_history[
        "total_questions"
    ].sum() == 450


@pytest.mark.integration
def test_academic_conservation(report):

    for grouped in report.academic_breakdown.values():

        assert grouped["total_questions"].sum() == 450

        assert grouped["score"].sum() == (
            report.overall_performance.score
        )


@pytest.mark.integration
def test_timing_conservation(report):

    distribution = report.time_confidence[
        "distribution"
    ]

    assert distribution["count"].sum() == 450

    assert distribution["marks_lost"].sum() == (
        report.overall_performance.marks_lost
    )


@pytest.mark.integration
def test_timing_indicators(report):

    indicators = report.time_confidence[
        "indicators"
    ]

    assert (
        indicators["timed_attempts"]
        + indicators["timing_unavailable"]
        + indicators["skipped"]
        == 450
    )


@pytest.mark.integration
def test_diagnostic_conservation(report):

    for analysis in report.diagnostics.values():

        assert sum(
            analysis["summary"].values()
        ) == len(analysis["diagnostics"])


@pytest.mark.integration
def test_historical_cutoff(service, student_id):

    report = service.generate_report(
        student_id,
        through_test_number=3,
    )

    assert report.through_test_number == 3

    assert len(report.assessment_history) == 3

    assert (
        report.overall_performance.total_questions
        == 270
    )

    assert report.time_confidence[
        "classified_attempts"
    ]["test_number"].max() == 3


@pytest.mark.integration
def test_first_test_only(service, student_id):

    report = service.generate_report(
        student_id,
        through_test_number=1,
    )

    assert (
        report.overall_performance.total_questions
        == 90
    )

    assert report.trends["accuracy"].direction == (
        "insufficient_evidence"
    )


@pytest.mark.integration
def test_unknown_student(service):

    with pytest.raises(PerformanceError):

        service.generate_report("UNKNOWN")


@pytest.mark.integration
def test_invalid_cutoff(service, student_id):

    with pytest.raises(PerformanceError):

        service.generate_report(
            student_id,
            through_test_number=0,
        )


@pytest.mark.integration
def test_summary_serialization(report):

    result = json.dumps(
        report.summary(),
        allow_nan=False,
    )

    assert isinstance(result, str)


@pytest.mark.integration
def test_report_limitations(report):

    assert len(report.limitations) > 0

    assert any(
        "synthetic" in limitation.lower()
        for limitation in report.limitations
    )


@pytest.mark.integration
def test_inconsistent_profile(processed_attempts):

    modified = processed_attempts.copy()

    index = modified.index[0]

    modified.loc[index, "student_name"] = (
        "Different Student Name"
    )

    with pytest.raises(PerformanceError):

        StudentPerformanceService(modified)


@pytest.mark.integration
def test_source_unchanged(
    processed_attempts,
    student_id,
):

    original = processed_attempts.copy(deep=True)

    service = StudentPerformanceService(
        processed_attempts
    )

    service.generate_report(student_id)

    pd.testing.assert_frame_equal(
        processed_attempts,
        original,
    )


@pytest.mark.integration
def test_future_assessments_do_not_change_history(
    processed_attempts,
    student_id,
):

    original_service = StudentPerformanceService(
        processed_attempts
    )

    original = original_service.generate_report(
        student_id,
        through_test_number=3,
    )

    modified = processed_attempts.copy(deep=True)

    mask = (
        modified["student_id"].eq(student_id)
        & modified["test_number"].gt(3)
    )

    modified.loc[mask, "is_correct"] = True

    modified.loc[mask, "is_incorrect"] = False

    modified.loc[mask, "is_skipped"] = False

    modified.loc[mask, "is_attempted"] = True

    modified.loc[mask, "marks_awarded"] = (
        modified.loc[mask, "max_marks"]
    )

    modified_service = StudentPerformanceService(
        modified
    )

    updated = modified_service.generate_report(
        student_id,
        through_test_number=3,
    )

    assert (
        original.overall_performance
        == updated.overall_performance
    )

    pd.testing.assert_frame_equal(
        original.assessment_history,
        updated.assessment_history,
    )