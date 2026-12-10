
"""Unified student performance intelligence service."""

import pandas as pd

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.performance import (
    calculate_performance,
    calculate_latest_performance,
    get_student_attempts,
    validate_performance_input,
)

from src.intelligence.performance_models import (
    PerformanceError,
)

from src.intelligence.academic_analytics import (
    student_academic_breakdown,
    verify_group_conservation,
)

from src.intelligence.trend_analysis import (
    student_trend_analysis,
)

from src.intelligence.strength_weakness import (
    diagnose_academic_performance,
    select_strengths,
    select_weaknesses,
    select_attention_areas,
    summarize_diagnostics,
)

from src.intelligence.time_confidence import (
    student_time_confidence_analysis,
)

from src.intelligence.error_analytics import (
    student_error_dna_analysis,
)

from src.intelligence.performance_config import (
    DEFAULT_PERFORMANCE_CONFIG,
    PerformanceConfig,
)

from src.intelligence.trend_config import (
    DEFAULT_TREND_CONFIG,
    TrendConfig,
)

from src.intelligence.diagnostic_config import (
    DEFAULT_DIAGNOSTIC_CONFIG,
    DiagnosticConfig,
)

from src.intelligence.time_confidence_config import (
    DEFAULT_TIME_CONFIDENCE_CONFIG,
    TimeConfidenceConfig,
)

from src.intelligence.error_dna_config import (
    DEFAULT_ERROR_DNA_CONFIG,
    ErrorDNAConfig,
)

from src.services.student_models import (
    StudentProfile,
    StudentPerformanceReport,
)


PROFILE_COLUMNS = (
    "student_id",
    "student_name",
    "exam_track",
    "batch_id",
    "baseline_level",
    "enrollment_month",
)


REPORT_LIMITATIONS = (
    "The dataset is fully synthetic.",

    "Question identifiers are unreliable; "
    "exact question identity analysis is unsupported.",

    "Internal attempt identifiers are derived from "
    "test identifiers and question order.",

    "Academic classifications use configurable "
    "heuristics rather than validated diagnoses.",

    "Timing and correctness are behavioural proxies, "
    "not direct confidence measurements.",

    "Assessment trends describe observed performance "
    "and do not predict examination results.",

    "Error DNA categories are evidence-supported hypotheses, "
    "not verified diagnoses.",

    "Error DNA confidence scores are heuristic evidence scores, "
    "not calibrated probabilities.",

    "Trick blindness and missing prerequisites require "
    "additional question annotations and mastery evidence.",

    "Readiness and study recommendations will be introduced "
    "in Phase 6.",
)


