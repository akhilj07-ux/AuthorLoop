import pytest

from app.models.character           import Character
from app.models.narrative_event     import NarrativeEvent
from app.models.narrative_proposal  import NarrativeProposal
from app.models.proposal_status     import ProposalStatus
from app.models.story_world         import StoryWorld
from app.services.proposal_processor import process_approved_proposal



def test_pending_proposal_cannot_be_processed():   
    world = StoryWorld(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )


    event = NarrativeEvent(
        event_id=17,
        chapter=1,
        description="The detective discovers a mysterious letter.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_017",
        event=event,
    )

    with pytest.raises(ValueError):
        process_approved_proposal(world, proposal)

    assert proposal.status.value == "pending"



def test_approved_proposal_can_be_processed():
    world = StoryWorld(
        title="The Hidden Letter",
        genre="Mystery",
        setting="Victorian London",
    )

    detective = Character(
        name="Detective",
        occupation="Private Investigator",
        personality="Observant and analytical",
        background="An experienced investigator",
        motivation="Solve the mystery",
        secret="He knows more than he admits",
    )

    world.add_character(detective)

    event = NarrativeEvent(
        event_id=18,
        chapter=1,
        description="The detective discovers a mysterious letter.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_018",
        event=event,
    )

    # Author approves the proposed event
    proposal.approve()

    # The approved event enters the story world
    process_approved_proposal(world, proposal)

    assert proposal.status == ProposalStatus.APPROVED

    # Processing the same event again must be rejected
    with pytest.raises(ValueError):
        process_approved_proposal(world, proposal)


