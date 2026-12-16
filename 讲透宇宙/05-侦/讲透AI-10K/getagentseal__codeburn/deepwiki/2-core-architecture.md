<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/scripts/stage-cli.mjs](app/scripts/stage-cli.mjs)
- [docs/architecture.md](docs/architecture.md)
- [src/main.ts](src/main.ts)
- [src/parse-worker.ts](src/parse-worker.ts)
- [src/parse-workers.ts](src/parse-workers.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/parse-workers.test.ts](tests/parse-workers.test.ts)
- [tsup.config.ts](tsup.config.ts)

</details>



The CodeBurn architecture transforms high-volume, fragmented AI coding assistant logs into structured financial and operational insights. It operates as a multi-stage pipeline moving data from raw provider-specific formats (JSONL, SQLite, protobuf) into unified internal representations for analysis, caching, aggregation, and presentation.

For detailed breakdowns of each subsystem, refer to the child pages:
- [Data Ingestion and Parsing Pipeline](#2.1) — parseAllSessions, parseJsonlLine, groupIntoTurns, compactEntry, large-JSONL scanners, parse workers, incremental append parsing.
- [Turn Classification and Workflow Insights](#2.2) — classifyTurn task categories, bash-utils command normalization, workflow insight metrics (correction rate, rework churn, time-to-first-edit), model efficiency.
- [Pricing and Cost Calculation](#2.3) — models.ts pricing engine: LiteLLM snapshot/fallback data, aliases, price overrides, flat rates, local-model savings, calculateCost, unpriced model detection, currency conversion.
- [Caching Layers](#2.4) — Overview of caching subsystems and how they interact; links to session-cache and daily-cache children.
- [Usage Aggregation and Reporting Payloads](#2.5) — usage-aggregator.ts, menubar-json payload schema, overview.ts, granular history, models-report, audit-report, sessions-report and live sessions.
- [Serve Mode and Progressive Hydration](#2.6) — src/serve.ts resident stdio server, progressive hydration events, hydration locks, and how GUI surfaces reuse a warm process.

---

## End-to-End Data Pipeline

The pipeline follows a linear progression from filesystem discovery to presentation. Every CLI command or desktop app refresh executes a coordinated pass through these layers, orchestrated by session discovery and cache hydration mechanisms [src/main.ts:20-35]().

### 1. Discovery and Ingestion
The system queries supported AI providers through a unified registry [src/providers/types.ts:108-131](). Each provider discovers local session sources via `discoverSessions()` [src/providers/types.ts:123](). 

### 2. Parsing and Normalization
Raw logs are parsed into internal structures [src/types.ts:88-170]() via `parseAllSessions()` [src/parser.ts:241-285](). Worker threads handle heavy parsing workloads when concurrency gates are met [src/parse-workers.ts:45-85](). Deduplication keys prevent double-counting across overlapping sources [src/types.ts:123]().

### 3. Classification and Costing
Parsed turns are enriched with `TaskCategory` tags via `classifyTurn()` [src/classifier.ts:14-55]() and priced using the LiteLLM-backed pricing engine via `calculateCost()` [src/models.ts:238-278]().

### 4. Aggregation and Caching
Granular calls are rolled up into project summaries and sharded daily/monthly caches (`session-cache.ts` and `daily-cache.ts`) to ensure sub-second response times on subsequent runs [src/session-cache.ts:159-200]().

### 5. Presentation Surfaces
Aggregated metrics render into interactive Ink terminal dashboards (`dashboard.ts`), status lines (`format.ts`), or structured JSON payloads consumed by desktop GUI wrappers (`main.ts`) [src/main.ts:21-36]().

---

## Architecture Diagrams

### Pipeline Flow: Natural Language Space to Code Entity Space
This diagram associates high-level user actions and raw log files with the exact functions and modules in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawFileSystemLogsJSONLAndSQLite"]
    end

    subgraph "CodeEntitySpace"
        B["getAllProviders src/providers/index.ts"] --> C["parseAllSessions src/parser.ts"]
        C --> D["ParseWorkerPool src/parse-workers.ts"]
        D --> E["groupIntoTurns src/parser.ts"]
        E --> F["classifyTurn src/classifier.ts"]
        F --> G["calculateCost src/models.ts"]
        G --> H["aggregateProjectsIntoDays src/day-aggregator.ts"]
    end

    subgraph "PresentationSpace"
        H --> I["renderDashboard src/dashboard.ts"]
        H --> J["buildMenubarPayloadForRange src/usage-aggregator.ts"]
    end

    A -- "discoverSessions" --> B
```
**Sources:** [src/providers/index.ts:25-50](), [src/parser.ts:241-285](), [src/parse-workers.ts:126-141](), [src/classifier.ts:14-55](), [src/models.ts:238-278](), [src/day-aggregator.ts:41-195](), [src/dashboard.ts:16-18](), [src/usage-aggregator.ts:19]()

### Entity Mapping: Ingestion and Normalization Flow
This diagram illustrates how raw entries flow from provider-specific representations into normalized internal type structures.

```mermaid
graph LR
    subgraph "ProviderLayer"
        P1["SessionSource src/providers/types.ts"]
        P2["SessionParser src/providers/types.ts"]
    end

    subgraph "InternalTypes"
        T1["ParsedProviderCall src/providers/types.ts"]
        T2["ParsedTurn src/types.ts"]
        T3["ClassifiedTurn src/types.ts"]
        T4["ProjectSummary src/types.ts"]
    end

    P1 -- "createSessionParser" --> P2
    P2 -- "yields" --> T1
    T1 -- "groupIntoTurns" --> T2
    T2 -- "classifyTurn" --> T3
    T3 -- "aggregation" --> T4
```
**Sources:** [src/providers/types.ts:3-131](), [src/types.ts:88-199](), [src/parser.ts:241-285]()

---

## Core Architecture Components Summary

| Subsystem | Primary Responsibility | Key Code Modules |
| :--- | :--- | :--- |
| **Ingestion & Discovery** | Locating and reading session files across providers | `src/providers/`, `src/fs-utils.ts` |
| **Parsing & Workers** | Converting JSONL/SQLite into normalized calls & turns | `src/parser.ts`, `src/parse-workers.ts` |
| **Classification** | Assigning task categories and analyzing workflow metrics | `src/classifier.ts`, `src/bash-utils.ts` |
| **Pricing Engine** | Resolving model rates, overrides, and local savings | `src/models.ts`, `src/currency.ts` |
| **Caching Layers** | Sharded session cache and durable daily aggregation | `src/session-cache.ts`, `src/daily-cache.ts`, `src/day-aggregator.ts` |
| **Aggregation & Reports** | Building reporting payloads for CLI and GUI surfaces | `src/usage-aggregator.ts`, `src/overview.ts` |
| **Serve & Hydration** | Resident stdio server and progressive event loop | `src/serve.ts` |

**Sources:** [src/parser.ts:1-10](), [src/parse-workers.ts:1-40](), [src/classifier.ts:1-20](), [src/models.ts:1-15](), [src/session-cache.ts:1-41](), [src/daily-cache.ts:1-20](), [src/usage-aggregator.ts:1-25]()

---

