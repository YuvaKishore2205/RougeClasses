
"""Configuration for explainable Error DNA intelligence."""

from dataclasses import dataclass
import math


ERROR_DNA_VERSION = "1.0.0"


SUPPORTED_ERROR_CATEGORIES = (
    "conceptual_gap",
    "procedural_slip",
    "time_pressure",
    "careless_misread",
)


UNSUPPORTED_ERROR_CATEGORIES = (
    "trick_pattern_blindness",
    "prerequisite_missing",
)


ERROR_CATEGORIES = (
    *SUPPORTED_ERROR_CATEGORIES,
    *UNSUPPORTED_ERROR_CATEGORIES,
    "insufficient_evidence",
)


ERROR_LABELS = {
    "conceptual_gap": "Conceptual Gap",
    "procedural_slip": "Procedural Slip",
    "time_pressure": "Time Pressure",
    "careless_misread": "Careless / Misread",
    "trick_pattern_blindness": "Trick / Pattern Blindness",
    "prerequisite_missing": "Prerequisite Missing",
    "insufficient_evidence": "Insufficient Evidence",
    "not_applicable": "Not Applicable",
}


ERROR_COLORS = {
    "conceptual_gap": "#B54C4C",
    "procedural_slip": "#BD8B36",
    "time_pressure": "#627C9C",
    "careless_misread": "#9277A8",
    "trick_pattern_blindness": "#548568",
    "prerequisite_missing": "#23645D",
    "insufficient_evidence": "#8B949E",
    "not_applicable": "#DFE3DE",
}


UNSUPPORTED_CATEGORY_REASONS = {
    "trick_pattern_blindness": (
        "Requires question-pattern annotations, "
        "distractor explanations and reliable question identity."
    ),
    "prerequisite_missing": (
        "Requires prerequisite mappings and "
        "independent mastery evidence."
    ),
}


@dataclass(frozen=True)
class ErrorDNAConfig:

    minimum_history_attempts: int = 5

    minimum_history_tests: int = 2

    minimum_prior_incorrect: int = 3

    weak_topic_accuracy: float = 0.40

    strong_topic_accuracy: float = 0.75

    minimum_chapter_accuracy: float = 0.65

    unusually_fast_ratio: float = 0.50

    normal_time_lower_ratio: float = 0.75

    normal_time_upper_ratio: float = 1.25

    unusually_slow_ratio: float = 1.50

    late_position_threshold: float = 2 / 3

    elevated_cumulative_time_ratio: float = 1.20

    minimum_hypothesis_score: float = 0.60

    moderate_confidence_threshold: float = 0.70

    high_confidence_threshold: float = 0.85

    minimum_winner_margin: float = 0.15

    def __post_init__(self):

        if min(
            self.minimum_history_attempts,
            self.minimum_history_tests,
            self.minimum_prior_incorrect,
        ) < 1:
            raise ValueError(
                "Historical evidence requirements must be positive."
            )

        if not (
            0 <= self.weak_topic_accuracy
            < self.strong_topic_accuracy <= 1
        ):
            raise ValueError(
                "Invalid historical accuracy thresholds."
            )

        if not 0 <= self.minimum_chapter_accuracy <= 1:
            raise ValueError(
                "Invalid chapter accuracy threshold."
            )

        if not (
            0 < self.unusually_fast_ratio
            < self.normal_time_lower_ratio
            <= self.normal_time_upper_ratio
            < self.unusually_slow_ratio
        ):
            raise ValueError("Invalid timing thresholds.")

        if not 0 < self.late_position_threshold < 1:
            raise ValueError("Invalid position threshold.")

        if (
            not math.isfinite(
                self.elevated_cumulative_time_ratio
            )
            or self.elevated_cumulative_time_ratio <= 1
        ):
            raise ValueError(
                "Invalid cumulative timing threshold."
            )

        if not (
            0 < self.minimum_hypothesis_score
            <= self.moderate_confidence_threshold
            <= self.high_confidence_threshold <= 1
        ):
            raise ValueError(
                "Invalid confidence thresholds."
            )

        if not 0 <= self.minimum_winner_margin <= 1:
            raise ValueError(
                "Invalid hypothesis margin."
            )


DEFAULT_ERROR_DNA_CONFIG = ErrorDNAConfig()
