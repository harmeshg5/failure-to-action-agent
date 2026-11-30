from knowledge_base.retriever import retrieve_knowledge
from backend.agent_decision import decide_next_action
from backend.agent_tools import (
    check_service_health,
    check_database_health,
    create_jira_ticket,
    send_slack_alert,
)
from backend.approval_manager import request_human_approval


def request_recovery_for_incident(
    incident: dict,
    incident_id: str = None,
) -> dict:

    risk_level = incident.get("risk_level", "High").lower()

    # High-risk incidents must always be escalated.
    if risk_level in ["high", "critical"]:
        return {
            "status": "escalated",
            "message": (
                "High-risk incidents must be escalated. "
                "Automatic recovery is not permitted."
            ),
        }

    # Create a pending approval request.
    return request_human_approval(
        service_name=incident.get("service", "UnknownService"),
        action="restart_service",
        incident_id=incident_id,
    )


def execute_incident(incident: dict, max_steps: int = 5) -> dict:
    print("\n========== FAILURE TO ACTION AGENT ==========")

    # 1. Retrieve relevant SOP.
    print("\n[1] Retrieving relevant SOP knowledge...")

    query = (
        f"{incident.get('service', '')} "
        f"{incident.get('failure_type', '')} "
        f"{incident.get('description', '')}"
    )

    knowledge = retrieve_knowledge(query, top_k=1)

    sop_context = ""
    sop_source = None

    if knowledge:
        sop_context = knowledge[0]["document"]
        sop_source = knowledge[0]["source"]
        print(f"SOP retrieved: {sop_source}")
    else:
        print("No relevant SOP found.")

    # 2. Initialize agent state.
    completed_checks = []
    action_history = []
    decision = None
    final_status = "in_progress"

    # 3. Multi-step decision and execution loop.
    for step in range(1, max_steps + 1):

        print(f"\n[Step {step}] Agent evaluating next action...")

        decision = decide_next_action(
            incident,
            completed_checks,
            sop_context,
        )

        action = decision["action"]

        print(f"Selected action: {action}")
        print(f"Reason: {decision['reason']}")

        if action == "check_service_health":

            result = check_service_health(incident.get("service", "UnknownService"))

            action_history.append(result)
            completed_checks.append("service_health")

        elif action == "check_database_health":

            result = check_database_health()

            action_history.append(result)
            completed_checks.append("database_health")

        elif action in ["create_jira_ticket", "escalate_incident"]:

            ticket = create_jira_ticket(
                service_name=incident.get("service", "UnknownService"),
                failure_type=incident.get("failure_type", "UnknownFailure"),
                description=incident.get("description", ""),
            )

            alert = send_slack_alert(
                service_name=incident.get("service", "UnknownService"),
                message=(
                    f"Incident escalated. "
                    f"Ticket: {ticket['ticket_id']}. "
                    f"Risk: {incident.get('risk_level', 'Unknown')}"
                ),
            )

            action_history.extend([ticket, alert])
            final_status = "escalated"
            break

        elif action == "recommend_recovery":

            action_history.append(
                {
                    "tool": "recommend_recovery",
                    "status": "recommended",
                    "message": "Recovery requires human approval.",
                }
            )

            final_status = "awaiting_recovery_review"
            break

        else:

            action_history.append(
                {
                    "tool": action,
                    "status": "not_executed",
                    "message": "No execution handler is configured.",
                }
            )

            final_status = "stopped"
            break

    else:
        final_status = "max_steps_reached"

    return {
        "incident": incident,
        "sop_source": sop_source,
        "last_decision": decision,
        "completed_checks": completed_checks,
        "action_history": action_history,
        "final_status": final_status,
    }
