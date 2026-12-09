
"""End-to-end preprocessing integrity tests."""

import numpy as np
import pandas as pd
import pytest

from src.data.preprocessor import (
    build_intelligence_dataset,
    validate_final_dataset,
)
from src.data.preprocessing_models import PreprocessingError
from src.data.preprocessing_contracts import (
    validate_enriched_attempt_contract,
)
from src.features.feature_registry import (
    FEATURES,
    get_feature_names,
    get_feature_dtypes,
)


@pytest.fixture(scope="module")
def prepared():

    from src.data.loader import load_all_datasets

    datasets = load_all_datasets()

    result, stages = build_intelligence_dataset(
        datasets
    )

    return datasets, result, stages


@pytest.mark.integration
def test_pipeline_shape(prepared):

    datasets, result, _ = prepared

    assert len(result) == len(datasets.attempts)

    assert result.shape == (22500, 54)


@pytest.mark.integration
def test_feature_registry_matches_dataset(prepared):

    _, result, _ = prepared

    assert len(FEATURES) == 35

    assert set(get_feature_names()).issubset(
        result.columns
    )


@pytest.mark.integration
def test_feature_datatypes(prepared):

    _, result, _ = prepared

    for column, dtype in get_feature_dtypes().items():

        assert str(result[column].dtype) == dtype


@pytest.mark.integration
def test_complete_feature_contract(prepared):

    datasets, result, _ = prepared

    validate_enriched_attempt_contract(
        result,
        original=datasets.attempts,
    )


@pytest.mark.integration
def test_unique_attempt_identity(prepared):

    _, result, _ = prepared

    assert result["attempt_uid"].is_unique

    assert result["attempt_uid"].notna().all()


@pytest.mark.integration
def test_composite_identity(prepared):

    _, result, _ = prepared

    assert not result.duplicated(
        ["test_id", "question_order"]
    ).any()


@pytest.mark.integration
def test_student_and_test_counts(prepared):

    _, result, _ = prepared

    assert result["student_id"].nunique() == 50

    assert result["test_id"].nunique() == 250


@pytest.mark.integration
def test_response_counts(prepared):

    _, result, _ = prepared

    assert result["is_correct"].sum() == 8947

    assert result["is_incorrect"].sum() == 11892

    assert result["is_skipped"].sum() == 1661

    assert result["is_attempted"].sum() == 20839


@pytest.mark.integration
def test_response_conservation(prepared):

    _, result, _ = prepared

    total = (
        result["is_correct"].astype(int)
        + result["is_incorrect"].astype(int)
        + result["is_skipped"].astype(int)
    )

    assert total.eq(1).all()


@pytest.mark.integration
def test_score_conservation(prepared):

    datasets, result, _ = prepared

    assert result["marks_awarded"].sum() == (
        datasets.attempts["marks_awarded"].sum()
    )


@pytest.mark.integration
def test_marks_lost(prepared):

    _, result, _ = prepared

    expected = {
        "correct": 0,
        "incorrect": 5,
        "skipped": 4,
    }

    for status, lost in expected.items():

        subset = result.loc[
            result["response_status"].eq(status)
        ]

        assert subset["marks_lost"].eq(lost).all()


@pytest.mark.integration
def test_timing_references(prepared):

    _, result, _ = prepared

    expected = {
        "easy": 45,
        "medium": 75,
        "hard": 110,
    }

    for difficulty, seconds in expected.items():

        subset = result.loc[
            result["difficulty"].eq(difficulty)
        ]

        assert subset[
            "expected_time_seconds"
        ].eq(seconds).all()


@pytest.mark.integration
def test_time_ratio(prepared):

    _, result, _ = prepared

    expected = (
        result["time_taken_seconds"]
        / result["expected_time_seconds"]
    )

    np.testing.assert_allclose(
        result["time_ratio"].to_numpy(dtype=float),
        expected.to_numpy(dtype=float),
    )


@pytest.mark.integration
def test_skipped_timing_indicators(prepared):

    _, result, _ = prepared

    skipped = result.loc[result["is_skipped"]]

    columns = [
        "is_fast",
        "is_slow",
        "is_unusually_fast",
        "is_unusually_slow",
    ]

    assert skipped[columns].isna().all().all()


@pytest.mark.integration
def test_attempted_timing_indicators(prepared):

    _, result, _ = prepared

    attempted = result.loc[result["is_attempted"]]

    total = (
        attempted["is_fast"].astype(int)
        + attempted["is_slow"].astype(int)
    )

    assert total.eq(1).all()


