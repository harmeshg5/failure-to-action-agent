# SOP: PaymentService Database Connection Timeout

## Service
PaymentService

## Failure
Database connection timeout. Payment requests are failing with HTTP 503.

## Possible Causes
- Database is unreachable.
- Database connection pool is exhausted.
- Database response time has increased.
- Connection pool configuration is insufficient.
- A recent deployment introduced excessive database connections.

## Investigation Steps
1. Verify database connectivity.
2. Review database response latency.
3. Check active database connections.
4. Check PaymentService connection pool utilization.
5. Review application logs for connection acquisition timeout.
6. Review recent deployment changes.

## Recovery Guidelines
- If the database is unavailable, escalate to the database support team.
- If connection pool utilization is high, investigate connection leaks and long-running queries.
- Do not restart PaymentService before reviewing active transactions and impact.
- Do not terminate database sessions without DBA approval.

## Escalation
Escalate to the DBA and PaymentService owner if the database remains unavailable or payment failures continue.

## Risk
High. Payment failures may affect customer transactions.
