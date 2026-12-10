"""Structured study plan output models."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class StudySession:

    day: int
    session_number: int

    subject: str
    chapter: str
    topic: str

    priority_rank: int | None

    activity_type: str
    duration_minutes: int

    break_after_minutes: int

    instructions: str
    expected_outcome: str


@dataclass(frozen=True)
class StudyPlan:

    student_id: str
    through_test_number: int

    horizon_hours: int

    daily_study_minutes: int
    total_study_minutes: int
    total_break_minutes: int

    sessions: tuple[StudySession, ...]

    status: str
    objectives: tuple[str, ...]
    limitations: tuple[str, ...]

    engine_version: str

    def to_dict(self) -> dict:
        return asdict(self)