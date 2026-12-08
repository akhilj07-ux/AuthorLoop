
import json

from unittest.mock import Mock

import pytest

from app.models.ai_response import AIResponse
from app.models.narrative_context import NarrativeContext

from app.models.consistency_report import (
    ConsistencyCategory,
    ConsistencySeverity,
    ValidationSource,
)

from app.services.gemini_service import GeminiService

from app.services.ai_consistency_service import (
    AIConsistencyService,
    ConsistencyAssessmentError,
)


NARRATIVE = (
    "Sarah checked her smartphone "
    "while Alex examined the envelope."
)


@pytest.fixture
def context():

    return NarrativeContext(
        story_id=1,
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
        author_instructions="Continue the investigation.",
    )


@pytest.fixture
def mock_ai():

    return Mock(spec=GeminiService)


@pytest.fixture
def service(mock_ai):

    return AIConsistencyService(
        ai_service=mock_ai
    )


def make_response(content):

    return AIResponse(
        provider="gemini",
        model="test-model",
        content=content,
        duration_seconds=0.1,
    )


def make_issue():

    return {
        "category": "world",
        "severity": "error",
        "description": (
            "Smartphones conflict with Victorian London."
        ),
        "evidence": "Sarah checked her smartphone",
        "suggested_fix": "Use a notebook instead.",
    }


def test_prompt_contains_context(service, context):

    prompt = service.build_prompt(
        context,
        NARRATIVE,
    )

    assert "The Hidden Letter" in prompt
    assert "Victorian London" in prompt
    assert NARRATIVE in prompt


def test_empty_assessment(service):

    report = service.parse_assessment(
        '{"issues": []}',
        NARRATIVE,
    )

    assert report.issue_count == 0
    assert report.has_errors is False


def test_valid_issue(service):

    report = service.parse_assessment(
        json.dumps({"issues": [make_issue()]}),
        NARRATIVE,
    )

    assert report.issue_count == 1
    assert report.has_errors is True

    issue = report.issues[0]

    assert issue.category == ConsistencyCategory.WORLD
    assert issue.severity == ConsistencySeverity.ERROR
    assert issue.source == ValidationSource.AI_ASSISTED


def test_markdown_wrapped_json(service):

    report = service.parse_assessment(
        '```json\n{"issues": []}\n```',
        NARRATIVE,
    )

    assert report.issue_count == 0


def test_invalid_json(service):

    with pytest.raises(ConsistencyAssessmentError):
        service.parse_assessment(
            "This is not JSON.",
            NARRATIVE,
        )


def test_missing_issues(service):

    with pytest.raises(ConsistencyAssessmentError):
        service.parse_assessment(
            "{}",
            NARRATIVE,
        )


def test_invalid_category(service):

    issue = make_issue()
    issue["category"] = "unknown"

    with pytest.raises(ConsistencyAssessmentError):
        service.parse_assessment(
            json.dumps({"issues": [issue]}),
            NARRATIVE,
        )


def test_fabricated_evidence(service):

    issue = make_issue()
    issue["evidence"] = "Alex drove a sports car."

    with pytest.raises(ConsistencyAssessmentError):
        service.parse_assessment(
            json.dumps({"issues": [issue]}),
            NARRATIVE,
        )


def test_ai_assessment(service, context, mock_ai):

    mock_ai.generate.return_value = make_response(
        json.dumps({"issues": [make_issue()]})
    )

    report = service.assess_narrative(
        context,
        NARRATIVE,
    )

    assert report.issue_count == 1
    assert report.has_errors is True

    mock_ai.generate.assert_called_once()


def test_empty_narrative(service, context, mock_ai):

    with pytest.raises(ValueError):
        service.assess_narrative(
            context,
            "   ",
        )

    mock_ai.generate.assert_not_called()


def test_oversized_narrative(service, context, mock_ai):

    with pytest.raises(ValueError):
        service.assess_narrative(
            context,
            "a" * 20001,
        )

    mock_ai.generate.assert_not_called()


def test_assessment_completion(service):

    report = service.parse_assessment(
        '{"issues": []}',
        NARRATIVE,
    )

    assert ValidationSource.AI_ASSISTED in (
        report.completed_checks
    )

    assert report.assessment_complete is False






def test_evidence_with_whitespace_differences(service):

    narrative = (
        "Sarah checked her\n"
        "    smartphone while Alex examined the envelope."
    )

    issue = make_issue()

    report = service.parse_assessment(
        json.dumps({"issues": [issue]}),
        narrative,
    )

    assert report.issue_count == 1
    assert report.has_errors is True
