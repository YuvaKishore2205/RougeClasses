
"""Expected schemas for the assessment datasets."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class DatasetSchema:
    """Define the expected structure of a dataset."""

    name: str

    required_columns: tuple[str, ...]

    string_columns: tuple[str, ...] = ()

    integer_columns: tuple[str, ...] = ()

    numeric_columns: tuple[str, ...] = ()

    date_columns: tuple[str, ...] = ()

    nullable_columns: tuple[str, ...] = ()

    primary_key: tuple[str, ...] = ()

    candidate_key: tuple[str, ...] = ()

    categorical_values: dict[str, tuple[str, ...]] = field(
        default_factory=dict
    )


# ==================================================
# STUDENTS SCHEMA
# ==================================================

STUDENTS_SCHEMA = DatasetSchema(
    name="students",

    required_columns=(
        "student_id",
        "student_name",
        "exam_track",
        "batch_id",
        "enrollment_month",
        "baseline_level",
    ),

    string_columns=(
        "student_id",
        "student_name",
        "exam_track",
        "batch_id",
        "enrollment_month",
        "baseline_level",
    ),

    primary_key=("student_id",),

    categorical_values={
        "exam_track": ("JEE", "NEET"),
        "baseline_level": (
            "foundation",
            "developing",
            "advanced",
        ),
    },
)


# ==================================================
# TESTS SCHEMA
# ==================================================

TESTS_SCHEMA = DatasetSchema(
    name="tests",

    required_columns=(
        "test_id",
        "student_id",
        "exam_track",
        "test_number",
        "test_date",
        "test_type",
        "questions_in_test",
        "note",
    ),

    string_columns=(
        "test_id",
        "student_id",
        "exam_track",
        "test_type",
        "note",
    ),

    integer_columns=(
        "test_number",
        "questions_in_test",
    ),

    date_columns=("test_date",),

    primary_key=("test_id",),

    categorical_values={
        "exam_track": ("JEE", "NEET"),
    },
)


# ==================================================
# QUESTIONS SCHEMA
# ==================================================

QUESTIONS_SCHEMA = DatasetSchema(
    name="questions",

    required_columns=(
        "question_id",
        "exam_track",
        "subject",
        "chapter",
        "topic",
        "difficulty",
        "max_marks",
        "negative_marks",
        "expected_time_seconds",
        "question_text",
        "options",
        "correct_option",
    ),

    string_columns=(
        "question_id",
        "exam_track",
        "subject",
        "chapter",
        "topic",
        "difficulty",
        "question_text",
        "options",
        "correct_option",
    ),

    numeric_columns=(
        "max_marks",
        "negative_marks",
        "expected_time_seconds",
    ),

    primary_key=("question_id",),

    categorical_values={
        "exam_track": ("JEE", "NEET"),
        "difficulty": (
            "easy",
            "medium",
            "hard",
        ),
    },
)


# ==================================================
# ATTEMPTS SCHEMA
# ==================================================

ATTEMPTS_SCHEMA = DatasetSchema(
    name="attempts",

    required_columns=(
        "attempt_id",
        "test_id",
        "student_id",
        "exam_track",
        "test_date",
        "question_order",
        "question_id",
        "subject",
        "chapter",
        "topic",
        "difficulty",
        "correct_option",
        "selected_option",
        "response_status",
        "is_correct",
        "is_skipped",
        "time_taken_seconds",
        "max_marks",
        "marks_awarded",
    ),

    string_columns=(
        "attempt_id",
        "test_id",
        "student_id",
        "exam_track",
        "question_id",
        "subject",
        "chapter",
        "topic",
        "difficulty",
        "correct_option",
        "selected_option",
        "response_status",
    ),

    integer_columns=(
        "question_order",
        "is_correct",
        "is_skipped",
    ),

    numeric_columns=(
        "time_taken_seconds",
        "max_marks",
        "marks_awarded",
    ),

    date_columns=("test_date",),

    nullable_columns=("selected_option",),

    primary_key=("attempt_id",),

    candidate_key=(
        "test_id",
        "question_order",
    ),

    categorical_values={
        "exam_track": ("JEE", "NEET"),
        "difficulty": (
            "easy",
            "medium",
            "hard",
        ),
    },
)


# ==================================================
# SCHEMA REGISTRY
# ==================================================

DATASET_SCHEMAS = {
    "students": STUDENTS_SCHEMA,
    "tests": TESTS_SCHEMA,
    "questions": QUESTIONS_SCHEMA,
    "attempts": ATTEMPTS_SCHEMA,
}


def get_schema(dataset_name: str) -> DatasetSchema:
    """Return the schema for a registered dataset."""

    if dataset_name not in DATASET_SCHEMAS:
        raise ValueError(
            f"Unknown dataset: {dataset_name}. "
            f"Available datasets: "
            f"{list(DATASET_SCHEMAS)}"
        )

    return DATASET_SCHEMAS[dataset_name]
