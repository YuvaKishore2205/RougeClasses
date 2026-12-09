
"""Structural and semantic validation regression tests."""

import pytest

from src.data.validator import validate_all_datasets


pytestmark = pytest.mark.dataset


def test_original_dataset_analytical_eligibility(
    datasets,
):
    report = validate_all_datasets(datasets)

    assert report.can_proceed

    assert report.analytics_status == (
        "PROCEED_WITH_LIMITATIONS"
    )


def test_original_question_ids_are_not_unique(
    datasets,
):
    assert not datasets.questions[
        "question_id"
    ].is_unique


def test_original_attempt_ids_are_not_unique(
    datasets,
):
    assert not datasets.attempts[
        "attempt_id"
    ].is_unique


def test_composite_attempt_key_is_unique(
    datasets,
):
    assert not datasets.attempts.duplicated(
        subset=["test_id", "question_order"]
    ).any()


def test_missing_required_column_is_blocked(
    datasets,
):
    datasets.students.drop(
        columns=["student_id"],
        inplace=True,
    )

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_duplicate_student_id_is_blocked(
    datasets,
):
    frame = datasets.students

    frame.loc[
        frame.index[1],
        "student_id",
    ] = frame.iloc[0]["student_id"]

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_duplicate_test_id_is_blocked(
    datasets,
):
    frame = datasets.tests

    frame.loc[
        frame.index[1],
        "test_id",
    ] = frame.iloc[0]["test_id"]

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_duplicate_composite_key_is_blocked(
    datasets,
):
    frame = datasets.attempts

    first = frame.index[0]
    second = frame.index[1]

    frame.loc[
        second,
        "test_id",
    ] = frame.loc[first, "test_id"]

    frame.loc[
        second,
        "question_order",
    ] = frame.loc[first, "question_order"]

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_invalid_marks_are_blocked(datasets):

    frame = datasets.attempts

    frame.loc[
        frame.index[0],
        "marks_awarded",
    ] = 999

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_orphan_student_reference_is_blocked(
    datasets,
):
    frame = datasets.attempts

    frame.loc[
        frame.index[0],
        "student_id",
    ] = "UNKNOWN_STUDENT"

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_orphan_test_reference_is_blocked(
    datasets,
):
    frame = datasets.attempts

    frame.loc[
        frame.index[0],
        "test_id",
    ] = "UNKNOWN_TEST"

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_negative_response_time_is_blocked(
    datasets,
):
    frame = datasets.attempts

    frame.loc[
        frame.index[0],
        "time_taken_seconds",
    ] = -10

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_invalid_response_status_is_blocked(
    datasets,
):
    frame = datasets.attempts

    frame.loc[
        frame.index[0],
        "response_status",
    ] = "UNKNOWN_STATUS"

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_empty_attempt_dataset_is_blocked(
    datasets,
):
    frame = datasets.attempts

    frame.drop(
        index=frame.index,
        inplace=True,
    )

    report = validate_all_datasets(datasets)

    assert not report.can_proceed


def test_inconsistent_correctness_flag_is_blocked(
    datasets,
):
    frame = datasets.attempts

    index = frame.index[0]

    original = int(
        frame.loc[index, "is_correct"]
    )

    frame.loc[
        index,
        "is_correct",
    ] = not original

    report = validate_all_datasets(datasets)

    assert not report.can_proceed
