
import pytest
from pydantic import ValidationError

from app.models.consistency_report import (
    ConsistencyCategory,
    ConsistencySeverity,
    ValidationSource,
    ConsistencyIssue,
    ConsistencyReport,
)


def create_issue(severity=ConsistencySeverity.WARNING):
    return ConsistencyIssue(
        category=ConsistencyCategory.WORLD,
        severity=severity,
        source=ValidationSource.AI_ASSISTED,
        description="Technology conflicts with the setting.",
        evidence="Sarah checked her smartphone.",
        suggested_fix="Use a period-appropriate notebook.",
    )


def test_create_consistency_issue():
    issue = create_issue()

    assert issue.category == ConsistencyCategory.WORLD
    assert issue.severity == ConsistencySeverity.WARNING
    assert issue.source == ValidationSource.AI_ASSISTED


def test_empty_report():
    report = ConsistencyReport()

    assert report.issue_count == 0
    assert report.warning_count == 0
    assert report.error_count == 0
    assert report.has_errors is False


def test_report_with_warning():
    report = ConsistencyReport(
        issues=[create_issue()]
    )

    assert report.issue_count == 1
    assert report.warning_count == 1
    assert report.has_errors is False


def test_report_with_error():
    report = ConsistencyReport(
        issues=[
            create_issue(ConsistencySeverity.ERROR)
        ]
    )

    assert report.error_count == 1
    assert report.has_errors is True


def test_report_with_multiple_issues():
    report = ConsistencyReport(
        issues=[
            create_issue(ConsistencySeverity.INFO),
            create_issue(ConsistencySeverity.WARNING),
            create_issue(ConsistencySeverity.ERROR),
        ]
    )

    assert report.issue_count == 3
    assert report.warning_count == 1
    assert report.error_count == 1


def test_reject_empty_description():
    data = create_issue().model_dump()
    data["description"] = "   "

    with pytest.raises(ValidationError):
        ConsistencyIssue(**data)


def test_reject_invalid_category():
    data = create_issue().model_dump()
    data["category"] = "invalid_category"

    with pytest.raises(ValidationError):
        ConsistencyIssue(**data)


def test_reject_invalid_severity():
    data = create_issue().model_dump()
    data["severity"] = "critical"

    with pytest.raises(ValidationError):
        ConsistencyIssue(**data)


def test_reject_invalid_source():
    data = create_issue().model_dump()
    data["source"] = "unknown"

    with pytest.raises(ValidationError):
        ConsistencyIssue(**data)


def test_assessment_not_completed():
    report = ConsistencyReport()

    assert report.assessment_complete is False


def test_assessment_partially_completed():
    report = ConsistencyReport(
        completed_checks=[
            ValidationSource.RULE_BASED
        ]
    )

    assert report.assessment_complete is False


def test_assessment_fully_completed():
    report = ConsistencyReport(
        completed_checks=[
            ValidationSource.RULE_BASED,
            ValidationSource.AI_ASSISTED,
        ]
    )

    assert report.assessment_complete is True


def test_report_serialisation():
    report = ConsistencyReport(
        issues=[create_issue()]
    )

    data = report.model_dump(mode="json")

    assert data["issues"][0]["category"] == "world"
    assert data["issues"][0]["severity"] == "warning"
    assert data["issues"][0]["source"] == "ai_assisted"
