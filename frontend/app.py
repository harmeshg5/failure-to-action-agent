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

if "failure_success_message" not in st.session_state:
    st.session_state.failure_success_message = None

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


def clear_failure_success_message():
    st.session_state.failure_success_message = None


# ---------------------------------
# Dashboard heading
# ---------------------------------

st.title("🤖 Failure to Action Agent")
st.caption("AI-powered incident detection, diagnosis and response")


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

with st.form("failure_form", clear_on_submit=True):

    # Row 1: Three dropdowns
    col1, col2, col3 = st.columns(3)

    with col1:
        service_name = st.selectbox(
            "Service",
            [
                "PaymentService",
                "OrderService",
                "NotificationService",
                "InventoryService",
            ],
        )

    with col2:
        error_type = st.selectbox(
            "Error Type",
            [
                "DatabaseTimeout",
                "ServiceUnavailable",
                "QueueProcessingFailure",
                "ConnectionError",
            ],
        )

    with col3:
        severity = st.selectbox(
            "Severity",
            ["Low", "Medium", "High", "Critical"],
        )

    # Row 2: Full-width description
    message = st.text_area(
        "Failure Description",
        placeholder="Describe the failure...",
        height=100,
    )

    # Row 3: Submit button and success message
    button_col, message_col = st.columns([1, 5])

    with button_col:
        submitted = st.form_submit_button(
            "🚀 Submit Failure",
            type="primary",
            use_container_width=True,
        )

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
                st.session_state.failure_success_message = (
                    f"Failure event submitted successfully! "
                    f"Service: {service_name} | Severity: {severity}"
                )

                if st.session_state.failure_success_message:
                    st.toast(
                        st.session_state.failure_success_message,
                        icon="✅",
                    )
                st.rerun()
    st.session_state.failure_success_message = None


st.markdown(
    """
    <style>
    div.stButton > button[kind="secondary"] {
        border: 1px solid #8B5CF6;
        color: #C4B5FD;
            background-color: #2E1065;
                border-radius: 10px;
                font-weight: 600;
                padding: 0.55rem 1rem;
                transition: all 0.2s ease;
            }

            div.stButton > button[kind="secondary"]:hover {
                background-color: #6D28D9;
                    color: white;
                    border-color: #A78BFA;
                    }
                    </style>
                    """,
    unsafe_allow_html=True,
)

