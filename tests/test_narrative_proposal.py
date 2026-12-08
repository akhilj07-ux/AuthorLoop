import pytest
from pydantic import ValidationError 

from app.models.narrative_event import NarrativeEvent
from app.models.narrative_proposal import NarrativeProposal
from app.models.proposal_status import ProposalStatus

def test_new_proposal_defaults_to_pending():
    event = NarrativeEvent(
        event_id=1,
        chapter=1,
        description="The detective discovers a mysterious letter.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_001",
        event=event,
    )

    assert proposal.proposal_id == "proposal_001"
    assert proposal.event.event_id == 1
    assert proposal.status == ProposalStatus.PENDING
    assert proposal.author_feedback is None


def test_proposal_can_store_author_feedback():
    event = NarrativeEvent(
        event_id=2,
        chapter=2,
        description="The detective discovers the villain's identity.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_002",
        event=event,
        status=ProposalStatus.REVISION_REQUESTED,
        author_feedback="The revelation happens too early.",
    )

    assert proposal.status == ProposalStatus.REVISION_REQUESTED
    assert proposal.author_feedback == ("The revelation happens too early.")

def test_proposal_requires_nonempty_id():
    event = NarrativeEvent(
        event_id=3,
        chapter=3,
        description="The detective interviews a witness.",
        participants=["Detective"],
    )

    with pytest.raises(ValidationError):
        NarrativeProposal(
            proposal_id="",
            event=event,)


def test_author_can_approve_pending_proposal():
    event = NarrativeEvent(
        event_id=4,
        chapter=4,
        description="The detective discovers a hidden letter.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_004",
        event=event,
    )

    assert proposal.status == ProposalStatus.PENDING

    proposal.approve()

    assert proposal.status == ProposalStatus.APPROVED



def test_proposal_cannot_be_approved_twice():
    event = NarrativeEvent(
        event_id=5,
        chapter=5,
        description="The detective discovers another clue.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_005",
        event=event,
    )

    # First approval should succeed
    proposal.approve()

    assert proposal.status == ProposalStatus.APPROVED

    # Second approval should raise an error
    with pytest.raises(ValueError):
        proposal.approve()

    # Status must remain unchanged
    assert proposal.status == ProposalStatus.APPROVED



def test_author_can_reject_pending_proposal():
    event = NarrativeEvent(
        event_id=6,
        chapter=2,
        description="The detective discovers Sarah's identity.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_006",
        event=event,
    )

    proposal.reject("Sarah's identity must remain hidden until Chapter 8.")

    assert proposal.status == ProposalStatus.REJECTED
    assert proposal.author_feedback == ("Sarah's identity must remain hidden until Chapter 8.")





def test_proposal_cannot_be_rejected_without_reason():
    event = NarrativeEvent(
        event_id=7,
        chapter=3,
        description="The detective discovers a secret passage.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_007",
        event=event,
    )

    with pytest.raises(ValueError):
        proposal.reject("   ")

    assert proposal.status == ProposalStatus.PENDING
    assert proposal.author_feedback is None



def test_approved_proposal_cannot_be_rejected():
    event = NarrativeEvent(
        event_id=8,
        chapter=4,
        description="The detective discovers a hidden letter.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_008",
        event=event,
    )

    # The author approves the proposal
    proposal.approve()

    assert proposal.status == ProposalStatus.APPROVED

    # Attempting to reject it must fail
    with pytest.raises(ValueError):
        proposal.reject("I changed my mind.")

    # The original approval must remain unchanged
    assert proposal.status == ProposalStatus.APPROVED
    assert proposal.author_feedback is None



def test_author_can_request_revision():
    event = NarrativeEvent(
        event_id=9,
        chapter=3,
        description="The detective discovers Sarah's identity.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_009",
        event=event,
    )

    proposal.request_revision("Keep Sarah's identity hidden until Chapter 8.")

    assert proposal.status == ProposalStatus.REVISION_REQUESTED

    assert proposal.author_feedback == ("Keep Sarah's identity hidden until Chapter 8.")



def test_revision_requires_meaningful_feedback():
    event = NarrativeEvent(
        event_id=10,
        chapter=4,
        description="The detective discovers a suspicious document.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_010",
        event=event,
    )

    # Whitespace-only feedback must be rejected
    with pytest.raises(ValueError):
        proposal.request_revision("   ")

    # The proposal must remain unchanged
    assert proposal.status == ProposalStatus.PENDING
    assert proposal.author_feedback is None



def test_approved_proposal_cannot_request_revision():
    event = NarrativeEvent(
        event_id=11,
        chapter=5,
        description="The detective confronts the suspect.",
        participants=["Detective"],
    )

    proposal = NarrativeProposal(
        proposal_id="proposal_011",
        event=event,
    )

    # First, the author approves the proposal
    proposal.approve()

    assert proposal.status == ProposalStatus.APPROVED

    # An approved proposal cannot request revision
    with pytest.raises(ValueError):
        proposal.request_revision("Change the confrontation scene.")

    # The original approval must remain unchanged
    assert proposal.status == ProposalStatus.APPROVED
    assert proposal.author_feedback is None



def test_revised_proposal_links_to_original():
    event = NarrativeEvent(
        event_id=12,
        chapter=3,
        description="The detective discovers a misleading clue.",
        participants=["Detective"],
    )

    revised_proposal = NarrativeProposal(
        proposal_id="proposal_012",
        event=event,
        previous_proposal_id="proposal_011",
    )

    assert revised_proposal.previous_proposal_id == "proposal_011"
    assert revised_proposal.status == ProposalStatus.PENDING



def test_create_revision_from_revision_request():
    original_event = NarrativeEvent(
        event_id=13,
        chapter=3,
        description="The detective discovers Sarah's identity.",
        participants=["Detective"],
    )

    original = NarrativeProposal(
        proposal_id="proposal_013",
        event=original_event,
    )

    original.request_revision(
        "Keep Sarah's identity hidden until Chapter 8."
    )

    revised_event = NarrativeEvent(
        event_id=14,
        chapter=3,
        description="The detective discovers a misleading clue.",
        participants=["Detective"],
    )

    revised = original.create_revision(
        new_proposal_id="proposal_014",
        revised_event=revised_event,
    )

    assert revised.proposal_id == "proposal_014"
    assert revised.previous_proposal_id == "proposal_013"
    assert revised.status == ProposalStatus.PENDING

    assert revised.event.description == ("The detective discovers a misleading clue.")

    # Original proposal must remain unchanged
    assert original.status == ProposalStatus.REVISION_REQUESTED
    assert original.event.description == ("The detective discovers Sarah's identity.")
    assert original.author_feedback == ("Keep Sarah's identity hidden until Chapter 8.")


def test_approved_proposal_cannot_create_revision():
    original_event = NarrativeEvent(
        event_id=15,
        chapter=3,
        description="The detective discovers a mysterious letter.",
        participants=["Detective"],
    )

    original = NarrativeProposal(
        proposal_id="proposal_015",
        event=original_event,
    )

    # Author approves the original proposal
    original.approve()

    revised_event = NarrativeEvent(
        event_id=16,
        chapter=3,
        description="The detective discovers a hidden diary.",
        participants=["Detective"],
    )

    # An approved proposal cannot create a revision
    with pytest.raises(ValueError):
        original.create_revision(
            new_proposal_id="proposal_016",
            revised_event=revised_event,
        )

    # Original proposal remains approved
    assert original.status == ProposalStatus.APPROVED
    assert original.author_feedback is None



