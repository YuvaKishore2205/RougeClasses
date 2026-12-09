
"""Relationship, scoring and assessment consistency checks."""

import numpy as np
import pandas as pd

from src.config import (
    CORRECT_MARKS,
    INCORRECT_MARKS,
    SKIPPED_MARKS,
    EXPECTED_SUBJECTS_BY_TRACK,
    RESPONSE_STATUSES,
    REFERENCE_EXPECTED_TIME_SECONDS,
)
from src.data.loader import DatasetBundle
from src.data.relationships import (
    RelationshipError,
    build_expected_time_lookup,
    estimate_join_size,
)
from src.data.validation_models import (
    Severity,
    ValidationReport,
)
from src.data.validator import (
    add_issue,
    get_examples,
    missing_mask,
)


VALID_OPTIONS = ("A", "B", "C", "D")


# ==================================================
# REUSABLE CHECK HELPER
# ==================================================

def check_mask(
    report: ValidationReport,
    dataset: str,
    dataframe: pd.DataFrame,
    mask: pd.Series,
    check_name: str,
    message: str,
    columns: list[str],
    severity: Severity = Severity.CRITICAL,
) -> None:
    """Record a validation check and its affected rows."""

    report.record_check()

    mask = mask.fillna(True).astype(bool)

    if mask.any():
        add_issue(
            report=report,
            dataset=dataset,
            check_name=check_name,
            severity=severity,
            message=message,
            affected_rows=int(mask.sum()),
            columns=columns,
            examples=get_examples(
                dataframe,
                mask,
                columns,
            ),
        )


# ==================================================
# FOREIGN KEY VALIDATION
# ==================================================

def validate_foreign_key(
    report: ValidationReport,
    child: pd.DataFrame,
    parent: pd.DataFrame,
    child_name: str,
    parent_name: str,
    key: str,
) -> None:
    """Identify child records without a parent record."""

    valid_parent_keys = parent.loc[
        ~missing_mask(parent[key]),
        key,
    ]

    invalid = (
        missing_mask(child[key])
        | ~child[key].isin(valid_parent_keys)
    )

    check_mask(
        report,
        child_name,
        child,
        invalid,
        f"orphan_{key}_{parent_name}",
        f"Records reference missing {parent_name} keys.",
        [key],
    )


def validate_foreign_keys(
    datasets: DatasetBundle,
    report: ValidationReport,
) -> None:
    """Validate all required dataset references."""

    validate_foreign_key(
        report,
        datasets.tests,
        datasets.students,
        "tests",
        "students",
        "student_id",
    )

    validate_foreign_key(
        report,
        datasets.attempts,
        datasets.students,
        "attempts",
        "students",
        "student_id",
    )

    validate_foreign_key(
        report,
        datasets.attempts,
        datasets.tests,
        "attempts",
        "tests",
        "test_id",
    )

    validate_foreign_key(
        report,
        datasets.attempts,
        datasets.questions,
        "attempts",
        "questions",
        "question_id",
    )


# ==================================================
# CONTEXT CONSISTENCY
# ==================================================

def validate_context(
    datasets: DatasetBundle,
    report: ValidationReport,
) -> None:
    """Verify student, test and attempt context."""

    students = datasets.students
    tests = datasets.tests
    attempts = datasets.attempts

    student_reference = students.set_index(
        "student_id"
    )

    test_reference = tests.set_index(
        "test_id"
    )

    # Tests must belong to the student's exam track.

    expected_track = tests["student_id"].map(
        student_reference["exam_track"]
    )

    check_mask(
        report,
        "tests",
        tests,
        tests["exam_track"].ne(expected_track),
        "test_student_track_mismatch",
        "Test track differs from student track.",
        ["test_id", "student_id", "exam_track"],
    )

    # Attempt must belong to the correct test student.

    expected_student = attempts["test_id"].map(
        test_reference["student_id"]
    )

    check_mask(
        report,
        "attempts",
        attempts,
        attempts["student_id"].ne(expected_student),
        "attempt_student_mismatch",
        "Attempt student differs from test student.",
        ["test_id", "student_id"],
    )

    # Attempt exam track must agree with its test.

    expected_track = attempts["test_id"].map(
        test_reference["exam_track"]
    )

    check_mask(
        report,
        "attempts",
        attempts,
        attempts["exam_track"].ne(expected_track),
        "attempt_track_mismatch",
        "Attempt track differs from test track.",
        ["test_id", "exam_track"],
    )

    # Attempt date must agree with the test date.

    expected_date = pd.to_datetime(
        attempts["test_id"].map(
            test_reference["test_date"]
        ),
        errors="coerce",
    )

    actual_date = pd.to_datetime(
        attempts["test_date"],
        errors="coerce",
    )

    check_mask(
        report,
        "attempts",
        attempts,
        actual_date.ne(expected_date)
        | actual_date.isna()
        | expected_date.isna(),
        "attempt_date_mismatch",
        "Attempt date differs from test date.",
        ["test_id", "test_date"],
    )


