<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 12 Observability and Usage · fetched 2026-11-19 -->

# Observability and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/models/pricing-service.ts](packages/core/src/models/pricing-service.ts)
- [packages/core/src/observability/request-log-model.ts](packages/core/src/observability/request-log-model.ts)
- [packages/core/src/observability/request-log-store.ts](packages/core/src/observability/request-log-store.ts)
- [packages/core/src/usage/model-attribution.ts](packages/core/src/usage/model-attribution.ts)
- [packages/core/src/usage/store.ts](packages/core/src/usage/store.ts)
- [packages/core/test/integration/observability/request-log-store.test.mjs](packages/core/test/integration/observability/request-log-store.test.mjs)
- [packages/core/test/integration/usage/usage-store.test.mjs](packages/core/test/integration/usage/usage-store.test.mjs)
- [packages/core/test/unit/models/pricing-service.test.mjs](packages/core/test/unit/models/pricing-service.test.mjs)
- [packages/ui/src/pages/home/components/network-logs.tsx](packages/ui/src/pages/home/components/network-logs.tsx)
- [packages/ui/src/pages/home/shared/logs.ts](packages/ui/src/pages/home/shared/logs.ts)
- [packages/ui/src/pages/home/shared/usage.ts](packages/ui/src/pages/home/shared/usage.ts)
- [packages/ui/test/unit/usage-format.test.ts](packages/ui/test/unit/usage-format.test.ts)

</details>



The Claude Code Router (CCR) provides a comprehensive observability suite designed to monitor request lifecycles, track AI agent behavior, and manage token consumption. By leveraging local SQLite databases managed via `RequestLogStore` [packages/core/src/observability/request-log-store.ts]() and `UsageStore` [packages/core/src/usage/store.ts](), CCR ensures that all logs and statistics remain private and accessible for real-time analysis through the Desktop UI and management endpoints.

This is a parent page providing a high-level overview of the observability subsystems. For detailed technical documentation, please refer to the child pages:

*   [Request Logs](#12.1) — RequestLogStore internals: schema, batched writes, sidecar body storage, filters/pagination, route hops and retention; request-log runtime and worker.
*   [Agent Observability and Analysis](#12.2) — Agent analysis snapshots: session grouping, tool calls and traces, trace payload extraction, concurrency time-series and the observability panel.
*   [Usage Statistics and Pricing](#12.3) — UsageStore aggregation, model attribution, pricing service and cost estimation, usage normalization, billing sync and how snapshots feed dashboard/tray.
*   [Raw Tracing](#12.4) — Wire raw tracing: spool directory, raw-trace-sync endpoint and synchronizer, updateFromRawTrace body capture policies and fallback attempt matching.

---

## System Architecture

Observability in CCR bridges runtime gateway traffic with dedicated SQLite persistence layers. The `GatewayService` intercepts and processes proxy and routing calls, emitting request metrics and usage records to `RequestLogStore` and `UsageStore` respectively.

### Architecture Data Flow

```mermaid
graph TB
    subgraph "Gateway Service"
        GW["GatewayService"]
    end
    
    subgraph "Storage Layer [packages/core/src/observability]"
        RLS["RequestLogStore (request-logs.sqlite)"]
        US["UsageStore (usage.sqlite)"]
        MPS["pricing-service.ts"]
    end
    
    subgraph "Presentation Layer [packages/ui/src/pages/home]"
        Logs["NetworkingView (network-logs.tsx)"]
        Dash["Overview Dashboard"]
    end

    GW -->|records transactions| RLS
    GW -->|emits usage events| US
    US -.->|estimates cost| MPS
    RLS -->|queries paginated logs| Logs
    US -->|aggregates stats| Dash
```

**Sources:** [packages/core/src/observability/request-log-store.ts:1-20](), [packages/core/src/usage/store.ts:1-15](), [packages/ui/src/pages/home/components/network-logs.tsx:50-62]()

---

## Core Data Entities

The observability system maps high-level agent sessions and network traffic to specific SQLite entities and TypeScript classes. 

### Code Entity Mapping

```mermaid
classDiagram
    class RequestLogStore {
        +record(input: RequestLogRecordInput)
        +updateFromRawTrace(input: RequestLogRawTraceUpdateInput)
        +list(filter: RequestLogListFilter)
    }

    class UsageStore {
        +record(event: UsageEventInput)
        +getStats(range: UsageStatsRange)
    }

    class PricingService {
        +estimateUsageCostUsd(input: UsageCostInput)
        +providerModelPricingForUsage(config, provider, model)
    }

    class ModelAttribution {
        +resolveUsageModelAttribution(config, value, options)
    }

    RequestLogStore ..> PricingService : calculates cost
    UsageStore ..> PricingService : delegates estimation
    UsageStore ..> ModelAttribution : attributes logical models
```

**Sources:** [packages/core/src/observability/request-log-store.ts:117-150](), [packages/core/src/usage/store.ts:39-56](), [packages/core/src/models/pricing-service.ts:7-24](), [packages/core/src/usage/model-attribution.ts:4-8]()

---

## Feature Overview

### Request Logs
The `RequestLogStore` records granular request and response metadata, headers, status codes, and route traces. Sensitive headers like `authorization` are filtered, and bodies can be stored via sidecar references or truncated to prevent excessive resource utilization. For details, see [Request Logs](#12.1).

### Agent Observability and Analysis
CCR groups requests into session identifiers, parsing tool calls and execution steps from agent runtimes. This data powers concurrency time-series graphs and agent-specific analysis panels in the UI. For details, see [Agent Observability and Analysis](#12.2).

### Usage Statistics and Pricing
The `UsageStore` aggregates token consumption counts (input, output, cache read/write) over sliding ranges (`today`, `24h`, `7d`, `30d`). The pricing service (`pricing-service.ts`) matches models against known providers and custom configurations to compute accurate USD cost estimates. For details, see [Usage Statistics and Pricing](#12.3).

### Raw Tracing
For advanced debugging, raw wire tracing spools payloads to a dedicated directory (`REQUEST_LOG_BODIES_DIR`) and synchronizes them via `updateFromRawTrace` handlers, ensuring complete visibility even under failure conditions and fallback retries. For details, see [Raw Tracing](#12.4).

**Sources:** [packages/core/src/observability/request-log-store.ts:1-25](), [packages/core/src/usage/store.ts:1-24](), [packages/core/src/models/pricing-service.ts:1-20]()

---

