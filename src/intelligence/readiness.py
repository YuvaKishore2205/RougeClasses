
"""Explainable student readiness scoring engine."""

import pandas as pd

from src.intelligence.performance import (
    calculate_performance,
    get_student_attempts,
)

from src.intelligence.readiness_config import (
    DEFAULT_READINESS_CONFIG,
    READINESS_VERSION,
    ReadinessConfig,
)

from src.intelligence.readiness_models import (
    ReadinessComponent,
    ReadinessError,
    ReadinessResult,
)


READINESS_LIMITATIONS = (
    "Readiness is a heuristic diagnostic index.",
    "Weights and bands are not empirically calibrated.",
    "Score, accuracy and coverage are correlated indicators.",
    "Assessment difficulty may differ between tests.",
    "Timing efficiency does not directly measure confidence.",
    "The index does not predict examination rank or qualification.",
)


def readiness_band(
    score: float,
    config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
) -> str:

    if not 0 <= score <= 100:
        raise ReadinessError("Readiness score must be between 0 and 100.")

    if score >= config.strong_threshold:
        return "strong"

    if score >= config.progressing_threshold:
        return "progressing"

    if score >= config.developing_threshold:
        return "developing"

    return "foundation_support"


def select_recent_assessments(
    attempts: pd.DataFrame,
    recent_tests: int,
) -> pd.DataFrame:

    if recent_tests < 1:
        raise ReadinessError("Assessment window must be positive.")

    if "test_number" not in attempts.columns:
        raise ReadinessError("Missing test_number.")

    numbers = sorted(attempts["test_number"].unique())

    selected = numbers[-recent_tests:]

    return attempts.loc[
        attempts["test_number"].isin(selected)
    ].copy()


def build_component(
    name: str,
    numerator: float,
    denominator: float,
    weight: float,
    explanation: str,
    zero_when_undefined: bool = False,
) -> ReadinessComponent:

    if denominator < 0:
        raise ReadinessError("Negative denominator.")

    if denominator == 0:
        value = 0.0 if zero_when_undefined else None

    else:
        value = max(
            0.0,
            min(100.0, numerator / denominator * 100),
        )

    contribution = (
        value * weight
        if value is not None
        else None
    )

    return ReadinessComponent(
        name=name,
        value=value,
        weight=weight,
        contribution=contribution,
        numerator=float(numerator),
        denominator=float(denominator),
        explanation=explanation,
    )


def calculate_readiness_components(
    attempts: pd.DataFrame,
    config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
) -> tuple[ReadinessComponent, ...]:

    metrics = calculate_performance(attempts)

    correct = attempts.loc[
        attempts["is_correct"]
    ]

    valid_timing = correct.loc[
        correct["time_ratio"].notna()
    ]

    fast_correct = int(
        valid_timing["time_ratio"].le(
            config.fast_time_ratio_threshold
        ).sum()
    )

    return (

        build_component(
            "score_achievement",
            metrics.score,
            metrics.max_score,
            config.score_weight,
            "Marks achieved relative to maximum marks.",
        ),

        build_component(
            "accuracy",
            metrics.correct,
            metrics.attempted,
            config.accuracy_weight,
            "Correct answers among attempted questions.",
            zero_when_undefined=True,
        ),

        build_component(
            "attempt_coverage",
            metrics.attempted,
            metrics.total_questions,
            config.coverage_weight,
            "Questions attempted among all questions.",
        ),

        build_component(
            "timing_efficiency",
            fast_correct,
            len(valid_timing),
            config.timing_weight,
            "Correct answers within difficulty-adjusted expected time.",
            zero_when_undefined=(metrics.correct == 0),
        ),
    )


def calculate_student_readiness(
    dataframe: pd.DataFrame,
    student_id: str,
    through_test_number: int | None = None,
    config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
) -> ReadinessResult:

    attempts = get_student_attempts(
        dataframe,
        student_id,
        through_test_number,
    )

    recent = select_recent_assessments(
        attempts,
        config.recent_tests,
    )

    assessments = tuple(
        int(number)
        for number in sorted(
            recent["test_number"].unique()
        )
    )

    components = calculate_readiness_components(
        recent,
        config,
    )

    sufficient = (
        len(assessments) >= config.minimum_tests
        and len(recent) >= config.minimum_questions
    )

    missing_components = [
        component.name
        for component in components
        if component.value is None
        and component.weight > 0
    ]

    if not sufficient:

        score = None
        band = "insufficient_evidence"
        status = "insufficient_history"

        explanation = (
            "More assessment evidence is required "
            "before calculating readiness."
        )

    elif missing_components:

        score = None
        band = "insufficient_evidence"
        status = "missing_component_evidence"

        explanation = (
            "Unavailable components: "
            + ", ".join(missing_components)
        )

    else:

        score = round(
            sum(
                component.contribution or 0.0
                for component in components
            ),
            2,
        )

        band = readiness_band(score, config)
        status = "sufficient"

        explanation = (
            f"Readiness is based on {len(assessments)} "
            f"recent assessments containing {len(recent)} "
            f"questions. The weighted index is {score:.2f}/100."
        )

    return ReadinessResult(
        student_id=student_id,
        readiness_score=score,
        readiness_band=band,
        evidence_status=status,
        assessments_used=assessments,
        total_questions=len(recent),
        attempted_questions=int(
            recent["is_attempted"].sum()
        ),
        components=components,
        explanation=explanation,
        limitations=READINESS_LIMITATIONS,
        engine_version=READINESS_VERSION,
    )


class ReadinessEngine:

    version = READINESS_VERSION

    def __init__(
        self,
        config: ReadinessConfig = DEFAULT_READINESS_CONFIG,
    ):

        self.config = config

    def calculate(
        self,
        dataframe: pd.DataFrame,
        student_id: str,
        through_test_number: int | None = None,
    ) -> ReadinessResult:

        return calculate_student_readiness(
            dataframe,
            student_id,
            through_test_number,
            self.config,
        )
