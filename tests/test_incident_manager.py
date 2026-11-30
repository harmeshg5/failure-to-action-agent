from backend.incident_manager import (
    create_incident,
    update_incident_status,
    get_incident,
    list_incidents,
)


def test_create_and_update_incident():
    incident = create_incident(
        service_name="PaymentService",
        failure_type="DatabaseTimeout",
        description="Database connection pool timeout.",
        risk_level="High",
    )

    assert incident["status"] == "NEW"

    incident_id = incident["incident_id"]

    update_incident_status(
        incident_id,
        "ANALYZING",
        "Agent started incident diagnosis.",
    )

    retrieved = get_incident(incident_id)

    assert retrieved["status"] == "ANALYZING"
    assert len(retrieved["history"]) == 2
    assert any(item["incident_id"] == incident_id for item in list_incidents())
