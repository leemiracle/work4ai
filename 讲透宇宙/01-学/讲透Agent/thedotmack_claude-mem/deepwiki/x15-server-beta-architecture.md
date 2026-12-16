<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Server Beta Architecture · fetched 2026-11-13 -->

# Server Beta Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [src/core/schemas/agent-event.ts](src/core/schemas/agent-event.ts)
- [src/server/compat/SessionsObservationsAdapter.ts](src/server/compat/SessionsObservationsAdapter.ts)
- [src/server/generation/ProviderObservationGenerator.ts](src/server/generation/ProviderObservationGenerator.ts)
- [src/server/generation/processGeneratedResponse.ts](src/server/generation/processGeneratedResponse.ts)
- [src/server/generation/providers/ClaudeObservationProvider.ts](src/server/generation/providers/ClaudeObservationProvider.ts)
- [src/server/generation/providers/shared/prompt-builder.ts](src/server/generation/providers/shared/prompt-builder.ts)
- [src/server/middleware/rate-limit.ts](src/server/middleware/rate-limit.ts)
- [src/server/middleware/usage-metering.ts](src/server/middleware/usage-metering.ts)
- [src/server/runtime/ServerViewerRoutes.ts](src/server/runtime/ServerViewerRoutes.ts)
- [src/services/hooks/server-client.ts](src/services/hooks/server-client.ts)
- [src/storage/postgres/agent-events.ts](src/storage/postgres/agent-events.ts)
- [src/storage/postgres/data-deletion.ts](src/storage/postgres/data-deletion.ts)
- [src/storage/postgres/generation-jobs.ts](src/storage/postgres/generation-jobs.ts)
- [src/storage/postgres/index.ts](src/storage/postgres/index.ts)
- [src/storage/postgres/rate-limit.ts](src/storage/postgres/rate-limit.ts)
- [src/storage/postgres/schema.ts](src/storage/postgres/schema.ts)
- [src/storage/postgres/server-sessions.ts](src/storage/postgres/server-sessions.ts)
- [src/storage/postgres/usage.ts](src/storage/postgres/usage.ts)
- [tests/cli/handlers/session-init-semantic-platform-source.test.ts](tests/cli/handlers/session-init-semantic-platform-source.test.ts)
- [tests/cli/handlers/session-init-server-beta-context.test.ts](tests/cli/handlers/session-init-server-beta-context.test.ts)
- [tests/server/generation/process-generated-response.test.ts](tests/server/generation/process-generated-response.test.ts)
- [tests/server/generation/providers.test.ts](tests/server/generation/providers.test.ts)
- [tests/server/generation/summary-input-budget.test.ts](tests/server/generation/summary-input-budget.test.ts)
- [tests/server/paid-readiness.test.ts](tests/server/paid-readiness.test.ts)
- [tests/server/runtime/server-session-linkage.test.ts](tests/server/runtime/server-session-linkage.test.ts)
- [tests/storage/postgres/postgres-storage.test.ts](tests/storage/postgres/postgres-storage.test.ts)

</details>



The **Server Beta** architecture (Phase 9+) represents the high-scale, multi-tenant evolution of the `claude-mem` runtime. Unlike the legacy local worker, which uses SQLite and ChromaDB for single-user local development, the Server Beta runtime utilizes **Postgres** for structured storage and **BullMQ** (backed by Redis/Valkey) for asynchronous background generation tasks [src/storage/postgres/schema.ts:8-25]().

## System Overview

The architecture is split into two distinct functional roles: the **HTTP API Server** and the **Generation Worker**. These can run in a single process or be scaled independently in a distributed environment.

### The Identity Triad
Multi-tenancy and data isolation are enforced through a mandatory identity triad, ensuring that data is partitioned correctly across different users and organizations:
1.  **api_key_id**: Identifies the calling service or user account (authenticated via Bearer or X-Api-Key token) [src/storage/postgres/schema.ts:124-124]().
2.  **actor_id**: Identifies the specific AI agent or user initiating the request, linked to the API key [src/storage/postgres/schema.ts:124-124]().
3.  **request_id**: A unique identifier for the specific interaction, propagated from the HTTP middleware to the BullMQ payload for end-to-end traceability [src/server/generation/ProviderObservationGenerator.ts:148-149]().

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Client Layer"
        CC["Claude Code / Plugin"]
        MCP["MCP Client"]
    end

    subgraph "Server Beta Runtime (HTTP)"
        API["ServerV1PostgresRoutes (/v1/*)"]
        AUTH["requirePostgresServerAuth"]
        INGEST["IngestEventsService"]
        LIMIT["requireRateLimit / requireMonthlyQuota"]
    end

    subgraph "Asynchronous Pipeline"
        BULL["BullMQ (Redis/Valkey)"]
        WORKER["ProviderObservationGenerator"]
        LLM["ServerGenerationProvider (Claude/Gemini/OpenRouter)"]
    end

    subgraph "Persistence Layer"
        PG[("Postgres DB")]
    end

    CC -->|POST /v1/events| AUTH
    MCP -->|POST /v1/search| AUTH
    AUTH --> LIMIT
    LIMIT --> API
    API --> INGEST
    INGEST -->|PostgresAgentEventsRepository| PG
    INGEST -->|Enqueue Job| BULL
    BULL -->|Process| WORKER
    WORKER -->|ServerGenerationContext| LLM
    LLM -->|rawText XML| WORKER
    WORKER -->|processGeneratedResponse| PG
