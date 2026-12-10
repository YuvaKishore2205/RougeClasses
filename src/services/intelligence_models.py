"""Unified student intelligence report models."""

from dataclasses import dataclass

import pandas as pd

from src.services.student_models import StudentPerformanceReport

from src.intelligence.recommendation_models import Recommendation

from src.intelligence.study_plan_models import StudyPlan


@dataclass
class StudentIntelligenceReport:

    student_id: str
    through_test_number: int

    performance: StudentPerformanceReport

    error_dna: pd.DataFrame

    readiness: dict

    learning_priorities: pd.DataFrame

    recommendations: tuple[Recommendation, ...]

    study_plan: StudyPlan

    generated_at: str

    limitations: tuple[str, ...]

    def summary(self) -> dict:

        return {
            "student_id": self.student_id,

            "through_test_number": self.through_test_number,

            "performance": self.performance.summary(),

            "readiness": self.readiness["current"].to_dict(),

            "readiness_trend": self.readiness["trend"],

            "error_dna_distribution": {
                str(category): int(count)
                for category, count in (
                    self.error_dna["error_category"]
                    .value_counts()
                    .items()
                )
            },

            "learning_priorities": (
                self.learning_priorities[
                    [
                        "priority_rank",
                        "subject",
                        "chapter",
                        "topic",
                        "priority_score",
                        "priority_reason",
                    ]
                ].to_dict(orient="records")
            ),

            "recommendations": [
                item.to_dict()
                for item in self.recommendations
            ],

            "study_plan": self.study_plan.to_dict(),

            "generated_at": self.generated_at,

            "limitations": list(self.limitations),
        }