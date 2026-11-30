from backend.incident_manager import (
    create_incident,
    get_incident,
)
from backend.approval_manager import (
    request_human_approval,
    resolve_approval,
)


def test_rejected_approval_escalates_incident():
    incident = create_incident(
        service_name="NotificationService",
        failure_type="QueueProcessingFailure",
        description="Notification queue is stuck.",
        risk_level="Medium",
    )

    incident_id = incident["incident_id"]

    # Create pending approval.
    approval = request_human_approval(
        service_name="NotificationService",
        action="restart_service",
        incident_id=incident_id,
    )

    assert approval["approval_status"] == "pending"

    # Human rejects the recovery.
    result = resolve_approval(
        incident_id=incident_id,
        approved=False,
    )

    assert result["approval_status"] == "rejected"

    updated_incident = get_incident(incident_id)

    assert updated_incident["status"] == "REJECTED"
    assert updated_incident["approval_status"] == "REJECTED"


def test_high_risk_incident_can_be_escalated():
    incident = create_incident(
        service_name="PaymentService",
        failure_type="DatabaseTimeout",
        description="Database connection pool timeout.",
        risk_level="High",
    )

    incident_id = incident["incident_id"]

    from backend.incident_manager import update_incident_status

    update_incident_status(
        incident_id,
        "ESCALATED",
        "High-risk incident escalated to operations.",
    )

    updated_incident = get_incident(incident_id)

    assert updated_incident["status"] == "ESCALATED"