# ==================================================
# SUBJECT VALIDATION
# ==================================================

def validate_subjects(
    dataframe: pd.DataFrame,
    dataset_name: str,
    report: ValidationReport,
) -> None:
    """Verify subject membership for each exam track."""

    valid = pd.Series(
        False,
        index=dataframe.index,
    )

    for track, subjects in (
        EXPECTED_SUBJECTS_BY_TRACK.items()
    ):
        valid |= (
            dataframe["exam_track"].eq(track)
            & dataframe["subject"].isin(subjects)
        ).fillna(False)

    check_mask(
        report,
        dataset_name,
        dataframe,
        ~valid,
        "invalid_subject_for_track",
        "Subject is not valid for the exam track.",
        ["exam_track", "subject"],
    )


# ==================================================
# RESPONSE AND FLAG VALIDATION
# ==================================================

def normalize_binary_flag(
    series: pd.Series,
) -> pd.Series:
    """Convert valid Boolean representations to 0 or 1."""

    mapping = {
        "true": 1,
        "false": 0,
        "1": 1,
        "0": 0,
        "1.0": 1,
        "0.0": 0,
    }

    return (
        series.astype("string")
        .str.strip()
        .str.lower()
        .map(mapping)
    )


def derive_response_status(
    attempts: pd.DataFrame,
) -> pd.Series:
    """Derive status from selected and recorded correct options."""

    selected = attempts["selected_option"]
    correct = attempts["correct_option"]

    skipped = missing_mask(selected)

    correct_answer = (
        selected.eq(correct)
        .fillna(False)
    )

    return pd.Series(
        np.select(
            [
                skipped.to_numpy(dtype=bool),
                correct_answer.to_numpy(dtype=bool),
            ],
            ["skipped", "correct"],
            default="incorrect",
        ),
        index=attempts.index,
        dtype="string",
    )


def validate_responses(
    attempts: pd.DataFrame,
    report: ValidationReport,
) -> None:
    """Validate response options, statuses and flags."""

    selected = attempts["selected_option"]
    correct = attempts["correct_option"]
    status = attempts["response_status"]

    check_mask(
        report,
        "attempts",
        attempts,
        ~status.isin(RESPONSE_STATUSES),
        "invalid_response_status",
        "Unexpected response status.",
        ["test_id", "question_order", "response_status"],
    )

    check_mask(
        report,
        "attempts",
        attempts,
        ~correct.isin(VALID_OPTIONS),
        "invalid_correct_option",
        "Correct option must be A, B, C or D.",
        ["test_id", "question_order", "correct_option"],
    )

    invalid_selected = (
        ~missing_mask(selected)
        & ~selected.isin(VALID_OPTIONS)
    )

    check_mask(
        report,
        "attempts",
        attempts,
        invalid_selected,
        "invalid_selected_option",
        "Selected option must be A, B, C, D or missing.",
        ["test_id", "question_order", "selected_option"],
    )

    derived_status = derive_response_status(
        attempts
    )

    check_mask(
        report,
        "attempts",
        attempts,
        status.ne(derived_status),
        "response_status_mismatch",
        "Response status disagrees with recorded options.",
        [
            "test_id",
            "question_order",
            "selected_option",
            "correct_option",
            "response_status",
        ],
    )

    for column, expected_status in (
        ("is_correct", "correct"),
        ("is_skipped", "skipped"),
    ):

        actual_flag = normalize_binary_flag(
            attempts[column]
        )

        expected_flag = (
            derived_status.eq(expected_status)
            .astype(int)
        )

        invalid = (
            actual_flag.isna()
            | actual_flag.ne(expected_flag)
        )

        check_mask(
            report,
            "attempts",
            attempts,
            invalid,
            f"{column}_mismatch",
            f"{column} disagrees with derived response status.",
            [
                "test_id",
                "question_order",
                column,
                "response_status",
            ],
        )

    # Conditional missing-value validation.

    missing_selected = missing_mask(selected)

    check_mask(
        report,
        "attempts",
        attempts,
        missing_selected.ne(status.eq("skipped")),
        "selected_option_missing_mismatch",
        "Only skipped responses may lack a selected option.",
        [
            "test_id",
            "question_order",
            "selected_option",
            "response_status",
        ],
    )


