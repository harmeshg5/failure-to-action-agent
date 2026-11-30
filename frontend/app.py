import streamlit as st
import requests
from datetime import datetime, timezone
from uuid import uuid4

# ---------------------------------
# Configuration
# ---------------------------------

API_BASE_URL = "http://127.0.0.1:8000"

if "active_incident_id" not in st.session_state:
    st.session_state.active_incident_id = None

if "approval_result" not in st.session_state:
    st.session_state.approval_result = None


st.set_page_config(
    page_title="Failure to Action Agent",
    page_icon="🤖",
    layout="wide",
)

# ---------------------------------
# API functions
# ---------------------------------


def check_backend_health():
    try:
        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=5,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def get_failures():
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/failures",
            timeout=5,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        st.error(f"Could not retrieve failures: {error}")
        return None


def submit_failure(failure_data):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/failures",
            json=failure_data,
            timeout=5,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        st.error(f"Could not submit failure: {error}")
        return None


def execute_incident(event_id):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/incidents/execute",
            json={
                "event_id": event_id,
                "approved": False,
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Could not execute incident: {error}")
        return None


def submit_approval(incident_id, approved):
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/incidents/{incident_id}/approval",
            json={"approved": approved},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Could not submit approval: {error}")
        return None


# ---------------------------------
# Dashboard heading
# ---------------------------------

st.title("🤖 Failure to Action Agent")
st.caption("AI-powered incident detection, diagnosis and response")

st.divider()

# ---------------------------------
# Backend status
# ---------------------------------

health = check_backend_health()

if health:
    st.success("Backend connected — API is healthy")
else:
    st.error("Backend disconnected — start FastAPI first")

# ---------------------------------
# Retrieve failure events
# ---------------------------------

failure_data = get_failures()

if failure_data:
    failures = failure_data.get("failures", [])
else:
    failures = []

# ---------------------------------
# Metrics
# ---------------------------------

st.subheader("Failure Event Overview")

total = len(failures)
critical = sum(1 for item in failures if item.get("severity", "").lower() == "critical")
high = sum(1 for item in failures if item.get("severity", "").lower() == "high")
other = total - critical - high

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Events", total)
col2.metric("Critical", critical)
col3.metric("High", high)
col4.metric("Other", other)

st.divider()

# ---------------------------------
# Submit a failure event
# ---------------------------------

st.subheader("Submit Failure Event")

with st.form("failure_form"):

    service_name = st.selectbox(
        "Service",
        [
            "PaymentService",
            "OrderService",
            "NotificationService",
            "InventoryService",
        ],
    )

    error_type = st.selectbox(
        "Error Type",
        [
            "DatabaseTimeout",
            "ServiceUnavailable",
            "QueueProcessingFailure",
            "ConnectionError",
        ],
    )

    severity = st.selectbox(
        "Severity",
        ["Low", "Medium", "High", "Critical"],
    )

    message = st.text_area(
        "Failure Description",
        placeholder="Describe the failure...",
    )

    submitted = st.form_submit_button("Submit Failure")

    if submitted:
        if not message.strip():
            st.warning("Please enter a failure description.")
        elif not health:
            st.error("Backend is unavailable.")
        else:
            payload = {
                "event_id": str(uuid4()),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "service_name": service_name,
                "error_type": error_type,
                "message": message,
                "severity": severity,
            }

            result = submit_failure(payload)

            if result:
                st.success("Failure event submitted successfully!")
                st.json(result)
                st.rerun()

st.divider()


# ---------------------------------
# Execute incident lifecycle
# ---------------------------------

st.divider()
st.subheader("🤖 Incident Investigation & Response")

if failures:
    event_options = {
        f"{item['service_name']} | {item['error_type']} | {item['severity']} | {item['event_id'][:8]}": item[
            "event_id"
        ]
        for item in failures
    }

    selected_event = st.selectbox(
        "Select a failure event to investigate",
        options=list(event_options.keys()),
    )

    if st.button("🔍 Execute Incident Lifecycle"):
        selected_event_id = event_options[selected_event]

        with st.spinner("Agent is investigating the incident..."):
            result = execute_incident(selected_event_id)

        if result:
            st.success("Incident lifecycle completed!")

            incident_result = result.get("result", {})
            st.session_state.active_incident_id = incident_result.get(
                "incident", {}
            ).get("incident_id")

            st.session_state.approval_result = None

            st.subheader("Incident Summary")
            incident = incident_result.get("incident", {})

            status = incident.get("status", "UNKNOWN")
            risk = incident.get("risk_level", "UNKNOWN")
            service = incident.get("service_name", "Unknown")
            incident_id = incident.get("incident_id", "Unknown")

            col1, col2, col3 = st.columns(3)

            col1.metric("Service", service)
            col2.metric("Risk Level", risk)
            col3.metric("Incident Status", status)

            st.caption(f"Incident ID: {incident_id}")

            st.markdown("**Failure Description**")
            st.info(incident.get("description", "No description available"))

            st.subheader("Agent Decision")
            st.json(incident_result.get("last_decision", {}))

            st.subheader("Retrieved SOP")
            st.write(incident_result.get("sop_source", "No SOP found"))

            st.subheader("Completed Health Checks")
            st.write(incident_result.get("completed_checks", []))

            st.subheader("Action History")
            actions = incident_result.get("action_history", [])

            if actions:
                for action in actions:
                    tool = action.get("tool", "Unknown Action")

                    if tool == "check_service_health":
                        title = "🔍 Service Health Check"
                        details = action.get("message", "")

                    elif tool == "check_database_health":
                        title = "🗄️ Database Health Check"
                        details = action.get("message", "")

                    elif tool == "human_approval":
                        title = "✅ Human Approval"
                        approval = action.get("result", "")
                        approval_status = approval.get(
                            "approval_status", "Unknown"
                        ).upper()
                        service = approval.get("service", "Unknown")
                        requested_action = approval.get("action", "Unknown")
                        message = approval.get("message", "")
                        details = (
                            f"**Service:** {service}\n\n"
                            f"**Requested Action:** {requested_action}\n\n"
                            f"**Approval Status:** {approval_status}\n\n"
                            f"**Details:** {message}"
                        )

                    elif tool == "create_jira_ticket":
                        title = "📝 Jira Ticket Created"
                        details = (
                            f"Ticket ID: {action.get('ticket_id', 'N/A')}\n\n"
                            f"Service: {action.get('service', 'N/A')}\n\n"
                            f"Status: {action.get('status', 'N/A')}\n\n"
                        )
                    elif tool == "send_slack_alert":
                        title = "📢 Slack Alert Sent"
                        details = action.get("message", "")

                    elif tool == "restart_service":
                        title = "🔄 Service Restart"
                        details = action.get("message", "")

                    else:
                        title = tool
                        details = str(action)

                    with st.expander(title, expanded=True):
                        st.write(details)


else:
    st.info("Submit a failure event before executing an incident.")

st.divider()
st.subheader("🙋 Human Approval")

active_incident_id = st.session_state.active_incident_id

if active_incident_id:
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/incidents/{active_incident_id}/approval",
            timeout=10,
        )
        response.raise_for_status()
        approval = response.json().get("approval", {})

        if approval.get("approval_status") == "pending":
            st.warning("This incident is waiting for your approval.")

            st.write(f"**Service:** {approval.get('service')}")
            st.write(f"**Requested action:** {approval.get('action')}")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("✅ Approve Recovery"):
                    result = submit_approval(active_incident_id, True)
                    if result:
                        st.session_state.approval_result = result
                        st.session_state.active_incident_id = None
                        st.rerun()

            with col2:
                if st.button("❌ Reject Recovery"):
                    result = submit_approval(active_incident_id, False)
                    if result:
                        st.session_state.approval_result = result
                        st.session_state.active_incident_id = None
                        st.rerun()

        else:
            st.info("This approval request has already been resolved.")

    except requests.RequestException:
        st.info("No active approval request is available.")

if st.session_state.approval_result:
    approval_result = st.session_state.approval_result

    st.subheader("Approval Outcome")
    st.success(approval_result.get("message", "Approval decision processed."))

    if approval_result.get("recovery"):
        st.write("**Recovery Result**")
        st.json(approval_result["recovery"])

    if approval_result.get("ticket"):
        st.write("**Escalation Ticket**")
        st.json(approval_result["ticket"])

# ---------------------------------
# Display failure events
# ---------------------------------

st.subheader("Recent Failure Events")

if failures:
    st.dataframe(
        failures,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No failure events received yet.")

# ---------------------------------
# Sidebar
# ---------------------------------

st.sidebar.title("Navigation")
st.sidebar.markdown("🏠 Dashboard")
st.sidebar.markdown("📋 Failure Events")
st.sidebar.markdown("⚙️ Agent Settings")

if st.sidebar.button("Refresh Dashboard"):
    st.rerun()
