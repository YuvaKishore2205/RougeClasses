"""Regression tests for the supplied assessment dataset."""

import pytest

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.performance import (
    calculate_performance,
)


@pytest.fixture(scope="module")
def dataframe():

    return load_processed_attempts()


@pytest.fixture(scope="module")
def metrics(dataframe):

    return calculate_performance(dataframe)


@pytest.mark.dataset
def test_dataset_shape(dataframe):

    assert dataframe.shape == (22500, 54)


@pytest.mark.dataset
def test_student_count(dataframe):

    assert dataframe["student_id"].nunique() == 50


@pytest.mark.dataset
def test_assessment_count(dataframe):

    assert dataframe["test_id"].nunique() == 250


@pytest.mark.dataset
def test_attempt_identity(dataframe):

    assert dataframe["attempt_uid"].is_unique

    assert dataframe["attempt_uid"].notna().all()


@pytest.mark.dataset
def test_composite_identity(dataframe):

    assert not dataframe.duplicated(
        ["test_id", "question_order"]
    ).any()


@pytest.mark.dataset
def test_questions_per_assessment(dataframe):

    counts = dataframe.groupby("test_id").size()

    assert counts.eq(90).all()


@pytest.mark.dataset
def test_assessments_per_student(dataframe):

    counts = dataframe.groupby(
        "student_id"
    )["test_id"].nunique()

    assert counts.eq(5).all()


@pytest.mark.dataset
def test_response_distribution(metrics):

    assert metrics.correct == 8947

    assert metrics.incorrect == 11892

    assert metrics.skipped == 1661


@pytest.mark.dataset
def test_total_attempted(metrics):

    assert metrics.attempted == 20839


@pytest.mark.dataset
def test_total_score(metrics):

    assert metrics.score == 23896

    assert metrics.max_score == 90000

    assert metrics.marks_lost == 66104


@pytest.mark.dataset
def test_score_conservation(metrics):

    expected = (
        metrics.correct * 4
        - metrics.incorrect
    )

    assert metrics.score == expected


@pytest.mark.parametrize(
    "track",
    ["JEE", "NEET"],
)
@pytest.mark.dataset
def test_track_distribution(dataframe, track):

    selected = dataframe.loc[
        dataframe["exam_track"].eq(track)
    ]

    assert len(selected) == 11250

    assert selected["student_id"].nunique() == 25



@pytest.mark.parametrize(
    "batch,students,questions",
    [
        ("JEE-2027-A", 13, 5850),
        ("JEE-2027-B", 12, 5400),
        ("NEET-2027-A", 12, 5400),
        ("NEET-2027-B", 13, 5850),
    ],
)
@pytest.mark.dataset
def test_batch_distribution(
    dataframe,
    batch,
    students,
    questions,
):

    selected = dataframe.loc[
        dataframe["batch_id"].eq(batch)
    ]

    assert len(selected) == questions

    assert selected["student_id"].nunique() == students


@pytest.mark.dataset
def test_expected_time_mapping(dataframe):

    mapping = {
        "easy": 45,
        "medium": 75,
        "hard": 110,
    }

    expected = dataframe["difficulty"].map(
        mapping
    )

    assert dataframe[
        "expected_time_seconds"
    ].eq(expected).all()