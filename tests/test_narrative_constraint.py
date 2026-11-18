import pytest

from app.models.character import Character
from app.models.narrative_event import NarrativeEvent
from app.models.knowledge_transfer import KnowledgeTransfer
from app.models.narrative_constraint import NarrativeConstraint
from app.models.story_world import StoryWorld

def test_create_narrative_constraint():

    constraint = NarrativeConstraint(
        character_name = "Alex Morgan",
        fact = "Daniel committed the murder",
        earliest_chapter = 5
    )

    assert constraint.character_name == "Alex Morgan"
    assert constraint.fact == "Daniel committed the murder"
    assert constraint.earliest_chapter == 5

def test_add_narrative_constraint():

        story = StoryWorld(
        title="Belfast Mystery",
        genre="Detective Thriller",
        setting="Belfast, Northern Ireland, 2026"
    )

        constraint = NarrativeConstraint(
        character_name="Alex Morgan",
        fact="Daniel committed the murder",
        earliest_chapter=5
    )
        story.add_constraint(constraint)

        assert len(story.constraints) == 1
        assert story.constraints[0].character_name == "Alex Morgan"
        assert story.constraints[0].earliest_chapter == 5


def test_constraint_blocks_early_revelation():

    fact = "Daniel Reed committed the murder"

    sarah = Character(
        name="Sarah Collins",
        occupation="Journalist",
        personality="Curious",
        background="Investigative reporting",
        motivation="Uncover the truth",
        secret="Previously knew the victim",
        knowledge=[fact]
    )

    alex = Character(
        name="Alex Morgan",
        occupation="Detective",
        personality="Analytical",
        background="Forensic science",
        motivation="Solve the murder",
        secret="Made a mistake in a previous case"
    )

    story = StoryWorld(
        title="Belfast Mystery",
        genre="Detective Thriller",
        setting="Belfast, Northern Ireland, 2026"
    )

    story.add_character(sarah)
    story.add_character(alex)

    constraint = NarrativeConstraint(
        character_name="Alex Morgan",
        fact=fact,
        earliest_chapter=5
    )

    story.add_constraint(constraint)

    event = NarrativeEvent(
        event_id=4,
        chapter=3,
        description="Sarah reveals the murderer's identity",
        participants=["Sarah Collins", "Alex Morgan"],
        knowledge_transfers=[
            KnowledgeTransfer(
                source="Sarah Collins",
                recipient="Alex Morgan",
                fact=fact
            )
        ]
    )

    with pytest.raises(ValueError, match="cannot learn"):
        story.process_event(event)

    assert not story.get_character("Alex Morgan").knows_fact(fact)
    assert 4 not in story.processed_event_ids


def test_constraint_allows_revelation_at_earliest_chapter():

    fact = "Daniel Reed committed the murder"

    sarah = Character(
        name="Sarah Collins",
        occupation="Journalist",
        personality="Curious",
        background="Investigative reporting",
        motivation="Uncover the truth",
        secret="Previously knew the victim",
        knowledge=[fact]
    )

    alex = Character(
        name="Alex Morgan",
        occupation="Detective",
        personality="Analytical",
        background="Forensic science",
        motivation="Solve the murder",
        secret="Made a mistake in a previous case"
    )

    story = StoryWorld(
        title="Belfast Mystery",
        genre="Detective Thriller",
        setting="Belfast, Northern Ireland, 2026"
    )

    story.add_character(sarah)
    story.add_character(alex)

    constraint = NarrativeConstraint(
        character_name="Alex Morgan",
        fact=fact,
        earliest_chapter=5
    )

    story.add_constraint(constraint)

    event = NarrativeEvent(
        event_id=5,
        chapter=5,
        description="Sarah reveals the murderer's identity to Alex",
        participants=["Sarah Collins", "Alex Morgan"],
        knowledge_transfers=[
            KnowledgeTransfer(
                source="Sarah Collins",
                recipient="Alex Morgan",
                fact=fact
            )
        ]
    )

    story.process_event(event)

    assert story.get_character("Alex Morgan").knows_fact(fact)
    assert 5 in story.processed_event_ids

