
"""Configuration for student readiness scoring."""

from dataclasses import dataclass
from math import isclose


READINESS_VERSION = "1.0.0"


@dataclass(frozen=True)
class ReadinessConfig:

    score_weight: float = 0.45
    accuracy_weight: float = 0.30
    coverage_weight: float = 0.15
    timing_weight: float = 0.10

    recent_tests: int = 3
    minimum_tests: int = 2
    minimum_questions: int = 30

    fast_time_ratio_threshold: float = 1.0

    developing_threshold: float = 40.0
    progressing_threshold: float = 60.0
    strong_threshold: float = 80.0

    meaningful_change_threshold: float = 5.0

    def __post_init__(self):

        weights = self.weights

        if any(not 0 <= value <= 1
               for value in weights.values()):
            raise ValueError("Weights must be between 0 and 1.")

        if not isclose(sum(weights.values()), 1.0):
            raise ValueError("Readiness weights must sum to 1.")

        if not 1 <= self.minimum_tests <= self.recent_tests:
            raise ValueError("Invalid assessment window.")

        if self.minimum_questions < 1:
            raise ValueError("Minimum questions must be positive.")

        if self.fast_time_ratio_threshold <= 0:
            raise ValueError("Timing threshold must be positive.")

        if not (
            0 < self.developing_threshold
            < self.progressing_threshold
            < self.strong_threshold <= 100
        ):
            raise ValueError("Invalid readiness thresholds.")

        if not 0 < self.meaningful_change_threshold <= 100:
            raise ValueError("Invalid change threshold.")

    @property
    def weights(self) -> dict:

        return {
            "score_achievement": self.score_weight,
            "accuracy": self.accuracy_weight,
            "attempt_coverage": self.coverage_weight,
            "timing_efficiency": self.timing_weight,
        }


DEFAULT_READINESS_CONFIG = ReadinessConfig()
