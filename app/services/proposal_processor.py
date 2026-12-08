from app.models.narrative_proposal  import NarrativeProposal
from app.models.proposal_status     import ProposalStatus
from app.models.story_world         import StoryWorld


def process_approved_proposal(world: StoryWorld, proposal: NarrativeProposal,) -> None:
    
    """
    Process a narrative proposal only after author approval.
    """

    if proposal.status != ProposalStatus.APPROVED:
        raise ValueError("Only approved proposals can be processed.")

    world.process_event(proposal.event)
