
"""Assessment data preprocessing pipeline."""

import logging
from time import perf_counter

import pandas as pd

from src.config import (
    BASELINE_LEVELS,
    DIFFICULTY_LEVELS,
    EXAM_TRACKS,
    RESPONSE_STATUSES,
)
from src.data.loader import DatasetBundle
from src.data.normalization import (
    normalize_boolean,
    normalize_category,
    normalize_date,
    normalize_identifier,
    normalize_integer,
    normalize_numeric,
    normalize_option,
    normalize_string,
)
from src.data.preprocessing_contracts import (
    validate_raw_attempt_contract,
    validate_record_preservation,
)
from src.data.preprocessing_models import (
    DataEligibilityError,
    PreprocessingError,
    PreprocessingStage,
)
from src.data.validator import validate_all_datasets

from src.data.identity import (
    add_attempt_identity,
    validate_attempt_uids,
)


from src.data.enrichment import enrich_attempt_context
from src.features.response_features import (
    add_response_and_scoring_features,
)

from src.features.position_features import (
    add_position_features,
)
from src.features.timing_features import (
    add_timing_features,
)

from src.features.historical_features import (
    add_historical_features,
)

from src.data.validator import validate_all_datasets
from src.config import EXPECTED_PROCESSED_COLUMNS

from src.data.preprocessing_contracts import (
    validate_enriched_attempt_contract,
)

from src.features.feature_registry import (
    get_feature_names,
    get_feature_dtypes,
)

from src.data.schemas import ATTEMPTS_SCHEMA

logger = logging.getLogger(__name__)


SUBJECTS = (
    "Physics",
    "Chemistry",
    "Mathematics",
    "Biology",
)


