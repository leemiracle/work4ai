<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 6 Data Ingestion Pipeline · fetched 2026-11-19 -->

# Data Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shared/clickhouse/scripts/dev-tables.sh](packages/shared/clickhouse/scripts/dev-tables.sh)
- [packages/shared/src/server/ingestion/types.ts](packages/shared/src/server/ingestion/types.ts)
- [packages/shared/src/server/repositories/definitions.ts](packages/shared/src/server/repositories/definitions.ts)
- [packages/shared/src/server/test-utils/tracing-factory.ts](packages/shared/src/server/test-utils/tracing-factory.ts)
- [worker/src/features/eventPropagation/handleEventPropagationJob.ts](worker/src/features/eventPropagation/handleEventPropagationJob.ts)
- [worker/src/features/eventPropagation/handleExperimentBackfill.ts](worker/src/features/eventPropagation/handleExperimentBackfill.ts)
- [worker/src/services/IngestionService/index.ts](worker/src/services/IngestionService/index.ts)
- [worker/src/services/IngestionService/tests/IngestionService.integration.test.ts](worker/src/services/IngestionService/tests/IngestionService.integration.test.ts)
- [worker/src/services/IngestionService/tests/IngestionService.unit.test.ts](worker/src/services/IngestionService/tests/IngestionService.unit.test.ts)
- [worker/src/services/IngestionService/tests/calculateTokenCost.unit.test.ts](worker/src/services/IngestionService/tests/calculateTokenCost.unit.test.ts)
- [worker/src/services/IngestionService/utils.ts](worker/src/services/IngestionService/utils.ts)

</details>



## Purpose and Scope

This page introduces how Langfuse ingestion brings native SDK events and OpenTelemetry-derived observations into the system. Incoming requests land on the public API endpoint [web/src/pages/api/public/ingestion.ts:81-84](), where they undergo authentication via `ApiAuthService` [web/src/features/public-api/server/apiAuth.ts:37-44]() and rate-limiting before being processed by `processEventBatch` and queued for asynchronous persistence through `ClickhouseWriter` [worker/src/services/ClickhouseWriter/index.ts:44-62]().

