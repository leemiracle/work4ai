<!-- source: DeepWiki mcp.deepwiki.com · repo colbymchenry/codegraph · page 11 Telemetry Infrastructure · fetched 2026-11-19 -->

# Telemetry Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TELEMETRY.md](TELEMETRY.md)
- [__tests__/serve-no-telemetry.test.ts](__tests__/serve-no-telemetry.test.ts)
- [__tests__/telemetry.test.ts](__tests__/telemetry.test.ts)
- [docs/design/telemetry.md](docs/design/telemetry.md)
- [telemetry-dashboard/README.md](telemetry-dashboard/README.md)
- [telemetry-dashboard/public/app.js](telemetry-dashboard/public/app.js)
- [telemetry-dashboard/scripts/fixture.sql](telemetry-dashboard/scripts/fixture.sql)
- [telemetry-dashboard/scripts/smoke-api.sh](telemetry-dashboard/scripts/smoke-api.sh)
- [telemetry-dashboard/src/api.ts](telemetry-dashboard/src/api.ts)
- [telemetry-worker/README.md](telemetry-worker/README.md)
- [telemetry-worker/scripts/smoke-cutover.sh](telemetry-worker/scripts/smoke-cutover.sh)
- [telemetry-worker/scripts/smoke-ingest.sh](telemetry-worker/scripts/smoke-ingest.sh)
- [telemetry-worker/scripts/smoke-rollup.sh](telemetry-worker/scripts/smoke-rollup.sh)
- [telemetry-worker/src/index.ts](telemetry-worker/src/index.ts)

</details>



## Purpose and Scope

CodeGraph is a local-first code intelligence system designed with the core principle that user source code never leaves the local machine. The telemetry infrastructure provides aggregate, anonymous usage statistics to guide feature prioritization (such as language extractors and agent integrations) while strictly preserving user privacy. 

