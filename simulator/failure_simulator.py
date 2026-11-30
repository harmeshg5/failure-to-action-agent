import random
from datetime import datetime, timezone

import requests

BACKEND_URL = "http://127.0.0.1:8000/api/failures"


FAILURE_SCENARIOS = [
    {
        "service_name": "PaymentService",
        "error_type": "DatabaseTimeout",
        "message": (
            "Database connection pool timeout. "
            "Payment requests are failing with HTTP 503."
        ),
        "severity": "high",
    },
    {
        "service_name": "OrderService",
        "error_type": "ServiceUnavailable",
        "message": (
            "Order API is returning HTTP 503. " "Service is temporarily unavailable."
        ),
        "severity": "high",
    },
    {
        "service_name": "NotificationService",
        "error_type": "QueueProcessingFailure",
        "message": (
            "Notification queue processing has stopped. " "Messages are accumulating."
        ),
        "severity": "medium",
    },
    {
        "service_name": "InventoryService",
        "error_type": "ConnectionError",
        "message": (
            "Inventory service cannot connect " "to the downstream dependency."
        ),
        "severity": "critical",
    },
]


def generate_failure_event():
    scenario = random.choice(FAILURE_SCENARIOS)

    failure_event = scenario.copy()

    failure_event["event_id"] = (
        f"INC-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    )

    failure_event["timestamp"] = datetime.now(timezone.utc).isoformat()

    return failure_event


def send_failure_to_backend(failure_event):
    print("\nSending failure event to backend...")

    try:
        response = requests.post(BACKEND_URL, json=failure_event, timeout=10)

        print(f"HTTP Status: {response.status_code}")

        if response.status_code == 200:
            print("Failure event accepted successfully!")
            print("Backend response:")
            print(response.json())
        else:
            print("Backend rejected the event.")
            print(response.text)

    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to the backend.")
        print("Make sure FastAPI is running on port 8000.")

    except requests.exceptions.Timeout:
        print("ERROR: Request timed out.")

    except requests.exceptions.RequestException as error:
        print(f"ERROR: Failed to send event: {error}")


def simulate_failure():
    failure_event = generate_failure_event()

    print("\n========== SIMULATED FAILURE ==========")
    print(f"Event ID    : {failure_event['event_id']}")
    print(f"Service     : {failure_event['service_name']}")
    print(f"Error Type  : {failure_event['error_type']}")
    print(f"Severity    : {failure_event['severity']}")
    print(f"Timestamp   : {failure_event['timestamp']}")
    print(f"Message     : {failure_event['message']}")
    print("===================================")

    send_failure_to_backend(failure_event)


if __name__ == "__main__":
    simulate_failure()
