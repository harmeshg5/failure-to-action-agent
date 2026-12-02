# Failure to Action Agent
## User Guide — How to Run the Application

This guide explains how to start and use the Failure to Action Agent application through its graphical dashboard.

No programming knowledge is required to use the dashboard once the application has been installed and configured.

For a new installation, first follow the Python environment, dependency, and
`.env` setup instructions in the README. Then prepare the local knowledge base:

```powershell
python -m knowledge_base.ingest
```

---

## 1. What Do You Need?

Before starting, make sure you have:

- A Windows computer.
- The Failure to Action Agent project folder.
- Python 3.12 installed.
- An internet connection for initial dependency and embedding-model downloads.
- Visual Studio Code or Windows PowerShell.

**Note:** The application runs locally on your computer. You do not need to deploy it to a cloud server for this demonstration.

## 2. Open the Project Folder

1. Open File Explorer.
2. Navigate to the folder where the project is stored.
3. Open the `failure-to-action-agent` folder.

Example:

`F:\Hackathon Project\failure-to-action-agent`

You should see folders such as:

- backend
- frontend
- knowledge_base
- simulator
- tests

## 3. Start the Backend Application

The backend is the engine that receives failure events, investigates incidents, retrieves SOP documents, and makes decisions.

### Step 1: Open a terminal

Open the project folder in Visual Studio Code.

Select:

**Terminal → New Terminal**

Alternatively, open PowerShell and navigate to the project folder.

### Step 2: Activate the Python environment

Run:

```powershell
.\.venv312\Scripts\Activate.ps1
```

You should see `(.venv312)` at the beginning of your terminal prompt.

### Step 3: Start the backend

Run:

```powershell
python -m uvicorn backend.main:app --reload
```

Wait until you see a message indicating that the application has started.

The backend is now available at:

http://127.0.0.1:8000

**Important:** Keep this terminal open while using the application.

## 4. Start the Frontend Dashboard

The frontend is the graphical interface through which users interact with the agent.

### Step 1: Open another terminal

In Visual Studio Code, select:

**Terminal → New Terminal**

Do not close the backend terminal.

### Step 2: Activate the same Python environment

Run:

```powershell
.\.venv312\Scripts\Activate.ps1
```

### Step 3: Start the dashboard

Run:

```powershell
streamlit run frontend/app.py
```

Wait until Streamlit displays its local URL.

Usually:

http://localhost:8501

### Step 4: Open the dashboard

Open Google Chrome, Microsoft Edge, or another web browser.

Enter:

http://localhost:8501

The Failure to Action Agent dashboard should now appear.

## 5. Understand the Dashboard

The dashboard contains the following sections:

### Backend Health

Shows whether the backend application is available.

A healthy status means the dashboard can communicate with the backend.

### Failure Event Metrics

Displays a summary of submitted failure events, including their severity.

### Submit Failure Event

Allows you to create a simulated application failure.

You can select:

- Service name
- Failure type
- Severity
- Failure description

Click **Submit Failure** to register the event.

A success message confirms that the backend received the event.

You can also click **Trigger Sample Database Timeout** to submit a predefined
PaymentService HTTP 503/database timeout event.

Alternatively, with the backend running, open a project terminal and run:

```powershell
python -m simulator.failure_simulator
```

This submits one randomly selected event from the simulator's predefined
scenarios.

### Recent Failure Events

Displays previously submitted failure events.

### Incident Investigation & Response

This is where the agent investigates a selected failure event.

Select an event from the dropdown and click:

**Execute Incident Lifecycle**

The agent will investigate the incident and display:

- Incident status
- Risk level
- Failure description
- Agent decision
- Retrieved SOP source
- Completed health checks
- Action history
- Total incident-workflow duration (not a manual-versus-agent comparison)

## 6. How to Demonstrate a Low-Risk Pre-Approved Recovery

Example: OrderService service unavailable.

1. Submit an `OrderService` failure with severity `Low`.
2. Execute the incident lifecycle.
3. The agent completes service/database health checks and retrieves the SOP.
4. Because the incident is low risk and has pre-approved recovery guidance,
   the agent executes a simulated restart.
5. The dashboard displays a post-recovery health check and `RECOVERED` status.

No human approval is requested for this low-risk path.

## 7. How to Demonstrate a Critical Incident

Example: PaymentService database timeout.