@pytest.mark.integration
def test_position_distribution(prepared):

    _, result, _ = prepared

    counts = result["position_band"].value_counts()

    assert counts["early"] == 7500

    assert counts["middle"] == 7500

    assert counts["late"] == 7500


@pytest.mark.integration
def test_first_assessment_history(prepared):

    _, result, _ = prepared

    first = result.loc[result["test_number"].eq(1)]

    assert len(first) == 4500

    assert first["prior_test_count"].eq(0).all()

    assert first["prior_topic_questions"].eq(0).all()

    assert first["prior_topic_accuracy"].isna().all()

    assert not first["has_topic_history"].any()


@pytest.mark.integration
def test_prior_test_counts(prepared):

    _, result, _ = prepared

    assert result["prior_test_count"].eq(
        result["test_number"] - 1
    ).all()


@pytest.mark.integration
def test_historical_accuracy_bounds(prepared):

    _, result, _ = prepared

    for column in (
        "prior_topic_accuracy",
        "prior_subject_accuracy",
        "prior_topic_miss_rate",
    ):

        assert result[column].dropna().between(
            0, 1
        ).all()


@pytest.mark.integration
def test_historical_counts_conservation(prepared):

    _, result, _ = prepared

    assert (
        result["prior_topic_correct"]
        + result["prior_topic_incorrect"]
    ).eq(
        result["prior_topic_attempted"]
    ).all()

    assert (
        result["prior_topic_attempted"]
        + result["prior_topic_skipped"]
    ).eq(
        result["prior_topic_questions"]
    ).all()


@pytest.mark.integration
def test_history_matches_raw_records(prepared):

    _, result, _ = prepared

    sample = result.sample(
        n=50,
        random_state=42,
    )

    for row in sample.itertuples():

        previous = result.loc[
            result["student_id"].eq(row.student_id)
            & result["exam_track"].eq(row.exam_track)
            & result["subject"].eq(row.subject)
            & result["chapter"].eq(row.chapter)
            & result["topic"].eq(row.topic)
            & result["test_number"].lt(row.test_number)
        ]

        assert row.prior_topic_questions == len(previous)

        assert row.prior_topic_correct == (
            previous["is_correct"].sum()
        )

        assert row.prior_topic_tests == (
            previous["test_id"].nunique()
        )


@pytest.mark.integration
def test_future_test_leakage(prepared):

    datasets, original, _ = prepared

    modified = datasets.copy()

    future_tests = modified.tests.loc[
        modified.tests["test_number"].eq(5),
        "test_id",
    ]

    mask = (
        modified.attempts["test_id"].isin(future_tests)
        & modified.attempts["response_status"].eq("incorrect")
    )

    assert mask.any()

    modified.attempts.loc[mask, "selected_option"] = (
        modified.attempts.loc[mask, "correct_option"]
    )

    modified.attempts.loc[mask, "response_status"] = "correct"

    modified.attempts.loc[mask, "is_correct"] = True

    modified.attempts.loc[mask, "marks_awarded"] = 4

    updated, _ = build_intelligence_dataset(modified)

    columns = [
        "attempt_uid",
        *[
            feature.name
            for feature in FEATURES
            if feature.historical
        ],
    ]

    pd.testing.assert_frame_equal(
        original[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True),

        updated[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True),
    )


@pytest.mark.integration
def test_pipeline_stage_preservation(prepared):

    _, _, stages = prepared

    assert len(stages) > 0

    for stage in stages:

        assert stage.input_rows == stage.output_rows


@pytest.mark.integration
def test_missing_record_rejected(prepared):

    _, result, _ = prepared

    with pytest.raises(PreprocessingError):

        validate_final_dataset(
            result.iloc[:-1],
            expected_rows=len(result),
        )


@pytest.mark.integration
def test_corrupted_score_rejected(prepared):

    _, result, _ = prepared

    modified = result.copy(deep=True)

    modified.loc[
        modified.index[0],
        "marks_lost",
    ] = 100

    with pytest.raises(PreprocessingError):

        validate_final_dataset(
            modified,
            expected_rows=len(modified),
        )


@pytest.mark.integration
def test_corrupted_history_rejected(prepared):

    _, result, _ = prepared

    modified = result.copy(deep=True)

    modified.loc[
        modified.index[0],
        "prior_topic_correct",
    ] = 100

    with pytest.raises(PreprocessingError):

        validate_final_dataset(
            modified,
            expected_rows=len(modified),
        )
