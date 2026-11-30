from datetime import datetime, timezone
from uuid import uuid4

# Temporary in-memory incident storage
incidents = {}


def create_incident(
    service_name: str, failure_type: str, description: str, risk_level: str
) -> dict:

    incident_id = str(uuid4())

    incident = {
        "incident_id": incident_id,
        "service_name": service_name,
        "failure_type": failure_type,
        "description": description,
        "risk_level": risk_level,
        "status": "NEW",
        "approval_status": "NOT_REQUIRED",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "history": [
            {
                "status": "NEW",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "message": "Incident created.",
            }
        ],
    }

    incidents[incident_id] = incident

    return incident


def update_incident_status(incident_id: str, new_status: str, message: str) -> dict:

    incident = incidents.get(incident_id)

    if incident is None:
        raise ValueError(f"Incident {incident_id} not found.")

    incident["status"] = new_status
    incident["updated_at"] = datetime.now(timezone.utc).isoformat()

    incident["history"].append(
        {
            "status": new_status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "message": message,
        }
    )

    return incident


def get_incident(incident_id: str) -> dict:
    return incidents.get(incident_id)


def list_incidents() -> list:
    return list(incidents.values())


def update_incident_approval_status(incident_id: str, approval_status: str) -> dict:

    incident = incidents.get(incident_id)

    if incident is None:
        raise ValueError(f"Incident {incident_id} not found.")

    incident["approval_status"] = approval_status
    incident["updated_at"] = datetime.now(timezone.utc).isoformat()

    return incident
