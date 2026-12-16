<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 3 Data Architecture · fetched 2026-11-13 -->

# Data Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.down.sql](packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.down.sql)
- [packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.up.sql](packages/shared/clickhouse/migrations/canonical/0054_add_audit_logs_support_access.up.sql)
- [packages/shared/prisma/migrations/20261020134835_add_api_key_user_binding/migration.sql](packages/shared/prisma/migrations/20261020134835_add_api_key_user_binding/migration.sql)
- [packages/shared/prisma/schema.prisma](packages/shared/prisma/schema.prisma)
- [packages/shared/src/server/clickhouse/client.test.ts](packages/shared/src/server/clickhouse/client.test.ts)
- [packages/shared/src/server/clickhouse/client.ts](packages/shared/src/server/clickhouse/client.ts)
- [packages/shared/src/server/clickhouse/compatibility.test.ts](packages/shared/src/server/clickhouse/compatibility.test.ts)
- [packages/shared/src/server/clickhouse/compatibility.ts](packages/shared/src/server/clickhouse/compatibility.ts)
- [packages/shared/src/server/clickhouse/json.test.ts](packages/shared/src/server/clickhouse/json.test.ts)
- [packages/shared/src/server/clickhouse/json.ts](packages/shared/src/server/clickhouse/json.ts)
- [packages/shared/src/server/repositories/auditLogs.ts](packages/shared/src/server/repositories/auditLogs.ts)
- [packages/shared/src/server/utils/compareVersions.test.ts](packages/shared/src/server/utils/compareVersions.test.ts)
- [packages/shared/src/server/utils/compareVersions.ts](packages/shared/src/server/utils/compareVersions.ts)
- [web/.storybook/storybook-flat-story-titles.ts](web/.storybook/storybook-flat-story-titles.ts)
- [web/scripts/structure/census.mjs](web/scripts/structure/census.mjs)
- [web/src/__tests__/server/audit-log-in-app-agent.servertest.ts](web/src/__tests__/server/audit-log-in-app-agent.servertest.ts)
- [web/src/__tests__/server/audit-log-staging.servertest.ts](web/src/__tests__/server/audit-log-staging.servertest.ts)
- [web/src/features/audit-logs/auditLog.ts](web/src/features/audit-logs/auditLog.ts)
- [web/src/features/evals/utils/code-eval-template-completions.clienttest.ts](web/src/features/evals/utils/code-eval-template-completions.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-completions.ts](web/src/features/evals/utils/code-eval-template-completions.ts)
- [web/src/features/evals/utils/code-eval-template-hover-docs.ts](web/src/features/evals/utils/code-eval-template-hover-docs.ts)
- [web/src/features/evals/utils/code-eval-template-starter-examples.clienttest.ts](web/src/features/evals/utils/code-eval-template-starter-examples.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-starter-examples.ts](web/src/features/evals/utils/code-eval-template-starter-examples.ts)
- [web/src/features/evals/utils/code-eval-template-validation.clienttest.ts](web/src/features/evals/utils/code-eval-template-validation.clienttest.ts)
- [web/src/features/evals/utils/code-eval-template-validation.ts](web/src/features/evals/utils/code-eval-template-validation.ts)
- [web/src/server/api/root.ts](web/src/server/api/root.ts)

</details>



This page provides a high-level overview of Langfuse’s dual-database data architecture, which separates transactional metadata from high-throughput observability event data. It introduces how PostgreSQL and ClickHouse are utilized, data flow patterns employing event sourcing and dual-write ingestion, and how the repository pattern and Kysely-based AST compiler abstract data access for clients.

For in-depth technical details on each topic, refer to the respective child pages linked throughout.

---

## Overview

Langfuse employs a **dual-database architecture** designed to balance the need for transactional integrity with scalable analytical event storage:

- **PostgreSQL** is used for core operational metadata and configuration data requiring ACID guarantees. This includes entities such as Organizations, Projects, Users, API keys, Datasets, Prompts, and Evaluation job configurations, managed via Prisma [packages/shared/prisma/schema.prisma:9-18]().
- **ClickHouse** serves as the high-throughput, column-oriented analytical database optimized for event-sourced observability data including traces, observations, spans, scores, and sessions [packages/shared/src/server/clickhouse/client.ts:58-75]().
- **Redis** supports key infrastructure components like the BullMQ job queue system for ingestion and processing workflows.
- **S3 / Blob Storage** provides durable raw event JSON storage, enabling replay, recovery, and export of trace data with audit tracking.

