
"""Independent evidence scoring rules for Error DNA."""

import pandas as pd

from src.intelligence.error_dna_config import (
    DEFAULT_ERROR_DNA_CONFIG,
    ErrorDNAConfig,
)

from src.intelligence.error_dna_models import (
    EvidenceSignal,
    ErrorHypothesis,
)


def native_value(value):

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


def supported(row: pd.Series, column: str) -> bool:

    value = row[column]

    return bool(value) if pd.notna(value) else False


def make_signal(
    row: pd.Series,
    name: str,
    evidence_column: str,
    observed_column: str,
    threshold: str,
    weight: float,
    explanation: str,
) -> EvidenceSignal:

    return EvidenceSignal(
        name=name,
        observed_value=native_value(
            row[observed_column]
        ),
        threshold=threshold,
        supported=supported(
            row,
            evidence_column,
        ),
        weight=weight,
        explanation=explanation,
    )


def build_hypothesis(
    category: str,
    eligible: bool,
    signals: tuple[EvidenceSignal, ...],
    explanation: str,
) -> ErrorHypothesis:

    score = sum(
        signal.weight
        for signal in signals
        if signal.supported
    )

    return ErrorHypothesis(
        category=category,
        score=round(score, 6) if eligible else 0.0,
        eligible=eligible,
        signals=signals,
        explanation=explanation,
    )


