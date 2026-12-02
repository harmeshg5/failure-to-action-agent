def decide_next_action(
    incident: dict, completed_checks: list = None, sop_context: str = ""
) -> dict:
    """
    Decide the next safe action using incident information
    and retrieved SOP guidance.

    requires_human_approval indicates whether a human must
    approve a recovery action before it can execute.
    """

    if completed_checks is None:
        completed_checks = []

    risk_level = (
        str(incident.get("risk_level", incident.get("severity", "High")))
        .strip()
        .lower()
    )

    sop_available = bool(sop_context and sop_context.strip())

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

    # Step 3: High-risk incidents must be escalated
    if risk_level in ["high", "critical"]:
        return {
            "action": "request_escalation_approval",
            "reason": (
                f"Incident risk is {risk_level.upper()}. "
                "Human approval is required before escalation actions "
                "such as creating a Jira ticket or sending a Slack alert."
            ),
            "requires_human_approval": True,
            "sop_available": sop_available,
        }

    # Step 4: Missing SOP requires escalation
    if not sop_available:
        return {
            "action": "request_escalation_approval",
            "reason": (
                "No relevant SOP was retrieved. "
                "Human approval is required before escalation actions."
            ),
            "requires_human_approval": True,
            "sop_available": False,
        }

    # Step 5: Low/medium-risk incidents can request approved recovery
    if risk_level == "low":
        return {
            "action": "execute_approved_recovery",
            "reason": (
                "Health checks completed and relevant SOP knowledge retrieved. "
                "This low-risk incident has a pre-approved recovery procedure."
            ),
            "requires_human_approval": False,
            "sop_available": True,
        }

    return {
        "action": "recommend_recovery",
        "reason": (
            "Health checks completed and relevant SOP knowledge retrieved. "
            "Human approval is required before recovery."
        ),
        "requires_human_approval": True,
        "sop_available": True,
    }


def decide_from_ai_analysis(analysis, sop_available: bool) -> dict:
    """
    Convert AI analysis into a safe lifecycle decision.
    """

    risk_level = analysis.risk_level.strip().lower()
    confidence = analysis.confidence

    # High or critical incidents must be escalated.
    if risk_level in ["high", "critical"]:
        return {
            "action": "request_escalation_approval",
            "reason": (
                f"AI identified {risk_level.upper()} risk. "
                "Human approval is required before escalation actions."
            ),
            "requires_human_approval": True,
            "sop_available": sop_available,
            "ai_analysis": analysis.model_dump(),
        }

    # Unknown risk levels are not safe for automated decision-making.
    if risk_level not in ["low", "medium"]:
        return {
            "action": "request_escalation_approval",
            "reason": "AI returned an unrecognized risk level. Human approval is required before escalation.",
            "requires_human_approval": True,
            "sop_available": sop_available,
            "ai_analysis": analysis.model_dump(),
        }

    # Missing SOP or low confidence means investigation is required.
    if not sop_available or confidence < 0.70:
        return {
            "action": "request_escalation_approval",
            "reason": (
                "Relevant SOP is missing or AI confidence is below "
                "the 0.70 threshold. Human approval is required before escalation."
            ),
            "requires_human_approval": True,
            "sop_available": sop_available,
            "ai_analysis": analysis.model_dump(),
        }

    if risk_level == "low":
        return {
            "action": "execute_approved_recovery",
            "reason": (
                "AI analysis indicates low risk, relevant SOP knowledge "
                "is available, and confidence meets the threshold."
            ),
            "requires_human_approval": False,
            "sop_available": True,
            "ai_analysis": analysis.model_dump(),
        }

    # Recovery is only recommended; it is never executed here.
    return {
        "action": "recommend_recovery",
        "reason": (
            "AI analysis indicates a manageable risk, relevant SOP "
            "knowledge is available, and confidence meets the threshold. "
            "Human approval is still required."
        ),
        "requires_human_approval": True,
        "sop_available": True,
        "ai_analysis": analysis.model_dump(),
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
