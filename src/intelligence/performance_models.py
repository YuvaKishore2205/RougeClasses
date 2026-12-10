
"""Data models for performance intelligence."""

from dataclasses import asdict, dataclass


class PerformanceError(ValueError):
    """Raised when performance analysis cannot be completed."""


@dataclass(frozen=True)
class PerformanceMetrics:

    total_questions: int
    attempted: int
    correct: int
    incorrect: int
    skipped: int

    score: float
    max_score: float
    marks_lost: float

    accuracy: float | None
    attempt_rate: float | None
    skip_rate: float | None
    error_rate: float | None
    miss_rate: float | None
    score_percentage: float | None

    total_time_seconds: float
    attempted_time_seconds: float

    average_attempt_time: float | None
    average_correct_time: float | None
    average_incorrect_time: float | None

    mean_time_ratio: float | None
    median_time_ratio: float | None

    tests_count: int
    students_count: int

    def to_dict(self) -> dict:

        return asdict(self)