if st.button(
    "▶ Run Demo: PaymentService Database Timeout",
    use_container_width=False,
):
    if not health:
        st.error("Backend is unavailable.")
    else:
        payload = {
            "event_id": str(uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "service_name": "PaymentService",
            "error_type": "DatabaseTimeout",
            "message": (
                "Database connection pool timeout. "
                "Payment requests are failing with HTTP 503."
            ),
            "severity": "High",
        }
        result = submit_failure(payload)
        if result:
            st.session_state.failure_success_message = (
                "Sample PaymentService database timeout submitted."
            )
            st.rerun()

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

    if st.button(
        "🔍 Execute Incident Lifecycle",
        on_click=clear_failure_success_message,
    ):
        selected_event_id = event_options[selected_event]

        with st.spinner("Agent is investigating the incident..."):
            result = execute_incident(selected_event_id)

        if result:
            incident_result = result.get("result", {})

            st.session_state.active_incident_id = incident_result.get(
                "incident", {}
            ).get("incident_id")

            st.session_state.approval_result = None

            incident = incident_result.get("incident", {})

            status = incident.get("status", "UNKNOWN")
            risk = incident.get("risk_level", "UNKNOWN")
            service = incident.get("service_name", "Unknown")
            incident_id = incident.get("incident_id", "Unknown")

            # ---------------------------------
            # INCIDENT STATUS
            # ---------------------------------

            st.divider()
            st.subheader("🎯 Incident Investigation Results")

            normalized_status = status.upper()

            if normalized_status == "ESCALATED":
                st.warning("🚨 Incident escalated for further investigation.")

            elif normalized_status == "PENDING_APPROVAL":
                st.warning("🙋 Incident is waiting for human approval.")

            elif normalized_status == "RECOVERED":
                st.success("✅ Incident recovery simulation completed.")

            else:
                st.info(f"Incident status: {status}")

            # ---------------------------------
            # INCIDENT OVERVIEW
            # ---------------------------------

            st.markdown("### Incident Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Service", service)
            col2.metric("Risk Level", risk.upper())
            col3.metric("Incident Status", status)
            col4.metric(
                "Workflow Duration",
                f"{incident_result.get('agent_analysis_duration_ms', 0):.2f} ms",
            )

            st.caption(f"Incident ID: {incident_id}")

            # ---------------------------------
            # FAILURE DETAILS
            # ---------------------------------

            with st.container(border=True):
                st.markdown("**⚠️ Failure Description**")
                st.write(incident.get("description", "No description available"))

            # ---------------------------------
            # AGENT DECISION
            # ---------------------------------

            decision = incident_result.get("last_decision", {})

            st.markdown("### 🧠 Agent Decision")

            with st.container(border=True):

                decision_action = decision.get("action", "Unknown")

                decision_reason = decision.get("reason", "No explanation available")

                st.markdown(f"**Selected Action:** `{decision_action}`")

                st.write(f"**Reasoning:** {decision_reason}")

                approval_required = decision.get("requires_human_approval", False)

                st.write(
                    "**Human Approval Required:** "
                    + ("Yes" if approval_required else "No")
                )

                with st.expander("View complete decision details"):
                    st.json(decision)

            # ---------------------------------
            # RETRIEVED SOP
            # ---------------------------------

            st.markdown("### 📚 Retrieved Knowledge / SOP")

            sop_source = incident_result.get("sop_source", "No SOP found")

            st.info(f"Knowledge source: {sop_source}")

            # ---------------------------------
            # HEALTH CHECKS
            # ---------------------------------

            completed_checks = incident_result.get("completed_checks", [])

            st.markdown("### 🩺 Health Checks")

            st.metric("Completed Checks", len(completed_checks))

            if completed_checks:
                for check in completed_checks:
                    st.write(f"✅ {check}")
            else:
                st.caption("No health checks recorded.")

            # ---------------------------------
            # ACTION HISTORY
            # ---------------------------------

            st.markdown("### ⚙️ Agent Action History")

            actions = incident_result.get("action_history", [])

            if actions:

                for index, action in enumerate(actions, start=1):

                    tool = action.get("tool", "Unknown Action")

                    if tool == "check_service_health":
                        title = "🔍 Service Health Check"
                        details = action.get("message", "")

                    elif tool == "check_database_health":
                        title = "🗄️ Database Health Check"
                        details = action.get("message", "")

                    elif tool == "human_approval":
                        title = "🙋 Human Approval"

                        approval = action.get("result", {})

                        approval_status = approval.get(
                            "approval_status", "Unknown"
                        ).upper()

                        details = (
                            f"Service: {approval.get('service', 'Unknown')}\n\n"
                            f"Requested Action: {approval.get('action', 'Unknown')}\n\n"
                            f"Approval Status: {approval_status}\n\n"
                            f"Details: {approval.get('message', '')}"
                        )

                    elif tool == "create_jira_ticket":
                        title = "📝 Jira Ticket Created"

                        details = (
                            f"Ticket ID: {action.get('ticket_id', 'N/A')}\n\n"
                            f"Service: {action.get('service', 'N/A')}\n\n"
                            f"Status: {action.get('status', 'N/A')}"
                        )

                    elif tool == "send_slack_alert":
                        title = "📢 Slack Alert Sent"
                        details = action.get("message", "")

                    elif tool == "restart_service":
                        title = "🔄 Service Restart"
                        details = action.get("message", "")

                    elif tool == "openai_failure_analysis":
                        title = "🧠 OpenAI Failure Analysis"
                        analysis = action.get("result", {})
                        details = (
                            f"Root Cause: {analysis.get('root_cause', 'N/A')}\n\n"
                            f"Suggested Action: {analysis.get('suggested_action', 'N/A')}\n\n"
                            f"Risk: {analysis.get('risk_level', 'N/A')}\n\n"
                            f"Confidence: {analysis.get('confidence', 'N/A')}"
                        )

                    else:
                        title = tool
                        details = str(action)

                    with st.expander(f"{index}. {title}", expanded=False):
                        st.write(details)

            else:
                st.caption("No agent actions recorded.")

else:
    st.info("Submit a failure event before executing an incident.")

st.divider()

active_incident_id = st.session_state.active_incident_id

# Check whether an approval request exists
approval = None

if active_incident_id:
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/incidents/{active_incident_id}/approval",
            timeout=10,
        )
        response.raise_for_status()
        approval = response.json().get("approval", {})

    except requests.RequestException:
        approval = None


# Display Human Approval only when approval is pending
if approval and approval.get("approval_status") == "pending":

    st.subheader("🙋 Human Approval")

    st.warning("This incident is waiting for your approval.")

    st.write(f"**Service:** {approval.get('service')}")
    requested_action = approval.get("action")
    if requested_action == "escalate_incident":
        st.write("**Requested action:** Approve Jira and Slack escalation")
    else:
        st.write("**Requested action:** Approve or reject service recovery")

    col1, col2 = st.columns(2)

    with col1:
        approval_label = (
            "✅ Approve Escalation"
            if approval.get("action") == "escalate_incident"
            else "✅ Approve Recovery"
        )
        if st.button(approval_label):
            result = submit_approval(active_incident_id, True)

            if result:
                st.session_state.approval_result = result
                st.session_state.active_incident_id = None
                st.rerun()

    with col2:
        rejection_label = (
            "❌ Reject Escalation"
            if approval.get("action") == "escalate_incident"
            else "❌ Reject Recovery"
        )
        if st.button(rejection_label):
            result = submit_approval(active_incident_id, False)

            if result:
                st.session_state.approval_result = result
                st.session_state.active_incident_id = None
                st.rerun()


# Display approval outcome after a decision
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
