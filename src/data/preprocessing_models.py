
"""Result models for the preprocessing pipeline."""

from dataclasses import dataclass, field
from datetime import datetime, timezone

import pandas as pd

from src.data.preprocessing_config import (
    FEATURE_SCHEMA_VERSION,
    PREPROCESSING_VERSION,
)


class PreprocessingError(Exception):
    """Base exception for preprocessing failures."""


class DataEligibilityError(PreprocessingError):
    """Raised when source data is not eligible."""


class FeatureContractError(PreprocessingError):
    """Raised when an output contract is violated."""


class RecordPreservationError(PreprocessingError):
    """Raised when attempt records are lost or duplicated."""


@dataclass
class PreprocessingWarning:
    """Non-blocking preprocessing limitation."""

    code: str

    message: str

    affected_rows: int = 0


@dataclass
class PreprocessingStage:
    """Execution metadata for one preprocessing stage."""

    name: str

    input_rows: int

    output_rows: int

    input_columns: int

    output_columns: int

    duration_seconds: float = 0.0

    status: str = "COMPLETED"

    def to_dict(self) -> dict:

        return {
            "name": self.name,
            "input_rows": self.input_rows,
            "output_rows": self.output_rows,
            "input_columns": self.input_columns,
            "output_columns": self.output_columns,
            "duration_seconds": self.duration_seconds,
            "status": self.status,
        }


@dataclass
class PreprocessingResult:
    """Enriched assessment data and execution metadata."""

    dataframe: pd.DataFrame

    original_row_count: int

    stages: list[PreprocessingStage] = field(
        default_factory=list
    )

    warnings: list[PreprocessingWarning] = field(
        default_factory=list
    )

    source_fingerprints: dict[str, str] = field(
        default_factory=dict
    )

    generated_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    preprocessing_version: str = PREPROCESSING_VERSION

    feature_schema_version: str = FEATURE_SCHEMA_VERSION

    @property
    def row_count(self) -> int:

        return len(self.dataframe)

    @property
    def column_count(self) -> int:

        return len(self.dataframe.columns)

    @property
    def records_preserved(self) -> bool:

        return (
            self.row_count
            == self.original_row_count
        )

    def summary(self) -> dict:
        """Return serializable preprocessing metadata."""

        return {
            "generated_at": self.generated_at,

            "preprocessing_version":
                self.preprocessing_version,

            "feature_schema_version":
                self.feature_schema_version,

            "original_rows":
                self.original_row_count,

            "output_rows":
                self.row_count,

            "output_columns":
                self.column_count,

            "records_preserved":
                self.records_preserved,

            "source_fingerprints":
                self.source_fingerprints,

            "stages": [
                stage.to_dict()
                for stage in self.stages
            ],

            "warnings": [
                {
                    "code": warning.code,
                    "message": warning.message,
                    "affected_rows": warning.affected_rows,
                }
                for warning in self.warnings
            ],
        }