def normalize_students(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Normalize student metadata."""

    result = dataframe.copy(deep=True)

    for column in [
        "student_id",
        "batch_id",
    ]:

        result[column] = normalize_identifier(
            result[column]
        )

    for column in [
        "student_name",
        "enrollment_month",
    ]:

        result[column] = normalize_string(
            result[column]
        )

    result["exam_track"] = normalize_category(
        result["exam_track"],
        EXAM_TRACKS,
    )

    result["baseline_level"] = normalize_category(
        result["baseline_level"],
        BASELINE_LEVELS,
    )

    return result


def normalize_tests(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Normalize assessment session metadata."""

    result = dataframe.copy(deep=True)

    for column in [
        "test_id",
        "student_id",
    ]:

        result[column] = normalize_identifier(
            result[column]
        )

    result["exam_track"] = normalize_category(
        result["exam_track"],
        EXAM_TRACKS,
    )

    result["test_date"] = normalize_date(
        result["test_date"]
    )

    for column in [
        "test_number",
        "questions_in_test",
    ]:

        result[column] = normalize_integer(
            result[column]
        )

    for column in [
        "test_type",
        "note",
    ]:

        result[column] = normalize_string(
            result[column]
        )

    return result


def normalize_questions(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Normalize question metadata."""

    result = dataframe.copy(deep=True)

    result["question_id"] = normalize_identifier(
        result["question_id"]
    )

    result["exam_track"] = normalize_category(
        result["exam_track"],
        EXAM_TRACKS,
    )

    result["subject"] = normalize_category(
        result["subject"],
        SUBJECTS,
    )

    result["difficulty"] = normalize_category(
        result["difficulty"],
        DIFFICULTY_LEVELS,
    )

    for column in [
        "chapter",
        "topic",
        "question_text",
        "options",
    ]:

        result[column] = normalize_string(
            result[column]
        )

    for column in [
        "max_marks",
        "negative_marks",
        "expected_time_seconds",
    ]:

        result[column] = normalize_numeric(
            result[column]
        )

    result["correct_option"] = normalize_option(
        result["correct_option"]
    )

    return result


def normalize_attempts(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """Normalize question-level assessment attempts."""

    validate_raw_attempt_contract(dataframe)

    result = dataframe.copy(deep=True)

    identifier_columns = [
        "attempt_id",
        "test_id",
        "student_id",
        "question_id",
    ]

    for column in identifier_columns:

        result[column] = normalize_identifier(
            result[column]
        )

    result["exam_track"] = normalize_category(
        result["exam_track"],
        EXAM_TRACKS,
    )

    result["subject"] = normalize_category(
        result["subject"],
        SUBJECTS,
    )

    result["difficulty"] = normalize_category(
        result["difficulty"],
        DIFFICULTY_LEVELS,
    )

    result["response_status"] = normalize_category(
        result["response_status"],
        RESPONSE_STATUSES,
    )

    for column in [
        "chapter",
        "topic",
    ]:

        result[column] = normalize_string(
            result[column]
        )

    result["test_date"] = normalize_date(
        result["test_date"]
    )

    result["question_order"] = normalize_integer(
        result["question_order"]
    )

    for column in [
        "is_correct",
        "is_skipped",
    ]:

        result[column] = normalize_boolean(
            result[column]
        )

    for column in [
        "time_taken_seconds",
        "max_marks",
        "marks_awarded",
    ]:

        result[column] = normalize_numeric(
            result[column]
        )

    result["correct_option"] = normalize_option(
        result["correct_option"]
    )

    result["selected_option"] = normalize_option(
        result["selected_option"],
        nullable=True,
    )

    missing_options = (
        result["selected_option"].isna()
    )

    skipped = (
        result["response_status"]
        .eq("skipped")
    )

    if not missing_options.eq(skipped).all():

        raise PreprocessingError(
            "Missing selected options must correspond "
            "exactly to skipped responses."
        )

    expected_correct = (
        result["response_status"]
        .eq("correct")
    )

    if not result["is_correct"].eq(
        expected_correct
    ).all():

        raise PreprocessingError(
            "Correctness flags are inconsistent."
        )

    if not result["is_skipped"].eq(
        skipped
    ).all():

        raise PreprocessingError(
            "Skipped flags are inconsistent."
        )

    validate_record_preservation(
        dataframe,
        result,
    )

    return result


def verify_normalization_integrity(
    original: DatasetBundle,
    normalized: DatasetBundle,
) -> None:
    """Ensure normalization preserves source records."""

    identifiers = {
        "students": ["student_id", "batch_id"],
        "tests": ["test_id", "student_id"],
        "questions": ["question_id"],
        "attempts": [
            "attempt_id",
            "test_id",
            "student_id",
            "question_id",
        ],
    }

    for name, before in original.as_dict().items():

        after = normalized.get(name)

        if before.shape != after.shape:

            raise PreprocessingError(
                f"{name}: dataset shape changed."
            )

        if list(before.columns) != list(after.columns):

            raise PreprocessingError(
                f"{name}: column structure changed."
            )

        for column in identifiers[name]:

            original_values = (
                before[column]
                .astype("string")
                .reset_index(drop=True)
            )

            normalized_values = (
                after[column]
                .astype("string")
                .reset_index(drop=True)
            )

            if not original_values.equals(
                normalized_values
            ):

                raise PreprocessingError(
                    f"{name}.{column}: "
                    "original identifiers changed."
                )

    validate_record_preservation(
        original.attempts,
        normalized.attempts,
    )

    original_marks = pd.to_numeric(
        original.attempts["marks_awarded"],
        errors="raise",
    ).astype("Float64")

    normalized_marks = (
        normalized.attempts["marks_awarded"]
    )

    if not original_marks.equals(
        normalized_marks
    ):

        raise PreprocessingError(
            "Awarded marks changed during normalization."
        )


def normalize_datasets(
    datasets: DatasetBundle,
) -> tuple[
    DatasetBundle,
    list[PreprocessingStage],
]:
    """Validate and normalize all assessment datasets."""

    logger.info(
        "Starting assessment data normalization"
    )

    validation_report = validate_all_datasets(
        datasets
    )

    if not validation_report.can_proceed:

        blockers = [
            issue.check_name
            for issue in validation_report.analytics_blockers
        ]

        raise DataEligibilityError(
            "Source data is not eligible for preprocessing. "
            f"Status: {validation_report.analytics_status}. "
            f"Blockers: {blockers}"
        )

    normalizers = {
        "students": normalize_students,
        "tests": normalize_tests,
        "questions": normalize_questions,
        "attempts": normalize_attempts,
    }

    normalized_frames = {}

    stages = []

    for name, dataframe in datasets.as_dict().items():

        start = perf_counter()

        normalized = normalizers[name](
            dataframe
        )

        duration = perf_counter() - start

        normalized_frames[name] = normalized

        stages.append(
            PreprocessingStage(
                name=f"normalize_{name}",
                input_rows=len(dataframe),
                output_rows=len(normalized),
                input_columns=len(dataframe.columns),
                output_columns=len(normalized.columns),
                duration_seconds=round(duration, 6),
            )
        )

        logger.info(
            "Normalized %s: %d rows, %d columns",
            name,
            len(normalized),
            len(normalized.columns),
        )

    normalized_bundle = DatasetBundle(
        students=normalized_frames["students"],
        tests=normalized_frames["tests"],
        questions=normalized_frames["questions"],
        attempts=normalized_frames["attempts"],
    )

    verify_normalization_integrity(
        datasets,
        normalized_bundle,
    )

    normalized_report = validate_all_datasets(
        normalized_bundle
    )

    if not normalized_report.can_proceed:

        raise DataEligibilityError(
            "Normalized data failed semantic validation."
        )

    logger.info(
        "Normalization completed successfully"
    )

    return normalized_bundle, stages


def prepare_attempt_identity(
    datasets: DatasetBundle,
) -> tuple[pd.DataFrame, PreprocessingStage]:
    """Generate verified identities for normalized attempts."""

    logger.info(
        "Starting attempt identity generation"
    )

    original = datasets.attempts

    start = perf_counter()

    identified = add_attempt_identity(
        original
    )

    validate_attempt_uids(
        identified
    )

    validate_record_preservation(
        original,
        identified,
    )

    duration = perf_counter() - start

    stage = PreprocessingStage(
        name="generate_attempt_identity",

        input_rows=len(original),

        output_rows=len(identified),

        input_columns=len(original.columns),

        output_columns=len(identified.columns),

        duration_seconds=round(duration, 6),
    )

    logger.info(
        "Generated %d unique attempt identities",
        identified["attempt_uid"].nunique(),
    )

    return identified, stage


def prepare_enriched_attempts(
    datasets: DatasetBundle,
    identified_attempts: pd.DataFrame,
) -> tuple[pd.DataFrame, list[PreprocessingStage]]:
    """Generate contextual, response and scoring features."""

    stages = []

    validate_attempt_uids(
        identified_attempts
    )

    validate_record_preservation(
        datasets.attempts,
        identified_attempts,
    )

    logger.info(
        "Starting contextual dataset enrichment"
    )

    start = perf_counter()

    contextual = enrich_attempt_context(
        identified_attempts,
        datasets.students,
        datasets.tests,
    )

    stages.append(
        PreprocessingStage(
            name="enrich_attempt_context",
            input_rows=len(identified_attempts),
            output_rows=len(contextual),
            input_columns=len(
                identified_attempts.columns
            ),
            output_columns=len(contextual.columns),
            duration_seconds=round(
                perf_counter() - start,
                6,
            ),
        )
    )

    logger.info(
        "Context enrichment completed: %d columns",
        len(contextual.columns),
    )

    start = perf_counter()

    enriched = add_response_and_scoring_features(
        contextual
    )

    stages.append(
        PreprocessingStage(
            name="generate_response_scoring_features",
            input_rows=len(contextual),
            output_rows=len(enriched),
            input_columns=len(contextual.columns),
            output_columns=len(enriched.columns),
            duration_seconds=round(
                perf_counter() - start,
                6,
            ),
        )
    )

    validate_attempt_uids(enriched)

    validate_record_preservation(
        identified_attempts,
        enriched,
    )

    if len(enriched.columns) != (
        len(identified_attempts.columns) + 11
    ):

        raise PreprocessingError(
            "Unexpected number of enriched features."
        )

    logger.info(
        "Enrichment completed: %d rows, %d columns",
        len(enriched),
        len(enriched.columns),
    )

    return enriched, stages

def prepare_timing_attempts(
    datasets: DatasetBundle,
    enriched_attempts: pd.DataFrame,
) -> tuple[pd.DataFrame, list[PreprocessingStage]]:
    """Generate timing and assessment position features."""

    stages = []

    validate_attempt_uids(enriched_attempts)

    logger.info(
        "Starting timing feature engineering"
    )

    start = perf_counter()

    timed = add_timing_features(
        enriched_attempts,
        datasets.questions,
    )

    stages.append(
        PreprocessingStage(
            name="generate_timing_features",

            input_rows=len(enriched_attempts),

            output_rows=len(timed),

            input_columns=len(
                enriched_attempts.columns
            ),

            output_columns=len(timed.columns),

            duration_seconds=round(
                perf_counter() - start,
                6,
            ),
        )
    )

    logger.info(
        "Starting assessment position features"
    )

    start = perf_counter()

    positioned = add_position_features(
        timed
    )

    stages.append(
        PreprocessingStage(
            name="generate_position_features",

            input_rows=len(timed),

            output_rows=len(positioned),

            input_columns=len(timed.columns),

            output_columns=len(positioned.columns),

            duration_seconds=round(
                perf_counter() - start,
                6,
            ),
        )
    )

    validate_attempt_uids(positioned)

    validate_record_preservation(
        enriched_attempts,
        positioned,
    )

    if len(positioned.columns) != (
        len(enriched_attempts.columns) + 9
    ):

        raise PreprocessingError(
            "Unexpected number of timing "
            "and position features."
        )

    logger.info(
        "Timing features completed: %d rows, %d columns",
        len(positioned),
        len(positioned.columns),
    )

    return positioned, stages


def prepare_historical_attempts(
    timed_attempts: pd.DataFrame,
) -> tuple[pd.DataFrame, list[PreprocessingStage]]:
    """Generate leakage-safe historical features."""

    validate_attempt_uids(timed_attempts)

    logger.info(
        "Starting historical feature engineering"
    )

    start = perf_counter()

    result = add_historical_features(
        timed_attempts
    )

    stages = [
        PreprocessingStage(
            name="generate_historical_features",
            input_rows=len(timed_attempts),
            output_rows=len(result),
            input_columns=len(timed_attempts.columns),
            output_columns=len(result.columns),
            duration_seconds=round(
                perf_counter() - start,
                6,
            ),
        )
    ]

    validate_record_preservation(
        timed_attempts,
        result,
    )

    if len(result.columns) != (
        len(timed_attempts.columns) + 14
    ):
        raise PreprocessingError(
            "Unexpected historical feature count."
        )

    logger.info(
        "Historical features completed: %d rows, %d columns",
        len(result),
        len(result.columns),
    )

    return result, stages


def validate_final_dataset(
    dataframe: pd.DataFrame,
    expected_rows: int,
) -> None:
    """Verify intelligence-ready dataset integrity."""

    validate_attempt_uids(dataframe)

    if len(dataframe) != expected_rows:

        raise PreprocessingError(
            "Final dataset row count mismatch."
        )

    if len(dataframe.columns) != EXPECTED_PROCESSED_COLUMNS:

        raise PreprocessingError(
            "Unexpected final dataset column count."
        )

    if not dataframe.columns.is_unique:

        raise PreprocessingError(
            "Duplicate final dataset columns."
        )

    nullable_columns = {
        "selected_option",
        "is_fast",
        "is_slow",
        "is_unusually_fast",
        "is_unusually_slow",
        "prior_topic_accuracy",
        "prior_topic_miss_rate",
        "prior_subject_accuracy",
        "prior_mean_score_fraction",
    }

    for column in dataframe.columns:

        if (
            column not in nullable_columns
            and dataframe[column].isna().any()
        ):

            raise PreprocessingError(
                f"Unexpected missing values: {column}"
            )

    response_count = (
        dataframe["is_correct"].astype(int)
        + dataframe["is_incorrect"].astype(int)
        + dataframe["is_skipped"].astype(int)
    )

    if not response_count.eq(1).all():

        raise PreprocessingError(
            "Invalid response category indicators."
        )

    if not dataframe["is_attempted"].eq(
        ~dataframe["is_skipped"].astype("boolean")
    ).all():

        raise PreprocessingError(
            "Invalid attempt indicators."
        )

    if not (
        dataframe["marks_awarded"]
        + dataframe["marks_lost"]
    ).eq(dataframe["max_marks"]).all():

        raise PreprocessingError(
            "Scoring conservation failed."
        )

    attempted = dataframe["is_attempted"]

    timing_columns = [
        "is_fast",
        "is_slow",
        "is_unusually_fast",
        "is_unusually_slow",
    ]

    if dataframe.loc[
        attempted,
        timing_columns,
    ].isna().any().any():

        raise PreprocessingError(
            "Missing attempted-response timing indicators."
        )

    if dataframe.loc[
        ~attempted,
        timing_columns,
    ].notna().any().any():

        raise PreprocessingError(
            "Skipped responses contain timing classifications."
        )

    fast_slow = (
        dataframe.loc[attempted, "is_fast"].astype(int)
        + dataframe.loc[attempted, "is_slow"].astype(int)
    )

    if not fast_slow.eq(1).all():

        raise PreprocessingError(
            "Invalid fast/slow classification."
        )

    if not (
        dataframe["prior_topic_correct"]
        + dataframe["prior_topic_incorrect"]
    ).eq(
        dataframe["prior_topic_attempted"]
    ).all():

        raise PreprocessingError(
            "Historical attempted counts are inconsistent."
        )

    if not (
        dataframe["prior_topic_attempted"]
        + dataframe["prior_topic_skipped"]
    ).eq(
        dataframe["prior_topic_questions"]
    ).all():

        raise PreprocessingError(
            "Historical topic counts are inconsistent."
        )

    first_test = dataframe["prior_test_count"].eq(0)

    if dataframe.loc[
        first_test,
        "prior_topic_questions",
    ].ne(0).any():

        raise PreprocessingError(
            "First-test historical leakage detected."
        )

    logger.info(
        "Final dataset integrity checks passed."
    )




def build_intelligence_dataset(
    datasets: DatasetBundle,
) -> tuple[pd.DataFrame, list[PreprocessingStage]]:
    """Execute the complete validated preprocessing pipeline."""

    validation = validate_all_datasets(datasets)

    if not validation.can_proceed:

        raise PreprocessingError(
            "Source validation blocked preprocessing."
        )

    all_stages: list[PreprocessingStage] = []

    # Stage 1: Dataset normalization

    normalized, stages = normalize_datasets(
        datasets
    )

    all_stages.extend(stages)

    # Stage 2: Attempt identity generation

    identified, stage = prepare_attempt_identity(
        normalized
    )

    all_stages.append(stage)

    # Stage 3: Contextual enrichment and scoring

    enriched, stages = prepare_enriched_attempts(
        normalized,
        identified,
    )

    all_stages.extend(stages)

    # Stage 4: Timing and position features

    timed, stages = prepare_timing_attempts(
        normalized,
        enriched,
    )

    all_stages.extend(stages)

    # Stage 5: Historical features

    result, stages = prepare_historical_attempts(
        timed
    )

    all_stages.extend(stages)

    # Stage 6: Feature schema verification

    expected_columns = [
        *ATTEMPTS_SCHEMA.required_columns,
        *get_feature_names(),
    ]

    if set(result.columns) != set(expected_columns):

        missing = (
            set(expected_columns)
            - set(result.columns)
        )

        unexpected = (
            set(result.columns)
            - set(expected_columns)
        )

        raise PreprocessingError(
            f"Feature schema mismatch. "
            f"Missing: {missing}; "
            f"Unexpected: {unexpected}"
        )

    # Ensure deterministic column ordering.

    result = result[expected_columns].copy()

    # Stage 7: Analytical datatype enforcement

    for column, dtype in get_feature_dtypes().items():

        result[column] = result[column].astype(dtype)

    # Stage 8: Enriched dataset contract validation

    validate_enriched_attempt_contract(
        result,
        original=datasets.attempts,
    )

    # Stage 9: Final dataset integrity validation

    validate_final_dataset(
        result,
        expected_rows=len(datasets.attempts),
    )

    return result, all_stages