class StudentPerformanceService:

    def __init__(
        self,
        dataframe: pd.DataFrame | None = None,
        performance_config: PerformanceConfig = (
            DEFAULT_PERFORMANCE_CONFIG
        ),
        trend_config: TrendConfig = (
            DEFAULT_TREND_CONFIG
        ),
        diagnostic_config: DiagnosticConfig = (
            DEFAULT_DIAGNOSTIC_CONFIG
        ),
        timing_config: TimeConfidenceConfig = (
            DEFAULT_TIME_CONFIDENCE_CONFIG
        ),
        error_dna_config: ErrorDNAConfig = (
            DEFAULT_ERROR_DNA_CONFIG
        ),
    ):

        source = (
            load_processed_attempts()
            if dataframe is None
            else dataframe
        )

        validate_performance_input(source)

        if source.empty:

            raise PerformanceError(
                "Student intelligence dataset is empty."
            )

        missing = set(PROFILE_COLUMNS) - set(
            source.columns
        )

        if missing:

            raise PerformanceError(
                f"Missing profile columns: {sorted(missing)}"
            )

        if source[list(PROFILE_COLUMNS)].isna().any().any():

            raise PerformanceError(
                "Student profile values are missing."
            )

        self._dataframe = source.copy(deep=True)

        self.performance_config = performance_config

        self.trend_config = trend_config

        self.diagnostic_config = diagnostic_config

        self.timing_config = timing_config

        self.error_dna_config = error_dna_config

        profiles = self._dataframe[
            list(PROFILE_COLUMNS)
        ].drop_duplicates()

        if profiles["student_id"].duplicated().any():

            raise PerformanceError(
                "Inconsistent student profile information."
            )

        self._profiles = profiles.reset_index(
            drop=True
        )

    def list_students(
        self,
        exam_track: str | None = None,
        batch_id: str | None = None,
    ) -> pd.DataFrame:

        result = self._profiles.copy()

        if exam_track is not None:

            result = result.loc[
                result["exam_track"].eq(exam_track)
            ]

        if batch_id is not None:

            result = result.loc[
                result["batch_id"].eq(batch_id)
            ]

        return result.sort_values(
            ["exam_track", "student_id"]
        ).reset_index(drop=True)

    def get_student_profile(
        self,
        student_id: str,
    ) -> StudentProfile:

        profile = self._profiles.loc[
            self._profiles["student_id"].eq(student_id)
        ]

        if profile.empty:

            raise PerformanceError(
                f"Unknown student: {student_id}"
            )

        record = profile.iloc[0]

        return StudentProfile(
            **{
                column: str(record[column])
                for column in PROFILE_COLUMNS
            }
        )

    def get_available_tests(
        self,
        student_id: str,
    ) -> pd.DataFrame:

        attempts = get_student_attempts(
            self._dataframe,
            student_id,
        )

        return attempts[
            [
                "test_id",
                "test_number",
                "test_date",
            ]
        ].drop_duplicates().sort_values(
            "test_number"
        ).reset_index(drop=True)

    def _build_diagnostics(
        self,
        breakdown: dict[str, pd.DataFrame],
    ) -> dict:

        config = self.diagnostic_config

        results = {}

        for level, metrics in breakdown.items():

            diagnostics = diagnose_academic_performance(
                metrics,
                config,
            )

            results[level] = {

                "diagnostics": diagnostics,

                "strengths": select_strengths(
                    diagnostics,
                    config.maximum_strengths,
                ),

                "weaknesses": select_weaknesses(
                    diagnostics,
                    config.maximum_weaknesses,
                ),

                "attention_areas": select_attention_areas(
                    diagnostics,
                    config.maximum_weaknesses,
                ),

                "summary": summarize_diagnostics(
                    diagnostics
                ),
            }

        return results

    def generate_report(
        self,
        student_id: str,
        through_test_number: int | None = None,
    ) -> StudentPerformanceReport:

        # ----------------------------------------------
        # Stage 1: Student profile and assessment scope
        # ----------------------------------------------

        profile = self.get_student_profile(
            student_id
        )

        attempts = get_student_attempts(
            self._dataframe,
            student_id,
            through_test_number,
        )

        cutoff = int(
            attempts["test_number"].max()
        )

        # ----------------------------------------------
        # Stage 2: Overall performance
        # ----------------------------------------------

        overall = calculate_performance(
            attempts
        )

        latest = calculate_latest_performance(
            attempts,
            student_id,
            cutoff,
        )

        # ----------------------------------------------
        # Stage 3: Academic breakdown
        # ----------------------------------------------

        breakdown = student_academic_breakdown(
            attempts,
            student_id,
            cutoff,
            self.performance_config,
        )

        # ----------------------------------------------
        # Stage 4: Assessment trend analysis
        # ----------------------------------------------

        trend_result = student_trend_analysis(
            attempts,
            student_id,
            cutoff,
            self.trend_config,
        )

        # ----------------------------------------------
        # Stage 5: Academic diagnostics
        # ----------------------------------------------

        diagnostics = self._build_diagnostics(
            breakdown
        )

        # ----------------------------------------------
        # Stage 6: Time-Confidence Intelligence
        # ----------------------------------------------

        timing = student_time_confidence_analysis(
            attempts,
            student_id,
            cutoff,
            self.timing_config,
        )

        # ----------------------------------------------
        # Stage 7: Error DNA Intelligence
        # ----------------------------------------------

        error_dna = student_error_dna_analysis(
            attempts,
            student_id,
            cutoff,
            self.error_dna_config,
        )

        expected_errors = int(
            attempts["is_incorrect"].sum()
            + attempts["is_skipped"].sum()
        )

        if (
            error_dna["summary"]["total_errors"]
            != expected_errors
        ):

            raise PerformanceError(
                "Error DNA record conservation failed."
            )

        # ----------------------------------------------
        # Stage 8: Conservation validation
        # ----------------------------------------------

        for grouped in breakdown.values():

            verify_group_conservation(
                attempts,
                grouped,
            )

        history = trend_result["history"]

        if history["total_questions"].sum() != len(attempts):

            raise PerformanceError(
                "Assessment history conservation failed."
            )

        if timing["distribution"]["count"].sum() != len(attempts):

            raise PerformanceError(
                "Timing distribution conservation failed."
            )

        # ----------------------------------------------
        # Stage 9: Construct unified student report
        # ----------------------------------------------

        return StudentPerformanceReport(

            profile=profile,

            through_test_number=cutoff,

            overall_performance=overall,

            latest_performance=latest,

            academic_breakdown=breakdown,

            assessment_history=history,

            trends=trend_result["trends"],

            subject_trends=trend_result["subject_trends"],

            diagnostics=diagnostics,

            time_confidence=timing,

            error_dna=error_dna,

            generated_at=(
                StudentPerformanceReport.current_timestamp()
            ),

            limitations=REPORT_LIMITATIONS,
        )
