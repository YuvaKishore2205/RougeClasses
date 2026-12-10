"""Tests for teacher intelligence charts."""

import pandas as pd
import pytest

from src.ui.teacher_charts import (
    chapter_heatmap_chart,
    student_comparison_chart,
    reteaching_priority_chart,
)


@pytest.fixture
def matrix():

    return pd.DataFrame(
        [
            [20.0, 80.0],
            [60.0, None],
        ],
        index=["S1", "S2"],
        columns=[
            "Physics / Motion",
            "Chemistry / Bonding",
        ],
    )


@pytest.mark.parametrize(
    "metric",
    ["miss_rate", "accuracy"],
)
def test_heatmap(matrix, metric):

    figure = chapter_heatmap_chart(
        matrix,
        metric,
    )

    assert figure.data[0].zmin == 0

    assert figure.data[0].zmax == 100

    assert len(figure.data[0].y) == 2


def test_heatmap_missing_values(matrix):

    figure = chapter_heatmap_chart(matrix)

    assert pd.isna(
        figure.data[0].z[1][1]
    )


def test_invalid_heatmap_metric(matrix):

    with pytest.raises(ValueError):

        chapter_heatmap_chart(
            matrix,
            "unknown",
        )


def test_student_comparison_chart():

    dataframe = pd.DataFrame({
        "student_id": ["S1", "S2"],
        "student_name": ["Student 1", "Student 2"],
        "score_percentage": [70.0, 40.0],
        "accuracy": [80.0, 50.0],
    })

    figure = student_comparison_chart(
        dataframe
    )

    assert list(
        figure.data[0].x
    ) == [40.0, 70.0]


def test_reteaching_chart():

    dataframe = pd.DataFrame({
        "subject": ["Physics", "Chemistry"],
        "chapter": ["Motion", "Bonding"],
        "priority_score": [80.0, 60.0],
    })

    figure = reteaching_priority_chart(
        dataframe
    )

    assert list(
        figure.data[0].x
    ) == [60.0, 80.0]