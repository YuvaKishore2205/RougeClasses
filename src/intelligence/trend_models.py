
"""Data models for assessment trends."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class MetricTrend:

    metric: str

    observations: int

    first_value: float | None

    latest_value: float | None

    best_value: float | None

    worst_value: float | None

    mean_value: float | None

    absolute_change: float | None

    recent_change: float | None

    slope_per_test: float | None

    standard_deviation: float | None

    recent_mean: float | None

    previous_mean: float | None

    recent_mean_change: float | None

    direction: str

    consistency: str

    evidence_status: str

    def to_dict(self) -> dict:

        return asdict(self)
