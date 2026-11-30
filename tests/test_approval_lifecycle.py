from backend.incident_manager import (
    create_incident,
    get_incident,
)
from backend.approval_manager import (
    request_human_approval,
    get_pending_approval,
    resolve_approval,
)


def test_approval_lifecycle():
    # Create an incident.
    incident = create_incident(
        service_name="PaymentService",
        failure_type="DatabaseTimeout",
        description="Database connection pool timeout.",
        risk_level="Low",
    )

    incident_id = incident["incident_id"]

    # Request human approval.
    approval = request_human_approval(
        service_name="PaymentService",
        action="restart_service",
        incident_id=incident_id,
    )

    assert approval["approval_status"] == "pending"

    # Verify approval is pending.
    pending = get_pending_approval(incident_id)
    assert pending["approval_status"] == "pending"

    current_incident = get_incident(incident_id)
    assert current_incident["status"] == "PENDING_APPROVAL"

    # Human approves the action.
    result = resolve_approval(
        incident_id=incident_id,
        approved=True,
    )

    assert result["approval_status"] == "approved"

    # Verify incident status changed.
    updated_incident = get_incident(incident_id)

    assert updated_incident["status"] == "APPROVED"
    assert updated_incident["approval_status"] == "APPROVED"
