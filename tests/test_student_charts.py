from types import SimpleNamespace

import pandas as pd
import plotly.graph_objects as go
import pytest

from src.ui.student_charts import (
    assessment_trend_chart,
    response_distribution_chart,
    subject_performance_chart,
    academic_accuracy_chart,
    learning_priority_chart,
)


@pytest.fixture
def academic_data():

    return pd.DataFrame({
        "subject": ["Physics", "Chemistry"],
        "chapter": ["Mechanics", "Bonding"],
        "topic": ["Motion", "Ionic Bonding"],
        "total_questions": [30, 30],
        "attempted": [25, 25],
        "correct": [15, 20],
        "incorrect": [10, 5],
        "skipped": [5, 5],
        "accuracy": [60.0, 80.0],
    })


def test_assessment_chart():

    history = pd.DataFrame({
        "test_number": [1, 2, 3],
        "score_percentage": [30, 40, 50],
        "accuracy": [40, 50, 60],
        "attempt_rate": [80, 85, 90],
    })

    figure = assessment_trend_chart(history)

    assert isinstance(figure, go.Figure)

    assert len(figure.data) == 3


def test_response_chart():

    metrics = SimpleNamespace(
        correct=20,
        incorrect=8,
        skipped=2,
        total_questions=30,
    )

    figure = response_distribution_chart(metrics)

    assert sum(figure.data[0].values) == 30


def test_subject_chart(academic_data):

    figure = subject_performance_chart(
        academic_data
    )

    assert len(figure.data) == 3


def test_chapter_chart(academic_data):

    figure = academic_accuracy_chart(
        academic_data,
        "chapter",
    )

    assert len(figure.data[0].x) == 2


def test_topic_chart(academic_data):

    figure = academic_accuracy_chart(
        academic_data,
        "topic",
    )

    assert len(figure.data[0].x) == 2


def test_undefined_accuracy(academic_data):

    academic_data.loc[0, "accuracy"] = None

    figure = academic_accuracy_chart(
        academic_data,
        "chapter",
    )

    assert len(figure.data[0].x) == 1


def test_invalid_academic_level(academic_data):

    with pytest.raises(ValueError):

        academic_accuracy_chart(
            academic_data,
            "unknown",
        )


def test_priority_chart():

    priorities = pd.DataFrame({
        "subject": ["Physics", "Chemistry"],
        "topic": ["Motion", "Bonding"],
        "priority_score": [80, 60],
        "miss_rate": [70, 50],
        "marks_lost": [50, 30],
    })

    figure = learning_priority_chart(priorities)

    assert list(figure.data[0].x) == [60, 80]