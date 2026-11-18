import pytest

from app.models.character           import Character
from app.models.story_world         import StoryWorld
from app.models.knowledge_transfer  import KnowledgeTransfer

def test_successful_knowledge_transfer():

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

    assert not alex.knows_fact(fact)

    transfer = KnowledgeTransfer(
        source="Sarah Collins",
        recipient="Alex Morgan",
        fact=fact
    )

    story.process_knowledge_transfer(transfer)

    assert alex.knows_fact(fact)



def test_transfer_unknown_fact():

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

    transfer = KnowledgeTransfer(
        source="Alex Morgan",
        recipient="Sarah Collins",
        fact=fact
    )

    with pytest.raises(ValueError):
        story.process_knowledge_transfer(transfer)

        assert not sarah.knows_fact(fact)
