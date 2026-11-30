from backend.incident_manager import (
    update_incident_status,
    update_incident_approval_status,
)

# Temporary in-memory store for pending approvals
pending_approvals = {}


def request_human_approval(
    service_name: str,
    action: str,
    incident_id: str = None,
) -> dict:

    print("\n========== HUMAN APPROVAL REQUEST ==========")
    print(f"Service: {service_name}")
    print(f"Requested action: {action}")

    # Create the approval request
    approval_request = {
        "incident_id": incident_id,
        "service": service_name,
        "action": action,
        "approval_status": "pending",
        "message": "Waiting for human approval.",
    }

    # Store pending approval
    if incident_id:
        pending_approvals[incident_id] = approval_request

        update_incident_status(
            incident_id,
            "PENDING_APPROVAL",
            f"Human approval requested for {action}.",
        )

        update_incident_approval_status(
            incident_id,
            "PENDING",
        )

    print("Approval decision: PENDING")

    return approval_request


def get_pending_approval(incident_id: str) -> dict | None:
    return pending_approvals.get(incident_id)


def resolve_approval(
    incident_id: str,
    approved: bool,
) -> dict:

    approval_request = pending_approvals.get(incident_id)

    if approval_request is None:
        return {
            "status": "error",
            "message": "No pending approval found for this incident.",
        }

    if approval_request["approval_status"] != "pending":
        return {
            "status": "error",
            "message": "This approval has already been resolved.",
        }

    if approved:
        status = "approved"
        incident_status = "APPROVED"
        message = "Human approval granted."
    else:
        status = "rejected"
        incident_status = "REJECTED"
        message = "Human approval was rejected."

    # Update approval record
    approval_request["approval_status"] = status
    approval_request["message"] = message

    # Update incident records
    update_incident_approval_status(
        incident_id,
        status.upper(),
    )

    update_incident_status(
        incident_id,
        incident_status,
        message,
    )

    print(f"Approval decision: {status.upper()}")

    return approval_request
