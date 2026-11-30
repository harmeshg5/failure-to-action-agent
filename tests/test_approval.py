from backend.approval_manager import (
    request_human_approval,
    get_pending_approval,
    resolve_approval,
)
from backend.incident_manager import create_incident


def test_human_approval_request_and_rejection():
    incident = create_incident(
        service_name="NotificationService",
        failure_type="QueueProcessingFailure",
        description="Notification queue is stuck.",
        risk_level="medium",
    )

    incident_id = incident["incident_id"]

    request = request_human_approval(
        service_name="NotificationService",
        action="restart_service",
        incident_id=incident_id,
    )

    assert request["approval_status"] == "pending"

    pending = get_pending_approval(incident_id)
    assert pending["approval_status"] == "pending"

    result = resolve_approval(
        incident_id=incident_id,
        approved=False,
    )

    assert result["approval_status"] == "rejected"

    # Verify duplicate resolution is blocked
    duplicate = resolve_approval(
        incident_id=incident_id,
        approved=True,
    )

    assert duplicate["status"] == "error"