```
Sources: [src/server/middleware/rate-limit.ts:24-48](), [src/server/middleware/usage-metering.ts:7-15](), [src/server/generation/ProviderObservationGenerator.ts:38-54](), [src/server/generation/processGeneratedResponse.ts:24-36]()

---

## REST V1 API & Ingest Pipeline

The `ServerV1PostgresRoutes` class handles the core `/v1` endpoints. It utilizes the `IngestEventsService` to handle incoming tool-use and message events.

### Event Ingest and Job Creation
When an event is posted, the system performs the following:
1.  **Auth & Metering**: Validates the API key, checks rate limits, and records usage [src/server/middleware/rate-limit.ts:24-48](), [src/server/middleware/usage-metering.ts:7-15]().
2.  **Event Persistence**: Stores the raw event in `agent_events` with a deterministic `idempotency_key` [src/storage/postgres/agent-events.ts:142-181]().
3.  **Job Enqueueing**: Creates an `observation_generation_job` row and pushes a task to BullMQ [src/storage/postgres/generation-jobs.ts:114-157]().

### Legacy Compatibility
For clients still using the legacy `/api/sessions/observations` endpoint, the `SessionsObservationsAdapter` translates legacy payloads into the Server Beta event/job model [src/server/compat/SessionsObservationsAdapter.ts:5-18](). It resolves the `contentSessionId` (Claude Code UUID) to a `server_sessions` row [src/server/compat/SessionsObservationsAdapter.ts:113-121]().

Sources: [src/server/compat/SessionsObservationsAdapter.ts:64-97](), [src/storage/postgres/agent-events.ts:142-181]()

---

## Generation Worker & Response Processing

The `ProviderObservationGenerator` is the BullMQ worker processor. It acts as a state machine for memory extraction [src/server/generation/ProviderObservationGenerator.ts:38-54]().

### Processing Workflow
1.  **Reload & Lock**: The worker reloads the canonical outbox row from Postgres and transitions the status to `processing` [src/server/generation/ProviderObservationGenerator.ts:104-153]().
2.  **Scope Validation**: It verifies that the `team_id` and `project_id` in the BullMQ payload match the Postgres record to prevent cross-tenant leakage [src/server/generation/ProviderObservationGenerator.ts:28-38]().
3.  **LLM Generation**: Calls the configured `ServerGenerationProvider`.
4.  **Transaction Persistence**: `processGeneratedResponse` parses the XML and persists observations, source links, and job status updates within a single Postgres transaction [src/server/generation/processGeneratedResponse.ts:24-36]().

### Idempotency and Deduplication
Idempotency is enforced at the database level:
- `observations.generation_key`: A unique index per team/project that collapses retry duplicates to a single row [src/server/generation/processGeneratedResponse.ts:28-29]().
- `observation_sources`: A unique index on `(observation_id, source_type, source_id)` ensures duplicate links are not created [src/server/generation/processGeneratedResponse.ts:30-31]().

Sources: [src/server/generation/ProviderObservationGenerator.ts:69-156](), [src/server/generation/processGeneratedResponse.ts:65-98]()

---

## Postgres Schema Architecture

The Server Beta Postgres schema provides the multi-tenant foundation, replacing the single-file SQLite database [src/storage/postgres/schema.ts:11-26]().

```mermaid
erDiagram
    "teams" {
        TEXT id PK
        TEXT name
        JSONB metadata
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    "projects" {
        TEXT id PK
        TEXT team_id FK
        TEXT name
        JSONB metadata
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    "api_keys" {
        TEXT id PK
        TEXT key_hash UNIQUE
        TEXT team_id FK
        TEXT project_id FK
        TEXT actor_id
        JSONB scopes
        TIMESTAMPTZ revoked_at
        TIMESTAMPTZ expires_at
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    "audit_log" {
        TEXT id PK
        TEXT team_id FK
        TEXT project_id FK
        TEXT actor_id
        TEXT api_key_id FK
        TEXT action
        TEXT resource_type
        TEXT resource_id
        JSONB details
        TIMESTAMPTZ created_at
    }
    "server_sessions" {
        TEXT id PK
        TEXT project_id FK
        TEXT team_id FK
        TEXT external_session_id
        TEXT idempotency_key
        TEXT content_session_id
        TEXT agent_id
        TEXT agent_type
        TEXT platform_source
        TEXT generation_status
        JSONB metadata
        TIMESTAMPTZ started_at
        TIMESTAMPTZ ended_at
        TIMESTAMPTZ last_generated_at
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    "agent_events" {
        TEXT id PK
        TEXT project_id FK
        TEXT team_id FK
        TEXT server_session_id FK
        TEXT source_adapter
        TEXT source_event_id
        TEXT idempotency_key UNIQUE
        TEXT event_type
        JSONB payload
        JSONB metadata
        TIMESTAMPTZ occurred_at
        TIMESTAMPTZ received_at
        TIMESTAMPTZ created_at
    }
    "observation_generation_jobs" {
        TEXT id PK
        TEXT project_id FK
        TEXT team_id FK
        TEXT agent_event_id FK
        TEXT source_type
        TEXT source_id
        TEXT server_session_id FK
        TEXT job_type
        TEXT status
        TEXT idempotency_key UNIQUE
        TEXT bullmq_job_id
        INTEGER attempts
        INTEGER max_attempts
        TIMESTAMPTZ next_attempt_at
        TIMESTAMPTZ locked_at
        TEXT locked_by
        TIMESTAMPTZ completed_at
        TIMESTAMPTZ failed_at
        TIMESTAMPTZ cancelled_at
        JSONB last_error
        JSONB payload
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    "observations" {
        TEXT id PK
        TEXT project_id FK
        TEXT team_id FK
        TEXT generation_key UNIQUE
        TEXT kind
        TEXT content
        JSONB metadata
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    "observation_sources" {
        TEXT observation_id FK
        TEXT source_type
        TEXT source_id
        TEXT project_id FK
        TEXT team_id FK
        JSONB metadata
        TIMESTAMPTZ created_at
    }
    "observation_generation_job_events" {
        TEXT id PK
        TEXT generation_job_id FK
        TEXT event_type
        TEXT status_after
        INTEGER attempt
        JSONB details
        TIMESTAMPTZ created_at
    }
    "usage_events" {
        TEXT id PK
        TEXT team_id FK
        TEXT project_id FK
        TEXT api_key_id FK
        TEXT event_type
        INTEGER tokens_used
        INTEGER observations_generated
        TIMESTAMPTZ occurred_at
        TIMESTAMPTZ created_at
    }
    "rate_limit_counters" {
        TEXT id PK
        TEXT team_id FK
        TEXT project_id FK
        TEXT api_key_id FK
        TEXT counter_type
        TIMESTAMPTZ window_start
        INTEGER count
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }

    "teams" ||--o{ "projects" : "has"
    "teams" ||--o{ "team_members" : "has"
    "teams" ||--o{ "api_keys" : "has"
    "teams" ||--o{ "audit_log" : "has"
    "teams" ||--o{ "server_sessions" : "has"
    "teams" ||--o{ "agent_events" : "has"
    "teams" ||--o{ "observation_generation_jobs" : "has"
    "teams" ||--o{ "observations" : "has"
    "teams" ||--o{ "observation_sources" : "has"
    "teams" ||--o{ "usage_events" : "has"
    "teams" ||--o{ "rate_limit_counters" : "has"

    "projects" ||--o{ "api_keys" : "has"
    "projects" ||--o{ "audit_log" : "has"
    "projects" ||--o{ "server_sessions" : "has"
    "projects" ||--o{ "agent_events" : "has"
    "projects" ||--o{ "observation_generation_jobs" : "has"
    "projects" ||--o{ "observations" : "has"
    "projects" ||--o{ "observation_sources" : "has"
    "projects" ||--o{ "usage_events" : "has"
    "projects" ||--o{ "rate_limit_counters" : "has"

    "api_keys" ||--o{ "audit_log" : "used by"
    "api_keys" ||--o{ "usage_events" : "used by"
    "api_keys" ||--o{ "rate_limit_counters" : "used by"

    "server_sessions" ||--o{ "agent_events" : "contains"
    "server_sessions" ||--o{ "observation_generation_jobs" : "generates for"

    "agent_events" ||--o{ "observation_generation_jobs" : "triggers"

    "observation_generation_jobs" ||--o{ "observations" : "creates"
    "observation_generation_jobs" ||--o{ "observation_generation_job_events" : "logs"

    "observations" ||--o{ "observation_sources" : "linked to"
```
Title: Server Beta Postgres Schema
Sources: [src/storage/postgres/schema.ts:84-205]()

### Usage Metering & Rate Limiting
The system includes "paid-readiness" primitives:
- **Rate Limiting**: Fixed-window per-key limiter using `PostgresRateLimitRepository` [src/storage/postgres/rate-limit.ts:1-10](). The `requireRateLimit` middleware enforces this [src/server/middleware/rate-limit.ts:24-48]().
- **Monthly Quotas**: Checks month-to-date usage against a team cap [src/server/middleware/rate-limit.ts:88-102]().
- **Usage Recording**: `recordUsageMetering` tracks tokens spent and observations created after the generation transaction commits [src/server/generation/processGeneratedResponse.ts:100-113](). The `PostgresUsageRepository` handles persistence [src/storage/postgres/usage.ts:1-10]().

Sources: [src/storage/postgres/schema.ts:84-205](), [src/server/middleware/rate-limit.ts:1-48](), [tests/server/paid-readiness.test.ts:90-100]()

---

