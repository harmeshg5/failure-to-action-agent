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
