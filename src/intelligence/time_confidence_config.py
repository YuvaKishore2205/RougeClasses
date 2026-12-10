"""Configuration for Time-Confidence intelligence."""

from dataclasses import dataclass
import math


TIME_CONFIDENCE_VERSION = "1.0.0"


QUADRANTS = (
    "fast_correct",
    "slow_correct",
    "fast_incorrect",
    "slow_incorrect",
)

TIMING_CATEGORIES = (
    *QUADRANTS,
    "skipped",
    "timing_unavailable",
)


CATEGORY_LABELS = {
    "fast_correct": "Fast + Correct",
    "slow_correct": "Slow + Correct",
    "fast_incorrect": "Fast + Incorrect",
    "slow_incorrect": "Slow + Incorrect",
    "skipped": "Skipped",
    "timing_unavailable": "Timing Unavailable",
}


CATEGORY_INTERPRETATIONS = {
    "fast_correct": (
        "Correct response within the expected time."
    ),
    "slow_correct": (
        "Correct response exceeding the expected time. "
        "Speed improvement may be useful."
    ),
    "fast_incorrect": (
        "Incorrect response within the expected time. "
        "Rushing or misunderstanding may be possible."
    ),
    "slow_incorrect": (
        "Incorrect response exceeding the expected time. "
        "Conceptual or procedural difficulty may be possible."
    ),
    "skipped": (
        "No answer was submitted. "
        "The reason for skipping is unknown."
    ),
    "timing_unavailable": (
        "Insufficient valid timing information."
    ),
}


@dataclass(frozen=True)
class TimeConfidenceConfig:

    fast_threshold: float = 1.0

    minimum_timed_attempts: int = 5

    def __post_init__(self):

        if (
            not math.isfinite(self.fast_threshold)
            or self.fast_threshold <= 0
        ):
            raise ValueError("Invalid timing threshold.")

        if self.minimum_timed_attempts < 1:
            raise ValueError(
                "Minimum timed attempts must be positive."
            )


DEFAULT_TIME_CONFIDENCE_CONFIG = TimeConfidenceConfig()