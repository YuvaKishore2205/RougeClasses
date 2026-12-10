"""Batch intelligence integration and edge-case tests."""

import pandas as pd
import pytest

from src.data.processed_store import (
    load_processed_attempts,
)

from src.services.batch_service import (
    BatchIntelligenceService,
)

from src.intelligence.batch_analytics import (
    filter_batch_attempts,
    build_chapter_heatmap,
)

from src.intelligence.faculty_interventions import (
    identify_faculty_attention,
)


@pytest.fixture(scope="module")
def dataframe():

    return load_processed_attempts()


@pytest.fixture(scope="module")
def service(dataframe):

    return BatchIntelligenceService(dataframe)


@pytest.fixture(scope="module")
def report(service):

    return service.generate_report(
        "JEE",
        "JEE-2027-A",
        5,
    )


@pytest.mark.parametrize(
    "track",
    ["JEE", "NEET"],
)
def test_track_isolation(dataframe, track):

    result = filter_batch_attempts(
        dataframe,
        track,
    )

    assert result["exam_track"].nunique() == 1

    assert result["exam_track"].iloc[0] == track

    assert result["student_id"].nunique() == 25


def test_batch_isolation(dataframe):

    result = filter_batch_attempts(
        dataframe,
        "JEE",
         "JEE-2027-A",
    )

    assert result["batch_id"].nunique() == 1

    assert result["batch_id"].eq("JEE-2027-A").all()

    assert result["student_id"].nunique() == 13

    assert len(result) == 5850


def test_invalid_track(dataframe):

    with pytest.raises(ValueError):

        filter_batch_attempts(
            dataframe,
            "UNKNOWN",
        )


def test_invalid_batch(dataframe):

    with pytest.raises(ValueError):

        filter_batch_attempts(
            dataframe,
            "JEE",
            "NEET-2027-A",
        )


def test_assessment_cutoff(dataframe):

    result = filter_batch_attempts(
        dataframe,
        "JEE",
        "JEE-2027-A",
        2,
    )

    assert result["test_number"].max() == 2

    assert len(result) == 13 * 2 * 90


def test_batch_report_totals(report):

    assert report.summary["students_count"] == 13

    assert report.summary["tests_count"] == 65

    assert report.summary["total_questions"] == 5850


def test_student_comparison_conservation(report):

    assert (
        report.student_comparison[
            "total_questions"
        ].sum()
        == report.summary["total_questions"]
    )


def test_error_distribution_conservation(report):

    assert (
        report.error_dna["distribution"][
            "count"
        ].sum()
        == report.summary["incorrect"]
        + report.summary["skipped"]
    )


def test_timing_conservation(report):

    assert (
        report.time_confidence["distribution"][
            "count"
        ].sum()
        == report.summary["total_questions"]
    )


def test_heatmap_bounds(report):

    values = (
        report.miss_rate_heatmap
        .stack()
    )

    assert values.between(0, 100).all()


def test_missing_heatmap_evidence():

    data = pd.DataFrame({
        "student_id": ["S1", "S2"],
        "subject": ["Physics", "Physics"],
        "chapter": ["Motion", "Motion"],
        "miss_rate": [0.0, 90.0],
        "has_sufficient_evidence": [
            True,
            False,
        ],
    })

    result = build_chapter_heatmap(data)

    assert result.loc[
        "S1", "Physics / Motion"
    ] == 0

    assert pd.isna(
        result.loc["S2", "Physics / Motion"]
    )


def test_faculty_attention():

    data = pd.DataFrame({
        "student_id": ["S1", "S2", "S3"],
        "accuracy": [30.0, 85.0, 20.0],
        "miss_rate": [70.0, 15.0, 80.0],
        "skip_rate": [10.0, 5.0, 30.0],
        "has_sufficient_evidence": [
            True,
            True,
            False,
        ],
    })

    result = identify_faculty_attention(data)

    assert result["attention_status"].tolist() == [
        "faculty_review",
        "routine_monitoring",
        "insufficient_evidence",
    ]


def test_reteaching_priorities(report):

    priorities = report.reteaching_priorities

    assert len(priorities) <= 5

    assert priorities[
        "has_sufficient_evidence"
    ].all()

    assert priorities[
        "reteaching_recommended"
    ].all()


def test_same_track_comparison(report):

    assert report.student_comparison[
        "exam_track"
    ].eq("JEE").all()