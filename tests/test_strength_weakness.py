
"""Tests for evidence-backed academic diagnostics."""

import pandas as pd
import pytest

from src.intelligence.diagnostic_config import (
    DiagnosticConfig,
)

from src.intelligence.performance_models import (
    PerformanceError,
)

from src.intelligence.strength_weakness import (
    diagnose_academic_performance,
    calculate_priority_scores,
    select_strengths,
    select_weaknesses,
    select_attention_areas,
    summarize_diagnostics,
    student_strength_weakness_analysis,
)


@pytest.fixture
def academic_groups():

    return pd.DataFrame({
        "topic": ["A", "B", "C", "D"],

        "total_questions": [20, 20, 20, 2],

        "attempted": [20, 18, 20, 2],

        "correct": [18, 5, 12, 1],

        "incorrect": [2, 13, 8, 1],

        "skipped": [0, 2, 0, 0],

        "accuracy": [90, 5 / 18 * 100, 60, 50],

        "attempt_rate": [100, 90, 100, 100],

        "miss_rate": [10, 75, 40, 50],

        "error_rate": [10, 13 / 18 * 100, 40, 50],

        "marks_lost": [10, 73, 40, 5],

        "tests_count": [4, 4, 4, 1],

        "has_sufficient_evidence": [
            True, True, True, False
        ],
    })


@pytest.mark.unit
def test_classifications(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    assert result["classification"].tolist() == [
        "strength",
        "learning_gap",
        "needs_attention",
        "insufficient_evidence",
    ]


@pytest.mark.unit
def test_strength_selection(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    strengths = select_strengths(result)

    assert strengths["topic"].tolist() == ["A"]


@pytest.mark.unit
def test_weakness_selection(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    weaknesses = select_weaknesses(result)

    assert weaknesses["topic"].tolist() == ["B"]


@pytest.mark.unit
def test_attention_selection(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    attention = select_attention_areas(result)

    assert attention["topic"].tolist() == ["C"]


@pytest.mark.unit
def test_insufficient_evidence_priority(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    assert pd.isna(
        result.loc[3, "priority_score"]
    )


@pytest.mark.unit
def test_strength_priority_not_required(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    assert pd.isna(
        result.loc[0, "priority_score"]
    )


@pytest.mark.unit
def test_priority_bounds(academic_groups):

    scores = calculate_priority_scores(
        academic_groups
    )

    assert scores.dropna().between(0, 100).all()


@pytest.mark.unit
def test_priority_calculation(academic_groups):

    scores = calculate_priority_scores(
        academic_groups
    )

    expected = 100 * (
        0.50 * 0.75
        + 0.30 * (73 / 128)
        + 0.20 * (13 / 18)
    )

    assert scores.iloc[1] == pytest.approx(
        expected
    )


@pytest.mark.unit
def test_gap_priority_higher(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    assert result.loc[1, "priority_score"] > (
        result.loc[2, "priority_score"]
    )


@pytest.mark.unit
def test_evidence_summary(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    assert "20 questions" in (
        result.loc[0, "evidence_summary"]
    )

    assert "4 assessments" in (
        result.loc[0, "evidence_summary"]
    )


@pytest.mark.unit
def test_classification_summary(academic_groups):

    result = diagnose_academic_performance(
        academic_groups
    )

    summary = summarize_diagnostics(result)

    assert sum(summary.values()) == 4

    assert all(
        count == 1
        for count in summary.values()
    )


@pytest.mark.unit
def test_no_forced_strengths(academic_groups):

    result = diagnose_academic_performance(
        academic_groups.iloc[1:]
    )

    assert select_strengths(result).empty


@pytest.mark.unit
def test_no_forced_weaknesses(academic_groups):

    result = diagnose_academic_performance(
        academic_groups.iloc[:1]
    )

    assert select_weaknesses(result).empty


@pytest.mark.unit
def test_empty_input(academic_groups):

    result = diagnose_academic_performance(
        academic_groups.iloc[:0]
    )

    assert result.empty

    assert "classification" in result.columns


@pytest.mark.unit
def test_invalid_percentage(academic_groups):

    academic_groups.loc[0, "accuracy"] = 120

    with pytest.raises(PerformanceError):

        diagnose_academic_performance(
            academic_groups
        )


@pytest.mark.unit
def test_missing_columns(academic_groups):

    with pytest.raises(PerformanceError):

        diagnose_academic_performance(
            academic_groups.drop(
                columns="miss_rate"
            )
        )


@pytest.mark.unit
def test_zero_marks_lost(academic_groups):

    subset = academic_groups.iloc[:1].copy()

    subset["marks_lost"] = 0
    subset["correct"] = 20
    subset["incorrect"] = 0
    subset["accuracy"] = 100
    subset["miss_rate"] = 0
    subset["error_rate"] = 0

    result = calculate_priority_scores(subset)

    assert result.iloc[0] == 0


@pytest.mark.unit
def test_invalid_weights():

    with pytest.raises(ValueError):

        DiagnosticConfig(
            miss_rate_weight=0.9
        )


@pytest.mark.unit
def test_overlapping_thresholds():

    with pytest.raises(ValueError):

        DiagnosticConfig(
            strength_accuracy=30
        )


@pytest.mark.unit
def test_all_skipped_group(academic_groups):

    subset = academic_groups.iloc[:1].copy()

    subset["attempted"] = 0
    subset["correct"] = 0
    subset["incorrect"] = 0
    subset["skipped"] = 20
    subset["accuracy"] = float("nan")
    subset["error_rate"] = float("nan")
    subset["attempt_rate"] = 0
    subset["miss_rate"] = 100
    subset["marks_lost"] = 80
    subset["has_sufficient_evidence"] = False

    result = diagnose_academic_performance(
        subset
    )

    assert result.iloc[0]["classification"] == (
        "insufficient_evidence"
    )

    assert pd.isna(
        result.iloc[0]["priority_score"]
    )


@pytest.mark.unit
def test_input_unchanged(academic_groups):

    original = academic_groups.copy(deep=True)

    diagnose_academic_performance(
        academic_groups
    )

    pd.testing.assert_frame_equal(
        academic_groups,
        original,
    )


@pytest.mark.integration
def test_actual_student_diagnostics(datasets):

    from src.data.preprocessor import (
        build_intelligence_dataset,
    )

    dataframe, _ = build_intelligence_dataset(
        datasets
    )

    student_id = dataframe["student_id"].iloc[0]

    result = student_strength_weakness_analysis(
        dataframe,
        student_id,
    )

    assert set(result["levels"]) == {
        "subjects",
        "chapters",
        "topics",
        "difficulty",
    }

    for analysis in result["levels"].values():

        assert sum(
            analysis["summary"].values()
        ) == len(analysis["diagnostics"])

        assert len(analysis["strengths"]) <= 3

        assert len(analysis["weaknesses"]) <= 3