# ==================================================
# SCORING VALIDATION
# ==================================================

def calculate_expected_marks(
    attempts: pd.DataFrame,
) -> pd.Series:
    """Recalculate marks from recorded response options."""

    derived_status = derive_response_status(
        attempts
    )

    return derived_status.map(
        {
            "correct": CORRECT_MARKS,
            "incorrect": INCORRECT_MARKS,
            "skipped": SKIPPED_MARKS,
        }
    )


def validate_scoring(
    datasets: DatasetBundle,
    report: ValidationReport,
) -> None:
    """Validate scoring rules and awarded marks."""

    attempts = datasets.attempts
    questions = datasets.questions

    for name, dataframe in (
        ("attempts", attempts),
        ("questions", questions),
    ):

        max_marks = pd.to_numeric(
            dataframe["max_marks"],
            errors="coerce",
        )

        check_mask(
            report,
            name,
            dataframe,
            max_marks.ne(CORRECT_MARKS),
            "invalid_max_marks",
            "Maximum marks disagree with scoring rules.",
            ["max_marks"],
        )

    negative_marks = pd.to_numeric(
        questions["negative_marks"],
        errors="coerce",
    )

    check_mask(
        report,
        "questions",
        questions,
        negative_marks.ne(abs(INCORRECT_MARKS)),
        "invalid_negative_marks",
        "Penalty magnitude disagrees with scoring rules.",
        ["question_id", "negative_marks"],
    )

    check_mask(
        report,
        "questions",
        questions,
        ~questions["correct_option"].isin(VALID_OPTIONS),
        "invalid_question_answer",
        "Question answer key contains an invalid option.",
        ["question_id", "correct_option"],
    )

    expected = calculate_expected_marks(
        attempts
    )

    actual = pd.to_numeric(
        attempts["marks_awarded"],
        errors="coerce",
    )

    invalid = (
        actual.isna()
        | actual.ne(expected)
    )

    check_mask(
        report,
        "attempts",
        attempts,
        invalid,
        "marks_mismatch",
        "Awarded marks disagree with recorded answer options.",
        [
            "test_id",
            "question_order",
            "response_status",
            "marks_awarded",
        ],
    )


# ==================================================
# TIMING VALIDATION
# ==================================================

def validate_timing(
    datasets: DatasetBundle,
    report: ValidationReport,
) -> None:
    """Validate response times and expected-time references."""

    attempts = datasets.attempts

    times = pd.to_numeric(
        attempts["time_taken_seconds"],
        errors="coerce",
    )

    invalid = (
        times.isna()
        | ~np.isfinite(times)
        | times.lt(0)
    )

    check_mask(
        report,
        "attempts",
        attempts,
        invalid,
        "invalid_response_time",
        "Response time must be finite and non-negative.",
        ["test_id", "question_order", "time_taken_seconds"],
    )

    report.record_check()

    try:
        lookup = build_expected_time_lookup(
            datasets.questions
        )

    except RelationshipError as exc:
        add_issue(
            report,
            "questions",
            "invalid_expected_time_lookup",
            Severity.CRITICAL,
            str(exc),
            columns=[
                "difficulty",
                "expected_time_seconds",
            ],
        )

        return

    if lookup != REFERENCE_EXPECTED_TIME_SECONDS:
        add_issue(
            report,
            "questions",
            "expected_time_reference_changed",
            Severity.WARNING,
            f"Observed timing reference: {lookup}.",
        )


# ==================================================
# TEST STRUCTURE VALIDATION
# ==================================================

