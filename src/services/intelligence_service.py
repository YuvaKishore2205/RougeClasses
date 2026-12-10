"""Unified student intelligence orchestration service."""

from datetime import datetime, timezone

import pandas as pd

from src.data.processed_store import load_processed_attempts

from src.intelligence.performance import get_student_attempts

from src.intelligence.error_dna import ErrorDNAEngine

from src.intelligence.readiness_trends import (
    student_readiness_analysis,
)

from src.intelligence.learning_priorities import (
    student_learning_priorities,
)

from src.intelligence.recommendations import (
    generate_student_recommendations,
)

from src.intelligence.study_planner import build_study_plan

from src.intelligence.study_plan_config import (
    DEFAULT_STUDY_PLAN_CONFIG,
    StudyPlanConfig,
)

from src.services.student_service import StudentPerformanceService

from src.services.intelligence_models import (
    StudentIntelligenceReport,
)


INTELLIGENCE_SERVICE_VERSION = "1.0.0"


REPORT_LIMITATIONS = (
    "The supplied dataset is fully synthetic.",
    "Question identifiers are not reliable.",
    "Error DNA classifications are heuristic hypotheses.",
    "Confidence scores are not calibrated probabilities.",
    "Timing patterns do not directly measure student confidence.",
    "Readiness does not predict examination rank or qualification.",
    "Learning priority weights are manually configured.",
    "Practice targets are suggested learning objectives.",
    "Study plans require suitable external practice material.",
)


class StudentIntelligenceService:

    version = INTELLIGENCE_SERVICE_VERSION

    def __init__(
        self,
        dataframe: pd.DataFrame | None = None,
    ):

        if dataframe is None:
            dataframe = load_processed_attempts()

        self._dataframe = dataframe.copy(deep=True)

        self._performance_service = (
            StudentPerformanceService(self._dataframe)
        )

        self._error_engine = ErrorDNAEngine()

    def list_students(
        self,
        exam_track: str | None = None,
        batch_id: str | None = None,
    ) -> pd.DataFrame:

        return self._performance_service.list_students(
            exam_track=exam_track,
            batch_id=batch_id,
        )

    def get_student_profile(self, student_id: str):

        return self._performance_service.get_student_profile(
            student_id
        )

    def get_available_tests(
        self,
        student_id: str,
    ) -> pd.DataFrame:

        return self._performance_service.get_available_tests(
            student_id
        )

    def generate_report(
        self,
        student_id: str,
        through_test_number: int | None = None,
        study_config: StudyPlanConfig = DEFAULT_STUDY_PLAN_CONFIG,
    ) -> StudentIntelligenceReport:

        # 1. Establish report scope.

        attempts = get_student_attempts(
            self._dataframe,
            student_id,
            through_test_number,
        )

        cutoff = int(
            attempts["test_number"].max()
        )

        # 2. Performance intelligence.

        performance = (
            self._performance_service.generate_report(
                student_id,
                cutoff,
            )
        )

        # 3. Error DNA intelligence.

        classified = self._error_engine.classify(
            attempts
        )

        if (
            len(classified) != len(attempts)
            or classified["attempt_uid"].duplicated().any()
            or set(classified["attempt_uid"])
            != set(attempts["attempt_uid"])
        ):
            raise RuntimeError(
                "Error DNA classification changed attempt identity."
            )

        # 4. Readiness analysis.

        readiness = student_readiness_analysis(
            attempts,
            student_id,
            cutoff,
        )

        # 5. Learning priorities.

        priority_result = student_learning_priorities(
            attempts,
            student_id,
            cutoff,
        )

        priorities = priority_result["priorities"]

        # 6. Personalized recommendations.

        recommendation_result = (
            generate_student_recommendations(
                attempts,
                student_id,
                cutoff,
                priorities=priorities,
                classified_attempts=classified,
            )
        )

        recommendations = recommendation_result[
            "recommendations"
        ]

        # 7. Personalized study plan.

        study_plan = build_study_plan(
            student_id,
            cutoff,
            recommendations,
            study_config,
        )

        # 8. Return unified report.

        return StudentIntelligenceReport(
            student_id=student_id,

            through_test_number=cutoff,

            performance=performance,

            error_dna=classified,

            readiness=readiness,

            learning_priorities=priorities,

            recommendations=tuple(recommendations),

            study_plan=study_plan,

            generated_at=datetime.now(
                timezone.utc
            ).isoformat(),

            limitations=REPORT_LIMITATIONS,
        )