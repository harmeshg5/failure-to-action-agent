def decide_next_action(
    incident: dict, completed_checks: list = None, sop_context: str = ""
) -> dict:
    """
    Decide the next safe action using incident information
    and retrieved SOP guidance.
    """

    if completed_checks is None:
        completed_checks = []

    risk_level = incident.get("risk_level", "High").lower()

    # Check whether relevant SOP knowledge was retrieved
    sop_available = bool(sop_context.strip())

    # Step 1: Service health check
    if "service_health" not in completed_checks:
        return {
            "action": "check_service_health",
            "reason": "Service health check has not been completed yet.",
            "requires_human_approval": False,
            "sop_available": sop_available,
        }

    # Step 2: Database health check
    if "database_health" not in completed_checks:
        return {
            "action": "check_database_health",
            "reason": "Database health check has not been completed yet.",
            "requires_human_approval": False,
            "sop_available": sop_available,
        }

    # Step 3: High-risk incidents require escalation
    if risk_level in ["high", "critical"]:
        return {
            "action": "create_jira_ticket",
            "reason": (
                f"Incident risk is {risk_level.upper()}. "
                "SOP guidance and safety rules require escalation "
                "before recovery."
            ),
            "requires_human_approval": True,
            "sop_available": sop_available,
        }

    # Step 4: Missing SOP means no automatic recovery recommendation
    if not sop_available:
        return {
            "action": "escalate_incident",
            "reason": "No relevant SOP was retrieved. Human investigation is required.",
            "requires_human_approval": True,
            "sop_available": False,
        }

    # Step 5: Low-risk incident with SOP available
    return {
        "action": "recommend_recovery",
        "reason": "Health checks completed and relevant SOP knowledge retrieved.",
        "requires_human_approval": False,
        "sop_available": True,
    }


# Test the decision engine
if __name__ == "__main__":

    payment_incident = {
        "service": "PaymentService",
        "failure_type": "DatabaseTimeout",
        "risk_level": "High",
    }

    completed_checks = ["service_health", "database_health"]

    decision = decide_next_action(payment_incident, completed_checks)

    print("\n===== AGENT DECISION =====")
    print(f"Action: {decision['action']}")
    print(f"Reason: {decision['reason']}")
    print(f"Requires approval: " f"{decision['requires_human_approval']}")
