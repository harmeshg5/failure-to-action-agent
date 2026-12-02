from backend.lifecycle_executor import execute_incident_lifecycle


def test_low_risk_preapproved_recovery_is_executed():
    incident = {
        "service": "OrderService",
        "service_name": "OrderService",
        "failure_type": "ServiceUnavailable",
        "description": "Order API returning HTTP 503.",
        "risk_level": "Low",
    }

    result = execute_incident_lifecycle(incident)

    assert result["incident"]["status"] == "RECOVERED"
    assert result["incident"]["approval_status"] == "NOT_REQUIRED"

    restart_action = next(
        action
        for action in result["action_history"]
        if action["tool"] == "restart_service"
    )

    assert restart_action["status"] == "simulated"

    health_action = next(
        action
        for action in result["action_history"]
        if action["tool"] == "check_service_health"
        and action["status"] == "healthy"
    )
    assert health_action["status"] == "healthy"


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

    assert result["incident"]["status"] == "PENDING_APPROVAL"

    executed_tools = [action["tool"] for action in result["action_history"]]

    assert "restart_service" not in executed_tools
    assert "human_approval" in executed_tools


def test_openai_mode_checks_health_before_low_risk_recovery(monkeypatch):
    import backend.lifecycle_executor as lifecycle
    from backend.ai_analyzer import FailureAnalysis

    analysis = FailureAnalysis(
        root_cause="Temporary service unavailable",
        evidence=["Health checks needed"],
        recommended_steps=["Verify service and database health"],
        suggested_action="Restart only after approved procedure",
        risk_level="low",
        requires_human_approval=False,
        confidence=0.80,
    )

    monkeypatch.setattr(lifecycle, "AI_MODE", "openai")
    monkeypatch.setattr(
        lifecycle,
        "retrieve_knowledge",
        lambda query, top_k: [{
            "document": "Service 503 recovery SOP",
            "source": "service_503.md",
        }],
    )
    monkeypatch.setattr(
        lifecycle,
        "analyze_failure",
        lambda incident, retrieved_sop: analysis,
    )

    result = lifecycle.execute_incident_lifecycle({
        "service": "OrderService",
        "failure_type": "ServiceUnavailable",
        "description": "Order API returning HTTP 503",
        "risk_level": "Low",
    })

    assert result["incident"]["status"] == "RECOVERED"
    assert result["completed_checks"] == [
        "service_health",
        "database_health",
    ]


def test_openai_analysis_cannot_lower_submitted_high_severity(monkeypatch):
    import backend.lifecycle_executor as lifecycle
    from backend.ai_analyzer import FailureAnalysis

    analysis = FailureAnalysis(
        root_cause="Unknown",
        evidence=["Model assessed low risk"],
        recommended_steps=["Review incident"],
        suggested_action="No action",
        risk_level="low",
        requires_human_approval=False,
        confidence=0.95,
    )

    monkeypatch.setattr(lifecycle, "AI_MODE", "openai")
    monkeypatch.setattr(
        lifecycle,
        "retrieve_knowledge",
        lambda query, top_k: [{
            "document": "Payment database timeout recovery SOP",
            "source": "payment_database_timeout.md",
        }],
    )
    monkeypatch.setattr(
        lifecycle,
        "analyze_failure",
        lambda incident, retrieved_sop: analysis,
    )

    result = lifecycle.execute_incident_lifecycle({
        "service": "PaymentService",
        "failure_type": "DatabaseTimeout",
        "description": "Connection pool timeout",
        "risk_level": "High",
    })

    assert result["incident"]["status"] == "PENDING_APPROVAL"
    assert result["last_decision"]["action"] == "request_escalation_approval"
    assert result["last_decision"]["requires_human_approval"] is True
