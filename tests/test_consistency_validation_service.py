
import pytest

from app.models.character import Character
from app.models.story_world import StoryWorld
from app.models.narrative_event import NarrativeEvent
from app.models.knowledge_transfer import KnowledgeTransfer
from app.models.narrative_constraint import NarrativeConstraint

from app.models.consistency_report import (
    ConsistencyCategory,
    ConsistencySeverity,
    ValidationSource,
)

from app.services.consistency_validation_service import (
    ConsistencyValidationService,
)


@pytest.fixture
def world():

    story = StoryWorld(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    alex = Character(
        name="Alex",
        occupation="Detective",
        personality="Analytical and reserved",
        background="Former police investigator",
        motivation="Solve the mystery",
        secret="He knew the victim",
    )

    sarah = Character(
        name="Sarah",
        occupation="Journalist",
        personality="Resourceful and curious",
        background="Investigative reporter",
        motivation="Expose the truth",
        secret="She received a warning",
    )

    alex.learn_fact("The victim knew the minister")

    story.add_character(alex)
    story.add_character(sarah)

    return story


@pytest.fixture
def service():
    return ConsistencyValidationService()


def make_event(
    event_id=1,
    chapter=1,
    participants=None,
    transfers=None,
):

    return NarrativeEvent(
        event_id=event_id,
        chapter=chapter,
        description="Alex and Sarah investigate a clue.",
        participants=(
            participants
            if participants is not None
            else ["Alex", "Sarah"]
        ),
        knowledge_transfers=(
            transfers
            if transfers is not None
            else []
        ),
    )


def test_valid_event(world, service):

    report = service.validate_event(
        world,
        make_event(),
    )

    assert report.issue_count == 0
    assert report.has_errors is False


def test_unknown_character(world, service):

    event = make_event(
        participants=["Unknown Character"]
    )

    report = service.validate_event(world, event)

    assert report.has_errors is True
    assert report.issues[0].category == (
        ConsistencyCategory.CHARACTER
    )


def test_duplicate_event(world, service):

    event = make_event()

    world.process_event(event)

    report = service.validate_event(world, event)

    assert report.has_errors is True
    assert report.issues[0].category == (
        ConsistencyCategory.TIMELINE
    )


def test_out_of_order_chapter(world, service):

    world.process_event(
        make_event(event_id=1, chapter=3)
    )

    report = service.validate_event(
        world,
        make_event(event_id=2, chapter=1),
    )

    assert report.has_errors is True
    assert report.issues[0].category == (
        ConsistencyCategory.TIMELINE
    )


def test_invalid_knowledge_transfer(world, service):

    transfer = KnowledgeTransfer(
        source="Sarah",
        recipient="Alex",
        fact="The victim knew the minister",
    )

    report = service.validate_event(
        world,
        make_event(transfers=[transfer]),
    )

    assert report.has_errors is True
    assert report.issues[0].category == (
        ConsistencyCategory.KNOWLEDGE
    )


def test_premature_knowledge_revelation(world, service):

    world.add_constraint(
        NarrativeConstraint(
            character_name="Sarah",
            fact="The victim knew the minister",
            earliest_chapter=5,
        )
    )

    transfer = KnowledgeTransfer(
        source="Alex",
        recipient="Sarah",
        fact="The victim knew the minister",
    )

    report = service.validate_event(
        world,
        make_event(chapter=2, transfers=[transfer]),
    )

    assert report.has_errors is True
    assert report.issues[0].category == (
        ConsistencyCategory.KNOWLEDGE
    )


def test_valid_knowledge_transfer(world, service):

    transfer = KnowledgeTransfer(
        source="Alex",
        recipient="Sarah",
        fact="The victim knew the minister",
    )

    report = service.validate_event(
        world,
        make_event(transfers=[transfer]),
    )

    assert report.issue_count == 0


def test_valid_event_does_not_modify_world(world, service):

    original_state = world.model_dump()

    transfer = KnowledgeTransfer(
        source="Alex",
        recipient="Sarah",
        fact="The victim knew the minister",
    )

    service.validate_event(
        world,
        make_event(transfers=[transfer]),
    )

    assert world.model_dump() == original_state


def test_invalid_event_does_not_modify_world(world, service):

    original_state = world.model_dump()

    service.validate_event(
        world,
        make_event(participants=["Unknown"]),
    )

    assert world.model_dump() == original_state


def test_rule_based_check_recorded(world, service):

    report = service.validate_event(
        world,
        make_event(),
    )

    assert ValidationSource.RULE_BASED in (
        report.completed_checks
    )

    assert report.assessment_complete is False


def test_issue_contains_explanation(world, service):

    report = service.validate_event(
        world,
        make_event(participants=["Unknown"]),
    )

    issue = report.issues[0]

    assert issue.severity == ConsistencySeverity.ERROR
    assert issue.source == ValidationSource.RULE_BASED
    assert issue.description
    assert issue.evidence
    assert issue.suggested_fix
