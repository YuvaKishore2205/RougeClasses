
"""Historical readiness trends and component analysis."""

import pandas as pd

from src.intelligence.performance import get_student_attempts

from src.intelligence.readiness import (
    calculate_student_readiness,
)

from src.intelligence.readiness_config import (
    DEFAULT_READINESS_CONFIG,
    ReadinessConfig,
)

from src.intelligence.readiness_models import ReadinessResult


def classify_readiness_change(
    change: float | None,
    config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
) -> str:

    if change is None:
        return "insufficient_evidence"

    threshold = config.meaningful_change_threshold

    if change >= threshold:
        return "improving"

    if change <= -threshold:
        return "declining"

    return "stable"


def build_readiness_history(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
) -> pd.DataFrame:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    records = []

    for number in sorted(
        attempts["test_number"].unique()
    ):

        result = calculate_student_readiness(
            attempts,
            student_id,
            int(number),
            config,
        )

        record = {
            "test_number": int(number),
            "readiness_score": result.readiness_score,
            "readiness_band": result.readiness_band,
            "evidence_status": result.evidence_status,
            "assessments_used": result.assessments_used,
            "total_questions": result.total_questions,
        }

        for component in result.components:

            record[component.name] = component.value

            record[
                f"{component.name}_contribution"
            ] = component.contribution

        records.append(record)

    return pd.DataFrame(records)


def summarize_readiness_trend(
    history: pd.DataFrame,
    config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
) -> dict:

    available = history.dropna(
        subset=["readiness_score"]
    ).sort_values("test_number")

    if available.empty:

        return {
            "available_scores": 0,
            "first_score": None,
            "latest_score": None,
            "overall_change": None,
            "recent_change": None,
            "trend": "insufficient_evidence",
        }

    first = float(
        available.iloc[0]["readiness_score"]
    )

    latest = float(
        available.iloc[-1]["readiness_score"]
    )

    overall_change = None
    recent_change = None

    if len(available) >= 2:

        overall_change = round(latest - first, 2)

        previous = float(
            available.iloc[-2]["readiness_score"]
        )

        recent_change = round(latest - previous, 2)

    return {
        "available_scores": len(available),
        "first_score": first,
        "latest_score": latest,
        "overall_change": overall_change,
        "recent_change": recent_change,
        "trend": classify_readiness_change(
            overall_change,
            config,
        ),
    }


def analyze_readiness_factors(
    result: ReadinessResult,
) -> pd.DataFrame:

    records = []

    for component in result.components:

        maximum = component.weight * 100

        gap = (
            maximum - component.contribution
            if component.contribution is not None
            else None
        )

        records.append({
            "component": component.name,
            "value": component.value,
            "weight": component.weight,
            "contribution": component.contribution,
            "maximum_contribution": maximum,
            "contribution_gap": gap,
            "explanation": component.explanation,
        })

    return pd.DataFrame(records).sort_values(
        "contribution_gap",
        ascending=False,
        na_position="last",
    ).reset_index(drop=True)


def analyze_component_changes(
    history: pd.DataFrame,
    config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
) -> pd.DataFrame:

    available = history.dropna(
        subset=["readiness_score"]
    ).sort_values("test_number")

    records = []

    for name in config.weights:

        column = f"{name}_contribution"

        first = None
        latest = None
        change = None

        if not available.empty:

            first = float(
                available.iloc[0][column]
            )

            latest = float(
                available.iloc[-1][column]
            )

        if len(available) >= 2:

            change = round(latest - first, 4)

        records.append({
            "component": name,
            "first_contribution": first,
            "latest_contribution": latest,
            "contribution_change": change,
        })

    return pd.DataFrame(records).sort_values(
        "contribution_change",
        ascending=False,
        na_position="last",
    ).reset_index(drop=True)


def student_readiness_analysis(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
) -> dict:

    current = calculate_student_readiness(
        dataframe,
        student_id,
        through_test_number,
        config,
    )

    history = build_readiness_history(
        dataframe,
        student_id,
        through_test_number,
        config,
    )

    return {
        "current": current,
        "history": history,
        "trend": summarize_readiness_trend(
            history,
            config,
        ),
        "factors": analyze_readiness_factors(current),
        "component_changes": analyze_component_changes(
            history,
            config,
        ),
        "limitations": [
            "Readiness windows overlap across assessments.",
            "Trend changes are descriptive, not causal.",
            "Assessment difficulty may vary.",
            "Contribution gaps are mathematical, not guaranteed gains.",
        ],
    }
