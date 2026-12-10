"""Raw data to intelligence pipeline integration tests."""

import pandas as pd
import pytest

from src.data.loader import load_all_datasets

from src.data.preprocessor import (
    build_intelligence_dataset,
)

from src.data.processed_store import (
    load_processed_attempts,
)

from src.services.intelligence_service import (
    StudentIntelligenceService,
)


@pytest.fixture(scope="module")
def raw_datasets():

    return load_all_datasets()


@pytest.fixture(scope="module")
def rebuilt_dataset(raw_datasets):

    dataframe, _ = build_intelligence_dataset(
        raw_datasets
    )

    return dataframe


def test_raw_to_processed_count(
    raw_datasets,
    rebuilt_dataset,
):

    assert len(rebuilt_dataset) == len(
        raw_datasets.attempts
    )


def test_processed_schema(rebuilt_dataset):

    stored = load_processed_attempts()

    assert set(rebuilt_dataset.columns) == set(
        stored.columns
    )


def test_processed_identity(rebuilt_dataset):

    assert rebuilt_dataset["attempt_uid"].is_unique

    assert rebuilt_dataset["attempt_uid"].notna().all()


def test_raw_score_preservation(
    raw_datasets,
    rebuilt_dataset,
):

    assert (
        raw_datasets.attempts["marks_awarded"].sum()
        == rebuilt_dataset["marks_awarded"].sum()
    )


def test_rebuilt_dataset_matches_storage(
    rebuilt_dataset,
):

    stored = load_processed_attempts()

    columns = sorted(stored.columns)

    left = (
        rebuilt_dataset[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True)
    )

    right = (
        stored[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True)
    )

    pd.testing.assert_frame_equal(
        left,
        right,
        check_dtype=False,
        check_exact=False,
        rtol=1e-8,
        atol=1e-8,
    )


def test_historical_preprocessing_isolation(
    raw_datasets,
    rebuilt_dataset,
):

    modified = raw_datasets.copy()

    future_tests = modified.tests.loc[
        modified.tests["test_number"].gt(3),
        "test_id",
    ]

    future = modified.attempts[
        "test_id"
    ].isin(future_tests)

    modified.attempts.loc[
        future,
        "time_taken_seconds",
    ] *= 2

    updated, _ = build_intelligence_dataset(
        modified
    )

    original_history = rebuilt_dataset.loc[
        rebuilt_dataset["test_number"].le(3)
    ]

    updated_history = updated.loc[
        updated["test_number"].le(3)
    ]

    pd.testing.assert_frame_equal(
        original_history.sort_values(
            "attempt_uid"
        ).reset_index(drop=True),

        updated_history.sort_values(
            "attempt_uid"
        ).reset_index(drop=True),
    )


@pytest.mark.parametrize("track", ["JEE", "NEET"])
def test_raw_to_student_report(
    rebuilt_dataset,
    track,
):

    student_id = rebuilt_dataset.loc[
        rebuilt_dataset["exam_track"].eq(track),
        "student_id",
    ].iloc[0]

    service = StudentIntelligenceService(
        rebuilt_dataset
    )

    report = service.generate_report(student_id)

    assert report.performance.profile.exam_track == track

    assert report.through_test_number == 5

    assert (
        report.performance.overall_performance
        .total_questions == 450
    )

    assert len(report.error_dna) == 450

    assert len(report.recommendations) <= 3