from app.models.proposal_status import ProposalStatus

def test_proposal_status_values():
    assert ProposalStatus.PENDING.value == "pending"
    assert ProposalStatus.APPROVED.value == "approved"
    assert ProposalStatus.REJECTED.value == "rejected"
    assert (
        ProposalStatus.REVISION_REQUESTED.value
        == "revision_requested"
    )

def test_invalid_proposal_status():
    try:
        ProposalStatus("invalid_status")
        assert False, "Invalid status should have been rejected"
    except ValueError:
        pass 