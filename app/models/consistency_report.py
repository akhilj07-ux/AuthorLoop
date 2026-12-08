
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ConsistencyCategory(str, Enum):
    CHARACTER = "character"
    WORLD = "world"
    TIMELINE = "timeline"
    KNOWLEDGE = "knowledge"
    PLOT = "plot"


class ConsistencySeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class ValidationSource(str, Enum):
    RULE_BASED = "rule_based"
    AI_ASSISTED = "ai_assisted"


class ConsistencyIssue(BaseModel):
    """An individual potential narrative inconsistency."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    category: ConsistencyCategory
    severity: ConsistencySeverity
    source: ValidationSource

    description: str = Field(min_length=1)
    evidence: str = Field(min_length=1)
    suggested_fix: str = Field(min_length=1)


class ConsistencyReport(BaseModel):
    """Structured assessment of a proposed narrative."""

    model_config = ConfigDict(extra="forbid")

    issues: list[ConsistencyIssue] = Field(
        default_factory=list
    )

    completed_checks: list[ValidationSource] = Field(
        default_factory=list
    )

    @property
    def issue_count(self) -> int:
        return len(self.issues)

    @property
    def warning_count(self) -> int:
        return sum(
            issue.severity == ConsistencySeverity.WARNING
            for issue in self.issues
        )

    @property
    def error_count(self) -> int:
        return sum(
            issue.severity == ConsistencySeverity.ERROR
            for issue in self.issues
        )

    @property
    def has_errors(self) -> bool:
        return self.error_count > 0

    @property
    def assessment_complete(self) -> bool:
        return all(
            source in self.completed_checks
            for source in ValidationSource
        )