This page provides a high-level overview of the telemetry system, encompassing the client-side collector, ingest worker, and analytics dashboard. For detailed implementation mechanics, refer to the respective child pages:
- [Telemetry Ingest Worker](#11.1)
- [Telemetry Dashboard](#11.2)
- [Client Telemetry Collector](#11.3)

Sources: [docs/design/telemetry.md:7-13](), [TELEMETRY.md:3-9]()

## Privacy and Guarantees

The telemetry system operates under a strict auditable contract defined in [docs/design/telemetry.md:9-13]() and summarized in [TELEMETRY.md:43-98](). Key guarantees include:
- **No Source Code:** File paths, repository names, symbol names, search queries, or content-derived strings are never collected [TELEMETRY.md:87-92]().
- **No IP Addresses:** Client IP addresses are never read or stored at the edge or downstream [docs/design/telemetry.md:28-31]().
- **First-Party Storage:** Events are written exclusively to a private Cloudflare D1 database. The ingest worker makes no outbound network requests to third-party analytics vendors [docs/design/telemetry.md:32-33]().
- **Local Aggregation:** Usage events are aggregated locally into daily rollups before transmission [docs/design/telemetry.md:35-36]().

Telemetry opt-out follows a strict precedence order evaluated in `src/telemetry/index.ts`:
1. `DO_NOT_TRACK=1` environment variable [TELEMETRY.md:20]()
2. `CODEGRAPH_TELEMETRY=0|1` environment variable [TELEMETRY.md:19]()
3. Global configuration file at `~/.codegraph/telemetry.json` [docs/design/telemetry.md:120]()
4. Default: **On** (gated by an initial stderr notice) [TELEMETRY.md:31-33]()

Sources: [docs/design/telemetry.md:26-38](), [TELEMETRY.md:10-42]()

## System Architecture

The following diagram illustrates the flow of anonymous telemetry from local processes through the network edge to storage and analytics, bridging natural language concepts to concrete code entities.

### Telemetry Data Flow Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["CLI/MCP Process"] --> TelemetryClass["src/telemetry/index.ts: Telemetry"]
        TelemetryClass --> QueueFile["~/.codegraph/telemetry-queue.jsonl"]
    end

    subgraph "CodeEntitySpace"
        QueueFile --> IngestWorker["telemetry-worker/src/index.ts: fetch()"]
        IngestWorker --> D1Store[("Cloudflare D1 Database")]
        RollupCron["telemetry-worker/src/rollup.ts: runNightly()"] --> D1Store
        DashboardAPI["telemetry-dashboard/src/api.ts: router"] --> D1Store
    end

    subgraph "AdminSpace"
        BrowserUser["Admin Browser"] --> DashboardAPI
    end
```
Sources: [docs/design/telemetry.md:4-6](), [telemetry-worker/src/index.ts:2-18]()

## Component Overview

### Telemetry Ingest Worker
The Cloudflare Worker hosted at `telemetry.getcodegraph.com` validates incoming JSON batches against a strict allowlist (`install`, `index`, `usage_rollup`, `uninstall`), strips unknown properties, and batches writes to Cloudflare D1 [docs/design/telemetry.md:41-43](). 

For details, see [Telemetry Ingest Worker](#11.1).
Sources: [docs/design/telemetry.md:41-43](), [TELEMETRY.md:108-122]()

### Telemetry Dashboard
The private analytics dashboard hosted at `stats.getcodegraph.com` reads from pre-computed daily rollup tables in D1 to render administrative chart panels and metrics without scanning raw event logs [docs/design/telemetry.md:5](), [telemetry-dashboard/src/api.ts:5-10]().

For details, see [Telemetry Dashboard](#11.2).
Sources: [docs/design/telemetry.md:5](), [telemetry-dashboard/src/api.ts:5-10]()

### Client Telemetry Collector
The client package (`src/telemetry/`) manages local usage aggregation, consent resolution, fallback queueing, and opportunistic fire-and-forget transmissions [TELEMETRY.md:111-114]().

For details, see [Client Telemetry Collector](#11.3).
Sources: [TELEMETRY.md:111-114](), [docs/design/telemetry.md:3-6]()

## Data Lifecycle and Storage

Telemetry data transitions through local buffering, ingest sanitization, nightly rollups, and retention pruning.

| Phase | Description | Code Entity / Mechanism |
| :--- | :--- | :--- |
| **Buffering** | Offline or pending events accumulate locally in JSONL format. | `telemetry-queue.jsonl` [__tests__/serve-no-telemetry.test.ts:55]() |
| **Ingestion** | Incoming payloads undergo allowlist validation and sanitization. | `sanitizeEvent` [telemetry-worker/src/index.ts:162-170]() |
| **Rollup** | A nightly cron job aggregates raw events into daily statistics. | `runNightly` [telemetry-worker/src/rollup.ts:20]() |
| **Retention** | Raw individual events are purged after a 90-day window. | `retentionDays` [telemetry-worker/src/rollup.ts:20]() |

Sources: [docs/design/telemetry.md:100-108](), [__tests__/serve-no-telemetry.test.ts:55](), [telemetry-worker/src/index.ts:162-170](), [telemetry-worker/src/rollup.ts:20]()

### Event to Storage Mapping
```mermaid
classDiagram
    class Telemetry {
        +recordUsage(kind, name)
        +recordLifecycle(event, props)
        +persistSync()
        +flushNow()
    }
    class IngestWorker {
        +fetch(request)
        +validateAllowlist()
        +sanitizeEvent()
    }
    class D1DatabaseSchema {
        +events TABLE
        +usage_rollup TABLE
        +daily_dim_counts TABLE
        +machine_first_seen TABLE
    }

    Telemetry --> IngestWorker : "POST /v1/events"
    IngestWorker --> D1DatabaseSchema : "INSERT INTO events"
```
Sources: [docs/design/telemetry.md:41-43](), [telemetry-worker/src/index.ts:93-127]()

## Related Pages
* [Telemetry Ingest Worker](#11.1) — Detailed event schema, allowlist validation, and D1 storage mechanics.
* [Telemetry Dashboard](#11.2) — API endpoints, authentication, and chart visualizations.
* [Client Telemetry Collector](#11.3) — Emitted events, opt-out flags, and privacy-by-default behavior.

---

