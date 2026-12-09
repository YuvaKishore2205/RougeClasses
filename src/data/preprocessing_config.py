
"""Configuration policies for assessment preprocessing."""

from dataclasses import dataclass


PREPROCESSING_VERSION = "1.0.0"

FEATURE_SCHEMA_VERSION = "1.0.0"


@dataclass(frozen=True)
class PreprocessingConfig:
    """Configurable preprocessing and evidence policies."""

    fast_time_ratio_threshold: float = 1.0

    unusually_fast_ratio_threshold: float = 0.5

    unusually_slow_ratio_threshold: float = 1.5

    early_position_threshold: float = 1 / 3

    middle_position_threshold: float = 2 / 3

    minimum_topic_history_attempts: int = 5

    minimum_topic_history_tests: int = 2

    preserve_original_identifiers: bool = True

    require_validated_data: bool = True

    def __post_init__(self):

        if not (
            0
            < self.unusually_fast_ratio_threshold
            < self.fast_time_ratio_threshold
            < self.unusually_slow_ratio_threshold
        ):

            raise ValueError(
                "Timing thresholds must be positive "
                "and strictly ordered."
            )

        if not (
            0
            < self.early_position_threshold
            < self.middle_position_threshold
            < 1
        ):

            raise ValueError(
                "Position thresholds must be ordered "
                "between zero and one."
            )

        if self.minimum_topic_history_attempts < 1:

            raise ValueError(
                "Minimum history attempts must be positive."
            )

        if self.minimum_topic_history_tests < 1:

            raise ValueError(
                "Minimum history tests must be positive."
            )

        if not self.preserve_original_identifiers:

            raise ValueError(
                "Original identifiers must be preserved."
            )

        if not self.require_validated_data:

            raise ValueError(
                "Preprocessing requires validated data."
            )


DEFAULT_PREPROCESSING_CONFIG = PreprocessingConfig()
