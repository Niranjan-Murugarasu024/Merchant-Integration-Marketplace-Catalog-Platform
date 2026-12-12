# Architecture

## Overview

The platform receives catalog and inventory records from independently implemented merchant APIs. Provider-specific adapters extract the records, the normalizer maps them into a canonical Pydantic contract, validation rejects invalid records, and the synchronizer persists accepted records into PostgreSQL.

```mermaid
flowchart TD
    A[Restaurant API] --> D[Provider Connectors]
    B[Supermarket API] --> D
    C[Convenience API] --> D
    D --> E[Extraction and Pagination]
    E --> F[Raw Payload Archive]
    F --> G[Provider-Specific Normalization]
    G --> H[Canonical Pydantic Validation]
    H -->|Valid| I[Catalog Synchronizer]
    H -->|Invalid| J[Sync Errors / Quarantine]
    I --> K[PostgreSQL Catalog and Inventory]
    K --> L[FastAPI Catalog APIs]
    M[Airflow DAG] --> N[Sync Trigger Endpoint]
    N --> I
```

## Main design decisions

1. **Adapter boundary:** each merchant connector understands only its provider's endpoints and response envelope. Business persistence logic is provider-agnostic.
2. **Canonical contract:** the normalized product model separates external identifiers from internal UUIDs.
3. **Raw payload retention:** every fetched record is stored before transformation so that failures can be investigated and records can be replayed in a later enhancement.
4. **Idempotent persistence:** the external ID mapping and unique store/variant constraint prevent repeated synchronization from creating duplicate products or listings.
5. **Price history:** a changed price closes the previous active price row and creates a new one.
6. **Failure isolation:** a record is processed in a savepoint. A bad record is quarantined without discarding successful records from the same sync run.
7. **Orchestration separation:** Airflow triggers the API; connector and business logic remain reusable outside Airflow.

## Data flow

1. A sync run is created and committed.
2. The connector retrieves pages with bounded retries and timeout handling.
3. Raw payloads are recorded.
4. Provider fields are normalized into `CanonicalProduct`.
5. Pydantic and business validation run.
6. Product, variant, listing, price, inventory and (for restaurant items) menu/modifier records are upserted.
7. The run finishes as `SUCCEEDED`, `PARTIAL` or `FAILED` and exposes counters.

## Deliberate scope boundaries

This is an educational reference implementation, not a production deployment. It does not include real merchant credentials, distributed locking, a message broker, multi-region deployment, customer/order checkout, payment processing, a full secrets manager, or an external alerting stack. The mock merchant APIs are deterministic examples, not live providers.
