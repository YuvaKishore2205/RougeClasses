"""Structured learning recommendation models."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Recommendation:

    priority_rank: int
    subject: str
    chapter: str
    topic: str

    priority_score: float

    strategy: str
    title: str
    reason: str

    evidence: dict
    actions: tuple[str, ...]

    practice_questions: int
    suggested_minutes: int
    success_criteria: str

    faculty_review_required: bool

    def to_dict(self) -> dict:
        return asdict(self)