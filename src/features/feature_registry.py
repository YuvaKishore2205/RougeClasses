
"""Central registry of implemented analytical features."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FeatureDefinition:

    name: str
    group: str
    dtype: str
    description: str
    nullable: bool = False
    historical: bool = False


FEATURES = (
    # Identity
    FeatureDefinition(
        "attempt_uid", "identity", "string",
        "Unique internal attempt identifier."
    ),

    # Context
    FeatureDefinition(
        "student_name", "context", "string",
        "Student display name."
    ),
    FeatureDefinition(
        "batch_id", "context", "string",
        "Student batch identifier."
    ),
    FeatureDefinition(
        "baseline_level", "context", "string",
        "Initial student baseline category."
    ),
    FeatureDefinition(
        "enrollment_month", "context", "string",
        "Student enrollment month."
    ),
    FeatureDefinition(
        "test_type", "context", "string",
        "Assessment type."
    ),
    FeatureDefinition(
        "test_number", "context", "Int64",
        "Sequential assessment number."
    ),
    FeatureDefinition(
        "questions_in_test", "context", "Int64",
        "Number of questions in the assessment."
    ),

    # Response
    FeatureDefinition(
        "is_attempted", "response", "boolean",
        "Whether a response was attempted."
    ),
    FeatureDefinition(
        "is_incorrect", "response", "boolean",
        "Whether the response was incorrect."
    ),

    # Scoring
    FeatureDefinition(
        "marks_lost", "scoring", "Float64",
        "Maximum marks minus awarded marks."
    ),
    FeatureDefinition(
        "score_fraction", "scoring", "Float64",
        "Awarded marks divided by maximum marks."
    ),

    # Timing
    FeatureDefinition(
        "expected_time_seconds", "timing", "Float64",
        "Difficulty-adjusted expected response time."
    ),
    FeatureDefinition(
        "time_ratio", "timing", "Float64",
        "Recorded time divided by expected time."
    ),
    FeatureDefinition(
        "is_fast", "timing", "boolean",
        "Attempted response with time ratio <= 1.",
        nullable=True
    ),
    FeatureDefinition(
        "is_slow", "timing", "boolean",
        "Attempted response with time ratio > 1.",
        nullable=True
    ),
    FeatureDefinition(
        "is_unusually_fast", "timing", "boolean",
        "Attempted response with time ratio <= 0.5.",
        nullable=True
    ),
    FeatureDefinition(
        "is_unusually_slow", "timing", "boolean",
        "Attempted response with time ratio >= 1.5.",
        nullable=True
    ),

    # Position
    FeatureDefinition(
        "position_fraction", "position", "Float64",
        "Question order divided by assessment size."
    ),
    FeatureDefinition(
        "position_band", "position", "string",
        "Early, middle or late assessment position."
    ),
    FeatureDefinition(
        "cumulative_time_seconds", "position", "Float64",
        "Cumulative recorded time in question order."
    ),

    # Historical topic performance
    FeatureDefinition(
        "prior_topic_questions", "history", "Int64",
        "Previous topic question exposure.",
        historical=True
    ),
    FeatureDefinition(
        "prior_topic_attempted", "history", "Int64",
        "Previously attempted topic questions.",
        historical=True
    ),
    FeatureDefinition(
        "prior_topic_correct", "history", "Int64",
        "Previous correct topic responses.",
        historical=True
    ),
    FeatureDefinition(
        "prior_topic_incorrect", "history", "Int64",
        "Previous incorrect topic responses.",
        historical=True
    ),
    FeatureDefinition(
        "prior_topic_skipped", "history", "Int64",
        "Previous skipped topic questions.",
        historical=True
    ),
    FeatureDefinition(
        "prior_topic_accuracy", "history", "Float64",
        "Previous correct responses divided by attempts.",
        nullable=True,
        historical=True
    ),
    FeatureDefinition(
        "prior_topic_miss_rate", "history", "Float64",
        "Previous incorrect and skipped question rate.",
        nullable=True,
        historical=True
    ),
    FeatureDefinition(
        "prior_topic_tests", "history", "Int64",
        "Previous tests containing the topic.",
        historical=True
    ),

    # Historical subject performance
    FeatureDefinition(
        "prior_subject_questions", "history", "Int64",
        "Previous subject question exposure.",
        historical=True
    ),
    FeatureDefinition(
        "prior_subject_accuracy", "history", "Float64",
        "Previous subject accuracy.",
        nullable=True,
        historical=True
    ),

    # Historical assessment performance
    FeatureDefinition(
        "prior_test_count", "history", "Int64",
        "Number of previously completed assessments.",
        historical=True
    ),
    FeatureDefinition(
        "prior_mean_score_fraction", "history", "Float64",
        "Mean normalized previous assessment score.",
        nullable=True,
        historical=True
    ),

    # Evidence
    FeatureDefinition(
        "has_topic_history", "evidence", "boolean",
        "Whether previous topic exposure exists.",
        historical=True
    ),
    FeatureDefinition(
        "has_sufficient_topic_history",
        "evidence",
        "boolean",
        "Whether minimum historical evidence is available.",
        historical=True
    ),
)


FEATURE_REGISTRY = {
    feature.name: feature
    for feature in FEATURES
}


if len(FEATURE_REGISTRY) != len(FEATURES):

    raise RuntimeError(
        "Duplicate feature definitions detected."
    )


def get_feature(name: str) -> FeatureDefinition:

    return FEATURE_REGISTRY[name]


def get_features_by_group(
    group: str,
) -> tuple[FeatureDefinition, ...]:

    return tuple(
        feature
        for feature in FEATURES
        if feature.group == group
    )


def get_feature_names() -> tuple[str, ...]:

    return tuple(FEATURE_REGISTRY)


def get_historical_features() -> tuple[FeatureDefinition, ...]:

    return tuple(
        feature
        for feature in FEATURES
        if feature.historical
    )


def get_feature_dtypes() -> dict[str, str]:

    return {
        feature.name: feature.dtype
        for feature in FEATURES
    }
