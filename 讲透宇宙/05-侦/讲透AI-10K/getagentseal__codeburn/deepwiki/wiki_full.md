# Page: CodeBurn Overview

# CodeBurn Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [app/build/icon.png](app/build/icon.png)
- [app/renderer/assets/flame.png](app/renderer/assets/flame.png)
- [app/renderer/components/FlameMark.tsx](app/renderer/components/FlameMark.tsx)
- [app/scripts/stage-cli.mjs](app/scripts/stage-cli.mjs)
- [assets/dashboard.jpg](assets/dashboard.jpg)
- [assets/logo.ico](assets/logo.ico)
- [assets/logo.png](assets/logo.png)
- [assets/menubar-logo.png](assets/menubar-logo.png)
- [dash/public/codeburn-logo.png](dash/public/codeburn-logo.png)
- [docs/architecture.md](docs/architecture.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/parse-worker.ts](src/parse-worker.ts)
- [src/parse-workers.ts](src/parse-workers.ts)
- [tests/parse-workers.test.ts](tests/parse-workers.test.ts)
- [tsup.config.ts](tsup.config.ts)

</details>



### Purpose and Scope
CodeBurn is a local-first AI coding-assistant cost and usage tracker designed to surface token expenditure and financial cost across 41 AI coding tools and agents (`Claude Code`, `Cursor`, `Codex`, `Gemini`, `Grok`, `OpenCode`, and others) [README.md:73-77](). It operates entirely locally by discovering, parsing, and aggregating session logs already written to disk, requiring no API proxy keys or external SaaS wrappers [README.md:79-80]().

As a parent documentation page, this overview introduces CodeBurn's supported surfaces, core subsystems, and high-level architecture. For detailed installation and first-run instructions, see [Getting Started](#1.1). For domain vocabulary, see [Key Concepts and Terminology](#1.2). For directory maps and build tooling, see [Repository Layout and Build Tooling](#1.3).

Sources: `README.md:73-80`

### Supported Surfaces and Multi-Client Architecture
CodeBurn provides multiple interaction surfaces that interface with a single core engine (the `codeburn` CLI). Ambient GUI clients shell out to or communicate with the CLI via JSON contracts or IPC bridges [docs/architecture.md:5-28]().

| Surface | Architecture / Technology | Entry Point / Communication |
| :--- | :--- | :--- |
| **CLI (`src/cli.ts`)** | Node.js (TypeScript) + Commander.js | `npx codeburn` / `dist/cli.js` [package.json:6-9](), [docs/architecture.md:31-32]() |
| **Terminal TUI (`report`)** | Ink + React 19 | `npx codeburn report` (Default command) [docs/architecture.md:35]() |
| **Web Dashboard** | Vite + React SPA (`dash/`) + `src/web-dashboard.ts` | `npx codeburn web` |
| **Electron Desktop App** | Electron + React renderer + CLI bridge | `app/` (Electron main/renderer) [docs/architecture.md:7-13]() |
| **macOS Menubar App** | Swift / SwiftUI + CLI bridge | `mac/` shell out to `codeburn status --format menubar-json` [docs/architecture.md:10-28]() |
| **Windows Tray App** | Rust Tauri backend + React frontend | `windows/` Tauri runtime [docs/architecture.md:13]() |
| **GNOME Extension** | JavaScript (GSettings + Gio) | `gnome/` panel indicator [docs/architecture.md:15]() |

Sources: `package.json:6-9`, `docs/architecture.md:5-28`

### System Architecture: Natural Language Space to Code Entity Space
The end-to-end pipeline bridges raw provider logs on disk ("Natural Language Space") to structured analytical models and reporting surfaces ("Code Entity Space") [docs/architecture.md:21-25]().

**Data Ingestion and Pipeline Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Local Disk Artifacts]"
        A1["~/.claude/projects/*.jsonl"]
        A2["state.vscdb (Cursor SQLite)"]
        A3["~/.config/codex/rollouts/*.jsonl"]
    end

    subgraph "CodeEntitySpace[Parser & Aggregator Registry]"
        B1["src/providers/registry.ts: discoverAllSessions()"]
        B2["src/parser.ts: parseAllSessions()"]
        B3["src/parse-workers.ts: ParseWorkerPool"]
        B4["src/providers/types.ts: ParsedProviderCall"]
        B5["src/models.ts: calculateCost()"]
    end

    subgraph "PresentationSurfaces[Clients & Reports]"
        C1["src/cli.ts: InteractiveDashboard (TUI)"]
        C2["src/serve.ts: MenubarPayload JSON"]
        C3["app/ (Electron Renderer & CapacityDock)"]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1
    
    B1 -->|"seenKeys Set"| B2
    B2 -->|"worker threads"| B3
    B2 -->|"yields"| B4
    B4 -->|"price engine"| B5
    
    B5 --> C1
    B5 --> C2
    B5 --> C3
```
Sources: `docs/architecture.md:50-70`, `src/parse-workers.ts:9-13`

### Subsystem Relationships and Core Modules
CodeBurn is organized into modular subsystems handling ingestion, parsing, cost calculation, caching, optimization, and synchronization:

| Subsystem Module | Primary Responsibility | Key Files / Code Entities |
| :--- | :--- | :--- |
| **Provider Registry** | Discovering and dispatching parser adapters for 41+ tools. | `src/providers/registry.ts`, `src/providers/types.ts` |
| **Parser & Worker Pool** | Parsing JSONL/SQLite streams with optional multi-threading. | `src/parser.ts`, `src/parse-workers.ts` |
| **Pricing Engine** | Calculating USD cost using LiteLLM snapshots and overrides. | `src/models.ts`, `calculateCost` |
| **Sharded Session Cache** | Persisting parsed metadata per UTC month with atomic locking. | `src/session-cache.ts`, `envelope.json` |
| **Daily Aggregator** | Bucketing project metrics into durable daily summaries. | `src/day-aggregator.ts`, `src/daily-cache.ts` |
| **Optimization Engine** | Scanning session history for waste patterns and context bloat. | `src/optimize.ts`, `src/act/`, `WasteFinding` |

**Logical Flow and Caching Integration**
```mermaid
graph LR
    subgraph "Parsing & Dedup"
        D1["parseAllSessions()"]
        D2["groupIntoTurns()"]
    end

    subgraph "Storage & Caching"
        S1["src/session-cache.ts (Shards)"]
        S2["src/daily-cache.ts (Day Aggregates)"]
    end

    subgraph "Output Formatting"
        O1["src/status.ts (menubar-json)"]
        O2["src/serve.ts (Progressive Hydration)"]
    end

    D1 --> D2
    D2 --> S1
    S1 --> S2
    S2 --> O1
    S2 --> O2
```
Sources: `docs/architecture.md:58-70`, `docs/architecture.md:133-140`

### Navigation to Child Pages
For comprehensive deep dives into each subsystem, consult the child pages:
*   **[Getting Started](#1.1)** — Installation (`npx codeburn`, Node >=22.13.0), configuration paths, first run, and CLI quick tour.
*   **[Key Concepts and Terminology](#1.2)** — Domain vocabulary including `Provider`, `Session`, `Turn`, `ParsedProviderCall`, `TaskCategory`, `one-shot rate`, `retry tax`, `cache hit rate`, `Capacity Dock`, and `Glance`.
*   **[Repository Layout and Build Tooling](#1.3)** — Top-level directory layout (`src/`, `app/`, `mac/`, `windows/`, `dash/`, `gnome/`, `tests/`), `tsup` build processes, staging scripts, and performance test harnesses.

Sources: `package.json:48-50`, `README.md:73-80`, `docs/architecture.md:5-28`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/providers/codebuff.md](docs/providers/codebuff.md)
- [docs/providers/gemini.md](docs/providers/gemini.md)
- [docs/providers/open-design.md](docs/providers/open-design.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/cli.ts](src/cli.ts)
- [src/dashboard.tsx](src/dashboard.tsx)
- [src/format.ts](src/format.ts)
- [tests/cli-models-unpriced.test.ts](tests/cli-models-unpriced.test.ts)
- [tests/dashboard-resize.test.ts](tests/dashboard-resize.test.ts)
- [tests/dashboard.test.ts](tests/dashboard.test.ts)
- [tests/format-carried-cost-note.test.ts](tests/format-carried-cost-note.test.ts)
- [tests/release-build-contract.test.ts](tests/release-build-contract.test.ts)

</details>



CodeBurn is a developer-centric observability tool designed to track AI token consumption and costs directly from local session logs. It provides visibility into how AI coding assistants—such as Claude Code, Cursor, and GitHub Copilot—utilize resources across different projects, models, and task categories without requiring API proxies or wrappers [README.md:16-19]().

This page covers the technical requirements, installation paths, initial execution mechanics, configuration layout, and a quick tour of both the command-line interface and companion desktop surfaces.

Sources: [README.md:16-19]()

## Prerequisites and Runtime Environment

CodeBurn enforces strict runtime checks during startup to ensure compatibility with modern asynchronous streams, native SQLite bindings, and React renderer updates.

*   **Node.js**: Version `22.13.0` or higher is strictly required [package.json:48-50](). The entry launcher script (`src/cli.ts`) actively inspects `process.versions.node` and exits with an error code if the runtime is older [src/cli.ts:3-10]().
*   **Operating System**: macOS, Linux, or Windows. Local session logs (`~/.claude`, `~/.config/codeburn`) are automatically discovered across these environments [README.md:31-40]().
*   **Database Drivers**: For SQLite-backed providers such as Cursor and OpenCode, native database drivers are resolved locally [README.md:73-78]().

### Runtime Safeguards (`src/cli.ts`)
When `npx codeburn` executes, the root runner `src/cli.ts` performs two critical pre-flight actions before loading any core modules:
1.  **Version Enforcement**: Parses major and minor version numbers, requiring `major >= 22` and `minor >= 13` [src/cli.ts:3-10]().
2.  **React Memory Leak Prevention**: Forces `NODE_ENV` to `"production"` if it is unset [src/cli.ts:12-19](). This prevents React's development build from recording un-pruned `performance.measure()` entries into Node's user-timing buffer during interactive dashboard sessions, avoiding V8 out-of-memory crashes [src/cli.ts:12-19]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["User CLI Invocation (npx codeburn)"]
    end

    subgraph "Code Entity Space"
        LAUNCH["src/cli.ts"]
        CHECK["process.versions.node check"]
        ENV["process.env.NODE_ENV = 'production'"]
        MAIN["import('./main.js')"]
    end

    CLI --> LAUNCH
    LAUNCH --> CHECK
    CHECK -- "Node >= 22.13.0" --> ENV
    ENV --> MAIN
```
Sources: [package.json:48-50](), [src/cli.ts:3-24]()

## Installation and Execution Modes

CodeBurn can be executed on-demand without installation via package runners, or installed globally for regular system access.

### Installation Options
*   **One-time Execution**: `npx codeburn` or `bunx codeburn` [README.md:45-52]()
*   **Global NPM Install**: `npm install -g codeburn` [package.json:5-9]()
*   **Homebrew (macOS/Linux)**: `brew tap getagentseal/codeburn && brew install codeburn` [README.md:31-40]()

### Execution Flow and CLI Routing
When executed, the binary defined in `package.json` points to `dist/cli.js`, which wraps `src/cli.ts` [package.json:5-9](). Command-line arguments are parsed using `commander` within `src/main.ts`, routing execution either to non-interactive reports, export handlers, or the interactive TUI (`src/dashboard.tsx`).

```mermaid
graph LR
    subgraph "Natural Language Space"
        CMD_USER["Terminal Command Input"]
    end

    subgraph "Code Entity Space"
        BIN["package.json bin: dist/cli.js"]
        RUNNER["src/cli.ts"]
        ROUTER["src/main.ts (Commander)"]
        DASH["src/dashboard.tsx (InteractiveDashboard)"]
    end

    CMD_USER --> BIN
    BIN --> RUNNER
    RUNNER --> ROUTER
    ROUTER -- "Default / no sub command" --> DASH
```
Sources: [package.json:5-9](), [src/cli.ts:1-24](), [src/dashboard.tsx:29-30]()

## First Run, Discovery, and Caching Pipeline

On its first invocation, CodeBurn automatically discovers provider session logs across well-known local filesystem locations. It scans directories such as `~/.claude/projects/` for Claude Code, SQLite state databases for Cursor, and custom stores for other integrated tools.

To ensure fast subsequent startups, CodeBurn maintains a **Durable Daily Cache** and sharded session structures [CHANGELOG.md:75-75](). The ingestion subsystem normalizes entries, groups turns, and compacts historical session files.

Sources: [CHANGELOG.md:75-75]()

## Configuration and Environment

CodeBurn stores persistent configurations, user plans, budget overrides, and caches in a designated local directory structure.

*   **Config Location**: `~/.config/codeburn/config.json`
*   **Cache Location**: Managed via `CODEBURN_CACHE_DIR` (defaulting to `~/.cache/codeburn/`) [tests/cli-models-unpriced.test.ts:16-16]()

### Plans, Budgets, and Currency
Users can define subscription tiers (e.g., Claude Pro, Cursor Pro) and spend caps [README.md:86-86](). Currency conversion is handled dynamically using FX integration rates, ensuring costs reflect local fiat representations [CHANGELOG.md:40-40]().

Sources: [README.md:86-86](), [CHANGELOG.md:40-40](), [tests/cli-models-unpriced.test.ts:16-16]()

## Quick Tour of Main Commands and Desktop Surfaces

The CLI provides both rich terminal interfaces and programmatic outputs, while companion desktop surfaces bridge local data to system trays, menubars, and graphical applications.

### Core CLI Commands

| Command | Purpose / Target Entity |
| :--- | :--- |
| `codeburn` | Launches the interactive TUI dashboard (`InteractiveDashboard` in `src/dashboard.tsx`) [src/dashboard.tsx:29-30](), [README.md:52-52]() |
| `codeburn today` | Displays summarized usage for the current local day [src/format.ts:59-61](), [README.md:52-52]() |
| `codeburn month` | Displays aggregated usage for the current calendar month [src/format.ts:61-61]() |
| `codeburn report` | Generates detailed tabular reports with date filtering options [README.md:52-60]() |
| `codeburn optimize` | Scans session files for waste detectors via `scanAndDetect` [src/dashboard.tsx:16-16]() |
| `codeburn compare` | Opens side-by-side model performance and cost analysis via `CompareView` [src/dashboard.tsx:22-22]() |
| `codeburn export` | Exports raw or aggregated usage metrics to CSV or JSON formats [README.md:52-60]() |

### Desktop Surfaces & Companion Apps
*   **Interactive Terminal Dashboard (TUI)**: Built with `ink` and `react`, featuring debounced resize streams and alternate screen buffering [src/dashboard.tsx:5-45]().
*   **Web Dashboard**: Hosted locally via `npx codeburn web` [README.md:45-46](), backed by `src/web-dashboard.ts` and the Vite React SPA under `dash/` [package.json:19-19]().
*   **macOS Menubar & Windows Tray**: Native companion applications featuring the **Capacity Dock** for live quota tracking and token consumption rings [README.md:64-68]().

Sources: [README.md:45-68](), [src/dashboard.tsx:5-45](), [package.json:19-19]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/act/optimize-apply.ts](src/act/optimize-apply.ts)
- [src/act/plans.ts](src/act/plans.ts)
- [src/act/report.ts](src/act/report.ts)
- [src/act/types.ts](src/act/types.ts)
- [src/main.ts](src/main.ts)
- [src/optimize.ts](src/optimize.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/act-report.test.ts](tests/act-report.test.ts)
- [tests/mcp-coverage.test.ts](tests/mcp-coverage.test.ts)
- [tests/optimize-apply.test.ts](tests/optimize-apply.test.ts)
- [tests/optimize-fs.test.ts](tests/optimize-fs.test.ts)
- [tests/optimize.test.ts](tests/optimize.test.ts)
- [tests/parser-compact-entry.test.ts](tests/parser-compact-entry.test.ts)
- [tests/parser-large-json-scanner.test.ts](tests/parser-large-json-scanner.test.ts)
- [tests/parser-large-session.test.ts](tests/parser-large-session.test.ts)

</details>



This page defines the core domain vocabulary and technical entities used throughout the CodeBurn codebase. Understanding these concepts is essential for navigating the data ingestion pipeline, caching layers, analytics engines, and desktop GUI bridges.

## Purpose and Scope

CodeBurn is a local-first telemetry engine that discovers, parses, caches, and aggregates session transcripts across 41 AI coding tools and providers. It converts heterogeneous, unstructured log streams into a uniform, typed data model. This allows developers to track token spend, evaluate model efficiency, measure task-level performance, and inspect live provider quotas without relying on external proxies or cloud wrappers.

Sources: [README.md:73-80](), [src/parser.ts:10-47]()

---

## Core Domain Entities

The architecture relies on a strict hierarchy of data structures that transform raw disk artifacts into structured analytical models.

### Provider
A **Provider** is a plugin implementation representing a distinct AI coding tool (e.g., Claude Code, Cursor, Codex, Gemini). Each provider encapsulates log discovery logic, parsing rules, display name mappings, and quota client integrations.
- **Interface Definition:** Defined by the `Provider` interface (`name`, `displayName`, `discoverSessions()`, `createSessionParser()`) [src/providers/types.ts:108-131]().
- **Registry:** Managed globally via `getAllProviders` and discovered through `discoverAllSessions` [src/providers/index.ts:15-20](), [src/parser.ts:10]().

### Session
A **Session** represents a single execution or continuous interaction within a project workspace. In storage and aggregation layers, sessions are summarized by `SessionSummary` and built from individual `SessionSource` records.
- **Data Structure:** `SessionSummary` aggregates total costs, input/output tokens, tool breakdowns, and turns [src/types.ts:106-130]().
- **Source Tracking:** Raw file paths or database handles are wrapped in `SessionSource` structs during discovery [src/providers/types.ts:3-25]().

### ParsedProviderCall
A **ParsedProviderCall** is the raw, normalized record produced by a provider-specific session parser for a single LLM request-response exchange. It records exact token metrics, cache states, raw tools, and estimated costs.
- **Data Structure:** `ParsedProviderCall` in [src/providers/types.ts:31-97]().
- **Fields:** Includes `provider`, `model`, `inputTokens`, `outputTokens`, `cacheCreationInputTokens`, `cacheReadInputTokens`, `costUSD`, `tools`, `bashCommands`, and `deduplicationKey`.

### Turn
A **Turn** represents an atomic unit of user interaction consisting of a single user prompt paired with one or more assistant API calls and resulting tool executions.
- **Raw Form:** `ParsedTurn` [src/types.ts:88-107]() captures the user message, assistant calls, timestamps, git branches, and PR references.
- **Enriched Form:** `ClassifiedTurn` adds computed fields such as `category`, `retries`, `hasEdits`, and sub-categorization [src/types.ts:193-199]().

### TaskCategory
A **TaskCategory** is a classification label assigned to a `Turn` to identify the underlying intent of the developer-agent interaction (e.g., `coding`, `debugging`, `exploration`, `refactoring`, `testing`, `planning`).
- **Enumeration:** Defined as union types in `TaskCategory` [src/types.ts:178-192]().
- **Classification Engine:** Assigned via `classifyTurn` utilizing keyword matching and tool pattern heuristics [src/classifier.ts:65](), [src/classifier.ts:150-174]().

Sources: [src/providers/types.ts:31-131](), [src/types.ts:88-130](), [src/types.ts:178-199](), [src/classifier.ts:65]()

---

## Data Flow: Natural Language Space to Code Entity Space

The following diagram illustrates how raw files and logs on disk are ingested by the provider subsystem and transformed into typed core entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FileClaude["~/.claude/projects/*.jsonl"]
        FileCursor["state.vscdb SQLite Store"]
        FileOpenCode["opencode sessions/*.db"]
    end

    subgraph "CodeEntitySpace"
        SessionSrc["SessionSource (src/providers/types.ts)"]
        Parser["SessionParser (src/providers/types.ts)"]
        ProviderCall["ParsedProviderCall (src/providers/types.ts)"]
        Turn["ParsedTurn (src/types.ts)"]
        Classified["ClassifiedTurn (src/types.ts)"]
    end

    FileClaude -->|"discoverSessions()"| SessionSrc
    FileCursor -->|"discoverSessions()"| SessionSrc
    FileOpenCode -->|"discoverSessions()"| SessionSrc

    SessionSrc -->|"createSessionParser()"| Parser
    Parser -->|"parse()"| ProviderCall
    ProviderCall -->|"groupIntoTurns()"| Turn
    Turn -->|"classifyTurn()"| Classified
```
*Sources: [src/providers/types.ts:3-131](), [src/parser.ts:10-47](), [src/classifier.ts:65]*

---

## Efficiency and Diagnostic Metrics

### One-Shot Rate
The percentage of turns within a given category or project that complete successfully without requiring iterative corrections, retries, or error workarounds. Higher one-shot rates indicate high model efficiency for specific tasks.
- **Computation:** Derived from turn success and retry counts during aggregation [src/types.ts:122](), [CHANGELOG.md:6]().

### Retry Tax
The financial and token overhead incurred by repetitive correction loops (e.g., alternating between edit tool failures, error results, and subsequent patch attempts). CodeBurn tracks retry metrics to expose wasted model bandwidth.
- **Detection:** Counted via `countRetries` and failure markers across assistant calls [src/classifier.ts:124-144](), [src/types.ts:153-156]().

### Cache Hit Rate
The efficiency ratio measuring how many input tokens were served from provider prompt caches compared to total input tokens processed.
- **Fields:** Calculated from `cacheReadInputTokens` divided by total input tokens (`TokenUsage`) [src/types.ts:1-9]().

Sources: [src/types.ts:1-9](), [src/classifier.ts:124-144](), [CHANGELOG.md:6]()

---

## Desktop and Operational Concepts

### Capacity Dock
The floating or screen-edge hover panel integrated into the macOS menubar app and Windows Tauri tray application. It displays live provider usage rings, running sessions, and token consumption in real-time.
- **Implementation:** Driven by live session payloads and quota services [CHANGELOG.md:8-16]().

### Glance
A summary view card within the Capacity Dock. It provides a compact breakdown of running session branches, active models, elapsed times, context consumption percentages, and time-to-reset quota windows.
- **Implementation:** Rendered via `menubar-json` status payloads (`liveSessions` and `providerDetails`) [CHANGELOG.md:12]().

### Plan and Budget
The user-configured financial boundaries and billing intervals. Users set custom monthly budgets, reset days, and provider allowances to project monthly expenditure.
- **Configuration & Evaluation:** Managed via `config.ts`, `plans.ts`, and budget status calculators [src/main.ts:48-49](), [src/budget.ts]().

### Quota
Live API capacity and subscription window tracking across supported providers. CodeBurn queries local authentication stores and provider APIs to surface rate-limit windows and remaining token allowances.
- **Implementation:** Modular quota clients located under `src/quota/` [CHANGELOG.md:8]().

### Work Unit Lineage
The structured linkage connecting parent sessions to spawned subagent sidechains or multi-agent workflows. It ensures that subagent transcripts are correctly attributed to their launching parent turn.
- **Data Structure:** Encapsulated in `SessionLineage` and file-level metadata [src/session-cache.ts:145-149](), [src/providers/kimicode.ts:14]().

Sources: [CHANGELOG.md:8-16](), [src/main.ts:48-49](), [src/session-cache.ts:145-149]()

---

## Data Flow: Turn Classification and Workflow Insights

This diagram details the path from raw API calls to classified workflow categories and operational metrics.

```mermaid
graph TD
    subgraph "RawTokenSpace"
        PC["ParsedProviderCall (src/providers/types.ts)"]
    end

    subgraph "AggregationAndGrouping"
        GT["groupIntoTurns (src/parser.ts)"]
        PT["ParsedTurn (src/types.ts)"]
    end

    subgraph "ClassificationEngine"
        CT["classifyTurn (src/classifier.ts)"]
        TC["TaskCategory (src/types.ts)"]
        RC["Retry Counter & Edit Flags"]
    end

    subgraph "InsightsOutput"
        OneShot["One-Shot Rate Calculation"]
        RetryTax["Retry Tax & Rework Metrics"]
    end

    PC --> GT
    GT --> PT
    PT --> CT
    CT --> TC
    CT --> RC
    TC --> OneShot
    RC --> RetryTax
```
*Sources: [src/parser.ts:43](), [src/classifier.ts:65](), [src/types.ts:178-199]*

---

## Summary Table of Key Concepts

| Term | Domain Definition | Code Reference / Source |
| :--- | :--- | :--- |
| **Provider** | Plugin abstraction for an AI tool or agent runner. | `Provider` [src/providers/types.ts:108-131]() |
| **Session** | Continuous work unit in a project environment. | `SessionSummary` [src/types.ts:106-130]() |
| **ParsedProviderCall** | Normalized request-response record from disk logs. | `ParsedProviderCall` [src/providers/types.ts:31-97]() |
| **Turn** | Atomic user prompt paired with assistant responses. | `ParsedTurn` [src/types.ts:88-107]() |
| **TaskCategory** | Categorical intent label assigned to a turn. | `TaskCategory` [src/types.ts:178-192]() |
| **One-Shot Rate** | Percentage of turns succeeding without retries. | `oneShotTurns` [CHANGELOG.md:6]() |
| **Retry Tax** | Token/cost waste caused by repetitive error correction. | `countRetries()` [src/classifier.ts:124-144]() |
| **Cache Hit Rate** | Proportion of input tokens served from prompt cache. | `cacheReadInputTokens` [src/types.ts:1-9]() |
| **Capacity Dock** | Desktop GUI screen-edge panel for live monitoring. | Menubar/Tray UI [CHANGELOG.md:8-16]() |
| **Glance** | Summary card showing running sessions and quotas. | Payload schema [CHANGELOG.md:12]() |
| **Plan / Budget** | Financial thresholds and billing period tracking. | `CodeburnConfig` [src/main.ts:48-49]() |
| **Quota** | Real-time rate limits and capacity window tracking. | `src/quota/` [CHANGELOG.md:8]() |
| **Lineage** | Parent-child tracking for multi-agent transcripts. | `SessionLineage` [src/session-cache.ts:145-149]() |

Sources: [src/providers/types.ts:31-131](), [src/types.ts:1-130](), [src/classifier.ts:124-144](), [CHANGELOG.md:6-16]()

---

# Page: Repository Layout and Build Tooling

# Repository Layout and Build Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/.gitignore](app/.gitignore)
- [app/README.md](app/README.md)
- [app/build/appx-extensions.xml](app/build/appx-extensions.xml)
- [app/renderer/components/AboutModal.test.tsx](app/renderer/components/AboutModal.test.tsx)
- [app/scripts/after-pack.cjs](app/scripts/after-pack.cjs)
- [app/scripts/buildStamp.test.ts](app/scripts/buildStamp.test.ts)
- [app/scripts/buildStamp.ts](app/scripts/buildStamp.ts)
- [app/scripts/stage-cli.mjs](app/scripts/stage-cli.mjs)
- [app/scripts/stage-menubar.mjs](app/scripts/stage-menubar.mjs)
- [app/tsconfig.json](app/tsconfig.json)
- [app/vite.config.ts](app/vite.config.ts)
- [app/vitest.config.ts](app/vitest.config.ts)
- [docs/architecture.md](docs/architecture.md)
- [docs/release-acceptance/README.md](docs/release-acceptance/README.md)
- [docs/release-acceptance/cases.csv](docs/release-acceptance/cases.csv)
- [perf/BASELINES.md](perf/BASELINES.md)
- [perf/ITERATION-LOG.md](perf/ITERATION-LOG.md)
- [scripts/perf/gen-fixture.mjs](scripts/perf/gen-fixture.mjs)
- [scripts/perf/lib.mjs](scripts/perf/lib.mjs)
- [scripts/perf/run-metric.mjs](scripts/perf/run-metric.mjs)
- [src/parse-worker.ts](src/parse-worker.ts)
- [src/parse-workers.ts](src/parse-workers.ts)
- [tests/parse-workers.test.ts](tests/parse-workers.test.ts)
- [tsup.config.ts](tsup.config.ts)

</details>



This section covers the repository layout, top-level directory responsibilities, `tsup` build configuration, desktop staging scripts, and the performance testing harness. CodeBurn operates as a core TypeScript CLI (`src/`) paired with multiple native or web-based UI surfaces (`app/`, `mac/`, `windows/`, `dash/`, `gnome/`) that communicate through structured command output and IPC bridges [docs/architecture.md:5-28]().

Sources: [docs/architecture.md:1-28](), [app/README.md:1-21]()

## Top-Level Directory Map

The repository is organized into distinct directories separating the core engine, platform-specific desktop shells, test infrastructure, and performance measurement tools.

| Directory | Target / Subsystem | Primary Responsibilities & Code Entities |
|---|---|---|
| `src/` | Core Engine & CLI | Commander entry point (`src/main.ts`), session parsers (`src/parser.ts`), parse workers (`src/parse-workers.ts`), pricing engine (`src/models.ts`), daily caches (`src/daily-cache.ts`), and serve mode (`src/serve.ts`). |
| `app/` | Electron Desktop App | Electron main process, preload bridge, and React renderer (`app/renderer/`) leveraging the staged CLI (`app/scripts/stage-cli.mjs`) [app/README.md:1-29](). |
| `mac/` | macOS Menubar App | Swift and SwiftUI menubar application (`CodeBurnApp`, `AppDelegate`, `CapacityDockController`), shelling out to `codeburn status --format menubar-json` [docs/architecture.md:27](). |
| `windows/` | Windows Tray App | Rust Tauri backend and React frontend (`windows/src-tauri/`), staging via `app/scripts/stage-menubar.mjs`. |
| `dash/` | Web Dashboard SPA | Vite React single-page application (`UsageChart`, `ContextExplorer`, API client) paired with `src/web-dashboard.ts`. |
| `gnome/` | GNOME Extension | JavaScript panel indicator (`CodeBurnIndicator`) interacting with CLI status output [docs/architecture.md:15](). |
| `docs/` | Documentation | Architectural maps, release acceptance guides, and release ledgers (`docs/architecture.md`). |
| `tests/` | Test Suites | Vitest verification suites for providers, security rules, fixtures, and fake-home isolation (`tests/parse-workers.test.ts`). |
| `scripts/` | Tooling & Harness | Performance benchmarking scripts (`scripts/perf/run-metric.mjs`), fixture generators, and build helpers. |
| `perf/` | Baselines & Logs | Local output runs, iteration logs, and performance baselines (`perf/BASELINES.md`). |

Sources: [docs/architecture.md:1-47](), [.gitignore:1-58](), [app/README.md:1-46]()

## CLI Compilation and Bundling

The core CLI and worker threads are compiled using `tsup`, targeting Node.js environment layers as ESM bundles [tsup.config.ts:1-13](). 

The build entry points are defined in the bundler configuration:
- `src/main.ts`: The primary CLI entry point invoked by Commander.js and published via the `bin` field in root `package.json` [docs/architecture.md:31]().
- `src/parse-worker.ts`: The dedicated worker thread entry point supporting off-thread cold session parsing via `worker_threads` [src/parse-workers.ts:1-141]().

External packages such as `@modelcontextprotocol/sdk` and `zod` are marked external during bundling to preserve runtime dependency resolution [tsup.config.ts:12](). Source maps are enabled (`sourcemap: true`), and output artifacts are placed in the `dist/` directory [tsup.config.ts:7-10]().

Sources: [tsup.config.ts:1-13](), [src/parse-workers.ts:1-40]()

## Staging Scripts and Desktop Packaging

Desktop applications package a version-matched, self-contained copy of the root CLI along with its production dependency closure to operate without pre-requisite global installations [app/scripts/stage-cli.mjs:1-20]().

### CLI Staging (`stage-cli.mjs`)
The staging script (`app/scripts/stage-cli.mjs`) executes the following workflow:
1. Validates the existence of `dist/cli.js`, `dist/main.js`, and `dist/parse-worker.js` [app/scripts/stage-cli.mjs:35-39]().
2. Copies root `package.json` and compiled distribution bundles into `app/build/cli/` [app/scripts/stage-cli.mjs:44-50]().
3. Injects a launch shim (`launch.js`) that drops generated script parameters when running under Electron (`ELECTRON_RUN_AS_NODE`) while preserving direct `serve` commands [app/scripts/stage-cli.mjs:52-68]().
4. Queries npm for production dependency paths via `npm ls --parseable --omit=dev --all` and clones top-level dependency directories into `app/build/cli/node_modules/` [app/scripts/stage-cli.mjs:70-114]().
5. Verifies the presence of required external runtime dependencies (`chalk`, `react`, `ink`, `zod`, `undici`, `@modelcontextprotocol/sdk`) [app/scripts/stage-cli.mjs:118-125]().

### Menubar Staging (`stage-menubar.mjs`)
For Windows builds, `app/scripts/stage-menubar.mjs` stages MSI installers or raw executables (`codeburn-menubar.exe`), validates SHA-256 checksums, and places them in `app/build/menubar/` for packaging via `electron-builder` [app/scripts/stage-menubar.mjs:1-117]().

Sources: [app/scripts/stage-cli.mjs:1-142](), [app/scripts/stage-menubar.mjs:1-117]()

## Performance Harness

Performance metrics and wait-path latencies are measured using an isolated runner script (`scripts/perf/run-metric.mjs`) [scripts/perf/run-metric.mjs:1-74](). 

The harness targets specific operational metrics against isolated temporary homes (`--home <isolated-home>`) without requiring full packaged GUI installations [scripts/perf/run-metric.mjs:5-74](). Supported metrics include:
- `session-parse`: Cold-start corpus discovery and parsing throughput (`PERF-PARSE-001`) [scripts/perf/run-metric.mjs:32]().
- `incremental-reparse`: Incremental delta evaluation via file appends (`PERF-PARSE-002`) [scripts/perf/run-metric.mjs:33,83-106]().
- `period-switch`: View-switch and aggregation speed across summary periods [scripts/perf/run-metric.mjs:34]().
- `cold-start-cli`: Cold execution latency for standard status queries [scripts/perf/run-metric.mjs:35]().
- `dock-tui-proxy`: Inter-process proxy overhead tests [scripts/perf/run-metric.mjs:36]().

Durations, peak RSS memory consumption, and process execution codes are captured via helper utilities (`scripts/perf/lib.mjs`) and written out to JSON receipts under `perf/results/` [scripts/perf/run-metric.mjs:108-156]().

Sources: [scripts/perf/run-metric.mjs:1-171]()

## Natural Language Space to Code Entity Space: Build & Staging Pipeline

```mermaid
graph TD
    A["TypeScript Source Code"] -->| "tsup compiler" | B["tsup.config.ts"]
    B --> C["dist/main.js"]
    B --> D["dist/parse-worker.ts"]
    C --> E["app/scripts/stage-cli.mjs"]
    D --> E
    E --> F["app/build/cli/"]
    F --> G["Electron Desktop App"]
    H["Cargo Tauri Build"] --> I["app/scripts/stage-menubar.mjs"]
    I --> J["app/build/menubar/"]
    J --> K["Windows Tray App"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J,K default;
```

Sources: [tsup.config.ts:1-13](), [app/scripts/stage-cli.mjs:1-68](), [app/scripts/stage-menubar.mjs:1-94]()

## Natural Language Space to Code Entity Space: Workspace Layout Architecture

```mermaid
graph TD
    Root["CodeBurn Repository Root"] --> Src["src/ CLI & Core Engine"]
    Root --> App["app/ Electron Shell"]
    Root --> Mac["mac/ Swift Menubar"]
    Root --> Win["windows/ Tauri Tray"]
    Root --> Dash["dash/ Vite React SPA"]
    Root --> Gnome["gnome/ GNOME Extension"]
    Root --> Perf["scripts/perf/ Harness"]

    Src --> Main["src/main.ts"]
    Src --> Parser["src/parser.ts"]
    Src --> Workers["src/parse-workers.ts"]
    Src --> Serve["src/serve.ts"]

    App --> ElectronMain["app/electron/main.ts"]
    App --> StageCli["app/scripts/stage-cli.mjs"]

    Mac --> CodeBurnApp["CodeBurnApp (Swift)"]
    Win --> TauriBackend["tauri (Rust)"]
    Perf --> RunMetric["scripts/perf/run-metric.mjs"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Root,Src,App,Mac,Win,Dash,Gnome,Perf,Main,Parser,Workers,Serve,ElectronMain,StageCli,CodeBurnApp,TauriBackend,RunMetric default;
```

Sources: [docs/architecture.md:5-47](), [app/README.md:1-21](), [scripts/perf/run-metric.mjs:1-30]()

---

# Page: Core Architecture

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

# Page: Data Ingestion and Parsing Pipeline

# Data Ingestion and Parsing Pipeline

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
- [tests/parser-incremental-append.test.ts](tests/parser-incremental-append.test.ts)
- [tests/parser-rich-capture.test.ts](tests/parser-rich-capture.test.ts)
- [tests/session-cache-rich-capture.test.ts](tests/session-cache-rich-capture.test.ts)
- [tsup.config.ts](tsup.config.ts)

</details>



The Data Ingestion and Parsing Pipeline is the foundational subsystem of CodeBurn. It is responsible for discovering raw log files from various AI providers, reading them efficiently from disk, deduplicating messages, distributing parsing workloads across threads for large corpora, handling incremental appends, and transforming unstructured JSONL, SQLite, or protobuf data into structured `ParsedTurn` and `SessionSummary` objects for downstream analysis.

Sources: [docs/architecture.md:48-71](), [src/parser.ts:1-47]()

## Pipeline Overview and Data Flow

The pipeline operates in a linear sequence: discovery, reading, parsing, grouping, classification, and summarization. 

### Logic Flow: Raw Data to Project Summary

1. **Discovery**: The system identifies session files using provider-specific logic via `discoverAllSessions()` [src/parser.ts:10]().
2. **Reading**: Files are read from disk using a memory-aware strategy in `readSessionLines()` that uses streaming to keep memory usage stable [src/fs-utils.ts:6-6]().
3. **Parsing**: Raw lines are converted into entries, extracting token usage, tools, and metadata.
4. **Grouping**: Sequential entries are grouped into turns via turn assembly logic (a user message followed by one or more assistant responses/tool calls).
5. **Classification**: Each turn is analyzed by `classifyTurn()` to determine its `TaskCategory` [src/parser.ts:65-65]().
6. **Summarization**: Turns are aggregated into `SessionSummary` and `ProjectSummary` objects [src/types.ts:57-59]().

### Data Flow Diagram

The following diagram maps the transition from "Natural Language Space" (User/Assistant interactions on disk) to "Code Entity Space" (the internal data structures).

"Pipeline Data Transformation"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawLogFiles(\".jsonl\"/\".vscdb\")]
    end

    subgraph "CodeEntitySpace"
        B["discoverAllSessions()"]
        C["readSessionLines()"]
        D["parseAllSessions()"]
        E["groupIntoTurns()"]
        F["ParsedTurn"]
        G["ProjectSummary"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: [src/parser.ts:5-10](), [src/fs-utils.ts:6-6](), [src/types.ts:57-59]()

## Session Discovery, Reading, and Scanners

The pipeline begins by invoking provider discovery routines which return paths to raw logs processed by file utilities.

### Memory-Aware File Reading and Large-JSONL Scanners
To prevent Out-Of-Memory (OOM) errors when processing large session logs and large-JSONL files, CodeBurn implements a tiered reading and scanning strategy:
* **Small Files (< 8MB)**: Read directly into memory using `readFile()` for maximum speed [src/fs-utils.ts:2-2]().
* **Large Files (8MB - 128MB)**: Processed via streams (`createReadStream` and `readline`) to maintain stable memory profiles [src/fs-utils.ts:6-6]().
* **Oversize Files (> 128MB)**: Handled safely or skipped with warnings under verbose environments to protect the V8 heap.
* **Streaming Safety Limits**: Line-by-line streaming scanners enforce strict memory bounds and handle incremental offset tracking.

Sources: [src/parser.ts:1-16](), [src/fs-utils.ts:1-6]()

## Parsing, Compacting, and Turn Grouping

The core transformation logic resides in `src/parser.ts` and associated modules.

### `parseAllSessions` and `parseJsonlLine`
The primary entry point `parseAllSessions()` orchestrates parsing across all enabled provider modules [src/parser.ts:5](). Individual JSONL lines are parsed via provider line parsers, transforming raw JSON into typed structures.

### `compactEntry` and Entry Management
Duplicate streams, streaming re-emits of assistant messages (where an assistant message ID is re-emitted with growing token usage), and delta updates are collapsed via compaction routines. The last complete record or accumulated delta wins, preventing inflated counts.

### Turn Grouping (`groupIntoTurns`)
CodeBurn organizes data into conversational turns. A turn starts when a user message is encountered [src/parser.ts:8-64](). Subsequent assistant messages, tool invocations, and tool results are bound to that turn until the next user message or session boundary.

"Turn Grouping and Parsing Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["JSONLLines"]
    end

    subgraph "CodeEntitySpace"
        B["parseJsonlLine()"]
        C["compactEntry()"]
        D["groupIntoTurns()"]
        E["ClassifiedTurn"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: [src/parser.ts:5-64](), [src/types.ts:51-56]()

## Parse Workers and Parallel Cold Parsing

When processing a cold corpus with high pending volume, CodeBurn offloads CPU-intensive whole-file parsing to worker threads via `src/parse-workers.ts`.

### Worker Pool Decision Engine (`decideParseWorkers`)
The decision to spawn parse workers is governed by `decideParseWorkers()` [src/parse-workers.ts:45-85](). It evaluates system capacity, core counts, available memory (`process.availableMemory()`), and pending workload bytes:
* **Workload Gate**: Pending bytes must exceed minimum thresholds (e.g., `200 MB`) [src/parse-workers.ts:24-24]().
* **Core and Memory Gates**: Systems with $\le 2$ cores or insufficient available memory fall back strictly to serial parsing [src/parse-workers.ts:65-66]().
* **Environment Override**: `CODEBURN_PARSE_WORKERS` allows manual tuning or forced serial execution (`0`) [src/parse-workers.ts:54-60]().

### `ParseWorkerPool` Execution
`ParseWorkerPool` spawns worker threads running `parse-worker.ts`, feeding them whole-file parse jobs (`ParseJob`) [src/parse-workers.ts:112-115]() while maintaining cross-file state (deduplication sets, canonical project paths, PR correlations) on the main thread.

Sources: [docs/architecture.md:72-132](), [src/parse-workers.ts:1-141](), [tests/parse-workers.test.ts:1-85]()

## Incremental Append Parsing

To optimize subsequent runs after initial ingestion, CodeBurn supports incremental append parsing.

### Warm Appends and `lastCompleteLineOffset`
When a session file has already been parsed and cached, its state is stored alongside a `lastCompleteLineOffset` file pointer [src/session-cache.ts:105-105](). 
* During a refresh, the parser reads only from `startByteOffset` onwards rather than re-reading the entire file from byte zero [tests/parser-incremental-append.test.ts:14-18]().
* New lines appended since the last cache write are parsed and merged into existing turns.
* Torn or incomplete final lines (malformed JSON without a trailing newline) are gracefully handled and deferred until complete.

Sources: [src/session-cache.ts:100-112](), [tests/parser-incremental-append.test.ts:1-162]()

---

# Page: Turn Classification and Workflow Insights

# Turn Classification and Workflow Insights

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/providers/pi.md](docs/providers/pi.md)
- [src/act/model-defaults.ts](src/act/model-defaults.ts)
- [src/bash-utils.ts](src/bash-utils.ts)
- [src/classifier.ts](src/classifier.ts)
- [src/providers/pi.ts](src/providers/pi.ts)
- [src/session-population.ts](src/session-population.ts)
- [src/workflow-insights.ts](src/workflow-insights.ts)
- [tests/act-model-defaults.test.ts](tests/act-model-defaults.test.ts)
- [tests/bash-commands.test.ts](tests/bash-commands.test.ts)
- [tests/classifier.test.ts](tests/classifier.test.ts)
- [tests/optimize-sidechains.test.ts](tests/optimize-sidechains.test.ts)
- [tests/providers/omp.test.ts](tests/providers/omp.test.ts)
- [tests/providers/pi.test.ts](tests/providers/pi.test.ts)
- [tests/workflow-insights.test.ts](tests/workflow-insights.test.ts)

</details>



This page details the core subsystems responsible for analyzing parsed sessions: the turn classification engine (`classifyTurn`), command normalization utilities (`bash-utils.ts`), and advanced workflow insight metrics including user correction rates, file rework churn, time-to-first-edit, and model efficiency recommendations.

---

## 1. Turn Classification Engine

The turn classification engine transforms a raw `ParsedTurn` into a `ClassifiedTurn` by assigning one of 13 specific `TaskCategory` labels [src/classifier.ts:1-156](). The classification uses a hierarchical approach combining tool-usage patterns, keyword heuristics, and regex-based command analysis [src/classifier.ts:61-155]().

### Classification Pipeline

The classification process follows a fallback-oriented pipeline:
1. **Tool Analysis**: If the turn contains tool calls, it is categorized based on the specific tools invoked (`Edit`, `Bash`, `Read`, etc.) via `classifyByToolPattern` [src/classifier.ts:61-95]().
2. **Keyword Refinement**: For turns identified as `coding` or `exploration` via tools, the engine applies `refineByKeywords` to assign granular labels like `debugging` or `refactoring` based on prompt wording [src/classifier.ts:120-138]().
3. **Conversation Heuristics**: If no tools were used, the engine falls back to `classifyConversation`, which analyzes the user's natural language message using regex patterns [src/classifier.ts:140-155]().

### Natural Language to Code Entity Mapping

**Turn Classification Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["turn.userMessage"]
        DEBUG_RE["DEBUG_KEYWORDS"]
        FEAT_RE["FEATURE_KEYWORDS"]
        BRAIN_RE["BRAINSTORM_KEYWORDS"]
    end

    subgraph "Code Entity Space (src/classifier.ts)"
        CT["classifyTurn()"]
        CBP["classifyByToolPattern()"]
        RBK["refineByKeywords()"]
        CC["classifyConversation()"]
        ET["EDIT_TOOLS"]
        BT["BASH_TOOLS"]
    end

    UserMsg --> CT
    CT --> CBP
    CBP -- "Tool Match" --> RBK
    CBP -- "No Tools" --> CC
    
    ET -- "contains 'Edit'|'cursor:edit'" --> CBP
    BT -- "contains 'Bash'|'BashTool'" --> CBP
    
    DEBUG_RE -- "match 'fix'|'bug'" --> RBK
    FEAT_RE -- "match 'add'|'new'" --> RBK
    BRAIN_RE -- "match 'idea'|'explore'" --> CC

    RBK --> Result["ClassifiedTurn.category"]
    CC --> Result
```
Sources: [src/classifier.ts:9-13](), [src/classifier.ts:19-21](), [src/classifier.ts:61-155]()

**Tool Identifier Mapping**
```mermaid
graph LR
    subgraph "Assistant Tool Calls"
        TC["assistantCalls[].tools"]
    end

    subgraph "Classification Constants (src/classifier.ts)"
        SET_EDIT["EDIT_TOOLS"]
        SET_BASH["BASH_TOOLS"]
        SET_TASK["TASK_TOOLS"]
        SET_READ["READ_TOOLS"]
    end

    TC -- "'FileEditTool'" --> SET_EDIT
    TC -- "'BashTool'" --> SET_BASH
    TC -- "'TaskCreate'" --> SET_TASK
    TC -- "'GrepTool'" --> SET_READ

    SET_EDIT --> CAT_CODING["'coding'"]
    SET_BASH --> CAT_CODING
    SET_TASK --> CAT_PLANNING["'planning'"]
    SET_READ --> CAT_EXPLORATION["'exploration'"]
```
Sources: [src/classifier.ts:19-23](), [src/classifier.ts:61-95]()

### Tool-Pattern Matching Constants

| Tool Set | Members | Primary Category |
| :--- | :--- | :--- |
| `EDIT_TOOLS` | `Edit`, `Write`, `FileEditTool`, `FileWriteTool`, `NotebookEdit`, `cursor:edit` | `coding` |
| `READ_TOOLS` | `Read`, `Grep`, `Glob`, `FileReadTool`, `GrepTool`, `GlobTool` | `exploration` |
| `BASH_TOOLS` | `Bash`, `BashTool`, `PowerShellTool` | `coding` / `testing` / `git` |
| `TASK_TOOLS` | `TaskCreate`, `TaskUpdate`, `TaskGet`, `TaskList`, `TaskOutput`, `TaskStop`, `TodoWrite` | `planning` |
| `SEARCH_TOOLS`| `WebSearch`, `WebFetch`, `ToolSearch` | `exploration` |

Sources: [src/classifier.ts:19-23](), [src/classifier.ts:68-94]()

### The 13 Category Labels

The final `TaskCategory` assigned to `ClassifiedTurn.category` is one of:
1. `coding`: General code modification or terminal tasks [src/classifier.ts:84,87]()
2. `debugging`: Fixing bugs, stack traces, or errors [src/classifier.ts:127]()
3. `feature`: Implementing new functionality or scaffolding [src/classifier.ts:126]()
4. `refactoring`: Cleaning up, renaming, or restructuring code [src/classifier.ts:125]()
5. `exploration`: Reading files, searching docs, or investigating logic [src/classifier.ts:86,89,90,132]()
6. `testing`: Running test suites or assertions [src/classifier.ts:78]()
7. `git`: Version control operations [src/classifier.ts:79]()
8. `build/deploy`: Dependency installation, compilation, or deployment [src/classifier.ts:80-81]()
9. `planning`: Using task/todo tools or agent plan mode [src/classifier.ts:65,91]()
10. `delegation`: Spawning sub-agents [src/classifier.ts:66]()
11. `brainstorming`: High-level ideation and strategy discussion [src/classifier.ts:141]()
12. `conversation`: General chat without tool usage or technical intent [src/classifier.ts:154]()
13. `general`: Fallback for generic tool usage (e.g., `Skill` tool) [src/classifier.ts:92]()

Sources: [src/classifier.ts:61-155]()

---

## 2. Bash Command Normalization

The `bash-utils.ts` module provides robust string processing for terminal commands emitted by coding assistants, preventing false positives during classification and retry detection [src/bash-utils.ts:1-127]().

### Key Functions
* `extractBashCommands(rawCommand: string): string[]`: Strips ANSI escape codes and quoted strings, handles chained separators (`&&`, `;`, `|`), strips environment variable assignments (`NODE_ENV=test`), filters wrapper prefixes (`sudo`, `npx`, `rtk`), and returns normalized command basenames [src/bash-utils.ts:18-76]().
* `isReadShapedBashCommand(rawCommand: string): boolean`: Determines whether every segment of a shell command line consists solely of read-only inspection utilities (e.g., `rg`, `grep`, `cat`, `ls`, `git diff`). This prevents read-only search actions between edits from being misclassified as verification retries [src/bash-utils.ts:83-127]().

Sources: [src/bash-utils.ts:1-127](), [tests/bash-commands.test.ts:1-115]()

---

## 3. Workflow Insight Metrics

The `workflow-insights.ts` module computes organizational and session-level behavioral metrics [src/workflow-insights.ts:1-262]().

### Core Metrics

1. **User Correction Rate (`scanUserCorrections`)**: Scans user follow-up prompts for patterns indicating that the assistant made an error (e.g., `that's not what I wanted`, `revert that`, `you edited the wrong file`). The session-opening prompt is excluded since it cannot be a correction against the assistant [src/workflow-insights.ts:15-69]().
2. **Time-to-First-Edit (`medianTimeToFirstEditMs`, `sessionTimeToFirstEditMs`)**: Measures the elapsed duration in milliseconds from the start of a session (first turn timestamp) to the timestamp of the first assistant call invoking an edit-family tool (`Edit`, `Write`) [src/workflow-insights.ts:75-109]().
3. **File Rework Churn (`aggregateFileChurn`)**: Ranks files most frequently touched by edit tools across distinct sessions and total edits, using normalized forward-slash paths [src/workflow-insights.ts:111-163]().

### Workflow Insights Pipeline

```mermaid
graph TD
    subgraph "Data Input"
        Projects["ProjectSummary[]"]
    end

    subgraph "Workflow Insights Engine (src/workflow-insights.ts)"
        SUC["scanUserCorrections()"]
        MTFE["medianTimeToFirstEditMs()"]
        AFC["aggregateFileChurn()"]
    end

    subgraph "Output Metrics"
        CR["UserCorrectionStats (correctionRate)"]
        TFE["Median Milliseconds to First Edit"]
        RFC["ReworkedFile[] (File Churn Ranking)"]
    end

    Projects --> SUC
    Projects --> MTFE
    Projects --> AFC

    SUC --> CR
    MTFE --> TFE
    AFC --> RFC
```
Sources: [src/workflow-insights.ts:45-163]()

---

## 4. Model Efficiency and Recommendations

Model efficiency insights bridge historical performance with actionable optimizations. The `model-defaults.ts` engine evaluates editing volumes, one-shot success rates, and cost-per-edit ratios across models to recommend cheaper default models without degrading quality [src/act/model-defaults.ts:1-173]().

* **One-Shot Rate Calculation**: Evaluates the ratio of successful edit turns requiring zero retries [src/act/model-defaults.ts:33-35]().
* **Cost-Per-Edit**: Computes total edit costs divided by successful edit turns [src/act/model-defaults.ts:37-39]().
* **Model Default Recommendations**: Automatically surfaces cheaper candidate models for a project when candidate one-shot rates remain within tolerance ($\le 3\%$ drop or zero drop for debugging-heavy workloads) while reducing cost by at least $40\%$ [src/act/model-defaults.ts:76-132]().

Sources: [src/act/model-defaults.ts:1-173](), [tests/act-model-defaults.test.ts:1-100]()

---

# Page: Pricing and Cost Calculation

# Pricing and Cost Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/providers/README.md](docs/providers/README.md)
- [mac/Sources/CodeBurnMenubar/Views/AgentTabStrip.swift](mac/Sources/CodeBurnMenubar/Views/AgentTabStrip.swift)
- [scripts/bundle-litellm.mjs](scripts/bundle-litellm.mjs)
- [src/currency.ts](src/currency.ts)
- [src/data/litellm-snapshot.json](src/data/litellm-snapshot.json)
- [src/data/pricing-fallback.json](src/data/pricing-fallback.json)
- [src/fetch-utils.ts](src/fetch-utils.ts)
- [src/models.ts](src/models.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [tests/currency-rounding.test.ts](tests/currency-rounding.test.ts)
- [tests/env-isolation-declarations.test.ts](tests/env-isolation-declarations.test.ts)
- [tests/fetch-utils.test.ts](tests/fetch-utils.test.ts)
- [tests/minimax.test.ts](tests/minimax.test.ts)
- [tests/models.test.ts](tests/models.test.ts)
- [tests/pricing-fallback-data.test.ts](tests/pricing-fallback-data.test.ts)
- [tests/provider-registry.test.ts](tests/provider-registry.test.ts)
- [tests/setup/env-isolation-vars.ts](tests/setup/env-isolation-vars.ts)
- [tests/setup/env-isolation.ts](tests/setup/env-isolation.ts)

</details>



The pricing engine in CodeBurn is responsible for transforming raw token counts, cached token states, reasoning tokens, and web search requests into precise financial metrics. It uses a multi-tiered resolution strategy combining real-time or cached LiteLLM snapshot data (`src/data/litellm-snapshot.json`), bundled fallbacks (`src/data/pricing-fallback.json`), hand-curated built-in price overrides (`BUILTIN_PRICE_OVERRIDES`), user-defined aliases, tiered prompt calculations, and localized currency conversion via the Frankfurter FX API.

Sources: [src/models.ts:1-25](), [src/data/litellm-snapshot.json:1](), [src/data/pricing-fallback.json:1]().

## Model Cost Engine (`src/models.ts`)

The core pricing logic resides in `src/models.ts`. It manages pricing data lifecycles, computes per-token financial impact, handles reasoning token double-counting edge cases, and tracks unpriced model detections.

### Cost Structure and Components

Every resolved model resolves to a `ModelCosts` record defining explicit or heuristic-derived rates:

| Component | Code Entity / Field | Description |
| :--- | :--- | :--- |
| **Input Cost** | `inputCostPerToken` | Base cost per prompt token [src/models.ts:11](). |
| **Output Cost** | `outputCostPerToken` | Base cost per completion/output token [src/models.ts:12](). |
| **Cache Write** | `cacheWriteCostPerToken` | Cost to write to context cache (defaults to `input * 1.25` if not explicit) [src/models.ts:13](), [src/models.ts:105](). |
| **Cache Read** | `cacheReadCostPerToken` | Discounted cost for cache hits (defaults to `input * 0.1`) [src/models.ts:14](), [src/models.ts:106](). |
| **Web Search** | `webSearchCostPerRequest` | Flat fee per search request (default `$0.01`) [src/models.ts:15](), [src/models.ts:75](). |
| **Fast Multiplier**| `fastMultiplier` | Carried directly from LiteLLM's `provider_specific_entry.fast` [src/models.ts:16](), [src/models.ts:60-64](). |
| **Explicit Flag** | `cacheWriteCostIsExplicit` | Boolean indicating whether the upstream pricing source carried a real cache-write rate [src/models.ts:17-24](). |

Sources: [src/models.ts:10-25](), [src/models.ts:74-76](), [src/models.ts:105-110]().

### Resolution Pipeline and Data Flow

When `getModelCosts()` or `calculateCost()` is invoked, the engine resolves models through a strict fallback hierarchy:
1. **User Aliases**: Overrides configured via `setModelAliases()` take absolute precedence [src/models.ts:162-174]().
2. **Built-in Price Overrides**: House models (e.g., Cursor composer models like `composer-2.5`) bypass LiteLLM via `BUILTIN_PRICE_OVERRIDES` [src/models.ts:84-89]().
3. **Canonical Resolution**: `resolveCanonicalName()` strips version pins (e.g., `@20250929`), date suffixes (`-20250514`), and provider prefixes (`anthropic/`, `gpt-`) [src/models.ts:175-180]().
4. **Snapshot & Fallback Data**: Queries `litellm-snapshot.json` and `pricing-fallback.json`.

**Model Cost Resolution Entity Mapping**
```mermaid
graph TD
    UserQuery[""Raw Model Query (e.g., "anthropic/claude-3-7-sonnet")""] --> Normalize[""resolveCanonicalModelId() / getCanonicalName()""]
    Normalize --> UserAliasCheck[""setModelAliases() store""]
    
    subgraph "Code Entity Space"
        UserAliasCheck -- "Miss" --> OverrideCheck[""BUILTIN_PRICE_OVERRIDES (Record)""]
        OverrideCheck -- "Miss" --> PricingCache[""loadPricing() / pricingCache (Map)""]
        PricingCache -- "Miss" --> SnapshotData[""loadSnapshot() / litellm-snapshot.json""]
        SnapshotData -- "Miss" --> FallbackData[""pricing-fallback.json""]
        
        PricingCache -- "Hit" --> ModelCostsObj[""ModelCosts (type)""]
        SnapshotData -- "Hit" --> ModelCostsObj
        FallbackData -- "Hit" --> ModelCostsObj
    end

    ModelCostsObj --> Calc[""calculateCost()""]
    
    style UserAliasCheck stroke-dasharray: 5 5
    style ModelCostsObj stroke-width: 2px
```
Sources: [src/models.ts:6-9](), [src/models.ts:84-90](), [src/models.ts:124-145]().

### Reasoning Tokens and Billable Output

Certain providers (OpenAI Codex, Anthropic Claude, GitHub Copilot) report `reasoningTokens` as a *subset* of `outputTokens` rather than a separate additive bucket. Summing them directly would double-count costs and displayed tokens. The function `billableOutputTokens()` enforces a single source of truth:

```typescript
export function billableOutputTokens(provider: string, outputTokens: number, reasoningTokens: number): number {
  return REASONING_INCLUDED_IN_OUTPUT.has(provider) ? outputTokens : outputTokens + reasoningTokens
}
```
Providers in `REASONING_INCLUDED_IN_OUTPUT` return `outputTokens` unmodified, while other providers sum the reasoning tokens into the billable total [src/models.ts:36-43]().

Sources: [src/models.ts:27-43]().

### Tiered Pricing and Special Rules

The engine handles complex pricing variations without duplicating code paths:
* **Grok Tiered Prompt Cost**: For `grok-4.6`, prompts crossing the `GROK_4_6_PROMPT_TOKEN_THRESHOLD` (200,000 tokens) automatically switch to `GROK_4_6_HIGH_PROMPT_COSTS` ($4/$12 per million tokens) for every token in the request via `tieredCostsFor()` [src/models.ts:116-129]().
* **Cache Schema Versioning**: `CACHE_SCHEMA_VERSION = 3` ensures that whenever underlying pricing behavior changes (such as explicit cache write definitions), stale on-disk caches under older schemas are treated as misses [src/models.ts:67-74]().

Sources: [src/models.ts:67-74](), [src/models.ts:116-129]().

---

## Currency Conversion (`src/currency.ts`)

CodeBurn performs all internal cost computations and ledger aggregations in USD, converting to the user's configured presentation currency at display boundaries using `src/currency.ts`.

### Frankfurter FX Integration
Exchange rates are fetched via the public **Frankfurter API** (`https://api.frankfurter.app/latest?from=USD&to=`) [src/currency.ts:14](). To guarantee robustness:
1. **Caching**: Rates are cached locally in `~/.cache/codeburn/exchange-rate.json` with a 24-hour TTL (`CACHE_TTL_MS`) [src/currency.ts:14](), [src/currency.ts:75-77](), [src/currency.ts:98]().
2. **Bounds Validation**: Fetched and cached rates are strictly validated against `MIN_VALID_FX_RATE` (0.0001) and `MAX_VALID_FX_RATE` (1,000,000) to reject tampering or network garbage [src/currency.ts:18-26]().
3. **Environment Isolation**: In testing (`tests/setup/env-isolation.ts`), `CODEBURN_FX_NO_FETCH=1` bypasses live network calls, falling back to USD equivalence [src/currency.ts:117-120](), [tests/setup/env-isolation.ts:56-58]().

**Currency Conversion Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCmd[""CLI: codeburn currency EUR""]
    end

    subgraph "Code Entity Space"
        UserCmd --> LoadConfig[""readConfig() / config.ts""]
        LoadConfig --> SwitchCurrency[""switchCurrency(code)""]
        SwitchCurrency --> GetRate[""getExchangeRate(code)""]
        GetRate --> CacheCheck[""loadCachedRate() / exchange-rate.json""]
        CacheCheck -- "Miss / Expired" --> FetchFX[""fetchWithTimeout(FRANKFURTER_URL)""]
        FetchFX --> Validate[""isValidRate()""]
        Validate --> ActiveState[""active (CurrencyState)""]
        
        USDInput[""Cost in USD (number)""] --> Convert[""convertCost(costUSD)""]
        ActiveState --> Convert
        Convert --> Format[""formatCost() / roundForActiveCurrency()""]
    end

    style UserCmd stroke-dasharray: 5 5
    style ActiveState stroke-width: 2px
```
Sources: [src/currency.ts:8-12](), [src/currency.ts:79-88](), [src/currency.ts:111-135](), [src/currency.ts:158-166]().

### Precision and Rounding

Zero-fraction currencies (such as Japanese Yen `JPY`, Korean Won `KRW`, or Chilean Peso `CLP`) resolve via `getFractionDigits()` to `0` decimal places [src/currency.ts:57-62](). `roundForActiveCurrency()` and `formatCost()` ensure costs are rounded at the display or export boundary rather than per-session, preventing aggregation drift across large project runs [src/currency.ts:64-73](), [src/currency.ts:172-189]().

Sources: [src/currency.ts:57-73](), [src/currency.ts:172-189]().

---

## Unpriced Model Detection

When sessions contain models missing from both `litellm-snapshot.json` and `pricing-fallback.json`, CodeBurn flags them as unpriced models via `findUnpricedModels()` [tests/models.test.ts:7](). Users receive actionable warnings (`unpricedModelHint()`) prompting them to add a custom model alias or price override via configuration, ensuring token metrics remain transparent even when encountering bleeding-edge or custom local-gateway models [tests/models.test.ts:26]().

Sources: [tests/models.test.ts:6-27]().

---

Sources:
- `src/models.ts`
- `src/currency.ts`
- `src/data/litellm-snapshot.json`
- `src/data/pricing-fallback.json`
- `tests/models.test.ts`
- `tests/setup/env-isolation.ts`

---

# Page: Caching Layers

# Caching Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/upgrade-path.yml](.github/workflows/upgrade-path.yml)
- [scripts/upgrade-path/gen-corpus.mjs](scripts/upgrade-path/gen-corpus.mjs)
- [scripts/upgrade-path/run.mjs](scripts/upgrade-path/run.mjs)
- [src/daily-cache.ts](src/daily-cache.ts)
- [src/day-aggregator.ts](src/day-aggregator.ts)
- [src/main.ts](src/main.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/daily-cache-carry-forward.test.ts](tests/daily-cache-carry-forward.test.ts)
- [tests/daily-cache-degraded-completeness.test.ts](tests/daily-cache-degraded-completeness.test.ts)
- [tests/daily-cache-tz-dedup.test.ts](tests/daily-cache-tz-dedup.test.ts)
- [tests/daily-cache-version-rederivation.test.ts](tests/daily-cache-version-rederivation.test.ts)
- [tests/daily-cache.test.ts](tests/daily-cache.test.ts)
- [tests/day-aggregator.test.ts](tests/day-aggregator.test.ts)

</details>



The caching subsystem in CodeBurn is organized into two complementary layers designed to eliminate redundant disk I/O and expensive parsing of raw provider session logs. 

- **Sharded Session Cache** (`session-cache.ts`): Caches parsed per-file transcripts, tool calls, and turns, sharded by UTC month. For details, see [Sharded Session Cache](#2.4.1).
- **Daily Cache and Day Aggregation** (`daily-cache.ts` and `day-aggregator.ts`): Caches calendar-based rollups of costs, tokens, models, and task categories to enable instant dashboard rendering and historical reporting. For details, see [Daily Cache and Day Aggregation](#2.4.2).

## Caching Architecture Overview

The following diagram illustrates the high-level relationship between raw provider logs, the sharded session cache, and the daily cache persistence layer.

**Caching Subsystems Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Session Logs / JSONL / SQLite"]
        B["Sharded Session Cache"]
        C["Daily Cache Persistence"]
    end

    subgraph "Code Entity Space"
        A --> D["loadCache() (session-cache.ts)"]
        D --> E["SessionCache (session-cache.ts)"]
        E --> F["aggregateProjectsIntoDays() (day-aggregator.ts)"]
        F --> G["loadDailyCache() (daily-cache.ts)"]
        G --> H["daily-cache.json"]
    end

    style D stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-dasharray: 5 5
```
Sources: [src/session-cache.ts:1-160](), [src/daily-cache.ts:1-109](), [src/day-aggregator.ts:1-56]()

## Pipeline Data Flow

The end-to-end transformation pipeline processes raw transcripts through incremental parsing and multi-tier storage before exposing aggregated models to the presentation layer.

**Pipeline Transformation Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        W1["Raw Provider Transcripts"]
        W2["Aggregated Calendar Days"]
    end

    subgraph "Code Entity Space"
        W1 --> P["parseAllSessions() (parser.ts)"]
        P --> SC["saveCache() (session-cache.ts)"]
        SC --> DA["aggregateProjectsIntoDays() (day-aggregator.ts)"]
        DA --> DC["saveDailyCache() (daily-cache.ts)"]
        DC --> W2
    end

    style P stroke-width:2px
    style SC stroke-width:2px
    style DA stroke-width:2px
    style DC stroke-width:2px
```
Sources: [src/parser.ts:1-16](), [src/session-cache.ts:1-40](), [src/day-aggregator.ts:56-62](), [src/daily-cache.ts:1-21]()

## 2.4.1 Sharded Session Cache

The sharded session cache stores granular, parsed conversation data grouped by UTC month (under versioned directories like `session-cache.v9/`). It uses file fingerprints (`FileFingerprint`) to detect modified source logs via `reconcileFile`, guarantees durability through atomic writes with temporary files and `fsync`, and coordinates concurrent processes using cache-refresh locks (`acquireCacheRefreshLock`) during cold-start hydration.

For detailed information on `CACHE_VERSION`, monthly shards, `envelope.json`, fingerprinting, atomic writes, and cold-start hydration, see [Sharded Session Cache](#2.4.1).

Sources: [src/session-cache.ts:1-160](), [src/parser.ts:1-43]()

## 2.4.2 Daily Cache and Day Aggregation

The daily cache layer transforms warm session data and project summaries into durable daily statistical records (`DailyEntry[]`) via `day-aggregator.ts` and `daily-cache.ts`. It supports durable carry-forward of historical days whose raw session logs have aged out, completeness degradation guards against partial parses, automatic version re-derivation, and timezone deduplication.

For detailed information on day aggregation rules, carry-forward logic, completeness checks, timezone keying, and upgrade-path corpus verification, see [Daily Cache and Day Aggregation](#2.4.2).

Sources: [src/daily-cache.ts:1-109](), [src/day-aggregator.ts:1-56](), [tests/day-aggregator.test.ts:1-41]()

---

# Page: Sharded Session Cache

# Sharded Session Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache-refresh-lock.ts](src/cache-refresh-lock.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/main.ts](src/main.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/dsh.ts](src/providers/dsh.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/cache-refresh-lock-process.test.ts](tests/cache-refresh-lock-process.test.ts)
- [tests/cache-refresh-lock.test.ts](tests/cache-refresh-lock.test.ts)
- [tests/cli-durable-totals.test.ts](tests/cli-durable-totals.test.ts)
- [tests/dashboard-process-exit.test.ts](tests/dashboard-process-exit.test.ts)
- [tests/doctor.test.ts](tests/doctor.test.ts)
- [tests/fixtures/cache-refresh-worker.ts](tests/fixtures/cache-refresh-worker.ts)
- [tests/fixtures/dsh/bash-tool-turn.jsonl](tests/fixtures/dsh/bash-tool-turn.jsonl)
- [tests/parser-cache-refresh-timeout.test.ts](tests/parser-cache-refresh-timeout.test.ts)
- [tests/parser-hydration-lock.test.ts](tests/parser-hydration-lock.test.ts)
- [tests/provider-env-declarations.test.ts](tests/provider-env-declarations.test.ts)
- [tests/providers/dsh.test.ts](tests/providers/dsh.test.ts)
- [tests/session-cache-shards.test.ts](tests/session-cache-shards.test.ts)
- [tests/session-cache.test.ts](tests/session-cache.test.ts)
- [tests/single-pass-parse.test.ts](tests/single-pass-parse.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope
The Sharded Session Cache is CodeBurn's local persistence subsystem responsible for storing parsed transcripts, token usage statistics, tool sequences, and turn categorizations across all provider plugins. By partitioning records by provider and UTC month into dedicated shard files managed via an `envelope.json` manifest [tests/session-cache-shards.test.ts:111-117](), the cache avoids monolithic JSON overhead, enables incremental updates, and guarantees fast cold-start hydration for large local session stores.

---

## 1. Sharded Storage Layout and Versioning

The session cache directory is version-suffixed (e.g., `.codeburn/session-cache.v9`) to prevent schema violations across upgrades [tests/session-cache.test.ts:29-30](). Instead of writing a single large `session-cache.json` file, the cache uses a sharded layout consisting of:
- An `envelope.json` file indexing providers, environment fingerprints, and UTC month boundaries for each shard [tests/session-cache-shards.test.ts:115-116]().
- Provider-month shard files (named following the pattern `<provider>.<YYYY-MM>.<hash>.json`) containing the actual `CachedFile` records [tests/session-cache-shards.test.ts:176-178]().

```mermaid
graph TD
  subgraph "Disk Storage"
    A["envelope.json"] --> B["claub.2026-05.hash.json"]
    A --> C["codex.2026-05.hash.json"]
  end
  subgraph "Runtime Code Entities"
  D["loadCache()"] --> E["src/session-cache.ts"]
  E --> F["Reconcile / Parse Workers"]
  end
  A -.-> D
  B -.-> D
  C -.-> D
```
*Sources: [tests/session-cache-shards.test.ts:111-118](), [src/session-cache.ts:1-160]()*

---

## 2. Core Data Structures

The cache structure centers around `SessionCache`, which indexes providers and their respective file fingerprints [src/session-cache.ts:96-160]():

- **`FileFingerprint`**: Tracks filesystem attributes to determine if a transcript source file has changed since the last parse [src/session-cache.ts:96-101]():
  ```ts
  export type FileFingerprint = {
    dev: number
    ino: number
    mtimeMs: number
    sizeBytes: number
  }
  ```
- **`CachedFile`**: Houses metadata, MCP inventory, failed-parse markers (`failed?: boolean`), and an array of `CachedTurn` instances [src/session-cache.ts:103-150]().
- **`CachedTurn` and `CachedCall`**: Store flattened conversational turns, tool usage, cost metrics, and model speeds [src/session-cache.ts:12-94]().

```mermaid
graph TD
  SC["SessionCache"] --> P["ProviderSection"]
  P --> CF["CachedFile"]
  CF --> FP["FileFingerprint"]
  CF --> CT["CachedTurn"]
  CT --> CC["CachedCall"]
```
*Sources: [src/session-cache.ts:12-160]*

---

## 3. File Reconciliation (`reconcileFile`)

When session discovery runs, `reconcileFile` evaluates whether an existing cache entry matches the current disk state [src/parser.ts:38](), [tests/session-cache.test.ts:22](). 

- **Fingerprint Verification**: It compares current filesystem stats against the stored `FileFingerprint`. If `dev`, `ino`, `mtimeMs`, and `sizeBytes` match, the cached records are reused without re-reading the raw JSONL/SQLite file.
- **Negative-Result Caching**: If a file threw an error during parsing, a `failed: true` flag is persisted in the `CachedFile` object [src/session-cache.ts:122-124](). This prevents CodeBurn from repeatedly re-parsing and throwing on corrupt transcripts until their fingerprint changes [tests/session-cache.test.ts:122-141]().
- **Orphan Eviction**: Sources no longer returned by provider discovery are cleaned up or retained depending on whether the provider flags sources as durable [src/providers/types.ts:15-24]().

Sources: [src/session-cache.ts:122-150](), [tests/session-cache.test.ts:122-141]()

---

## 4. Atomic Writes and Cache-Refresh Locking (`cache-refresh-lock.ts`)

To prevent race conditions between concurrent CLI executions, background daemons, or GUI desktop wrappers (Electron/Tauri), session cache updates are protected by an exclusive advisory lock mechanism implemented in `src/cache-refresh-lock.ts` [src/cache-refresh-lock.ts:1-52]().

```mermaid
graph TD
  A["acquireCacheRefreshLock()"] --> B{{"File open with 'wx' flag"}}
  B -- "Created" --> C["Hold Lock & Return Handle"]
  B -- "Exists" --> D["Inspect PID & Stale Age"]
  D -- "Holder Dead / Stale" --> E["Take Over / Rewrite Lock"]
  D -- "Holder Alive" --> F["Poll / Wait Budget Exceeded"]
  F --> G["Outcome: timed-out"]
  C --> H["saveCache()"]
  H --> I["Atomic Rename Shards"]
  I --> J["Release Lock"]
```
*Sources: [src/cache-refresh-lock.ts:1-167](), [src/session-cache.ts:1-40]()*

- **Exclusive Creation**: The lock acquisition uses `open(path, 'wx', 0o600)` to ensure atomic creation of `session-refresh.lock` [src/cache-refresh-lock.ts:150-155]().
- **Dead-Holder Guard**: If an existing lock record is detected, `pidLooksAlive()` checks if the owning process ID is still active [src/cache-refresh-lock.ts:70-74](). If the process has crashed or terminated, locks older than `staleMs` (default 90 seconds) are reclaimed [src/cache-refresh-lock.ts:10-15]().
- **Signal Cleanup**: Process termination signals (`SIGINT`, `SIGTERM`) automatically invoke `releaseOwnedRefreshLocksForExit()` to guarantee no lock files leak on disk [src/cache-refresh-lock.ts:76-114]().

Sources: [src/cache-refresh-lock.ts:1-167](), [src/session-cache.ts:1-40]()

---

## 5. Cold-Start Hydration

When CodeBurn initializes with an empty or expired cache, it enters a cold-start hydration phase [src/parser.ts:28]():
1. **Discovery**: Provider plugins locate all raw session logs across standard launcher homes [src/providers/index.ts:10-123]().
2. **Worker Pool Distribution**: Files are batched into parse workers (`ParseWorkerPool`) to parse JSONL streams and SQLite stores concurrently [src/parser.ts:43]().
3. **Shard Partitioning**: Parsed calls are sorted into UTC month buckets using `cacheBucketMonth` [tests/session-cache-shards.test.ts:15-15]().
4. **Envelope Persistence**: `saveCache()` writes out the individual month shards and atomically updates `envelope.json`, leaving warm paths fully hydrated for subsequent queries.

Sources: [src/parser.ts:28-43](), [tests/session-cache-shards.test.ts:15-148]()

---

# Page: Daily Cache and Day Aggregation

# Daily Cache and Day Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/upgrade-path.yml](.github/workflows/upgrade-path.yml)
- [scripts/upgrade-path/gen-corpus.mjs](scripts/upgrade-path/gen-corpus.mjs)
- [scripts/upgrade-path/run.mjs](scripts/upgrade-path/run.mjs)
- [src/daily-cache.ts](src/daily-cache.ts)
- [src/day-aggregator.ts](src/day-aggregator.ts)
- [tests/daily-cache-carry-forward.test.ts](tests/daily-cache-carry-forward.test.ts)
- [tests/daily-cache-degraded-completeness.test.ts](tests/daily-cache-degraded-completeness.test.ts)
- [tests/daily-cache-tz-dedup.test.ts](tests/daily-cache-tz-dedup.test.ts)
- [tests/daily-cache-version-rederivation.test.ts](tests/daily-cache-version-rederivation.test.ts)
- [tests/daily-cache.test.ts](tests/daily-cache.test.ts)
- [tests/day-aggregator.test.ts](tests/day-aggregator.test.ts)

</details>



## Purpose and Scope

This page documents the subsystem responsible for long-term persistence and calendar-day aggregation of AI coding assistant costs, token usage, and behavioral insights. It covers `src/day-aggregator.ts`, which transforms project session summaries into daily rollups, and `src/daily-cache.ts`, which manages durable storage, multi-version migration, completeness guarantees, timezone shifts, and carry-forward days.

Sources: [src/day-aggregator.ts:1-143](), [src/daily-cache.ts:1-109]()

---

## 1. Day Aggregation Pipeline

The day aggregator processes raw project session summaries into granular `DailyEntry` records [src/day-aggregator.ts:56-143](). Because transcription files are ephemeral (e.g., Claude Code pruning transcripts after ~30 days), this aggregation is critical for preserving permanent historical dashboards.

### Call-Derived vs. Turn-Level Bucketing

`aggregateProjectsIntoDays` applies two distinct bucketing strategies to handle turns that straddle midnight (addressing issue #852):
1. **Call-Derived Values** (cost, savings, API calls, token counts, model breakdowns, and provider slices) are bucketed under each individual call's own local date timestamp [src/day-aggregator.ts:97-115](). This ensures day-by-day stats reconcile exactly with time-range parser queries.
2. **Turn-Level Judgments** (category assignments, `editTurns`, and `oneShotTurns`) remain anchored to the turn's primary timestamp (the user message time or first surviving call) [src/day-aggregator.ts:97-115]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Project Sessions"] --> B["Session Parser"]
    end

    subgraph "Code Entity Space"
        B --> C["aggregateProjectsIntoDays()"]
        C --> D["dateKey()"]
        C --> E["dateKeyInTz()"]
        C --> F["isBehavioralTurn()"]
        D --> G["DailyEntry collection"]
        E --> G
        F --> G
    end
```
Sources: [src/day-aggregator.ts:56-143](), [tests/day-aggregator.test.ts:77-134]()

---

## 2. Daily Cache Structure and Version Lifecycle

The daily cache is stored on disk under the CodeBurn cache directory managed by `src/daily-cache.ts`. It tracks a strict schema version (`DAILY_CACHE_VERSION`) to detect when upstream accounting changes require historical re-derivation [src/daily-cache.ts:9-109]().

### Version Bumping and Invalidation

When breaking changes occur (e.g., corrected provider pricing models, token attribution fixes, or prompt-structure parsing adjustments), `DAILY_CACHE_VERSION` is incremented. 
* Caches older than `MIN_SUPPORTED_VERSION` cannot be safely adopted as finalized bases.
* Instead of discarding history, older versions are adopted as carried baselines, and a global re-derivation pass reconstructs all days from the warm session cache [src/daily-cache.ts:35-76]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Disk Cache File Load"] --> B["Version Check"]
    end

    subgraph "Code Entity Space"
        B --> C["loadDailyCache()"]
        C --> D["isMigratableCache()"]
        D -- "Supported" --> E["adoptOlderDailyCaches()"]
        D -- "Too Old / Outdated" --> F["ensureCacheHydrated()"]
        F --> G["Re-derive from Session Cache"]
        E --> H["Return Valid DailyCache"]
        G --> H
    end
```
Sources: [src/daily-cache.ts:1-1462](), [tests/daily-cache.test.ts:55-117]()

---

## 3. Durable Carry-Forward and Completeness Degradation

CodeBurn implements a "never-lose history" guarantee. If session transcripts have been deleted from disk, historical days surviving only in the daily cache must not be destroyed during partial re-parses or configuration changes.

### Merging and Partial Survival

When a new parse runs, `mergeDayEntries` combines newly derived days (primary) with older cached days (secondary) [tests/daily-cache-carry-forward.test.ts:69-162](). 
* **Provider-Level Slicing:** If a fresh parse successfully covers Codex but misses an older Claude session, the historical Claude provider slice is carried forward.
* **Completeness Degradation:** If a parse run encounters missing files or incomplete hydration, `complete` is set to `false`, and the watermark is prevented from advancing past unverified time ranges [tests/daily-cache-degraded-completeness.test.ts:91-123]().

Sources: [tests/daily-cache-carry-forward.test.ts:69-175](), [tests/daily-cache-degraded-completeness.test.ts:91-177]()

---

## 4. Timezone Deduplication and Re-derivation

Users frequently travel or update their local system timezones, which can shift timestamps across calendar date boundaries.

### Timezone Tracking (`tzKey`)

The daily cache records the IANA timezone key (`tzKey`) under which it was computed [tests/daily-cache-tz-dedup.test.ts:157-167](). If the current runtime timezone differs from the cached `tzKey`:
* `dateKeyInTz` re-evaluates timestamps under the historical timezone [src/day-aggregator.ts:37-46]().
* Straddling turns that migrated across midnight are identified and cleanly re-bucketed without dropping or double-counting costs [tests/daily-cache-tz-dedup.test.ts:139-150]().

Sources: [src/day-aggregator.ts:37-46](), [tests/daily-cache-tz-dedup.test.ts:1-194]()

---

## 5. Upgrade-Path Corpus Tests

To guarantee that users upgrading from older published releases (e.g., `0.9.20`) do not experience data corruption or schema failure, CodeBurn maintains an automated upgrade test runner.

### Test Execution Pipeline

`scripts/upgrade-path/run.mjs` executes an integration suite across operating systems:
1. Generates a deterministic multi-provider fixture corpus using `scripts/upgrade-path/gen-corpus.mjs`.
2. Installs the older published CLI (`codeburn@0.9.20`) into an isolated global prefix to write a legacy cache (`session-cache.v7` and `daily-cache.v17`) [scripts/upgrade-path/run.mjs:1-34]().
3. Installs the current workspace build against the identical user directory.
4. Asserts that migration succeeds, payloads match, worker determinism holds, and serve-mode socket smoke tests pass [scripts/upgrade-path/run.mjs:1-15]().

Sources: [scripts/upgrade-path/run.mjs:1-133](), [scripts/upgrade-path/gen-corpus.mjs:1-51](), [.github/workflows/upgrade-path.yml:1-53]()

---

# Page: Usage Aggregation and Reporting Payloads

# Usage Aggregation and Reporting Payloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/renderer/sections/PullRequests.test.tsx](app/renderer/sections/PullRequests.test.tsx)
- [app/renderer/sections/PullRequests.tsx](app/renderer/sections/PullRequests.tsx)
- [mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift](mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift)
- [src/audit-report.ts](src/audit-report.ts)
- [src/mcp/tables.ts](src/mcp/tables.ts)
- [src/menubar-json.ts](src/menubar-json.ts)
- [src/models-report.ts](src/models-report.ts)
- [src/overview.ts](src/overview.ts)
- [src/session-output.ts](src/session-output.ts)
- [src/sessions-report.ts](src/sessions-report.ts)
- [src/usage-aggregator.ts](src/usage-aggregator.ts)
- [tests/audit-report.test.ts](tests/audit-report.test.ts)
- [tests/billable-output-1115.test.ts](tests/billable-output-1115.test.ts)
- [tests/cache-refresh-lock-status-snapshot.test.ts](tests/cache-refresh-lock-status-snapshot.test.ts)
- [tests/cli-status-menubar.test.ts](tests/cli-status-menubar.test.ts)
- [tests/fixtures/status-snapshot-writer.ts](tests/fixtures/status-snapshot-writer.ts)
- [tests/mcp-tables.test.ts](tests/mcp-tables.test.ts)
- [tests/menubar-json.test.ts](tests/menubar-json.test.ts)
- [tests/models-report.test.ts](tests/models-report.test.ts)
- [tests/overview.test.ts](tests/overview.test.ts)
- [tests/session-cache-status-snapshot.test.ts](tests/session-cache-status-snapshot.test.ts)
- [tests/sessions-by-pr.test.ts](tests/sessions-by-pr.test.ts)
- [tests/usage-aggregator-billable-output.test.ts](tests/usage-aggregator-billable-output.test.ts)
- [tests/usage-aggregator-provider-scope.test.ts](tests/usage-aggregator-provider-scope.test.ts)
- [tests/usage-aggregator.test.ts](tests/usage-aggregator.test.ts)

</details>



## Purpose and Scope

This document details the usage aggregation pipeline and reporting payload architecture in CodeBurn. The usage aggregation layer translates low-level session logs and cached day slices into structured period rollups (`PeriodData`), tabular model/session reports, and comprehensive IPC/menubar communication payloads (`MenubarPayload`). It serves as the canonical transformation bridge between the core storage/parsing backend and client presentation surfaces, including the CLI text overview, the Electron desktop application, and the macOS native menubar app.

---

## Data Aggregation Architecture (`usage-aggregator.ts` & `menubar-json.ts`)

The primary entry point for rollups is `src/usage-aggregator.ts`, which consumes raw project summaries or daily cache slices to produce unified metrics over arbitrary time windows (today, 7 days, 30 days, month, or custom ranges). 

The helper function `buildPeriodData(label, projects)` aggregates project summaries into token totals, task category breakdowns, and model usage maps `[src/usage-aggregator.ts:63-122]()`. Provider-level day slices are folded using `addProviderSlice()` and checked via `providerSliceHasUsage()` to distinguish between missing token metadata and genuine zero-usage intervals `[src/usage-aggregator.ts:40-60]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Ingestion to Payload"
      A["Raw Session Logs & Daily Cache"] --> B["Project Summaries & Day Slices"]
      B --> C["Period Rollup Pipeline"]
      C --> D["Menubar & IPC Consumers"]
    end

    subgraph "Code Entity Space"
      A1["parseAllSessions()"] --> B1["ProjectSummary[] & DailyCache"]
      B1 --> C1["buildPeriodData()"]
      C1 --> D1["buildMenubarPayload()"]
      D1 --> E1["MenubarPayload schema in menubar-json.ts"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
    D1 -.-> E1

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `[src/usage-aggregator.ts:1-122]`, `[src/menubar-json.ts:1-56]()`.

---

## Payload Schema and Interoperability (`menubar-json.ts` & `MenubarPayload.swift`)

The serialization format shared between the CodeBurn CLI (in "serve mode" or single-shot output) and external consumers (such as the Swift menubar helper or Electron UI) is governed by `buildMenubarPayload` inside `src/menubar-json.ts` and decoded by `MenubarPayload.swift` on macOS `[mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:1-55]()`.

The payload structure comprises top-level blocks:
* `generated`: ISO 8601 timestamp of payload construction `[mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:6]()`.
* `stale`: Boolean flag indicating if the payload was assembled from a read-only stale serve cache `[mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:11]()`.
* `current`: `CurrentBlock` containing cost, model breakdowns, activity distributions, and pull request attribution summaries `[tests/cli-status-menubar.test.ts:109-124]()`.
* `optimize`: Findings and potential waste metrics generated by optimize detectors `[src/usage-aggregator.ts:40-41]()`.
* `history`: Daily historical trend array (`DailyHistoryEntry[]`) `[mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:166-168]()`.
* `liveSessions`: Active agent sessions currently running within the liveness window `[mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:57-60]()`.

Sources: `[src/menubar-json.ts:1-150]`, `[mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:1-55]()`.

---

## Model Usage Reporting (`models-report.ts`)

Model aggregation is handled by `aggregateModels()` in `src/models-report.ts`, which processes parsed turns and assistant calls into structured `ModelReportRow` records `[src/models-report.ts:11-46]()`. 

```mermaid
graph TD
    subgraph "Natural Language Space: Model Report Generation"
      S["Session Turns & API Calls"] --> B["Bucket Accumulation by Model & Provider"]
      B --> M["Canonical ID Resolution & Alias Folding"]
      M --> R["ModelReportRow[] Output"]
    end

    subgraph "Code Entity Space"
      S1["ProjectSummary[]"] --> B1["aggregateModels()"]
      B1 --> M1["resolveCanonicalModelId()"]
      M1 --> R1["ModelReportRow"]
    end

    S -.-> S1
    B -.-> B1
    M -.-> M1
    R -.-> R1

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Key features of the model reporting engine include:
* **Canonical Merging**: Raw model IDs (e.g., `minimax/MiniMax-M3` and `MiniMaxAI/MiniMax-M3`) fold into a single display name while preserving raw variants in `rawModels` `[src/models-report.ts:31-35]()`.
* **Token Normalization**: Cache read tokens use `Math.max` between `cacheReadInputTokens` (Anthropic) and `cachedInputTokens` (OpenAI) to prevent double-counting `[src/models-report.ts:136-139]`.
* **Codex Credit Calculations**: Computes credit consumption for Codex models via `codexCredits` integration `[src/models-report.ts:5-39]()`.
* **View Modes**: Supports default cost-descending views, `byTask` category breakdowns, and `byAgent` subagent type stratifications via `AggregateOptions` `[src/models-report.ts:48-61]()`.

Sources: `[src/models-report.ts:1-155]`, `[tests/models-report.test.ts:1-195]()`.

---

## Session and Pull Request Attributions (`sessions-report.ts` & `audit-report.ts`)

Session-level reporting extracts aggregate metrics per session via `aggregateSessions()`, producing `SessionRow` entities containing execution times, token counts, and durations `[src/sessions-report.ts:9-53]()`.

In parallel, pull request (PR) attribution links conversational sessions to GitHub or GitLab PR URLs discovered in transcript metadata. The `PullRequestsPayload` structure aggregates spend by PR row (`PrRow`), tracking distinct costs, subagent sidechain folding counts, and attributed versus unattributed overhead `[src/menubar-json.ts:57-74]()`. Unbranched or unlinked sessions are cleanly segregated to ensure financial accounting remains auditable across team workflows.

Sources: `[src/sessions-report.ts:1-53]`, `[src/audit-report.ts:1-50]`, `[app/renderer/sections/PullRequests.tsx:1-163]()`.

---

## Overview Dashboard Rendering (`overview.ts`)

The command-line overview renderer in `src/overview.ts` compiles project summaries into formatted CLI terminal reports via `renderOverview()` `[src/overview.ts:106-110]()`. 

* **Display Formatting**: Uses locale-pinned functions (`formatTokens`, `formatCount`, `formatCost`) to ensure deterministic output across different host locales `[src/overview.ts:24-33]`.
* **Project Name Resolution**: Safely extracts readable project folder names from absolute paths or repository slugs `[src/overview.ts:34-46]()`.
* **Durable Metrics**: Integrates historical carry-forward data through the `OverviewDurable` type, accounting for cached days missing granular project splits `[src/overview.ts:90-104]()`.
* **Budget Status**: Appends monthly or custom budget evaluations showing spend percentages and projected totals at period end `[src/overview.ts:168-180]()`.

Sources: `[src/overview.ts:1-180]`, `[tests/overview.test.ts:1-194]()`.

---

## Live Sessions and Granular History (`live-sessions.ts` & `granular-history.ts`)

Real-time visibility into active agent workflows is managed by `collectLiveSessions()` in `src/live-sessions.ts`. It scans active workspace directories and open logs for recent writes within a liveness window, computing idle durations and context-window consumption fractions (`LiveSession`) `[mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:57-120]()`.

Granular history time-series data is constructed via `buildGranularHistory()`, providing fine-grained historical cost and token distribution points to support interactive UI heatmaps and trend analysis charts.

Sources: `[src/usage-aggregator.ts:9-21]`, `[mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:57-120]()`.

---

# Page: Serve Mode and Progressive Hydration

# Serve Mode and Progressive Hydration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/cli-win32-tree-kill.test.ts](app/electron/cli-win32-tree-kill.test.ts)
- [app/electron/cli.test.ts](app/electron/cli.test.ts)
- [app/electron/cli.ts](app/electron/cli.ts)
- [src/cache-refresh-lock.ts](src/cache-refresh-lock.ts)
- [src/serve.ts](src/serve.ts)
- [tests/cache-refresh-lock-process.test.ts](tests/cache-refresh-lock-process.test.ts)
- [tests/cache-refresh-lock.test.ts](tests/cache-refresh-lock.test.ts)
- [tests/cli-durable-totals.test.ts](tests/cli-durable-totals.test.ts)
- [tests/dashboard-process-exit.test.ts](tests/dashboard-process-exit.test.ts)
- [tests/fixtures/cache-refresh-worker.ts](tests/fixtures/cache-refresh-worker.ts)
- [tests/parser-cache-refresh-timeout.test.ts](tests/parser-cache-refresh-timeout.test.ts)
- [tests/serve-progressive-hydration.test.ts](tests/serve-progressive-hydration.test.ts)
- [tests/serve-stdio.test.ts](tests/serve-stdio.test.ts)
- [tests/single-pass-parse.test.ts](tests/single-pass-parse.test.ts)
- [tests/surface-hydration.test.ts](tests/surface-hydration.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



## Purpose and Scope

This page documents CodeBurn's resident server architecture (`src/serve.ts`), progressive hydration mechanics for cold-start mitigation, file-based concurrency locking (`src/cache-refresh-lock.ts`), and how desktop GUI surfaces maintain and reuse warm CLI processes via the Electron bridge (`app/electron/cli.ts`).

Sources: `src/serve.ts:1-40]`, `src/cache-refresh-lock.ts:1-25]`, `app/electron/cli.ts:1-35]()`

---

## Resident Stdio Server (`src/serve.ts`)

CodeBurn implements a resident query server invoked via `codeburn serve --stdio` [src/serve.ts:13-22](). Rather than paying the fixed initialization and traversal overhead of parsing large JSONL session corpora for every independent panel query from a desktop GUI surface, the GUI spawns a single persistent subprocess and communicates via newline-delimited JSON over `stdin` and `stdout`.

### Protocol and Command Allowlist

Clients send requests formatted as `{ id, args }` where `id` is a string or number, and `args` represents the CLI arguments vector [src/serve.ts:120-128](). The server responds with `{ id, ok, output }` or an error payload [src/serve.ts:19-22]().

To maintain security and correctness, only a read-only subset of queries is permitted in-process [src/serve.ts:24-27](). The `allowed()` function validates requests against an explicit command and option allowlist (`SERVE_OPTIONS`), rejecting write-capable commands (such as `currency` or `optimize --apply`) [src/serve.ts:79-154]() and smuggled positional arguments [tests/serve-stdio.test.ts:130-134]().

### Request Isolation and Memory Bounds

Because Commander.js maintains sticky option state across parses, `src/serve.ts` builds a fresh Commander program instance for every incoming request, preventing options like `--period` from leaking between panel renders [src/serve.ts:28-30](), [tests/serve-stdio.test.ts:112-122]().

To guard against memory leaks during prolonged uptime, the resident process monitors its resident set size (`rss`). If memory consumption exceeds `SERVE_MAX_RSS_BYTES` (3GB), the server drops its in-memory memos and forces a fresh cache re-parse on the next request [src/serve.ts:36-40]().

Diagram: Serve Protocol and Request Dispatch

```mermaid
graph TD
    sub5["DesktopSurface"] -->|"{id, args}"| sub6["stdin"]
    sub6 --> sub7["src/serve.ts"]
    sub7 --> sub8["allowed()"]
    sub8 -->|"Valid Read"| sub9["buildProgram()"]
    sub9 --> sub10["parseAllSessions()"]
    sub10 --> sub11["stdout: {id, ok, output}"]
    sub8 -->|"Mutation/Denied"| sub12["stdout: {ok: false, refused: true}"]
```
Sources: `src/serve.ts:13-154]`, `tests/serve-stdio.test.ts:34-150]()`

---

## Progressive Hydration and First-Paint Gates

When a cold cache is encountered, parsing hundreds of megabytes of historical session transcripts can take several seconds. Progressive hydration allows the resident server to return an immediate partial response based solely on files relevant to the requested active date range [tests/serve-progressive-hydration.test.ts:13-122]().

### Hydration Data Flow

1. **Cold First-Paint Detection**: `coldFirstPaintRangeStart()` checks whether the requested command is a menubar payload request with progressive mode enabled (`CODEBURN_SERVE_PROGRESSIVE=1`) [tests/surface-hydration.test.ts:55-91]().
2. **Partial Indexing**: The parser indexes only the files required to satisfy the immediate view range, deferring older files [tests/serve-progressive-hydration.test.ts:97-108]().
3. **In-Band Labeling**: The resulting payload includes a `hydration` status block (`{ complete: false, indexedFiles, totalFiles }`) so the GUI can render an indexing progress indicator [tests/serve-progressive-hydration.test.ts:97-108]().
4. **Background Fill**: After a grace period (`DEFAULT_FILL_DELAY_MS`), a background task indexes the remainder of the corpus, converging the on-disk cache to a complete state without blocking client interactions [tests/serve-progressive-hydration.test.ts:111-122]().

Diagram: Progressive Hydration Pipeline

```mermaid
graph TD
    sub13["ClientRequest"] --> sub14["coldFirstPaintRangeStart()"]
    sub14 -->|"Range Match & Opt-In"| sub15["withColdFirstPaintFloor()"]
    sub15 --> sub16["Index Active Range Files"]
    sub16 --> sub17["Emit Partial Payload (complete: false)"]
    sub17 --> sub18["Background Fill Timer"]
    sub18 --> sub19["Index Remaining Transcripts"]
    sub19 --> sub20["Complete Sharded Session Cache"]
```
Sources: `tests/serve-progressive-hydration.test.ts:13-143]`, `tests/surface-hydration.test.ts:55-158]()`

---

## Hydration Locks and Concurrency Safety (`src/cache-refresh-lock.ts`)

When multiple CodeBurn processes or threads attempt to refresh the sharded session cache simultaneously, `src/cache-refresh-lock.ts` coordinates exclusive access via an atomic filesystem locking protocol [tests/cache-refresh-lock.test.ts:50-62]().

### Lock Acquisition and Stale Takeover

* **Exclusive Creation**: `acquireCacheRefreshLock()` attempts to open `session-refresh.lock` with the `wx` flag (fail if exists) [src/cache-refresh-lock.ts:8-159]().
* **Process Liveness Verification**: If a lock file already exists, the locker inspects the recorded PID using `pidLooksAlive()`. If the owning process has terminated, the lock is treated as abandoned [src/cache-refresh-lock.ts:70-74]().
* **Stale Thresholds**: If an owning process is alive but exceeds `staleMs` (90 seconds) without updating its timestamp via heartbeats, waiting processes are authorized to take over the lock [src/cache-refresh-lock.ts:10-164]().
* **Signal Cleanup**: `armSignalCleanup()` registers handlers for `SIGINT` and `SIGTERM` to ensure that if a refreshing process is interrupted, it unlinks its lock file immediately rather than leaving a stale artifact [src/cache-refresh-lock.ts:99-114]().

Diagram: Lock Acquisition Lifecycle

```mermaid
graph TD
    sub21["acquireCacheRefreshLock()"] --> sub22["Open session-refresh.lock (wx)"]
    sub22 -->|"Success"| sub23["Acquired (Return Handle)"]
    sub22 -->|"EEXIST"| sub24["Read Lock Record (pid, token, at)"]
    sub24 --> sub25["pidLooksAlive(pid)?"]
    sub25 -->|"No (Dead)"| sub26["Take Over Abandoned Lock"]
    sub25 -->|"Yes (Alive)"| sub27["Check Age vs staleMs"]
    sub27 -->|"Expired (>90s)"| sub26
    sub27 -->|"Valid"| sub28["Wait / Poll / Timeout"]
```
Sources: `src/cache-refresh-lock.ts:1-167]`, `tests/cache-refresh-lock.test.ts:50-181]()`

---

## GUI Surface Integration (`app/electron/cli.ts`)

Desktop surfaces (such as the Electron application) interact with CodeBurn CLI processes through `app/electron/cli.ts`, managing process lifecycles, concurrency limits, and cleanup routines [app/electron/cli.ts:1-1158]().

### Scheduling and Concurrency Control

* **Spawn Priorities**: Spawns are classified as either `interactive` (triggered by user actions or visible polls) or `background` (predictive cache warmups). Interactive work always dequeues ahead of background work [app/electron/cli.ts:12-18]().
* **Concurrency Cap**: `MAX_CONCURRENT_CLI` limits active subprocesses to 2, preventing CPU saturation during burst polling [app/electron/cli.ts:89-92]().
* **Watchdogs**: Read timeouts operate as no-output watchdogs rather than total-runtime caps. The watchdog resets whenever data streams from `stdout` or `stderr`, and progress heartbeat lines (`CODEBURN_PROGRESS`) keep long parses alive [app/electron/cli.ts:61-65]().

### Process Termination on Windows vs Unix

Because Windows lacks Unix process groups, terminating a spawned CLI tree requires invoking `taskkill.exe` with `/pid <pid> /T /F` (tree and force flags) retrieved via `taskkillPath()` [app/electron/cli.ts:112-145](), [app/electron/cli-win32-tree-kill.test.ts:88-105](). On Unix systems, signals are sent directly to the negative process group ID (`-child.pid`) [app/electron/cli-win32-tree-kill.test.ts:149-174]().

Diagram: CLI Bridge Spawn and Concurrency Management

```mermaid
graph TD
    sub29["Renderer / UI Poll"] --> sub30["spawnCli() / spawnCliAction()"]
    sub30 --> sub31["SpawnPriority: interactive vs background"]
    sub31 --> sub32["Concurrency Queue (MAX_CONCURRENT_CLI = 2)"]
    sub32 --> sub33["Spawn Subprocess (Bundled / External)"]
    sub33 --> sub34["No-Output Watchdog (DEFAULT_TIMEOUT_MS)"]
    sub34 --> sub35["Stream Data / Progress Heartbeats"]
    sub33 --> sub36["Process Cleanup (taskkill.exe on Windows / Process Group on POSIX)"]
```
Sources: `app/electron/cli.ts:1-145]`, `app/electron/cli-win32-tree-kill.test.ts:1-184]()`

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/dashboard.tsx](src/dashboard.tsx)
- [src/format.ts](src/format.ts)
- [src/main.ts](src/main.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/cli-models-unpriced.test.ts](tests/cli-models-unpriced.test.ts)
- [tests/dashboard-resize.test.ts](tests/dashboard-resize.test.ts)
- [tests/dashboard.test.ts](tests/dashboard.test.ts)
- [tests/format-carried-cost-note.test.ts](tests/format-carried-cost-note.test.ts)

</details>



The `codeburn` CLI serves as the primary interface for analyzing AI token consumption, provider activity, and development workflow efficiency. Driven by `src/cli.ts` and routed via `src/main.ts`, the command-line interface provides real-time terminal user interfaces, reporting, exports, and optimization tools [src/cli.ts:1-24](), [src/main.ts:1-50]().

---

### Command Overview and Commander Routing

The CLI execution bootstrap validates Node.js requirements (requiring Node >= 22.13.0) and forces the production React environment before importing `src/main.ts` [src/cli.ts:1-24](). Routing is handled by `commander`, defining global options such as `--provider`, `--project`, `--from`, `--to`, and `--timezone` [src/main.ts:1-50]().

**Command Routing and Execution Flow**
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    CLIInput["User CLI Invocation"]
  end

  subgraph "Code_Entity_Space"
    Entry["src/cli.ts"]
    Router["src/main.ts"]
    Parser["parseAllSessions()"]
  end

  subgraph "Output_Surfaces"
    TUI["InteractiveDashboard"]
    Report["aggregateModelTotals()"]
    Export["exportCsv() / exportJson()"]
  end

  CLIInput -->|"codeburn args"| Entry
  Entry -->|"imports"| Router
  Router -->|"default"| TUI
  Router -->|"report/status"| Report
  Router -->|"export"| Export
  TUI & Report & Export --> Parser
```
Sources: [src/cli.ts:1-24](), [src/main.ts:1-50](), [src/parser.ts:5]().

---

### Interactive Dashboard (TUI)

Running `codeburn` without arguments defaults to the full-screen Ink-based interactive dashboard implemented in `src/dashboard.tsx` [src/cli.ts:13](), [src/dashboard.tsx:4](). It features debounced terminal resize handling, layout breakpoints, multi-pane overviews, and live state navigation.

For details on the terminal rendering lifecycle, resize streams, and panels, see [Interactive Dashboard (TUI)](#3.1).

---

### Report, Status, and Export Commands

The report and status commands generate structured insights and quick summaries. Commands like `codeburn status` render today and monthly metrics, while export options serialize records into CSV or JSON formats.

For details on report structures, status snapshots, and file safety helpers, see [Report, Status, and Export Commands](#3.2).

---

### Optimization Engine (`codeburn optimize`)

The optimization engine scans parser outputs to detect token waste, unused MCP servers, context bloat, and inefficiencies across sessions using detection algorithms in `src/optimize.ts` [src/dashboard.tsx:16]().

For details on detection algorithms, health scoring, and the `src/act/` execution workflow, see [Optimization Engine (codeburn optimize)](#3.3).

---

### Model Comparison and Context Analysis

Model performance, context window breakdown, and token usage estimation are accessible via specialized views and commands, comparing metrics like one-shot rates and token overheads [src/dashboard.tsx:19, 22]().

For details on comparison statistics, context trees, and budgeting views, see [Model Comparison and Context Analysis](#3.4).

---

### Plans, Budgets, and Currency

Subscription management, budget evaluation against billing periods, and multi-currency conversion are managed via configuration files and FX fetching utilities [src/main.ts:48-63]().

For details on configuration handling, plan usage tracking, and Frankfurter FX integration, see [Plans, Budgets, and Currency](#3.5).

---

### Guard, Yield, and Spend Flow

Cost control features include spend caps via guard hooks, git-commit correlation via `yield.ts`, and Hermes session ledger tracking for behavioral weights [src/main.ts:37]().

For details on spend limits, commit attribution, and session ledgers, see [Guard, Yield, and Spend Flow](#3.6).

---

### MCP Server and Web Dashboard

CodeBurn supports operating as an Model Context Protocol (MCP) server for external tool exposure and serving a local Vite/React web dashboard (`src/web-dashboard.ts`) [src/main.ts:23]().

For details on MCP table redaction, the web dashboard API, and SPA components, see [MCP Server and Web Dashboard](#3.7).

---

### Data Ingestion Architecture

**Pipeline Data Transformation**
```mermaid
graph LR
  subgraph "Natural_Language_Space"
    Files["Provider JSONL / SQLite DBs"]
  end

  subgraph "Code_Entity_Space"
    Parser["parseAllSessions()"]
    Cache["session-cache.ts"]
    Aggregator["usage-aggregator.ts"]
  end

  subgraph "Presentation_Space"
    UI["renderDashboard() / main.ts"]
  end

  Files -->|"raw logs"| Parser
  Parser -->|"CachedFile / CachedTurn"| Cache
  Cache -->|"DurablePeriod"| Aggregator
  Aggregator -->|"ProjectSummary"| UI
```
Sources: [src/parser.ts:5](), [src/session-cache.ts:10](), [src/dashboard.tsx:12]().

---

# Page: Interactive Dashboard (TUI)

# Interactive Dashboard (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-0.9.21-runbook.md](.release-0.9.21-runbook.md)
- [BRIEF.md](BRIEF.md)
- [src/cli.ts](src/cli.ts)
- [src/compare-stats.ts](src/compare-stats.ts)
- [src/compare.tsx](src/compare.tsx)
- [src/context-tui.tsx](src/context-tui.tsx)
- [src/dashboard.tsx](src/dashboard.tsx)
- [src/format.ts](src/format.ts)
- [src/sessions-tui.tsx](src/sessions-tui.tsx)
- [src/user-timing-guard.ts](src/user-timing-guard.ts)
- [tests/cli-models-unpriced.test.ts](tests/cli-models-unpriced.test.ts)
- [tests/cli-node-env.test.ts](tests/cli-node-env.test.ts)
- [tests/compare-stats.test.ts](tests/compare-stats.test.ts)
- [tests/context-tui-title.test.ts](tests/context-tui-title.test.ts)
- [tests/dashboard-custom-range-provider.test.ts](tests/dashboard-custom-range-provider.test.ts)
- [tests/dashboard-exit.test.ts](tests/dashboard-exit.test.ts)
- [tests/dashboard-period-truth.test.ts](tests/dashboard-period-truth.test.ts)
- [tests/dashboard-progressive-startup.test.ts](tests/dashboard-progressive-startup.test.ts)
- [tests/dashboard-resize.test.ts](tests/dashboard-resize.test.ts)
- [tests/dashboard.test.ts](tests/dashboard.test.ts)
- [tests/fixtures/ink-user-timing-probe.tsx](tests/fixtures/ink-user-timing-probe.tsx)
- [tests/format-carried-cost-note.test.ts](tests/format-carried-cost-note.test.ts)
- [tests/user-timing-guard.test.tsx](tests/user-timing-guard.test.tsx)
- [tests/workflow-panel.test.ts](tests/workflow-panel.test.ts)

</details>



The Interactive Dashboard is the primary terminal user interface (TUI) for CodeBurn, built using React-Ink [src/dashboard.tsx:4-5](). It provides a real-time, navigable view of AI usage data, allowing users to toggle between standard reporting, waste optimization, and model comparison modes [src/dashboard.tsx:29-29]().

## Bootstrap and Environment Setup (`cli.ts`)

The TUI and CLI bootstrap process is strictly guarded to ensure runtime compatibility and prevent memory leaks from React's internal user-timing buffers.

*   **Node.js Version Guard**: `cli.ts` validates that the host is running Node.js `>= 22.13.0` before importing any asynchronous modules, writing an error message and exiting with code `1` if the check fails [src/cli.ts:3-10]().
*   **Production Environment Enforcement**: React's development build records a `performance.measure()` entry on every render into Node's process-wide user-timing buffer. Because nothing trims this buffer, leaving an interactive dashboard open for days causes V8 to abort with a "JavaScript heap out of memory" error. To prevent this, `cli.ts` defaults `process.env.NODE_ENV` to `'production'` prior to loading React [src/cli.ts:12-20]().

Sources: [src/cli.ts:1-24]()

## Component Architecture and State Management

The dashboard is driven by the `InteractiveDashboard` component (`src/dashboard.tsx`), which manages global state for session data, view modes, navigation, and background indexing progress [src/dashboard.tsx:4-5]().

### Data Flow and Loading
The dashboard employs a debounced data loading strategy and background fill synchronization to maintain UI responsiveness:
1.  **Trigger**: User changes `period` or `provider` via keyboard input.
2.  **Debounce & Fetch**: A `useEffect` hook waits for state stabilization before calling `parseAllSessions` from the parser engine [src/dashboard.tsx:9-9]().
3.  **State Hydration**: Updates the `projects` state, which triggers a re-render of the layout components [src/dashboard.tsx:4-5]().

### Natural Language to Code Entity Space: TUI Component Map

```mermaid
graph TD
    subgraph "Natural Language Space: TUI Views & Components"
        A["Interactive Dashboard"]
        B["Overview Panel"]
        C["Project Breakdown"]
        D["Top Sessions"]
        E["Optimize View"]
        F["Compare View"]
    end

    subgraph "Code Entity Space: Implementation Modules"
        G["InteractiveDashboard (src/dashboard.tsx)"]
        H["scanAndDetect (src/optimize.ts)"]
        I["CompareView (src/compare.tsx)"]
        J["parseAllSessions (src/parser.ts)"]
        K["buildDurablePeriod (src/usage-aggregator.ts)"]
    end

    A --> G
    B --> G
    C --> G
    D --> G
    E --> H
    F --> I
    G --> J
    G --> K
```
Sources: [src/dashboard.tsx:4-5](), [src/compare.tsx:2-2](), [src/optimize.ts:16-16](), [src/parser.ts:9-9](), [src/usage-aggregator.ts:12-12]()

## Debounced Resize Stream and Layout Breakpoints

To handle terminal window resizing gracefully without flooding the event loop or causing render thrashing, CodeBurn implements a specialized debounced resize stream [src/dashboard.tsx:51-55]().

*   **`createDebouncedResizeStream`**: Wraps `NodeJS.WriteStream`, listening to native `'resize'` events and delaying notification to listeners by `RESIZE_DEBOUNCE_MS` (150ms) [src/dashboard.tsx:44-44](), [src/dashboard.tsx:72-98]().
*   **Alternate Screen Management**: Manages synchronized alternate screen clears (`BSU`) to ensure terminal refreshes do not corrupt existing frame buffers [src/dashboard.tsx:122-146]().
*   **Layout Breakpoints**: Dynamically adjusts rendering based on column thresholds. Wide mode (`>= 90` columns) renders multi-column split views, while narrow mode (`< 90` columns) collapses panels into a single vertical stack [src/compare.tsx:25-25]().

Sources: [src/dashboard.tsx:44-147](), [src/compare.tsx:25-25]()

## Durable Overview and User-Timing Guard

The dashboard incorporates robust mechanisms for long-running stability and historical accuracy:

*   **User-Timing Guard (`src/user-timing-guard.ts`)**: Even with `NODE_ENV=production`, explicit shell overrides (`NODE_ENV=development`) can re-enable React's performance instrumentation. The user-timing guard runs an unref'd interval timer (`USER_TIMING_GUARD_INTERVAL_MS` = 30,000ms) that periodically flushes `performance.mark()` and `performance.measure()` entries from V8's process buffer, preventing memory leaks [src/user-timing-guard.ts:16-51]().
*   **Durable Overview**: Combines live project parsing with durable daily cache aggregations (`buildDurablePeriod`) to ensure figures account for expired session logs without inconsistency [src/dashboard.tsx:12-12]().

### Natural Language Space to Code Entity Space: Stability Subsystem

```mermaid
graph TD
    subgraph "Natural Language Space: Reliability & Performance Subsystems"
        L["User-Timing Leak Protector"]
        M["Durable Period Aggregator"]
        N["Debounced Terminal Resize Stream"]
    end

    subgraph "Code Entity Space: Implementation Modules"
        O["startUserTimingGuard (src/user-timing-guard.ts)"]
        P["buildDurablePeriod (src/usage-aggregator.ts)"]
        Q["createDebouncedResizeStream (src/dashboard.tsx)"]
    end

    L --> O
    M --> P
    N --> Q
```
Sources: [src/dashboard.tsx:51-55](), [src/usage-aggregator.ts:12-12](), [src/user-timing-guard.ts:41-51]()

## Other Ink TUIs (Context and Sessions)

In addition to the main dashboard, CodeBurn provides specialized TUI surfaces implemented with React-Ink:

*   **Context TUI (`src/context-tui.tsx`)**: Renders hierarchical context trees for Claude Code and Codex sessions (`buildContextTree`, `buildCodexContextTree`) [src/context-tui.tsx:8-15](). It allows users to inspect message compaction, token usage, and live window vs. full history scopes (`effective` vs `full`) [src/context-tui.tsx:18-79]().
*   **Sessions TUI (`src/sessions-tui.tsx`)**: Provides a sortable, filterable tabular interface for inspecting individual AI coding sessions (`SessionsTui`) [src/sessions-tui.tsx:145-161](). It dynamically adjusts column widths based on terminal dimensions (`columnsFor`) and includes instant search and detail expansion panes [src/sessions-tui.tsx:50-143]().

Sources: [src/context-tui.tsx:1-173](), [src/sessions-tui.tsx:1-168]()

---

# Page: Report, Status, and Export Commands

# Report, Status, and Export Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli-date.ts](src/cli-date.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/export.ts](src/export.ts)
- [src/fs-utils.ts](src/fs-utils.ts)
- [src/mcp/tables.ts](src/mcp/tables.ts)
- [src/overview.ts](src/overview.ts)
- [src/providers/dsh.ts](src/providers/dsh.ts)
- [src/session-output.ts](src/session-output.ts)
- [src/sharing/discovery.ts](src/sharing/discovery.ts)
- [src/sharing/identity.ts](src/sharing/identity.ts)
- [src/sharing/prompt.ts](src/sharing/prompt.ts)
- [src/spend-flow.ts](src/spend-flow.ts)
- [tests/billable-output-1115.test.ts](tests/billable-output-1115.test.ts)
- [tests/cli-date.test.ts](tests/cli-date.test.ts)
- [tests/cli-emitters.test.ts](tests/cli-emitters.test.ts)
- [tests/cli-json-daily.test.ts](tests/cli-json-daily.test.ts)
- [tests/date-range-filter.test.ts](tests/date-range-filter.test.ts)
- [tests/devices-json.test.ts](tests/devices-json.test.ts)
- [tests/doctor.test.ts](tests/doctor.test.ts)
- [tests/export.test.ts](tests/export.test.ts)
- [tests/fixtures/dsh/bash-tool-turn.jsonl](tests/fixtures/dsh/bash-tool-turn.jsonl)
- [tests/fixtures/mock-discovery-register.mjs](tests/fixtures/mock-discovery-register.mjs)
- [tests/fs-utils.test.ts](tests/fs-utils.test.ts)
- [tests/mcp-tables.test.ts](tests/mcp-tables.test.ts)
- [tests/overview.test.ts](tests/overview.test.ts)
- [tests/provider-env-declarations.test.ts](tests/provider-env-declarations.test.ts)
- [tests/providers/dsh.test.ts](tests/providers/dsh.test.ts)
- [tests/session-cache.test.ts](tests/session-cache.test.ts)
- [tests/spend-flow.test.ts](tests/spend-flow.test.ts)
- [tests/usage-aggregator-billable-output.test.ts](tests/usage-aggregator-billable-output.test.ts)

</details>



The CodeBurn CLI provides a suite of non-interactive commands for data retrieval, status inspection, structured export, and environmental diagnostics. These commands bridge raw parser outputs and persisted session stores into human-readable terminal summaries, machine-readable JSON feeds, portable CSV datasets, and validation diagnostics.

---

## Reporting and Status Commands

The primary surfaces for observing costs and token usage without entering the interactive TUI dashboard [see Section 3.1]() are `codeburn report`, `codeburn status`, and the period shortcuts `codeburn today` and `codeburn month`.

### JSON Reporting (`codeburn report`)
The `codeburn report` command invokes `runJsonReport`, which aggregates session data and formats the payload for programmatic consumers or CI pipelines [src/cli.ts:24]().

*   **Data Structures**: The `buildJsonReport` function compiles an aggregated snapshot containing total costs in USD, session counts, API call counts, and detailed token metrics [src/cli.ts:24]().
*   **Cache Efficiency**: Calculates `cacheHitPercent` via cache read tokens versus raw input tokens [src/cli.ts:24]().
*   **Dimensions**: Includes sub-breakdowns for `daily`, `projects`, `models`, and `categories` [src/cli.ts:24]().
*   **Plan Integration**: Appends subscription budget and quota evaluations when active plans are configured [src/cli.ts:24]().

### Status Bar (`codeburn status`)
The `codeburn status` command (with aliases `today` and `month`) renders a compact terminal summary.

*   **Time Bucketing**: Costs are attributed based on the timestamp of the first assistant call in a turn [src/format.ts:39-45](), ensuring turns straddling midnight correctly allocate expenses to the hour incurred.
*   **Layout**: Uses `renderStatusBar` to output a two-column summary of period costs and execution counts decorated via `chalk` [src/format.ts:27-59]().

### Data Flow: Reporting & Status Bridge
This diagram bridges user-facing CLI commands to their underlying code entities.

```mermaid
graph TD
    CLI_Report["codeburn report"] --> RunJson["runJsonReport"]
    CLI_Status["codeburn status"] --> RenderStatus["renderStatusBar"]
    
    RunJson --> BuildJson["buildJsonReport"]
    BuildJson --> ParseSessions["parseAllSessions"]
    RenderStatus --> ParseSessions
    
    BuildJson --> PlanSummary["toJsonPlanSummary"]
    PlanSummary --> GetPlan["getPlanUsageOrNull"]
```
Sources: [src/cli.ts:24](), [src/format.ts:27-59](), [src/parser.ts:5]()

---

## CLI Date Range Parsing and Validation (`src/cli-date.ts`)

Date and period parameters across all export and reporting commands are strictly validated using `src/cli-date.ts`.

*   **Named Periods**: Supported named periods are defined by `PERIODS`: `'today'`, `'week'`, `'30days'`, `'month'`, `'all'`, and `'lifetime'` [src/cli-date.ts:18-20]().
*   **Unbounded Window Guard**: The `'all'` period is bounded to the last 6 months (`ALL_TIME_MONTHS = 6`) to bound parse latency across providers with large historical logs. Unbounded historic traversal requires explicit `--from`/`--to` flags or the `'lifetime'` period [src/cli-date.ts:11-16]().
*   Straddling and Overflow Guards: `parseLocalDate` validates ISO format (`YYYY-MM-DD`) and prevents silent date roll-over (e.g., rejecting invalid calendar dates like Feb 31) [src/cli.ts:24]().
*   **Error Handling**: Unknown periods passed via `-p` or `--period` throw `UsageQueryError` or exit cleanly with exit code `1` rather than silently falling back to a default period [src/cli.ts:24]().

```mermaid
graph LR
    Input["CLI Period / Date Input"] --> Parse{"parsePeriodOrThrow"}
    Parse -- "Valid Period" --> Resolve["getDateRange"]
    Parse -- "Invalid Period" --> Fail["UsageQueryError & exit(1)"]
    Resolve --> Range["DateRange start/end"]
```
Sources: [src/cli.ts:24](), [src/cli-date.ts:18-140]()

---

## Export Engine (`codeburn export`)

The `codeburn export` command dumps usage data into structured CSV or JSON formats.

### CSV Export Architecture
`exportCsv` writes a directory containing specialized tables rather than a monolithic file [src/export.ts:221-255](). Generated files include:
*   `daily.csv`: Daily cost, token volumes, and session activity counts [src/export.ts:50-89]().
*   `projects.csv`: Project-level cost attribution [src/export.ts:177-191]().
*   `models.csv`: Token efficiency, one-shot rates, and cost per model [src/export.ts:150-176]().
*   `activity.csv`: Task category breakdowns mapped through `CATEGORY_LABELS` [src/export.ts:126-148]().
*   `sessions.csv` and `records.csv`: Granular row-by-row invocation metrics.

### CSV Injection Safety (`escCsv`)
To prevent formula execution vulnerabilities (CSV injection) when users open exports in spreadsheet software, string values starting with dangerous characters are sanitized:

*   **Sanitization Rule**: `escCsv` matches values starting with tab, carriage return, `=`, `+`, `-`, or `@` (`/^[\t\r=+\-@]/`), prefixing them with a single quote (`'`) [src/export.ts:11-17]().
*   Strings containing commas, double quotes, or newlines are wrapped in double quotes with internal quotes escaped (`""`) [src/export.ts:13-15]().

```mermaid
graph TD
    CellInput["Raw Cell Data"] --> CheckMalicious{"StartsWith: =, +, -, @, \\t, \\r"}
    CheckMalicious -- "Yes" --> Prefix["Prepend Single Quote '"]
    CheckMalicious -- "No" --> CheckChars["Check for commas, quotes, newlines"]
    Prefix --> CheckChars
    CheckChars -- "Yes" --> Quote["Wrap in Double Quotes & Escape"]
    CheckChars -- "No" --> Return["Return Safe Cell"]
    Quote --> Return
```
Sources: [src/export.ts:11-29](), [src/export.ts:50-124](), [tests/export.test.ts:118-140]()

---

## File System Utility Safety (`src/fs-utils.ts`)

Reading large local session files (such as multi-GB Codex JSONLs) requires strict memory bounds and streaming parsers.

*   **File Size Caps**: 
    *   `MAX_SESSION_FILE_BYTES` (128 MB) caps full-file materialization (`readSessionFile`) [src/fs-utils.ts:7]().
    *   `MAX_STREAM_SESSION_FILE_BYTES` (4 GB) caps streaming line-by-line ingestion (`readSessionLines`) [src/fs-utils.ts:16]().
*   **Streaming Line Reader**: `readSessionLines` processes files chunk-by-chunk via `createReadStream`, avoiding V8 string length limitations [src/fs-utils.ts:11-16](). It supports memory-efficient byte tracking (`byteOffsetTracker`) and mid-line skipping via predicate functions (`shouldSkipHead`) [src/fs-utils.ts:81-203]().
*   **Notice Logging**: Skipping oversize files emits an explicit warning to `process.stderr` so that dropped sessions never silently understate reported totals [src/fs-utils.ts:26-30]().

Sources: [src/fs-utils.ts:1-203](), [tests/fs-utils.test.ts:32-180]()

---

## Diagnostic Command (`codeburn doctor`)

The `codeburn doctor` command runs diagnostic probes across installed provider environments, cache stores, and configuration directories [src/doctor.ts:1-161]().

*   **Provider Probes**: `collectDoctor` inspects probe roots (`probePaths`), evaluates environment variable overrides (`envOverrides`), and counts discovered versus successfully parsed session sources [src/doctor.ts:35-61]().
*   **Credential Masking**: Secret environment variables (`AI_GATEWAY_API_KEY`, `VERCEL_OIDC_TOKEN`) are filtered through `SECRET_ENV_VARS` to ensure sensitive values never leak into diagnostic text outputs or JSON reports [src/doctor.ts:156-160]().
*   **Retention Warnings**: Inspects Claude Code transcript retention settings in `settings.json` (`ClaudeRetentionNote`) to warn users about unrecoverable transcript pruning [src/doctor.ts:63-71]().
*   **Cache Health**: Detects zero-turn entries or under-read day residue (`DoctorCacheHealth`) so stale cache entries can be automatically re-derived [src/doctor.ts:80-89]().

Sources: [src/doctor.ts:1-170](), [tests/doctor.test.ts:1-100]()

---

# Page: Optimization Engine (codeburn optimize)

# Optimization Engine (codeburn optimize)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/act/optimize-apply.ts](src/act/optimize-apply.ts)
- [src/act/plans.ts](src/act/plans.ts)
- [src/act/report.ts](src/act/report.ts)
- [src/act/types.ts](src/act/types.ts)
- [src/context-budget.ts](src/context-budget.ts)
- [src/context-tree-codex.ts](src/context-tree-codex.ts)
- [src/optimize.ts](src/optimize.ts)
- [src/token-estimate.ts](src/token-estimate.ts)
- [tests/act-report.test.ts](tests/act-report.test.ts)
- [tests/context-budget-home.test.ts](tests/context-budget-home.test.ts)
- [tests/mcp-coverage.test.ts](tests/mcp-coverage.test.ts)
- [tests/optimize-apply.test.ts](tests/optimize-apply.test.ts)
- [tests/optimize-fs.test.ts](tests/optimize-fs.test.ts)
- [tests/optimize.test.ts](tests/optimize.test.ts)
- [tests/parser-compact-entry.test.ts](tests/parser-compact-entry.test.ts)
- [tests/parser-large-json-scanner.test.ts](tests/parser-large-json-scanner.test.ts)
- [tests/parser-large-session.test.ts](tests/parser-large-session.test.ts)
- [tests/token-estimate.test.ts](tests/token-estimate.test.ts)

</details>



The Optimization Engine is responsible for scanning historical session data to identify inefficient patterns ("waste"), calculating a project health grade, and providing actionable fixes. It operates by analyzing tool call sequences, context overhead, and provider-specific configuration files via `scanAndDetect` [src/optimize.ts:1-147]().

For the mechanics of applying, journaling, and reverting these optimization plans, see [Act: Apply, Journal, and Undo](#3.3.1).

## Overview and Implementation

The engine's entry point orchestrates data collection from session logs and runs a suite of detector functions to produce an `OptimizeResult` containing findings, token savings estimates, and health metrics.

### Data Flow

The following diagram illustrates how raw session data and configurations are transformed into optimization findings and natural-language reports.

**Figure 1: Optimization Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["discoverAllSessions()"] --> B["scanJsonlFile()"]
        B --> C["scanAndDetect()"]
        D[".mcp.json / CLAUDE.md"] --> C
    end

    subgraph "Optimization Engine (src/optimize.ts)"
        C --> E["WasteFinding[]"]
        E --> F["computeHealth()"]
        F --> G["OptimizeResult"]
    end

    subgraph "Natural Language Space"
        G --> H["Health Grade (A-F)"]
        G --> I["Actionable Fixes"]
        G --> J["Token Savings Estimates"]
    end
```
Sources: [src/optimize.ts:1-147](), [src/context-budget.ts:1-159]()

## Waste Detectors and Findings

Detectors evaluate session logs (`ParsedApiCall`, `ClassifiedTurn`, `SessionSummary`) and filesystem state (`loadMcpConfigs`, `detectBloatedClaudeMd`) to surface `WasteFinding` objects [tests/optimize.test.ts:1-45](). Each finding groups findings by `FindingClass` and calculates impact and basis via `findingBasis` [tests/optimize.test.ts:1-45]().

### Detector Categories
* **File Access & Readers**: `detectJunkReads`, `detectDuplicateReads`, and `detectLowReadEditRatio` [tests/optimize.test.ts:14-17]() flag reads of generated or ignored directories (`node_modules`, `.git`) [tests/optimize.test.ts:144-180]().
* **Context & Configuration Bloat**: `detectBloatedClaudeMd`, `detectCacheBloat`, and `detectContextBloat` [tests/optimize.test.ts:14-23]() measure line counts, transitive `@-import` expansions [tests/optimize-fs.test.ts:75-136](), and prompt schema overhead.
* **MCP Coverage**: `detectMcpToolCoverage` and `aggregateMcpCoverage` evaluate inventory size against actual invocation rates to surface underutilized servers and schema tax [tests/mcp-coverage.test.ts:1-189]().

### MCP Coverage and Token Bridge

The following diagram connects MCP inventory definitions in code to the realized prompt bloat and remediation advice in natural language.

**Figure 2: MCP Coverage to Token Bloat Bridge**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["loadMcpConfigs()"] --> B["aggregateMcpCoverage()"]
        B --> C["detectMcpToolCoverage()"]
        C --> D["estimateMcpSchemaCost()"]
    end

    subgraph "Natural Language Space"
        D --> E["Schema Tax Warning"]
        D --> F["Unused Tool Breakdown"]
        E --> G["Suggested Fix: claude mcp remove"]
    end
```
Sources: [tests/mcp-coverage.test.ts:1-206](), [tests/optimize-fs.test.ts:142-179]()

## Health Scoring and Trend Analysis

The health score (`computeHealth`) translates active waste findings into a normalized 0–100 score and letter grade (A–F) based on weighted impact values (`high`, `medium`, `low`) [tests/optimize.test.ts:26](). Trend analysis (`computeTrend`) compares recent windows against historical baselines to mark findings as either active or improving [tests/optimize.test.ts:27]().

Sources: [tests/optimize.test.ts:1-45]()

## Context Budget Estimation

The `ContextBudget` system [src/context-budget.ts:13-20]() models the fixed token overhead sent with every agent prompt. It aggregates system base tokens, MCP tool definitions, skills, and memory files (`CLAUDE.md`) [src/context-budget.ts:114-132]().

### Budget Components
| Component | Token Calculation | Source |
| :--- | :--- | :--- |
| **System Base** | Constant 10,400 tokens | [src/context-budget.ts:9]() |
| **MCP Tools** | 400 tokens per tool (est. 5 tools per server) | [src/context-budget.ts:10, 55]() |
| **Skills** | 80 tokens per `SKILL.md` frontmatter | [src/context-budget.ts:11]() |
| **Memory Files** | Character-length estimation for `CLAUDE.md` variants | [src/context-budget.ts:8, 23]() |

Sources: [src/context-budget.ts:1-140]()

## Act: Apply, Journal, and Undo

Once findings are detected, codeburn can transform configuration-class findings into concrete file mutations through the `src/act/` subsystem. For a detailed breakdown of planning (`planFindings`), backup handling, journaling, and computing realized savings (`computeActReport`), see [Act: Apply, Journal, and Undo](#3.3.1).

Sources: [src/act/plans.ts:1-105](), [src/act/report.ts:1-120]()

---

# Page: Act: Apply, Journal, and Undo

# Act: Apply, Journal, and Undo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/act/apply.ts](src/act/apply.ts)
- [src/act/backup.ts](src/act/backup.ts)
- [src/act/cli.ts](src/act/cli.ts)
- [src/act/journal.ts](src/act/journal.ts)
- [src/act/optimize-apply.ts](src/act/optimize-apply.ts)
- [src/act/plans.ts](src/act/plans.ts)
- [src/act/report.ts](src/act/report.ts)
- [src/act/types.ts](src/act/types.ts)
- [src/act/undo.ts](src/act/undo.ts)
- [src/optimize.ts](src/optimize.ts)
- [tests/act-journal.test.ts](tests/act-journal.test.ts)
- [tests/act-report.test.ts](tests/act-report.test.ts)
- [tests/act-undo.test.ts](tests/act-undo.test.ts)
- [tests/mcp-coverage.test.ts](tests/mcp-coverage.test.ts)
- [tests/optimize-apply.test.ts](tests/optimize-apply.test.ts)
- [tests/optimize-fs.test.ts](tests/optimize-fs.test.ts)
- [tests/optimize.test.ts](tests/optimize.test.ts)
- [tests/parser-compact-entry.test.ts](tests/parser-compact-entry.test.ts)
- [tests/parser-large-json-scanner.test.ts](tests/parser-large-json-scanner.test.ts)
- [tests/parser-large-session.test.ts](tests/parser-large-session.test.ts)

</details>



## Purpose and Scope
This page documents the implementation of the `src/act/` subsystem within CodeBurn (`https://github.com/getagentseal/codeburn`). The `act` subsystem bridges optimization detection (`src/optimize.ts`) and direct remediation by translating abstract `WasteFinding` objects into concrete, transactional file mutations (`ActionPlan` and `PlannedChange`). It provides atomic application with pre-execution snapshotting, JSONL journaling (`ActionRecord`), drift checking via SHA-256 hashing, precise rollback on failure, file-based undo (`undoAction`), and longitudinal savings tracking (`computeActReport`).

---

## 1. From Findings to Action Plans: Planning and Safety Contracts

Optimization detectors surface waste (e.g., unused MCP servers, bloated `CLAUDE.md` files, unoptimized model defaults) as `WasteFinding` records. The `src/act/plans.ts` module maps these findings into executable plans via `planFindings()` and `planFor()` [src/act/plans.ts:98-105]().

### Planning Data Structures
An `ActionPlan` defines a set of `PlannedChange` entities along with metadata such as affected MCP servers and baseline context [src/act/types.ts:65-77](). A `PlannedChange` can be an `edit`, `create`, or `move` operation [src/act/types.ts:61-64](). Each content mutation carries an optional `expectedHash` (the SHA-256 hash of the target file when the plan was built) to prevent silent clobbering if the file is modified concurrently [src/act/types.ts:55-60]().

```mermaid
graph TD
    subgraph "Natural Language & Detector Space"
        W1["'unused-mcp' / 'mcp-low-coverage'"]
        W2["'unused-skills' / 'unused-agents'"]
        W3["'bash-output-cap'"]
    end

    subgraph "Code Entity Space (src/act/plans.ts)"
        PF["planFindings() / planFor()"]
        BP["buildPlan()"]
        BM["buildMcpRemove()"]
        BA["buildArchive()"]
        BS["buildShellConfig()"]
    end

    subgraph "Output Contracts (src/act/types.ts)"
        AP["ActionPlan"]
        PC["PlannedChange (edit | create | move)"]
    end

    W1 --> PF
    W2 --> PF
    W3 --> PF
    PF --> BP
    BP --> BM
    BP --> BA
    BP --> BS
    BM --> AP
    BA --> AP
    BS --> AP
    AP --> PC
```
*Sources: [src/act/plans.ts:98-125](), [src/act/types.ts:61-77]()*

### Path Resolution and Version Gating
Plan generation relies on `resolvePaths()`, which constructs absolute paths for `.mcp.json`, `.claude/settings.json`, user configuration (`~/.claude.json`), skills, agents, commands, and shell profile configuration [src/act/plans.ts:77-96](). Certain plans (such as `mcp-alwaysload-hygiene`) enforce version gates by probing the installed CLI version via `probeClaudeVersion()` executing `claude --version` with a strict timeout [src/act/plans.ts:65-75]().

Sources: [src/act/plans.ts:65-125](), [src/act/types.ts:55-77]()

---

## 2. The Act Transaction: Apply, Journal, and Undo

The `src/act/apply.ts` module implements the sole mutation pipeline for applying action plans [src/act/apply.ts:8-12](). 

### Transaction Lifecycle
The execution sequence guarantees atomicity through file locking, pre-execution backups, hash drift verification, sequential writes, post-apply hashing, and durable journal appending [src/act/apply.ts:12-105]().

```mermaid
graph TD
    A["runAction(plan, actionsDir)"] --> B["withLock() acquire advisory lock"]
    B --> C["mkdir(backupDir) & snapshotFile() backups"]
    C --> D["sha256File() check expectedHash drift"]
    D -- "Drift Detected" --> E["Throw Error & Abort (No Mutation)"]
    D -- "Match" --> F["Execute mutations (rename / writeFile)"]
    F -- "Error Thrown" --> G["revertChange() reverse applied changes"]
    G --> H["Remove backupDir & rethrow error"]
    F -- "Success" --> I["lstat() & sha256File() compute afterHash"]
    I --> J["appendRecord() write ActionRecord to journal.jsonl"]
    J --> K["Return ActionRecord"]
```
*Sources: [src/act/apply.ts:12-105](), [src/act/backup.ts:1-50](), [src/act/journal.ts:1-40]()*

### Backup and Restoration (`src/act/backup.ts`)
Before any file is mutated, `snapshotFile()` copies existing target files into a designated backup directory (`backups/<id>/<n>.bak`) relative to the actions directory [src/act/apply.ts:23-28](). If a target file does not exist, its snapshot reference is recorded as `null` [src/act/types.ts:13](). The `revertChange()` function restores original byte content or removes files that were created by the action [src/act/apply.ts:100]().

### Journaling (`src/act/journal.ts`)
Successful transactions produce an `ActionRecord` appended as a JSON line to `journal.jsonl` [src/act/journal.ts:1-30]() via `appendRecord()` [src/act/apply.ts:97](). Concurrent writes across processes or GUI surfaces are serialized using `withLock()` [src/act/journal.ts:31-60]().

### Undo (`src/act/undo.ts`)
The `undoAction()` function reverses an applied action by locating its `ActionRecord`, verifying that current file hashes match recorded `afterHash` values (to prevent undoing over unrecorded modifications), restoring backups, and updating the journal record status from `applied` to `undone` [src/act/undo.ts:1-77]().

Sources: [src/act/apply.ts:1-105](), [src/act/backup.ts:1-78](), [src/act/journal.ts:1-80](), [src/act/undo.ts:1-77]()

---

## 3. Baselines and Realized Savings Calculation

To measure whether applied fixes successfully reduce token overhead, CodeBurn captures baselines at apply time and evaluates post-apply sessions [src/act/report.ts:36-110]().

### Baseline Capture and Metric Reconciliation
When an action is applied, an `ActionBaseline` is embedded in the `ActionRecord` [src/act/types.ts:33-41](). This captures the window size, capture timestamp, estimated token savings, affected session counts, and kind-specific metrics (e.g., server name to schema tokens per session for MCP removals) [src/act/types.ts:20-38]().

```mermaid
graph TD
    subgraph "Capture Space (At Apply Time)"
        R1["WasteFinding"] --> B1["ActionBaseline (windowDays, metrics, estimatedTokens)"]
        B1 --> AR["ActionRecord (status: 'applied')"]
    end

    subgraph "Reconciliation Space (computeActReport)"
        AR --> CR["computeActReport()"]
        PS["Parsed Post-Apply Sessions"] --> CR
        CR --> WSC["Window-Scaled Estimation"]
        CR --> RZ["Realized Tokens Calculation"]
        RZ --> V["AppliedVerdict ('worked' | 'partial' | 'no-effect' | 'pending')"]
    end
```
*Sources: [src/act/types.ts:33-41](), [src/act/report.ts:67-110]()*

### Realized Savings Evaluation (`computeActReport`)
The `computeActReport()` function in `src/act/report.ts` compares pre-apply baselines against post-apply session telemetry [src/act/report.ts:11-110](). 

| Action Kind | Realization Metric | Verdict Threshold (`VERDICT_WORKED_RATIO`) |
| :--- | :--- | :--- |
| `mcp-remove` / `mcp-project-scope` | Per-session schema tokens multiplied by post-window session count (excluding keepers) [src/act/report.ts:180-210]() | Realized tokens $\ge 70\%$ of window-scaled estimate [src/act/report.ts:5-10]() |
| `archive-*` (skill, agent, command) | Definition token footprint multiplied by post-window session execution count [src/act/report.ts:54-58]() | Realized tokens $\ge 70\%$ of window-scaled estimate |
| `claude-md-rule` / `shell-config` | Frequency reduction of target junk reads or command output caps | Rate reduction $\ge 70\%$ |
| `guard-install` | Session cost and abandonment correlation tracking [src/act/report.ts:83-90]() | Tracked as correlation metrics [src/act/report.ts:39-44]() |

Applied fixes are assigned an `AppliedVerdict` (`worked`, `partial`, `no-effect`, or `pending`) based on whether realized savings meet the threshold after satisfying the minimum age requirement (`REPORT_MIN_AGE_DAYS`) [src/act/types.ts:79-105]().

Sources: [src/act/report.ts:1-300](), [src/act/types.ts:33-105]()

---

# Page: Model Comparison and Context Analysis

# Model Comparison and Context Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mac/Sources/CodeBurnMenubar/CapacityDockController.swift](mac/Sources/CodeBurnMenubar/CapacityDockController.swift)
- [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift](mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift)
- [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift](mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift)
- [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift](mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockGlanceTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockGlanceTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockPointerUpdateCoalescerTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockPointerUpdateCoalescerTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockPresentationTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockPresentationTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift)
- [src/compare-stats.ts](src/compare-stats.ts)
- [src/compare.tsx](src/compare.tsx)
- [src/context-budget.ts](src/context-budget.ts)
- [src/context-tree-codex.ts](src/context-tree-codex.ts)
- [src/context-tree.ts](src/context-tree.ts)
- [src/context-tui.tsx](src/context-tui.tsx)
- [src/live-sessions.ts](src/live-sessions.ts)
- [src/sessions-tui.tsx](src/sessions-tui.tsx)
- [src/token-estimate.ts](src/token-estimate.ts)
- [src/user-timing-guard.ts](src/user-timing-guard.ts)
- [tests/cli-node-env.test.ts](tests/cli-node-env.test.ts)
- [tests/compare-stats.test.ts](tests/compare-stats.test.ts)
- [tests/context-budget-home.test.ts](tests/context-budget-home.test.ts)
- [tests/context-tui-title.test.ts](tests/context-tui-title.test.ts)
- [tests/fixtures/ink-user-timing-probe.tsx](tests/fixtures/ink-user-timing-probe.tsx)
- [tests/token-estimate.test.ts](tests/token-estimate.test.ts)
- [tests/user-timing-guard.test.tsx](tests/user-timing-guard.test.tsx)
- [tests/workflow-panel.test.ts](tests/workflow-panel.test.ts)

</details>



This page covers the technical implementation of model benchmarking (`codeburn compare`), statistical aggregation (`compare-stats.ts`), context tree exploration (`context-tui.tsx`, `context-tree.ts`), and context budgeting (`context-budget.ts`, `token-estimate.ts`).

---

## 1. Model Comparison Engine (`compare-stats.ts` & `compare.tsx`)

The model comparison subsystem evaluates LLM efficiency, one-shot coding success, and behavioral working styles by aggregating historical session turns [src/compare-stats.ts:1-84]().

### Data Flow and Architecture

The comparison engine ingests project summaries, aggregates statistics per model, computes normalized metrics, and renders head-to-head metrics using an Ink-based TUI [src/compare.tsx:1-154](), [src/compare-stats.ts:37-84]().

```mermaid
graph TD
    subgraph "Parser_Space"
        A["parseAllSessions()"] --> B["ProjectSummary[]"]
    end

    subgraph "Comparison_Engine"
        B --> C["aggregateModelStats()"]
        C --> D["ModelStats[]"]
        D --> E["computeComparison()"]
        D --> F["computeCategoryComparison()"]
        D --> G["computeWorkingStyle()"]
        D --> H["scanSelfCorrections()"]
    end

    subgraph "Presentation_Space"
        E --> I["CompareView"]
        F --> I
        G --> I
        H --> I
    end
```
Sources: [src/compare.tsx:5-9](), [src/compare-stats.ts:26-84]()

### Primary Model Attribution and Aggregation

The `aggregateModelStats` function processes all sessions and turns within a project summary collection [src/compare-stats.ts:37-84](). 
* **Primary Turn Model:** The model of the *first behavioral call* in a turn is designated as the primary model (`primaryTurnModel`) [src/compare-stats.ts:11-17](). Accounting-only turns lacking behavioral calls are excluded from efficiency metrics.
* **Synthetic Filter:** Assistant calls with model name `<synthetic>` are dropped [src/compare-stats.ts:53](), [src/compare-stats.ts:67]().
* **Edit and Retry Metrics:** Tracks `totalTurns`, `editTurns` (turns containing file modifications), `oneShotTurns` (edit turns with zero retries), and `retries` [src/compare-stats.ts:56-64]().
* **Cost Allocation:** Differentiates total cost from `editCost`, which accumulates expenses specifically during edit turns [src/compare-stats.ts:61]().

Sources: [src/compare-stats.ts:11-84]()

### Metric Definitions and Winner Selection

Metrics are evaluated via `METRICS`, mapping calculated numeric values to normalized comparison rows [src/compare-stats.ts:143-198](). 

| Metric | Calculation / Rule | Higher is Better? |
| :--- | :--- | :--- |
| **One-shot rate** | `oneShotTurns / editTurns` | Yes [src/compare-stats.ts:146-150]() |
| **Retry rate** | `retries / editTurns` | No [src/compare-stats.ts:153-157]() |
| **Self-correction** | `selfCorrections / totalTurns` | No [src/compare-stats.ts:160-164]() |
| **Cost / call** | `cost / calls` | No [src/compare-stats.ts:167-171]() |
| **Cost / edit** | `editCost / editTurns` | No [src/compare-stats.ts:174-178]() |
| **Output tok / call** | `outputTokens / calls` | No [src/compare-stats.ts:181-185]() |
| **Cache hit rate** | `cacheReadTokens / (inputTokens + cacheReadTokens)` | Yes [src/compare-stats.ts:188-197]() |

The `pickWinner` utility evaluates `valueA` and `valueB` against `higherIsBetter`, returning `'a'`, `'b'`, `'tie'`, or `'none'` [src/compare-stats.ts:200-205]().

Sources: [src/compare-stats.ts:143-205]()

---

## 2. Context Analysis and Tree Exploration (`context-tui.tsx` & `context-tree.ts`)

The context subsystem inspects historical session transcripts to visualize compaction events, effective live windows, and structural token usage.

### Context Analysis Pipeline

```mermaid
graph TD
    subgraph "Session_Discovery"
        A["listRecentTitledSessions()"] --> B["TitledSessionRef[]"]
        B --> C["buildContextTree()"]
    end

    subgraph "Context_Analysis"
        C --> D["ContextTreeResult"]
        D --> E["effective (live window)"]
        D --> F["full (complete history)"]
    end

    subgraph "TUI_Presentation"
        E --> G["ContextTuiApp"]
        F --> G
        G --> H["TreeDetails"]
    end
```
Sources: [src/context-tui.tsx:40-42](), [src/context-tree.ts:1-50]()

### `ContextTuiApp` and Interactive Navigation

The `ContextTuiApp` component (`[src/context-tui.tsx:83-142]()`) provides an interactive Ink interface to inspect session context trees across providers like Claude Code and Codex:
* **Provider Switching:** Tabs between providers using arrow keys, tab, or left/right navigation (`[src/context-tui.tsx:138]`).
* **Scope Toggle:** Switches between `effective` (active sliding window) and `full` (complete historical conversation) using the `f` key (`[src/context-tui.tsx:139]`).
* **Tree Building:** Expanding a session asynchronously invokes `buildContextTree` or `buildCodexContextTree`, updating the UI state with live token estimations and compaction counts (`[src/context-tui.tsx:114-129]`).

Sources: [src/context-tui.tsx:83-142]()

---

## 3. Context Budgeting and Token Estimation (`context-budget.ts` & `token-estimate.ts`)

The budgeting module calculates static context overheads—such as system instructions, MCP tools, loaded skills, and persistent memory files—against total model capacity [src/context-budget.ts:114-132]().

### Budget Calculation Constants and Heuristics

* **System Base Tokens (`SYSTEM_BASE_TOKENS`):** Fixed baseline token allocation for core system prompts (`10,400` tokens) [src/context-budget.ts:9]().
* **Tool Overhead (`TOOL_TOKENS_OVERHEAD`):** Estimated token weight per registered MCP tool (`400` tokens) [src/context-budget.ts:10]().
* **Skill Frontmatter (`SKILL_FRONTMATTER_TOKENS`):** Overhead allocated per discovered skill (`80` tokens) [src/context-budget.ts:11]().
* **Memory Files:** Scans persistent instruction files (`CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`) and estimates their token footprint [src/context-budget.ts:86-112]().

```mermaid
graph TD
    subgraph "Budget_Discovery"
        A["estimateContextBudget()"] --> B["countMcpTools()"]
        A --> C["countSkills()"]
        A --> D["scanMemoryFiles()"]
    end

    subgraph "Token_Estimation"
        B --> E["estimateTokensFromChars()"]
        C --> E
        D --> E
    end

    subgraph "Budget_Assembly"
        E --> F["ContextBudget Object"]
        F --> G["systemBase + mcpTokens + skillTokens + memoryTokens"]
    end
```
Sources: [src/context-budget.ts:114-132](), [src/token-estimate.ts:1-5]()

### Key Functions Reference

| Symbol | File Path | Role |
| :--- | :--- | :--- |
| `aggregateModelStats` | [src/compare-stats.ts:37-84]() | Aggregates calls, cost, and token metrics across model names. |
| `findModelStat` | [src/compare-stats.ts:91-94]() | Resolves model stats by canonical ID or case-insensitive short display name. |
| `scanSelfCorrections` | [src/compare-stats.ts:271-300]() | Detects immediate corrective turns without user intervention. |
| `estimateContextBudget` | [src/context-budget.ts:114-132]() | Compiles total static context budget, MCP tools, skills, and memory files. |
| `discoverProjectCwd` | [src/context-budget.ts:143-159]() | Extracts working directory paths from session JSONL files. |
| `estimateTokensFromChars` | [src/token-estimate.ts:1-5]() | Translates character length into estimated token counts. |

Sources: [src/compare-stats.ts:37-300](), [src/context-budget.ts:114-159](), [src/token-estimate.ts:1-5]()

---

# Page: Plans, Budgets, and Currency

# Plans, Budgets, and Currency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/renderer/sections/Plans.test.tsx](app/renderer/sections/Plans.test.tsx)
- [app/renderer/sections/Plans.tsx](app/renderer/sections/Plans.tsx)
- [src/config.ts](src/config.ts)
- [src/currency.ts](src/currency.ts)
- [src/fetch-utils.ts](src/fetch-utils.ts)
- [src/plan-usage.ts](src/plan-usage.ts)
- [src/plans.ts](src/plans.ts)
- [tests/cli-plan.test.ts](tests/cli-plan.test.ts)
- [tests/currency-rounding.test.ts](tests/currency-rounding.test.ts)
- [tests/env-isolation-declarations.test.ts](tests/env-isolation-declarations.test.ts)
- [tests/fetch-utils.test.ts](tests/fetch-utils.test.ts)
- [tests/plan-budget-copy.test.ts](tests/plan-budget-copy.test.ts)
- [tests/plan-usage.test.ts](tests/plan-usage.test.ts)
- [tests/plans.test.ts](tests/plans.test.ts)
- [tests/setup/env-isolation-vars.ts](tests/setup/env-isolation-vars.ts)
- [tests/setup/env-isolation.ts](tests/setup/env-isolation.ts)

</details>



This page documents the systems responsible for managing user subscription budgets, calculating billing periods, projecting monthly spend, handling Copilot AI credits, and executing multi-currency conversions via external exchange rate APIs.

## Subscription Plans and Presets

CodeBurn allows users to define a "Plan" representing their monthly budget for AI services. Plans provide burn-rate metrics, pacing alerts, and visual progress indicators across the CLI, TUI, and desktop surfaces.

### Plan Types and Configuration Structure
Plans are defined by a `PlanId`, a `PlanProvider` (to filter which logs count against the budget), and a monthly limit (`monthlyUsd` or `monthlyCredits`) [src/config.ts:7-19](). Preset plans are cataloged in `src/plans.ts` and include Claude, Cursor, Grok, and GitHub Copilot allotments [src/plans.ts:16-74]().

**Natural Language to Code Entity Mapping: Plan Configuration and Evaluation**
```mermaid
graph TD
    UserCLI[""User CLI / GUI Surface""] -->|"calls savePlan()"| SavePlan[""src/config.ts: savePlan()""]
    SavePlan -->|"writes JSON atomically"| ConfigFile[""~/.config/codeburn/config.json""]
    
    Dashboard[""Dashboard / TUI Renderer""] -->|"invokes getPlanUsage()"| GetPlanUsage[""src/plan-usage.ts: getPlanUsage()""]
    GetPlanUsage -->|"reads config map"| ReadPlans[""src/config.ts: readPlans()""]
    GetPlanUsage -->|"calculates dates"| PeriodCalc[""src/plan-usage.ts: computePeriodFromResetDay()""]
    GetPlanUsage -->|"fetches sessions"| Parser[""src/parser.ts: parseAllSessions()""]
    GetPlanUsage -->|"handles Copilot credits"| CreditSpend[""src/plan-usage.ts: copilotCreditSpend()""]
    CreditSpend -->|"converts nano-AIU"| AiuUtils[""src/copilot-aiu.ts: nanoAiuToCredits()""]
```
Sources: [src/config.ts:7-19](), [src/plans.ts:16-74](), [src/plan-usage.ts:39-55](), [src/plan-usage.ts:111-152]()

### Configuration Persistence and Concurrency Safety
Plan configurations are stored within `~/.config/codeburn/config.json` [src/config.ts:82-84](). To prevent race conditions when overlapping processes (such as a background menubar app and a CLI execution) write concurrently, `saveConfig` generates a randomized staging file path (`.tmp` suffixed with random hex bytes) before executing an atomic `rename` [src/config.ts:95-105]().

Sources: [src/config.ts:82-105](), [tests/cli-plan.test.ts:25-52]()

## Billing Period Calculation

CodeBurn computes billing cycles using an anniversary `resetDay` (clamped between 1 and 28 via `clampResetDay`) rather than strict calendar months [src/plan-usage.ts:34-37]().

The `computePeriodFromResetDay` function determines the `periodStart` and `periodEnd` boundaries [src/plan-usage.ts:39-55]():
1. If today's date is greater than or equal to the `resetDay`, the period starts on the `resetDay` of the **current month** and ends on the `resetDay` of the **next month** [src/plan-usage.ts:44-49]().
2. If today's date is before the `resetDay`, the period starts on the `resetDay` of the **previous month** and ends on the `resetDay` of the **current month** [src/plan-usage.ts:51-54]().

Sources: [src/plan-usage.ts:34-55](), [tests/plan-usage.test.ts:20-42]()

## Copilot AI Credits and Supplementary Accounting

For GitHub Copilot subscription tiers (`copilot-pro`, `copilot-pro-plus`, `copilot-max`), spending is budgeted in AI Credits rather than raw USD [src/plans.ts:53-73](). 

The `copilotCreditSpend` function scans project summaries for Copilot API calls, tracking `nanoAiu` (nano AI units) and separating primary conversational turns from supplementary store records [src/plan-usage.ts:111-152](). If requests lack exact server-reported credit figures, `estimatedCredits` falls back to pricing tokens at list rates [src/plan-usage.ts:133-141]().

Sources: [src/plans.ts:53-73](), [src/plan-usage.ts:111-152](), [tests/plan-budget-copy.test.ts:58-130]()

## Usage Projection (Median-Daily)

To project end-of-month spend without letting isolated high-usage outlier days distort forecasts, CodeBurn uses a median-daily projection strategy [src/plan-usage.ts:162-169]().

### Projection Flow
1. **Daily Aggregation**: Costs across turns are grouped by local date keys within the active period [src/plan-usage.ts:77]().
2. **Trailing Window & Median**: The algorithm computes the statistical median of recent daily expenditures [src/plan-usage.ts:57-65]().
3. **Extrapolation**: The `medianDailyCost` is multiplied by the remaining days in the billing period and added to current spend to compute `projectedMonthUsd` [src/plan-usage.ts:162-169]() and evaluated against status thresholds (`under`, `near`, `over`) [src/plan-usage.ts:11-20]().

Sources: [src/plan-usage.ts:11-20](), [src/plan-usage.ts:57-65](), [src/plan-usage.ts:162-169](), [tests/plan-usage.test.ts:143-172]()

## Currency and FX Engine

While CodeBurn normalizes all internal calculations in USD, it supports display formatting in any ISO 4217 standard currency [src/currency.ts:36-44]().

### Currency State and Frankfurter FX API
The active currency state (`CurrencyState`) is managed within `src/currency.ts` [src/currency.ts:8-12]() and defaults to USD [src/currency.ts:28](). Exchange rates are fetched asynchronously from the Frankfurter API (`https://api.frankfurter.app/latest?from=USD&to=...`) [src/currency.ts:15]().

**Natural Language to Code Entity Mapping: Currency & FX Engine**
```mermaid
graph TD
    ConfigRead[""src/config.ts: readConfig()""] -->|"extracts currency code"| LoadCurrency[""src/currency.ts: loadCurrency()""]
    LoadCurrency -->|"queries exchange rate"| GetRate[""src/currency.ts: getExchangeRate()""]
    GetRate -->|"reads local cache"| CacheRead[""src/currency.ts: loadCachedRate()""]
    GetRate -->|"fetches remote API if stale"| FetchAPI[""src/fetch-utils.ts: fetchWithTimeout()""]
    FetchAPI -->|"parses Frankfurter JSON"| ValidateRate[""src/currency.ts: isValidRate()""]
    ValidateRate -->|"persists cache"| CacheWrite[""src/currency.ts: cacheRate()""]
    
    ConvertCost[""src/currency.ts: convertCost()""] -->|"applies rate"| RoundCurrency[""src/currency.ts: roundForActiveCurrency()""]
    RoundCurrency -->|"formats display string"| FormatCost[""src/currency.ts: formatCost()""]
```
Sources: [src/currency.ts:8-15](), [src/currency.ts:79-109](), [src/currency.ts:137-152](), [src/currency.ts:172-189]()

### Rate Validation and Caching
* **Safety Bounds**: Fetched FX rates are validated against strict numerical bounds (`MIN_VALID_FX_RATE` = 0.0001, `MAX_VALID_FX_RATE` = 1,000,000) to reject malformed or poisoned API responses [src/currency.ts:18-26]().
* **Local Caching**: Rates are stored at `~/.cache/codeburn/exchange-rate.json` with a 24-hour time-to-live (`CACHE_TTL_MS`) [src/currency.ts:14](), [src/currency.ts:75-109]().
* **Test Isolation**: In test suites, `CODEBURN_FX_NO_FETCH=1` bypasses live network calls, falling back gracefully to USD parity [src/currency.ts:117-121](), [tests/setup/env-isolation.ts:56-58]().

Sources: [src/currency.ts:14-26](), [src/currency.ts:75-109](), [tests/setup/env-isolation.ts:56-58]()

### Formatting Logic
The `formatCost` and `roundForActiveCurrency` functions determine display precision based on ISO currency fraction rules:
* **Zero-decimal currencies** (such as JPY, KRW, CLP) resolve to 0 fraction digits, rounding independently to prevent aggregation truncation bugs [src/currency.ts:57-73]().
* **Standard currencies** format values at $\ge 1$ with two decimal places, scaling up precision for fractional amounts [src/currency.ts:182-189]().

Sources: [src/currency.ts:57-73](), [src/currency.ts:172-189]()

---

# Page: Guard, Yield, and Spend Flow

# Guard, Yield, and Spend Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sync/DEVELOPER.md](docs/sync/DEVELOPER.md)
- [docs/sync/README.md](docs/sync/README.md)
- [src/behavioral-weight.ts](src/behavioral-weight.ts)
- [src/guard/cli.ts](src/guard/cli.ts)
- [src/guard/flags.ts](src/guard/flags.ts)
- [src/guard/hooks.ts](src/guard/hooks.ts)
- [src/guard/settings.ts](src/guard/settings.ts)
- [src/guard/store.ts](src/guard/store.ts)
- [src/guard/usage.ts](src/guard/usage.ts)
- [src/hermes-session-ledger.ts](src/hermes-session-ledger.ts)
- [src/path-privacy.ts](src/path-privacy.ts)
- [src/providers/hermes.ts](src/providers/hermes.ts)
- [src/sharing/discovery.ts](src/sharing/discovery.ts)
- [src/sharing/identity.ts](src/sharing/identity.ts)
- [src/sharing/prompt.ts](src/sharing/prompt.ts)
- [src/spend-flow.ts](src/spend-flow.ts)
- [src/sync/otlp.ts](src/sync/otlp.ts)
- [src/sync/push.ts](src/sync/push.ts)
- [src/yield.ts](src/yield.ts)
- [tests/cli-emitters.test.ts](tests/cli-emitters.test.ts)
- [tests/cli-json-daily.test.ts](tests/cli-json-daily.test.ts)
- [tests/devices-json.test.ts](tests/devices-json.test.ts)
- [tests/fixtures/mock-discovery-register.mjs](tests/fixtures/mock-discovery-register.mjs)
- [tests/guard-hooks.test.ts](tests/guard-hooks.test.ts)
- [tests/guard-install.test.ts](tests/guard-install.test.ts)
- [tests/hermes-cost-fallback.test.ts](tests/hermes-cost-fallback.test.ts)
- [tests/hermes-session-ledger.test.ts](tests/hermes-session-ledger.test.ts)
- [tests/parser-advisor-usage.test.ts](tests/parser-advisor-usage.test.ts)
- [tests/parser-claude-cwd.test.ts](tests/parser-claude-cwd.test.ts)
- [tests/providers/goose-sync-privacy.test.ts](tests/providers/goose-sync-privacy.test.ts)
- [tests/providers/hermes-ledger.test.ts](tests/providers/hermes-ledger.test.ts)
- [tests/providers/hermes.test.ts](tests/providers/hermes.test.ts)
- [tests/spend-flow.test.ts](tests/spend-flow.test.ts)
- [tests/sync-attribution-cli.test.ts](tests/sync-attribution-cli.test.ts)
- [tests/sync-attribution.test.ts](tests/sync-attribution.test.ts)
- [tests/sync-cb3-wire.test.ts](tests/sync-cb3-wire.test.ts)
- [tests/sync-wire-privacy.test.ts](tests/sync-wire-privacy.test.ts)
- [tests/yield-repo-grouping.test.ts](tests/yield-repo-grouping.test.ts)

</details>



## Purpose and Scope
This page details the implementation of CodeBurn's real-time cost control and attribution subsystems. It covers the **Guard** subsystem (`src/guard/`) which manages spend caps, project warning flags, and pre-execution hooks; the **Yield** engine (`src/yield.ts`) which correlates AI sessions with git commits and categorizes developer productivity; the **Spend Flow** engine (`src/spend-flow.ts`) for budget tracking and velocity pacing; and the **Hermes Session Ledger** (`src/hermes-session-ledger.ts`) alongside behavioral weight calculations for persistent lifetime state management.

---

## 1. Guard Subsystem: Spend Caps, Flags, Store, and Settings

The Guard subsystem prevents budget overruns by intercepting AI coding assistant sessions (`SessionStart` hooks), checking daily/monthly spend limits, and surface-level warning flags computed from optimization scans.

### Core Modules and Data Flow
- **`src/guard/store.ts`**: Manages the persistent store location for guard settings, active spend state, and cached flags within the CodeBurn cache directory.
- **`src/guard/settings.ts`**: Defines configuration schemas and persistence for guard settings (hard vs. soft spend caps, notification thresholds, block behaviors).
- **`src/guard/flags.ts`**: Implements project flagging (`ProjectFlag`, `GuardFlags`) based on optimization finders (`findLowWorthCandidates`, `findContextBloatCandidates`). The hot hook handler evaluates `matchFlag` against the current working directory (`cwd`) without importing heavy analysis code [src/guard/flags.ts:1-88]().
- **`src/guard/hooks.ts` & `src/guard/usage.ts`**: Handle shell hook installation and live session tracking to enforce caps.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Session Start Event"] --> B["Flag Matching & Spend Check"]
        B --> C{"Spend Cap Exceeded?"}
        C -- Yes --> D["Block Session / Warn User"]
        C -- No --> E["Allow Execution & Attach Openers"]
    end

    subgraph "Code Entity Space"
        A --> F["src/guard/hooks.ts"]
        F --> G["src/guard/flags.ts : matchFlag()"]
        G --> H["src/guard/store.ts : readFlags()"]
        F --> I["src/guard/settings.ts : checkSpendCap()"]
        I --> C
    end
```
*Sources: [src/guard/flags.ts:1-88](), [src/guard/store.ts:1-10]()*

### Flag Evaluation and Matching
Project flags are pre-computed during `guard refresh` or install sweeps. When a session starts, `matchFlag` checks if the working directory (`cwd`) falls within a flagged project path, handling cross-platform separator variations (POSIX vs Windows backslashes) [src/guard/flags.ts:56-88]().

Sources: `[src/guard/flags.ts:1-88]()`, `[src/guard/store.ts:1-10]()`, `[src/guard/settings.ts:1-20]()`

---

## 2. Yield Subsystem: Git-Commit Correlation

The Yield subsystem (`src/yield.ts`) correlates historical AI sessions with Git activity in the same repository workspace. It computes attribution records and categorizes developer investment into clear outcome buckets.

### Yield Categories and Data Structures
- **`YieldCategory`**: Sessions are classified as `'productive'`, `'reverted'`, `'abandoned'`, or `'ambiguous'` [src/yield.ts:8-16]().
- **`SessionYield` & `YieldSummary`**: Aggregate costs and session metrics per category [src/yield.ts:10-25]().
- **`normalizeRemoteUrl`**: Sanitizes git remote URLs (`git@github.com:org/repo.git`, `ssh://`, `https://`) by stripping credentials and ports while retaining a clean host-scoped identifier (`host/org/repo`) [src/yield.ts:140-190]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_S["AI Session Timeline"] --> NL_C["Git Commit Window"]
        NL_C --> NL_CAT["Productive vs Reverted Classification"]
    end

    subgraph "Code Entity Space"
        S["src/parser.ts : parseAllSessions()"] --> Y["src/yield.ts : computeAttributionRecords()"]
        Y --> R["src/yield.ts : resolveRepoIdentity()"]
        R --> G["src/yield.ts : runGit()"]
        Y --> N["src/yield.ts : normalizeRemoteUrl()"]
    end
```
*Sources: [src/yield.ts:1-189]()*

### Repository Identity Resolution
To prevent monorepo subdirectories or linked worktrees from double-counting commits, `resolveRepoIdentity` keys on the absolute `git-common-dir` rather than raw directory paths [src/yield.ts:81-122]().

Sources: `[src/yield.ts:1-189]()`, `[tests/sync-attribution.test.ts:1-164]()`

---

## 3. Spend Flow Engine

The Spend Flow engine (`src/spend-flow.ts`) calculates consumption velocity, surfacing remaining budget runway and burn-rate warnings across active pricing tiers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SF_1["Daily Burn Rate Calculation"] --> SF_2["Budget Pacing Check"]
        SF_2 --> SF_3["Cost Projection & Alerts"]
    end

    subgraph "Code Entity Space"
        SF_1 --> SP["src/spend-flow.ts : calculateSpendPacing()"]
        SP --> MC["src/models.ts : calculateCost()"]
        SP --> AG["src/usage-aggregator.ts"]
    end
```
*Sources: [src/spend-flow.ts:1-99](), [src/models.ts:1-50]()*

Sources: `[src/spend-flow.ts:1-99]()`, `[src/models.ts:1-50]()`

---

## 4. Hermes Session Ledger and Behavioral Weight

Hermes sessions have long-lived lifecycles that continue to grow after calendar days are sealed. The **Hermes Session Ledger** (`src/hermes-session-ledger.ts`) manages sidecar state to track cumulative totals without violating day-aggregation invariants.

### Key Architectural Invariants
- **Version 3 Ledger (`hermes-session-ledger.v3.json`)**: Stores per-profile and per-sessionId cursors (`HermesSessionCursor`) containing `lastSeen` tokens/cost and an array of `observations` [src/hermes-session-ledger.v3.json:28-60]().
- **Reset Handling (150 → 0 → 40)**: A token count shrink (e.g., model cache eviction or counter reset) advances `lastSeen` to zero without emitting negative observations. Subsequent growth emits a positive delta with `supplementaryAccounting: true` [src/hermes-session-ledger.ts:9-24]().
- **Behavioral Weight**: Observations separate initial lifetime metrics (index 0, weight 1) from subsequent delta snapshots (index 1+, weight 0), preventing double-counting during aggregation passes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H_SNAP["Hermes Provider SQLite Snapshot"] --> H_DELTA["Token Delta Calculation"]
        H_DELTA --> H_LEDGER["Sidecar Ledger Persistence"]
    end

    subgraph "Code Entity Space"
        H_SNAP --> HP["src/providers/hermes.ts"]
        HP --> HL["src/hermes-session-ledger.ts : recordHermesSnapshot()"]
        HL --> AP["src/hermes-session-ledger.ts : applyHermesSnapshot()"]
        AP --> JSON["hermes-session-ledger.v3.json"]
    end
```
*Sources: [src/hermes-session-ledger.ts:1-199](), [src/providers/hermes.ts:1-209]()*

Sources: `[src/hermes-session-ledger.ts:1-199]`, `[src/providers/hermes.ts:1-209]`, `[tests/hermes-session-ledger.test.ts:1-180]()`

---

# Page: MCP Server and Web Dashboard

# MCP Server and Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dash/index.html](dash/index.html)
- [dash/src/App.tsx](dash/src/App.tsx)
- [dash/src/components/ContextExplorer.tsx](dash/src/components/ContextExplorer.tsx)
- [dash/src/components/DeviceSearchModal.tsx](dash/src/components/DeviceSearchModal.tsx)
- [dash/src/components/UsageChart.tsx](dash/src/components/UsageChart.tsx)
- [dash/src/index.css](dash/src/index.css)
- [dash/src/lib/api.ts](dash/src/lib/api.ts)
- [dash/src/lib/utils.ts](dash/src/lib/utils.ts)
- [dash/src/main.tsx](dash/src/main.tsx)
- [src/granular-history.ts](src/granular-history.ts)
- [src/mcp/redact.ts](src/mcp/redact.ts)
- [src/mcp/tables.ts](src/mcp/tables.ts)
- [src/overview.ts](src/overview.ts)
- [src/session-output.ts](src/session-output.ts)
- [src/sharing/sanitize.ts](src/sharing/sanitize.ts)
- [src/web-dashboard.ts](src/web-dashboard.ts)
- [tests/billable-output-1115.test.ts](tests/billable-output-1115.test.ts)
- [tests/granular-history.test.ts](tests/granular-history.test.ts)
- [tests/mcp-redact.test.ts](tests/mcp-redact.test.ts)
- [tests/mcp-tables.test.ts](tests/mcp-tables.test.ts)
- [tests/overview.test.ts](tests/overview.test.ts)
- [tests/sharing/sanitize.test.ts](tests/sharing/sanitize.test.ts)
- [tests/usage-aggregator-billable-output.test.ts](tests/usage-aggregator-billable-output.test.ts)
- [tests/web-dashboard.test.ts](tests/web-dashboard.test.ts)

</details>



## Purpose and Scope
This section details CodeBurn's programmatic and visual integration surfaces: the Model Context Protocol (MCP) server subsystem (`codeburn mcp`) for agentic clients, and the resident web dashboard server (`codeburn web`) backed by the Vite/React Single Page Application (`dash/`). It covers markdown table generation, cryptographic redaction, HTTP request routing, caching with stale-while-revalidate semantics, and the frontend state normalization pipeline.

Sources: [src/mcp/tables.ts](), [src/mcp/redact.ts](), [src/web-dashboard.ts](), [dash/src/App.tsx]()

---

## MCP Server and Data Redaction

The MCP server exposes usage telemetry, cost breakdowns, and optimization findings as structured Markdown tables designed to be consumed directly by LLM agents via Model Context Protocol tools. To protect user privacy when sharing data with external or third-party agent environments, the subsystem strips live session structures and replaces project names with stable, cryptographic pseudonyms.

### Cryptographic Pseudonymization and Sanitization
Project names and paths are pseudonymized in `src/mcp/redact.ts` using a per-machine random salt stored in `~/.config/codeburn/.mcp-salt` [src/mcp/redact.ts:9-23]. The `pseudonym` function computes a SHA-256 hash combining the salt and the project name, returning a compact prefix (`project-XXXXXX`) [src/mcp/redact.ts:25-27]. 

When `includeNames` is `false`, `redactProjectNames` performs the following transformations:
1. Removes the `liveSessions` block entirely to prevent workspace paths and branch names from leaking [src/mcp/redact.ts:35].
2. Maps `topProjects` and `topSessions` names through `pseudonym` [src/mcp/redact.ts:42-47].
3. Strips per-project `sessionDetails` dates and model lists while preserving numeric totals [src/mcp/redact.ts:29-31, 45].
4. Clears granular session-level time series arrays from `history.timeline` [src/mcp/redact.ts:49-58].

```mermaid
graph TD
    IncomingPayload["MenubarPayloadInput"] --> RedactCheck{includeNames?}
    RedactCheck -- "false" --> StripLive["src/mcp/redact.ts: Drop liveSessions"]
    StripLive --> HashProj["src/mcp/redact.ts: pseudonym(name)"]
    HashProj --> SaltRead["~/.config/codeburn/.mcp-salt"]
    HashProj --> ClearDetails["src/mcp/redact.ts: Clear sessionDetails & timeline sessions"]
    RedactCheck -- "true" --> RetainData["Retain raw project names & session arrays"]
    ClearDetails --> FinalPayload["Redacted MenubarPayload"]
    RetainData --> FinalPayload

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/mcp/redact.ts:9-60]*, [tests/mcp-redact.test.ts:37-92]*

### Markdown Table Formatters
`src/mcp/tables.ts` formats payload data into structured markdown strings [src/mcp/tables.ts:10-15]. 
* `renderSummaryTable`: Assembles headline metrics (cost, calls, sessions, cache hit, one-shot rate, tokens), unpriced model warnings, top models, and top projects [src/mcp/tables.ts:20-37].
* `renderBreakdownTable`: Generates filtered tabular views categorized by `project`, `model`, `task`, or `provider` up to a specified limit [src/mcp/tables.ts:39-49].
* `renderSavingsTable`: Summarizes optimization findings, retry tax by model, and routing waste compared to baseline models [src/mcp/tables.ts:51-65].

```mermaid
graph TD
    PayloadInput["MenubarPayload"] --> TableRouter{BreakdownBy / Report Type}
    TableRouter -- "summary" --> SummaryFn["src/mcp/tables.ts: renderSummaryTable"]
    TableRouter -- "breakdown" --> BreakdownFn["src/mcp/tables.ts: renderBreakdownTable"]
    TableRouter -- "savings" --> SavingsFn["src/mcp/tables.ts: renderSavingsTable"]
    SummaryFn --> MdOutput["Markdown String Output"]
    BreakdownFn --> MdOutput
    SavingsFn --> MdOutput

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/mcp/tables.ts:10-65]*, [tests/mcp-tables.test.ts]()

---

## Web Dashboard Server

`src/web-dashboard.ts` implements a resident HTTP server (`runWebDashboard`) that serves the compiled Vite React frontend from `dist/dash` (or resolved via `resolveDashDir`) and exposes REST endpoints for usage payloads, device discovery, and remote sharing [src/web-dashboard.ts:1-122].

### Request Routing and Caching Architecture
The server maintains an in-memory payload cache (`localPayloadCache`) keyed by period, provider, and date filters with a TTL of `180_000` milliseconds (`LOCAL_PAYLOAD_TTL_MS`) [src/web-dashboard.ts:44, 127]. To prevent multi-second parse stalls on user interaction, it implements **stale-while-revalidate**: when a cached entry is past 75% of its TTL, it returns the cached payload immediately while asynchronously triggering `rebuildPayload` in the background [src/web-dashboard.ts:137-148].

Invalid query parameters (such as an unknown period string) are caught and handled by responding with HTTP status `400` and a JSON error payload, ensuring the long-lived server process does not crash or exit [src/web-dashboard.ts:37-40, tests/web-dashboard.test.ts:50-98].

```mermaid
graph TD
    ClientRequest["HTTP GET /api/usage?period=..."] --> ServerRoute["src/web-dashboard.ts: runWebDashboard"]
    ServerRoute --> CacheCheck{Cache hit & Age < TTL?}
    CacheCheck -- "Yes (< 75% TTL)" --> ReturnCache["Return Cached MenubarPayload"]
    CacheCheck -- "Yes (> 75% TTL)" --> ReturnCacheAsync["Return Cached + Trigger Background revalidate"]
    CacheCheck -- "No" --> RebuildCache["src/usage-aggregator.ts: buildMenubarPayloadForRange"]
    RebuildCache --> StoreCache["Update localPayloadCache"]
    StoreCache --> ReturnFresh["Return Fresh MenubarPayload"]
    ClientRequest --> BadQuery{Query Error?}
    BadQuery -- "Yes" --> ErrorResponse["HTTP 400 JSON Error (Server Survives)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/web-dashboard.ts:37-148]*, [tests/web-dashboard.test.ts:50-98]*

---

## Vite React Single Page Application (`dash/`)

The web dashboard frontend (`dash/`) is a React SPA built with Vite and TanStack Query, communicating with the local CodeBurn daemon or remote sharing nodes.

### API Client and Payload Normalization
`dash/src/lib/api.ts` defines the TypeScript interfaces for `Payload`, `Current`, `DailyEntry`, and `GranularHistory` [dash/src/lib/api.ts:1-80]. Because remote peers or older CodeBurn versions may transmit partial or differently shaped payloads, `normalizePayload` sanitizes incoming responses at the boundary, ensuring missing optional fields default safely to zero or empty arrays [dash/src/lib/api.ts:103-186].

```mermaid
graph TD
    FetchCall["dash/src/lib/api.ts: fetchUsage"] --> RawResponse["Raw JSON Payload Response"]
    RawResponse --> NormalizeFn["dash/src/lib/api.ts: normalizePayload"]
    NormalizeFn --> CheckCurrent["Ensure c.cost, c.calls, c.tokens defaults"]
    NormalizeFn --> CheckTimeline["Sanitize rawTimeline points & series"]
    NormalizeFn --> CheckWorkflow["Default or parse workflow metrics"]
    NormalizeFn --> SafePayload["Normalized Payload Consumer Ready"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [dash/src/lib/api.ts:82-186]*

### Key Frontend Components
* **`App.tsx`**: Manages top-level state, active period selection, sharing toggle status, and renders the `DeviceView`, `IndexingNotice`, and secondary panels [dash/src/App.tsx:1-160].
* **`UsageChart.tsx`**: Implements `GranularUsageChart` and `DeviceUsageChart` using Recharts [dash/src/components/UsageChart.tsx:1-104]. It computes dynamic bucket intervals via `granularBucketMinutes` [src/granular-history.ts:74-81], filters leading zero-only buckets to prevent false activity spikes [dash/src/components/UsageChart.tsx:149-156], and formats custom tooltips [dash/src/components/UsageChart.tsx:19-53].
* **`ContextExplorer.tsx`**: Provides hierarchical exploration of session context trees and token breakdown inspections [dash/src/components/ContextExplorer.tsx]().
* **`DeviceSearchModal.tsx`**: Enables searching and pairing across local and remote shared devices [dash/src/components/DeviceSearchModal.tsx]().

Sources: [dash/src/App.tsx](), [dash/src/components/UsageChart.tsx](), [src/granular-history.ts:74-81]()

---

# Page: Provider Plugin System

# Provider Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/providers/devin.png](assets/providers/devin.png)
- [docs/providers/README.md](docs/providers/README.md)
- [docs/providers/devin.md](docs/providers/devin.md)
- [mac/Sources/CodeBurnMenubar/Views/AgentTabStrip.swift](mac/Sources/CodeBurnMenubar/Views/AgentTabStrip.swift)
- [mac/Tests/CodeBurnMenubarTests/CLIDevinConfigTests.swift](mac/Tests/CodeBurnMenubarTests/CLIDevinConfigTests.swift)
- [src/model-efficiency.ts](src/model-efficiency.ts)
- [src/models.ts](src/models.ts)
- [src/providers/codebuff.ts](src/providers/codebuff.ts)
- [src/providers/devin.ts](src/providers/devin.ts)
- [src/providers/index.ts](src/providers/index.ts)
- [tests/cli-devin-model-variants.test.ts](tests/cli-devin-model-variants.test.ts)
- [tests/model-efficiency.test.ts](tests/model-efficiency.test.ts)
- [tests/models.test.ts](tests/models.test.ts)
- [tests/provider-probe-roots-tier2.test.ts](tests/provider-probe-roots-tier2.test.ts)
- [tests/provider-registry.test.ts](tests/provider-registry.test.ts)
- [tests/providers/codebuff.test.ts](tests/providers/codebuff.test.ts)
- [tests/providers/devin.test.ts](tests/providers/devin.test.ts)

</details>



CodeBurn utilizes a modular **Provider Plugin System** to ingest session data from various AI coding tools. Because each tool (e.g., Claude Code, Cursor, GitHub Copilot) stores its history in different formats—ranging from JSONL logs to SQLite databases—the system abstracts these differences behind a unified `Provider` interface [src/providers/types.ts:32-39]().

## The Provider Interface

Every supported AI tool is implemented as a `Provider` object defined in `src/providers/types.ts`. This interface ensures that the core aggregation engine can interact with disparate data sources using a consistent set of methods for discovery and parsing.

| Property / Method | Description |
|:---|:---|
| `name` | Internal unique identifier (e.g., `claude`, `cursor`) [src/providers/types.ts:33](). |
| `discoverSessions()` | Scans the local filesystem for session files or database entries [src/providers/types.ts:37](). |
| `createSessionParser()` | Returns a `SessionParser` capable of yielding `ParsedProviderCall` objects [src/providers/types.ts:38](). |
| `modelDisplayName()` | Normalizes raw model strings into human-readable versions (e.g., `gpt-4o` → `GPT-4o`) [src/providers/types.ts:35](). |
| `toolDisplayName()` | Maps provider-specific tool names to canonical CodeBurn names (e.g., `exec_command` → `Bash`) [src/providers/types.ts:36](). |

**Diagram: Ingestion Pipeline Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["~/.claude/projects/*.jsonl"]
        A2["state.vscdb (SQLite)"]
        A3["~/.gemini/antigravity/conversations/*.pb"]
    end

    subgraph "CodeEntitySpace"
        B1["claude (src/providers/claude.ts)"]
        B2["cursor (src/providers/cursor.ts)"]
        B3["antigravity (src/providers/antigravity.ts)"]
        
        REG["getAllProviders (src/providers/index.ts)"]
        DISC["discoverAllSessions (src/providers/index.ts)"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3

    B1 & B2 & B3 --> REG
    REG --> DISC
    
    DISC -->|Yields| PSC["ParsedProviderCall (src/providers/types.ts)"]
    
    style PSC stroke-width:2px
```
Sources: [src/providers/types.ts:11-39](), [src/providers/index.ts:1-224]()

## Provider Registry and Lazy Loading

To maintain a fast startup time and handle optional dependencies (such as native database bindings), CodeBurn uses a registry in `src/providers/index.ts` that distinguishes between core synchronously loaded providers and lazy-loaded providers [src/providers/index.ts:1-224]().

* **Core Providers**: Synchronously imported and always available, including `claude`, `codex`, `copilot`, `gemini`, `hermes`, `kiloCode`, `kiro`, `pi`, `qwen`, and `rooCode` [src/providers/index.ts:1-30]().
* **Lazy-Loaded Providers**: Loaded asynchronously on demand or during full discovery passes, including `antigravity`, `cursor`, `opencode`, `cursor-agent`, `warp`, `forge`, `goose`, `crush`, `vercel-gateway`, `zcode`, and `zed` [src/providers/index.ts:37-200]().

Discovery execution is protected by `safeDiscoverSessions` [tests/provider-registry.test.ts:132-144](), which isolates parsing errors or missing filesystem handles per provider so that a single corrupted log file does not crash the entire telemetry ingestion pipeline.

Sources: [src/providers/index.ts:1-224](), [tests/provider-registry.test.ts:1-144]()

## Normalization Logic

Providers are responsible for translating vendor-specific identifiers into canonical representations. For example, raw tool executions and model strings are normalized via `toolDisplayName()` and `modelDisplayName()` [src/providers/types.ts:34-36]().

**Diagram: Normalization Logic Mapping**
```mermaid
graph LR
    subgraph "RawProviderData"
        R1["exec_command (Codex)"]
        R2["bash (OpenCode)"]
        R3["claude-opus-4-6-20260205"]
    end

    subgraph "CodeEntitySpace"
        T1["toolDisplayName (src/providers/types.ts)"]
        M1["modelDisplayName (src/providers/types.ts)"]
    end

    R1 --> T1 --> OUT1["Bash"]
    R2 --> T1 --> OUT1
    R3 --> M1 --> OUT2["Opus 4.6"]
```
Sources: [src/providers/types.ts:32-39](), [tests/provider-registry.test.ts:1-122]()

## Provider Catalog and Documentation

Detailed integration specifications, storage layouts, caching behaviors, and known edge cases for individual providers are cataloged in `docs/providers/README.md` [docs/providers/README.md:1-59](). 

For deep technical dives into specific provider architectures, see the child pages:

* **[Claude and Codex Providers](#4.1)** — Claude JSONL discovery/config directories, Codex rollout parsing, codex-cache incremental resume, codex-throughput active duration, and launcher homes.
* **[SQLite-Backed Providers (Cursor, OpenCode, Kiro, Cline family)](#4.2)** — sqlite.ts driver shim, cursor/cursor-agent + cursor-cache, opencode, kiro, vscode-cline-parser, kilo-code, roo-code, and warp.
* **[Other Providers (Copilot, Gemini, Antigravity, Grok, Zed, and more)](#4.3)** — Copilot OTEL, Gemini, Antigravity + statusline, Pi/OMP, Hermes, Goose, Qwen, Droid, Devin, Codebuff, Zed, Vercel Gateway, Kimi/KimiCode, DSH, Mistral Vibe, Lingtai, and Crush.
* **[Provider Quota and Subscription Clients](#4.4)** — src/quota/: types, registry, per-provider clients (codex, claude, cursor, grok, zai, clinepass, antigravity), credential security, and token refresh logic.

Sources: [docs/providers/README.md:1-78]()

---

# Page: Claude and Codex Providers

# Claude and Codex Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codex-cache.ts](src/codex-cache.ts)
- [src/codex-throughput.ts](src/codex-throughput.ts)
- [src/launcher-homes.ts](src/launcher-homes.ts)
- [src/model-breakdown.ts](src/model-breakdown.ts)
- [src/providers/claude.ts](src/providers/claude.ts)
- [src/providers/codex.ts](src/providers/codex.ts)
- [tests/cache-directory-switch.test.ts](tests/cache-directory-switch.test.ts)
- [tests/cli-codex-tps.test.ts](tests/cli-codex-tps.test.ts)
- [tests/codex-throughput.test.ts](tests/codex-throughput.test.ts)
- [tests/launcher-homes.test.ts](tests/launcher-homes.test.ts)
- [tests/providers/claude-config-dirs.test.ts](tests/providers/claude-config-dirs.test.ts)
- [tests/providers/codex-resume.test.ts](tests/providers/codex-resume.test.ts)
- [tests/providers/codex.test.ts](tests/providers/codex.test.ts)

</details>



## Purpose and Scope
This page details the provider plugin implementations for **Claude** and **Codex** within CodeBurn. It covers Claude configuration directory discovery (`CLAUDE_CONFIG_DIRS`, desktop agent directories) and the complete Codex ingestion lifecycle, including rollout JSONL parsing, sharded incremental resume caching (`src/codex-cache.ts`), throughput computation with active duration clipping (`src/codex-throughput.ts`), and launcher home boundary management (`src/launcher-homes.ts`).

---

## 1. Claude Provider and Config Discovery

The Claude provider discovers and parses session logs generated by the Claude Desktop application, Claude Code, and associated local agent modes. 

### Configuration Directories and Precedence
Claude session discovery resolves search paths through `getClaudeConfigDirs()`, evaluating configuration sources in strict priority order [src/providers/claude.ts:70-95]():
1. **`CLAUDE_CONFIG_DIRS`**: A `path.delimiter`-separated list of directories (`:` on POSIX, `;` on Windows) [src/providers/claude.ts:71-79]().
2. **`CLAUDE_CONFIG_DIR`**: A single override directory [src/providers/claude.ts:80-81]().
3. **CodeBurn Config File**: The `claudeConfigDirs` array in `~/.config/codeburn/config.json`, utilized by GUI surfaces (such as the macOS menubar app) to aggregate multi-account paths without relying on shell environment inheritance [src/providers/claude.ts:83-92]().
4. **Default Home**: `~/.claude` [src/providers/claude.ts:94]().

Desktop local agent mode sessions are discovered via `getDesktopSessionsDirs()`, which inspects platform-specific application support directories and MSIX package containers on Windows [src/providers/claude.ts:115-180]().

### Claude Discovery Data Flow
The following diagram illustrates how the Claude provider maps filesystem directories to `ClaudeConfigSource` structures.

Title: "Claude Config and Session Discovery Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        A["~/.claude/projects/"]
        B["CLAUDE_CONFIG_DIRS"]
        C["Library/Application Support/Claude/local-agent-mode-sessions"]
    end

    subgraph "Code Entity Space (src/providers/claude.ts)"
        D["getClaudeConfigDirs()"]
        E["discoverClaudeConfigSources()"]
        F["getDesktopSessionsDirs()"]
        G["ClaudeConfigSource Object"]
    end

    A --> D
    B --> D
    C --> F
    D --> E
    E --> G
    F --> G
```
Sources: [src/providers/claude.ts:70-104](), [src/providers/claude.ts:115-180]()

---

## 2. Codex Rollout Parsing

Codex sessions are recorded as append-only JSONL rollout streams (`rollout-*.jsonl`) within `~/.codex/sessions/YYYY/MM/DD/` or `~/.codex/archived_sessions/`.

### Tool Mapping and Normalization
The Codex provider maps native tool identifiers to canonical CodeBurn tool names using `toolNameMap` [src/providers/codex.ts:35-48]():
* `exec_command` / `exec` $\rightarrow$ `Bash` [src/providers/codex.ts:36-39]()
* `read_file` $\rightarrow$ `Read` [src/providers/codex.ts:40]()
* `write_file` / `apply_diff` / `apply_patch` $\rightarrow$ `Edit` [src/providers/codex.ts:41-43]()
* `spawn_agent` / `close_agent` / `wait_agent` $\rightarrow$ `Agent` [src/providers/codex.ts:44-46]()
* `read_dir` $\rightarrow$ `Glob` [src/providers/codex.ts:47]()

### Shell Wrappers, MCP CLI Calls, and Skills
* **Shell Flattening**: `shellCommandText()` normalizes command payloads whether stored as a string, an argv array (`["/bin/zsh", "-lc", "..."]`), or an `exec` custom tool invocation [src/providers/codex.ts:105-109]().
* **MCP CLI Wrapper Attribution**: `mcpToolFromShellCommand()` detects `mcp-cli [options] call <server> <tool>` patterns in shell commands, attributing them to `mcp__<server>__<tool>` to surface MCP usage embedded inside bash executions [#478] [src/providers/codex.ts:70-78]().
* **Skill Extraction**: `skillFromShellCommand()` parses file read commands targeting `<name>/SKILL.md` (via `cat`, `sed`, `head`, etc.) to attribute skill loading into the cross-provider skills breakdown [#478, #588] [src/providers/codex.ts:93-98]().
* **Diff Line Counts**: `countUnifiedDiffLoc()` computes added and removed lines from `patch_apply_end` unified diffs without persisting raw diff text [src/providers/codex.ts:115-124]().

Sources: [src/providers/codex.ts:35-124]()

---

## 3. Codex Cache and Incremental Resume

Because active Codex rollouts grow rapidly, re-parsing large files from byte zero creates severe performance bottlenecks. `src/codex-cache.ts` implements a sharded, incremental resume cache.

### Cache Versioning and Hit Structures
The cache schema version is defined by `CODEX_CACHE_VERSION` [src/codex-cache.ts:46](). Cache hits are categorized into exact fingerprint matches and incremental resume points [src/codex-cache.ts:72-74]():

```ts
export type CodexCacheHit =
  | { kind: 'exact'; calls: ParsedProviderCall[] }
  | { kind: 'resume'; calls: ParsedProviderCall[]; offset: number; state: unknown; callCount: number }
```
* **File Fingerprinting**: `fingerprintFile()` tracks `dev`, `ino`, `mtimeMs`, and `sizeBytes` [src/codex-cache.ts:52]() to determine if a rollout file has been appended to or modified.
* **Incremental Resume**: When a rollout file grows, the parser restarts scanning from `resumeOffset` using cached `resumeState`, avoiding a full re-read [src/codex-cache.ts:63-66]().
* **Transaction Isolation**: `withCodexCacheDirectory()` binds cache reads and writes to a thread/async-local context, preventing cross-test or cross-process cache pollution [src/codex-cache.ts:91-93]().

Sources: [src/codex-cache.ts:1-96]()

---

## 4. Codex Throughput and Active Duration

`src/codex-throughput.ts` estimates generated token velocity and active work intervals from Codex rollout checkpoints.

### Active Duration and Tool Interval Clipping
Codex rollouts record checkpoints via `token_count` and tool execution intervals [src/codex-throughput.ts:31-43](). 
* **Reasoning Token Subsets**: Reasoning tokens (`reasoning_output_tokens`) are a subset of `output_tokens` rather than an additive bucket. Throughput calculations use output tokens exclusively to prevent double-counting [#1075, #1079] [tests/providers/codex.test.ts:126]().
* **Tool Interval Clipping**: `mergeToolIntervals()` clips tool execution intervals to the enclosing task boundary (`[taskStartedAt, taskStartedAt + durationMs]`), merges overlapping intervals, and bounds the sum against the task duration [src/codex-throughput.ts:115-129]().

### Codex Processing Flow
The following diagram demonstrates the data flow from raw Codex JSONL streams through caching and throughput calculation.

Title: "Codex Rollout Parsing, Caching, and Throughput Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (JSONL Stream)"
        A["rollout-sess-1.jsonl"]
    end

    subgraph "Code Entity Space (src/providers/codex.ts & src/codex-throughput.ts)"
        B["rolloutFileSessionId()"]
        C["createCodexProvider()"]
        D["codex-cache.ts: withCodexCacheDirectory()"]
        E["codex-throughput.ts: readCodexThroughput()"]
        F["mergeToolIntervals()"]
        G["ParsedProviderCall Array"]
    end

    A --> B
    A --> C
    C --> D
    D --> E
    E --> F
    E --> G
```
Sources: [src/providers/codex.ts:1-16](), [src/codex-cache.ts:91-93](), [src/codex-throughput.ts:115-129]()

Sources: [src/codex-throughput.ts:1-129](), [tests/codex-throughput.test.ts:1-56]()

---

## 5. Launcher Homes and Heuristics

`src/launcher-homes.ts` manages secondary launcher directories (such as `.buzz` or third-party wrappers) that bundle or delegate to Codex sessions [src/launcher-homes.ts:119-152]().

### Key Functions and Guards
* **`sameCodexHome(a, b)`**: Resolves realpaths to verify if two Codex configuration roots point to the exact same physical directory [src/launcher-homes.ts:21-23]().
* **`isNestedLauncherCodexHome()`**: Identifies when a Codex home is nested under a launcher root (e.g., `~/.buzz/.codex`) while a primary standalone home (`~/.codex`) exists, enabling overlap-only deduplication [src/launcher-homes.ts:29-42]().
* **`rolloutFileSessionId(filePath)`**: Reads the first line of a rollout file up to a 1 MiB buffer cap (`FIRST_LINE_READ_CAP`) to extract `payload.session_id` without parsing the entire file [src/launcher-homes.ts:46-74]().
* **`listRolloutSessionIds(codexDir)`**: Builds a unique set of session IDs across active and archived rollout trees to prevent cross-home duplicate billing [src/launcher-homes.ts:110-117]().
* **`collectLauncherNotes(home)`**: Emits diagnostic notes for wrapper surfaces like `buzz` or `grok-bot` [src/launcher-homes.ts:130-152]().

Sources: [src/launcher-homes.ts:1-152]()

---

# Page: SQLite-Backed Providers (Cursor, OpenCode, Kiro, Cline family)

# SQLite-Backed Providers (Cursor, OpenCode, Kiro, Cline family)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/providers/cline.svg](assets/providers/cline.svg)
- [docs/providers/cline.md](docs/providers/cline.md)
- [docs/providers/kilo-code.md](docs/providers/kilo-code.md)
- [docs/providers/kiro.md](docs/providers/kiro.md)
- [docs/providers/opencode.md](docs/providers/opencode.md)
- [docs/providers/roo-code.md](docs/providers/roo-code.md)
- [docs/providers/vscode-cline-parser.md](docs/providers/vscode-cline-parser.md)
- [src/content-utils.ts](src/content-utils.ts)
- [src/cursor-cache.ts](src/cursor-cache.ts)
- [src/providers/cline.ts](src/providers/cline.ts)
- [src/providers/cursor-agent.ts](src/providers/cursor-agent.ts)
- [src/providers/cursor.ts](src/providers/cursor.ts)
- [src/providers/kilo-code.ts](src/providers/kilo-code.ts)
- [src/providers/kimi.ts](src/providers/kimi.ts)
- [src/providers/kiro.ts](src/providers/kiro.ts)
- [src/providers/opencode-file-parser.ts](src/providers/opencode-file-parser.ts)
- [src/providers/opencode.ts](src/providers/opencode.ts)
- [src/providers/roo-code.ts](src/providers/roo-code.ts)
- [src/providers/session-message.ts](src/providers/session-message.ts)
- [src/providers/sqlite-session-parser.ts](src/providers/sqlite-session-parser.ts)
- [src/providers/vscode-cline-parser.ts](src/providers/vscode-cline-parser.ts)
- [src/providers/warp.ts](src/providers/warp.ts)
- [src/sqlite.ts](src/sqlite.ts)
- [tests/blob-to-text.test.ts](tests/blob-to-text.test.ts)
- [tests/cache-persistence-coldstart.test.ts](tests/cache-persistence-coldstart.test.ts)
- [tests/fixtures/cursor-agent/workspace-less/projects/agent-transcripts/1031d227-0c67-4e17-8954-0b6e2b3322f0/1031d227-0c67-4e17-8954-0b6e2b3322f0.jsonl](tests/fixtures/cursor-agent/workspace-less/projects/agent-transcripts/1031d227-0c67-4e17-8954-0b6e2b3322f0/1031d227-0c67-4e17-8954-0b6e2b3322f0.jsonl)
- [tests/fixtures/session-cache-io.ts](tests/fixtures/session-cache-io.ts)
- [tests/flat-slice.test.ts](tests/flat-slice.test.ts)
- [tests/hydration-interrupt-convergence.test.ts](tests/hydration-interrupt-convergence.test.ts)
- [tests/kiro-cache-invalidation.test.ts](tests/kiro-cache-invalidation.test.ts)
- [tests/kiro-projectpath.test.ts](tests/kiro-projectpath.test.ts)
- [tests/parser-antigravity-timestamp.test.ts](tests/parser-antigravity-timestamp.test.ts)
- [tests/providers/cline.test.ts](tests/providers/cline.test.ts)
- [tests/providers/cursor-agent.test.ts](tests/providers/cursor-agent.test.ts)
- [tests/providers/cursor.test.ts](tests/providers/cursor.test.ts)
- [tests/providers/kiro.test.ts](tests/providers/kiro.test.ts)
- [tests/providers/opencode-file.test.ts](tests/providers/opencode-file.test.ts)
- [tests/providers/opencode.test.ts](tests/providers/opencode.test.ts)
- [tests/providers/vscode-cline-parser.test.ts](tests/providers/vscode-cline-parser.test.ts)
- [tests/sqlite-readonly-parent.test.ts](tests/sqlite-readonly-parent.test.ts)

</details>



This page covers the technical implementation of CodeBurn's SQLite-backed and local state-derived providers. These providers extract AI coding assistant usage, conversation trees, and tool invocations from local application stores, SQLite databases, and structured JSON/JSONL state directories.

---

## 1. SQLite Driver Shim (`sqlite.ts`)

CodeBurn interfaces with local SQLite databases (such as Cursor's `state.vscdb` and OpenCode's `opencode.db`) using a thin read-only wrapper around Node.js's built-in `node:sqlite` module [src/sqlite.ts:9-13](). This removes external native bindings like `better-sqlite3`, avoiding prebuild compilation dependencies.

### Key Implementation Details
- **`SqliteDatabase` Interface:** Provides a lightweight query abstraction supporting parameter binding and safe connection closing [src/sqlite.ts:18-21]().
- **Blob-to-Text Decoding (`blobToText`):** Cursor and OpenCode chat blobs frequently contain invalid UTF-8 byte sequences from truncated multi-byte characters. Selecting columns as blobs (`CAST(... AS BLOB)`) and decoding via `TextDecoder` with replacement characters prevents V8 process crashes [src/sqlite.ts:37-47]().
- **Experimental Warning Suppression:** Intercepts Node's `process.emit` channel during driver loading to suppress experimental warnings regarding `node:sqlite` on Node 22/23 [src/sqlite.ts:53-83]().
- **Error Classifiers:** Dedicated detectors identify `SQLITE_BUSY`, `SQLITE_LOCKED`, and read-only directory/sidecar errors to handle database contention gracefully without corrupting local caches [src/sqlite.ts:109-154]().

```mermaid
graph TD
    subgraph "Node.js Environment"
        P["process.emit()"]
        NS["node:sqlite (DatabaseSync)"]
    end

    subgraph "Code Entity Space (src/sqlite.ts)"
        LD["loadDriver()"]
        BC["blobToText()"]
        BE["isSqliteBusyError()"]
        RE["isSqliteReadonlyError()"]
    end

    P -->|Intercepts warning| LD
    LD -->|Loads| NS
    NS -->|Uint8Array BLOB| BC
    NS -->|Query exceptions| BE
    NS -->|Query exceptions| RE
```
Sources: [src/sqlite.ts:1-164]()

---

## 2. Cursor and Cursor Agent Providers

The Cursor integration comprises two primary providers: the core `cursor` provider for integrated chat/composer history stored in SQLite [src/providers/cursor.ts:1-186](), and the `cursor-agent` provider for long-running agentic text/JSONL transcripts [src/providers/cursor-agent.ts:1-199]().

### Cursor Chat and Composer State (`cursor.ts`)
- **Database Location:** Reads from global storage `state.vscdb` across platforms (macOS, Windows, Linux) [src/providers/cursor.ts:87-95]().
- **Workspace Mapping:** Resolves per-conversation project attribution by inspecting sibling `workspaceStorage/` directories, parsing `workspace.json` for folder URIs, and extracting composer IDs from `state.vscdb` item tables [src/providers/cursor.ts:97-158]().
- **Time Floor:** Enforces a lookback window capped at 6 months to match the CLI "all" period constraint [src/providers/cursor.ts:23-35]().

### Cursor Agent Transcripts (`cursor-agent.ts`)
- Scans `~/.cursor/projects/*/agent-transcripts/` for legacy `.txt` files and newer UUID-scoped `.jsonl` transcript bundles [src/providers/cursor-agent.ts:70-199]().
- Normalizes markers (`user:`, `A:`, `<user_query>`, `[Tool call]`) into structured turns with token estimates [src/providers/cursor-agent.ts:38-114]().

### Caching Layer (`cursor-cache.ts`)
To avoid expensive SQLite table scans and JSON deserialization on every CLI invocation, parsed results are cached persistently [src/cursor-cache.ts:1-135]().
- **Fingerprinting:** Validates cached results against the SQLite database file size and `mtimeMs` [src/cursor-cache.ts:44-52]().
- **Atomic Writes:** Writes to randomized temp files within CodeBurn's cache directory before performing an atomic `rename()` operation [src/cursor-cache.ts:111-135]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input Text"]
        B["Code Blocks & Prompts"]
    end

    subgraph "SQLite Data Space (state.vscdb)"
        DB[("cursorDiskKV Table")]
        WS["workspaceStorage/*/state.vscdb"]
    end

    subgraph "Code Entity Space (src/providers/cursor.ts)"
        CM["loadWorkspaceMap()"]
        PB["parseBubbles()"]
        RC["readCachedResults()"]
        WC["writeCachedResults()"]
    end

    WS --> CM
    DB --> RC
    RC -->|Cache Miss| PB
    CM --> PB
    PB --> WC
    WC --> Final["ParsedProviderCall[]"]
    A -.-> Final
    B -.-> Final
```
Sources: [src/providers/cursor.ts:1-186](), [src/providers/cursor-agent.ts:1-199](), [src/cursor-cache.ts:1-135]()

---

## 3. OpenCode Provider (`opencode.ts`)

OpenCode (`src/providers/opencode.ts`) supports dual-storage ingestion, merging legacy file-based JSON session histories with newer SQLite-backed session DBs (`opencode*.db`) [src/providers/opencode.ts:1-103]().

### Key Mechanics
- **Discovery:** Combines `discoverOpenCodeFileSessions()` with `discoverSqliteSessions()` [src/providers/opencode.ts:88-91](). Supports custom data directories and filename prefixes via environment variables (`OPENCODE_DATA_DIR`, `OPENCODE_DB_PREFIX`) [src/providers/opencode.ts:24-56]().
- **Session Hierarchy:** Discovers root sessions (`parent_id IS NULL`) and recursively walks unarchived subtrees so nested agent tool calls aggregate correctly into the parent session [docs/providers/opencode.md:44-47]().
- **Tool Normalization:** Maps external MCP tool identifiers (e.g., `clickup_clickup_get_task`) to canonical `mcp__<server>__<tool>` representations [docs/providers/opencode.md:53-56]().

Sources: [src/providers/opencode.ts:1-103](), [docs/providers/opencode.md:1-62]()

---

## 4. Kiro Provider (`kiro.ts`)

Kiro IDE chat history (`src/providers/kiro.ts`) extracts usage from VS Code-style global storage directories, CLI JSONL logs, and IDE v2 self-contained event directories [docs/providers/kiro.md:1-68]().

### Storage Formats and Pricing
- **IDE v2 Store (`sess_<id>/`):** Parses `session.json` metadata and append-only `messages.jsonl` event logs [docs/providers/kiro.md:40]().
- **Credit-Based Metering:** Kiro bills in credits ($20/mo for 1,000; overage at $0.04/credit). The provider maps real credit usage to USD via `USD_PER_KIRO_CREDIT = 0.04`, avoiding token undercounting while preserving accurate dollar costs [src/providers/kiro.ts:14-18](), [docs/providers/kiro.md:60]().
- **Cost Freeze:** Kiro's credit-based cost is allowlisted to bypass downstream token re-pricing in the session cache, preserving exact billing figures [docs/providers/kiro.md:61]().

Sources: [src/providers/kiro.ts:1-205](), [docs/providers/kiro.md:1-68]()

---

## 5. Cline Family and Warp Providers

The Cline ecosystem and Warp terminal integrations share robust parsers for analyzing structured task records, JSONL event transcripts, and markdown audit logs [src/providers/vscode-cline-parser.ts]().

### Sub-Providers
- **Cline (`cline.ts`) & Roo Code (`roo-code.ts`) & Kilo Code (`kilo-code.ts`):** All leverage `vscode-cline-parser.ts` to scan VS Code globalStorage extension directories (`saoudrizwan.claude-dev`, `rooveterinaryinc.roo-cline`, etc.) for task histories, extracting prompt text, token counts, and tool executions.
- **Warp (`warp.ts`):** Parses local Warp AI terminal assistant conversation logs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TP["Terminal Prompts"]
        TR["Task Transcripts"]
    end

    subgraph "File System Space"
        FS["globalStorage/*/tasks/*/history.json"]
        JL["Warp JSONL Logs"]
    end

    subgraph "Code Entity Space (src/providers/)"
        CP["vscode-cline-parser.ts"]
        CL["cline.ts / roo-code.ts"]
        WP["warp.ts"]
    end

    FS --> CP
    JL --> WP
    CP --> CL
    CL --> Final["ParsedProviderCall[]"]
    WP --> Final
    TP -.-> Final
    TR -.-> Final
```
Sources: [src/providers/vscode-cline-parser.ts](), [src/providers/cline.ts](), [src/providers/roo-code.ts](), [src/providers/kilo-code.ts](), [src/providers/warp.ts]()

---

# Page: Other Providers (Copilot, Gemini, Antigravity, Grok, Zed, and more)

# Other Providers (Copilot, Gemini, Antigravity, Grok, Zed, and more)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/providers/mistral-vibe.svg](assets/providers/mistral-vibe.svg)
- [docs/design/perf-cache-fix.md](docs/design/perf-cache-fix.md)
- [docs/providers/antigravity.md](docs/providers/antigravity.md)
- [docs/providers/cline-cli.md](docs/providers/cline-cli.md)
- [docs/providers/codex.md](docs/providers/codex.md)
- [docs/providers/copilot.md](docs/providers/copilot.md)
- [docs/providers/cursor.md](docs/providers/cursor.md)
- [docs/providers/grok.md](docs/providers/grok.md)
- [docs/providers/kimicode.md](docs/providers/kimicode.md)
- [docs/providers/mistral-vibe.md](docs/providers/mistral-vibe.md)
- [docs/providers/pi.md](docs/providers/pi.md)
- [src/antigravity-statusline.ts](src/antigravity-statusline.ts)
- [src/bash-utils.ts](src/bash-utils.ts)
- [src/classifier.ts](src/classifier.ts)
- [src/persistent-codeburn.ts](src/persistent-codeburn.ts)
- [src/providers/antigravity.ts](src/providers/antigravity.ts)
- [src/providers/cline-cli.ts](src/providers/cline-cli.ts)
- [src/providers/codewhale.ts](src/providers/codewhale.ts)
- [src/providers/copilot.ts](src/providers/copilot.ts)
- [src/providers/crush.ts](src/providers/crush.ts)
- [src/providers/droid.ts](src/providers/droid.ts)
- [src/providers/gemini.ts](src/providers/gemini.ts)
- [src/providers/goose.ts](src/providers/goose.ts)
- [src/providers/grok.ts](src/providers/grok.ts)
- [src/providers/kimicode.ts](src/providers/kimicode.ts)
- [src/providers/lingtai-tui.ts](src/providers/lingtai-tui.ts)
- [src/providers/mistral-vibe.ts](src/providers/mistral-vibe.ts)
- [src/providers/pi.ts](src/providers/pi.ts)
- [src/providers/qwen.ts](src/providers/qwen.ts)
- [src/providers/vercel-gateway.ts](src/providers/vercel-gateway.ts)
- [src/providers/zed.ts](src/providers/zed.ts)
- [tests/antigravity-statusline.test.ts](tests/antigravity-statusline.test.ts)
- [tests/bash-commands.test.ts](tests/bash-commands.test.ts)
- [tests/classifier.test.ts](tests/classifier.test.ts)
- [tests/codex-cache-invalidation.test.ts](tests/codex-cache-invalidation.test.ts)
- [tests/fixtures/antigravity-cli-current/brain/fixture-current-cli/.system_generated/logs/transcript.jsonl](tests/fixtures/antigravity-cli-current/brain/fixture-current-cli/.system_generated/logs/transcript.jsonl)
- [tests/fixtures/antigravity-cli-current/gen-metadata.json](tests/fixtures/antigravity-cli-current/gen-metadata.json)
- [tests/grok-parser-pipeline.test.ts](tests/grok-parser-pipeline.test.ts)
- [tests/menubar-savings.test.ts](tests/menubar-savings.test.ts)
- [tests/otel-cache-aggregation.test.ts](tests/otel-cache-aggregation.test.ts)
- [tests/parser-gemini-cache.test.ts](tests/parser-gemini-cache.test.ts)
- [tests/parser-lineage-capture.test.ts](tests/parser-lineage-capture.test.ts)
- [tests/parser.test.ts](tests/parser.test.ts)
- [tests/provider-turn-grouping.test.ts](tests/provider-turn-grouping.test.ts)
- [tests/providers/antigravity.test.ts](tests/providers/antigravity.test.ts)
- [tests/providers/cline-cli.test.ts](tests/providers/cline-cli.test.ts)
- [tests/providers/copilot.test.ts](tests/providers/copilot.test.ts)
- [tests/providers/gemini.test.ts](tests/providers/gemini.test.ts)
- [tests/providers/grok.test.ts](tests/providers/grok.test.ts)
- [tests/providers/kimicode.test.ts](tests/providers/kimicode.test.ts)
- [tests/providers/lingtai-tui.test.ts](tests/providers/lingtai-tui.test.ts)
- [tests/providers/mistral-vibe.test.ts](tests/providers/mistral-vibe.test.ts)
- [tests/providers/omp.test.ts](tests/providers/omp.test.ts)
- [tests/providers/pi.test.ts](tests/providers/pi.test.ts)
- [tests/providers/vercel-gateway.test.ts](tests/providers/vercel-gateway.test.ts)
- [tests/providers/zed.test.ts](tests/providers/zed.test.ts)

</details>



This page details the implementation of secondary and specialized provider plugins within CodeBurn's provider registry (`src/providers/`). These modules ingest session histories, telemetry traces, and local state from alternative AI coding tools and mainstream extension environments (Copilot, Gemini, Antigravity, Pi/OMP, Grok, Zed, Vercel Gateway, Kimi/KimiCode, Droid, Devin, Codebuff, Hermes, Goose, Qwen, DSH, Mistral Vibe, Lingtai, and Crush).

---

## Purpose and Scope

CodeBurn's provider architecture uses the `Provider` interface (`src/providers/types.ts`) to isolate provider-specific file paths, schema parsers, and cost-calculation hooks. While Claude and Cursor represent primary high-frequency workflows, secondary providers handle specialized CLI tools, IDE extensions, and API gateways by reading local JSONL journals, SQLite databases, and structured metadata.

---

## 1. Advanced Providers: Copilot, Gemini, Antigravity, and Pi/OMP

### Copilot OTel and Session Store Integration
The Copilot provider (`src/providers/copilot.ts`) ingests multiple sources ranging from legacy session-state JSONL logs to OpenTelemetry SQLite stores and VS Code workspace journals [tests/providers/copilot.test.ts:1-23]().

*   **OpenTelemetry SQLite Store**: When `github.copilot.chat.otel.enabled` and `github.copilot.chat.otel.dbSpanExporter.enabled` are active, the parser reads per-LLM-call token breakdowns from `agent-traces.db` located in VS Code's global storage directory [src/providers/copilot.ts:17-36](). This resolves underreporting issues by capturing input, cache-read, and cache-creation tokens that are omitted by legacy session-state files [src/providers/copilot.ts:5-15]().
*   **Session Store DB (`session-store.db`)**: Records one `assistant_usage_events` row per API request [docs/providers/copilot.md:52-56](). The parser reconciles these cumulative rollups against per-turn output messages from `events.jsonl` [docs/providers/copilot.md:56-61]().
*   **Durable Sources**: Marked as `durableSources`, allowing OTel-derived cache entries to persist across database pruning cycles [docs/providers/copilot.md:42-45]().

```mermaid
graph TD
    subgraph "Natural Language Space: Copilot Ingestion Sources"
        CP1["VS Code OTel agent-traces.db"]
        CP2["CLI session-store.db"]
        CP3["Legacy JSONL events.jsonl"]
    end

    subgraph "Code Entity Space: src/providers/copilot.ts"
        PC["createCopilotProvider()"]
        SP["createSessionParser()"]
        DB["node:sqlite DatabaseSync"]
        RES["ParsedProviderCall[]"]
    end

    CP1 -->|Query spans| DB
    CP2 -->|Query assistant_usage_events| DB
    CP3 -->|ReadSessionLines| SP
    DB --> PC
    PC --> SP
    SP -->|Yields| RES
end
```
**Sources:** [src/providers/copilot.ts:11-50](), [docs/providers/copilot.md:9-25](), [tests/providers/copilot.test.ts:9-23]()

### Gemini and Antigravity Providers
*   **Gemini (`src/providers/gemini.ts`)**: Ingests `.json` and `.jsonl` session files from `~/.gemini/tmp` [src/providers/gemini.ts:186-204](). The parser subtracts `cached` tokens from total `input` to prevent double-charging [src/providers/gemini.ts:113-115](), and folds `thoughts` (reasoning tokens) into output pricing calculations [src/providers/gemini.ts:123-125]().
*   **Antigravity (`src/providers/antigravity.ts`)**: Discovers conversation files across multiple roots under `~/.gemini/antigravity`, `antigravity-cli`, and `antigravity-ide` [src/providers/antigravity.ts:22-50](). It pairs protocol buffers (`.pb`) and SQLite databases (`.db`) with a companion statusline event cache (`antigravity-statusline.jsonl`) to track active session metrics [src/providers/antigravity.ts:28-44](), [src/providers/antigravity.ts:209-211]().

**Sources:** [src/providers/gemini.ts:113-125](), [src/providers/antigravity.ts:22-50](), [src/providers/antigravity.ts:209-211]()

### Pi and Oh My Pi (OMP)
The Pi and OMP provider (`src/providers/pi.ts`) scans `~/.pi/agent/sessions` and `~/.omp/agent/sessions` [src/providers/pi.ts:93-99]().
*   **Header Scanning**: Uses `readSessionEntry` to scan a bounded number of leading lines (`MAX_HEADER_LINES_SCANNED = 20`) to extract session metadata and title blocks without reading massive transcripts into memory [src/providers/pi.ts:108-125]().
*   **Skill Load Normalization**: Normalizes native file reads pointing to `SKILL.md` paths or `skill://` URIs into distinct skill calls (`skillLoadName`), ensuring the skills reporting dimension remains populated [src/providers/pi.ts:46-65]().

**Sources:** [src/providers/pi.ts:46-125](), [tests/providers/pi.test.ts:6-10]()

---

## 2. Emerging and Specialized AI Coding Surfaces

CodeBurn integrates a wide array of additional provider plugins designed for specialized agentic frameworks, CLI companions, and gateways:

```mermaid
graph TD
    subgraph "Natural Language Space: Secondary Surfaces"
        S1["Grok / Zai / Kimi"]
        S2["Zed / Vercel Gateway"]
        S3["Droid / Devin / Codebuff"]
        S4["Hermes / Goose / Qwen / DSH"]
        S5["Mistral Vibe / Lingtai / Crush"]
    end

    subgraph "Code Entity Space: Registry & Parsers"
        REG["src/providers/index.ts"]
        P_GROK["grok.ts"]
        P_ZED["zed.ts"]
        P_VERCEL["vercel-gateway.ts"]
        P_KIMI["kimicode.ts"]
        P_DROID["droid.ts"]
        P_PI["pi.ts"]
    end

    S1 --> P_GROK
    S2 --> P_ZED
    S2 --> P_VERCEL
    S1 --> P_KIMI
    S3 --> P_DROID
    S4 --> P_PI
    REG -->|Eager/Lazy Load| P_GROK
    REG -->|Eager/Lazy Load| P_ZED
end
```
**Sources:** [src/providers/grok.ts:1-20](), [src/providers/zed.ts:1-20](), [src/providers/vercel-gateway.ts:1-20](), [src/providers/kimicode.ts:1-20](), [src/providers/droid.ts:1-25]()

*   **Grok (`src/providers/grok.ts`)**: Ingests xAI Grok CLI interaction logs and companion ledger entries.
*   **Zed (`src/providers/zed.ts`)**: Parses Zed editor assistant panel logs and context history.
*   **Vercel Gateway (`src/providers/vercel-gateway.ts`)**: Adapts telemetry output routed via Vercel AI Gateway endpoints.
*   **Kimi / KimiCode (`src/providers/kimicode.ts`)**: Processes Moonshot AI Kimi session transcripts.
*   **Droid (`src/providers/droid.ts`)**: Pairs `.jsonl` logs with `.settings.json` files to distribute session-level token counts across assistant turns [src/providers/droid.ts:121-225]().
*   **Devin & Codebuff**: Specialized autonomous coding agent logs.
*   **Hermes, Goose, Qwen, and DSH**: Relational and file-based agent logs (e.g., Goose SQLite sessions [src/providers/goose.ts:52-62](), Qwen project logs [src/providers/qwen.ts:1-20]()).
*   **Mistral Vibe, Lingtai, and Crush**: Niche TUI and extension runtimes.

**Sources:** [src/providers/grok.ts:1-25](), [src/providers/zed.ts:1-25](), [src/providers/vercel-gateway.ts:1-25](), [src/providers/kimicode.ts:1-25](), [src/providers/droid.ts:121-225]()

---

## 3. Normalization, Tool Mapping, and Cost Mechanics

All secondary providers map raw, vendor-specific tool names into CodeBurn's canonical taxonomy using `toolNameMap` dictionaries and normalization functions:

| Provider Module | Raw Tool Examples | Normalized CodeBurn Standard |
| :--- | :--- | :--- |
| `copilot.ts` | `runInTerminal`, `readFile`, `writeFile` | `Shell`, `Read`, `Edit` [src/providers/copilot.ts:118-133]() |
| `pi.ts` | `read` (with `SKILL.md`), `bash` | Skill Name, `Bash` [src/providers/pi.ts:22-34](), [src/providers/pi.ts:46-65]() |
| `gemini.ts` | `run_command`, `read_file` | `Bash`, `Read` [src/providers/gemini.ts:10-28]() |
| `droid.ts` | `Execute`, `FileEdit` | `Bash`, `Edit` [src/providers/droid.ts:15-32]() |

Costs are computed dynamically via `calculateCost` (`src/models.ts`), factoring in fresh input tokens, output tokens, reasoning tokens, and cache-read/cache-creation ratios.

**Sources:** [src/providers/copilot.ts:118-133](), [src/providers/pi.ts:22-34](), [src/providers/gemini.ts:10-28](), [src/models.ts:1-50]()

---

# Page: Provider Quota and Subscription Clients

# Provider Quota and Subscription Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/quota/antigravity.test.ts](app/electron/quota/antigravity.test.ts)
- [app/electron/quota/antigravity.ts](app/electron/quota/antigravity.ts)
- [app/electron/quota/copilot.test.ts](app/electron/quota/copilot.test.ts)
- [app/electron/quota/copilot.ts](app/electron/quota/copilot.ts)
- [app/electron/quota/gemini.test.ts](app/electron/quota/gemini.test.ts)
- [app/electron/quota/gemini.ts](app/electron/quota/gemini.ts)
- [mac/Sources/CodeBurnMenubar/Data/CopilotQuotaPresentation.swift](mac/Sources/CodeBurnMenubar/Data/CopilotQuotaPresentation.swift)
- [mac/Sources/CodeBurnMenubar/Data/CopilotSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/CopilotSubscriptionService.swift)
- [mac/Tests/CodeBurnMenubarTests/CopilotQuotaPresentationTests.swift](mac/Tests/CodeBurnMenubarTests/CopilotQuotaPresentationTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CopilotQuotaTests.swift](mac/Tests/CodeBurnMenubarTests/CopilotQuotaTests.swift)
- [src/menubar-installer.ts](src/menubar-installer.ts)
- [src/quota/antigravity.ts](src/quota/antigravity.ts)
- [src/quota/clinepass.ts](src/quota/clinepass.ts)
- [src/quota/codex.ts](src/quota/codex.ts)
- [src/quota/cursor.ts](src/quota/cursor.ts)
- [src/quota/grok.ts](src/quota/grok.ts)
- [src/quota/index.ts](src/quota/index.ts)
- [src/quota/security.ts](src/quota/security.ts)
- [src/quota/types.ts](src/quota/types.ts)
- [src/quota/zai.ts](src/quota/zai.ts)
- [src/telemetry-snapshot.ts](src/telemetry-snapshot.ts)
- [tests/menubar-installer-windows.test.ts](tests/menubar-installer-windows.test.ts)
- [tests/menubar-installer.test.ts](tests/menubar-installer.test.ts)
- [tests/quota-clinepass.test.ts](tests/quota-clinepass.test.ts)
- [tests/quota-codex-refresh.test.ts](tests/quota-codex-refresh.test.ts)
- [tests/quota-cursor.test.ts](tests/quota-cursor.test.ts)
- [tests/quota-grok.test.ts](tests/quota-grok.test.ts)
- [tests/quota-providers.test.ts](tests/quota-providers.test.ts)
- [tests/quota-zai.test.ts](tests/quota-zai.test.ts)
- [tests/telemetry-snapshot.test.ts](tests/telemetry-snapshot.test.ts)

</details>



This page details the implementation of CodeBurn's quota subsystem (`src/quota/`), which communicates with upstream AI provider APIs to monitor subscription tiers, rate-limiting windows, and active usage quotas. It covers the core type definitions, the central provider registry, secure credential parsing, proactive token refreshing, and per-provider client adapters (Codex, Claude, Cursor, Grok, Z.ai, ClinePass, and Antigravity).

---

## 1. Quota Types and Central Registry

The quota architecture relies on a normalized data contract defined in `src/quota/types.ts` [src/quota/types.ts:1-18](). The primary types are `QuotaWindow`, which represents a single rate-limit window with consumption percentage and reset timestamps, and `QuotaProvider`, which aggregates provider-wide connection states, plan labels, and usage details.

```typescript
export type QuotaWindow = {
  label: string
  percent: number
  resetsAt: string | null
}

export type QuotaProvider = {
  provider: 'claude' | 'codex' | 'gemini' | 'copilot' | 'antigravity' | 'kimi' | 'cursor' | 'zai' | 'grok' | 'clinepass'
  connection: 'connected' | 'disconnected' | 'accessDenied' | 'loading' | 'stale' | 'transientFailure' | 'terminalFailure'
  primary: QuotaWindow | null
  details: QuotaWindow[]
  planLabel: string | null
  footerLines: string[]
  rateLimited?: boolean
}
```
*Sources: [src/quota/types.ts:1-18]()*

The central registry and execution engine are implemented in `src/quota/index.ts` [src/quota/index.ts:36-108](). The `READERS` array maps provider identifiers to asynchronous reader functions. The `collectQuota` function executes these readers concurrently, enforcing a strict timeout (defaulting to `5,000ms`) via `AbortController` and mapping raw provider responses into standardized CLI-consumable command structures (`QuotaReport` and `QuotaCommandProvider`) [src/quota/index.ts:36-108]().

```mermaid
graph TD
  A["cli.ts or codeburn quota"] --> B["collectQuota() src/quota/index.ts"]
  B --> C["AbortController Timer (5000ms)"]
  C --> D1["fetchClaudeQuota() src/quota/claude.ts"]
  C --> D2["fetchCodexQuota() src/quota/codex.ts"]
  C --> D3["fetchGrokQuota() src/quota/grok.ts"]
  C --> D4["fetchZaiQuota() src/quota/zai.ts"]
  D1 --> E["toCommandProvider() src/quota/index.ts"]
  D2 --> E
  D3 --> E
  D4 --> E
  E --> F["QuotaReport (Renderable via renderQuotaTable)"]
```
*Title: Quota Collection and Execution Pipeline*
*Sources: [src/quota/index.ts:36-108]*

*Sources: [src/quota/types.ts:1-18](), [src/quota/index.ts:36-108]*

---

## 2. Credential Security, Permissions, and Token Rotation

Handling sensitive auth tokens and API keys securely is critical. The quota subsystem implements strict file permission enforcement, symbolic link refusal, and secure atomic writes under `src/quota/security.ts` [src/quota/security.ts:64-272]() and `src/quota/codex.ts` [src/quota/codex.ts:1-446]().

```mermaid
graph TD
  A["readSecureFile() src/quota/security.ts"] --> B["lstat() Check Symbolic Link"]
  B --> C["assertSafeMode() POSIX mode bits 0o077"]
  C --> D["open() with O_RDONLY | O_NOFOLLOW"]
  D --> E["Atomic File Read & JSON Parse"]
  F["atomicWriteSecureFileSync()"] --> G["Write to .tmp file"]
  G --> H["fsyncSync() & chmodSync(0o600)"]
  H --> I["renameSync() to Final Path"]
```
*Title: Secure Credential Storage and File Reading Flow*
*Sources: [src/quota/security.ts:98-273]*

### Key Security Primitives
* **Secure File Reading**: `readSecureFile` and `readSecureFileSync` verify that target paths are regular files, not symbolic links, and reject file permissions that are broader than owner-only (`0o077`) on POSIX systems [src/quota/security.ts:98-153]().
* **Keychain Integration**: `readKeychainPassword` interfaces with Apple's signed `/usr/bin/security` utility to retrieve generic-password items from the macOS Keychain (such as cached menubar OAuth tokens) with robust timeout controls (`KEYCHAIN_TIMEOUT_MS = 90_000`) [src/quota/security.ts:64-81]().
* **Error Sanitization**: `sanitizeError` strips bearer tokens, API keys (`sk-ant-`, `sk-`), and JWT strings from error messages before they are rendered to logs or terminal interfaces [src/quota/security.ts:83-96]().
* **Credential Rotation**: Providers like Codex support proactive OAuth token refresh. When tokens are rotated, `atomicWriteSecureFileSync` writes the new payload to a temporary file, executes `fsyncSync`, applies strict permissions (`0o600`), and atomically renames it over the destination file [src/quota/security.ts:1-272](), [tests/quota-codex-refresh.test.ts:72-104]().

*Sources: [src/quota/security.ts:64-272](), [src/quota/codex.ts:1-446](), [tests/quota-codex-refresh.test.ts:72-104]*

---

## 3. Per-Provider Clients Implementation

Each supported provider implements a dedicated quota client module under `src/quota/` that handles credential discovery, endpoint polling, rate-limit evaluation, and error classification.

### Codex (`src/quota/codex.ts`)
The Codex quota client discovers credentials across multiple fallback locations: CodeBurn's menubar keychain service (`MENUBAR_KEYCHAIN_SERVICE`), the Codex CLI configuration (`~/.codex/auth.json`), and OpenAI app support files [src/quota/codex.ts:50-116](). It queries `https://chatgpt.com/backend-api/wham/usage` [src/quota/codex.ts:8]() and handles proactive OAuth token renewal via `https://auth.openai.com/oauth/token` [src/quota/codex.ts:9](). Rotated tokens are safely committed to disk without risking race conditions or lost writes during process termination [tests/quota-codex-refresh.test.ts:109-182]().

### Grok (`src/quota/grok.ts`)
Ported from the Grok Build menubar integration, `fetchGrokQuota` resolves authentication files from `GROK_HOME` or `~/.grok/auth.json` [tests/quota-grok.test.ts:46-50](). It decodes modern OIDC tokens or legacy sign-in tokens, queries `https://cli-chat-proxy.grok.com/v1/billing?format=credits` and `/v1/settings`, and calculates consumption percentages based on credit usage or on-demand usage caps [tests/quota-grok.test.ts:85-131]().

### Z.ai (`src/quota/zai.ts`)
The Z.ai quota adapter (`fetchZaiQuota`) checks environment variables (`ZAI_API_KEY`) before falling back to Pi agent credentials stored on disk (`~/.pi/agent/auth.json`) [tests/quota-zai.test.ts:75-110](). It queries `https://api.z.ai/api/monitor/usage/quota/limit`, decoding limits such as `CREDIT_LIMIT` and `TOKENS_LIMIT` across rolling windows (e.g., `5-hour`, `Weekly`) [tests/quota-zai.test.ts:39-58](). HTTP status codes like `429` with `Retry-After` headers are correctly mapped to rate-limited connection states [tests/quota-zai.test.ts:120-132]().

### Additional Providers
* **Claude (`src/quota/claude.ts`)**: Discovers Claude Code credentials and queries usage limits.
* **Cursor (`src/quota/cursor.ts`)**: Interfaces with Cursor agent credentials and database files.
* **ClinePass (`src/quota/clinepass.ts`)**: Evaluates capacity for ClinePass-authenticated workflows.
* **Antigravity (`src/quota/antigravity.ts`)**: Connects to Antigravity statusline and quota monitoring endpoints [src/quota/index.ts:43]().

*Sources: [src/quota/codex.ts:1-446](), [tests/quota-grok.test.ts:1-147](), [tests/quota-zai.test.ts:1-142](), [src/quota/index.ts:36-49]*

---

## 4. Swift and Desktop Integration (GitHub Copilot Subscriptions)

In addition to TypeScript CLI quota adapters, desktop surfaces implement native quota clients. For example, the macOS menubar application includes `CopilotSubscriptionService.swift` [mac/Sources/CodeBurnMenubar/Data/CopilotSubscriptionService.swift:8-132]().

```mermaid
graph TD
  A["CopilotSubscriptionService.swift"] --> B["readToken() Chain Discovery"]
  B --> C["Environment Vars (COPILOT_GITHUB_TOKEN, GH_TOKEN, GITHUB_TOKEN)"]
  B --> D["GitHub CLI (`gh auth token`)"]
  B --> E["Editor Plugin Configs (~/.config/github-copilot/hosts.json)"]
  B --> F["Saved Token in Settings"]
  C --> G["GET https://api.github.com/copilot_internal/user"]
  D --> G
  E --> G
  F --> G
  G --> H["decodeUsage() Map percent_remaining to usedPercent"]
```
*Title: GitHub Copilot Subscription Service Data Flow*
*Sources: [mac/Sources/CodeBurnMenubar/Data/CopilotSubscriptionService.swift:40-149]*

The Swift client queries the internal editor plugin endpoint (`https://api.github.com/copilot_internal/user`) [mac/Sources/CodeBurnMenubar/Data/CopilotSubscriptionService.swift:28](). Since the API reports quota snapshots as percent *remaining*, the client inverts these values into percent *used* (`usedPercent = 100.0 - percentRemaining`) before presenting them in the Capacity Dock and UI views [mac/Sources/CodeBurnMenubar/Data/CopilotSubscriptionService.swift:8-23]().

*Sources: [mac/Sources/CodeBurnMenubar/Data/CopilotSubscriptionService.swift:8-149](), [mac/Tests/CodeBurnMenubarTests/CopilotQuotaTests.swift:1-155]*

---

# Page: Desktop Applications

# Desktop Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/main.test.ts](app/electron/main.test.ts)
- [app/electron/main.ts](app/electron/main.ts)
- [app/electron/preload.ts](app/electron/preload.ts)
- [app/renderer/App.test.tsx](app/renderer/App.test.tsx)
- [app/renderer/App.tsx](app/renderer/App.tsx)
- [app/renderer/components/Onboarding.tsx](app/renderer/components/Onboarding.tsx)
- [app/renderer/lib/types.ts](app/renderer/lib/types.ts)
- [app/renderer/sections/Settings.test.tsx](app/renderer/sections/Settings.test.tsx)
- [app/renderer/sections/Settings.tsx](app/renderer/sections/Settings.tsx)
- [mac/Sources/CodeBurnMenubar/AppStore.swift](mac/Sources/CodeBurnMenubar/AppStore.swift)
- [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift](mac/Sources/CodeBurnMenubar/CodeBurnApp.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift](mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift)
- [mac/Sources/CodeBurnMenubar/Data/DataClient.swift](mac/Sources/CodeBurnMenubar/Data/DataClient.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift](mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift)
- [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift](mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift](mac/Sources/CodeBurnMenubar/Views/HeroSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift](mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift)
- [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift](mac/Sources/CodeBurnMenubar/Views/SettingsView.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift](mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift)
- [mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift](mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift)
- [mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift](mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift](mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift)
- [windows/src-tauri/src/dock.rs](windows/src-tauri/src/dock.rs)
- [windows/src-tauri/src/lib.rs](windows/src-tauri/src/lib.rs)
- [windows/src/Dock.tsx](windows/src/Dock.tsx)
- [windows/src/dock.css](windows/src/dock.css)
- [windows/src/dockGeometry.ts](windows/src/dockGeometry.ts)
- [windows/src/lib/dockPrefs.ts](windows/src/lib/dockPrefs.ts)
- [windows/src/lib/glance.ts](windows/src/lib/glance.ts)
- [windows/src/lib/quota.ts](windows/src/lib/quota.ts)
- [windows/src/settings/GeneralPane.tsx](windows/src/settings/GeneralPane.tsx)
- [windows/src/settings/ProviderPane.tsx](windows/src/settings/ProviderPane.tsx)

</details>



This page provides a high-level overview of the graphical user interface (GUI) surfaces supported by CodeBurn. CodeBurn offers several native and cross-platform desktop interfaces—ranging from an Electron-based multi-platform application (`app/`) to native platform shells like the macOS menubar app (`mac/`), the Windows Tauri tray application (`windows/`), and the GNOME Shell extension (`gnome/`). All GUI surfaces interact with the core engine through a shared CLI-bridge pattern, leveraging resident subprocesses and IPC protocols.

For deep technical details, see the child pages:
- [Electron Desktop App](#5.1)
- [macOS Menubar Application](#5.2)
- [Windows Tray Application (Tauri)](#5.3)
- [GNOME Shell Extension](#5.4)

Sources: `app/electron/main.ts`, `mac/Sources/CodeBurnMenubar/CodeBurnApp.swift`, `windows/src-tauri/src/lib.rs`

---

## Shared CLI-Bridge Pattern

CodeBurn GUI surfaces do not duplicate business logic, cost calculation, or session parsing. Instead, they operate as thin clients that wrap the underlying TypeScript core via a shared CLI-bridge pattern. Depending on the surface, this communication occurs through Electron IPC handlers (`app/electron/main.ts`), Swift data clients (`mac/Sources/CodeBurnMenubar/Data/DataClient.swift`), or Tauri Rust command wrappers (`windows/src-tauri/src/lib.rs`).

To prevent command injection and ensure data integrity, all user parameters (such as periods, date ranges, and provider identifiers) are strictly validated before constructing CLI argument vectors (`argv`). Furthermore, GUIs maintain a resident background server connection (`ServeConnection.shared` on macOS, or persistent child management in Electron and Tauri) to avoid cold-start overhead on routine refresh ticks.

```mermaid
graph TD
    UI["GUI Renderer/View"] -->|"IPC / Tauri Command / Swift Client"| Bridge["CLI Bridge Layer"]
    Bridge -->|"Validated argv"| Validation["Input Sanitization & Validation"]
    Validation -->|"Spawn or Resident Pipe"| CoreCLI["CodeBurn CLI / src/serve.ts"]
    CoreCLI -->|"JSON Payload / MenubarPayload"| Bridge
    Bridge -->|"State Update"| UI

    subgraph Code_Entities
        UI
        Bridge["app/electron/main.ts / mac/.../DataClient.swift / windows/src-tauri/src/lib.rs"]
        Validation["vPeriod / vProvider / vRange"]
        CoreCLI["src/serve.ts"]
    end
```
*Diagram 1: The CodeBurn CLI-Bridge architecture bridging GUI intent to core execution.*

Sources: `app/electron/main.ts`, `mac/Sources/CodeBurnMenubar/Data/DataClient.swift`, `windows/src-tauri/src/lib.rs`

---

## Desktop Surface Overview

CodeBurn tailors its desktop experience to each host operating system's native paradigm while maintaining a unified schema (`MenubarPayload`, `QuotaProvider`, etc.) across all clients.

```mermaid
graph TD
    DesktopApps["Desktop Applications"] --> Electron["Electron Cross-Platform App (app/)"]
    DesktopApps --> MacMenuBar["macOS Menubar Application (mac/)"]
    DesktopApps --> WinTauri["Windows Tray Application (windows/)"]
    DesktopApps --> GnomeExt["GNOME Shell Extension (gnome/)"]

    Electron --> ElectronMain["main.ts & preload.ts"]
    MacMenuBar --> MacStore["AppStore.swift & AppDelegate.swift"]
    WinTauri --> TauriLib["lib.rs & dock.rs"]
    GnomeExt --> GnomePanel["CodeBurnIndicator & dataClient"]

    subgraph Code_Entities
        ElectronMain["app/electron/main.ts"]
        MacStore["mac/Sources/CodeBurnMenubar/AppStore.swift"]
        TauriLib["windows/src-tauri/src/lib.rs"]
        GnomePanel["gnome/extension.js"]
    end
```
*Diagram 2: Mapping desktop GUI surfaces to their primary backend code entities.*

Sources: `app/electron/main.ts`, `mac/Sources/CodeBurnMenubar/AppStore.swift`, `windows/src-tauri/src/lib.rs`, `gnome/extension.js`

---

## 5.1 Electron Desktop App

The cross-platform Electron application (`app/`) provides a full-window dashboard experience built with React, Vite, and Tailwind CSS. It embeds the main process (`app/electron/main.ts`), a secure preload bridge (`app/electron/preload.ts`), and rich renderer sections (`app/renderer/App.tsx`).

For details, see [Electron Desktop App](#5.1).

Sources: `app/electron/main.ts`, `app/electron/preload.ts`, `app/renderer/App.tsx`

---

## 5.2 macOS Menubar Application

Built entirely in native Swift and SwiftUI, the macOS menubar application (`mac/`) runs as an accessory app (`CodeBurnApp.swift`) presenting a status item popover, trend charts (`HeatmapSection.swift`), a state store (`AppStore.swift`), and the macOS Capacity Dock (`mac/Sources/CodeBurnMenubar/Views/`).

For details, see [macOS Menubar Application](#5.2).

Sources: `mac/Sources/CodeBurnMenubar/CodeBurnApp.swift`, `mac/Sources/CodeBurnMenubar/AppStore.swift`, `mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift`

---

## 5.3 Windows Tray Application (Tauri)

The Windows desktop experience is powered by Tauri (`windows/`), utilizing a Rust backend (`windows/src-tauri/src/lib.rs`) and a React frontend (`windows/src/Dock.tsx`). It features a system tray integration, badge notifications, single-instance management (`SecondLaunch`), and the Windows-native Capacity Dock (`windows/src-tauri/src/dock.rs`).

For details, see [Windows Tray Application (Tauri)](#5.3).

Sources: `windows/src-tauri/src/lib.rs`, `windows/src-tauri/src/dock.rs`, `windows/src/Dock.tsx`

---

## 5.4 GNOME Shell Extension

For Linux GNOME environments, the extension (`gnome/`) provides a panel indicator (`CodeBurnIndicator`), a popup panel for quick usage inspection, a GSettings configuration schema, and a subprocess data client bridging directly to the local CodeBurn CLI.

For details, see [GNOME Shell Extension](#5.4).

Sources: `gnome/extension.js`, `gnome/prefs.js`, `gnome/install.sh`

---

# Page: Electron Desktop App

# Electron Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/main.test.ts](app/electron/main.test.ts)
- [app/electron/main.ts](app/electron/main.ts)
- [app/electron/preload.ts](app/electron/preload.ts)
- [app/flathub/org.agentseal.CodeBurn.metainfo.xml](app/flathub/org.agentseal.CodeBurn.metainfo.xml)
- [app/flathub/org.agentseal.CodeBurn.yaml](app/flathub/org.agentseal.CodeBurn.yaml)
- [app/package-lock.json](app/package-lock.json)
- [app/package.json](app/package.json)
- [app/renderer/App.test.tsx](app/renderer/App.test.tsx)
- [app/renderer/App.tsx](app/renderer/App.tsx)
- [app/renderer/components/Onboarding.tsx](app/renderer/components/Onboarding.tsx)
- [app/renderer/lib/types.ts](app/renderer/lib/types.ts)
- [app/renderer/sections/Settings.test.tsx](app/renderer/sections/Settings.test.tsx)
- [app/renderer/sections/Settings.tsx](app/renderer/sections/Settings.tsx)
- [windows/package-lock.json](windows/package-lock.json)
- [windows/package.json](windows/package.json)
- [windows/src-tauri/Cargo.lock](windows/src-tauri/Cargo.lock)
- [windows/src-tauri/Cargo.toml](windows/src-tauri/Cargo.toml)
- [windows/src-tauri/tauri.conf.json](windows/src-tauri/tauri.conf.json)

</details>



This page provides a high-level overview of the `app/` directory, which houses the cross-platform Electron desktop application for CodeBurn. The desktop app acts as a graphical wrapper powered by the underlying `codeburn` CLI backend, featuring an Electron main process for IPC routing and CLI execution, a secure preload context bridge, and a React renderer for dashboards and analytics.

For detailed technical coverage, refer to the child pages:
- [Main Process and CLI Bridge](#5.1.1) — covers IPC handler routing via `createBridgeHandlers`, argv construction and validation in `spawnCli`, progress channels, tray/menubar windows, and telemetry.
- [Renderer Sections and Components](#5.1.2) — covers `App.tsx` state management, prefetching, overview dashboards, heatmaps, and specialized views (Spend, Models, Sessions, Optimize, Compare).

---

## 1. High-Level Architecture and Directory Layout

The desktop application is partitioned into distinct execution contexts: the Node.js-based main process (`app/electron/`), the isolated context-bridge (`app/electron/preload.ts`), and the React UI frontend (`app/renderer/`). 

The following diagram maps high-level user flows and desktop components to their respective code entities across the natural language and code spaces:

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Electron Desktop Launcher"]
    B["IPC Request Handler"]
    C["Preload Bridge API"]
    D["React Dashboard UI"]
  end

  subgraph "Code Entity Space"
    E["app/electron/main.ts"]
    F["app/electron/main.test.ts"]
    G["app/electron/preload.ts"]
    H["app/renderer/App.tsx"]
    I["app/renderer/lib/types.ts"]
  end

  A -->|Bootstraps| E
  B -->|Routes IPC| F
  C -->|Exposes window.codeburn| G
  D -->|Renders State| H
  H -->|Mirrors CLI Types| I
```
*Sources: [app/electron/main.ts:1-20](), [app/electron/preload.ts:1-96](), [app/renderer/App.tsx:1-40](), [app/renderer/lib/types.ts:1-30]() *

---

## 2. Electron Main Process and IPC Bridge

The main process (`app/electron/main.ts`) manages application lifecycles, creates browser windows, handles graceful shutdown hooks [app/electron/main.ts:35-78](), and coordinates CLI subprocess execution. Rather than directly executing arbitrary commands, it maps IPC channels (such as `codeburn:getOverview` and `codeburn:getModels`) to validated CLI invocations using structured error envelopes [app/electron/main.ts:80-83]().

The secure preload script (`app/electron/preload.ts`) uses Electron's `contextBridge` to expose a strongly-typed `window.codeburn` API to the renderer world without granting direct Node.js access [app/electron/preload.ts:11-96]().

For detailed information on command sanitization, spawn execution strategies, and tray integrations, see [Main Process and CLI Bridge](#5.1.1).

*Sources: [app/electron/main.ts:1-115](), [app/electron/preload.ts:11-96]()*

---

## 3. React Renderer and UI Components

The renderer (`app/renderer/`) is a React SPA built with Vite that communicates exclusively with the main process through asynchronous IPC wrappers [app/renderer/App.tsx:1-25](). It maintains view states across sections like Overview, Spend, Models, Sessions, Optimize, and Compare [app/renderer/App.tsx:28-37](), utilizing polling hooks and localized caching layers to optimize rendering performance.

The UI mirrors data contracts defined in the core CLI [app/renderer/lib/types.ts:1-50](), supporting themes, responsive layouts, and accessibility features.

For detailed information on component hierarchies, state hooks, and design tokens, see [Renderer Sections and Components](#5.1.2).

*Sources: [app/renderer/App.tsx:1-141](), [app/renderer/lib/types.ts:1-40]()*

---

## 4. Packaging and Distribution

Packaging scripts defined in `app/package.json` coordinate CLI staging and multi-platform compilation via `electron-builder` [app/package.json:7-25](). The build pipeline ensures that core CLI assets are bundled into resource directories and configured with security exemptions (such as hardened runtimes and platform entitlements) for macOS, Windows, and Linux distributions [app/package.json:52-194]().

The following diagram maps packaging workflows to build tool configuration symbols:

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["CLI Staging Build"]
    B["TypeScript Compilation"]
    C["Electron Builder Packaging"]
  end

  subgraph "Code Entity Space"
    D["package.json stage-cli"]
    E["package.json build:electron"]
    F["package.json package"]
  end

  A --> D
  B --> E
  C --> F
```
*Sources: [app/package.json:7-25](), [app/package.json:52-112]()*

---

# Page: Main Process and CLI Bridge

# Main Process and CLI Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/cli-win32-tree-kill.test.ts](app/electron/cli-win32-tree-kill.test.ts)
- [app/electron/cli.test.ts](app/electron/cli.test.ts)
- [app/electron/cli.ts](app/electron/cli.ts)
- [app/electron/menubar.test.ts](app/electron/menubar.test.ts)
- [app/electron/menubar.ts](app/electron/menubar.ts)
- [app/electron/quota/claude.test.ts](app/electron/quota/claude.test.ts)
- [app/electron/quota/claude.ts](app/electron/quota/claude.ts)
- [app/electron/quota/codex-refresh.test.ts](app/electron/quota/codex-refresh.test.ts)
- [app/electron/quota/codex.test.ts](app/electron/quota/codex.test.ts)
- [app/electron/quota/codex.ts](app/electron/quota/codex.ts)
- [app/electron/quota/index.test.ts](app/electron/quota/index.test.ts)
- [app/electron/quota/index.ts](app/electron/quota/index.ts)
- [app/electron/quota/kimi.test.ts](app/electron/quota/kimi.test.ts)
- [app/electron/quota/kimi.ts](app/electron/quota/kimi.ts)
- [app/electron/quota/security.test.ts](app/electron/quota/security.test.ts)
- [app/electron/quota/security.ts](app/electron/quota/security.ts)
- [app/electron/quota/types.ts](app/electron/quota/types.ts)
- [app/electron/telemetry.test.ts](app/electron/telemetry.test.ts)
- [app/electron/telemetry.ts](app/electron/telemetry.ts)
- [app/electron/tray-settings-lock.test.ts](app/electron/tray-settings-lock.test.ts)
- [app/electron/tray-settings.test.ts](app/electron/tray-settings.test.ts)
- [app/electron/tray-settings.ts](app/electron/tray-settings.ts)
- [app/renderer/components/ConnectAffordance.tsx](app/renderer/components/ConnectAffordance.tsx)
- [app/renderer/lib/providers.ts](app/renderer/lib/providers.ts)
- [app/scripts/tray-settings-xproc-worker.ts](app/scripts/tray-settings-xproc-worker.ts)
- [mac/Tests/CodeBurnMenubarTests/CodexQuotaSummaryTests.swift](mac/Tests/CodeBurnMenubarTests/CodexQuotaSummaryTests.swift)
- [src/serve.ts](src/serve.ts)
- [tests/serve-progressive-hydration.test.ts](tests/serve-progressive-hydration.test.ts)
- [tests/serve-stdio.test.ts](tests/serve-stdio.test.ts)
- [tests/surface-hydration.test.ts](tests/surface-hydration.test.ts)
- [windows/src-tauri/src/settings.rs](windows/src-tauri/src/settings.rs)

</details>



The main process and CLI bridge form the foundational architecture of the CodeBurn Electron desktop application (`app/electron/`). This subsystem is responsible for discovering, spawning, and communicating with the resident `codeburn` CLI or bundled executable, managing IPC routing via `createBridgeHandlers`, multiplexing heavy query parsing through a progress channel (`CODEBURN_PROGRESS`), synchronizing Windows tray/menubar lifecycle and companion settings, executing atomic preference locking across processes (`tray-settings.ts`), and managing opt-in regional telemetry.

---

## 1. CLI Spawning, Resolution, and Concurrency Scheduling

The desktop application interacts with the CodeBurn engine through programmatic child-process spawns managed by `app/electron/cli.ts`. Depending on whether the app runs in development mode or a packaged binary distribution, `resolveCodeburnPath()` and `resolveTarget()` determine whether to invoke an external standalone executable, a repository build (`dist/cli.js`), or a bundled copy running via Electron's `ELECTRON_RUN_AS_NODE` (`[app/electron/cli.ts:20-27]()`).

Spawning is governed by a strict concurrency scheduler (`MAX_CONCURRENT_CLI = 2`) that segregates work into two priority queues: `interactive` tasks (user-initiated clicks, settings mutations, and visible polls) and `background` tasks (speculative overview prefetches) (`[app/electron/cli.ts:16-18](), [app/electron/cli.ts:91-108]()`). Interactive requests preempt background warms immediately upon slot availability.

```mermaid
graph TD
    subgraph "Natural Language Space: CLI Spawning Request"
      Req["User Click / Panel Poll"]
    end
    subgraph "Code Entity Space: app/electron/cli.ts"
      Resolve["resolveCodeburnPath()"] --> Target["resolveTarget()"]
      Target --> Sch["Concurrency Scheduler (MAX_CONCURRENT = 2)"]
      Sch --> IQ["interactiveQueue"]
      Sch --> BQ["backgroundQueue"]
      IQ --> Spawn["spawnCli() / spawnCliAction()"]
      BQ --> Spawn
      Spawn --> Child["ChildProcess (stdio: pipe)"]
    end
    Req --> Resolve

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: CLI Spawning and Concurrency Resolution Flow.*

Sources: `[app/electron/cli.ts:1-145](), [app/electron/cli.test.ts:123-150]()`

---

## 2. IPC Routing and the Progress Channel

Main-to-renderer communication operates via `createBridgeHandlers`, which wires Electron IPC channels to underlying CLI actions. For long-running operations like cold-cache ingestion or heavy session parsing, the CLI emits heartbeat lines prefixed with `CODEBURN_PROGRESS` (`[app/electron/cli.ts:61-65](), [app/electron/cli.ts:85-86]()`). 

The `spawnCli` runner watches stdout/stderr streams for `PROGRESS_LINE_PREFIX`, parsing JSON payloads representing parser stage progress (e.g., provider scan phases, generation epoch checks) and forwarding them to the renderer via IPC without blocking the primary command output channel (`[app/electron/cli.test.ts:64-78]()`).

```mermaid
graph TD
    subgraph "Natural Language Space: IPC Bridge & Progress"
      Client["Renderer UI Component"]
    end
    subgraph "Code Entity Space: app/electron/cli.ts"
      CBH["createBridgeHandlers()"] --> Spawn["spawnCli()"]
      Spawn --> Out["Stdout / Stderr Stream"]
      Out --> Check{"Matches PROGRESS_LINE_PREFIX?"}
      Check -- Yes --> Emit["Forward Progress Payload via IPC"]
      Check -- No --> Accum["Accumulate Output Buffer"]
    end
    Client --> CBH
    Emit --> Client

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: IPC Routing and Progress Channel Multiplexing.*

Sources: `[app/electron/cli.ts:1-145](), [app/electron/cli.test.ts:64-78]()`

---

## 3. Menubar / Tray Integration & Preferences Locking

On Windows and macOS, CodeBurn coordinates a native tray/menubar companion app (`windows/` Tauri binary or Swift menubar app). In the Electron desktop app, `app/electron/menubar.ts` and `app/electron/tray-settings.ts` manage MSI staged installations (`STAGED_MSI_FLAG`), launch-at-login registry keys, and companion settings file synchronization (`windows-settings.json`, `windows-dock.json`) (`[app/electron/menubar.ts:40-75]()`).

To prevent race conditions between the Electron desktop app and the Rust tray binary reading and writing shared preference files simultaneously, a cross-process file-locking protocol is implemented in `app/electron/tray-settings.ts` and mirrored in `windows/src-tauri/src/settings.rs` (`[windows/src-tauri/src/settings.rs:44-87](), [app/electron/tray-settings.ts:104-129]()`).

```mermaid
graph TD
    subgraph "Natural Language Space: Cross-Process Preference Sync"
      Mut["Desktop App or Tray App Settings Mutation"]
    end
    subgraph "Code Entity Space: tray-settings.ts & settings.rs"
      Lock["Acquire .<stem>.lock (Exclusive 'wx')"] --> CheckAlive{"Holder PID Alive & Fresh?"}
      CheckAlive -- "Stale / Dead" --> Reclaim["Reclaim via .takeover arbiter"]
      CheckAlive -- "Active" --> Poll["Poll until WAIT_BUDGET runs out"]
      Reclaim --> Write["writeFileAtomic() + renameOnto()"]
      Write --> Rel["Guard Drop: Release Lock & Unlink"]
    end
    Mut --> Lock

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Cross-Process Preferences Locking Protocol.*

Sources: `[app/electron/menubar.ts:28-130](), [app/electron/tray-settings.ts:44-129](), [windows/src-tauri/src/settings.rs:44-121]()`

---

## 4. Telemetry Subsystem

The telemetry module (`app/electron/telemetry.ts`) records opt-in usage events, app opens, and aggregated feature metrics (`[app/electron/telemetry.test.ts:21-36]()`). It enforces regional privacy defaults through `defaultEnabledFor()`, which automatically disables telemetry for EU, EEA, UK, and CH regions while defaulting to enabled elsewhere (`[app/electron/telemetry.test.ts:38-44]()`).

Key security and privacy guarantees enforced by `Telemetry`:
- **Gating**: No events transmit until onboarding completion (`[app/electron/telemetry.test.ts:54-60]()`).
- **Sanitization**: Unknown event names are dropped, and properties are strictly typed, truncated, or scrubbed (`[app/electron/telemetry.test.ts:107-129]()`).
- **Install ID Rotation**: Opting out immediately rotates the persistent `installId`, unlinking historical telemetry payloads (`[app/electron/telemetry.test.ts:76-83]()`).

Sources: `[app/electron/telemetry.test.ts:1-163]()`

---

# Page: Renderer Sections and Components

# Renderer Sections and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/updates.test.ts](app/electron/updates.test.ts)
- [app/electron/updates.ts](app/electron/updates.ts)
- [app/renderer/components/AboutModal.tsx](app/renderer/components/AboutModal.tsx)
- [app/renderer/components/ActivityHeatmap.tsx](app/renderer/components/ActivityHeatmap.tsx)
- [app/renderer/components/Hint.tsx](app/renderer/components/Hint.tsx)
- [app/renderer/components/ProviderPop.tsx](app/renderer/components/ProviderPop.tsx)
- [app/renderer/components/Sankey.tsx](app/renderer/components/Sankey.tsx)
- [app/renderer/components/SegTabs.tsx](app/renderer/components/SegTabs.tsx)
- [app/renderer/components/Sidebar.test.tsx](app/renderer/components/Sidebar.test.tsx)
- [app/renderer/components/Sidebar.tsx](app/renderer/components/Sidebar.tsx)
- [app/renderer/components/Skeleton.test.tsx](app/renderer/components/Skeleton.test.tsx)
- [app/renderer/components/Skeleton.tsx](app/renderer/components/Skeleton.tsx)
- [app/renderer/components/Splash.test.tsx](app/renderer/components/Splash.test.tsx)
- [app/renderer/components/Splash.tsx](app/renderer/components/Splash.tsx)
- [app/renderer/components/StackedBars.test.tsx](app/renderer/components/StackedBars.test.tsx)
- [app/renderer/components/StackedBars.tsx](app/renderer/components/StackedBars.tsx)
- [app/renderer/components/Stat.tsx](app/renderer/components/Stat.tsx)
- [app/renderer/components/SwitchingBanner.test.tsx](app/renderer/components/SwitchingBanner.test.tsx)
- [app/renderer/components/SwitchingBanner.tsx](app/renderer/components/SwitchingBanner.tsx)
- [app/renderer/components/TeamRegistry.tsx](app/renderer/components/TeamRegistry.tsx)
- [app/renderer/components/ToastHost.test.tsx](app/renderer/components/ToastHost.test.tsx)
- [app/renderer/components/ToastHost.tsx](app/renderer/components/ToastHost.tsx)
- [app/renderer/components/TopBar.tsx](app/renderer/components/TopBar.tsx)
- [app/renderer/components/UpdateBanner.test.tsx](app/renderer/components/UpdateBanner.test.tsx)
- [app/renderer/components/UpdateBanner.tsx](app/renderer/components/UpdateBanner.tsx)
- [app/renderer/components/Window.tsx](app/renderer/components/Window.tsx)
- [app/renderer/hooks/usePolled.test.ts](app/renderer/hooks/usePolled.test.ts)
- [app/renderer/hooks/usePolled.ts](app/renderer/hooks/usePolled.ts)
- [app/renderer/hooks/useUpdateStatus.test.ts](app/renderer/hooks/useUpdateStatus.test.ts)
- [app/renderer/hooks/useUpdateStatus.ts](app/renderer/hooks/useUpdateStatus.ts)
- [app/renderer/lib/format.test.ts](app/renderer/lib/format.test.ts)
- [app/renderer/lib/format.ts](app/renderer/lib/format.ts)
- [app/renderer/lib/modelSeries.ts](app/renderer/lib/modelSeries.ts)
- [app/renderer/lib/motion.test.tsx](app/renderer/lib/motion.test.tsx)
- [app/renderer/lib/motion.ts](app/renderer/lib/motion.ts)
- [app/renderer/lib/overviewSnapshot.test.ts](app/renderer/lib/overviewSnapshot.test.ts)
- [app/renderer/lib/overviewSnapshot.ts](app/renderer/lib/overviewSnapshot.ts)
- [app/renderer/lib/period.test.ts](app/renderer/lib/period.test.ts)
- [app/renderer/lib/period.ts](app/renderer/lib/period.ts)
- [app/renderer/lib/platform.ts](app/renderer/lib/platform.ts)
- [app/renderer/lib/testMatchMedia.ts](app/renderer/lib/testMatchMedia.ts)
- [app/renderer/lib/toast.ts](app/renderer/lib/toast.ts)
- [app/renderer/sections/Compare.test.tsx](app/renderer/sections/Compare.test.tsx)
- [app/renderer/sections/Compare.tsx](app/renderer/sections/Compare.tsx)
- [app/renderer/sections/InstallFlow.tsx](app/renderer/sections/InstallFlow.tsx)
- [app/renderer/sections/Models.test.tsx](app/renderer/sections/Models.test.tsx)
- [app/renderer/sections/Models.tsx](app/renderer/sections/Models.tsx)
- [app/renderer/sections/Optimize.test.tsx](app/renderer/sections/Optimize.test.tsx)
- [app/renderer/sections/Optimize.tsx](app/renderer/sections/Optimize.tsx)
- [app/renderer/sections/Overview.test.tsx](app/renderer/sections/Overview.test.tsx)
- [app/renderer/sections/Overview.tsx](app/renderer/sections/Overview.tsx)
- [app/renderer/sections/PluginDetails.tsx](app/renderer/sections/PluginDetails.tsx)
- [app/renderer/sections/Plugins.module.css](app/renderer/sections/Plugins.module.css)
- [app/renderer/sections/Plugins.test.tsx](app/renderer/sections/Plugins.test.tsx)
- [app/renderer/sections/Plugins.tsx](app/renderer/sections/Plugins.tsx)
- [app/renderer/sections/Sessions.test.tsx](app/renderer/sections/Sessions.test.tsx)
- [app/renderer/sections/Sessions.tsx](app/renderer/sections/Sessions.tsx)
- [app/renderer/sections/SettingsSharing.tsx](app/renderer/sections/SettingsSharing.tsx)
- [app/renderer/sections/Spend.test.tsx](app/renderer/sections/Spend.test.tsx)
- [app/renderer/sections/Spend.tsx](app/renderer/sections/Spend.tsx)
- [app/renderer/styles/indigo.css](app/renderer/styles/indigo.css)
- [app/renderer/styles/plain.css](app/renderer/styles/plain.css)
- [perf/README.md](perf/README.md)
- [tests/live-sessions.test.ts](tests/live-sessions.test.ts)
- [tests/sessions-report.test.ts](tests/sessions-report.test.ts)

</details>



### Purpose and Scope
This document provides full technical documentation for the CodeBurn Electron React renderer architecture located in `app/renderer/`. It details the state management (`usePolled` hook and `App.tsx`), the global CSS design tokens and theming system, layout components (`Sidebar`, `TopBar`, `Splash`), and the core feature sections (`Overview`, `Spend`, `Models`, `Optimize`, `Sessions`, `PullRequests`, `Compare`, `Plans`, `Plugins`). 

---

## 1. CSS Design Tokens and Styling Architecture

The renderer styling system relies on CSS variables defined at the `:root` scope and overridden in dark mode or via explicit `[data-theme='dark']` / `[data-theme='light']` attributes (`[app/renderer/styles/plain.css:1-106]()`). It includes a defined type ladder, spacing scale, and color palettes (`[app/renderer/styles/plain.css:31-39]()`). The Dash0-inspired dark theme variant (`[app/renderer/styles/indigo.css:1-107]`) establishes distinct panel backgrounds and multi-series color mappings.

| Token Category | Key Variables | Description |
| :--- | :--- | :--- |
| **Canvas & Surfaces** | `--canvas`, `--side`, `--panel`, `--phead`, `--bg` | Background surfaces for windows, sidebars, cards, and section headers. |
| **Typography** | `--fs-hero`, `--fs-stat`, `--fs-kpi`, `--fs-subhead`, `--fs-body` | Type ladder sizing (from 40px hero down to 9.5px micro). |
| **Spacing Scale** | `--sp-1` (4px) to `--sp-7` (32px) | Standardized layout padding and gap increments. |
| **Model Series** | `--s-opus`, `--s-fable`, `--s-sonnet`, `--s-haiku`, `--s-gpt`, `--s-other` | Distinct series colors used in stacked bars and model badges. |

```mermaid
graph TD
    Root["Root Stylesheet (:root)"] --> Plain["plain.css Base Tokens"]
    Root --> Indigo["indigo.css Indigo/Dash0 Theme"]
    Plain --> DarkMode["@media (prefers-color-scheme: dark)"]
    Plain --> AttrTheme[":root[data-theme='dark'|'light']"]
    DarkMode --> Vars["Resolved CSS Properties (--canvas, --panel, --accent, --ink)"]
    AttrTheme --> Vars
    
    Sources["Sources: app/renderer/styles/plain.css:1-116, app/renderer/styles/indigo.css:1-107"]
```

> Sources: `[app/renderer/styles/plain.css:1-116](), [app/renderer/styles/indigo.css:1-107]()`

---

## 2. App State Management and Lifecycle (`usePolled` Hook)

Data fetching and reactivity in the renderer are driven by the `usePolled` hook (`[app/renderer/hooks/usePolled.ts]()`), which wraps IPC bridge calls to the resident CodeBurn process. It handles background polling intervals, window focus/blur revalidation, loading states, error boundaries, and memoized cache keys via `reportMemoKey` (`[app/renderer/lib/reportMemoKey.ts]()`).

```mermaid
graph TD
    Trigger["Component Mount or Dependency Change"] --> Invoke["codeburn IPC Bridge Method"]
    Invoke --> PollState["usePolled Hook Execution"]
    PollState --> CheckMemo["Memo Key Lookup"]
    CheckMemo --> FetchData["Fetch Payload from CLI Bridge"]
    FetchData --> Success["Update Data & LastSuccessAt"]
    FetchData --> Error["Catch CliError & Set StaleBanner"]
    
    Sources["Sources: app/renderer/hooks/usePolled.ts"]
```

> Sources: `[app/renderer/hooks/usePolled.ts]()`

---

## 3. Navigation and Shell Layout (`Sidebar`, `TopBar`, `Splash`)

The application shell organizes navigation across all major surfaces using `Sidebar` (`[app/renderer/components/Sidebar.tsx:44-88]()`) and renders headers via `TopBar` (`[app/renderer/components/TopBar.tsx]()`). 

### Navigation Items (`NAV_ITEMS`)
The sidebar defines ten primary route sections with keyboard shortcuts (`[app/renderer/components/Sidebar.tsx:11-42]()`):
1. `overview` (`1`) — Overview dashboard, efficiency scorecard, and activity heatmap.
2. `sessions` (`2`) — Session ledger and inspection.
3. `pullRequests` (`3`) — Git-correlated pull request insights.
4. `spend` (`4`) — Cost breakdown, stacked bars, Sankey flow, and punchcards.
5. `optimize` (`5`) — Waste detection, findings, and applied fixes.
6. `models` (`6`) — Model usage lenses and audits.
7. `compare` (`7`) — Model comparison and context analysis.
8. `plans` (`8`) — Plans, budgets, and quota tracking.
9. `settings` (`,`) — Configuration and preferences.
10. `plugins` (`.`) — Provider plugin management.

```mermaid
graph TD
    Shell["AppShell Container"] --> Sidebar["SidebarComponent (Sidebar.tsx)"]
    Shell --> TopBar["TopBarComponent (TopBar.tsx)"]
    Shell --> Body["Active Section Body"]
    Sidebar --> NavList["NAV_ITEMS Array"]
    NavList --> OnNavigate["onNavigate(Section ID)"]
    OnNavigate --> Body
    
    Sources["Sources: app/renderer/components/Sidebar.tsx:1-194"]
```

> Sources: `[app/renderer/components/Sidebar.tsx:1-193](), [app/renderer/components/TopBar.tsx]()`

---

## 4. Core Sections and Dashboards

### Overview Section (`Overview.tsx`)
The `Overview` section (`[app/renderer/sections/Overview.tsx:1-289]()`) aggregates primary metrics, efficiency ratings, and usage summaries.
* **Efficiency Scorecard**: Calculates a 0-100 composite score weighting `oneShotRate`, `cacheHitPercent`, and `retryTax` (`[app/renderer/sections/Overview.tsx:57-96]()`).
* **Cost Per Outcome**: Correlates session spend with git commits and productive vs. reverted/abandoned workflows (`[app/renderer/sections/Overview.tsx:99-134]()`).
* **Activity Heatmap**: Visualizes temporal density across the selected period (`[app/renderer/components/ActivityHeatmap.tsx]()`).

### Spend Section (`Spend.tsx`)
The `Spend` section (`[app/renderer/sections/Spend.tsx:1-263]()`) analyzes cost distribution:
* **StackedBars**: Renders multi-series daily spend broken down by model family (`[app/renderer/components/StackedBars.tsx:1-109]()`).
* **Sankey Flow**: Visualizes model-to-project cost routing (`[app/renderer/components/Sankey.tsx]()`).
* **Spend Punchcard**: Correlates spend by hour of day and weekday (`[app/renderer/components/Punchcard.tsx]()`).

### Models Section (`Models.tsx`)
The `Models` section (`[app/renderer/sections/Models.tsx:1-363]()`) provides three distinct lenses:
1. **By Model (`model`)**: Aggregated token counts, costs, and savings per model (`[app/renderer/sections/Models.tsx:80-121]()`).
2. **By Task (`task`)**: Model distribution grouped by task categories (`coding`, `debugging`, etc.).
3. **Audit (`audit`)**: Detailed inspection of raw vs. normalized tokens, reasoning tokens, and cache creation/read throughput (`[app/renderer/sections/Models.tsx:131-168]()`).

### Optimize Section (`Optimize.tsx`)
The `Optimize` section (`[app/renderer/sections/Optimize.tsx:1-305]()`) presents optimization findings and remediation actions:
* **Waste Tab**: Lists actionable findings categorized by class (`fix`, `nudge`, `keep`) with health scores (`[app/renderer/sections/Optimize.tsx:97-112]()`).
* **Reverts & Abandoned Tabs**: Summarizes spend lost to unproductive sessions.
* **Fixes Tab**: Tracks applied fixes and their realized token savings using verification verdicts (`worked`, `partial`, `no-effect`, `pending`) (`[app/renderer/sections/Optimize.tsx:132-154]()`).

```mermaid
graph TD
    NaturalLanguage["User Navigation & UI Actions"] --> CodeBridge["ipc.ts Bridge Wrappers"]
    CodeBridge --> Polled["usePolled.ts Hook"]
    Polled --> OverviewSec["Overview.tsx (Overview & Efficiency)"]
    Polled --> SpendSec["Spend.tsx (StackedBars & Sankey)"]
    Polled --> ModelsSec["Models.tsx (Model, Task, Audit Lenses)"]
    Polled --> OptimizeSec["Optimize.tsx (Waste, Reverts, Fixes)"]
    
    Sources["Sources: app/renderer/sections/Overview.tsx:1-154, app/renderer/sections/Spend.tsx:1-264, app/renderer/sections/Models.tsx:1-364, app/renderer/sections/Optimize.tsx:1-306"]
```

> Sources: `[app/renderer/sections/Overview.tsx:1-154](), [app/renderer/sections/Spend.tsx:1-263](), [app/renderer/sections/Models.tsx:1-363](), [app/renderer/sections/Optimize.tsx:1-305]()`

---

## 5. System to Code Entity Mapping

To bridge natural language concepts with underlying code entities, the following mapping defines how UI components correspond to module files and functions:

| UI System Component | File Path | Key Functions / Classes |
| :--- | :--- | :--- |
| **Sidebar Navigation** | `app/renderer/components/Sidebar.tsx` | `Sidebar()`, `CompanionSwitches()`, `SocialGlyphs()` |
| **Overview Dashboard** | `app/renderer/sections/Overview.tsx` | `Overview()`, `EfficiencyScorecard()`, `CostPerOutcome()` |
| **Spend Analysis** | `app/renderer/sections/Spend.tsx` | `Spend()`, `SpendContent()`, `SpendPunchcard()` |
| **Models Lenses** | `app/renderer/sections/Models.tsx` | `Models()`, `ModelsUsage()`, `AuditLens()`, `AuditTable()` |
| **Optimize Findings** | `app/renderer/sections/Optimize.tsx` | `Optimize()`, `OptimizeContent()`, `WasteRows()`, `AppliedFixRows()` |
| **Data Polling Hook** | `app/renderer/hooks/usePolled.ts` | `usePolled()`, `normalizeCliError()` |

```mermaid
graph TD
    UIOverview["UI: Overview Section"] --> CodeOverview["app/renderer/sections/Overview.tsx"]
    UISpend["UI: Spend Section"] --> CodeSpend["app/renderer/sections/Spend.tsx"]
    UIModels["UI: Models Lenses"] --> CodeModels["app/renderer/sections/Models.tsx"]
    UIOptimize["UI: Optimize Findings"] --> CodeOptimize["app/renderer/sections/Optimize.tsx"]
    UISidebar["UI: Sidebar Navigation"] --> CodeSidebar["app/renderer/components/Sidebar.tsx"]
    
    CodeOverview --> Hook["app/renderer/hooks/usePolled.ts"]
    CodeSpend --> Hook
    CodeModels --> Hook
    CodeOptimize --> Hook
    
    Hook --> IPC["app/renderer/lib/ipc.ts"]
    
    Sources["Sources: app/renderer/components/Sidebar.tsx, app/renderer/sections/Overview.tsx, app/renderer/sections/Spend.tsx, app/renderer/sections/Models.tsx, app/renderer/sections/Optimize.tsx, app/renderer/hooks/usePolled.ts"]
```

> Sources: `[app/renderer/components/Sidebar.tsx](), [app/renderer/sections/Overview.tsx](), [app/renderer/sections/Spend.tsx](), [app/renderer/sections/Models.tsx](), [app/renderer/sections/Optimize.tsx](), [app/renderer/hooks/usePolled.ts]()`

---

# Page: macOS Menubar Application

# macOS Menubar Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mac/Sources/CodeBurnMenubar/AppStore.swift](mac/Sources/CodeBurnMenubar/AppStore.swift)
- [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift](mac/Sources/CodeBurnMenubar/CodeBurnApp.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift](mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift)
- [mac/Sources/CodeBurnMenubar/Data/DataClient.swift](mac/Sources/CodeBurnMenubar/Data/DataClient.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift](mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift)
- [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift](mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift](mac/Sources/CodeBurnMenubar/Views/HeroSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift](mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift)
- [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift](mac/Sources/CodeBurnMenubar/Views/SettingsView.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift](mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift)
- [mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift](mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift)
- [mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift](mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift](mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift)

</details>



The CodeBurn macOS Menubar Application is a native Swift/SwiftUI application providing real-time tracking of AI coding expenditures, token usage, and optimization insights directly from the system status item [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:38-51](). It serves as a high-performance graphical companion to the `codeburn` CLI, coordinating background refreshes, resident subprocess connections, and native quota integrations.

### System Architecture

The application runs as a macOS accessory app (`LSUIElement = true`), rendering exclusively in the status bar without a Dock icon [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:119-120](). It utilizes SwiftUI for view composition and the `@Observable` macro in `AppStore` for fine-grained state reactivity [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50]().

#### Data Orchestration and Flow
The system bridges natural language user intent and system monitoring schedules to code execution entities:

1.  **Trigger**: Periodic timers or system wake notifications schedule refresh tasks [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:7-10]().
2.  **Execution**: `DataClient` routes status requests either through the resident `ServeConnection` subprocess or falls back to spawning `codeburn` via `CodeburnCLI` [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:152-168]().
3.  **Parsing & Caching**: Payload JSON is decoded into `MenubarPayload` structures and backed up via `MenubarStatusCache` [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:7-44]().
4.  **Presentation**: `AppStore` updates trigger hierarchical redraws across `MenuBarContent` and related SwiftUI views [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50](), [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-10]().

**Natural Language to Code Entity Space: Menubar Data Flow**
```mermaid
graph TD
    subgraph "System Event Space"
        LA["PeriodicTimer / SleepWake"]
    end

    subgraph "Code Entity Space"
        APP["AppDelegate"]
        STR["AppStore"]
        DC["DataClient"]
        SC["ServeConnection"]
        MSC["MenubarStatusCache"]
    end

    LA -- "triggers tick" --> APP
    APP -- "calls refresh()" --> STR
    STR -- "invokes fetch()" --> DC
    DC -- "routes via" --> SC
    SC -- "reads/writes" --> MSC
```
Sources: [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:53-88](), [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:58-85](), [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:7-15]()

### Subsystem Overviews and Child Pages

The menubar architecture is divided into specialized modules detailed in the following child pages:

- **App Lifecycle and State Management**: Covers `CodeBurnApp`/`AppDelegate` registration, `AppStore` state containers, `PayloadCacheKey` sharding, refresh cadences, and sleep/wake power management. For details, see [App Lifecycle and State Management](#5.2.1).
- **Menubar UI Views**: Outlines SwiftUI view structures including `MenuBarContent`, `AgentTabStrip`, `HeroSection`, `HeatmapSection`, `FindingsSection`, `SettingsView`, and `ThemeState`. For details, see [Menubar UI Views](#5.2.2).
- **Data Layer, Serve Connection, and Credentials**: Details `DataClient`, the resident `ServeConnection` subprocess, `MenubarStatusCache`, schema definitions in `MenubarPayload`, and credential management for provider subscriptions. For details, see [Data Layer, Serve Connection, and Credentials](#5.2.3).
- **Capacity Dock (macOS)**: Explains `CapacityDockController`, `CapacityDockView`, provider quota bindings, and pointer coalescing. For details, see [Capacity Dock (macOS)](#5.2.4).
- **macOS Installation and Updates**: Documents packaging scripts, `UpdateChecker`, quarantine handling, and release workflows. For details, see [macOS Installation and Updates](#5.2.5).

Sources: [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:38-51](), [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50](), [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-66](), [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:7-15]()

### Code Entity Mapping

The following table associates architectural roles with primary Swift code entities:

| Architectural Role | Code Entity | Primary Methods / Properties |
| :--- | :--- | :--- |
| **Application Entry** | `CodeBurnApp` | `@main`, `body` [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:37-51]() |
| **Lifecycle Delegate** | `AppDelegate` | `applicationDidFinishLaunching`, `applicationWillTerminate` [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:53-107]() |
| **State Container** | `AppStore` | `@Observable class AppStore`, `refresh()` [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50]() |
| **CLI Bridge** | `DataClient` | `fetch()`, `statusSubcommand()` [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-85]() |
| **Subprocess Manager** | `ServeConnection` | `request()`, `ensureStarted()`, `shutdown()` [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:160-161]() |
| **Badge Persistence** | `MenubarStatusCache` | `readBadgePayload()`, `writeStatus()` [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:7-44]() |

**Architecture to Code Entity Sequence**
```mermaid
sequenceDiagram
    participant D as DispatchTimer
    participant A as AppDelegate
    participant S as AppStore
    participant DC as DataClient
    participant SC as ServeConnection

    D->>A: "Timer Tick"
    A->>S: "refresh()"
    S->>DC: "fetch(period, provider)"
    DC->>SC: "request(args)"
    SC-->>DC: "MenubarPayload JSON"
    DC-->>S: "Decoded Payload"
    S-->>S: "Update @Observable State"
```
Sources: [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:75-88](), [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50](), [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:58-92]()

---

# Page: App Lifecycle and State Management

# App Lifecycle and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mac/Sources/CodeBurnMenubar/AppStore.swift](mac/Sources/CodeBurnMenubar/AppStore.swift)
- [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift](mac/Sources/CodeBurnMenubar/CodeBurnApp.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift](mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift)
- [mac/Sources/CodeBurnMenubar/Data/DataClient.swift](mac/Sources/CodeBurnMenubar/Data/DataClient.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift](mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift)
- [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift)
- [mac/Sources/CodeBurnMenubar/Data/UsageRefreshCadence.swift](mac/Sources/CodeBurnMenubar/Data/UsageRefreshCadence.swift)
- [mac/Sources/CodeBurnMenubar/RefreshCadence.swift](mac/Sources/CodeBurnMenubar/RefreshCadence.swift)
- [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift](mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift](mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift](mac/Sources/CodeBurnMenubar/Views/HeroSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift](mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift)
- [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift](mac/Sources/CodeBurnMenubar/Views/SettingsView.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CodeburnCLIPathTests.swift](mac/Tests/CodeBurnMenubarTests/CodeburnCLIPathTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift](mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift)
- [mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift](mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift)
- [mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift](mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/RefreshCadenceTests.swift](mac/Tests/CodeBurnMenubarTests/RefreshCadenceTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift](mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift)
- [mac/Tests/CodeBurnMenubarTests/UsageDataChangeGuardTests.swift](mac/Tests/CodeBurnMenubarTests/UsageDataChangeGuardTests.swift)

</details>



The CodeBurn macOS menubar application operates as a high-frequency observer of local AI development activity. It manages a complex lifecycle involving background polling, sleep/wake power management, and a reactive state container (`AppStore`) that synchronizes with the `codeburn` CLI via subprocesses and resident serve connections.

## CodeBurnApp and AppDelegate

The application entry point is `CodeBurnApp`, which utilizes `@NSApplicationDelegateAdaptor` to bind the `AppDelegate` lifecycle [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:37-39](). The app is configured as an `.accessory` application type, meaning it runs without a Dock icon or main window, existing exclusively as an NSStatusItem in the system menubar.

### Lifecycle Management and Sleep/Wake Handling
To balance real-time cost tracking with battery conservation, the application manages process termination and power transitions explicitly:
*   **Termination Prevention**: It disables sudden termination via `ProcessInfo.processInfo.disableSuddenTermination()` during startup [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:135-136]().
*   **App Nap Optimization**: Unlike legacy versions, the app does *not* hold a permanent activity assertion over its entire lifetime. Holding a permanent assertion opted out of App Nap entirely, causing high CPU usage on battery and when displays were turned off [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:137-143](). Instead, short `.background` activity assertions are held only while an active fetch is in flight.
*   **Display Sleep Awareness**: `AppDelegate` tracks whether displays are asleep. When displays are asleep, periodic background refresh ticks skip spawning Node processes entirely, as the menubar is invisible and fetches would waste resources [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:66-69]().
*   **Cleanup**: `applicationWillTerminate(_:)` reaps active subprocesses via `ServeChildRegistry.shared.reapAll()` and shuts down the resident connection `ServeConnection.shared.shutdown()` [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:90-95]().

**Startup and Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant OS as "macOS"
    participant App as "CodeBurnApp"
    participant Del as "AppDelegate"
    participant Conn as "ServeConnection"
    participant Store as "AppStore"

    OS->>App: "Launch"
    App->>Del: "applicationDidFinishLaunching"
    activate Del
    Del->>Del: "ProcessInfo.automaticTerminationSupportEnabled = false"
    Del->>Conn: "ensureStarted()"
    Del->>Store: "refreshQuietly() / refresh()"
    Del->>Del: "startRefreshLoop()"
    deactivate Del
    Note over Del,OS: "Display sleep / Wake notifications adjust polling"
```
Sources: [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:37-148]()

---

## AppStore and PayloadCacheKey State Management

The `AppStore` class is a `@MainActor`-isolated, `@Observable` state container [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50]() that coordinates UI selections and caches data payloads fetched from the CLI.

### PayloadCacheKey Definition
To support rapid switching between different scopes, periods, providers, days, and Claude configuration sources without unnecessary re-fetches, payloads are keyed using the `PayloadCacheKey` structure [mac/Sources/CodeBurnMenubar/AppStore.swift:18-46]().

```swift
struct PayloadCacheKey: Hashable {
    let scope: MenubarScope
    let period: Period
    let provider: ProviderFilter
    let day: String?
    let days: Set<String>
    let claudeConfigSourceId: String?
    // ...
}
```

This struct normalizes single-day versus multi-day selections into a unified cache key, ensuring that metrics like daily heatmaps and model breakdowns retrieve the exact query parameter representation used by `DataClient.statusSubcommand` [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:104-137]().

### Caching Rules and TTL
*   **Cache TTL**: Cached payloads are considered fresh for `cacheTTLSeconds = 30` [mac/Sources/CodeBurnMenubar/AppStore.swift:4]().
*   **Contradiction Checking**: When scoped payloads (e.g., a specific provider filter) return zero cost while the all-provider summary indicates active spend, `AppStore` detects the contradiction (`providerPayloadContradictsAllForTesting`) and forces an interactive refresh rather than displaying stale or zeroed metrics [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift:95-128]().

**State Management and Caching Architecture**
```mermaid
graph TD
    subgraph "Reactive State Container"
        STORE["AppStore (@Observable)"]
        KEY["PayloadCacheKey (scope, period, provider, day, days)"]
        STORE --> |"keys cache by"| KEY
    end

    subgraph "Data Client Layer"
        DC["DataClient.fetch()"]
        SC["ServeConnection.shared.request()"]
        CLI["codeburn CLI subprocess"]
        DC --> |"prefers resident"| SC
        SC --> |"fallback spawn"| CLI
    end

    UI["SwiftUI Views (MenuBarContent.swift)"] --> |"observes"| STORE
    STORE --> |"requests payload"| DC
```
Sources: [mac/Sources/CodeBurnMenubar/AppStore.swift:18-46](), [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-168]()

---

## Data Acquisition, CLI Bridge, and Security

The menubar communicates with the underlying Node.js CLI via `DataClient` [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-66](). To protect against shell injection and environment path issues, command execution is strictly sandboxed.

### Subcommand Routing and Path Resolution
*   **No Shell Interpretation**: `CodeburnCLI` constructs process arguments directly (`Process.executableURL = URL(fileURLWithPath: "/usr/bin/env")`), eliminating shell-injection vulnerabilities [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:7]().
*   **PATH Augmentation**: GUI-launched macOS apps inherit a minimal default `PATH`. `CodeburnCLI.userNodePaths` automatically discovers Node installations across Volta, nvm, npm-global, asdf, mise shims, and Nix profiles (`/etc/profiles/per-user/`, `~/.nix-profile`) to ensure the `codeburn` CLI and `node` runtime can always be located [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:17-73]().
*   **Concurrency Limiting**: `DataClient` uses an internal `spawnLimiter` (`maxConcurrentSpawns = 6`) to prevent wake-bursts from spawning dozens of concurrent Node processes [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:9](), [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:147]().

Sources: [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-168](), [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:7-138]()

---

## Status Cache and Cold-Start Backstop

To prevent empty UI states on application startup before the first background poll completes, the menubar utilizes `MenubarStatusCache` [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:7-15]().

*   **Persistence**: Upon every successful data fetch, the app writes the serialized `MenubarPayload` to `~/.cache/codeburn/menubar-status.json` with strict file permissions (`0o600`) [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:40-43]().
*   **Fallback Hydration**: On application relaunch, `MenubarStatusCache.readBadgePayload` reads back the cached JSON and file modification time (`mtime`), providing immediate metric visibility while asynchronous refresh tasks execute [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:26-38]().

Sources: [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:7-44]()

---

# Page: Menubar UI Views

# Menubar UI Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mac/Sources/CodeBurnMenubar/AppStore.swift](mac/Sources/CodeBurnMenubar/AppStore.swift)
- [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift](mac/Sources/CodeBurnMenubar/CodeBurnApp.swift)
- [mac/Sources/CodeBurnMenubar/CurrencyState.swift](mac/Sources/CodeBurnMenubar/CurrencyState.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift](mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift)
- [mac/Sources/CodeBurnMenubar/Data/DataClient.swift](mac/Sources/CodeBurnMenubar/Data/DataClient.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift](mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift)
- [mac/Sources/CodeBurnMenubar/Data/ProviderStripPagingState.swift](mac/Sources/CodeBurnMenubar/Data/ProviderStripPagingState.swift)
- [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift)
- [mac/Sources/CodeBurnMenubar/Theme/Theme.swift](mac/Sources/CodeBurnMenubar/Theme/Theme.swift)
- [mac/Sources/CodeBurnMenubar/Theme/ThemeState.swift](mac/Sources/CodeBurnMenubar/Theme/ThemeState.swift)
- [mac/Sources/CodeBurnMenubar/Views/FindingsSection.swift](mac/Sources/CodeBurnMenubar/Views/FindingsSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift](mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift](mac/Sources/CodeBurnMenubar/Views/HeroSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift](mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift)
- [mac/Sources/CodeBurnMenubar/Views/PeriodSegmentedControl.swift](mac/Sources/CodeBurnMenubar/Views/PeriodSegmentedControl.swift)
- [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift](mac/Sources/CodeBurnMenubar/Views/SettingsView.swift)
- [mac/Tests/CodeBurnMenubarTests/AgentTabProviderVisibilityTests.swift](mac/Tests/CodeBurnMenubarTests/AgentTabProviderVisibilityTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift](mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift)
- [mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift](mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift)
- [mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift](mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ProviderStripPagingStateTests.swift](mac/Tests/CodeBurnMenubarTests/ProviderStripPagingStateTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift](mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift)

</details>



The CodeBurn macOS application provides a high-density, interactive dashboard via a native SwiftUI menubar interface. This page documents the view hierarchy, data flow, and specialized UI components that render the parsed session data and insights.

## View Hierarchy and Data Flow

The menubar UI is structured as a vertical stack of specialized sections within a `VStack` inside `MenuBarContent` [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-10](). Data is propagated from the `AppStore` (the central `@Observable` state container) via the SwiftUI `@Environment` [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50](), [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:6]().

### Hierarchy Overview
1.  **Header**: App branding and update notifications [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:10]().
2.  **AgentTabStrip**: Horizontal provider filtering (Claude, Cursor, etc.) [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:15]().
3.  **HeroSection**: Primary KPIs (Cost, Calls, Sessions) [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:22]().
4.  **PeriodSegmentedControl**: Time-range filtering (Today, 7D, 30D, Month, All) [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:32]().
5.  **HeatmapSection**: Swappable visualizations (Trends, Forecast, Pulse, Plan) [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:39-42]().
6.  **ActivitySection**: Project-level breakdown [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:44]().
7.  **ModelsSection**: Model-level cost and token breakdown [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:46]().
8.  **FindingsSection**: AI-generated optimization tips [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:51]().
9.  **FooterBar**: App settings and external links [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:93]().

### Data Flow Diagram: Natural Language to Code Entities

The following diagram maps user interface concepts to the specific SwiftUI views and data structures that implement them.

**UI Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Tabs at the top""]
        B[""Big dollar amount""]
        C[""Daily bar chart""]
        D[""Project list""]
        E[""Loading spinner""]
    end

    subgraph "Code Entity Space"
        A --> AgentTabStrip["AgentTabStrip.swift"]
        B --> HeroSection["HeroSection.swift"]
        C --> HeatmapSection["HeatmapSection.swift"]
        D --> ActivitySection["ActivitySection.swift"]
        E --> BurnLoadingOverlay["MenuBarContent.swift:BurnLoadingOverlay"]
    end

    subgraph "Data Sources"
        AppStore["AppStore.swift"]
        Payload["MenubarPayload"]
        AppStore --> AgentTabStrip
        AppStore --> HeroSection
        Payload --> HeatmapSection
        Payload --> ActivitySection
    end
```
Sources: [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-88](), [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50]()

---

## Primary Layout Components

### MenuBarContent
The root popover view. It manages the global layout and handles the "Empty State" logic when a specific provider has no data for a selected period [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-110](). It also manages the `BurnLoadingOverlay` and `FetchErrorOverlay` which are triggered when data is missing or loading fails [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:61-86]().

### AgentTabStrip
A horizontal scrollable view containing tab buttons that filter the entire dashboard by provider (e.g., Claude, Cursor, Codex, etc.).
*   **Visibility Logic**: Tabs are shown when cached providers are present or when the daily payload contains detected providers [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:125-132]().
*   **Data Binding**: Selection updates `store.selectedProvider`, triggering targeted data refreshes [mac/Sources/CodeBurnMenubar/AppStore.swift:51]().

### PeriodSegmentedControl
A custom segment control for switching the time window of the data (`today`, `sevenDays`, `thirtyDays`, `month`, `all`) [mac/Sources/CodeBurnMenubar/Views/PeriodSegmentedControl.swift:1-30]().

Sources: [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift:5-134](), [mac/Sources/CodeBurnMenubar/AppStore.swift:48-75]()

---

## Visualization Sections

### HeatmapSection
This section implements an `InsightPillSwitcher` to toggle between different analytical visualization modes [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:39-48]().

| View Mode | Implementation | Description |
| :--- | :--- | :--- |
| **Trend** | `TrendInsight` | A multi-day bar chart showing daily spend or token usage [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:95]() |
| **Calendar** | `ContributionHeatmapInsight` | GitHub-style contribution heat map grid [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:96]() |
| **Forecast** | `ForecastInsight` | Projects future burn based on recent velocity [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:97]() |
| **Pulse** | `PulseInsight` | Efficiency KPIs like cache hit rate and token efficiency [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:98]() |
| **Stats** | `StatsInsight` | Summary statistical metrics [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:99]() |
| **Optimize** | `OptimizeInsight` | Waste metrics and cost-saving opportunities [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:100]() |
| **Plan** | `PlanInsight` / Provider specific | Live subscription quota and credit tracking [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:81-94]() |

### Visual Data Flow Diagram

```mermaid
graph LR
    subgraph "Input Data"
        D["DailyHistoryEntry"]
    end

    subgraph "Visual Logic"
        TS["computeTrendStats"]
        TB["buildTrendBars"]
    end

    subgraph "UI Entities"
        TC["TrendInsight"]
        CS["ContributionHeatmapInsight"]
    end

    D --> TB
    TB --> TS
    TS --> TC
    D --> CS
```
Sources: [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift:39-103]()

---

## Breakdown Sections

### HeroSection
Renders primary KPI aggregates at the top of the popover view, presenting either cost formatted in currency or token totals based on `store.displayMetric` [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift:3-105](). It also surfaces threshold alerts like `isOverDailyBudget` [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift:56-67]() and local-model savings captions [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift:81-89]().

### FindingsSection
Renders optimization findings and actionable suggestions derived from the CLI analysis engine [mac/Sources/CodeBurnMenubar/Views/FindingsSection.swift:1-50]().

Sources: [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift:3-151](), [mac/Sources/CodeBurnMenubar/Views/FindingsSection.swift:1-100]()

---

## SettingsView and Theme State

### SettingsView
A system settings-style window hosting a split pane interface with a fixed-width sidebar for categories and provider panes, driving detail panes via `store.settingsTab` [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift:8-98]().

### Theme State
`ThemeState` manages UI color accents and presets across views, binding directly with `AppStore.accentPreset` [mac/Sources/CodeBurnMenubar/AppStore.swift:77-79]().

Sources: [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift:1-163](), [mac/Sources/CodeBurnMenubar/AppStore.swift:70-90]()

---

# Page: Data Layer, Serve Connection, and Credentials

# Data Layer, Serve Connection, and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codeburn-desktop-wireframes.html](codeburn-desktop-wireframes.html)
- [docs/design/codeburn-desktop.md](docs/design/codeburn-desktop.md)
- [mac/Sources/CodeBurnMenubar/AppStore.swift](mac/Sources/CodeBurnMenubar/AppStore.swift)
- [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift](mac/Sources/CodeBurnMenubar/CodeBurnApp.swift)
- [mac/Sources/CodeBurnMenubar/Data/CapacityDockProviderQuotaService.swift](mac/Sources/CodeBurnMenubar/Data/CapacityDockProviderQuotaService.swift)
- [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift](mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift)
- [mac/Sources/CodeBurnMenubar/Data/ClaudeSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/ClaudeSubscriptionService.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift](mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodexCredentialStore.swift](mac/Sources/CodeBurnMenubar/Data/CodexCredentialStore.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodexSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/CodexSubscriptionService.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodexUsage.swift](mac/Sources/CodeBurnMenubar/Data/CodexUsage.swift)
- [mac/Sources/CodeBurnMenubar/Data/CursorSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/CursorSubscriptionService.swift)
- [mac/Sources/CodeBurnMenubar/Data/DataClient.swift](mac/Sources/CodeBurnMenubar/Data/DataClient.swift)
- [mac/Sources/CodeBurnMenubar/Data/GeminiQuotaPresentation.swift](mac/Sources/CodeBurnMenubar/Data/GeminiQuotaPresentation.swift)
- [mac/Sources/CodeBurnMenubar/Data/GeminiSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/GeminiSubscriptionService.swift)
- [mac/Sources/CodeBurnMenubar/Data/GrokBuildSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/GrokBuildSubscriptionService.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift](mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift](mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift)
- [mac/Sources/CodeBurnMenubar/Data/ProviderConnectionCatalog.swift](mac/Sources/CodeBurnMenubar/Data/ProviderConnectionCatalog.swift)
- [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift)
- [mac/Sources/CodeBurnMenubar/Data/ZaiSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/ZaiSubscriptionService.swift)
- [mac/Sources/CodeBurnMenubar/Security/KeychainCredentialCache.swift](mac/Sources/CodeBurnMenubar/Security/KeychainCredentialCache.swift)
- [mac/Sources/CodeBurnMenubar/Security/SafeFile.swift](mac/Sources/CodeBurnMenubar/Security/SafeFile.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift](mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift](mac/Sources/CodeBurnMenubar/Views/HeroSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift](mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift)
- [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift](mac/Sources/CodeBurnMenubar/Views/SettingsView.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockProviderQuotaServiceTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockProviderQuotaServiceTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CodexPlanParsingTests.swift](mac/Tests/CodeBurnMenubarTests/CodexPlanParsingTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CodexResetCreditsTests.swift](mac/Tests/CodeBurnMenubarTests/CodexResetCreditsTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift](mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CredentialKeychainCacheRedTests.swift](mac/Tests/CodeBurnMenubarTests/CredentialKeychainCacheRedTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CredentialKeychainContinuityTests.swift](mac/Tests/CodeBurnMenubarTests/CredentialKeychainContinuityTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CursorQuotaTests.swift](mac/Tests/CodeBurnMenubarTests/CursorQuotaTests.swift)
- [mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift](mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift)
- [mac/Tests/CodeBurnMenubarTests/GeminiQuotaTests.swift](mac/Tests/CodeBurnMenubarTests/GeminiQuotaTests.swift)
- [mac/Tests/CodeBurnMenubarTests/GrokBuildSubscriptionServiceTests.swift](mac/Tests/CodeBurnMenubarTests/GrokBuildSubscriptionServiceTests.swift)
- [mac/Tests/CodeBurnMenubarTests/LiveKeychainCredentialCacheTests.swift](mac/Tests/CodeBurnMenubarTests/LiveKeychainCredentialCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift](mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ProviderConnectionCatalogTests.swift](mac/Tests/CodeBurnMenubarTests/ProviderConnectionCatalogTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift](mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ZaiQuotaTests.swift](mac/Tests/CodeBurnMenubarTests/ZaiQuotaTests.swift)
- [src/menubar-json.ts](src/menubar-json.ts)
- [src/usage-aggregator.ts](src/usage-aggregator.ts)
- [tests/menubar-json.test.ts](tests/menubar-json.test.ts)
- [tests/usage-aggregator-provider-scope.test.ts](tests/usage-aggregator-provider-scope.test.ts)
- [tests/usage-aggregator.test.ts](tests/usage-aggregator.test.ts)

</details>



This page details the specialized data architecture that bridges the Swift-based macOS menubar application (`CodeBurnMenubar`) and the TypeScript-based CodeBurn CLI. It covers high-frequency CLI bridging via `DataClient`, the background resident process managed by `ServeConnection`, caching layers like `MenubarStatusCache`, the canonical `MenubarPayload` schema, multi-provider subscription services (Claude, Codex, Copilot, Gemini, Grok, Zai, Cursor), Keychain credential sealing, and atomic disk safety via `SafeFile`.

## DataClient CLI Bridge and ServeConnection Resident Subprocess

The `DataClient` struct is the Swift utility that executes or communicates with the `codeburn` CLI to fetch usage snapshots [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-66](). Rather than spawning a fresh Node.js process on every 30-second refresh tick (which would introduce latency and heavy CPU overhead), the application coordinates through `ServeConnection`.

### ServeConnection Resident Subprocess
`ServeConnection` manages a resident `codeburn serve` subprocess [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](). 
* **Stdin/Stdout IPC**: Requests are transmitted over a JSON-lines or framed pipe connection to the resident Node process.
* **Warm-up & Fallback**: On cold starts, `ServeConnection.shared.ensureStarted()` launches the daemon [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:145-148](). If the resident process crashes or hangs, `DataClient` transparently falls back to spawning a one-shot process (`CodeburnCLI.makeProcess`) governed by `spawnLimiter` (capped at max concurrent spawns) [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:145-168]().
* **Warmth Tracker**: `SpawnWarmth` tracks whether a successful payload fetch has completed, adjusting timeout floors accordingly [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:14-17]().

```mermaid
graph TD
    subgraph "Swift App Process"
        A["AppStore / UI Timer"] --> B["DataClient.fetch()"]
        B --> C["ServeConnection.shared.request()"]
    end

    subgraph "Resident Subprocess"
        C -- "JSON-RPC / IPC Pipe" --> D["codeburn serve daemon"]
    end

    subgraph "Fallback Path"
        C -. "Timeout / Error" --> E["CodeburnCLI.makeProcess()"]
        E --> F["One-shot Node Process"]
    end

    style A stroke-width: 2px
    style D stroke-width: 2px
```
Sources: [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-168](), [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:145-148]()

---

## MenubarPayload Schema and MenubarStatusCache

### MenubarPayload Schema
`MenubarPayload` defines the canonical wire format returned by `codeburn status --format menubar-json` [mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:3-6]().

| Component | Description | Key Code Entities |
| :--- | :--- | :--- |
| **Current** | Aggregated metrics for the selected time window (cost, sessions, provider breakdowns). | `CurrentBlock` [mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:12]() |
| **Optimize** | Optimization engine findings, waste metrics, and potential savings. | `OptimizeBlock` [mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:13]() |
| **History** | Rolling daily breakdown array used for sparklines and heatmap rendering. | `HistoryBlock` [mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:14]() |
| **Combined / ClaudeConfigs** | Multi-device aggregation and Claude configuration selector metadata. | `CombinedUsage`, `ClaudeConfigSelector` [mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:15-16]() |

### MenubarStatusCache
`MenubarStatusCache` caches decoded payloads locally in memory and on disk, indexed by `PayloadCacheKey` (which encodes scope, period, provider filter, days, and Claude config source) [mac/Sources/CodeBurnMenubar/AppStore.swift:18-46](). It implements a 30-second TTL (`cacheTTLSeconds`) and validation checks to prevent stale or contradictory scoped slices from flashing incorrect zeros over active all-provider totals [mac/Sources/CodeBurnMenubar/AppStore.swift:4-16]().

Sources: [mac/Sources/CodeBurnMenubar/Data/MenubarPayload.swift:3-21](), [mac/Sources/CodeBurnMenubar/AppStore.swift:18-46]()

---

## Provider Subscription Services

CodeBurn interfaces with individual LLM provider APIs and local configuration stores to surface real-time subscription quotas, plan limits, and credit balances.

### Supported Subscription Services
* **Claude (`ClaudeCredentialStore` & `ClaudeSubscriptionService`)**: Reads OAuth credentials from `~/.claude/.credentials.json` or Keychain service `Claude Code-credentials`, managing token refreshes and rate-limit tiers without invalidating the CLI's login session [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift:23-38]().
* **Codex (`CodexCredentialStore` & `CodexSubscriptionService`)**: Tracks OpenAI/ChatGPT Plus/Team credits, usage windows, and rate limits [mac/Sources/CodeBurnMenubar/Data/CodexSubscriptionService.swift]().
* **Copilot (`CopilotSubscriptionService`)**: Queries GitHub Copilot subscription quotas and token allocations.
* **Gemini (`GeminiSubscriptionService`)**: Integrates with Google Code Assist quota APIs and presentation layers [mac/Sources/CodeBurnMenubar/Data/GeminiSubscriptionService.swift]().
* **Grok (`GrokBuildSubscriptionService`)**: Interfaces with xAI billing and tier usage endpoints [mac/Sources/CodeBurnMenubar/Data/GrokBuildSubscriptionService.swift]().
* **Zai (`ZaiSubscriptionService`)**: Tracks Zhipu/Zai API and subscription limits [mac/Sources/CodeBurnMenubar/Data/ZaiSubscriptionService.swift]().
* **Cursor (`CursorSubscriptionService`)**: Aggregates Cursor fast-request allocations and model usage [mac/Sources/CodeBurnMenubar/Data/CursorSubscriptionService.swift]().

```mermaid
graph TD
    subgraph "Subscription Subsystem"
        A["AppStore"] --> B["ClaudeSubscriptionService"]
        A --> C["CodexSubscriptionService"]
        A --> D["CursorSubscriptionService"]
        A --> E["GeminiSubscriptionService"]
        A --> F["GrokBuildSubscriptionService"]
        A --> G["ZaiSubscriptionService"]
        
        B --> H["ClaudeCredentialStore"]
        C --> I["CodexCredentialStore"]
    end

    subgraph "Credential Stores"
        H --> J["macOS Keychain / .credentials.json"]
        I --> J
    end

    style A stroke-width: 2px
    style J stroke-width: 2px
```
Sources: [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift:23-38](), [mac/Sources/CodeBurnMenubar/Data/ClaudeSubscriptionService.swift]()

---

## Keychain Caches and SafeFile

### Keychain Caches
Credential stores utilize a dual-tier caching strategy:
1. **In-Memory Cache**: Short-lived dictionary caches (`memoryCache`) protected by locks (`NSLock`) with strict TTLs to minimize Keychain prompt frequency [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift:39-42]().
2. **Keychain / Encrypted Sealing**: Sensitive tokens are persisted using `CodeBurnKeychainIdentity` helper wrappers interacting with Security APIs (`SecItemAdd`, `SecItemCopyMatching`) [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift:36-37]().

### SafeFile
File system caching and state storage (such as `SubscriptionSnapshotStore`) rely on `SafeFile` to guarantee atomic writes and protect against symlink attacks:
* **No Symlinks**: Refuses to follow symbolic links (`O_NOFOLLOW`).
* **Atomic Replacement**: Writes data to a temporary file in the target directory and executes an atomic `rename` operation.
* **Permissions**: Enforces strict POSIX file permission modes on created state files.

Sources: [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift:23-62](), [mac/Sources/CodeBurnMenubar/Security/SafeFile.swift]()

---

# Page: Capacity Dock (macOS)

# Capacity Dock (macOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/capacity-dock.jpg](assets/capacity-dock.jpg)
- [mac/Sources/CodeBurnMenubar/CapacityDockController.swift](mac/Sources/CodeBurnMenubar/CapacityDockController.swift)
- [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift](mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift)
- [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift](mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift)
- [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift](mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockGlanceTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockGlanceTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockPointerUpdateCoalescerTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockPointerUpdateCoalescerTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockPresentationTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockPresentationTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift)
- [src/context-tree.ts](src/context-tree.ts)
- [src/live-sessions.ts](src/live-sessions.ts)

</details>



The Capacity Dock is an interactive, floating companion widget in the macOS menubar application (`CodeBurnMenubar`) that provides real-time visibility into AI provider quotas, active session counts, today's usage stats, and granular detail popovers (glances). It operates as an uncompromised native macOS panel overlay (`CapacityDockPanel`) driven by Swift and SwiftUI, interacting closely with the local `AppStore` and background service bridges.

Sources: [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:1-48](), [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:1-56]()

---

## 1. Controller Architecture & Lifecycle (`CapacityDockController`)

`CapacityDockController` is the primary `@MainActor` coordinator for the dock [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:4-5]. It manages two distinct floating panels: the primary vertical/horizontal **rail panel** (`railPanel`) containing provider gauge rings, and the secondary **detail panel** (`detailPanel`) displaying the glance popover [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:10-11].

The controller listens to system notifications, preferences changes, display resizing, and screen wake states to trigger geometry re-layout:

*   **Preferences Observation**: Registers for `.capacityDockPreferencesDidChange` notifications via `NotificationCenter` to hot-reload sizing, theme, edge placement, and enabled states [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:52-58].
*   **Screen & Wake Handling**: Observes `NSApplication.didChangeScreenParametersNotification` and `NSWorkspace.screensDidWakeNotification` to reposition dock panels when displays are connected, disconnected, or awakened [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:59-72].
*   **Accessibility & Motion**: Tracks `NSWorkspace.accessibilityDisplayShouldReduceMotion` to immediately stop ongoing motion animations when "Reduce Motion" is enabled in system settings [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:73-91].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Preferences Changed"] --> B["System Screen Wake"]
        B --> C["Accessibility Reduce Motion"]
    end

    subgraph "Code Entity Space"
        D["CapacityDockController.swift"] --> E["preferencesDidChange()"]
        D --> F["reposition()"]
        D --> G["accessibilityDisplayOptionsDidChangeNotification"]
    end

    A -.-> D
    B -.-> D
    C -.-> D
```
Sources: [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:4-94]()

---

## 2. UI Metrics, Layout Geometry, and Performance (`CapacityDockView`)

To prevent the idle CPU usage spikes common in SwiftUI apps due to floating-point layout disagreements, every dimension in the dock is strictly quantized to whole integer points [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:49-56].

### Integral Point Alignment (`CapacityDockMetrics`)
Fractional scaling (such as scaling 88 points by 85%) produces floating-point bounds like `74.8`. SwiftUI's layout engine can perpetually disagree with the pixel-aligned window frame on every pass, driving idle CPU utilization to 5–7% [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:49-56]. `CapacityDockMetrics` solves this via the `points()` helper:

```swift
private static func points(_ base: CGFloat, _ scale: CGFloat) -> CGFloat {
    max(1, (base * scale).rounded())
}
```
Sources: [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:54-56](), [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:58-71]()

### Glance Popover Sighting (`detailHeight`)
The glance popover's height is strictly computed rather than dynamically fitted, summing explicit block heights (header, sessions, today stats, windows, notice banners, and connection action buttons) multiplied by the current display scale [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:81-116].

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Glance Popover Height Calculation"] --> S2["Header & Window Rows"]
        S2 --> S3["Today & Live Sessions Blocks"]
        S3 --> S4["Connection Status & Notice Banners"]
    end

    subgraph "Code Entity Space"
        E1["CapacityDockMetrics.swift"] --> E2["detailHeight(...)"]
        E2 --> E3["CapacityDockGlance.headersHeight"]
        E2 --> E4["CapacityDockConnectionAction.resolve()"]
    end

    S1 -.-> E1
```
Sources: [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:81-116]()

---

## 3. Preferences and Provider Catalog Mapping (`CapacityDockPreferences`)

The dock uses a robust value type model (`CapacityDockProvider`) rather than a rigid enum to represent providers, allowing seamless integration with the dynamic CodeBurn audited provider catalog [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:3-10].

### Multi-Row Provider Aggregation
Certain user-facing accounts span multiple rows in the CLI status payload. `CapacityDockProvider` maps single dock tiles to multiple CLI provider IDs so that aggregated quotas and usage numbers remain accurate [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:63-78]:

*   **Cursor**: Maps to both `cursor` (editor) and `cursor-agent` under a single subscription [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:68-69].
*   **Factory / Droid**: Maps the user tile to the underlying `droid` CLI record [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:70-72].
*   **ClinePass**: Sums usage across both `cline` (extension) and `cline-cli` [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:73-76].

Sources: [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:3-90]()

---

## 4. Pointer Update Coalescing and Monitoring (`CapacityDockPointerUpdateCoalescer`)

Hover detection, expansion triggers, and edge-docking interactions require smooth pointer tracking without overwhelming the runloop with high-frequency monitor events and polling fallbacks [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:1-5].

### `CapacityDockPointerUpdateCoalescer`
This struct coalesces pointer samples from event monitors and fallback pollers into at most one update per main-runloop turn [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:3-5]. Repeated coordinates or redundant poll duplicate points are suppressed:

*   `.scheduleDrain`: Scheduled when a novel pointer coordinate arrives while no drain is pending [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:8]().
*   `.coalesced`: Returned when subsequent coordinates arrive before the scheduled drain executes, updating the `pendingPoint` [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:9]().
*   `.duplicate`: Returned if the point matches `latestPoint` exactly [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:10]().

### `CapacityDockPointerMonitoringSession`
Manages generation tokens (`UInt`) to ensure that asynchronous callbacks or delayed drains queued by a stopped monitor cannot publish into a later session or contaminate current state [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:52-95].

Sources: [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:1-95]()

---

## 5. Glance Data and Today Integration

When hovering over a provider tile on the dock rail, the glance detail view requests today's usage metrics specific to that provider (`store.capacityDockToday(for: provider)`) rather than displaying machine-wide aggregates [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift:5-84]. 

Unit test suites validate that multi-row providers correctly aggregate token counts (input and output tokens, active session counts, and invocation call totals) across all associated payload identifiers [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift:85-161].

Sources: [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift:1-162]()

---

# Page: macOS Installation and Updates

# macOS Installation and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-menubar.yml](.github/workflows/release-menubar.yml)
- [SECURITY.md](SECURITY.md)
- [mac/Package.swift](mac/Package.swift)
- [mac/README.md](mac/README.md)
- [mac/Scripts/build-local.sh](mac/Scripts/build-local.sh)
- [mac/Scripts/package-app.sh](mac/Scripts/package-app.sh)
- [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift](mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift)
- [mac/Tests/CodeBurnMenubarTests/UpdateCheckerTests.swift](mac/Tests/CodeBurnMenubarTests/UpdateCheckerTests.swift)
- [src/menubar-installer.ts](src/menubar-installer.ts)
- [src/quota/codex.ts](src/quota/codex.ts)
- [src/quota/security.ts](src/quota/security.ts)
- [src/telemetry-snapshot.ts](src/telemetry-snapshot.ts)
- [tests/menubar-installer-windows.test.ts](tests/menubar-installer-windows.test.ts)
- [tests/menubar-installer.test.ts](tests/menubar-installer.test.ts)
- [tests/quota-codex-refresh.test.ts](tests/quota-codex-refresh.test.ts)
- [tests/telemetry-snapshot.test.ts](tests/telemetry-snapshot.test.ts)

</details>



The CodeBurn ecosystem provides a robust installation and update pipeline for both the Node.js CLI installer and the native Swift/SwiftUI macOS Menubar application. This page details the automation within `src/menubar-installer.ts`, the in-app update checking mechanism in `UpdateChecker.swift`, the build and packaging scripts (`package-app.sh`, `build-local.sh`), the SwiftPM configuration (`Package.swift`), and the release workflow.

## macOS Menubar Installer

The menubar application installation and updates are driven from the CLI via `codeburn menubar`, implemented in `src/menubar-installer.ts`.

### Platform Validation and Discovery
The installer ensures compatibility by verifying the operating system and environment before downloading assets:
- **Platform Check**: Restricts execution to `darwin` [src/menubar-installer.ts:25-25]().
- **Asset Resolution**: Resolves versioned release bundles matching `VERSIONED_ASSET_PATTERN` (`CodeBurnMenubar-v*.zip`) from GitHub Releases using direct asset URLs or falling back to the releases API [src/menubar-installer.ts:17-23]().
- **Proxy and Retry Support**: Handles enterprise proxies via `resolveProxyUrlForUrl` and provides transient error mitigation with exponential backoff (`ASSET_MAX_ATTEMPTS`, `ASSET_BASE_DELAY_MS`) [src/menubar-installer.ts:110-136]().

### Installation Workflow Steps
1. **Persistent CLI Tracking**: Records or looks up the persistent `codeburn` CLI path (`PERSISTED_CLI_PATH`) so background UI processes can reliably invoke data commands [src/menubar-installer.ts:38-40]().
2. **Download & Checksum**: Downloads the zip archive and its corresponding `.sha256` checksum, verifying integrity prior to extraction [src/menubar-installer.ts:47-47]().
3. **Quarantine Removal**: Executes `/usr/bin/xattr -dr com.apple.quarantine` on the unpacked `.app` bundle to prevent macOS Gatekeeper from blocking initial execution.
4. **Process Replacement**: Moves the bundle to `~/Applications`, terminating any running instances prior to replacement [src/menubar-installer.ts:21-24]().

### Installation Logic Flow

"Installation Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Resolve Release Assets"]
        B["Download & Verify Checksum"]
        C["Clear Quarantine Attribute"]
        D["Install to Application Directory"]
    end

    subgraph "Code Entity Space (menubar-installer.ts)"
        A1["resolveVersionedMenubarReleaseAssets()"]
        B1["downloadToFile() & verifyChecksum()"]
        C1["runCommand('/usr/bin/xattr', ...)"]
        D1["installMenubarApp()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 --> B1
    B1 --> C1
    C1 --> D1
```
Sources: [src/menubar-installer.ts:17-47](), [src/menubar-installer.ts:110-136]()

---

## In-App Update Checker

Once running, the native menubar app tracks updates independently through the `UpdateChecker` class defined in `mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift`.

### Version Comparison & CLI Compatibility
- **Polling Cadence**: Evaluates update status every 48 hours (`checkIntervalSeconds`), persisting timestamps and cached versions in `UserDefaults` [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift:5-8]().
- **CLI Version Gate**: Ensures the installed CLI meets the minimum version requirement (`minCliVersionForUpdate = "0.9.9"`) required to properly support `menubar --force` updates [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift:11-15]().
- **Failure Handling**: Tracks failure stages (`UpdateFailureStage`: `.check`, `.cliUpdate`, `.menubarUpdate`) to present clear badges and retry options in the UI [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift:17-44]().

### Update Mechanism Interaction

"Update Mechanism Interaction"
```mermaid
sequenceDiagram
    participant UI as MenuBarContent.swift
    participant UC as UpdateChecker (Swift)
    participant CLI as menubar-installer.ts (Node)
    participant GH as GitHub Releases API

    UC->>GH: GET /releases
    GH-->>UC: Release JSON Array
    UC->>UC: cliTooOldForUpdate check
    UI->>UC: performUpdate()
    UC->>CLI: spawn("codeburn menubar --force")
    CLI->>GH: Download zip & checksum
    CLI->>CLI: verifyChecksum() & xattr remove
    CLI->>UC: Terminate existing process
    CLI->>CLI: Replace bundle in ~/Applications
    CLI->>UI: Launch updated app instance
```
Sources: [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift:11-168](), [src/menubar-installer.ts:17-47]()

---

## Build, Packaging, and Local Tooling

The application relies on shell scripts and Swift Package Manager manifests to manage compilation targets and universal binaries.

### Package Configuration (`Package.swift`)
The SwiftPM manifest configures the executable target `CodeBurnMenubar`, linking SQLite3 and establishing a deployment target floor of macOS 14.0 (Sonoma) to match `Info.plist` requirements [mac/Package.swift:1-39]().

### Packaging Script (`package-app.sh`)
The universal packaging script (`mac/Scripts/package-app.sh`) performs the following steps:
1. **Universal Build**: Compiles dual-architecture binaries (`arm64` and `x86_64`) via `swift build -c release --arch arm64 --arch x86_64` [mac/Scripts/package-app.sh:34-35]().
2. **Bundle Construction**: Creates `CodeBurnMenubar.app`, populating `Contents/MacOS` and `Contents/Resources` with icons, licenses, Info.plist, and resource bundles [mac/Scripts/package-app.sh:44-115]().
3. **Signing & Verification**: Applies ad-hoc or identity-based codesigning (`codesign`), verifies deployment targets using `vtool`, and ensures no incompatible libraries (`libswift_errno.dylib`) are linked [mac/Scripts/package-app.sh:117-149]().
4. **Archive & Checksum**: Compresses the bundle using `ditto` and computes SHA-256 checksums [mac/Scripts/package-app.sh:151-160]().

### Local Build Alternatives (`build-local.sh`)
For contributors building on macOS 14 (Sonoma) without Xcode 16, `build-local.sh` targets standalone Swift 6 toolchains and handles SDK-specific `@MainActor` annotations [mac/README.md:33-54]().

### Build and Distribution Architecture

"Build and Release Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Compile Universal Binary"]
        B["Assemble App Bundle"]
        C["Sign & Verify Binary"]
        D["Zip & Compute Checksum"]
    end

    subgraph "Code Entity Space (package-app.sh)"
        A1["swift build --arch arm64 --arch x86_64"]
        B1["mkdir & cp Contents/MacOS & Resources"]
        C1["codesign --deep & vtool minos check"]
        D1["ditto -c -k & shasum -a 256"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 --> B1
    B1 --> C1
    C1 --> D1
```
Sources: [mac/Scripts/package-app.sh:34-160](), [.github/workflows/release-menubar.yml:1-75]()

### Release Workflow
Automated GitHub Actions workflow (`.github/workflows/release-menubar.yml`) triggers on `mac-v*` tags, executing `package-app.sh` and publishing distributable artifacts to GitHub Releases [.github/workflows/release-menubar.yml:1-75]().

---

# Page: Windows Tray Application (Tauri)

# Windows Tray Application (Tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-menubar-windows.yml](.github/workflows/release-menubar-windows.yml)
- [.github/workflows/windows-menubar-ci.yml](.github/workflows/windows-menubar-ci.yml)
- [windows/DEVELOPMENT.md](windows/DEVELOPMENT.md)
- [windows/src-tauri/src/dock.rs](windows/src-tauri/src/dock.rs)
- [windows/src-tauri/src/lib.rs](windows/src-tauri/src/lib.rs)
- [windows/src-tauri/src/telemetry.rs](windows/src-tauri/src/telemetry.rs)
- [windows/src/Dock.tsx](windows/src/Dock.tsx)
- [windows/src/components/TelemetryNotice.tsx](windows/src/components/TelemetryNotice.tsx)
- [windows/src/dock.css](windows/src/dock.css)
- [windows/src/dockGeometry.ts](windows/src/dockGeometry.ts)
- [windows/src/lib/dockPrefs.ts](windows/src/lib/dockPrefs.ts)
- [windows/src/lib/glance.ts](windows/src/lib/glance.ts)
- [windows/src/lib/quota.ts](windows/src/lib/quota.ts)
- [windows/src/lib/telemetry.ts](windows/src/lib/telemetry.ts)
- [windows/src/settings/GeneralPane.tsx](windows/src/settings/GeneralPane.tsx)
- [windows/src/settings/ProviderPane.tsx](windows/src/settings/ProviderPane.tsx)

</details>



## Purpose and Scope

The `windows/` directory houses a Tauri 2.x tray application that surfaces CodeBurn in the Windows notification area [windows/DEVELOPMENT.md:3-5](). It serves as the Windows mirror of the native macOS menubar application (`../mac/`), sharing design tokens [windows/DEVELOPMENT.md:3-5]() via `tokens.json` [windows/DEVELOPMENT.md:33]() and mirroring its layout, colors, and capabilities. 

This parent page provides a high-level overview of the Windows Tauri architecture, dividing responsibilities between the Rust backend (`windows/src-tauri/`) and the React TypeScript frontend (`windows/src/`) [windows/DEVELOPMENT.md:20-33](). For deep technical details, refer to the child pages:
- [Tauri Backend and Capacity Dock](#5.3.1)
- [Windows Frontend UI](#5.3.2)

```mermaid
graph TD
    sub53["Windows Tray Application (Tauri)"] --> sub531["Tauri Backend & Capacity Dock (#5.3.1)"]
    sub53["Windows Tray Application (Tauri)"] --> sub532["Windows Frontend UI (#5.3.2)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Windows Tauri Subsystem Organization*

**Sources:** `windows/DEVELOPMENT.md:1-35`

---

## Big Picture: Rust Backend and React Frontend

The application architecture cleanly separates native system integration, process management, and CLI bridging (handled by Rust) from the interactive popover UI, Capacity Dock, and settings panes (rendered in a WebView2 React container). 

The Rust core initializes application state (`AppState`), manages single-instance relaunches (`SecondLaunch`), implements the window geometry and user32 click-through for the Capacity Dock (`dock.rs`), and securely invokes the underlying `codeburn` CLI binary with argument validation (`cli.rs`). The React frontend listens to Tauri events, manages local UI state, and synchronizes preferences (`dockPrefs.ts`, `appSettings.ts`) and quota subscriptions (`quota.ts`).

```mermaid
graph TD
    CLI["codeburn CLI Binary"] -->|"argv-validated stdout/stderr"| Rust["Rust Tauri Backend windows/src-tauri/src/lib.rs"]
    Rust -->|"IPC Tauri Commands & Events"| Webview["WebView2 React Frontend windows/src/"]
    Webview -->|"User Actions & Prefs"| Rust

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Tauri IPC Data Flow and CLI Bridge*

**Sources:** `windows/src-tauri/src/lib.rs:1-74`, `windows/DEVELOPMENT.md:17-34`

---

## 5.3.1 Tauri Backend and Capacity Dock

The Rust backend handles system-level integrations required for a robust Windows tray application. It manages the Tauri application run entrypoint, maintains shared thread-safe state (`AppState`), intercepts second launches via the single-instance plugin (`SecondLaunch`), and computes precise window metrics and user32 hit-testing for the Capacity Dock (`dock.rs`). Additionally, it handles background usage polling, OAuth quota checks for providers like Claude (`plan.rs`), currency conversion caching (`fx.rs`), anonymous consent-gated telemetry (`telemetry.rs`), and auto-updates (`update.rs`).

For detailed technical specifications, code layouts, and implementation patterns, see [Tauri Backend and Capacity Dock](#5.3.1).

**Sources:** `windows/src-tauri/src/lib.rs:1-153`, `windows/src-tauri/src/dock.rs:1-30`, `windows/DEVELOPMENT.md:20-34`

---

## 5.3.2 Windows Frontend UI

The React frontend (`windows/src/`) provides the user-facing interface inside the Tauri webview. It includes the popover dashboard, the interactive Capacity Dock (`Dock.tsx`), comprehensive settings panes (General, Providers, Advanced), live quota and glance subscriptions (`quota.ts`, `glance.ts`), and preference management (`dockPrefs.ts`, `appSettings.ts`). Styled using shared CSS design tokens and dark graphite/glass themes (`dock.css`), it mirrors the native macOS experience while adapting to Windows-specific constraints and UI paradigms.

For detailed component structures, state hooks, and styling guidelines, see [Windows Frontend UI](#5.3.2).

**Sources:** `windows/src/Dock.tsx:1-42`, `windows/src/dock.css:1-36`, `windows/src/settings/GeneralPane.tsx:1-36`, `windows/src/lib/quota.ts:1-15`

---

# Page: Tauri Backend and Capacity Dock

# Tauri Backend and Capacity Dock

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-menubar-windows.yml](.github/workflows/release-menubar-windows.yml)
- [.github/workflows/windows-menubar-ci.yml](.github/workflows/windows-menubar-ci.yml)
- [windows/DEVELOPMENT.md](windows/DEVELOPMENT.md)
- [windows/src-tauri/src/dock.rs](windows/src-tauri/src/dock.rs)
- [windows/src-tauri/src/lib.rs](windows/src-tauri/src/lib.rs)
- [windows/src-tauri/src/refresh.rs](windows/src-tauri/src/refresh.rs)
- [windows/src-tauri/src/session.rs](windows/src-tauri/src/session.rs)
- [windows/src-tauri/src/telemetry.rs](windows/src-tauri/src/telemetry.rs)
- [windows/src-tauri/src/tray_status.rs](windows/src-tauri/src/tray_status.rs)
- [windows/src-tauri/src/update.rs](windows/src-tauri/src/update.rs)
- [windows/src-tauri/wix/uninstall-cleanup.wxs](windows/src-tauri/wix/uninstall-cleanup.wxs)
- [windows/src/Dock.tsx](windows/src/Dock.tsx)
- [windows/src/Settings.tsx](windows/src/Settings.tsx)
- [windows/src/components/CLIUpdateBanner.tsx](windows/src/components/CLIUpdateBanner.tsx)
- [windows/src/components/TelemetryNotice.tsx](windows/src/components/TelemetryNotice.tsx)
- [windows/src/components/UpdateBadge.tsx](windows/src/components/UpdateBadge.tsx)
- [windows/src/dock.css](windows/src/dock.css)
- [windows/src/dockGeometry.ts](windows/src/dockGeometry.ts)
- [windows/src/lib/dockPrefs.ts](windows/src/lib/dockPrefs.ts)
- [windows/src/lib/glance.ts](windows/src/lib/glance.ts)
- [windows/src/lib/quota.ts](windows/src/lib/quota.ts)
- [windows/src/lib/refresh.ts](windows/src/lib/refresh.ts)
- [windows/src/lib/telemetry.ts](windows/src/lib/telemetry.ts)
- [windows/src/lib/update.ts](windows/src/lib/update.ts)
- [windows/src/settings/AboutPane.tsx](windows/src/settings/AboutPane.tsx)
- [windows/src/settings/GeneralPane.tsx](windows/src/settings/GeneralPane.tsx)
- [windows/src/settings/ProviderPane.tsx](windows/src/settings/ProviderPane.tsx)
- [windows/src/settings/controls.tsx](windows/src/settings/controls.tsx)

</details>



This page documents the architecture and implementation of the Windows Tauri backend and the Capacity Dock within the CodeBurn project (`windows/src-tauri/` and `windows/src/`). It covers the application entrypoint, `AppState`, single-instance handling via `SecondLaunch`, Tauri IPC commands, the math and win32 interaction model of `dock.rs`, client-side dock geometry and preference syncing, and background support subsystems like updates and telemetry.

---

## 1. Tauri Application Entrypoint and State Management

The Tauri backend initializes through the `run` entrypoint in `windows/src-tauri/src/lib.rs` [windows/src-tauri/src/lib.rs:105](). It registers plugins for single-instance checks (`tauri_plugin_single_instance`), process execution (`tauri_plugin_shell`), and URL handling (`tauri_plugin_opener`) [windows/src-tauri/src/lib.rs:108-128]().

### Single-Instance and `SecondLaunch`
To prevent multiple background tray/dock instances, the `tauri_plugin_single_instance` plugin intercepts subsequent launches and passes their command-line arguments to the running primary instance [windows/src-tauri/src/lib.rs:107](). 

The `SecondLaunch` enum defines the control actions triggered by secondary executions:
- `SecondLaunch::ShowPopover`: Brings up the main floating popover window [windows/src-tauri/src/lib.rs:81-83].
- `SecondLaunch::Quit`: Immediately exits the application [windows/src-tauri/src/lib.rs:84].
- `SecondLaunch::ReloadSettings`: Re-reads configuration files from disk when modified externally [windows/src-tauri/src/lib.rs:85-88].

`parse_second_launch` scans the argument slice for control flags (`--quit`, `--reload-settings`) [windows/src-tauri/src/lib.rs:92-102]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A[run] --> B[tauri_plugin_single_instance]
        B --> C[parse_second_launch]
        C -->|"--quit"| D[SecondLaunch::Quit]
        C -->|"--reload-settings"| E[SecondLaunch::ReloadSettings]
        C -->|Default| F[SecondLaunch::ShowPopover]
        D --> G[app.exit]
        E --> H[reload_settings]
        F --> I[show_popover]
    end
```
*Sources: [windows/src-tauri/src/lib.rs:80-140]()*

### `AppState` Structure
Managed application state is stored in `AppState`, wrapping thread-safe primitives accessed across Tauri command handlers and background Tokio tasks [windows/src-tauri/src/lib.rs:65-74]():
- `cli`: A `Mutex<CodeburnCli>` handle controlling CLI binary spawning [windows/src-tauri/src/lib.rs:66]().
- `config`: A `Mutex<CurrencyConfig>` instance mapping currency configurations [windows/src-tauri/src/lib.rs:67]().
- `fx`: An `FxCache` handling Frankfurter foreign exchange lookups [windows/src-tauri/src/lib.rs:68]().
- `plan`: A `PlanClient` managing Claude OAuth subscriptions [windows/src-tauri/src/lib.rs:69]().
- `glance`: A `glance::GlanceCache` holding state slices for the Capacity Dock [windows/src-tauri/src/lib.rs:70-74]().

```
Sources: [windows/src-tauri/src/lib.rs:65-148]()
```

---

## 2. Tauri Commands and Background Subsystems

The backend exposes Tauri commands that power the React frontend across several modular files in `windows/src-tauri/src/`:

- **`refresh.rs`**: Manages data fetching cadences from the `codeburn` CLI binary, adjusting intervals depending on whether the popover is active or hidden.
- **`tray_status.rs`**: Updates notification area tray icons and constructs status payloads matching the macOS menubar specifications.
- **`session.rs`**: Tracks session activity states, sleep/wake transitions, and unattended idle lock states [windows/src/lib/quota.ts:166-168]().
- **`settings.rs`**: Reads and writes configuration data safely using file locks (`flock`) on `~/.config/codeburn/config.json`.
- **`usage_guard.rs`**: Enforces user-defined spend limits and quota thresholds.

```
Sources: [windows/src-tauri/src/lib.rs:5-25](), [windows/DEVELOPMENT.md:150-155]()
```

---

## 3. Capacity Dock Geometry and Window Management (`dock.rs`)

The Capacity Dock on Windows is implemented in `windows/src-tauri/src/dock.rs`. It creates a transparent, always-on-top Tauri webview window positioned along a screen edge [windows/src-tauri/src/dock.rs:1-12]().

### Geometry and Scaling
Scaled metrics are calculated via `Metrics::for_scale`, clamping between `MIN_SCALE` (0.6) and `MAX_SCALE` (1.2) [windows/src-tauri/src/dock.rs:33-77](). All calculated values are rounded to whole pixels to prevent continuous layout invalidation overhead inside WebView2:

```rust
pub struct Metrics {
    pub rail_width: i32,
    pub horizontal_rail_width: i32,
    pub row_height: i32,
    pub row_spacing: i32,
    pub rail_along_pad: i32,
    pub flare_compensation: i32,
    pub detail_width: i32,
    pub detail_max_height: i32,
    pub detail_overhang: i32,
}
```
*Sources: [windows/src-tauri/src/dock.rs:41-77]*

### Pointer Tracking and Click-Through
Because the dock window dimensions encompass both the slim quota rail and the expanded hover bubble, pointer tracking uses Win32 `user32` cursor polling [windows/src-tauri/src/dock.rs:6-12](). 

Polling frequency dynamically adapts based on proximity to the window bounds to balance responsiveness with CPU consumption [windows/src-tauri/src/dock.rs:97-106]():
- **`POLL_NEAR_MS` (16ms)**: Active when the cursor is within `POLL_NEAR_DISTANCE` (120px) of the rail.
- **`POLL_MID_MS` (40ms)**: Active within the mid-distance band (`600px`).
- **`POLL_FAR_MS` (120ms)**: Idling rate when the cursor is far from the dock.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A[dock.rs] --> B[Metrics::for_scale]
        A --> C[Cursor Polling Loop]
        C -->|"< 120px"| D[POLL_NEAR_MS: 16ms]
        C -->|"120px - 600px"| E[POLL_MID_MS: 40ms]
        C -->|"> 600px"| F[POLL_FAR_MS: 120ms]
        C --> G[SetWindowRgn / Click-Through]
    end
```
*Sources: [windows/src-tauri/src/dock.rs:63-107]()*

```
Sources: [windows/src-tauri/src/dock.rs:1-110]()
```

---

## 4. Capacity Dock Frontend and Preferences

The React frontend for the dock resides in `windows/src/Dock.tsx`, utilizing pure geometry utilities from `windows/src/dockGeometry.ts` and preference stores from `windows/src/lib/dockPrefs.ts`.

### Preferences and Auto-Seeding
`DockPrefs` handles configuration persistence including scale, theme (`graphite` vs `glass`), gauge shapes (`circle` vs `squircle`), and visible provider lists [windows/src/lib/dockPrefs.ts:35-47](). 

If `manualSelection` is false, `autoSeed` automatically populates the active provider array based on connected telemetry streams up to `DOCK_MAX_AUTO_PROVIDERS` (5) [windows/src/lib/dockPrefs.ts:129-141]().

```typescript
export type DockPrefs = {
  enabled: boolean
  preferred: string | null
  scale: number
  theme: DockTheme
  gaugeShape: DockGaugeShape
  providers: string[]
  manualSelection: boolean
}
```
*Sources: [windows/src/lib/dockPrefs.ts:35-47]*

### UI Animation and Rendering
`windows/src/Dock.tsx` implements custom hooks like `useEased` and `useTimers` to mirror macOS physics curves (e.g., cubic-bezier timing functions defined in `windows/src/dock.css`) [windows/src/Dock.tsx:124-179](). The `Ring` component builds SVG progress gauges mapped to quota percentages and severity color tokens [windows/src/Dock.tsx:181-213]().

```
Sources: [windows/src/Dock.tsx:1-213](), [windows/src/dockGeometry.ts:1-94](), [windows/src/lib/dockPrefs.ts:1-155]()
```

---

## 5. Maintenance Subsystems: Updates and Telemetry

### Update Engine (`update.rs`)
`windows/src-tauri/src/update.rs` polls GitHub releases (`https://api.github.com/repos/getagentseal/codeburn/releases`) to detect newer MSI packages or CLI versions [windows/src-tauri/src/update.rs:31-32](). 

- **Store-Managed Detection**: If running inside a Microsoft Store package, automated updates are disabled (`storeManaged = true`), deferring updates entirely to the Store runtime [windows/src-tauri/src/update.rs:14-16]().
- **Manual Installation**: Due to lack of code-signing certificates for standalone MSIs, updates direct users to release pages or terminal commands (`npm update -g codeburn`) [windows/src-tauri/src/update.rs:8-13, 48]().

### Telemetry (`telemetry.rs`)
Consent-gated anonymous telemetry mirrors the Electron telemetry subsystem, staging usage events and dispatching batched HTTPS payloads once user opt-in is confirmed [windows/DEVELOPMENT.md:29]().

```
Sources: [windows/src-tauri/src/update.rs:1-115](), [windows/DEVELOPMENT.md:28-30]()
```

---

# Page: Windows Frontend UI

# Windows Frontend UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [windows/src-tauri/capabilities/default.json](windows/src-tauri/capabilities/default.json)
- [windows/src-tauri/src/cli.rs](windows/src-tauri/src/cli.rs)
- [windows/src-tauri/src/usage_guard.rs](windows/src-tauri/src/usage_guard.rs)
- [windows/src/App.tsx](windows/src/App.tsx)
- [windows/src/components/AgentTabStrip.tsx](windows/src/components/AgentTabStrip.tsx)
- [windows/src/components/CalendarInsight.tsx](windows/src/components/CalendarInsight.tsx)
- [windows/src/components/DropMenu.tsx](windows/src/components/DropMenu.tsx)
- [windows/src/components/EmptyProviderState.tsx](windows/src/components/EmptyProviderState.tsx)
- [windows/src/components/FetchErrorOverlay.tsx](windows/src/components/FetchErrorOverlay.tsx)
- [windows/src/components/FooterBar.tsx](windows/src/components/FooterBar.tsx)
- [windows/src/components/Header.tsx](windows/src/components/Header.tsx)
- [windows/src/components/HeroSection.tsx](windows/src/components/HeroSection.tsx)
- [windows/src/components/Icons.tsx](windows/src/components/Icons.tsx)
- [windows/src/components/InsightPills.tsx](windows/src/components/InsightPills.tsx)
- [windows/src/components/NoDataState.tsx](windows/src/components/NoDataState.tsx)
- [windows/src/components/OptimizeInsight.tsx](windows/src/components/OptimizeInsight.tsx)
- [windows/src/components/PeriodTabs.tsx](windows/src/components/PeriodTabs.tsx)
- [windows/src/components/PulseInsight.tsx](windows/src/components/PulseInsight.tsx)
- [windows/src/components/QuotaPopover.tsx](windows/src/components/QuotaPopover.tsx)
- [windows/src/components/QuotaWarningRow.tsx](windows/src/components/QuotaWarningRow.tsx)
- [windows/src/components/ScopeControl.tsx](windows/src/components/ScopeControl.tsx)
- [windows/src/components/TrendInsight.tsx](windows/src/components/TrendInsight.tsx)
- [windows/src/lib/accent.ts](windows/src/lib/accent.ts)
- [windows/src/lib/appSettings.ts](windows/src/lib/appSettings.ts)
- [windows/src/lib/cache.ts](windows/src/lib/cache.ts)
- [windows/src/lib/currency.ts](windows/src/lib/currency.ts)
- [windows/src/lib/payload.ts](windows/src/lib/payload.ts)
- [windows/src/lib/platform.ts](windows/src/lib/platform.ts)
- [windows/src/lib/settings.ts](windows/src/lib/settings.ts)
- [windows/src/lib/watched.ts](windows/src/lib/watched.ts)
- [windows/src/main.tsx](windows/src/main.tsx)
- [windows/src/styles.css](windows/src/styles.css)

</details>



## Purpose and Scope

This document details the architecture, component hierarchy, state management, and styling of the CodeBurn Windows frontend UI, built with React, TypeScript, and Tailwind/CSS design tokens running inside a Tauri webview container (`windows/src/App.tsx`). It covers the tray popover application shell, payload caching strategies, provider filter tabs, summary hero metrics, modular insight components (trend charts, pulse stats, calendar views), and how the frontend interacts with the Tauri backend bridge and filesystem change guards.

---

## 1. Main Application Shell (`App.tsx`) and Data Hydration

The root component `App` (`[windows/src/App.tsx:108-130]()`) manages the primary window state for the Tauri application, including period selection, calendar day filters (`days`), scopes (`local` vs `combined`), and active provider filters. 

Data fetching relies on a stale-while-revalidate pattern governed by `PayloadCache` (`[windows/src/lib/cache.ts:31-67]`). The cache keys are formed by combining selection parameters into a stable string via `selectionKey` (`[windows/src/lib/cache.ts:18-20]()`):

```ts
export type Selection = {
  period: Period
  provider: string
  days: string[]
  scope: Scope
  claudeConfigSourceId: string | null
}
```

```mermaid
graph TD
    subgraph "UI Layer"
        A["App.tsx"] -->|Reads/Writes| B["PayloadCache"]
        A -->|Selects Period/Scope| C["PeriodTabs.tsx & ScopeControl.tsx"]
    end
    subgraph "Cache Layer"
        B -->|Computes Key| D["selectionKey(s: Selection)"]
        B -->|Tracks Flight Status| E["isInFlight() & markInFlight()"]
    end
    subgraph "Bridge Layer"
        A -->|Invokes Command| F["cli.rs / Tauri IPC"]
    end
    
    Sources: windows/src/App.tsx, windows/src/lib/cache.ts, windows/src-tauri/src/cli.rs
```

Sources: `windows/src/App.tsx`, `windows/src/lib/cache.ts`, `windows/src-tauri/src/cli.rs`

### Stuck-Load Recovery & Background Polling
To protect against hanging CLI sub-processes or threadlocks, `App.tsx` implements a doubling backoff recovery sequence (`RECOVERY_FIRST_MS = 8000`, `RECOVERY_MAX_MS = 60000`) and a flight watchdog (`FLIGHT_WATCHDOG_MS = 120000`) that clears stale in-flight marks if a child process stops responding.

---

## 2. Agent Tab Strip and Provider Filtering

The component `AgentTabStrip` (`[windows/src/components/AgentTabStrip.tsx:125-175]`) renders horizontal filter chips allowing users to slice usage statistics by AI provider (`claude`, `cursor`, `codex`, `copilot`, `gemini`, etc.) or view aggregate totals via `ALL_PROVIDER` (`[windows/src/components/AgentTabStrip.tsx:14]`).

### Provider Tab Resolution
The function `providerTabs` (`[windows/src/components/AgentTabStrip.tsx:82-106]`) inspects `payload.current.providerDetails`. If active providers with usage are present, it sorts them by cost descending. Otherwise, it falls back to a predefined set of known tools (`KNOWN_TOOLS`) to ensure first-run users see watched targets even with empty corpora.

```mermaid
graph TD
    subgraph "Provider Tab Routing"
        PT["providerTabs(payload)"] -->|Has providerDetails| ACT["Filter Active Providers & Sort by Cost"]
        PT -->|Empty Details| LEG["Fallback to KNOWN_TOOLS & Legacy payload.current.providers"]
        ACT --> OUT["Return ProviderTab[] Array"]
        LEG --> OUT
    end
    
    Sources: windows/src/components/AgentTabStrip.tsx
```

Sources: `windows/src/components/AgentTabStrip.tsx`

---

## 3. Hero Summary and Quota Integration

The `HeroSection` component (`[windows/src/components/HeroSection.tsx:23-106]`) displays primary financial or token metrics for the selected window. 

- **Headline Rendering**: Depending on the user's display preference (`metric`), it renders monetary figures formatted via `formatCurrency` (`[windows/src/lib/currency.ts]`) or token totals via `formatTokens`.
- **Combined Scope Support**: When `combinedScope` is active, it reads `payload.combined` (`[windows/src/lib/payload.ts:67-78]`) and renders a `DeviceBreakdown` sub-component displaying per-device cost, token counts, and reachability errors.
- **Budget Alerts**: Evaluates whether `measured >= dailyBudget` for today's period, rendering warning indicators if spend exceeds the user-configured daily cap.

```mermaid
graph TD
    subgraph "Hero Computation"
        HS["HeroSection.tsx"] -->|Check Metric Type| MT{"metric === tokens?"}
        MT -->|Yes| TKM["Sum inputTokens + outputTokens"]
        MT -->|No| CSM["Read payload.current.cost"]
        HS -->|Evaluate Combined| CBM["combinedScope ? payload.combined : local"]
        HS -->|Evaluate Budget| BDG["dailyBudget !== null && measured >= dailyBudget"]
    end
    
    Sources: windows/src/components/HeroSection.tsx, windows/src/lib/payload.ts
```

Sources: `windows/src/components/HeroSection.tsx`, `windows/src/lib/payload.ts`

---

## 4. Insight Panels and Component Pipeline

The frontend supports modular insight views managed by `InsightPills` (`[windows/src/components/InsightPills.tsx]`), allowing users to toggle between trends, calendar heatmaps, forecasting, and pulse metrics.

### Trend Insights (`TrendInsight.tsx`)
`TrendInsight` (`[windows/src/components/TrendInsight.tsx:73-171]`) computes sparkline bar widths over historical daily entries. It calculates period deltas against prior windows:
- `trendDayCount` (`[windows/src/components/TrendInsight.tsx:13-23]`) adjusts span depth depending on the selected period (`today`, `week`, `30days`, `month`, `all`).
- Hover states render interactive tooltips (`bar-tooltip`) breaking down top models by input/output token usage per day.

### Pulse Insights (`PulseInsight.tsx`)
`PulseInsight` (`[windows/src/components/PulseInsight.tsx:11-36]`) highlights operational efficiency metrics:
- **Cache Hit Rate**: Percentage of cached prompt tokens.
- **One-Shot Rate**: Frequency of tasks completed without iterative correction turns.
- **Cost Per Session**: Average expenditure per conversational session.
- **Cost-Per-Edit (`CostPerEdit`)**: Computes per-edit costs across the cheapest and dearest models active in the period, providing actionable model-routing insight (`[windows/src/components/PulseInsight.tsx:41-65]`).

```mermaid
graph TD
    subgraph "Insights Architecture"
        IP["InsightPills.tsx"] -->|Select Mode| TR["TrendInsight.tsx"]
        IP -->|Select Mode| PL["PulseInsight.tsx"]
        IP -->|Select Mode| CL["CalendarInsight.tsx"]
        IP -->|Select Mode| OP["OptimizeInsight.tsx"]
        TR -->|Builds Bars| BE["buildBars(days, dayCount)"]
        PL -->|Ranks Models| CPE["CostPerEdit() modelEfficiency"]
    end
    
    Sources: windows/src/components/TrendInsight.tsx, windows/src/components/PulseInsight.tsx
```

Sources: `windows/src/components/TrendInsight.tsx`, `windows/src/components/PulseInsight.tsx`

---

## 5. Design Tokens, Theming, and Styling

The styling engine relies on CSS custom properties defined in `windows/src/styles.css` (`[windows/src/styles.css:1-81]`), mirroring macOS SF Symbol styling guidelines and native Windows Fluent design tokens (`Segoe UI Variable Text`, `Cascadia Mono`).

### Theme Variables and Accents
Themes support automatic system detection, forced light mode, or dark mode (`[windows/src/styles.css:83-167]`). Brand colors use the CodeBurn terracotta accent (`--brand-accent: #C9521D`), while status severity tiers (`--sev-normal`, `--sev-warning`, `--sev-critical`, `--sev-danger`) govern quota progress indicators.

Preferences are synchronized through `AppSettings` (`[windows/src/lib/appSettings.ts:95-105]`), persisting options such as `menubarPeriod`, `menubarScope`, `usageRefreshSeconds`, and preferred console terminal (`TerminalId`).

```mermaid
graph TD
    subgraph "Theme & Settings Architecture"
        ST["styles.css"] -->|Defines CSS Variables| CSS["--brand-accent, --surface, --sev-warning"]
        AS["appSettings.ts"] -->|Parses Raw Config| PRS["parseSettings(raw)"]
        AS -->|Publishes Changes| PUB["subscribeSettings()"]
        PUB -->|Applies Theme| THM["applyTheme() / applyAccent()"]
    end
    
    Sources: windows/src/styles.css, windows/src/lib/appSettings.ts
```

Sources: `windows/src/styles.css`, `windows/src/lib/appSettings.ts`

---

## 6. Tauri Backend Communication and Change Guard

The frontend communicates with the Tauri backend via `@tauri-apps/api/core` (`invoke`) and `@tauri-apps/api/event` (`listen`). The Rust backend coordinates CLI invocation limits, payload serialization, and filesystem monitoring.

### CLI Watchdog & Change Guard (`cli.rs`, `usage_guard.rs`)
- **`cli.rs`**: Implements silent-child reapers, byte limits (`MAX_PAYLOAD_BYTES`), and version compatibility checks (`MIN_CLI_VERSION = (0, 9, 9)`) (`[windows/src-tauri/src/cli.rs:17-95]`).
- **`usage_guard.rs`**: Tracks modification timestamps (`snapshot_of`) on provider roots to determine if conversational logs have changed since the last successful parse, avoiding redundant CLI executions on background ticks (`[windows/src-tauri/src/usage_guard.rs:23-90]`).

```mermaid
graph TD
    subgraph "Backend Bridge Pipeline"
        FE["App.tsx / Tauri IPC"] -->|Invoke Command| RS["cli.rs CodeburnCli"]
        RS -->|Checks Version & Spawns| SP["Tokio Command Process"]
        UG["usage_guard.rs"] -->|Inspects File Mtimes| FS["Provider Roots (~/.claude, etc.)"]
        UG -->|Unchanged?| SKP["Skip Spawns / Save CPU"]
        UG -->|Modified?| RUN["Trigger Full CLI Parse"]
    end
    
    Sources: windows/src-tauri/src/cli.rs, windows/src-tauri/src/usage_guard.rs
```

Sources: `windows/src-tauri/src/cli.rs`, `windows/src-tauri/src/usage_guard.rs`

---

# Page: GNOME Shell Extension

# GNOME Shell Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnome/README.md](gnome/README.md)
- [gnome/dataClient.js](gnome/dataClient.js)
- [gnome/extension.js](gnome/extension.js)
- [gnome/icons/codeburn-symbolic.svg](gnome/icons/codeburn-symbolic.svg)
- [gnome/indicator.js](gnome/indicator.js)
- [gnome/install.sh](gnome/install.sh)
- [gnome/metadata.json](gnome/metadata.json)
- [gnome/prefs.js](gnome/prefs.js)
- [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml](gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml)
- [gnome/stylesheet.css](gnome/stylesheet.css)

</details>



The CodeBurn GNOME Shell extension (`gnome/`) provides a Linux-native top panel indicator and popup dashboard for monitoring AI coding assistant costs and token usage. Written in GNOME JavaScript (GJS) using the Shell Toolkit (`St`) and Clutter graphics library, the extension bridges the GNOME desktop environment directly to the CodeBurn CLI subsystem via asynchronous subprocess execution.

Sources:
- `gnome/extension.js:1-17`
- `gnome/indicator.js:1-12`

---

## Extension Lifecycle and Entry Point

The extension entry point is defined in `gnome/extension.js`, which subclasses the base `Extension` class provided by GNOME Shell [gnome/extension.js:1-5](). When enabled via GNOME extensions manager or shell startup, `CodeBurnExtension.enable()` instantiates the `CodeBurnIndicator` and registers it into the system panel status area [gnome/extension.js:8-11](). Conversely, `disable()` tears down the indicator reference and releases resources [gnome/extension.js:13-16]().

Metadata defining extension compatibility with GNOME Shell versions `45` through `50`, along with the UUID `codeburn@codeburn.dev` and GSettings schema identifier, is declared in `gnome/metadata.json` [gnome/metadata.json:1-8]().

```mermaid
graph TD
    subgraph "Natural Language Space: GNOME Lifecycle"
        ExtensionBoot["Extension Activation"]
        PanelRegistration["Status Area Registration"]
        TearDown["Extension Destruction"]
    end

    subgraph "Code Entity Space: extension.js"
        CodeBurnExtension["CodeBurnExtension (extension.js)"]
        EnableFn["CodeBurnExtension.enable()"]
        DisableFn["CodeBurnExtension.disable()"]
        IndicatorInst["CodeBurnIndicator (indicator.js)"]
        AddToStatus["Main.panel.addToStatusArea()"]
    end

    ExtensionBoot --> EnableFn
    EnableFn --> IndicatorInst
    IndicatorInst --> AddToStatus
    AddToStatus --> PanelRegistration
    TearDown --> DisableFn
    DisableFn -->|"--this._indicator?.destroy()"| IndicatorInst
```
*Figure: Bridging lifecycle concepts to GJS classes in `extension.js`.*

Sources:
- `gnome/extension.js:1-17`
- `gnome/metadata.json:1-8`

---

## Indicator UI and Popup Panel

The `CodeBurnIndicator` class (`gnome/indicator.js`) extends `PanelMenu.Button` and orchestrates both the top panel widget and the detailed dropdown popup menu [gnome/indicator.js:108-146]().

### Panel Button and Compact Mode
The panel widget is constructed via `_buildPanelButton()`, creating an `St.BoxLayout` container (`.codeburn-panel`) that houses a flame symbol (`🔥`, `.codeburn-flame`) and a cost summary label (`.codeburn-label`) [gnome/indicator.js:150-166](), [gnome/stylesheet.css:1-12](). The label visibility dynamically responds to the `compact-mode` GSettings key [gnome/indicator.js:164]().

### Popup Dashboard Architecture
When activated, the dropdown menu renders a vertically stacked layout [gnome/indicator.js:170-198]() consisting of:
1. **Brand Header (`_buildBrandHeader()`):** Displays branding title and subheader [gnome/indicator.js:180](), [gnome/stylesheet.css:41-60]().
2. **Agent Tabs (`_buildAgentTabs()`):** Horizontal scrollable provider selection badges (Claude, Cursor, Codex, Copilot, etc.) [gnome/indicator.js:32-47](), [gnome/stylesheet.css:94-104]().
3. **Hero Section (`_buildHero()`):** Large metric display (`.codeburn-hero-amount`) showing aggregate spend for the selected period [gnome/indicator.js:193](), [gnome/stylesheet.css:107-135]().
4. **Period Tabs (`_buildPeriodTabs()`):** Segmented buttons switching between `today`, `week`, `30days`, `month`, and `all` (6 months) [gnome/indicator.js:16-22](), [gnome/indicator.js:194]().
5. **Insight Pills (`_buildInsightPills()`):** Selectors switching between `activity`, `trend`, `forecast`, `pulse`, and `stats` [gnome/indicator.js:24-30](), [gnome/indicator.js:195]().
6. **Token Chart (`_buildTokenChart()`):** Visual representation of token and cost distribution [gnome/indicator.js:196]().
7. **Content Area (`_buildContentArea()`):** Dynamic rendering of activity rows, project breakdowns, and waste findings [gnome/indicator.js:198]().

```mermaid
classDiagram
    class PanelMenu_Button {
        <<GNOME Shell>>
    }
    class CodeBurnIndicator {
        +St.BoxLayout _root
        +St.ScrollView _scrollView
        +DataClient _dataClient
        +Gio.Settings _settings
        +_init(extension)
        +_buildPanelButton()
        +_buildPopup()
        +_refresh()
        +_updateFxRate()
    }
    class DataClient {
        +fetch(period, provider)
        +getCached(period, provider)
        +cancelInFlight()
    }
    PanelMenu_Button <|-- CodeBurnIndicator
    CodeBurnIndicator *-- DataClient : instantiates
```
*Figure: `CodeBurnIndicator` class hierarchy and client composition.*

Sources:
- `gnome/indicator.js:16-47`
- `gnome/indicator.js:108-198`
- `gnome/stylesheet.css:1-135`

---

## Subprocess Bridge and Data Client

Data retrieval is handled asynchronously by the `DataClient` class in `gnome/dataClient.js` [gnome/dataClient.js:22-161](). Rather than importing internal Node.js modules directly into GJS, the extension invokes the globally installed or custom-path `codeburn` CLI binary as a subprocess via `Gio.SubprocessLauncher` [gnome/dataClient.js:66-86](), [gnome/dataClient.js:111-115]().

### Subprocess Execution Flow
When `DataClient.fetch(period, provider)` is called:
1. Any in-flight subprocess is cancelled via `Gio.Cancellable` [gnome/dataClient.js:37-42](), [gnome/dataClient.js:50-53]().
2. Command-line arguments are constructed via `_buildArgv(period, provider)`, specifying `codeburn status --format menubar-json --period <period> --no-optimize` [gnome/dataClient.js:66-86]().
3. An augmented `PATH` environment variable is compiled by searching standard local binary directories (`~/.local/bin`, `~/.npm-global/bin`, `~/.volta/bin`, `~/.bun/bin`, etc.) to ensure the CLI is discoverable in desktop GUI sessions [gnome/dataClient.js:7-20](), [gnome/dataClient.js:88-96]().
4. `Gio.Subprocess` spawns the process with stdout and stderr pipes enabled [gnome/dataClient.js:111-115]().
5. A 15-second timeout safeguard forces process termination if the CLI hangs [gnome/dataClient.js:4](), [gnome/dataClient.js:121-126]().
6. Stdout is parsed as JSON and returned as a JavaScript payload object [gnome/dataClient.js:148]().

```mermaid
graph TD
    subgraph "Natural Language Space: Subprocess Bridge"
        Request["UI Refresh Request"]
        Spawn["Spawn CLI Subprocess"]
        Timeout["15s Timeout Safeguard"]
        Parse["Parse JSON Payload"]
    end

    subgraph "Code Entity Space: dataClient.js"
        DataClientFetch["DataClient.fetch()"]
        BuildArgv["DataClient._buildArgv()"]
        SubprocessLauncher["Gio.SubprocessLauncher.spawnv()"]
        Communicate["proc.communicate_utf8_async()"]
        JsonParse["JSON.parse(stdout)"]
    end

    Request --> DataClientFetch
    DataClientFetch --> BuildArgv
    BuildArgv --> SubprocessLauncher
    SubprocessLauncher --> Communicate
    Communicate --> Timeout
    Communicate --> JsonParse
    JsonParse --> Parse
```
*Figure: Bridging asynchronous data fetching concepts to `dataClient.js` routines.*

Sources:
- `gnome/dataClient.js:4-20`
- `gnome/dataClient.js:66-86`
- `gnome/dataClient.js:98-155`

---

## Settings, Preferences, and GSettings Schema

Configuration persistence and user preferences are managed through standard GNOME GSettings schemas (`gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml`) and libadwaita preferences windows (`gnome/prefs.js`) [gnome/prefs.js:1-171](), [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:1-68]().

### GSettings Schema Keys
The schema defines keys controlling update frequency, display defaults, and provider filtering:
- `refresh-interval` (`u`): Seconds between automatic data refreshes (default: `30`, range: `5`–`300`) [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:6-11]().
- `default-period` (`s`): Initial time period shown on open (`today`, `week`, `30days`, `month`, `all`) [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:13-17]().
- `budget-threshold` (`d`): Daily spending threshold in USD (default: `0.0`) [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:19-23]().
- `budget-alert-enabled` (`b`): Toggles warning indicators when budget is exceeded [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:25-29]().
- `compact-mode` (`b`): Hides panel cost label when active [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:31-35]().
- `force-dark-mode` (`b`): Forces dark theme styling in the popup menu [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:37-41]().
- `show-exact-costs` (`b`): Displays full decimal amounts instead of abbreviated notation (`$2,655.23` vs `$2.7k`) [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:43-47]().
- `codeburn-path` (`s`): Custom binary path override [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:49-53]().
- `disabled-providers` (`as`): List of provider IDs excluded from cost accounting [gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:61-65]().

### Preferences Window (`prefs.js`)
The `CodeBurnPreferences` class extends `ExtensionPreferences` and builds an `Adw.PreferencesPage` containing groups for display configuration, budget alerts, provider toggles, and advanced CLI path overrides [gnome/prefs.js:34-171]().

Sources:
- `gnome/prefs.js:34-171`
- `gnome/schemas/org.gnome.shell.extensions.codeburn.gschema.xml:1-68`

---

## Installation, Build, and Deployment

Deployment of the GNOME extension is automated via `gnome/install.sh` [gnome/install.sh:1-38]().

### Installation Script Workflow
1. **Schema Compilation:** Compiles XML GSettings schemas into binary `gschemas.compiled` format using `glib-compile-schemas` [gnome/install.sh:11-12]().
2. **Directory Staging:** Creates the local extension directory at `${HOME}/.local/share/gnome-shell/extensions/codeburn@codeburn.dev` [gnome/install.sh:4-15]().
3. **Asset Deployment:** Copies extension scripts (`extension.js`, `indicator.js`, `dataClient.js`, `prefs.js`), metadata, compiled schemas, and symbolic icons [gnome/install.sh:17-31]().

To complete activation after running `./install.sh`, GNOME Shell must be restarted:
- **Wayland:** Log out and back in [gnome/README.md:19-20]().
- **X11:** Press `Alt+F2`, type `r`, and press Enter [gnome/README.md:21]().
- **Enable command:** `gnome-extensions enable codeburn@codeburn.dev` [gnome/install.sh:37]().

Sources:
- `gnome/install.sh:1-39`
- `gnome/README.md:1-70`

---

# Page: Sync, Sharing, and Plugins

# Sync, Sharing, and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/sign-plugin.mjs](scripts/sign-plugin.mjs)
- [scripts/smoke-plugin-socket.mjs](scripts/smoke-plugin-socket.mjs)
- [src/plugins/cli.ts](src/plugins/cli.ts)
- [src/plugins/exporter.ts](src/plugins/exporter.ts)
- [src/plugins/keys.ts](src/plugins/keys.ts)
- [src/plugins/loader.ts](src/plugins/loader.ts)
- [src/plugins/manifest.ts](src/plugins/manifest.ts)
- [src/sharing/client.ts](src/sharing/client.ts)
- [src/sharing/host.ts](src/sharing/host.ts)
- [src/sharing/pairing.ts](src/sharing/pairing.ts)
- [src/sharing/share-run.ts](src/sharing/share-run.ts)
- [src/sharing/share-server.ts](src/sharing/share-server.ts)
- [src/sharing/store.ts](src/sharing/store.ts)
- [src/sync/cli.ts](src/sync/cli.ts)
- [src/sync/config.ts](src/sync/config.ts)
- [src/sync/consent.ts](src/sync/consent.ts)
- [src/sync/schedule-installer.ts](src/sync/schedule-installer.ts)
- [src/text-table.ts](src/text-table.ts)
- [tests/plugin-exporter.test.ts](tests/plugin-exporter.test.ts)
- [tests/plugin-signing.test.ts](tests/plugin-signing.test.ts)
- [tests/plugin-socket.test.ts](tests/plugin-socket.test.ts)
- [tests/plugin-tar-security.test.ts](tests/plugin-tar-security.test.ts)
- [tests/sharing/host.test.ts](tests/sharing/host.test.ts)
- [tests/sharing/malformed-request.test.ts](tests/sharing/malformed-request.test.ts)
- [tests/sharing/pairing.test.ts](tests/sharing/pairing.test.ts)
- [tests/sharing/transport.test.ts](tests/sharing/transport.test.ts)
- [tests/sync-consent.test.ts](tests/sync-consent.test.ts)

</details>



This parent wiki page provides a high-level overview of CodeBurn's optional networked features and extension mechanisms: opt-in cloud synchronization via OpenTelemetry (OTLP), local peer-to-peer device sharing, the secure plugin socket architecture, and privacy safeguards. 

CodeBurn is fundamentally a local-first application, meaning all core accounting, cost analysis, and turn classification operate entirely offline without network communication. Networked features are strictly opt-in and controlled by explicit user consent, cryptographic verification, and local sandboxing.

For detailed technical specifications, implementation internals, and operational guides, refer to the child pages:
- [Sync and OTLP Push](#6.1)
- [Device Sharing and Combined Scope](#6.2)
- [Plugin System](#6.3)
- [Telemetry and Privacy](#6.4)

---

## 6.1. Opt-in Cloud Sync and OTLP Push

CodeBurn supports pushing anonymized AI usage metrics and attribution ledgers to remote OTLP-compatible endpoints [src/sync/cli.ts:111-115](). Cloud sync is governed by a consent-once acceptance model [src/sync/consent.ts:2-6](). When configured via `codeburn sync setup <url>` [src/sync/cli.ts:118-120](), the CLI fetches a remote discovery document [src/sync/discovery.js](), negotiates OIDC authentication parameters [src/sync/auth.js](), and prompts the user with an explicit cryptographic disclosure [src/sync/consent.ts:73-108]().

The core sync pipeline computes an acceptance fingerprint (`FingerprintInput`) that binds the outbound field set, destination URL, cadence (`daily` or `hourly`), and work-matching state to a SHA-256 hash [src/sync/consent.ts:50-62](). Background synchronization is orchestrated via OS scheduling primitives such as macOS LaunchAgents [src/sync/schedule-installer.ts:14-24](). Data is batched and serialized into OpenTelemetry protocol buffers [src/sync/otlp.js]() before being transmitted securely [src/sync/push.js]().

For deep dives into configuration storage [src/sync/config.ts](), credential management [src/sync/credentials.js](), OTLP wire formats, and path-privacy scrubbing, see [Sync and OTLP Push](#6.1).

```mermaid
title "Sync Pipeline Architecture"
graph TD
    A[codeburn sync auto run] --> B[readSyncConfig]
    B --> C[collectUnsentCalls]
    C --> D[batchCalls]
    D --> E[sendBatches]
    E --> F[Remote OTLP Endpoint]
    
    subgraph "Consent & Auth"
    G[computeAcceptanceFingerprint] --> H[OIDC PKCE Flow]
    H --> I[credentialStore]
    end
```
Sources: [src/sync/cli.ts:1-122](), [src/sync/consent.ts:41-62](), [src/sync/schedule-installer.ts:1-69]()

---

## 6.2. Device Sharing and Combined Scope

CodeBurn provides local device discovery and peer-to-peer usage sharing across machines on the same local network [src/sharing/host.ts:1-12](). The sharing subsystem enables users to aggregate metrics from multiple development nodes (e.g., a desktop workstation and a laptop) into a unified combined scope [src/sharing/host.ts:91-112]().

The module architecture centers around mutual TLS pairing [src/sharing/pairing.ts](), a local HTTP share server [src/sharing/share-server.ts](), local device identity generation [src/sharing/identity.js](), and automatic payload sanitization [src/sharing/sanitize.js](). Remote devices are discovered via local network beacons [src/sharing/discovery.js]() and stored persistently [src/sharing/store.ts]().

For implementation details on transport protocols, PIN verification, pairing approval flows, and combined usage summarization, see [Device Sharing and Combined Scope](#6.2).

```mermaid
title "Local Device Sharing Architecture"
graph TD
    A[codeburn share] --> B[loadOrCreateIdentity]
    B --> C[ShareServer]
    C --> D[handleHello / handlePair]
    
    E[codeburn link] --> F[pairingCode]
    F --> G[pairRequest]
    G --> H[Remote Device]
    
    subgraph "Aggregation"
    H --> I[summarizeDeviceUsage]
    I --> J[CombinedUsage Payload]
    end
```
Sources: [src/sharing/host.ts:1-112](), [src/sharing/pairing.ts:1-50]()

---

## 6.3. Plugin System and Manifest Socket

CodeBurn features an extensible plugin architecture governed by a strict deny-by-default manifest loader [src/plugins/loader.ts:1-12](). Plugins reside in the user configuration directory (`~/.config/codeburn/plugins/<name>/`) and must declare their capabilities, commands, and sync attributes in a `codeburn-plugin.json` manifest [src/plugins/manifest.ts]() subject to a strict 64 KiB size limit [src/plugins/loader.ts:187-190]().

The plugin loader verifies cryptographic signatures (`codeburn-plugin.sig`) using Ed25519 public keys [src/plugins/loader.ts:53-117](). Unsigned plugins are rejected unless development mode (`CODEBURN_PLUGIN_DEV=1`) is explicitly set [src/plugins/loader.ts:59-60](). The plugin CLI (`codeburn plugin list|info|verify`) provides a read-only inspector for auditing loaded and rejected extensions [src/plugins/cli.ts:28-146](). Additionally, the plugin exporter seam (`exporters/sync.mjs`) allows plugins to enrich OTLP payloads with custom per-call attributes and extra spans [src/plugins/exporter.ts:1-37]().

For detailed specifications on tarball security, socket smoke tests, signing utilities, and GUI integration, see [Plugin System](#6.3).

```mermaid
title "Plugin Verification and Loading Flow"
graph TD
    A[loadPlugins] --> B[readManifest]
    B --> C{verifyPlugin}
    C -->|CODEBURN_PLUGIN_DEV=1| D[Loaded Successfully]
    C -->|Has Valid Sig & Key| D
    C -->|Unsigned or Tampered| E[Rejected with Reason]
    D --> F[filterPluginAttributes]
    F --> G[OtlpPayload]
```
Sources: [src/plugins/loader.ts:1-182](), [src/plugins/cli.ts:28-146](), [src/plugins/exporter.ts:1-37]()

---

## 6.4. Telemetry, Redaction, and Privacy Guarantees

CodeBurn enforces strict path privacy and redaction guarantees across all telemetry surfaces [src/sync/consent.ts:100-104](). Raw AI prompts, chat message bodies, and absolute file paths are never transmitted to remote endpoints or cloud sync destinations [src/sync/consent.ts:100-103](). 

When work matching is active, project paths are scrubbed to project basenames, and only authorized telemetry attributes defined in `CORE_SYNC_FIELD_MEANINGS` are exported [src/sync/consent.ts:12-39](). Electron and Tauri desktop surfaces surface explicit telemetry opt-in notices and guarantee local data sovereignty.

For complete details on opt-in usage snapshot schemas (`telemetry-snapshot.ts`) and scrubbing rules, see [Telemetry and Privacy](#6.4).

```mermaid
title "Privacy and Redaction Boundary"
graph TD
    A[Raw Local Sessions & Prompts] --> B[Local Parser & Aggregator]
    B --> C{Scrubbing & Sanitization}
    C -->|Absolute Paths, Raw Prompts| D[Local Storage Only]
    C -->|Allowed Attributes & Basenames| E[OTLP Push / Cloud Sync]
```
Sources: [src/sync/consent.ts:12-108](), [src/sync/otlp.js:1-50]()

---

# Page: Sync and OTLP Push

# Sync and OTLP Push

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sync/DEVELOPER.md](docs/sync/DEVELOPER.md)
- [docs/sync/README.md](docs/sync/README.md)
- [src/path-privacy.ts](src/path-privacy.ts)
- [src/sync/auth.ts](src/sync/auth.ts)
- [src/sync/cli.ts](src/sync/cli.ts)
- [src/sync/config.ts](src/sync/config.ts)
- [src/sync/consent.ts](src/sync/consent.ts)
- [src/sync/credentials.ts](src/sync/credentials.ts)
- [src/sync/discovery.ts](src/sync/discovery.ts)
- [src/sync/index.ts](src/sync/index.ts)
- [src/sync/ledger.ts](src/sync/ledger.ts)
- [src/sync/otlp.ts](src/sync/otlp.ts)
- [src/sync/push.ts](src/sync/push.ts)
- [src/sync/schedule-installer.ts](src/sync/schedule-installer.ts)
- [src/yield.ts](src/yield.ts)
- [tests/fixtures/mock-idp.ts](tests/fixtures/mock-idp.ts)
- [tests/parser-claude-cwd.test.ts](tests/parser-claude-cwd.test.ts)
- [tests/providers/goose-sync-privacy.test.ts](tests/providers/goose-sync-privacy.test.ts)
- [tests/sync-attribution-cli.test.ts](tests/sync-attribution-cli.test.ts)
- [tests/sync-attribution.test.ts](tests/sync-attribution.test.ts)
- [tests/sync-cb3-wire.test.ts](tests/sync-cb3-wire.test.ts)
- [tests/sync-consent.test.ts](tests/sync-consent.test.ts)
- [tests/sync-e2e.test.ts](tests/sync-e2e.test.ts)
- [tests/sync-headless-e2e.test.ts](tests/sync-headless-e2e.test.ts)
- [tests/sync-ledger-otlp.test.ts](tests/sync-ledger-otlp.test.ts)
- [tests/sync-push.test.ts](tests/sync-push.test.ts)
- [tests/sync-wire-privacy.test.ts](tests/sync-wire-privacy.test.ts)
- [tests/sync.test.ts](tests/sync.test.ts)
- [tests/yield-repo-grouping.test.ts](tests/yield-repo-grouping.test.ts)

</details>



## Purpose and Scope
The `src/sync/` subsystem provides opt-in, privacy-preserving cloud synchronization for CodeBurn. It transforms local AI coding assistant usage data and git attribution records into OTLP/HTTP JSON payloads, authenticates via OIDC with PKCE, secures OAuth refresh tokens in the OS keychain (or encrypted local fallback stores), tracks synchronization state via an append-once sent-ledger, and rigorously scrubs absolute file paths and sensitive patterns to ensure absolute developer privacy.

Sources: `[docs/sync/README.md:1-140]`, `[src/sync/cli.ts:1-40]()`

---

## 1. Discovery, Authentication, and Configuration

The setup pipeline bootstraps cloud synchronization by querying a target endpoint's well-known discovery document, executing an interactive OIDC authorization code flow with PKCE, storing tokens securely, and saving non-secret connection parameters.

```mermaid
graph TD
    subgraph "CLI Entry"
        A["registerSyncCommands"] -->| "sync setup <url>" | B["fetchDiscoveryDoc"]
    end
    subgraph "Discovery and OIDC"
        B -->| "GET /.well-known/codeburn-export.json" | C["fetchOidcConfig"]
        C -->| "Issuer OIDC Endpoint" | D["startCallbackServer"]
        D -->| "Local Loopback Port" | E["buildAuthUrl (PKCE)"]
    end
    subgraph "Storage"
        E -->| "User Auth in Browser" | F["createCredentialStore().store()"]
        F -->| "Refresh Token" | G["OS Keychain / File"]
        B -->| "Base URL & Paths" | H["writeSyncConfig"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Discovery, OAuth authentication, and configuration setup flow mapping system commands to code functions.*

### Key Modules and Functions
- **Discovery (`src/sync/discovery.ts`)**: `fetchDiscoveryDoc(baseUrl)` queries the server's `.well-known/codeburn-export.json` endpoint to retrieve issuer URLs, client IDs, supported scopes, and trace paths [src/sync/cli.ts:10-10].
- **Authentication (`src/sync/auth.ts`)**: Handles `fetchOidcConfig`, `generatePkce`, `buildAuthUrl`, `resolveScopes`, `startCallbackServer`, `exchangeCode`, `refreshToken`, and `revokeToken` [src/sync/cli.ts:12-22].
- **Credentials (`src/sync/credentials.ts`)**: `createCredentialStore()` manages secure storage of OAuth refresh tokens across macOS Keychain, Windows DPAPI/Credential Manager, SecretService on Linux, or an encrypted fallback file [src/sync/cli.ts:23-23].
- **Configuration (`src/sync/config.ts`)**: `readSyncConfig`, `writeSyncConfig`, `deleteSyncConfig`, `updateLastSync`, and `receiptsPath` manage non-secret synchronization state in `~/.config/codeburn/sync.json` [src/sync/cli.ts:24-24].

Sources: `[src/sync/cli.ts:10-24]`, `[docs/sync/README.md:22-37]()`

---

## 2. OTLP Wire Format and Path-Privacy Scrubbing

CodeBurn serializes API calls and session attributes into OpenTelemetry Protocol (OTLP) JSON over HTTP. Every usage span is assigned deterministic trace IDs and span IDs derived from session identifiers and deduplication keys.

```mermaid
graph TD
    subgraph "Local Parsed Data"
        A["ParsedApiCall[]"] -->| "collectUnsentCalls" | B["buildOtlpPayload"]
    end
    subgraph "OTLP Transformation & Scrubbing"
        B -->| "deriveTraceId(sessionId)" | C["Trace ID (32 hex)"]
        B -->| "deriveSpanId(deduplicationKey)" | D["Span ID (16 hex)"]
        B -->| "getDeviceId()" | E["Device ID (16 hex)"]
        B -->| "projectBasenameFromWorkingDirectory()" | F["Sanitized Project Basename"]
        B -->| "isEmailOrCredentialShaped()" | G["Credential Scrubbing Gate"]
    end
    subgraph "Wire Output"
        C --> H["ExportTraceServiceRequest (OTLP/HTTP JSON)"]
        D --> H
        E --> H
        F --> H
        G --> H
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Telemetry conversion pipeline showing how raw session calls are transformed and scrubbed into OTLP spans.*

### Key Functions and Sanitization Rules
- **ID Derivation (`src/sync/otlp.ts`)**:
  - `deriveSpanId(deduplicationKey)` computes a SHA-256 hash, taking the first 16 hex characters (`[src/sync/otlp.ts:63-65]()`). Golden pinned in tests (`[tests/sync-ledger-otlp.test.ts:83-90]()`).
  - `deriveTraceId(sessionId)` computes a SHA-256 hash, taking the first 32 hex characters (`[src/sync/otlp.ts:67-69]()`).
  - `deriveDeviceId(host, username)` creates a pseudonymous 16-character device identifier (`[src/sync/otlp.ts:51-53]()`).
- **Path Privacy & Scrubbing (`src/sync/otlp.ts`)**:
  - `projectBasenameFromWorkingDirectory(workingDirectory)` extracts only the leaf directory name from an absolute working directory if validated by `isTrustedAbsoluteWorkingDirectory` (`[src/sync/otlp.ts:133-148]()`).
  - `isEmailOrCredentialShaped(value)` inspects identifiers and basenames against regular expressions targeting private keys, API tokens, cloud keys (AWS AKIA, GitHub PATs), and email addresses to ensure they are never emitted (`[src/sync/otlp.ts:119-125]()`).

Sources: `[src/sync/otlp.ts:1-176]`, `[tests/sync-ledger-otlp.test.ts:65-126]()`

---

## 3. Push Orchestration, Ledger, and Reconciling Providers

The push pipeline collects unsent calls, verifies the sent-ledger to avoid duplicate transmissions, batches items according to server limits, and handles settling constraints for state-reconciling providers like GitHub Copilot.

```mermaid
graph TD
    subgraph "Push Pipeline"
        A["codeburn sync push"] -->| "collectUnsentCalls" | B["ledgerKeySet"]
        B -->| "Filter Sent Items" | C["batchCalls (MAX_PER_PUSH)"]
        C -->| "sendBatches" | D["OTLP Endpoint"]
        D -->| "HTTP 200 OK" | E["appendToLedger"]
        E -->| "Update Timestamp" | F["updateLastSync"]
    end
    subgraph "Reconciliation Holdback"
        G["Copilot Sessions"] -->| "RECONCILE_SETTLE_MS (24h)" | H["Settle Check"]
        H -->| "Mutable State Guard" | C
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Push execution flow, ledger validation, and copilot settlement holdback.*

### Orchestration Details
- **Batching & Limits (`src/sync/push.ts`)**: `MAX_PER_PUSH` bounds single-push volume to `50,000` items (`[src/sync/push.ts:33-33]()`). Batches are dynamically sized using `discoveryDoc.max_batch_size` (`[src/sync/cli.ts:62-62]()`).
- **Reconciliation Holdback (`src/sync/push.ts`)**: `RECONCILE_SETTLE_MS` enforces a 24-hour quiet period for Copilot sessions before their served calls are eligible for sync (`[src/sync/push.ts:75-75]()`). This prevents intermediate reconciliation shifts from transmitting conflicting states that the server cannot mutate.
- **Sent Ledger (`src/sync/ledger.ts`)**: Tracks transmission records via local hash ledgers. `codeburn sync reset --confirm` clears this ledger to force re-transmission (`[docs/sync/README.md:77-83]()`).

Sources: `[src/sync/push.ts:1-144]`, `[docs/sync/README.md:38-84]()`

---

## 4. Consent Management and Fingerprinting

Automatic scheduled synchronization requires explicit user consent, bound to an acceptance fingerprint that encapsulates outbound fields, cadences, and destination parameters.

| Function / Type | Location | Role |
| :--- | :--- | :--- |
| `computeAcceptanceFingerprint` | `[src/sync/consent.ts:50-62]()` | Computes a SHA-256 hash of the complete sync configuration contract (`WIRE_CONTRACT_VERSION`). |
| `buildDisclosure` | `[src/sync/consent.ts:73-108]()` | Generates human-readable plain text outlining what data is sent and what stays local. |
| `detectFingerprintChanges` | `[src/sync/consent.ts:150-184]()` | Compares stored acceptance records against current settings to detect drift (e.g. added fields, changed destination). |
| `buildReceipt` | `[src/sync/consent.ts:142-148]()` | Records execution receipts for automatic background runs. |

Sources: `[src/sync/consent.ts:1-185]`, `[tests/sync-consent.test.ts:20-132]()`

---

## 5. Scheduled Sync Automation

The scheduler installer sets up background execution for unattended telemetry pushes.

- **macOS LaunchAgent (`src/sync/schedule-installer.ts`)**: `installSchedule(cadence, runtimePath, scriptPath)` writes a plist file to `~/Library/LaunchAgents/com.codeburn.sync-auto.plist` configured with `StartInterval` (86,400 seconds for daily, 3,600 seconds for hourly) and loads it using `/bin/launchctl` (`[src/sync/schedule-installer.ts:33-106]()`).
- **Fallback (`src/sync/schedule-installer.ts`)**: On non-macOS platforms, it outputs the appropriate `crontab` line for manual installation (`[src/sync/schedule-installer.ts:76-83]()`).

Sources: `[src/sync/schedule-installer.ts:1-139]`

---

## 6. CLI Command Integration

The `sync` command group registers subcommands via Commander.js in `src/sync/cli.ts` (`[src/sync/cli.ts:111-176]()`):
- `codeburn sync setup <url>`: Fetches discovery docs, initializes OIDC login with PKCE, binds local callback server, and stores credentials.
- `codeburn sync push`: Collects unsent calls, filters through the ledger, and pushes OTLP batches. Supports `--since`, `--dry-run`, and `--attribution`.
- `codeburn sync status`: Inspects current endpoint configuration, authentication state, and last sync timestamps.
- `codeburn sync logout`: Revokes tokens at the identity provider and removes stored credentials.
- `codeburn sync reset --confirm`: Clears the local sent-ledger.

Sources: `[src/sync/cli.ts:1-176]`, `[docs/sync/README.md:20-84]()`

---

# Page: Device Sharing and Combined Scope

# Device Sharing and Combined Scope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/redact.ts](src/mcp/redact.ts)
- [src/sharing/client.ts](src/sharing/client.ts)
- [src/sharing/discovery.ts](src/sharing/discovery.ts)
- [src/sharing/host.ts](src/sharing/host.ts)
- [src/sharing/identity.ts](src/sharing/identity.ts)
- [src/sharing/pairing.ts](src/sharing/pairing.ts)
- [src/sharing/prompt.ts](src/sharing/prompt.ts)
- [src/sharing/sanitize.ts](src/sharing/sanitize.ts)
- [src/sharing/share-run.ts](src/sharing/share-run.ts)
- [src/sharing/share-server.ts](src/sharing/share-server.ts)
- [src/sharing/store.ts](src/sharing/store.ts)
- [src/spend-flow.ts](src/spend-flow.ts)
- [src/text-table.ts](src/text-table.ts)
- [tests/cli-emitters.test.ts](tests/cli-emitters.test.ts)
- [tests/cli-json-daily.test.ts](tests/cli-json-daily.test.ts)
- [tests/devices-json.test.ts](tests/devices-json.test.ts)
- [tests/fixtures/mock-discovery-register.mjs](tests/fixtures/mock-discovery-register.mjs)
- [tests/mcp-redact.test.ts](tests/mcp-redact.test.ts)
- [tests/sharing/host.test.ts](tests/sharing/host.test.ts)
- [tests/sharing/malformed-request.test.ts](tests/sharing/malformed-request.test.ts)
- [tests/sharing/pairing.test.ts](tests/sharing/pairing.test.ts)
- [tests/sharing/sanitize.test.ts](tests/sharing/sanitize.test.ts)
- [tests/sharing/transport.test.ts](tests/sharing/transport.test.ts)
- [tests/spend-flow.test.ts](tests/spend-flow.test.ts)

</details>



## Purpose and Scope
This page documents the implementation of the `src/sharing/` subsystem, which enables peer-to-peer secure local network device discovery, cryptographic identity management, mutual TLS (mTLS) transport with certificate pinning, privacy-preserving usage sanitization, and local-versus-combined scope aggregation.

Sources: `[src/sharing/host.ts:1-246]`, `[src/sharing/share-server.ts:1-205]`, `[src/sharing/sanitize.ts:1-34]`, `[src/sharing/discovery.ts:1-81]`

---

## 1. Cryptographic Identity and Pairing Subsystem
Each CodeBurn instance establishes a unique cryptographic identity consisting of an ephemeral or persisted self-signed X.509 certificate and private key managed via `src/sharing/identity.ts` and `src/sharing/store.ts`. Peer trust is established through either a time-based One-Time PIN generated via `pairingCode` in `src/sharing/pairing.ts` or an interactive approve-style prompt (`POST /api/peer/pair-request`).

- **Identity Generation**: Loads or creates a persistent node identity containing the key material and SHA-256 certificate fingerprint (`certFingerprint`) [src/sharing/pairing.ts:7-7]().
- **Peer Store**: `PeerStore` maintains authorized peer tokens bound strictly to a remote client's verified TLS certificate fingerprint [src/sharing/share-server.ts:26-30]().

```
+-----------------------------------------------------------------+
|                        Identity Layer                           |
|  - loadOrCreateIdentity() [src/sharing/identity.ts]             |
|  - certFingerprint()      [src/sharing/pairing.ts]              |
|  - PeerStore              [src/sharing/pairing.ts]              |
+-----------------------------------------------------------------+
```

Sources: `[src/sharing/share-server.ts:26-30]`, `[src/sharing/pairing.ts:7-7]`

---

## 2. mDNS Discovery and Advertiser
Device discovery utilizes multicast DNS (mDNS) via the `bonjour-service` library to advertise usage sharing nodes on the local subnet without requiring static IP addresses [src/sharing/discovery.ts:1-80]().

### Diagram: Discovery and Pairing Pipeline (Natural Language to Code Entity Space)
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["LocalNetworkDiscovery"] --> B["UserApprovalPrompt"]
    B --> C["TokenExchange"]
  end
  subgraph "CodeEntitySpace"
    D["browse() src/sharing/discovery.ts"] --> E["pairRequest() src/sharing/client.ts"]
    E --> F["ShareServer.route() src/sharing/share-server.ts"]
    F --> G["PeerStore.pair() src/sharing/pairing.ts"]
  end
  A --> D
  B --> E
  C --> F
```
Sources: `[src/sharing/discovery.ts:36-80]`, `[src/sharing/client.ts:92-96]`, `[src/sharing/share-server.ts:142-164]`, `[src/sharing/pairing.ts:7-7]`

- **`advertise()`**: Publishes a service announcement of type `codeburn` containing the device fingerprint (`fp`), display name (`dn`), and protocol version (`v`) [src/sharing/discovery.ts:10-17]().
- **`browse()`**: Scans the local network for active services for a specified `timeoutMs`, deduplicating results by certificate fingerprint [src/sharing/discovery.ts:36-80]().

Sources: `[src/sharing/discovery.ts:10-80]`

---

## 3. Host/Client Transport and Share Server
Communication between peer devices occurs over HTTPS backed by mutual TLS. The client inspects the server's certificate fingerprint during the TLS handshake to implement SSH/Syncthing-style Trust-On-First-Use (TOFU) [src/sharing/client.ts:25-27]().

### Diagram: Mutual TLS and Request Flow (Code Entity Space)
```mermaid
graph TD
  subgraph "ClientTransport"
    H["call() src/sharing/client.ts"] --> I["fetchUsage() src/sharing/client.ts"]
  end
  subgraph "ServerTransport"
    I --> J["ShareServer.handle() src/sharing/share-server.ts"]
    J --> K["clientFingerprint() src/sharing/share-server.ts"]
    K --> L["PeerStore.authorize() src/sharing/pairing.ts"]
  end
```
Sources: `[src/sharing/client.ts:28-80]`, `[src/sharing/client.ts:98-103]`, `[src/sharing/share-server.ts:75-102]`, `[src/sharing/share-server.ts:69-73]`, `[src/sharing/pairing.ts:7-7]`

- **`call()`**: Manages socket connections, enforcing `CONNECT_TIMEOUT_MS` (3000ms) for TCP establishment and validating `expectedFingerprint` against the peer certificate [src/sharing/client.ts:13-79]().
- **`ShareServer`**: Binds an HTTPS server configured with `requestCert: true`. Incoming requests are routed through `/api/peer/hello`, `/api/peer/pair`, `/api/peer/pair-request`, and `/api/usage` [src/sharing/share-server.ts:30-40, 113-175]().

Sources: `[src/sharing/client.ts:13-80]`, `[src/sharing/share-server.ts:30-175]`

---

## 4. Payload Sanitization and Privacy
Before any usage payload leaves the local device via `/api/usage`, it is passed through `sanitizeForSharing()` in `src/sharing/sanitize.ts` [src/sharing/sanitize.ts:1-34]().

- **Redaction Guarantees**: Strips sensitive identifying data including project names, file paths, per-session details (`topProjects`, `topSessions`), and active `liveSessions` blocks which expose branch names [src/sharing/sanitize.ts:9-34]().
- **Preserved Aggregates**: Retains high-level metrics such as total cost, API call counts, cache performance, and model/tool/task usage distributions [src/sharing/sanitize.ts:5-8]().

```typescript
export function sanitizeForSharing(payload: MenubarPayload): MenubarPayload {
  const timeline = payload.history?.timeline
  const { liveSessions: _liveSessions, ...rest } = payload
  return {
    ...rest,
    current: {
      ...payload.current,
      topProjects: [],
      topSessions: [],
    },
    history: {
      ...payload.history,
      ...(timeline ? {
        timeline: {
          ...timeline,
          sessionSeries: [],
          points: timeline.points.map(point => ({ ...point, sessions: [] })),
        },
      } : {}),
    },
  }
}
```

Sources: `[src/sharing/sanitize.ts:9-34]`, `tests/sharing/sanitize.test.ts:46-81`

---

## 5. Combined vs. Local Scope Aggregation
The host device aggregates usage data retrieved from remote peers alongside its own local runtime state via functions defined in `src/sharing/host.ts` [src/sharing/host.ts:1-245]().

- **`summarizeOneDevice()`**: Computes token usage, costs, and cache metrics for a single device, falling back from period-scoped `current` counters to windowed daily history where necessary [src/sharing/host.ts:52-89]().
- **`summarizeDeviceUsage()`**: Combines individual device summaries into a single `CombinedUsage` payload containing both a `perDevice` breakdown array and a cumulative `combined` totals object [src/sharing/host.ts:91-112]().
- **Error Resilience**: Unreachable or failed peer requests produce an `error` property on the device summary object but are cleanly excluded from the combined totals computation without dropping the row [src/sharing/host.ts:52-112]().

| Field | Local Scope | Combined Scope |
| :--- | :--- | :--- |
| **Data Source** | Local disk parsed session files & caches | Local summary + remote `/api/usage` payloads |
| **Project Details** | Fully visible (paths, repository names) | Stripped/Sanitized (`topProjects` empty) |
| **Aggregation** | Single-node metrics | Reduced sum across all reachable device summaries |

Sources: `[src/sharing/host.ts:52-112]`, `[tests/sharing/host.test.ts:71-155]`

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/renderer/components/TeamRegistry.tsx](app/renderer/components/TeamRegistry.tsx)
- [app/renderer/lib/platform.ts](app/renderer/lib/platform.ts)
- [app/renderer/sections/InstallFlow.tsx](app/renderer/sections/InstallFlow.tsx)
- [app/renderer/sections/PluginDetails.tsx](app/renderer/sections/PluginDetails.tsx)
- [app/renderer/sections/Plugins.module.css](app/renderer/sections/Plugins.module.css)
- [app/renderer/sections/Plugins.test.tsx](app/renderer/sections/Plugins.test.tsx)
- [app/renderer/sections/Plugins.tsx](app/renderer/sections/Plugins.tsx)
- [app/renderer/sections/SettingsSharing.tsx](app/renderer/sections/SettingsSharing.tsx)
- [scripts/sign-plugin.mjs](scripts/sign-plugin.mjs)
- [scripts/smoke-plugin-socket.mjs](scripts/smoke-plugin-socket.mjs)
- [src/plugins/cli.ts](src/plugins/cli.ts)
- [src/plugins/exporter.ts](src/plugins/exporter.ts)
- [src/plugins/keys.ts](src/plugins/keys.ts)
- [src/plugins/loader.ts](src/plugins/loader.ts)
- [src/plugins/manifest.ts](src/plugins/manifest.ts)
- [tests/plugin-exporter.test.ts](tests/plugin-exporter.test.ts)
- [tests/plugin-signing.test.ts](tests/plugin-signing.test.ts)
- [tests/plugin-socket.test.ts](tests/plugin-socket.test.ts)
- [tests/plugin-tar-security.test.ts](tests/plugin-tar-security.test.ts)

</details>



The plugin system in CodeBurn (`src/plugins/`) provides an extension mechanism allowing third-party modules to contribute custom CLI commands, OTLP sync attributes, payload sections, and span kinds. Operating under a strict "deny-by-default" security model, plugins are sandboxed, cryptographically verified via Ed25519 signatures, and gated behind explicit user installation and opt-in flags.

---

## Architecture Overview and Subsystem Components

The plugin subsystem consists of several core modules coordinating manifest validation, cryptographic verification, execution sandboxing via subprocesses, a command-line inspection tool, and a desktop GUI manager.

```mermaid
graph TD
    subcode["Natural Language Space"]
    code["Code Entity Space"]

    subcode -->|"User Plugin Directory"| Dir["~/.config/codeburn/plugins/"]
    Dir -->|"Raw Files"| Loader["loadPlugins() in src/plugins/loader.ts"]
    
    subcode -->|"Signature Check"| Verif["verifyPlugin() in src/plugins/loader.ts"]
    subcode -->|"Manifest Parsing"| Mani["parsePluginManifest() in src/plugins/manifest.ts"]
    subcode -->|"Sync Enrichment"| Exp["collectPluginEnrichment() in src/plugins/exporter.ts"]
    subcode -->|"CLI Inspection"| Cli["registerPluginCommands() in src/plugins/cli.ts"]
    subcode -->|"Electron GUI"| Ui["PluginsSection in app/renderer/sections/Plugins.tsx"]

    Loader -->|Reads| Mani
    Loader -->|Validates| Verif
    Exp -->|Spawns| ExporterScript["exporters/sync.mjs"]
    Cli -->|Inpsects| Loader
    Ui -->|IPC Bridge| Cli

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Mapping natural language concepts of plugin loading, verification, and UI management to CodeBurn entity implementations.*

Sources: `src/plugins/loader.ts`, `src/plugins/manifest.ts`, `src/plugins/exporter.ts`, `src/plugins/cli.ts`, `app/renderer/sections/Plugins.tsx`

---

## Manifest and Compatibility Engine

Plugins define their capabilities and requirements in a `codeburn-plugin.json` file [src/plugins/loader.ts:39](). The manifest parser validates metadata, version strings, and capability declarations.

- **Capabilities**: Declarative arrays for `commands`, `syncAttributes` (with required disclosures), `payloadSections`, and `spanKinds`.
- **CLI Compatibility**: The `cliCompat` field specifies a semver range (e.g., `>=0.9.22`) checked against `currentCliVersion()` from the root `package.json` [src/plugins/loader.ts:35-37]().
- **Size Bounds**: Manifest files exceeding 64 KiB are rejected immediately to prevent denial-of-service via malformed large JSON files [src/plugins/loader.ts:187-188]().

Sources: `src/plugins/loader.ts`, `src/plugins/manifest.ts`

---

## Loader and Deny-by-Default Security

The loading mechanism (`loadPlugins` in `src/plugins/loader.ts`) discovers plugin directories under `~/.config/codeburn/plugins/` [src/plugins/loader.ts:45-47](). Every plugin is categorized as either `loaded` or `rejected` with an explicit reason string [src/plugins/loader.ts:41-43]().

To maintain safety across the core telemetry and sync pipelines, the loader enforces:
1. **Deny-by-Default**: Unsigned plugins are rejected unless `CODEBURN_PLUGIN_DEV=1` is explicitly set in the environment [src/plugins/loader.ts:53-59]().
2. **Symlink Prohibition**: Any symbolic links discovered recursively within a plugin directory trigger an immediate rejection (`symlink present`), preventing directory traversal attacks [src/plugins/loader.ts:86-90, 119-134]().
3. **Byte-Identical Guarantee**: When no plugins are installed or loaded, OTLP payloads and menubar metrics remain bit-for-bit identical to the core implementation, ensuring zero runtime overhead or side effects [tests/plugin-socket.test.ts:83-106]().

Sources: `src/plugins/loader.ts`, `tests/plugin-socket.test.ts`

---

## Cryptographic Signing and Verification

Release plugins are signed using Ed25519 public-key cryptography. The verification hook (`verifyPlugin`) computes a canonical digest of all regular files (excluding the signature file and runtime-mutable `sections/` directory) sorted in codepoint order [src/plugins/loader.ts:63-116]().

```mermaid
graph TD
    Start[Plugin Directory] --> ReadSig["Read codeburn-plugin.sig"]
    ReadSig --> CheckAlg{Alg is ed25519?}
    CheckAlg -- No --> Reject[Reject: Unknown Algorithm]
    CheckAlg -- Yes --> CheckKey{KeyId in RELEASE_PUBLIC_KEYS?}
    CheckKey -- No --> RejectKey[Reject: Unknown Key ID]
    CheckKey -- Yes --> CheckSym{Contains Symlinks?}
    CheckSym -- Yes --> RejectSym[Reject: Symlink Present]
    CheckSym -- No --> WalkFiles["Walk & Hash Files (Codepoint Order)"]
    WalkFiles --> Canonical["Construct Canonical JSON Digest"]
    Canonical --> CryptoVal["cryptoVerify(digest, signature, pubKeyPem)"]
    CryptoVal --> Valid{Valid Signature?}
    Valid -- No --> RejectSig[Reject: Bad Signature]
    Valid -- Yes --> Accept[Plugin Loaded Successfully]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Detailed data flow and security validation steps executed by `verifyPlugin` in `src/plugins/loader.ts`.*

Sources: `src/plugins/loader.ts`, `tests/plugin-signing.test.ts`, `scripts/sign-plugin.mjs`

- **Key Management**: Known release keys are maintained in `RELEASE_PUBLIC_KEYS` (`src/plugins/keys.ts`) [src/plugins/loader.ts:21]().
- **Signing Utility**: Developers and release pipelines use `scripts/sign-plugin.mjs` to generate keypairs (`keygen`) and sign plugin directories (`sign`) using the `CODEBURN_SIGNING_KEY` environment variable [scripts/sign-plugin.mjs:1-110]().

Sources: `src/plugins/loader.ts`, `tests/plugin-signing.test.ts`, `scripts/sign-plugin.mjs`

---

## Exporter Seam and Enrichment Pipeline

When preparing OTLP sync payloads, CodeBurn invokes optional plugin exporters located at `exporters/sync.mjs` via `collectPluginEnrichment` (`src/plugins/exporter.ts`) [src/plugins/exporter.ts:1-100]().

- **Subprocess Isolation**: Exporters run as isolated child processes receiving call batches over `stdin` and returning JSON enrichment data over `stdout` [src/plugins/exporter.ts:10-15, 167-188]().
- **Fault Tolerance**: Crashes, timeouts (default 30 seconds), or malformed output generate an `stderr` notice, and the push proceeds without plugin enrichment [src/plugins/exporter.ts:7-8, 108-111, 145-205]().
- **Attribute Guarding**: All returned attributes and extra spans are filtered against the plugin's declared `syncAttributes` and `spanKinds` using `filterPluginAttributes` to prevent unauthorized data exfiltration [src/plugins/exporter.ts:115-147]().

Sources: `src/plugins/exporter.ts`, `tests/plugin-exporter.test.ts`

---

## Plugin CLI and Inspection Socket

Plugin introspection is exposed through Commander.js routing in `src/plugins/cli.ts` [src/plugins/cli.ts:1-32]().

| Command | Description |
| :--- | :--- |
| `codeburn plugin list` | Lists all discovered plugins with status (`loaded` or `rejected`) and rejection reasons [src/plugins/cli.ts:33-84](). |
| `codeburn plugin info <name>` | Prints the full manifest and on-disk payload sections for a loaded plugin [src/plugins/cli.ts:86-123](). |
| `codeburn plugin verify <name>` | Re-runs cryptographic and structural verification checks on a named plugin [src/plugins/cli.ts:125-145](). |
| `codeburn plugin add <source>` | Installs a plugin from a local directory path or organization source [src/plugins/cli.ts:147-162](). |

Sources: `src/plugins/cli.ts`, `tests/plugin-socket.test.ts`

---

## Tar Security and Smoke Tests

To ensure robust handling of bundled plugins distributed via archives:
- **Tar Security**: Tests validate that tar extraction routines prevent path traversal attacks (e.g., `../../` relative paths in archive headers) and enforce strict file permission boundaries.
- **Socket Smoke Tests**: `scripts/smoke-plugin-socket.mjs` exercises end-to-end integration between the CLI plugin socket, loader checks, and mock exporter processes.

Sources: `tests/plugin-tar-security.test.ts`, `scripts/smoke-plugin-socket.mjs`

---

## GUI Plugins Section and Platform Constraints

The Electron desktop application exposes a dedicated **Plugins** management section (`app/renderer/sections/Plugins.tsx`) and install flow wizard (`app/renderer/sections/InstallFlow.tsx`) [app/renderer/sections/Plugins.tsx:1-170](), [app/renderer/sections/InstallFlow.tsx:1-182]().

- **Platform Constraints**: Because the plugin runtime subprocess architecture is currently unsupported on Windows (`win32`), the renderer detects the operating system via platform checks and displays a descriptive "Plugins are coming to Windows" panel, bypassing CLI polling entirely [app/renderer/sections/Plugins.tsx:23-49, 155-171]().
- **Management UI**: On macOS and Linux, the UI renders status badges, capability summaries, signature verification triggers, removal confirmation dialogs, and a multi-step installation stepper supporting local folders and organization sources [app/renderer/sections/Plugins.tsx:51-170](), [app/renderer/sections/InstallFlow.tsx:1-182]().

Sources: `app/renderer/sections/Plugins.tsx`, `app/renderer/sections/InstallFlow.tsx`, `app/renderer/sections/Plugins.test.tsx`, `app/renderer/lib/platform.ts`

---

# Page: Telemetry and Privacy

# Telemetry and Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-menubar-windows.yml](.github/workflows/release-menubar-windows.yml)
- [.github/workflows/windows-menubar-ci.yml](.github/workflows/windows-menubar-ci.yml)
- [app/electron/telemetry.test.ts](app/electron/telemetry.test.ts)
- [app/electron/telemetry.ts](app/electron/telemetry.ts)
- [src/menubar-installer.ts](src/menubar-installer.ts)
- [src/quota/codex.ts](src/quota/codex.ts)
- [src/quota/security.ts](src/quota/security.ts)
- [src/telemetry-snapshot.ts](src/telemetry-snapshot.ts)
- [tests/menubar-installer-windows.test.ts](tests/menubar-installer-windows.test.ts)
- [tests/menubar-installer.test.ts](tests/menubar-installer.test.ts)
- [tests/quota-codex-refresh.test.ts](tests/quota-codex-refresh.test.ts)
- [tests/telemetry-snapshot.test.ts](tests/telemetry-snapshot.test.ts)
- [windows/DEVELOPMENT.md](windows/DEVELOPMENT.md)
- [windows/src-tauri/src/telemetry.rs](windows/src-tauri/src/telemetry.rs)
- [windows/src/components/TelemetryNotice.tsx](windows/src/components/TelemetryNotice.tsx)
- [windows/src/lib/telemetry.ts](windows/src/lib/telemetry.ts)

</details>



## Purpose and Scope
This page documents CodeBurn's telemetry and privacy architecture. CodeBurn is a local-first application, meaning all session logs, costs, and project structures remain strictly on the user's machine by default. Optional telemetry exists solely to help improve the Electron desktop application and Windows tray app (`codeburn-menubar`). This page details the implementation of opt-in usage snapshots (`src/telemetry-snapshot.ts`) [src/telemetry-snapshot.ts:1-1](), the Electron consent and event queue (`app/electron/telemetry.ts`) [app/electron/telemetry.ts:1-25](), the Tauri/Rust telemetry engine (`windows/src-tauri/src/telemetry.rs`) [windows/src-tauri/src/telemetry.rs:1-22](), and absolute path privacy, credential redaction, and sanitization guarantees (`src/quota/security.ts`) [src/quota/security.ts:83-96]().

---

## 1. Opt-In Usage Snapshots (`src/telemetry-snapshot.ts`)

The richest event transmitted when telemetry is enabled is `usage_snapshot`. Computed locally by the CLI reporting engine, it packages high-level, bucketed statistics regarding model efficiency and task categories without exposing user prompts, file names, or codebase paths [app/electron/telemetry.ts:20-22]().

### Implementation Details
The snapshot flattens granular usage metrics into name-only and bucketed representations:
* **Models and Tasks**: Aggregates models by share percentage and maps them to generalized task categories (`Coding`, `Debugging`, `Refactoring`, etc.).
* **Session Buckets**: Session counts are discretized into logarithmic buckets (e.g., `100-1k`) rather than absolute numeric totals [app/electron/telemetry.test.ts:134-142]().
* **Schema Enforcement**: Explicit schema versions (`schema: 1` or `2`) are checked to prevent unrecognized fields from leaking custom metadata.

```mermaid
graph TD
    subgraph "Local Code Entity Space"
        A["parseAllSessions()"] --> B["usage-aggregator.ts"]
        B --> C["computeTelemetrySnapshot() src/telemetry-snapshot.ts"]
    end
    subgraph "Sanitization & Transmission"
        C --> D["sanitizeProps() app/electron/telemetry.ts"]
        D --> E["POST https://api.codeburn.app/v1/telemetry"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/telemetry-snapshot.ts:1-50](), [app/electron/telemetry.ts:20-27](), [app/electron/telemetry.test.ts:131-151]()*

---

## 2. Consent and Telemetry Architecture (Electron & Tauri)

CodeBurn provides desktop wrappers across operating systems: an Electron app (`app/`) and a Windows Tauri tray application (`windows/`). Both enforce strict consent-gating invariants before any network request is initialized [app/electron/telemetry.ts:10-15](), [windows/src-tauri/src/telemetry.rs:7-15]().

### Regional Defaults and Consent State
* **Conservative EU/EEA/UK/CH Defaults**: Installations in the EU, EEA, UK, or Switzerland (and regions with unknown locale data) default the telemetry toggle to `false`. All other regions default to `true`. In all cases, users must explicitly confirm on the onboarding screen [app/electron/telemetry.ts:13-14](), [app/electron/telemetry.test.ts:38-44]().
* **Install ID Rotation**: The sole identifier is a randomly generated UUID minted locally. If a user opts out or disables telemetry, the install ID is immediately rotated so that historical and future telemetry events cannot be linked across the state boundary [app/electron/telemetry.test.ts:76-82](), [windows/src-tauri/src/telemetry.rs:16-17]().
* **Shared State on Windows**: The Tauri tray app (`windows/src-tauri/src/telemetry.rs`) checks if the Electron desktop app's state file (`codeburn-desktop/telemetry.v1.json`) exists. If present, it adopts that decision and install ID, ensuring a single unified user choice across both desktop binaries [windows/src-tauri/src/telemetry.rs:11-16]().

```mermaid
graph TD
    subgraph "Consent Evaluation Flow"
        F["initializeTelemetry()"] --> G{{"Is Region in DEFAULT_OFF_COUNTRIES?"}}
        G -- Yes --> H["defaultEnabled = false"]
        G -- No --> I["defaultEnabled = true"]
        H --> J{{"User Onboarded & Enabled?"}}
        I --> J
        J -- No --> K["Drop Event / Queue Locally"]
        J -- Yes --> L["Flush Queue to API Endpoint"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [app/electron/telemetry.ts:30-39](), [windows/src-tauri/src/telemetry.rs:38-44]()*

---

## 3. Whitelist Sanitization and Property Gating

To guarantee that arbitrary strings, file paths, or debug logs never escape the local machine, CodeBurn implements a strict whitelist sanitizer (`sanitizeProps`) in both its TypeScript and Rust telemetry engines [app/electron/telemetry.ts:16-20](), [windows/src-tauri/src/telemetry.rs:17-21]().

### Sanitization Rules
1. **Event Name Whitelisting**: Only explicitly approved event identifiers (e.g., `app_open`, `section_view`, `usage_snapshot`, `optimize_apply`) are accepted. Unknown event names are dropped [app/electron/telemetry.ts:41-55](), [windows/src-tauri/src/telemetry.rs:48-60]().
2. **Leaf Typing**: Every property leaf value must be a short string (truncated at `MAX_STRING = 64` characters), a finite number, or a boolean. Dates, functions, classes, and deep object structures are dropped [app/electron/telemetry.ts:123-129]().
3. **Container & Depth Bounds**: 
   * `MAX_KEYS = 16` properties per object [app/electron/telemetry.ts:61]().
   * `MAX_ARRAY = 12` items per array [app/electron/telemetry.ts:60]().
   * `MAX_DEPTH = 5` nesting levels (accommodating models-to-tasks trees, nothing deeper) [app/electron/telemetry.ts:65]().
   * `MAX_LEAVES = 1000` total leaf nodes per event payload as an absolute circuit breaker [app/electron/telemetry.ts:68]().

| Parameter | Limit | Purpose |
| :--- | :--- | :--- |
| `MAX_STRING` | 64 chars | Truncates text fields to prevent leakage of file paths or argument strings. |
| `MAX_KEYS` | 16 | Limits object breadth. |
| `MAX_ARRAY` | 12 | Caps collection sizes in metrics. |
| `MAX_DEPTH` | 5 | Restricts container nesting to exact snapshot hierarchy. |
| `MAX_LEAVES` | 1000 | Prevents memory bloat and massive payloads. |

*Sources: [app/electron/telemetry.ts:57-68](), [windows/src-tauri/src/telemetry.rs:62-81]()*

---

## 4. Path Privacy, Redaction, and Secret Stripping

CodeBurn interacts with local authentication tokens, API keys, and sensitive CLI errors. The security subsystem (`src/quota/security.ts`) implements rigorous error sanitization and file permission checks to protect user secrets [src/quota/security.ts:83-103]().

### Sanitization of Sensitive Strings (`sanitizeError`)
Whenever error messages are logged or reported, `sanitizeError` strips tokens and credentials using strict regular expression replacements [src/quota/security.ts:83-96]():
* **Bearer Tokens**: `Bearer [token]` replaced with `[REDACTED]` [src/quota/security.ts:87]()
* **Anthropic Keys**: `sk-ant-[hash]` replaced with `[REDACTED]` [src/quota/security.ts:88]()
* **OpenAI Keys**: `sk-[hash]` replaced with `[REDACTED]` [src/quota/security.ts:89]()
* **Google OAuth Tokens**: `ya29.[hash]` replaced with `[REDACTED]` [src/quota/security.ts:92]()
* **GitHub OAuth Tokens**: `gho_`, `ghu_`, `ghp_` prefixes replaced with `[REDACTED]` [src/quota/security.ts:93]()
* **JWTs**: `eyJ[hash]` replaced with `[REDACTED]` [src/quota/security.ts:94]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        M["sanitizeError() src/quota/security.ts"] --> N["Regex Matcher: Bearer/sk-ant/sk-/ya29/gh*/eyJ"]
        N --> O["String Truncation (Max 240 chars)"]
        O --> P["Clean Sanitized Output"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/quota/security.ts:83-96]()*

### Credential File Security
Credential storage files (such as `auth.json` and OAuth token stores) are guarded by strict file-mode assertions (`assertSafeMode`) that reject symbolic links and broad file permissions (`0o077` checks on POSIX systems) before reading or writing data [src/quota/security.ts:98-127]().

*Sources: [src/quota/security.ts:83-127](), [app/electron/telemetry.ts:1-25](), [windows/src-tauri/src/telemetry.rs:1-22]()

---

# Page: Testing, Security, and Release

# Testing, Security, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/providers/codebuff.md](docs/providers/codebuff.md)
- [docs/providers/gemini.md](docs/providers/gemini.md)
- [docs/providers/open-design.md](docs/providers/open-design.md)
- [docs/release-acceptance/AGENT-RUNBOOK.md](docs/release-acceptance/AGENT-RUNBOOK.md)
- [docs/release-acceptance/ledger.schema.json](docs/release-acceptance/ledger.schema.json)
- [docs/release-acceptance/ledger/history.jsonl](docs/release-acceptance/ledger/history.jsonl)
- [docs/release-acceptance/templates/accuracy.csv](docs/release-acceptance/templates/accuracy.csv)
- [docs/release-acceptance/templates/click-through.csv](docs/release-acceptance/templates/click-through.csv)
- [docs/release-acceptance/templates/findings.csv](docs/release-acceptance/templates/findings.csv)
- [docs/release-acceptance/templates/residue.csv](docs/release-acceptance/templates/residue.csv)
- [tests/release-build-contract.test.ts](tests/release-build-contract.test.ts)

</details>



The CodeBurn project implements a rigorous, multi-layered quality, security, and release infrastructure. Because the tool indexes sensitive local LLM logs, executes in various system contexts (CLI, Electron desktop app, macOS menubar, and Windows tray), and manages external provider integrations, its reliability and defense-in-depth measures span Vitest suites, Semgrep hardening rules, cross-platform GitHub Actions workflows, and release-acceptance ledgers.

For details on test harnesses, see [Test Infrastructure and Patterns](#7.1).
For security guardrails, see [Security Hardening](#7.2).
For pipelines, see [CI, Packaging, and Release](#7.3).

## Test Infrastructure and Patterns

CodeBurn relies primarily on **Vitest** for TypeScript testing and **Swift XCTest** for the macOS menubar application (`mac/`). The test suite emphasizes isolated integration tests that simulate real-world provider directories using temporary home directories and static fixtures.

Tests are organized under `tests/` matching functional domains: provider parsers reside in `tests/providers/`, optimization detectors in `tests/optimize.test.ts`, and concurrency-sensitive lock tests under `tests/cache-refresh-lock-*.test.ts`. Because cross-process file locks are sensitive to worker pressure, the test script bifurcates parallel execution from serial lock validation as orchestrated in [.github/workflows/tests.yml:34-45]().

**Parsing Engine Test Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Tests)"
        T1[""should parse Claude logs""]
        T2[""should detect Cursor sessions""]
    end

    subgraph "Code Entity Space"
        VH[""Vitest makeTurn helper""]
        P_CL[""src/providers/claude.ts""]
        P_CU[""src/providers/sqlite.ts""]
        FIX[""tests/fixtures/""]
    end

    T1 --> P_CL
    T2 --> P_CU
    P_CL --> FIX
    P_CU --> FIX
    P_CL --> VH
    P_CU --> VH
```
Sources: [.github/workflows/tests.yml:34-45](), [CONTRIBUTING.md:27-44]()

For complete details on setup isolation, fake-home integration tests, upgrade-path corpora, performance harnesses, and Swift XCTest suites, see [Test Infrastructure and Patterns](#7.1).

## Security Hardening

CodeBurn adopts a defense-in-depth posture to safely process untrusted third-party log files, configure local credentials, and manage subprocess communications. 

Core hardening mechanisms include strict prevention of prototype pollution by banning unsafe property assignments on external inputs in hot paths [CONTRIBUTING.md:68-70](), bounded memory reads to prevent denial-of-service on bloated session files, safe argument patterns across CLI bridges, and credential sealing via platform keychains or DPAPI.

**Security Hardening Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Policies)"
        P1[""Prevent Prototype Pollution""]
        P2[""Bounded File Reads""]
    end

    subgraph "Code Entity Space"
        SG["".semgrep/rules/no-bracket-assign-hot-paths.yml""]
        SRC[""src/parser.ts""]
        PROV[""src/providers/""]
    end

    P1 --> SG
    P2 --> SRC
    SG --> SRC
    SG --> PROV
```
Sources: [CONTRIBUTING.md:68-70](), [.semgrep/rules/no-bracket-assign-hot-paths.yml]() (implied structure)

For details on Semgrep enforcement rules, CSV injection guards, safe argv validation, and credential sealing, see [Security Hardening](#7.2).

## CI, Packaging, and Release

Automated pipelines in GitHub Actions enforce continuous integration checks across Linux, macOS, and Windows environments [.github/workflows/tests.yml:1-92](). The build scripts enforce strict contracts, such as building from checked-in pricing catalogs rather than network mutations [tests/release-build-contract.test.ts:8-18]().

Releases follow structured acceptance protocols governed by agents and maintainers, tracking artifacts, checksums, and compliance against the release acceptance ledger schema (`docs/release-acceptance/ledger.schema.json`).

**CI and Release Pipeline Architecture**
```mermaid
graph LR
    subgraph "GitHub Actions Workflows"
        WF1["".github/workflows/tests.yml""]
        DP[""Desktop & Platform Matrices""]
    end

    subgraph "Release and Packaging Code Entities"
        BC[""tests/release-build-contract.test.ts""]
        LEDGER[""docs/release-acceptance/ledger.schema.json""]
        RUNBOOK[""docs/release-acceptance/AGENT-RUNBOOK.md""]
    end

    WF1 --> DP
    DP --> BC
    BC --> LEDGER
    LEDGER --> RUNBOOK
```
Sources: [.github/workflows/tests.yml:1-92](), [tests/release-build-contract.test.ts:1-18](), [docs/release-acceptance/ledger.schema.json:1-103]()

For details on GitHub Actions configurations, release-acceptance ledgers, NSIS/WiX installers, and distribution channels, see [CI, Packaging, and Release](#7.3).

---

# Page: Test Infrastructure and Patterns

# Test Infrastructure and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/release-acceptance/README.md](docs/release-acceptance/README.md)
- [docs/release-acceptance/cases.csv](docs/release-acceptance/cases.csv)
- [perf/BASELINES.md](perf/BASELINES.md)
- [perf/ITERATION-LOG.md](perf/ITERATION-LOG.md)
- [scripts/perf/gen-fixture.mjs](scripts/perf/gen-fixture.mjs)
- [scripts/perf/lib.mjs](scripts/perf/lib.mjs)
- [scripts/perf/run-metric.mjs](scripts/perf/run-metric.mjs)
- [src/cache-refresh-lock.ts](src/cache-refresh-lock.ts)
- [src/currency.ts](src/currency.ts)
- [src/doctor.ts](src/doctor.ts)
- [src/fetch-utils.ts](src/fetch-utils.ts)
- [src/providers/dsh.ts](src/providers/dsh.ts)
- [tests/cache-refresh-lock-process.test.ts](tests/cache-refresh-lock-process.test.ts)
- [tests/cache-refresh-lock.test.ts](tests/cache-refresh-lock.test.ts)
- [tests/cli-durable-totals.test.ts](tests/cli-durable-totals.test.ts)
- [tests/currency-rounding.test.ts](tests/currency-rounding.test.ts)
- [tests/dashboard-process-exit.test.ts](tests/dashboard-process-exit.test.ts)
- [tests/doctor.test.ts](tests/doctor.test.ts)
- [tests/env-isolation-declarations.test.ts](tests/env-isolation-declarations.test.ts)
- [tests/fetch-utils.test.ts](tests/fetch-utils.test.ts)
- [tests/fixtures/cache-refresh-worker.ts](tests/fixtures/cache-refresh-worker.ts)
- [tests/fixtures/dsh/bash-tool-turn.jsonl](tests/fixtures/dsh/bash-tool-turn.jsonl)
- [tests/parser-cache-refresh-timeout.test.ts](tests/parser-cache-refresh-timeout.test.ts)
- [tests/provider-env-declarations.test.ts](tests/provider-env-declarations.test.ts)
- [tests/providers/dsh.test.ts](tests/providers/dsh.test.ts)
- [tests/session-cache.test.ts](tests/session-cache.test.ts)
- [tests/setup/env-isolation-vars.ts](tests/setup/env-isolation-vars.ts)
- [tests/setup/env-isolation.ts](tests/setup/env-isolation.ts)
- [tests/single-pass-parse.test.ts](tests/single-pass-parse.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



CodeBurn utilizes **Vitest** as its primary testing framework, focusing on high-fidelity simulation of provider log environments, concurrency locking protocols, metric aggregation logic, and upgrade-path durability. The test suite is designed to ensure accuracy in cost calculation, session parsing, optimization heuristics, and cross-process safety across diverse AI provider formats.

## Test Organization and File Structure

The test suite mirrors the source directory structure, incorporating specialized directories for provider parsing, hardening, concurrency locks, and environment sanitization.

| Directory | Purpose |
| :--- | :--- |
| `tests/` | General logic tests for aggregators, cost models, concurrency locks, and utilities (`session-cache.test.ts`, `cache-refresh-lock.test.ts`, `cli-durable-totals.test.ts`). |
| `tests/providers/` | Provider-specific parsing and discovery tests (Claude, Codex, Cursor, DSH zstd logs, etc.). |
| `tests/security/` | Hardening tests for prototype pollution, CSV injection, and bounded input reads. |
| `tests/fixtures/` | Reusable session log snippets, mock filesystem structures, and worker stubs (`cache-refresh-worker.ts`). |
| `tests/setup/` | Environment isolation scripts (`env-isolation.ts`, `env-isolation-vars.ts`) scrubbing shell variables. |
| `scripts/perf/` | Performance harness runners (`run-metric.mjs`, `gen-fixture.mjs`) and performance benchmarking tools. |

**Sources:**
- [tests/session-cache.test.ts:1-28]()
- [tests/cache-refresh-lock.test.ts:1-13]()
- [tests/providers/dsh.test.ts:1-10]()
- [vitest.config.ts:1-16]()

## Vitest Configuration and Environment Isolation

Vitest is configured via `vitest.config.ts`, defining exclusions for stale worktree directories, establishing a 30-second test timeout for I/O heavy worker pool tests, and enforcing global environment setup files [vitest.config.ts:4-15]().

To prevent developer shell environments from leaking personal session data into fixture-based tests, CodeBurn runs `tests/setup/env-isolation.ts` before every test worker execution [tests/setup/env-isolation.ts:1-11](). This isolation module performs four primary actions:
1. Mints an isolated sandbox temporary directory via `mkdtempSync` [tests/setup/env-isolation.ts:39]().
2. Redirects home and configuration directories (`HOME`, `XDG_*`, `APPDATA`, `LOCALAPPDATA`) to point strictly at the sandbox [tests/setup/env-isolation.ts:14-16,45]().
3. Clears explicit provider environment overrides so unconfigured tests return default states rather than the developer's local values [tests/setup/env-isolation.ts:17-18,46]().
4. Pins timezone variables to `UTC` and activates pricing/FX snapshot flags (`CODEBURN_PRICING_SNAPSHOT_ONLY=1`, `CODEBURN_FX_NO_FETCH=1`) to prevent upstream network calls from shifting deterministic test assertions [tests/setup/env-isolation.ts:52-63]().

**Data Flow: Test Environment Isolation**
Title: "Environment Isolation and Sandbox Hydration"
```mermaid
graph TD
    subgraph "Vitest Runtime"
        A["vitest.config.ts"] -->|"setupFiles"| B["tests/setup/env-isolation.ts"]
    end

    subgraph "Isolation Pipeline"
        B --> C["mkdtempSync() -> Sandbox TempDir"]
        C --> D["Redirect HOME, XDG_*, APPDATA"]
        D --> E["Clear Provider Env Overrides (CLEARED)"]
        E --> F["Pin process.env.TZ = 'UTC'"]
        F --> G["Set CODEBURN_PRICING_SNAPSHOT_ONLY=1"]
    end

    subgraph "Test Execution"
        G --> H["Isolated Test Case"]
    end
```

**Sources:**
- [vitest.config.ts:1-16]()
- [tests/setup/env-isolation.ts:1-67]()
- [tests/setup/env-isolation-vars.ts:1-1]()

## Cache Integrity, Concurrency, and Lock Testing

CodeBurn heavily tests session caching (`session-cache.test.ts`) and cross-process refresh locking (`cache-refresh-lock.test.ts`, `cache-refresh-lock-process.test.ts`).

### Session Cache Testing
Tests in `tests/session-cache.test.ts` verify round-trip persistence, negative-result caching (preserving `failed: true` markers across loads to avoid re-parsing corrupt files), estimated-cost flag preservation, and version mismatch handling [tests/session-cache.test.ts:97-192](). Version-suffixed directory structures (`session-cache.v{VERSION}`) are strictly asserted [tests/session-cache.test.ts:205-210]().

### Concurrency and Refresh Lock Testing
The warm session cache refresh lock coordinates concurrent CLI runs, background menubar polling, and desktop app watchers. Tests in `tests/cache-refresh-lock.test.ts` validate lock acquisition, release, monotonic clock deadlines, stale lock identification, and same-process serialization [tests/cache-refresh-lock.test.ts:50-141](). Furthermore, `tests/cache-refresh-lock-process.test.ts` spawns real child processes (`cache-refresh-worker.ts`) to verify multi-process race conditions on stale or zero-byte locks [tests/cache-refresh-lock-process.test.ts:39-91]().

**Data Flow: Cache Refresh Lock Contention**
Title: "Multi-Process Cache Refresh Lock Contention"
```mermaid
graph TD
    subgraph "Process Spawn"
        A["spawnCliWorker()"] --> B["acquireCacheRefreshLock()"]
    end

    subgraph "Lock Check"
        B --> C{"createExclusive() wx"}
        C -->|"Success"| D["Acquired: Write pid, token, at"]
        C -->|"File Exists"| E["Read LockRecord & Check pidLooksAlive()"]
    end

    subgraph "Stale & Dead Resolution"
        E -->|"Holder Dead / Stale > staleMs"| F["Takeover / Unlink & Reacquire"]
        E -->|"Holder Active & Heartbeating"| G["Poll & Wait / Timed-Out"]
    end
```

**Sources:**
- [tests/session-cache.test.ts:1-210]()
- [tests/cache-refresh-lock.test.ts:50-165]()
- [tests/cache-refresh-lock-process.test.ts:50-131]()
- [src/cache-refresh-lock.ts:1-167]()

## Upgrade-Path Corpus and Durable Totals Testing

A critical test suite in `tests/cli-durable-totals.test.ts` guards against historical data loss when provider transcripts age out or are deleted (such as Claude Code's 30-day transcript retention policy) [tests/cli-durable-totals.test.ts:20-29]().

The suite tests that when historical session files are no longer present on disk, CodeBurn correctly unions surviving live data with carried-forward historical daily summaries stored in the durable daily cache (`daily-cache.v{VERSION}.json`). It verifies that overview reports, CLI date ranges, and menubar payloads yield exact parity across carried and live data domains [tests/cli-durable-totals.test.ts:73-142]().

**Sources:**
- [tests/cli-durable-totals.test.ts:1-147]()

## Provider Testing Patterns & Compression Frames

Provider test suites use factory fixtures and mock filesystems to exercise parsing logic. For example, `tests/providers/dsh.test.ts` tests the DeepSeek Harness (`dsh`) provider [tests/providers/dsh.test.ts:7-10](). Because DSH session logs consist of concatenations of independent `zstd` frames (one per appended event batch), the test suite validates multi-frame zstd decompression and boundary scanning without relying on single-frame assumptions [tests/providers/dsh.test.ts:11-21]().

**Data Flow: DSH Zstd Parser Testing**
Title: "DSH Zstd Compressed Stream Parsing"
```mermaid
graph LR
    subgraph "Test Fixture"
        A["writeZstdSession()"] --> B["Concatenated Zstd Frames"]
    end

    subgraph "Parser Execution"
        B --> C["scanZstdFrames() src/providers/dsh.ts"]
        C --> D["zstdDecompress() per Frame"]
        D --> E["ParsedProviderCall[]"]
    end

    subgraph "Assertion"
        E --> F["calculateCost() & Model Attribution"]
    end
```

**Sources:**
- [tests/providers/dsh.test.ts:1-144]()
- [src/providers/dsh.ts:56-100]()

## Performance Harness and Baselines

CodeBurn includes a performance testing harness located in `scripts/perf/` and tracked against baselines in `perf/BASELINES.md`. 

The harness scripts (`scripts/perf/run-metric.mjs`, `scripts/perf/gen-fixture.mjs`) generate synthetic large-scale session corpuses (simulating thousands of turns and hundreds of megabytes of JSONL logs) to benchmark cold-start parser throughput, sharded session-cache hydration speeds, and aggregation memory ceilings. Local run receipts are stored in `perf/results/` (ignored by git) to track regression performance across commits [:.gitignore:39-40]().

**Sources:**
- [perf/BASELINES.md:1-1]()
- [scripts/perf/run-metric.mjs:1-1]()
- [scripts/perf/gen-fixture.mjs:1-1]()

## Swift XCTest Suites

For the native macOS menubar application (`mac/`), CodeBurn maintains native Swift XCTest suites alongside the TypeScript Vitest codebase. These XCTest suites validate SwiftUI state transitions, menubar payload decoding (`MenubarPayload`), Keychain secure credential caching, and the Capacity Dock's pointer update coalescing logic under native macOS execution runtimes.

**Sources:**
- [Package.swift]()

---

# Page: Security Hardening

# Security Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/quota/codex-refresh.test.ts](app/electron/quota/codex-refresh.test.ts)
- [app/electron/quota/codex.test.ts](app/electron/quota/codex.test.ts)
- [app/electron/quota/codex.ts](app/electron/quota/codex.ts)
- [app/electron/quota/security.ts](app/electron/quota/security.ts)
- [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift](mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift)
- [mac/Sources/CodeBurnMenubar/Data/ClaudeSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/ClaudeSubscriptionService.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodexCredentialStore.swift](mac/Sources/CodeBurnMenubar/Data/CodexCredentialStore.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodexSubscriptionService.swift](mac/Sources/CodeBurnMenubar/Data/CodexSubscriptionService.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodexUsage.swift](mac/Sources/CodeBurnMenubar/Data/CodexUsage.swift)
- [mac/Sources/CodeBurnMenubar/Security/SafeFile.swift](mac/Sources/CodeBurnMenubar/Security/SafeFile.swift)
- [mac/Tests/CodeBurnMenubarTests/CodexPlanParsingTests.swift](mac/Tests/CodeBurnMenubarTests/CodexPlanParsingTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CodexQuotaSummaryTests.swift](mac/Tests/CodeBurnMenubarTests/CodexQuotaSummaryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CodexResetCreditsTests.swift](mac/Tests/CodeBurnMenubarTests/CodexResetCreditsTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CredentialKeychainCacheRedTests.swift](mac/Tests/CodeBurnMenubarTests/CredentialKeychainCacheRedTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CredentialKeychainContinuityTests.swift](mac/Tests/CodeBurnMenubarTests/CredentialKeychainContinuityTests.swift)
- [scripts/sign-plugin.mjs](scripts/sign-plugin.mjs)
- [scripts/smoke-plugin-socket.mjs](scripts/smoke-plugin-socket.mjs)
- [src/cli-date.ts](src/cli-date.ts)
- [src/export.ts](src/export.ts)
- [src/fs-utils.ts](src/fs-utils.ts)
- [src/plugins/cli.ts](src/plugins/cli.ts)
- [src/plugins/exporter.ts](src/plugins/exporter.ts)
- [src/plugins/keys.ts](src/plugins/keys.ts)
- [src/plugins/loader.ts](src/plugins/loader.ts)
- [src/plugins/manifest.ts](src/plugins/manifest.ts)
- [tests/cli-date.test.ts](tests/cli-date.test.ts)
- [tests/date-range-filter.test.ts](tests/date-range-filter.test.ts)
- [tests/export.test.ts](tests/export.test.ts)
- [tests/fs-utils.test.ts](tests/fs-utils.test.ts)
- [tests/plugin-exporter.test.ts](tests/plugin-exporter.test.ts)
- [tests/plugin-signing.test.ts](tests/plugin-signing.test.ts)
- [tests/plugin-socket.test.ts](tests/plugin-socket.test.ts)
- [tests/plugin-tar-security.test.ts](tests/plugin-tar-security.test.ts)

</details>



This page documents the security architecture and hardening measures implemented across CodeBurn to protect against vulnerabilities such as prototype pollution, denial of service via unbounded file reads, CSV formula injection, unsafe subprocess argv handling, insecure credential persistence across Keychain/DPAPI, and archive/URL path traversal during plugin installation.

---

## 1. Prototype Pollution Prevention

CodeBurn parses untrusted JSONL logs and provider outputs where keys (such as tool names, model identifiers, and bash commands) are used as indices in aggregation maps. If initialized as standard JavaScript object literals (`{}`), a malicious log entry containing keys like `__proto__` can corrupt the global object prototype.

### Implementation Details
To prevent prototype pollution, all internal breakdown maps and grouping structures use either null-prototype objects created via `Object.create(null)` or strict `Map` data structures.

*   **Map-Based Grouping**: Daily aggregation relies on `Map` instances to store session and date mappings [src/day-aggregator.ts:28-35]().
*   **Null-Prototype Breakdowns**: Category and model breakdowns are instantiated without inherited properties.
*   **Static Analysis Enforcement**: A custom Semgrep rule (`no-bracket-assign-hot-paths.yml`) forbids bracket assignments on literal object maps in hot paths, enforced in CI pipelines [/.semgrep/rules/no-bracket-assign-hot-paths.yml:1-22]().

**Aggregation Security Flow**
```mermaid
graph TD
    subgraph "Untrusted_Log_Space"
        A["ProviderLogEntry"] --> B["ExtractedKey (\"__proto__\")"]
    end

    subgraph "Code_Entity_Space"
        B --> C["aggregateProjectsIntoDays()"]
        C --> D["byDate \"Map<string, DailyAgg>\""]
        D --> E["DailyAgg Object"]
        
        E -- "Category Breakdown" --> F["Object.create(null)"]
        E -- "Model Breakdown" --> G["Object.create(null)"]
        
        F -- "Safe Assignment" --> H["catTotals[cat]"]
        G -- "Safe Assignment" --> I["modelTotals[model]"]
    end
```
**Sources:** [src/day-aggregator.ts:28-94](), [tests/security/prototype-pollution.test.ts:29-67](), [/.semgrep/rules/no-bracket-assign-hot-paths.yml:1-22]()

---

## 2. Bounded File Reads and FX Validation

To mitigate Denial of Service (DoS) attacks via memory exhaustion from multi-gigabyte files or poisoned exchange rate payloads, CodeBurn enforces strict hard caps on file ingestion.

*   **File Size Caps**: 
    *   `MAX_SESSION_FILE_BYTES` sets a 128 MB limit for synchronous and standard asynchronous whole-file reads (`readSessionFile`, `readSessionFileSync`) [src/fs-utils.ts:7-55]().
    *   `MAX_STREAM_SESSION_FILE_BYTES` sets a 4 GB ceiling for line-by-line streaming (`readSessionLines`), guarding against pathological multi-GB Codex compaction logs while maintaining line-buffered memory isolation [src/fs-utils.ts:16-117]().
*   **Exchange Rate Validation**: The currency conversion module sanitizes remote and cached FX payloads, rejecting values outside strict numeric bounds (`0.0001` to `1,000,000`) and guarding against `Infinity` injection [src/currency.ts:13-25]().

**Sources:** [src/fs-utils.ts:7-117](), [src/currency.ts:13-88]()

---

## 3. CSV Injection Protection

Data exported via `codeburn export` or command reports undergoes string sanitization to neutralize CSV Injection (Formula Injection) attacks. Spreadsheet applications interpret cells starting with `=`, `+`, `-`, or `@` as executable formulas or DDE commands.

### Sanitization Logic
The `escCsv` utility inspects cell prefixes against a regular expression (`/^[\t\r=+\-@]/`). If matched, a leading single quote (`'`) is prepended, forcing spreadsheet renderers to treat the field as literal text [src/export.ts:11-17]().

```typescript
function escCsv(s: string): string {
  const sanitized = /^[\t\r=+\-@]/.test(s) ? `'${s}` : s
  if (sanitized.includes(',') || sanitized.includes('"') || sanitized.includes('\n')) {
    return `"${sanitized.replace(/"/g, '""')}"`
  }
  return sanitized
}
```[src/export.ts:11-17]()

**Sources:** [src/export.ts:11-26](), [tests/export.test.ts:115-154]()

---

## 4. CLI Subprocess Hardening and Safe Argv Validation

Desktop extensions (macOS Menubar, GNOME extension) spawn the `codeburn` CLI as a resident subprocess. To prevent command injection vulnerabilities, execution paths bypass shell interpreters.

### Implementation Features
*   **Direct Execution**: Subprocesses are invoked directly through argument arrays (e.g., via `spawn` or Swift `Process`), entirely avoiding `/bin/sh` or `/bin/zsh` evaluation [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:35-43]().
*   **Argv Whitelisting**: Binary paths and environment variables are strictly validated against character whitelists (`A-Za-z0-9 ._/-`), rejecting strings containing shell metacharacters (`;&|$`) [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:11-29]().

**Sources:** [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:7-64]()

---

## 5. Credential Sealing (DPAPI and Keychain)

CodeBurn manages sensitive OAuth credentials and authentication tokens for providers (such as Claude Code and Codex) by leveraging native operating system secret stores rather than plaintext configuration files.

### Implementation Details
*   **macOS Keychain Integration**: `ClaudeCredentialStore` and `CodexCredentialStore` interact with Apple Keychain services using strict identity scoping (`CodeBurnKeychainIdentity`) [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift:36-37](), [mac/Sources/CodeBurnMenubar/Data/CodexCredentialStore.swift:25-26]().
*   **Bootstrap Safety**: Credential reads are user-initiated (e.g., clicking "Connect" in the Plan tab), preventing unauthorized background keychain prompts on launch [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift:6-10]().
*   **Atomic Rotation**: When refreshing OAuth tokens, credentials are written atomically via secure file routines (`atomicWriteSecureFileSync`) and file permission locking (`0o600`), ensuring incomplete writes leave no corrupted or plaintext temp files behind [app/electron/quota/codex.ts:4-31](), [app/electron/quota/codex-refresh.test.ts:39-96]().

**Credential Sealing & Storage Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User Initiates Connect"] --> B["ClaudeCredentialStore"]
    end

    subgraph "Code_Entity_Space"
        B --> C["LiveKeychainCredentialCache"]
        C --> D["SecKeychainItem / OS Keychain"]
        
        B --> E["atomicWriteSecureFileSync()"]
        E --> F["~/.codex/auth.json (Mode 0o600)"]
    end
```
**Sources:** [mac/Sources/CodeBurnMenubar/Data/ClaudeCredentialStore.swift:1-60](), [mac/Sources/CodeBurnMenubar/Data/CodexCredentialStore.swift:1-50](), [app/electron/quota/codex.ts:1-45]()

---

## 6. Tar and URL Sanitization

When extending CodeBurn through the plugin architecture (`src/plugins/`), untrusted plugin sources, tarballs, and remote manifests are strictly validated before execution.

### Implementation Details
*   **Manifest Size Limits**: Plugin manifests (`codeburn-plugin.json`) are bounded to 64 KiB to prevent memory exhaustion during parsing [tests/plugin-socket.test.ts:111-122]().
*   **Deny-by-Default Signatures**: Unsigned plugins are rejected unless explicit developer mode (`CODEBURN_PLUGIN_DEV=1`) is enabled [tests/plugin-socket.test.ts:136-148]().
*   **Exporter Sandboxing**: Plugin sync exporters (`exporters/sync.mjs`) run inside isolated subprocess boundaries with strict stdout payload caps (8 MB) and execution timeouts [src/plugins/exporter.ts:95-171]().

**Sources:** [src/plugins/cli.ts:1-38](), [src/plugins/exporter.ts:95-171](), [tests/plugin-socket.test.ts:111-162]()

---

# Page: CI, Packaging, and Release

# CI, Packaging, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-windows-installer.yml](.github/workflows/build-windows-installer.yml)
- [.github/workflows/build-windows-store.yml](.github/workflows/build-windows-store.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [RELEASING.md](RELEASING.md)
- [app/DISTRIBUTION.md](app/DISTRIBUTION.md)
- [app/build/appx/Square150x150Logo.png](app/build/appx/Square150x150Logo.png)
- [app/build/appx/Square44x44Logo.png](app/build/appx/Square44x44Logo.png)
- [app/build/appx/StoreLogo.png](app/build/appx/StoreLogo.png)
- [app/build/appx/Wide310x150Logo.png](app/build/appx/Wide310x150Logo.png)
- [app/build/installer.nsh](app/build/installer.nsh)
- [app/electron/tray-settings-atomic.test.ts](app/electron/tray-settings-atomic.test.ts)
- [app/flathub/org.agentseal.CodeBurn.metainfo.xml](app/flathub/org.agentseal.CodeBurn.metainfo.xml)
- [app/flathub/org.agentseal.CodeBurn.yaml](app/flathub/org.agentseal.CodeBurn.yaml)
- [app/package-lock.json](app/package-lock.json)
- [app/package.json](app/package.json)
- [app/renderer/sections/SettingsTray.test.tsx](app/renderer/sections/SettingsTray.test.tsx)
- [app/renderer/sections/SettingsTray.tsx](app/renderer/sections/SettingsTray.tsx)
- [app/scripts/verify-windows-installer.mjs](app/scripts/verify-windows-installer.mjs)
- [app/scripts/verify-windows-installer.test.ts](app/scripts/verify-windows-installer.test.ts)
- [app/scripts/windows-installer-paths.d.mts](app/scripts/windows-installer-paths.d.mts)
- [app/scripts/windows-installer-paths.mjs](app/scripts/windows-installer-paths.mjs)
- [docs/release-acceptance/AGENT-RUNBOOK.md](docs/release-acceptance/AGENT-RUNBOOK.md)
- [docs/release-acceptance/ledger.schema.json](docs/release-acceptance/ledger.schema.json)
- [docs/release-acceptance/ledger/history.jsonl](docs/release-acceptance/ledger/history.jsonl)
- [docs/release-acceptance/templates/accuracy.csv](docs/release-acceptance/templates/accuracy.csv)
- [docs/release-acceptance/templates/click-through.csv](docs/release-acceptance/templates/click-through.csv)
- [docs/release-acceptance/templates/findings.csv](docs/release-acceptance/templates/findings.csv)
- [docs/release-acceptance/templates/residue.csv](docs/release-acceptance/templates/residue.csv)
- [windows/package-lock.json](windows/package-lock.json)
- [windows/package.json](windows/package.json)
- [windows/src-tauri/Cargo.lock](windows/src-tauri/Cargo.lock)
- [windows/src-tauri/Cargo.toml](windows/src-tauri/Cargo.toml)
- [windows/src-tauri/tauri.conf.json](windows/src-tauri/tauri.conf.json)

</details>



## Purpose and Scope

This section covers the continuous integration pipelines, local and automated packaging structures, installer engineering (NSIS, WiX, and Flathub), release playbooks, and the release-acceptance ledger for CodeBurn. It bridges the repository source code and build definitions to the end-user delivery artifacts across macOS, Windows, and Linux.

Sources: [.github/workflows/tests.yml](), [RELEASING.md](), [app/DISTRIBUTION.md]()

---

## 1. Continuous Integration Workflows

CodeBurn relies on GitHub Actions for automated testing, typechecking, and installer verification across platforms. The core test suite executes on Linux via `.github/workflows/tests.yml` with a Node version matrix (`22.13.0` and `22`), alongside platform validation runs on macOS and Windows [.github/workflows/tests.yml:10-70]().

```mermaid
graph TD
    subgraph "CI Pipeline Space"
    A["tests.yml"] --> B["job:test (ubuntu-latest)"]
    A --> C["job:test-platforms (macos, windows)"]
    A --> D["job:desktop (app/)"]
    B --> E["npm test (parallel)"]
    B --> F["npm run test:locks (serial)"]
    C --> G["npm test --maxWorkers=3"]
    D --> H["npm run typecheck"]
    D --> I["npm test"]
    D --> J["npm run build"]
    end
```
*Figure 1: Continuous integration job routing and execution dependencies.*

Sources: [.github/workflows/tests.yml:1-92]()

---

## 2. Desktop Packaging and Bundle Architecture

The Electron desktop application (`app/`) packages its own self-contained runtime environment, bundling a compiled `codeburn` CLI binary and Tauri-based tray applications for Windows [app/DISTRIBUTION.md:11-69](). 

### Bundled CLI Integration
Packaged builds do not require a separate Node installation. During packaging (`app/package.json`), scripts stage the compiled CLI distribution into `app/build/cli` [app/package.json:14-24](). An `afterPack` hook (`scripts/after-pack.cjs`) copies this tree into `Contents/Resources/cli/` so that it is included inside the application's code signature [app/DISTRIBUTION.md:18-20](). At runtime, Electron spawns the bundled CLI with `ELECTRON_RUN_AS_NODE=1` [app/DISTRIBUTION.md:22-23]().

### Windows Tray App and Capacity Dock Staging
Windows desktop builds carry the Tauri tray application (`windows/`) to provide system tray integration and the Capacity Dock without requiring manual invocation [app/DISTRIBUTION.md:55-62](). The `scripts/stage-menubar.mjs` script stages the compiled tray binaries into `app/build/menubar`, which `electron-builder` packages via `extraResources` [app/DISTRIBUTION.md:63-68]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    SC["scripts/stage-cli.mjs"] --> BC["app/build/cli"]
    SM["scripts/stage-menubar.mjs"] --> BM["app/build/menubar"]
    BC --> EB["electron-builder --win/--mac"]
    BM --> EB
    EB --> AP["scripts/after-pack.cjs"]
    AP --> ART["Packaged Electron App Bundle"]
    end
```
*Figure 2: Staging and packaging workflow for bundled CLI and menubar artifacts.*

Sources: [app/package.json:14-24](), [app/DISTRIBUTION.md:11-69]()

---

## 3. Windows Installers: NSIS and MSI/WiX

Windows installations use NSIS for the main Electron application and WiX for the Tauri menubar/tray application [windows/src-tauri/tauri.conf.json:46-60]().

### NSIS Custom Uninstaller Macro
The NSIS installation script (`app/build/installer.nsh`) defines custom uninstallation behavior (`customUnInstall`) [app/build/installer.nsh:14-33](). When the desktop application is uninstalled (and not merely updated via `${isUpdated}`), PowerShell parses the marker file `installed-by.json` to verify whether CodeBurn installed the tray app [app/build/installer.nsh:18-22](). If marked as installed by `desktop`, it terminates the `codeburn-menubar` process, executes `msiexec.exe /x` silently using the extracted product code GUID, and cleans up the marker and launcher directories [app/build/installer.nsh:22-31]().

Sources: [windows/src-tauri/tauri.conf.json:39-68](), [app/build/installer.nsh:1-33]()

---

## 4. Linux Distribution and Flathub Manifests

Linux distributions are supported through `AppImage`, `.deb`, and `.rpm` packages produced by `electron-builder` [app/package.json:134-159](), alongside Flathub descriptors (`app/flathub/org.agentseal.CodeBurn.metainfo.xml`) [app/flathub/org.agentseal.CodeBurn.metainfo.xml:1-52](). The metainfo file details application metadata, supported local AI coding tools (Claude Code, Cursor, Codex, Copilot, etc.), and release logs [app/flathub/org.agentseal.CodeBurn.metainfo.xml:11-52]().

Sources: [app/package.json:134-176](), [app/flathub/org.agentseal.CodeBurn.metainfo.xml:1-52]()

---

## 5. Release Procedures and RELEASING.md

Releases are partitioned into manual CLI/npm publications, automated macOS menubar workflows triggered by `mac-v*` tags, and manual Electron desktop releases tagged under `desktop-v*` [RELEASING.md:3-8]().

1. **CLI Release**: Version bumps are applied to `package.json` and `package-lock.json`, followed by updating `CHANGELOG.md` [RELEASING.md:43-77](). Publication to npm runs via `npm publish`, which invokes `prepublishOnly` scripts to bundle the LiteLLM pricing snapshot and compile `dist/cli.js` [RELEASING.md:80-87](). The commit is then tagged and the Homebrew core formula or tap is updated [RELEASING.md:93-117]().
2. **macOS Menubar Release**: Triggered automatically by pushing a `mac-v*` tag, running `mac/Scripts/package-app.sh`, ad-hoc signing the bundle, generating zip archives with SHA-256 checksums, and publishing a GitHub Release [RELEASING.md:137-165]().
3. **Electron Desktop Release**: Built manually under `desktop-v*` tags, invoking platform builds and verifying release assets via GitHub Actions workflows [RELEASING.md:5-7]().

Sources: [RELEASING.md:1-182]()

---

## 6. Release Acceptance Ledger

Before cutting any major release or deploying material parser, cache, or UI changes, maintainers must execute the automated release acceptance gate and review the ledger entries [RELEASING.md:13-21]().

```bash
node scripts/release-acceptance/run.mjs --mode package --output /absolute/path/to/evidence/run-id
```

Evidence and test results are recorded against rows in `docs/release-acceptance/cases.csv` and appended to the history ledger (`docs/release-acceptance/ledger/history.jsonl`), blocking releases if any discrepancies or regression residue are identified [RELEASING.md:15-21]().

Sources: [RELEASING.md:13-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/act/optimize-apply.ts](src/act/optimize-apply.ts)
- [src/act/plans.ts](src/act/plans.ts)
- [src/act/report.ts](src/act/report.ts)
- [src/act/types.ts](src/act/types.ts)
- [src/main.ts](src/main.ts)
- [src/optimize.ts](src/optimize.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/act-report.test.ts](tests/act-report.test.ts)
- [tests/mcp-coverage.test.ts](tests/mcp-coverage.test.ts)
- [tests/optimize-apply.test.ts](tests/optimize-apply.test.ts)
- [tests/optimize-fs.test.ts](tests/optimize-fs.test.ts)
- [tests/optimize.test.ts](tests/optimize.test.ts)
- [tests/parser-compact-entry.test.ts](tests/parser-compact-entry.test.ts)
- [tests/parser-large-json-scanner.test.ts](tests/parser-large-json-scanner.test.ts)
- [tests/parser-large-session.test.ts](tests/parser-large-session.test.ts)
- [windows/src-tauri/src/dock.rs](windows/src-tauri/src/dock.rs)
- [windows/src-tauri/src/lib.rs](windows/src-tauri/src/lib.rs)
- [windows/src/Dock.tsx](windows/src/Dock.tsx)
- [windows/src/dock.css](windows/src/dock.css)
- [windows/src/dockGeometry.ts](windows/src/dockGeometry.ts)
- [windows/src/lib/dockPrefs.ts](windows/src/lib/dockPrefs.ts)
- [windows/src/lib/glance.ts](windows/src/lib/glance.ts)
- [windows/src/lib/quota.ts](windows/src/lib/quota.ts)
- [windows/src/settings/GeneralPane.tsx](windows/src/settings/GeneralPane.tsx)
- [windows/src/settings/ProviderPane.tsx](windows/src/settings/ProviderPane.tsx)

</details>



## Purpose and Scope
This glossary defines the technical domain language, codebase-specific terms, abbreviations, and architectural concepts used within CodeBurn. It serves as an authoritative reference for engineers mapping high-level concepts and user-facing features to their underlying implementations across the TypeScript CLI/core engine and the Swift/Rust/React desktop surfaces.

---

## Core Domain Concepts and Metrics

### Provider
A plugin-based abstraction representing an AI coding tool or service that stores session data locally on disk.
*   **Implementation**: Implements the `Provider` interface defined in [src/providers/types.ts:1-14]().
*   **Responsibilities**: Discovers session files (`discoverSessions`), parses raw logs into a unified format, and exposes display metadata.
*   **Sources**: [src/providers/index.ts:1-12](), [src/providers/types.ts:1-14]()

### Session & Work Unit
A **Session** represents a single continuous interaction or chat log between a user and an AI coding agent. A **Work Unit** represents a logically grouped sub-segment or attributed task lineage within sessions.
*   **Implementation**: Parsed into `SessionSource` objects [src/providers/types.ts:1-10]() and aggregated via [src/parser.ts:20-25]().
*   **Sources**: [src/parser.ts:20-47](), [src/providers/types.ts:1-10]()

### Turn
The smallest unit of interaction within a session, consisting of a user message and the subsequent assistant response (including tool calls).
*   **Classification**: Passed through `classifyTurn` to assign a `TaskCategory` [src/classifier.ts:1-20]().
*   **Sources**: [src/classifier.ts:1-30](), [src/types.ts:50-65]()

### TaskCategory
A descriptive label assigned to a `Turn` to categorize the nature of the developer activity (e.g., `coding`, `debugging`, `refactoring`, `testing`, `exploration`).
*   **Sources**: [src/classifier.ts:60-95](), [src/types.ts:1-25]()

### One-Shot Rate
The percentage of coding turns or tasks completed successfully on the first attempt without triggering retry loops or error corrections.
*   **Sources**: [src/model-efficiency.ts:1-25](), [CHANGELOG.md:3-8]()

### Retry Tax
The overhead cost and token expenditure incurred by failed tool executions, compilation errors, or test failures requiring corrective follow-up turns.
*   **Sources**: [src/classifier.ts:120-145](), [src/model-efficiency.ts:10-30]()

### Carried Cost & Durable Overview
Financial and token totals that persist across days via durable historical rollups rather than volatile raw log window scans.
*   **Implementation**: Managed by `day-aggregator.ts` and `usage-aggregator.ts`.
*   **Sources**: [src/day-aggregator.ts:1-20](), [src/usage-aggregator.ts:1-30]()

---

## Storage and Caching Architecture

### Shard & Sharded Session Cache
The caching architecture partitions parsed session transcripts into monthly shards to ensure fast incremental parsing.
*   **Implementation**: Shards by UTC month under the cache directory (`session-cache.ts`).
*   **Sources**: [src/session-cache.ts:150-160](), [src/parser.ts:30-45]()

### Envelope (`envelope.json`)
The metadata wrapper stored alongside sharded session files containing schema versions, environment fingerprints, and validation seals.
*   **Sources**: [src/session-cache.ts:1-40](), [src/parser.ts:25-35]()

### Fingerprint (`FileFingerprint`)
A lightweight structural record (device ID, inode, modification time, file size) used to determine whether a raw session log file requires re-parsing or can be served from cache.
*   **Sources**: [src/session-cache.ts:96-102](), [src/parser.ts:30-40]()

---

## Optimization and Analysis Engine

### WasteFinding
An analytical finding generated by the `optimize` engine representing a specific pattern of token or dollar waste (e.g., junk reads, bloated prompt attachments, unused MCP tools).
*   **Implementation**: Evaluated by detector functions and structured with remediation actions (`ActionPlan`).
*   **Sources**: [src/optimize.ts:1-25](), [src/act/types.ts:1-15]()

### Proxy Path
A configured URL mapping or transformation rule applied to intercept or reroute API calls or model endpoints during local execution.
*   **Sources**: [src/models.ts:1-10](), [src/main.ts:1-15]()

---

## Desktop Surfaces and OS Integration

### Capacity Dock
A slim, always-on-top quota and session rail docked to a desktop screen edge, built natively for macOS (SwiftUI) and Windows (Tauri/Rust).
*   **Implementation**: Managed by `dock.rs` on Windows and `CapacityDockController` on macOS.
*   **Sources**: [windows/src-tauri/src/dock.rs:1-35](), [windows/src/Dock.tsx:1-30]()

### Glance
A real-time lightweight status payload and hover card providing active session summaries, daily spend, and provider quota windows.
*   **Sources**: [windows/src-tauri/src/glance.rs:1-20](), [windows/src/lib/glance.ts:1-30]()

### MenubarPayload & MenubarScope
The structured data payload transmitted from the CLI engine (`codeburn status --format menubar-json`) to the menubar or tray applications, encapsulating usage stats, active sessions, and telemetry summaries.
*   **Sources**: [src/main.ts:55-65](), [src/usage-aggregator.ts:1-25]()

### Launcher Home
The designated configuration or state directory for a specific AI coding tool (e.g., `CLAUDE_HOME`, `GROK_HOME`, `.codex`), discovered dynamically during session polling.
*   **Sources**: [src/providers/claude.ts:1-20](), [src/providers/codex.ts:1-25]()

### SecondLaunch
A single-instance application control mechanism in the Windows Tauri backend that routes secondary CLI invocations or double-clicks into control signals (e.g., showing the popover, reloading settings) for the running process.
*   **Sources**: [windows/src-tauri/src/lib.rs:80-105]()

### DPAPI & Keychain
Platform-native secure credential stores (Data Protection API on Windows, Keychain on macOS) used for sealing provider tokens.
*   **Sources**: [CHANGELOG.md:10-20](), [src/quota/security.ts:1-30]()

---

## System Architecture Diagrams

### Diagram 1: Session Ingestion to Cache Hydration Pipeline
This diagram bridges the Natural Language Space (raw user files on disk) to the Code Entity Space.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["ClaudeJSONLLogs"] --> B["~/.claude/projects/*.jsonl"]
        C["CursorStateDB"] --> D["state.vscdb"]
        E["CodexRollouts"] --> F["~/.codex/sessions/*.jsonl"]
    end

    subgraph "Code_Entity_Space"
        B --> G["discoverAllSessions()"]
        D --> G
        F --> G
        G --> H["parseAllSessions()"]
        H --> I["reconcileFile()"]
        I --> J["computeEnvFingerprint()"]
        J --> K["saveCache()"]
    end

    subgraph "Storage_Space"
        K --> L["ShardFiles"]
        K --> M["envelope.json"]
    end
```
**Sources**: [src/parser.ts:5-45](), [src/session-cache.ts:30-160](), [src/providers/index.ts:1-15]()

### Diagram 2: Waste Detection Pipeline
This diagram illustrates how raw tool calls are converted into structured findings.

```mermaid
graph LR
    subgraph "Input_Data"
        TC["ToolCall[]"]
        AM["ApiCallMeta[]"]
    end

    subgraph "Detector_Functions"
        D1["detectJunkReads()"]
        D2["detectDuplicateReads()"]
        D3["detectCacheBloat()"]
        D4["detectSessionOutliers()"]
    end

    TC --> D1
    TC --> D2
    AM --> D3
    TC --> D4

    D1 & D2 & D3 & D4 --> WF["WasteFinding[]"]
    WF --> AP["ActionPlan"]
```
**Sources**: [src/optimize.ts:1-140](), [src/act/types.ts:1-20]()

---

## Glossary Table of Abbreviations

| Abbreviation | Full Term | Context & Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol | Protocol used for tool and server integration inventory [src/optimize.ts:56-65](). |
| **TUI** | Terminal User Interface | Ink-based React terminal dashboards [package.json:48-52](). |
| **TTL** | Time To Live | Expiry duration for network caches and locks [src/models.ts:20-30](). |
| **FX** | Foreign Exchange | Currency conversion service utilizing Frankfurter API [src/currency.ts:1-20](). |
| **CWD** | Current Working Directory | Path context used for project canonicalization [src/parser.ts:80-95](). |
| **JSONL** | JSON Lines | Primary record format for agent session logs [src/parser.ts:25-35](). |
| **DPAPI** | Data Protection API | Windows secure credential container subsystem [CHANGELOG.md:10-15](). |

**Sources**: [package.json:45-55](), [src/models.ts:20-30](), [src/parser.ts:25-95](), [src/currency.ts:1-20]()