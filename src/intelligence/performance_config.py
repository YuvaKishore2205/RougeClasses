
"""Configuration for academic performance analytics."""

from dataclasses import dataclass


PERFORMANCE_ENGINE_VERSION = "1.0.0"


@dataclass(frozen=True)
class PerformanceConfig:

    minimum_subject_questions: int = 15

    minimum_chapter_questions: int = 10

    minimum_topic_questions: int = 5

    minimum_attempted_questions: int = 3

    minimum_evidence_tests: int = 2

    def __post_init__(self):

        values = (
            self.minimum_subject_questions,
            self.minimum_chapter_questions,
            self.minimum_topic_questions,
            self.minimum_attempted_questions,
            self.minimum_evidence_tests,
        )

        if any(value < 1 for value in values):

            raise ValueError(
                "Evidence thresholds must be positive."
            )


DEFAULT_PERFORMANCE_CONFIG = PerformanceConfig()


ACADEMIC_GROUPS = {
    "subject": (
        "exam_track",
        "subject",
    ),

    "chapter": (
        "exam_track",
        "subject",
        "chapter",
    ),

    "topic": (
        "exam_track",
        "subject",
        "chapter",
        "topic",
    ),

    "difficulty": (
        "exam_track",
        "difficulty",
    ),
}
