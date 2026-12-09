
"""Leakage-safe historical assessment features."""

import numpy as np
import pandas as pd

from src.config import (
    MIN_TOPIC_HISTORY_QUESTIONS,
    MIN_TOPIC_HISTORY_TESTS,
)
from src.data.preprocessing_contracts import (
    require_columns,
    validate_record_preservation,
)
from src.data.preprocessing_models import PreprocessingError
from src.data.identity import validate_attempt_uids


HISTORICAL_FEATURE_COLUMNS = (
    "prior_topic_questions",
    "prior_topic_attempted",
    "prior_topic_correct",
    "prior_topic_incorrect",
    "prior_topic_skipped",
    "prior_topic_accuracy",
    "prior_topic_miss_rate",
    "prior_topic_tests",
    "prior_subject_questions",
    "prior_subject_accuracy",
    "prior_test_count",
    "prior_mean_score_fraction",
    "has_topic_history",
    "has_sufficient_topic_history",
)

TOPIC_KEYS = [
    "student_id",
    "exam_track",
    "subject",
    "chapter",
    "topic",
]

SUBJECT_KEYS = [
    "student_id",
    "exam_track",
    "subject",
]

SESSION_KEYS = [
    "student_id",
    "exam_track",
]


class HistoricalFeatureError(PreprocessingError):
    """Raised when historical feature generation fails."""


def safe_divide(
    numerator: pd.Series,
    denominator: pd.Series,
) -> pd.Series:
    """Return missing values for undefined ratios."""

    return (
        numerator.astype("Float64")
        / denominator.astype("Float64").replace(
            0, pd.NA
        )
    ).astype("Float64")


def validate_history_inputs(
    dataframe: pd.DataFrame,
) -> None:

    require_columns(
        dataframe,
        (
            "attempt_uid",
            "student_id",
            "exam_track",
            "test_id",
            "test_number",
            "test_date",
            "subject",
            "chapter",
            "topic",
            "is_attempted",
            "is_correct",
            "is_incorrect",
            "is_skipped",
            "marks_awarded",
            "max_marks",
        ),
        "Historical feature generation",
    )

    validate_attempt_uids(dataframe)

    if dataframe.empty:
        raise HistoricalFeatureError(
            "Historical input cannot be empty."
        )

    existing = set(
        HISTORICAL_FEATURE_COLUMNS
    ).intersection(dataframe.columns)

    if existing:
        raise HistoricalFeatureError(
            f"Historical features already exist: {existing}"
        )

    required = [
        *TOPIC_KEYS,
        "test_id",
        "test_number",
        "test_date",
        "is_attempted",
        "is_correct",
        "is_incorrect",
        "is_skipped",
        "marks_awarded",
        "max_marks",
    ]

    if dataframe[required].isna().any().any():
        raise HistoricalFeatureError(
            "Missing historical input values."
        )

    for column in [*TOPIC_KEYS, "test_id"]:

        if dataframe[column].astype(
            "string"
        ).str.strip().eq("").any():

            raise HistoricalFeatureError(
                f"Empty grouping key: {column}"
            )

    number = pd.to_numeric(
        dataframe["test_number"],
        errors="coerce",
    )

    if (
        not np.isfinite(
            number.to_numpy(dtype=float)
        ).all()
        or number.le(0).any()
        or number.mod(1).ne(0).any()
    ):
        raise HistoricalFeatureError(
            "Invalid test numbers."
        )

    sessions = dataframe[
        [
            "student_id",
            "exam_track",
            "test_id",
            "test_number",
            "test_date",
        ]
    ].drop_duplicates()

    if sessions["test_id"].duplicated().any():
        raise HistoricalFeatureError(
            "Inconsistent assessment metadata."
        )

    if sessions.duplicated(
        ["student_id", "test_number"]
    ).any():
        raise HistoricalFeatureError(
            "Duplicate student test sequence."
        )

    sessions = sessions.sort_values(
        ["student_id", "test_number"]
    )

    dates = pd.to_datetime(
        sessions["test_date"],
        errors="coerce",
    )

    if dates.isna().any():
        raise HistoricalFeatureError(
            "Invalid assessment dates."
        )

    date_changes = dates.groupby(
        sessions["student_id"]
    ).diff()

    if date_changes.lt(
        pd.Timedelta(0)
    ).any():
        raise HistoricalFeatureError(
            "Test sequence contradicts test dates."
        )


def aggregate_response_counts(
    dataframe: pd.DataFrame,
    keys: list[str],
) -> pd.DataFrame:
    """Aggregate outcomes at completed-test level."""

    return (
        dataframe.groupby(
            [*keys, "test_number"],
            observed=True,
            sort=False,
        )
        .agg(
            questions=("attempt_uid", "size"),
            attempted=("is_attempted", "sum"),
            correct=("is_correct", "sum"),
            incorrect=("is_incorrect", "sum"),
            skipped=("is_skipped", "sum"),
        )
        .reset_index()
        .sort_values(
            [*keys, "test_number"],
            kind="stable",
        )
    )


def prior_cumulative(
    dataframe: pd.DataFrame,
    keys: list[str],
    column: str,
) -> pd.Series:
    """Exclude the entire current test from history."""

    cumulative = dataframe.groupby(
        keys,
        observed=True,
        sort=False,
    )[column].cumsum()

    return cumulative - dataframe[column]


