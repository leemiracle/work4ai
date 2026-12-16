# Page: Overview

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [components/chain-table.tsx](components/chain-table.tsx)
- [components/top-bar.tsx](components/top-bar.tsx)
- [docs/architecture.md](docs/architecture.md)
- [electron-builder.yml](electron-builder.yml)
- [electron/server-title-guard.cjs](electron/server-title-guard.cjs)
- [next-env.d.ts](next-env.d.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/index.ts](src/core/index.ts)
- [src/server/index.ts](src/server/index.ts)
- [tests/graph-context.test.ts](tests/graph-context.test.ts)
- [tests/render-chain-table.test.tsx](tests/render-chain-table.test.tsx)
- [tests/server-title-guard.test.ts](tests/server-title-guard.test.ts)

</details>



LearnHarness is an AI agent harness for teaching and practice featuring a persistent, cross-session knowledge graph [README.md:1-21](). Rather than providing single-turn answers, the system builds an explicit formal plan tree during tutoring sessions, verifies understanding through structured questions, and accumulates learned propositions and reasoning chains into a global world model stored locally on disk [README.md:18-39]().

This page serves as a high-level parent overview of the repository layout, architectural subsystems, and primary concepts. For detailed technical specifications, see the child pages:
- [Architecture Principles](#1.1) — Pure core / adapters topology, inward dependencies, append-only ledgers, derived views, and the contracts layer.
- [Getting Started & Development](#1.2) — Dev scripts, `tsconfig.json`, Next.js configuration, data directory isolation (`LH_DATA_DIR`), `AGENTS.md` conventions, and CI workflows.

---

## Major Subsystems & Runtime Ownership

The architecture partitions runtime ownership across isolated systems. Each persistent store on disk has a designated owning writer-system communicating through strict protocols [docs/architecture.md:24-34]().

```mermaid
flowchart TB
    subgraph MachineRoom["HostOSAndConfig"]
        MC["electron/main.cjs"]
        CFG["src/server/stores.ts"]
    end

    subgraph Classroom["SessionEngine"]
        CH["src/server/chat-handler.ts"]
        CC["src/core/contracts.ts"]
    end

    subgraph Workbench["BackgroundLabor"]
        JB["src/server/jobs.ts"]
        SA["src/agent/subagents/"]
    end

    subgraph Library["WorldModel"]
        EX["src/agent/subagents/extraction.ts"]
        GS["src/store/graph.ts"]
    end

    subgraph Practice["ProblemSets"]
        PR["src/core/question-core.ts"]
    end

    subgraph Stage["PresentationShell"]
        UI["components/"]
        AP["app/"]
    end

    MachineRoom -->|configAndProcess| Classroom
    Classroom -->|writesChatsJson| CH
    Workbench -->|writesJobsJson| JB
    Library -->|writesGraphLedgers| GS
    Practice -->|writesPractice| PR
    Stage -->|readsViaApi| AP
```
*Diagram 1: Mapping natural language runtime subsystems to concrete code modules like `src/server/chat-handler.ts`, `src/store/graph.ts`, and `src/core/question-core.ts`.*

Sources: `docs/architecture.md:24-34`, `src/server/chat-handler.ts`, `src/server/jobs.ts`, `src/store/graph.ts`, `src/core/contracts.ts`, `src/core/question-core.ts`

---

## Repository Layout & Architectural Topology

The codebase follows a strict hexagonal architecture where domain logic resides in a pure core (`src/core`), external adapters handle effects (`src/store`, `src/server`), and two composition roots wire them together (`src/server/stores.ts`, `src/server/chat-handler.ts`) [docs/architecture.md:14-22]().

```mermaid
flowchart LR
    subgraph SHELL["ShellLayer"]
        A["app/api/"]
        C["components/session-core.ts"]
    end

    subgraph SERVER["ServerCompositionRoot"]
        S["src/server/chat-handler.ts"]
    end

    subgraph AGENT["AgentLayer"]
        AG["src/agent/teacher-agent.ts"]
    end

    subgraph CORE["CoreDomainPure"]
        CO["src/core/contracts.ts"]
    end

    subgraph STORE["StoreAdapters"]
        ST["src/store/chats.ts"]
    end

    A --> S
    A --> CO
    C --> CO
    S --> AG
    S --> CO
    S --> ST
    AG --> CO
    ST --> CO
```
*Diagram 2: Static dependency topology showing inward-only pointers toward `src/core/index.ts` and `src/server/index.ts` via concrete modules such as `src/core/contracts.ts` and `src/server/chat-handler.ts` [docs/architecture.md:40-68]().*

Sources: `docs/architecture.md:39-68`, `src/core/index.ts`, `src/server/index.ts`, `src/server/chat-handler.ts`, `src/store/chats.ts`, `src/agent/teacher-agent.ts`, `components/session-core.ts`

- **`src/core/`**: Pure domain logic, contracts, derivations, and state machines with zero I/O operations [docs/architecture.md:57-61](). Exported via `@/src/core` [src/core/index.ts:1-77]().
- **`src/agent/`**: LLM teaching loops, prober/teacher agents, subagents, prompt fragments, and the proposition extraction pipeline [docs/architecture.md:52-56]().
- **`src/server/`**: Composition roots, service seams, UI stream bridge (`src/server/pi/ui-stream.ts`), and the server barrel `@/src/server` [docs/architecture.md:48-51](), [src/server/index.ts:1-45]().
- **`src/store/`**: Filesystem adapters implementing core storage ports for chats, graph ledgers, and jobs [docs/architecture.md:63-66]().
- **`app/` & `components/`**: Next.js route handlers and UI presentation components [docs/architecture.md:44-47]().

---

## Child Pages

For comprehensive technical documentation, refer to the following child pages:
- **[Architecture Principles](#1.1)**: Deep dive into the pure core / adapters topology, inward dependency enforcement via ESLint rules, append-only ledgers, derived views, and the contracts layer [docs/architecture.md:7-78]().
- **[Getting Started & Development](#1.2)**: Development scripts, TypeScript and Next.js configurations, data directory isolation via `LH_DATA_DIR`, `AGENTS.md` conventions, and continuous integration workflows [README.md:62-71]().

Sources: `docs/architecture.md:1-102`, `README.md:1-79`, `src/core/index.ts:1-92`, `src/server/index.ts:1-58`

---

# Page: Architecture Principles

# Architecture Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [components/chain-table.tsx](components/chain-table.tsx)
- [components/top-bar.tsx](components/top-bar.tsx)
- [docs/architecture.md](docs/architecture.md)
- [src/agent/subagents/researcher.ts](src/agent/subagents/researcher.ts)
- [src/agent/subagents/runner.ts](src/agent/subagents/runner.ts)
- [src/agent/tools/jobs.ts](src/agent/tools/jobs.ts)
- [src/core/contracts.ts](src/core/contracts.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/server/index.ts](src/server/index.ts)
- [src/server/turn-service.ts](src/server/turn-service.ts)
- [tests/render-chain-table.test.tsx](tests/render-chain-table.test.tsx)

</details>



## Purpose and Scope

This page defines the canonical architectural invariants of LearnHarness. The design is governed by strict structural rules: a pure domain core isolated from all side effects, adapters positioned strictly at external boundaries via ports, two explicit composition roots, and an append-only ledger pattern where all high-level state is derived at read time. 

Sources: `docs/architecture.md` [docs/architecture.md:1-15](), `src/core/index.ts` [src/core/index.ts:1-16]()

---

## 1. Static Topology: The Hexagon & Inward Dependencies

LearnHarness enforces a hexagonal architecture where the pure domain core (`src/core/index.ts`) sits at the center, isolated from all external IO operations including the file system, network, LLM providers, and desktop runtime bindings. Everything outside the core is either an adapter implementing a port, a service runner, or a composition root.

Dependency arrows point strictly **inward** toward stability and domain purity. The codebase exposes two primary public barrels: `@/src/core` (browser-safe, pure logic and types) and `@/src/server` (server-side entry points, composition roots, and service seams).

```mermaid
flowchart TB
    subgraph SHELL["Shell Layer"]
        APP["app/api/* routes"]
        COMP["components/chat.tsx"]
    end

    subgraph SERVER["Server Layer"]
        SBAR["src/server/index.ts"]
        HANDLER["src/server/chat-handler.ts"]
    end

    subgraph CORE["Core Layer"]
        CONTRACTS["src/core/contracts.ts"]
        PORTS["src/core/ports.ts"]
        VIEW["src/core/view.ts"]
    end

    subgraph STORE["Store Layer"]
        S_CHATS["src/store/chats.ts"]
        S_GRAPH["src/store/graph.ts"]
    end

    SHELL --> SERVER
    SERVER --> CORE
    STORE --> CORE
    CORE -.implements port.- STORE
```
*Diagram 1: Static topological flow illustrating inward dependencies from shell and store adapters toward `src/core` and `src/server`.*

Sources: `docs/architecture.md` [docs/architecture.md:18-37](), `src/core/index.ts` [src/core/index.ts:1-16](), `src/server/index.ts` [src/server/index.ts:1-10]()

---

## 2. The Layers & Import Law Enforcement

The system is organized into five horizontal layers. Dependency direction is enforced by ESLint restricted-path rules (`eslint.config.mjs`), ensuring modules never bypass boundaries for convenience.

| Layer | Path | Responsibilities & Constraints |
| :--- | :--- | :--- |
| **SHELL** | `app/`, `components/` | Transport and rendering. `components/` may import `@/src/core` only and contains zero domain logic or IO [docs/architecture.md:70-74](). `app/` handles Next.js route handlers and delegates to server entry points [docs/architecture.md:75](). |
| **SERVER** | `src/server/` | Composition roots (`src/server/stores.ts`, `src/server/chat-handler.ts`), service seams, and protocol bridges (`src/server/pi/ui-stream.ts`). Zero business logic [docs/architecture.md:48-50](). |
| **AGENT** | `src/agent/` | LLM execution loops, teacher/prober agents, sub-agents, and the extraction pipeline. Dependencies arrive exclusively via factories and closures—never imported from below [docs/architecture.md:52-56](). |
| **CORE** | `src/core/` | Pure domain logic: contracts, ports, merger, derivation, coverage, question core, plan trees, phases, layout, and pricing rules. Zero IO [docs/architecture.md:57-62](). |
| **STORE** | `src/store/` | File-system adapters (implementing `src/core/ports.ts` interfaces) for chats, graph ledgers, and jobs. These are the exclusive modules authorized to touch `data/` [docs/architecture.md:63-67](). |

```mermaid
flowchart TD
    SH["components/chat.tsx"] -->|Imports barrel| SV["src/server/index.ts"]
    SV -->|Invokes factories| AG["src/agent/teacher-agent.ts"]
    AG -->|Pure computations| CR["src/core/contracts.ts"]
    ST["src/store/chats.ts"] -->|Implements ports| CR

    classDef layer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class SH,SV,AG,CR,ST layer;
```
*Diagram 2: Layer stack showing strict downward import enforcement.*

Sources: `docs/architecture.md` [docs/architecture.md:39-78](), `src/core/index.ts` [src/core/index.ts:1-16]()

---

## 3. Runtime Ownership: The Six Systems

Runtime state is partitioned among six independent systems. Each persistent data store has exactly one designated owning writer system. Systems communicate exclusively through named, idempotent protocols.

| System | Owning Writer | Role & Managed Store |
| :--- | :--- | :--- |
| **Classroom** | Session Engine (`src/store/chats.ts`) | Manages `data/chats/*.json`: turn pipeline, prober-to-teacher handoffs, plan trees, questions, and phases [docs/architecture.md:28](). |
| **Workbench** | Background Labor (`src/store/jobs.ts`) | Manages `data/jobs/*.json`: job runner (`src/agent/subagents/runner.ts`), researcher, demo-builder, visual-maker, and steering delivery [docs/architecture.md:29](). |
| **Library** | World Model (`src/store/graph.ts`) | Manages `data/graph/*` JSONL ledgers: extraction pipeline (sole graph writer), derivation, and birth-session clusters [docs/architecture.md:30](). |
| **Practice** | Problem Sets (`src/store/practice.ts`) | Manages `data/practice/*.json`: partitioner-generator-grader pipeline [docs/architecture.md:31](). |
| **Stage** | UI Presentation Shell | Stateless consumer; renders components, graph canvas, and docks via `/api/*` routes [docs/architecture.md:32](). |
| **Machine Room** | Host & Configuration | Electron main process, standalone Next server, `config.ts`, data-dir seam, and BYOK key storage [docs/architecture.md:33](). |

```mermaid
flowchart LR
    subgraph SYSTEMS["Runtime Ownership Mapping"]
        CLS["Classroom"] --> CHATSTORE["src/store/chats.ts"]
        WB["Workbench"] --> JOBSTORE["src/store/jobs.ts"]
        LIB["Library"] --> GRAPHSTORE["src/store/graph.ts"]
    end

    CHATSTORE -->|Persists turns| TURNSRV["src/server/turn-service.ts"]
    JOBSTORE -->|Spawns runner| RUNNER["src/agent/subagents/runner.ts"]
```
*Diagram 3: Runtime ownership topology mapping systems to their exclusive backing stores and code entry points.*

Sources: `docs/architecture.md` [docs/architecture.md:18-37](), `src/store/chats.ts` [src/store/chats.ts:1-51](), `src/server/turn-service.ts` [src/server/turn-service.ts:59-93](), `src/agent/subagents/runner.ts` [src/agent/subagents/runner.ts:129-135]()

---

## 4. Append-Only Ledgers & Derived Views

The fundamental principle governing state mutation is that data flows toward append-only evidence, and all transient UI structures or high-level aggregations are derived dynamically at read time. 

- **Append-Only Evidence**: Records such as chat sessions (`ChatRecord` defined in `src/core/contracts/chat.ts`), turn usage logs, and graph ledgers are updated via immutable appends rather than in-place mutation of history [src/core/contracts/chat.ts:30-61](). For example, `src/store/chats.ts` appends token usage and extraction runs without modifying existing event payloads [src/store/chats.ts:138-157]().
- **Derived Projections**: Summaries, phase calculations (`phaseAt3Lh`), and cost aggregates (`src/core/prices.ts`) are folded over the immutable event stream at query or render time [src/store/chats.ts:79-121](). No state is stored where it can be deterministically recomputed [docs/architecture.md:35]().

```mermaid
flowchart TB
    RAW["Browser Input / LLM Turn"] --> APPEND["src/store/chats.ts\n(Append-Only Persistence)"]
    APPEND --> STORE["Disk Storage\n(data/chats/*.json)"]
    STORE --> READ["src/core/view.ts\n(Read-Time Projection)"]
    READ --> UI["UI Components Render"]
```
*Diagram 4: Data flow from raw event through append-only storage to read-time derivation.*

Sources: `docs/architecture.md` [docs/architecture.md:18-37](), `src/core/contracts/chat.ts` [docs/core/contracts/chat.ts:30-61](), `src/store/chats.ts` [src/store/chats.ts:138-157]()

---

## 5. The Contracts Layer & Purity Boundaries

Domain contracts (`src/core/contracts.ts`) define the types, shapes, and wire protocols across the entire application without depending on framework state or external SDKs. 

- **Contracts Split**: Domain schemas are separated into modular files (`plan.ts`, `graph.ts`, `chat.ts`, `jobs.ts`, `probe.ts`, `models.ts`) [docs/architecture.md:100]().
- **Port Definitions**: Storage interactions are abstracted into pure TypeScript interfaces in `src/core/ports.ts` (e.g., `ChatStore`, `GraphStore`, `JobStore`), allowing file-system adapters in `src/store/` to implement them cleanly [docs/architecture.md:63-67]().
- **Purity Enforcement**: Modules inside `src/core/` are fully browser-safe. Except for isolated utilities utilizing `node:crypto`, core files contain no Node.js runtime bindings, guaranteeing they can run interchangeably in server runtimes, browser bundles, and Python testing bridges [docs/architecture.md:57-62]().

```mermaid
flowchart TB
    subgraph CORE_DOM["src/core/"]
        CON["src/core/contracts.ts"]
        PRT["src/core/ports.ts"]
    end

    subgraph ADAPTERS["src/store/"]
        S_CHAT["src/store/chats.ts"]
        S_GRAPH["src/store/graph.ts"]
    end

    S_CHAT -.implements.- PRT
    S_GRAPH -.implements.- PRT
    CON -.referenced by.- S_CHAT
```
*Diagram 5: Separation of domain contracts and storage ports from filesystem adapters.*

Sources: `docs/architecture.md` [docs/architecture.md:39-78](), `src/core/index.ts` [src/core/index.ts:1-25](), `src/core/contracts/chat.ts` [docs/architecture.md:100-101]()

---

# Page: Getting Started & Development

# Getting Started & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build/entitlements.mac.plist](build/entitlements.mac.plist)
- [components/artifacts/svg-image.tsx](components/artifacts/svg-image.tsx)
- [components/attach-files-button.tsx](components/attach-files-button.tsx)
- [components/file-path-drop-zone.tsx](components/file-path-drop-zone.tsx)
- [components/md-blocks.tsx](components/md-blocks.tsx)
- [components/minimal-home.tsx](components/minimal-home.tsx)
- [components/notes-import.tsx](components/notes-import.tsx)
- [components/session-overlay.tsx](components/session-overlay.tsx)
- [docs/development.md](docs/development.md)
- [docs/getting-started.md](docs/getting-started.md)
- [next.config.ts](next.config.ts)
- [scripts/build-server.mjs](scripts/build-server.mjs)
- [src/agent/background-capture.ts](src/agent/background-capture.ts)
- [src/agent/subagents/headless.ts](src/agent/subagents/headless.ts)
- [src/agent/subagents/pi-run.ts](src/agent/subagents/pi-run.ts)
- [src/agent/subscription-stream.ts](src/agent/subscription-stream.ts)
- [tests/background-capture.test.ts](tests/background-capture.test.ts)
- [tests/composer-attach.test.tsx](tests/composer-attach.test.tsx)
- [tests/file-path-drop-zone.test.tsx](tests/file-path-drop-zone.test.tsx)
- [tests/keyboard-toggle-sidebar.test.ts](tests/keyboard-toggle-sidebar.test.ts)
- [tests/notes-import.test.tsx](tests/notes-import.test.tsx)
- [tests/pdf-native-render.test.ts](tests/pdf-native-render.test.ts)
- [tests/render-graph-chrome.test.tsx](tests/render-graph-chrome.test.tsx)
- [tests/render-md-blocks.test.tsx](tests/render-md-blocks.test.tsx)
- [tests/render-minimal-home.test.tsx](tests/render-minimal-home.test.tsx)
- [tests/subscription-stream.test.ts](tests/subscription-stream.test.ts)
- [tests/svg-image.test.tsx](tests/svg-image.test.tsx)
- [tsconfig.json](tsconfig.json)

</details>



This page covers the development environment, tooling configurations, build pipeline settings, data directory contracts, agent behavioral rules, and CI verification workflows for LearnHarness.

---

## 1. Development Scripts & Environment

The development cycle relies on standard Node.js and npm scripts defined for local execution, static analysis, testing, and desktop packaging [docs/development.md:7-22]().

### Core Commands

| Command | Action | Description |
| :--- | :--- | :--- |
| `npm run dev` | Development Server | Starts Next.js on `http://localhost:3000` with hot-reload [docs/development.md:10-11]() |
| `npm run build` | Production Build | Compiles the application into standalone Node.js output (`.next/standalone`) [docs/development.md:18]() |
| `npm start` | Production Serve | Boots the compiled standalone server via Next [docs/development.md:19]() |
| `npm test` | Test Suite | Runs deterministic node tests via `node:test` and `tsx` (zero LLM/network usage) [docs/development.md:86-87]() |
| `npm run desktop:dev` | Desktop Dev | Launches `next dev` alongside the Electron shell wrapper [docs/development.md:12]() |
| `npm run desktop:dist` | Packaging | Builds local signed macOS/desktop distribution packages [docs/development.md:22]() |

### Environment Configuration & Variables

Configuration variables control API integrations, isolated scratch roots, and optional local overrides [docs/development.md:28-38]():
- `LH_DATA_DIR`: Mutable chats, jobs, graph, settings, and prompts; defaults to repo `data/` [docs/development.md:30]().
- `LH_AUTH_FILE`: Keys and custom-endpoint binding; defaults to repo-root `auth.json` (outside `data/`) [docs/development.md:31]().
- Provider API-key variables: Optional provider-specific tokens (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.), managed via `src/core/auth-keys.ts` [docs/development.md:32]().
- Search adapters (`TAVILY_API_KEY`, `BRAVE_API_KEY`, `EXA_API_KEY`, `FIRECRAWT_API_KEY`, `OLLAMA_API_KEY`): Optional search engines [docs/development.md:33](). Without a settings pin, the first keyed engine wins [docs/development.md:33]().
- `CHROME_PATH`: Chrome/Chromium executable fallback for demo verification; Electron's browser helper is primary [docs/development.md:35]().

Sources: [docs/development.md:7-40]()

---

## 2. Data Directory Isolation (`LH_DATA_DIR`)

LearnHarness uses a strict filesystem data segregation model. All operational databases, chat transcripts, and world-model graph ledgers are rooted under a configurable data directory specified by the `LH_DATA_DIR` environment variable [docs/development.md:30]() and authenticated via `LH_AUTH_FILE` [docs/development.md:31]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        "Environment Data Root" --> "Chat Transcripts Store"
        "Environment Data Root" --> "Knowledge Graph Ledgers"
        "Auth File Path" --> "BYOK Credentials"
    end

    subgraph "CodeEntitySpace"
        direction TB
        LH_DATA_DIR["process.env.LH_DATA_DIR"] --> ChatsJSON["data/chats/*.json"]
        LH_DATA_DIR --> GraphJSONL["data/graph/*.jsonl"]
        LH_AUTH_FILE["process.env.LH_AUTH_FILE"] --> AuthJSON["auth.json"]
    end

    "Environment Data Root" ==> LH_DATA_DIR
    "Chat Transcripts Store" ==> ChatsJSON
    "Knowledge Graph Ledgers" ==> GraphJSONL
    "Auth File Path" ==> LH_AUTH_FILE
    "BYOK Credentials" ==> AuthJSON

    Sources: [docs/development.md:24-38]
```

Sources: [docs/development.md:24-38]()

---

## 3. TypeScript Configuration (`tsconfig.json`)

The project uses a strict TypeScript compiler configuration (`tsconfig.json`) designed for ES2022 target environments, modern module resolution, and absolute path aliasing [tsconfig.json:1-49]().

Key compiler enforcement:
- Target and library definitions support modern JavaScript runtimes [tsconfig.json:3-8]().
- Strict null checks and `noUncheckedIndexedAccess` guarantee safety across array and dictionary lookups [tsconfig.json:12-13]().
- `verbatimModuleSyntax` mandates explicit type-only import modifiers [tsconfig.json:14]().
- Absolute path mapping resolves `@/*` to `./*` [tsconfig.json:25-29]().

Sources: [tsconfig.json:1-49]()

---

## 4. Next.js Build & Tracing Configuration (`next.config.ts`)

`next.config.ts` controls compilation output for the Electron wrapper (`output: "standalone"`), output file tracing excludes to prevent leaking local dev data, tracing includes for dynamic engine payloads, and external package preservation [next.config.ts:7-122]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        "Next.js Build Process" --> "Standalone Output Exclusion"
        "Next.js Build Process" --> "Native & Worker Tracing Includes"
        "Next.js Build Process" --> "External Server Packages"
    end

    subgraph "CodeEntitySpace"
        direction TB
        NextBuild["next.config.ts"] --> Excludes["outputFileTracingExcludes\n(data/, auth.json, .env*)"]
        NextBuild --> Includes["outputFileTracingIncludes\n(pdfjs-dist, @napi-rs/canvas, @resvg/resvg-js)"]
        NextBuild --> ExtPkg["serverExternalPackages\n(@earendil-works/pi-ai, @earendil-works/pi-agent-core)"]
    end

    "Next.js Build Process" ==> NextBuild
    "Standalone Output Exclusion" ==> Excludes
    "Native & Worker Tracing Includes" ==> Includes
    "External Server Packages" ==> ExtPkg

    Sources: [next.config.ts:7-122]
```

### Standalone Tracing Rules
- **Excludes (`outputFileTracingExcludes`)**: Prevents local runtime data (`**/data/**/*`, `auth.json`, `.env*`) from leaking into packaged desktop bundles [next.config.ts:52-61]().
- **Includes (`outputFileTracingIncludes`)**: Forces the tracer to include dynamically resolved worker scripts, fonts, and native binaries (`pdfjs-dist/legacy/**/*`, `@napi-rs/canvas-*`, `@resvg/resvg-js-*`, and Pi provider catalogs) [next.config.ts:73-110]().
- **Server External Packages (`serverExternalPackages`)**: Preserves heavy runtime-loaded AI engine packages external to client bundles (`@earendil-works/pi-ai`, `@earendil-works/pi-agent-core`, `pdfjs-dist`) [next.config.ts:114-121]().

Sources: [next.config.ts:7-122]()

---

## 5. Agent Conventions & Rules (`AGENTS.md`)

AI coding agents operating within the repository adhere to strict operating principles specified in `AGENTS.md` [AGENTS.md:1-15]().

- **No Guessing**: All architectural and design authority belongs to the human operator [AGENTS.md:11-13](). Any ambiguity requires pausing and querying via the `ask-user-question` tool [AGENTS.md:13]().
- **Planning Gate**: Implementation is preceded by thorough investigation and an explicit approved plan [AGENTS.md:15]().
- **Framework Awareness**: Breaking changes in Next.js routing and server APIs require consulting local framework docs under `node_modules/next/dist/docs/` [AGENTS.md:3-5]().

Sources: [AGENTS.md:1-15]()

---

## 6. CI Workflow & Release Testing

The Continuous Integration pipeline (`.github/workflows/ci.yml`) executes automated quality gates across Linux and cross-platform standalone build targets [.github/workflows/ci.yml:1-67]().

### CI Pipeline Architecture

1. **Quality Gate (`quality`)**: Executes type checking (`npm run typecheck`), deterministic tests (`npm test`), and linting (`npm run lint`) on `ubuntu-24.04` [.github/workflows/ci.yml:20-33]().
2. **Standalone Matrix (`standalone`)**: Runs across operating systems (`macos-15`, `windows-2025`, `ubuntu-24.04`) executing builds (`npm run build`), server packaging (`node scripts/build-server.mjs`), and standalone server smoke tests (`node scripts/smoke-server.mjs --electron`) [.github/workflows/ci.yml:35-67]().

Sources: [.github/workflows/ci.yml:1-67](), [scripts/smoke-server.mjs:1-188]()

---

# Page: Server & Turn Engine

# Server & Turn Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/contracts/jobs.ts](src/core/contracts/jobs.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/server/chat-handler.ts](src/server/chat-handler.ts)
- [src/server/index.ts](src/server/index.ts)
- [src/server/jobs.ts](src/server/jobs.ts)
- [tests/chat-flow.test.ts](tests/chat-flow.test.ts)
- [tests/jobs.test.ts](tests/jobs.test.ts)
- [tests/malformed-question-recovery.test.ts](tests/malformed-question-recovery.test.ts)

</details>



The server layer serves as the orchestration backbone of LearnHarness, managing turn composition, background sub-agent execution, streaming event channels, and durable session state. Built as a framework-free foundation around plain `Request` and `Response` objects (`[src/server/chat-handler.ts:69-74]()`), the server tier ensures that chat turns, extraction jobs, and asynchronous wake pipelines share a single source of truth for write-ahead persistence and liveness gating.

As a parent architectural overview, this page introduces the major sub-systems of the server layer. For detailed breakdowns, refer to the corresponding child pages:
- Chat Turn Pipeline: [Chat Turn Pipeline](#2.1)
- Background Jobs & Wake Pipeline: [Background Jobs & Wake Pipeline](#2.2)
- Streaming & Events: [Streaming & Events](#2.3)
- HTTP API Routes: [HTTP API Routes](#2.4)
- Compaction & Session Persistence: [Compaction & Session Persistence](#2.5)

---

### Diagram: Server Layer Orchestration & Entry Points

```mermaid
graph TD
    ClientReq["Client HTTP Request"] -->|POST /api/chat| HandleChat["handleChatRequest src/server/chat-handler.ts:73"]
    JobDone["Subagent Job Completion"] -->|deliverJobResult| WakePipe["deliverJobResult src/server/jobs.ts:7"]
    
    HandleChat --> TurnComp["Turn Composition Root"]
    WakePipe -->|Live Agent Active| LiveSteer["agent.steer src/server/jobs.ts:121"]
    WakePipe -->|Idle State| IdleWake["TurnRunner src/server/jobs.ts:81"]
    
    IdleWake --> HandleChat
    TurnComp --> Persist["persistTurn src/server/turn-service.ts:49"]
    TurnComp --> Stream["runPiTurn src/server/pi/ui-stream.ts:30"]
    
    Persist --> ChatStore["chatStore src/store/chats.ts"]
    
    subgraph "Code Entity Space"
        HandleChat
        TurnComp
        Persist
        WakePipe
    end
```
Sources: `[src/server/chat-handler.ts:69-142](), [src/server/jobs.ts:7-81](), [src/server/turn-service.ts:49-49]()`

---

## 2.1. Chat Turn Pipeline

The chat turn pipeline acts as the single composition root for processing user inputs, tool responses, and wake pipeline steers. When an endpoint receives a request, `handleChatRequest` validates the body, verifies key presence and model configuration gates, initializes liveness tracking, and invokes the model turn runner (`[src/server/chat-handler.ts:73-85](), [src/server/chat-handler.ts:45-46]()`). 

State persistence is handled write-ahead style via `persistTurn`, which stamps identifiers, filters temporary loop artifacts, and records plan blocks before streaming SSE updates to clients (`[src/server/chat-handler.ts:49](), [src/server/turn-service.ts:49-49]()`). 

For full technical specifications on BYOK gates, compaction checks, parallel questions, and turn liveness, see [Chat Turn Pipeline](#2.1).

Sources: `[src/server/chat-handler.ts:45-85](), [src/server/turn-service.ts:49-49]()`

---

## 2.2. Background Jobs & Wake Pipeline

Asynchronous sub-agents (such as researcher, PDF reader, visual maker, and demo builder tools) execute out-of-band via background jobs managed by `createJobRunner` and tracked in `jobStore` (`[src/server/chat-handler.ts:97](), [tests/jobs.test.ts:71]()`). Upon completion, results enter the wake pipeline through `deliverJobResult` (`[src/server/jobs.ts:7-39](), [tests/jobs.test.ts:54]()`).

The wake pipeline intelligently dispatches results depending on agent state: if an agent turn is actively streaming, markers inject directly into the live steering queue (`agent.steer`). Otherwise, it waits for an idle state and triggers a server-side wake turn (`TurnRunner`), ensuring robust crash recovery via `recoverStaleJobs` (`[src/server/jobs.ts:58](), [tests/jobs.test.ts:58]()`).

For deeper coverage of job lifecycles, abort handling, and observability feeds, see [Background Jobs & Wake Pipeline](#2.2).

Sources: `[src/server/chat-handler.ts:97-118](), [src/server/jobs.ts:7-121](), [tests/jobs.test.ts:54-72]()`

---

## 2.3. Streaming & Events

Real-time client communication relies on Server-Sent Events (SSE) and an event bus architecture (`[src/core/events.ts:28-31]()`). The server streams turn progression, model tokens, and tool states using `runPiTurn` (`[src/server/index.ts:48]()`), while event channels broadcast system notifications, job status updates, and graph modifications across connected browser sessions.

For client reattachment mechanics and event stream schemas, see [Streaming & Events](#2.3).

Sources: `[src/core/events.ts:28-31](), [src/server/index.ts:48]()`

---

## 2.4. HTTP API Routes

The Next.js route handlers under `app/api/` expose a clean HTTP surface for the client shell and external tooling (such as the Python skill harness). Routers encapsulate operations across chats, knowledge graph graphs, settings, cryptographic model keys, models, speech-to-text (STT), search, background jobs, and global event streams.

For the complete route catalogue and request/response specifications, see [HTTP API Routes](#2.4).

Sources: `[src/server/index.ts:1-57]()`

---

## 2.5. Compaction & Session Persistence

To maintain optimal context windows during long-running pedagogical sessions, the server executes transcript compaction via `ensureCompacted` and `kickCompaction` (`[src/server/chat-handler.ts:52]()`). Session records are persistently serialized as structured JSON records within the designated data directory (`LH_DATA_DIR`), supporting native message views and markdown document exports (`[src/core/index.ts:88-91]()`).

For compaction thresholds, JSON record layouts, and export logic, see [Compaction & Session Persistence](#2.5).

Sources: `[src/server/chat-handler.ts:52-52](), [src/core/index.ts:88-91]()`

---

### Diagram: Background Job Delivery & Wake Routing

```mermaid
graph TD
    JobRunner["Job Execution Engine src/agent/subagents/runner.ts"] -->|Task Finished| Deliver["deliverJobResult src/server/jobs.ts:7"]
    
    Deliver --> CheckLive{"Is Agent Live?"}
    
    CheckLive -->|Yes| LiveQueue["agent.steer Queue src/server/jobs.ts:121"]
    CheckLive -->|No| IdleWait["Wait For Idle / Dangling Check src/server/jobs.ts:69"]
    
    LiveQueue --> PollBoundary["Injected at Turn Boundary"]
    IdleWait --> WakeTurn["Trigger Idle Wake Turn src/server/jobs.ts:81"]
    
    WakeTurn --> ChatHandler["handleChatRequest src/server/chat-handler.ts:73"]

    subgraph "Code Entity Space"
        Deliver
        LiveQueue
        WakeTurn
        ChatHandler
    end
```
Sources: `[src/server/jobs.ts:7-121](), [src/server/chat-handler.ts:73-73]()`

---

# Page: Chat Turn Pipeline

# Chat Turn Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/artifacts/probe-done-card.tsx](components/artifacts/probe-done-card.tsx)
- [src/agent/tools/probe.ts](src/agent/tools/probe.ts)
- [src/core/contracts/jobs.ts](src/core/contracts/jobs.ts)
- [src/core/contracts/probe.ts](src/core/contracts/probe.ts)
- [src/core/pending.ts](src/core/pending.ts)
- [src/server/chat-handler.ts](src/server/chat-handler.ts)
- [src/server/jobs.ts](src/server/jobs.ts)
- [src/server/turn-liveness.ts](src/server/turn-liveness.ts)
- [tests/chat-flow.test.ts](tests/chat-flow.test.ts)
- [tests/jobs.test.ts](tests/jobs.test.ts)
- [tests/malformed-question-recovery.test.ts](tests/malformed-question-recovery.test.ts)
- [tests/pending-authority.test.ts](tests/pending-authority.test.ts)
- [tests/pending-question-form.test.tsx](tests/pending-question-form.test.tsx)
- [tests/probe-done.test.ts](tests/probe-done.test.ts)
- [tests/retry-failed-turn.test.ts](tests/retry-failed-turn.test.ts)
- [tests/turn-liveness.test.ts](tests/turn-liveness.test.ts)

</details>



This page documents the Chat Turn Pipeline, which manages the lifecycle of a conversation turn in LearnHarness. Its core responsibilities include handling incoming chat requests, enforcing turn liveness and concurrency limits, validating settings gates (such as Bring-Your-Own-Key / BYOK and token compaction), executing model turns via the Pi engine, write-ahead persistence (`persistTurn`), and triggering background extraction tasks.

Sources: `src/server/chat-handler.ts:57-85()`, `src/server/turn-liveness.ts:1-21()`

---

## 1. Request Entry and Turn Composition Root

The entry point for chat mutations is `handleChatRequest` located in `src/server/chat-handler.ts`. It acts as a framework-free request/response handler that parses incoming JSON payloads containing a `chatId` and an event-driven `input` object [src/server/chat-handler.ts:68-85](), [tests/chat-flow.test.ts:8-14]().

The pipeline treats the server-owned native record as the absolute source of truth. Incoming payloads carry explicit input events (`TurnInput` types like text, answers, verdicts, or continuation commands) rather than raw client transcripts [src/server/chat-handler.ts:68-85](). 

Key steps in request initialization:
1. **JSON Parsing & Input Resolution**: Extracts `chatId` and `input` from the HTTP request and validates the turn input via `parseChatInput` [src/server/chat-handler.ts:58-64]().
2. **Turn Liveness Gate**: Invokes `beginTurn` to guarantee only one turn runs concurrently per chat session [src/server/chat-handler.ts:46](), [src/server/turn-liveness.ts:44-51]().
3. **Composition & Execution**: Turns the event into native record appends (`core/input-events.ts`), builds the agent from the record state, and executes the turn via the engine runner (`pi/ui-stream.ts`) [src/server/chat-handler.ts:68-85]().

Sources: `src/server/chat-handler.ts:57-85()`, `src/server/chat-handler.ts:138-142()`, `src/server/turn-liveness.ts:44-51()`

---

## 2. Turn Liveness & Concurrency Guard

To prevent race conditions where multiple requests attempt to drive the same chat session concurrently, the server maintains an ephemeral turn liveness registry in `src/server/turn-liveness.ts` [src/server/turn-liveness.ts:1-21]().

Because Next.js development compilation can isolate module state across different route entries, the registry is bound to `globalThis.__lhTurnRegistry` [src/server/turn-liveness.ts:25-33]().

- **`beginTurn(chatId)`**: Checks if a turn is already running via `isTurnRunning(chatId)`. If active, it returns `false` (triggering a `409 Conflict` response upstream). If idle, it records the current timestamp, clears any prior turn failure, and emits a `turn-started` event [src/server/turn-liveness.ts:45-51]().
- **`endTurn(chatId)`**: Clears the active lock from the registry during normal or aborted settlement and emits a `turn-settled` event [src/server/turn-liveness.ts:60-62]().
- **Stale Guard**: Includes a 30-minute maximum turn duration (`MAX_TURN_MS`) as a leak guard to automatically evict abandoned turns if `onFinish` fails to run [src/server/turn-liveness.ts:35-36](), [src/server/turn-liveness.ts:69-76]().

Sources: `src/server/turn-liveness.ts:1-77()`

---

## 3. Gates: BYOK, Compaction, and Parallel Questions

Before executing a model turn, several validation and maintenance gates execute:

1. **BYOK & Role Resolution**: 
   The pipeline resolves model engines dynamically per role using `resolveEngine`, evaluating role overrides and model slots against current settings [src/server/chat-handler.ts:101-118](). If a required provider key is missing, the key presence gate refuses the run with a typed `503` settings-envelope failure [src/server/chat-handler.ts:45]().
2. **Compaction Gate**: 
   Before processing inputs, `ensureCompacted` and `kickCompaction` evaluate whether the conversation transcript has exceeded effective token thresholds, compacting older context if necessary [src/server/chat-handler.ts:52]().
3. **Parallel Questions & Pending Tool Calls**: 
   The agent architecture checks for pending tool calls (such as quizzes or explain blocks) via `findPendingToolCall` in `src/core/pending.ts`, ensuring conversational dependencies are respected before new tool dispatches occur [src/core/pending.ts:116-136]().

Sources: `src/server/chat-handler.ts:45-53()`, `src/server/chat-handler.ts:101-118()`, `src/core/pending.ts:116-136()`

---

## 4. Write-Ahead Persistence and `persistTurn`

Once a model run completes, state persistence is managed by `persistTurn` in `src/server/turn-service.ts` [src/server/turn-service.ts:50-84]().

### Core Responsibilities of `persistTurn`:
- **ID Stamping**: Incoming messages generated by the Pi engine lack database IDs. `persistTurn` mints unique identifiers for every new message in the turn slice [src/server/turn-service.ts:36-46]().
- **Placeholder Filtering**: Synthetic loop artifacts or temporary tool placeholders are handled so they are not written incorrectly to durable storage as raw facts.
- **Storage Commit**: Appends validated messages and plan blocks to the chat ledger using storage ports (`chatStore`) [src/server/chat-handler.ts:98](), [src/server/turn-service.ts:50-84]().

Following persistence, `triggerExtraction` evaluates uncovered token counts against chunk budgets and asynchronously dispatches the background extraction pipeline if thresholds are met [src/server/chat-handler.ts:49]().

Sources: `src/server/chat-handler.ts:49()`, `src/server/chat-handler.ts:98()`, `src/server/turn-service.ts:36-84()`

---

## 5. Architectural Data Flow & Code Mappings

The following diagrams bridge the natural language description of the turn pipeline to concrete code entities and execution flow in the repository.

### Turn Request & Gate Validation Flow

```mermaid
graph TD
    Client["ClientRequest"] -->|POST /api/chat| HandleReq["handleChatRequest"]
    HandleReq -->|Parse JSON & Input| ParseInput["parseChatInput"]
    ParseInput -->|Check Concurrency| BeginTurn["beginTurn"]
    BeginTurn -->|Liveness Check Failed| Conflict["Return 409 Conflict"]
    BeginTurn -->|Liveness Check Passed| ResolveEng["resolveEngine"]
    ResolveEng -->|Missing Key / Spec| Refusal["Return 503 ModelsNotConfigured"]
    ResolveEng -->|Valid Engine| Compaction["ensureCompacted"]
    Compaction -->|Ready| RunPi["runPiTurn"]

    subsch "Code Entity Space"
        HandleReq
        ParseInput
        BeginTurn
        ResolveEng
        Compaction
        RunPi
    end

    Sources: src/server/chat-handler.ts:57-85(), src/server/turn-liveness.ts:45-51()
```

### Turn Settlement & Persistence Flow

```mermaid
graph TD
    Stream["PiEngineStream"] -->|onFinish callback| EndTurn["endTurn"]
    EndTurn -->|Persist Output| PersistTurn["persistTurn"]
    PersistTurn -->|Filter Placeholders & Stamp IDs| StampMsgs["StampLhMessageIds"]
    StampMsgs -->|Generate Plan Blocks| PlanBlocks["planBlocksFor"]
    PlanBlocks -->|Save to Disk| SaveMsgs["chatStore.saveMessages"]
    SaveMsgs -->|Check Token Budget| TriggerExt["triggerExtraction"]

    subsch "Code Entity Space"
        EndTurn
        PersistTurn
        StampMsgs
        PlanBlocks
        SaveMsgs
        TriggerExt
    end

    Sources: src/server/turn-liveness.ts:60-62(), src/server/turn-service.ts:50-84()
```

Sources: `src/server/chat-handler.ts:57-85()`, `src/server/turn-liveness.ts:45-76()`, `src/server/turn-service.ts:36-84()`

---

# Page: Background Jobs & Wake Pipeline

# Background Jobs & Wake Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/activity/abort/route.ts](app/api/activity/abort/route.ts)
- [app/api/activity/route.ts](app/api/activity/route.ts)
- [app/layout.tsx](app/layout.tsx)
- [components/activity-dock.tsx](components/activity-dock.tsx)
- [components/artifacts/dispatch-card.tsx](components/artifacts/dispatch-card.tsx)
- [src/agent/subagents/researcher.ts](src/agent/subagents/researcher.ts)
- [src/agent/subagents/runner.ts](src/agent/subagents/runner.ts)
- [src/agent/tools/jobs.ts](src/agent/tools/jobs.ts)
- [src/core/contracts.ts](src/core/contracts.ts)
- [src/core/contracts/jobs.ts](src/core/contracts/jobs.ts)
- [src/core/prices.ts](src/core/prices.ts)
- [src/server/chat-handler.ts](src/server/chat-handler.ts)
- [src/server/jobs.ts](src/server/jobs.ts)
- [src/server/observability.ts](src/server/observability.ts)
- [src/server/turn-service.ts](src/server/turn-service.ts)
- [tests/activity-feed.test.ts](tests/activity-feed.test.ts)
- [tests/byok-refusal.test.ts](tests/byok-refusal.test.ts)
- [tests/chat-flow.test.ts](tests/chat-flow.test.ts)
- [tests/jobs.test.ts](tests/jobs.test.ts)
- [tests/malformed-question-recovery.test.ts](tests/malformed-question-recovery.test.ts)
- [tests/render-activity-dock.test.tsx](tests/render-activity-dock.test.tsx)
- [tests/session-cache-hit-rate.test.ts](tests/session-cache-hit-rate.test.ts)
- [tests/stats-cache-interaction.test.tsx](tests/stats-cache-interaction.test.tsx)
- [tests/usage.test.ts](tests/usage.test.ts)

</details>



This page documents the background job infrastructure, the asynchronous wake pipeline, sub-agent execution runners, job control/aborts, and server-side observability supporting the activity feed.

---

## Purpose & Scope

LearnHarness delegates heavy or long-running investigative tasks (such as web search and extraction, interactive demo building, vector-assisted PDF reading, and visual diagram generation) to asynchronous sub-agents. The background job subsystem manages the lifecycle of these sub-agents, persisting state changes via dedicated storage ledgers and steering results back into active or idle teacher sessions through the **Wake Pipeline** (`src/server/jobs.ts`). 

Additionally, this subsystem exposes observability streams through `src/server/observability.ts`, aggregating running processes across multiple sessions for the client-side activity feed dock.

Sources: [`src/server/jobs.ts:1-72](), [`src/server/observability.ts:1-20]()

---

## Job Store & Sub-Agent Runner Architecture

Sub-agent execution is orchestrated by `createJobRunner` defined in `src/agent/subagents/runner.ts`. Jobs are categorized into four distinct kinds (`JobKind`): `research`, `demo`, `visual`, and `pdf`. Each kind maps to a designated `ModelRole` via `KIND_ROLE`.

```
[Job Dispatch] ---> [JobStore] ---> [createJobRunner] ---> [Sub-Agent Loop] ---> [deliverJobResult]
```

### Key Components

- **`JobRecord`**: Represents the state of a background process, tracking its `id`, `kind`, `chatId`, `toolCallId`, `status` (`running`, `done`, `error`), `activity` strings, and accumulated usage metrics.
- **`JobRunnerDeps`**: Injected storage ports (`chatStore`, `jobStore`), delivery hooks (`deliver`), engine resolution wrappers (`engineFor`), and search/key-validation gates.
- **`runJob(jobId, input)`**: Executes the background sub-agent loop asynchronously without blocking the parent teacher turn. It captures model invocation costs using `accumulateJobUsage` and periodically updates progress messages in the job store.

Sources: [`src/agent/subagents/runner.ts:33-149](), [`tests/jobs.test.ts:1-45]()

### Diagram: Background Job Lifecycle & Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TeacherToolExecution"]
        B["BackgroundSubAgentRun"]
        C["JobCompletionSteer"]
    end

    subgraph "CodeEntitySpace"
        D["JobToolsDispatch<br/>src/agent/tools/jobs.ts"]
        E["JobStoreCreate<br/>src/store/jobs.ts"]
        F["JobRunnerRunJob<br/>src/agent/subagents/runner.ts"]
        G["DeliverJobResult<br/>src/server/jobs.ts"]
    end

    A -->|Dispatches| D
    D -->|PersistsRecord| E
    E -->|SpawnsLoop| F
    F -->|FinishesTask| G
```

Sources: [`src/agent/subagents/runner.ts:97-103](), [`src/server/jobs.ts:1-40]()

---

## The Wake Pipeline (Async Protocol)

The wake pipeline (`src/server/jobs.ts`) manages how completed background job payloads are delivered back to the parent chat session. It implements a dual-vehicle delivery mechanism depending on whether the target chat has an active streaming turn.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["JobResultReady"]
        I["LiveAgentInspection"]
        J["IdleWakeTurn"]
    end

    subgraph "CodeEntitySpace"
        K["DeliverJobResult<br/>src/server/jobs.ts"]
        L["LiveAgentSteer<br/>agent.steer"]
        M["TurnRunnerWake<br/>src/server/chat-handler.ts"]
    end

    H -->|Calls| K
    K -->|IsChatLive| L
    K -->|IsChatIdle| M
```

Sources: [`src/server/jobs.ts:1-56](), [`src/server/chat-handler.ts:117-127]()

### Delivery Paths

1. **Live Run (Pi Steering)**: If a chat session currently has a live agent streaming responses (`liveAgents`), the completion marker is handed directly to the agent's internal steering queue (`agent.steer`). Pi polls this queue at turn boundaries and continues the running lesson context without requiring a hard stop.
2. **Idle Wake**: If no live turn is running, the wake pipeline waits for session idle conditions (ensuring no dangling unanswered tool calls exist) and invokes a server-side wake turn via `TurnRunner`. This injects the queued steer markers as native record appends using the same composition pipeline as client requests.
3. **Idempotency & Retry**: Deliveries are tracked via `steerDelivered` to prevent duplicate injections. If a race condition occurs (e.g., a client post arrives simultaneously, throwing HTTP 409), the wake pipeline backs off and re-queues the transmission.

Sources: [`src/server/jobs.ts:1-115](), [`src/server/chat-handler.ts:117-138]()

---

## Aborts & Kill Switches

To prevent runaway token consumption and allow responsive UI cancellations, background jobs and agent turns integrate with native cancellation tokens.

- **Job-Level Abort**: `abortJob(jobId)` (`src/agent/subagents/aborts.ts`) retrieves the registered `AbortController` for a running job and triggers `abortSignal`. This halts model invocation loops immediately mid-call rather than waiting for completion checks.
- **Turn-Level Abort**: Similarly, active chat turns can be aborted via `abortTurn` to persist partial generation results (such as incomplete transcripts or unanswered tool calls), enabling safe session resumption.

Sources: [`src/server/jobs.ts:68-68](), [`src/server/turn-service.ts:50-84]()

---

## Activity Feed & Observability

The server-side observability module (`src/server/observability.ts`) aggregates system-wide background process metadata to power the bottom-right activity dock in the client shell.

### Key Aggregation Functions

- **`activityFeed()`**: Scans all chats via `chatStore.listChats()`, queries active background jobs via `listJobs()`, joins session titles, and attaches live model context limits from pi's model catalog. It also merges active extraction pipeline stages (`extractionStatuses()`) into a unified feed ordered oldest-first.
- **`graphRevision()`**: Returns the latest modification timestamp across graph ledger files, allowing client views to detect external changes (such as background extraction merges or node deletions) and trigger localized refetches.

Sources: [`src/server/observability.ts:1-107](), [`tests/activity-feed.test.ts:1-61]()

### Diagram: Observability Aggregation & Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N["GlobalActivityDock"]
        O["ExtractionPipelineStatus"]
    end

    subgraph "CodeEntitySpace"
        P["ActivityFeed<br/>src/server/observability.ts"]
        Q["ListJobs<br/>src/server/jobs.ts"]
        R["ExtractionStatuses<br/>src/agent/subagents/extraction.ts"]
        S["ChatStoreList<br/>src/store/chats.ts"]
    end

    N -->|Polls| P
    P -->|Queries| S
    P -->|Aggregates| Q
    P -->|Merges| R
```

Sources: [`src/server/observability.ts:68-107]()

---

# Page: Streaming & Events

# Streaming & Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chats/[id]/stream/route.ts](app/api/chats/[id]/stream/route.ts)
- [app/api/subscriptions/browser/route.ts](app/api/subscriptions/browser/route.ts)
- [app/api/subscriptions/route.ts](app/api/subscriptions/route.ts)
- [components/server-events.tsx](components/server-events.tsx)
- [components/settings/subscription-client.ts](components/settings/subscription-client.ts)
- [src/core/events.ts](src/core/events.ts)
- [src/server/pi/ui-stream.ts](src/server/pi/ui-stream.ts)
- [src/server/turn-runs.ts](src/server/turn-runs.ts)
- [tests/server-events.test.tsx](tests/server-events.test.tsx)

</details>



The streaming and events subsystem provides real-time communication between the server and the client UI across two primary channels: the per-chat agent turn wire (Server-Sent Events for active execution streams and reattachments) and the global event notification bus (Server-Sent Events for asynchronous state invalidation across stores and services).

## Architecture of Real-time Channels

LearnHarness implements a decoupled push architecture. Rather than relying on standing polling loops, the server broadcasts lightweight notifications or full execution traces over long-lived SSE connections.

```mermaid
graph TD
    ClientUI["Client UI View"] -->|GET /api/chats/[id]/stream| StreamRoute["app/api/chats/[id]/stream/route.ts"]
    ClientUI -->|GET /api/events| EventsRoute["app/api/events/route.ts"]
    
    StreamRoute -->|calls| PiResponse["piTurnResponse()"]
    PiResponse -->|reads| TurnHandle["PiTurnHandle src/server/pi/ui-stream.ts"]
    
    EventsRoute -->|calls| SSEStream["eventsResponse() src/server/events-stream.ts"]
    SSEStream -->|subscribes via| EventBus["emit() / subscribe() src/core/events.ts"]
```
Sources: `src/server/pi/ui-stream.ts:1-121`, `src/core/events.ts:1-99`, `app/api/chats/[id]/stream/route.ts:1-24`, `src/server/events-stream.ts:1-26`

---

## The Native Turn Wire & Background Turn Runner

Active agent turns execute as server-side background objects decoupled from any single HTTP response. The core streaming logic and types are defined in `src/server/pi/ui-stream.ts`, coordinated via the running-turn registry in `src/server/turn-runs.ts`.

### Key Types and Functions
- `TurnWireEvent`: Union type representing raw `AgentEvent` entries from `@earendil-works/pi-agent-core`, slim `message_update` events, and loop-level error events `[src/server/pi/ui-stream.ts:67-70]`.
- `PiTurnSpec`: Configuration interface for executing a turn, including the stateless `Agent`, `onError` masking policy, `onFinish` completion hook, and optional `usedToolCallIds` for the Lacan fix `[src/server/pi/ui-stream.ts:72-99]`.
- `PiTurnSubscriber`: Subscriber interface implementing `push(event)` and `done()` `[src/server/pi/ui-stream.ts:103-106]`.
- `PiTurnHandle`: Background execution handle providing `subscribe()` for yielding a `ReadableStream<Uint8Array>` and `abort()` for terminating execution `[src/server/pi/ui-stream.ts:112-121]`.
- `runPiTurn(spec)`: Factory function executing the turn, maintaining the in-memory event log, coalescing updates, and managing subscriber fan-out `[src/server/pi/ui-stream.ts:123-128]`.

### Wire Diet & Compaction Law
- **Wire Diet**: The boundary emits slim `message_update` payloads containing only `message`. Duplicate full partial assistant message fields generated by downstream provider wrappers are stripped to prevent redundant serialization frame growth `[src/server/pi/ui-stream.ts:23-27]`.
- **Compaction Law**: To prevent memory usage and replay latency from scaling quadratically with high-thinking sessions, the per-turn state log stores settled events verbatim while retaining only the *latest* update per in-flight message or tool call. Intermediate streaming chunks are coalesced within a flush window (default 100ms) `[src/server/pi/ui-stream.ts:51-62]`.

```mermaid
graph TD
    AgentCore["Agent Execution Loop"] -->|Emits AgentEvent| RunPiTurn["runPiTurn() src/server/pi/ui-stream.ts"]
    RunPiTurn -->|Coalesces Latest Update| StateLog["In-Memory State Log"]
    StateLog -->|Full Replay + Live Chunks| PiTurnSubscriber["PiTurnSubscriber"]
    PiTurnSubscriber -->|SSE Stream| ChatStreamRoute["app/api/chats/[id]/stream/route.ts"]
```
Sources: `src/server/pi/ui-stream.ts:1-128`, `app/api/chats/[id]/stream/route.ts:1-24`, `src/server/turn-runs.ts:31-77`

---

## The Core Event Bus & Client Hub

The server event bus (`src/core/events.ts`) provides a zero-dependency, pure core notification channel spanning the server, store adapters, and background extraction registries. On the client, `components/server-events.tsx` consumes these notifications via window-local hubs.

### Vocabulary & Module Isolation
The server bus uses a fixed vocabulary (`ServerEvents`) covering turn lifecycles (`turn-started`, `turn-settled`), job mutations (`jobs-changed`), activity updates (`activity-changed`), chat mutations (`chats-changed`, `record-changed`), and compaction gates (`compaction-changed`) `[src/core/events.ts:26-54]`.

Because Next.js compiles route modules separately, standard module-level singletons result in isolated listener sets per context. The server bus enforces the Next process singleton pattern by storing the listener set on `globalThis.__lhEventBus` `[src/core/events.ts:13-19, 81-91]`.

```mermaid
graph TD
    EventSource["openEventsChannel() components/server-events.tsx"] -->|raw frames| NotifyHub["createNotifyHub() components/server-events.tsx"]
    NotifyHub -->|dispatches by type| HubSubscriber["useServerEvent() components/server-events.tsx"]
    NotifyHub -->|triggers resync| ResyncHook["useServerResync() components/server-events.tsx"]
    ServerProvider["ServerEventsProvider components/server-events.tsx"] -->|wraps with context| ReactTree["React Component Tree"]
```
Sources: `src/core/events.ts:1-115`, `components/server-events.tsx:38-159`

---

## HTTP API Seams & Streaming Endpoints

Two Next.js route endpoints expose the streaming layers over HTTP using standard SSE headers (`text/event-stream`, `Cache-Control: no-cache, no-transform`, and `X-Accel-Buffering: no`).

### 1. Chat Turn Reattach Stream
`GET /api/chats/[id]/stream` attaches to an active background turn via `runningTurn(id)` [src/server/turn-runs.ts:75-77]. If an agent turn is actively executing, it yields a full replay of the event log followed by live frames ending in `[DONE]`. If no turn is running, it returns via `settledTurnResponse(id)` a terminal `turn-settled` frame along with any retained turn failure notice `[app/api/chats/[id]/stream/route.ts:1-24, src/server/turn-runs.ts:96-106]`.

### 2. Global Notification Channel
`GET /api/events` invokes `eventsResponse()` from `src/server/events-stream.ts`. It subscribes to the global event bus, translating every emitted `ServerEvent` into an SSE frame. A periodic heartbeat comment (`: ping`) is dispatched every 25 seconds to maintain idle socket stability `[src/server/events-stream.ts:1-81, app/api/events/route.ts:1-16]`.

```mermaid
graph TD
    ClientWindow["Browser Window"] -->|GET /api/events| EventsApiRoute["app/api/events/route.ts"]
    EventsApiRoute -->|Calls| EventsResponse["eventsResponse() src/server/events-stream.ts"]
    EventsResponse -->|Subscribes| CoreBus["subscribe() src/core/events.ts"]
    CoreBus -->|Fires Event| EventsResponse -->|Writes SSE Frame| ClientWindow
```
Sources: `app/api/chats/[id]/stream/route.ts:1-24`, `src/server/events-stream.ts:1-81`, `src/server/turn-runs.ts:96-106`, `app/api/events/route.ts:1-16`

---

# Page: HTTP API Routes

# HTTP API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chats/[id]/route.ts](app/api/chats/[id]/route.ts)
- [app/api/chats/route.ts](app/api/chats/route.ts)
- [app/api/graph/nodes/[id]/route.ts](app/api/graph/nodes/[id]/route.ts)
- [app/api/graph/status/route.ts](app/api/graph/status/route.ts)
- [app/api/keys/[id]/route.ts](app/api/keys/[id]/route.ts)
- [app/api/keys/route.ts](app/api/keys/route.ts)
- [app/api/stt/token/route.ts](app/api/stt/token/route.ts)
- [app/chat/[id]/page.tsx](app/chat/[id]/page.tsx)
- [src/core/graph-deletion.ts](src/core/graph-deletion.ts)
- [src/server/chats.ts](src/server/chats.ts)
- [src/server/graph.ts](src/server/graph.ts)
- [src/server/keys.ts](src/server/keys.ts)
- [src/store/settings.ts](src/store/settings.ts)
- [tests/custom-provider-boundaries.test.ts](tests/custom-provider-boundaries.test.ts)
- [tests/helpers/custom-provider-crash.ts](tests/helpers/custom-provider-crash.ts)
- [tests/job-delivery-recovery.test.ts](tests/job-delivery-recovery.test.ts)
- [tests/render-sidebar.test.tsx](tests/render-sidebar.test.tsx)

</details>



## Purpose and Scope
This document provides a full technical catalogue of the HTTP API routes implemented in LearnHarness under `app/api/`. It covers session management (`chats`), knowledge graph observability and extraction (`graph`), state persistence (`settings`), BYOK credential handling (`keys`), speech-to-text integration (`stt`), model catalogues, activity metrics, search, jobs, events, and auxiliary subsystems. It details endpoint contracts, request/response payloads, server-side data flows, and error handling regimes.

Sources: `app/api/chats/[id]/route.ts:1-100`, `app/api/chats/route.ts:1-71`, `app/api/graph/status/route.ts:1-36`, `src/store/settings.ts:1-131`, `app/api/keys/route.ts:1-26`, `src/server/keys.ts:1-133`, `src/server/graph.ts:1-122`

---

## 1. Chat Session Routes (`/api/chats`)

The chat session routes handle session listing, draft creation with graph context seeding, metadata renaming, and the atomic deletion of session ledgers.

### GET `/api/chats`
Serves the session picker's list containing record-derived summaries combined with live turn-running status.
* **File & Implementation:** `[app/api/chats/route.ts:13-20]()`
* **Data Flow:** Maps over `listChats()`, marking sessions busy via `isTurnRunning(c.id)` and compaction via `compactionInFlight(c.id)` `[app/api/chats/route.ts:14-18]()`.

### POST `/api/chats`
Initializes a new chat session (supporting teach and practice kinds), seeds per-session model configuration from strong model slots, and injects graph context propositions and reasoning chains as initial markers.
* **File & Implementation:** `[app/api/chats/route.ts:22-71]()`
* **Data Flow:** Extracts title, kind (`practice` or default), stamps strong slot settings (`stores.chatStore.saveSettings`), and builds graph context messages when propositions are provided `[app/api/chats/route.ts:23-69]()`.

### GET `/api/chats/[id]`
Serves session data, checking for active turns (`turnInFlight`), compaction status, and coverage metrics.
* **File & Implementation:** `[app/api/chats/[id]/route.ts:3-29]()`
* **Data Flow:** Reads the session via `getChat(id)`, projects native agent history, checks `isTurnRunning(id)`, `turnFailure(id)`, `compactionInFlight(id)`, and computes coverage through `sessionCoverage(id)` `[app/api/chats/[id]/route.ts:5-28]()`.

### PUT `/api/chats/[id]`
Updates a session's title (triggered by UI header editing).
* **File & Implementation:** `[app/api/chats/[id]/route.ts:38-48]()`
* **Validation:** Requires a non-empty trimmed string `[app/api/chats/[id]/route.ts:42-44]()`. `updatedAt` is deliberately preserved to prevent sidebar reordering.

### DELETE `/api/chats/[id]`
Deletes a chat session using an explicit deletion mode (`preserve-graph` or `delete-nodes`).
* **File & Implementation:** `[app/api/chats/[id]/route.ts:70-100]()`, `[src/server/chats.ts:98-126]()`
* **Orchestration:**
  1. **Gates:** Rejects with `409 Conflict` if a turn or background job is running `[src/server/chats.ts:71-96]()`.
  2. **Extraction Wind-Down:** Issues `abortExtraction(chatId)` and polls until the background run terminates or times out (retryable `503 Service Unavailable`) `[src/server/chats.ts:104-118]()`.
  3. **Atomic Purge:** Synchronously removes graph traces via `deleteChatTraces` and cleans up jobs and chat records `[src/server/chats.ts:142-148]()`.

```mermaid
graph TD
  Req["DELETE /api/chats/[id]?mode=..."] --> Parse["Parse Mode Param"]
  Parse --> CheckTurn{"Turn or Jobs Running?"}
  CheckTurn -- Yes --> Err409["Return 409 Conflict"]
  CheckTurn -- No --> CheckExtract{"Extraction Running?"}
  CheckExtract -- Yes --> Abort["Abort & Wind-Down Extraction"]
  Abort --> TimeoutCheck{"Timed Out?"}
  TimeoutCheck -- Yes --> Err503["Return 503 Service Unavailable"]
  TimeoutCheck -- No --> Purge["Synchronous Ledger & Record Purge"]
  CheckExtract -- No --> Purge
  Purge --> Res200["Return 200 OK + graphRevision"]
```
Sources: `app/api/chats/[id]/route.ts:1-100`, `app/api/chats/route.ts:1-71`, `src/server/chats.ts:1-150`

---

## 2. Graph & Extraction Routes (`/api/graph`)

Observability and control endpoints for knowledge graph extraction pipelines, costs, revisions, and single-node pruning.

### GET `/api/graph/status`
Returns the status of in-flight background extraction runs.
* **File & Implementation:** `[app/api/graph/status/route.ts:14-36]()`
* **Payload:** Maps registry job keys (`extractionStatuses()`), appending chunk suffixes (`· i/N`) where applicable, alongside live step usage and current pipeline phases (`queued`, `extracting`, `waiting`, `auditing`, `merging`) `[app/api/graph/status/route.ts:15-34]()`.

### Graph View, Costs, and Revision Endpoints
* **`graphView()`:** Server-side graph entry returning a complete `GraphSnapshot` synthesized from source organizations and graph stores `[src/server/graph.ts:22-26]()`.
* **`graphCosts()`:** Folds usage channels from chat records and sources into stage totals and recent run costs using `graphCostSummary` `[src/server/graph.ts:28-48]()`.
* **`graphRevision()`:** Computes a version stamp based on maximum `mtimeMs` across core ledger files and positions file to signal layout invalidation `[src/server/graph.ts:57-73]()`.
* **`deleteGraphNode(nodeId)`:** Implements full node death with an extraction running gate (`409 conflict` if any pipeline run is active) before executing synchronous deletion traces `[src/server/graph.ts:106-122]()`.

```mermaid
graph TD
  GraphReq["GET /api/graph / status / costs"] --> ServerGraph["src/server/graph.ts"]
  ServerGraph --> ReadStore["Read Stores & Source Organization"]
  ServerGraph --> CheckRev["Compute graphRevision from fs stats"]
  ServerGraph --> CompCosts["Fold usage via graphCostSummary"]
  DeleteReq["DELETE /api/graph/nodes/[id]"] --> DelNode["deleteGraphNode"]
  DelNode --> CheckExtraction{"Extraction Running?"}
  CheckExtraction -- Yes --> Err409["Return 409 Conflict"]
  CheckExtraction -- No --> SyncDel["deleteNodeTraces"]
```
Sources: `app/api/graph/status/route.ts:1-36`, `src/server/graph.ts:1-122`, `src/core/graph-deletion.ts:1-110`

---

## 3. Settings & Prompts Routes (`/api/settings`)

Manages section-scoped application settings under a replace-whole strategy and file access validations.

### PUT `/api/settings/[section]`
Replaces the configuration for a specific settings section (`general`, `chat`, `agent`, `appearance`, `graph`, `compaction`, `models`).
* **File & Implementation:** `[src/store/settings.ts:113-125]()`
* **Validation & Healing:** 
  - Validates schemas and checks model/provider catalog compatibility.
  - Implements **orphan-healing** for `agent` prompt switches and clamps pinned thinking levels.
  - Uses `writeFileAtomicSync` with in-place fallback to guarantee corruption-free writes `[src/store/settings.ts:122-124]()`.

Sources: `src/store/settings.ts:1-131`

---

## 4. Keys & BYOK Routes (`/api/keys`)

Manages Bring-Your-Own-Key (BYOK) configurations, environment variable reflection, and provider credentials.

### GET `/api/keys`
Returns key status inventories and provider catalogs.
* **File & Implementation:** `[app/api/keys/route.ts:24-26]()`
* **Payload:** Serves redacted key statuses and plain-key provider mappings (`providerKeyList()`) derived from provider-to-env-var definitions `[app/api/keys/route.ts:25]()`.

### Key Management Subsystem (`src/server/keys.ts`)
* **Boot Initialization (`initAuthEnv`):** Snapshots real environment variables on boot and fill-gaps missing keys from file storage (`auth.json`) into `process.env` so engine calls take effect immediately without server restarts `[src/server/keys.ts:93-126]()`.
* **Fresh-User Switch (`LH_IGNORE_ENV_KEYS=1`):** Deletes managed keys from `process.env` at boot, enabling strict out-of-the-box simulations with zero environment leakages `[src/server/keys.ts:105-112]()`.

Sources: `app/api/keys/route.ts:1-26`, `src/server/keys.ts:1-133`, `tests/custom-provider-boundaries.test.ts:1-101`

---

## 5. Speech-to-Text (STT) Routes (`/api/stt`)

### GET `/api/stt/token`
Mints short-lived Deepgram access tokens for direct browser-to-provider dictation streaming.
* **File & Implementation:** `[app/api/stt/token/route.ts:18-48]()`
* **Security & Data Flow:** Keeps the primary `DEEPGRAM_API_KEY` hidden server-side. Requests a transient token with a `300s` TTL from Deepgram's `/v1/auth/grant` endpoint, returning an ephemeral token or a `503` if the key is unconfigured.

Sources: `app/api/stt/token/route.ts:1-49`

---

## 6. Additional Subsystem Routes (Models, Activity, Search, Jobs, Events)

* **Models:** Exposes available model catalogues, pricing summaries, and provider resolution states.
* **Activity & Events:** Provides event streams and activity feed endpoints for observability across running background agents, job status deliveries, and graph version synchronization.
* **Search & Jobs:** Catalogs search indexing over knowledge graph propositions/chains and background worker job queues supporting delivery results and abort signals.

Sources: `src/server/graph.ts:1-48`, `src/server/chats.ts:1-96`

---

## 7. Bridge: Natural Language Space to Code Entity Space

The following diagrams map abstract system operations and user interactions down to specific file paths, route handlers, and server functions within the codebase.

### Diagram 1: Chat and Graph Transport Routing Bridge

```mermaid
graph TD
  UserChat["User Chat Interaction / DELETE"] --> RouteChat["app/api/chats/[id]/route.ts"]
  RouteChat --> ServerChat["src/server/chats.ts :: deleteChatSession"]
  ServerChat --> Liveness["src/server/turn-liveness.ts :: isTurnRunning"]
  ServerChat --> Extraction["src/agent/subagents/extraction.ts :: abortExtraction"]
  ServerChat --> LedgerDel["src/core/graph-deletion.ts :: deleteChatTraces"]
  
  UserGraph["Graph Status Poll"] --> RouteGraph["app/api/graph/status/route.ts"]
  RouteGraph --> Reg["src/agent/subagents/extraction.ts :: extractionStatuses"]
```
Sources: `app/api/chats/[id]/route.ts:1-100`, `src/server/chats.ts:1-150`, `app/api/graph/status/route.ts:1-36`

### Diagram 2: Settings and BYOK Transport Routing Bridge

```mermaid
graph TD
  UserSettings["Settings PUT Request"] --> RouteSettings["src/store/settings.ts :: writeSettings"]
  RouteSettings --> AtomicWrite["src/store/atomic-write.ts :: writeFileAtomicSync"]

  UserKeys["BYOK Key Save / Delete"] --> RouteKeys["app/api/keys/route.ts"]
  RouteKeys --> ServerKeys["src/server/keys.ts :: initAuthEnv"]
  ServerKeys --> AuthStore["src/store/auth.ts :: authStore"]
```
Sources: `src/store/settings.ts:1-131`, `app/api/keys/route.ts:1-26`, `src/server/keys.ts:1-133`

---

# Page: Compaction & Session Persistence

# Compaction & Session Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chats/[id]/markdown/route.ts](app/api/chats/[id]/markdown/route.ts)
- [src/core/compaction.ts](src/core/compaction.ts)
- [src/core/session-markdown.ts](src/core/session-markdown.ts)
- [src/server/compaction.ts](src/server/compaction.ts)
- [src/store/atomic-write.ts](src/store/atomic-write.ts)
- [src/store/chats.ts](src/store/chats.ts)
- [src/store/graph-format.ts](src/store/graph-format.ts)
- [src/store/jobs.ts](src/store/jobs.ts)
- [src/store/prompt-overrides.ts](src/store/prompt-overrides.ts)
- [src/store/render-settings.ts](src/store/render-settings.ts)
- [tests/atomic-write.test.ts](tests/atomic-write.test.ts)
- [tests/chat-kind.test.ts](tests/chat-kind.test.ts)
- [tests/compaction-service.test.ts](tests/compaction-service.test.ts)
- [tests/compaction.test.ts](tests/compaction.test.ts)
- [tests/helpers/chat-save-crash.ts](tests/helpers/chat-save-crash.ts)
- [tests/markdown-export.test.ts](tests/markdown-export.test.ts)
- [tests/session-markdown.test.ts](tests/session-markdown.test.ts)
- [tests/store-delete-leftovers.test.ts](tests/store-delete-leftovers.test.ts)
- [tests/store-writes-atomic.test.ts](tests/store-writes-atomic.test.ts)

</details>



This page details the session persistence layer, crash-safe atomic writes, transcript compaction pipeline, native message model representation, and markdown export utilities of LearnHarness. It covers how conversation state is maintained on disk, how token limits are managed through context compaction without losing historical provenance, and how transcripts are serialized for extraction and user download.

---

## 1. Chat Store & JSON Records

Session data is persisted as individual JSON records located in the server data directory under `data/chats/<id>.json` [src/store/chats.ts:21-26](). The composition and management of these records are defined by `ChatStore` ports and domain contracts [src/store/chats.ts:1-16]().

### The `ChatRecord` Structure

Each chat record encapsulates the complete state of a learning session:
* `id` & `title`: Unique string identifiers and session display titles [src/store/chats.ts:37-43]().
* `createdAt` & `updatedAt`: ISO timestamp strings [src/store/chats.ts:38-43]().
* `messages`: An array of `LhMessage` records containing the native conversation transcript [src/store/chats.ts:44]().
* `kind`: Session type, distinguishing between default `"teach"` sessions and adaptive `"practice"` sessions [src/store/chats.ts:45-48]().
* `tree`: Optional plan tree structures used by teaching agents.
* `turns` & `extractions`: Append-only parallel ledgers for token accounting and cost tracking.
* `version`: Schema version integer (`CURRENT_CHAT_VERSION`) [src/store/chats.ts:17]().

Sources: [src/store/chats.ts:1-153]()

---

## 2. Crash-Safe Atomic Writes & Silence Law

To prevent data corruption from process interruptions or mid-save failures (Issue #403), store writes utilize `writeFileAtomicSync`, which writes a temporary file beside the target, runs an `fsync`, and renames it atomically over the target [src/store/atomic-write.ts:1-42]().

### Write Choke Points & Lazy Schema Versioning

All writes to disk pass through `writeChat(record)`, which automatically stamps the record with `CURRENT_CHAT_VERSION` [src/store/chats.ts:55-61](). On read (`getChat`), records stamped with a version newer than `CURRENT_CHAT_VERSION` are explicitly refused to prevent misparsing or data corruption during downgrade scenarios [src/store/chats.ts:63-79]().

The store enforces a strict **Silence Law**: content mutations (`saveMessages`, `appendTurnUsage`, `appendExtractionUsage`, `saveSettings`, `saveTree`) execute silently to avoid event bus spamming. Only structural list modifications (`createChat`, rename, delete) emit `chats-changed` events [src/store/chats.ts:28-36]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["chatStore.saveMessages(id, messages)"] --> B["chatStore.writeChat(record)"]
        B --> C["writeFileAtomicSync(file, text, options)"]
        C --> D["fs.openSync(tmp, wx)"]
        D --> E["fs.writeFileSync(tmp, text)"]
        E --> F["fs.fsyncSync(fd)"]
        F --> G["fs.renameSync(tmp, file)"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/store/chats.ts:28-138](), [src/store/atomic-write.ts:38-67](), [tests/atomic-write.test.ts:38-78]()*

---

## 3. Native Messages & Agent State

LearnHarness utilizes `pi-agent-core`'s native message structures rather than abstract UI messages. The conversation history stored in `ChatRecord.messages` can be loaded directly into agent execution states (`state.messages = record.messages`) [src/store/chats.ts:129-138]().

Markers (`LhMarkerMessage`) handle UI-only interactions and structural checkpoints such as graph contexts, probe handoffs, subagent steering, plan blocks, and compaction cutpoints [tests/compaction.test.ts:1-20]().

Sources: [src/store/chats.ts:129-153](), [tests/compaction.test.ts:1-20]()

---

## 4. Transcript Compaction Architecture

As sessions grow, token usage expands. LearnHarness implements a transcript compaction pipeline modeled after provider context limits [src/server/compaction.ts:1-28](). 

### Compaction Topology

Compaction runs asynchronously or synchronously during safe boundary windows:
1. **Settle Kick**: When a turn finishes (`onFinish` after persistence), if projected context exceeds the trigger threshold, background summarization initiates immediately while the learner reads or considers the next step [src/server/compaction.ts:9-12]().
2. **Turn-Start Gate**: Every incoming client request or wake event awaits any in-flight compaction for that chat before processing [src/server/compaction.ts:13-19]().
3. **Overflow Recovery**: If an LLM run approaches limits, the next turn's gate compacts the history, ensuring subsequent runs start small [src/server/compaction.ts:20-22]().

### Token Estimation & Cut Walks

Token estimation anchors on the last assistant message's provider-reported usage and estimates via characters divided by 4 (`chars / 4`) *only* for messages appended after that anchor [tests/compaction.test.ts:67-120](). 

When calculating the compaction cut index (`compactionCutIndex`), the algorithm ensures that the cut boundary **never** separates a tool result from its corresponding tool call, and never crosses active pending question spans [tests/compaction.test.ts:149-167]().

```mermaid
graph TD
    subgraph "Natural Language & Code Mapping"
        A["User Input / Wake Event"] --> B["awaitCompaction(chatId)"]
        B --> C["compactionInFlight(chatId)"]
        C --> D["effectiveThresholdTokens(setting, window)"]
        D --> E["compactionCutIndex(messages, budget)"]
        E --> F["subagentSummarizer(prompt, engine)"]
        F --> G["newCompactionMarker(...)"]
        G --> H["chatStore.saveMessages(id, nextMessages)"]
    end
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/server/compaction.ts:1-117](), [tests/compaction.test.ts:67-167]*

---

## 5. Markdown Session Export

To support external use cases, study notes generation, and knowledge graph extraction, sessions can be rendered into clean Markdown [src/core/session-markdown.ts:1-21]().

### The Session Markdown Engine

`sessionMarkdown()` converts an array of `LhMessage` items into structured Markdown document trees [src/core/session-markdown.ts:1-21](). Speaker blocks are formatted with role headers, and tool outputs such as quizzes, probes, recalls, and practice problem/conclude cycles are transformed into readable prose and blockquote solutions.

### HTTP API Export Route

The endpoint `GET /api/chats/:id/markdown` serves session exports directly to clients as file attachments [app/api/chats/[id]/markdown/route.ts:1-37]().

Sources: [src/core/session-markdown.ts:1-21](), [app/api/chats/[id]/markdown/route.ts:1-37]()

---

# Page: Agents & Prompts

# Agents & Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/narration-guard.ts](src/agent/narration-guard.ts)
- [src/agent/teacher-agent.ts](src/agent/teacher-agent.ts)
- [src/agent/tools.ts](src/agent/tools.ts)
- [src/agent/tools/send-to-user.ts](src/agent/tools/send-to-user.ts)
- [src/core/question-core.ts](src/core/question-core.ts)
- [tests/narration-guard.test.ts](tests/narration-guard.test.ts)
- [tests/question-core.test.ts](tests/question-core.test.ts)
- [tests/question-tools.test.ts](tests/question-tools.test.ts)
- [tests/send-to-user.test.ts](tests/send-to-user.test.ts)

</details>



The agent layer in LearnHarness provides the interactive intelligence powering teaching loops, probing sessions, practice challenges, specialized subagents, tool execution, and prompt composition. The entire agent architecture is built around a stateless per-turn request model where the persistent transcript acts as the source of truth, and agents are dynamically reconstructed on each turn [src/agent/teacher-agent.ts:23-29]().

For deep technical details, see the child pages:
- [Teacher & Prober Agents](#3.1)
- [Practice Agents](#3.2)
- [Tool Suite](#3.3)
- [Subagents (Research, PDF, Visuals, Demos)](#3.4)
- [Prompt System](#3.5)
- [Models, Keys & Cost](#3.6)
- [Provider Integrations](#3.7)

```mermaid
graph TD
    subgraph "Natural Language Space"
        TeacherRole["Teacher Agent (Explaining & Socratic Guidance)"]
        ProberRole["Prober Agent (Diagnostic Edge Finding)"]
        PracticeRole["Practice Agent (Problem Pose & Conclude)"]
        Subagents["Subagents (Research, Visuals, Demos, PDFs)"]
    end

    subgraph "Code Entity Space"
        TeacherCode["src/agent/teacher-agent.ts:composeInstructions"]
        ProberCode["src/agent/teacher-agent.ts:AgentKind"]
        PracticeCode["src/agent/tools/practice.ts:practiceTools"]
        RunnerCode["src/agent/subagents/pi-run.ts:runSubagent"]
    end

    TeacherRole --> TeacherCode
    ProberRole --> ProberCode
    PracticeRole --> PracticeCode
    Subagents --> RunnerCode
```
*Sources: [src/agent/teacher-agent.ts:47-79](), [src/agent/tools/practice.ts:1-17](), [src/agent/subagents/pi-run.ts:60-88]()*

---

## 3.1 Teacher & Prober Agents

The teaching subsystem splits responsibilities across two distinct agents sharing the same conversation transcript: the **Prober** and the **Teacher** [src/agent/teacher-agent.ts:23-29](). The Prober evaluates learner edge cases and administers diagnostic checks, while the Teacher delivers structured instruction using Socratic or expository methods [src/agent/teacher-agent.ts:9-16](). 

For full details on agent loops, phase splits, and planning prompts, see [Teacher & Prober Agents](#3.1).

*Sources: [src/agent/teacher-agent.ts:23-30]()*

---

## 3.2 Practice Agents

Practice agents manage interactive problem-solving cycles. They present doctrine-aligned challenges, handle pose/conclude flows, evaluate solutions, and apply self-healing tool patterns when errors occur during user interaction [src/agent/teacher-agent.ts:17-18]().

For full details on practice tools and recovery flows, see [Practice Agents](#3.2).

*Sources: [src/agent/teacher-agent.ts:17-18](), [src/agent/tools/practice.ts:1-17]()*

---

## 3.3 Tool Suite

The LearnHarness tool suite exposes domain-specific capabilities to agents, including question authoring (`quiz`, `ask_user_question`), plan manipulation, knowledge graph traversal, and filesystem/web/PDF operations. All tool executions are validated and dispatched via standardized handlers [src/agent/teacher-agent.ts:9-16]().

For complete tool definitions and dispatch logic, see [Tool Suite](#3.3).

*Sources: [src/agent/teacher-agent.ts:9-16](), [src/agent/tools.ts:1-20]*

---

## 3.4 Subagents (Research, PDF, Visuals, Demos)

Specialized background subagents execute complex multi-turn workflows using the shared subagent runner (`runSubagent`) [src/agent/subagents/pi-run.ts:62-88](). This includes the **PDF reader** [src/agent/subagents/pdf-reader.ts:11-24](), **visual-maker** (SVG authoring and verification via rendering) [src/agent/subagents/visual-maker.ts:10-31](), and **demo-builder** (interactive HTML/JS artifact creation with headless browser testing) [src/agent/subagents/demo-builder.ts:11-26]().

For detailed workflows, headless browser integration, and verification loops, see [Subagents (Research, PDF, Visuals, Demos)](#3.4).

*Sources: [src/agent/subagents/pi-run.ts:60-88]() *

---

## 3.5 Prompt System

```mermaid
graph TD
    subgraph "Prompt Assembly Space"
        Base["src/agent/system-prompt.md"]
        SharedFragments["src/agent/prompts/shared/*.md"]
        AgentFragments["src/agent/prompts/teacher/*.md or prober/*.md"]
        Overrides["src/store/prompt-overrides.ts"]
    end

    subgraph "Composition Pipeline"
        SegmentDiscovery["src/agent/prompt-segments.ts:effectivePromptSegments"]
        Composer["src/agent/teacher-agent.ts:composeInstructions"]
    end

    Base --> SegmentDiscovery
    SharedFragments --> SegmentDiscovery
    AgentFragments --> SegmentDiscovery
    Overrides --> SegmentDiscovery
    SegmentDiscovery --> Composer
```
*Sources: [src/agent/teacher-agent.ts:72-79](), [src/store/prompt-overrides.ts:1-50]*

Prompts are assembled dynamically per request by combining a foundational shared base prompt [src/agent/system-prompt.md:1-11](), numeric-prefixed markdown fragments from agent-specific directories, and shared mechanics appendices [src/agent/prompts/README.md:1-8](). The prompt system supports user overrides managed via persistent configuration ledgers [src/agent/teacher-agent.ts:51-71]().

For details on segment composition, markdown layers, and override resolution, see [Prompt System](#3.5).

*Sources: [src/agent/teacher-agent.ts:51-79]()*

---

## 3.6 Models, Keys & Cost

LearnHarness utilizes a model catalog and Bring-Your-Own-Key (BYOK) architecture to resolve LLM providers, manage authentication keys [src/agent/models.ts:1-7](), and track usage and token costs across chat turns and background subagent runs [src/agent/teacher-agent.ts:91-95]().

For model definitions, key storage strategies, and pricing telemetry, see [Models, Keys & Cost](#3.6).

*Sources: [src/agent/teacher-agent.ts:91-95](), [src/agent/models.ts:1-7]*

---

## 3.7 Provider Integrations

```mermaid
graph TD
    subgraph "Natural Language Space"
        ClaudeCLI["Claude Code CLI Harness"]
        ChatGPTServ["ChatGPT Subscription Bridge"]
        CustomEp["Custom OpenAI-Compatible Endpoints"]
    end

    subgraph "Code Entity Space"
        ClaudeBridge["src/agent/claude-code"]
        SubCycle["src/agent/subscription-request-cycle.ts"]
        ModelCatalog["src/agent/models.ts:piEngineFor"]
    end

    ClaudeCLI --> ClaudeBridge
    ChatGPTServ --> SubCycle
    CustomEp --> ModelCatalog
```
*Sources: [src/agent/models.ts:1-7](), [src/agent/subscription-request-cycle.ts:1-30]*

Beyond standard API keys, LearnHarness supports non-API-key provider backends and local subscription bridges. This includes integration with the Claude Code CLI harness for local binary discovery and event stream parsing [src/agent/claude-code](), the ChatGPT subscription OAuth/IPC bridge [src/agent/subscription-request-cycle.ts:1-30](), and custom OpenAI-compatible endpoints configured through the settings layer.

For full architectural details on non-API-key backends, CLI parsing, and subscription bridges, see [Provider Integrations](#3.7).

*Sources: [src/agent/subscription-request-cycle.ts:1-30]()*

---

# Page: Teacher & Prober Agents

# Teacher & Prober Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/artifacts/probe-done-card.tsx](components/artifacts/probe-done-card.tsx)
- [src/agent/narration-guard.ts](src/agent/narration-guard.ts)
- [src/agent/prompts/teacher/10-planning.md](src/agent/prompts/teacher/10-planning.md)
- [src/agent/teacher-agent.ts](src/agent/teacher-agent.ts)
- [src/agent/tools/probe.ts](src/agent/tools/probe.ts)
- [src/agent/tools/send-to-user.ts](src/agent/tools/send-to-user.ts)
- [src/core/contracts/probe.ts](src/core/contracts/probe.ts)
- [src/core/phases.ts](src/core/phases.ts)
- [tests/narration-guard.test.ts](tests/narration-guard.test.ts)
- [tests/phases.test.ts](tests/phases.test.ts)
- [tests/probe-done.test.ts](tests/probe-done.test.ts)
- [tests/retry-failed-turn.test.ts](tests/retry-failed-turn.test.ts)
- [tests/send-to-user.test.ts](tests/send-to-user.test.ts)

</details>



The purpose of this page is to detail the teaching and probing agent loops, the probe/teach separation, session phase derivation, prompt composition, planning protocols, and the narration guard mechanism in LearnHarness.

---

## 1. The Probe / Teach Split & Stateless Architecture

The teaching-side agent layer splits responsibilities into two distinct configurations—the **Prober** (`prober`) and the **Teacher** (`teacher`)—operating over a single, persistent conversation transcript [src/agent/teacher-agent.ts:28-34](). 

- **The Prober (`prober`)**: Executes the initial assessment phase using goal-setting tools (`ask_user_question`) and binary-search quizzing tools (`quiz` or `explain` without `nodeId` schemas) [src/agent/tools/probe.ts:51-64](). It concludes explicitly via the `probe_done` tool [src/agent/tools/probe.ts:51-61]().
- **The Teacher (`teacher`)**: Instantiated the moment the transcript records a concluded `probe_done` tool result [src/agent/teacher-agent.ts:28-34](), `[src/agent/tools/probe.ts:18-23]()`. It manages structural planning (`plan_init`), node-tagged quizzing (`nodeId`), and subagent dispatches [src/agent/prompts/teacher/10-planning.md:15-33]().

Agents are stateless per-turn engines rebuilt from the persisted record on every HTTP request and discarded at turn end [src/agent/teacher-agent.ts:28-34](). Conversation continuity relies entirely on the durable message ledger rather than internal agent memory.

```mermaid
graph TD
    subgraph "Persistent Storage Layer"
        LH["LhMessage[] Ledger"]
    end
    subgraph "Construction & Routing"
        HC["handleChatRequest()"] -->|"Probe Phase"| P["createProberAgent()"]
        HC -->|"Plan/Teach Phases (probe_done present)"| T["createTeacherAgent()"]
        LH --> HC
    end
    subgraph "Agent Execution Seam"
        P -->|"probe_done tool call"| LH
        T -->|"plan_init & nodeId quiz"| LH
    end
```
*Figure 1: Agent construction split and transcript dependency connecting request handlers to agent factory functions.*

Sources: `[src/agent/teacher-agent.ts:28-34](), [src/agent/tools/probe.ts:18-64]()`

---

## 2. Prompt Composition & Override Seams

System prompts are assembled per agent kind (`prober`, `teacher`, or `practice`) via `composeInstructions()` [src/agent/teacher-agent.ts:77-84](). Composition concatenates:
1. The shared base instructions (`system-prompt.md`) [src/agent/teacher-agent.ts:39-45]()
2. Shared fragments (`shared/`) for cross-agent doctrine (question tools, learner files, formatting) [src/agent/teacher-agent.ts:39-45]()
3. Numeric-prefix fragments specific to the agent's directory (`src/agent/prompts/prober/` or `src/agent/prompts/teacher/`) sorted by filename [src/agent/teacher-agent.ts:39-45]()

The composition mechanism delegates to `effectivePromptSegments()` in the store module, supporting per-segment user overrides (`promptSwitches`) defined in the settings record [src/agent/teacher-agent.ts:56-78]().

```mermaid
graph TD
    SS["effectivePromptSegments()"] -->|Read Sources| SF["shared/ Base & Fragments"]
    SS -->|Read Kind| AF["AgentKind: prober/teacher/practice"]
    SF --> CI["composeInstructions()"]
    AF --> CI
    CI -->|Join with ---| Model["LLM System Prompt"]
```
*Figure 2: Pipeline from segment discovery to composed instructions via `composeInstructions()`.*

Sources: `[src/agent/teacher-agent.ts:39-84]()`

---

## 3. Phase Derivation & State Transitions

Session progression flows through three distinct phases: `probe`, `plan`, and `teach` [src/core/phases.ts:39-40](). Phase derivation is strictly event-driven rather than occupancy-based, evaluated via pure folds (`phaseAt3` and `phaseTimeline`) over transcript message parts [src/core/phases.ts:63-154]().

- **probe**: Active until the prober's `probe_done` tool call reaches `output-available` state with a successful result [src/core/phases.ts:79-88]().
- **plan**: Active after `probe_done` concludes, until teaching begins [src/core/phases.ts:89-97]().
- **teach**: Triggered by the first quiz or explain tool call carrying a non-empty `nodeId` (`tool-quiz` or `tool-explain`) [src/core/phases.ts:89-97]().

```mermaid
graph TD
    M["PhaseMessage[]"] -->|phaseAt3()| P3["Phase3: probe"]
    P3 -->|"tool-probe_done output-available"| P2["Phase3: plan"]
    P2 -->|"tool-quiz / tool-explain with nodeId"| P1["Phase3: teach"]
```
*Figure 3: Event-driven phase transitions via `phaseAt3()`.*

Sources: `[src/core/phases.ts:39-100]()`

---

## 4. Planning Doctrine & Narration Guard

### Planning & Probing Doctrine
The prober establishes a concrete goal using `ask_user_question` and maps existing understanding via binary-search quizzing [src/agent/prompts/prober/10-probe-doctrine.md:1-20](). It concludes via `probe_done`, authoring a structured assessment payload [src/agent/tools/probe.ts:51-65](). 

The teacher plans the minimal dependency tree using `plan_init` with Mermaid `graph TD` syntax from unconditional foundational truths to the learner's goal [src/agent/prompts/teacher/10-planning.md:15-26](). Every quizzing call during teaching requires both a `nodeId` and a `type` (`predict` or `check`) to update the live position on the plan map [src/agent/prompts/teacher/10-planning.md:33-34]().

### Narration Guard
For Claude models acting as teachers, the **Narration Guard** (`makeNarrationGuard`) intercepts tool calls to prevent internal reasoning or narration blocks from bypassing learner-facing output [src/agent/narration-guard.ts:19-61](). If a question tool (`quiz`, `explain`, etc.) is invoked without prior successful execution of `send_to_user`, the guard blocks the tool call and prompts the agent to deliver its prose explicitly [src/agent/narration-guard.ts:42-61]().

```mermaid
graph TD
    subgraph "Natural Language & Model Space"
        AM["AssistantMessage"] -->|"has narration block"| NC["isNarrationBlock()"]
        NC -->|"lacks delivered prose"| QG["questionLacksDeliveredProse()"]
    end
    subgraph "Code Entity Seam"
        QG -->|beforeToolCall| MG["makeNarrationGuard()"]
        MG -->|Blocked| RE["NARRATION_BLOCK_REASON"]
        MG -->|Passed via send_to_user| OK["afterToolCall credits delivered"]
    end
```
*Figure 4: Bridge from model narration detection to `makeNarrationGuard()` enforcement.*

Sources: `[src/agent/prompts/teacher/10-planning.md:1-44](), [src/agent/narration-guard.ts:19-62](), [src/agent/tools/send-to-user.ts:9-48]()`

---

# Page: Practice Agents

# Practice Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/prompts/practice/00-base.md](src/agent/prompts/practice/00-base.md)
- [src/agent/prompts/practice/10-doctrine.md](src/agent/prompts/practice/10-doctrine.md)
- [src/agent/tools/heal.ts](src/agent/tools/heal.ts)
- [src/agent/tools/practice.ts](src/agent/tools/practice.ts)
- [src/core/argument-heal.ts](src/core/argument-heal.ts)
- [src/core/chains.ts](src/core/chains.ts)
- [src/core/value-debris.ts](src/core/value-debris.ts)
- [tests/practice-agents.test.ts](tests/practice-agents.test.ts)
- [tests/practice-flow.test.ts](tests/practice-flow.test.ts)
- [tests/practice-heal.test.ts](tests/practice-heal.test.ts)

</details>



## Purpose and Scope

Practice agents manage interactive practice sessions where learners retrieve, run, and check held knowledge propositions [src/agent/prompts/practice/00-base.md:3](). Unlike teaching agents that focus on direct instruction, practice agents operate under strict tool gating laws, pose-conclude workflows, independent prompt hierarchies, and robust argument healing mechanisms designed to handle weak-model generation wobbles [tests/practice-agents.test.ts:1-8](), [src/agent/tools/practice.ts:1-15](), [tests/practice-heal.test.ts:1-15]().

---

## 1. Practice Tool Gating and Architecture

The practice agent's active registry consists exclusively of two core tools: `problem` (to pose a challenge) and `conclude` (to resolve the active challenge), alongside optional auxiliary tools for graph reading and job execution [src/agent/tools/practice.ts:1-47](). 

The fundamental rule governing these tools is the **practice tool gating law**:
1. An agent cannot pose a new problem while a problem is currently active [tests/practice-agents.test.ts:101-106]().
2. An agent cannot conclude a problem when no problem is active [tests/practice-agents.test.ts:109-115]().

The state is evaluated via `activeProblemOf` which checks the latest message transcript [src/agent/tools/practice.ts:26-28](), [src/agent/tools/practice.ts:65-68]().

Diagram: Practice Tool Gate Execution Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LearnerInput"] --> B["PracticeAgentLoop"]
    end
    subgraph "CodeEntitySpace"
        B --> C["createPracticeGate(ctx: PracticeToolContext)"]
        C --> D["activeProblemOf(record.messages)"]
        D --> E{"problemActive?"}
        E -->|False| F["problemTool(...)"]
        E -->|True| G["concludeTool(...)"]
        F --> H["problemResult / Terminate Turn"]
        G --> H2["concludeResult / Continue Turn"]
    end
```
Sources: [src/agent/tools/practice.ts:33-68](), [tests/practice-agents.test.ts:93-138]()

### Turn-Scoped Gate State (`PracticeGate`)
To prevent the "BKT incident" where mid-turn interactions (such as concluding a problem and immediately posing a new one within the same turn) fail due to frozen store ledgers, the gate maintains an intra-turn truth closure initialized once per request from the record via `createPracticeGate` [src/agent/tools/practice.ts:49-68]().

---

## 2. Practice Tools Implementation & Data Flow

The module `src/agent/tools/practice.ts` defines the schemas and execution handlers for practice tools [src/agent/tools/practice.ts:1-249]().

### `problem` Tool
- **Input Object (`problemInputObject`)**: Requires a self-contained markdown/LaTeX `statement`, a demand `mode` (`recall`, `discrimination`, or `composition`), an optional target proposition array, and a private `modelSolution` [src/agent/tools/practice.ts:72-93]().
- **Execution & Termination**: Posing a problem terminates the current turn (`terminate: true`) so the learner can engage with the thinking field [src/agent/tools/practice.ts:97-109](), [tests/practice-flow.test.ts:135-144]().
- **Target Normalization**: Proposition targets are normalized from names to canonical IDs using `resolveTargetId` at the `prepareArguments` seam [src/agent/tools/practice.ts:111-135](), [src/core/chains.ts:70-82]().

### `conclude` Tool
- **Input Object (`concludeInputObject`)**: Records the outcome (`solved`, `missed`, `dismissed`), verdict string, diagnostics (`rung`, `missClass`), and whether a `retest` is required [tests/practice-flow.test.ts:52-58]().
- **Continuation**: Concluding a problem does *not* terminate the turn; the model is allowed to deliver its closing read and reveal the committed model solution in the same response stream [tests/practice-flow.test.ts:140-144]().

Diagram: Practice Tool Argument Healing and Gated Execution
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        I["problemTool(gate)"] -->|prepareArguments| J["healEncodedArguments(...)"]
        J --> K["resolveTargetId(...)"]
        K --> L["Execute: check gate.problemActive"]
        L -->|Active=true| M["invalidInputResult()"]
        L -->|Active=false| N["problemResult() + Terminate"]
        
        O["concludeTool(gate)"] -->|Execute| P["check gate.problemActive"]
        P -->|Active=false| Q["invalidInputResult()"]
        P -->|Active=true| R["concludeResult() + Continue Turn"]
    end
```
Sources: [src/agent/tools/practice.ts:97-150](), [src/core/chains.ts:70-82]()

---

## 3. Argument Healing & Weak-Model Seam

Weak models (such as GLM via OpenRouter) frequently emit malformed JSON arguments, such as double-encoded string literals (`"recall"`) or stringified arrays [tests/practice-heal.test.ts:1-15](). LearnHarness addresses this via the universal argument healing layer [src/agent/tools/heal.ts:1-23]().

### Core Healing Functions
- `healEncodedArguments`: Inspects property schemas, parses JSON-encoded scalar literals, booleans, numbers, nulls, and arrays before TypeBox validation [src/core/argument-heal.ts:58-96]().
- `withArgumentHeal`: Wraps individual `AgentTool` instances to apply the healing function at `prepareArguments` [src/agent/tools/heal.ts:34-40]().
- `healToolRecord`: Applies the argument healing wrapper uniformly across an entire tool dictionary [src/agent/tools/heal.ts:46-48]().
- `stripModelValueDebris`: Strips copy-syntax debris (surrounding quotes, backticks, colons) from membership values at validation boundaries [src/core/value-debris.ts:1-26]().

Sources: [src/core/argument-heal.ts:1-96](), [src/agent/tools/heal.ts:1-48](), [src/core/value-debris.ts:1-26]()

---

## 4. Doctrine & Prompt Composition

Practice agents do not rely on standard teacher prompt fragments; instead, they compose instructions specifically from the practice prompt directory [tests/practice-agents.test.ts:1-8]().

- `src/agent/prompts/practice/00-base.md`: Establishes the agent register, material arrival pathways (picked propositions vs. free-form topics), strict tool mechanics, and pause law protocols [src/agent/prompts/practice/00-base.md:1-33]().
- `src/agent/prompts/practice/10-doctrine.md`: Details the theoretical framework of practice sessions, including the inactivity constraint, the three demand modes (`recall`, `discrimination`, `composition`), difficulty calibration, and stream pacing [src/agent/prompts/practice/10-doctrine.md:1-66]().

Sources: [src/agent/prompts/practice/00-base.md:1-33](), [src/agent/prompts/practice/10-doctrine.md:1-66]()

---

## 5. End-to-End Integration Flows

The end-to-end lifecycle of a practice session is verified via integration test suites [tests/practice-flow.test.ts:1-161]().

1. **Opening Turn**: Learner sends initial prompt; practice agent executes a `problem` call, returning a persisted result and terminating the turn [tests/practice-flow.test.ts:135-155]().
2. **Thinking Submission**: Learner submits thinking trace (`{ type: "thinking", ... }`). The agent processes the input containing the prefix `"Your thinking:"` [tests/practice-flow.test.ts:157-161]().
3. **Conclusion & Reveal**: The agent calls `conclude` and supplies textual feedback/reveal within the continuing turn [tests/practice-flow.test.ts:140-144]().

Sources: [tests/practice-flow.test.ts:135-161]()

---

# Page: Tool Suite

# Tool Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/tool-execute.ts](src/agent/tool-execute.ts)
- [src/agent/tools.ts](src/agent/tools.ts)
- [src/agent/tools/file-access.ts](src/agent/tools/file-access.ts)
- [src/agent/tools/find.ts](src/agent/tools/find.ts)
- [src/agent/tools/fs-shared.ts](src/agent/tools/fs-shared.ts)
- [src/agent/tools/graph.ts](src/agent/tools/graph.ts)
- [src/agent/tools/grep.ts](src/agent/tools/grep.ts)
- [src/agent/tools/ls.ts](src/agent/tools/ls.ts)
- [src/agent/tools/read.ts](src/agent/tools/read.ts)
- [src/agent/tools/web.ts](src/agent/tools/web.ts)
- [src/core/auth-keys.ts](src/core/auth-keys.ts)
- [src/core/prompt-segments.ts](src/core/prompt-segments.ts)
- [src/core/proposition-candidates.ts](src/core/proposition-candidates.ts)
- [src/core/question-core.ts](src/core/question-core.ts)
- [src/core/search.ts](src/core/search.ts)
- [src/server/file-access.ts](src/server/file-access.ts)
- [src/server/search.ts](src/server/search.ts)
- [tests/auth-keys.test.ts](tests/auth-keys.test.ts)
- [tests/file-access.test.ts](tests/file-access.test.ts)
- [tests/fs-tools.test.ts](tests/fs-tools.test.ts)
- [tests/graph-tools.test.ts](tests/graph-tools.test.ts)
- [tests/proposition-candidates.test.ts](tests/proposition-candidates.test.ts)
- [tests/question-core.test.ts](tests/question-core.test.ts)
- [tests/question-tools.test.ts](tests/question-tools.test.ts)
- [tests/search.test.ts](tests/search.test.ts)
- [tests/server-keys.test.ts](tests/server-keys.test.ts)
- [tests/source-access.test.ts](tests/source-access.test.ts)
- [tests/tool-abort.test.ts](tests/tool-abort.test.ts)

</details>



## Purpose and Scope
The Tool Suite subsystem provides the execution machinery, security guards, and domain-specific tools used by the teacher, prober, and extraction auditor agents in LearnHarness. Built natively on `@earendil-works/pi-agent-core` [src/agent/tools.ts:1-2](), the suite bridges natural language agent turns to deterministic system primitives, including client-answered question flows, author-once plan compilation, graph inspections, and filesystem/web/subagent dispatches.

Sources: `src/agent/tools.ts:1-30`, `src/agent/tool-execute.ts:1-35`

---

## 1. Tool-Execute Dispatch & Safety Guard
All server-side tools wrap their execution logic in `serverExecute` defined in `src/agent/tool-execute.ts`. This utility coordinates timeout guards, error formatting, and result mappings.

### Key Functions and Data Flow
- `runWithAbortGuard`: Races tool execution against a combined system timeout (`TOOL_TIMEOUT_MS = 30_000` ms) and parent `AbortSignal` inputs, enforcing cooperative shutdowns with a grace period (`TOOL_ABORT_GRACE_MS = 250` ms) [src/agent/tool-execute.ts:46-97]().
- `invalidInputResult`: Returns structured error results (`isError: true`) containing validation problem lists so models can perform self-correction without crashing execution runs [src/agent/tool-execute.ts:117-131]().
- `toToolResult`: Maps raw tool outputs (strings, JSON objects, or image results) into native Pi content parts (`TextContent | ImageContent`) [src/agent/tool-execute.ts:142-160]().

Diagram: Tool Execution Dispatch & Abort Cascade (Natural Language Space to Code Entity Space)
```mermaid
graph TD
  A["ModelToolCall"] -->|calls| B["serverExecute"]
  B -->|races against| C["runWithAbortGuard"]
  C -->|Timeout or Abort| D["AbortError / Timeout Error"]
  C -->|Successful Execution| E["toToolResult / invalidInputResult"]
  E -->|String / JSON / Image| F["AgentToolResult"]
```
Sources: `src/agent/tool-execute.ts:35-161`, `tests/tool-abort.test.ts:30-88`

---

## 2. Question Tools
Question tools (`quiz`, `ask_user_question`) are client-answered interaction gateways [src/agent/tools.ts:40-51](). They operate under a sequential execution mode to ensure conversation turns do not flip subjects concurrently [src/agent/tools.ts:49-51]().

### Implementation & Validation
- **GLM Wobble Guard**: `prepareQuestionArguments` pre-processes raw model arguments, automatically parsing JSON-encoded `options` strings back into arrays before schema validation runs [src/agent/tools.ts:59-78]().
- **Authoring-Level Refinements**: `quizInputProblems` and `askOptionProblems` enforce cross-field invariants (e.g., distinct option values, resolvable `correctAnswer` mappings matching exact option keys) that TypeBox schemas alone cannot express [src/core/question-core.ts:74-142]().
- **Termination Semantics**: Question tool execution returns `questionResult()` with `terminate: true`, signaling the turn engine to pause and await learner input in the UI dock [src/agent/tools.ts:91-95](), [tests/question-core.test.ts:41-76]().

Diagram: Question Authoring and Grading Pipeline
```mermaid
graph TD
  A["TeacherModelCall"] -->|emits args| B["prepareQuestionArguments"]
  B -->|TypeBox Validation| C["quizInputSchema"]
  C -->|Execute Seam| D["quizInputProblems"]
  D -->|Pass| E["questionResult (terminate:true)"]
  D -->|Fail| F["invalidInputResult"]
  E -->|Client Renders| G["LearnerDock"]
  G -->|addToolOutput| H["GradedVerdict"]
```
Sources: `src/agent/tools.ts:32-95`, `src/core/question-core.ts:57-142`, `tests/question-core.test.ts:41-76`

---

## 3. Plan Tools
The plan subsystem centers on the `plan_init` tool, enforcing an author-once protocol where the teacher supplies a complete Mermaid dependency graph [src/agent/tools.ts:54-55](), [src/agent/tools/plan.ts:24-51]().

### Implementation & Data Flow
- **Mermaid Parsing**: `parseMermaidPlan` decodes `graph TD` mermaid strings into structured nodes and edges [src/agent/tools/plan.ts:79-80]().
- **Tree Verification**: `createTree` validates structure (preventing duplicate IDs, missing edge endpoints, self-loops, and cycles), raising structural errors on violations [src/agent/tools/plan.ts:14-108]().
- **Context Diet**: Successful executions persist the tree to the chat store and return a slim agent-facing content payload (`nodeIds` plus a binding reminder) while placing the full tree details inside the execution result for UI consumers [src/agent/tools/plan.ts:86-102]().

Sources: `src/agent/tools/plan.ts:14-108`, `tests/question-tools.test.ts:92-171`

---

## 4. Graph Tools
Graph tools provide the prober and extraction auditor with on-demand inspection capabilities into the persistent knowledge graph [src/agent/tools.ts:21](), [src/agent/tools/graph.ts:1-24]().

### Prober vs. Auditor Toolsets
- **Prober Tools (`list_sessions`, `list_propositions`)**: Exposes birth-session indices and covered proposition names. Enforces strict privacy rules: statement text and session prose never reach the prober model [src/agent/tools/graph.ts:41-79]().
- **Auditor Tools**: Used during knowledge graph extraction runs to support identity resolution and coverage auditing [src/agent/tools/graph.ts:112-140]().

Sources: `src/agent/tools/graph.ts:1-140`, `tests/graph-tools.test.ts:1-174`

---

## 5. Filesystem, Web, & Subagent Tools
The tool suite embeds pure-Node filesystem primitives (`ls`, `find`, `grep`, `read`) and background job dispatches [src/agent/tools.ts:22-26](), [src/agent/tools/fs-shared.ts:8-28]().

### Core File, Web, and Job Tools
- **Filesystem Tools (`ls`, `find`, `grep`, `read`)**: Secure Node.js wrappers targeting the learner's home directory or designated workspaces with built-in path sanitization, case-insensitive exclusion lists, binary detection via NUL sniffing, and abort signal listeners [src/agent/tools/fs-shared.ts:30-115](), [src/agent/tools/grep.ts:20-55](), [src/agent/tools/find.ts:9-24]().
- **Web Tools (`web_search`, `web_fetch`)**: Server-side web tools supporting Tavily, Brave, Exa, Firecrawl, and Ollama search providers, combined with Readability/Turndown HTML-to-markdown extraction and Jina Reader fallbacks [src/agent/tools/web.ts:1-31]().
- **Job Tools (`jobTools`)**: Dispatches background subagent workflows (research, PDF reading, visual graph rendering, and demo building) managed via the job store and wake pipeline [src/agent/tools/jobs.ts:1]().

Diagram: Filesystem and Search Tool Execution
```mermaid
graph TD
  A["AgentToolCall"] -->|invokes| B["grepTool / findTool"]
  B -->|evaluates policy| C["resolvePolicy"]
  C -->|walks files safely| D["walkFiles"]
  D -->|checks sensitivity| E["isSensitivePath"]
  E -->|filters & truncates| F["serverExecute / capOutput"]
  F -->|returns result| G["AgentToolResult"]
```
Sources: `src/agent/tools/fs-shared.ts:1-369`, `src/agent/tools/grep.ts:1-173`, `src/agent/tools/find.ts:1-65`, `src/agent/tools/web.ts:1-155`, `tests/fs-tools.test.ts:14-54`, `tests/source-access.test.ts:83-120`

---

# Page: Subagents (Research, PDF, Visuals, Demos)

# Subagents (Research, PDF, Visuals, Demos)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/graph/import/route.ts](app/api/graph/import/route.ts)
- [electron/browser-service-readiness.cjs](electron/browser-service-readiness.cjs)
- [lib/notes-import-limits.ts](lib/notes-import-limits.ts)
- [scripts/smoke-demo-runtime.mjs](scripts/smoke-demo-runtime.mjs)
- [src/agent/subagents/demo-builder.ts](src/agent/subagents/demo-builder.ts)
- [src/agent/subagents/pdf-markdown.ts](src/agent/subagents/pdf-markdown.ts)
- [src/agent/subagents/pdf-ops.ts](src/agent/subagents/pdf-ops.ts)
- [src/agent/subagents/pdf-reader.ts](src/agent/subagents/pdf-reader.ts)
- [src/agent/subagents/researcher.ts](src/agent/subagents/researcher.ts)
- [src/agent/subagents/runner.ts](src/agent/subagents/runner.ts)
- [src/agent/subagents/visual-maker.ts](src/agent/subagents/visual-maker.ts)
- [src/agent/tools/jobs.ts](src/agent/tools/jobs.ts)
- [src/core/contracts.ts](src/core/contracts.ts)
- [src/server/turn-service.ts](src/server/turn-service.ts)
- [tests/browser-service-lifetime.test.ts](tests/browser-service-lifetime.test.ts)
- [tests/browser-service-readiness.test.ts](tests/browser-service-readiness.test.ts)
- [tests/demo-runtime-payload.test.ts](tests/demo-runtime-payload.test.ts)
- [tests/helpers/tiny-pdf.ts](tests/helpers/tiny-pdf.ts)
- [tests/notes-import-route.test.ts](tests/notes-import-route.test.ts)
- [tests/pdf-markdown.test.ts](tests/pdf-markdown.test.ts)
- [tests/pdf-ops.test.ts](tests/pdf-ops.test.ts)
- [tests/pdf-reader.test.ts](tests/pdf-reader.test.ts)
- [tests/provider-neutral-agents.test.ts](tests/provider-neutral-agents.test.ts)

</details>



## Purpose and Scope

This page details the implementation of LearnHarness's specialized subagent subsystem. Subagents operate in isolated execution contexts (separate from the primary teacher and prober agent loops) to handle resource-intensive, specialized tasks such as web research, deep document analysis, SVG visual composition, and interactive HTML demo authoring. By isolating these domains, raw search/fetch churn, compilation loops, and visual verification steps never pollute the primary lesson transcript window.

Sources:
- `src/agent/subagents/runner.ts:33-50`
- `src/agent/subagents/researcher.ts:9-17`

---

## 1. Subagent Runner & Background Infrastructure

Background subagent execution is orchestrated by `createJobRunner` defined in `src/agent/subagents/runner.ts`. When a teacher agent dispatches a background job via tool execution (`src/agent/tools/jobs.ts:83-94`), the job runner spawns the appropriate subagent asynchronously, records step usage, manages real-kill abort controllers, and delivers the final result back to the server-side wake pipeline via a steer message.

The shared foundation for execution is `runSubagent` (`src/agent/subagents/pi-run.ts:62-153`), which wraps `@earendil-works/pi-agent-core`'s `Agent` class to run single-turn or multi-turn loops with configurable turns, cancellation signals, and usage taps.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["TeacherToolDispatch"] --> B["BackgroundJobSpawn"]
  end
  subgraph "CodeEntitySpace"
    B --> C["createJobRunner (src/agent/subagents/runner.ts:129)"]
    C --> D["runJob (src/agent/subagents/runner.ts:103)"]
    D --> E["runSubagent (src/agent/subagents/pi-run.ts:62)"]
    E --> F["PiEngine (src/agent/models.ts)"]
  end
```
Sources:
- `src/agent/subagents/runner.ts:33-103`
- `src/agent/tools/jobs.ts:83-94`

---

## 2. Researcher Agent & Web Tools

The researcher sub-agent (`src/agent/subagents/researcher.ts:93-108`) provides focused web research capabilities to the teacher. It operates with a dedicated system prompt and a specialized toolset (`src/agent/tools/web.ts:138-195`) containing `web_search` and `web_fetch`.

- **`web_search`**: Delegates to the injected `SearchProvider` (`src/core/search.ts`) resolved fresh per job. If no search engine is configured, it returns an explicit unavailability string rather than crashing (`src/agent/tools/web.ts:146-153`).
- **`web_fetch`**: Fetches HTML/text content from URLs using native `fetch` with an automated fallback to Jina Reader (`fetchViaJina`, `src/agent/tools/web.ts:55-72`) for JavaScript-rendered pages, parsing readability and converting output via `TurndownService` (`src/agent/tools/web.ts:47`).

Sources:
- `src/agent/subagents/researcher.ts:19-108`
- `src/agent/tools/web.ts:39-155`

---

## 3. PDF Reader Subagent & PDF Markdown Converter

The PDF reading subagent (`src/agent/subagents/pdf-reader.ts:12-24`) processes learner-provided PDF documents on the teacher's behalf. It uses a hand-rolled execution loop combined with a triage-first doctrine:
1. **`pdf_info`**: Retrieves metadata and per-page metrics (page count, text length, image count, math density) via `pdfInfo` (`src/agent/subagents/pdf-ops.ts:115-144`).
2. **Document Size Strategy**: Short PDFs (`≤ 10` pages) undergo full extraction; medium PDFs (`11-40` pages) target flagged pages; long PDFs (`> 40` pages) require keyword/regex search (`pdf_search`) prior to extraction or rendering (`src/agent/subagents/pdf-reader.ts:36-45`).
3. **`pdf_render`**: Rasterizes specific pages to PNG buffers to allow the model to read complex mathematical equations or diagrams visually (`src/agent/subagents/pdf-reader.ts:102-111`).

Underpinning the text extraction is `documentToMarkdown` (`src/agent/subagents/pdf-markdown.ts`), a rule-based PDF-to-Markdown converter (`src/agent/subagents/pdf-markdown.ts:3-8`) that transforms `pdfjs-dist` text positions and font sizes into headings, paragraphs, and list items while handling hyphen breaks and column splitting.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["TeacherPDFQuery"] --> B["PdfReaderLoop"]
  end
  subgraph "CodeEntitySpace"
    B --> C["pdfInfo (src/agent/subagents/pdf-ops.ts:115)"]
    B --> D["pdfExtractText (src/agent/subagents/pdf-ops.ts:145)"]
    B --> E["pdfSearch (src/agent/subagents/pdf-ops.ts:175)"]
    B --> F["documentToMarkdown (src/agent/subagents/pdf-markdown.ts)"]
  end
```

Sources:
- `src/agent/subagents/pdf-reader.ts:12-123`
- `src/agent/subagents/pdf-ops.ts:1-144`
- `src/agent/subagents/pdf-markdown.ts:3-58`

---

## 4. Visual Maker & Demo Builder

### Visual Maker
The visual maker sub-agent (`src/agent/subagents/visual-maker.ts:54-94`) authors precise SVGs from briefs. Because visual verification requires feeding rendered PNG images back into the model context after each iteration, it runs a hand-rolled loop utilizing `generateText` instead of standard tool execution wrappers (`src/agent/subagents/visual-maker.ts:22-31`). Its tools (`src/agent/subagents/visual-maker.ts:80-86`) include `write_svg`, `edit_svg`, and `render_svg`.

### Demo Builder
The demo builder sub-agent (`src/agent/subagents/demo-builder.ts:49-76`) writes self-contained, single-file HTML/JS interactive teaching instruments. It enforces the house rule: *never deliver untested*. Tools `write_demo` and `run_demo` (`src/agent/subagents/demo-builder.ts:104-146`) execute the code inside a headless browser service to capture console errors, page exceptions, and failed requests.

Sources:
- `src/agent/subagents/visual-maker.ts:33-123`
- `src/agent/subagents/demo-builder.ts:28-146`

---

## 5. Headless Browser Service & Verification Layer

Headless verification for demos, SVGs, and PDFs is unified through the `HeadlessApi` interface defined in `src/agent/subagents/headless.ts:59-70`.

```mermaid
graph TD
  subgraph "VerificationRequestSpace"
    A["runVisualMaker"] --> B["HeadlessApi.renderSvg"]
    C["runDemoBuilder"] --> D["HeadlessApi.runDemo"]
    E["runPdfReaderAgent"] --> F["HeadlessApi.renderPdfPages"]
  end
  subgraph "CodeEntitySpace"
    B --> G["resvg / browser fallback (src/agent/subagents/headless.ts:67)"]
    D --> H["puppeteer-core CDP / Chrome (src/agent/subagents/headless.ts:65)"]
    F --> I["pdfjs + Skia (src/agent/subagents/headless.ts:69)"]
  end
```

- **Browser Service (`connectBrowserService`)**: Spawns an internal Electron browser service instance with a Chrome DevTools Protocol (CDP) port for executing demo interactions safely (`src/agent/subagents/headless.ts:160-170`).
- **Chrome Fallback (`resolveChromeExecutablePath`)**: Scans environment variables (`CHROME_PATH`) and platform-specific standard installation directories if the built-in helper fails to start (`src/agent/subagents/headless.ts:96-108`).
- **Test Seam (`headlessOverride`)**: Allows unit test suites to inject mock implementations of `HeadlessApi`, eliminating network and browser dependencies during tests (`src/agent/subagents/headless.ts:72-77`).

Sources:
- `src/agent/subagents/headless.ts:1-170`

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/settings/prompts/[...segment]/route.ts](app/api/settings/prompts/[...segment]/route.ts)
- [app/api/settings/prompts/route.ts](app/api/settings/prompts/route.ts)
- [src/agent/prompt-segments.ts](src/agent/prompt-segments.ts)
- [src/agent/prompts/README.md](src/agent/prompts/README.md)
- [src/agent/prompts/prober/10-probe-doctrine.md](src/agent/prompts/prober/10-probe-doctrine.md)
- [src/agent/prompts/shared/20-question-tools.md](src/agent/prompts/shared/20-question-tools.md)
- [src/agent/prompts/shared/25-confidence.md](src/agent/prompts/shared/25-confidence.md)
- [src/agent/prompts/shared/40-formatting.md](src/agent/prompts/shared/40-formatting.md)
- [src/agent/prompts/teacher/05-method.md](src/agent/prompts/teacher/05-method.md)
- [src/agent/prompts/teacher/20-teaching.md](src/agent/prompts/teacher/20-teaching.md)
- [src/agent/prompts/teacher/30-question-principles.md](src/agent/prompts/teacher/30-question-principles.md)
- [src/agent/prompts/teacher/40-jobs.md](src/agent/prompts/teacher/40-jobs.md)
- [src/agent/system-prompt.md](src/agent/system-prompt.md)
- [tests/model-catalog-setup.test.tsx](tests/model-catalog-setup.test.tsx)
- [tests/prompt-overrides.test.ts](tests/prompt-overrides.test.ts)
- [tests/render-abort-turn-dialog.test.tsx](tests/render-abort-turn-dialog.test.tsx)

</details>



## Purpose and Scope

The prompt system governs how agent instructions are structured, discovered, composed, and overridden at runtime across LearnHarness agents (`teacher`, `prober`, and `practice`). It replaces monolithic system prompts with a layered, modular architecture built from markdown fragments. This page details the prompt hierarchy, segment composition mechanics, shared/agent-specific layers, API endpoints, and the user override store.

---

## 1. Prompt Hierarchy & Markdown Layers

LearnHarness organizes system instructions into modular markdown files located in `src/agent/prompts/`. The composition engine assembles these fragments into a unified system prompt when an agent is initialized.

The hierarchy consists of distinct layers:
1. **The Shared Base**: Every agent (except practice, which uses a specialized base) starts with `src/agent/system-prompt.md`, defining the high-level philosophy, learning objectives, and core agent identity [src/agent/system-prompt.md:1-11](), [src/agent/prompts/README.md:1-5]().
2. **Agent-Specific Numeric Fragments**: Files inside agent-specific subdirectories (`teacher/`, `prober/`, `practice/`) prefixed with numeric sorting keys (e.g., `20-teaching.md`, `10-probe-doctrine.md`) [src/agent/prompt-segments.ts:77-83](), [src/agent/prompts/README.md:1-6](). These define agent-specific workflows, phase rules, and methodologies.
3. **Shared Appendix Fragments**: Files inside `src/agent/prompts/shared/` (such as `20-question-tools.md`, `40-formatting.md`, `15-accuracy.md`, and `16-mental-model.md`) that append cross-agent mechanics like tool usage, LaTeX formatting [src/agent/prompts/shared/40-formatting.md:1-7](), confidence evaluation [src/agent/prompts/shared/25-confidence.md:1-11](), and mental-model tracking to the end of the prompt sequence [src/agent/prompt-segments.ts:84-95](), [src/agent/prompts/README.md:1-7](). 
   - Note: The `practice` agent uses a curated allowlist (`PRACTICE_SHARED_FRAGMENTS`: `10-voice.md`, `15-accuracy.md`, `16-mental-model.md`, and `40-formatting.md`) rather than composing all shared fragments [src/agent/prompt-segments.ts:43-43]().

Sources: [src/agent/system-prompt.md:1-11](), [src/agent/prompt-segments.ts:43-95](), [src/agent/prompts/README.md:1-7]()

---

## 2. Segment Composition & Discovery API

Prompt discovery and composition are centralized in `src/agent/prompt-segments.ts`. The module provides deterministic scanning of source fragments and runtime resolution of user overrides.

### Key Functions
- `listSourceSegments(agent: PromptAgent)`: Scans the filesystem for a given agent (`teacher`, `prober`, or `practice`), collecting the shared base, sorted numeric fragments from the agent's subdirectory, and applicable shared appendix fragments [src/agent/prompt-segments.ts:67-97]().
- `effectivePromptSegments(agent, switches)`: Returns an array of `PromptSegmentInfo` objects containing the source text, override text, and effective status determined by the user settings switch map [src/agent/prompt-segments.ts:105-125]().
- `readPromptOverride(segmentPath)`: Safely reads an override file from the designated override directory [src/agent/prompt-segments.ts:53-60]().

Sources: [src/agent/prompt-segments.ts:53-125]()

---

## 3. User Overrides & Path Discipline

Users can customize individual prompt segments through the settings interface. Overrides are stored in a mirror directory structure defined by `config.PROMPTS_OVERRIDE_DIR`.

### Architecture & Safety Rules
- **Mirror Layout**: Override files mirror the source tree topology (e.g., `teacher/20-teaching.md`, `shared/40-formatting.md`) [src/agent/prompt-segments.ts:23-27](), [tests/prompt-overrides.test.ts:106-130]().
- **Switch-Based Activation**: File existence alone does not activate an override. Activation requires both the override file to exist *and* its corresponding boolean entry in the settings record's prompt switch map to be enabled [src/agent/prompt-segments.ts:120-122](), [src/agent/prompts/README.md:29-31](). This allows users to toggle between source defaults and custom overrides for A/B comparison [src/agent/prompt-segments.ts:25-27]().
- **Traversal Protection**: `isValidSegmentPath` validates segment paths to prevent directory traversal attacks, rejecting absolute paths, backslashes, and parent directory tokens [tests/prompt-overrides.test.ts:105-128]().

Sources: [src/agent/prompt-segments.ts:23-28](), [tests/prompt-overrides.test.ts:105-128]()

---

## 4. HTTP API Routes for Prompts

Prompt segments and their effective evaluation states are exposed via Next.js API routes under `app/api/settings/prompts/route.ts` and `app/api/settings/prompts/[...segment]/route.ts`.

- `GET /api/settings/prompts`: Reads the current settings record's `agent.prompts` switch map and evaluates effective prompt segments for `prober`, `teacher`, and `practice` agents [app/api/settings/prompts/route.ts:19-30]().
- Mutating override texts and switch states is handled via PUT/DELETE operations on segment routes and settings routes [tests/prompt-overrides.test.ts:45-48]().

Sources: [app/api/settings/prompts/route.ts:1-30](), [tests/prompt-overrides.test.ts:45-48]()

---

## 5. Architecture Bridges (Natural Language Space to Code Entity Space)

The following diagrams bridge the natural-language prompt doctrine to the underlying TypeScript code entities and modules responsible for processing them.

### Diagram: Prompt Doctrine to Composition Engine
```mermaid
graph TD
    SystemPromptBase["SystemPromptBase"] -->|"src/agent/system-prompt.md"| listSourceSegments["listSourceSegments"]
    AgentNumericFragments["AgentNumericFragments"] -->|"src/agent/prompts/teacher/*.md"| listSourceSegments
    SharedAppendix["SharedAppendix"] -->|"src/agent/prompts/shared/*.md"| listSourceSegments
    listSourceSegments -->|"Returns ordered segments"| effectivePromptSegments["effectivePromptSegments"]
    effectivePromptSegments -->|"Applies user switches"| composeInstructions["composeInstructions"]
    
    subgraph "NaturalLanguageSpace"
        SystemPromptBase
        AgentNumericFragments
        SharedAppendix
    end

    subgraph "CodeEntitySpace"
        listSourceSegments
        effectivePromptSegments
        composeInstructions
    end
```
Sources: [src/agent/system-prompt.md:1-11](), [src/agent/prompt-segments.ts:67-125](), [src/agent/prompts/README.md:1-8]()

### Diagram: Override Resolution and Validation Pipeline
```mermaid
graph TD
    ClientOverrideRequest["ClientOverrideRequest"] -->|"HTTP PUT /api/settings"| promptOverridesWriteOverride["promptOverrides.writeOverride"]
    promptOverridesWriteOverride -->|"Mirrored path validation"| isValidSegmentPath["isValidSegmentPath"]
    isValidSegmentPath -->|"Stored on disk under"| PROMPTS_OVERRIDE_DIR["PROMPTS_OVERRIDE_DIR"]
    PROMPTS_OVERRIDE_DIR -->|"Read during prompt build"| readPromptOverride["readPromptOverride"]
    readPromptOverride -->|"Checked against switches map"| effectivePromptSegments["effectivePromptSegments"]

    subgraph "StorageAndNetwork"
        ClientOverrideRequest
        promptOverridesWriteOverride
        PROMPTS_OVERRIDE_DIR
    end

    subgraph "CoreValidationAndResolution"
        isValidSegmentPath
        readPromptOverride
        effectivePromptSegments
    end
```
Sources: [src/agent/prompt-segments.ts:46-60](), [tests/prompt-overrides.test.ts:87-147]()

---

# Page: Models, Keys & Cost

# Models, Keys & Cost

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/keys/[id]/route.ts](app/api/keys/[id]/route.ts)
- [app/api/keys/route.ts](app/api/keys/route.ts)
- [app/api/settings/[section]/route.ts](app/api/settings/[section]/route.ts)
- [app/api/stt/token/route.ts](app/api/stt/token/route.ts)
- [components/model-picker.tsx](components/model-picker.tsx)
- [components/stats-bar.tsx](components/stats-bar.tsx)
- [components/usage-format.ts](components/usage-format.ts)
- [src/agent/models.ts](src/agent/models.ts)
- [src/core/contracts/models.ts](src/core/contracts/models.ts)
- [src/core/cost-summary.ts](src/core/cost-summary.ts)
- [src/server/keys.ts](src/server/keys.ts)
- [src/server/model-catalog.ts](src/server/model-catalog.ts)
- [src/server/stores.ts](src/server/stores.ts)
- [src/store/settings.ts](src/store/settings.ts)
- [tests/cost-summary.test.ts](tests/cost-summary.test.ts)
- [tests/custom-provider-boundaries.test.ts](tests/custom-provider-boundaries.test.ts)
- [tests/helpers/custom-provider-crash.ts](tests/helpers/custom-provider-crash.ts)
- [tests/model-catalog.test.ts](tests/model-catalog.test.ts)
- [tests/render-stats-bar.test.tsx](tests/render-stats-bar.test.tsx)

</details>



## Purpose and Scope

This section covers the mechanics of model cataloging, Bring-Your-Own-Key (BYOK) credential storage, provider resolution, pricing synchronization, and usage/cost accounting. LearnHarness delegates core model interactions to `@earendil-works/pi-ai` while maintaining pure core computation layers for pricing inference, context calculation, and token cost summaries. Nothing stores hardcoded dollar values; costs are inferred at read-time via pure transformation functions against a generated pricing table.

Sources: `[src/server/model-catalog.ts:1-27]`, `[src/core/contracts/models.ts:1-7]`, `[src/core/cost-summary.ts:1-18]()`

---

## 1. Model Catalog & Server DTOs

The model catalog bridges `@earendil-works/pi-ai` static provider catalogs into client-safe Data Transfer Objects (DTOs) consumed by the model picker and settings screens. 

The server catalog function `modelCatalog()` collects models from all keyed providers, projecting raw catalog entries via `toModelDto()` into `ModelCatalogEntry` shapes (`[src/server/model-catalog.ts:123-156]()`, `[src/core/contracts/models.ts:14-27]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelPickerUI"] --> B["GetModelCatalogAPI"]
    end
    subgraph "CodeEntitySpace"
        B --> C["modelCatalog()"]
        C --> D["catalogProviders()"]
        C --> E["toModelDto()"]
        D --> F["AUTH_PROVIDER_KEYS"]
        E --> G["ModelCatalogEntry"]
        C --> H["piModels()"]
    end
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```
Sources: `[src/server/model-catalog.ts:123-156]`, `[src/core/contracts/models.ts:14-27]()`

The catalog response aggregates available models, system defaults (`catalogDefaults`), background roles (`catalogRolePins`), slot tiers (`catalogSlots`), and provider key presence (`catalogProviders`) (`[src/core/contracts/models.ts:56-76]()`).

Sources: `[src/server/model-catalog.ts:1-163]`, `[src/core/contracts/models.ts:1-76]()`

---

## 2. BYOK Key Storage & Auth Resolution

LearnHarness uses a flat map storage strategy for credentials (`config.AUTH_FILE`), where keys are identified directly by their environment-variable names (`[src/core/auth-keys.ts:9-12]()`).

The curated auth key registry (`AUTH_KEYS`) handles utility integrations like Deepgram, Tavily, and Brave Search, while `AUTH_PROVIDER_KEYS` maps `pi-ai` model providers to their corresponding plain key environment variables (`[src/core/auth-keys.ts:32-123]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SettingsKeysUI"] --> B["KeySubmission"]
    end
    subgraph "CodeEntitySpace"
        B --> C["isProviderEnvVar()"]
        C --> D["AUTH_PROVIDER_KEYS"]
        D --> E["keyValue()"]
        E --> F["catalogProviders()"]
        F --> G["KeyPresentStatus"]
    end
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
Sources: `[src/core/auth-keys.ts:32-133]`, `[src/server/model-catalog.ts:123-129]()`

Unset keys do not yield phantom defaults; keyless providers are omitted from picker resolution, enforcing a strict BYOK gate where missing keys result in explicit configuration errors (`[src/agent/models.ts:25-34]()`, `[src/server/model-catalog.ts:134-136]()`). The server's `initAuthEnv()` function populates process environment variables from `authstore` on boot so that agent engines read credentials dynamically without hardcoded bypasses (`[src/server/keys.ts:93-126]()`).

Sources: `[src/server/keys.ts:1-85]`, `[src/core/auth-keys.ts:1-10]`, `[src/server/model-catalog.ts:123-136]()`

---

## 3. Engine Resolution & Thinking Levels

Model engines are instantiated through the process-wide `piModels()` collection, which registers all built-in providers from `@earendil-works/pi-ai` (`[src/agent/models.ts:48-62]()`).

The engine builder `piEngineForSpec()` resolves a `ResolvedModelSpec` (specifying provider, model identifier, and optional thinking level) to an executable `PiEngine` instance containing a bound `streamFn` (`[src/agent/models.ts:96-120]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentTurnExecution"] --> B["ResolveModelSpec"]
    end
    subgraph "CodeEntitySpace"
        B --> C["piEngineForSpec()"]
        C --> D["piModels()"]
        D --> E["getModel()"]
        C --> F["clampThinkingLevel()"]
        C --> G["PiEngine"]
    end
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
Sources: `[src/agent/models.ts:96-120]()`

Unset thinking levels fall back to the first available level defined in `DEFAULT_THINKING_ORDER` that the model supports (`[src/agent/models.ts:83-89]()`). Settings writes are validated against the catalog using `validateModelsSettings()` and clamped on write via `clampModelsLevels()` to prevent out-of-bounds configurations (`[app/api/settings/[section]/route.ts:70-128]()`).

Sources: `[src/agent/models.ts:33-149]`, `[app/api/settings/[section]/route.ts:70-128]()`

---

## 4. Pricing Registry, Stats Bar & Cost Summaries

Dollar amounts are never stored directly in chat records or job ledgers. Instead, usage statistics (`CallUsage`) are captured during turns and extractions, and costs are inferred at read-time via `src/core/prices.ts` (`[src/core/prices.ts:1-17]()`).

The `PRICES` record maps provider-qualified model identifiers (`provider:id`) to input, output, cache read, and cache write costs per 1M tokens (`[src/core/prices.ts:21-43]()`). The `StatsBar` component renders token footprints and costs per conversation turn without performing local pricing calculations, delegating entirely to `sessionCost()` and catalog joins (`[components/stats-bar.tsx:1-40]()`, `[tests/render-stats-bar.test.tsx:50-75]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GraphCostPillView"] --> B["ComputeSummary"]
    end
    subgraph "CodeEntitySpace"
        B --> C["graphCostSummary()"]
        C --> D["stageDollars()"]
        D --> E["callCost()"]
        E --> F["PRICES"]
        C --> G["sumSteps()"]
    end
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
Sources: `[src/core/prices.ts:21-43]`, `[src/core/cost-summary.ts:91-110]()`

Graph extractions utilize `graphCostSummary()` to fold usage across extraction and audit pipeline stages, returning cumulative dollar sums alongside token footprints and unpriced run counters (`[src/core/cost-summary.ts:113-169]()`). Unpriced models explicitly render as absent (`—`) rather than defaulting to zero (`[src/core/prices.ts:11-13]`, `[src/core/cost-summary.ts:11-14]()`).

Sources: `[components/stats-bar.tsx:1-40]`, `[src/core/cost-summary.ts:98-156]`, `[tests/render-stats-bar.test.tsx:50-75]()`

---

# Page: Provider Integrations

# Provider Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/custom-provider/route.ts](app/api/custom-provider/route.ts)
- [components/settings/chatgpt-connection.tsx](components/settings/chatgpt-connection.tsx)
- [components/settings/keys-section.tsx](components/settings/keys-section.tsx)
- [docs/claude-code.md](docs/claude-code.md)
- [docs/compaction-accounting.md](docs/compaction-accounting.md)
- [docs/custom-providers.md](docs/custom-providers.md)
- [electron/chatgpt-ipc.cjs](electron/chatgpt-ipc.cjs)
- [electron/chatgpt.cjs](electron/chatgpt.cjs)
- [src/agent/claude-code/cli-events.ts](src/agent/claude-code/cli-events.ts)
- [src/agent/claude-code/live-processes.ts](src/agent/claude-code/live-processes.ts)
- [src/agent/claude-code/reuse-context.ts](src/agent/claude-code/reuse-context.ts)
- [src/agent/claude-code/stream.ts](src/agent/claude-code/stream.ts)
- [src/agent/claude-code/tool-bridge.ts](src/agent/claude-code/tool-bridge.ts)
- [src/core/contracts/chatgpt.ts](src/core/contracts/chatgpt.ts)
- [src/server/custom-provider.ts](src/server/custom-provider.ts)
- [tests/chatgpt-auth.test.ts](tests/chatgpt-auth.test.ts)
- [tests/chatgpt-connection-ui.test.tsx](tests/chatgpt-connection-ui.test.tsx)
- [tests/chatgpt-ui.test.tsx](tests/chatgpt-ui.test.tsx)
- [tests/claude-code-harness.test.ts](tests/claude-code-harness.test.ts)
- [tests/claude-code-stream.test.ts](tests/claude-code-stream.test.ts)
- [tests/claude-code-tool-bridge.test.ts](tests/claude-code-tool-bridge.test.ts)
- [tests/completion.test.ts](tests/completion.test.ts)
- [tests/completion.ts](tests/completion.ts)
- [tests/custom-endpoint.test.ts](tests/custom-endpoint.test.ts)
- [tests/custom-provider-route.test.ts](tests/custom-provider-route.test.ts)
- [tests/fixtures/claude-code/fake-claude.mjs](tests/fixtures/claude-code/fake-claude.mjs)

</details>



LearnHarness implements a modular provider architecture that extends beyond traditional direct API keys. These non-API-key backends include an external CLI harness for Claude Code (`src/agent/claude-code/stream.ts` [src/agent/claude-code/stream.ts:1-42]()), an Electron-managed ChatGPT subscription bridge (`electron/chatgpt.cjs` [electron/chatgpt.cjs:1-53]()), and custom OpenAI-compatible endpoints (`src/server/custom-provider.ts` [src/server/custom-provider.ts:1-35]()). 

This parent page provides a high-level overview of these integrations. For deep technical details, configuration instructions, and protocol boundaries, refer to the respective child pages:
- [Claude Code Provider](#3.7.1)
- [ChatGPT Subscription & Custom Providers](#3.7.2)

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["External Claude CLI"] -->|Stream JSON| B["Claude Code Harness"]
      C["ChatGPT Subscription"] -->|OAuth / IPC| D["Desktop Electron Bridge"]
      E["Local OpenAI-Compatible Server"] -->|HTTP / JSON| F["Custom Endpoint Provider"]
    end

    subgraph "Code Entity Space"
      B --> G["src/agent/claude-code/stream.ts"]
      D --> H["electron/chatgpt.cjs"]
      F --> I["src/server/custom-provider.ts"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `src/agent/claude-code/stream.ts` [src/agent/claude-code/stream.ts:1-42](), `electron/chatgpt.cjs` [electron/chatgpt.cjs:1-53](), `src/server/custom-provider.ts` [src/server/custom-provider.ts:1-35]()

---

## Claude Code CLI Integration

The Claude Code provider allows LearnHarness to leverage an externally installed Claude Code CLI binary as an execution backend. Rather than calling raw Anthropic APIs directly, the engine spawns the local `claude` CLI process (`src/agent/claude-code/stream.ts` [src/agent/claude-code/stream.ts:38-42]()), configures it with stream-json input/output flags (`src/agent/claude-code/stream.ts` [src/agent/claude-code/stream.ts:88-120]()), and communicates via an internal loopback Model Context Protocol (MCP) bridge (`src/agent/claude-code/tool-bridge.ts`).

Session transcripts are managed authoritatively by LearnHarness, allowing safe process recycling, timeout management (`src/agent/claude-code/live-processes.ts`), and context window probing (`src/agent/claude-code/context-window.ts`). For comprehensive installation prerequisites, security boundaries, and troubleshooting steps, see [Claude Code Provider](#3.7.1) and `docs/claude-code.md` [docs/claude-code.md:1-61]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Learner Input / Prompt"] --> B["Teacher Agent Loop"]
      B --> C["Claude CLI Process"]
      C -->|MCP Tool Request| D["Loopback Tool Bridge"]
    end

    subgraph "Code Entity Space"
      B --> E["src/server/chat-handler.ts"]
      C --> F["src/agent/claude-code/stream.ts"]
      D --> G["src/agent/claude-code/tool-bridge.ts"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `src/agent/claude-code/stream.ts` [src/agent/claude-code/stream.ts:38-120](), `docs/claude-code.md` [docs/claude-code.md:1-61]()

---

## ChatGPT Subscription & Custom Endpoints

LearnHarness supports alternative subscription-backed and custom inference targets alongside standard API keys:

1. **ChatGPT Subscription Bridge**: In desktop Electron builds, authentication and credential leases are coordinated via a secure main-process OAuth and IPC flow (`electron/chatgpt.cjs` [electron/chatgpt.cjs:1-88](), `electron/chatgpt-ipc.cjs`), surfaced in the UI through `components/settings/chatgpt-connection.tsx` [components/settings/chatgpt-connection.tsx:1-42]().
2. **Custom OpenAI-Compatible Endpoints**: Local or remote OpenAI-compatible servers (such as vLLM, Ollama, or custom gateways) are integrated via `src/server/custom-provider.ts` [src/server/custom-provider.ts:1-54]() and managed through API routes (`app/api/custom-provider/route.ts` [app/api/custom-provider/route.ts:1-9]()) and settings views (`components/settings/keys-section.tsx` [components/settings/keys-section.tsx:1-77]()).

For full details on OAuth flows, IPC bridge protocols, model discovery routines, and configuration boundaries, see [ChatGPT Subscription & Custom Providers](#3.7.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Subscription Login"] --> B["Electron Main IPC"]
      C["Custom Base URL"] --> D["Model Discovery Probe"]
    end

    subgraph "Code Entity Space"
      B --> E["electron/chatgpt.cjs"]
      D --> F["src/server/custom-provider.ts"]
      F --> G["app/api/custom-provider/route.ts"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `electron/chatgpt.cjs` [electron/chatgpt.cjs:1-88](), `src/server/custom-provider.ts` [src/server/custom-provider.ts:1-54](), `app/api/custom-provider/route.ts` [app/api/custom-provider/route.ts:1-9]()

---

## Summary of Provider Integration Backends

| Integration Type | Primary Backend Module | Authentication Source | Key Architectural Mechanism | Child Page Reference |
| :--- | :--- | :--- | :--- | :--- |
| **Claude Code CLI** | `src/agent/claude-code/` | Native CLI OS Auth / Environment | Local CLI spawn, stream-json parsing, MCP loopback bridge | [Claude Code Provider](#3.7.1) |
| **ChatGPT Subscription** | `electron/chatgpt.cjs` [electron/chatgpt.cjs:1-88]() | Electron IPC / Local OAuth Store | Main-process token lease management, background policy checks | [ChatGPT Subscription & Custom Providers](#3.7.2) |
| **Custom OpenAI-Compatible** | `src/server/custom-provider.ts` [src/server/custom-provider.ts:1-54]() | Keyless or User-Provided Bearer | Dynamic model discovery probe, `pi-ai` adapter integration | [ChatGPT Subscription & Custom Providers](#3.7.2) |

Sources: `src/agent/claude-code/stream.ts` [src/agent/claude-code/stream.ts:1-42](), `electron/chatgpt.cjs` [electron/chatgpt.cjs:1-88](), `src/server/custom-provider.ts` [src/server/custom-provider.ts:1-54]()

---

# Page: Claude Code Provider

# Claude Code Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/claude-code/route.ts](app/api/claude-code/route.ts)
- [components/model-catalog.ts](components/model-catalog.ts)
- [components/settings-signal.ts](components/settings-signal.ts)
- [components/settings/claude-code-status.tsx](components/settings/claude-code-status.tsx)
- [docs/claude-code.md](docs/claude-code.md)
- [docs/compaction-accounting.md](docs/compaction-accounting.md)
- [docs/custom-providers.md](docs/custom-providers.md)
- [src/agent/claude-code/binary.ts](src/agent/claude-code/binary.ts)
- [src/agent/claude-code/cli-events.ts](src/agent/claude-code/cli-events.ts)
- [src/agent/claude-code/constants.ts](src/agent/claude-code/constants.ts)
- [src/agent/claude-code/context-window.ts](src/agent/claude-code/context-window.ts)
- [src/agent/claude-code/live-processes.ts](src/agent/claude-code/live-processes.ts)
- [src/agent/claude-code/provider.ts](src/agent/claude-code/provider.ts)
- [src/agent/claude-code/reuse-context.ts](src/agent/claude-code/reuse-context.ts)
- [src/agent/claude-code/stream.ts](src/agent/claude-code/stream.ts)
- [src/agent/claude-code/tool-bridge.ts](src/agent/claude-code/tool-bridge.ts)
- [src/agent/claude-code/transcript.ts](src/agent/claude-code/transcript.ts)
- [src/core/contracts/claude-code.ts](src/core/contracts/claude-code.ts)
- [src/server/claude-code-config.ts](src/server/claude-code-config.ts)
- [src/server/claude-code.ts](src/server/claude-code.ts)
- [src/server/pricing.ts](src/server/pricing.ts)
- [tests/claude-code-binary.test.ts](tests/claude-code-binary.test.ts)
- [tests/claude-code-context-ui.test.tsx](tests/claude-code-context-ui.test.tsx)
- [tests/claude-code-context-window.test.ts](tests/claude-code-context-window.test.ts)
- [tests/claude-code-harness.test.ts](tests/claude-code-harness.test.ts)
- [tests/claude-code-provider.test.ts](tests/claude-code-provider.test.ts)
- [tests/claude-code-status-http.test.ts](tests/claude-code-status-http.test.ts)
- [tests/claude-code-status-ui.test.tsx](tests/claude-code-status-ui.test.tsx)
- [tests/claude-code-stream.test.ts](tests/claude-code-stream.test.ts)
- [tests/claude-code-tool-bridge.test.ts](tests/claude-code-tool-bridge.test.ts)
- [tests/claude-code-transcript.test.ts](tests/claude-code-transcript.test.ts)
- [tests/claude-code-usage.test.tsx](tests/claude-code-usage.test.tsx)
- [tests/claude-code-version-runner.test.ts](tests/claude-code-version-runner.test.ts)
- [tests/fixtures/claude-code/fake-claude.mjs](tests/fixtures/claude-code/fake-claude.mjs)
- [tests/pricing-native-parity.test.ts](tests/pricing-native-parity.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of the **Claude Code Provider** (`src/agent/claude-code`) within LearnHarness. This subsystem allows LearnHarness to use an externally installed Claude Code CLI binary as a model execution backend, delegating model routing, authentication, and billing to the CLI while retaining full control over the agent loop, educational tools, questions, historical state, and background jobs.

Sources: [docs/claude-code.md:1-24]()

---

## Binary Discovery

The binary discovery module (`src/agent/claude-code/binary.ts`) locates the external `claude` executable across different host operating systems and path environments, specifically handling environments with minimal path variables like packaged desktop apps.

The lookup algorithm implemented in `resolveClaudeBinary` searches paths in a deterministic order:
1. Entries defined in the environment `PATH`.
2. Standard platform-specific known installation directories (`~/.local/bin`, `~/.claude/local`, npm global prefix paths, `/opt/homebrew/bin`, and `/usr/local/bin`).
3. On Windows (`getWindowsSearchSpec`), it enforces the selection of `claude.exe` and explicitly rejects `.cmd` stubs because Node's `spawn` requires a directly executable binary without an underlying shell wrapper.

```mermaid
graph TD
    A["getClaudeBinary"] --> B["resolveClaudeBinary"]
    B --> C{"platform === win32"}
    C -->|Yes| D["getWindowsSearchSpec: claude.exe & AppData/Roaming"]
    C -->|No| E["getPosixSearchSpec: claude & .npm-global/bin"]
    D --> F["Check PATH and knownDirs with isExecutableFile"]
    E --> F
    F --> G["Return absolute candidate path or null"]

    classDef default font-family:monospace;
```

*Diagram 1: Natural Language Space to Code Entity Space — Binary Discovery Subsystem*

Sources: [src/agent/claude-code/binary.ts:1-90](), [tests/claude-code-binary.test.ts:1-70]()

---

## CLI Event Stream Parsing

The CLI is launched with `--input-format stream-json` and `--output-format stream-json`, enabling bidirectional structured JSON streaming (`src/agent/claude-code/stream.ts`). The event stream parser (`src/agent/claude-code/cli-events.ts`) decodes stdout lines from the child process into typed `CliEvent` structures, including message starts, content block deltas, thinking blocks, tool input deltas, and usage statistics.

Incoming stream lines are parsed via `parseCliLine`, which classifies json objects by their `type` field (e.g., `stream_event`, `control_request`, `control_response`) and maps them into internal event representations consumed by the `ClaudeTurn` state machine.

Sources: [src/agent/claude-code/stream.ts:80-120](), [tests/claude-code-stream.test.ts:1-45]()

---

## Tool Bridge & Model Context Protocol (MCP)

To expose LearnHarness's declared tool suite to the Claude Code CLI without using unmonitored local execution, the provider sets up a token-protected loopback Model Context Protocol (MCP) server (`src/agent/claude-code/tool-bridge.ts`).

The bridge establishes a `StreamableHTTPClientTransport` server under `BRIDGE_SERVER_NAME` (`learnharness`). When the Claude CLI invokes a tool via MCP, the request is intercepted by `createToolBridge`, verified against active session capabilities and unique tool call identifiers (`claudecode/toolUseId`), and dispatched to the internal tool execution engine.

```mermaid
graph TD
    A["Claude CLI process"] -->|HTTP/MCP Request| B["StreamableHTTPClientTransport tool-bridge.ts"]
    B --> C["createToolBridge server"]
    C --> D["Verify Tool Authorization & ID"]
    D --> E["Execute Internal Harness Tool"]
    E --> F["Return Tool Result to CLI"]

    classDef default font-family:monospace;
```

*Diagram 2: Natural Language Space to Code Entity Space — MCP Tool Bridge*

Sources: [src/agent/claude-code/tool-bridge.ts:1-100](), [tests/claude-code-tool-bridge.test.ts:1-50]()

---

## Transcript & Session Reuse

The persistent LearnHarness transcript serves as the authoritative state representation rather than any CLI-saved session file (`src/agent/claude-code/transcript.ts`). 

- **Input Serialization**: `toClaudeInput` converts conversation histories and user prompts into the `stream-json` input format expected by `claude -p`.
- **Context Reuse**: `reuse-context.ts` (`conversationForReuse`, `configurationForReuse`) manages active child processes. A running CLI process may remain alive across turns while tools await results (such as an unanswered learner question), provided the owner, session ID, model, prompt, environment, and tool configuration match.

Sources: [src/agent/claude-code/transcript.ts:1-80](), [src/agent/claude-code/reuse-context.ts:1-27]()

---

## Live Processes & Idle Timeouts

Active child processes are tracked globally in `src/agent/claude-code/live-processes.ts` to coordinate resource clean-up and handle timeouts during held interactions.

- **Idle Timeout (`LIVE_PROCESS_IDLE_TIMEOUT_MS`)**: Set to 10 minutes (`10 * 60_000`), ensuring that unanswered question tools or stalled processes are automatically terminated and their associated timers cleaned up.
- **Process Management**: Functions `addLiveProcess`, `getLiveProcess`, and `removeLiveProcess` maintain the map of active `LiveProcess` instances, linking them to their corresponding owner symbols, session IDs, and active tool call identifiers.

Sources: [src/agent/claude-code/live-processes.ts:1-43]()

---

## Context Window Probing

Context windows and token limits are dynamically queried or estimated via `src/agent/claude-code/context-window.ts`. The `ContextWindowProbe` class interacts with the CLI control channel (`get_context_usage`) to retrieve effective session limits, gracefully falling back or returning unpriced metrics when metadata is absent due to CLI auto-compaction.

Sources: [src/agent/claude-code/context-window.ts:1-71](), [tests/claude-code-context-window.test.ts:1-40]()

---

## Maintainer Entry Points & Documentation

- **Core Module Path**: `src/agent/claude-code/`
- **Model Registration**: [`src/agent/models.ts`](../src/agent/models.ts)
- **Settings & Status API**: [`src/server/claude-code.ts`](../src/server/claude-code.ts), [`app/api/claude-code/route.ts`](../app/api/claude-code/route.ts)
- **User Guide**: [`docs/claude-code.md`](../docs/claude-code.md)

Sources: [docs/claude-code.md:57-61]()

---

# Page: ChatGPT Subscription & Custom Providers

# ChatGPT Subscription & Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/custom-provider/route.ts](app/api/custom-provider/route.ts)
- [components/settings/chatgpt-connection.tsx](components/settings/chatgpt-connection.tsx)
- [components/settings/connection-controls.tsx](components/settings/connection-controls.tsx)
- [components/settings/keys-section.tsx](components/settings/keys-section.tsx)
- [components/settings/subscription-connections.tsx](components/settings/subscription-connections.tsx)
- [electron/chatgpt-ipc.cjs](electron/chatgpt-ipc.cjs)
- [electron/chatgpt.cjs](electron/chatgpt.cjs)
- [src/agent/chatgpt-bridge.ts](src/agent/chatgpt-bridge.ts)
- [src/agent/chatgpt-stream.ts](src/agent/chatgpt-stream.ts)
- [src/core/contracts/chatgpt.ts](src/core/contracts/chatgpt.ts)
- [src/server/custom-provider.ts](src/server/custom-provider.ts)
- [tests/chatgpt-auth.test.ts](tests/chatgpt-auth.test.ts)
- [tests/chatgpt-background.test.ts](tests/chatgpt-background.test.ts)
- [tests/chatgpt-catalog.test.ts](tests/chatgpt-catalog.test.ts)
- [tests/chatgpt-connection-ui.test.tsx](tests/chatgpt-connection-ui.test.tsx)
- [tests/chatgpt-dev-ipc.test.ts](tests/chatgpt-dev-ipc.test.ts)
- [tests/chatgpt-request-cycle.test.ts](tests/chatgpt-request-cycle.test.ts)
- [tests/chatgpt-stream.test.ts](tests/chatgpt-stream.test.ts)
- [tests/chatgpt-ui.test.tsx](tests/chatgpt-ui.test.tsx)
- [tests/completion.test.ts](tests/completion.test.ts)
- [tests/completion.ts](tests/completion.ts)
- [tests/custom-endpoint.test.ts](tests/custom-endpoint.test.ts)
- [tests/custom-provider-route.test.ts](tests/custom-provider-route.test.ts)
- [tests/subscription-connection-ui.test.tsx](tests/subscription-connection-ui.test.tsx)

</details>



This page documents the technical implementation of LearnHarness's non-API-key provider backends, focusing on the ChatGPT subscription integration via an Electron OAuth/IPC bridge (`chatgpt-stream`/`bridge`), subscription management UI components, and the custom OpenAI-compatible provider endpoints and boundaries.

---

## 1. ChatGPT OAuth & IPC Bridge Architecture

LearnHarness integrates direct ChatGPT subscription access through a dedicated main-process module running within the Electron host shell (`electron/chatgpt.cjs`). Rather than exposing raw OAuth tokens or credentials to the renderer, communication occurs over an isolated IPC bridge (`electron/chatgpt-ipc.cjs`).

The authentication flow utilizes PKCE (Proof Key for Code Exchange) with a local loopback listener on `127.0.0.1`. State validation ensures strict schema compliance and shields against credential exfiltration:

```mermaid
title "ChatGPT OAuth & IPC Architecture Flow"
graph TD
    UI["ChatGPTUIProvider<br/>components/settings/chatgpt-connection.tsx"] -->|invoke| IPC["chatGPTControl<br/>electron/chatgpt-ipc.cjs"]
    IPC -->|dispatch| Service["createChatGPT<br/>electron/chatgpt.cjs"]
    Service -->|openExternal| Browser["System Browser<br/>auth.openai.com"]
    Browser -->|callback loopback| LocalServer["127.0.0.1 Loopback Server"]
    LocalServer -->|exchange code| TokenEndpoint["https://auth.openai.com/api/accounts/oauth/token"]
    TokenEndpoint -->|tokens| Store["fileStore<br/>electron/chatgpt.cjs"]
    Store -->|writes validated state| Disk["Private JSON File"]
```
Sources: `electron/chatgpt.cjs`, `electron/chatgpt-ipc.cjs`, `components/settings/chatgpt-connection.tsx`

The client-safe status contracts are defined in `src/core/contracts/chatgpt.ts`, ensuring that OAuth tokens, refresh tokens, and raw keys never cross the IPC boundary into the renderer process:

- `ChatGPTStatus`: Exposes availability, pending states, background consent settings (`allowBackgroundUse`), active account metadata, and account list schemas [src/core/contracts/chatgpt.ts:2-16]().
- `ChatGPTControlBridge`: Exposes methods for `status()`, `login()`, `cancel()`, `select()`, `disconnect()`, `logout()`, `consent()`, and `onChange()` listeners [src/core/contracts/chatgpt.ts:17-27]().

Sources: `src/core/contracts/chatgpt.ts`

---

## 2. ChatGPT Streaming, Model Bridge & Background Work

Once authenticated, LearnHarness bridges ChatGPT subscription models into the core agent streaming pipeline via `src/agent/chatgpt-stream.ts` and `src/agent/chatgpt-bridge.ts`. 

The bridge converts standard agent execution contexts into the OpenAI-native Responses API payload structure (`chatGPTPayload` and `chatGPTHistory`), handling developer/user message roles, native reasoning blocks, image attachments, and tool declarations without relying on plain API keys.

```mermaid
title "Model Translation & Streaming Pipeline"
graph TD
    Agent["pi-agent-core Agent"] -->|streamFn| Engine["piEngineForSpec<br/>src/agent/models.ts"]
    Engine -->|chatGPTPayload| StreamMod["chatgpt-stream.ts"]
    StreamMod -->|POST /v1/responses| API["OpenAI Responses API"]
    API -->|SSE stream events| StreamMod
    StreamMod -->|normalized chunks| Engine
    Engine -->|AssistantMessage| Agent
```
Sources: `src/agent/chatgpt-stream.ts`, `src/agent/chatgpt-bridge.ts`

Background work execution respects global learner consent (`allowBackgroundUse`). When background tasks or subagent steer events trigger while background use is disabled, results remain deferred until explicit user consent or foreground interaction occurs, preventing unexpected token usage against subscription caps [tests/chatgpt-background.test.ts:39-94]().

Sources: `src/agent/chatgpt-stream.ts`, `src/agent/chatgpt-bridge.ts`, `tests/chatgpt-background.test.ts`

---

## 3. Subscription Connections UI & State Management

The subscription connection settings interface is managed by `ChatGPTUIProvider` and `ChatGPTConnection` (`components/settings/chatgpt-connection.tsx` and `components/settings/subscription-connections.tsx`). 

The UI manages distinct lifecycle states:
- **Connection Dialogs (`ConnectionDialog`)**: Handles account connection, account selection, and destructive disconnection confirmations (`CHATGPT_DISCONNECT_COPY`) [components/settings/chatgpt-connection.tsx:15-18]().
- **Background Use Toggles**: Controls global background access settings (`allowBackgroundUse`), alerting users that background execution counts toward their ChatGPT plan limits (`CHATGPT_BACKGROUND_HINT`) [components/settings/chatgpt-connection.tsx:12-13]().
- **Error Guardrails**: Displays clear notices regarding local storage rules and data transmission policies (`CHATGPT_NOTICE`) [components/settings/chatgpt-connection.tsx:10-11]().

Sources: `components/settings/chatgpt-connection.tsx`, `components/settings/subscription-connections.tsx`, `components/settings/connection-controls.tsx`

---

## 4. Custom OpenAI-Compatible Providers

In addition to managed subscriptions, LearnHarness supports arbitrary OpenAI-compatible custom endpoints via `src/server/custom-provider.ts`. This module maps user-configured base URLs and discovered models into a valid `pi-ai` provider instance.

```mermaid
title "Custom Provider Configuration & Model Registration"
graph TD
    UserSettings["User Settings<br/>store/settings.ts"] -->|customProvider config| CustomMod["custom-provider.ts"]
    CustomMod -->|normalizeBaseUrl| ValidURL["Normalized Base URL"]
    CustomMod -->|discoverModels GET /models| Endpoint["Custom OpenAI-Compatible API"]
    Endpoint -->|model list json| CustomMod
    CustomMod -->|toPiModel + pins| PiAi["piModels()<br/>pi-ai Provider Registry"]
    PiAi -->|models available in picker| ModelPicker["Model Selection UI"]
```
Sources: `src/server/custom-provider.ts`, `src/core/settings.ts`

Key functions within the custom provider layer include:
- `normalizeBaseUrl(baseUrl)`: Strips trailing slashes, trims whitespace, and rejects non-http/https URL schemes [src/server/custom-provider.ts:130-131]().
- `discoverModels(baseUrl, apiKey)`: Probes `{baseUrl}/models` with a 15-second timeout and bounded JSON body consumption (8MB limit) to fetch available model IDs securely [src/server/custom-provider.ts:129-152]().
- `buildOpenAiCompatibleProvider(input)`: Constructs a fully compliant `pi-ai` provider supporting custom authentication headers, model capabilities (image inputs, reasoning/thinking efforts), and context/max token sizing rules [src/server/custom-provider.ts:91-111]().

Sources: `src/server/custom-provider.ts`, `src/core/settings.ts`

---

## 5. Custom Provider Endpoints & Boundaries

HTTP routing for custom provider management is centralized under `app/api/custom-provider/route.ts`, which maps GET, POST, PATCH, and DELETE verbs to the underlying server controller functions (`customProviderGet` and `customProviderMutation`) [app/api/custom-provider/route.ts:1-9]().

- **Security & Validation Boundaries**: The endpoints enforce request body size boundaries, strict schema validation for model overrides (`sanitizeCustomModelOverrides`, `parseCustomModelOverridesBody`), and proper handling of keyless vs API-key auth modes [tests/custom-endpoint.test.ts:130-158]().
- **Settings Integration**: Settings mutations update durable records through the settings store, triggering immediate re-sync of active model providers without restarting the server [src/server/custom-provider.ts:113-117]().

Sources: `app/api/custom-provider/route.ts`, `src/server/custom-provider.ts`, `tests/custom-endpoint.test.ts`

---

# Page: Knowledge Graph

# Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/graph/render-settings/route.ts](app/api/graph/render-settings/route.ts)
- [components/graph-canvas.ts](components/graph-canvas.ts)
- [components/graph-view.tsx](components/graph-view.tsx)
- [config.ts](config.ts)
- [src/agent/subagents/extraction.ts](src/agent/subagents/extraction.ts)
- [src/core/contracts/graph.ts](src/core/contracts/graph.ts)
- [src/core/graph.ts](src/core/graph.ts)
- [src/core/ports.ts](src/core/ports.ts)
- [src/core/render-settings.ts](src/core/render-settings.ts)
- [src/store/graph.ts](src/store/graph.ts)
- [tests/extraction.test.ts](tests/extraction.test.ts)
- [tests/graph-canvas.test.ts](tests/graph-canvas.test.ts)
- [tests/graph-rename-labels.test.ts](tests/graph-rename-labels.test.ts)
- [tests/graph.test.ts](tests/graph.test.ts)
- [tests/render-settings.test.ts](tests/render-settings.test.ts)

</details>



The Knowledge Graph subsystem serves as LearnHarness's global world model `[components/graph-view.tsx:3-4]()`. It extracts pure logical reasoning chains from teaching sessions and imported personal notes, persists them via append-only JSONL ledgers, derives untyped graph topologies dynamically, and projects them onto interactive visual surfaces `[src/agent/subagents/extraction.ts:35-79](), [src/core/contracts/graph.ts:1-18]()`. By decoupling core logical propositions from transient chat mechanics (such as quiz interactions or pedagogical state), the graph functions as a unified, cross-session repository of student and curriculum knowledge `[src/core/contracts/graph.ts:4-10]()`.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        SessionProse[""Teacher Prose & Session Transcripts""]
        RawNotes[""Personal Notes Files""]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Extractor[""runExtraction() in src/agent/subagents/extraction.ts""]
        Auditor[""auditFindings() via graph tools""]
        Merger[""mergeFindings() in src/core/graph.ts""]
        Store[""graphStore in src/store/graph.ts""]
    end

    SessionProse --> Extractor
    RawNotes --> Extractor
    Extractor -->|SessionFindings| Auditor
    Auditor -->|AuditVerdicts| Merger
    Merger -->|GraphChain & GraphNode| Store
```
Sources: `[src/agent/subagents/extraction.ts:35-84](), [src/core/graph.ts:1-38](), [src/store/graph.ts:1-33]()`

---

## 4.1 Extraction Pipeline

The extraction pipeline is the sole graph writer in the system, operating asynchronously through a three-stage sequence: the LLM-driven extractor, the LLM-driven auditor, and the deterministic `mergeFindings()` function `[src/agent/subagents/extraction.ts:35-76]()`. The extractor consumes session teacher prose or imported note stretches digest-aware, emitting new core propositions and reasoning chains `[src/agent/subagents/extraction.ts:43-61]()`. The auditor explores existing graph nodes using tools to resolve proposition identities via `linkTo` actions, avoiding string matching `[src/agent/subagents/extraction.ts:62-71]()`. Finally, the merger applies these findings deterministically to the storage ledgers `[src/agent/subagents/extraction.ts:72-76]()`.

For full details on extractor prompts, digest-aware state, coverage tracking, and notes import mechanics, see [Extraction Pipeline](#4.1).

Sources: `[src/agent/subagents/extraction.ts:35-105](), [src/core/graph.ts:1-50]()`

---

## 4.2 Graph Core & Storage

Graph storage relies on append-only JSONL ledgers backed by the `GraphStore` port and implemented via `graphStore` in `[src/store/graph.ts:1-33]()`. The core data contracts define `GraphNode` (representing unique self-contained propositions with message-granular provenance) and `GraphChain` (representing arguments where premises jointly imply a conclusion) `[src/core/contracts/graph.ts:34-54](), [src/core/contracts/graph.ts:126-147]()`. 

Chains serve as the stored truth; edges and implication nodes are derived dynamically on read via `getGraph()` rather than persisted directly `[src/core/contracts/graph.ts:23-32](), [src/store/graph.ts:17-21]()`.

For details on schema validation, snapshot derivation, chain simplification passes, and atomic record deletion, see [Graph Core & Storage](#4.2).

Sources: `[src/core/contracts/graph.ts:23-72](), [src/store/graph.ts:1-48](), [src/core/ports.ts:76-129]()`

```mermaid
graph TD
    subgraph Ledger_Storage ["Ledger Storage (Code Space)"]
        NodesFile[""nodes.jsonl (LEDGER_FILES.nodes)""]
        ChainsFile[""chains.jsonl (LEDGER_FILES.chains)""]
        CoverageFile[""coverage.jsonl (LEDGER_FILES.coverage)""]
        CheckpointsFile[""sessions.jsonl (LEDGER_FILES.sessions)""]
    end

    subgraph Core_Derivation ["Core Derivation Logic"]
        GetGraph[""getGraph() in src/core/graph.ts""]
        DeriveView[""deriveView() / graphSnapshot()""]
    end

    NodesFile --> GetGraph
    ChainsFile --> GetGraph
    CoverageFile --> GetGraph
    CheckpointsFile --> GetGraph
    GetGraph --> DeriveView
```
Sources: `[config.ts:62-70](), [src/core/graph.ts:1-50](), [src/store/graph.ts:1-16]()`

---

## 4.3 Layout, Clusters & Positions

Spatial visualization of the graph relies on resting coordinate calculations stored in `positions.json` and governed by incremental layout passes `[config.ts:78-81](), [src/core/ports.ts:108-113]()`. Community detection and cluster partitioning group related propositions into semantic neighborhoods, while settlement scripts balance repulsion and spring forces to keep visual layouts stable across extractions `[src/core/graph.ts:60-70]()`.

For details on `d3-force` integration, settle passes, session clustering algorithms, and replay utilities, see [Layout, Clusters & Positions](#4.3).

Sources: `[config.ts:78-81](), [src/core/graph.ts:60-70](), [src/core/ports.ts:108-113]()`

---

## 4.4 Graph Visualization

The UI projects graph state using dedicated canvas rendering components (`GraphCanvasRenderer` in `[components/graph-canvas.ts:4-32]()`) and reactive view controllers (`GraphView` in `[components/graph-view.tsx:4-31]()`). Users configure visibility, zoom, and filtering options through the client UI, which persists rendering preferences in `render-settings.json` via `sanitizeRenderSettings()` `[config.ts:85-87](), [src/core/render-settings.ts:79-113]()`.

For details on the `GraphView` container, `GraphCanvasRenderer`, chrome overlays, and settings persistence, see [Graph Visualization](#4.4).

Sources: `[config.ts:85-87](), [components/graph-canvas.ts:4-52](), [src/core/render-settings.ts:79-113]()`

---

## 4.5 Chain Table & Graph Editing

Operators and learners can inspect raw argument structures via the chain table overlay or perform corrective maintenance using node deletion dialogs and notes import interfaces `[src/core/ports.ts:115-129]()`. Furthermore, live sessions utilize graph context seeding to retrieve relevant background propositions during active teaching turns.

For details on the table overlay, deletion choreography, and context injection, see [Chain Table & Graph Editing](#4.5).

Sources: `[src/core/ports.ts:115-129]()`

---

# Page: Extraction Pipeline

# Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/extraction-coverage.tsx](components/extraction-coverage.tsx)
- [components/notes-import-queue.ts](components/notes-import-queue.ts)
- [components/ui/hint.tsx](components/ui/hint.tsx)
- [components/ui/tooltip.tsx](components/ui/tooltip.tsx)
- [config.ts](config.ts)
- [src/agent/subagents/extraction.ts](src/agent/subagents/extraction.ts)
- [src/core/contracts/graph.ts](src/core/contracts/graph.ts)
- [src/core/coverage.ts](src/core/coverage.ts)
- [src/core/graph.ts](src/core/graph.ts)
- [src/core/ports.ts](src/core/ports.ts)
- [src/store/graph.ts](src/store/graph.ts)
- [tests/coverage.test.ts](tests/coverage.test.ts)
- [tests/extraction.test.ts](tests/extraction.test.ts)
- [tests/graph.test.ts](tests/graph.test.ts)
- [tests/notes-import-queue.test.ts](tests/notes-import-queue.test.ts)
- [tests/render-extraction-coverage.test.tsx](tests/render-extraction-coverage.test.tsx)
- [tests/tooltip-mechanism.test.tsx](tests/tooltip-mechanism.test.tsx)

</details>



The extraction pipeline serves as the sole graph-writing subsystem within LearnHarness [src/agent/subagents/extraction.ts:35-37](). It transforms unstructured teaching transcripts and imported notes into a persistent knowledge graph consisting of true propositions and reasoning chains [src/core/contracts/graph.ts:1-10]().

---

## 1. Three-Stage Architecture

The pipeline divides processing into three discrete stages orchestrated by `createExtractionPipeline()` [src/agent/subagents/extraction.ts:35-90](). 

Diagram 1: Extraction Pipeline Data Flow
```mermaid
graph TD
    subgraph "Extractor Stage"
        A["transcriptView(record)"] --> B["runSubagent() / ExtractorModel"]
        B --> C["SessionFindings (propositions + chains)"]
    end
    subgraph "Auditor Stage"
        C --> D["auditorGraphTools / AgenticLoop"]
        D --> E["AuditVerdicts (linkTo GraphNode)"]
    end
    subgraph "Merger Stage"
        E --> F["mergeFindings(deps, findings, source)"]
        F --> G["GraphStore.appendNode() / appendChain()"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `[src/agent/subagents/extraction.ts:35-105](), [src/core/graph.ts:1-50]()`

### Extractor
The extractor is the sole stage that reads the raw source text [src/agent/subagents/extraction.ts:43-46](). For chat sessions, it uses `transcriptView()` to render the record into teacher prose only, stripping learner messages, thinking blocks, and tool results, while labeling each passage with its actual message ID (`TEACHER [id]`) [src/agent/subagents/extraction.ts:122-133](). It outputs a `SessionFindings` payload containing new propositions and reasoning chains [src/core/contracts/graph.ts:56-60]().

### Auditor
The auditor never views the raw source text [src/agent/subagents/extraction.ts:61-63](). Operating as an agentic loop equipped with graph exploration tools (`auditorGraphTools`), its sole responsibility is identity resolution: mapping each new proposition to an existing graph node via `linkTo` verdicts or marking it for creation [src/agent/subagents/extraction.ts:61-71](). The auditor never mints edges or reasoning chains; cross-source connections occur strictly through identified identity equivalences [src/agent/subagents/extraction.ts:67-71]().

### Merger
The merger (`mergeFindings()`) is a deterministic, pure-code subsystem executed by the core [src/core/graph.ts:127-143](). It consumes the audited verdicts, applies them to the storage ledgers via `GraphStore` [src/store/graph.ts:132-150](), and executes an ancestry-cover / prefer-fewest-premises chain-simplification maintenance pass (`simplifyChains()`) to eliminate redundant derivations [src/core/graph.ts:25-28]().

Sources: `[src/agent/subagents/extraction.ts:35-85](), [src/core/contracts/graph.ts:56-115](), [src/core/graph.ts:1-50](), [src/store/graph.ts:132-150]()`

---

## 2. Digest-Aware Extraction & Source Batching

To handle long sessions and preserve context integrity, extraction operates in batched stretches using digest-aware execution [src/agent/subagents/extraction.ts:52-61](). 

When a source has already yielded material, subsequent extraction passes receive the graph-so-far for that source (its previously extracted propositions and chains with verbatim IDs) [src/agent/subagents/extraction.ts:53-57](). The extractor builds incrementally upon this digest, referencing existing IDs instead of duplicating premises [src/agent/subagents/extraction.ts:55-58](). Stretches of a single source execute serially, ensuring each extraction read incorporates all earlier merges [src/agent/subagents/extraction.ts:58-61]().

Sources: `[src/agent/subagents/extraction.ts:35-65](), [config.ts:62-70]()`

---

## 3. Format-Agnostic Notes Import

The pipeline provides a format-agnostic front door via `importNotes()`, enabling arbitrary personal notes (markdown or text files) to pass through the same extractor, auditor, and merger stages [src/agent/subagents/extraction.ts:91-100]().

Diagram 2: Notes Ingestion Architecture
```mermaid
graph TD
    subgraph "Front Door"
        H["Notes File (.md / .txt)"] --> I["importNotes({ filePath, text })"]
    end
    subgraph "Store Seam"
        I --> J["GraphStore.upsertSource(NotesSource)"]
        J --> K["GraphStore.appendNode() / appendChain()"]
    end
    
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
Sources: `[src/agent/subagents/extraction.ts:91-100](), [src/core/contracts/graph.ts:93-105](), [src/store/graph.ts:167-175]()`

Unlike chat sessions, imported notes lack message IDs. Provenance is anchored directly to the file itself using a deterministic hash (`src_` + path hash), which serves as the source ID in mapping tables and ledger checkpoints [src/agent/subagents/extraction.ts:96-99]() [src/core/contracts/graph.ts:93-95](). The source record (`NotesSource`) stores usage metadata and file paths while maintaining strict idempotency across re-imports [src/core/contracts/graph.ts:93-105]() [src/store/graph.ts:167-175]().

Sources: `[src/agent/subagents/extraction.ts:91-100](), [src/core/contracts/graph.ts:93-105](), [src/store/graph.ts:165-177]()`

---

## 4. Coverage Tracking & UI Integration

Coverage tracking ensures conversations are systematically processed without redundant extraction passes [components/extraction-coverage.tsx:12-30]().

Diagram 3: Coverage Tracking Data Flow
```mermaid
graph TD
    subgraph "UI Surface"
        L["CoverageMenuBlock"] --> M["fetchCoverage(chatId)"]
        M --> N["SessionCoverage state"]
        N --> O["requestExtract(chatId)"]
    end
    subgraph "Server & Core"
        O --> P["POST /api/graph/coverage/extract"]
        P --> Q["coverageOf(messages) / CoverageEntry"]
        Q --> R["GraphStore.appendCoverage()"]
    end
    
    style M fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
```
Sources: `[components/extraction-coverage.tsx:30-100](), [src/core/contracts/graph.ts:125-130](), [src/store/graph.ts:158-163]()`

### Coverage Metrics & Ledgers
Per-message extraction coverage is recorded in `coverage.jsonl` via `CoverageEntry` contracts [config.ts:66-70]() [src/core/contracts/graph.ts:125-130](). Uncovered tokens are evaluated against the threshold budget (`extractionChunkTokens`) defined in user settings [components/extraction-coverage.tsx:20-25]().

### Client-Side Integration
The UI displays session coverage via the `CoverageMenuBlock` component and chat top-bar rings [components/extraction-coverage.tsx:30-170](). 
* `fetchCoverage(chatId)` retrieves session coverage status from `GET /api/chats/[id]` [components/extraction-coverage.tsx:46-55]().
* `requestExtract(chatId)` triggers manual extraction jobs via `POST /api/graph/coverage/extract`, handling concurrent run responses (`409 Conflict`) gracefully [components/extraction-coverage.tsx:86-98]().

Sources: `[components/extraction-coverage.tsx:30-170](), [config.ts:62-70](), [src/core/contracts/graph.ts:125-130](), [src/store/graph.ts:158-163]()`

---

# Page: Graph Core & Storage

# Graph Core & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/graph/nodes/[id]/route.ts](app/api/graph/nodes/[id]/route.ts)
- [app/api/graph/sources/route.ts](app/api/graph/sources/route.ts)
- [components/source-folder-tree.tsx](components/source-folder-tree.tsx)
- [config.ts](config.ts)
- [src/agent/subagents/extraction.ts](src/agent/subagents/extraction.ts)
- [src/agent/tools/heal.ts](src/agent/tools/heal.ts)
- [src/core/argument-heal.ts](src/core/argument-heal.ts)
- [src/core/chains.ts](src/core/chains.ts)
- [src/core/contracts/graph.ts](src/core/contracts/graph.ts)
- [src/core/graph-deletion.ts](src/core/graph-deletion.ts)
- [src/core/graph.ts](src/core/graph.ts)
- [src/core/ports.ts](src/core/ports.ts)
- [src/core/source-organization.ts](src/core/source-organization.ts)
- [src/core/value-debris.ts](src/core/value-debris.ts)
- [src/server/graph.ts](src/server/graph.ts)
- [src/server/source-organization.ts](src/server/source-organization.ts)
- [src/store/auth.ts](src/store/auth.ts)
- [src/store/graph.ts](src/store/graph.ts)
- [src/store/source-organization.ts](src/store/source-organization.ts)
- [tests/auth-store.test.ts](tests/auth-store.test.ts)
- [tests/extraction.test.ts](tests/extraction.test.ts)
- [tests/graph.test.ts](tests/graph.test.ts)
- [tests/render-source-folders.test.tsx](tests/render-source-folders.test.tsx)
- [tests/source-deletion-route.test.ts](tests/source-deletion-route.test.ts)
- [tests/source-deletion-ui.test.tsx](tests/source-deletion-ui.test.tsx)
- [tests/source-organization-route.test.ts](tests/source-organization-route.test.ts)
- [tests/source-organization.test.ts](tests/source-organization.test.ts)
- [tests/source-tree-drag.test.tsx](tests/source-tree-drag.test.tsx)

</details>



The knowledge graph subsystem serves as the persistent world model of LearnHarness, capturing extracted propositions and reasoning chains across teaching sessions and imported notes. This page covers the domain contracts, append-only JSONL ledgers, derivation and simplification algorithms, and atomic deletion operations.

---

## 1. Core Contracts & Schemas

The knowledge graph architecture relies on pure TypeScript data contracts defined in `src/core/contracts/graph.ts`. Under the "Chains-Primary" design doctrine established on 2026-09-30, raw edges are never stored; instead, reasoning chains and propositions are persisted, while untyped graph edges are derived dynamically [src/core/contracts/graph.ts:23-41]().

### Key Contract Interfaces

- `GraphNode`: Represents a single atomic proposition. Contains an opaque stable `id` (`n_...`), a short presentational `name` (glossary-style headword), a precise `statement`, versioned `aliases` (phrasings gathered from sessions), `createdAt`, and `provenance` points [src/core/contracts/graph.ts:126-147]().
- `GraphChain`: Represents a stored reasoning argument where one or more `premises` jointly entail a `conclusion`. Uses an `arg_...` identifier namespace, storing message-granular `provenance` [src/core/contracts/graph.ts:34-54]().
- `ProvenancePoint`: A message-granular anchor pairing a `chatId` (or notes source id `src_...`) with a specific `messageId` [src/core/contracts/graph.ts:77-83]().
- `NotesSource`: Bookkeeping structure for imported personal notes (format-agnostic front door), mapping file paths and extraction runs [src/core/contracts/graph.ts:93-105]().

Diagram: Natural Language Concepts to Graph Contracts
```mermaid
graph TD
    subgraph "Natural Language Space"
        LP[""Proposition Statement""]
        LC[""Reasoning Argument""]
        LS[""Source Transcript / Notes""]
    end

    subgraph "Code Entity Space"
        GN[""GraphNode (src/core/contracts/graph.ts)""]
        GC[""GraphChain (src/core/contracts/graph.ts)""]
        PP[""ProvenancePoint (src/core/contracts/graph.ts)""]
        NS[""NotesSource (src/core/contracts/graph.ts)""]
    end

    LP -->|Named Headword + Statement| GN
    LC -->|Premises + Conclusion ID| GC
    LS -->|Chat ID + Message ID| PP
    LS -->|File Path Hash| NS

    style GN fill:none,stroke:#000,stroke-width:1px
    style GC fill:none,stroke:#000,stroke-width:1px
    style PP fill:none,stroke:#000,stroke-width:1px
    style NS fill:none,stroke:#000,stroke-width:1px
```
Sources: [src/core/contracts/graph.ts:23-147](), [config.ts:62-70]()

---

## 2. Append-Only JSONL Ledgers & Storage Adapter

Mutable graph records reside in a designated directory defined by `LH_DATA_DIR` or defaults to `data/graph` [config.ts:17-28](). The filesystem storage adapter located at `src/store/graph.ts` implements the `GraphStore` port interface from `src/core/ports.ts` [src/store/graph.ts:27-50]().

### Ledger Layout

| File Path | Entity Type | Role & Behavior |
| :--- | :--- | :--- |
| `LEDGER_FILES.nodes` | `GraphNode` | Append-only JSONL. Repeated node IDs represent link-appends (aliases and provenance unioned) [src/store/graph.ts:133-141](). |
| `LEDGER_FILES.chains` | `GraphChain` | Append-only JSONL. Each line is an argument assertion [src/store/graph.ts:145-150](). |
| `LEDGER_FILES.sessions` | `SessionCheckpoint` | Emission checkpoints (`foldedAt`) [src/store/graph.ts:152-157](). |
| `LEDGER_FILES.coverage` | `CoverageEntry` | Per-message extraction coverage tracking [config.ts:62-70](). |
| `SOURCES_FILE` | `NotesSource` | JSON map storing imported notes metadata and run logs [config.ts:77-77](). |
| `POSITIONS_FILE` | `Record<string, Position>` | resting `{x,y}` coordinates from incremental layout settles [config.ts:78-81](). |
| `GRAPH_FORMAT_FILE` | Format Version | Sidecar JSON establishing schema compatibility (`format.json`) [config.ts:92-96](). |

### Read and Validation Mechanics

The storage adapter enforces strict runtime shape validation when reading JSONL files through guards like `isGraphNode` and `isGraphChain`. Corrupt or malformed lines are skipped rather than throwing fatal errors, preventing a torn write or disk corruption from crashing the application server [src/store/graph.ts:60-79](). Format stamps are verified via `assertGraphFormat()` [src/store/graph.ts:88-91]().

Diagram: Storage Read and Validation Pipeline
```mermaid
graph TD
    subgraph "Storage Adapter (src/store/graph.ts)"
        RF[""readRawLines()""] --> TP[""JSON.parse()""]
        TP --> VF[""isGraphNode() / isGraphChain()""]
        VF -->|Valid| SL[""Valid Record Array""]
        VF -->|Corrupt Line| SK[""Skip Line (Catch Error)""]
    end

    subgraph "Core Ports (src/core/ports.ts)"
        GS[""GraphStore Interface""]
    end

    SL --> GS

    style RF fill:none,stroke:#000,stroke-width:1px
    style TP fill:none,stroke:#000,stroke-width:1px
    style VF fill:none,stroke:#000,stroke-width:1px
    style GS fill:none,stroke:#000,stroke-width:1px
```
Sources: [src/store/graph.ts:52-128](), [src/core/ports.ts:71-134]()

---

## 3. Snapshot Derivation & Chain Simplification

Because the ledger stores raw reasoning chains rather than explicit edge tables, the read path must derive the complete graph structure on demand via `graphSnapshot()` and `deriveView()` in `src/core/graph.ts` [src/core/graph.ts:1-50]().

### Derivation Steps

1. **Node Hydration**: `getGraph()` merges multiple ledger lines for identical node IDs, unioning `provenance` arrays and deduplicating `aliases` [src/core/graph.ts:1-44]().
2. **Implication Node Injection**: Every `GraphChain` generates a synthetic implication node (`arg_...`) along with untyped directed edges (`premises -> impNode -> conclusion`) [src/core/contracts/graph.ts:34-41]().
3. **Chain Simplification**: `simplifyChains()` executes an ancestry-cover / prefer-fewest-premises maintenance pass to strip redundant derivation chains [src/agent/subagents/extraction.ts:72-75]().

Diagram: Derivation and Simplification Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_STORE[""Stored Reasoning Arguments""]
        NL_VIEW[""Derived World Model View""]
    end

    subgraph "Code Entity Space"
        GS_FILE[""GraphStore (src/store/graph.ts)""]
        DG_FN[""deriveView() (src/core/graph.ts)""]
        SMP_FN[""simplifyChains() (src/core/graph.ts)""]
        SNP_FN[""graphSnapshot() (src/core/graph.ts)""]
    end

    NL_STORE -->|readChains / readNodes| GS_FILE
    GS_FILE --> DG_FN
    DG_FN --> SMP_FN
    SMP_FN --> SNP_FN
    SNP_FN --> NL_VIEW

    style GS_FILE fill:none,stroke:#000,stroke-width:1px
    style DG_FN fill:none,stroke:#000,stroke-width:1px
    style SMP_FN fill:none,stroke:#000,stroke-width:1px
    style SNP_FN fill:none,stroke:#000,stroke-width:1px
```
Sources: [src/core/graph.ts:1-66](), [src/store/graph.ts:131-164]()

---

## 4. Deletion Semantics & Atomic Rewrites

Session and node deletions perform destructive modifications on the append-only ledgers via atomic file replacements [src/core/graph-deletion.ts:1-56]().

### Deletion Modes

- `preserve-graph`: Removes extraction bookkeeping (coverage rows and checkpoints) associated with a chat ID while leaving nodes and chains untouched [src/core/graph-deletion.ts:19-27]().
- `delete-nodes`: Purges all references to the chat across every node and chain line. Orphaned nodes (whose references all derived exclusively from the deleted chat) are pruned entirely, along with their entries in the layout positions ledger [src/core/graph-deletion.ts:28-35]().

### Concurrency and Safety Guards

The server-side graph wrapper `deleteGraphNode()` in `src/server/graph.ts` enforces an **extraction running gate** (`409 Conflict`) if any background extraction pipeline is currently active (`extractionStatuses().length > 0`). This prevents race conditions where an in-flight extraction job might re-add aliases or provenance to a dying node [src/server/graph.ts:106-114](). Ledger rewrites utilize atomic temporary file swaps via `rewriteLedgers()` to eliminate torn writes [src/core/ports.ts:128-134]().

Diagram: Deletion Gate and Execution Flow
```mermaid
graph TD
    subgraph "API Route Layer"
        REQ[""DELETE /api/graph/nodes/[id]""] --> DFN[""deleteGraphNode() (src/server/graph.ts)""]
    end

    subgraph "Guard & Execution"
        DFN --> CG{{"extractionStatuses().length > 0?"}}
        CG -->|Yes| ERR[""Return 409 Conflict""]
        CG -->|No| DEL[""deleteNodeTraces() (src/core/graph-deletion.ts)""]
    end

    subgraph "Storage Seam"
        DEL --> RW[""rewriteLedgers() (src/store/graph.ts)""]
    end

    style DFN fill:none,stroke:#000,stroke-width:1px
    style CG fill:none,stroke:#000,stroke-width:1px
    style DEL fill:none,stroke:#000,stroke-width:1px
    style RW fill:none,stroke:#000,stroke-width:1px
```
Sources: [src/server/graph.ts:106-122](), [src/core/ports.ts:128-134]()

---

# Page: Layout, Clusters & Positions

# Layout, Clusters & Positions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/graph/positions/route.ts](app/api/graph/positions/route.ts)
- [components/cluster-geometry.ts](components/cluster-geometry.ts)
- [scripts/replay-layout.ts](scripts/replay-layout.ts)
- [src/core/clusters.ts](src/core/clusters.ts)
- [src/core/layout-settle.ts](src/core/layout-settle.ts)
- [src/core/layout.ts](src/core/layout.ts)
- [src/core/session-clusters.ts](src/core/session-clusters.ts)
- [src/server/commit-positions.ts](src/server/commit-positions.ts)
- [tests/clusters.test.ts](tests/clusters.test.ts)
- [tests/commit-positions.test.ts](tests/commit-positions.test.ts)
- [tests/layout.test.ts](tests/layout.test.ts)
- [tests/session-clusters.test.ts](tests/session-clusters.test.ts)

</details>



## Purpose and Scope
This page details the graph layout engine, merge settle passes, birth-session clustering rules, position persistence pipelines, and layout replay utilities in LearnHarness. The subsystem relies entirely on `d3-force` running both server-side (for merge settlements and history replays) and client-side (for live physics drags) [src/core/layout.ts:1-23](). Positions, cluster partitions, and inference hierarchies are computed deterministically from underlying knowledge graph ledgers without requiring external embedding models or LLM calls [src/core/layout.ts:15-23](), [src/core/session-clusters.ts:1-10]().

---

## 1. The `d3-force` Layout Engine & Incremental Evolution
LearnHarness uses a single force configuration across both merge-time settlements and transient browser drags [src/core/layout.ts:1-16](). Links behave as springs, nodes exert charge repulsion, and weak center-of-gravity forces pull loose components inward [src/core/layout.ts:5-16](), [src/core/layout.ts:162-172]().

Rather than reshuffling the entire graph on updates, the layout employs an incremental evolution model ("Option A") [src/core/layout.ts:10-16](), [tests/layout.test.ts:1-6]():
* **Anchored Warm-Start**: Each settle run initializes from the existing `positions.json` ledger. Previously positioned nodes are spring-tied toward their former locations [src/core/layout.ts:10-15]().
* **Incremental Joining**: New nodes seed near their positioned neighbors [src/core/layout.ts:12-14]().
* **Rim Placement**: Orphan nodes without structural connections are pushed to the outer boundary (`rim`) outside the core cluster [src/core/layout.ts:14-16](), [tests/layout.test.ts:85-103]().

### Diagram: Layout Engine & Code Space Mapping
```mermaid
graph TD
    sub5[""Server Merge & Replay""]
    sub6[""Client Live Drag""]
    sub1[""d3-force Simulation Engine""]
    sub2[""incrementalLayout Function""]
    sub3[""settleGraphLayout Function""]
    sub4[""commitPositions Endpoint""]

    sub5 -->|Calls| sub3
    sub6 -->|Anthro-Drag| sub4
    sub3 -->|Delegates| sub2
    sub1 -->|Powers| sub2
    sub2 -->|Maintains Springs & Repulsion| sub1

    classDef default stroke:#000,fill:none;
```
*Sources: [src/core/layout.ts:1-34](), [src/core/layout-settle.ts:1-31](), [src/server/commit-positions.ts:34-72]()*

Sources: [src/core/layout.ts:1-179](), [tests/layout.test.ts:1-104]()

---

## 2. Inference Depths & Tarjan SCC Condensation
To support hierarchical layouts (such as vertical baseline rows or concentric radial rings), LearnHarness computes node inference depths using an iterative Tarjan Strongly Connected Component (SCC) condensation algorithm [src/core/layout.ts:46-75]().

* **Cycle Safety**: Cyclic dependencies (mutual support) are collapsed into a single super-node during Tarjan condensation, ensuring robust depth computation for non-DAG graphs [src/core/layout.ts:69-75]().
* **Topological Ranks**: Condensation sinks are processed to evaluate the longest directed path from base nodes (depth 0) upwards [src/core/layout.ts:143-157]().
* **Depth Anchor Modes**: Nodes can be anchored spatially via `DepthAnchor` options (`vertical` or `radial`), pulling nodes toward designated level spacings [src/core/layout.ts:46-67](), [scripts/replay-layout.ts:16-20]().

Sources: [src/core/layout.ts:46-160]()

---

## 3. Settle Passes & Chains-Primary View
The stored truth of the knowledge graph consists of propositional nodes and logical chains (`GraphChain`) [scripts/replay-layout.ts:28-31](). During layout and visualization, the system derives an expanded view containing propositions and derived implication (`arg_`) nodes [src/core/layout-settle.ts:12-19](), [scripts/replay-layout.ts:28-36]().

* **Merge-Time Settle**: `settleGraphLayout` recomputes resting positions immediately following any extraction merge [src/core/layout-settle.ts:8-12]().
* **Imp-Link Halving**: Links touching an implication node receive half the standard spring rest length to compact logical inference bundles [tests/layout.test.ts:134-155]().
* **Replay Utility**: `scripts/replay-layout.ts` simulates historical growth by feeding imported files batch-by-batch through `incrementalLayout` [scripts/replay-layout.ts:1-24]().

### Diagram: Settle and Replay Data Flow
```mermaid
graph TD
    sub1[""graphStore Ledger""]
    sub2[""deriveView Function""]
    sub3[""birthSessionPartition Function""]
    sub4[""incrementalLayout Function""]
    sub5[""positions.json File""]

    sub1 -->|Reads Nodes & Chains| sub2
    sub1 -->|Reads Provenance| sub3
    sub2 -->|Produces View Nodes & Edges| sub4
    sub3 -->|Produces Community Clusters| sub4
    sub4 -->|Computes Coordinates| sub5

    classDef default stroke:#000,fill:none;
```
*Sources: [src/core/layout-settle.ts:31-54](), [scripts/replay-layout.ts:31-139]*

Sources: [src/core/layout-settle.ts:1-54](), [scripts/replay-layout.ts:1-142](), [tests/layout.test.ts:106-133]()

---

## 4. Birth-Session Clusters & Geometry
Cluster detection relies exclusively on deterministic provenance tracing rather than semantic embeddings or LLM classification [src/core/session-clusters.ts:1-10]().

* **Birth Session**: A node's cluster is determined by its first surviving provenance point (`provenance[0].chatId` or notes source ID `src_...`) [src/core/session-clusters.ts:48-52]().
* **Self-Healing Deletions**: When nodes are deleted, provenance pointers adjust forward automatically without requiring manual partition repairs [src/core/session-clusters.ts:10-20]().
* **Implication Node Assignment**: Derived implication nodes (`arg_`) inherit their cluster key from the majority birth session of their premises [src/core/session-clusters.ts:78-88]().
* **Presentation Rules**: Communities smaller than `MIN_CLUSTER_SIZE` (3 propositions) are omitted from hulls and labels [src/core/clusters.ts:11-14](), [tests/clusters.test.ts:12-16](). Color identities are derived via `clusterHue(id)` [components/cluster-geometry.ts:15-19]().

### Table: Cluster and Layout Parameters
| Parameter / Constant | Default Value | Description | Source File |
|----------------------|---------------|-------------|-------------|
| `MIN_CLUSTER_SIZE` | `3` | Minimum propositions required to render a cluster hull. | [src/core/clusters.ts:14]() |
| `MAX_COORD` | `1e6` | Maximum absolute coordinate clamp for sanitization. | [src/server/commit-positions.ts:27]() |
| `linkDistance` | Variable | Spring rest length (halved for implication junctions). | [tests/layout.test.ts:135-155]() |

Sources: [src/core/session-clusters.ts:1-130](), [src/core/clusters.ts:1-14](), [components/cluster-geometry.ts:1-19](), [tests/clusters.test.ts:1-27]()

---

## 5. Position Commit Pipeline & Server API
When users drag nodes in the client graph canvas, the client anneals the positions locally and commits them via HTTP [src/server/commit-positions.ts:1-10]().

* **Endpoint**: `PUT /api/graph/positions` accepts coordinate maps and invokes `commitPositions` [app/api/graph/positions/route.ts:16-24]().
* **Sanitization**: Coordinates are validated for finiteness and clamped to `MAX_COORD` bounds [src/server/commit-positions.ts:44-55](). Unknown IDs are discarded [src/server/commit-positions.ts:46]().
* **Mid-Drag Graph Growth**: If the graph grew during a drag operation (e.g., an extraction merge completed concurrently), `commitPositions` detects missing view nodes and executes a single absorbing `settleGraphLayout` pass using the client's arrangement as anchors [src/server/commit-positions.ts:60-70](), [tests/commit-positions.test.ts:73-99]().

Sources: [src/server/commit-positions.ts:1-72](), [app/api/graph/positions/route.ts:1-24](), [tests/commit-positions.test.ts:1-111]()

---

# Page: Graph Visualization

# Graph Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/graph/render-settings/route.ts](app/api/graph/render-settings/route.ts)
- [components/graph-canvas.ts](components/graph-canvas.ts)
- [components/graph-view.tsx](components/graph-view.tsx)
- [src/core/render-settings.ts](src/core/render-settings.ts)
- [tests/graph-canvas.test.ts](tests/graph-canvas.test.ts)
- [tests/graph-rename-labels.test.ts](tests/graph-rename-labels.test.ts)
- [tests/graph-view-filters.test.ts](tests/graph-view-filters.test.ts)
- [tests/render-settings.test.ts](tests/render-settings.test.ts)

</details>



## Purpose and Scope
This section covers the graph visualization subsystem of LearnHarness, detailing the transition from Sigma.js to a hand-rolled single Canvas 2D renderer (`GraphCanvasRenderer`), the container architecture (`GraphView`), zoom gates, render settings persistence, search filtering, and UI chrome handling.

```mermaid
graph TD
    A["GraphViewContainer"] -->|"(renders state & chrome)"| B["GraphChromeRow"]
    A -->|"(passes CanvasData)"| C["GraphCanvasRenderer"]
    C -->|"(persists settings via PUT)"| D["RenderSettingsApiRoute"]
    D -->|"(writes JSON)"| E["RenderSettingsStore"]

    subgraph "Code Entity Space"
        A["components/graph-view.tsx"]
        B["GraphChromeRow"]
        C["components/graph-canvas.ts"]
        D["app/api/graph/render-settings/route.ts"]
        E["data/render-settings.json"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `components/graph-view.tsx:1-1700`, `components/graph-canvas.ts:1-1738`, `app/api/graph/render-settings/route.ts:1-32`

---

## Canvas Renderer Architecture
The graph renderer relies on a hand-rolled single Canvas 2D engine defined in `[components/graph-canvas.ts:3-52]`. Sigma.js was removed due to desync issues between foreign DOM canvas layers (cluster hulls) and WebGL nodes during pan/zoom operations. 

The architecture features:
- **Single Loop & Dirty Flag**: A single `requestAnimationFrame` loop redraws at most once per frame when marked dirty. When idle, CPU consumption drops to zero (`[components/graph-canvas.ts:23-27]`).
- **Unified Layering Order**: Everything is drawn under the same camera transformation matrix in a strict render pass: hull fills $\to$ hull strokes $\to$ edges $\to$ nodes $\to$ region labels $\to$ node labels $\to$ hover overlays (`[components/graph-canvas.ts:25-27]`).
- **Camera Management**: Uses `d3-zoom` to manage pan and zoom states (`[components/graph-canvas.ts:28-29]`), keeping the camera isolated inside the renderer instance so data refetches and setting changes never inadvertently reset viewport positions.
- **Picking and Hit-Testing**: Employs a nearest-node distance check combined with a `PICKING_PAD` to make hover halos interactive (`[components/graph-canvas.ts:30-33]`).

```mermaid
graph TD
    StateChange["UserInteraction / DataRefetch"] --> MarkDirty["Set Dirty Flag"]
    MarkDirty --> RAF["requestAnimationFrame Loop"]
    RAF --> HullFill["Draw Hull Fills"]
    HullFill --> HullStroke["Draw Hull Strokes"]
    HullStroke --> Edges["Draw Edges"]
    Edges --> Nodes["Draw Nodes"]
    Nodes --> RegionLabels["Draw Region Labels"]
    RegionLabels --> NodeLabels["Draw Node Labels"]
    NodeLabels --> Hover["Draw Hover Halos"]

    subgraph "Code Entity Space"
        StateChange["StateChange"]
        MarkDirty["MarkDirty"]
        RAF["GraphCanvasRenderer loop"]
        HullFill["CanvasRenderingContext2D fill"]
        HullStroke["CanvasRenderingContext2D stroke"]
        Edges["CanvasEdge draw"]
        Nodes["CanvasNode draw"]
        RegionLabels["RegionLabel draw"]
        NodeLabels["NodeLabel draw"]
        Hover["HoverGlow draw"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `components/graph-canvas.ts:1-1738`

---

## Zoom Gates and Label Dynamics
To mimic Obsidian-style text fading without per-node jitter, node and cluster labels gate together using a camera-ratio convention compatible with Sigma (`[components/graph-canvas.ts:34-41]`). 
- **Camera Ratio**: Ratio $1$ represents fit zoom, with smaller ratios representing zoomed-in states (`[components/graph-canvas.ts:34-36]`). Calculated via `zoomRatioOf` (`[tests/graph-canvas.test.ts:35-41]`).
- **Single Zoom Gate (`labelAlpha`)**: Node labels remain fully visible at or below the `labelZoom` threshold, then fade out across a proportional span defined by `LABELS_FADE_RATIO` (`[tests/graph-canvas.test.ts:43-52]`).
- **Cross-Fading**: Cluster region labels fade in over the exact inverse span ($1 - \text{labelAlpha}$), ensuring node and cluster labels never compete at full opacity (`[tests/graph-canvas.test.ts:67-78]`).

Sources: `components/graph-canvas.ts:1-1738`, `tests/graph-canvas.test.ts:1-417`

---

## Render Settings and Server Persistence
Render settings govern visual properties like node sizes, edge widths, arrow lengths, and label thresholds (`[src/core/render-settings.ts:43-69]`).
- **Server Persistence**: Settings are loaded once on mount from `data/render-settings.json` and saved debounced via `[app/api/graph/render-settings/route.ts:19-31]`.
- **Sanitization**: All incoming payloads pass through `sanitizeRenderSettings` to clamp out-of-range values, snap to discrete 11-stop ladders, and handle legacy files without throwing errors (`[src/core/render-settings.ts:79-113]`, `[tests/render-settings.test.ts:45-127]`).
- **World-Unit Pivot**: Sizes are represented in world units rather than screen pixels, preventing scaling bugs on smaller graphs (`[src/core/render-settings.ts:14-18]`).

Sources: `src/core/render-settings.ts:1-395`, `app/api/graph/render-settings/route.ts:1-32`, `tests/render-settings.test.ts:1-362`

---

## Search Filters, Chrome, and UI Overlays
The `GraphView` container manages surrounding UI components, search queries, and session management (`[components/graph-view.tsx:24-64]`).
- **Search Filtering**: The pure predicate `isNodeVisible` checks if a query matches a node's name or statement case-insensitively (`[components/graph-view.tsx:131-135]`, `[tests/graph-view-filters.test.ts:15-39]`). Filtered nodes and edges are hidden from rendering and hit-testing.
- **In-Place Session Patching**: `renameSessionsPatch` updates session titles in-place without altering snapshot object identities, preventing geometry rebuilds or canceled drag operations (`[components/graph-view.tsx:137]`, `[tests/graph-rename-labels.test.ts:43-65]`).
- **Straggler Seeding**: Nodes missing explicit positions in the ledger are assigned deterministic ring positions via `seedMissingNodePositions` rather than collapsing to the origin (`[tests/graph-rename-labels.test.ts:67-120]`).

Sources: `components/graph-view.tsx:1-1700`, `tests/graph-view-filters.test.ts:1-70`, `tests/graph-rename-labels.test.ts:1-121`

---

# Page: Chain Table & Graph Editing

# Chain Table & Graph Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/api/chats/[id]/dismiss/route.ts](app/api/chats/[id]/dismiss/route.ts)
- [components/abort-turn-dialog.tsx](components/abort-turn-dialog.tsx)
- [components/attach-files-button.tsx](components/attach-files-button.tsx)
- [components/backdrop-dismiss.ts](components/backdrop-dismiss.ts)
- [components/chain-navigation.ts](components/chain-navigation.ts)
- [components/chain-table.tsx](components/chain-table.tsx)
- [components/delete-node-dialog.tsx](components/delete-node-dialog.tsx)
- [components/delete-session-dialog.tsx](components/delete-session-dialog.tsx)
- [components/delete-source-dialog.tsx](components/delete-source-dialog.tsx)
- [components/file-path-drop-zone.tsx](components/file-path-drop-zone.tsx)
- [components/menu-shell.tsx](components/menu-shell.tsx)
- [components/minimal-home.tsx](components/minimal-home.tsx)
- [components/notes-import.tsx](components/notes-import.tsx)
- [components/top-bar.tsx](components/top-bar.tsx)
- [docs/architecture.md](docs/architecture.md)
- [docs/getting-started.md](docs/getting-started.md)
- [src/server/dismissal-park.ts](src/server/dismissal-park.ts)
- [tests/chain-navigation-ui.test.tsx](tests/chain-navigation-ui.test.tsx)
- [tests/chain-navigation.test.ts](tests/chain-navigation.test.ts)
- [tests/composer-attach.test.tsx](tests/composer-attach.test.tsx)
- [tests/delete-node-dialog.test.tsx](tests/delete-node-dialog.test.tsx)
- [tests/file-path-drop-zone.test.tsx](tests/file-path-drop-zone.test.tsx)
- [tests/notes-import.test.tsx](tests/notes-import.test.tsx)
- [tests/render-chain-table.test.tsx](tests/render-chain-table.test.tsx)
- [tests/render-graph-chrome.test.tsx](tests/render-graph-chrome.test.tsx)
- [tests/render-minimal-home.test.tsx](tests/render-minimal-home.test.tsx)
- [tests/session-context.test.tsx](tests/session-context.test.tsx)

</details>



This page details the implementation of the chain table overlay, graph editing and node deletion dialogues, notes import workflows, and the graph context seeding mechanism used when initiating new learning sessions from graph selections.

---

## 1. Chain Table Overlay & Hierarchy

The chain table presents all reasoning chains within the knowledge graph inside a full-bleed surface overlay. It is implemented via `ChainTableBody` and `ChainTableOverlay` in `components/chain-table.tsx`. 

### Hierarchy and Layout
The surface organizes data into a three-level hierarchy, where each level is accessible via expansion toggles:
1. **Cluster (Birth Session):** Chains are grouped by the birth session of their conclusion (either a chat session or an imported notes source). Unnamed conclusion births are categorized under an unlabeled group [components/chain-table.tsx:88-98] and [tests/render-chain-table.test.tsx:107-115].
2. **Reasoning Chain:** Individual logical chains linking premises to conclusions [components/chain-table.tsx:71-72].
3. **Proposition Statements:** Expanding a chain reveals the direct proposition statement text of its constituent nodes [components/chain-table.tsx:15-22].

### The Chain Line and KaTeX Glyphs
Every proposition within a chain is styled as a faint-outlined chip. Premise connections utilize LaTeX logical conjunctions (`∧`), and conclusions are separated by logical implications (`⟹`) rendered via `LatexGlyph` (`components/latex-glyph.tsx`) using theme foreground formatting (`A ∧ B ⟹ C`) [components/chain-table.tsx:24-32].

### Sorting and Selection
- **Sorting:** All three columns (`name`, `props`, `created`) are sortable with direction toggles and an active column chevron indicator [components/chain-table.tsx:81-86].
- **Selection & Deletion:** Selection operates on flat node IDs via `chainsForSelection` [components/chain-table.tsx:71]. When items are selected, a floating bottom action bar appears (following the Google-Photos design pattern) providing options to clear selection or invoke full-death deletion [components/chain-table.tsx:39-49].

```mermaid
flowchart TD
    subgraph NaturalLanguage["User Interactions"]
        C1["Open Chain Table Overlay"]
        C2["Sort Columns / Search Query"]
        C3["Select Nodes & Trigger Delete"]
    end

    subgraph CodeSpace["Code Entities (components/chain-table.tsx)"]
        CB["ChainTableBody()"]
        TO["ChainTableOverlay()"]
        FS["chainsForSelection()"]
        FSCORE["fuzzyScore()"]
    end

    C1 --> TO
    TO --> CB
    C2 --> FSCORE
    C3 --> FS
```
*Sources: [components/chain-table.tsx:1-167](), [tests/render-chain-table.test.tsx:1-147]()*

---

## 2. Graph Management & Node Deletion Dialogs

Node deletion follows "full death" semantics, destroying the target node, all incident edges, referencing events, and position attributes [components/delete-node-dialog.tsx:13-18].

### Implementation & Data Flow
`DeleteNodeDialog` and its pure counterpart `DeleteNodeBody` are located in `components/delete-node-dialog.tsx`. They handle single-node canvas context-menu deletions as well as multi-node selections originating from the chain table.

- **Multi-Node Cap:** When deleting multiple nodes, names are capped at 8 with an auxiliary count suffix (`and K more`) [components/delete-node-dialog.tsx:71-81].
- **Conflict Handling (`409`):** If an extraction pipeline is currently active when a deletion is requested, the server responds with a `409 extraction_running` error. The UI translates this via `EXTRACTION_RETRY_LINE`: *"An extraction is running — try again when the activity dock drains."* [components/delete-node-dialog.tsx:10-100]

```mermaid
flowchart TB
    subgraph UI["UI Surface"]
        DND["DeleteNodeDialog()"]
        DNB["DeleteNodeBody()"]
    end

    subgraph API["API & Server State"]
        DEL_ROUTE["DELETE /api/graph/nodes"]
        EXT_CHECK["Extraction Pipeline Guard"]
    end

    DND --> DNB
    DNB -->|User Confirm| DEL_ROUTE
    DEL_ROUTE -->|Conflict 409| EXT_CHECK
    EXT_CHECK -->|Activity Drains| DNB
```
*Sources: [components/delete-node-dialog.tsx:1-160](), [tests/delete-node-dialog.test.tsx:1-129]()*

---

## 3. Notes Import & Minimal Home

The notes import utility handles raw Markdown ingestion (`.md`, `.markdown`, `.txt`) into the graph database. When rendering the UI without an active interactive canvas (`MinimalHome` in `components/minimal-home.tsx`), a quiet knowledge summary presents aggregate statistics (proposition counts, chain totals, session distributions, and imported note metrics) [components/minimal-home.tsx:32-82].

- **File Input & Ingestion:** Ingested files trigger ingestion pipelines via `useNotesImport` and post-process updates to refresh graph snapshots and import error boundaries [components/minimal-home.tsx:116-131].

```mermaid
flowgraph LR
    subgraph ImportWorkflow["Notes Import Pipeline"]
        N_INPUT["File Input Upload (.md/.txt)"]
        N_HOOK["useNotesImport()"]
        N_ROUTE["app/api/graph/import/route.ts"]
    end

    subgraph StateManagement["Home Presentation"]
        MIN_HOME["MinimalHome()"]
        K_SUM["KnowledgeSummary()"]
    end

    N_INPUT --> N_HOOK
    N_HOOK --> N_ROUTE
    N_ROUTE --> MIN_HOME
    MIN_HOME --> K_SUM
```
*Sources: [components/minimal-home.tsx:21-146](), [components/notes-import.tsx:1-86]() *

---

## 4. Graph Context Seeding of Sessions

When a user initiates a new chat session (particularly a practice or diagnostic drill) by selecting specific nodes from the knowledge graph, the application seeds the session context using a custom message type rather than concatenating text into prompt templates [tests/graph-context.test.ts:1-15].

### Core Functions & Data Structures
- **`newGraphContextMessage`**: Assembles a custom chat message (`customType: "graph-context"`) containing picked propositions and deriving relevant reasoning chains using `formatChainLine` [tests/graph-context.test.ts:47-59].
- **`toLlmMessages`**: Flattens the custom message structure into a standard wire-format user message so upstream LLM providers can read the initial context correctly [tests/graph-context.test.ts:67-73].
- **`initialPromptOwed`**: Determines whether the initial conversational prompt is still pending, ensuring scaffolding metadata is distinct from user dialogue [tests/graph-context.test.ts:88-104].
- **API Integration (`POST /api/chats`)**: Accepts `graphContext` payloads, injects the marker as `message[0]`, and resolves active chains directly from the live graph store [tests/graph-context.test.ts:108-142].

```mermaid
sequenceDiagram
    participant UI as Client UI / Picker
    participant API as POST /api/chats
    participant CORE as src/core/native-messages.ts
    participant STORE as chatStore / graphStore

    UI->>API: Send graphContext with picked node IDs
    API->>CORE: newGraphContextMessage(picks, chains)
    CORE-->>API: Return custom LhMessage (customType: graph-context)
    API->>STORE: Store marker as message[0]
    API-->>UI: Return session ID & record
```
*Sources: [tests/graph-context.test.ts:1-149]() *

---

# Page: Client UI

# Client UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [components/chat.tsx](components/chat.tsx)
- [components/composer.tsx](components/composer.tsx)
- [components/dictation.tsx](components/dictation.tsx)
- [components/question-dock.tsx](components/question-dock.tsx)
- [components/sidebar.tsx](components/sidebar.tsx)
- [electron/main.cjs](electron/main.cjs)
- [electron/preload.cjs](electron/preload.cjs)
- [tests/desktop-platform.test.ts](tests/desktop-platform.test.ts)
- [tests/file-path-preload.test.ts](tests/file-path-preload.test.ts)
- [tests/render-composer.test.tsx](tests/render-composer.test.tsx)

</details>



This page provides a high-level overview of the Next.js client architecture within the `learnharness` codebase. The client application acts as a single-page style interface embedded inside either standard browser windows or an Electron desktop shell. It handles state synchronization, markdown stream rendering, knowledge graph integration, interactive training docks, and global keyboard shortcuts.

For deep implementation details, see the child pages:
- [App Shell, Sidebar & Keyboard](#5.1)
- [Session Entry Surfaces](#5.2)
- [Chat Session View](#5.3)
- [Plan Diagrams](#5.4)
- [Artifacts & Job Cards](#5.5)
- [Settings UI & Model Picker](#5.6)

---

## Client UI Architecture & Layout Subsystems

The client UI is structured around a persistent layout shell (`SidebarProvider`) that maintains sidebar open states across page reloads via `localStorage` [components/sidebar.tsx:32-114](). Global keyboard event handlers capture commands at the window level using a pure action registry [src/core/keyboard.ts:57-88]() to drive navigation and shortcuts without component tight-coupling.

```mermaid
graph TD
    RootLayout["Root Layout"] --> SidebarProv["SidebarProvider\n[components/sidebar.tsx:98]"]
    SidebarProv --> AppShell["AppShell & Inline Sidebar\n[components/sidebar.tsx:27]"]
    SidebarProv --> KeyShortcuts["KeyboardShortcuts\n[components/keyboard-shortcuts.tsx:46]"]
    KeyShortcuts --> KeyRegistry["effectiveKeymap()\n[src/core/keyboard.ts:122]"]
    AppShell --> HomeSurface["Home Surface\n[app/page.tsx:10]"]
    AppShell --> NewSessionDraft["New Session Draft\n[app/chat/new/page.tsx:18]"]
    AppShell --> ChatView["Chat Session View\n[components/chat.tsx:1]"]
```
*Figure 1: Client UI subsystem mapping natural language architecture to code entities.*

Sources: `components/sidebar.tsx:32-114`, `components/sidebar.tsx:98`, `components/sidebar.tsx:27`, `components/keyboard-shortcuts.tsx:46`, `src/core/keyboard.ts:57-131`, `app/page.tsx:10-22`

---

## 5.1 App Shell, Sidebar & Keyboard

The app shell wraps all views with an inline, toggleable sidebar (`SidebarProvider`) that avoids modal focus theft and persists visibility states [components/sidebar.tsx:25-114](). Narrow-window behavior automatically collapses the sidebar below specified pixel thresholds (`SIDEBAR_AUTOCLOSE = 928`) and restores it when widened [components/sidebar.tsx:35-50](). Window-level keyboard listeners intercept key combinations (`KeyboardShortcuts`), suppressing default browser behaviors like Tab navigation while mapping custom shortcuts (`mod+b`, `mod+k`, `shift+tab`) to window events via a unified registry [components/keyboard-shortcuts.tsx:60-144](), [src/core/keyboard.ts:22-88](). Styling and visual tokens are governed by design variables defined in `app/globals.css` [app/globals.css:32-103]().

For details, see [App Shell, Sidebar & Keyboard](#5.1).

Sources: `components/sidebar.tsx:25-144`, `components/keyboard-shortcuts.tsx:60-144`, `src/core/keyboard.ts:22-88`, `app/globals.css:32-103`

---

## 5.2 Session Entry Surfaces

Session creation starts at entry surfaces such as the root home page (`HomePage`) [app/page.tsx:10-22]() and the draft creation view (`NewSessionPage`) [app/chat/new/page.tsx:18-30](). Sessions are sessionless until the first message is dispatched, at which point a chat record is initialized server-side with titles derived from user prompts [app/chat/new/page.tsx:8-17](). Setup dialogs and BYOK (Bring Your Own Key) model slot gates enforce configuration preconditions (`slotsConfigured`) before allowing interaction [app/page.tsx:15-20](), [app/chat/new/page.tsx:26]().

For details, see [Session Entry Surfaces](#5.2).

Sources: `app/page.tsx:10-22`, `app/chat/new/page.tsx:8-30`

---

## 5.3 Chat Session View

The chat view coordinates real-time server synchronization, transcript projections, and complex interaction docks via `Chat` [components/chat.tsx:1](). It houses state machines for quiz/probe/ask/explain workflows (`QuestionDock`) [components/question-dock.tsx:102](), an input composer supporting dictation mirror patterns (`ChatSessionComposer`, `Composer`, `enterAction`) [components/composer.tsx:24-40](), and robust markdown rendering pipelines utilizing streamdown, KaTeX math delimiters, and mermaid diagram overlays. 

```mermaid
graph TD
    ChatView["Chat Component\n[components/chat.tsx:1]"] --> TransProj["Transcript Projection\n[components/chat.tsx:11]"]
    ChatView --> QuestionDock["Question Dock\n[components/question-dock.tsx:102]"]
    ChatView --> Composer["ChatSessionComposer\n[components/composer.tsx:46]"]
    Composer --> EnterAction["enterAction()\n[components/composer.tsx:24]"]
    ChatView --> DictationBar["DictationBar & STT\n[components/dictation.tsx:96]"]
```
*Figure 2: Chat Session View sub-components mapping layout elements to code structures.*

For details, see [Chat Session View](#5.3).

Sources: `components/chat.tsx:1`, `components/question-dock.tsx:102`, `components/composer.tsx:24-46`, `components/dictation.tsx:96`

---

## 5.4 Plan Diagrams

Plans are rendered via a Directed Acyclic Graph (DAG) layout engine that projects hierarchical execution trees, milestone dependencies, and marginalia. Components such as `PlanBlock` [components/plan-block.tsx:51]() and `PlanPopup` render execution steps and node states directly within the client interface alongside marginalia containers [components/plan-window.tsx:52]().

For details, see [Plan Diagrams](#5.4).

Sources: `components/plan-block.tsx:51`, `components/plan-window.tsx:52`, `src/core/keyboard.ts:43-54`

---

## 5.5 Artifacts & Job Cards

The artifacts layer manages dispatch, job execution, tool calls, visual renders, demos, and live steering cards (`LiveToolCard`, `SubagentSteerCard`, `AnsweredCard`) [components/chat.tsx:21-26](). These interactive UI cards present background execution results and subagent outputs within dedicated routes and expandable panels.

For details, see [Artifacts & Job Cards](#5.5).

Sources: `components/chat.tsx:21-26`, `components/sidebar.tsx:55-70`

---

## 5.6 Settings UI & Model Picker

The settings interface centralizes configuration management across agent behaviors, API keys, keyboard map overrides, and appearance themes through `SettingsDialog` [components/settings/settings-dialog.tsx:15](). It provides a model selection control backed by pricing resolution and cost summaries.

For details, see [Settings UI & Model Picker](#5.6).

Sources: `components/sidebar.tsx:15-18`, `components/settings/settings-dialog.tsx:15`, `src/core/keyboard.ts:95-144`

---

# Page: App Shell, Sidebar & Keyboard

# App Shell, Sidebar & Keyboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chats/[id]/route.ts](app/api/chats/[id]/route.ts)
- [app/api/chats/route.ts](app/api/chats/route.ts)
- [app/chat/[id]/page.tsx](app/chat/[id]/page.tsx)
- [app/globals.css](app/globals.css)
- [app/settings/page.tsx](app/settings/page.tsx)
- [components/keyboard-shortcuts.tsx](components/keyboard-shortcuts.tsx)
- [components/settings/appearance.tsx](components/settings/appearance.tsx)
- [components/sidebar.tsx](components/sidebar.tsx)
- [docs/keyboard.md](docs/keyboard.md)
- [electron/main.cjs](electron/main.cjs)
- [electron/preload.cjs](electron/preload.cjs)
- [src/core/keyboard.ts](src/core/keyboard.ts)
- [src/server/chats.ts](src/server/chats.ts)
- [tests/desktop-platform.test.ts](tests/desktop-platform.test.ts)
- [tests/file-path-preload.test.ts](tests/file-path-preload.test.ts)
- [tests/job-delivery-recovery.test.ts](tests/job-delivery-recovery.test.ts)
- [tests/keyboard-layout-rebind.test.tsx](tests/keyboard-layout-rebind.test.tsx)
- [tests/keyboard-layout.test.ts](tests/keyboard-layout.test.ts)
- [tests/render-sidebar.test.tsx](tests/render-sidebar.test.tsx)

</details>



## Purpose and Scope
This page documents the client-side architectural shell of LearnHarness. It covers the root provider hierarchy, the toggleable sidebar (`SidebarProvider`), application styling and design tokens (`globals.css`), the global keyboard shortcut registry and event dispatcher (`KeyboardShortcuts`, `src/core/keyboard.ts`), and Electron desktop integration bridges (`electron/main.cjs`, `electron/preload.cjs`).

Sources: [components/sidebar.tsx:26-96](), [app/globals.css:1-30](), [components/keyboard-shortcuts.tsx:1-45](), [src/core/keyboard.ts:1-20]()

---

## 1. App Shell, Sidebar & State Topology

The application shell is structured around a strict provider tree mounted in the root layout. It manages persistent session drawers, zoom synchronization, and Electron platform integration.

```mermaid
graph TD
    Root["RootLayout (app/layout.tsx)"] --> SidebarProvider["SidebarProvider (components/sidebar.tsx)"]
    SidebarProvider --> AppShell["AppShell / Page Content"]
    SidebarProvider --> LocalStorage["localStorage (lh:sidebar-open)"]
    SidebarProvider --> ElectronBridge["window.lh (electron/preload.cjs)"]
```
*Figure 1: Natural Language Space to Code Entity Space — Sidebar Provider and Electron Bridge*

Sources: [components/sidebar.tsx:98-147](), [electron/preload.cjs:41-106]()

### Sidebar Provider and Narrow-Window Autoclose
The sidebar is an inline, toggleable drawer persisting its open state across reloads via `localStorage` under `STORAGE_KEY` (`lh:sidebar-open`) [components/sidebar.tsx:33-33](), [components/sidebar.tsx:133-135](). 

It implements a narrow-window responsiveness rule to prevent layout squeezing below `SIDEBAR_AUTOCLOSE` (928px) [components/sidebar.tsx:54-54](). When running inside the Electron shell (`IS_ELECTRON`), a window resize below 928px automatically hides the sidebar without overwriting the user's explicit preference [components/sidebar.tsx:41-50](), [components/sidebar.tsx:144-147](). Expanding the sidebar while narrow invokes `window.lh.expandWindow()` [components/sidebar.tsx:43-47](), [electron/preload.cjs:80-80]().

Sources: [components/sidebar.tsx:26-147](), [electron/main.cjs:42-44]()

---

## 2. The Skin & Design Tokens (`globals.css`)

The visual presentation layer is defined in `app/globals.css` using Tailwind CSS v4 custom variants and design tokens [app/globals.css:1-169](). 

### Mathematical Rhythmic Scaling & Tokens
- **Spacing Scale**: Tailwind's built-in 0.25rem (4px) grid governs padding, margins, and gaps.
- **Radii Ladder**: Multiples of the 4px base (`--radius-sm: 4px`, `--radius-md: 8px`, `--radius-lg: 12px`, `--radius-xl: 16px`) [app/globals.css:152-157]().
- **Typography Ladder**: A declared modular font sizing scale where each size token carries an explicit line-height (e.g., `--text-sm: 12.5px`, `--text-base: 14px`, `--text-lg: 16px`) [app/globals.css:138-151]().

### The No-Ring Law
To prevent conflicting focus states between pointer clicks and keyboard navigation, default browser focus outlines are globally disabled (`*:focus, *:focus-visible { outline: none; }`) [app/globals.css:18-28](). Surfaces manage their own hover, active, and selection indicators.

Sources: [app/globals.css:1-169]()

---

## 3. Global Keyboard Shortcut Engine & Registry

Global keyboard handling is centralized in `src/core/keyboard.ts` (the pure logic registry and effective keymap resolution) and `components/keyboard-shortcuts.tsx` (the React window-level event listener) [components/keyboard-shortcuts.tsx:1-146](), [src/core/keyboard.ts:1-150]().

```mermaid
graph TD
    WindowKeyDown["window.addEventListener('keydown') (components/keyboard-shortcuts.tsx)"] --> CheckTab["e.key === 'Tab'"]
    CheckTab -->|Yes| SuppressTab["e.preventDefault() & Shift+Tab / Tab dispatch"]
    CheckTab -->|No| CheckEsc["e.key === 'Escape'"]
    CheckEsc -->|Yes| LayeredEsc["cheatOpen -> isDictationActive -> abortTurn"]
    CheckEsc -->|No| ExtractBinding["actionForBinding(eventBinding(e)) (src/core/keyboard.ts)"]
    ExtractBinding --> RegistryMatch["Effective Keymap Lookup"]
    RegistryMatch --> CheckTyping["isTypingSurface(e) && !mod/alt"]
    CheckTyping -->|Blocked| Return["No-op"]
    CheckTyping -->|Allowed| Dispatch["window.dispatchEvent(lh:kbd-<action>)"]
```
*Figure 2: Natural Language Space to Code Entity Space — Keyboard Dispatch Pipeline*

Sources: [components/keyboard-shortcuts.tsx:60-145](), [src/core/keyboard.ts:121-136]()

### Keymap Registry and Overrides
The registry defines actions in `KEYBOARD_ACTIONS` [src/core/keyboard.ts:57-88](), supporting user overrides stored in `localStorage` under `lh:keymap` via `loadOverrides()` and `saveOverrides()` [src/core/keyboard.ts:90-119](). The live map is resolved via `effectiveKeymap()` [src/core/keyboard.ts:121-131]().

### Keyboard Behavioral Rules
- **Tab is Dead**: Plain `Tab` keypresses are intercepted and suppressed app-wide (`e.preventDefault()`), while `Shift+Tab` triggers `lh:kbd-cycle-thinking` and plain `Tab` cycles active text fields (`lh:kbd-cycle-fields`) [components/keyboard-shortcuts.tsx:66-77]().
- **Layered Escape**: `Escape` dismissal follows a strict hierarchy: cheat sheet overlay -> dictation cancellation (`lh:kbd-cancel-dictation`) -> turn abort (`lh:kbd-abort-turn`) [components/keyboard-shortcuts.tsx:79-105]().
- **Typing Guards**: Within typing surfaces (`isTypingSurface(e)`), bare shortcut keys are suppressed; only modifier combinations (`mod`, `alt`) trigger registry actions [components/keyboard-shortcuts.tsx:114-114]().

Sources: [components/keyboard-shortcuts.tsx:46-146](), [src/core/keyboard.ts:57-136](), [docs/keyboard.md:1-66]()

---

## 4. Desktop Integration & Preload Bridge

When running inside Electron (`electron/main.cjs`), the renderer communicates with the main process exclusively through the context-isolated preload bridge (`electron/preload.cjs`) [electron/preload.cjs:1-32](). 

Key APIs exposed under `window.lh`:
- `platform`: OS identifier (`darwin`, `win32`, `linux`) for native window control gutters [electron/preload.cjs:42-42]()
- `expandWindow()`: Resizes the Electron window to meet the sidebar auto-close threshold (928px) [electron/preload.cjs:80-80]()
- `onZoom(cb)` / `getZoom()`: Subscribes to zoom factor updates to maintain physical traffic-light alignment (`--lh-zoom`) [electron/preload.cjs:81-86]()
- `chatgpt` / `subscriptions`: IPC control bridges for authentication and subscription sessions [electron/preload.cjs:51-79]()

Sources: [electron/main.cjs:27-44](), [electron/preload.cjs:1-106]()

---

# Page: Session Entry Surfaces

# Session Entry Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/chat/new/page.tsx](app/chat/new/page.tsx)
- [app/page.tsx](app/page.tsx)
- [components/home.tsx](components/home.tsx)
- [components/new-session.tsx](components/new-session.tsx)
- [components/opening-prompt.ts](components/opening-prompt.ts)
- [components/settings/agent-section.tsx](components/settings/agent-section.tsx)
- [components/settings/settings-dialog.tsx](components/settings/settings-dialog.tsx)
- [components/setup-cta.tsx](components/setup-cta.tsx)
- [components/setup-dialog.tsx](components/setup-dialog.tsx)
- [components/start-session.ts](components/start-session.ts)
- [scripts/smoke-opening-prompt.mjs](scripts/smoke-opening-prompt.mjs)
- [src/agent/subagents/submit-agent.ts](src/agent/subagents/submit-agent.ts)
- [tests/opening-delivery.test.ts](tests/opening-delivery.test.ts)
- [tests/opening-prompt.test.ts](tests/opening-prompt.test.ts)
- [tests/render-new-session.test.tsx](tests/render-new-session.test.tsx)
- [tests/zero-keys.test.tsx](tests/zero-keys.test.tsx)

</details>



## Purpose and Scope
This page documents the technical implementation of LearnHarness session entry surfaces, covering the home canvas view, the sessionless draft view at `/chat/new`, composer action toolbars, BYOK (Bring Your Own Key) security gates, and the multi-stage `SetupDialog` workflow. These surfaces coordinate user input, pre-flight model validation, and the transition from session-free state to persistent graph-backed chat records.

Sources: `[components/home.tsx:17-32]`, `[components/new-session.tsx:21-31]`, `[components/setup-dialog.tsx:2-33]`

---

## 1. Home Surface & Topic Submission

The home view is anchored by `Home` (`[components/home.tsx:23-32]()`) which is rendered server-side via `HomePage` (`[app/page.tsx:10-22]()`). It operates under a full-bleed graph canvas or minimal view, depending on the user's graph rendering settings resolved via `resolveSettings` (`[app/page.tsx:18-18]()`).

The input system utilizes a local `topicRef` mirror (`[components/home.tsx:37-39]()`) alongside a React state `topic` variable. This dual-reference design prevents race conditions during active voice dictation (`useDictation`, `[components/home.tsx:56-64]()`), ensuring that keyboard or automated submissions read the complete finalized buffer.

### Topic Submission Flow

Title: "Home Topic Submission Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User types topic or speaks via dictation"] --> B["User presses Enter or clicks Send"]
    end
    subgraph "Code Entity Space"
        B --> C["Home.start() [components/home.tsx:106-112]"]
        C --> D{"dictation.active? [components/home.tsx:107-107]"}
        D -- Yes --> E["dictation.finish().then() [components/home.tsx:111-111]"]
        D -- No --> F["Home.begin() [components/home.tsx:113-149]"]
        E --> F
        F --> G{"configured? [components/home.tsx:118-118]"}
        G -- No --> H["setSetupOpen(true) [components/home.tsx:119-119]"]
        G -- Yes --> I{"zeroKeys || strongKeyless? [components/home.tsx:129-129]"}
        I -- Yes --> H
        I -- No --> J["fetch('/api/chats', POST) [components/home.tsx:136-148]"]
        J --> K["router.push(chatId) [components/home.tsx:149-149]"]
    end
```
Sources: `[components/home.tsx:106-149]`, `[components/setup-cta.tsx:42-101]`

When a user submits a prompt, `begin()` validates configuration status and key presence before transmitting a `POST` request to `/api/chats` (`[components/home.tsx:136-148]()`). If practice mode is enabled (`mode === "practice"`), graph context propositions (`practiceProps`) are included in the creation payload (`[components/home.tsx:143-146]()`).

Sources: `[components/home.tsx:23-149]`, `[app/page.tsx:10-22]`

---

## 2. Sessionless Draft View (`/chat/new`)

The route `/chat/new` provides a sessionless draft view managed by `NewSessionPage` (`[app/chat/new/page.tsx:18-30]()`) and implemented via `DraftShell` and `startDraftSession` (`[components/new-session.tsx:43-112]()`). No chat record is created in the database until the learner submits their first message.

### Create-on-Send Contract

Title: "Draft Session Creation Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User enters initial message in /chat/new"] --> B["User triggers send action"]
    end
    subgraph "Code Entity Space"
        B --> C["DraftShell.handleSend() [components/new-session.tsx:134-140]"]
        C --> D["startDraftSession(text, fetchLike, mode, picks) [components/new-session.tsx:43-68]"]
        D --> E["POST /api/chats [components/new-session.tsx:55-63]"]
        E --> F["Server returns { id } [components/new-session.tsx:64-64]"]
        F --> G["Returns redirect target: /chat/id?prompt=text [components/new-session.tsx:67-67]"]
    end
```
Sources: `[components/new-session.tsx:43-68]`, `[tests/render-new-session.test.tsx:27-50]`

The draft view's model control binds directly to the strong slot (`[components/new-session.tsx:28-30]()`). The server automatically stamps the newborn session from this strong slot configuration upon record creation, avoiding explicit settings PUT requests during initialization (`[components/new-session.tsx:65-66]()`).

Sources: `[components/new-session.tsx:21-112]`, `[app/chat/new/page.tsx:18-30]`, `[tests/render-new-session.test.tsx:27-112]`

---

## 3. Composer Actions & Node Picker Control

Home and draft surfaces share a unified action row component, `ComposerActions` (`[components/composer-actions.tsx:8-19]()`), which coordinates picker elements and setup triggers (`[tests/composer-actions.test.tsx:18-54]()`).

| Component | Purpose | Key Props / Behavior |
| :--- | :--- | :--- |
| `ComposerActions` | Wraps picker controls and setup CTAs into a flexible flexbox row. | `picker`, `setup`. Aligns left if picker exists, centered otherwise (`[components/composer-actions.tsx:8-19]()`). |
| `NodePickerControl` | Renders the practice node selection chip and clear button. | `count`, `onOpen`, `onClear`. Switches between dashed unselected state and solid count badge (`[components/composer-actions.tsx:23-56]()`). |

Sources: `[components/composer-actions.tsx:1-56]`, `[tests/composer-actions.test.tsx:1-87]`

---

## 4. BYOK Gates & Setup CTAs

Before session creation can proceed, the application verifies provider API keys and model configurations. The BYOK gate subsystem relies on two primary truth hooks:

1. `useZeroKeys`: Evaluates `/api/keys` via `hasProviderKey` to determine if *any* model-provider key exists (`[components/setup-cta.tsx:30-59]()`). Tool keys (such as `DEEPGRAM_API_KEY`) are explicitly filtered out since they unlock no language models (`[tests/zero-keys.test.tsx:40-43]()`).
2. `useStrongKeyless`: Evaluates the model catalog (`[components/setup-cta.tsx:85-101]()`) to verify whether the strong tier slot is pinned to a provider whose API key has been removed (`[tests/zero-keys.test.tsx:144-164]()`).

When either check evaluates to true, the UI suppresses normal submission and presents the `ZeroKeysPill` or setup CTA (`[components/home.tsx:129-131]`, `[components/setup-cta.tsx:64-76]()`).

Sources: `[components/setup-cta.tsx:1-101]`, `[tests/zero-keys.test.tsx:1-164]`

---

## 5. First-Run Setup Dialog

The `SetupDialog` component (`[components/setup-dialog.tsx:2-33]()`) handles first-run configuration and key provisioning. It determines its initial view via `setupStage` (`[components/setup-dialog.tsx:72-77]()`):

* **Stage 1 (`keys`)**: Triggered when no provider keys are present (`[components/setup-dialog.tsx:75-76]()`). Renders `SetupKeysBody`, featuring a provider dropdown selector (`ProviderMenuList`) and an inline API key paste input (`[components/setup-dialog.tsx:118-147]`, `[tests/zero-keys.test.tsx:75-111]()`).
* **Stage 2 (`pickers`)**: Triggered once keys are established. Renders the tier assignment controls for **Strong**, **Cheap**, and **Vision** slots over the federated model catalog (`[components/setup-dialog.tsx:23-28]()`).

Prefilling of model slots and reasoning effort levels is managed by pure utility functions `prefillFromSlots` and `prefillLevelFromPin` (`[components/setup-dialog.tsx:84-109]()`).

Sources: `[components/setup-dialog.tsx:1-589]`, `[tests/setup-dialog-interaction.test.tsx:1-186]`

---

# Page: Chat Session View

# Chat Session View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat.tsx](components/chat.tsx)
- [components/composer.tsx](components/composer.tsx)
- [components/dictation.tsx](components/dictation.tsx)
- [components/question-dock.tsx](components/question-dock.tsx)
- [components/session-core.ts](components/session-core.ts)
- [components/session.ts](components/session.ts)
- [src/core/contracts/chat.ts](src/core/contracts/chat.ts)
- [src/core/input-events.ts](src/core/input-events.ts)
- [src/core/native-messages.ts](src/core/native-messages.ts)
- [src/core/view.ts](src/core/view.ts)
- [tests/practice-record.test.ts](tests/practice-record.test.ts)
- [tests/render-composer.test.tsx](tests/render-composer.test.tsx)
- [tests/session-core.test.ts](tests/session-core.test.ts)

</details>



The Chat Session View is the primary interactive workspace in LearnHarness where learners converse with the AI teacher, navigate transcripts, submit answers, interact with practice surfaces, and synchronize session state with the server [components/chat.tsx:1-141](). It integrates the client-side state machine with server-sent event (SSE) streams, transcript projection, and reactive UI overlays.

As a parent page, this document provides a high-level overview of the chat subsystem. Detailed breakdowns of component mechanics are covered in the following child pages:
- [Question Dock & Answered Cards](#5.3.1)
- [Composer & Dictation](#5.3.2)
- [Markdown, Math & Reasoning Rendering](#5.3.3)
- [Practice Surface & Thinking Blocks](#5.3.4)
- [Session Navigation & Find](#5.3.5)

Sources: [components/chat.tsx:1-141](), [components/session.ts:1-152]()

---

## Session Core & View Projection

The chat view relies on a pure state machine core (`SessionModel`) decoupled from React, paired with a React hook adapter (`useChatSession`) and a deterministic client-side transcript projector (`projectView`) [components/session-core.ts:1-183](), [components/session.ts:1-152](), [src/core/view.ts:1-128](). Every turn is executed as a server-side background process. The client sends discrete input events (`ChatInput`) and consumes verbatim `AgentEvent` SSE streams to project a continuous document containing step separators, text blocks, inline artifacts, and question cards.

```mermaid
graph TD
  UserAction["UserAction"] -->|Calls| SessionModelSend["SessionModel.send()"]
  SessionModelSend -->|POST| ApiChat["POST_api_chat"]
  ApiChat -->|Server Turn Engine| PersistTurn["persistTurn()"]
  PersistTurn -->|SSE Stream| SseStream["GET_api_chats_stream"]
  SseStream -->|Parses| SseEvents["sseEvents()"]
  SseEvents -->|Projects| ProjectView["projectView()"]
  ProjectView --> RenderedUI["RenderedTranscript"]

  subgraph "Code Entity Space"
    SessionModelSend -.->|Defined in| SC["components/session-core.ts:1-183"]
    SseEvents -.->|Defined in| SC
    ProjectView -.->|Defined in| VW["src/core/view.ts:1-128"]
    UseSession -.->|Defined in| SH["components/session.ts:1-152"]
  end
```

Sources: [components/session-core.ts:1-183](), [components/session.ts:1-152](), [src/core/view.ts:1-128]()

---

## Question Dock & Answered Cards

The question dock replaces the standard chat composer when the teacher invokes a quiz, probe, ask, or explain tool [components/question-dock.tsx:1-116](). It manages the interaction state machine, confidence rails, and the "Your thinking" field. Once submitted, questions render as immutable `AnsweredCard` components containing graded marks, explanation panels, and captured reasoning.

For details, see [Question Dock & Answered Cards](#5.3.1).

Sources: [components/question-dock.tsx:1-116](), [components/chat.tsx:23-24]()

---

## Composer & Dictation

The bottom band of the session view houses either the chat composer or a docked question/practice interface [components/composer.tsx:46-101](). The composer supports enter-submits keymaps, shift-enter newlines, focus hygiene, and real-time speech-to-text dictation integration via the dictation mirror pattern [components/dictation.tsx:1-86]().

For details, see [Composer & Dictation](#5.3.2).

Sources: [components/composer.tsx:46-101](), [components/dictation.tsx:1-86]()

---

## Markdown, Math & Reasoning Rendering

Streaming assistant messages and tool outputs pass through specialized rendering pipelines [components/chat.tsx:16-19](). This includes streamdown overrides, KaTeX mathematical block and inline delimiters, mermaid diagram overlays, and structured reasoning/tool-part collapsible components.

For details, see [Markdown, Math & Reasoning Rendering](#5.3.3).

Sources: [components/chat.tsx:16-19]()

---

## Practice Surface & Thinking Blocks

Practice surfaces handle problem-solving loops (`ProblemCard`, `ConcludeCard`) and specialized thinking blocks [components/chat.tsx:60-62](). The reading-thinking field captures intermediate cognitive steps before answer submission, separated by phase dividers along the timeline [components/chat.tsx:66-88]().

For details, see [Practice Surface & Thinking Blocks](#5.3.4).

Sources: [components/chat.tsx:60-88]()

---

## Session Navigation & Find

Long-running chat sessions utilize in-session navigation controls, find-in-session search filters, compaction cut/moment dividers representing summarized history windows, and robust escape-key layering with backdrop dismiss mechanics [components/chat.tsx:58-69]().

For details, see [Session Navigation & Find](#5.3.5).

Sources: [components/chat.tsx:58-69]()

---

## Dock Overlay & Height Morphing Mechanics

The chat view coordinates dock geometry, sticky scrolling, and the WAAPI height-morph trigger using `dockStateKey` [components/chat.tsx:30-32](). The container seamlessly transitions between expanded forms and collapsed bars without losing half-composed input state [components/question-dock.tsx:58-61]().

```mermaid
graph TD
  ScrollEvent["UserScrollOrFocus"] --> EvaluateDock["EvaluateDockState"]
  EvaluateDock -->|Reads| DockStateKey["dockStateKey()"]
  DockStateKey -->|Key Changes| WaapiMorph["WAAPIHeightMorphAnimation"]
  DockStateKey -->|Key Stable| DirectDOM["DirectDOMMeasurement"]
  WaapiMorph --> AdjustScroll["AdjustScrollTail"]
  DirectDOM --> AdjustScroll

  subgraph "Code Entity Space"
    DockStateKey -.->|Defined in| DSK["components/dock-state-key.ts:1-18"]
    EvaluateDock -.->|Renders in| ChatComp["components/chat.tsx:1-141"]
  end
```

Sources: [components/chat.tsx:1-141](), [components/dock-state-key.ts:1-18]()

---

# Page: Question Dock & Answered Cards

# Question Dock & Answered Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/answered-card.tsx](components/answered-card.tsx)
- [components/chat.tsx](components/chat.tsx)
- [components/composer.tsx](components/composer.tsx)
- [components/dictation.tsx](components/dictation.tsx)
- [components/practice-cards.tsx](components/practice-cards.tsx)
- [components/practice-dock.tsx](components/practice-dock.tsx)
- [components/question-dock.tsx](components/question-dock.tsx)
- [components/thinking-block.tsx](components/thinking-block.tsx)
- [src/core/pending.ts](src/core/pending.ts)
- [tests/pending-authority.test.ts](tests/pending-authority.test.ts)
- [tests/pending-question-form.test.tsx](tests/pending-question-form.test.tsx)
- [tests/render-cards.test.tsx](tests/render-cards.test.tsx)
- [tests/render-composer.test.tsx](tests/render-composer.test.tsx)
- [tests/render-practice-surface.test.tsx](tests/render-practice-surface.test.tsx)
- [tests/reveal-arrival.test.ts](tests/reveal-arrival.test.ts)

</details>



### Purpose and Scope
This section covers the technical architecture of the interactive question components within the client UI. The **Question Dock** acts as a dynamic replacement for the standard chat composer when the agent invokes structured pedagogical probes, quizzes, explain prompts, or user queries (`quiz`, `probe`, `ask_user_question`, `explain`, `recall`) [components/question-dock.tsx:64-66](). Once submitted, these interactions render as permanent historical ledger entries via the **AnsweredCard** component [components/answered-card.tsx:23-24]().

---

## 1. Interaction State Machines & Tool Types

The question dock manages multiple interaction modes depending on the tool name emitted by the agent model. The component maps incoming tool execution payloads into canonical categories (`quiz`, `explain`, `ask`) [components/question-dock.tsx:121-134]() while preserving the tool's original identity for presentation labels [components/question-dock.tsx:117]().

```mermaid
graph TD
    A["AgentToolCall"] --> B{{"canonical === 'quiz'?"}}
    B -->|Yes| C["parseQuizInput(input)"]
    B -->|No| D{{"canonical === 'explain'?"}}
    D -->|Yes| E["parseExplainInput(input)"]
    D -->|No| F["parseAskInput(input)"]
    
    C --> G["QuestionDockForm"]
    E --> G
    F --> G
    
    G --> H["LearnerSelection"]
    H --> I["buildAnswer()"]
    I --> J["addToolOutputServerSync"]
    J --> K["AnsweredCard"]

    subgraph "Code Entity Space"
    C["parseQuizInput"]
    E["parseExplainInput"]
    F["parseAskInput"]
    G["QuestionDock"]
    I["buildAnswer"]
    K["AnsweredCard"]
    end
```
*Sources: [components/question-dock.tsx:112-164](), [src/core/question-core.ts:1-18](), [tests/render-cards.test.tsx:140-167]()*

The state machine handles collapsible bar transformations (`QuestionDockBar`) when the learner scrolls away or when an unrevealed teach-phase check awaits interaction [components/question-dock.tsx:64-75](). The expanded form remains mounted in the DOM (hidden via CSS classes rather than unmounted) to ensure half-completed selections survive scroll navigation [components/question-dock.tsx:58-61](). If parsing fails, the dock safely falls back to `MalformedQuestion` [components/question-dock.tsx:135-137]().

Sources: [components/question-dock.tsx:59-164](), [tests/render-cards.test.tsx:140-167]()

---

## 2. The Thinking Field & Learner Voice

The question dock embeds a labeled reasoning canvas known as the **Thinking Field** (`YOUR THINKING`), functioning as the transfer channel for meta-cognitive feedback [components/question-dock.tsx:43-49](). Unlike the chat composer where `Enter` submits text, the thinking field treats `Enter` as a newline insertion (`⇧↵ newline`) and requires explicit button clicks for submission, encouraging unstructured brain-dumping during problem-solving [tests/render-cards.test.tsx:146-153]().

```mermaid
graph TD
    A["QuestionDockFormMount"] --> B["EvaluatePhase"]
    B -->|ProbePhase| C["ProbeThinkingField"]
    B -->|TeachPhase| D["TeachThinkingField"]
    C --> E["DictationClaimIntegration"]
    D --> E
    E --> F["SubmitAnswerAction"]

    subgraph "Code Entity Space"
    C["QuestionDockForm"]
    D["QuestionDockForm"]
    E["useDictationTarget"]
    F["onSubmit"]
    end
```
*Sources: [components/question-dock.tsx:42-57](), [tests/render-cards.test.tsx:146-153](), [components/answered-card.tsx:48-55]*

The thinking field scales dynamically according to the session phase (`phase = "probe"` vs `phase = "teach"`) [components/question-dock.tsx:87-89](). Dictation support (`dictationClaim`) allows speech-to-text integration, deferring speech focus during unrevealed reading pauses [components/question-dock.tsx:90-94](). Compaction states (`compactionRunning`) disable submission when server-side compaction gates are active [components/question-dock.tsx:95-99]().

Sources: [components/question-dock.tsx:42-88](), [tests/render-cards.test.tsx:140-153]()

---

## 3. Confidence Rail & Selection Models

When answering questions, learners interact with option lists and confidence metrics. Single-select and multi-select options are normalized through pure utility functions in `src/core/question-core.ts` [src/core/question-core.ts:25-72]().

```mermaid
graph TD
    A["RawToolArguments"] --> B["normalizeOptions"]
    B --> C["resolveCorrect"]
    C --> D["ConfidenceRail"]
    D --> E["toggleOption / toggleOther"]
    E --> F["buildAnswer"]

    subgraph "src/core/question-core.ts"
    B["normalizeOptions"]
    C["resolveCorrect"]
    E["toggleOption"]
    F["buildAnswer"]
    end
```
*Sources: [src/core/question-core.ts:25-156](), [components/question-dock.tsx:10-38](), [components/confidence-rail.tsx:1-40]*

- **Confidence Rail**: Provides discrete certainty stops (`CONFIDENCE_STOPS`) linked to color mappings (`CONFIDENCE_COLORS`, `confidenceRailStyle`) [components/question-dock.tsx:16-17](), [components/confidence-rail.tsx:41]().
- **Other Option Row**: Implements an editable inline text input alongside standard options (`toggleOther`), allowing custom answers without discarding selected radio/checkbox states [components/question-dock.tsx:27-28]().

Sources: [src/core/question-core.ts:25-72](), [components/question-dock.tsx:10-38]()

---

## 4. Answered Rendering & Grading (`AnsweredCard`)

Once a question output is submitted via `addToolOutput`, the UI renders an immutable `AnsweredCard` projection reflecting the historical outcome [components/answered-card.tsx:23-24]().

```mermaid
graph TD
    A["SavedAnswerData"] --> B["answerForPresentation"]
    B --> C{{"isQuiz / isExplain / isAsk"}}
    C -->|Quiz| D["GlyphMark Check/X"]
    C -->|Ask| E["Plain Accent Record"]
    C -->|Explain| F["Model Graded Reveal"]
    D --> G["ThinkingBlock Lift"]
    E --> G
    F --> G

    subgraph "Code Entity Space"
    B["answerForPresentation"]
    D["GlyphMark"]
    G["ThinkingBlock"]
    end
```
*Sources: [components/answered-card.tsx:23-57](), [tests/render-cards.test.tsx:81-138]()*

| Question Type | Grading Behavior | Visual Indication |
| :--- | :--- | :--- |
| **Quiz** | Graded locally against `correctIndices` | Green/Red border highlights, `GlyphMark` check/cross SVG icons [components/answered-card.tsx:34-37](), [components/answered-card.tsx:120-132]() |
| **Ask** | Ungraded preference collection | Standard accent borders, no verdict chips [components/answered-card.tsx:17-18]() |
| **Explain / Recall** | Graded subsequently by model response | Revelation of committed correct answers without client-side verdict chips [components/answered-card.tsx:19-21]() |

The `AnsweredCard` also elevates pre-question reasoning by projecting lifted `readingThinking` content into a unified `ThinkingBlock` located directly above the card component [components/answered-card.tsx:55-57]().

Sources: [components/answered-card.tsx:1-153](), [tests/render-cards.test.tsx:81-138]()

---

# Page: Composer & Dictation

# Composer & Dictation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat.tsx](components/chat.tsx)
- [components/composer.tsx](components/composer.tsx)
- [components/dictation-language.tsx](components/dictation-language.tsx)
- [components/dictation-preference.ts](components/dictation-preference.ts)
- [components/dictation.tsx](components/dictation.tsx)
- [components/file-path-chip.tsx](components/file-path-chip.tsx)
- [components/path-input-dom.ts](components/path-input-dom.ts)
- [components/path-input.tsx](components/path-input.tsx)
- [components/question-dock.tsx](components/question-dock.tsx)
- [src/core/file-paths.ts](src/core/file-paths.ts)
- [tests/dictation-flow.test.tsx](tests/dictation-flow.test.tsx)
- [tests/dictation-language.test.ts](tests/dictation-language.test.ts)
- [tests/dictation-picker.test.tsx](tests/dictation-picker.test.tsx)
- [tests/dictation-preference.test.ts](tests/dictation-preference.test.ts)
- [tests/file-path-chip.test.tsx](tests/file-path-chip.test.tsx)
- [tests/file-paths.test.ts](tests/file-paths.test.ts)
- [tests/path-input.test.tsx](tests/path-input.test.tsx)
- [tests/render-composer.test.tsx](tests/render-composer.test.tsx)

</details>



## Purpose & Scope
This page details the implementation of the chat composer textarea, the `enterAction` decision state machine, file path chips (`FilePathChip`, `PathText`), the DOM path input manipulation core (`components/path-input-dom.ts`), the voice dictation streaming architecture (`components/dictation.tsx`), the dictation language picker (`components/dictation-language.tsx`), and the window-level focus hygiene/enter-submits mechanics.

---

## 1. The Chat Composer & `enterAction` State Machine

The chat composer manages text entry, dynamic button rendering (Send vs. Stop vs. Next Problem), and action routing via `enterAction` [components/composer.tsx:24-37](). 

The `enterAction` function evaluates session state (`busy`, `canSend`, `nextProblem`) to determine the exact intent of a carriage return or primary button click:
* **`busy` with text (`canSend: true`)**: Resolves to `"send"`, allowing live instruction steering [components/composer.tsx:35]().
* **`busy` without text (`canSend: false`)**: Resolves to `"stop"` to abort the active stream [components/composer.tsx:35]().
* **Idle with text (`canSend: true`)**: Resolves to `"send"` [components/composer.tsx:36]().
* **Practice pause (`nextProblem: true`)**: Resolves to `"next"` on an empty composer, providing a keyboard-first move-on signal [components/composer.tsx:37]().
* **Default idle**: Resolves to `"none"` [components/composer.tsx:38]().

```mermaid
title "Natural Language Space to Code Entity Space: enterAction Evaluation Flow"
graph TD
    Start["User Presses Enter / Click"] --> CheckBusy{"state.busy"}
    CheckBusy -->|True| CheckCanSend["state.canSend"]
    CheckBusy -->|False| CheckNextProblem["state.nextProblem"]
    
    CheckCanSend -->|True| ActionSend["Return: send"]
    CheckCanSend -->|False| ActionStop["Return: stop"]
    
    CheckNextProblem -->|True| CheckEmpty["Empty Composer?"]
    CheckNextProblem -->|False| CheckIdle["state.canSend ? send : none"]
    
    CheckEmpty -->|True| ActionNext["Return: next"]
    CheckEmpty -->|False| ActionSend2["Return: send"]
```
Sources: `components/composer.tsx:24-37`, `tests/render-composer.test.tsx:14-118`

---

## 2. File Path Chips & PathInput DOM Core

The composer supports embedded file paths, rendering them as interactive or atomic chips (`FilePathChip`) without filesystem probing or normalization [src/core/file-paths.ts:6-14]().

Key utilities for file path processing and DOM projection:
* `quoteFilePath`: Wraps rooted paths using safe backtick delimiters and CommonMark spacing rules [src/core/file-paths.ts:20-27]().
* `parseFilePaths`: Scans text strings for backtick-wrapped rooted path tokens, yielding typed `FilePathPart` segments [src/core/file-paths.ts:35-77]().
* `FilePathChip`: Pure presentation component rendering type-specific file icons (`fileIcon`) or folder icons (`isDirectoryReference`) alongside truncated basenames [components/file-path-chip.tsx:15-50]().
* `readPathInput`: Traverses the DOM tree inside editable path containers to project exact lossless text content [components/path-input-dom.ts:16-56]().

```mermaid
title "Natural Language Space to Code Entity Space: File Path Parsing & Chip Rendering"
graph TD
    RawText["Raw Learner Input Text"] --> Parse["parseFilePaths(text)"]
    Parse -->|FilePathPart[]| CheckKind{"part.kind === 'path'"}
    CheckKind -->|Yes| Chip["FilePathChip({path})"]
    CheckKind -->|No| Text["Plain Text Part"]
    
    Chip --> Icon["isDirectoryReference() / fileIcon()"]
    Chip --> Label["filePathLabel(path)"]
```
Sources: `src/core/file-paths.ts:1-103`, `components/file-path-chip.tsx:13-50`, `components/path-input-dom.ts:54-56`

---

## 3. Voice Dictation Architecture & Streaming Pattern

Voice dictation connects directly to Deepgram's streaming WebSocket endpoint (`DG_URL`), bypassing intermediate server proxies for audio chunks while utilizing short-lived auth tokens [components/dictation.tsx:12-21]().

Key architectural components include:
* **Token Minting**: Short-lived tokens are minted via `/api/stt/token` to protect the root `DEEPGRAM_API_KEY` [components/dictation.tsx:119-127]().
* **Queue-Don't-Drop**: Audio frames captured prior to WebSocket `OPEN` state are buffered and flushed sequentially, preventing initial speech loss [components/dictation.tsx:66-74]().
* **Meter Tuning**: Rolling history (`METER_CELLS = 48`) with dB mapping floor (`-50`) and ceiling (`-10`) [components/dictation.tsx:96-100]().

```mermaid
title "Natural Language Space to Code Entity Space: Dictation & Token Flow"
graph TD
    UserMic["Learner Voice Audio"] -->|AudioWorklet| Capture["public/worklets/pcm-capture.js"]
    Capture -->|Linear16 16kHz Stream| Buffer["Queue-Don't-Drop Buffer"]
    
    TokenRoute["GET /api/stt/token"] -->|Mint Token| WSS["WebSocket: wss://api.deepgram.com/v1/listen"]
    Buffer -->|Flush on OPEN| WSS
    WSS -->|Final Transcripts| PrimaryInput["Primary Transcription Input Registry"]
```
Sources: `components/dictation.tsx:8-131`

---

## 4. Dictation Language Picker

The dictation language picker (`DictationLanguageSetting`, `DictationLanguagePicker`) allows learners to select their spoken language preference from the model/settings interface [components/dictation-language.tsx:14-25]().

* **Preference Integration**: Consumes `useDictationLanguage` to persist and load language settings via `/api/settings/dictation` [components/dictation-language.tsx:15-26]().
* **Active State Guard**: Disables language selection while dictation is actively running (`useDictationActive`) [components/dictation-language.tsx:16-18]().
* **Searchable Menu**: Renders a `SearchMenuList` inside a `MenuShell` anchored to the trigger button for filtering through `DICTATION_LANGUAGES` [components/dictation-language.tsx:74-106]().

Sources: `components/dictation-language.tsx:1-108`, `tests/dictation-picker.test.tsx:1-134`

---

## 5. Focus Hygiene, Global Enter Submits & Keyboard Interop

To ensure seamless keyboard navigation and prevent stray button focus from intercepting submission intents, LearnHarness implements a global window listener and focus cleanup rules [components/enter-submits.ts:1-78]().

* **Global Enter Submits**: `useEnterSubmits` listens at the window level, allowing plain `Enter` presses from anywhere outside a typing surface or native button to trigger submission [components/enter-submits.ts:60-78]().
* **Button Native Enter Rules**: `buttonKeepsNativeEnter` evaluates whether an active button preserves native activation (e.g., keyboard-walked `:focus-visible` or elements inside `OVERLAY_ROOTS` like menus and dialogs) [components/enter-submits.ts:42-58]().
* **Focus Hygiene**: `blurAfterPointerClick` immediately blurs transient transcript buttons (like thinking toggles) after pointer clicks, ensuring subsequent `Enter` presses submit data rather than toggling UI elements [components/focus-hygiene.ts:1-32]().

```mermaid
title "Focus Hygiene and Enter Routing"
graph TD
    KeyDown["Window Keydown Event"] --> CheckEnter{="Enter"}
    CheckEnter -->|No| Ignore["Skip"]
    CheckEnter -->|Yes| CheckModifier{"Modifier Key Present?"}
    
    CheckModifier -->|Yes| Ignore
    CheckModifier -->|No| CheckTyping{"isTypingSurface(e)"}
    
    CheckTyping -->|True| NativeField["Let Field Handle Enter"]
    CheckTyping -->|False| CheckButton{"Target is BUTTON?"}
    
    CheckButton -->|No| GlobalSubmit["Execute submit() callback"]
    CheckButton -->|Yes| CheckNative{"buttonKeepsNativeEnter()"}
    
    CheckNative -->|True| NativeButton["Preserve Native Activation"]
    CheckNative -->|False| GlobalSubmit
```
Sources: `components/enter-submits.ts:38-78`, `components/focus-hygiene.ts:21-32`, `docs/keyboard.md:25-39`

---

# Page: Markdown, Math & Reasoning Rendering

# Markdown, Math & Reasoning Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [components/ai-elements/message.tsx](components/ai-elements/message.tsx)
- [components/ai-elements/reasoning.tsx](components/ai-elements/reasoning.tsx)
- [components/artifacts/svg-image.tsx](components/artifacts/svg-image.tsx)
- [components/md-blocks.tsx](components/md-blocks.tsx)
- [components/phase-divider.tsx](components/phase-divider.tsx)
- [components/session-overlay.tsx](components/session-overlay.tsx)
- [src/core/math-delims.ts](src/core/math-delims.ts)
- [src/core/tool-parts.ts](src/core/tool-parts.ts)
- [tests/katex-security.test.ts](tests/katex-security.test.ts)
- [tests/keyboard-toggle-sidebar.test.ts](tests/keyboard-toggle-sidebar.test.ts)
- [tests/render-markdown.test.tsx](tests/render-markdown.test.tsx)
- [tests/render-md-blocks.test.tsx](tests/render-md-blocks.test.tsx)
- [tests/render-phase-divider.test.tsx](tests/render-phase-divider.test.tsx)
- [tests/render-streaming-math.test.tsx](tests/render-streaming-math.test.tsx)
- [tests/repair-math-display.test.tsx](tests/repair-math-display.test.tsx)
- [tests/svg-image.test.tsx](tests/svg-image.test.tsx)
- [tests/tool-parts.test.ts](tests/tool-parts.test.ts)

</details>



This page documents the presentation and rendering layer for markdown, mathematical delimiters, mermaid graphs, and reasoning/tool-part UI elements in LearnHarness.

## Purpose and Scope
Section 5.3.3 covers how assistant and user outputs are parsed, normalized, and transformed into the client application. This subsystem integrates the `Streamdown` renderer library with custom math preprocessing (`src/core/math-delims.ts`), UI block overrides (`components/md-blocks.tsx`), reasoning block accordions (`components/ai-elements/reasoning.tsx`), and tool-part parsing pipelines (`src/core/tool-parts.ts`).

---

## 1. Streamdown Overrides & Markdown Architecture

LearnHarness leverages `Streamdown` for parsing and rendering markdown streams. To eliminate heavy visual chrome (such as double frames, boxed containers, and redundant toolbars), the codebase supplies custom component maps and plugins in `components/ai-elements/message.tsx` [components/ai-elements/message.tsx:15-38]() and `components/md-blocks.tsx` [components/md-blocks.tsx:1-472]().

### Core Overrides
- **Tables**: Strips streamdown's default boxed wrappers, rendering as clean prose tables with hairline borders and top-right copy affordances provided by `CopyCorner` [components/md-blocks.tsx:86-119]().
- **Code Fences**: Relies on Shiki-backed `CodeBlock` plumbing while melting outer container borders and headers, adding a hover-reveal copy icon via `codeSource` [components/md-blocks.tsx:125-133]().
- **Mermaid Fences**: Intercepts mermaid code blocks to render the bare chart through app-owned SVG generation pipelines (`components/mermaid-render.ts`), bypassing raw text leakage and enabling session overlay expansions.

```mermaid
graph TD
    UserMessage["User / Assistant Markdown"] --> MessageResponse["MessageResponse (components/ai-elements/message.tsx)"]
    MessageResponse --> StreamdownEngine["Streamdown Renderer Engine"]
    StreamdownEngine --> mdComponents["mdComponents (components/md-blocks.tsx)"]
    mdComponents --> Tables["Plain Prose Tables + CopyCorner"]
    mdComponents --> CodeFences["CodeBlock + codeSource"]
    mdComponents --> MermaidFences["MermaidInline + renderMermaid"]
```

Sources: `components/md-blocks.tsx:1-120()`, `components/ai-elements/message.tsx:15-38()`

---

## 2. KaTeX Math Delimiters & Normalization

To support both modern authoring (`$...$` inline, `$$...$$` display) and legacy backslash-delimited syntax (`\(...\)` inline, `\[...\]` display), LearnHarness runs a pure string preprocessing pass via `transformMathDelimiters` (`src/core/math-delims.ts`).

### Rules & Data Flow
1. **Fenced Code & Inline Spans**: Protected from transformations; raw code blocks preserve literals.
2. **Legacy Substitution**: Converts `\(...\)` to `$$...$$` and `\[...\]` to block-level display math [src/core/math-delims.ts:39-55]().
3. **Escaped Delimiters**: Skips odd-backslash-preceded delimiters.
4. **Deep Escape Restoration**: Recovers single-backslash LaTeX commands and overescaped structures via `restoreMathEscapes` and `healOverescapedCommands` (`src/core/math-delims.ts`) [src/core/math-delims.ts:67-115]().

```mermaid
graph TD
    RawMarkdown["Raw Markdown Text (Legacy \( / \))"] --> transformMathDelimiters["transformMathDelimiters (src/core/math-delims.ts)"]
    transformMathDelimiters --> StandardizedMD["Standardized Markdown ($...$ / $$...$$)"]
    StandardizedMD --> repairMathForDisplay["repairMathForDisplay (src/core/math-delims.ts)"]
    repairMathForDisplay --> KatexEngine["KaTeX Engine / Streamdown Render"]
```

Sources: `src/core/math-delims.ts:1-121()`, `tests/render-markdown.test.tsx:25-95()`

---

## 3. Mermaid Overlays & Diagram Architecture

Mermaid diagrams operate in two modes: inline within the message stream (`MermaidInline` in `components/md-blocks.tsx`) and full-context interactive overlays (`MermaidOverlay` in `components/session-overlay.tsx`).

- **Inline Mermaid**: Renders a capped SVG respecting chat column bounds and font-size parity. Displays a hover-reveal copy icon for chart source and an expand button if session context is active [components/md-blocks.tsx:141-156]().
- **Overlay Mermaid**: Mounts inside session bounds, offering zoom/pan controls and clean dialog semantics.

```mermaid
graph TD
    MermaidFence["Markdown Mermaid Fence"] --> MermaidInline["MermaidInline (components/md-blocks.tsx)"]
    MermaidInline --> renderMermaid["renderMermaid (components/mermaid-render.ts)"]
    renderMermaid --> SVGOutput["SVG Render Output"]
    MermaidInline -->|Expand Action| MermaidOverlay["MermaidOverlay (components/session-overlay.tsx)"]
```

Sources: `components/md-blocks.tsx:141-156()`, `components/mermaid-render.ts:1-50()`

---

## 4. Reasoning & Tool-Part Rendering

Assistant reasoning traces and interactive tool executions follow strict component contracts designed around focus hygiene, streaming states, and robust parsing.

### Reasoning Blocks (`components/ai-elements/reasoning.tsx`)
- Default to **collapsed** states [components/ai-elements/reasoning.tsx:72]().
- Automatically close 1 second after streaming completes (`AUTO_CLOSE_DELAY`) if opened during generation [components/ai-elements/reasoning.tsx:54]().
- Features a `BrailleSpinner` during active streaming alongside a static "AGENT’S THINKING" uppercase mono label via `ReasoningTrigger` [components/ai-elements/reasoning.tsx:137-191]().

### Tool Input Parsing (`src/core/tool-parts.ts`)
- **Model Input Parsing**: Uses strict TypeBox boundary parsers (`parseQuizInput`, `parseAskInput`, `parseExplainInput`, `parseQuestionInput`) combined with `Value.Convert` and argument heals (`healEncodedArguments`) to prevent client crashes on malformed model payloads [src/core/tool-parts.ts:45-125]().

```mermaid
graph TD
    RawArguments["Raw Model Arguments"] --> healEncodedArguments["healEncodedArguments (src/core/argument-heal.ts)"]
    healEncodedArguments --> boundaryParse["boundaryParse (src/core/tool-parts.ts)"]
    boundaryParse --> ValueConvert["Value.Convert"]
    ValueConvert --> ValueCheck["Value.Check"]
    ValueCheck -->|Valid| ParsedInput["Parsed ToolInput (parseQuizInput / parseAskInput)"]
    ValueCheck -->|Invalid| QuietFallback["Quiet Fallback (No Client Crash)"]
    ParsedInput --> UIComponents["ProblemCard / PracticeDock / MessageResponse"]
```

Sources: `components/ai-elements/reasoning.tsx:1-222()`, `src/core/tool-parts.ts:1-130()`, `tests/tool-parts.test.ts:1-124()`

---

# Page: Practice Surface & Thinking Blocks

# Practice Surface & Thinking Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ai-elements/message.tsx](components/ai-elements/message.tsx)
- [components/ai-elements/reasoning.tsx](components/ai-elements/reasoning.tsx)
- [components/answered-card.tsx](components/answered-card.tsx)
- [components/phase-divider.tsx](components/phase-divider.tsx)
- [components/practice-cards.tsx](components/practice-cards.tsx)
- [components/practice-dock.tsx](components/practice-dock.tsx)
- [components/reading-thinking.tsx](components/reading-thinking.tsx)
- [components/thinking-block.tsx](components/thinking-block.tsx)
- [tests/chat-input-performance.test.tsx](tests/chat-input-performance.test.tsx)
- [tests/reading-thinking-field.test.tsx](tests/reading-thinking-field.test.tsx)
- [tests/render-cards.test.tsx](tests/render-cards.test.tsx)
- [tests/render-phase-divider.test.tsx](tests/render-phase-divider.test.tsx)
- [tests/render-practice-surface.test.tsx](tests/render-practice-surface.test.tsx)
- [tests/render-streaming-math.test.tsx](tests/render-streaming-math.test.tsx)

</details>



This page details the technical implementation of the practice surface components and thinking structures within the LearnHarness client UI. It covers transcript recording cards (`ProblemCard` and `ConcludeCard`), the unified `ThinkingBlock` component, the `ReadingThinkingField`, and monochrome phase transition markers (`PhaseChip` and `PhaseDivider`).

---

## 1. Practice Transcript Cards (`ProblemCard` & `ConcludeCard`)

The practice transcript cards provide persistent, quiet records of practice sessions within the chat stream. They separate the problem statement from its conclusion and final solution reveal.

### ProblemCard
`ProblemCard` renders the posed problem statement [components/practice-cards.tsx:58-73](). It is permanently open with no collapse controls or chevrons. Crucially, the internal problem commitment (such as the private model solution) is never rendered in this card—only the public statement is displayed.

### ConcludeCard
`ConcludeCard` displays the outcome of a practice problem, an optional verdict, and the committed model solution as its visual hero [components/practice-cards.tsx:96-158](). 
- Outcomes are mapped via `OUTCOME_LABEL` and styled with specific tone colors via `OUTCOME_CHIP` [components/practice-cards.tsx:75-94]().
- If an outcome is marked as `"dismissed"`, the card collapses into a single muted line [components/practice-cards.tsx:111-117]().
- The model solution (`part.reveal`) is displayed verbatim below a divider, treating the solution commitment as the card's focal point [components/practice-cards.tsx:139-151]().

```mermaid
graph TD
    ProblemCallInput["Problem Call Input"] --> ProblemCard["ProblemCard (components/practice-cards.tsx:58)"]
    ConcludeCallInput["Conclude Call Input"] --> ConcludeCard["ConcludeCard (components/practice-cards.tsx:96)"]
    ConcludeCard --> OUTCOME_CHIP["OUTCOME_CHIP (components/practice-cards.tsx:88)"]
    ConcludeCard --> SolutionHero["Model Solution Hero"]
```
*Figure 1: Bridging natural language concepts of problem/conclusion records to their respective code entities.*

Sources: `components/practice-cards.tsx:1-159`, `tests/render-practice-surface.test.tsx:32-158`

---

## 2. Unified Thinking Blocks & Global Toggle (`ThinkingBlock`, `⌘T`)

The `ThinkingBlock` component establishes a single visual language across all surfaces where learner thinking is rendered (such as practice traces, reading channels, and quiz answers) [components/thinking-block.tsx:8-20]().

### Visual Geometry & Rail Mechanics
- **Rail Geometry**: User thinking is distinguished by a left mono rail (`border-l-[calc(3ch-14px)] border-muted-foreground/30`) that matches three character widths of the mono heading font, aligning chevrons vertically with agent response rows [components/thinking-block.tsx:94-114]().
- **Authorship Bands**: Outside of cards, user thinking rows use full-width card-color bands (`bg-card`) with tight vertical padding (`py-1 pl-[14px] pr-4`) to mark user authorship against transparent agent prose. Rows rendered inside existing cards skip the band (`inCard = true`) [components/thinking-block.tsx:107-114]().

### The ⌘T Global Toggle Store
Global visibility is controlled via a module-scope store [components/thinking-block.tsx:40-66]():
- `allUserThinkingOpen`: A module-level tri-state boolean (`null | boolean`) tracking global override state.
- `currentUserThinkingOpen()`: Resolves current visibility, defaulting to `true` for transcript rows.
- `setAllUserThinkingOpen(open)`: Broadcasts state updates to all active subscriptions (`userThinkingListeners`).
- `ThinkingBlock` subscribes on mount via `useEffect`, allowing late-mounting components to instantly sync with the global toggle state [components/thinking-block.tsx:86-92]().

```mermaid
graph TD
    UserAction_CmdT["User Cmd+T Shortcut"] --> setAllUserThinkingOpen["setAllUserThinkingOpen (components/thinking-block.tsx:58)"]
    setAllUserThinkingOpen --> userThinkingListeners["userThinkingListeners Set (components/thinking-block.tsx:45)"]
    userThinkingListeners --> subscribeUserThinking["subscribeUserThinking (components/thinking-block.tsx:63)"]
    subscribeUserThinking --> ThinkingBlock["ThinkingBlock (components/thinking-block.tsx:69)"]
```
*Figure 2: Global ⌘T event flow mapping user keyboard shortcuts to the module-scope thinking store and component subscribers.*

Sources: `components/thinking-block.tsx:1-135`

---

## 3. Reading-Thinking Field

The `ReadingThinkingField` provides a secondary text input that mounts during the teach-phase while a check waits behind its reveal [components/reading-thinking.tsx:6-20]().

- **Dictation Claim**: While the check is unrevealed, `ReadingThinkingField` claims the dictation target via `useDictationTarget`, ensuring dictated reading thoughts flow into this separate channel rather than the quiz input [components/reading-thinking.tsx:40-48]().
- **Scrollbar Fix**: The textarea uses explicit vertical padding (`py-0.5`) to absorb font metrics discrepancies (e.g., Source Sans 3 font box height versus `lh-input` line boxes) preventing persistent 1px scrollbars in Chromium [components/reading-thinking.tsx:60-68]().
- **Keyboard Navigation**: Pressing `Enter` (without Shift, or with Meta/Ctrl) while the check is closed triggers `onOpen()`, revealing the pending check after flushing any active dictation stream [components/reading-thinking.tsx:78-88]().

Sources: `components/reading-thinking.tsx:1-103`, `tests/reading-thinking-field.test.tsx:1-23`

---

## 4. Phase Presentation (`PhaseChip` & `PhaseDivider`)

Phase advancement through `probe`, `plan`, and `teach` is presented through monochrome headers and transcript boundaries [components/phase-divider.tsx:1-25]().

### PhaseChip
`PhaseChip` renders a label-only flat tag in the session header [components/phase-divider.tsx:41-52](). Colors and decorative status dots have been retired in favor of clean uppercase typography (`CHIP_LABEL`, [components/phase-divider.tsx:28-32]()).

### PhaseDivider
`PhaseDivider` renders a monochrome dotted transcript boundary where the session enters a new phase [components/phase-divider.tsx:62-77]().
- For plan phases, it inspects tree payloads to compute and display node counts (e.g., `"Plan · 3 nodes"` via `planNodeCount`, [components/phase-divider.tsx:84-93]()).
- For `probe` phases, it returns `null` because phases only advance forward [components/phase-divider.tsx:63]().

Sources: `components/phase-divider.tsx:1-93`, `tests/render-phase-divider.test.tsx:1-163`

---

# Page: Session Navigation & Find

# Session Navigation & Find

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chats/[id]/dismiss/route.ts](app/api/chats/[id]/dismiss/route.ts)
- [components/abort-turn-dialog.tsx](components/abort-turn-dialog.tsx)
- [components/backdrop-dismiss.ts](components/backdrop-dismiss.ts)
- [components/compaction-divider.tsx](components/compaction-divider.tsx)
- [components/delete-node-dialog.tsx](components/delete-node-dialog.tsx)
- [components/delete-session-dialog.tsx](components/delete-session-dialog.tsx)
- [components/menu-shell.tsx](components/menu-shell.tsx)
- [components/session-find-dom.ts](components/session-find-dom.ts)
- [components/session-find.tsx](components/session-find.tsx)
- [components/session-navigation.tsx](components/session-navigation.tsx)
- [src/core/session-find.ts](src/core/session-find.ts)
- [src/server/dismissal-park.ts](src/server/dismissal-park.ts)
- [tests/delete-node-dialog.test.tsx](tests/delete-node-dialog.test.tsx)
- [tests/render-compaction-divider.test.tsx](tests/render-compaction-divider.test.tsx)
- [tests/session-context.test.tsx](tests/session-context.test.tsx)
- [tests/session-find.test.tsx](tests/session-find.test.tsx)

</details>



This page details the implementation of in-session navigation, find-in-session capabilities, compaction dividers, and the layered `Esc` keyboard dismissal handling within the LearnHarness client UI.

---

## 1. In-Session Navigation & Hash Anchoring

In-session navigation handles scrolling the user to specific message anchors within a transcript, whether via initial full page loads carrying a URL hash or Single-Page Application (SPA) navigation triggered by graph node interactions.

The core scroll router is implemented in `components/session-navigation.tsx`. When a navigation event occurs, `scrollSessionTarget` computes the relative bounding rectangles of target message anchors and cascades the scroll down through nested container elements (such as tall question or code areas) before adjusting the main transcript view [components/session-navigation.tsx:12-24]().

Title: In-Session Navigation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Graph Link Click / URL Hash Change"] --> B["SPA Hash Navigation Event"]
    end
    subgraph "Code Entity Space"
        B --> C["SessionMessageNavigation\ncomponents/session-navigation.tsx:34"]
        C --> D["jump\ncomponents/session-navigation.tsx:56"]
        D --> E["messageIdFromHash & messageAnchorId\nsrc/core/index.ts"]
        D --> F["scrollSessionTarget\ncomponents/session-navigation.tsx:12"]
        F --> G["StickToBottomContext stopScroll\ncomponents/session-navigation.tsx:14"]
    end
    
    classDef default stroke:#000,fill:none;
```
Sources: [components/session-navigation.tsx:12-71]()

The `SessionMessageNavigation` component avoids cancellation issues present in frame-chained RequestAnimationFrame (rAF) patterns by utilizing a synchronous interval polling loop during mount/hydration phases [components/session-navigation.tsx:77-92](). This guarantees that transcript records adopted asynchronously or delayed by server-side hydration will successfully receive their target scroll position and highlight flash (`lh-source-highlight`) [components/session-navigation.tsx:63-70]().

Sources: [components/session-navigation.tsx:1-110]()

---

## 2. Find-in-Session Subsystem

The Find-in-Session feature provides literal, case-insensitive, regex-inert string search across displayed transcript text without modifying or indexing raw underlying Markdown or LaTeX ASTs [src/core/session-find.ts:1](), [components/session-find-dom.ts:1-10]().

Title: Find-in-Session Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User types query in find bar"] --> B["DOM Mutation or Query Update"]
    end
    subgraph "Code Entity Space"
        B --> C["SessionFind\ncomponents/session-find.tsx"]
        C --> D["sessionFindRanges\ncomponents/session-find-dom.ts:119"]
        D --> E["displayRuns\ncomponents/session-find-dom.ts:41"]
        E --> F["findSessionTextMatches\nsrc/core/session-find.ts:8"]
        F --> G["publishHighlights (CSS Custom Highlight API)\ncomponents/session-find.tsx"]
    end
    
    classDef default stroke:#000,fill:none;
```
Sources: [components/session-find-dom.ts:41-142](), [tests/session-find.test.tsx:1-152]()

### The Display DOM Seam

Text extraction is managed by `components/session-find-dom.ts`. The `sessionFindRanges` function inspects designated search roots (`[data-session-find-root]`) while strictly excluding chrome elements, script tags, metafields, and modal dialogs [components/session-find-dom.ts:6-10](). 

The `displayRuns` helper maps rendered DOM text nodes into clean character arrays while collapsing ordinary HTML whitespace. Preformatted blocks (`<pre>`) retain literal spacing rules [components/session-find-dom.ts:41-87]().

### Custom Highlights and Layered Precedence

Matches are exposed to the browser via the CSS Custom Highlight API using `::highlight()` pseudo-element styles injected dynamically via `injectFindStyles` [components/session-find.tsx:1-60]().

The Find bar adheres to the **One-Esc Law**, evaluated via `sessionFindHasForegroundLayer`. If active modal dialogs, menus, or popovers (such as Radix poppers or cheat sheets) are visible in the document, they capture the `Escape` key before the Find bar processes the event [tests/session-find.test.tsx:126-152]().

Sources: [components/session-find-dom.ts:1-156](), [tests/session-find.test.tsx:1-152]()

---

## 3. Compaction Dividers

Compaction dividers mark transcript truncation boundaries where older token streams have been summarized. They are rendered via `components/compaction-divider.tsx` and tested via `tests/render-compaction-divider.test.tsx`.

Two distinct visual registers represent compaction cuts:
1. **CompactionMomentDivider**: A minimal, centered small-text indicator representing the immediate user position when compaction lands, bearing no horizontal rules [components/compaction-divider.tsx:21-29]().
2. **CompactionCutDivider**: A structural divider resembling phase-divider geometry, featuring dotted horizontal rule lines and a pill chip indicating token reduction metrics (e.g., `152k tok`) [components/compaction-divider.tsx:37-48]().

```
[Transcript Tail]
-------------------- [ History compacted · 152k tok ] --------------------
[Kept Messages ...]
```

Following release polish rules, compaction summary bodies are strictly model-facing plumbing; dividers carry no click affordances, and summary text is omitted from the DOM entirely to keep inspection scoped to backend provider logs [tests/render-compaction-divider.test.tsx:60-80]().

Sources: [components/compaction-divider.tsx:1-48](), [tests/render-compaction-divider.test.tsx:1-80]()

---

## 4. Layered Esc & Backdrop Dismiss

When users press `Escape`, multiple application layers compete for dismissal (e.g., closing active mermaid diagram focus views, plan popups, setup dialogs, pending questions, or aborting live agent turns) [components/abort-turn-dialog.tsx:7-25]().

The server counterpart handles silent dismissal routes when questions are skipped or dismissed without triggering turn execution [app/api/chats/[id]/dismiss/route.ts:1-21]().

Title: Esc Layering and Dismissal Routing
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User presses Escape key"] --> B["Document Keyboard Dispatcher"]
    end
    subgraph "Code Entity Space"
        B --> C["AbortTurnDialog\ncomponents/abort-turn-dialog.tsx:110"]
        C --> D["AbortTurnBody\ncomponents/abort-turn-dialog.tsx:50"]
        D -->|Dismiss Pending Question| E["POST /api/chats/[id]/dismiss\napp/api/chats/[id]/dismiss/route.ts:25"]
        D -->|Abort Running Turn| F["Park/Abort Turn Machinery\nsrc/server/dismissal-park.ts"]
    end
    
    classDef default stroke:#000,fill:none;
```
Sources: [components/abort-turn-dialog.tsx:1-144](), [app/api/chats/[id]/dismiss/route.ts:1-65]()

### Stacking Priority Rules

The stacking priority order enforces that user-facing overlays and interactive elements take precedence over background state modifications:
1. **Topmost Overlays**: Dialogs, focus views (`mermaidFocus`, `planOpen`, `setupOpen`) intercept `Esc` first [components/delete-session-dialog.tsx:74-88]().
2. **Practice Problems**: Active problem review cards outrank question dismissals [components/abort-turn-dialog.tsx:41-46]().
3. **Pending Questions**: Unanswered quiz prompts or probe states outrank turn aborts [components/abort-turn-dialog.tsx:36-40]().
4. **Turn Aborts**: Active LLM generation processing streams can be aborted last [components/abort-turn-dialog.tsx:30-35]().

Sources: [components/abort-turn-dialog.tsx:1-144](), [components/delete-session-dialog.tsx:74-88](), [app/api/chats/[id]/dismiss/route.ts:1-65]()

---

# Page: Plan Diagrams

# Plan Diagrams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/plan-block.tsx](components/plan-block.tsx)
- [components/plan-window.tsx](components/plan-window.tsx)
- [src/agent/tools/mermaid-plan.ts](src/agent/tools/mermaid-plan.ts)
- [src/agent/tools/plan.ts](src/agent/tools/plan.ts)
- [src/core/contracts/plan.ts](src/core/contracts/plan.ts)
- [src/core/plan-blocks.ts](src/core/plan-blocks.ts)
- [src/core/plan-tree.ts](src/core/plan-tree.ts)
- [tests/plan-blocks.test.ts](tests/plan-blocks.test.ts)
- [tests/plan-tree.test.ts](tests/plan-tree.test.ts)
- [tests/plan-window.test.tsx](tests/plan-window.test.tsx)
- [tests/render-plan-block.test.tsx](tests/render-plan-block.test.tsx)

</details>



This page details the implementation of LearnHarness's session-scoped Directed Acyclic Graph (DAG) plan engine. The subsystem handles plan domain contracts, parsing and validation of teacher-authored Mermaid graph blocks, deterministic layout via a bundled `dagre` engine (`dagre-d3-es`), in-flow transcript rendering (`PlanBlock`), ambient margin overlays (`PlanMarginalia`), and state derivation from quiz calls.

---

## 1. Plan Tree Contracts & Core Invariants

The data model for session plans separates structure from progress. The formal plan tree contains only nodes, edges, and a version counter [src/core/contracts/plan.ts:29-34](). Progress metrics (current node, visited nodes) are never persisted inside the tree record; instead, they are derived deterministically from the sequence of quiz and explanation tool calls in the transcript [src/core/contracts/plan.ts:36-40]().

### Core Domain Interfaces

| Interface / Type | Role & Description | File Location |
| :--- | :--- | :--- |
| `PlanNode` | Represents a single study concept with a stable slug `id` and `title` [src/core/contracts/plan.ts:13-20]() | `src/core/contracts/plan.ts` |
| `PlanEdge` | Directed edge indicating prerequisites (`from` must be understood before `to`) [src/core/contracts/plan.ts:22-27]() | `src/core/contracts/plan.ts` |
| `PlanTree` | Complete graph representation containing `nodes`, `edges`, and a `version` number [src/core/contracts/plan.ts:29-34]() | `src/core/contracts/plan.ts` |
| `DerivedPlanStatuses` | Output of the derivation function: tracks `current` node id and a `visited` set [src/core/contracts/plan.ts:68-73]() | `src/core/contracts/plan.ts` |

### Status Derivation Pipeline

Statuses are derived by scanning transcript parts for `tool-quiz` and `tool-explain` invocations [src/core/contracts/plan.ts:82-95](). The system records consecutive runs of tagged nodes:
- **`current`**: The node associated with the most recent tagged call [src/core/contracts/plan.ts:96]()
- **`visited`**: Every node referenced in earlier distinct runs (`runs.slice(0, -1)`) [src/core/contracts/plan.ts:97-101]()
- **`upcoming`**: Any node not present in `current` or `visited` [src/core/contracts/plan.ts:76-80]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      TeacherQuizCall["TeacherQuizCall"] --> TranscriptMessageParts["TranscriptMessageParts"]
    end
    subgraph "CodeEntitySpace"
      TranscriptMessageParts --> derivePlanStatuses["derivePlanStatuses"]
      derivePlanStatuses --> DerivedPlanStatuses["DerivedPlanStatuses"]
      DerivedPlanStatuses --> derivedNodeStatus["derivedNodeStatus"]
      derivedNodeStatus --> PlanNodeStatus["PlanNodeStatus"]
    end
```
*Figure 1: Bridging Natural Language Quiz Calls to `PlanNodeStatus` via `derivePlanStatuses`.*

Sources: [src/core/contracts/plan.ts:1-149](), [src/core/plan-tree.ts:1-32]()

---

## 2. Authoring & Tool Protocol: Mermaid Parsing & `plan_init`

Teachers author session plans using Mermaid graph definitions via the `plan_init` tool [src/agent/tools/plan.ts:64-108](). The parser transforms free-form Mermaid input into validated `PlanTree` structures without relying on a full browser rendering runtime.

### Parsing and Validation Flow

1. **Header Inspection**: `parseMermaidPlan` verifies that the first non-comment line matches a valid direction specifier like `graph TD` or `flowchart TB` [src/agent/tools/mermaid-plan.ts:44-89]().
2. **Endpoint Extraction**: Lines containing arrow operators (`-->`, `==>`, `-.->`) are tokenized into endpoints supporting bracket labels (`id[title]`, `id("title")`) [src/agent/tools/mermaid-plan.ts:46-74]().
3. **Slug Validation**: Node identifiers must conform to `SLUG_RE` (`/^[a-z0-9]+([_-][a-z0-9]+)*$/`), ensuring stability for subsequent check bindings [src/agent/tools/mermaid-plan.ts:45]().
4. **Graph Validation**: `createTree` checks structural integrity, rejecting duplicate IDs, missing edge endpoints, self-loops, and cycles with a `PlanTreeError` [src/core/plan-tree.ts:36-126]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      TeacherMermaidInput["TeacherMermaidInput"] --> plan_init["plan_init"]
    end
    subgraph "CodeEntitySpace"
      plan_init --> parseMermaidPlan["parseMermaidPlan"]
      parseMermaidPlan -->|Errors| PlanParseResult["PlanParseResult"]
      parseMermaidPlan -->|Valid| createTree["createTree"]
      createTree -->|CyclicOrInvalid| PlanTreeError["PlanTreeError"]
      createTree -->|ValidDAG| ChatStoreSaveTree["chatStore.saveTree"]
    end
```
*Figure 2: Execution pipeline bridging natural language Mermaid inputs to `createTree` and persistence.*

Sources: [src/agent/tools/plan.ts:1-110](), [src/agent/tools/mermaid-plan.ts:1-163](), [src/core/plan-tree.ts:1-132]()

---

## 3. DAG Layout Engine & Geometry

Plan block rendering utilizes a bundled Sugiyama-style layered layout engine derived from `dagre-d3-es` (`dagreLayout`) [components/plan-block.tsx:10-15](). Layout calculations are synchronous, deterministic, and DOM-free, ensuring server-side rendering consistency.

### Text-First Sizing and Node Geometry

Nodes hug their text content rather than enforcing fixed dimension slabs [components/plan-block.tsx:47-55](). Estimated widths are computed per-character class (distinguishing narrow characters, wide glyphs, and capitals/digits) and scaled against `PAD_X` and `NODE_H` [components/plan-block.tsx:61-86]().

| Constant | Value | Description |
| :--- | :--- | :--- |
| `PAD_X` | `16px` | Symmetric horizontal padding matching vertical proportions [components/plan-block.tsx:61]() |
| `NODE_W_MIN` | `96px` | Minimum bounding box width for short titles [components/plan-block.tsx:62]() |
| `NODE_H` | `44px` | Standard node box height [components/plan-block.tsx:63]() |
| `GAP_X` | `24px` | Horizontal separation between sibling nodes [components/plan-block.tsx:89]() |
| `GAP_Y` | `48px` | Vertical separation between layout layers [components/plan-block.tsx:90]() |

### Edge Path Routing

Edges are routed using `dagre` waypoints combined with `d3-shape`'s `curveBasis` interpolation (`edgePathD`) [components/plan-block.tsx:12-14](). Arrowheads dock short of node bounding boxes using a computed overhang calculation to prevent visual overlap [tests/render-plan-block.test.tsx:72-89]().

Sources: [components/plan-block.tsx:1-200](), [tests/render-plan-block.test.tsx:1-140]()

---

## 4. Transcript Emission, Marginalia, and Popups

The plan subsystem presents rendered diagrams in three distinct UI contexts:

1. **In-Flow Plan Blocks (`PlanBlock`)**: Emitted once per turn following a successful `plan_init` execution via `planBlocksFor` [src/core/plan-blocks.ts:75-95](). These blocks capture a frozen snapshot of node statuses at emission time [src/core/plan-blocks.ts:37-50]().
2. **Ambient Marginalia (`PlanMarginalia`)**: Rendered inside the session dock band (`components/plan-window.tsx`), providing a live view of the plan where statuses update dynamically as quiz calls stream in [components/plan-window.tsx:44-65]().
3. **Session Focus Overlay (`PlanPopup`)**: An interactive popup window allowing deep inspection and pan/zoom navigation of the live plan tree [components/plan-block.tsx:29-43]().

Sources: [src/core/plan-blocks.ts:1-95](), [components/plan-window.tsx:1-65](), [tests/plan-window.test.tsx:1-153]()

---

# Page: Artifacts & Job Cards

# Artifacts & Job Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chats/[id]/images/[snapshotId]/route.ts](app/api/chats/[id]/images/[snapshotId]/route.ts)
- [app/api/jobs/route.ts](app/api/jobs/route.ts)
- [components/artifacts/demo-card.tsx](components/artifacts/demo-card.tsx)
- [components/artifacts/image-card.tsx](components/artifacts/image-card.tsx)
- [components/artifacts/index.ts](components/artifacts/index.ts)
- [components/artifacts/invert-disc.tsx](components/artifacts/invert-disc.tsx)
- [components/artifacts/job-card.tsx](components/artifacts/job-card.tsx)
- [components/artifacts/steer-card.tsx](components/artifacts/steer-card.tsx)
- [components/artifacts/tool-call-card.tsx](components/artifacts/tool-call-card.tsx)
- [components/artifacts/use-image-snapshot.ts](components/artifacts/use-image-snapshot.ts)
- [components/artifacts/visual-card.tsx](components/artifacts/visual-card.tsx)
- [components/jobs-context.ts](components/jobs-context.ts)
- [scripts/lib/owned-smoke-lifetime.mjs](scripts/lib/owned-smoke-lifetime.mjs)
- [scripts/smoke-learner-images.mjs](scripts/smoke-learner-images.mjs)
- [src/agent/image-processing/learner-image-worker.mjs](src/agent/image-processing/learner-image-worker.mjs)
- [src/agent/prompts/teacher/55-images.md](src/agent/prompts/teacher/55-images.md)
- [src/agent/subagents/annotation-svg.ts](src/agent/subagents/annotation-svg.ts)
- [src/agent/tools/learner-image.ts](src/agent/tools/learner-image.ts)
- [tests/demos.test.tsx](tests/demos.test.tsx)
- [tests/learner-image-smoke-lifetime.test.ts](tests/learner-image-smoke-lifetime.test.ts)
- [tests/learner-image-snapshots.test.ts](tests/learner-image-snapshots.test.ts)
- [tests/learner-images.test.tsx](tests/learner-images.test.tsx)

</details>



## Purpose & Scope
This page documents the architecture, component hierarchy, and state management for artifacts and job cards within the LearnHarness client and server. LearnHarness uses an asynchronous "ack-and-steer" protocol for long-running sub-agents (`research`, `demo`, `visual`, `pdf`) and provides specialized interactive UI renderers for tool calls, sandboxed HTML demos, SVG figures, research briefs, learner image snapshots, and synchronous tool invocations.

Sources: `src/core/contracts/jobs.ts:1-152]`, `components/artifacts/index.ts:1-56]()`

---

## 1. Async Job Contracts & Protocol Mechanics
Sub-agent execution is decoupled from the teacher's immediate generation turn. When a tool like `demo`, `visual`, `research`, or `pdf` is invoked by the model mid-turn, the server executes it in the background and resolves the tool call immediately with a fire-and-forget acknowledgement string. 

The underlying data structures governing these operations are defined in `src/core/contracts/jobs.ts`:
*   `JobRecord`: Tracks job state (`id`, `kind`, `chatId`, `toolCallId`, `status`, `activity`, timestamps, result payload, error text, and accumulated usage) [src/core/contracts/jobs.ts:18-37()].
*   `JobUsage`: Tracks token usage, model identifiers, step counts, and `lastStep` call metrics for observability [src/core/contracts/jobs.ts:39-63()].
*   `accumulateJobUsage`: A pure function folding individual model call usage steps into a running `JobUsage` total [src/core/contracts/jobs.ts:97-120()].

```mermaid
graph TD
    TeacherAgent["Teacher Agent (Model)"] -->|Calls Tool Mid-Turn| ServerExec["Server Tool Execution"]
    ServerExec -->|Creates Record| JobStore["Job Store (jobStore)"]
    ServerExec -->|Returns Ack Immediately| TeacherAgent
    JobStore -->|Background Execution| SubagentRunner["Subagent Runner (runner.ts)"]
    SubagentRunner -->|Updates Activity Line| JobStore
    SubagentRunner -->|Completes & Builds Steer| WakePipeline["Wake Pipeline (server/jobs.ts)"]
    WakePipeline -->|Injects Steer Message| Transcript["Chat Transcript"]

    classDef default font-family:monospace;
```
Sources: `src/core/contracts/jobs.ts:1-152]`, `app/api/jobs/route.ts:1-23()`

---

## 2. Dispatch Cards & Live Activity Polling
The chat transcript displays tool call parts using the registry located in `components/artifacts/index.ts:23-56()`. For asynchronous background jobs, `DispatchCard` (`components/artifacts/dispatch-card.tsx`) matches the active job via `JobsContext` [components/jobs-context.ts] using the `toolCallId`.

*   **Running State (`DispatchActivityCard`):** Displays a loading indicator combined with elapsed execution time and a truncated live activity string (`job.activity`) [components/artifacts/dispatch-card.tsx()].
*   **Refused State (`DispatchRefusedCard`):** If a job is refused due to missing model configurations or missing provider keys, it renders an info card with a deep-link button opening the setup dialog [components/artifacts/dispatch-card.tsx()].
*   **Settled State:** Once a job reaches `done` or `error`, `DispatchCard` collapses into a quiet one-liner (`delivered` or `failed`) with an icon, yielding display priority to the incoming steer card [components/artifacts/dispatch-card.tsx()].

Sources: `components/artifacts/dispatch-card.tsx:1-120]`, `components/artifacts/index.ts:1-56]`, `components/jobs-context.ts:1-20()`

---

## 3. Subagent Steer Cards & Result Delivery
When a background job finishes successfully or fails, the wake pipeline injects a user-role native message containing a `data-subagent-artifact` part into the chat transcript. `SubagentSteerCard` inspects this payload and routes it to the appropriate output component without rendering a learner chat bubble [components/artifacts/steer-card.tsx:28-63()]:

*   `research` / `pdf`: Renders a quiet expandable completion badge (`ResearchCompleteBadge` / `PdfCompleteBadge`) utilizing native `<details>` elements enclosing the full markdown brief and citations [components/artifacts/steer-card.tsx:82-128()].
*   `demo`: Delegates to `DemoOutputCard` to host the sandboxed interactive application [components/artifacts/steer-card.tsx:58-59()].
*   `visual`: Delegates to `VisualOutputCard` to render the sanitized SVG figure [components/artifacts/visual-card.tsx:45-171](), [components/artifacts/steer-card.tsx:60-61()].
*   **Aborted Jobs:** Handled via `AbortedBadge` when encountering `data-subagent-aborted` parts [components/artifacts/steer-card.tsx:34-38,68-76()].

Sources: `components/artifacts/steer-card.tsx:1-129()`

---

## 4. Specialized Artifact Cards (Visuals, Demos, Briefs & Images)

### A. Visual Artifacts (`VisualCard` & `VisualOutputCard`)
Visual subagents produce SVG figures. Because these figures are model-authored for the learner's local execution, they undergo light hygiene sanitization [components/artifacts/visual-card.tsx:27-33()].
*   `svgNaturalWidth`: Parses explicit width declarations on the SVG root to support natural sizing rather than stretching narrow diagrams across full widths [components/artifacts/visual-card.tsx:29-37()].
*   **Brightness Inversion:** Users can toggle brightness inversion (`InvertDiscIcon`) which applies a CSS inversion filter (`invert(1) hue-rotate(180deg)`) and persists preferences through the artifact UI API route [components/artifacts/visual-card.tsx:64-73()], [components/artifacts/invert-disc.tsx:1-23()].

### B. Interactive Demos (`DemoCard` & `DemoOutputCard`)
Demos render interactive HTML/JS code inside a strictly sandboxed iframe (`sandbox="allow-scripts"` with no `allow-same-origin`) [components/artifacts/demo-card.tsx:12-27()].
*   `buildDemoSrcDoc`: Automatically injects `DEMO_BRIDGE_SCRIPT` before closing `</body>` tags [components/artifacts/demo-card.tsx:31-53()].
*   `reduceDemoBridgeState`: A pure state reducer processing incoming bridge messages (`demo-resize`, `demo-error`) to adjust frame height or capture execution errors [components/artifacts/demo-card.tsx:65-79()].

### C. Briefs (`ResearchBriefCard` & `PdfBriefCard`)
Render markdown briefs using `MessageResponse` alongside structured citation lists for web sources or page reference arrays (`pagesRead`, `pagesConsulted`) [components/artifacts/job-card.tsx:37-119()].

### D. Learner Images (`ImageCard` & `ImagePresentation`)
Learner-provided images (issue #363) render via `ImageCard` and `ImagePresentation`, displaying the photo alongside a caption row, download trigger, and fullscreen modal toggle [components/artifacts/image-card.tsx:49-128()].

```mermaid
graph TD
    SubagentResult["Subagent Result Payload"] -->|Kind: visual| VisualRenderer["VisualOutputCard (visual-card.tsx)"]
    SubagentResult -->|Kind: demo| DemoRenderer["DemoOutputCard (demo-card.tsx)"]
    SubagentResult -->|Kind: research/pdf| BriefRenderer["ResearchBriefCard / PdfBriefCard (job-card.tsx)"]
    
    VisualRenderer -->|Toggle Inversion| ArtifactUIRoute["POST /api/chats/[id]/artifact-ui"]
    DemoRenderer -->|Inject Bridge| BuildSrc["buildDemoSrcDoc()"]
    BuildSrc -->|Sandboxed IFrame| IFrame["<iframe sandbox='allow-scripts'>"]
    IFrame -->|PostMessage Reducer| ReduceState["reduceDemoBridgeState()"]

    classDef default font-family:monospace;
```
Sources: `components/artifacts/visual-card.tsx:1-183]`, `components/artifacts/demo-card.tsx:1-270]`, `components/artifacts/job-card.tsx:1-120]`, `components/artifacts/image-card.tsx:1-129()`

---

## 5. Learner Images & Image-Processing Worker
Learner-supplied images are processed, validated, normalized, and stored as snapshot records [src/agent/tools/learner-image.ts](), [src/agent/image-processing/learner-image-worker.mjs]().
*   **Normalization & Storage:** `loadLearnerImage` parses inputs, bakes EXIF orientations, performs format conversions, and saves snapshot blobs [src/agent/tools/learner-image.ts]().
*   **Snapshots API:** Snapshots are retrieved via client hooks [components/artifacts/use-image-snapshot.ts]() calling `GET /api/chats/[id]/images/[snapshotId]` [app/api/chats/[id]/images/[snapshotId]/route.ts]().
*   **SVG Annotation Validation:** `annotationPlacementProblem` validates structure and enforces exact `<image href="learner-image" .../>` placement for visual maker tasks [src/agent/subagents/annotation-svg.ts:7-41()].

```mermaid
graph TD
    LearnerInput["Learner File Path"] -->|loadLearnerImage()| Worker["Learner Image Worker (learner-image-worker.mjs)"]
    Worker -->|Normalized Blob & EXIF Bake| SnapshotStore["Chat Store (saveImageSnapshot)"]
    SnapshotStore -->|Snapshot ID| SnapshotRoute["GET /api/chats/[id]/images/[snapshotId]"]
    SnapshotRoute -->|useImageSnapshot()| ImagePresentation["ImagePresentation (image-card.tsx)"]

    classDef default font-family:monospace;
```
Sources: `src/agent/tools/learner-image.ts:1-100]`, `src/agent/image-processing/learner-image-worker.mjs:1-50]`, `components/artifacts/use-image-snapshot.ts:1-40]`, `app/api/chats/[id]/images/[snapshotId]/route.ts:1-30]`, `src/agent/subagents/annotation-svg.ts:1-41()`

---

## 6. Synchronous Tool-Call Cards (`ToolCallCard`)
Synchronous tools utilized by agents (such as filesystem operations `read`, `ls`, `find`, `grep`, or graph traversal queries `list_sessions`, `list_propositions`) are rendered via `ToolCallCard` (`components/artifacts/tool-call-card.tsx:64-120()`).
*   **Collapsed State:** Displays a quiet one-liner indicating the tool name and headline argument derived via `headlineArg` (e.g., file path or search pattern) [components/artifacts/tool-call-card.tsx:29-43,76-82()].
*   **Expanded State:** Unveils the full JSON input and output (or error text) within monospace preformatted blocks [components/artifacts/tool-call-card.tsx:83-117()].
*   **Output Text Formatting:** `outputText` safely formats string outputs or handles object payloads containing attached image counts [components/artifacts/tool-call-card.tsx:48-62()].

Sources: `components/artifacts/tool-call-card.tsx:1-120]`, `components/artifacts/index.ts:23-56()`

---

## 7. Artifact UI Route & Persistent UI State
Client-side adjustments to artifacts—such as toggling brightness inversion on figures or demos—are synchronized back to the server.

*   **API Endpoint:** `POST /api/chats/[id]/artifact-ui` receives state mutations tied to specific `messageId` entries [app/api/chats/[id]/artifact-ui/route.ts]().
*   **Persistence:** The server updates the underlying chat record, ensuring that view preferences survive page reloads and session exports [app/api/chats/[id]/artifact-ui/route.ts]().

Sources: `app/api/chats/[id]/artifact-ui/route.ts:1-30]`, `components/artifacts/visual-card.tsx:65-73]`, `components/artifacts/demo-card.tsx:150-158()`

---

## 8. Downloads & Export Helpers
Artifacts supporting user exports (such as downloading figures as standalone SVG files or saving image snapshots) rely on utility functions in `components/artifacts/download.ts` and `components/artifacts/image-card.tsx`:
*   `downloadFile`: Triggers client-side downloads by generating temporary object URLs and anchor click events [components/artifacts/visual-card.tsx:160()].
*   `slugFilename`: Converts titles and identifiers into clean, file-system-safe filenames [components/artifacts/download.ts](), [tests/demos.test.tsx:44()].
*   `imageDownloadName`: Computes safe file extensions based on stored mime types [components/artifacts/image-card.tsx:37-40()].

Sources: `components/artifacts/download.ts:1-30]`, `components/artifacts/visual-card.tsx:156-162]`, `components/artifacts/image-card.tsx:37-40]`, `tests/demos.test.tsx:44-45()`

---

# Page: Settings UI & Model Picker

# Settings UI & Model Picker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/model-picker.tsx](components/model-picker.tsx)
- [components/settings/appearance-section.tsx](components/settings/appearance-section.tsx)
- [components/settings/controls.tsx](components/settings/controls.tsx)
- [components/settings/keyboard-section.tsx](components/settings/keyboard-section.tsx)
- [components/settings/model-menu.tsx](components/settings/model-menu.tsx)
- [components/settings/search-menu-list.tsx](components/settings/search-menu-list.tsx)
- [components/settings/update-settings.tsx](components/settings/update-settings.tsx)
- [components/stats-bar.tsx](components/stats-bar.tsx)
- [components/update-banner.tsx](components/update-banner.tsx)
- [components/usage-format.ts](components/usage-format.ts)
- [src/core/settings-resolution.ts](src/core/settings-resolution.ts)
- [src/core/settings.ts](src/core/settings.ts)
- [src/server/settings-body.ts](src/server/settings-body.ts)
- [tests/automatic-updates.test.ts](tests/automatic-updates.test.ts)
- [tests/font-menu.test.tsx](tests/font-menu.test.tsx)
- [tests/render-settings.test.tsx](tests/render-settings.test.tsx)
- [tests/render-stats-bar.test.tsx](tests/render-stats-bar.test.tsx)
- [tests/render-update-banner.test.tsx](tests/render-update-banner.test.tsx)
- [tests/render-update-settings.test.tsx](tests/render-update-settings.test.tsx)
- [tests/research-settings.test.tsx](tests/research-settings.test.tsx)
- [tests/settings-body.test.ts](tests/settings-body.test.ts)
- [tests/settings-pure.test.ts](tests/settings-pure.test.ts)
- [tests/settings-resolution.test.ts](tests/settings-resolution.test.ts)
- [tests/settings.test.ts](tests/settings.test.ts)
- [tests/setup-dialog-interaction.test.tsx](tests/setup-dialog-interaction.test.tsx)
- [tests/web-search.test.ts](tests/web-search.test.ts)

</details>



## Purpose and Scope
This page documents the settings architecture, the Settings Dialog UI surfaces (`SettingsDialog`), the dual-bound conversation model picker (`ModelControl`), the observability stats bar (`StatsBar`), and the pure settings resolution and sanitization pipeline. It covers client-side state management, federated model catalogs, delta storage schemas, and server-side validation.

Sources: `components/model-picker.tsx:1-40]`, `src/core/settings.ts:1-29]`, `components/settings/settings-dialog.tsx:1-25]()`

---

## 1. Settings Dialog Structure & Sections

The settings interface is implemented as a modal overlay rather than a standalone route, allowing users to inspect configuration changes—such as appearance modifications—live behind the dialog [components/settings/settings-dialog.tsx:7-17](). 

The dialog features a left-hand navigation pane tracking six distinct sections: **General**, **Keys**, **Agent**, **Appearance**, **Graph**, and **Keyboard** [components/settings/settings-dialog.tsx:56-63]().

```mermaid
graph TD
    subGraph["Natural Language Space"]
        A["Settings Dialog Modal"] --> B["General Section"]
        A --> C["Keys Section (API Providers)"]
        A --> D["Agent Section (Slots & Tools)"]
        A --> E["Appearance Section (CSS Variables)"]
        A --> F["Graph Section (World Map)"]
        A --> G["Keyboard Section (Hotkeys)"]
    end
    subGraph2["Code Entity Space"]
        B --> H["parseGeneralSettingsBody() in src/server/settings-body.ts:86"]
        C --> I["KeysSection in components/settings/keys-section.tsx"]
        D --> J["AgentSection in components/settings/agent-section.tsx"]
        E --> K["AppearanceSection in components/settings/appearance-section.tsx"]
        F --> L["GraphSection in components/settings/appearance-section.tsx"]
        G --> M["KeyboardSection in components/settings/keyboard-section.tsx"]
    end
```
*Sources: `components/settings/settings-dialog.tsx:56-63]`, `src/server/settings-body.ts:86-97]`, `components/settings/keys-section.tsx:1-25]`, `components/settings/agent-section.tsx:1-45]`, `components/settings/appearance-section.tsx:33-45]`, `components/settings/keyboard-section.tsx:1-20]*`

The dialog maintains a single in-memory settings record instance for its lifetime [components/settings/settings-dialog.tsx:19-21](). Sections write deltas upstream via dedicated endpoints (`PUT /api/settings/*`) and trigger a global settings signal to synchronize dependent client components [components/settings/settings-dialog.tsx:15-17]().

Sources: `components/settings/settings-dialog.tsx:1-64]`

---

## 2. Model Picker & Slot System

The conversation model picker (`ModelControl`) enables users to assign capability tiers (*Strong*, *Cheap*, *Vision*) to execution roles [components/model-picker.tsx:25-39](). 

### Model Catalog Federation
The client hook `useModelCatalog()` queries `/api/models`, which federates keys dynamically. Saving an API key in the *Keys* section immediately widens the available model roster without requiring a full page reload [components/model-picker.tsx:12-18]().

| Slot Name | Target Roles & Use Cases | Default Fallback Behavior |
| :--- | :--- | :--- |
| `strong` | Prober, Teacher, and per-session default teacher | Must be configured via BYOK; no hardcoded factory fallback [src/core/settings.ts:8-10]() |
| `cheap` | Researcher, demo builder, extractor, auditor | Falls back to config definitions if unassigned [src/core/settings.ts:48-54]() |
| `vision` | Visual maker, PDF reader (image-capable models only) | Filtered to models supporting image input [components/settings/model-menu.tsx:63-68]() |

```mermaid
graph TD
    subGraph["Natural Language Space"]
        U["User Click Model Pill"] --> MC["ModelControl Component"]
        MC --> API["Fetch Federated Model Catalog"]
        MC --> Store["Read Chat Settings or Global Strong Slot"]
        API --> Menu["Render Searchable ModelMenuList"]
    end
    subGraph2["Code Entity Space"]
        MC --> Entity1["ModelControl in components/model-picker.tsx:40"]
        API --> Entity2["useModelCatalog in components/model-catalog.tsx"]
        Menu --> Entity3["ModelMenuList in components/settings/model-menu.tsx:37"]
    end
```
*Sources: `components/model-picker.tsx:40-101]`, `components/model-catalog.tsx:1-30]`, `components/settings/model-menu.tsx:37-103]*`

Sources: `components/model-picker.tsx:1-138]`, `components/settings/model-menu.tsx:37-103]`

---

## 3. Stats Bar & Observability

Positioned directly beneath the chat composer, the `StatsBar` component provides a compact footprint of token consumption and monetary cost, alongside the live `ModelControl` [components/stats-bar.tsx:23-40]().

### Context Windows and Cost Folding
* **Context Calculation**: Computes used tokens against contextual limits derived from the federated catalog (`catalogLimits`) [components/stats-bar.tsx:15-20]().
* **Honest Pricing**: Costs are computed using `sessionCost` and `turnCost` from core price tables [components/stats-bar.tsx:107-115](). If turns contain unpriced or unrecognized models, the display gracefully defaults to `"—"` instead of outputting a misleading `$0.00` [components/stats-bar.tsx:109-111]().

Sources: `components/stats-bar.tsx:1-229]`, `components/model-picker.tsx:16-22]`

---

## 4. Settings Resolution & Storage Contracts

Settings follow a **delta schema** strategy: records store explicit user choices only, while absent keys fall back to compiled factory defaults (`FACTORY_SETTINGS`) [src/core/settings.ts:6-16]().

### Sanitization and Server-Side Parsing
All settings bodies sent over HTTP pass through strict validation parsers before hitting storage ledgers [src/server/settings-body.ts:37-72](). 

```mermaid
graph TD
    Client["Client PUT /api/settings/:section"] --> Parser["parseAgentSettingsBody() / parseAppearanceSettingsBody()"]
    Parser -->|Malformed or Invalid Type| Err["Return HTTP 400 Bad Request"]
    Parser -->|Valid Structure| Sanitize["sanitizeUserSettings()"]
    Sanitize --> Disk["Persistence Layer (settings.json)"]
    Disk --> Resolve["resolveSettings()"]
    Resolve --> Runtime["Active Engine Execution"]
```
*Sources: `src/server/settings-body.ts:37-161]`, `src/core/settings.ts:18-28]*`

* **Forward Compatibility**: Unknown keys are preserved verbatim during sanitization so newer configuration properties are not wiped out by older client builds [src/core/settings.ts:20-22]().
* **Graceful Degradation**: Out-of-range numeric properties clamp to valid boundaries, whereas invalid types drop back to factory defaults without throwing exceptions [src/core/settings.ts:22-24]().

Sources: `src/core/settings.ts:1-144]`, `src/server/settings-body.ts:37-161]`, `src/core/settings-resolution.ts:1-105]`

---

## 5. Appearance, Graph & Sub-sections

The appearance section (`AppearanceSection`) maps user-configurable visual styles to CSS variables applied on the document root [components/settings/appearance-section.tsx:33-45](). 

* **Color Derivation**: Custom backgrounds derive corresponding card, popover, border, and secondary color curves programmatically via `derivedPalette()` [tests/settings-pure.test.ts:45-70]().
* **Font Enumeration**: Uses `window.queryLocalFonts()` in desktop environments to list installed font families, falling back gracefully to a curated list in standard web browsers [components/settings/appearance-section.tsx:75-152]().

Sources: `components/settings/appearance-section.tsx:33-167]`, `tests/settings-pure.test.ts:26-108]`

---

## Sources
* `src/core/settings.ts`
* `src/core/settings-resolution.ts`
* `components/model-picker.tsx`
* `components/stats-bar.tsx`
* `components/settings/settings-dialog.tsx`
* `components/settings/agent-section.tsx`
* `components/settings/appearance-section.tsx`
* `components/settings/model-menu.tsx`
* `src/server/settings-body.ts`
* `tests/render-settings.test.tsx`
* `tests/render-stats-bar.test.tsx`
* `tests/settings-pure.test.ts`
* `tests/settings.test.ts`

---

# Page: Desktop App & Release

# Desktop App & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/background.png](build/background.png)
- [build/background@2x.png](build/background@2x.png)
- [docs/assets/lh_banner_dark.svg](docs/assets/lh_banner_dark.svg)
- [docs/assets/lh_banner_light.svg](docs/assets/lh_banner_light.svg)
- [docs/desktop-release.md](docs/desktop-release.md)
- [electron-builder.yml](electron-builder.yml)
- [electron/server-title-guard.cjs](electron/server-title-guard.cjs)
- [next-env.d.ts](next-env.d.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/verify-release.ts](scripts/verify-release.ts)
- [tests/graph-context.test.ts](tests/graph-context.test.ts)
- [tests/server-title-guard.test.ts](tests/server-title-guard.test.ts)
- [tests/verify-release.test.ts](tests/verify-release.test.ts)

</details>



This page provides a high-level overview of the Electron desktop shell, packaging configuration, and release pipeline for LearnHarness. The desktop application wraps the compiled Next.js production standalone server inside a native application shell while maintaining isolated user data directories (`LH_DATA_DIR`) and background service helpers [package.json:14](), [electron/main.cjs:5-10]().

For detailed technical breakdowns, see the following child pages:
- **[Electron Shell](#6.1)** — Window lifecycle management in `electron/main.cjs`, preload bridge, browser-service readiness guarantees, and update banners.
- **[Packaging & Distribution](#6.2)** — Configuration in `electron-builder.yml`, standalone server bundling via `extraResources`, signing, notarization, and icon generation assets.
- **[Release Pipeline & Scripts](#6.3)** — GitHub release automation workflows in `.github/workflows/release.yml`, verification scripts in `scripts/verify-release.ts`, and smoke tests.

---

## 6.1 Electron Shell

The desktop application uses a thin launcher and security boundary located in `electron/main.cjs`. Rather than embedding business logic within the native process, the Electron main process spawns the compiled Next.js standalone server as a child process bound to loopback (`127.0.0.1`), passing configuration via environment variables and managing the isolated user data directory [package.json:14](), [electron/main.cjs:5-10]().

It also instantiates a helper process (`--browser-service`) that utilizes the application's underlying Chromium instance for tasks requiring JavaScript execution, connecting over Chrome DevTools Protocol (CDP) [electron/main.cjs:64-70](). Startup readiness and loopback verification are strictly validated using helper readiness routines before any client can access the CDP endpoint [docs/desktop-release.md:20-35]().

### Diagram: Electron Shell & Browser Service Boot Sequence

```mermaid
graph TD
  Start["app.whenReady()"] --> CheckInstance{"requestSingleInstanceLock()"}
  CheckInstance -- "False" --> Quit["app.quit()"]
  CheckInstance -- "True" --> CheckArgs{"args.includes('--browser-service')"}
  CheckArgs -- "Yes" --> BrowserSvc["waitForBrowserService() on CDP port"]
  CheckArgs -- "No" --> SpawnServer["spawn('node', [server.js])"]
  SpawnServer --> CreateWin["new BrowserWindow()"]
```
*Figure 1: Control flow distinguishing the primary application window lifecycle from the isolated browser service helper process in `electron/main.cjs`.*

Sources: `electron/main.cjs`, `package.json`, `docs/desktop-release.md`

---

## 6.2 Packaging & Distribution

Packaging is driven by `electron-builder` configured in `electron-builder.yml` [electron-builder.yml:1-12](). To avoid issues with read-only ASAR archives and native module loading, the production Next.js standalone server bundle is shipped uncompressed outside the ASAR container via the `extraResources` mapping [electron-builder.yml:4-8]().

The build configuration secures macOS execution through the hardened runtime, manual entitlements (`build/entitlements.mac.plist`), Developer ID application certificate code-signing, and automated notarization and ticket stapling [electron-builder.yml:117-128](). Asset pipelines generate multi-resolution platform icons for macOS (`build/icon.icon`), Windows (`build/icon.ico`), and Linux (`build/icon.png`) targets [electron-builder.yml:16-28]().

### Diagram: Packaging and Resource Layout

```mermaid
graph TD
  subgraph "electron-builder.yml"
    NextBuild[".next/standalone (server build)"] --> ExtraRes["extraResources -> server/"]
    MainSrc["electron/main.cjs & package.json"] --> AsarPack["app.asar (Electron Shell)"]
    Guard["electron/server-title-guard.cjs"] --> ExtraResMac["macOS extraResources"]
  end
  ExtraRes --> FinalDist["dist/ (electron-builder Output)"]
  AsarPack --> FinalDist
  ExtraResMac --> FinalDist
```
*Figure 2: Separation of the ASAR application shell from the uncompressed standalone server binaries and title guard in `extraResources` during distribution builds.*

Sources: `electron-builder.yml`, `electron/server-title-guard.cjs`, `docs/desktop-release.md`

---

## 6.3 Release Pipeline & Scripts

The release process relies on automated scripts defined in `package.json` and workflow definitions in `.github/workflows/release.yml` [package.json:15-25](), [.github/workflows/release.yml:1-10](). The primary packaging command (`desktop:dist`) cleans prior artifacts, builds the Next.js application, executes provider and runtime smoke tests, and invokes `electron-builder` with appropriate developer identities and keychain profiles [package.json:24]().

Post-build verification is automated via `scripts/verify-release.ts`, which inspects release drafts and update feeds (such as `latest-mac.yml`) to ensure strict asset inventory completeness across macOS, Windows, and Linux distribution targets [docs/desktop-release.md:60-78](), [tests/verify-release.test.ts:66-81]().

Sources: `package.json`, `.github/workflows/release.yml`, `scripts/verify-release.ts`, `docs/desktop-release.md`

---

# Page: Electron Shell

# Electron Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [components/settings/update-settings.tsx](components/settings/update-settings.tsx)
- [components/sidebar.tsx](components/sidebar.tsx)
- [components/update-banner.tsx](components/update-banner.tsx)
- [electron/attachment-picker.cjs](electron/attachment-picker.cjs)
- [electron/main.cjs](electron/main.cjs)
- [electron/preload.cjs](electron/preload.cjs)
- [tests/attachment-picker.test.ts](tests/attachment-picker.test.ts)
- [tests/automatic-updates.test.ts](tests/automatic-updates.test.ts)
- [tests/desktop-platform.test.ts](tests/desktop-platform.test.ts)
- [tests/file-path-preload.test.ts](tests/file-path-preload.test.ts)
- [tests/render-update-banner.test.tsx](tests/render-update-banner.test.tsx)
- [tests/render-update-settings.test.tsx](tests/render-update-settings.test.tsx)

</details>



The Electron shell provides a thin desktop launcher and security boundary around LearnHarness's production Next.js standalone server (`server.js`) [electron/main.cjs:1-57](). It is not a host for application logic; all business logic, turn generation, knowledge graph management, and extraction run entirely inside the Next.js server [electron/main.cjs:4-10](). This document details the main process window/lifecycle management, the secure preload bridge, the attachment picker security model, the background browser-service readiness helper, and the auto-update banner integration.

---

## 1. Main Process Lifecycle & Single-Instance Architecture

The main process entry point resides in `electron/main.cjs` [electron/main.cjs:1](). It performs critical environment setup, enforces single-instance execution, manages the Next.js child process lifespan, and coordinates helper modes.

### Startup and Initialization Flow
Upon launch, `electron/main.cjs` determines whether it is running as the main application shell or as an isolated background helper (`--browser-service`) [electron/main.cjs:79-111](). 

1. **Product Naming and `userData` Paths**: The application name is explicitly set to `"LearnHarness"` via `app.setName(PRODUCT_NAME)` to ensure consistent Application Support paths across packaged builds and development environments [electron/main.cjs:48-56](). When `LH_DEV_URL` is active, the `userData` path appends `-dev` to prevent development shells from colliding with production profiles [electron/main.cjs:117-119]().
2. **Single-Instance Enforcement**: `app.requestSingleInstanceLock()` ensures that second instances do not spawn separate UI windows or contend for locks on the same data directory [electron/main.cjs:124-126](). Secondary invocations trigger the `second-instance` event, which restores and focuses the primary window [electron/main.cjs:127-133]().

```mermaid
graph TD
    title "Electron Process Initialization Flow"
    Start["Node Process Launch (electron/main.cjs)"] --> CheckArg{"process.argv includes --browser-service?"}
    CheckArg -- "Yes" --> SpawnHelper["Run browser-service Helper Setup"]
    CheckArg -- "No" --> CheckDev{"process.env.LH_DEV_URL set?"}
    CheckDev -- "Yes" --> SuffixUserData["app.setPath userData suffix -dev"]
    CheckDev -- "No" --> StandardPath["Use Standard userData Paths"]
    SuffixUserData --> LockCheck["app.requestSingleInstanceLock()"]
    StandardPath --> LockCheck
    LockCheck -- "Already Running" --> Quit["app.quit()"]
    LockCheck -- "Acquired" --> MainBoot["Execute main() Bootstrap"]

    Sources: [electron/main.cjs:48-136]()
```

Sources: [electron/main.cjs:1-136]()

---

## 2. Preload Bridge and IPC Architecture

LearnHarness enforces strict security by running the renderer with `contextIsolation` and `sandbox` enabled [electron/preload.cjs:1-5](). The sole communication channel between the sandboxed renderer and the main process is exposed via `electron/preload.cjs` [electron/preload.cjs:32-106]().

### Exposed `window.lh` API Surface
Using `contextBridge.exposeInMainWorld`, the preload script attaches a frozen `lh` object to the global window context [electron/preload.cjs:41-106](). Key functions and properties include:

* `platform`: A read-only string (`process.platform`) indicating the operating system, used by UI components to adjust window-control gutter paddings [components/sidebar.tsx:64] [electron/preload.cjs:42]().
* `expandWindow()`: Sends an `lh:expand-window` IPC message to widen the window if it falls below the sidebar auto-close threshold (`928px`) [components/sidebar.tsx:54] [electron/preload.cjs:80]().
* Zoom Management (`onZoom`, `getZoom`): Subscribes to window zoom changes (`lh:zoom`) to sync physical-constant UI lengths [components/sidebar.tsx:75-77] [electron/preload.cjs:81-86]().
* Auto-Update Channels (`onUpdateStatus`, `installUpdate`, `checkForUpdates`): Listens for staged update notifications (`lh:update-status`) and triggers silent quit-and-install routines [electron/preload.cjs:87-94]().

```mermaid
graph LR
    title "Preload Bridge Code Entity Space"
    Renderer["Renderer Context window.lh"] -->|"ipcRenderer.send / invoke"| Preload["electron/preload.cjs"]
    Preload -->|"contextBridge.exposeInMainWorld"| BridgeAPI["window.lh API"]
    BridgeAPI -->|"lh:expand-window"| MainProc["electron/main.cjs"]
    BridgeAPI -->|"lh:update-install"| MainProc
    MainProc -->|"lh:update-status"| Preload

    Sources: [electron/preload.cjs:32-106](), [electron/main.cjs:27-34]()
```

Sources: [electron/preload.cjs:32-106](), [components/sidebar.tsx:60-86]()

---

## 3. Attachment Picker Security & Workflow

The native attachment picker (`electron/attachment-picker.cjs`) allows selecting local directories as course attachments without granting arbitrary filesystem access or executing enumeration in the renderer [electron/attachment-picker.cjs:1-14]().

### Security Model and Validation
When `chooseAttachmentFolder()` is invoked via the preload bridge, the main process validates the request before displaying a dialog:
1. **Window Verification**: `BrowserWindow.fromWebContents(event.sender)` ensures the request originates from a registered application window (`trustedAppWindows`) [electron/attachment-picker.cjs:6-8]().
2. **Origin Validation**: `trustedSender(event, origin, BrowserWindow)` guards against cross-site subframe manipulation [electron/attachment-picker.cjs:8]().
3. **Mode Whitelisting**: The picker strictly enforces `mode === "folder"`, rejecting any other renderer-supplied parameters [electron/attachment-picker.cjs:9]().

```mermaid
graph TD
    title "Attachment Picker Verification Flow"
    RendererPick["window.lh.chooseAttachmentFolder()"] -->|"ipcRenderer.invoke lh:attachment:pick"| MainHandler["pickAttachmentPath (electron/attachment-picker.cjs)"]
    MainHandler --> CheckWin{"BrowserWindow.fromWebContents is trusted?"}
    CheckWin -- "No" --> Reject["Throw Untrusted desktop request"]
    CheckWin -- "Yes" --> CheckOrigin{"trustedSender matches origin?"}
    CheckOrigin -- "No" --> Reject
    CheckOrigin -- "Yes" --> CheckMode{"mode === folder?"}
    CheckMode -- "No" --> RejectMode["Throw Unsupported mode"]
    CheckMode -- "Yes" --> OpenDialog["dialog.showOpenDialog openDirectory"]
    OpenDialog --> ReturnPath["Return absolute folder path or null"]

    Sources: [electron/attachment-picker.cjs:4-12](), [electron/preload.cjs:46]()
```

Sources: [electron/attachment-picker.cjs:1-14](), [tests/attachment-picker.test.ts:20-44]()

---

## 4. Browser-Service Readiness & Helper Lifespan

Certain background agent jobs (such as complex visual rendering or demo execution) require a headless browser instance. Rather than relying on external system installations, the application spawns an isolated instance of its own binary via `<binary> --browser-service` [electron/main.cjs:79-111]().

### CDP Handshake and Readiness Validation
The browser service helper starts a hidden `BrowserWindow`, sets up a remote debugging port, and verifies loopback connectivity using `waitForBrowserService` defined in `electron/browser-service-readiness.cjs` [electron/main.cjs:94-105]() [electron/browser-service-readiness.cjs:1-92]().

1. **Loopback Port Allocation**: `freePort()` assigns an ephemeral TCP port via `net.createServer()` [electron/main.cjs:94]().
2. **CDP HTTP Polling**: `waitForBrowserService()` polls `http://127.0.0.1:<port>/json/version` with strict response size limits and timeout bounds [electron/browser-service-readiness.cjs:10-92]().
3. **WebSocket Validation**: It validates that the returned `webSocketDebuggerUrl` matches loopback constraints (`ws://127.0.0.1:<port>/devtools/browser/...`), rejecting unauthorized schemas or external IP configurations [electron/browser-service-readiness.cjs:70-82]().
4. **IPC Lifetime Coupling**: The helper maintains an active IPC channel connection to the parent process; if the parent disconnects or dies, the helper terminates immediately [electron/main.cjs:83-91]().

```mermaid
graph TD
    title "Browser-Service Readiness Verification Loop"
    Start["Helper Launch & Port Allocation"] --> OpenWindow["Create Hidden BrowserWindow"]
    OpenWindow --> PollCDP["HTTP GET /json/version"]
    PollCDP --> CheckStatus{"HTTP 200 & Valid Size?"}
    CheckStatus -- "No / Retry" --> Delay["Wait retryMs"] --> PollCDP
    CheckStatus -- "Yes" --> ParseJSON["Parse webSocketDebuggerUrl"]
    ParseJSON --> ValidateURL{"Strict Loopback & ws:// Schema?"}
    ValidateURL -- "Invalid" --> Delay
    ValidateURL -- "Valid" --> EmitReady["Log BROWSER_SERVICE_CDP <port>"]

    Sources: [electron/main.cjs:79-111](), [electron/browser-service-readiness.cjs:10-92]()
```

Sources: [electron/browser-service-readiness.cjs:1-94](), [electron/main.cjs:79-111]()

---

## 5. Auto-Update Channel and UI Integration

When running in packaged desktop distributions, the Electron shell manages background update downloads. Once an update is staged, it communicates status down to the renderer layer [components/update-banner.tsx:3-12]().

### `UpdateBanner` Component
The `UpdateBanner` React component ([components/update-banner.tsx:18-48]()) acts as the user-facing notification interface for staged updates:
* **Subscription**: Subscribes to update events via `window.lh.onUpdateStatus()` and fetches initial snapshot via `getUpdateState()` [components/settings/update-settings.tsx:24-45]().
* **Rendering Guard**: In non-Electron environments (such as pure browser or development modes), `window.lh` is undefined, causing the component to return `null` and remain hidden [components/update-banner.tsx:8-21]().
* **Action Handling**: Clicking the "Restart" button invokes `window.lh.installUpdate()`, commanding the main process to terminate server tasks and restart the application with the new version [components/update-banner.tsx:31-37]() [electron/preload.cjs:92]().

Sources: [components/update-banner.tsx:1-48](), [components/settings/update-settings.tsx:24-45](), [electron/preload.cjs:87-94]()

---

# Page: Packaging & Distribution

# Packaging & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/entitlements.mac.plist](build/entitlements.mac.plist)
- [electron-builder.yml](electron-builder.yml)
- [electron/server-title-guard.cjs](electron/server-title-guard.cjs)
- [next-env.d.ts](next-env.d.ts)
- [next.config.ts](next.config.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/build-server.mjs](scripts/build-server.mjs)
- [src/agent/subagents/headless.ts](src/agent/subagents/headless.ts)
- [tests/graph-context.test.ts](tests/graph-context.test.ts)
- [tests/pdf-native-render.test.ts](tests/pdf-native-render.test.ts)
- [tests/server-title-guard.test.ts](tests/server-title-guard.test.ts)

</details>



## Purpose and Scope

This page covers the packaging and distribution architecture for the LearnHarness desktop application. It details the Next.js standalone server configuration (`next.config.ts`), the curation script (`scripts/build-server.mjs`), the `electron-builder` configuration (`electron-builder.yml`), icon and asset pipelines, code signing, hardened runtime entitlements (`build/entitlements.mac.plist`), and the macOS backend process title isolation guard (`electron/server-title-guard.cjs`).

---

## Packaging Topology & Server Curation

LearnHarness uses a split packaging topology to bundle the Electron shell and the Next.js server into native deliverables [electron-builder.yml:1](). Because native Node modules require specialized runtime environments and processes change directories (`process.chdir()`) during execution, the build process divides the application into two distinct realms:

1. **The ASAR Archive (`app.asar`)**: Contains only the lightweight Electron shell (`electron/main.cjs`), configuration metadata (`package.json`), and necessary runtime dependencies like `electron-updater` and `jose` [electron-builder.yml:29-86](). Production node modules are explicitly filtered using gitignore-style ordering (`!**/*` followed by explicit inclusions) to avoid bloating the read-only archive [electron-builder.yml:29-56]().
2. **External Resources (`extraResources`)**: The Next.js standalone server (`.next/standalone`) is compiled by `next.config.ts` [next.config.ts:19]() and curated by `scripts/build-server.mjs` before being shipped via `extraResources` into an external `server` directory [electron-builder.yml:86-101](), [scripts/build-server.mjs:16-18]().

### Next.js Standalone Configuration & Tracing
The Next.js configuration defines strict tracing rules to capture dynamic SDK assets, platform-specific binaries, and JSON catalogs while excluding sensitive user data or development artifacts [next.config.ts:7-122]():

- **`output: "standalone"`**: Emits a self-contained server bundle under `.next/standalone/` [next.config.ts:19]().
- **`outputFileTracingExcludes`**: Prevents user data directories, database ledgers, developer environment files, and local BYOK credential files (`auth.json`, `chatgpt-credentials.json`) from leaking into the build bundle [next.config.ts:52-61]().
- **`outputFileTracingIncludes`**: Forcibly retains runtime-loaded JSON catalogs, legacy PDF.js worker files, Skia canvas platform binaries (`@napi-rs/canvas-*`), and vector rasterizers (`@resvg/resvg-js-*`) that would otherwise be pruned by static AST tracing [next.config.ts:73-110]().
- **`serverExternalPackages`**: Keeps engine dependencies like `@earendil-works/pi-ai` and `pdfjs-dist` external to prevent bundling bundler-incompatible Node streams and native worker references [next.config.ts:114-121]().

### Payload Curation (`scripts/build-server.mjs`)
The `scripts/build-server.mjs` script acts as a mandatory build gate [scripts/build-server.mjs:1-12](). It executes the following curation steps:
1. Copies Next.js static assets (`.next/static`) and public files (`public`) into the standalone directory [scripts/build-server.mjs:30-40]().
2. Asserts that no session data directories (`data/`) or developer secrets (`auth.json`, API keys) have leaked into the payload [scripts/build-server.mjs:42-62]().
3. Removes build-only debris such as previous installers under `dist/` and the development Electron runtime (`node_modules/electron`) [scripts/build-server.mjs:64-78]().
4. Verifies the presence of runtime-read prompt assets (`src/agent/system-prompt.md`) [scripts/build-server.mjs:80-90]().

```mermaid
graph TD
    subgraph "ServerCompilationAndCuration"
    A[NextConfig: next.config.ts] -->|Emits Standalone| B[.next/standalone]
    C[BuildScript: scripts/build-server.mjs] -->|Copies Static Assets| D[.next/standalone/.next/static]
    C -->|Validates Exclusions| E[SecurityCheck: auth.json and data/ absent]
    C -->|Prunes Debris| F[CleanDist: removes standalone dist/ and electron]
    F -->|Produces Payload| G[ElectronAppRoot/server]
    end
```
*Sources: [next.config.ts:7-122](), [scripts/build-server.mjs:1-91]()*

Sources: [next.config.ts:7-122](), [scripts/build-server.mjs:1-91]()

---

## Platform Icons & Build Assets

Icons and desktop build artwork are organized in the `build/` directory and compiled per target operating system [electron-builder.yml:16-28]():

- **macOS (`build/icon.icon`)**: An Icon Composer document with layered Liquid Glass vector assets compiled by Xcode's `actool` into an `Assets.car` and fallback ICNS [electron-builder.yml:16-21]().
- **Windows (`build/icon.ico`)**: Generated from flat vector sources (`build/icon-flat.svg`) via `scripts/make-icons.mjs` spanning 16px to 256px resolution [electron-builder.yml:24-28]().
- **Linux (`build/icon.png`)**: A 512×512 PNG asset featuring a rounded squircle layout with native transparency [electron-builder.yml:26-28]().

```mermaid
graph TD
    subgraph "BuildAssetPipeline"
    A[VectorAsset: build/icon-flat.svg] -->|scripts/make-icons.mjs| B[WindowsIcon: build/icon.ico]
    A -->|scripts/make-icons.mjs| C[LinuxIcon: build/icon.png]
    D[IconComposer: build/icon.icon] -->|actool| E[MacBundleAssets: Assets.car & ICNS]
    end
```
*Sources: [electron-builder.yml:16-28]()*

Sources: [electron-builder.yml:16-28]()

---

## Code Signing, Hardened Runtime & Title Isolation

macOS production builds enforce strict security standards, hardened runtimes, entitlements, and background process management:

- **Hardened Runtime**: Configured via `hardenedRuntime: true` [electron-builder.yml:129]() and `build/entitlements.mac.plist` [electron-builder.yml:130]().
- **Entitlements**: Explicitly grants V8 JIT execution (`com.apple.security.cs.allow-jit`) and microphone access (`com.apple.security.device.audio-input`) for speech-to-text recording [build/entitlements.mac.plist:1-21]().
- **Process Title Isolation (`electron/server-title-guard.cjs`)**: On macOS, when Next.js starts under Electron's Node mode (`ELECTRON_RUN_AS_NODE=1`), it attempts to modify `process.title`. In macOS Launch Services, this triggers an unwanted foreground application registration. To prevent this, `electron/server-title-guard.cjs` overrides `process.title` with a getter/setter wrapper that records string assignments locally in JavaScript without invoking native process renaming APIs [electron/server-title-guard.cjs:1-24](), tested thoroughly in `tests/server-title-guard.test.ts` [tests/server-title-guard.test.ts:1-50]().

```mermaid
graph TD
    subgraph "TitleGuardAndSigning"
    A[ElectronMain: electron/main.cjs] -->|Spawns Server with --require| B[TitleGuard: electron/server-title-guard.cjs]
    B -->|Intercepts Setter| C[ProcessTitle: JS-only string assignment]
    C -->|Prevents| D[LaunchServices: Unwanted foreground app registration]
    E[Entitlements: build/entitlements.mac.plist] -->|Enforces| F[HardenedRuntime: allow-jit and audio-input]
    end
```
*Sources: [electron/server-title-guard.cjs:1-24](), [tests/server-title-guard.test.ts:1-50](), [build/entitlements.mac.plist:1-21]()*

Sources: [electron/server-title-guard.cjs:1-24](), [tests/server-title-guard.test.ts:1-50](), [build/entitlements.mac.plist:1-21]()

---

## Release Targets & Distribution

Distribution outputs are segmented by operating system to support automated updates via `electron-updater`:
- **macOS**: Emits `LearnHarness-<version>-arm64.dmg` for end users and `LearnHarness-<version>-arm64-mac.zip` with its corresponding `.blockmap` file for Squirrel.Mac auto-updates [electron-builder.yml:109-118]().
- **Windows**: Emits an NSIS setup executable (`LearnHarness-<version>-x64-setup.exe`) [package.json:24]().
- **Linux**: Emits AppImage and Debian package formats [package.json:24]().

Sources: [package.json:15-24](), [electron-builder.yml:1-135]()

---

# Page: Release Pipeline & Scripts

# Release Pipeline & Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build/background.png](build/background.png)
- [build/background@2x.png](build/background@2x.png)
- [docs/assets/lh_banner_dark.svg](docs/assets/lh_banner_dark.svg)
- [docs/assets/lh_banner_light.svg](docs/assets/lh_banner_light.svg)
- [docs/desktop-release.md](docs/desktop-release.md)
- [scripts/backfill-graph.ts](scripts/backfill-graph.ts)
- [scripts/import-notes.ts](scripts/import-notes.ts)
- [scripts/smoke-compression-runtime.mjs](scripts/smoke-compression-runtime.mjs)
- [scripts/smoke-provider-runtime.mjs](scripts/smoke-provider-runtime.mjs)
- [scripts/smoke-server.mjs](scripts/smoke-server.mjs)
- [scripts/verify-release.ts](scripts/verify-release.ts)
- [tests/next-compression-drain.test.ts](tests/next-compression-drain.test.ts)
- [tests/provider-runtime-payload.test.ts](tests/provider-runtime-payload.test.ts)
- [tests/provider-tracing.test.ts](tests/provider-tracing.test.ts)
- [tests/verify-release.test.ts](tests/verify-release.test.ts)

</details>



This page details the release workflow, packaging scripts, pre-flight quality gates, verify-release tooling, runtime smoke tests, database/note utility scripts, and repository issue templates for LearnHarness.

---

## Purpose and Scope

The release pipeline ensures that LearnHarness is packaged identically across macOS, Windows, and Linux, with strict validation of payloads, code signatures, notarization, and update feeds. It coordinates CI quality gates, standalone server compilation (`next build --output standalone`), script curation (`scripts/build-server.mjs`), smoke testing (`scripts/smoke-server.mjs`, `scripts/smoke-provider-runtime.mjs`), database/note utility scripts (`scripts/backfill-graph.ts`, `scripts/import-notes.ts`), and the final GitHub release verification gate (`scripts/verify-release.ts`).

Sources: `docs/desktop-release.md:1-70` [], `.github/workflows/release.yml:1-176` []

---

## 1. Release Architecture & Workflow Topology

The release pipeline executes via GitHub Actions (`.github/workflows/release.yml`) on tag pushes (`v*`) or manual dispatches. It splits responsibilities into four phases: **Quality Gates**, **Draft Preparation**, **Parallel OS Packaging & Runtime Smoke**, and **Release Verification**.

```mermaid
graph TD
    subgraph "Phase 1: Quality Gates"
        A["Push Tag v* / Dispatch"/.github/workflows/release.yml:4-8] --> B["quality job (ubuntu-24.04)/.github/workflows/release.yml:22-25"]
        B --> C["Tag Validation/.github/workflows/release.yml:33-43"]
        B --> D["npm run typecheck/.github/workflows/release.yml:44"]
        B --> E["npm test & lint/.github/workflows/release.yml:45-46"]
    end

    subgraph "Phase 2: Draft Prep"
        C --> F["draft job (ubuntu-24.04)/.github/workflows/release.yml:48-52"]
        F --> G["Create or Reuse Single GitHub Draft/.github/workflows/release.yml:58-84"]
    end

    subgraph "Phase 3: Parallel OS Packaging & Smoke"
        G --> H["package mac-arm64/.github/workflows/release.yml:95-97"]
        G --> I["package windows-x64/.github/workflows/release.yml:98-100"]
        G --> J["package linux-x64/.github/workflows/release.yml:101-103"]
        
        H --> K["Native Renderer Tests/.github/workflows/release.yml:126-130"]
        K --> L["npm run build & build-server.mjs/.github/workflows/release.yml:131-134"]
        L --> M["smoke-server.mjs --electron/.github/workflows/release.yml:135"]
        M --> N["Sign, Notarize & Publish Draft/.github/workflows/release.yml:151-165"]
    end

    subgraph "Phase 4: Release Gate"
        N --> O["verify job / docs/desktop-release.md:56-60"]
        O --> P["scripts/verify-release.ts / tests/verify-release.test.ts:1-22"]
        P --> Q["Assert 11 Assets & Feeds Complete"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q default;
```

Sources: `.github/workflows/release.yml:1-176` [], `docs/desktop-release.md:40-70` []

---

## 2. Server Curation & Payload Safety (`build-server.mjs`)

Next.js generates a self-contained production bundle via `output: "standalone"` inside `.next/standalone/`. However, static assets (`public/`, `.next/static/`) and payload hygiene require explicit script curation.

`scripts/build-server.mjs` executes the following sequential safety and curation steps:
1. **Static Copy**: Copies `.next/static` to `.next/standalone/.next/static` and `public/` to `.next/standalone/public`.
2. **Data Leakage Refusal**: Asserts that `data/` does not exist under `.next/standalone/`, preventing local session histories from shipping inside desktop application binaries.
3. **Secret Protection**: Asserts that development keys like `auth.json`, `.env`, and `.env.local` are absent from the standalone directory.
4. **Build Artifact Cleanups**: Removes standalone-root `dist/` folders and development `node_modules/electron/` packages, keeping core agent packages intact.
5. **Prompt Asset Verification**: Validates that required markdown system prompts are present in the traced output.

```mermaid
graph TD
    A[".next/standalone/ Output"] --> B["Copy .next/static & public/"]
    B --> C["Assert data/ Excluded"]
    C --> D["Assert auth.json & .env* Excluded"]
    D --> E["Remove Standalone-Root dist/ & node_modules/electron/"]
    E --> F["Assert Prompt Assets Present"]
    F --> G["Server Payload Ready for Smoke Test"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G default;
```

Sources: `docs/desktop-release.md:19-39` [], `scripts/smoke-server.mjs:38-40` []

---

## 3. Standalone Boot & Runtime Smoke Tests

To prevent shipping broken builds where dependency trace failures result in runtime HTTP 500 errors or initialization crashes, the pipeline executes rigorous smoke tests before packaging.

### Standalone Server Smoke (`scripts/smoke-server.mjs`)
- **Runtime Selection**: Spawns `.next/standalone/server.js` using Electron’s bundled Node (`ELECTRON_RUN_AS_NODE=1`) when `--electron` is passed, or host Node [scripts/smoke-server.mjs:41-42]().
- **Isolated Environment**: Assigns an ephemeral kernel port via `net.createServer()`, points `LH_DATA_DIR` and `LH_AUTH_FILE` to a throwaway temporary directory under `os.tmpdir()`, and runs with `NODE_ENV=production` [scripts/smoke-server.mjs:54-64, 91-94]().
- **HTTP Probe Suite**: Polls `GET /` until a `200 OK` response is received (within a 30-second timeout), then validates GET endpoints: `/api/graph`, `/api/models`, and `/api/settings` [scripts/smoke-server.mjs:44-47, 154-171]().
- **Cleanup**: Ensures the child server process receives `SIGTERM` (escalating to `SIGKILL`) on exit or failure to prevent port locking [scripts/smoke-server.mjs:134-150]().

### Provider Runtime Smoke (`scripts/smoke-provider-runtime.mjs`)
- **Offline SDK Initialization**: Evaluates Pi's lazy adapters and constructs real SDK clients offline without making network requests [scripts/smoke-provider-runtime.mjs:1-8, 38-57]().
- **Sentinel Interception**: Hooks the SDK request dispatch (`onPayload`) to assert that native chat implementations (`google-generative-ai`, `bedrock-converse-stream`, etc.) successfully reach payload construction and throw an expected sentinel error rather than failing silently [scripts/smoke-provider-runtime.mjs:102-118]().

```mermaid
graph TD
    A["scripts/smoke-server.mjs"] --> B["Spawn .next/standalone/server.js"]
    B --> C["Ephemeral Port & Ephemeral LH_DATA_DIR"]
    C --> D["Poll GET / until 200 OK"]
    D --> E["Probe GET /api/graph, /api/models, /api/settings"]
    E --> F["scripts/smoke-provider-runtime.mjs"]
    F --> G["Verify Offline Pi SDK Initialization"]
    G --> H["Intercept onPayload Sentinel"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,H default;
```

Sources: `scripts/smoke-server.mjs:1-191` [], `scripts/smoke-provider-runtime.mjs:1-128` []

---

## 4. Release Verification Gate (`verify-release.ts`)

After all platform packaging jobs succeed, the `verify` job runs `scripts/verify-release.ts` to inspect the GitHub Release draft [docs/desktop-release.md:56-60](). The validator performs strict shape checks:

- **Inventory Enforcement**: Asserts that the draft release contains **exactly 11 assets** corresponding to the packaged outputs for `v<version>` [tests/verify-release.test.ts:66-80]().

| Expected Asset Inventory | Role |
|---|---|
| `LearnHarness-<version>-arm64.dmg` + `.blockmap` | macOS installer & blockmap |
| `LearnHarness-<version>-arm64-mac.zip` + `.blockmap` | macOS Squirrel.Mac updater payload & blockmap |
| `LearnHarness-<version>-x64-setup.exe` + `.blockmap` | Windows NSIS installer & blockmap |
| `LearnHarness-<version>-x86_64.AppImage` | Linux portable AppImage |
| `LearnHarness-<version>-amd64.deb` | Linux Debian package |
| `latest-mac.yml`, `latest.yml`, `latest-linux.yml` | Auto-updater feed manifests |

Sources: `docs/desktop-release.md:56-70` [], `tests/verify-release.test.ts:66-81` []

---

## 5. Utility Scripts: Backfill, Import Notes & Replay

LearnHarness provides administrative maintenance scripts under `scripts/` for data migrations, note ingestion, and graph regeneration:

- **`scripts/backfill-graph.ts`**: Wipes legacy extraction ledgers and replays the chat extraction pipeline across historical chat stores using the redesigned extraction structure [scripts/backfill-graph.ts:1-40]().
- **`scripts/import-notes.ts`**: Implements the format-agnostic front door for raw note files (`*.md`, `*.txt`) in a target directory. Each file triggers an independent extraction run (extractor → auditor → merger) over its raw text [scripts/import-notes.ts:1-63]().

```mermaid
graph LR
    A["Notes Directory (*.md / *.txt)"] --> B["scripts/import-notes.ts"]
    B --> C["createExtractionPipeline()"]
    C --> D["Extractor -> Auditor -> Merger"]
    D --> E["graphStore & graphStore Updates"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E default;
```

Sources: `scripts/backfill-graph.ts:1-40` [], `scripts/import-notes.ts:1-63` []

---

## 6. Issue Templates & Feedback Support

To assist users and maintainers in reporting bugs or requesting features, the repository includes standardized GitHub issue templates under `.github/ISSUE_TEMPLATE/`:
- **`bug_report.yml`**: Structured form capturing descriptions, version, OS, reproduction steps, installation method, provider/model context, and sanitized JSON/chat-log excerpts while explicitly warning against leaking API keys or private data [.github/ISSUE_TEMPLATE/bug_report.yml:1-67]().
- **`feature_request.yml`**: Structured form for idea suggestions and problem descriptions [.github/ISSUE_TEMPLATE/feature_request.yml:1-17]().
- **`config.yml`**: Enables blank issues if required [.github/ISSUE_TEMPLATE/config.yml:1]().

Sources: `.github/ISSUE_TEMPLATE/bug_report.yml:1-68]`, `.github/ISSUE_TEMPLATE/feature_request.yml:1-18` []

---

## Summary of Configuration Files & Test Suites

| Entity / Tool | Path | Role |
|---|---|---|
| Release Workflow | `.github/workflows/release.yml` | GitHub release pipeline, quality gates, and OS matrix builds [.github/workflows/release.yml:1-176]() |
| Desktop Packaging | `electron-builder.yml` | Target architectures, publishing policies, and ASAR bundling [docs/desktop-release.md:13]() |
| Next Config | `next.config.ts` | Standalone output target, file trace exclusions, and externals [docs/desktop-release.md:35]() |
| Server Curation Script | `scripts/build-server.mjs` | Payload assembly, static asset copying, and security sanitization [docs/desktop-release.md:31-32]() |
| Standalone Smoke Script | `scripts/smoke-server.mjs` | Ephemeral server boot probe checking HTTP route responsiveness [scripts/smoke-server.mjs:1-188]() |
| Provider Runtime Smoke | `scripts/smoke-provider-runtime.mjs` | Offline native Pi SDK initialization check [scripts/smoke-provider-runtime.mjs:1-34]() |
| Release Verification | `scripts/verify-release.ts` | Read-only release asset inventory validator [tests/verify-release.test.ts:1-80]() |
| Graph Backfill Script | `scripts/backfill-graph.ts` | Replays extraction pipeline across historical chats [scripts/backfill-graph.ts:1-40]() |
| Notes Import Script | `scripts/import-notes.ts` | Batch imports raw markdown/text notes through extraction pipeline [scripts/import-notes.ts:1-63]() |

Sources: `.github/workflows/release.yml:1-176` [], `scripts/smoke-server.mjs:1-188` [], `scripts/smoke-provider-runtime.mjs:1-34` [], `scripts/backfill-graph.ts:1-40` [], `scripts/import-notes.ts:1-63` []

---

# Page: Testing & Tooling

# Testing & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/learnharness/LICENSE](skills/learnharness/LICENSE)
- [skills/learnharness/SKILL.md](skills/learnharness/SKILL.md)
- [skills/learnharness/references/data-format.md](skills/learnharness/references/data-format.md)
- [skills/learnharness/scripts/_data.py](skills/learnharness/scripts/_data.py)
- [skills/learnharness/scripts/graph.py](skills/learnharness/scripts/graph.py)
- [skills/learnharness/scripts/sessions.py](skills/learnharness/scripts/sessions.py)
- [tests/fixtures/golden-data/README.md](tests/fixtures/golden-data/README.md)
- [tests/fixtures/golden-data/chats/chat_mv27rrra_feff23b6.json](tests/fixtures/golden-data/chats/chat_mv27rrra_feff23b6.json)
- [tests/fixtures/golden-data/chats/chat_mv293wv5_10656952.json](tests/fixtures/golden-data/chats/chat_mv293wv5_10656952.json)
- [tests/fixtures/golden-data/graph/chains.jsonl](tests/fixtures/golden-data/graph/chains.jsonl)
- [tests/fixtures/golden-data/graph/coverage.jsonl](tests/fixtures/golden-data/graph/coverage.jsonl)
- [tests/fixtures/golden-data/graph/nodes.jsonl](tests/fixtures/golden-data/graph/nodes.jsonl)
- [tests/fixtures/golden-data/graph/positions.json](tests/fixtures/golden-data/graph/positions.json)
- [tests/fixtures/golden-data/graph/render-settings.json](tests/fixtures/golden-data/graph/render-settings.json)
- [tests/fixtures/golden-data/graph/sessions.jsonl](tests/fixtures/golden-data/graph/sessions.jsonl)
- [tests/fixtures/golden-data/graph/sources.json](tests/fixtures/golden-data/graph/sources.json)
- [tests/schema-stamps.test.ts](tests/schema-stamps.test.ts)
- [tests/skills/README.md](tests/skills/README.md)
- [tests/skills/test_data_helpers.py](tests/skills/test_data_helpers.py)
- [tests/skills/test_graph.py](tests/skills/test_graph.py)
- [tests/skills/test_sessions.py](tests/skills/test_sessions.py)
- [tests/skills/test_skill.py](tests/skills/test_skill.py)

</details>



## Purpose & Scope
This page provides a high-level overview of the testing strategy, validation suites, and auxiliary tooling supporting LearnHarness. The test architecture relies on deterministic execution via Node's native test runner (`node:test` through `tsx`) without external network or LLM dependencies `[tests/skills/README.md:3-18]()`. 

For deep technical dives into test implementation details, smoke testing, fixture structures, and the Python skill package, refer to the child pages:
- [Test Suites & Fixtures](#7.1)
- [LearnHarness Skill (Python)](#7.2)

Sources: `tests/skills/README.md:3-18`, `tests/schema-stamps.test.ts:1-28`

---

## Testing Strategy & Seam Isolation

The test runner operates against isolated temporary directories via the `LH_DATA_DIR` environment variable seam `[tests/schema-stamps.test.ts:20-22]()`. This guarantees that write operations, schema stamp migrations, and ledger reads execute in isolation without polluting user data directories.

```mermaid
flowchart TB
    TestRunner["node:test via tsx"] -->|Sets LH_DATA_DIR| TempEnv["Isolated Temp Directory"]
    TempEnv --> ChatStore["chatStore in src/store/chats.ts"]
    TempEnv --> GraphStore["graphStore in src/store/graph.ts"]
    TempEnv --> FormatGuard["assertGraphFormat in src/store/graph-format.ts"]
    FormatGuard -->|Enforces Version| StampedRead["Read Operations"]

    subgraph NaturalLanguage["Test Architecture Concepts"]
        NL1["Deterministic Execution"]
        NL2["Schema Versioning & Lazy v1"]
        NL3["Golden Fixture Verification"]
    end

    NL1 -.-> TestRunner
    NL2 -.-> FormatGuard
    NL3 -.-> TempEnv
```
*Diagram 1: Test Infrastructure and Seam Isolation mapping architectural testing concepts to runtime code entities.*

Sources: `tests/schema-stamps.test.ts:20-28`, `src/store/chats.ts:24-25`, `src/store/graph.ts:24-25`

---

## 7.1. Test Suites & Fixtures

The test suite validates markup rendering using `renderToStaticMarkup`, HTTP route integration tests isolated under `LH_DATA_DIR`, schema stamps, and golden-data fixtures `[tests/fixtures/golden-data/README.md:1-15, tests/schema-stamps.test.ts:9-12]()`. Golden fixtures consist of real, unedited application records that ensure compatibility across schema updates.

For full details on render smoke tests, ledger verification, and schema version enforcement, see [Test Suites & Fixtures](#7.1).

Sources: `tests/fixtures/golden-data/README.md:1-48`, `tests/schema-stamps.test.ts:1-118`

---

## 7.2. LearnHarness Skill (Python)

Auxiliary Python tooling resides under `skills/learnharness/` and exposes external agent capabilities interacting with session data and knowledge graph ledgers `[skills/learnharness/SKILL.md:1-5]()`. This package includes structured parsers like `sessions.py` and `graph.py`, data format references, and dedicated Python integration tests `[tests/skills/README.md:9-14]()`.

For full details on the python agent skill layout and verification scripts, see [LearnHarness Skill (Python)](#7.2).

Sources: `skills/learnharness/SKILL.md:1-10`, `tests/skills/README.md:9-18`

---

## Data and Fixture Verification Pipeline

Golden fixtures and schema version stamps ensure that disk storage formats remain consistent across application updates and migrations `[tests/fixtures/golden-data/README.md:3-15]()`.

```mermaid
flowchart TB
    FixtureDir["tests/fixtures/golden-data/"] -->|Copies verifiably| TempDir["Temporary Test Directory"]
    TempDir --> ReadPath["Production Read Choke Points"]
    ReadPath --> CheckStamp["assertGraphFormat / Lazy v1 checks"]
    CheckStamp -->|Valid Version| Pass["Test Suite Passes"]
    CheckStamp -->|Newer Version| Fail["Honest Refusal (Downgrade Guard)"]

    subgraph CodeSpace["Code Entities"]
        CS1["chatStore.getChat in src/store/chats.ts"]
        CS2["graphStore.readNodes in src/store/graph.ts"]
        CS3["readRenderSettings in src/store/render-settings.ts"]
    end

    ReadPath -.-> CS1
    ReadPath -.-> CS2
    ReadPath -.-> CS3
```
*Diagram 2: Golden Fixtures and Schema Enforcement Pipeline linking fixture files to core validation modules.*

Sources: `tests/fixtures/golden-data/README.md:9-15`, `tests/schema-stamps.test.ts:50-65`, `skills/learnharness/scripts/_data.py:87-114`

---

# Page: Test Suites & Fixtures

# Test Suites & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/store/atomic-write.ts](src/store/atomic-write.ts)
- [src/store/chats.ts](src/store/chats.ts)
- [src/store/graph-format.ts](src/store/graph-format.ts)
- [src/store/jobs.ts](src/store/jobs.ts)
- [src/store/prompt-overrides.ts](src/store/prompt-overrides.ts)
- [src/store/render-settings.ts](src/store/render-settings.ts)
- [tests/atomic-write.test.ts](tests/atomic-write.test.ts)
- [tests/chat-kind.test.ts](tests/chat-kind.test.ts)
- [tests/exa-integration.test.ts](tests/exa-integration.test.ts)
- [tests/fixtures/golden-data/README.md](tests/fixtures/golden-data/README.md)
- [tests/fixtures/golden-data/chats/chat_mv27rrra_feff23b6.json](tests/fixtures/golden-data/chats/chat_mv27rrra_feff23b6.json)
- [tests/fixtures/golden-data/chats/chat_mv293wv5_10656952.json](tests/fixtures/golden-data/chats/chat_mv293wv5_10656952.json)
- [tests/fixtures/golden-data/graph/chains.jsonl](tests/fixtures/golden-data/graph/chains.jsonl)
- [tests/fixtures/golden-data/graph/coverage.jsonl](tests/fixtures/golden-data/graph/coverage.jsonl)
- [tests/fixtures/golden-data/graph/nodes.jsonl](tests/fixtures/golden-data/graph/nodes.jsonl)
- [tests/fixtures/golden-data/graph/positions.json](tests/fixtures/golden-data/graph/positions.json)
- [tests/fixtures/golden-data/graph/render-settings.json](tests/fixtures/golden-data/graph/render-settings.json)
- [tests/fixtures/golden-data/graph/sessions.jsonl](tests/fixtures/golden-data/graph/sessions.jsonl)
- [tests/fixtures/golden-data/graph/sources.json](tests/fixtures/golden-data/graph/sources.json)
- [tests/fresh-env-keys.test.ts](tests/fresh-env-keys.test.ts)
- [tests/helpers/chat-save-crash.ts](tests/helpers/chat-save-crash.ts)
- [tests/schema-stamps.test.ts](tests/schema-stamps.test.ts)
- [tests/store-writes-atomic.test.ts](tests/store-writes-atomic.test.ts)

</details>



## Purpose and Scope
This section details the testing architecture, validation suites, and fixture management of LearnHarness. The test framework relies entirely on Node.js built-in test runner (`node:test` via `tsx`) and strict assertions (`node:assert/strict`), ensuring that all test suites remain deterministic, offline (no live LLM inference or external network calls), and fast `[tests/atomic-write.test.ts:10-16]()`. Key subsystems covered include crash-safe atomic storage tests, route integration tests under isolated `LH_DATA_DIR` environments, golden-data verifications, schema-versioning stamps with honest refusal policies, and environment-key isolation suites.

---

## 1. Test Suite Architecture & Runner

The test suite runs synchronously or with controlled concurrency via Node.js native test utilities (`node:test`). Tests are isolated using temporary directory factories (`fs.mkdtempSync`) and environment variable overwrites (such as `LH_DATA_DIR`) prior to dynamic module loading `[tests/atomic-write.test.ts:18-20]()`.

Network access and external state dependencies are strictly prohibited during test runs. Integration tests employ closed execution wrappers or isolated temporary stores that intercept global fetch methods and mock environment credentials to guarantee hermetic execution `[tests/exa-integration.test.ts:7-12]()`.

Sources:
- `tests/atomic-write.test.ts:10-20` [tests/atomic-write.test.ts:10-20]()
- `tests/exa-integration.test.ts:7-12` [tests/exa-integration.test.ts:7-12]()

---

## 2. Golden-Data Fixtures & Production Path Reads

The `tests/fixtures/golden-data/` directory contains verbatim application records produced by real application sessions. These fixtures are never hand-edited; any structural update to disk formats requires a matching commit update to the golden files.

The verification scripts copy the golden directory to a temporary path, point the production store layer at it using the `LH_DATA_DIR` environment seam, and exercise full production read paths across chat records (`chatStore.getChat`), graph ledgers (`nodes.jsonl`, `chains.jsonl`, `sessions.jsonl`, `coverage.jsonl`, `sources.json`), background job ledgers, and settings (`readRenderSettings`) `[src/store/render-settings.ts:20-33]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GD["GoldenFixtureFiles\n(RealUserRecords)"]
        TempDir["TemporaryDirectory\nSeamIsolation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LHSeam["LH_DATA_DIR Environment Seam"]
        ReadChats["chatStore.getChat()\ngraphStore.readNodes()\nreadRenderSettings()"]
        AssertEngine["node:test\nassertions"]
    end

    GD -->|"CopiedTo"| TempDir
    TempDir -->|"InjectedVia"| LHSeam
    LHSeam -->|"ReadThrough"| ReadChats
    ReadChats -->|"ValidatedBy"| AssertEngine

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Golden-Data Seam & Production Reader Pipeline mapping fixture directories to runtime read stores.*

Sources:
- `src/store/render-settings.ts:20-33` [src/store/render-settings.ts:20-33]()
- `src/store/chats.ts:63-79` [src/store/chats.ts:63-79]()

---

## 3. Schema Stamps & Version Migration

To manage data evolution safely without risking corruption or silent parse failures, LearnHarness implements schema-versioning waves backed by **lazy v1 semantics** and **honest refusal** policies `[src/store/graph-format.ts:1-19]()`.

### Chat Versioning
Chat records carry an optional `version` field `[src/store/chats.ts:73-77]()`. The lack of a `version` property is interpreted as `v1` (the pre-stamp legacy format), ensuring absolute backwards compatibility with historical data. When a chat record is saved through the write choke point (`writeChat`), `CURRENT_CHAT_VERSION` is explicitly stamped onto the record on disk `[src/store/chats.ts:59-61]()`.

### Graph Family Sidecar (`format.json`)
Graph-family data (JSONL ledgers, `sources.json`, and `render-settings.json`) cannot accommodate inline headers per line without serialization bloat. Instead, a sidecar file (`data/graph/format.json`) tracks the family schema version `[src/store/graph-format.ts:2-7]()`.
- **Lazy Reads**: Reading graph ledgers or render settings never triggers a write; an absent sidecar implies `v1`, preserving byte-identical reads for golden fixtures `[src/store/graph-format.ts:27-40]()`.
- **First Write**: The first graph-family write creates `format.json` containing `CURRENT_GRAPH_FORMAT_VERSION` `[src/store/graph-format.ts:57-61]()`.
- **Honest Refusal**: If a data directory is stamped with a version *newer* than the current build (`v > CURRENT_GRAPH_FORMAT_VERSION`), read operations throw an explicit refusal error rather than attempting unsafe parsing or silent truncation `[src/store/graph-format.ts:45-53]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DiskData["OnDiskRecord\n(Chat JSON or Graph Sidecar)"]
        VersionCheck["SchemaVersionEvaluation\n(Current vs Stamped)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        StampsModule["src/store/graph-format.ts\nstampedVersion()"]
        Guard["assertGraphFormat()\nensureGraphFormat()"]
        StoreAction["chatStore.getChat()\ngraphStore.readNodes()\nwriteRenderSettings()"]
    end

    DiskData -->|"ReadRawJSON"| StampsModule
    StampsModule -->|"ReturnsVersion"| VersionCheck
    VersionCheck -->|"v > CURRENT_GRAPH_FORMAT_VERSION"| Guard
    Guard -->|"ThrowsRefusalError"| StoreAction
    VersionCheck -->|"v <= CURRENT_GRAPH_FORMAT_VERSION or null"| StoreAction

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Schema Stamping and Honest Refusal Architecture bridging version checks to guard routines.*

Sources:
- `src/store/graph-format.ts:1-61` [src/store/graph-format.ts:1-61]()
- `src/store/chats.ts:59-79` [src/store/chats.ts:59-79]()
- `src/store/render-settings.ts:20-42` [src/store/render-settings.ts:20-42]()

---

## 4. Crash-Safe Store & Atomic Write Tests

Crash safety for file persistence is validated by `tests/store-writes-atomic.test.ts` and `tests/atomic-write.test.ts` `[tests/atomic-write.test.ts:38-44]()`. The underlying implementation in `src/store/atomic-write.ts` executes `writeFileAtomicSync`, ensuring that saves write to a temporary file (`.tmp-<uuid>`), fsync the file descriptor, and atomically rename over the target `[src/store/atomic-write.ts:41-55]()`.

The atomic write test suite verifies:
- **All-or-Nothing Renames**: If `fs.renameSync` fails (simulated via mock methods), the old file remains completely untouched and no temporary files persist `[tests/atomic-write.test.ts:52-67]()`.
- **Windows Sharing Violation Fallback**: Modeled Windows tests verify retry logic for locked file handles and check opt-in in-place fallback behavior (`allowInPlaceFallback`), logging warnings when files are held open `[tests/atomic-write.test.ts:111-123]()`.
- **Temp Cleanup**: `removeLeftoverTemps` successfully prunes orphan temporary files left behind by interrupted sessions `[src/store/atomic-write.ts:71-83]()` `[tests/atomic-write.test.ts:76-78]()`.

Sources:
- `src/store/atomic-write.ts:41-83` [src/store/atomic-write.ts:41-83]()
- `tests/atomic-write.test.ts:38-123` [tests/atomic-write.test.ts:38-123]()
- `tests/store-writes-atomic.test.ts:37-45` [tests/store-writes-atomic.test.ts:37-45]()

---

## 5. Environment-Key & Integration Tests

Fresh-user installation scenarios and environment variable overrides are tested in dedicated process-isolated suites such as `tests/fresh-env-keys.test.ts` `[tests/fresh-env-keys.test.ts:1-21]()`. 

Key validation behaviors tested include:
- **`LH_IGNORE_ENV_KEYS=1`**: Boot-time deletion of managed API keys from `process.env` so that external environment variables remain completely invisible, enforcing that only `auth.json` counts `[tests/fresh-env-keys.test.ts:60-80]()`.
- **Collision Resolution**: Verifies fill-gap behavior where file-backed keys supersede environment variables and clean up duplicated process entries `[tests/fresh-env-keys.test.ts:82-86]()`.
- **Search Provider Integration**: `tests/exa-integration.test.ts` exercises end-to-end activation of search engines (such as Exa) via `saveKey` and `searchProvider`, intercepting global `fetch` to validate outbound HTTP request headers and payload schemas without incurring external network traffic or API costs `[tests/exa-integration.test.ts:25-41]()`.

Sources:
- `tests/fresh-env-keys.test.ts:1-86` [tests/fresh-env-keys.test.ts:1-86]()
- `tests/exa-integration.test.ts:25-41` [tests/exa-integration.test.ts:25-41]()

---

# Page: LearnHarness Skill (Python)

# LearnHarness Skill (Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/learnharness/LICENSE](skills/learnharness/LICENSE)
- [skills/learnharness/SKILL.md](skills/learnharness/SKILL.md)
- [skills/learnharness/references/data-format.md](skills/learnharness/references/data-format.md)
- [skills/learnharness/scripts/_data.py](skills/learnharness/scripts/_data.py)
- [skills/learnharness/scripts/graph.py](skills/learnharness/scripts/graph.py)
- [skills/learnharness/scripts/sessions.py](skills/learnharness/scripts/sessions.py)
- [tests/skills/README.md](tests/skills/README.md)
- [tests/skills/test_data_helpers.py](tests/skills/test_data_helpers.py)
- [tests/skills/test_graph.py](tests/skills/test_graph.py)
- [tests/skills/test_sessions.py](tests/skills/test_sessions.py)
- [tests/skills/test_skill.py](tests/skills/test_skill.py)

</details>



## Purpose and Scope

The LearnHarness Python skill (`skills/learnharness/`) provides a self-contained, read-only field guide and query toolkit for examining local LearnHarness learning records [skills/learnharness/SKILL.md:1-12](). It operates using Python 3.10+ standard library modules only, requiring no application runtime, network access, or repository checkout [skills/learnharness/SKILL.md:5](). The skill's primary modules are `_data.py` (filesystem boundaries and validation), `sessions.py` (session indexing and transcript extraction), and `graph.py` (proposition and reasoning chain ledgers) [skills/learnharness/scripts/_data.py:1](), [skills/learnharness/scripts/sessions.py:2](), [skills/learnharness/scripts/graph.py:2]().

Sources: [skills/learnharness/SKILL.md:1-12](), [skills/learnharness/scripts/_data.py:1-15](), [skills/learnharness/scripts/sessions.py:1-6](), [skills/learnharness/scripts/graph.py:1-7]()

---

## Architecture & Read-Only Boundaries

The skill enforces a strict read-only boundary: it never modifies data, writes back files, or imports application storage modules [skills/learnharness/SKILL.md:52-61](). Path resolution is tightly sandboxed to prevent traversal attacks and escape via symbolic links [skills/learnharness/scripts/_data.py:56-68]().

The `data_root()` function resolves the target directory based on platform-specific conventions or an explicit override (`--data-dir`), raising a `DataError` if the folder does not exist or if path traversal is attempted [skills/learnharness/scripts/_data.py:24-53]().

```mermaid
graph TD
    CLI["CLI Argument (--data-dir)"] -->|Override Present| DR["data_root"]
    CLI -->|No Override| OS{OS Platform}
    OS -->|darwin| Mac["~/Library/Application Support/LearnHarness/data"]
    OS -->|win32| Win["%APPDATA%/LearnHarness/data"]
    OS -->|linux| Linux["$XDG_CONFIG_HOME or ~/.config/LearnHarness/data"]
    
    Mac --> Validate["Verify Directory Exists"]
    Win --> Validate
    Linux --> Validate
    DR --> Validate
    
    Validate -->|Valid Dir| Safe["safe_path Check"]
    Validate -->|Missing| Err["Raise DataError without traceback"]
    Safe -->|Traversal / Symlink Escape| Err
    Safe -->|Inside Root| Read["Read-only JSON/JSONL stream"]
```
*Figure 1: Filesystem boundary resolution and safety validation flow.*

Sources: [skills/learnharness/scripts/_data.py:20-68](), [tests/skills/test_data_helpers.py:44-107]()

---

## Data Format Reference & Schema Versioning

The data format reference (`skills/learnharness/references/data-format.md`) outlines the native v1 storage schema [skills/learnharness/references/data-format.md:1-8](). 

### File Map
- `chats/<session-id>.json`: Complete chronological transcripts, custom application markers, optional session plans, and accounting metadata [skills/learnharness/references/data-format.md:14]().
- `graph/nodes.jsonl`: Proposition assertions with IDs, canonical names, statements, aliases, and provenance [skills/learnharness/references/data-format.md:15]().
- `graph/chains.jsonl`: Reasoning chain assertions connecting premises to conclusions [skills/learnharness/references/data-format.md:16]().
- `graph/sources.json`: Imported-note file metadata [skills/learnharness/references/data-format.md:17]().
- `graph/format.json`: Graph schema version stamp (`{"version": 1}`) [skills/learnharness/references/data-format.md:18]().

The `read_chat()` helper enforces version compliance, rejecting future version stamps or older `parts`/UIMessage dialects without migration [skills/learnharness/scripts/_data.py:87-114]().

Sources: [skills/learnharness/scripts/_data.py:87-114](), [skills/learnharness/references/data-format.md:9-24]()

---

## Session Reader (`sessions.py`)

The `sessions.py` script indexes teaching and practice sessions and renders markdown or JSON representations of session transcripts [skills/learnharness/scripts/sessions.py:2-6]().

### Key Functions and Data Structures
- `QUESTION_TOOLS`: Set of tool names representing assessment points (`quiz`, `probe`, `ask_user_question`, `explain`, `recall`) [skills/learnharness/scripts/sessions.py:20-21]().
- `_safe_payload()`: Strips binary payloads (HTML, SVG, base64 data URLs, images) and records them in an omission ledger [skills/learnharness/scripts/sessions.py:54-73]().
- `_answer_snapshot()`: Extracts the full stored JSON snapshot from `details` or falls back to text content blocks [skills/learnharness/scripts/sessions.py:111-124]().
- `selected_record()`: Filters operational metadata (`ACCOUNTING` keys like `thinkingSignature`, `usage`, `stopReason`) unless `--include-operations` is specified [skills/learnharness/scripts/sessions.py:126-147]().

```mermaid
graph TD
    CLI_S["sessions.py read session_id"] --> ReadChat["_data.read_chat"]
    ReadChat --> Valid["Verify Native v1 Schema"]
    Valid --> Sel["selected_record"]
    
    Sel --> OmitCheck{Include Operations?}
    OmitCheck -->|No| FilterAcct["Omit ACCOUNTING keys to omission ledger"]
    OmitCheck -->|Yes| KeepAcct["Retain accounting metadata"]
    
    Sel --> Payload["_safe_payload"]
    Payload -->|Binary/Image/Base64| RecordOmit["Add to omissions list"]
    Payload -->|Text/Structured| KeepPayload["Retain verbatim"]
    
    Sel --> Ans["_answer_snapshot"]
    Ans -->|details present| FullSnap["Return full stored details snapshot"]
    Ans -->|details absent| Fallback["Parse content[0].text JSON fallback"]
    
    FullSnap --> Render["render_markdown or print_json"]
    Fallback --> Render
```
*Figure 2: Natural Language Space to Code Entity Space mapping for session transcript extraction.*

Sources: [skills/learnharness/scripts/sessions.py:20-147](), [skills/learnharness/scripts/_data.py:87-114]()

---

## Knowledge Graph Reader (`graph.py`)

The `graph.py` script parses proposition and reasoning chain ledgers, merging duplicates using the application's first-identity and union semantics [skills/learnharness/scripts/graph.py:2-6]().

### Key Functions and Data Structures
- `valid_record()`: Validates JSON line shapes for nodes and chains [skills/learnharness/scripts/graph.py:27-43]().
- `load_graph()`: Reads `graph/nodes.jsonl` and `graph/chains.jsonl`, collecting aliases and merging provenance arrays via `union_points()` [skills/learnharness/scripts/graph.py:80-108]().
- `load_metadata()`: Combines `graph/sources.json` imported note metadata with `chats/*.json` session metadata [skills/learnharness/scripts/graph.py:114-140]().
- `session_index()`: Counts proposition births per session and sorts entries by update timestamp and stable identifiers [skills/learnharness/scripts/graph.py:143-157]().
- `search_case()`: Implements JavaScript-compatible case-insensitive string matching (`/i`) [skills/learnharness/scripts/graph.py:160-169]().

```mermaid
graph TD
    CLI_G["graph.py sessions / propositions / chains"] --> LoadG["load_graph"]
    LoadG --> ReadNodes["read_ledger graph/nodes.jsonl"]
    LoadG --> ReadChains["read_ledger graph/chains.jsonl"]
    
    ReadNodes --> MergeNodes["Merge by ID: First identity wins, union(aliases, provenance)"]
    ReadChains --> MergeChains["Merge by Key: premises + conclusion union(provenance)"]
    
    CLI_G --> LoadMeta["load_metadata"]
    LoadMeta --> ReadSources["Read graph/sources.json"]
    LoadMeta --> ReadChats["Read chats/*.json headers"]
    
    MergeNodes --> SessionIdx["session_index"]
    LoadMeta --> SessionIdx
    SessionIdx --> Sort["Sort by updatedAt, createdAt, ID"]
    Sort --> Output["Format as JSON or Markdown"]
```
*Figure 3: Natural Language Space to Code Entity Space mapping for graph ledger loading and merging.*

Sources: [skills/learnharness/scripts/graph.py:27-157](), [skills/learnharness/scripts/_data.py:75-85]()

---

## Python Test Suite

The skill is validated by a dedicated test suite located under `tests/skills/` [tests/skills/README.md:1-18]().

### Test Modules
- `test_skill.py`: Verifies frontmatter metadata in `SKILL.md`, script syntax compatibility under Python 3.10+, and standalone portability by copying the skill outside the repository and executing commands against golden data without leaving cache files or side effects [tests/skills/test_skill.py:28-97]().
- `test_sessions.py`: Tests evidence preservation, omission ledgers, and answer detail extraction against synthetic records and golden fixtures [tests/skills/test_sessions.py:59-109]().
- `test_graph.py`: Validates ledger merging semantics, provenance union deduplication, and filtering options [tests/skills/test_graph.py:53-145]().
- `test_data_helpers.py`: Tests root directory resolution across platforms (macOS, Windows, Linux/XDG), traversal rejection, symlink escape protection, and error handling for malformed JSON [tests/skills/test_data_helpers.py:22-150]().

Sources: [tests/skills/README.md:1-18](), [tests/skills/test_skill.py:1-100](), [tests/skills/test_sessions.py:1-143](), [tests/skills/test_graph.py:1-145](), [tests/skills/test_data_helpers.py:1-150]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [components/chain-table.tsx](components/chain-table.tsx)
- [components/top-bar.tsx](components/top-bar.tsx)
- [docs/architecture.md](docs/architecture.md)
- [src/core/contracts/jobs.ts](src/core/contracts/jobs.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/server/chat-handler.ts](src/server/chat-handler.ts)
- [src/server/index.ts](src/server/index.ts)
- [src/server/jobs.ts](src/server/jobs.ts)
- [tests/chat-flow.test.ts](tests/chat-flow.test.ts)
- [tests/jobs.test.ts](tests/jobs.test.ts)
- [tests/malformed-question-recovery.test.ts](tests/malformed-question-recovery.test.ts)
- [tests/render-chain-table.test.tsx](tests/render-chain-table.test.tsx)

</details>



## Purpose and Scope

This page defines the specialized codebase jargon, architectural concepts, and domain terminology used throughout LearnHarness. Each entry documents the technical definition, underlying implementation details, data flow roles, and exact file pointers across the core domain (`src/core`), agent runtime (`src/agent`), server layer (`src/server`), and client shell (`components/` and `app/`).

---

## Terminology Reference

### BYOK (Bring Your Own Key)
The model configuration and authentication pattern where users supply their own provider API keys (OpenAI, Anthropic, Google, DeepSeek, OpenRouter) via the settings interface rather than routing through a proprietary hosted subscription.
- **Implementation & Seams:** Key storage and presence checks are handled in `src/server/keys.ts` and `src/server/stores.ts`. When a model request or job spawn encounters missing credentials, the system throws a standardized refusal envelope intercepted by UI components like `components/chat.tsx` [components/chat.tsx:1-120]() and rendered via `tests/render-cards.test.tsx` [tests/render-cards.test.tsx:81-114]().

### Chains-Primary
The topological and data-model decision establishing that reasoning chains (premises leading to conclusions via argument nodes) are the sole authoritative structural units of the world model, replacing older typed-edge and flat-event models.
- **Implementation & Seams:** Defined in `src/core/contracts/graph.ts` and realized in the derived view transformation (`src/core/graph.ts`). Rendered by graph canvas components where plain directed single-shaft arrows connect propositions through implication nodes [docs/architecture.md:40-45]().

### Compaction Gate
The runtime mechanism that halts active turn progression and blocks answer submissions while transcript compaction is actively running on a chat session, preventing race conditions between state mutation and ledger compression.
- **Implementation & Seams:** Triggered via `src/server/compaction.ts` and checked in UI components like `components/question-dock.tsx`, preventing answer `POST` requests until the compaction phase settles.

### Dock Overlay
The persistent container at the bottom of the chat interface that morphs dynamically between the ordinary chat composer, active teaching questions (`quiz`, `probe`, `ask_user_question`, `explain`), and prompt action bars.
- **Implementation & Sizing:** Managed structurally in session and chat components, owning height transitions, dictation claims, and collapse states [docs/architecture.md:50-57]().

### Fold Machine
The scroll-driven state machine controlling the collapsing and expanding behavior of the session dock and planning interface based on pixel distance thresholds from the bottom of the scroll container.
- **Implementation & Seams:** Configured via distance thresholds in session core components, allowing trackpad drift without triggering unintended structural collapses [docs/architecture.md:50-57]().

### Imp Node (Implication Node)
An intermediate reasoning junction node (`arg_...`) representing an argument inference step in a dependency chain. It acts as the convergent point for co-premises and the source point for conclusions.
- **Implementation & Seams:** Minted via `newGraphChainId` in `src/core/graph.ts`. On the canvas renderer, imp nodes are pure geometry—rendered invisibly without discs or labels and excluded from hit-testing.

### Ladder
The array of discrete calibration steps, mapping normalized slider positions or zoom ratios to physical rendering parameters (such as node sizes, edge widths, arrowhead lengths, label scales, and region blur).
- **Implementation & Seams:** Defined and mapped using pure helper functions (`fromLadderPosition`, `snapToLadder`, `toLadderPosition`) in `src/core/render-settings.ts` and consumed by settings controls in `components/graph-view.tsx` [src/core/index.ts:18-26]().

### Marginalia
The peripheral display band positioned in the right flank of the dock view that renders live execution traces, plan trees, or structural dependencies (`PlanMarginalia`).
- **Implementation & Seams:** Implemented in planning components and integrated into the chat session shell, adjusting its visibility continuously based on container width [docs/architecture.md:50-57]().

### Wake Pipeline
The asynchronous background server system responsible for delivering background job results (such as researcher briefs, visual maker assets, or demo builds) back into active chat sessions as native steer events.
- **Implementation & Seams:** Implemented in `src/server/jobs.ts` and orchestrated through composition roots in `src/server/chat-handler.ts` [src/server/chat-handler.ts:138-142](), handling re-spawns, status polling, and error recovery.

### Zero-Keys
The initial onboarding state where a newly installed or fresh instance contains no provider API keys, triggering dedicated setup calls-to-action across the client UI shell.
- **Implementation & Seams:** Handled by state hooks and verified via render tests in test suites, guiding users to configure settings before dispatching agent turns [README.md:54-56]().

Sources: `docs/architecture.md`, `src/server/chat-handler.ts`, `src/server/jobs.ts`, `src/core/index.ts`, `README.md`

---

## Jargon to Code Entity Mapping

The following diagram bridges natural language product concepts to their concrete implementation classes, files, and module paths across the codebase.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        BYOK["BYOK / Model Refusal"]
        Wake["Wake Pipeline"]
        ImpNode["Imp Node"]
        Compaction["Compaction Gate"]
    end

    subgraph CodeSpace["Code Entity Space"]
        KeyStore["src/server/keys.ts · providerKeyPresent()"]
        JobRunner["src/server/jobs.ts · deliverJobResult()"]
        CanvasRenderer["src/core/graph.ts · newGraphChainId()"]
        CompactionEngine["src/server/compaction.ts · ensureCompacted()"]
    end

    BYOK --> KeyStore
    Wake --> JobRunner
    ImpNode --> CanvasRenderer
    Compaction --> CompactionEngine
```

Sources: `src/server/keys.ts`, `src/server/jobs.ts`, `src/core/graph.ts`, `src/server/compaction.ts`

---

## Asynchronous Protocol & Compaction Control Flow

The following diagram details the control flow when a background job completes or a user interaction triggers the compaction gate within the server turn runner.

```mermaid
sequenceDiagram
    participant Client as Client UI / Dock
    participant Handler as chat-handler.ts
    participant Compaction as compaction.ts
    participant Jobs as jobs.ts

    Client->>Handler: POST /api/chat (input event)
    Handler->>Compaction: ensureCompacted(chatId)
    alt Compaction Active
        Compaction-->>Handler: Compaction running (Gate Locked)
        Handler-->>Client: 409 / Refusal payload
    else Compaction Inactive
        Compaction-->>Handler: Ready
        Handler->>Jobs: handleChatInput() / deliverJobResult()
        Jobs-->>Client: Stream SSE Turn / Steer Event
    end
```

Sources: `src/server/chat-handler.ts`, `src/server/compaction.ts`, `src/server/jobs.ts`