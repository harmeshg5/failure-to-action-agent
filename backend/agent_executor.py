from backend.agent_tools import (
    check_service_health,
    restart_service,
)
from backend.approval_manager import request_human_approval


def request_recovery_for_incident(
    incident: dict,
    incident_id: str = None,
) -> dict:

    risk_level = incident.get("risk_level", "High").lower()

    # High-risk incidents must always be escalated.
    if risk_level in ["high", "critical"]:
        return request_human_approval(
            service_name=incident.get("service", "UnknownService"),
            action="escalate_incident",
            incident_id=incident_id,
        )

    if risk_level == "low":
        recovery = restart_service(
            incident.get("service", "UnknownService"),
            approved=True,
        )
        health = check_service_health(
            incident.get("service", "UnknownService"),
            post_recovery=True,
        )
        return {
            "status": "recovered",
            "recovery": recovery,
            "health_check": health,
        }

    # Create a pending approval request.
    return request_human_approval(
        service_name=incident.get("service", "UnknownService"),
        action="restart_service",
        incident_id=incident_id,
    )
