
"""Central registry of engineered assessment features."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FeatureDefinition:
    """Metadata describing one engineered feature."""

    name: str

    group: str

    dtype: str

    description: str

    nullable: bool = False

    historical: bool = False


FEATURES = (

    # Identity and context

    FeatureDefinition(
        "attempt_uid",
        "identity",
        "string",
        "Unique internal composite attempt identifier.",
    ),

    FeatureDefinition(
        "student_name",
        "context",
        "string",
        "Student display name from the student table.",
    ),

    FeatureDefinition(
        "batch_id",
        "context",
        "string",
        "Student batch identifier.",
    ),

    FeatureDefinition(
        "baseline_level",
        "context",
        "string",
        "Supplied student baseline category.",
    ),

    FeatureDefinition(
        "enrollment_month",
        "context",
        "string",
        "Supplied enrollment month.",
    ),

    FeatureDefinition(
        "test_number",
        "context",
        "Int64",
        "Assessment sequence number.",
    ),

    FeatureDefinition(
        "test_type",
        "context",
        "string",
        "Supplied assessment type.",
    ),

    FeatureDefinition(
        "questions_in_test",
        "context",
        "Int64",
        "Declared number of questions in the test.",
    ),

    # Response and scoring

    FeatureDefinition(
        "is_attempted",
        "response",
        "boolean",
        "Whether a response was attempted.",
    ),

    FeatureDefinition(
        "is_incorrect",
        "response",
        "boolean",
        "Whether an attempted response was incorrect.",
    ),

    FeatureDefinition(
        "marks_lost",
        "scoring",
        "Float64",
        "Maximum marks minus awarded marks.",
    ),

    FeatureDefinition(
        "score_fraction",
        "scoring",
        "Float64",
        "Awarded marks divided by maximum marks.",
    ),

    # Timing

    FeatureDefinition(
        "expected_time_seconds",
        "timing",
        "Float64",
        "Verified difficulty-level timing reference.",
        nullable=True,
    ),

    FeatureDefinition(
        "time_ratio",
        "timing",
        "Float64",
        "Actual time divided by expected time.",
        nullable=True,
    ),

    FeatureDefinition(
        "time_difference_seconds",
        "timing",
        "Float64",
        "Actual time minus expected time.",
        nullable=True,
    ),

    FeatureDefinition(
        "is_fast",
        "timing",
        "boolean",
        "Attempted response at or below timing threshold.",
        nullable=True,
    ),

    FeatureDefinition(
        "is_slow",
        "timing",
        "boolean",
        "Attempted response above timing threshold.",
        nullable=True,
    ),

    FeatureDefinition(
        "timing_available",
        "timing",
        "boolean",
        "Whether a valid timing comparison is available.",
    ),

    # Question position

    FeatureDefinition(
        "question_position_ratio",
        "position",
        "Float64",
        "Question order divided by test question count.",
    ),

    FeatureDefinition(
        "test_position_band",
        "position",
        "string",
        "Early, middle or late question position.",
    ),

    FeatureDefinition(
        "cumulative_time_seconds",
        "position",
        "Float64",
        "Recorded time accumulated in question order.",
        nullable=True,
    ),

    # Historical topic performance

    FeatureDefinition(
        "prior_topic_questions",
        "history",
        "Int64",
        "Previous questions in the same topic.",
        historical=True,
    ),

    FeatureDefinition(
        "prior_topic_attempts",
        "history",
        "Int64",
        "Previous attempted questions in the same topic.",
        historical=True,
    ),

    FeatureDefinition(
        "prior_topic_correct",
        "history",
        "Int64",
        "Previous correct answers in the same topic.",
        historical=True,
    ),

    FeatureDefinition(
        "prior_topic_incorrect",
        "history",
        "Int64",
        "Previous incorrect answers in the same topic.",
        historical=True,
    ),

    FeatureDefinition(
        "prior_topic_skipped",
        "history",
        "Int64",
        "Previous skipped questions in the same topic.",
        historical=True,
    ),

    FeatureDefinition(
        "prior_topic_accuracy",
        "history",
        "Float64",
        "Previous correct answers divided by attempts.",
        nullable=True,
        historical=True,
    ),

    FeatureDefinition(
        "prior_topic_mean_time_ratio",
        "history",
        "Float64",
        "Mean timing ratio of previous valid attempts.",
        nullable=True,
        historical=True,
    ),

    FeatureDefinition(
        "prior_topic_tests",
        "history",
        "Int64",
        "Previous tests containing the same topic.",
        historical=True,
    ),

    # Historical chapter performance

    FeatureDefinition(
        "prior_chapter_attempts",
        "history",
        "Int64",
        "Previous attempted questions in the chapter.",
        historical=True,
    ),

    FeatureDefinition(
        "prior_chapter_accuracy",
        "history",
        "Float64",
        "Previous chapter accuracy.",
        nullable=True,
        historical=True,
    ),

    # Historical subject performance

    FeatureDefinition(
        "prior_subject_attempts",
        "history",
        "Int64",
        "Previous attempted questions in the subject.",
        historical=True,
    ),

    FeatureDefinition(
        "prior_subject_accuracy",
        "history",
        "Float64",
        "Previous subject accuracy.",
        nullable=True,
        historical=True,
    ),

    # Evidence availability

    FeatureDefinition(
        "has_topic_history",
        "evidence",
        "boolean",
        "Whether previous topic observations exist.",
        historical=True,
    ),

    FeatureDefinition(
        "has_sufficient_topic_history",
        "evidence",
        "boolean",
        "Whether minimum topic evidence thresholds are met.",
        historical=True,
    ),

)


FEATURE_REGISTRY = {
    feature.name: feature
    for feature in FEATURES
}


if len(FEATURE_REGISTRY) != len(FEATURES):

    raise RuntimeError(
        "Duplicate feature names detected."
    )


def get_feature(name: str) -> FeatureDefinition:
    """Return a feature definition by name."""

    if name not in FEATURE_REGISTRY:

        raise KeyError(
            f"Unknown feature: {name}"
        )

    return FEATURE_REGISTRY[name]


def get_features_by_group(
    group: str,
) -> tuple[FeatureDefinition, ...]:
    """Return all features belonging to a group."""

    return tuple(
        feature
        for feature in FEATURES
        if feature.group == group
    )


def get_feature_names() -> tuple[str, ...]:
    """Return engineered feature names."""

    return tuple(FEATURE_REGISTRY)


def get_historical_features() -> tuple[str, ...]:
    """Return features requiring previous-test evidence."""

    return tuple(
        feature.name
        for feature in FEATURES
        if feature.historical
    )


def get_feature_dtypes() -> dict[str, str]:
    """Return expected pandas feature dtypes."""

    return {
        feature.name: feature.dtype
        for feature in FEATURES
    }
