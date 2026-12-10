"""Configuration for learning priority identification."""

from dataclasses import dataclass
from math import isclose


PRIORITY_VERSION = "1.0.0"


@dataclass(frozen=True)
class PriorityConfig:

    miss_rate_weight: float = 0.45
    marks_lost_weight: float = 0.30
    recurrence_weight: float = 0.25

    minimum_questions: int = 5
    minimum_tests: int = 2

    minimum_topic_miss_rate: float = 40.0
    recurring_miss_threshold: float = 60.0

    maximum_priorities: int = 3

    def __post_init__(self):

        weights = (
            self.miss_rate_weight,
            self.marks_lost_weight,
            self.recurrence_weight,
        )

        if any(not 0 <= w <= 1 for w in weights):
            raise ValueError("Invalid priority weights.")

        if not isclose(sum(weights), 1.0):
            raise ValueError("Priority weights must sum to 1.")

        if min(
            self.minimum_questions,
            self.minimum_tests,
            self.maximum_priorities,
        ) < 1:
            raise ValueError("Minimum counts must be positive.")

        if not (
            0 <= self.minimum_topic_miss_rate
            <= self.recurring_miss_threshold <= 100
        ):
            raise ValueError("Invalid miss-rate thresholds.")


DEFAULT_PRIORITY_CONFIG = PriorityConfig()