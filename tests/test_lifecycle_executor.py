from backend.lifecycle_executor import execute_incident_lifecycle


def test_approved_recovery():
    incident = {
        "service": "OrderService",
        "service_name": "OrderService",
        "failure_type": "ServiceUnavailable",
        "description": "Order API returning HTTP 503.",
        "risk_level": "Low",
    }

    result = execute_incident_lifecycle(incident)

    assert result["incident"]["status"] == "PENDING_APPROVAL"
    assert result["incident"]["approval_status"] == "PENDING"

    approval_action = next(
        action
        for action in result["action_history"]
        if action["tool"] == "human_approval"
    )

    assert approval_action["result"]["approval_status"] == "pending"


def test_rejected_recovery_escalates():
    incident = {
        "service": "NotificationService",
        "service_name": "NotificationService",
        "failure_type": "QueueProcessingFailure",
        "description": "Notification queue is stuck.",
        "risk_level": "Medium",
    }

    result = execute_incident_lifecycle(incident)

    assert result["incident"]["status"] == "PENDING_APPROVAL"

    # The lifecycle waits for a human decision.
    assert result["incident"]["approval_status"] == "PENDING"


def test_high_risk_incident_never_restarts_service():
    incident = {
        "service": "PaymentService",
        "service_name": "PaymentService",
        "failure_type": "DatabaseTimeout",
        "description": "Database connection pool timeout.",
        "risk_level": "High",
    }

    result = execute_incident_lifecycle(incident)

    assert result["incident"]["status"] == "ESCALATED"

    executed_tools = [action["tool"] for action in result["action_history"]]

    assert "restart_service" not in executed_tools
    assert "human_approval" not in executed_tools
