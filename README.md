# Failure to Action Agent

**AI-Assisted Incident Detection, Diagnosis, Decision-Making and Response**

## 1. Project Overview

Failure to Action Agent is an incident-response automation prototype designed to help identify, investigate, and respond to application failures.

Instead of simply reporting that a service has failed, the system follows an incident-response workflow:

1. Receives a failure event.
2. Investigates service and database health.
3. Identifies relevant operational procedures using Retrieval-Augmented Generation (RAG).
4. Evaluates incident risk.
5. Recommends an appropriate action.
6. Requests human approval before recovery actions.
7. Requests approval before high-risk escalation actions through simulated Jira and Slack integrations.

The goal is to make incident response more consistent, explainable, and safer.

## 2. Problem Statement

In production environments, application failures can affect business operations, customer experience, and service availability.

Traditional monitoring systems often identify failures but still require engineers to investigate the cause, locate operational procedures, decide what action to take, and coordinate escalation.

Failure to Action Agent demonstrates how an agent-style system can assist with these activities through automated investigation, knowledge retrieval, risk-based decisions, and controlled action execution.

## 3. Key Features

- **Failure Event Simulation:** Accepts dashboard/API events and includes a dashboard sample-timeout trigger plus a CLI simulator.
- **Incident Investigation:** Performs simulated service and database health checks.
- **AI-Assisted Analysis:** Includes a structured failure-analysis module.
- **Knowledge Retrieval (RAG):** Retrieves relevant SOP documents using ChromaDB and local embeddings.
- **Risk-Based Decision Engine:** Selects actions based on incident severity and available SOP guidance.
- **Human-in-the-Loop Approval:** Requires approval for medium-risk recovery while low-risk pre-approved recovery can execute after checks.
- **Incident Escalation:** Creates simulated Jira tickets and sends simulated Slack alerts.
- **Incident Lifecycle Management:** Tracks incident status, approval decisions, and action history.
- **Streamlit Dashboard:** Provides a graphical interface to submit and investigate failure events.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| Backend API | FastAPI |
| API server | Uvicorn |
| Frontend | Streamlit |
| Data validation | Pydantic |
| Knowledge base | ChromaDB |
| Local embeddings | all-MiniLM-L6-v2 |
| Agent orchestration | Custom Python lifecycle and decision logic |
| AI analysis module | OpenAI API integration |
| Automated testing | Pytest |
| HTTP communication | Requests |

## 5. System Architecture

The application follows an agent-style incident-response workflow:

**Observe → Investigate → Retrieve Knowledge → Decide → Act → Evaluate**

### Workflow

1. A failure event is submitted through the dashboard.
2. FastAPI receives and stores the event.
3. The incident lifecycle executor starts the investigation.
4. The system checks service and database health.
5. ChromaDB retrieves relevant SOP guidance.
6. The decision engine evaluates incident risk and available knowledge.
7. The system requests human approval before recovery or high/critical-risk escalation actions.
8. The dashboard displays the incident outcome and action history.

### Risk-Based Safety Rules

| Risk level | Decision | Human approval |
|---|---|---|
| Low | Execute pre-approved recovery | Not required |
| Medium | Run checks, then recommend recovery | Required before recovery |
| High | Request approval before escalation | Required before Jira/Slack actions |
| Critical | Request approval before escalation | Required before Jira/Slack actions |

High- and critical-risk incidents are not automatically recovered or escalated.
Jira ticket and Slack alert actions require explicit human approval.

## 6. Project Structure