def conceptual_gap_rule(
    row: pd.Series,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> ErrorHypothesis:

    eligible = (
        row["response_status"] == "incorrect"
        and supported(row, "evidence_history_sufficient")
        and supported(row, "evidence_weak_topic")
        and supported(row, "evidence_repeated_errors")
    )

    signals = (

        make_signal(
            row,
            "weak_topic_accuracy",
            "evidence_weak_topic",
            "prior_topic_accuracy",
            f"<= {config.weak_topic_accuracy:.0%}",
            0.35,
            "Historical topic accuracy is weak.",
        ),

        make_signal(
            row,
            "repeated_topic_errors",
            "evidence_repeated_errors",
            "prior_topic_incorrect",
            f">= {config.minimum_prior_incorrect}",
            0.30,
            "Multiple incorrect responses occurred "
            "in earlier assessments.",
        ),

        make_signal(
            row,
            "unusually_slow_response",
            "evidence_unusually_slow",
            "time_ratio",
            f">= {config.unusually_slow_ratio}",
            0.20,
            "The response took substantially longer "
            "than the difficulty reference.",
        ),

        make_signal(
            row,
            "non_hard_question",
            "evidence_non_hard_question",
            "difficulty",
            "easy or medium",
            0.15,
            "Difficulty alone is less likely to explain "
            "the repeated performance problem.",
        ),
    )

    return build_hypothesis(
        "conceptual_gap",
        eligible,
        signals,
        "Repeated weak historical topic performance "
        "supports a possible conceptual learning gap.",
    )


def procedural_slip_rule(
    row: pd.Series,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> ErrorHypothesis:

    eligible = (
        row["response_status"] == "incorrect"
        and supported(row, "evidence_strong_topic")
        and supported(row, "evidence_normal_time")
    )

    signals = (

        make_signal(
            row,
            "strong_topic_accuracy",
            "evidence_strong_topic",
            "prior_topic_accuracy",
            f">= {config.strong_topic_accuracy:.0%}",
            0.35,
            "Earlier topic performance was strong.",
        ),

        make_signal(
            row,
            "normal_response_time",
            "evidence_normal_time",
            "time_ratio",
            (
                f"{config.normal_time_lower_ratio}"
                f" to {config.normal_time_upper_ratio}"
            ),
            0.30,
            "Response timing was within the normal range.",
        ),

        make_signal(
            row,
            "strong_chapter_accuracy",
            "evidence_strong_chapter",
            "prior_chapter_accuracy",
            f">= {config.minimum_chapter_accuracy:.0%}",
            0.20,
            "Historical chapter performance was strong.",
        ),

        make_signal(
            row,
            "non_hard_question",
            "evidence_non_hard_question",
            "difficulty",
            "easy or medium",
            0.15,
            "The question was not classified as hard.",
        ),
    )

    return build_hypothesis(
        "procedural_slip",
        eligible,
        signals,
        "An incorrect response despite strong prior "
        "performance and normal timing may indicate "
        "an execution or procedural slip.",
    )


def time_pressure_rule(
    row: pd.Series,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> ErrorHypothesis:

    eligible = (
        supported(row, "evidence_is_error")
        and supported(row, "evidence_late_position")
        and supported(
            row,
            "evidence_elevated_cumulative_time",
        )
    )

    rushed_or_skipped = (
        supported(row, "evidence_unusually_fast")
        or row["response_status"] == "skipped"
    )

    signals = (

        make_signal(
            row,
            "late_assessment_position",
            "evidence_late_position",
            "position_fraction",
            f"> {config.late_position_threshold:.2f}",
            0.30,
            "The question appeared late in the assessment.",
        ),

        make_signal(
            row,
            "elevated_cumulative_time",
            "evidence_elevated_cumulative_time",
            "cumulative_time_ratio",
            f">= {config.elevated_cumulative_time_ratio}",
            0.35,
            "Cumulative recorded time exceeded "
            "the cumulative reference expectation.",
        ),

        EvidenceSignal(
            name="rushed_or_skipped",
            observed_value=(
                "skipped"
                if row["response_status"] == "skipped"
                else native_value(row["time_ratio"])
            ),
            threshold=(
                "skipped or time ratio <= "
                f"{config.unusually_fast_ratio}"
            ),
            supported=rushed_or_skipped,
            weight=0.20,
            explanation=(
                "The response was unusually fast "
                "or the question was skipped."
            ),
        ),

        make_signal(
            row,
            "strong_topic_accuracy",
            "evidence_strong_topic",
            "prior_topic_accuracy",
            f">= {config.strong_topic_accuracy:.0%}",
            0.15,
            "Earlier performance suggests familiarity "
            "with the topic.",
        ),
    )

    return build_hypothesis(
        "time_pressure",
        eligible,
        signals,
        "Late assessment position and elevated cumulative "
        "timing support a possible time-management issue. "
        "Actual remaining examination time is unknown.",
    )


def careless_misread_rule(
    row: pd.Series,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> ErrorHypothesis:

    eligible = (
        row["response_status"] == "incorrect"
        and supported(row, "evidence_strong_topic")
        and supported(row, "evidence_unusually_fast")
        and supported(row, "evidence_non_hard_question")
    )

    signals = (

        make_signal(
            row,
            "unusually_fast_response",
            "evidence_unusually_fast",
            "time_ratio",
            f"<= {config.unusually_fast_ratio}",
            0.35,
            "The response was substantially faster "
            "than the expected difficulty-adjusted time.",
        ),

        make_signal(
            row,
            "strong_topic_accuracy",
            "evidence_strong_topic",
            "prior_topic_accuracy",
            f">= {config.strong_topic_accuracy:.0%}",
            0.30,
            "Historical topic performance was strong.",
        ),

        make_signal(
            row,
            "easy_question",
            "evidence_easy_question",
            "difficulty",
            "easy",
            0.20,
            "The question was classified as easy.",
        ),

        make_signal(
            row,
            "strong_chapter_accuracy",
            "evidence_strong_chapter",
            "prior_chapter_accuracy",
            f">= {config.minimum_chapter_accuracy:.0%}",
            0.15,
            "Historical chapter performance was strong.",
        ),
    )

    return build_hypothesis(
        "careless_misread",
        eligible,
        signals,
        "An unusually fast incorrect response on familiar "
        "material supports possible rushing or misreading. "
        "Guessing and other causes remain possible.",
    )


ERROR_RULES = (
    conceptual_gap_rule,
    procedural_slip_rule,
    time_pressure_rule,
    careless_misread_rule,
)


def evaluate_error_hypotheses(
    row: pd.Series,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> tuple[ErrorHypothesis, ...]:

    if row["response_status"] == "correct":
        return ()

    return tuple(
        rule(row, config)
        for rule in ERROR_RULES
    )


def rank_hypotheses(
    hypotheses: tuple[ErrorHypothesis, ...],
) -> tuple[ErrorHypothesis, ...]:

    eligible = [
        hypothesis
        for hypothesis in hypotheses
        if hypothesis.eligible
    ]

    return tuple(
        sorted(
            eligible,
            key=lambda hypothesis: (
                -hypothesis.score,
                hypothesis.category,
            ),
        )
    )
