from fastapi.testclient import TestClient

from backend.main import app, failure_events


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_receive_and_list_failure():
    failure_events.clear()
    payload = {
        "event_id": "INC-TEST-001",
        "timestamp": "2026-11-27T14:40:04+05:30",
        "service_name": "PaymentService",
        "error_type": "DatabaseTimeout",
        "message": "Database connection pool timed out",
        "severity": "high",
    }

    receive_response = client.post("/api/failures", json=payload)

    assert receive_response.status_code == 200
    assert receive_response.json()["event_id"] == payload["event_id"]

    list_response = client.get("/api/failures")
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1
    assert list_response.json()["failures"][0]["service_name"] == "PaymentService"


def test_execute_unknown_incident_returns_error():
    failure_events.clear()

    response = client.post(
        "/api/incidents/execute",
        json={"event_id": "missing-event", "approved": False},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "error"


def test_high_risk_incident_requires_approval_before_escalation():
    failure_events.clear()
    payload = {
        "event_id": "INC-HIGH-001",
        "timestamp": "2026-12-02T10:52:50Z",
        "service_name": "PaymentService",
        "error_type": "DatabaseTimeout",
        "message": "Database connection pool timeout",
        "severity": "High",
    }
    client.post("/api/failures", json=payload)

    execute = client.post(
        "/api/incidents/execute",
        json={"event_id": "INC-HIGH-001", "approved": False},
    )

    result = execute.json()["result"]
    incident_id = result["incident"]["incident_id"]

    assert result["incident"]["status"] == "PENDING_APPROVAL"
    assert result["action_history"][-1]["tool"] == "human_approval"
    assert result["action_history"][-1]["result"]["action"] == "escalate_incident"

    approval = client.post(
        f"/api/incidents/{incident_id}/approval",
        json={"approved": True},
    )

    assert approval.status_code == 200
    assert approval.json()["ticket"]["status"] == "simulated"
    assert approval.json()["alert"]["status"] == "simulated"


def test_rejected_high_risk_escalation_sends_no_notifications():
    failure_events.clear()
    payload = {
        "event_id": "INC-HIGH-REJECT-001",
        "timestamp": "2026-12-02T10:52:50Z",
        "service_name": "PaymentService",
        "error_type": "DatabaseTimeout",
        "message": "Database connection pool timeout",
        "severity": "Critical",
    }
    client.post("/api/failures", json=payload)

    execute = client.post(
        "/api/incidents/execute",
        json={"event_id": "INC-HIGH-REJECT-001", "approved": False},
    )
    incident_id = execute.json()["result"]["incident"]["incident_id"]

    rejection = client.post(
        f"/api/incidents/{incident_id}/approval",
        json={"approved": False},
    )

    assert rejection.status_code == 200
    assert rejection.json()["message"] == (
        "Escalation rejected. No escalation actions were taken."
    )
    assert "ticket" not in rejection.json()
    assert "alert" not in rejection.json()
