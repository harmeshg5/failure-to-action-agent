from backend.agent_executor import request_recovery_for_incident


def test_high_risk_incident_is_escalated():
    incident = {
        "service": "PaymentService",
        "risk_level": "High",
    }

    result = request_recovery_for_incident(incident)

    assert result["status"] == "escalated"


def test_critical_risk_incident_is_escalated():
    incident = {
        "service": "InventoryService",
        "risk_level": "Critical",
    }

    result = request_recovery_for_incident(incident)

    assert result["status"] == "escalated"


def test_medium_risk_incident_requests_approval():
    incident = {
        "service": "NotificationService",
        "risk_level": "Medium",
    }

    result = request_recovery_for_incident(incident)

    assert result["approval_status"] == "pending"
    assert result["action"] == "restart_service"


def test_low_risk_incident_requests_approval():
    incident = {
        "service": "OrderService",
        "risk_level": "Low",
    }

    result = request_recovery_for_incident(incident)

    assert result["approval_status"] == "pending"
    assert result["action"] == "restart_service"
