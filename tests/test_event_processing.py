import pytest

from app.models.character import Character
from app.models.story_world import StoryWorld
from app.models.narrative_event import NarrativeEvent
from app.models.knowledge_transfer  import KnowledgeTransfer

def test_event_updates_character_knowledge():
    fact = "Daniel Reed met the victim before the murder"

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

    # Confirm Alex initially doesn't know the fact
    assert not story.get_character("Alex Morgan").knows_fact(fact)

     # Create an event containing a knowledge transfer
    event = NarrativeEvent(
        event_id=1,
        chapter=2,
        description="Sarah meets Alex at a coffee shop",
        participants=["Sarah Collins", "Alex Morgan"],
        knowledge_transfers=[
            KnowledgeTransfer(
                source="Sarah Collins",
                recipient="Alex Morgan",
                fact=fact
            )
        ]
    )


    # Store the event
    story.add_event(event)



    # Process the event
    story.process_event(event)

    # Verify Alex has learned the fact
    assert story.get_character("Alex Morgan").knows_fact(fact)


def test_invalid_event_does_not_change_knowledge():

        fact_1 = "Daniel Reed met the victim before the murder"
        fact_2 = "Daniel Reed committed the murder"

        sarah = Character(
            name="Sarah Collins",
            occupation="Journalist",
            personality="Curious",
            background="Investigative reporting",
            motivation="Uncover the truth",
            secret="Previously knew the victim",
            knowledge=[fact_1]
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

        event = NarrativeEvent(
            event_id=2,
            chapter=3,
            description="Sarah and Alex discuss the murder investigation",
            participants=["Sarah Collins", "Alex Morgan"],
            knowledge_transfers=[
                KnowledgeTransfer(
                    source="Sarah Collins",
                    recipient="Alex Morgan",
                    fact=fact_1
                ),
                KnowledgeTransfer(
                    source="Alex Morgan",
                    recipient="Sarah Collins",
                    fact=fact_2
                )
            ]
        )


         # Confirm initial knowledge
        assert not story.get_character("Alex Morgan").knows_fact(fact_1)
        assert not story.get_character("Sarah Collins").knows_fact(fact_2)

        # The second transfer is invalid
        with pytest.raises(ValueError):
            story.process_event(event)

        # Neither character should learn anything new
        assert not story.get_character("Alex Morgan").knows_fact(fact_1)
        assert not story.get_character("Sarah Collins").knows_fact(fact_2)

        # Sarah must still retain her original knowledge
        assert story.get_character("Sarah Collins").knows_fact(fact_1)


def test_event_cannot_be_processed_twice():

    fact = "Daniel Reed met the victim before the murder"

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

    event = NarrativeEvent(
        event_id=1,
        chapter=2,
        description="Sarah reveals information to Alex",
        participants=["Sarah Collins", "Alex Morgan"],
        knowledge_transfers=[
            KnowledgeTransfer(
                source="Sarah Collins",
                recipient="Alex Morgan",
                fact=fact
            )
        ]
    )

    story.add_event(event)

    # First attempt should succeed
    story.process_event(event)

    assert story.get_character("Alex Morgan").knows_fact(fact)
    assert 1 in story.processed_event_ids

    with pytest.raises(ValueError, match="already been processed"):
         story.process_event(event)

    assert story.processed_event_ids.count(1) == 1

    assert story.get_character("Alex Morgan").knows_fact(fact)


def test_failed_event_is_not_marked_as_processed():

    fact = "Daniel Reed committed the murder"

    alex = Character(
        name="Alex Morgan",
        occupation="Detective",
        personality="Analytical",
        background="Forensic science",
        motivation="Solve the murder",
        secret="Made a mistake in a previous case"
    )

    sarah = Character(
        name="Sarah Collins",
        occupation="Journalist",
        personality="Curious",
        background="Investigative reporting",
        motivation="Uncover the truth",
        secret="Previously knew the victim"
    )

    story = StoryWorld(
        title="Belfast Mystery",
        genre="Detective Thriller",
        setting="Belfast, Northern Ireland, 2026"
    )

    story.add_character(alex)
    story.add_character(sarah)

    event = NarrativeEvent(
        event_id=3,
        chapter=4,
        description="Alex reveals the murderer's identity",
        participants=["Alex Morgan", "Sarah Collins"],
        knowledge_transfers=[
            KnowledgeTransfer(
                source="Alex Morgan",
                recipient="Sarah Collins",
                fact=fact
            )
        ]
    )

        # Alex doesn't know the fact, so processing must fail
    with pytest.raises(ValueError):
        story.process_event(event)

        # The failed event must not be recorded
    assert 3 not in story.processed_event_ids

    # Sarah must not learn the fact
    assert not story.get_character("Sarah Collins").knows_fact(fact)


def test_event_cannot_go_back_to_previous_chapter():

    story = StoryWorld(
        title="Belfast Mystery",
        genre="Detective Thriller",
        setting="Belfast, Northern Ireland, 2026"
    )

    # First event takes place in Chapter 5
    event_5 = NarrativeEvent(
        event_id=10,
        chapter=5,
        description="The detective discovers new evidence"
    )

    # Second event takes place in Chapter 3
    event_3 = NarrativeEvent(
        event_id=11,
        chapter=3,
        description="An earlier conversation"
    )

    # Process Chapter 5 successfully
    story.process_event(event_5)

    assert story.latest_processed_chapter == 5
    assert 10 in story.processed_event_ids

    # Attempt to process an earlier chapter
    with pytest.raises(ValueError, match="Cannot process Chapter 3"):
        story.process_event(event_3)

    # Confirm the story remains unchanged
    assert story.latest_processed_chapter == 5
    assert 11 not in story.processed_event_ids


def test_event_rejects_unknown_participant():

    sarah = Character(
        name="Sarah Collins",
        occupation="Journalist",
        personality="Curious",
        background="Investigative reporting",
        motivation="Uncover the truth",
        secret="Previously knew the victim"
    )

    story = StoryWorld(
        title="Belfast Mystery",
        genre="Detective Thriller",
        setting="Belfast, Northern Ireland, 2026"
    )

    story.add_character(sarah)

    event = NarrativeEvent(
        event_id=12,
        chapter=2,
        description="Sarah meets an unknown detective",
        participants=["Sarah Collins", "Sherlock Holmes"]
    )

    # Sherlock Holmes does not exist in the story
    with pytest.raises(ValueError, match="does not exist"):
        story.process_event(event)

    # Confirm the failed event was not recorded
    assert 12 not in story.processed_event_ids

    # Confirm the chapter did not advance
    assert story.latest_processed_chapter == 0

def test_knowledge_transfer_requires_event_participants():

    fact = "Daniel Reed met the victim before the murder"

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

    event = NarrativeEvent(
        event_id=13,
        chapter=3,
        description="Alex discovers information from Sarah",
        participants=["Alex Morgan"],
        knowledge_transfers=[
            KnowledgeTransfer(
                source="Sarah Collins",
                recipient="Alex Morgan",
                fact=fact
            )
        ]
    )

    # Sarah exists but is not an event participant
    with pytest.raises(ValueError, match="not a participant"):
        story.process_event(event)

    # Confirm the rejected event caused no changes
    assert not story.get_character("Alex Morgan").knows_fact(fact)
    assert 13 not in story.processed_event_ids
    assert story.latest_processed_chapter == 0