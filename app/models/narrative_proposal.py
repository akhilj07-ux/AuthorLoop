from pydantic import BaseModel, Field

from app.models.narrative_event import NarrativeEvent
from app.models.proposal_status import ProposalStatus

class NarrativeProposal(BaseModel):
    """
    Represents a narrative event awaiting author review.
    """

    proposal_id : str = Field(min_length=1)
    event : NarrativeEvent
    status : ProposalStatus = ProposalStatus.PENDING
    author_feedback : str | None = None

    previous_proposal_id: str | None = None



    def approve(self) -> None:
        """
        Approve a pending narrative proposal.
        """
        if self.status != ProposalStatus.PENDING:
            raise ValueError(
                "Only pending proposals can be approved."
            )

        self.status = ProposalStatus.APPROVED



    def reject(self, reason: str) -> None:
        """
        Reject a pending proposal and record the author's reason.
        """
        if self.status != ProposalStatus.PENDING:
            raise ValueError("Only pending proposals can be rejected.")

        if not reason.strip():
            raise ValueError("A rejection reason must be provided.")

        self.status = ProposalStatus.REJECTED
        self.author_feedback = reason.strip()



    
    def request_revision(self, feedback: str) -> None:
        """
        Request changes to a pending narrative proposal.
        """

        if self.status != ProposalStatus.PENDING:
            raise ValueError("Only pending proposals can request revision.")

        if not feedback.strip():
            raise ValueError("Revision feedback must be provided.")

        self.status = ProposalStatus.REVISION_REQUESTED
        self.author_feedback = feedback.strip()



    def create_revision(self, new_proposal_id: str, revised_event: NarrativeEvent,) -> "NarrativeProposal":
        
        """
        Create a new proposal from a revision request.
        """

        if self.status != ProposalStatus.REVISION_REQUESTED:
            raise ValueError("Only proposals with revision requests can be revised.")

        return NarrativeProposal(
            proposal_id=new_proposal_id,
            event=revised_event.model_copy(deep=True),
            previous_proposal_id=self.proposal_id,)


