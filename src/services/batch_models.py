"""Structured teacher intelligence report."""

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class BatchIntelligenceReport:

    exam_track: str
    batch_id: str | None
    through_test_number: int

    summary: dict

    student_comparison: pd.DataFrame
    assessment_history: pd.DataFrame

    chapter_performance: pd.DataFrame

    miss_rate_heatmap: pd.DataFrame
    accuracy_heatmap: pd.DataFrame

    reteaching_priorities: pd.DataFrame
    faculty_attention: pd.DataFrame

    error_dna: dict
    time_confidence: dict

    generated_at: str
    limitations: tuple[str, ...]