Title: Data Architecture Component Mapping
```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        Web["web/src/server/api/root.ts"]
        Worker["worker/src/index.ts"]
    end

    subgraph Postgres["PostgreSQL Database"]
        PGMetadata["packages/shared/prisma/schema.prisma"]
    end

    subgraph ClickHouse["ClickHouse OLAP"]
        EventsFull["events_full"]
        StagingTable["observations_batch_staging"]
        BlobLog["blob_storage_file_log"]
    end

    subgraph BlobStorage["Blob Storage"]
        EventJSONs["Raw Event JSON files"]
    end

    Web --> PGMetadata
    Worker --> PGMetadata
    Web --> ClickHouse
    Worker --> ClickHouse
    Worker --> BlobStorage
    ClickHouse --> BlobLog
```
*Figure: Data Architecture Component Mapping*

Sources: [packages/shared/prisma/schema.prisma:9-18](), [packages/shared/src/server/clickhouse/client.ts:58-75](), [web/src/server/api/root.ts:77-113]()

For specific rationale on the use of each database, see [Database Overview](#3.1).

---

## Data Flow Pattern

Langfuse uses an event-sourcing inspired data flow with dual ingestion paths to balance immediacy against batch durability and eventual consistency:

Title: Data Ingestion Pipeline Flow
```mermaid
graph LR
    SDK["Langfuse SDK & REST API"]

    SDK --> IngestionQueue["worker/src/queues/ingestionQueue.ts"]
    IngestionQueue --> Writer["ClickhouseWriter<br/>(worker/src/services/ClickhouseWriter)"]

    Writer --> Routing{"Entity Type Routing"}

    Routing -->|Trace / Score| CHDirect["ClickHouse Direct Insert<br/>(events_full, scores)"]
    Routing -->|Observation| CHStaging["ClickHouse Staging Table<br/>(observations_batch_staging)"]

    CHStaging --> Propagation["Event Propagation / Batch Upserts"]
    Propagation --> CHEvents["events_full"]
```
*Figure: Data Ingestion Pipeline Flow*

Sources: [packages/shared/src/server/clickhouse/client.ts:185-195]()

For ingestion details and dual-write rationale, see [Events Table & Dual-Write Architecture](#3.4).

---

## PostgreSQL Schema

PostgreSQL holds project metadata, user/authentication information, organizational data, and domain models accessible via Prisma ORM:

| Entity Group         | Description                                                   | Prisma Schema Location              |
|----------------------|---------------------------------------------------------------|-----------------------------------|
| Multi-Tenant Domains  | `Organization`, `Project`, `OrganizationMembership` and related access control entities | [packages/shared/prisma/schema.prisma:112-135]()   |
| Users & Authentication| `User`, `Account`, `Session` supporting NextAuth authentication flows | [packages/shared/prisma/schema.prisma:21-68]()    |
| Domain Models        | `Dataset`, `Prompt`, `JobConfiguration`, `LlmSchema`, `Monitor`, `Evaluator`, `EvaluationRule`, `topic_clustering_runs`, and others | [packages/shared/prisma/schema.prisma:80-101]()  |

Sources: [packages/shared/prisma/schema.prisma:21-135]()

For full schema details, see [PostgreSQL Schema](#3.2).

---

## ClickHouse Schema

ClickHouse is Langfuse’s optimized scalable event store, designed for high ingest and rich analytics on observability data:

| Table Name                      | Purpose                                                    |
|---------------------------------|------------------------------------------------------------|
| `events_full`                   | Core append-only event log table storing traces, spans, observations, and scores |
| `observations_batch_staging`   | Staging table capturing batched observations before event propagation |
| `blob_storage_file_log`         | Records metadata about raw event file exports for auditing and compliance |

Sources: [packages/shared/src/server/clickhouse/client.ts:58-75]()

For detailed schema information, see [ClickHouse Schema](#3.3).

---

## Repository Pattern & Query AST Compiler

Langfuse employs repository abstractions and a Kysely-based compiler AST layer to map API requests to secure ClickHouse queries. The query builder layer automatically injects project tenancy rules, handles soft-delete filtering, and lowers deduplication strategies via `compileClickhouseQuery`. 

Title: Repository Layer Abstraction Model and Code Mapping
```mermaid
graph TB
    subgraph CodeEntitySpaceRouters["Code Entity Space - Routers & Services"]
        TracesRouter["web/src/server/api/routers/traces.ts"]
        EventsRepo["packages/shared/src/server/repositories/events.ts"]
    end

    subgraph CodeEntitySpaceQueryBuilders["Code Entity Space - Query Builders"]
        EventsQueryBuilder["packages/shared/src/server/queries/clickhouse-sql/event-query-builder.ts<br/>(EventsQueryBuilder)"]
        CTEQueryBuilder["packages/shared/src/server/queries/clickhouse-sql/event-query-builder.ts<br/>(CTEQueryBuilder)"]
    end

    subgraph CodeEntitySpaceAST["Code Entity Space - AST Compiler"]
        Compiler["packages/shared/src/server/query-ast/compile.ts<br/>(compileClickhouseQuery)"]
        Dialect["packages/shared/src/server/query-ast/dialect.ts<br/>(getClickhouseKysely)"]
    end

    subgraph DataStorage["Data Storage"]
        CH["ClickHouse Database"]
    end

    TracesRouter --> EventsRepo
    EventsRepo --> EventsQueryBuilder
    EventsRepo --> CTEQueryBuilder
    EventsQueryBuilder --> Dialect
    CTEQueryBuilder --> Dialect
    Dialect --> Compiler
    Compiler --> CH
```
*Figure: Repository Layer Abstraction Model and Code Mapping*

Sources: [web/src/server/api/root.ts:77-113](), [packages/shared/src/server/clickhouse/client.ts:58-75]()

For comprehensive repository pattern implementation, see [Repository Pattern](#3.5), and for query compilation details, see [ClickHouse Query AST & Compiler](#3.8).

---

## Query Optimization

Langfuse implements robust error handling and query performance strategies to ensure stable operation under high analytical load:

- A specialized error class distinguishes ClickHouse resource errors such as memory limits, timeouts, and overcommit kills, enabling retry logic and improved observability messaging [packages/shared/src/server/clickhouse/client.ts:154-165]().
- Query hygiene enforcement rejects any reads against deprecated legacy patterns, requiring use of current tables to maintain query consistency [packages/shared/src/server/clickhouse/compatibility.ts:68-101]().
- Complex aggregations leverage Common Table Expressions (CTEs) for readability and performance.
- Filter optimization translates UI filter states into efficient ClickHouse predicates.
- Full-text search capabilities are integrated, utilizing ClickHouse's text search functions for fields like `input`, `output`, and `metadata` [packages/shared/src/server/clickhouse/client.ts:131-146]().

Sources: [packages/shared/src/server/clickhouse/client.ts:131-165](), [packages/shared/src/server/clickhouse/compatibility.ts:68-101]()

For detailed optimization strategies, see [Query Optimization](#3.6).

---

## V4 Migration & Rollout

Langfuse V4 embraces an events-first, persistent event architecture with a revised ingestion and query model:

- SDK version-based routing detects if incoming data uses the legacy model or the new event-sourced model and redirects writes accordingly [web/src/server/api/root.ts:67-70]().
- Migration status pages monitor rollout progress and SDK adoption.

Sources: [web/src/server/api/root.ts:67-70]()

For details of this migration, see [V4 Migration & Rollout](#3.7).

---

## Further Reading

For detailed exploration of all data architecture aspects, consult the following child pages:

- [Database Overview](#3.1) — Detailed rationale for PostgreSQL, ClickHouse, Redis roles and split.
- [PostgreSQL Schema](#3.2) — Prisma schema metadata and domain entities.
- [ClickHouse Schema](#3.3) — Event log tables, materialized views, partitioning.
- [Events Table & Dual-Write Architecture](#3.4) — Ingestion queue, direct vs staging writes, SDK-based routing.
- [Repository Pattern](#3.5) — Database access abstraction.
- [Query Optimization](#3.6) — Error handling and efficiency patterns.
- [V4 Migration & Rollout](#3.7) — Event-first migration and rollout strategy.
- [ClickHouse Query AST & Compiler](#3.8) — Kysely dialect, tenancy injection, and compilation pipeline.

Sources: [packages/shared/prisma/schema.prisma:9-18](), [packages/shared/src/server/clickhouse/client.ts:26-39]()

---

