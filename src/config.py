
"""Central configuration for RougeClasses Intelligence."""

from pathlib import Path


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

APP_NAME = "RougeClasses Intelligence"
APP_VERSION = "0.8.0"

RANDOM_SEED = 42


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

DOCS_DIR = PROJECT_ROOT / "docs"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

SAMPLE_OUTPUTS_DIR = PROJECT_ROOT / "sample_outputs"

STUDENT_REPORTS_DIR = SAMPLE_OUTPUTS_DIR / "student_reports"
BATCH_REPORTS_DIR = SAMPLE_OUTPUTS_DIR / "batch_reports"
EDA_CHARTS_DIR = SAMPLE_OUTPUTS_DIR / "eda_charts"
SCREENSHOTS_DIR = SAMPLE_OUTPUTS_DIR / "screenshots"


# ==================================================
# DATASET CONFIGURATION
# ==================================================

DATASET_FILES = {
    "students": RAW_DATA_DIR / "students.csv",
    "tests": RAW_DATA_DIR / "tests.csv",
    "questions": RAW_DATA_DIR / "questions.csv",
    "attempts": RAW_DATA_DIR / "attempts.csv",
}

CSV_ENCODING = "utf-8"

EXPECTED_DATASET_SHAPES = {
    "students": (50, 6),
    "tests": (250, 8),
    "questions": (360, 12),
    "attempts": (22500, 19),
}


# ==================================================
# ASSESSMENT CONFIGURATION
# ==================================================

EXAM_TRACKS = ("JEE", "NEET")

DIFFICULTY_LEVELS = (
    "easy",
    "medium",
    "hard",
)

RESPONSE_STATUSES = (
    "correct",
    "incorrect",
    "skipped",
)

BASELINE_LEVELS = (
    "foundation",
    "developing",
    "advanced",
)

EXPECTED_SUBJECTS_BY_TRACK = {
    "JEE": (
        "Physics",
        "Chemistry",
        "Mathematics",
    ),
    "NEET": (
        "Physics",
        "Chemistry",
        "Biology",
    ),
}


# ==================================================
# SCORING CONFIGURATION
# ==================================================

CORRECT_MARKS = 4
INCORRECT_MARKS = -1
SKIPPED_MARKS = 0


# ==================================================
# EXPECTED TIME CONFIGURATION
# ==================================================

# Reference values observed during Phase 0 inspection.
# These will be verified against questions.csv before
# being used by the intelligence engine.

REFERENCE_EXPECTED_TIME_SECONDS = {
    "easy": 45,
    "medium": 75,
    "hard": 110,
}


# ==================================================
# DATA VALIDATION CONFIGURATION
# ==================================================

ATTEMPT_COMPOSITE_KEY = (
    "test_id",
    "question_order",
)

VALIDATION_REPORT_PATH = (
    PROCESSED_DATA_DIR / "validation_report.json"
)

ENRICHED_ATTEMPTS_PATH = (
    PROCESSED_DATA_DIR / "enriched_attempts.csv"
)


# ==================================================
# DIRECTORY UTILITIES
# ==================================================

def ensure_output_directories() -> None:
    """Create directories required for generated outputs."""

    directories = (
        PROCESSED_DATA_DIR,
        STUDENT_REPORTS_DIR,
        BATCH_REPORTS_DIR,
        EDA_CHARTS_DIR,
        SCREENSHOTS_DIR,
    )

    for directory in directories:
        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

# Timing intelligence thresholds

FAST_TIME_RATIO_THRESHOLD = 1.0

UNUSUALLY_FAST_TIME_RATIO_THRESHOLD = 0.5

UNUSUALLY_SLOW_TIME_RATIO_THRESHOLD = 1.5


# Assessment position thresholds

EARLY_POSITION_THRESHOLD = 1 / 3

MIDDLE_POSITION_THRESHOLD = 2 / 3


# Timing methodology version

TIMING_FEATURE_VERSION = "1.0.0"

# Historical evidence thresholds

MIN_TOPIC_HISTORY_QUESTIONS = 5
MIN_TOPIC_HISTORY_TESTS = 2

HISTORICAL_FEATURE_VERSION = "1.0.0"

PREPROCESSING_REPORT_PATH = (
    PROCESSED_DATA_DIR / "preprocessing_report.json"
)

PROCESSED_DATA_SCHEMA_VERSION = "1.0.0"

EXPECTED_PROCESSED_COLUMNS = 54