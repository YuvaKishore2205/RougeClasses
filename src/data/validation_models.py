
"""Structured data quality validation results."""

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum


class Severity(str, Enum):
    """Severity levels for validation issues."""

    CRITICAL = "CRITICAL"
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


@dataclass
class ValidationIssue:
    """Represent an individual data quality issue."""

    dataset: str
    check_name: str
    severity: Severity
    message: str

    affected_rows: int = 0
    columns: list[str] = field(default_factory=list)
    examples: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert an issue into a serializable dictionary."""

        result = asdict(self)
        result["severity"] = self.severity.value

        return result


@dataclass
class ValidationReport:
    """Store the complete dataset validation report."""

    generated_at: str = field(
        default_factory=lambda: datetime.now(
            timezone.utc
        ).isoformat()
    )

    issues: list[ValidationIssue] = field(
        default_factory=list
    )

    dataset_shapes: dict = field(
        default_factory=dict
    )

    checks_executed: int = 0
    semantic_validation_completed: bool = False

    def add_issue(
        self,
        issue: ValidationIssue,
    ) -> None:
        """Add a validation issue."""

        self.issues.append(issue)

    def record_check(self) -> None:
        """Record an executed validation check."""

        self.checks_executed += 1

    def count_by_severity(
        self,
        severity: Severity,
    ) -> int:
        """Count issues matching a severity level."""

        return sum(
            issue.severity == severity
            for issue in self.issues
        )

    @property
    def has_critical(self) -> bool:
        """Check whether critical issues exist."""

        return (
            self.count_by_severity(
                Severity.CRITICAL
            ) > 0
        )

    @property
    def has_errors(self) -> bool:
        """Check whether blocking or error issues exist."""

        return (
            self.has_critical
            or self.count_by_severity(
                Severity.ERROR
            ) > 0
        )

    @property
    def status(self) -> str:
        """Return the overall validation status."""

        if self.has_critical:
            return "BLOCKED"

        if self.has_errors:
            return "FAILED"

        if self.count_by_severity(
            Severity.WARNING
        ) > 0:
            return "PASSED_WITH_WARNINGS"

        return "PASSED"


    @property
    def analytics_blockers(self) -> list[ValidationIssue]:
        """Return issues that block supported analytics."""

        tolerated_issues = {
            ("questions", "duplicate_primary_key"),
            ("attempts", "duplicate_primary_key"),
            ("questions", "unsafe_question_join"),
        }

        return [
            issue
            for issue in self.issues
            if issue.severity in (
                Severity.CRITICAL,
                Severity.ERROR,
            )
            and (
                issue.dataset,
                issue.check_name,
            ) not in tolerated_issues
        ]

    @property
    def can_proceed(self) -> bool:
        """Determine whether limited analytics may proceed."""

        incomplete_validation = any(
            issue.check_name == "semantic_checks_skipped"
            for issue in self.issues
        )

        return (
            self.semantic_validation_completed
            and not incomplete_validation
            and not self.analytics_blockers
        )

    @property
    def analytics_status(self) -> str:
        """Return analytical eligibility status."""

        if not self.can_proceed:
            return "BLOCKED"

        if self.has_errors:
            return "PROCEED_WITH_LIMITATIONS"

        return "READY"


    def summary(self) -> dict:
        """Return aggregated validation information."""

        return {
            "status": self.status,
            "checks_executed": self.checks_executed,
            "total_issues": len(self.issues),
            "critical": self.count_by_severity(
                Severity.CRITICAL
            ),
            "errors": self.count_by_severity(
                Severity.ERROR
            ),
            "warnings": self.count_by_severity(
                Severity.WARNING
            ),
            "info": self.count_by_severity(
                Severity.INFO
            ),
            "analytics_status": self.analytics_status,
            "can_proceed": self.can_proceed,
            "semantic_validation_completed": (
                self.semantic_validation_completed
            ),
            "analytics_blockers": len(self.analytics_blockers),
                    }

    def to_dict(self) -> dict:
        """Convert the complete report into a dictionary."""

        return {
            "generated_at": self.generated_at,
            "summary": self.summary(),
            "dataset_shapes": self.dataset_shapes,
            "issues": [
                issue.to_dict()
                for issue in self.issues
            ],
            "analytics_status": self.analytics_status,
            "can_proceed": self.can_proceed,
            "semantic_validation_completed": (
                self.semantic_validation_completed
            ),
            "analytics_blockers": len(self.analytics_blockers),
        }
