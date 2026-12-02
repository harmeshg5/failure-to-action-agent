from backend.agent_decision import decide_next_action, decide_from_ai_analysis
from backend.ai_analyzer import FailureAnalysis


def test_low_risk_decision_executes_preapproved_recovery_after_checks():
    incident = {"risk_level": "Low"}
    result = decide_next_action(
        incident,
        ["service_health", "database_health"],
        "# SOP\nDatabase timeout recovery guidance",
    )

    assert result["action"] == "execute_approved_recovery"
    assert result["requires_human_approval"] is False


def test_medium_risk_decision_requires_approval():
    incident = {"risk_level": "Medium"}
    result = decide_next_action(
        incident,
        ["service_health", "database_health"],
        "# SOP\nQueue recovery guidance",
    )

    assert result["action"] == "recommend_recovery"
    assert result["requires_human_approval"] is True


def test_high_risk_decision_requires_escalation_approval():
    incident = {"risk_level": "High"}
    result = decide_next_action(
        incident,
        ["service_health", "database_health"],
        "# SOP\nDatabase timeout escalation guidance",
    )

    assert result["action"] == "request_escalation_approval"
    assert result["requires_human_approval"] is True


def test_ai_low_risk_decision_executes_preapproved_recovery():
    analysis = FailureAnalysis(
        root_cause="Temporary queue delay",
        evidence=["Queue depth increased"],
        recommended_steps=["Check consumer health"],
        suggested_action="Restart only after approved procedure",
        risk_level="low",
        requires_human_approval=False,
        confidence=0.75,
    )

    result = decide_from_ai_analysis(analysis, sop_available=True)

    assert result["action"] == "execute_approved_recovery"
