# SOP: Notification Queue Processing Failure

## Service
NotificationService

## Failure
Queue processing has stopped and messages are accumulating.

## Possible Causes
- Consumer process is stopped.
- Queue connection is unavailable.
- Consumer exception or processing error.
- Invalid messages are blocking processing.
- Downstream notification provider is unavailable.

## Investigation Steps
1. Check consumer process health.
2. Check queue depth and message age.
3. Review consumer logs for exceptions.
4. Verify queue connectivity.
5. Check downstream notification provider status.
6. Identify dead-letter or poison messages.

## Recovery Guidelines
- Confirm the consumer failure before restarting it.
- Investigate poison messages before retrying them.
- Avoid purging or deleting messages.
- Do not replay messages blindly because duplicate notifications may occur.

## Escalation
Escalate if message backlog continues growing or message processing cannot safely resume.

## Risk
Medium to high depending on notification backlog and business impact.