For deep technical details, see the child pages: [Ingestion Overview](#6.1), [Ingestion API Endpoints](#6.2), [Event Processing & Validation](#6.3), [Event Enrichment & Masking](#6.4), [Event Propagation System](#6.5), [OpenTelemetry Ingestion](#6.6), and [Trace Batching & Transcript Assembly](#6.7).

Sources: [web/src/pages/api/public/ingestion.ts:81-165](), [web/src/features/public-api/server/apiAuth.ts:37-44](), [worker/src/services/ClickhouseWriter/index.ts:44-62]()

---

## Architecture Overview

The ingestion subsystem coordinates HTTP request ingestion, authentication, validation, S3 caching, queue dispatch, and batch writing to ClickHouse. The public API handler [web/src/pages/api/public/ingestion.ts:81-84]() verifies API credentials using `ApiAuthService` [web/src/features/public-api/server/apiAuth.ts:37-44](), checks rate limits via `RateLimitService`, and delegates valid event batches to worker queues or direct execution paths. Background workers utilize `ClickhouseWriter` [worker/src/services/ClickhouseWriter/index.ts:44-62]() to buffer and flush records to ClickHouse tables using JSON or native encoding strategies.

### Diagram: Ingestion Execution Flow to Code Entities

```mermaid
flowchart TB
  Client["Client SDK Request"] --> Handler["web/src/pages/api/public/ingestion.ts"]
  Handler --> Auth["ApiAuthService\nweb/src/features/public-api/server/apiAuth.ts"]
  Auth --> RateLimit["RateLimitService"]
  RateLimit --> Batch["processEventBatch"]
  Batch --> S3["S3 Storage Cache"]
  Batch --> Queue["BullMQ Ingestion Queue"]
  Queue --> Writer["ClickhouseWriter\nworker/src/services/ClickhouseWriter/index.ts"]
  Writer --> CH["ClickHouse Database"]
```

Sources: [web/src/pages/api/public/ingestion.ts:81-165](), [web/src/features/public-api/server/apiAuth.ts:37-44](), [worker/src/services/ClickhouseWriter/index.ts:44-62]()

### Diagram: Persistence and Propagation Architecture

```mermaid
flowchart LR
  Writer["ClickhouseWriter"] -->|"Buffers Traces/Observations"| Tables["ClickHouse Tables\n(traces, observations, scores)"]
  Writer -->|"Staging Data"| Staging["observations_batch_staging"]
  Staging --> Job["handleEventPropagationJob\nworker/src/features/eventPropagation/"]
  Job --> Events["events table"]
```

Sources: [worker/src/services/ClickhouseWriter/index.ts:82-93](), [worker/src/features/eventPropagation/handleEventPropagationJob.ts:89-96]()

---

## Ingestion Overview

The ingestion lifecycle spans from the initial HTTP POST request at the public API boundary through authentication, payload validation, S3 upload for caching, BullMQ queue dispatch, and asynchronous worker execution [web/src/pages/api/public/ingestion.ts:66-80](). Workers handle buffering and bulk insertion into ClickHouse via `ClickhouseWriter` [worker/src/services/ClickhouseWriter/index.ts:44-62]().

For a complete breakdown of the flow from API request through S3 upload, queue dispatch, worker processing, and ClickHouse storage, see [Ingestion Overview](#6.1).

Sources: [web/src/pages/api/public/ingestion.ts:66-80](), [worker/src/services/ClickhouseWriter/index.ts:44-62]()

---

## Ingestion API Endpoints

Public ingestion is served through the `/api/public/ingestion` route [web/src/pages/api/public/ingestion.ts:81-84](), accepting batch payloads containing traces, observations, and scores. The endpoint enforces request body size limits [web/src/pages/api/public/ingestion.ts:57-63](), validates headers and SDK metadata attributes [web/src/pages/api/public/ingestion.ts:112-118](), and executes shadow authorization checks [web/src/pages/api/public/ingestion.ts:123-127]().

For details on endpoint specifications, batch format structures, event types, and response schemas, see [Ingestion API Endpoints](#6.2).

Sources: [web/src/pages/api/public/ingestion.ts:57-127]()

---

## Event Processing & Validation

Incoming event batches are processed via `processEventBatch`, which handles event schema validation, deduplication checks, S3 event body caching keyed by `eventBodyId`, and dispatching jobs to background worker queues [web/src/pages/api/public/ingestion.ts:66-80](). Malformed payloads are rejected with detailed validation error responses. The `IngestionService` [worker/src/services/IngestionService/index.ts:173-185]() is responsible for merging and writing events to ClickHouse, handling different event types like `trace`, `observation`, `score`, and `dataset_run_item` [worker/src/services/IngestionService/index.ts:202-234]().

For information on validation rules, deduplication logic, S3 storage mechanics, and queue dispatch behavior, see [Event Processing & Validation](#6.3).

Sources: [web/src/pages/api/public/ingestion.ts:66-80](), [worker/src/services/IngestionService/index.ts:173-185](), [worker/src/services/IngestionService/index.ts:202-234]()

---

## Event Enrichment & Masking

Events undergo transformation before storage, including ingestion-time masking of sensitive attributes, payload enrichment with token counts, cost calculation via model pricing definitions, and media payload processing. ChatML adapters normalize message structures for consistent downstream usage. The `IngestionService` [worker/src/services/IngestionService/index.ts:173-185]() also applies observation field overflow handling [worker/src/features/observation-field-overflow/processObservationFieldOverflow.ts:5-5]() and calculates model usage costs [worker/src/services/IngestionService/index.ts:48-48]().

For details on masking, tokenization, cost enrichment, and message adapters, see [Event Enrichment & Masking](#6.4).

Sources: [worker/src/services/IngestionService/index.ts:71-83](), [worker/src/features/observation-field-overflow/processObservationFieldOverflow.ts:5-5](), [worker/src/services/IngestionService/index.ts:48-48]()

---

## Event Propagation System

The event propagation system manages the movement of data from the `observations_batch_staging` table into the unified `events` table [worker/src/features/eventPropagation/handleEventPropagationJob.ts:89-96](). Background batch jobs use Redis cursors to track partition progression, maintain run heartbeats [worker/src/features/eventPropagation/handleEventPropagationJob.ts:31-38](), handle experiment backfills [worker/src/features/eventPropagation/handleExperimentBackfill.ts:16-21](), and ensure eventual consistency. The `handleEventPropagationJob` [worker/src/features/eventPropagation/handleEventPropagationJob.ts:96-98]() processes partitions, joining staging data with traces and inserting into the `events` table [worker/src/features/eventPropagation/handleEventPropagationJob.ts:156-160]().

For details on staging table propagation, batch jobs, experiment backfill, and the V4 events-first architecture, see [Event Propagation System](#6.5).

Sources: [worker/src/features/eventPropagation/handleEventPropagationJob.ts:89-96](), [worker/src/features/eventPropagation/handleEventPropagationJob.ts:108-140](), [worker/src/features/eventPropagation/handleEventPropagationJob.ts:31-38](), [worker/src/features/eventPropagation/handleExperimentBackfill.ts:16-21](), [worker/src/features/eventPropagation/handleEventPropagationJob.ts:96-98](), [worker/src/features/eventPropagation/handleEventPropagationJob.ts:156-160]()

---

## OpenTelemetry Ingestion

OpenTelemetry traces and spans are ingested via specialized processors such as `OtelIngestionProcessor`. Spans are mapped to standard Langfuse observation records using the `ObservationTypeMapper` registry, and trace deduplication logic prevents duplicate processing of distributed tracing payloads. The `IngestionService` [worker/src/services/IngestionService/index.ts:173-185]() can create event records from OpenTelemetry sources, attributing them correctly [worker/src/services/IngestionService/tests/IngestionService.unit.test.ts:141-150]().

For details on `OtelIngestionProcessor`, span-to-event mapping, mappers, and trace deduplication, see [OpenTelemetry Ingestion](#6.6).

Sources: [worker/src/services/IngestionService/tests/IngestionService.unit.test.ts:49-93](), [worker/src/services/IngestionService/index.ts:173-185](), [worker/src/services/IngestionService/tests/IngestionService.unit.test.ts:141-150]()

---

## Trace Batching & Transcript Assembly

Transcript assembly and trace batching experiments aggregate individual observations into cohesive conversational threads. Shared transcript builders reconstruct dialogue timelines and token interaction histories from hierarchical observations. The `IngestionService` [worker/src/services/IngestionService/index.ts:173-185]() processes trace events, which can include batching and updates to existing traces [worker/src/services/IngestionService/index.ts:204-211]().

For details on the internal trace-batch experiment and shared transcript builders, see [Trace Batching & Transcript Assembly](#6.7).

Sources: [worker/src/services/IngestionService/index.ts:133-146](), [worker/src/services/IngestionService/index.ts:173-185](), [worker/src/services/IngestionService/index.ts:204-211]()

---