def validate_test_structure(
    datasets: DatasetBundle,
    report: ValidationReport,
) -> None:
    """Validate test sizes and question ordering."""

    tests = datasets.tests
    attempts = datasets.attempts

    expected_counts = pd.to_numeric(
        tests["questions_in_test"],
        errors="coerce",
    )

    check_mask(
        report,
        "tests",
        tests,
        expected_counts.isna()
        | expected_counts.le(0),
        "invalid_test_size",
        "Expected question count must be positive.",
        ["test_id", "questions_in_test"],
    )

    actual_counts = attempts.groupby(
        "test_id"
    ).size()

    observed = tests["test_id"].map(
        actual_counts
    ).fillna(0)

    check_mask(
        report,
        "tests",
        tests,
        observed.ne(expected_counts),
        "test_question_count_mismatch",
        "Observed attempt count differs from test size.",
        ["test_id", "questions_in_test"],
    )

    reference = tests.set_index(
        "test_id"
    )["questions_in_test"]

    maximum_order = pd.to_numeric(
        attempts["test_id"].map(reference),
        errors="coerce",
    )

    order = pd.to_numeric(
        attempts["question_order"],
        errors="coerce",
    )

    invalid_order = (
        order.isna()
        | maximum_order.isna()
        | order.lt(1)
        | order.gt(maximum_order)
        | order.mod(1).ne(0)
    )

    check_mask(
        report,
        "attempts",
        attempts,
        invalid_order,
        "invalid_question_order",
        "Question order is outside its valid test range.",
        ["test_id", "question_order"],
    )

    # Test numbers must identify chronological sessions.

    test_number = pd.to_numeric(
        tests["test_number"],
        errors="coerce",
    )

    check_mask(
        report,
        "tests",
        tests,
        test_number.isna()
        | test_number.lt(1)
        | test_number.mod(1).ne(0),
        "invalid_test_number",
        "Test number must be a positive integer.",
        ["student_id", "test_number"],
    )

    normalized = tests.assign(
        normalized_test_number=test_number
    )

    duplicate_sessions = normalized.duplicated(
        subset=[
            "student_id",
            "normalized_test_number",
        ],
        keep=False,
    )

    check_mask(
        report,
        "tests",
        tests,
        duplicate_sessions,
        "duplicate_student_test_number",
        "Student has repeated test numbers.",
        ["student_id", "test_number"],
    )

    # Detect dates that go backwards in test-number order.

    ordered = tests.assign(
        normalized_test_number=test_number,
        normalized_date=pd.to_datetime(
            tests["test_date"],
            errors="coerce",
        ),
    ).sort_values(
        ["student_id", "normalized_test_number"]
    )

    previous_date = ordered.groupby(
        "student_id"
    )["normalized_date"].shift()

    backwards = ordered["normalized_date"].lt(
        previous_date
    )

    check_mask(
        report,
        "tests",
        ordered,
        backwards,
        "test_chronology_mismatch",
        "Test dates go backwards in test-number order.",
        ["student_id", "test_number", "test_date"],
    )


# ==================================================
# QUESTION RELATIONSHIP RISK
# ==================================================

def validate_question_join_risk(
    datasets: DatasetBundle,
    report: ValidationReport,
) -> None:
    """Document unsafe question-level join cardinality."""

    report.record_check()

    estimated_rows = estimate_join_size(
        datasets.attempts,
        datasets.questions,
        "question_id",
    )

    original_rows = len(datasets.attempts)

    if estimated_rows > original_rows:

        multiplier = (
            estimated_rows / original_rows
            if original_rows
            else 0
        )

        add_issue(
            report,
            "questions",
            "unsafe_question_join",
            Severity.ERROR,
            (
                f"Direct question-ID join would produce "
                f"{estimated_rows:,} rows from "
                f"{original_rows:,} attempts "
                f"({multiplier:.2f}x multiplication). "
                "Question identity cannot be established "
                "using this join."
            ),
            affected_rows=original_rows,
            columns=["question_id"],
        )


# ==================================================
# SEMANTIC VALIDATION ENTRY POINT
# ==================================================

def validate_semantics(
    datasets: DatasetBundle,
    report: ValidationReport,
) -> ValidationReport:
    """Execute semantic checks after schema validation."""

    if report.has_critical:

        add_issue(
            report,
            "all",
            "semantic_checks_skipped",
            Severity.INFO,
            "Semantic validation skipped because "
            "critical schema issues exist.",
        )

        return report

    validate_foreign_keys(datasets, report)

    validate_context(datasets, report)

    validate_subjects(
        datasets.attempts,
        "attempts",
        report,
    )

    validate_subjects(
        datasets.questions,
        "questions",
        report,
    )

    validate_responses(
        datasets.attempts,
        report,
    )

    validate_scoring(datasets, report)

    validate_timing(datasets, report)

    validate_test_structure(datasets, report)

    validate_question_join_risk(
        datasets,
        report,
    )

    report.semantic_validation_completed = True
    return report
