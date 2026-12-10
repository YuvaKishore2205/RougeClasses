
"""Configuration for assessment trend analysis."""

from dataclasses import dataclass


TREND_ENGINE_VERSION = "1.0.0"


@dataclass(frozen=True)
class TrendConfig:

    minimum_tests: int = 3

    improvement_slope_threshold: float = 2.0

    decline_slope_threshold: float = -2.0

    stable_variability_threshold: float = 5.0

    high_variability_threshold: float = 12.0

    recent_window: int = 2

    def __post_init__(self):

        if self.minimum_tests < 2:
            raise ValueError("At least two tests are required.")

        if self.improvement_slope_threshold <= 0:
            raise ValueError("Invalid improvement threshold.")

        if self.decline_slope_threshold >= 0:
            raise ValueError("Invalid decline threshold.")

        if not (
            0 <= self.stable_variability_threshold
            < self.high_variability_threshold
        ):
            raise ValueError("Invalid variability thresholds.")

        if self.recent_window < 1:
            raise ValueError("Invalid recent window.")


DEFAULT_TREND_CONFIG = TrendConfig()
