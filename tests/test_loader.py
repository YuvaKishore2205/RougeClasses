
"""Tests for dataset ingestion."""

import pandas as pd
import pytest

from src.config import EXPECTED_DATASET_SHAPES
from src.data.schemas import DATASET_SCHEMAS


@pytest.mark.dataset
@pytest.mark.parametrize(
    "dataset_name",
    ["students", "tests", "questions", "attempts"],
)
def test_dataset_is_dataframe(
    datasets,
    dataset_name,
):
    dataframe = datasets.as_dict()[dataset_name]

    assert isinstance(dataframe, pd.DataFrame)


@pytest.mark.dataset
@pytest.mark.parametrize(
    "dataset_name",
    ["students", "tests", "questions", "attempts"],
)
def test_expected_dataset_shape(
    datasets,
    dataset_name,
):
    dataframe = datasets.as_dict()[dataset_name]

    assert dataframe.shape == (
        EXPECTED_DATASET_SHAPES[dataset_name]
    )


@pytest.mark.dataset
@pytest.mark.parametrize(
    "dataset_name",
    ["students", "tests", "questions", "attempts"],
)
def test_required_columns_present(
    datasets,
    dataset_name,
):
    dataframe = datasets.as_dict()[dataset_name]

    schema = DATASET_SCHEMAS[dataset_name]

    assert set(
        schema.required_columns
    ).issubset(dataframe.columns)


@pytest.mark.dataset
def test_student_identifiers_preserved(datasets):

    assert datasets.students[
        "student_id"
    ].notna().all()

    assert datasets.students[
        "student_id"
    ].is_unique


@pytest.mark.dataset
def test_skipped_options_remain_missing(datasets):

    skipped = datasets.attempts[
        datasets.attempts["response_status"].eq(
            "skipped"
        )
    ]

    assert len(skipped) > 0

    selected = skipped["selected_option"]

    missing = (
        selected.isna()
        | selected.astype("string")
        .str.strip()
        .eq("")
        .fillna(False)
    )

    assert missing.all()


@pytest.mark.dataset
def test_loading_does_not_remove_attempts(datasets):

    assert len(datasets.attempts) == 22500
