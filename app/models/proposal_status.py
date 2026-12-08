from enum import Enum

class ProposalStatus(Enum):
    """
    Represents the review status of a narrative proposal.
    """

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    REVISION_REQUESTED = "revision_requested"