def build_topic_history(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    history = aggregate_response_counts(
        dataframe,
        TOPIC_KEYS,
    )

    for column in (
        "questions",
        "attempted",
        "correct",
        "incorrect",
        "skipped",
    ):

        history[f"prior_topic_{column}"] = (
            prior_cumulative(
                history,
                TOPIC_KEYS,
                column,
            ).astype("Int64")
        )

    history["prior_topic_tests"] = (
        history.groupby(
            TOPIC_KEYS,
            observed=True,
            sort=False,
        ).cumcount().astype("Int64")
    )

    history["prior_topic_accuracy"] = safe_divide(
        history["prior_topic_correct"],
        history["prior_topic_attempted"],
    )

    history["prior_topic_miss_rate"] = safe_divide(
        history["prior_topic_incorrect"]
        + history["prior_topic_skipped"],
        history["prior_topic_questions"],
    )

    columns = [
        *TOPIC_KEYS,
        "test_number",
        *[
            column
            for column in HISTORICAL_FEATURE_COLUMNS
            if column.startswith("prior_topic_")
        ],
    ]

    return history[columns]


def build_subject_history(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    history = aggregate_response_counts(
        dataframe,
        SUBJECT_KEYS,
    )

    history["prior_subject_questions"] = (
        prior_cumulative(
            history,
            SUBJECT_KEYS,
            "questions",
        ).astype("Int64")
    )

    prior_correct = prior_cumulative(
        history,
        SUBJECT_KEYS,
        "correct",
    )

    prior_attempted = prior_cumulative(
        history,
        SUBJECT_KEYS,
        "attempted",
    )

    history["prior_subject_accuracy"] = (
        safe_divide(
            prior_correct,
            prior_attempted,
        )
    )

    return history[
        [
            *SUBJECT_KEYS,
            "test_number",
            "prior_subject_questions",
            "prior_subject_accuracy",
        ]
    ]


def build_test_history(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:

    history = (
        dataframe.groupby(
            [*SESSION_KEYS, "test_number"],
            observed=True,
            sort=False,
        )
        .agg(
            score=("marks_awarded", "sum"),
            maximum=("max_marks", "sum"),
        )
        .reset_index()
        .sort_values(
            [*SESSION_KEYS, "test_number"],
            kind="stable",
        )
    )

    if history["maximum"].le(0).any():
        raise HistoricalFeatureError(
            "Invalid assessment maximum marks."
        )

    history["test_score_fraction"] = safe_divide(
        history["score"],
        history["maximum"],
    )

    history["prior_test_count"] = (
        history.groupby(
            SESSION_KEYS,
            observed=True,
            sort=False,
        ).cumcount().astype("Int64")
    )

    prior_score_sum = prior_cumulative(
        history,
        SESSION_KEYS,
        "test_score_fraction",
    )

    history["prior_mean_score_fraction"] = (
        safe_divide(
            prior_score_sum,
            history["prior_test_count"],
        )
    )

    return history[
        [
            *SESSION_KEYS,
            "test_number",
            "prior_test_count",
            "prior_mean_score_fraction",
        ]
    ]


def merge_history(
    dataframe: pd.DataFrame,
    history: pd.DataFrame,
    keys: list[str],
) -> pd.DataFrame:

    result = dataframe.merge(
        history,
        on=[*keys, "test_number"],
        how="left",
        validate="many_to_one",
        sort=False,
        indicator="_history_match",
    )

    if len(result) != len(dataframe):
        raise HistoricalFeatureError(
            "Historical join changed row count."
        )

    if not result["_history_match"].eq("both").all():
        raise HistoricalFeatureError(
            "Historical reference missing."
        )

    result = result.drop(
        columns="_history_match"
    )

    result.index = dataframe.index

    return result


def add_historical_features(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Generate all historical and evidence features."""

    validate_history_inputs(dataframe)

    result = dataframe.copy(deep=True)

    topic_history = build_topic_history(result)

    subject_history = build_subject_history(result)

    test_history = build_test_history(result)

    result = merge_history(
        result,
        topic_history,
        TOPIC_KEYS,
    )

    result = merge_history(
        result,
        subject_history,
        SUBJECT_KEYS,
    )

    result = merge_history(
        result,
        test_history,
        SESSION_KEYS,
    )

    result["has_topic_history"] = (
        result["prior_topic_questions"]
        .gt(0)
        .astype("boolean")
    )

    result["has_sufficient_topic_history"] = (
        result["prior_topic_questions"].ge(
            MIN_TOPIC_HISTORY_QUESTIONS
        )
        & result["prior_topic_tests"].ge(
            MIN_TOPIC_HISTORY_TESTS
        )
    ).astype("boolean")

    first_test = result["prior_test_count"].eq(0)

    if result.loc[
        first_test,
        "prior_topic_questions",
    ].ne(0).any():

        raise HistoricalFeatureError(
            "Unexpected first-test history."
        )

    validate_attempt_uids(result)

    validate_record_preservation(
        dataframe,
        result,
    )

    result = result[
        [
            *dataframe.columns,
            *HISTORICAL_FEATURE_COLUMNS,
        ]
    ]

    return result
