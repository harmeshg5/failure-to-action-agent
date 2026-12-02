from datetime import datetime, timezone
from fastapi import FastAPI
from backend.models import FailureEvent
from pydantic import BaseModel
from backend.lifecycle_executor import execute_incident_lifecycle
from fastapi import HTTPException
from backend.approval_manager import (
    get_pending_approval,
    resolve_approval,
)
from backend.agent_tools import (
    restart_service,
    create_jira_ticket,
    send_slack_alert,
    check_service_health,
)


class ApprovalDecision(BaseModel):
    approved: bool


class ExecuteIncidentRequest(BaseModel):
    event_id: str
    approved: bool = False


app = FastAPI(
    title="Failure to Action Agent",
    description="An API to handle failure events and take appropriate actions.",
    version="0.1.0",
)

# Temporary in-memory storage for received failure events
failure_events = []


@app.get("/")
def root():
    return {"message": "Welcome to the Failure to Action Agent API!"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Failure to Action Agent",
    }


@app.post("/api/failures")
def receive_failure(failure: FailureEvent):
    failure_record = failure.model_dump()
    failure_record["received_at"] = datetime.now(timezone.utc).isoformat()
    failure_events.append(failure_record)

    return {
        "status": "failure_received",
        "message": "Failure event has been received and recorded.",
        "service_name": failure_record["service_name"],
        "severity": failure_record["severity"],
        "received_at": failure_record["received_at"],
        "event_id": failure_record["event_id"],
    }


@app.get("/api/failures")
def list_failures():
    return {
        "total": len(failure_events),
        "status": "success",
        "message": "List of received failure events.",
        "failures": failure_events,
    }


@app.post("/api/incidents/execute")
def execute_incident(request: ExecuteIncidentRequest):

    # Find the previously submitted failure event
    failure = next(
        (item for item in failure_events if item["event_id"] == request.event_id),
        None,
    )

    if failure is None:
        return {
            "status": "error",
            "message": "Failure event not found.",
        }

    # Translate API fields into lifecycle executor fields
    incident = {
        "service": failure["service_name"],
        "failure_type": failure["error_type"],
        "description": failure["message"],
        "risk_level": failure["severity"],
    }

    # Execute the existing agent lifecycle
    result = execute_incident_lifecycle(
        incident,
    )

    return {
        "status": "success",
        "message": "Incident lifecycle executed.",
        "result": result,
    }


@app.get("/api/incidents/{incident_id}/approval")
def get_incident_approval(incident_id: str):

    approval = get_pending_approval(incident_id)

    if approval is None:
        raise HTTPException(
            status_code=404,
            detail="No approval request found for this incident.",
        )

    return {
        "status": "success",
        "approval": approval,
    }


@app.post("/api/incidents/{incident_id}/approval")
def submit_incident_approval(
    incident_id: str,
    decision: ApprovalDecision,
):

    approval = get_pending_approval(incident_id)

    if approval is None:
        raise HTTPException(
            status_code=404,
            detail="No approval request found for this incident.",
        )

    result = resolve_approval(
        incident_id=incident_id,
        approved=decision.approved,
    )

    if result.get("status") == "error":
        raise HTTPException(
            status_code=409,
            detail=result["message"],
        )

    # Execute recovery only after explicit approval.
    if decision.approved:

        if approval["action"] == "escalate_incident":
            from backend.incident_manager import update_incident_status

            ticket = create_jira_ticket(
                service_name=approval["service"],
                failure_type="HumanApprovedEscalation",
                description="Human operator approved escalation for a high/critical-risk incident.",
            )
            alert = send_slack_alert(
                service_name=approval["service"],
                message=(
                    f"Human-approved escalation for incident {incident_id}. "
                    f"Ticket: {ticket['ticket_id']}"
                ),
            )
            update_incident_status(
                incident_id,
                "ESCALATED",
                "Human approved escalation. Jira ticket and Slack alert sent.",
            )
            return {
                "status": "success",
                "message": "Escalation approved and completed.",
                "approval": result,
                "ticket": ticket,
                "alert": alert,
            }

        recovery = restart_service(
            approval["service"],
            approved=True,
        )

        health = check_service_health(
            approval["service"],
            post_recovery=True,
        )

        if recovery.get("status") == "simulated" and health.get("status") == "healthy":
            from backend.incident_manager import update_incident_status

            update_incident_status(
                incident_id,
                "RECOVERED",
                "Approved simulated recovery completed and post-recovery health passed.",
            )
        elif health.get("status") != "healthy":
            from backend.incident_manager import update_incident_status

            ticket = create_jira_ticket(
                service_name=approval["service"],
                failure_type="PostRecoveryHealthFailure",
                description="Post-recovery health check failed.",
            )
            send_slack_alert(
                service_name=approval["service"],
                message=(
                    f"Incident {incident_id} failed post-recovery health check. "
                    f"Ticket: {ticket['ticket_id']}"
                ),
            )
            update_incident_status(
                incident_id,
                "ESCALATED",
                "Post-recovery health check failed; incident escalated.",
            )

        return {
            "status": "success",
            "message": "Approval granted. Simulated recovery executed.",
            "approval": result,
            "recovery": recovery,
            "health_check": health,
        }

    # A rejected recovery is escalated according to the recovery workflow.
    # A rejected high-risk escalation must not trigger those same actions.
    if approval["action"] == "escalate_incident":
        from backend.incident_manager import update_incident_status

        update_incident_status(
            incident_id,
            "REJECTED",
            "Human rejected the proposed escalation. No Jira ticket or Slack alert was sent.",
        )
        return {
            "status": "success",
            "message": "Escalation rejected. No escalation actions were taken.",
            "approval": result,
        }

    # Recovery rejection: escalate instead.
    ticket = create_jira_ticket(
        service_name=approval["service"],
        failure_type="RecoveryRejected",
        description="Human operator rejected the proposed recovery action.",
    )

    alert = send_slack_alert(
        service_name=approval["service"],
        message=(
            f"Recovery rejected for incident {incident_id}. "
            f"Escalated to operations. Ticket: {ticket['ticket_id']}"
        ),
    )

    from backend.incident_manager import update_incident_status

    update_incident_status(
        incident_id,
        "ESCALATED",
        "Recovery rejected. Incident escalated to operations.",
    )

    return {
        "status": "success",
        "message": "Recovery rejected. Incident escalated.",
        "approval": result,
        "ticket": ticket,
        "alert": alert,
    }
