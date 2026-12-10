
"""Explainable Error DNA classification engine."""

import json

import pandas as pd

from src.intelligence.error_dna_config import (
    DEFAULT_ERROR_DNA_CONFIG,
    ERROR_DNA_VERSION,
    ERROR_LABELS,
    ErrorDNAConfig,
)

from src.intelligence.error_dna_models import (
    ErrorDNAResult,
    ErrorHypothesis,
    ErrorDNAError,
)

from src.intelligence.error_evidence import (
    extract_error_evidence,
)

from src.intelligence.error_rules import (
    evaluate_error_hypotheses,
    rank_hypotheses,
)


CLASSIFICATION_COLUMNS = (
    "error_category",
    "error_label",
    "error_confidence_score",
    "error_confidence_level",
    "error_evidence_status",
    "error_explanation",
    "alternative_error_category",
    "alternative_error_score",
    "error_hypotheses_json",
)


def determine_confidence_level(
    score: float,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> str:

    if not 0 <= score <= 1:
        raise ErrorDNAError("Invalid evidence score.")

    if score >= config.high_confidence_threshold:
        return "high"

    if score >= config.moderate_confidence_threshold:
        return "moderate"

    if score >= config.minimum_hypothesis_score:
        return "low"

    return "insufficient"


def resolve_hypotheses(
    attempt_uid: str,
    response_status: str,
    hypotheses: tuple[ErrorHypothesis, ...],
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> ErrorDNAResult:

    if response_status not in (
        "correct", "incorrect", "skipped"
    ):
        raise ErrorDNAError("Invalid response status.")

    if response_status == "correct":

        return ErrorDNAResult(
            attempt_uid=attempt_uid,
            response_status=response_status,
            primary_category="not_applicable",
            confidence_score=None,
            confidence_level="not_applicable",
            evidence_status="not_applicable",
            explanation="The response was correct.",
        )

    ranked = rank_hypotheses(hypotheses)

    if not ranked:

        return ErrorDNAResult(
            attempt_uid=attempt_uid,
            response_status=response_status,
            primary_category="insufficient_evidence",
            confidence_score=None,
            confidence_level="insufficient",
            evidence_status="no_eligible_hypothesis",
            explanation=(
                "Available observations do not support "
                "a defensible error hypothesis."
            ),
            hypotheses=hypotheses,
        )

    best = ranked[0]

    alternative = (
        ranked[1] if len(ranked) > 1 else None
    )

    alternative_category = (
        alternative.category
        if alternative is not None
        else None
    )

    alternative_score = (
        alternative.score
        if alternative is not None
        else None
    )

    if best.score < config.minimum_hypothesis_score:

        return ErrorDNAResult(
            attempt_uid=attempt_uid,
            response_status=response_status,
            primary_category="insufficient_evidence",
            confidence_score=None,
            confidence_level="insufficient",
            evidence_status="below_score_threshold",
            explanation=(
                f"Strongest hypothesis scored "
                f"{best.score:.2f}, below the required "
                f"{config.minimum_hypothesis_score:.2f}."
            ),
            alternative_category=best.category,
            alternative_score=best.score,
            hypotheses=hypotheses,
        )

    if alternative is not None:

        margin = round(
            best.score - alternative.score,
            6,
        )

        if margin < config.minimum_winner_margin:

            return ErrorDNAResult(
                attempt_uid=attempt_uid,
                response_status=response_status,
                primary_category="insufficient_evidence",
                confidence_score=None,
                confidence_level="insufficient",
                evidence_status="competing_hypotheses",
                explanation=(
                    f"{ERROR_LABELS[best.category]} and "
                    f"{ERROR_LABELS[alternative.category]} "
                    f"have competing evidence scores "
                    f"({best.score:.2f} and "
                    f"{alternative.score:.2f})."
                ),
                alternative_category=best.category,
                alternative_score=best.score,
                hypotheses=hypotheses,
            )

    supporting_evidence = "; ".join(
        signal.explanation
        for signal in best.supporting_signals
    )

    return ErrorDNAResult(
        attempt_uid=attempt_uid,
        response_status=response_status,
        primary_category=best.category,
        confidence_score=best.score,
        confidence_level=determine_confidence_level(
            best.score,
            config,
        ),
        evidence_status="supported_hypothesis",
        explanation=(
            f"{best.explanation} "
            f"Supporting evidence: {supporting_evidence}"
        ),
        alternative_category=alternative_category,
        alternative_score=alternative_score,
        hypotheses=hypotheses,
    )


def classify_error(
    row: pd.Series,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> ErrorDNAResult:

    hypotheses = evaluate_error_hypotheses(
        row,
        config,
    )

    return resolve_hypotheses(
        attempt_uid=str(row["attempt_uid"]),
        response_status=str(row["response_status"]),
        hypotheses=hypotheses,
        config=config,
    )


def result_to_record(
    result: ErrorDNAResult,
) -> dict:

    return {
        "error_category": result.primary_category,

        "error_label": ERROR_LABELS[
            result.primary_category
        ],

        "error_confidence_score": (
            result.confidence_score
        ),

        "error_confidence_level": (
            result.confidence_level
        ),

        "error_evidence_status": (
            result.evidence_status
        ),

        "error_explanation": result.explanation,

        "alternative_error_category": (
            result.alternative_category
        ),

        "alternative_error_score": (
            result.alternative_score
        ),

        "error_hypotheses_json": json.dumps(
            [
                hypothesis.to_dict()
                for hypothesis in result.hypotheses
            ],
            allow_nan=False,
        ),
    }


def classify_error_dna(
    dataframe: pd.DataFrame,
    config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
) -> pd.DataFrame:

    existing = set(CLASSIFICATION_COLUMNS).intersection(
        dataframe.columns
    )

    if existing:
        raise ErrorDNAError(
            f"Classification columns already exist: "
            f"{sorted(existing)}"
        )

    evidence = extract_error_evidence(
        dataframe,
        config,
    )

    records = [
        result_to_record(
            classify_error(row, config)
        )
        for _, row in evidence.iterrows()
    ]

    classifications = pd.DataFrame(
        records,
        index=evidence.index,
        columns=CLASSIFICATION_COLUMNS,
    )

    numeric_columns = {
        "error_confidence_score",
        "alternative_error_score",
    }

    for column in CLASSIFICATION_COLUMNS:

        dtype = (
            "Float64"
            if column in numeric_columns
            else "string"
        )

        classifications[column] = (
            classifications[column].astype(dtype)
        )

    result = pd.concat(
        [evidence, classifications],
        axis=1,
    )

    if len(result) != len(dataframe):
        raise ErrorDNAError(
            "Classification changed record count."
        )

    if not result["attempt_uid"].is_unique:
        raise ErrorDNAError(
            "Classification duplicated attempt identities."
        )

    correct = result["response_status"].eq("correct")

    if not result["error_category"].eq(
        "not_applicable"
    ).eq(correct).all():

        raise ErrorDNAError(
            "Incorrect classification applicability."
        )

    pd.testing.assert_frame_equal(
        dataframe,
        result[list(dataframe.columns)],
    )

    return result


class ErrorDNAEngine:

    version = ERROR_DNA_VERSION

    def __init__(
        self,
        config: ErrorDNAConfig = DEFAULT_ERROR_DNA_CONFIG,
    ):

        self.config = config

    def classify(
        self,
        dataframe: pd.DataFrame,
    ) -> pd.DataFrame:

        return classify_error_dna(
            dataframe,
            self.config,
        )
