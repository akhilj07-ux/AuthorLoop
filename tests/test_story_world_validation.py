import pytest

from app.models.narrative_event import NarrativeEvent
from app.models.character       import Character
from app.models.story_world     import StoryWorld

def test_duplicate_character():

    alex = Character(
        name="Alex Morgan",
        occupation="Detective",
        personality="Analytical and Reserved",
        background="Former forensic scientist",
        motivation="Solve a mysterious murder",
        secret="Made a mistake in an old investigation"
    )

    story = StoryWorld(
        title="Belfast Mystery",
        genre="Detective Thriller",
        setting="Belfast, Northern Ireland, 2026",
        characters=[alex]
    )

    with pytest.raises(ValueError):
        story.add_character(alex)

    assert len(story.characters) == 1


def test_duplicate_event():
    story = StoryWorld(
        title="Belfast Mystery",
        genre="Detective Thriller",
        setting="Belfast, Northern Ireland, 2026"
    )

    event = NarrativeEvent(
        event_id=1,
        chapter=2,
        description="Sarah meets Alex at a coffee shop",
        participants=["Sarah Collins", "Alex Morgan"],
        revealed_facts=["Daniel Reed met the victim"]
    )

    story.add_event(event)
    
    with pytest.raises(ValueError):
        story.add_event(event)

    assert len(story.events)== 1







