
"""Integration tests for student Error DNA reports."""

import json

import pandas as pd
import pytest

from src.services.student_service import (
    StudentPerformanceService,
)

from src.intelligence.error_dna_config import (
    SUPPORTED_ERROR_CATEGORIES,
    UNSUPPORTED_ERROR_CATEGORIES,
)


@pytest.fixture(scope="module")
def service():

    return StudentPerformanceService()


@pytest.fixture(scope="module")
def student_id(service):

    return service.list_students().iloc[0][
        "student_id"
    ]


@pytest.fixture(scope="module")
def report(service, student_id):

    return service.generate_report(student_id)


@pytest.mark.integration
def test_error_dna_available(report):

    assert report.error_dna is not None


@pytest.mark.integration
def test_error_record_conservation(report):

    summary = report.error_dna["summary"]

    metrics = report.overall_performance

    assert summary["total_errors"] == (
        metrics.incorrect + metrics.skipped
    )


@pytest.mark.integration
def test_question_conservation(report):

    assert len(
        report.error_dna["classified_attempts"]
    ) == 450


@pytest.mark.integration
def test_error_distribution(report):

    assert (
        report.error_dna["distribution"]["count"].sum()
        == report.error_dna["summary"]["total_errors"]
    )


@pytest.mark.integration
def test_marks_lost_conservation(report):

    assert (
        report.error_dna["summary"]["total_marks_lost"]
        == report.overall_performance.marks_lost
    )


@pytest.mark.integration
def test_correct_responses_not_classified(report):

    attempts = report.error_dna["classified_attempts"]

    correct = attempts.loc[
        attempts["response_status"].eq("correct")
    ]

    assert correct["error_category"].eq(
        "not_applicable"
    ).all()


@pytest.mark.integration
def test_unsupported_categories_not_assigned(report):

    attempts = report.error_dna["classified_attempts"]

    assert not attempts["error_category"].isin(
        UNSUPPORTED_ERROR_CATEGORIES
    ).any()


@pytest.mark.integration
def test_confidence_scores_bounded(report):

    attempts = report.error_dna["classified_attempts"]

    scores = attempts[
        "error_confidence_score"
    ].dropna()

    assert scores.between(0, 1).all()


@pytest.mark.integration
def test_supported_scores_present(report):

    attempts = report.error_dna["classified_attempts"]

    supported = attempts.loc[
        attempts["error_category"].isin(
            SUPPORTED_ERROR_CATEGORIES
        )
    ]

    assert supported[
        "error_confidence_score"
    ].notna().all()


@pytest.mark.integration
def test_historical_cutoff(service, student_id):

    historical = service.generate_report(
        student_id,
        through_test_number=3,
    )

    assert historical.error_dna[
        "summary"
    ]["total_questions"] == 270

    assert historical.error_dna[
        "classified_attempts"
    ]["test_number"].max() == 3


@pytest.mark.integration
def test_historical_classifications_stable(
    service,
    student_id,
    report,
):

    historical = service.generate_report(
        student_id,
        through_test_number=3,
    )

    full = report.error_dna["classified_attempts"]

    expected = full.loc[
        full["test_number"].le(3)
    ]

    actual = historical.error_dna[
        "classified_attempts"
    ]

    columns = [
        "attempt_uid",
        "error_category",
        "error_confidence_score",
        "error_evidence_status",
    ]

    pd.testing.assert_frame_equal(
        expected[columns].sort_values(
            "attempt_uid"
        ).reset_index(drop=True),

        actual[columns].sort_values(
            "attempt_uid"
        ).reset_index(drop=True),
    )


@pytest.mark.integration
def test_first_assessment_history(report):

    attempts = report.error_dna["classified_attempts"]

    first = attempts.loc[
        attempts["test_number"].eq(1)
    ]

    history_categories = [
        "conceptual_gap",
        "procedural_slip",
        "careless_misread",
    ]

    assert not first["error_category"].isin(
        history_categories
    ).any()


@pytest.mark.integration
@pytest.mark.parametrize("track", ["JEE", "NEET"])
def test_both_exam_tracks(service, track):

    students = service.list_students(
        exam_track=track
    )

    student_id = students.iloc[0]["student_id"]

    report = service.generate_report(student_id)

    assert report.profile.exam_track == track

    assert report.error_dna["summary"][
        "total_questions"
    ] == 450


@pytest.mark.integration
def test_summary_serialization(report):

    serialized = json.dumps(
        report.summary(),
        allow_nan=False,
    )

    decoded = json.loads(serialized)

    assert "error_dna_summary" in decoded


@pytest.mark.integration
def test_academic_error_conservation(report):

    for level in (
        "by_subject",
        "by_chapter",
        "by_topic",
        "by_test",
    ):

        grouped = report.error_dna[level]

        assert grouped["total_errors"].sum() == (
            report.error_dna["summary"]["total_errors"]
        )
