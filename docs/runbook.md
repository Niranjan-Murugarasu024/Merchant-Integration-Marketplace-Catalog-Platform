# Operational Runbook

## Check service health

- Application: `GET /health`
- Mock merchant services: `/health` on ports 8001, 8002 and 8003
- PostgreSQL: `docker compose ps` and `docker compose logs db`

## Investigate a failed synchronization

1. Retrieve the sync run using `GET /api/v1/sync-runs/{run_id}`.
2. Inspect errors using `GET /api/v1/integrations/{connection_id}/errors`.
3. Determine whether the failure is connection-wide or record-specific.
4. For authentication failures, verify the configured credential reference and provider permissions. Never print secrets in logs.
5. For HTTP 429 or 5xx errors, inspect provider rate limits and retry behavior.
6. For schema errors, compare the stored raw payload with the provider adapter's expected field names and types.
7. For rejected records, correct the mapping or test fixture and rerun the integration.
8. For database constraint failures, inspect the entity keys and transaction error before replaying.

## Status meanings

- `ACTIVE`: integration is enabled and its latest run had no rejected records.
- `DEGRADED`: the latest run completed but rejected one or more records.
- `NEEDS_ATTENTION`: a permanent integration-level error needs investigation.
- `DISABLED`: the integration is intentionally disabled.

## Safe recovery principles

- Do not manually delete catalog records to resolve a synchronization issue.
- Preserve raw payloads and sync error context until the issue has been diagnosed.
- Re-run only after confirming that the connector and mapping changes are safe.
- Idempotent external identifiers and listing constraints should prevent duplicate catalog rows on replay.
- This demo does not implement distributed locks. Do not run concurrent syncs for the same connection in a production environment without adding locking or job coordination.
