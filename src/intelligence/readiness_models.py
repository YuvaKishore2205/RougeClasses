
"""Structured readiness scoring results."""

from dataclasses import asdict, dataclass


class ReadinessError(ValueError):
    """Invalid readiness scoring input."""


@dataclass(frozen=True)
class ReadinessComponent:

    name: str
    value: float | None
    weight: float
    contribution: float | None
    numerator: float
    denominator: float
    explanation: str


@dataclass(frozen=True)
class ReadinessResult:

    student_id: str
    readiness_score: float | None
    readiness_band: str
    evidence_status: str

    assessments_used: tuple[int, ...]
    total_questions: int
    attempted_questions: int

    components: tuple[ReadinessComponent, ...]

    explanation: str
    limitations: tuple[str, ...]
    engine_version: str

    def to_dict(self) -> dict:

        return asdict(self)
