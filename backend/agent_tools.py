from datetime import datetime, timezone


def check_service_health(service_name: str, post_recovery: bool = False) -> dict:
    """Simulate checking application service health."""

    print(f"\nChecking health of {service_name}...")

    if post_recovery:
        return {
            "tool": "check_service_health",
            "service": service_name,
            "status": "healthy",
            "http_status": 200,
            "message": "Post-recovery health check passed.",
        }

    return {
        "tool": "check_service_health",
        "service": service_name,
        "status": "unhealthy",
        "http_status": 503,
        "message": "Service is returning HTTP 503.",
    }


def check_database_health() -> dict:
    """Simulate checking database connectivity."""

    print("\nChecking database health...")

    return {
        "tool": "check_database_health",
        "status": "unhealthy",
        "message": "Database connection pool timeout detected.",
    }


def create_jira_ticket(service_name: str, failure_type: str, description: str) -> dict:
    """Simulate creating an incident ticket."""

    ticket_id = "SIM-1001"

    print(f"\nCreating simulated Jira ticket: {ticket_id}")

    return {
        "tool": "create_jira_ticket",
        "ticket_id": ticket_id,
        "service": service_name,
        "failure_type": failure_type,
        "description": description,
        "status": "simulated",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def send_slack_alert(service_name: str, message: str) -> dict:
    """Simulate sending a Slack notification."""

    print(f"\nSending simulated Slack alert for {service_name}...")

    return {
        "tool": "send_slack_alert",
        "service": service_name,
        "message": message,
        "status": "simulated",
    }


def restart_service(service_name: str, approved: bool = False) -> dict:
    """Simulate a restart, requiring explicit approval."""

    if not approved:
        return {
            "tool": "restart_service",
            "service": service_name,
            "status": "blocked",
            "message": "Human approval is required before restart.",
        }

    # Even when approved, do not perform a real restart.
    return {
        "tool": "restart_service",
        "service": service_name,
        "status": "simulated",
        "message": ("Restart simulation completed. " "No real service was restarted."),
    }


if __name__ == "__main__":

    print("\n========== AGENT TOOLS TEST ==========")

    service_result = check_service_health("PaymentService")
    print(service_result)

    database_result = check_database_health()
    print(database_result)

    ticket_result = create_jira_ticket(
        service_name="PaymentService",
        failure_type="DatabaseTimeout",
        description="Database connection pool timeout with HTTP 503.",
    )
    print(ticket_result)

    alert_result = send_slack_alert(
        service_name="PaymentService",
        message="PaymentService is experiencing HTTP 503 errors.",
    )
    print(alert_result)

    restart_result = restart_service(service_name="PaymentService")
    print(restart_result)

    print("\n=====================================")
