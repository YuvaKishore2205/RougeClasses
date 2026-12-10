"""Historical isolation and future-data leakage tests."""

import pandas as pd
import pytest

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.performance import (
    calculate_student_performance,
)

from src.intelligence.readiness import (
    calculate_student_readiness,
)

from src.intelligence.learning_priorities import (
    student_learning_priorities,
)

from src.intelligence.error_dna import (
    classify_error_dna,
)

from src.services.intelligence_service import (
    StudentIntelligenceService,
)


@pytest.fixture(scope="module")
def dataframe():

    return load_processed_attempts()


@pytest.fixture(
    scope="module",
    params=["JEE", "NEET"],
)
def student_data(dataframe, request):

    track = request.param

    student_id = dataframe.loc[
        dataframe["exam_track"].eq(track),
        "student_id",
    ].iloc[0]

    selected = dataframe.loc[
        dataframe["student_id"].eq(student_id)
    ].copy()

    return student_id, selected


def truncate(dataframe, cutoff):

    return dataframe.loc[
        dataframe["test_number"].le(cutoff)
    ].copy()


def test_performance_cutoff(student_data):

    student_id, dataframe = student_data

    full = calculate_student_performance(
        dataframe,
        student_id,
        through_test_number=3,
    )

    historical = calculate_student_performance(
        truncate(dataframe, 3),
        student_id,
    )

    assert full.to_dict() == historical.to_dict()


def test_readiness_cutoff(student_data):

    student_id, dataframe = student_data

    full = calculate_student_readiness(
        dataframe,
        student_id,
        through_test_number=3,
    )

    historical = calculate_student_readiness(
        truncate(dataframe, 3),
        student_id,
    )

    assert full.to_dict() == historical.to_dict()


def test_learning_priority_cutoff(student_data):

    student_id, dataframe = student_data

    full = student_learning_priorities(
        dataframe,
        student_id,
        through_test_number=3,
    )

    historical = student_learning_priorities(
        truncate(dataframe, 3),
        student_id,
    )

    pd.testing.assert_frame_equal(
        full["priorities"],
        historical["priorities"],
    )


def test_error_dna_cutoff(student_data):

    _, dataframe = student_data

    full = classify_error_dna(dataframe)

    historical = classify_error_dna(
        truncate(dataframe, 3)
    )

    columns = [
        "attempt_uid",
        "error_category",
        "error_confidence_score",
        "error_evidence_status",
    ]

    left = truncate(full, 3)[columns]

    right = historical[columns]

    pd.testing.assert_frame_equal(
        left.sort_values(
            "attempt_uid"
        ).reset_index(drop=True),

        right.sort_values(
            "attempt_uid"
        ).reset_index(drop=True),
    )


def test_future_score_mutation(student_data):

    student_id, dataframe = student_data

    baseline = calculate_student_readiness(
        dataframe,
        student_id,
        through_test_number=3,
    )

    modified = dataframe.copy(deep=True)

    future = modified["test_number"].gt(3)

    modified.loc[
        future,
        "marks_awarded",
    ] = 4

    result = calculate_student_readiness(
        modified,
        student_id,
        through_test_number=3,
    )

    assert baseline.to_dict() == result.to_dict()



def test_future_timing_mutation(student_data):

    _, dataframe = student_data

    baseline = classify_error_dna(dataframe)

    modified = dataframe.copy(deep=True)

    future = modified["test_number"].gt(3)

    # Mutate future response times.
    modified.loc[
        future,
        "time_taken_seconds",
    ] = (
        modified.loc[
            future,
            "time_taken_seconds",
        ] * 2
    )

    # Recalculate the timing ratio.
    modified.loc[
        future,
        "time_ratio",
    ] = (
        modified.loc[
            future,
            "time_taken_seconds",
        ]
        / modified.loc[
            future,
            "expected_time_seconds",
        ]
    )

    # Recalculate cumulative timing for future assessments.
    future_attempts = modified.loc[future].sort_values(
        ["test_id", "question_order"],
        kind="stable",
    )

    cumulative = future_attempts.groupby(
        "test_id",
        sort=False,
    )["time_taken_seconds"].cumsum()

    modified.loc[
        cumulative.index,
        "cumulative_time_seconds",
    ] = cumulative

    # Classify the modified dataset.
    result = classify_error_dna(modified)

    columns = [
        "attempt_uid",
        "error_category",
        "error_confidence_score",
    ]

    # Historical classifications must remain unchanged.
    pd.testing.assert_frame_equal(
        truncate(baseline, 3)[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True),

        truncate(result, 3)[columns]
        .sort_values("attempt_uid")
        .reset_index(drop=True),
    )



def test_first_assessment_has_no_prior_history(
    student_data,
):

    _, dataframe = student_data

    first = truncate(dataframe, 1)

    assert first["prior_test_count"].eq(0).all()

    assert first[
        "prior_topic_questions"
    ].eq(0).all()

    assert first[
        "prior_subject_questions"
    ].eq(0).all()


def test_prior_topic_counts(student_data):

    _, dataframe = student_data

    keys = [
        "subject",
        "chapter",
        "topic",
    ]

    for row in dataframe.itertuples(index=False):

        previous = dataframe.loc[
            dataframe["test_number"].lt(
                row.test_number
            )
        ]

        for key in keys:

            previous = previous.loc[
                previous[key].eq(
                    getattr(row, key)
                )
            ]

        assert row.prior_topic_questions == len(
            previous
        )


def test_unified_report_cutoff(student_data):

    student_id, dataframe = student_data

    full_service = StudentIntelligenceService(
        dataframe
    )

    historical_service = StudentIntelligenceService(
        truncate(dataframe, 3)
    )

    full = full_service.generate_report(
        student_id,
        through_test_number=3,
    )

    historical = historical_service.generate_report(
        student_id,
        through_test_number=3,
    )

    assert (
        full.performance.overall_performance.to_dict()
        == historical.performance.overall_performance.to_dict()
    )

    assert (
        full.readiness["current"].to_dict()
        == historical.readiness["current"].to_dict()
    )

    assert full.recommendations == (
        historical.recommendations
    )

    assert full.study_plan.to_dict() == (
        historical.study_plan.to_dict()
    )

    assert full.through_test_number == 3

    assert (
        full.performance.overall_performance.total_questions
        == 270
    )