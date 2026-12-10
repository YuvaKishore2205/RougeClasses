
"""Configuration for academic diagnostic rules."""

from dataclasses import dataclass
import math


DIAGNOSTIC_ENGINE_VERSION = "1.0.0"


@dataclass(frozen=True)
class DiagnosticConfig:

    strength_accuracy: float = 75.0

    strength_maximum_miss_rate: float = 30.0

    strength_minimum_attempt_rate: float = 80.0

    weakness_accuracy: float = 40.0

    weakness_miss_rate: float = 60.0

    miss_rate_weight: float = 0.50

    marks_lost_weight: float = 0.30

    error_rate_weight: float = 0.20

    maximum_strengths: int = 3

    maximum_weaknesses: int = 3

    def __post_init__(self):

        thresholds = (
            self.strength_accuracy,
            self.strength_maximum_miss_rate,
            self.strength_minimum_attempt_rate,
            self.weakness_accuracy,
            self.weakness_miss_rate,
        )

        if any(
            not 0 <= value <= 100
            for value in thresholds
        ):

            raise ValueError(
                "Thresholds must be between 0 and 100."
            )

        if self.weakness_accuracy >= self.strength_accuracy:

            raise ValueError(
                "Weakness and strength thresholds overlap."
            )

        if (
            self.strength_maximum_miss_rate
            >= self.weakness_miss_rate
        ):

            raise ValueError(
                "Miss-rate thresholds overlap."
            )

        weights = (
            self.miss_rate_weight,
            self.marks_lost_weight,
            self.error_rate_weight,
        )

        if any(
            not math.isfinite(weight) or weight < 0
            for weight in weights
        ):

            raise ValueError("Invalid diagnostic weights.")

        if not math.isclose(sum(weights), 1.0):

            raise ValueError(
                "Diagnostic weights must sum to 1."
            )

        if min(
            self.maximum_strengths,
            self.maximum_weaknesses,
        ) < 1:

            raise ValueError(
                "Result limits must be positive."
            )


DEFAULT_DIAGNOSTIC_CONFIG = DiagnosticConfig()