1. Navigate to Submit Failure Event.
2. Select `PaymentService`.
3. Select `DatabaseTimeout`.
4. Set severity to `High` or `Critical`.
5. Enter a realistic failure description.
6. Click Submit Failure.
7. Select the newly submitted event from the investigation dropdown.
8. Click Execute Incident Lifecycle.

### Expected Result

The agent investigates the failure, retrieves the relevant SOP, completes the
health checks, and displays an approval request.

The incident status becomes `PENDING_APPROVAL`. In the Human Approval section:

- Select **Approve Escalation** to approve the proposed Jira/Slack escalation.
- Select **Reject Escalation** to reject the escalation. The incident is marked
  rejected; no Jira ticket or Slack alert is sent.

No Jira ticket or Slack alert is sent before this approval decision.

## 8. How to Demonstrate Human-Approved Recovery

Example: NotificationService queue processing failure.

1. Navigate to Submit Failure Event.
2. Select `NotificationService`.
3. Select `QueueProcessingFailure`.
4. Set severity to `Medium`.
5. Enter a realistic failure description.
6. Click Submit Failure.
7. Select the newly submitted event.
8. Click Execute Incident Lifecycle.

### Expected Result

The agent investigates the failure and retrieves the relevant notification queue SOP.

It recommends recovery but does not immediately execute it.

The incident status becomes:

`PENDING_APPROVAL`

### Approve Recovery

Click **Approve Recovery**.

The application executes a simulated service restart and displays the recovery result.

### Reject Recovery

Alternatively, click **Reject Recovery**.

The incident is escalated with a simulated Jira ticket and Slack notification.

## 9. Understanding Incident Statuses

| Status | Meaning |
|---|---|
| NEW | Incident has been created. |
| ANALYZING | Agent is investigating the failure. |
| PENDING_APPROVAL | Waiting for approval of recovery or high/critical escalation. |
| APPROVED | Human approved the requested recovery or escalation action. |
| REJECTED | Human rejected the request. Rejected recovery is escalated; rejected high/critical escalation sends no ticket or alert. |
| RECOVERED | Simulated recovery has completed. |
| ESCALATED | Incident has been escalated for further investigation. |

## 10. How to Stop the Application

When you finish the demonstration:

1. Return to the backend terminal.
2. Press `Ctrl + C`.
3. Return to the frontend terminal.
4. Press `Ctrl + C`.

Both application processes will stop.

You can close the browser after stopping the application.

## 11. Troubleshooting

### Problem: Dashboard says Backend Unavailable

**Solution:**

- Check whether the backend terminal is still running.
- Confirm that the backend is running on port 8000.
- Restart the backend if necessary.

### Problem: Dashboard does not open

**Solution:**

- Confirm that Streamlit is running.
- Open `http://localhost:8501`.
- Check whether another application is already using port 8501.

### Problem: Python command is not recognized

**Solution:**

- Verify that Python 3.12 is installed.
- Activate the `.venv312` virtual environment.
- Try running `python --version`.

### Problem: Knowledge base is empty or SOP retrieval fails

**Solution:**

Open a terminal in the project folder, activate the virtual environment, and run:

```powershell
python -m knowledge_base.ingest
```

Wait for document indexing to complete, then restart the backend.

## 12. Important Notes

- This is a hackathon prototype.
- Failure events and health checks are simulated.
- Service restart actions are simulated.
- Jira tickets and Slack alerts are simulated.
- Microsoft Teams and GitHub integrations are not implemented.
- No actual production service is restarted.
- No real Jira ticket or Slack notification is created.
- The default deterministic workflow runs without a live OpenAI API call. OpenAI mode requires a configured API key.
- Incident and approval records are in memory and are cleared when the backend restarts.
- The displayed workflow duration is not a measured comparison with manual response time; no time-saving claim is made.

---

## Quick Start Summary

| Step | Command |
|---|---|
| Activate environment | `.\.venv312\Scripts\Activate.ps1` |
| Start backend | `python -m uvicorn backend.main:app --reload` |
| Open second terminal | Keep backend running |
| Activate environment again | `.\.venv312\Scripts\Activate.ps1` |
| Start frontend | `streamlit run frontend/app.py` |
| Open dashboard | `http://localhost:8501` |

**Failure to Action Agent**

*Detect the failure. Understand the cause. Decide safely. Take action.*