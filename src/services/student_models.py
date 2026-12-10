"""Student performance service models."""

from dataclasses import dataclass
from datetime import datetime, timezone

import pandas as pd

from src.intelligence.performance_models import (
    PerformanceMetrics,
)

from src.intelligence.trend_models import (
    MetricTrend,
)


@dataclass(frozen=True)
class StudentProfile:

    student_id: str

    student_name: str

    exam_track: str

    batch_id: str

    baseline_level: str

    enrollment_month: str

    def to_dict(self) -> dict:

        return {
            "student_id": self.student_id,
            "student_name": self.student_name,
            "exam_track": self.exam_track,
            "batch_id": self.batch_id,
            "baseline_level": self.baseline_level,
            "enrollment_month": self.enrollment_month,
        }


@dataclass
class StudentPerformanceReport:

    profile: StudentProfile

    through_test_number: int

    overall_performance: PerformanceMetrics

    latest_performance: PerformanceMetrics

    academic_breakdown: dict[str, pd.DataFrame]

    assessment_history: pd.DataFrame

    trends: dict[str, MetricTrend]

    subject_trends: pd.DataFrame

    diagnostics: dict

    time_confidence: dict

    generated_at: str

    limitations: tuple[str, ...]

    error_dna: dict | None = None

    @staticmethod
    def current_timestamp() -> str:

        return datetime.now(
            timezone.utc
        ).isoformat()

    def summary(self) -> dict:

        return {
            "profile": self.profile.to_dict(),

            "through_test_number": (
                self.through_test_number
            ),

            "overall_performance": (
                self.overall_performance.to_dict()
            ),

            "latest_performance": (
                self.latest_performance.to_dict()
            ),

            "trends": {
                key: value.to_dict()
                for key, value in self.trends.items()
            },

            "diagnostic_summary": {
                level: analysis["summary"]
                for level, analysis
                in self.diagnostics.items()
            },

            "timing_indicators": (
                self.time_confidence["indicators"]
            ),

            "generated_at": self.generated_at,

            "limitations": list(self.limitations),

            "error_dna_summary": (
                self.error_dna["summary"]
                if self.error_dna is not None
                else None
            ),
        }