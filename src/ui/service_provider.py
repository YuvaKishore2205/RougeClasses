"""Cached service access for Streamlit pages."""

import streamlit as st

from src.config import (
    ENRICHED_ATTEMPTS_PATH,
    PREPROCESSING_REPORT_PATH,
    DATASET_FILES,
)

from src.data.profiler import calculate_sha256

from src.data.processed_store import (
    load_processed_attempts,
)

from src.services.intelligence_service import (
    StudentIntelligenceService,
)

from src.services.data_quality_service import (
    DataQualityService,
)

from src.intelligence.study_plan_config import (
    StudyPlanConfig,
)


def get_data_signature() -> tuple:

    paths = [
        ENRICHED_ATTEMPTS_PATH,
        PREPROCESSING_REPORT_PATH,
        *DATASET_FILES.values(),
    ]

    return tuple(
        (
            str(path),
            calculate_sha256(path)
            if path.is_file()
            else "missing",
        )
        for path in paths
    )


@st.cache_resource(show_spinner=False)
def get_student_service(
    data_signature: tuple,
) -> StudentIntelligenceService:

    return StudentIntelligenceService()


@st.cache_resource(show_spinner=False)
def get_quality_service() -> DataQualityService:

    return DataQualityService()


@st.cache_data(show_spinner=False, max_entries=4)
def get_processed_data(data_signature: tuple):

    return load_processed_attempts()


@st.cache_data(show_spinner=False, max_entries=64)
def get_student_report(
    data_signature: tuple,
    student_id: str,
    through_test_number: int | None,
    daily_study_minutes: int = 180,
):

    service = get_student_service(data_signature)

    config = StudyPlanConfig(
        daily_study_minutes=daily_study_minutes,
    )

    return service.generate_report(
        student_id=student_id,
        through_test_number=through_test_number,
        study_config=config,
    )


def clear_application_cache() -> None:

    st.cache_data.clear()
    st.cache_resource.clear()