"""Configurable batch intelligence thresholds."""

from dataclasses import dataclass


@dataclass(frozen=True)
class BatchConfig:

    minimum_student_questions: int = 30
    minimum_student_tests: int = 2

    minimum_chapter_questions: int = 20
    minimum_chapter_students: int = 3
    minimum_chapter_tests: int = 2

    low_accuracy_threshold: float = 40.0
    high_miss_rate_threshold: float = 60.0
    high_skip_rate_threshold: float = 25.0

    reteaching_miss_rate: float = 50.0
    reteaching_affected_students: float = 40.0

    maximum_reteaching_priorities: int = 5


DEFAULT_BATCH_CONFIG = BatchConfig()