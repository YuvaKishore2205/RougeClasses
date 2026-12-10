"""Unified teacher and batch intelligence service."""

from datetime import datetime, timezone

from src.data.processed_store import (
    load_processed_attempts,
)

from src.intelligence.batch_config import (
    DEFAULT_BATCH_CONFIG,
)

from src.intelligence.batch_analytics import (
    filter_batch_attempts,
    build_student_comparison,
    build_batch_summary,
    build_batch_history,
    build_student_chapter_performance,
    build_chapter_heatmap,
)

from src.intelligence.faculty_interventions import (
    identify_faculty_attention,
    identify_reteaching_priorities,
)

from src.intelligence.error_dna import (
    classify_error_dna,
)

from src.intelligence.error_analytics import (
    calculate_error_summary,
    summarize_error_distribution,
    grouped_error_analytics,
)

from src.intelligence.time_confidence import (
    classify_time_confidence,
    summarize_quadrants,
    calculate_timing_indicators,
)

from src.services.batch_models import (
    BatchIntelligenceReport,
)


BATCH_LIMITATIONS = (
    "All assessment records are synthetic.",
    "Comparisons are restricted to the selected exam track.",
    "Assessment difficulty may vary between students and tests.",
    "Relative percentiles are descriptive, not official exam ranks.",
    "Faculty attention flags are heuristic screening indicators.",
    "Error DNA represents hypotheses, not confirmed causes.",
    "Timing patterns do not directly measure confidence.",
    "Missing heatmap cells indicate unavailable or insufficient evidence.",
    "Duplicate source question IDs prevent reliable question-level joins.",
)


class BatchIntelligenceService:

    def __init__(
        self,
        dataframe=None,
        config=DEFAULT_BATCH_CONFIG,
    ):

        if dataframe is None:
            dataframe = load_processed_attempts()

        self.dataframe = dataframe.copy(deep=True)
        self.config = config

    def list_batches(
        self,
        exam_track: str,
    ) -> list[str]:

        return sorted(
            self.dataframe.loc[
                self.dataframe["exam_track"].eq(
                    exam_track
                ),
                "batch_id",
            ].unique().tolist()
        )

    def get_available_tests(
        self,
        exam_track: str,
        batch_id: str | None = None,
    ) -> list[int]:

        selected = filter_batch_attempts(
            self.dataframe,
            exam_track,
            batch_id,
        )

        return sorted(
            int(value)
            for value in selected[
                "test_number"
            ].unique()
        )

    def generate_report(
        self,
        exam_track: str,
        batch_id: str | None = None,
        through_test_number: int | None = None,
    ) -> BatchIntelligenceReport:

        selected = filter_batch_attempts(
            self.dataframe,
            exam_track,
            batch_id,
            through_test_number,
        )

        cutoff = int(
            selected["test_number"].max()
        )

        comparison = build_student_comparison(
            selected,
            self.config,
        )

        summary = build_batch_summary(
            selected,
            comparison,
        )

        history = build_batch_history(selected)

        chapters = build_student_chapter_performance(
            selected
        )

        miss_heatmap = build_chapter_heatmap(
            chapters,
            "miss_rate",
        )

        accuracy_heatmap = build_chapter_heatmap(
            chapters,
            "accuracy",
        )

        attention = identify_faculty_attention(
            comparison,
            self.config,
        )

        chapter_priorities = (
            identify_reteaching_priorities(
                selected,
                chapters,
                self.config,
            )
        )

        priorities = chapter_priorities.loc[
            chapter_priorities[
                "reteaching_recommended"
            ]
        ].head(
            self.config.maximum_reteaching_priorities
        ).copy()

        # Classify complete student histories
        # before aggregating batch results.

        classified_errors = classify_error_dna(
            selected
        )

        error_dna = {
            "summary": calculate_error_summary(
                classified_errors
            ),
            "distribution": summarize_error_distribution(
                classified_errors
            ),
            "by_subject": grouped_error_analytics(
                classified_errors,
                ["subject"],
            ),
        }

        # Reuse the timing availability feature
        # created by the Error DNA feature adapter.

        classified_timing = classify_time_confidence(
            classified_errors
        )

        time_confidence = {
            "indicators": calculate_timing_indicators(
                classified_timing
            ),
            "distribution": summarize_quadrants(
                classified_timing
            ),
        }

        summary["faculty_review_students"] = int(
            attention["attention_status"]
            .eq("faculty_review")
            .sum()
        )

        summary["reteaching_chapters"] = int(
            chapter_priorities[
                "reteaching_recommended"
            ].sum()
        )

        # Conservation checks

        if comparison["total_questions"].sum() != len(
            selected
        ):
            raise ValueError(
                "Student comparison record mismatch."
            )

        if error_dna["distribution"]["count"].sum() != (
            summary["incorrect"] + summary["skipped"]
        ):
            raise ValueError(
                "Error DNA record mismatch."
            )

        if time_confidence["distribution"][
            "count"
        ].sum() != len(selected):

            raise ValueError(
                "Timing record mismatch."
            )

        return BatchIntelligenceReport(
            exam_track=exam_track,
            batch_id=batch_id,
            through_test_number=cutoff,
            summary=summary,
            student_comparison=comparison,
            assessment_history=history,
            chapter_performance=chapter_priorities,
            miss_rate_heatmap=miss_heatmap,
            accuracy_heatmap=accuracy_heatmap,
            reteaching_priorities=priorities,
            faculty_attention=attention,
            error_dna=error_dna,
            time_confidence=time_confidence,
            generated_at=datetime.now(
                timezone.utc
            ).isoformat(),
            limitations=BATCH_LIMITATIONS,
        )