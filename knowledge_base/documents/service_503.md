# SOP: Service HTTP 503 Investigation

## Failure
A service is returning HTTP 503 Service Unavailable.

## Possible Causes
- Application is unhealthy.
- Dependency is unavailable.
- Resource exhaustion.
- Service startup or deployment failure.
- Load balancer cannot reach healthy instances.

## Investigation Steps
1. Check service health endpoint.
2. Review application error logs.
3. Verify dependent services.
4. Check CPU and memory utilization.
5. Review recent deployment or configuration changes.
6. Verify available healthy instances.

## Recovery Guidelines
- Identify the root cause before recovery.
- Rollback may be considered if the failure began after a deployment.
- Restart only after confirming restart safety and approval.
- Do not repeatedly restart unhealthy services without diagnosis.

## Escalation
Escalate to the service owner if the service remains unavailable or multiple dependencies are affected.

## Risk
High. Service unavailability may affect downstream consumers.
