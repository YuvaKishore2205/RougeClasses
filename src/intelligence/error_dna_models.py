
"""Structured models for Error DNA intelligence."""

from dataclasses import asdict, dataclass
import math

from src.intelligence.error_dna_config import (
    ERROR_CATEGORIES,
    SUPPORTED_ERROR_CATEGORIES,
)


class ErrorDNAError(ValueError):
    """Base exception for Error DNA analysis."""


class EvidenceValidationError(ErrorDNAError):
    """Invalid or inconsistent evidence."""


@dataclass(frozen=True)
class EvidenceSignal:

    name: str

    observed_value: float | int | str | bool | None

    threshold: str

    supported: bool

    weight: float

    explanation: str

    def __post_init__(self):

        if not math.isfinite(self.weight):
            raise ValueError("Non-finite evidence weight.")

        if not 0 <= self.weight <= 1:
            raise ValueError("Invalid evidence weight.")

    def to_dict(self) -> dict:

        return asdict(self)


@dataclass(frozen=True)
class ErrorHypothesis:

    category: str

    score: float

    eligible: bool

    signals: tuple[EvidenceSignal, ...]

    explanation: str

    def __post_init__(self):

        if self.category not in SUPPORTED_ERROR_CATEGORIES:
            raise ValueError("Unsupported hypothesis category.")

        if (
            not math.isfinite(self.score)
            or not 0 <= self.score <= 1
        ):
            raise ValueError("Invalid hypothesis score.")

    @property
    def supporting_signals(self) -> tuple[EvidenceSignal, ...]:

        return tuple(
            signal
            for signal in self.signals
            if signal.supported
        )

    @property
    def missing_signals(self) -> tuple[EvidenceSignal, ...]:

        return tuple(
            signal
            for signal in self.signals
            if not signal.supported
        )

    def to_dict(self) -> dict:

        return asdict(self)


@dataclass(frozen=True)
class ErrorDNAResult:

    attempt_uid: str

    response_status: str

    primary_category: str

    confidence_score: float | None

    confidence_level: str

    evidence_status: str

    explanation: str

    alternative_category: str | None = None

    alternative_score: float | None = None

    hypotheses: tuple[ErrorHypothesis, ...] = ()

    def __post_init__(self):

        allowed = (
            *ERROR_CATEGORIES,
            "not_applicable",
        )

        if self.primary_category not in allowed:
            raise ValueError("Invalid Error DNA category.")

        if self.confidence_score is not None:

            if (
                not math.isfinite(self.confidence_score)
                or not 0 <= self.confidence_score <= 1
            ):
                raise ValueError("Invalid confidence score.")

    def to_dict(self) -> dict:

        return asdict(self)
