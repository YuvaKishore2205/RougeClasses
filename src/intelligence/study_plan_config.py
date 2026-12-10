"""Configuration for personalized study plans."""

from dataclasses import dataclass


STUDY_PLAN_VERSION = "1.0.0"


@dataclass(frozen=True)
class StudyPlanConfig:

    daily_study_minutes: int = 180

    maximum_session_minutes: int = 45
    minimum_topic_minutes_per_day: int = 15

    break_minutes: int = 10
    reassessment_minutes: int = 30

    maximum_topics: int = 3

    def __post_init__(self):

        if not 60 <= self.daily_study_minutes <= 360:
            raise ValueError(
                "Daily study time must be between 60 and 360 minutes."
            )

        if not 15 <= self.maximum_session_minutes <= 60:
            raise ValueError("Invalid session duration.")

        if not (
            1 <= self.minimum_topic_minutes_per_day
            <= self.maximum_session_minutes
        ):
            raise ValueError("Invalid minimum topic duration.")

        if not 0 <= self.break_minutes <= 30:
            raise ValueError("Invalid break duration.")

        if not (
            15 <= self.reassessment_minutes
            <= self.maximum_session_minutes
        ):
            raise ValueError("Invalid reassessment duration.")

        if not 1 <= self.maximum_topics <= 3:
            raise ValueError("Maximum topics must be between 1 and 3.")

        required = (
            self.maximum_topics
            * self.minimum_topic_minutes_per_day
            + self.reassessment_minutes
        )

        if self.daily_study_minutes < required:
            raise ValueError(
                "Insufficient daily budget for selected topics."
            )


DEFAULT_STUDY_PLAN_CONFIG = StudyPlanConfig()