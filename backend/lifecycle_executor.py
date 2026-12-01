from knowledge_base.retriever import retrieve_knowledge

from backend.incident_manager import (
    create_incident,
    update_incident_status,
    get_incident,
)

from backend.agent_decision import (
    decide_next_action,
    decide_from_ai_analysis,
)

from backend.agent_tools import (
    check_service_health,
    check_database_health,
    create_jira_ticket,
    send_slack_alert,
)

from backend.approval_manager import request_human_approval
from backend.config import AI_MODE
from backend.ai_analyzer import analyze_failure


def execute_incident_lifecycle(
    incident: dict,
    approved: bool = False,
    max_steps: int = 5,
) -> dict:

    incident_record = create_incident(
        service_name=incident.get("service", "UnknownService"),
        failure_type=incident.get("failure_type", "UnknownFailure"),
        description=incident.get("description", ""),
        risk_level=incident.get("risk_level", "High"),
    )

    incident_id = incident_record["incident_id"]

    print("\n========== INCIDENT LIFECYCLE ==========")
    print("Incident ID:", incident_id)

    update_incident_status(
        incident_id,
        "ANALYZING",
        "Agent started incident analysis.",
    )

    # Retrieve SOP
    print("\n[1] Retrieving SOP...")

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
        print("SOP retrieved:", sop_source)
    else:
        print("No relevant SOP found.")

    # Initialize agent state
    completed_checks = []
    action_history = []
    decision = None
    ai_decision = None

    # Run AI analysis once, only in OpenAI mode
    if AI_MODE == "openai":
        print("\n[AI MODE] Analyzing incident with OpenAI...")

        try:
            ai_analysis = analyze_failure(incident)

            ai_decision = decide_from_ai_analysis(
                ai_analysis,
                sop_available=bool(sop_context.strip()),
            )

            action_history.append({
                "tool": "openai_failure_analysis",
                "result": ai_analysis.model_dump(),
            })

        except Exception as error:
            print(f"OpenAI analysis failed: {error}")

            ai_decision = {
                "action": "create_jira_ticket",
                "reason": (
                    "AI analysis failed. Escalation is required "
                    "instead of attempting recovery."
                ),
                "requires_human_approval": False,
                "sop_available": bool(sop_context.strip()),
            }

    # Agent execution loop
    for step in range(1, max_steps + 1):

        print(f"\n[Step {step}] Evaluating next action...")

        if AI_MODE == "openai":
            decision = ai_decision
        else:
            print(
                "\n[SIMULATED MODE] "
                "Using deterministic decision engine..."
            )

            decision = decide_next_action(
                incident,
                completed_checks,
                sop_context,
            )

        action = decision["action"]
        print("Selected action:", action)

        if action == "check_service_health":

            result = check_service_health(
                incident.get("service", "UnknownService")
            )

            action_history.append(result)
            completed_checks.append("service_health")

        elif action == "check_database_health":

            result = check_database_health()

            action_history.append(result)
            completed_checks.append("database_health")

        elif action in ["create_jira_ticket", "escalate_incident"]:

            ticket = create_jira_ticket(
                service_name=incident.get("service", "UnknownService"),
                failure_type=incident.get(
                    "failure_type", "UnknownFailure"
                ),
                description=incident.get("description", ""),
            )

            alert = send_slack_alert(
                service_name=incident.get("service", "UnknownService"),
                message=(
                    f"Incident {incident_id} has been escalated. "
                    f"Ticket: {ticket['ticket_id']}"
                ),
            )

            action_history.extend([ticket, alert])

            update_incident_status(
                incident_id,
                "ESCALATED",
                "Incident escalated through simulated Jira and Slack.",
            )

            break

        elif action == "recommend_recovery":

            approval = request_human_approval(
                service_name=incident.get("service", "UnknownService"),
                action="restart_service",
                incident_id=incident_id,
            )

            action_history.append({
                "tool": "human_approval",
                "result": approval,
            })

            print("Incident is waiting for human approval.")
            break

        else:

            update_incident_status(
                incident_id,
                "ESCALATED",
                f"Agent stopped: unsupported action {action}.",
            )

            break

    else:

        update_incident_status(
            incident_id,
            "ESCALATED",
            "Maximum agent steps reached.",
        )

    # Return incident result
    final_incident = get_incident(incident_id)

    result = {
        "incident": final_incident,
        "sop_source": sop_source,
        "last_decision": decision,
        "completed_checks": completed_checks,
        "action_history": action_history,
    }

    print("\n========== FINAL INCIDENT RESULT ==========")
    print("Incident ID:", incident_id)
    print("Final status:", final_incident["status"])
    print("Approval status:", final_incident["approval_status"])
    print("History entries:", len(final_incident["history"]))

    return result