```text
failure-to-action-agent/
│
├── backend/
│   ├── agent_decision.py
│   ├── agent_executor.py
│   ├── agent_tools.py
│   ├── ai_analyzer.py
│   ├── approval_manager.py
│   ├── incident_manager.py
│   ├── lifecycle_executor.py
│   ├── main.py
│   └── models.py
│
├── frontend/
│   └── app.py
│
├── knowledge_base/
│   ├── documents/
│   │   ├── notification_queue_failure.md
│   │   ├── payment_database_timeout.md
│   │   └── service_503.md
│   ├── ingest.py
│   └── retriever.py
│
├── simulator/
│   └── failure_simulator.py
│
├── tests/
│   └── ...
│
├── .streamlit/
│   └── config.toml
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 7. Prerequisites

Install the following before running the project:

- Python 3.12
- Git
- Visual Studio Code or another Python editor
- A web browser

## 8. Installation and Setup

### Step 1: Clone the repository

```bash
git clone [GITHUB REPOSITORY](https://github.com/harmeshg5/failure-to-action-agent)
cd failure-to-action-agent
```

### Step 2: Create a Python virtual environment

For Windows PowerShell:

```powershell
py -3.12 -m venv .venv312
```

### Step 3: Activate the environment

```powershell
.\.venv312\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5: Prepare the knowledge base

Run:

```powershell
python -m knowledge_base.ingest
```

This indexes the SOP documents into the local ChromaDB knowledge base.

The embedding model may need to be downloaded the first time it runs.

### Step 6: Configure AI mode

The default configuration uses the deterministic local decision workflow and
does not call an AI service:

```powershell
Copy-Item .env.example .env
```

To enable OpenAI analysis, set `AI_MODE=openai` and provide `OPENAI_API_KEY`.
Keep `.env` out of source control.

### Optional: Send a simulated failure from the CLI

With the backend running, use another terminal in the project directory:

```powershell
python -m simulator.failure_simulator
```

The simulator selects and submits one of its predefined failure events.

## 9. Running the Application

The application requires two terminal windows.

### Terminal 1: Start the backend

Activate the virtual environment and run:

```powershell
python -m uvicorn backend.main:app --reload
```

Backend API:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### Terminal 2: Start the frontend

Activate the same virtual environment and run:

```powershell
streamlit run frontend/app.py
```

Open the dashboard:

http://localhost:8501

## 10. How to Use the Application

1. Open the Streamlit dashboard.
2. Confirm that the backend health indicator is green.
3. Submit a failure event by selecting a service, failure type, severity, and description.
4. Select the submitted event from the incident investigation dropdown.
5. Click **Execute Incident Lifecycle**.
6. Review the agent's decision, retrieved SOP, health checks, and action history.
7. For medium-risk recovery recommendations, approve or reject the proposed recovery.
8. For high- and critical-risk incidents, approve or reject the proposed Jira/Slack escalation. No Jira/Slack action runs before approval.

## 11. Human Approval and Safety

The prototype implements human approval for medium-risk recovery and high/critical escalation.

- Low-risk incidents can execute a pre-approved recovery procedure after health checks.
- Medium-risk incidents can receive recovery recommendations and require explicit human approval.
- Rejected medium-risk recovery requests are escalated through simulated Jira and Slack actions.
- High- and critical-risk incidents require explicit approval before Jira/Slack escalation actions.
- Rejecting a high/critical escalation does not create a ticket or send an alert.
- Missing SOP guidance results in a human-approval request before escalation.

These controls demonstrate how automation can be balanced with operational safety.

## 12. Integrations and Simulation Disclaimer

This project is a functional prototype.

The following actions are simulated:

- Service restart
- Jira ticket creation
- Slack notification
- Service health checks
- Database health checks

No real production service is restarted, no real Jira ticket is created, and no real Slack message is sent.

Only Jira and Slack simulation tools are present; Microsoft Teams and GitHub integrations are not implemented. The OpenAI analysis module is optional. The default workflow uses deterministic decision logic and local knowledge retrieval and does not require an OpenAI API call.

Incident and approval records are held in memory and are lost when the backend restarts. The dashboard's workflow duration is not a manual-versus-agent response-time comparison; no manual baseline has been measured, so the project makes no time-saving claim.

## 13. Running Automated Tests

Run the test suite:

```powershell
python -m pytest tests -v
```

Generate a coverage report:

```powershell
python -m pytest tests --cov=backend --cov=knowledge_base --cov=frontend --cov-report=term-missing
```

The project currently passes automated tests covering:

- Agent safety decisions
- Approval requests and resolution
- Incident lifecycle
- Backend API behavior
- Escalation handling
- Recovery approval and rejection
- RAG ingestion and retrieval
- OpenAI analysis with isolated mocks
- Streamlit dashboard startup

## 14. Project Objective

Failure to Action Agent demonstrates how AI-assisted investigation, knowledge retrieval, risk-based decisions, and human approval can work together to improve incident-response workflows.

**Detect the failure. Understand the cause. Decide safely. Take action.**

---

*Developed as a hackathon project.*
