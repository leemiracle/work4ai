# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/architecture-overview.md](docs/architecture-overview.md)
- [docs/production-guide.md](docs/production-guide.md)
- [openclaw/openclaw.plugin.json](openclaw/openclaw.plugin.json)
- [package.json](package.json)
- [plugin/.claude-plugin/plugin.json](plugin/.claude-plugin/plugin.json)
- [plugin/.codex-plugin/plugin.json](plugin/.codex-plugin/plugin.json)
- [plugin/package.json](plugin/package.json)
- [plugin/scripts/mcp-server.cjs](plugin/scripts/mcp-server.cjs)
- [plugin/scripts/server-service.cjs](plugin/scripts/server-service.cjs)
- [plugin/scripts/transcript-watcher.cjs](plugin/scripts/transcript-watcher.cjs)
- [plugin/scripts/worker-service.cjs](plugin/scripts/worker-service.cjs)

</details>



## Purpose and Scope

This document provides a high-level introduction to `claude-mem`'s architecture, explaining what the system is, how its core components interact, and how data flows through the system during typical operations [README.md:129-131](), [CLAUDE.md:1-4](). For detailed technical specifications, see [System Architecture](#1.1) and [Key Concepts](#1.2).

Sources: [README.md:129-131](), [CLAUDE.md:1-4]()

## What is Claude-Mem

`claude-mem` is a persistent memory compression system built for AI coding assistants like Claude Code, capturing tool usage observations during sessions, compressing them into structured records via AI providers, and injecting relevant context into future sessions [README.md:55-131](), [CLAUDE.md:1-3]().

**Core Value Proposition:** Without `claude-mem`, AI agents start every session with zero historical context. With `claude-mem`, sessions begin with context assembled from compressed observations stored in SQLite and ChromaDB [CLAUDE.md:1-4](), [package.json:2-16]().

**Key Implementation Details:**
- **Lifecycle Hooks**: Integrated into IDE hook dispatchers (`plugin/hooks/`) [README.md:130](), [CHANGELOG.md:110-113]().
- **Worker Service**: A central HTTP API server managed by Bun (`plugin/scripts/worker-service.cjs`, `src/services/worker-service.ts`) [package.json:65-73](), [plugin/scripts/worker-service.cjs:1-4]().
- **Dual Storage**: SQLite (`~/.claude-mem/claude-mem.db`) for structured data and ChromaDB (`~/.claude-mem/chroma/`) for vector search [CLAUDE.md:16-17]().
- **AI Processing**: Asynchronous observation extraction via the Claude Agent SDK and fallback providers [package.json:128](), [CLAUDE.md:3-4]().

Sources: [README.md:55-131](), [CLAUDE.md:1-4](), [package.json:2-128](), [plugin/scripts/worker-service.cjs:1-4]()

## High-Level Architecture

`claude-mem` uses a layered architecture separating external hook integrations, the central worker orchestrator, storage layers, and management interfaces. For detailed subsystem design, see [System Architecture](#1.1).

### System Architecture Overview (Code vs Natural Language)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace:ExternalIntegrations"
        CC["Claude Code IDE"]
        OC["OpenClaw Gateway"]
        User["End User"]
    end
    
    subgraph "CodeEntitySpace:EntryPoints"
        CCHooks["Lifecycle Hooks<br/>plugin/hooks/"]
        OCPlugin["OpenClaw Plugin<br/>openclaw/openclaw.plugin.json"]
        CLI["CLI Commands<br/>package.json:bin"]
    end
    
    subgraph "CodeEntitySpace:WorkerService [Port: 37777]"
        WS["WorkerService<br/>src/services/worker-service.ts"]
        
        subgraph "CodeEntitySpace:Agents"
            SDK["SDKAgent<br/>src/services/agents/sdk-agent.ts"]
            Gemini["GeminiAgent<br/>src/services/agents/gemini-agent.ts"]
            OpenRouter["OpenRouterAgent<br/>src/services/agents/openrouter-agent.ts"]
        end
        
        subgraph "CodeEntitySpace:Services"
            Search["SearchManager<br/>src/services/search/"]
            Timeline["TimelineService<br/>src/services/timeline.ts"]
            Context["ContextGenerator<br/>src/services/context.ts"]
            SSE["SSEBroadcaster<br/>src/services/sse.ts"]
        end
    end
    
    subgraph "CodeEntitySpace:StorageLayer"
        SQLite[("SessionStore SQLite<br/>~/.claude-mem/claude-mem.db")]
        Chroma[("ChromaSync ChromaDB<br/>~/.claude-mem/chroma/")]
        Settings["SettingsStore<br/>settings.json"]
    end
    
    CC -->|Lifecycle Events| CCHooks
    OC -->|Events| OCPlugin
    User -->|CLI Controls| CLI
    
    CCHooks -->|HTTP POST/GET| WS
    OCPlugin -->|HTTP POST/GET| WS
    CLI -->|Process Control| WS
    
    WS --> Search
    WS --> Context
    WS --> SSE
    
    WS -->|Read/Write| SQLite
    WS -->|Sync Vector| Chroma
    WS -->|Read| Settings
```
Sources: [package.json:29-31](), [plugin/scripts/worker-service.cjs:1-4](), [README.md:125-131](), [CLAUDE.md:1-24]()

## Session Lifecycle and Data Flow

Data flows from interactive IDE actions through lifecycle hooks into the `WorkerService` queue, where background agents extract observations and persist them to SQLite and ChromaDB [CLAUDE.md:3-4](), [README.md:130-131](). For deep architectural details, see [System Architecture](#1.1).

### Session Data Flow and Entity Mapping

```mermaid
sequenceDiagram
    participant IDE as "Natural Language Space: IDE Client"
    participant Hook as "Code Entity Space: plugin/hooks/"
    participant Worker as "Code Entity Space: WorkerService (src/services/worker-service.ts)"
    participant Agent as "Code Entity Space: SDKAgent (src/services/agents/)"
    participant DB as "Code Entity Space: SessionStore (claude-mem.db)"
    
    Note over IDE,DB: Session Initialization
    IDE->>Hook: "SessionStart"
    Hook->>Worker: "POST /api/sessions/init"
    Worker->>DB: "CREATE sdk_sessions row"
    Worker-->>Hook: "sessionDbId"
    
    Note over IDE,DB: Observation Queuing
    IDE->>Hook: "PostToolUse"
    Hook->>Worker: "POST /api/sessions/observations"
    Worker->>DB: "INSERT pending_messages"
    Worker-->>Hook: "{status: 'queued'}"
    
    Note over IDE,DB: Async Processing
    Worker->>Agent: "Process pending message"
    Agent->>DB: "INSERT observations"
    Agent->>DB: "DELETE pending_message"
```
Sources: [CLAUDE.md:3-4](), [plugin/scripts/worker-service.cjs:1-4](), [README.md:130-131]()

## Core Components

The system divides functionality across dedicated classes and services. For comprehensive explanations of terminology and design principles, see [Key Concepts](#1.2).

| Concept | Code Entity | Location | Purpose |
|---------|-------------|----------|---------|
| **Worker Service** | `WorkerService` | [src/services/worker-service.ts]() | Main HTTP daemon handling routing, queue dispatch, and process supervision. |
| **Database Layer** | `SessionStore` | [plugin/sqlite/]() | Manages SQLite connection, schema, transactions, and synchronization. |
| **Lifecycle Hooks** | Hook Scripts | [plugin/hooks/]() | IDE-facing entry points capturing tool usage and prompt submissions. |
| **MCP Server** | `mcp-server.cjs` | [plugin/scripts/mcp-server.cjs]() | Stdio transport exposing memory search tools to MCP clients. |
| **Web Viewer** | React App | [plugin/ui/]() | Real-time observation feed and search UI. |

Sources: [CLAUDE.md:1-24](), [package.json:30-51](), [plugin/scripts/mcp-server.cjs:1-5]()

## Storage Architecture

`claude-mem` relies on a dual-database setup where structured metadata and queue state live in SQLite, while semantic vector embeddings reside in ChromaDB [CLAUDE.md:16-17](). For database schema and migration details, see [System Architecture](#1.1).

Sources: [CLAUDE.md:13-21](), [package.json:35-49]()

---

**For More Information:**
- Detailed system architecture, worker lifecycle, and data flow: [System Architecture](#1.1)
- Core terminology, observations, and progressive disclosure: [Key Concepts](#1.2)

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture-overview.md](docs/architecture-overview.md)
- [docs/production-guide.md](docs/production-guide.md)
- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)

</details>



This document describes the overall system architecture of `claude-mem`, including its core components, data flow, process management, and integration points. It provides a technical overview of how the worker service, database layer, hooks, and external integrations work together to provide persistent memory for AI agents.

---

## System Overview

Claude-mem is structured around a **worker-daemon architecture** with asynchronous message processing. The system captures tool usage through lifecycle hooks, processes observations via AI agents, and stores them in dual databases (SQLite for structured relational data, ChromaDB for semantic vector search). 

### High-Level Architecture Diagram (Natural Language to Code Entity Space)

The following diagram bridges the Natural Language Space (User/IDE interactions) to the Code Entity Space (specific service classes and implementation files).

```mermaid
graph TB
    subgraph "Natural Language Space (IDE / Client)"
        CC["Claude Code IDE"]
        OC["OpenClaw Gateway"]
        User["Web Viewer UI (React)"]
        AG["Antigravity CLI"]
    end
    
    subgraph "Code Entity Space (Service / Hook Layer)"
        WorkerServiceCJS["plugin/scripts/worker-service.cjs"]
        MCPServerCJS["plugin/scripts/mcp-server.cjs"]
        WS["WorkerService
        src/services/worker-service.ts"]
        SM["SessionManager
        src/services/worker/SessionManager.ts"]
        HTTP["Server
        src/services/server/Server.ts"]
    end
    
    subgraph "Storage & Agent Code Entities"
        SQLite["DatabaseManager / SessionStore
        src/services/sqlite/SessionStore.ts"]
        Chroma["ChromaMcpManager
        src/services/sync/ChromaMcpManager.ts"]
        SDK["ClaudeProvider
        src/services/worker/ClaudeProvider.ts"]
        Gemini["GeminiProvider
        src/services/worker/GeminiProvider.ts"]
        OR["OpenRouterProvider
        src/services/worker/OpenRouterProvider.ts"]
    end
    
    CC -->|Lifecycle Hooks| WorkerServiceCJS
    AG -->|Lifecycle Hooks| WorkerServiceCJS
    User -->|HTTP GET/SSE| HTTP
    
    WorkerServiceCJS -->|HTTP| WS
    WS --> HTTP
    WS --> SM
    HTTP --> User
    
    SM --> SDK
    SM --> Gemini
    SM --> OR
    
    SDK --> SQLite
    Gemini --> SQLite
    OR --> SQLite
    
    SQLite -.->|Sync| Chroma
```

**Sources**: [src/services/worker-service.ts:59-108](), [src/services/worker/SessionManager.ts:78-91](), [src/services/sqlite/SessionStore.ts:165-180]()

---

## Core Components

### Worker Service

The `WorkerService` acts as the central orchestrator (`[src/services/worker-service.ts:1-50]()`). It manages the lifecycle of the local HTTP server (`[src/services/server/Server.ts]()`), coordinates background observation extraction via `SessionManager` (`[src/services/worker/SessionManager.ts:12-21]()`), and supervises child processes.

| Component | Code Entity File | Purpose |
|-----------|------------------|---------|
| `WorkerService` | `src/services/worker-service.ts` | Daemon entry point and high-level orchestration [src/services/worker-service.ts:1-50]() |
| `Server` | `src/services/server/Server.ts` | Express HTTP server for hook communication and UI [src/services/worker-service.ts:59-63]() |
| `SessionManager` | `src/services/worker/SessionManager.ts` | Tracks active session state and message buffers [src/services/worker/SessionManager.ts:12-21]() |
| `DatabaseManager` | `src/services/worker/DatabaseManager.ts` | Manages SQLite connection pools and migrations [src/services/worker-service.ts:82-82]() |
| `SSEBroadcaster` | `src/services/worker/SSEBroadcaster.ts` | Dispatches real-time updates to UI clients [src/services/worker-service.ts:84-84]() |

**Sources**: [src/services/worker-service.ts:59-108](), [src/services/worker/SessionManager.ts:12-21]()

---

### Database Layer

Claude-mem uses a dual-database architecture managed through `SessionStore` (`[src/services/sqlite/SessionStore.ts:165-180]()`) and `ChromaMcpManager` (`[src/services/worker-service.ts:19-20]()`).

```mermaid
graph LR
    subgraph "Code Entity Write Path"
        Agent["KnowledgeAgent
        src/services/worker/knowledge/KnowledgeAgent.ts"]
        Store["CorpusStore
        src/services/worker/knowledge/CorpusStore.ts"]
        Sync["ChromaSync
        src/services/sync/ChromaSync.ts"]
    end
    
    subgraph "SQLite Storage Layer"
        Sessions["sdk_sessions table"]
        Obs["observations table"]
        Prompts["user_prompts table"]
    end
    
    subgraph "Vector Storage Layer"
        Collection["ChromaDB Vector Collection"]
        Docs["Vectorized Observation Documents"]
    end
    
    Agent -->|store| Store
    Store -->|INSERT| Obs
    Store -->|INSERT| Prompts
    Store -->|Trigger| Sync
    
    Sync -->|Sync Vectors| Collection
```

**Database Components**:
- **SQLite**: Managed by `SessionStore` (`[src/services/sqlite/SessionStore.ts:165-180]()`), storing relational records like sessions, observations, summaries, and pending message queues.
- **ChromaDB**: Managed by `ChromaMcpManager` (`[src/services/worker-service.ts:19-20]()`), providing semantic embeddings and retrieval over observations.

**Sources**: [src/services/sqlite/SessionStore.ts:165-192](), [src/services/worker-service.ts:19-21]()

---

## Data Flow Architecture

### Observation Processing Pipeline

Tool execution results flow through an asynchronous processing pipeline from hook invocation to storage:

1. **Ingestion**: `SessionRoutes` (`[src/services/worker/http/routes/SessionRoutes.ts:69-95]`) receives tool telemetry or observations via HTTP POST.
2. **Buffering**: `SessionManager` (`[src/services/worker/SessionManager.ts:31-92]()`) initializes or retrieves the active session and enqueues messages.
3. **Execution**: Selected AI providers (`ClaudeProvider`, `GeminiProvider`, `OpenRouterProvider`) process the prompt queue (`[src/services/worker-service.ts:85-89]()`).
4. **Processing**: `ResponseProcessor` (`[src/services/worker/agents/ResponseProcessor.ts:1-40]()`) parses raw model responses into structured observations and file evidence.
5. **Persistence**: Validated items are stored in SQLite via `SessionStore` (`[src/services/sqlite/SessionStore.ts]`) and synchronized to ChromaDB via `ChromaSync` (`[src/services/worker-service.ts:20-20]()`).

**Sources**: [src/services/worker/http/routes/SessionRoutes.ts:69-95](), [src/services/worker/SessionManager.ts:31-92](), [src/services/worker/agents/ResponseProcessor.ts:1-40]()

---

## Process Architecture

### Supervisor and Subprocess Management

The worker daemon operates as a process supervisor, coordinating subordinate processes such as the MCP server and vector search tools.

```mermaid
graph TB
    subgraph "Supervisor Entities"
        Supervisor["Supervisor Logic
        src/supervisor/index.ts"]
        EnvSanitizer["env-sanitizer.ts"]
    end
    
    subgraph "Supervised Subprocesses"
        Worker["WorkerService (Main)
        src/services/worker-service.ts"]
        ChromaProc["ChromaMcpManager Subprocess
        src/services/sync/ChromaMcpManager.ts"]
        MCPProc["mcp-server.cjs Subprocess"]
    end
    
    subgraph "Shutdown & Cleanup"
        Shutdown["runShutdownSequence
        src/services/worker-shutdown.ts"]
        Recovery["restart-verify.ts"]
    end
    
    Worker -->|Initialize| Supervisor
    ChromaProc -->|Register| Supervisor
    MCPProc -->|Register| Supervisor
    
    Supervisor --> Shutdown
    Shutdown -->|SIGTERM| ChromaProc
    Shutdown -->|Clean PID| Worker
```

**Key Process Management Functions**:
- `writePidFile()` / `readPidFile()`: Process ownership and instance tracking (`[src/services/infrastructure/ProcessManager.ts:38-50]()`).
- `runShutdownSequence()`: Graceful termination sequence for HTTP servers and background workers (`[src/services/worker-shutdown.ts:10-15]()`).

**Sources**: [src/services/worker-service.ts:10-23](), [src/services/infrastructure/ProcessManager.ts:38-50]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/public/architecture-evolution.mdx](docs/public/architecture-evolution.mdx)
- [docs/public/architecture/database.mdx](docs/public/architecture/database.mdx)
- [docs/public/architecture/search-architecture.mdx](docs/public/architecture/search-architecture.mdx)
- [docs/public/context-engineering.mdx](docs/public/context-engineering.mdx)
- [docs/public/development.mdx](docs/public/development.mdx)
- [docs/public/troubleshooting.mdx](docs/public/troubleshooting.mdx)
- [docs/public/usage/private-tags.mdx](docs/public/usage/private-tags.mdx)
- [docs/public/usage/search-tools.mdx](docs/public/usage/search-tools.mdx)
- [tests/infrastructure/version-consistency.test.ts](tests/infrastructure/version-consistency.test.ts)

</details>



## Purpose and Scope

This page defines the fundamental core terminology and architectural abstractions of `claude-mem`: **observations**, **sessions**, **context injection**, **progressive disclosure**, and **memory persistence**. These concepts govern how agent interactions are captured, transformed from natural language space into structured code entities, stored across a dual-database layer, and retrieved with high token efficiency.

Sources: [README.md:129-131](), [docs/public/architecture/search-architecture.mdx:8-21]()

---

## Observations

An **observation** is an atomic, structured, AI-compressed record of a single tool execution event. Observations form the primary unit of historical memory in the system.

### Structure and Implementation

Observations are processed through the SQLite database schema defined in `SessionStore.ts` and stored in the `observations` table.

| Field | Type | Code Entity / Column | Purpose |
|-------|------|----------------------|---------|
| `type` | string | `type` | Classification (`bugfix`, `feature`, `decision`, `discovery`, `change`, `refactor`) |
| `title` | string | `title` | High-level summary of the finding |
| `subtitle` | string | `subtitle` | Secondary context or file location metadata |
| `narrative` | string | `narrative` | Detailed explanation of actions taken and rationale |
| `facts` | string | `facts` | Discrete technical truths or state changes stored as JSON |
| `concepts` | string | `concepts` | Domain concepts or architectural patterns |
| `files_read` | string | `files_read` | Files inspected during tool usage |
| `files_modified`| string | `files_modified` | Files altered during execution |

Sources: [docs/public/architecture/database.mdx:57-83](), [src/services/sqlite/SessionStore.ts:9-13]()

### Data Flow: Natural Language Space to Code Entity Space

The following diagram bridges natural language tool observations to backend code entities during processing and extraction.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Tool Execution Output"]
        NL2["Raw AI Response XML"]
    end

    subgraph "Code Entity Space"
        PT["PostToolUse Hook"] -->|Queue Message| SM["SessionManager [SessionStore.ts]"]
        SM -->|claimNextMessage| AG["AI Agent [SearchManager.ts]"]
        AG -->|parseAgentXml| RP["ResponseProcessor"]
        RP -->|INSERT INTO observations| DB["SQLite DB [claude-mem.db]"]
    end

    NL1 --> PT
    NL2 --> RP
```

**Observation Processing Pipeline**
Sources: [docs/public/architecture/search-architecture.mdx:65-89](), [docs/public/architecture/database.mdx:57-83]()

---

## Sessions

A **session** represents a continuous interaction context between a user and an AI assistant. Claude-mem uses a dual session identifier architecture to maintain continuity across process restarts and asynchronous tasks.

### Dual Session ID Architecture

| Identifier | Code Variable | Origin | Purpose |
|------------|---------------|--------|---------|
| **Content Session ID** | `content_session_id` | Claude Code / IDE Host | Stable terminal/IDE session identifier that persists across restarts. |
| **Memory Session ID** | `memory_session_id` | Agent SDK | Ephemeral identifier used by background generator workers to maintain continuity. |

Sources: [docs/public/architecture/database.mdx:164-168](), [plugin/scripts/context-generator.cjs:9-12]()

### Session Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        CC["Claude Code Terminal"]
    end

    subgraph "Code Entity Space"
        SS["sdk_sessions table [SessionStore.ts]"]
        TU["tool_uses table [Database.ts]"]
        PM["pending_messages table [SessionManager.ts]"]
    end

    CC -->|content_session_id| SS
    SS -->|1:N Foreign Key| TU
    SS -->|1:N Queue| PM
```

**Session Dual Architecture Mapping**
Sources: [docs/public/architecture/database.mdx:30-44](), [docs/public/architecture/database.mdx:164-188]()

---

## Context Injection

**Context injection** dynamically feeds curated historical observations and project context back into active AI sessions during initialization.

### Injection Pipeline

1. **Trigger**: The `SessionStart` lifecycle hook or startup event fires [docs/public/development.mdx:130-131]().
2. **Retrieval**: The system queries SQLite and ChromaDB via `SearchOrchestrator` to gather relevant memories [docs/public/architecture/search-architecture.mdx:12-21]().
3. **Compilation**: The `context-generator.cjs` utility compiles summaries and observations into a structured format [plugin/scripts/context-generator.cjs:1-15]().
4. **Injection**: The output is injected into the model's context workspace to restore project awareness.

Sources: [plugin/scripts/context-generator.cjs:1-15](), [docs/public/architecture/search-architecture.mdx:12-21]()

---

## Progressive Disclosure

**Progressive disclosure** is a 3-layer token-optimization pattern used by MCP tools to retrieve memory progressively rather than dumping full records upfront.

| Layer | Tool Name | Code / Endpoint | Description & Token Cost |
|-------|-----------|-----------------|--------------------------|
| **Layer 1: Discovery** | `search` | `GET /api/search` | Returns compact index with IDs, titles, types (~50-100 tokens/result) [docs/public/architecture/search-architecture.mdx:115-139](). |
| **Layer 2: Context** | `timeline` | `GET /api/timeline` | Returns chronological events surrounding an anchor observation [docs/public/architecture/search-architecture.mdx:143-166](). |
| **Layer 3: Detail** | `get_observations` | `POST /api/observations/batch` | Fetches full narrative, facts, and file associations (~500-1000 tokens each) [docs/public/architecture/search-architecture.mdx:167-201](). |

Sources: [docs/public/architecture/search-architecture.mdx:115-201](), [docs/public/usage/search-tools.mdx:20-63]()

---

## Memory Persistence

Claude-mem uses a dual-store persistence architecture combining structured relational storage with vector embeddings.

### Storage Components

1. **SQLite (`claude-mem.db`)**: Managed via `SessionStore` and `SessionSearch` using `bun:sqlite`. Acts as the primary source of truth for sessions, observations, user prompts, and the `pending_messages` queue [docs/public/architecture/database.mdx:8-21]().
2. **ChromaDB**: Managed via `ChromaSync` and the `chroma-mcp` subprocess for vector similarity searches [docs/public/architecture/search-architecture.mdx:16-20]().

### Persistence Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        NP["User Prompts & Agent Tool Outputs"]
    end

    subgraph "Code Entity Space"
        SS["SessionStore [SessionStore.ts]"] -->|WAL Mode Writes| DB["SQLite Database [claude-mem.db]"]
        DB -->|FTS5 Indexing| FTS["observations_fts [SessionSearch.ts]"]
        DB -->|Vector Backfill| CS["ChromaSync [ChromaSync.ts]"]
    end

    NP --> SS
```

**Persistence & Indexing Architecture**
Sources: [docs/public/architecture/database.mdx:8-21](), [docs/public/architecture/database.mdx:223-230]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [cursor-hooks/QUICKSTART.md](cursor-hooks/QUICKSTART.md)
- [cursor-hooks/README.md](cursor-hooks/README.md)
- [cursor-hooks/STANDALONE-SETUP.md](cursor-hooks/STANDALONE-SETUP.md)
- [docs/public/cmem-pro-headless.mdx](docs/public/cmem-pro-headless.mdx)
- [docs/public/docs.json](docs/public/docs.json)
- [docs/public/grok-bot/index.mdx](docs/public/grok-bot/index.mdx)
- [docs/public/installation.mdx](docs/public/installation.mdx)
- [docs/public/introduction.mdx](docs/public/introduction.mdx)
- [src/npx-cli/cmem-pro-costs.ts](src/npx-cli/cmem-pro-costs.ts)
- [src/npx-cli/commands/install.ts](src/npx-cli/commands/install.ts)
- [src/shared/pro-promo.ts](src/shared/pro-promo.ts)
- [src/ui/viewer/constants/promo.ts](src/ui/viewer/constants/promo.ts)

</details>



This page provides an overview of setting up `claude-mem` for the first time. It covers the installation process, initial configuration, and verification steps needed to get the system operational across various IDEs and platforms.

For detailed installation steps, see [Installation](#2.1). For configuration options, see [Configuration](#2.2). For AI provider authentication, see [AI Provider Setup](#2.3).

---

## Prerequisites

Claude-mem requires the following components:

| Dependency | Purpose | Installation Method |
|------------|---------|-------------------|
| **Node.js** >=20.12.0 | JS runtime for hooks and CLI (required for `util.parseEnv`) | Manual (https://nodejs.org) |
| **Bun** | High-performance JS runtime for worker service | Auto-installed by `setup-runtime.js` |
| **uv** | Python manager for ChromaDB support | Auto-installed by `setup-runtime.js` |
| **Claude Code** | Primary IDE integration (optional) | Manual (`npm install -g @anthropic-ai/claude-code`) |
| **SQLite 3** | Persistent structured storage | Bundled with Bun (`bun:sqlite`) |

The installation process automatically handles **Bun** and **uv** installation if they are not detected in your environment [src/npx-cli/commands/install.ts:18-19](). Node.js 20.12.0 is the minimum floor to prevent credential-load failures.

Sources: [src/npx-cli/commands/install.ts:18-23](), [docs/public/installation.mdx:65-72]()

---

## Installation Flow

The installation process is designed to be automated, whether triggered via Claude Code's plugin system or the standalone NPX CLI (`npx claude-mem install`) [docs/public/installation.mdx:27-28]().

### System Installation Diagram
The following diagram bridges the natural language steps to the code entities responsible for setup and runtime configuration (`src/npx-cli/commands/install.ts`, `setup-runtime.js`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLI Install Command"]
        PluginMarketplace["Plugin Marketplace Add"]
    end

    subgraph "CodeEntitySpace"
        InstallCommand["src/npx-cli/commands/install.ts"] --> SetupRuntime["setup-runtime.js"]
        SetupRuntime --> EnsureBun["ensureBun()"]
        SetupRuntime --> EnsureUv["ensureUv()"]
        SetupRuntime --> InstallDeps["installPluginDependencies()"]
        InstallCommand --> SettingsMgr["SettingsDefaultsManager"]
        InstallCommand --> EnvMgr["EnvManager"]
    end

    CLI --> InstallCommand
    PluginMarketplace --> InstallCommand
```
Sources: [src/npx-cli/commands/install.ts:11-23](), [docs/public/installation.mdx:26-57]()

**Installation Entry Points:**

1. **NPX CLI (Recommended)** — Run `npx claude-mem install` to launch the interactive multi-stage wizard [docs/public/installation.mdx:27-35]().
2. **Claude Code Marketplace** — Install directly via plugin marketplace commands [docs/public/installation.mdx:54-57]().
3. **Alternative IDEs** — Support for Grok Bot (`--ide grok-bot`), Cursor, Windsurf, and other supported platforms [docs/public/installation.mdx:17-20]().

Sources: [src/npx-cli/commands/install.ts:15-23](), [docs/public/installation.mdx:26-64]()

---

## Worker Service Initialization

The Worker Service acts as the central background daemon managing memory sessions, background queues, and HTTP API endpoints.

### Worker Startup Sequence
This diagram bridges the startup trigger to the backend service spawner (`src/services/worker-spawner.js`) and SQLite storage (`claude-mem.db`).

```mermaid
sequenceDiagram
    participant CLI as "install.ts"
    participant Spawner as "worker-spawner.js"
    participant Daemon as "WorkerService"
    participant DB as "SQLite_DB"

    CLI->>Spawner: ensureWorkerStarted()
    Spawner->>Daemon: spawnHidden()
    Daemon->>DB: initializeSchema()
    Daemon->>Daemon: Listen on Port (Default 37777)
    Daemon-->>CLI: WorkerStartResult
```
Sources: [src/npx-cli/commands/install.ts:15-16](), [docs/public/installation.mdx:113-118]()

**Key Components:**
- **Default Port** — Runs on `37700 + (uid % 100)` or standard port assignments [docs/public/introduction.mdx:70-70]().
- **Data Directory** — Defaults to `~/.claude-mem/` containing `claude-mem.db`, `settings.json`, and `.worker.pid` [docs/public/installation.mdx:113-118]().

Sources: [src/npx-cli/commands/install.ts:15-16](), [docs/public/installation.mdx:113-118](), [docs/public/introduction.mdx:70-72]()

---

## Configuration System

Configuration is managed through a strict priority system:

1. **Environment Variables**: Prefix `CLAUDE_MEM_` (e.g., `CLAUDE_MEM_DATA_DIR`) [docs/public/installation.mdx:120-123]().
2. **User Settings**: Stored in `~/.claude-mem/settings.json` and managed via `SettingsDefaultsManager` [src/npx-cli/commands/install.ts:11-12]().
3. **Credentials Management**: Handled via `EnvManager` for secure storage [src/npx-cli/commands/install.ts:14-14]().

Sources: [src/npx-cli/commands/install.ts:11-14](), [docs/public/installation.mdx:118-123]()

---

## AI Provider Setup

Claude-mem requires an AI provider for observation extraction and summarization. The system supports multiple options:

| Provider | Setting Value | Key Configuration |
| :--- | :--- | :--- |
| **CMEM Pro** | `cmem` | Managed hosted inference via `CMEM_PRO_BASE_URL` [src/npx-cli/cmem-pro-costs.ts:49-50]() |
| **Claude** | `claude` | Native Anthropic plan integration [docs/public/installation.mdx:43-43]() |
| **Gemini** | `gemini` | `CLAUDE_MEM_GEMINI_API_KEY` [cursor-hooks/STANDALONE-SETUP.md:65-65]() |
| **OpenRouter** | `openrouter` | `CLAUDE_MEM_OPENROUTER_API_KEY` [cursor-hooks/STANDALONE-SETUP.md:83-83]() |

Sources: [src/npx-cli/cmem-pro-costs.ts:48-50](), [docs/public/installation.mdx:38-45](), [cursor-hooks/STANDALONE-SETUP.md:63-87]()

---

## Next Steps

- For detailed installation steps, see [Installation](#2.1).
- For configuration options, see [Configuration](#2.2).
- For AI provider authentication, see [AI Provider Setup](#2.3).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cursor-hooks/QUICKSTART.md](cursor-hooks/QUICKSTART.md)
- [cursor-hooks/README.md](cursor-hooks/README.md)
- [cursor-hooks/STANDALONE-SETUP.md](cursor-hooks/STANDALONE-SETUP.md)
- [src/npx-cli/cmem-pro-costs.ts](src/npx-cli/cmem-pro-costs.ts)
- [src/npx-cli/commands/doctor.ts](src/npx-cli/commands/doctor.ts)
- [src/npx-cli/commands/install.ts](src/npx-cli/commands/install.ts)
- [src/npx-cli/commands/runtime.ts](src/npx-cli/commands/runtime.ts)
- [src/npx-cli/commands/uninstall.ts](src/npx-cli/commands/uninstall.ts)
- [src/npx-cli/index.ts](src/npx-cli/index.ts)
- [src/npx-cli/install/setup-runtime.ts](src/npx-cli/install/setup-runtime.ts)
- [src/npx-cli/utils/paths.ts](src/npx-cli/utils/paths.ts)
- [src/services/telemetry/cli-telemetry.ts](src/services/telemetry/cli-telemetry.ts)
- [src/services/telemetry/common.ts](src/services/telemetry/common.ts)
- [src/services/telemetry/telemetry.ts](src/services/telemetry/telemetry.ts)
- [src/services/worker/knowledge/KnowledgeAgent.ts](src/services/worker/knowledge/KnowledgeAgent.ts)
- [src/shared/pro-promo.ts](src/shared/pro-promo.ts)
- [src/shared/uvx-bin-dirs.ts](src/shared/uvx-bin-dirs.ts)
- [src/ui/viewer/constants/promo.ts](src/ui/viewer/constants/promo.ts)
- [tests/install-disable-auto-memory.test.ts](tests/install-disable-auto-memory.test.ts)
- [tests/setup-runtime.test.ts](tests/setup-runtime.test.ts)
- [tests/shared/uvx-bin-dirs.test.ts](tests/shared/uvx-bin-dirs.test.ts)
- [tests/write-json-file-atomic.test.ts](tests/write-json-file-atomic.test.ts)

</details>



This page covers the technical installation process for `claude-mem` across supported environments. The unified CLI installer manages runtime dependencies (Bun and uv), configures plugin registries, establishes LLM providers, and triggers initial worker startup.

---

## 1. Prerequisites and Runtime Setup

Claude-mem requires specific runtimes to manage its dual-database architecture (SQLite + ChromaDB) and its asynchronous background worker service.

### Core Dependencies

| Dependency | Minimum Version | Purpose | Auto-Installed / Managed |
|------------|-----------------|---------|--------------------------|
| **Bun** | 1.1.14+ | Worker runtime, plugin script runner, and SQLite driver | Yes (`ensureBun` via common paths) |
| **uv** | Latest | Python package manager for vector search / ChromaDB | Yes (`ensureUv` via `getUvXBinDirs`) |

The installation script inspects common installation paths and environment variables (`BUN_INSTALL`, `UV_INSTALL_DIR`, `XDG_BIN_HOME`) to locate or provision binaries without manual intervention.

Title: Runtime Dependency Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Check Bun & uv Runtimes"]
    end

    subgraph "Code Entity Space"
        BUN_CHECK["setup-runtime.ts<br/>getBunPath()"]
        UV_CHECK["setup-runtime.ts<br/>getUvPath()"]
        BUN_COMMON["setup-runtime.ts<br/>bunCommonPaths()"]
        UV_COMMON["setup-runtime.ts<br/>uvCommonPaths()"]
        ENSURE_BUN["setup-runtime.ts<br/>ensureBun()"]
        ENSURE_UV["setup-runtime.ts<br/>ensureUv()"]
    end

    REQ --> BUN_CHECK
    REQ --> UV_CHECK
    BUN_CHECK --> BUN_COMMON
    UV_CHECK --> UV_COMMON
    BUN_COMMON -.->|"Missing"| ENSURE_BUN
    UV_COMMON -.->|"Missing"| ENSURE_UV
```

**Implementation Details:**
- `bunCommonPaths()` evaluates standard directories like `~/.bun/bin`, `$BUN_INSTALL/bin`, and platform-specific app data paths [src/npx-cli/install/setup-runtime.ts:65-81]().
- `uvCommonPaths()` resolves paths via `getUvxBinDirs()` to locate `uv` or `uvx` [src/npx-cli/install/setup-runtime.ts:84-87]().
- `isInstallCurrent()` validates version markers (`.install-version`) against cached dependencies to determine if a re-install or repair is necessary [tests/setup-runtime.test.ts:107-144]().

Sources: [src/npx-cli/install/setup-runtime.ts:1-187](), [tests/setup-runtime.test.ts:1-161]()

---

## 2. Unified CLI Installer Architecture

The `npx claude-mem` command-line utility serves as the central entry point for setup, updates, repairs, and diagnostics [src/npx-cli/index.ts:17-64]().

Title: CLI Installation and Dispatch Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_CMD["User runs npx claude-mem install"]
    end

    subgraph "Code Entity Space"
        INDEX["index.ts<br/>parseInstallOptions()"]
        INSTALL_CMD["commands/install.ts<br/>runInstallCommand()"]
        RUNTIME_SETUP["setup-runtime.ts<br/>installPluginDependencies()"]
        WORKER_SPAWN["services/worker-spawner.ts<br/>ensureWorkerStarted()"]
    end

    USER_CMD --> INDEX
    INDEX --> INSTALL_CMD
    INSTALL_CMD --> RUNTIME_SETUP
    INSTALL_CMD --> WORKER_SPAWN
```

### Installation Task Pipeline

When invoked interactively or with flags (`--provider`, `--ide`, `--runtime`), `runInstallCommand` executes a structured sequence of tasks [src/npx-cli/commands/install.ts:108-117]():
1. **Environment & Runtime Validation**: Probes for Bun and uv using `getBunPath()` and `getUvPath()`.
2. **Plugin Registration**: Registers the marketplace configuration and copies binaries into the Claude Code plugin directory structure [src/npx-cli/utils/paths.ts:1-85]().
3. **Dependency Installation**: Executes `installPluginDependencies()` to resolve node modules inside the marketplace cache [src/npx-cli/install/setup-runtime.ts:14-15]().
4. **Worker Initialization**: Calls `ensureWorkerStarted()` to spin up the background HTTP daemon on the configured port [src/npx-cli/commands/install.ts:15-15]().

Sources: [src/npx-cli/index.ts:1-114](), [src/npx-cli/commands/install.ts:1-178](), [src/npx-cli/install/setup-runtime.ts:1-187]()

---

## 3. Worker Startup and Daemon Supervision

Upon completing dependency setup, the installer ensures the background worker is operational [src/npx-cli/commands/install.ts:15-15](). The worker can also be managed independently via CLI runtime commands [src/npx-cli/index.ts:38-50]().

- **Start**: `npx claude-mem start` invokes `runStartCommand()`, spawning `worker-service.cjs` under Bun [src/npx-cli/commands/runtime.ts:123-125]().
- **Status**: Probes the `/api/health` endpoint of the worker daemon [src/npx-cli/commands/doctor.ts:40-49]().
- **Stop / Restart**: Terminates the active worker process and manages lock files [src/npx-cli/commands/runtime.ts:127-133]().

Sources: [src/npx-cli/commands/runtime.ts:1-137](), [src/npx-cli/commands/doctor.ts:40-49]()

---

## 4. Diagnostics with `npx claude-mem doctor`

To verify environment integrity without modifying state, operators can run the read-only diagnostic utility [src/npx-cli/commands/doctor.ts:1-6]().

### Probed Subsystems
- **Bun Runtime**: Verifies executable presence and version [src/npx-cli/commands/doctor.ts:93-100]().
- **uv Runtime**: Verifies semantic vector search support [src/npx-cli/commands/doctor.ts:103-109]().
- **Plugin Marketplace**: Inspects `node_modules` and version markers in the marketplace directory [src/npx-cli/commands/doctor.ts:111-149]().
- **Worker Daemon**: Executes an HTTP probe against `http://<host>:<port>/api/health` [src/npx-cli/commands/doctor.ts:151-168]().
- **Process Census**: Sweeps for orphaned Chroma subprocesses using POSIX process tables [src/npx-cli/commands/doctor.ts:51-87]().

Sources: [src/npx-cli/commands/doctor.ts:1-225]()

---

## 5. Uninstallation and Cleanup

The CLI includes a comprehensive teardown procedure via `npx claude-mem uninstall` [src/npx-cli/commands/uninstall.ts:1-187]().

### Teardown Operations
- **Plugin Deregistration**: `removeFromInstalledPlugins()` and `removeFromKnownMarketplaces()` clear plugin registrations from configuration files [src/npx-cli/commands/uninstall.ts:85-98]().
- **Settings Restoration**: `removeFromClaudeSettings()` strips `claude-mem@thedotmack` from `enabledPlugins` and restores host CLI default settings (e.g., removing `CLAUDE_CODE_DISABLE_AUTO_MEMORY` if it was written by the installer) [src/npx-cli/commands/uninstall.ts:132-170]().
- **Filesystem Cleanup**: `removeMarketplaceDirectory()` and `removeCacheDirectory()` purge cached plugin bundles and binaries [src/npx-cli/commands/uninstall.ts:67-83]().

Sources: [src/npx-cli/commands/uninstall.ts:1-187]()

---

## 6. Telemetry and Consent

During installation, an anonymous telemetry profile is initialized unless opted out [src/services/telemetry/consent.ts:1-10]().

- **Install ID**: `getOrCreateInstallId()` generates a stable identifier stored in `telemetry.json` [src/services/telemetry/consent.ts:5-5]().
- **CLI Telemetry**: `captureCliEvent()` dispatches install success or failure metrics to PostHog using a direct HTTP transport [src/services/telemetry/cli-telemetry.ts:1-20]().

Sources: [src/services/telemetry/telemetry.ts:1-103](), [src/services/telemetry/cli-telemetry.ts:1-20]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/configuration.mdx](docs/public/configuration.mdx)
- [src/services/telemetry/error-scrub.ts](src/services/telemetry/error-scrub.ts)
- [src/services/worker/http/routes/SettingsRoutes.ts](src/services/worker/http/routes/SettingsRoutes.ts)
- [src/shared/EnvManager.ts](src/shared/EnvManager.ts)
- [src/shared/SettingsDefaultsManager.ts](src/shared/SettingsDefaultsManager.ts)
- [src/shared/oauth-token.ts](src/shared/oauth-token.ts)
- [src/shared/paths.ts](src/shared/paths.ts)
- [src/ui/viewer/components/ContextSettingsModal.tsx](src/ui/viewer/components/ContextSettingsModal.tsx)
- [src/ui/viewer/constants/settings.ts](src/ui/viewer/constants/settings.ts)
- [src/ui/viewer/hooks/useSettings.ts](src/ui/viewer/hooks/useSettings.ts)
- [src/ui/viewer/types.ts](src/ui/viewer/types.ts)
- [tests/env-isolation.test.ts](tests/env-isolation.test.ts)
- [tests/shared/oauth-token.test.ts](tests/shared/oauth-token.test.ts)
- [tests/shared/windows-credential-shim.test.ts](tests/shared/windows-credential-shim.test.ts)
- [tests/telemetry/error-scrub.test.ts](tests/telemetry/error-scrub.test.ts)
- [tests/worker/http/routes/settings-routes-claude-code-path.test.ts](tests/worker/http/routes/settings-routes-claude-code-path.test.ts)
- [tests/worker/http/routes/settings-routes-config-dir.test.ts](tests/worker/http/routes/settings-routes-config-dir.test.ts)

</details>



## Purpose and Scope

This page documents the configuration system for `claude-mem`, detailing the structure and management of `settings.json`, the isolated credential store (`~/.claude-mem/.env`), platform-native OAuth token lookup, and the multi-tier configuration priority system. Configuration coordinates AI provider selection, observation compression models, context injection limits, network binding, and security restrictions.

---

## Configuration File Location and Structure

Claude-mem stores local user settings in flat key-value pairs within `~/.claude-mem/settings.json`. If this file is missing upon startup, it is automatically initialized with defaults via `SettingsDefaultsManager.loadFromFile()` [src/shared/SettingsDefaultsManager.ts:8-14](). 

The file path is derived dynamically using path resolution utilities [src/shared/paths.ts:20-40]():

```json
{
  "CLAUDE_MEM_MODEL": "claude-haiku-4-5-20251001",
  "CLAUDE_MEM_CONTEXT_OBSERVATIONS": "50",
  "CLAUDE_MEM_WORKER_PORT": "37700",
  "CLAUDE_MEM_PROVIDER": "claude",
  "CLAUDE_MEM_DATA_DIR": "~/.claude-mem",
  "CLAUDE_MEM_LOG_LEVEL": "INFO"
}
```

Legacy nested configurations (such as `{ env: {...} }`) are automatically flattened and migrated during loading to ensure backward compatibility [src/shared/SettingsDefaultsManager.ts:210-224]().

Sources:
- [src/shared/SettingsDefaultsManager.ts:8-14]()
- [src/shared/paths.ts:20-40]()

---

## Configuration Priority System

Configuration values adhere to a three-tier priority hierarchy. This allows administrators or automated scripts to temporarily override persistent file settings via process environment variables without modifying disk storage.

Title: Configuration Priority Flow
```mermaid
graph LR
    subgraph "PriorityHierarchy"
        Env["EnvironmentVariables<br/>process.env"] -->|overrides| File["SettingsFile<br/>settings.json"]
        File -->|overrides| Def["Defaults<br/>SettingsDefaultsManager"]
    end
    
    Result["EffectiveConfigurationValue"]
    Env -.-> Result
    File -.-> Result
    Def -.-> Result
```

| Priority | Source | Scope | Example |
|----------|--------|-------|---------|
| 1 (Highest) | Environment Variables | Runtime process environment (`process.env`) | `CLAUDE_MEM_WORKER_PORT=8080` |
| 2 (Medium) | Settings File | Persistent JSON storage (`~/.claude-mem/settings.json`) | `{ "CLAUDE_MEM_WORKER_PORT": "37700" }` |
| 3 (Lowest) | Hardcoded Defaults | Static declarations in `SettingsDefaultsManager` | `CLAUDE_MEM_WORKER_PORT: '37700'` |

Sources:
- [src/shared/SettingsDefaultsManager.ts:22-137]()
- [docs/public/configuration.mdx:10-24]()

---

## Configuration Loading and Management Architecture

The configuration lifecycle is orchestrated by `SettingsDefaultsManager` on the backend and exposed via REST endpoints in `SettingsRoutes`. 

Title: Configuration Data Flow and Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SysEnv["SystemEnvironmentVariables"]
        JsonDisk["SettingsJSONOnDisk"]
        CodeDefaults["HardcodedDefaults"]
    end

    subgraph "CodeEntitySpace"
        SDM["SettingsDefaultsManager"]
        LoadFn["SettingsDefaultsManager.loadFromFile()"]
        GetSet["SettingsRoutes.handleGetSettings"]
        UpSet["SettingsRoutes.handleUpdateSettings"]
        Redact["redactSecretSettings()"]
    end

    SysEnv -- "process.env" --> SDM
    JsonDisk -- "fs.readFileSync" --> LoadFn
    CodeDefaults -- "DEFAULTS object" --> SDM

    LoadFn -- "parses & merges" --> GetSet
    GetSet -- "filters secrets" --> Redact
    UpSet -- "atomic write" --> JsonDisk
```

### Secret Redaction and Security Guards

When settings are requested via `GET /api/settings`, sensitive keys are masked using `redactSecretSettings()` to prevent credentials from leaking through the web viewer UI [src/services/worker/http/routes/SettingsRoutes.ts:21-61](). 

`SECRET_SETTING_KEYS` explicitly targets tokens and API keys:
- `CLAUDE_MEM_GEMINI_API_KEY` [src/services/worker/http/routes/SettingsRoutes.ts:26]()
- `CLAUDE_MEM_OPENROUTER_API_KEY` [src/services/worker/http/routes/SettingsRoutes.ts:27]()
- `CLAUDE_MEM_CHROMA_API_KEY` [src/services/worker/http/routes/SettingsRoutes.ts:28]()
- `CLAUDE_MEM_CLOUD_SYNC_TOKEN` [src/services/worker/http/routes/SettingsRoutes.ts:29]()
- `CLAUDE_MEM_TELEGRAM_BOT_TOKEN` [src/services/worker/http/routes/SettingsRoutes.ts:30]()

Additionally, `isForeignLoopbackBrowserWrite()` defends against cross-site request forgery by rejecting settings updates originating from untrusted loopback ports [src/services/worker/http/routes/SettingsRoutes.ts:86-111]().

Sources:
- [src/shared/SettingsDefaultsManager.ts:8-14]()
- [src/services/worker/http/routes/SettingsRoutes.ts:21-111]()

---

## Credential Management and Environment Isolation

Sensitive authentication credentials, API keys, and base URLs are isolated within `~/.claude-mem/.env` rather than `settings.json` [src/shared/EnvManager.ts:121-141]().

### Credential Whitelist and Blocked Variables

`EnvManager` enforces a strict whitelist (`CREDENTIAL_KEYS`) to prevent arbitrary environment leakage [src/shared/EnvManager.ts:73-79]():
- `ANTHROPIC_API_KEY`
- `ANTHROPIC_BASE_URL`
- `ANTHROPIC_AUTH_TOKEN`
- `GEMINI_API_KEY`
- `OPENROUTER_API_KEY`

Conversely, sensitive control variables such as `CLAUDECODE`, `CLAUDE_CODE_OAUTH_TOKEN`, and `ANTHROPIC_BASE_URL` are strictly cataloged in `BLOCKED_ENV_VARS` to prevent parent-shell pollution from overriding isolated subprocess environments [src/shared/EnvManager.ts:31-56]().

Sources:
- [src/shared/EnvManager.ts:31-79]()
- [src/shared/EnvManager.ts:121-141]()

---

## OAuth Token Resolution and Keychains

When operating under the Claude subscription authentication provider, `claude-mem` bypasses static file storage for OAuth tokens by querying the platform-native credential store at worker spawn time [src/shared/oauth-token.ts:1-10]().

Title: OAuth Token Resolution and Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PlatformKeychain["PlatformOSKeychain"]
        EnvFallback["EnvironmentVariableFallback"]
        ConfigDirProfile["NamedClaudeConfigProfiles"]
    end

    subgraph "CodeEntitySpace"
        TokenReader["readClaudeOAuthToken()"]
        ConfigResolver["resolveEffectiveClaudeConfigDir()"]
        KeychainDeriv["deriveMacKeychainServiceName()"]
        JwtDecoder["decodeJwtExpMs()"]
    end

    ConfigDirProfile -- "CLAUDE_MEM_CLAUDE_CONFIG_DIR" --> ConfigResolver
    ConfigResolver -- "effective path" --> KeychainDeriv
    KeychainDeriv -- "service name" --> TokenReader
    PlatformKeychain -- "keychain query" --> TokenReader
    TokenReader -- "JWT expiration check" --> JwtDecoder
    TokenReader -. "if absent" .-> EnvFallback
```

`resolveEffectiveClaudeConfigDir()` evaluates `CLAUDE_MEM_CLAUDE_CONFIG_DIR` settings to support isolated multi-profile Claude Code installations [src/shared/oauth-token.ts:76-80](). On macOS, `deriveMacKeychainServiceName()` computes the correct suffixed keychain service identifier (e.g., `Claude Code-credentials-<hash>`) matching the host Claude Code client configuration [src/shared/oauth-token.ts:103-107]().

Sources:
- [src/shared/oauth-token.ts:1-110]()

---

## Settings Categories and UI Integration

The React-based web viewer exposes configuration controls via `ContextSettingsModal`, communicating changes back to `SettingsRoutes` through the `useSettings` hook [src/ui/viewer/components/ContextSettingsModal.tsx:121-155](), [src/ui/viewer/hooks/useSettings.ts:28-53]().

Title: UI to Backend Configuration Mapping
```mermaid
graph TD
    subgraph "FrontendUI"
        Modal["ContextSettingsModal.tsx"]
        Hook["useSettings.ts"]
    end

    subgraph "BackendAPI"
        Routes["SettingsRoutes.ts"]
        Defaults["SettingsDefaultsManager.ts"]
    end

    Modal -- "user saves formState" --> Hook
    Hook -- "POST /api/settings" --> Routes
    Routes -- "loads/updates settings.json" --> Defaults
```

### Core Configuration Options

| Setting Key | Default Value | Description |
|---|---|---|
| `CLAUDE_MEM_PROVIDER` | `claude` | AI backend provider (`claude`, `gemini`, `openrouter`) [src/shared/SettingsDefaultsManager.ts:29]() |
| `CLAUDE_MEM_MODEL` | `claude-haiku-4-5-20251001` | Compression model identifier for observations [src/shared/SettingsDefaultsManager.ts:23]() |
| `CLAUDE_MEM_MODE` | `code` | Active workflow profile (e.g. `code`, `email-investigation`) [src/shared/SettingsDefaultsManager.ts:45]() |
| `CLAUDE_MEM_WORKER_PORT` | `37700` | HTTP worker service port [src/shared/SettingsDefaultsManager.ts:25]() |
| `CLAUDE_MEM_DATA_DIR` | `~/.claude-mem` | Root directory for databases, logs, and settings [src/shared/SettingsDefaultsManager.ts:39]() |

Sources:
- [src/shared/SettingsDefaultsManager.ts:22-137]()
- [src/ui/viewer/components/ContextSettingsModal.tsx:121-155]()
- [src/ui/viewer/hooks/useSettings.ts:28-53]()

---

# Page: AI Provider Setup

# AI Provider Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/cursor/gemini-setup.mdx](docs/public/cursor/gemini-setup.mdx)
- [docs/public/cursor/index.mdx](docs/public/cursor/index.mdx)
- [docs/public/cursor/openrouter-setup.mdx](docs/public/cursor/openrouter-setup.mdx)
- [docs/public/usage/gemini-provider.mdx](docs/public/usage/gemini-provider.mdx)
- [docs/public/usage/openrouter-provider.mdx](docs/public/usage/openrouter-provider.mdx)
- [src/services/worker/ClaudeProvider.ts](src/services/worker/ClaudeProvider.ts)
- [src/services/worker/GeminiProvider.ts](src/services/worker/GeminiProvider.ts)
- [src/services/worker/OpenAICompatibleProvider.ts](src/services/worker/OpenAICompatibleProvider.ts)
- [src/services/worker/OpenRouterProvider.ts](src/services/worker/OpenRouterProvider.ts)
- [tests/gemini_provider.test.ts](tests/gemini_provider.test.ts)
- [tests/worker/claude-provider-assistant-frames.test.ts](tests/worker/claude-provider-assistant-frames.test.ts)
- [tests/worker/openai-compatible-init-response.test.ts](tests/worker/openai-compatible-init-response.test.ts)
- [tests/worker/openrouter-model-fallbacks.test.ts](tests/worker/openrouter-model-fallbacks.test.ts)

</details>



This page guides administrators and developers through configuring AI providers for observation extraction in `claude-mem`. The system supports three primary execution engines: Claude (via subscription, API key, or gateway proxy), Google Gemini, and OpenRouter (or any OpenAI-compatible API gateway). 

API keys and gateway parameters are isolated in `~/.claude-mem/.env` using the `EnvManager` module to prevent accidental credential leakage or unintended billing on personal accounts [src/shared/EnvManager.ts:21-30]().

---

## Provider Overview & Selection Architecture

Claude-mem abstracts observation extraction behind a polymorphic provider layer. The worker service reads the `CLAUDE_MEM_PROVIDER` setting via `SettingsDefaultsManager` to instantiate the appropriate provider implementation.

| Provider | Core Class | Authentication Method | Default Model |
|----------|-----------|------------------------|---------------|
| **Claude** | `ClaudeProvider` | OAuth token, `ANTHROPIC_API_KEY`, or custom gateway URL | `claude-haiku-4-5-20251001` [docs/public/configuration.mdx:83-91]() |
| **Gemini** | `GeminiProvider` | `GEMINI_API_KEY` or `GEMINI_API_KEY` in environment | `gemini-flash-latest` [src/services/worker/GeminiProvider.ts:103-108]() |
| **OpenRouter** | `OpenRouterProvider` | `CLAUDE_MEM_OPENROUTER_API_KEY` or `OPENROUTER_API_KEY` | `xiaomi/mimo-v2-flash:free` [docs/public/configuration.mdx:80-80]() |

### Agent Selection Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    USER_REQ["User selects AI Provider in Settings UI"]
    end

    subgraph "CodeEntitySpace"
    SETTINGS["SettingsDefaultsManager.loadFromFile"]
    FILE["~/.claude-mem/settings.json"]
    ROUTING["SessionRoutes.ensureGeneratorRunning"]
    CLAUDE_P["ClaudeProvider"]
    GEMINI_P["GeminiProvider"]
    OR_P["OpenRouterProvider"]
    BASE_OP["OpenAICompatibleProvider"]
    EXTRACT["processAgentResponse"]
    end
    
    USER_REQ --> SETTINGS
    SETTINGS --> FILE
    FILE -- "CLAUDE_MEM_PROVIDER" --> ROUTING
    ROUTING -- "claude" --> CLAUDE_P
    ROUTING -- "gemini" --> GEMINI_P
    ROUTING -- "openrouter" --> OR_P
    GEM_P -. "extends" .-> BASE_OP
    OR_P -. "extends" .-> BASE_OP
    CLAUDE_P --> EXTRACT
    BASE_OP --> EXTRACT
```

Sources: [src/services/worker/GeminiProvider.ts:12-17](), [src/services/worker/OpenAICompatibleProvider.ts:45-55](), [docs/public/configuration.mdx:12-25]()

---

## Credential Isolation via EnvManager

To protect sensitive keys and prevent project-specific `.env` files from overriding worker credentials, `EnvManager` sanitizes and isolates subprocess environments [src/shared/EnvManager.ts:21-30]().

### Subprocess Environment Isolation Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    SECURE_ENV["Isolate Provider Subprocess Environment"]
    end

    subgraph "CodeEntitySpace"
    SAN["sanitizeEnv"]
    BLOCKED["BLOCKED_ENV_VARS"]
    LOAD["loadClaudeMemEnv"]
    ISO["buildIsolatedEnvWithFreshOAuth"]
    SPAWN["createSdkSpawnFactory"]
    end
    
    SECURE_ENV --> SAN
    SAN --> BLOCKED
    BLOCKED --> LOAD
    LOAD --> ISO
    ISO --> SPAWN
```

Sources: [src/shared/EnvManager.ts:21-46](), [src/supervisor/env-sanitizer.js:1-15](), [src/supervisor/process-registry.js:14-18]()

---

## Claude Provider Configuration

`ClaudeProvider` interfaces directly with the Anthropic Agent SDK (`@anthropic-ai/claude-agent-sdk`) to stream observations and maintain conversation contexts [src/services/worker/ClaudeProvider.ts:28-30]().

### Authentication Methods
1. **Subscription**: Automatically discovers and uses the OAuth token from the Claude Code CLI keychain via `buildIsolatedEnvWithFreshOAuth` [src/shared/EnvManager.ts:8]().
2. **API Key**: Configured using `ANTHROPIC_API_KEY` stored in `~/.claude-mem/.env`.
3. **Gateway Proxy**: Uses `ANTHROPIC_BASE_URL` to route requests through LiteLLM or custom proxies.

### Error Classification in ClaudeProvider
Errors thrown by the Anthropic SDK or subprocess execution are caught and normalized into `ClassifiedProviderError` instances by `classifyClaudeError` [src/services/worker/ClaudeProvider.ts:64-78]().

- **`setup_required`**: Triggered when the Claude executable is missing (`ENOENT`, `spawn` failures) [src/services/worker/ClaudeProvider.ts:68-78]().
- **`auth_invalid`**: HTTP 401/403 or invalid API key messages [src/services/worker/ClaudeProvider.ts:80-90]().
- **`transient`**: Anthropic overload errors (`OverloadedError`, HTTP 529, `overloaded_error`) [src/services/worker/ClaudeProvider.ts:92-99]().
- **`rate_limit`**: HTTP 429 responses [src/services/worker/ClaudeProvider.ts:101-104]().
- **`unrecoverable`**: HTTP 400 bad requests, including detection of leaked `CLAUDE_CODE_EFFORT_LEVEL` parameters incompatible with certain models [src/services/worker/ClaudeProvider.ts:126-151]().

Sources: [src/services/worker/ClaudeProvider.ts:64-151](), [src/shared/EnvManager.ts:8]()

---

## Gemini Provider Setup

`GeminiProvider` extends `OpenAICompatibleProvider` to interact with Google's Gemini API via `v1beta/models` [src/services/worker/GeminiProvider.ts:12-17]().

### Supported Models and Rate Limiting
Gemini models are configured using current Google-maintained `-latest` aliases and pinned versions to prevent `404 NOT_FOUND` errors on freshly created API keys [src/services/worker/GeminiProvider.ts:99-108]().

```typescript
export type GeminiModel =
  | 'gemini-flash-latest'
  | 'gemini-flash-lite-latest'
  | 'gemini-3.5-flash'
  | 'gemini-3.1-flash-lite'
  | 'gemini-3-flash-preview';
```

`GeminiProvider` enforces model-specific Rate-Per-Minute (RPM) limits via `enforceRateLimitForModel` when billing is disabled on the Google Cloud project [src/services/worker/GeminiProvider.ts:110-116](), [src/services/worker/GeminiProvider.ts:177-187]().

### Error Classification
`classifyGeminiError` analyzes HTTP response codes and response body strings (such as `resource_exhausted` or `API_KEY_INVALID`) to classify errors into retryable categories (`rate_limit`, `transient`, `quota_exhausted`, `auth_invalid`, `unrecoverable`) [src/services/worker/GeminiProvider.ts:25-97]().

Sources: [src/services/worker/GeminiProvider.ts:12-116](), [src/services/worker/GeminiProvider.ts:177-187]()

---

## OpenRouter Provider Setup

`OpenRouterProvider` extends `OpenAICompatibleProvider` to support OpenRouter and generic OpenAI-compatible chat completion endpoints (`/chat/completions`) [src/services/worker/OpenRouterProvider.ts:15]().

### Model Fallbacks
`CLAUDE_MEM_OPENROUTER_MODEL` supports a single model string or an array/comma-separated list of models [tests/worker/openrouter-model-fallbacks.test.ts:78-82](). When multiple models are specified, `buildOpenRouterRequestBody` assigns them to OpenRouter's native `models[]` priority array, allowing automatic failover across models at the gateway level [tests/worker/openrouter-model-fallbacks.test.ts:114-125]().

### Error Classification & Gateway Taxonomy
`classifyOpenRouterError` parses upstream error envelopes from the `cmem.ai` inference gateway or OpenRouter standard error bodies, mapping codes like `allowance_exhausted`, `key_invalid`, and `rate_limited` directly to `ClassifiedProviderError` types [src/services/worker/OpenRouterProvider.ts:35-106]().

Sources: [src/services/worker/OpenRouterProvider.ts:15-106](), [tests/worker/openrouter-model-fallbacks.test.ts:78-125]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of `claude-mem`'s core system architecture, component interactions, and data flow patterns. It acts as a structural roadmap connecting high-level system capabilities to their concrete code entities. For detailed deep dives into individual subsystems, refer to the linked child sections and pages.

Sources: [src/services/worker-service.ts:1-24]()

---

## System Architecture & Natural Language to Code Mapping

The following diagram bridges natural language functional concepts to their concrete code entities within the `claude-mem` repository, illustrating how user actions and lifecycle hooks flow through the Worker Service, Storage Layer, and Agent subsystems.

Title: "System Concept to Code Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Hook[""Lifecycle Hook Integration""]
        NL_Worker[""Central Worker Orchestration""]
        NL_Storage[""Dual-Database Persistence""]
        NL_Agent[""AI Provider Abstraction""]
        NL_Search[""Semantic & Structured Search""]
    end
    
    subgraph "CodeEntitySpace"
        CE_Hook[""src/services/worker-service.ts<br/>(hook handlers & routing)""]
        CE_Worker[""src/services/worker/SessionManager.ts<br/>src/services/worker/DatabaseManager.ts""]
        CE_Storage[""src/services/sqlite/SessionStore.ts<br/>src/services/sync/ChromaSync.ts""]
        CE_Agent[""src/services/worker/ClaudeProvider.ts<br/>src/services/worker/GeminiProvider.ts""]
        CE_Search[""src/services/worker/SearchManager.ts""]
    end
    
    NL_Hook --> CE_Hook
    NL_Worker --> CE_Worker
    NL_Storage --> CE_Storage
    NL_Agent --> CE_Agent
    NL_Search --> CE_Search
```

Sources: [src/services/worker-service.ts:63-118](), [src/services/sqlite/SessionStore.ts:165-192](), [src/services/worker/SessionManager.ts:12-21]()

---

## Component Layer Map

The system is organized into several distinct architectural layers, communicating via local HTTP APIs, event emitters, and direct database handles.

Title: "Component Layer Interaction Architecture"
```mermaid
graph LR
    subgraph "HookLayer"
        H1[""SessionStart / PostToolUse Hooks""]
    end
    
    subgraph "WorkerService"
        W1[""WorkerService (worker-service.ts)""]
        W2[""SessionManager (SessionManager.ts)""]
    end
    
    subgraph "AgentLayer"
        A1[""ClaudeProvider""]
        A2[""GeminiProvider""]
        A3[""OpenRouterProvider""]
    end
    
    subgraph "StorageLayer"
        S1[""SessionStore (SQLite)""]
        S2[""ChromaSync (ChromaDB)""]
    end
    
    H1 --> W1
    W1 --> W2
    W2 --> A1
    W2 --> A2
    W2 --> A3
    W2 --> S1
    S1 --> S2
```

Sources: [src/services/worker-service.ts:7-24](), [src/services/sqlite/SessionStore.ts:165-192](), [src/services/worker/SessionManager.ts:12-21]()

---

## Core Subsystems & Child Pages

### 3.1 Lifecycle Hooks System
The lifecycle hooks system integrates directly with Claude Code and other supported IDE environments, capturing events such as session initialization, user prompt submissions, and tool executions. For details, see [Lifecycle Hooks System](#3.1).

Sources: [src/services/worker-service.ts:69-75]()

### 3.2 Worker Service
The Worker Service (`WorkerService`) acts as the central background orchestrator managing HTTP routes, process supervision, port allocation, and message queues via `SessionManager`. For details, see [Worker Service](#3.2).

Sources: [src/services/worker-service.ts:7-16](), [src/services/worker/SessionManager.ts:12-21]()

### 3.3 AI Agent System
The AI Agent System abstracts multiple LLM providers (`ClaudeProvider`, `GeminiProvider`, `OpenRouterProvider`) to extract structured observations and generate summaries with robust fallback and error classification. For details, see [AI Agent System](#3.3).

Sources: [src/services/worker/ClaudeProvider.ts:80-90](), [src/services/worker/GeminiProvider.ts:82-88]()

### 3.4 Database Layer
Claude-mem utilizes a dual-database architecture: SQLite (`SessionStore`) for reliable structured data storage, FTS5 full-text search, and migration management, alongside ChromaDB for semantic vector retrieval. For details, see [Database Layer](#3.4).

Sources: [src/services/sqlite/SessionStore.ts:165-192](), [src/services/worker/DatabaseManager.ts:77-85]()

### 3.5 Search and Timeline System
The Search and Timeline subsystem provides 3-layer search strategies (`SearchManager`) combining SQLite FTS and vector search, paired with chronological timeline generation. For details, see [Search and Timeline System](#3.5).

Sources: [src/services/worker/SearchManager.ts:80-95]()

### 3.6 MCP Server and Tools
Exposes Model Context Protocol tools for code exploration, including tree-sitter smart file reading (`smart-file-read`) and memory search capabilities. For details, see [MCP Server and Tools](#3.6).

Sources: [src/services/worker-service.ts:7-9]()

### 3.7 Context Generation
Compiles and injects context into active Claude sessions, formatting structured project guidance and generating `MEMORY.md` summaries. For details, see [Context Generation](#3.7).

Sources: [src/services/worker-service.ts:100-112]()

### 3.8 Web Viewer UI
A React-based web interface providing real-time observation feeds, search dashboards, and Server-Sent Events (SSE) updates. For details, see [Web Viewer UI](#3.8).

Sources: [src/services/worker/http/routes/ViewerRoutes.ts:1-15]()

### 3.9 Server Beta Runtime
A scalable, multi-tenant server architecture backed by Postgres, Redis/Valkey, and background job queues as an alternative to the legacy local worker service. For details, see [Server Beta Runtime](#3.9).

Sources: [src/services/worker-service.ts:59-73]()

### 3.10 Cloud Sync and Sync Hub
Facilitates cloud synchronization via the `CloudSync` outbox client and remote Cloudflare sync-hub worker infrastructure. For details, see [Cloud Sync and Sync Hub](#3.10).

Sources: [src/services/sync/SyncClient.ts:1-105](), [src/services/worker/http/routes/CloudSyncRoutes.ts:1-35]()

---

# Page: Lifecycle Hooks System

# Lifecycle Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/.mcp.json](plugin/.mcp.json)
- [plugin/hooks/codex-hooks.json](plugin/hooks/codex-hooks.json)
- [plugin/hooks/hooks.json](plugin/hooks/hooks.json)
- [scripts/build-hooks.js](scripts/build-hooks.js)
- [src/build/hook-shell-template.ts](src/build/hook-shell-template.ts)
- [src/cli/handlers/index.ts](src/cli/handlers/index.ts)
- [src/cli/hook-command.ts](src/cli/hook-command.ts)
- [src/cli/stdin-reader.ts](src/cli/stdin-reader.ts)
- [src/shared/hook-constants.ts](src/shared/hook-constants.ts)
- [tests/cli/stdin-reader.test.ts](tests/cli/stdin-reader.test.ts)
- [tests/fake-stdin.ts](tests/fake-stdin.ts)
- [tests/hook-command.test.ts](tests/hook-command.test.ts)
- [tests/infrastructure/plugin-distribution.test.ts](tests/infrastructure/plugin-distribution.test.ts)

</details>



The Lifecycle Hooks System serves as `claude-mem`'s primary integration mechanism with the Claude Code CLI and alternative AI runtimes. It defines a set of event-driven hooks that intercept session lifecycle events—such as startup, user prompt submission, tool executions, and session termination—enabling persistent memory injection, prompt tracking, tool observation capture, and automated session summarization [plugin/hooks/hooks.json:1-87](), [src/cli/hook-command.ts:110-132]().

As a parent architectural overview, this page outlines the high-level design, configuration schema, execution flow, and core mapping between user actions and code entities. For detailed technical implementations, refer to the child pages:
- [SessionStart Hook](#3.1.1) — Context injection and `MEMORY.md` generation
- [UserPromptSubmit Hook](#3.1.2) — Prompt tracking and session initialization
- [PostToolUse Hook](#3.1.3) — Tool observation capture, async queuing, and PreToolUse file-context
- [Summary and SessionEnd Hooks](#3.1.4) — Session summarization and cleanup

Sources: [plugin/hooks/hooks.json:1-87](), [src/cli/hook-command.ts:110-132]()

---

## Hook Configuration and Schema

Claude Code registers memory hooks via `plugin/hooks/hooks.json` (and its canonical generator counterpart in `src/build/hook-shell-template.ts`). Each hook entry specifies an event matcher, a target shell command running through `bun-runner.js`, and execution timeout constraints [plugin/hooks/hooks.json:1-87](), [scripts/build-hooks.js:98-150]().

```json
{
  "description": "Claude-mem memory system hooks",
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "shell": "bash",
            "command": "<shell-prelude> node \"$_P/scripts/bun-runner.js\" \"$_P/scripts/worker-service.cjs\" hook claude-code context",
            "timeout": 60
          }
        ]
      }
    ]
  }
}
```

The system relies on robust path resolution fallbacks to locate plugin scripts across host installations, cache directories, and marketplaces [src/build/hook-shell-template.ts:1-22](). Timeout handling is platform-aware, applying a `WINDOWS_MULTIPLIER` of `1.5` on Windows environments [src/shared/hook-constants.ts:1-21]().

Sources: [plugin/hooks/hooks.json:1-87](), [src/build/hook-shell-template.ts:1-22](), [src/shared/hook-constants.ts:1-21]()

---

## Architecture Mapping: Natural Language to Code Entities

To understand how user actions trigger system behavior, the following diagram bridges the **Natural Language Space** (what the user experiences or executes) to the **Code Entity Space** (specific JSON declarations and CLI handler modules).

**Hook Architecture Mapping:**

```mermaid
graph TB
    subgraph "Natural Language Space (User Actions)"
        Start["User starts session or clears context"]
        Prompt["User submits a chat prompt"]
        Tool["Claude executes a tool (Bash, Read, Edit)"]
        Stop["User stops session or exits CLI"]
    end
    
    subgraph "Code Entity Space (plugin/hooks/hooks.json)"
        H1["SessionStart Hook"]
        H2["UserPromptSubmit Hook"]
        H3["PostToolUse & PreToolUse Hooks"]
        H4["Stop & SessionEnd Hooks"]
    end

    subgraph "Worker Service (src/cli/handlers/index.ts)"
        W1["contextHandler / sessionInitHandler"]
        W2["userMessageHandler"]
        W3["observationHandler / fileContextHandler"]
        W4["summarizeHandler / sessionEndHandler"]
    end
    
    Start --> H1 --> W1
    Prompt --> H2 --> W2
    Tool --> H3 --> W3
    Stop --> H4 --> W4
```

**Sources:** [plugin/hooks/hooks.json:1-87](), [src/cli/handlers/index.ts:1-33]()

---

## Execution Flow and Pipeline

All hooks adhere to a strict three-stage execution pipeline designed to guarantee fast returns and prevent blocking the interactive CLI shell:

1. **Pre-flight & Path Resolution**: The shell wrapper resolves the active plugin installation path (`$_P`), validates required dependencies, and sets up environment variables [src/build/hook-shell-template.ts:1-22](), [plugin/hooks/hooks.json:11-31]().
2. **Worker Delegation**: The CLI harness invokes `bun-runner.js` to execute `worker-service.cjs` with the appropriate hook command [scripts/build-hooks.js:98-150](). If the worker daemon is unreachable, transient failures fail open gracefully or record connection retry limits [src/cli/hook-command.ts:110-157]().
3. **Handler Execution & Fast Return**: The worker dispatches input to the corresponding `EventHandler` (e.g., `contextHandler`, `observationHandler`) and responds with standardized JSON payloads (`HookResult`) [src/cli/hook-command.ts:92-108](), [src/cli/handlers/index.ts:24-33]().

**Hook Execution Flow Sequence:**

```mermaid
sequenceDiagram
    participant CLI as "Claude Code CLI"
    participant Hook as "hooks.json Shell Script"
    participant Runner as "bun-runner.js"
    participant Worker as "worker-service.cjs"
    participant Handler as "EventHandler (e.g. observationHandler)"
    
    Note over CLI,Handler: Stage 1: Pre-flight & Path Resolution
    CLI->>Hook: Fire hook event (stdin JSON)
    Hook->>Hook: Resolve plugin root & PATH
    
    Note over CLI,Handler: Stage 2: Worker Delegation
    Hook->>Runner: node bun-runner.js worker-service.cjs hook ...
    Runner->>Worker: POST / RPC to Worker Service
    
    Note over CLI,Handler: Stage 3: Handler Execution & Fast Return
    Worker->>Handler: execute(input)
    Handler-->>Worker: HookResult {continue: true, suppressOutput: true}
    Worker-->>CLI: Stdout JSON Model Context
```

**Sources:** [plugin/hooks/hooks.json:1-87](), [src/cli/hook-command.ts:92-108](), [src/cli/handlers/index.ts:24-33]()

---

## Sub-Topics and Child Pages

### SessionStart Hook
The `SessionStart` hook executes during session startup, resumption, clearing, or compaction (`startup|resume|clear|compact`) [plugin/hooks/hooks.json:17-35](). It ensures the background worker daemon is active and generates or injects compiled context (`MEMORY.md`) into the model's initialization window. For full details, see [SessionStart Hook](#3.1.1).

### UserPromptSubmit Hook
The `UserPromptSubmit` hook triggers whenever the user submits a prompt in the CLI [plugin/hooks/hooks.json:36-47](). It tracks prompt text, associates it with the active session, and initializes structured session records within the worker database. For full details, see [UserPromptSubmit Hook](#3.1.2).

### PostToolUse and PreToolUse Hooks
The `PostToolUse` hook captures tool execution observations (such as bash outputs, file edits, and search results) and queues them for asynchronous AI extraction [plugin/hooks/hooks.json:48-60](). The companion `PreToolUse` hook provides targeted file context to the session [plugin/hooks/hooks.json:61-73](). For full details, see [PostToolUse Hook](#3.1.3).

### Summary and SessionEnd Hooks
The `Stop` and `SessionEnd` hooks handle session wind-down [plugin/hooks/hooks.json:74-87](). `Stop` triggers automated AI summarization of the session narrative, while `SessionEnd` handles final resource cleanup and state persistence. For full details, see [Summary and SessionEnd Hooks](#3.1.4).

Sources: [plugin/hooks/hooks.json:17-87]()

---

# Page: SessionStart Hook

# SessionStart Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/claude-md-commands.ts](src/cli/claude-md-commands.ts)
- [src/cli/handlers/context.ts](src/cli/handlers/context.ts)
- [src/cli/handlers/observation.ts](src/cli/handlers/observation.ts)
- [src/cli/handlers/session-init.ts](src/cli/handlers/session-init.ts)
- [src/cli/handlers/summarize.ts](src/cli/handlers/summarize.ts)
- [src/cli/handlers/user-message.ts](src/cli/handlers/user-message.ts)
- [src/utils/claude-md-utils.ts](src/utils/claude-md-utils.ts)
- [src/utils/project-filter.ts](src/utils/project-filter.ts)
- [tests/utils/claude-md-utils.test.ts](tests/utils/claude-md-utils.test.ts)
- [tests/utils/project-filter.test.ts](tests/utils/project-filter.test.ts)

</details>



## Purpose and Scope

The `SessionStart` hook serves as the primary entry point for context injection, environment preparation, and historical memory synchronization when a new AI agent session starts. It evaluates project tracking constraints, communicates with the worker service to assemble project timelines, injects diagnostic warnings (such as stale OAuth tokens or trial expiration alerts), and manages the generation of contextual files (`MEMORY.md` or `CLAUDE.md`) using strict BMP-safe formatting.

Sources: `[src/cli/handlers/context.ts:28-115]()`, `[src/utils/claude-md-utils.ts:77-102]()`

---

## Hook Registration and Invocation

The lifecycle hook is registered via plugin configuration and triggered under startup, clear, and compact events. 

### Execution Flow

When triggered, the CLI invokes `contextHandler.execute()`, which follows these procedural steps:
1. **Exclusion Check**: Evaluates `shouldTrackProject(cwd)` to determine if the current working directory is excluded from memory tracking [src/cli/handlers/context.ts:36-41]().
2. **Context Request**: Determines project roots and constructs an HTTP `GET` request path (`/api/context/inject`) targeting the local worker service [src/cli/handlers/context.ts:43-61]().
3. **Fallback & Recovery**: Executes the request using `executeWithWorkerFallback()`. If the worker is unreachable, it returns an empty result gracefully [src/cli/handlers/context.ts:74-77]().
4. **Administrative Overlays**: Inspects environment markers for stale OAuth tokens (`readStaleMarker()`) and trial-expiry conditions, prepending warning hints to the context payload [src/cli/handlers/context.ts:92-115]().

Sources: `[src/cli/handlers/context.ts:28-115]()`, `[src/shared/worker-utils.ts:9-12]()`

---

## Context Injection Data Flow

```mermaid
graph TD
    A["ClaudeCodeTrigger"] --> B["contextHandler.execute"]
    B --> C{"shouldTrackProject(cwd)"}
    C -- "False" --> D["ReturnEmptyContext"]
    C -- "True" --> E["getWorkerPort()"]
    E --> F["executeWithWorkerFallback /api/context/inject"]
    F --> G["ReadStaleMarker & ProTrialStatus"]
    G --> H["AssembleAdditionalContext"]
    H --> I["InjectIntoSessionStdout"]
```
Sources: `[src/cli/handlers/context.ts:28-143]()`, `[src/shared/should-track-project.ts:1-20]()`

---

## Bridging Natural Language Space to Code Entity Space

The following architecture diagram illustrates how natural language agent prompts and historical timelines are translated into concrete system calls across the CLI handlers and worker service routes.

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["AgentSessionPrompt"]
        NL2["HistoricalMemoryTimeline"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        H1["contextHandler\nsrc/cli/handlers/context.ts"]
        H2["executeWithWorkerFallback\nsrc/shared/worker-utils.ts"]
        H3["DataRoutes\nsrc/services/worker/http/routes/DataRoutes.ts"]
        H4["writeClaudeMdToFolder\nsrc/utils/claude-md-utils.ts"]
    end

    NL1 --> H1
    NL2 --> H1
    H1 --> H2
    H2 --> H3
    H3 --> H4
    H4 --> NL2
```
Sources: `[src/cli/handlers/context.ts:28-123]`, `[src/utils/claude-md-utils.ts:77-194]`, `[src/shared/worker-utils.ts:9-12]`

---

## MEMORY.md and CLAUDE.md File Generation

The context pipeline persists synthesized timelines into local documentation files so agents can read workspace history natively. This is coordinated by utility functions in `src/utils/claude-md-utils.ts`.

### Key Functions and File Operations

| Function Name | Location | Responsibility |
|---|---|---|
| `getTargetFilename()` | `[src/utils/claude-md-utils.ts:18-21]()` | Selects between `CLAUDE.md` and `CLAUDE.local.md` based on settings. |
| `replaceTaggedContent()` | `[src/utils/claude-md-utils.ts:57-75]()` | Inserts or updates content inside `<claude-mem-context>` boundary tags. |
| `writeClaudeMdToFolder()` | `[src/utils/claude-md-utils.ts:77-102]()` | Safely writes content using temp files (`.tmp`), renaming atomically and applying `toBmpSafe()` to prevent surrogate-pair corruption. |
| `formatTimelineForClaudeMd()` | `[src/utils/claude-md-utils.ts:113-194]()` | Parses observation strings into structured Markdown tables grouped by date. |

Sources: `[src/utils/claude-md-utils.ts:1-194]()`, `[tests/utils/claude-md-utils.test.ts:74-176]()`

---

## Component Integration Mapping

```mermaid
flowchart TD
    subgraph CLIHandlers["CLI Handlers"]
        CH["contextHandler\nsrc/cli/handlers/context.ts"]
        UH["userMessageHandler\nsrc/cli/handlers/user-message.ts"]
    end

    subgraph Utils["Utility Layer"]
        CM["claude-md-utils.ts\nsrc/utils/claude-md-utils.ts"]
        PF["project-filter.ts\nsrc/utils/project-filter.ts"]
    end

    subgraph Worker["Worker Service"]
        DR["DataRoutes\nsrc/services/worker/http/routes/DataRoutes.ts"]
    end

    CH --> PF
    CH --> DR
    UH --> CH
    DR --> CM
```
Sources: `[src/cli/handlers/context.ts:28-41]`, `[src/cli/handlers/user-message.ts:13-46]`, `[src/utils/claude-md-utils.ts:77-102]`, `[src/utils/project-filter.ts:35-53]`

---

# Page: UserPromptSubmit Hook

# UserPromptSubmit Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/handlers/context.ts](src/cli/handlers/context.ts)
- [src/cli/handlers/observation.ts](src/cli/handlers/observation.ts)
- [src/cli/handlers/session-init.ts](src/cli/handlers/session-init.ts)
- [src/cli/handlers/summarize.ts](src/cli/handlers/summarize.ts)
- [src/cli/handlers/user-message.ts](src/cli/handlers/user-message.ts)
- [tests/sqlite/session-store-prompts.test.ts](tests/sqlite/session-store-prompts.test.ts)
- [tests/worker/session-manager-null-prompt.test.ts](tests/worker/session-manager-null-prompt.test.ts)

</details>



The **UserPromptSubmit** hook captures user prompts submitted during an AI coding session to initialize memory tracking, start the background observation agent, and perform semantic context injection. This hook executes synchronously after a user submits a prompt but before the AI begins processing it, ensuring the system maintains a complete timeline of user intent.

In the Claude Code environment, this is registered as the `UserPromptSubmit` hook which executes the `session-init` command via `worker-service.cjs` [plugin/hooks/hooks.json:36-47]().

---

## Hook Lifecycle and Session Initialization

The UserPromptSubmit hook serves as the primary trigger for session lifecycle management. It transforms a raw user prompt into a tracked database entity and signals the `WorkerService` to ensure the message processing generator is active.

**Code Entity Bridge: Lifecycle Flow**
```mermaid
sequenceDiagram
    participant User as "User"
    participant IDE as "Claude Code"
    participant Hook as "session-init.ts (sessionInitHandler)"
    participant Worker as "worker-service.cjs (:37777)"
    participant Utils as "worker-utils.ts (executeWithWorkerFallback)"
    participant DB as "SessionStore.ts (SQLite)"
    
    User->>IDE: "Submit prompt"
    IDE->>Hook: "UserPromptSubmit"
    Hook->>Utils: "executeWithWorkerFallback('/api/sessions/init')"
    Utils->>Worker: "POST /api/sessions/init"
    Note over Worker: "handleSessionInit (SessionRoutes.ts)"
    Worker->>DB: "Upsert sdk_sessions & user_prompts"
    DB-->>Worker: "sessionDbId, promptNumber"
    Worker-->>Hook: "sessionDbId, promptNumber"
    Hook-->>IDE: "Continue with hookSpecificOutput (Context)"
```
Sources: [src/cli/handlers/session-init.ts:54-138](), [plugin/hooks/hooks.json:36-47](), [src/shared/worker-utils.ts:40-65]()

---

## Implementation Details: session-init.ts

The `sessionInitHandler` performs several critical tasks before allowing the user's prompt to reach the primary AI:

1. **Project Context:** It resolves the primary project name using `getProjectContext()` based on the current working directory [src/cli/handlers/session-init.ts:78]().
2. **Platform Normalization:** It normalizes the source platform (e.g., `claude-code`) using `normalizePlatformSource()` [src/cli/handlers/session-init.ts:79]().
3. **Internal Payload Filtering:** It checks for internal protocol payloads using `isInternalProtocolPayload()` to avoid tracking system-level messages (like context injection markers) as user prompts [src/cli/handlers/session-init.ts:69-74]().
4. **Runtime Selection:** It determines whether to use the local `WorkerService` or the `Server` runtime via `resolveRuntimeContext()` [src/cli/handlers/session-init.ts:84]().
5. **Session/Prompt Registration:** It calls `/api/sessions/init` via `executeWithWorkerFallback` to persist the prompt and obtain a `sessionDbId` and `promptNumber` [src/cli/handlers/session-init.ts:113-122]().
6. **Semantic Injection:** If `CLAUDE_MEM_SEMANTIC_INJECT` is enabled, it queries the vector database via `/api/context/semantic` to find relevant past observations and injects them as `additionalContext` [src/cli/handlers/session-init.ts:149-160]().

### Image-Only Prompts
If a user submits an image without text, the hook identifies the empty or whitespace-only prompt and uses a `[media prompt]` placeholder to ensure the session and prompt number are still tracked correctly in the database [src/cli/handlers/session-init.ts:76]().

Sources: [src/cli/handlers/session-init.ts:54-173](), [src/utils/project-name.ts:1-15](), [src/utils/tag-stripping.ts:25-35]()

---

## Session Duality and Identification

The system distinguishes between the user's IDE session and the database tracking session to maintain alignment across restarts.

| Entity | ID Source | Usage |
| :--- | :--- | :--- |
| **Content Session ID** | `sessionId` (from IDE) | External reference from the IDE/transcript [src/cli/handlers/session-init.ts:56]() |
| **Session DB ID** | `sessionDbId` (SQLite) | Internal primary key in the `sdk_sessions` table [src/cli/handlers/session-init.ts:133]() |
| **Prompt Number** | `promptNumber` | Sequential index of the user prompt within a specific session [src/cli/handlers/session-init.ts:134]() |

### Server Runtime
When the `server` runtime is active, the hook uses `runtime.client.startSession` to idempotently initialize the session in the remote backend [src/cli/handlers/session-init.ts:87-93](). The server-side session initialization is idempotent on `(projectId, externalSessionId)` [src/cli/handlers/summarize.ts:23-31]().

Sources: [src/cli/handlers/session-init.ts:84-109](), [src/cli/handlers/summarize.ts:17-51]()

---

## Semantic Context Injection

Beyond tracking, the `UserPromptSubmit` hook performs **Progressive Disclosure** by injecting relevant memories directly into the user's prompt via `hookSpecificOutput`.

**Code Entity Bridge: Semantic Data Flow**
```mermaid
graph TD
    Prompt["UserPrompt (rawPrompt)"]
    Hook["session-init.ts (sessionInitHandler)"]
    Worker["WorkerService (:37777)"]
    SemanticRoute["/api/context/semantic"]
    Chroma["ChromaSync.ts (Vector Storage)"]
    SQLite["SessionStore.ts (SQLite)"]
    
    Prompt --> Hook
    Hook -->|"POST /api/context/semantic"| Worker
    Worker --> SemanticRoute
    SemanticRoute -->|"callTool('chroma_query')"| Chroma
    Chroma -->|"Observation IDs"| SQLite
    SQLite -->|"Formatted Context"| Hook
    Hook -->|"hookSpecificOutput.additionalContext"| IDE["Claude Code"]
```
Sources: [src/cli/handlers/session-init.ts:149-160](), [src/services/sync/ChromaSync.ts:113-136]()

### Injection Configuration
The behavior is governed by settings loaded via `loadFromFileOnce()` [src/cli/handlers/session-init.ts:80]():
- `CLAUDE_MEM_SEMANTIC_INJECT`: Toggle semantic injection (default: true) [src/cli/handlers/session-init.ts:81-82]().
- `CLAUDE_MEM_SEMANTIC_INJECT_LIMIT`: Max observations to retrieve (default: 5) [src/cli/handlers/session-init.ts:150]().

Sources: [src/cli/handlers/session-init.ts:80-83](), [src/cli/handlers/session-init.ts:149-160]()

---

## Error Handling and Resilience

The hook is designed to be "fail-open." If the worker is unreachable or an error occurs during session initialization, the hook returns `HOOK_EXIT_CODES.SUCCESS` (0) to ensure the user's coding session is not blocked [src/cli/handlers/session-init.ts:125-126]().

### Resilience Mechanisms
- **Worker Fallback:** The `executeWithWorkerFallback` utility handles cases where the worker is not running by returning a fallback state rather than throwing [src/shared/worker-utils.ts:40-65]().
- **IO Discipline:** Handlers are "pure" and do not write to stdout/stderr directly, using `HookResult` to communicate with the IDE [src/cli/handlers/session-init.ts:1-4]().
- **Timeout Management:** The shell command in `hooks.json` includes a 60-second timeout to prevent hanging the IDE [plugin/hooks/hooks.json:43]().
- **Platform Specifics:** Windows-specific path handling and timeout multipliers are applied during process execution [src/services/infrastructure/ProcessManager.ts:180-183]().

Sources: [src/cli/handlers/session-init.ts:124-131](), [src/shared/worker-utils.ts:40-65](), [plugin/hooks/hooks.json:36-47](), [src/services/infrastructure/ProcessManager.ts:180-183]()

---

# Page: PostToolUse Hook

# PostToolUse Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/handlers/context.ts](src/cli/handlers/context.ts)
- [src/cli/handlers/file-context-dedupe.ts](src/cli/handlers/file-context-dedupe.ts)
- [src/cli/handlers/file-context.ts](src/cli/handlers/file-context.ts)
- [src/cli/handlers/observation.ts](src/cli/handlers/observation.ts)
- [src/cli/handlers/session-init.ts](src/cli/handlers/session-init.ts)
- [src/cli/handlers/summarize.ts](src/cli/handlers/summarize.ts)
- [src/cli/handlers/user-message.ts](src/cli/handlers/user-message.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/services/sqlite/observations/get.ts](src/services/sqlite/observations/get.ts)
- [src/services/worker/http/routes/DataRoutes.ts](src/services/worker/http/routes/DataRoutes.ts)
- [tests/hooks/file-context.test.ts](tests/hooks/file-context.test.ts)

</details>



The `PostToolUse` Hook captures tool usage events during AI sessions and enqueues them for asynchronous processing into structured observations. Additionally, the related `PreToolUse` file-context handler intercepts file read operations to inject historical observation timelines into the model's context window.

Sources: [src/cli/handlers/observation.ts:42-106](), [src/cli/handlers/file-context.ts:140-190]()

---

## Purpose and Scope

The `PostToolUse` and `PreToolUse` hooks manage the tool-driven data lifecycle for `claude-mem`:
1. **`PostToolUse` (Observation Capture)**: Records tool names, parameters, and responses after each tool invocation, dispatching them asynchronously to avoid blocking execution [src/cli/handlers/observation.ts:43-57]().
2. **`PreToolUse` (File Context Injection)**: Intercepts `Read` or file-access tool calls, retrieving prior observations associated with those files to provide historical context [src/cli/handlers/file-context.ts:141-160]().
3. **Deduplication Gate**: Uses an SQLite-backed gate to prevent redundant file-context injections for unchanged files within the same session [src/cli/handlers/file-context-dedupe.ts:1-58]().

Sources: [src/cli/handlers/observation.ts:42-106](), [src/cli/handlers/file-context.ts:140-190](), [src/cli/handlers/file-context-dedupe.ts:1-58]()

---

## Hook Invocation and Routing Flow

When an agent executes a tool, the platform runner invokes the corresponding CLI handler (`observationHandler` for `PostToolUse` or `fileContextHandler` for `PreToolUse`). 

```mermaid
sequenceDiagram
    participant IDE as "Claude Code / Cursor"
    participant BR as "bun-runner.js"
    participant HC as "hookCommand<br/>src/cli/hook-command.ts"
    participant OF as "observationHandler<br/>src/cli/handlers/observation.ts"
    participant FF as "fileContextHandler<br/>src/cli/handlers/file-context.ts"
    participant WU as "worker-utils.ts<br/>src/shared/worker-utils.ts"
    participant WS as "Worker Service<br/>(Port 37777)"
    
    IDE->>BR: "Executes hook command"
    BR->>HC: "Spawns hook process"
    HC->>OF: "PostToolUse: execute(NormalizedHookInput)"
    HC->>FF: "PreToolUse: execute(NormalizedHookInput)"
    
    rect rgb(240, 240, 240)
        note right of OF: "PostToolUse Flow"
        OF->>WU: "executeWithWorkerFallback('/api/sessions/observations')"
        WU->>WS: "POST tool metadata"
        WS-->>WU: "200 OK"
    end

    rect rgb(230, 230, 230)
        note right of FF: "PreToolUse File-Context Flow"
        FF->>WU: "executeWithWorkerFallback('/api/observations/by-file')"
        WU->>WS: "GET observations by file"
        WS-->>WU: "ObservationRecord[]"
        FF->>FF: "claimFileContextInjection()"
    end

    OF-->>HC: "HookResult"
    FF-->>HC: "HookResult with additionalContext"
    HC-->>IDE: "Exit 0 / JSON Payload"
```

Sources: [src/cli/handlers/observation.ts:42-106](), [src/cli/handlers/file-context.ts:140-190](), [src/shared/worker-utils.ts:1-20]()

---

## PostToolUse: Observation Extraction and Queueing

The `observationHandler` checks whether project tracking is enabled via `shouldTrackProject(cwd)` [src/cli/handlers/observation.ts:59-62](). If tracked, it handles runtime resolution (supporting both legacy local worker and `server` client modes) [src/cli/handlers/observation.ts:64-105]() before forwarding payloads to `dispatchToWorker()` [src/cli/handlers/observation.ts:14-40]().

1. **Payload Construction**: Bundles `sessionId`, `toolName`, `toolInput`, `toolResponse`, `cwd`, `agentId`, `agentType`, and `toolUseId` [src/cli/handlers/observation.ts:21-31]().
2. **Worker Dispatch**: Sends a `POST` request to `/api/sessions/observations` [src/cli/handlers/observation.ts:19]() or records an event via `/v1/events` if running in server mode [src/cli/handlers/observation.ts:69-86]().
3. **Fail-Soft Behavior**: If the worker is unreachable, `isWorkerFallback()` captures the failure and returns a successful empty `HookResult`, ensuring the IDE is never blocked by memory worker downtime [src/cli/handlers/observation.ts:34-36]().

Sources: [src/cli/handlers/observation.ts:14-106](), [src/shared/should-track-project.ts:1-20]()

---

## PreToolUse: File-Context and Deduplication

The `fileContextHandler` intercepts file reads (e.g., `Read` tool calls) to inject relevant historical observation timelines [src/cli/handlers/file-context.ts:140-160]().

### File Timeline Resolution
1. **Candidate Path Extraction**: Extracts `filePaths` or `file_path` from `toolInput` up to `MAX_FILE_CONTEXT_PATHS` (10) [src/cli/handlers/file-context.ts:151-156]().
2. **Exclusion Checking**: Skips projects excluded via `shouldTrackProject(input.cwd)` or subagent contexts (`input.agentId`) [src/cli/handlers/file-context.ts:142-149](), [src/cli/handlers/file-context.ts:162-165]().
3. **Observation Querying**: Queries SQLite for observations mentioning the file path using `getObservationsByFilePath()` [src/services/sqlite/observations/get.ts:7-64]().

### SQLite Deduplication Gate
To prevent spamming the model with duplicate timelines during repeated reads of the same file, `claimFileContextInjection()` enforces an SQLite-backed persistence gate [src/cli/handlers/file-context-dedupe.ts:140-159]().

```mermaid
graph TD
    subgraph "CLI Space"
        FCH["fileContextHandler<br/>src/cli/handlers/file-context.ts"]
        CFD["claimFileContextInjection<br/>src/cli/handlers/file-context-dedupe.ts"]
    end

    subgraph "Storage Space"
        DB[("SQLite: claude-mem.db<br/>file_context_injections")]
    end

    FCH -->|Check candidate paths| CFD
    CFD -->|INSERT / ON CONFLICT UPDATE RETURNING| DB
    DB -- "Claim Granted (True)" --> FCH
    DB -- "Claim Blocked (False)" --> FCH
    FCH -->|Inject Timeline| MODEL["Model Context Window"]
```

Sources: [src/cli/handlers/file-context.ts:140-190](), [src/cli/handlers/file-context-dedupe.ts:1-159](), [src/services/sqlite/observations/get.ts:7-64]()

---

## Data Flow: From CLI Hook to Worker Storage

The following diagram illustrates how observation and file-context events bridge CLI execution space with the worker and storage layers.

```mermaid
graph TD
    subgraph "CLI Hook Space"
        OH["observationHandler<br/>src/cli/handlers/observation.ts"]
        FH["fileContextHandler<br/>src/cli/handlers/file-context.ts"]
    end

    subgraph "Worker HTTP API"
        SR["SessionRoutes<br/>POST /api/sessions/observations"]
        CR["ContextRoutes<br/>GET /api/observations/by-file"]
    end

    subgraph "Manager & Database Space"
        SM["SessionManager<br/>queueObservation()"]
        DB[(SQLite DB<br/>observations / pending_messages)]
        GATE[(SQLite DB<br/>file_context_injections)]
    end

    OH -->|POST payload| SR
    SR -->|Queue message| SM
    SM -->|Persist batch| DB

    FH -->|Fetch timeline| CR
    CR -->|Query matches| DB
    FH -->|Deduplicate gate| GATE
```

Sources: [src/cli/handlers/observation.ts:14-106](), [src/cli/handlers/file-context.ts:140-190](), [src/services/worker/SessionManager.ts:13-181]()

---

## Summary of Exit Codes and Error Handling

Both hooks adhere to strict non-blocking guarantees:
- **Exit Code `0`**: Always returned on success or when falling back due to worker unreachability [src/cli/handlers/observation.ts:34-36]().
- **Fail-Open Gate**: If the SQLite file-context gate database is locked or unavailable, `openGateDb()` fails open, allowing the injection to proceed rather than breaking user tool execution [src/cli/handlers/file-context-dedupe.ts:106-115]().

Sources: [src/cli/handlers/observation.ts:34-36](), [src/cli/handlers/file-context-dedupe.ts:90-120]()

---

# Page: Summary and SessionEnd Hooks

# Summary and SessionEnd Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/handlers/context.ts](src/cli/handlers/context.ts)
- [src/cli/handlers/observation.ts](src/cli/handlers/observation.ts)
- [src/cli/handlers/session-init.ts](src/cli/handlers/session-init.ts)
- [src/cli/handlers/summarize.ts](src/cli/handlers/summarize.ts)
- [src/cli/handlers/user-message.ts](src/cli/handlers/user-message.ts)
- [src/services/integrations/TelegramWrapupNotifier.ts](src/services/integrations/TelegramWrapupNotifier.ts)
- [src/services/worker/events/SessionEventBroadcaster.ts](src/services/worker/events/SessionEventBroadcaster.ts)
- [src/services/worker/session/SessionCompletionHandler.ts](src/services/worker/session/SessionCompletionHandler.ts)
- [tests/integrations/telegram-wrapup-notifier.test.ts](tests/integrations/telegram-wrapup-notifier.test.ts)
- [tests/services/sqlite/session-store-mark-completed.test.ts](tests/services/sqlite/session-store-mark-completed.test.ts)
- [tests/worker/agents/response-processor-wrapup.test.ts](tests/worker/agents/response-processor-wrapup.test.ts)
- [tests/worker/http/session-end-route.test.ts](tests/worker/http/session-end-route.test.ts)
- [tests/worker/session-manager-wrapup.test.ts](tests/worker/session-manager-wrapup.test.ts)

</details>



This page documents the session summarization, resource cleanup, and optional notification delivery executed at the end of a session turn via the Stop (Summary) and SessionEnd hooks.

---

## Overview

When an AI agent session concludes, the system captures the final state, summarizes the conversation, finalizes the database state, and optionally dispatches session wrap-up metrics. This is orchestrated through lifecycle hook handlers (`summarizeHandler` and SessionEnd routes) interfacing with either the Worker Service or the Server runtime.

| Hook Component | Execution Timing | Purpose | Timeout |
|:---|:---|:---|:---|
| **Stop Hook** | Post-turn completion | Primary engine for session summarization and turn finalization. | 120s [plugin/hooks/hooks.json:56]() |
| **SessionEnd Route** | Session teardown / clear | Triggers cleanup, session completion, and optional Telegram wrap-up delivery. | N/A (HTTP endpoint) [src/services/worker/http/routes/SessionRoutes.ts:15-21]() |

**Sources:** [src/cli/handlers/summarize.ts:54-55](), [src/services/worker/http/routes/SessionRoutes.ts:15-21]()

---

## Summarize Handler (Stop Hook)

The `summarizeHandler` defined in `src/cli/handlers/summarize.ts` processes the end of an interactive turn.

### 1. Extraction and Sanitization
*   **Assistant Message Resolution:** If `input.lastAssistantMessage` is supplied, it is used directly; otherwise, the handler extracts the last turn from the transcript path using `extractLastAssistantTurn` and retrieves the model via `extractLastAssistantModel` [src/cli/handlers/summarize.ts:88-106]().
*   **Tag Stripping:** All extracted dialogue is passed through `stripMemoryTags` to strip internal XML control markers prior to summary queuing [src/cli/handlers/summarize.ts:89](), [src/cli/handlers/summarize.ts:100]().
*   **Guard Rails:** Sub-agent contexts (`input.agentId`) and un-tracked projects (`shouldTrackProject`) bypass summarization [src/cli/handlers/summarize.ts:56-58](), [src/cli/handlers/summarize.ts:67-74]().

### 2. Runtime Dispatch
The handler resolves the active execution context via `resolveRuntimeContext` [src/cli/handlers/summarize.ts:127]():
*   **Server Runtime:** Calls `runtime.client.startSession` (idempotent), logs the final `assistant_message` event via `runtime.client.recordEvent`, and closes the session via `runtime.client.endSession` [src/cli/handlers/summarize.ts:27-49]().
*   **Worker Runtime:** Dispatches a `POST` request to `/api/sessions/summarize` containing `contentSessionId`, `last_assistant_message`, `platformSource`, `observedModel`, and `observedBilling` [src/cli/handlers/summarize.ts:150-160]().

**Sources:** [src/cli/handlers/summarize.ts:18-52](), [src/cli/handlers/summarize.ts:54-160]()

---

## SessionEnd and Wrap-up Delivery

Session teardown messages received by the worker route (`/api/sessions/session-end`) trigger cleanup and optional Telegram wrap-ups through `SessionManager` and `TelegramWrapupNotifier`.

*   **Session State Lookup:** The worker maps the external `contentSessionId` and `platformSource` to an internal `sessionDbId` using `SessionStore.findSessionDbIdByContentSessionId` [tests/worker/http/session-end-route.test.ts:112-120]().
*   **Wrap-up Queuing:** `SessionManager.requestSessionWrapup` marks the session and arms a grace timer (`SESSION_END_WRAPUP_GRACE_MS`) to allow pending generations to settle before dispatching [tests/worker/session-manager-wrapup.test.ts:134-145]().
*   **Formatting and Transport:** `deliverSessionWrapup` fetches the latest stored summary, formats it using the active provider model (`TelegramWrapupFormatter`), escapes output via `formatWrapupMessage`, and sends the message to the configured chat route [src/services/integrations/TelegramWrapupNotifier.ts:153-186](), [src/services/integrations/TelegramWrapupNotifier.ts:188-207](), [tests/worker/http/session-end-route.test.ts:61-84]().

**Sources:** [src/services/integrations/TelegramWrapupNotifier.ts:153-207](), [tests/worker/http/session-end-route.test.ts:61-138](), [tests/worker/session-manager-wrapup.test.ts:134-176]()

---

## Session Finalization and Cleanup

The `SessionCompletionHandler` in `src/services/worker/session/SessionCompletionHandler.ts` manages database and in-memory cleanup when a session terminates.

1.  **Duplicate Guard:** Validates that the session exists in `SessionStore` and is not already marked as `completed` [src/services/worker/session/SessionCompletionHandler.ts:17-25]().
2.  **Database Persistence:** Updates the SQLite session status to `completed` via `SessionStore.markSessionCompleted` [src/services/worker/session/SessionCompletionHandler.ts:27]().
3.  **Event Broadcasting:** Triggers `SessionEventBroadcaster.broadcastSessionCompleted` to notify connected UI clients via Server-Sent Events (SSE) [src/services/worker/session/SessionCompletionHandler.ts:33]().

**Sources:** [src/services/worker/session/SessionCompletionHandler.ts:7-37]()

---

## Data Flow and Architecture

The following diagrams bridge the natural language output space (AI turn completion) to the code entity execution space.

### Summary and SessionEnd Execution Flow

```mermaid
sequenceDiagram
    participant NL as "NaturalLanguageSpace (Claude Code Turn)"
    participant H as "summarizeHandler (src/cli/handlers/summarize.ts)"
    participant W as "WorkerService / HTTP API (/api/sessions/summarize)"
    participant SM as "SessionManager (src/services/worker/SessionManager.ts)"
    participant SCH as "SessionCompletionHandler (src/services/worker/session/SessionCompletionSessionCompletionHandler.ts)"
    participant DB as "SessionStore (src/services/sqlite/SessionStore.ts)"

    NL->>H: "Stop hook execution (transcriptPath, lastAssistantMessage)"
    H->>H: "extractLastAssistantTurn() & stripMemoryTags()"
    H->>W: "POST /api/sessions/summarize"
    W->>SM: "queueSummarize(contentSessionId)"
    SM->>SCH: "finalizeSession(sessionDbId)"
    SCH->>DB: "markSessionCompleted(sessionDbId)"
    SCH->>W: "broadcastSessionCompleted(sessionDbId)"
    W-->>H: "JSON Response { status: 'queued' }"
    H-->>NL: "HookResult { continue: true, suppressOutput: true }"
```

**Sources:** [src/cli/handlers/summarize.ts:54-160](), [src/services/worker/session/SessionCompletionHandler.ts:7-37]()

### Component Hierarchy and Teardown Pipeline

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        S1["User Prompt / Assistant Turn"]
        S2["Session Close / Clear Event"]
    end

    subgraph "CodeEntitySpace — Hook Handlers"
        H1["summarizeHandler [src/cli/handlers/summarize.ts]"]
        H2["SessionRoutes [src/services/worker/http/routes/SessionRoutes.ts]"]
    end

    subgraph "CodeEntitySpace — Orchestration & Delivery"
        SM["SessionManager [src/services/worker/SessionManager.ts]"]
        TW["deliverSessionWrapup [src/services/integrations/TelegramWrapupNotifier.ts]"]
        SCH["SessionCompletionHandler [src/services/worker/session/SessionCompletionHandler.ts]"]
    end

    subgraph "CodeEntitySpace — Persistence & Events"
        DB["SessionStore [src/services/sqlite/SessionStore.ts]"]
        EB["SessionEventBroadcaster [src/services/worker/events/SessionEventBroadcaster.ts]"]
    end

    S1 --> H1
    S2 --> H2
    H1 --> SM
    H2 --> SM
    SM --> SCH
    SM --> TW
    SCH --> DB
    SCH --> EB
```

**Sources:** [src/cli/handlers/summarize.ts:54-160](), [src/services/worker/http/routes/SessionRoutes.ts:1-58](), [src/services/worker/SessionManager.ts:1-123](), [src/services/integrations/TelegramWrapupNotifier.ts:188-284](), [src/services/worker/session/SessionCompletionHandler.ts:7-37]()

---

# Page: Worker Service

# Worker Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/runtime/ServerService.ts](src/server/runtime/ServerService.ts)
- [src/services/infrastructure/ProcessManager.ts](src/services/infrastructure/ProcessManager.ts)
- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-shutdown.ts](src/services/worker-shutdown.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)
- [src/shared/worker-utils.ts](src/shared/worker-utils.ts)
- [tests/infrastructure/process-manager.test.ts](tests/infrastructure/process-manager.test.ts)
- [tests/infrastructure/windows-hide-regressions.test.ts](tests/infrastructure/windows-hide-regressions.test.ts)
- [tests/shared/worker-utils-version-recycle.test.ts](tests/shared/worker-utils-version-recycle.test.ts)
- [tests/shared/worker-utils-zombie-port.test.ts](tests/shared/worker-utils-zombie-port.test.ts)

</details>



The Worker Service is the central orchestrator of claude-mem, running as a persistent HTTP API server on port 37777. It handles all asynchronous AI processing, manages active sessions, coordinates database operations, and provides REST endpoints for hooks, UI components, and external integrations.

As a parent page, this document provides a high-level architectural overview of the Worker Service. For detailed reference and implementation mechanics, refer to the child pages:
- **HTTP API Endpoints (#3.2.1)** — Reference documentation for all HTTP API endpoints including sessions, context, search, data, corpus and admin routes
- **Session Management and Queue Architecture (#3.2.2)** — Explain `SessionManager`, `PendingMessageStore`, async message processing, and the claim-confirm pattern
- **Process Supervision and Lifecycle (#3.2.3)** — Document process management including `ProcessRegistry`, orphan reaping, graceful shutdown, health monitoring, and subprocess tracking

---

## Purpose and Responsibilities

The Worker Service functions as a slim orchestrator that delegates to specialized subsystems across the codebase, maintaining a clean separation of concerns between HTTP routing, persistence, process management, and AI provider dispatch [src/services/worker-service.ts:59-114]().

| Subsystem | Purpose | Location |
|-----------|---------|----------|
| **Server** | HTTP server, middleware, route management | `src/services/server/Server.ts` [src/services/worker-service.ts:63]() |
| **Infrastructure** | Process management, health monitoring, shutdown | `src/services/infrastructure/` [src/services/worker-service.ts:40-62]() |
| **Integrations** | IDE integrations (Cursor, Antigravity CLI) | `src/services/integrations/` [src/services/worker-service.ts:75-81]() |
| **Worker Logic** | Business logic, agents, search, and storage | `src/services/worker/` [src/services/worker-service.ts:82-96]() |

Sources: [src/services/worker-service.ts:40-114]()

---

## System Context

```mermaid
graph TB
    subgraph "EntryPoints"
        Hooks["LifecycleHooks"]
        CLI["CLICommands"]
        UI["WebViewerUI"]
    end
    
    subgraph "WorkerService"
        WS["worker-service.cjs"]
        ServerEntity["Server"]
        
        subgraph "ServiceLayer"
            DBM["DatabaseManager"]
            SM["SessionManager"]
            SSE["SSEBroadcaster"]
            Search["SearchManager"]
        end
        
        subgraph "AIAgents"
            CP["ClaudeProvider"]
            GP["GeminiProvider"]
            ORP["OpenRouterProvider"]
        end
        
        subgraph "HTTPRoutes"
            SessionRoutes["SessionRoutes"]
            DataRoutes["DataRoutes"]
            SearchRoutes["SearchRoutes"]
            ViewerRoutes["ViewerRoutes"]
        end
    end
    
    subgraph "ManagedSubprocesses"
        MCP["mcp-server.cjs"]
        Chroma["ChromaMcpManager"]
    end
    
    subgraph "Storage"
        SQLite["Database"]
        ChromaDB["ChromaSync"]
    end
    
    Hooks -->|"HTTP"| ServerEntity
    CLI -->|"Start/Stop"| WS
    UI -->|"HTTP+SSE"| ServerEntity
    
    ServerEntity --> WS
    WS --> DBM
    WS --> SM
    WS --> SSE
    
    SM --> CP
    SM --> GP
    SM --> ORP
    
    ServerEntity --> SessionRoutes
    ServerEntity --> DataRoutes
    ServerEntity --> SearchRoutes
    ServerEntity --> ViewerRoutes
    
    WS -->|"Spawns"| MCP
    DBM -->|"Manages"| Chroma
    
    DBM --> SQLite
    DBM --> ChromaDB
```

**Worker Service as Central Orchestrator**

Sources: [src/services/worker-service.ts:59-114](), [src/services/worker/DatabaseManager.ts:11-32]()

---

## Core Sub-Topics

### 3.2.1 HTTP API Endpoints

The Worker Service exposes a comprehensive set of REST endpoints via Express route handlers. These routes support session initialization, observation ingestion, context building, vector and structured search, data export, corpus management, and admin controls [src/services/worker-service.ts:104-114](). 

For complete endpoint specifications, request/response schemas, and parameter validation details, see [HTTP API Endpoints](#3.2.1).

Sources: [src/services/worker-service.ts:104-114](), [src/services/worker/http/routes/SessionRoutes.ts:1-70]()

---

### 3.2.2 Session Management and Queue Architecture

The worker coordinates active IDE sessions through `SessionManager` [src/services/worker/SessionManager.ts:12-21]() and buffers incoming tool observations using persistent queues. It implements an asynchronous message processing pipeline that handles concurrency locks [src/services/worker/http/routes/SessionRoutes.ts:78-83]() and reliable delivery confirmation patterns.

For details on `SessionManager`, `PendingMessageStore`, async message processing, and the claim-confirm pattern, see [Session Management and Queue Architecture](#3.2.2).

Sources: [src/services/worker/SessionManager.ts:12-45](), [src/services/worker/http/routes/SessionRoutes.ts:78-135]()

---

### 3.2.3 Process Supervision and Lifecycle

Process lifecycle management is handled via `ProcessRegistry`, supervisor signal handlers [src/services/worker-service.ts:22](), and health monitors [src/services/worker-service.ts:54-59](). This infrastructure ensures robust orphan reaping, stale PID file cleanup [src/services/infrastructure/ProcessManager.ts:150-183](), graceful shutdown sequences [src/services/worker-service.ts:60](), and robust subprocess tracking.

For comprehensive documentation on process supervision, health monitoring, and graceful termination, see [Process Supervision and Lifecycle](#3.2.3).

Sources: [src/services/worker-service.ts:22-60](), [src/services/infrastructure/ProcessManager.ts:150-183]()

---

# Page: HTTP API Endpoints

# HTTP API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/context/ContextBuilder.ts](src/services/context/ContextBuilder.ts)
- [src/services/context/ObservationCompiler.ts](src/services/context/ObservationCompiler.ts)
- [src/services/infrastructure/GracefulShutdown.ts](src/services/infrastructure/GracefulShutdown.ts)
- [src/services/server/Server.ts](src/services/server/Server.ts)
- [src/services/telemetry/skill-id.ts](src/services/telemetry/skill-id.ts)
- [src/services/worker/http/BaseRouteHandler.ts](src/services/worker/http/BaseRouteHandler.ts)
- [src/services/worker/http/middleware.ts](src/services/worker/http/middleware.ts)
- [src/services/worker/http/routes/CloudSyncRoutes.ts](src/services/worker/http/routes/CloudSyncRoutes.ts)
- [src/services/worker/http/routes/CorpusRoutes.ts](src/services/worker/http/routes/CorpusRoutes.ts)
- [src/services/worker/http/routes/MemoryRoutes.ts](src/services/worker/http/routes/MemoryRoutes.ts)
- [src/services/worker/http/routes/SearchRoutes.ts](src/services/worker/http/routes/SearchRoutes.ts)
- [src/services/worker/http/routes/ViewerRoutes.ts](src/services/worker/http/routes/ViewerRoutes.ts)
- [src/services/worker/http/shared.ts](src/services/worker/http/shared.ts)
- [src/services/worker/knowledge/CorpusBuilder.ts](src/services/worker/knowledge/CorpusBuilder.ts)
- [src/services/worker/knowledge/CorpusStore.ts](src/services/worker/knowledge/CorpusStore.ts)
- [src/services/worker/validation/PrivacyCheckValidator.ts](src/services/worker/validation/PrivacyCheckValidator.ts)
- [src/shared/observer-health.ts](src/shared/observer-health.ts)
- [src/shared/quota-cooldown.ts](src/shared/quota-cooldown.ts)
- [tests/context/context-builder-readonly.test.ts](tests/context/context-builder-readonly.test.ts)
- [tests/context/formatters/agent-formatter.test.ts](tests/context/formatters/agent-formatter.test.ts)
- [tests/hooks/server-client.test.ts](tests/hooks/server-client.test.ts)
- [tests/infrastructure/graceful-shutdown.test.ts](tests/infrastructure/graceful-shutdown.test.ts)
- [tests/observer-health.test.ts](tests/observer-health.test.ts)
- [tests/server/server.test.ts](tests/server/server.test.ts)
- [tests/sqlite/session-store-empty-title.test.ts](tests/sqlite/session-store-empty-title.test.ts)
- [tests/telemetry/skill-id.test.ts](tests/telemetry/skill-id.test.ts)
- [tests/worker/SearchManager.timeline-anchor.test.ts](tests/worker/SearchManager.timeline-anchor.test.ts)
- [tests/worker/http/routes/cloud-sync-routes.test.ts](tests/worker/http/routes/cloud-sync-routes.test.ts)
- [tests/worker/http/routes/corpus-routes-coercion.test.ts](tests/worker/http/routes/corpus-routes-coercion.test.ts)
- [tests/worker/http/routes/data-routes-coercion.test.ts](tests/worker/http/routes/data-routes-coercion.test.ts)
- [tests/worker/http/routes/memory-routes.test.ts](tests/worker/http/routes/memory-routes.test.ts)
- [tests/worker/http/routes/search-routes-welcome-hint.test.ts](tests/worker/http/routes/search-routes-welcome-hint.test.ts)
- [tests/worker/http/routes/viewer-routes-restart-page.test.ts](tests/worker/http/routes/viewer-routes-restart-page.test.ts)
- [tests/worker/knowledge/corpus-builder.test.ts](tests/worker/knowledge/corpus-builder.test.ts)
- [tests/worker/knowledge/corpus-store-name-validation.test.ts](tests/worker/knowledge/corpus-store-name-validation.test.ts)
- [tests/worker/middleware/cors-restriction.test.ts](tests/worker/middleware/cors-restriction.test.ts)
- [tests/worker/privacy-check-validator.test.ts](tests/worker/privacy-check-validator.test.ts)
- [tests/worker/quota-cooldown.test.ts](tests/worker/quota-cooldown.test.ts)
- [tests/worker/skill-invoked-telemetry.test.ts](tests/worker/skill-invoked-telemetry.test.ts)

</details>



## Purpose and Scope

This document catalogs all HTTP API endpoints exposed by the Worker Service, typically running on port 37777 (or a port derived from the user ID) [src/services/worker/http/middleware.ts:1]() and configured via `Server.ts` [src/services/server/Server.ts:134-160](). These endpoints handle session lifecycle, observation capture, semantic search operations, document corpuses, settings management, and real-time updates via Server-Sent Events (SSE) and Observation TV [src/services/worker/http/routes/ViewerRoutes.ts:147-165]().

The Worker Service acts as the central orchestrator, bridging Claude Code lifecycle hooks, the Web Viewer UI, and underlying storage layers (SQLite and ChromaDB).

Sources: [src/services/server/Server.ts:134-160](), [src/services/worker/http/middleware.ts:1-47](), [src/services/worker/http/routes/ViewerRoutes.ts:147-165]()

---

## Architecture Overview

The Worker Service uses Express as its HTTP server framework [src/services/worker/http/routes/SearchRoutes.ts:2-2](). Routes are organized into modular handler classes that inherit from `BaseRouteHandler` [src/services/worker/http/routes/SearchRoutes.ts:70-85](). This base class provides automatic request wrapping via `wrapHandler`, parameter parsing utilities, and standardized error responses [src/services/worker/http/routes/CorpusRoutes.ts:63-70]().

Requests pass through a robust middleware stack defined in `middleware.ts` [src/services/worker/http/middleware.ts:13-47]() and `Server.ts` [src/services/server/Server.ts:140-154]() which enforces CORS, localhost security boundaries, request logging, and payload limits (5mb JSON body parsing).

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Client["Client / IDE / Browser / Hook"]
    end

    subgraph "Code_Entity_Space"
        Server["Server.ts<br/>(Express Application)"]
        Middleware["middleware.ts<br/>(CORS, Localhost, Logging)"]
        
        subgraph "Route Handlers"
            VR["ViewerRoutes.ts<br/>GET /health, /stream, /tv"]
            SR["SessionRoutes.ts<br/>POST /api/sessions/*"]
            DR["DataRoutes.ts<br/>GET /api/observations"]
            SeR["SearchRoutes.ts<br/>GET /api/search, /api/context/inject"]
            CR["CorpusRoutes.ts<br/>POST /api/corpus/*"]
            MR["MemoryRoutes.ts<br/>POST /api/memory/save"]
        end

        subgraph "Services and Stores"
            SessionManager["SessionManager.ts"]
            SearchManager["SearchManager.ts"]
            CorpusStore["CorpusStore.ts"]
            DatabaseManager["DatabaseManager.ts"]
            SSEBroadcaster["SSEBroadcaster.ts"]
        end
    end

    Client --> Server
    Server --> Middleware
    Middleware --> VR
    Middleware --> SR
    Middleware --> DR
    Middleware --> SeR
    Middleware --> CR
    Middleware --> MR

    VR --> SSEBroadcaster
    VR --> DatabaseManager
    SR --> SessionManager
    DR --> DatabaseManager
    SeR --> SearchManager
    CR --> CorpusStore
    MR --> DatabaseManager
```

Sources: [src/services/server/Server.ts:134-154](), [src/services/worker/http/middleware.ts:13-47](), [src/services/worker/http/routes/SearchRoutes.ts:70-85](), [src/services/worker/http/routes/CorpusRoutes.ts:63-81]()

---

## Session and Observation Routes

Handled by `SessionRoutes` and `MemoryRoutes`, these manage the core memory ingestion pipeline, background generator lifecycle, and manual memory saves.

### POST `/api/sessions/init`
**Purpose**: Initializes or retrieves an active session.
**Logic**: Ensures that the background generator (Claude, Gemini, or OpenRouter) is running for the session. It utilizes `sessionManager` to track active sessions across hook invocations.

### POST `/api/sessions/observations`
**Purpose**: Enqueues tool use results for observation extraction.
**Implementation**: Validates the payload and calls `sessionManager.queueObservation`, adding data to the internal message buffer and triggering asynchronous extraction.

### POST `/api/memory/save`
**Purpose**: Persists manual observations or external notes (e.g., from Cursor or CLI tools) with arbitrary metadata [tests/worker/http/routes/memory-routes.test.ts:116-129]().
**Implementation**: Extracts project name (falling back to top-level fields or metadata properties) [tests/worker/http/routes/memory-routes.test.ts:140-163]() and stores observations via `SessionStore.storeObservation` [tests/worker/http/routes/memory-routes.test.ts:82-85]().

Sources: [src/services/worker/http/routes/SessionRoutes.ts:82-120](), [tests/worker/http/routes/memory-routes.test.ts:116-184]()

---

## Search and Context Routes

Handled by `SearchRoutes`, these provide "progressive disclosure" search capabilities, timeline generation, and context injection for AI sessions.

### GET `/api/context/inject`
**Purpose**: The primary endpoint for context retrieval during `SessionStart`.
**Logic**: Calculates relevant context for a given project. If the project contains zero observations, it returns a welcome hint template [src/services/worker/http/routes/SearchRoutes.ts:47-60]() combined with any active observer health warnings [tests/worker/http/routes/search-routes-welcome-hint.test.ts:130-146](). Otherwise, it invokes `SearchManager` to compile a `MEMORY.md` structured block [src/services/worker/http/routes/SearchRoutes.ts:146-146]().

### GET `/api/timeline`
**Purpose**: Generates a chronological timeline of project events and observations around anchors or summaries [tests/worker/SearchManager.timeline-anchor.test.ts:130-145]().
**Implementation**: Supports numeric anchor coercion (handling both raw numbers and string formats like `"S<n>"` or padded indices) [tests/worker/SearchManager.timeline-anchor.test.ts:147-179]().

### GET `/api/search/observations` and `/api/search/by-file`
**Purpose**: Retrieves observations matching query parameters or specifically associated with a file path.
**Implementation**: Invokes structured queries through `SearchManager` [src/services/worker/http/routes/SearchRoutes.ts:149-150]() and captures search telemetry envelopes (`search_performed`) tracking latency and result outcomes [src/services/worker/http/routes/SearchRoutes.ts:124-141]().

```mermaid
graph TB
    subgraph "Query_Interface"
        HTTPReq["GET /api/context/inject<br/>GET /api/search"]
    end

    subgraph "SearchRoutes_Class"
        SR["SearchRoutes.ts<br/>getCachedSettings()<br/>projectsHaveObservations()"]
    end

    subgraph "SearchManager_Domain"
        SM["SearchManager.ts<br/>search() / timeline()"]
    end

    subgraph "Storage_Layer"
        SessionStore["SessionStore.ts<br/>queryObservationsNewest()<br/>countObservationsByProjects()"]
        SQLite["SQLite DB<br/>observations / session_summaries"]
    end

    HTTPReq --> SR
    SR --> SM
    SM --> SessionStore
    SessionStore --> SQLite
```

Sources: [src/services/worker/http/routes/SearchRoutes.ts:70-152](), [tests/worker/http/routes/search-routes-welcome-hint.test.ts:109-166](), [tests/worker/SearchManager.timeline-anchor.test.ts:130-179]()

---

## Corpus and Knowledge Routes

Implemented in `CorpusRoutes`, these manage the creation, querying, and priming of document corpuses and knowledge stores [src/services/worker/http/routes/CorpusRoutes.ts:63-81]().

### POST `/api/corpus`
**Purpose**: Builds a filtered corpus of observations based on types, concepts, files, date ranges, or custom text queries [src/services/worker/http/routes/CorpusRoutes.ts:39-57](). Validates name patterns via `CORPUS_NAME_PATTERN` [src/services/worker/http/routes/CorpusRoutes.ts:44-44]().

### GET `/api/corpus` and GET `/api/corpus/:name`
**Purpose**: Lists all available corpuses or retrieves metadata and observation contents for a specific corpus [src/services/worker/http/routes/CorpusRoutes.ts:112-130]().

### POST `/api/corpus/:name/prime` and `/query`
**Purpose**: Primes the knowledge agent with corpus data or executes semantic questions against the corpus [src/services/worker/http/routes/CorpusRoutes.ts:159-180]().

Sources: [src/services/worker/http/routes/CorpusRoutes.ts:39-81](), [src/services/worker/http/routes/CorpusRoutes.ts:112-180]()

---

## Data and Statistics Routes

Implemented in `DataRoutes`, these provide raw access to SQLite storage layers, batch operations, and database statistics.

### GET `/api/stats`
**Purpose**: Returns high-level database metrics, uptime, and total counts for observations, sessions, and projects.

### POST `/api/observations/batch`
**Purpose**: Efficiently retrieves multiple observations by ID, supporting comma-separated strings or JSON array pre-processing [src/services/worker/http/routes/DataRoutes.ts:21-33]().

Sources: [src/services/worker/http/routes/DataRoutes.ts:21-99]()

---

## Management, Admin, and Viewer Routes

Handled by `ViewerRoutes` and core administrative handlers, these serve frontend assets, health metrics, and real-time streams [src/services/worker/http/routes/ViewerRoutes.ts:147-165]().

### GET `/health`
**Purpose**: Returns worker health status, uptime, active session counts, and the current process PID [src/services/worker/http/routes/ViewerRoutes.ts:167-175](). Used by restart recovery probes to distinguish new worker successors from dying processes [src/services/worker/http/routes/ViewerRoutes.ts:51-63]().

### GET `/stream`
**Purpose**: A Server-Sent Events (SSE) endpoint utilizing `SSEBroadcaster` to push live observation feeds and events to connected Web Viewer UI clients [src/services/worker/http/routes/ViewerRoutes.ts:7-10]().

### GET `/restart`
**Purpose**: Serves an interactive HTML recovery page enabling browser-based worker process restarts (`POST /api/admin/restart`) with health polling [src/services/worker/http/routes/ViewerRoutes.ts:64-145]().

Sources: [src/services/worker/http/routes/ViewerRoutes.ts:51-175]()

---

## Security and Middleware Guards

Worker HTTP communication relies on strict middleware controls implemented in `middleware.ts` [src/services/worker/http/middleware.ts:1-175]() and `Server.ts` [src/services/server/Server.ts:122-154]().

- **Localhost Guard (`requireLocalhost`)**: Restricts admin endpoints to loopback connections (`127.0.0.1`, `::1`) [src/services/worker/http/middleware.ts:75-97]().
- **CORS Restriction**: Validates request origins against localhost prefixes, rejecting unauthorized domains with HTTP 403 [src/services/worker/http/middleware.ts:49-73]().
- **Observation TV Remote Read-Only Guard (`decideRemoteAccess`)**: When non-loopback bindings are active for Observation TV monitors, non-loopback requests are default-denied except for an exact-match allowlist (`/tv`, `/tv.html`, `/stream`, `/api/observations`) using constant-time token comparison [src/services/worker/http/middleware.ts:100-157]().

Sources: [src/services/worker/http/middleware.ts:49-157](), [src/services/server/Server.ts:122-154]()

---

# Page: Session Management and Queue Architecture

# Session Management and Queue Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)
- [src/services/worker/retry.ts](src/services/worker/retry.ts)
- [tests/worker/llm-timeout.test.ts](tests/worker/llm-timeout.test.ts)
- [tests/worker/reactive-quota-abort-reason.test.ts](tests/worker/reactive-quota-abort-reason.test.ts)

</details>



This page explains the in-memory session state (`ActiveSession`), the dual-layer queue architecture (`SessionMessageBuffer`), asynchronous message processing, and the claim-confirm pattern used to guarantee reliable processing across agent interactions.

For the HTTP endpoints that trigger session operations, see [3.2.1](). For the AI agents that consume from the queue, see [3.3](). For crash recovery and startup replay of pending work, see [6.3]().

---

## Overview

Each lifecycle event arriving from an integrated IDE hook—such as a tool use observation or a summarize request—must be processed exactly once by an active AI agent. The architecture achieves this with three cooperating layers:

1. **In-memory `ActiveSession`** — Fast, mutable state tracking a live session's abort controller, token counters, generator handle, and conversation history [src/services/worker-types.ts:9-89]().
2. **`SessionMessageBuffer`** — A per-session in-RAM buffer managing deduplication and providing an async iterator (`drain`) for model generators [src/services/worker/SessionManager.ts:13-17]().
3. **Durable SQLite Store** — The `SessionStore` provides persistent storage for session metadata, observations, and prompts, enabling recovery across restarts [src/services/sqlite/SessionStore.ts:165-192]().

The `SessionManager` coordinates these components, routing incoming hook payloads to buffers while orchestrating generator coroutines [src/services/worker/SessionManager.ts:12-161]().

Sources: [src/services/worker-types.ts:9-89](), [src/services/worker/SessionManager.ts:12-17](), [src/services/sqlite/SessionStore.ts:165-192]()

---

## The `ActiveSession` Object

`ActiveSession` represents the runtime state of a monitored IDE session. It resides in memory inside the `SessionManager.sessions` map (keyed by SQLite primary key `sessionDbId`) [src/services/worker/SessionManager.ts:14]().

**Definition:** [src/services/worker-types.ts:9-89]()

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `sessionDbId` | `number` | SQLite primary key in `sdk_sessions` [src/services/worker-types.ts:10]() |
| `contentSessionId` | `string` | The IDE session identifier received from hooks [src/services/worker-types.ts:11]() |
| `memorySessionId` | `string \| null` | SDK-assigned session identifier used for conversation resume [src/services/worker-types.ts:12]() |
| `project` | `string` | Working directory / project path [src/services/worker-types.ts:13]() |
| `userPrompt` | `string` | Most recent user prompt text [src/services/worker-types.ts:15]() |
| `abortController` | `AbortController` | Signals the running AI agent coroutine to terminate [src/services/worker-types.ts:16]() |
| `generatorPromise` | `Promise<void> \| null` | Handle to the running agent generator; `null` when idle [src/services/worker-types.ts:17]() |
| `conversationHistory` | `ConversationMessage[]` | Multi-turn transcript history supporting provider switches [src/services/worker-types.ts:24]() |
| `currentProvider` | `string \| null` | Identifier of the active agent provider (`claude`, `gemini`, `openrouter`) [src/services/worker-types.ts:25]() |
| `consecutiveContextOverflows` | `number` | Tracks token limit rejections to trigger recycling or pausing [src/services/worker-types.ts:46]() |

When a session is initialized after a worker restart, `memorySessionId` is intentionally cleared to ensure a fresh SDK context is captured, avoiding stale resume errors [src/services/worker/SessionManager.ts:102-108]().

Sources: [src/services/worker-types.ts:9-89](), [src/services/worker/SessionManager.ts:12-161]()

---

## `SessionMessageBuffer` and Queue Architecture

The `SessionMessageBuffer` handles immediate observation enqueueing and tool-use deduplication in memory [src/services/worker/SessionManager.ts:17-18]().

### Deduplication and FIFO Ingestion
Messages are queued per session and processed in FIFO order. If a `toolUseId` is provided in a `PendingMessage`, the buffer checks against seen identifiers to suppress redundant ingestions [src/services/worker-types.ts:91-102]().

### Async Iterator (`drain`)
Agent providers consume queued items by calling the `drain()` method on the buffer. If no generator is currently active, `SessionRoutes` calls `ensureGeneratorRunning` to spawn the worker coroutine using the selected provider [src/services/worker/http/routes/SessionRoutes.ts:76-134](), [src/services/worker/SessionManager.ts:13-17]().

Sources: [src/services/worker-types.ts:91-102](), [src/services/worker/SessionManager.ts:17-18](), [src/services/worker/http/routes/SessionRoutes.ts:76-134]()

---

## Claim-Confirm Pattern

To prevent message loss and handle failures safely, the system implements a **Claim-Confirm** pattern:

1. **Claim:** When an agent generator yields a message from the buffer, its identifier is appended to `ActiveSession.claimedMessageIds` [src/services/worker-types.ts:23]().
2. **Confirm:** Upon successful XML parsing and SQLite persistence via `ResponseProcessor`, `confirmClaimedMessages()` removes the processed messages from the RAM buffer [src/services/worker/agents/ResponseProcessor.ts:22-29]()
3. **Reset:** If an error occurs (such as missing IDs or quota limits), claimed messages are reset back to the pending queue via `resetProcessingToPending()` [src/services/worker/SessionManager.ts:12-21]().

**Message Lifecycle State Machine**

```mermaid
stateDiagram-v2
    direction TB
    state "Buffered" as Buffered
    state "Claimed" as Claimed
    state "Confirmed" as Confirmed
    state "ResetToPending" as ResetToPending

    [*] --> Buffered: "SessionManager.queueObservation()"
    Buffered --> Claimed: "Iterator Drain / drain()"
    Claimed --> Confirmed: "ResponseProcessor Store Success"
    Claimed --> ResetToPending: "Missing ID or Quota / Error"
    ResetToPending --> Buffered: "Re-queue Messages"
    Confirmed --> [*]: "Removed from RAM Buffer"
```

Sources: [src/services/worker-types.ts:23](), [src/services/worker/SessionManager.ts:12-21](), [src/services/worker/agents/ResponseProcessor.ts:22-29]()

---

## `SessionManager` Orchestration

`SessionManager` acts as the central orchestrator maintaining runtime sessions and the underlying message buffers.

**Session Management Component Relationships**

```mermaid
classDiagram
    class SessionManager {
        -Map sessions
        -SessionMessageBuffer buffer
        -DatabaseManager dbManager
        +initializeSession(sessionDbId) ActiveSession
        +queueObservation(sessionDbId, data)
        +confirmClaimedMessages(sessionDbId)
        +resetProcessingToPending(sessionDbId)
    }

    class SessionMessageBuffer {
        -Map queues
        -Map seenToolUseIds
        +enqueue(sessionDbId, message)
        +getPendingCount(sessionDbId)
        +drain(sessionDbId)
    }

    class ResponseProcessor {
        +processAgentResponse(text, session, ...)
    }

    SessionManager --> ActiveSession : "manages"
    SessionManager --> SessionMessageBuffer : "owns"
    ResponseProcessor ..> SessionManager : "calls confirmClaimedMessages"
    ResponseProcessor ..> SessionManager : "calls resetProcessingToPending"
```

Sources: [src/services/worker/SessionManager.ts:12-161](), [src/services/worker/agents/ResponseProcessor.ts:22-29]()

---

## Data Flow and Execution Architecture

This sequence bridges the natural language space (IDE tool observations and hooks) to the internal code execution path in the worker service.

**Natural Language to Code Entity Space Flow**

```mermaid
sequenceDiagram
    participant Hook as "Claude Code Hook"
    participant Routes as "SessionRoutes.ts"
    participant SM as "SessionManager.ts"
    participant Agent as "ClaudeProvider.ts"
    participant RP as "ResponseProcessor.ts"
    participant Store as "SessionStore.ts"

    Note over Hook, Store: "Natural Language Event" -> "Code Entities"
    Hook->>Routes: POST /api/sessions/observations
    Routes->>SM: queueObservation(sessionDbId, data)
    Routes->>Routes: ensureGeneratorRunning(sessionDbId)
    Routes->>Agent: startGeneratorWithProvider(session, provider)
    Agent->>SM: buffer.drain(sessionDbId)
    SM-->>Agent: yield PendingMessage
    Agent->>RP: processAgentResponse(text, session)
    RP->>Store: storeObservations(memorySessionId, ...)
    RP->>SM: confirmClaimedMessages(sessionDbId)
```

### Resilience, Timeouts, and Error Recovery
* **Per-Attempt Deadlines:** LLM provider requests operate under configurable timeouts resolved via `resolveLlmTimeoutMs()`, preventing hung connections from locking worker threads [src/services/worker/retry.ts:68-94]().
* **Reactive Error Classification:** Errors like HTTP 429s or rate limits are classified via `ClassifiedProviderError` and assign preserving abort reasons (e.g., `quota:quota_exhausted`) rather than prematurely finalizing sessions [src/services/worker/retry.ts:103-125]()
* **Session Completion:** The `SessionCompletionHandler` finalizes sessions in the database and broadcasts termination events via SSE upon session teardown [src/services/worker-service.ts:97]().

Sources: [src/services/worker-service.ts:97](), [src/services/worker/http/routes/SessionRoutes.ts:76-134](), [src/services/worker/SessionManager.ts:12-161](), [src/services/worker/retry.ts:68-125]()

---

# Page: Process Supervision and Lifecycle

# Process Supervision and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/runtime/ServerService.ts](src/server/runtime/ServerService.ts)
- [src/services/infrastructure/HealthMonitor.ts](src/services/infrastructure/HealthMonitor.ts)
- [src/services/infrastructure/ProcessManager.ts](src/services/infrastructure/ProcessManager.ts)
- [src/services/worker-shutdown.ts](src/services/worker-shutdown.ts)
- [src/services/worker-spawner.ts](src/services/worker-spawner.ts)
- [src/shared/kill-process-tree.ts](src/shared/kill-process-tree.ts)
- [src/shared/port-reclaim.ts](src/shared/port-reclaim.ts)
- [src/shared/process-identity.ts](src/shared/process-identity.ts)
- [src/shared/worker-utils.ts](src/shared/worker-utils.ts)
- [src/supervisor/process-registry.ts](src/supervisor/process-registry.ts)
- [src/supervisor/shutdown.ts](src/supervisor/shutdown.ts)
- [tests/infrastructure/health-monitor.test.ts](tests/infrastructure/health-monitor.test.ts)
- [tests/infrastructure/process-manager.test.ts](tests/infrastructure/process-manager.test.ts)
- [tests/infrastructure/windows-hide-regressions.test.ts](tests/infrastructure/windows-hide-regressions.test.ts)
- [tests/integration/fixtures/ghost-worker-host.ts](tests/integration/fixtures/ghost-worker-host.ts)
- [tests/integration/helpers/ghost-state.test.ts](tests/integration/helpers/ghost-state.test.ts)
- [tests/integration/helpers/ghost-state.ts](tests/integration/helpers/ghost-state.ts)
- [tests/integration/worker-ghost-port-recovery.test.ts](tests/integration/worker-ghost-port-recovery.test.ts)
- [tests/services/worker-spawner.test.ts](tests/services/worker-spawner.test.ts)
- [tests/shared/kill-process-tree-cross-platform.test.ts](tests/shared/kill-process-tree-cross-platform.test.ts)
- [tests/shared/kill-process-tree-identity.test.ts](tests/shared/kill-process-tree-identity.test.ts)
- [tests/shared/kill-process-tree-modes.test.ts](tests/shared/kill-process-tree-modes.test.ts)
- [tests/shared/kill-process-tree-pid-reuse.test.ts](tests/shared/kill-process-tree-pid-reuse.test.ts)
- [tests/shared/port-reclaim.test.ts](tests/shared/port-reclaim.test.ts)
- [tests/shared/worker-utils-version-recycle.test.ts](tests/shared/worker-utils-version-recycle.test.ts)
- [tests/shared/worker-utils-zombie-port.test.ts](tests/shared/worker-utils-zombie-port.test.ts)
- [tests/supervisor/process-registry.test.ts](tests/supervisor/process-registry.test.ts)

</details>



This page documents the worker service's process supervision architecture: the `Supervisor` pattern, `ProcessRegistry` for subprocess tracking, orphan reaping, stale session cleanup, PID file coordination, signal handling, daemon spawning, and graceful shutdown. For HTTP server initialization, see [3.2.1: HTTP API Endpoints](). For session-level business logic, see [3.2.2: Session Management]().

## Architecture Overview

The worker service operates as a long-running daemon that supervises multiple subprocess types while preventing resource leaks. The supervision architecture consists of core components coordinating process registration, health checks, and lifecycle teardown.

| Component | File | Responsibilities |
|-----------|------|------------------|
| `Supervisor` | `src/supervisor/index.ts` | Singleton orchestrator for registry, signal handling, and health checking. [src/supervisor/index.ts:14-142]() |
| `ProcessRegistry` | `src/supervisor/process-registry.ts` | Persistent tracking of PIDs, session IDs, and subprocess types with identity verification. [src/supervisor/process-registry.ts:94-205]() |
| `ProcessManager` | `src/services/infrastructure/ProcessManager.ts` | PID file I/O, daemon spawning, and runtime resolution. [src/services/infrastructure/ProcessManager.ts:73-185]() |
| `HealthMonitor` | `src/services/infrastructure/HealthMonitor.ts` | Port occupancy checks, HTTP health/readiness probing, and shutdown triggers. [src/services/infrastructure/HealthMonitor.ts:44-168]() |
| `KillProcessTree` | `src/shared/kill-process-tree.ts` | Subtree signal propagation, process identity revalidation, and zombie prevention. [src/shared/kill-process-tree.ts:113-156]() |

**Diagram: Process Supervision Code Architecture**
```mermaid
graph TB
    subgraph "Infrastructure Layer"
        ProcessManager["ProcessManager.ts"]
        HealthMonitor["HealthMonitor.ts"]
        KillProcessTree["kill-process-tree.ts"]
    end
    
    subgraph "Supervisor Layer"
        Supervisor["Supervisor.ts"]
        ProcessRegistry["ProcessRegistry.ts"]
    end
    
    ProcessManager -->|writePidFile| ProcessRegistry
    Supervisor -->|initialize| ProcessRegistry
    HealthMonitor -->|waitForHealth| ProcessManager
    KillProcessTree -->|isSameProcess| ProcessRegistry
```
Sources: [src/supervisor/index.ts:14-142](), [src/supervisor/process-registry.ts:94-205](), [src/services/infrastructure/ProcessManager.ts:73-185](), [src/services/infrastructure/HealthMonitor.ts:44-168](), [src/shared/kill-process-tree.ts:113-156]()

## Supervisor Pattern

The worker uses a centralized `Supervisor` singleton that maintains a registry of all spawned processes via `ProcessRegistry`. This provides a single source of truth for process lifecycle tracking and enables coordinated cleanup across different process types.

**Diagram: Supervisor and ProcessRegistry Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        SupervisorClass["Supervisor"]
        RegistryClass["ProcessRegistry"]
        RecordInterface["ManagedProcessInfo"]
    end
    
    subgraph "Subprocess Types"
        WorkerProc["worker"]
        McpProc["mcp-server"]
        ChromaProc["chroma-mcp"]
        SdkProc["sdk-session"]
    end
    
    SupervisorClass -->|manages| RegistryClass
    RegistryClass -->|stores| RecordInterface
    RecordInterface -->|type: worker| WorkerProc
    RecordInterface -->|type: mcp| McpProc
    RecordInterface -->|type: chroma| ChromaProc
    RecordInterface -->|type: sdk| SdkProc
```
Sources: [src/supervisor/index.ts:23-33](), [src/supervisor/process-registry.ts:20-34]()

## PID File Coordination and Identity Verification

The worker writes its process ID and port to `~/.claude-mem/worker.pid` to coordinate with CLI hooks and the web UI using `writePidFile()` [src/services/infrastructure/ProcessManager.ts:157-162]() and parsed via `readPidFile()` [src/services/infrastructure/ProcessManager.ts:164-177]().

**PID File Structure**
```json
{
  "pid": 12345,
  "port": 37777,
  "startedAt": "2024-01-15T10:30:00.000Z",
  "startToken": "20240115102959.000000"
}
```

### Identity Tokens and PID Reuse Protection
To prevent false-positives where a new process reuses the PID of a dead worker (common in containerized environments), `claude-mem` uses start tokens:
1. **Capture**: `captureProcessStartToken(pid)` extracts the process start timestamp. On Linux, it reads `/proc/${pid}/stat`. [src/shared/process-identity.ts:1-50]() On Windows, it queries `CreationDate` via CIM. [src/shared/process-identity.ts:51-99]() On macOS, it parses `ps`. [src/shared/process-identity.ts:100-140]()
2. **Verification**: `verifyPidFileOwnership(info)` compares the stored start token with the current PID's token via `isSameProcess()`. A mismatch identifies the PID as stale even if `isPidAlive(pid)` returns true. [src/supervisor/process-registry.ts:74-92]()

Sources: [src/supervisor/process-registry.ts:74-92](), [src/services/infrastructure/ProcessManager.ts:157-177](), [src/shared/process-identity.ts:1-140]()

## Graceful Shutdown Sequence and Tree Termination

The worker implements a multi-step shutdown sequence triggered by `SIGTERM` or `SIGINT` signals, ensuring clean port release and database checkpointing [src/services/infrastructure/GracefulShutdown.ts:30-75](). Subprocesses are terminated using `killProcessTree()`, which handles recursive descent and start-token revalidation to prevent orphan leaks [src/shared/kill-process-tree.ts:113-156]().

When ghost listeners occur (where a dead worker's sidechain like `chroma-mcp` holds an inherited socket open), `reclaimGhostListeningPort()` is executed during `ensureWorkerStarted()` to safely sweep lingering PIDs [src/services/worker-spawner.ts:133-167](), [src/shared/port-reclaim.ts:1-80]().

Sources: [src/services/infrastructure/GracefulShutdown.ts:30-75](), [src/shared/kill-process-tree.ts:113-156](), [src/services/worker-spawner.ts:133-167](), [src/shared/port-reclaim.ts:1-80]()

## Platform-Specific Handling

### Runtime Resolution
`resolveWorkerRuntimePath()` locates the correct `bun` binary by validating `process.execPath`, environment variables (`BUN`, `BUN_PATH`), standard installation paths (`~/.bun/bin/bun`, `/usr/local/bin/bun`), and system `PATH` lookups [src/services/infrastructure/ProcessManager.ts:73-148]().

### Platform Timeouts and Port Probing
Operations on Windows utilize fallback mechanisms such as HTTP health probing inside `isPortInUse()` before falling back to POSIX-style `net.createServer()` checks, guarding against unresponsive ghost sockets [src/services/infrastructure/HealthMonitor.ts:44-106]().

Sources: [src/services/infrastructure/ProcessManager.ts:73-148](), [src/services/infrastructure/HealthMonitor.ts:44-106]()

## Process Reaping and Registry Maintenance

The `ProcessRegistry` persists process metadata to disk at the path configured via `paths.supervisorRegistry()` [src/supervisor/process-registry.ts:18-19]().

### Orphan and Session Reaping
- `pruneDeadEntries()` scans registered PIDs via `isPidAlive(pid)` and removes stale records from memory and disk [src/supervisor/process-registry.ts:36-53](), [src/supervisor/process-registry.ts:186-205]().
- `reapSession(sessionId)` targets subprocesses bound to a specific session, applying a two-stage signal cascade:
  1. **SIGTERM**: Dispatched with a 5-second timeout (`REAP_SESSION_SIGTERM_TIMEOUT_MS`) [src/supervisor/process-registry.ts:15](), [src/supervisor/process-registry.ts:207-251]().
  2. **SIGKILL**: Dispatched if processes remain active after the grace period (`REAP_SESSION_SIGKILL_TIMEOUT_MS`) [src/supervisor/process-registry.ts:16](), [src/supervisor/process-registry.ts:252-260]().

Sources: [src/supervisor/process-registry.ts:15-53](), [src/supervisor/process-registry.ts:186-260]()

---

# Page: AI Agent System

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/worker/ClaudeProvider.ts](src/services/worker/ClaudeProvider.ts)
- [src/services/worker/GeminiProvider.ts](src/services/worker/GeminiProvider.ts)
- [src/services/worker/OpenAICompatibleProvider.ts](src/services/worker/OpenAICompatibleProvider.ts)
- [src/services/worker/OpenRouterProvider.ts](src/services/worker/OpenRouterProvider.ts)
- [tests/gemini_provider.test.ts](tests/gemini_provider.test.ts)
- [tests/worker/claude-provider-assistant-frames.test.ts](tests/worker/claude-provider-assistant-frames.test.ts)
- [tests/worker/openai-compatible-init-response.test.ts](tests/worker/openai-compatible-init-response.test.ts)

</details>



This page documents the high-level architecture of the AI agent system, which supports multiple LLM providers—including Claude via the Agent SDK [src/services/worker/ClaudeProvider.ts:28-28](), Gemini [src/services/worker/GeminiProvider.ts:17-17](), and OpenRouter/OpenAI-compatible endpoints [src/services/worker/OpenRouterProvider.ts:3-3]()—with automatic fallback, robust error classification [src/services/worker/ClaudeProvider.ts:64-64](), and shared message queue processing.

## Overview

The AI Agent system is responsible for taking raw tool observations captured by the [Worker Service](#3.2) and transforming them into structured observations and session summaries using LLMs. Three interchangeable provider classes implement this logic, sharing a common message queue and response processing pipeline [src/services/worker/OpenAICompatibleProvider.ts:45-52]().

| Class | File | Backing API | Session ID Type |
|---|---|---|---|
| `ClaudeProvider` | [src/services/worker/ClaudeProvider.ts:1-1]() | Anthropic Claude Agent SDK | Native SDK session ID |
| `GeminiProvider` | [src/services/worker/GeminiProvider.ts:1-1]() | Google Gemini REST API | Synthetic: `gemini-<contentId>-<ts>` [src/services/worker/OpenAICompatibleProvider.ts:59-59]() |
| `OpenRouterProvider` | [src/services/worker/OpenRouterProvider.ts:1-1]() | OpenAI-compatible / OpenRouter | Synthetic: `openrouter-<contentId>-<ts>` [src/services/worker/OpenAICompatibleProvider.ts:59-59]() |

For deep technical details on individual agent internals, prompt construction, and response parsing, see the child pages:
- **[Agent Selection and Fallback](#3.3.1)** — Explain provider selection logic, error classification, rate limiting, and fallback mechanisms when agents fail.
- **[Prompt Generation and Context](#3.3.2)** — Document how prompts are constructed for observation extraction and summarization, and SDK hardened options.
- **[Response Processing and Storage](#3.3.3)** — Explain how agent responses are parsed, classified, validated, deduplicated, and stored.

Sources: [src/services/worker/ClaudeProvider.ts:166-170](), [src/services/worker/OpenAICompatibleProvider.ts:45-52]()

---

## System Architecture

The `WorkerService` acts as the central orchestrator, instantiating all providers and routing session work to the currently selected provider via `SessionRoutes` [src/services/worker/http/routes/SessionRoutes.ts:55-74](). Providers normalize interaction flows, utilizing a common `ResponseProcessor` to handle observation batch extraction [src/services/worker/agents/index.ts:12-12]().

### Component Interaction Diagram

```mermaid
graph TD
  WS["WorkerService"]
  SR["SessionRoutes"]
  SDK["ClaudeProvider"]
  Gem["GeminiProvider"]
  OR["OpenRouterProvider"]
  PAR["processAgentResponse"]
  SM["SessionManager"]
  DBM["DatabaseManager"]
  MM["ModeManager"]

  WS -->|"instantiates"| SDK
  WS -->|"instantiates"| Gem
  WS -->|"instantiates"| OR
  WS -->|"manages"| SR
  SR -->|"getSelectedProvider"| SDK
  SR -->|"getSelectedProvider"| Gem
  SR -->|"getSelectedProvider"| OR
  SDK -->|"interactsWith"| SM
  Gem -->|"interactsWith"| SM
  OR -->|"interactsWith"| SM
  SDK -->|"calls"| PAR
  Gem -->|"calls"| PAR
  OR -->|"calls"| PAR
  PAR -->|"persistsVia"| DBM
  SDK & Gem & OR -->|"loadsPromptSchemaVia"| MM
```

Sources: [src/services/worker/ClaudeProvider.ts:166-170](), [src/services/worker/agents/index.ts:12-12](), [src/services/worker/http/routes/SessionRoutes.ts:55-74]()

---

## Agent Selection and Fallback

When a session generator initializes, the system resolves the active agent based on user configuration, environment variables, and fallback rules. Errors encountered during execution are classified into distinct categories (such as `transient`, `rate_limit`, `quota_exhausted`, `auth_invalid`, or `unrecoverable`) to determine whether a retry or fallback path should be invoked [src/services/worker/ClaudeProvider.ts:64-78]().

For detailed documentation on provider prioritization, error classification strategies, rate limit tracking via `RateLimitStore`, and automated fallback mechanics, see [Agent Selection and Fallback](#3.3.1).

Sources: [src/services/worker/ClaudeProvider.ts:64-151](), [src/services/worker/OpenRouterProvider.ts:73-106]()

---

## Prompt Generation and Context

Prompts instruct the LLM on how to extract observations and format session summaries according to the active domain mode loaded via `ModeManager` [src/services/worker/ClaudeProvider.ts:11-11](). The system constructs specialized initialization, observation, and summary prompts while applying token constraints and hardened SDK options [src/services/worker/ClaudeProvider.ts:29-29]().

For deep dives into prompt templates, token economics, context window management, and field compression strategies, see [Prompt Generation and Context](#3.3.2).

Sources: [src/services/worker/ClaudeProvider.ts:5-11](), [src/services/worker/OpenAICompatibleProvider.ts:90-97]()

---

## Response Processing and Storage

Agent responses are parsed from raw XML outputs, classified for validity, deduplicated against existing records, and persisted into SQLite via `SessionStore` and synchronized with ChromaDB [src/services/worker/OpenAICompatibleProvider.ts:139-165](). Regardless of the underlying provider, all agents follow a **Claim-Confirm** pattern using the `SessionMessageBuffer` to guarantee message delivery and prevent data loss during generation cycles [tests/worker/claude-provider-assistant-frames.test.ts:132-146]().

### Data Flow: Message Queue to Storage Space

```mermaid
sequenceDiagram
  participant SMB as "SessionMessageBuffer"
  participant A as "OpenAICompatibleProvider"
  participant LLM as "ProviderQueryResult"
  participant RP as "processAgentResponse"
  participant SS as "SessionStore"

  A->>SMB: "claimMessages"
  SMB-->>A: "PendingMessageWithId"
  A->>LLM: "query"
  LLM-->>A: "content"
  A->>RP: "processAgentResponse"
  RP->>SS: "storeObservations"
  RP->>SMB: "confirmClaimedMessages"
  Note over SMB: "Messages Removed from Buffer"
```

For complete details on validation, error recovery, and persistence pipelines, see [Response Processing and Storage](#3.3.3).

Sources: [tests/worker/claude-provider-assistant-frames.test.ts:132-178](), [src/services/worker/OpenAICompatibleProvider.ts:33-42]()

---

# Page: Agent Selection and Fallback

# Agent Selection and Fallback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check-spawn-env-discipline.cjs](scripts/check-spawn-env-discipline.cjs)
- [src/services/sync/SyncApply.ts](src/services/sync/SyncApply.ts)
- [src/services/worker/ClaudeProvider.ts](src/services/worker/ClaudeProvider.ts)
- [src/services/worker/GeminiProvider.ts](src/services/worker/GeminiProvider.ts)
- [src/services/worker/OpenAICompatibleProvider.ts](src/services/worker/OpenAICompatibleProvider.ts)
- [src/services/worker/OpenRouterProvider.ts](src/services/worker/OpenRouterProvider.ts)
- [src/services/worker/RateLimitStore.ts](src/services/worker/RateLimitStore.ts)
- [src/services/worker/model-aliases.ts](src/services/worker/model-aliases.ts)
- [tests/gemini_provider.test.ts](tests/gemini_provider.test.ts)
- [tests/worker/claude-provider-assistant-frames.test.ts](tests/worker/claude-provider-assistant-frames.test.ts)
- [tests/worker/model-aliases.test.ts](tests/worker/model-aliases.test.ts)
- [tests/worker/openai-compatible-init-response.test.ts](tests/worker/openai-compatible-init-response.test.ts)
- [tests/worker/openai-compatible-summary-tier.test.ts](tests/worker/openai-compatible-summary-tier.test.ts)
- [tests/worker/rate-limit-store.test.ts](tests/worker/rate-limit-store.test.ts)
- [tests/worker/sync/mutation-sites.test.ts](tests/worker/sync/mutation-sites.test.ts)
- [tests/worker/sync/sync-apply.test.ts](tests/worker/sync/sync-apply.test.ts)

</details>



This page documents the AI agent provider selection logic, error classification workflows, rate limiting controls, and fallback mechanisms implemented in `claude-mem`. It covers `ClaudeProvider`, `GeminiProvider`, `OpenRouterProvider`, and the shared resilience infrastructure (`RateLimitStore`, `ClassifiedProviderError`).

---

## 1. Provider Architecture and Selection Logic

The worker service supports multiple execution providers that process session queues and generate structured observations and summaries. Selection is evaluated dynamically when a generator task is initialized via `SessionRoutes.ensureGeneratorRunning()` `[src/services/worker/http/routes/SessionRoutes.ts:69-74]()`.

The available providers and their underlying runtimes are structured as follows:

| Agent Name | Class | Transport / SDK | Session Identity Pattern |
|---|---|---|---|
| Claude (Default) | `ClaudeProvider` | `@anthropic-ai/claude-agent-sdk` subprocess `[src/services/worker/ClaudeProvider.ts:27-28]()` | Captured from SDK `message.session_id` |
| Gemini | `GeminiProvider` | REST API (`v1beta/models`) `[src/services/worker/GeminiProvider.ts:17-17]()` | Synthetic: `gemini-{contentSessionId}-{timestamp}` |
| OpenRouter | `OpenRouterProvider` | OpenAI-compatible REST API `[src/services/worker/OpenRouterProvider.ts:3-25]()` | Synthetic: `openrouter-{contentSessionId}-{timestamp}` |

### Provider Routing Control Flow

**Figure 1: Provider selection logic across SessionRoutes and provider modules**

```mermaid
flowchart TD
    A["SessionRoutes.ensureGeneratorRunning"] --> B{"isOpenRouterSelected()?"}
    B -- "yes" --> C{"isOpenRouterAvailable()?"}
    C -- "yes" --> D["OpenRouterProvider.startSession"]
    C -- "no" --> E["ClaudeProvider.startSession"]
    B -- "no" --> F{"isGeminiSelected()?"}
    F -- "yes" --> G{"isGeminiAvailable()?"}
    G -- "yes" --> H["GeminiProvider.startSession"]
    G -- "no" --> E
```

Sources: `[src/services/worker/http/routes/SessionRoutes.ts:69-74]`, `[src/services/worker/ClaudeProvider.ts:166-170]`, `[src/services/worker/GeminiProvider.ts:139-147]`, `[src/services/worker/OpenAICompatibleProvider.ts:139-147]`

---

## 2. Error Classification and Recovery

When an agent query fails, the error is passed through provider-specific classification functions (`classifyClaudeError`, `classifyGeminiError`, or `classifyOpenRouterError`) which wrap the underlying exception into a `ClassifiedProviderError` instance `[src/services/worker/ClaudeProvider.ts:64-78]`, `[src/services/worker/GeminiProvider.ts:25-31]`, `[src/services/worker/OpenRouterProvider.ts:73-79]`.

Errors are categorized into specific semantic kinds:
*   `setup_required`: Missing CLI executables (`ENOENT`), outdated binaries, or unconfigured local paths `[src/services/worker/ClaudeProvider.ts:68-78]()`.
*   `auth_invalid`: HTTP 401/403 status codes, invalid or expired API keys, or missing credentials `[src/services/worker/ClaudeProvider.ts:80-90]`, `[src/services/worker/GeminiProvider.ts:56-68]`, `[src/services/worker/OpenRouterProvider.ts:143-148]()`.
*   `rate_limit`: HTTP 429 status codes or provider rate limit signals, carrying optional `retryAfterMs` metadata `[src/services/worker/ClaudeProvider.ts:101-104]`, `[src/services/worker/GeminiProvider.ts:49-54]`, `[src/services/worker/OpenRouterProvider.ts:136-141]()`.
*   `quota_exhausted`: Allowance depletion, insufficient credits, or key limit exceedance markers `[src/services/worker/ClaudeProvider.ts:106-109]`, `[src/services/worker/GeminiProvider.ts:41-47]`, `[src/services/worker/OpenRouterProvider.ts:119-134]()`.
*   `transient`: Server overloads (HTTP 529, `OverloadedError`), upstream gateway errors (HTTP 5xx), or network dropouts `[src/services/worker/ClaudeProvider.ts:92-100]`, `[src/services/worker/GeminiProvider.ts:78-90]`, `[src/services/worker/OpenRouterProvider.ts:157-165]()`.
*   `unrecoverable`: Bad requests (HTTP 400), prompt length overflow, or unsupported parameter injections (such as leaked `CLAUDE_CODE_EFFORT_LEVEL` environments) `[src/services/worker/ClaudeProvider.ts:111-151]`, `[src/services/worker/GeminiProvider.ts:70-76]`, `[src/services/worker/OpenRouterProvider.ts:150-155]()`.

### Error Classification and Handling Flow

**Figure 2: Error classification and response handling pipeline**

```mermaid
flowchart TD
    A["Provider.query()"] --> B{"Exception Thrown?"}
    B -- "yes" --> C{"Provider Type?"}
    C -- "Claude" --> D["classifyClaudeError()"]
    C -- "Gemini" --> E["classifyGeminiError()"]
    C -- "OpenRouter" --> F["classifyOpenRouterError()"]
    D & E & F --> G["ClassifiedProviderError"]
    G --> H{"Error Kind?"}
    H -- "setup_required / auth_invalid / unrecoverable" --> I["Halt Generator / Surface Error"]
    H -- "transient / rate_limit" --> J["Apply Retry / Backoff Strategy"]
    H -- "quota_exhausted" --> K["Trigger Quota Abort / Usage Limit Hit"]
```

Sources: `[src/services/worker/ClaudeProvider.ts:64-155]`, `[src/services/worker/GeminiProvider.ts:25-97]`, `[src/services/worker/OpenRouterProvider.ts:73-165]`, `[src/services/worker/provider-errors.ts:1-10]`

---

## 3. Rate Limiting and Quota-Aware Abort

The `RateLimitStore` singleton tracks live subscription quota states emitted by agent execution streams (such as `SDKRateLimitEvent` messages) `[src/services/worker/RateLimitStore.ts:39-102]()`. 

### Quota Evaluation
*   **Window Buckets:** Tracks usage across rolling windows (`five_hour`, `seven_day`, `seven_day_opus`, `seven_day_sonnet`, and `overage`) `[src/services/worker/RateLimitStore.ts:32-37]()`.
*   **Threshold Enforcement:** `shouldAbortForQuota()` inspects active utilization against window-specific thresholds (e.g., `0.95` for `five_hour`) to abort background observation work before exhausting quotas required for interactive agent tasks `[src/services/worker/RateLimitStore.ts:174-185]()`.
*   **Authentication Exemption:** API key users (`isApiKeyAuth`) are exempt from utilization-based background aborts because they authorize explicit per-call costs, whereas subscription/OAuth users (`cli`) are restricted by quota boundaries `[src/services/worker/RateLimitStore.ts:27-29]()`.

Sources: `[src/services/worker/RateLimitStore.ts:1-185]`, `[tests/worker/rate-limit-store.test.ts:25-192]`

---

## 4. Fallback Mechanisms and Resilience

When agents encounter unrecoverable states or fail to produce valid structures, the system implements specific mitigation paths:

*   **Synthetic ID Re-use:** When in-memory sessions restart, `OpenAICompatibleProvider` and `ClaudeProvider` check persistent SQLite records via `dbManager.getSessionById()` to reuse established `memory_session_id` strings and prevent downstream sync drift `[src/services/worker/OpenAICompatibleProvider.ts:149-165]()`.
*   **Prompt Repair and Requeuing:** If prompt synchronization or memory registration encounters identifier gaps, `SessionStore` methods (`updateMemorySessionId`, `requeuePromptSync`) bump revision numbers and regenerate outbox sync mutations safely `[tests/worker/sync/mutation-sites.test.ts:125-154]()`.
*   **Subprocess Supervision:** `ClaudeProvider` coordinates with `process-registry.ts` to track PIDs, ensuring orphaned agent subprocesses are reaped cleanly upon worker termination or abnormal crash recovery `[src/services/worker/ClaudeProvider.ts:14-18]()`.

Sources: `[src/services/worker/OpenAICompatibleProvider.ts:139-165]`, `[tests/worker/sync/mutation-sites.test.ts:125-154]`, `[src/services/worker/ClaudeProvider.ts:14-18]`

---

# Page: Prompt Generation and Context

# Prompt Generation and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sdk/hardened-options.ts](src/sdk/hardened-options.ts)
- [src/sdk/parser.ts](src/sdk/parser.ts)
- [src/sdk/prompts.ts](src/sdk/prompts.ts)
- [src/utils/observer-audit.ts](src/utils/observer-audit.ts)
- [tests/sdk/hardened-options-thinking.test.ts](tests/sdk/hardened-options-thinking.test.ts)
- [tests/sdk/parse-summary.test.ts](tests/sdk/parse-summary.test.ts)
- [tests/sdk/parser.test.ts](tests/sdk/parser.test.ts)
- [tests/sdk/pg-isolation.ts](tests/sdk/pg-isolation.ts)
- [tests/sdk/prompts.test.ts](tests/sdk/prompts.test.ts)
- [tests/security/observer-tool-enforcement.test.ts](tests/security/observer-tool-enforcement.test.ts)

</details>



This page documents how prompts are assembled before being sent to AI agents in `claude-mem`. It covers the prompt-building functions in `src/sdk/prompts.ts`, the role of `ModeConfig` in parameterizing prompt content, the XML schema the prompts instruct agents to produce, the context generation pipeline, and the SDK hardened security options implemented in `src/sdk/hardened-options.ts`.

---

## Overview

All agent communication flows through `src/sdk/prompts.ts` [src/sdk/prompts.ts:1-3](). It exports pure functions targeting distinct interaction types in an agent's lifecycle:

| Function | Trigger | Purpose |
|---|---|---|
| `buildInitPrompt` | First user prompt in a session (`promptNumber === 1`) | Initializes the agent with system identity, output format, and the first user request [src/sdk/prompts.ts:64-90](). |
| `buildObservationPrompt` | Each tool use event arriving from the queue | Delivers a single tool call/result pair to the agent with automatic field truncation and image payload stripping [src/sdk/prompts.ts:121-184](). |
| `buildSummaryPrompt` | Session-end / `summarize` hook | Requests a structured session summary from the agent [src/sdk/prompts.ts:5](), [src/sdk/prompts.ts:157](). |

Every function except `buildObservationPrompt` accepts a `ModeConfig` argument, which injects mode-specific text blocks into the prompt body. `buildObservationPrompt` is mode-agnostic because it only wraps raw tool data.

**Sources:** [src/sdk/prompts.ts:1-196]()

---

## ModeConfig as a Prompt Template System

Rather than hard-coding prompt text, the prompt builders pull human-readable sections from `mode.prompts.*` fields and valid observation type IDs from `mode.observation_types` [src/sdk/prompts.ts:24-62]().

**Key `mode.prompts` fields referenced in prompts:**

| Field | Used In |
|---|---|
| `system_identity` | Init |
| `observer_role` | Init |
| `spatial_awareness` | Init |
| `recording_focus` | Init |
| `skip_guidance` | Init |
| `output_format_header` | Init |
| `type_guidance` | Init (inside XML comment) |
| `field_guidance` | Init (inside XML comment) |
| `concept_guidance` | Init (inside XML comment) |
| `footer` | Init |
| `header_memory_start` | Init |
| `header_summary_checkpoint` | Summary |
| `summary_instruction` | Summary |
| `summary_context_label` | Summary |
| `summary_format_instruction` | Summary |

The list of valid observation type IDs is rendered directly into the `<type>` XML element as a pipe-delimited enumeration: `[ type_a | type_b | ... ]` [src/sdk/prompts.ts:28]().

**Sources:** [src/sdk/prompts.ts:24-83](), [src/sdk/prompts.ts:157-196]()

---

## Prompt Function Details

### `buildInitPrompt`
**Signature:** `buildInitPrompt(project, sessionId, userPrompt, mode, priorContext): string` [src/sdk/prompts.ts:64-70]()

This prompt establishes the agent's role from scratch. The agent is positioned as a passive observer. The user's first request is embedded in an `<observed_from_primary_session>` wrapper [src/sdk/prompts.ts:67-77](). It also supports `wrapPriorContext` when an observer generation starts partway through a session (e.g., after a recycle) [src/sdk/prompts.ts:92-118]().

### `buildObservationPrompt`
**Signature:** `buildObservationPrompt(obs: Observation): string` [src/sdk/prompts.ts:121]()

Both `tool_input` and `tool_output` are parsed from their stored JSON strings before re-serializing. To prevent context window overflow from oversized tool outputs (such as a 130k-char file read reported in issue #2468), fields exceeding `OBS_PROMPT_FIELD_MAX_CHARS` (16,000 characters) are truncated using a head-tail split (60% head, 30% tail, 10% elision marker) [src/sdk/prompts.ts:121-140](). Additionally, base64 image payloads (e.g., screenshots from browser tools) are stripped using `stripImagePayloads` to prevent token bloat across message history replays [src/sdk/prompts.ts:142-184]().

### `buildSummaryPrompt`
**Signature:** `buildSummaryPrompt(session: SDKSession, mode: ModeConfig): string` [src/sdk/prompts.ts:157]()

The `session.last_assistant_message` is injected verbatim as context [src/sdk/prompts.ts:175](). The prompt includes a `SUMMARY_MODE_MARKER` ("MODE SWITCH: PROGRESS SUMMARY") which helps detect summary turns [src/sdk/prompts.ts:5](), [src/sdk/prompts.ts:165](). It strictly mandates the use of the `<summary>` root tag and warns against using `<observation>` tags during the summary phase [src/sdk/prompts.ts:167-169]().

**Sources:** [src/sdk/prompts.ts:1-196]()

---

## Data Flow: From Queue to Prompt

The following diagram illustrates the flow from tool execution to structured memory extraction, bridging Natural Language Space and Code Entity Space.

Title: "Memory Extraction Pipeline"
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        SessionManager["SessionManager\n(src/services/worker/SessionManager.ts)"]
        ResponseProcessor["ResponseProcessor (agents/index.ts)"]
        PromptsModule["src/sdk/prompts.ts"]
        ParserModule["src/sdk/parser.ts"]
        OACompatible["OpenAICompatibleProvider\n(src/services/worker/OpenAICompatibleProvider.ts)"]
        SessionStore["SessionStore\n(src/services/sqlite/SessionStore.ts)"]
    end

    subgraph "Natural Language Space"
        UserPrompt["User Prompt\n(Natural Language)"]
        ObservationXML["Observation XML\n(Structured Text)"]
        SummaryXML["Summary XML\n(Structured Text)"]
    end

    SessionManager -->|"buildInitPrompt()"| PromptsModule
    PromptsModule -->|"Prompt String"| OACompatible
    OACompatible -->|"Response Text"| ResponseProcessor
    ResponseProcessor -->|"parseAgentXml()"| ParserModule
    ParserModule -->|"ParsedObservation[]"| ResponseProcessor
    ResponseProcessor -->|"updateMemorySessionId()"| SessionStore
```

**Sources:** [src/services/worker/OpenAICompatibleProvider.ts:96-106](), [src/sdk/prompts.ts:1-155](), [src/sdk/parser.ts:41-85](), [src/services/worker/OpenAICompatibleProvider.ts:88-93]()

---

## XML Output Schema and Parsing

The agent is expected to respond with `<observation>` blocks [src/sdk/parser.ts:15-24](). The parser handles fence stripping (e.g., ` ```xml `) to ensure robust extraction even when agents wrap XML in markdown [src/sdk/parser.ts:10-13](), [src/sdk/parser.ts:46]().

### Observation Schema
```xml
<observation>
  <type>string</type>           <!-- bugfix | discovery | refactor | etc -->
  <title>string</title>
  <subtitle>string</subtitle>
  <facts><fact>string</fact></facts>
  <narrative>string</narrative>
  <concepts><concept>string</concept></concepts>
  <files_read><file>string</file></files_read>
  <files_modified><file>string</file></files_modified>
</observation>
```

The parser performs "ghost observation" filtering, rejecting blocks where all content fields (title, narrative, facts, concepts) are empty [src/sdk/parser.ts:130-136]().

### Summary Schema
For summary prompts, the expected schema is [src/sdk/parser.ts:26-35]():

```xml
<summary>
  <request>string</request>
  <investigated>string</investigated>
  <learned>string</learned>
  <completed>string</completed>
  <next_steps>string</next_steps>
  <notes>string</notes>
</summary>
```

The parser also supports a `<skip_summary reason="..."/>` tag, allowing the agent to decline a summary if no meaningful work occurred [src/sdk/parser.ts:48-64]().

**Sources:** [src/sdk/parser.ts:1-214]()

---

## Interface Contracts

The data structures in `src/sdk/prompts.ts` define the contract between the worker service and the prompt generation logic.

**`Observation`** [src/sdk/prompts.ts:7-14]()

| Field | Type | Notes |
|---|---|---|
| `id` | `number` | Database row ID |
| `tool_name` | `string` | Name of the tool called (e.g., `bash`, `read_file`) |
| `tool_input` | `string` | JSON-serialized input parameters |
| `tool_output` | `string` | JSON-serialized output result |
| `created_at_epoch`| `number` | Timestamp of the tool execution |
| `cwd` | `string?` | Working directory at time of call |

**`SDKSession`** [src/sdk/prompts.ts:16-22]()

| Field | Type | Notes |
|---|---|---|
| `id` | `number` | Database ID of the session |
| `memory_session_id` | `string \| null` | UUID used for memory persistence |
| `project` | `string` | Project name/context |
| `user_prompt` | `string` | The originating user request |
| `last_assistant_message` | `string?` | Used for summary context generation |

**Sources:** [src/sdk/prompts.ts:7-22]()

---

## Provider-Specific Context Management

While the prompt templates are shared, `OpenAICompatibleProvider` handles the multi-turn session lifecycle for providers like Gemini and OpenRouter, managing the conversation history array [src/services/worker/OpenAICompatibleProvider.ts:31-38]().

Title: "Provider Interaction Flow"
```mermaid
graph TD
    subgraph "Provider Implementation Space"
        OACompatible["OpenAICompatibleProvider\n(src/services/worker/OpenAICompatibleProvider.ts)"]
        Prompts["src/sdk/prompts.ts"]
    end

    OACompatible -->|"buildInitPrompt()"| Prompts
    OACompatible -->|"buildObservationPrompt()"| Prompts
    OACompatible -->|"buildSummaryPrompt()"| Prompts
    OACompatible -->|"query(history)"| HTTP["HTTP Request to Provider"]
```

The provider maintains `session.conversationHistory`, appending the user prompts (observations/summaries) and assistant responses to preserve context across the message loop [src/services/worker/OpenAICompatibleProvider.ts:100-105](), [src/services/worker/OpenAICompatibleProvider.ts:166-170]().

**Sources:** [src/services/worker/OpenAICompatibleProvider.ts:31-180]()

---

## SDK Hardened Options and Security Lockdown

To enforce the security invariant that Observer and KnowledgeAgent sessions have **no tool access**, `src/sdk/hardened-options.ts` constructs a defense-in-depth `Options` object for SDK `query()` calls [src/sdk/hardened-options.ts:1-46](). 

### Threat Model and Enforcement Layers
The system prompt asserts "You do not have access to tools", but defense-in-depth is enforced across multiple layers:
- **Belt (`tools: []`)**: Disables all built-in tools on the SDK path [src/sdk/hardened-options.ts:15-17]().
- **Empty Allow (`allowedTools: []`)**: Ensures nothing is auto-approved [src/sdk/hardened-options.ts:18]().
- **Suspenders (`disallowedTools`)**: Explicit deny list covering 14 sensitive tools, including `Bash`, `Read`, `Write`, `Edit`, `SendMessage`, and `ListAgents` [src/sdk/hardened-options.ts:21](), [src/sdk/hardened-options.ts:61-76]().
- **Braces (`permissionMode: 'dontAsk'`)**: Denies permissions automatically if not pre-approved [src/sdk/hardened-options.ts:22]().
- **Backstop (`canUseTool`)**: Rejects every tool invocation, logs a warning, and writes an entry to an append-only audit trail via `src/utils/observer-audit.ts` [src/sdk/hardened-options.ts:24-25](), [src/utils/observer-audit.ts:26-102]().
- **Isolation**: Jails `cwd` to `OBSERVER_SESSIONS_DIR`, sets `mcpServers: {}`, `settingSources: []`, `strictMcpConfig: true`, and `additionalDirectories: []` [src/sdk/hardened-options.ts:26-29]().

**Sources:** [src/sdk/hardened-options.ts:1-175](), [src/utils/observer-audit.ts:1-102]()

---

# Page: Response Processing and Storage

# Response Processing and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sdk/output-classifier.ts](src/sdk/output-classifier.ts)
- [src/sdk/parser.ts](src/sdk/parser.ts)
- [src/sdk/prompts.ts](src/sdk/prompts.ts)
- [src/services/worker/session/GeneratorExitHandler.ts](src/services/worker/session/GeneratorExitHandler.ts)
- [tests/sdk/output-classifier.test.ts](tests/sdk/output-classifier.test.ts)
- [tests/sdk/parse-summary.test.ts](tests/sdk/parse-summary.test.ts)
- [tests/sdk/parser.test.ts](tests/sdk/parser.test.ts)
- [tests/sdk/pg-isolation.ts](tests/sdk/pg-isolation.ts)
- [tests/sdk/prompts.test.ts](tests/sdk/prompts.test.ts)
- [tests/worker/agents/response-processor.test.ts](tests/worker/agents/response-processor.test.ts)
- [tests/worker/poison-respawn.test.ts](tests/worker/poison-respawn.test.ts)

</details>



This page describes how `claude-mem` converts raw XML text produced by AI agents into structured records that are stored in SQLite, indexed in ChromaDB, and broadcast to connected web UI clients. It covers the `ResponseProcessor`, the `parser` module, and the recovery mechanisms for poisoned or invalid agent outputs.

For how prompts are constructed that cause agents to emit this XML, see [3.3.2 Prompt Generation and Context](). For how agents are selected and how they stream responses, see [3.3.1 Agent Selection and Fallback]().

---

## Pipeline Overview

Every agent implementation (Claude, Gemini, OpenRouter) delegates post-response work to a central orchestrator: `processAgentResponse` in [src/services/worker/agents/ResponseProcessor.ts:22-33](). This function handles the transition from unstructured agent text to persistent system state.

**Diagram: Response Processing Pipeline**

```mermaid
flowchart TD
  A["Agent yields text response"]
  B["processAgentResponse()"]
  C["parseAgentXml()"]
  D["sessionStore.ensureMemorySessionIdRegistered()"]
  E["sessionStore.storeObservations()"]
  F["sessionManager.confirmClaimedMessages()"]
  G["dbManager.getChromaSync().syncObservation()"]
  H["broadcastObservation()"]
  I["dbManager.getChromaSync().syncSummary()"]
  J["broadcastSummary()"]
  K["updateFolderClaudeMdFiles()"]
  L["updateCursorContextForProject()"]
  M["notifyTelegram()"]

  A --> B
  B --> C
  B --> D
  B --> E
  E --> F
  E --> G
  E --> H
  E --> I
  E --> J
  G --> K
  I --> L
  E --> M
```

Sources: [src/services/worker/agents/ResponseProcessor.ts:22-205](), [src/services/worker/agents/ResponseProcessor.ts:222-240]()

---

## XML Parsing

The `parser` module extracts structured data from agent responses using regex-based scanning. It supports both `<observation>` blocks for granular tool-use tracking and `<summary>` blocks for session-level progress.

### ParsedObservation

`parseObservationBlocks()` in [src/sdk/parser.ts:91-176]() scans for every `<observation>...</observation>` block.

| Field | XML element | Type | Notes |
|---|---|---|---|
| `type` | `<type>` | `string` | Validated against `ModeConfig.observation_types`; falls back to first valid type [src/sdk/parser.ts:109-121]() |
| `title` | `<title>` | `string \| null` | [src/sdk/parser.ts:101]() |
| `subtitle` | `<subtitle>` | `string \| null` | [src/sdk/parser.ts:102]() |
| `facts` | `<facts><fact>...` | `string[]` | [src/sdk/parser.ts:104]() |
| `narrative` | `<narrative>` | `string \| null` | [src/sdk/parser.ts:103]() |
| `concepts` | `<concepts><concept>...` | `string[]` | Observation type is removed from concepts to prevent redundancy [src/sdk/parser.ts:123-130]() |
| `files_read` | `<files_read><file>...` | `string[]` | [src/sdk/parser.ts:106]() |
| `files_modified` | `<files_modified><file>...` | `string[]` | [src/sdk/parser.ts:107]()

Sources: [src/sdk/parser.ts:15-24](), [src/sdk/parser.ts:91-176]()

### ParsedSummary and Skip Signals

`parseAgentXml()` in [src/sdk/parser.ts:45-89]() detects two types of summary-related content:

1. **Skip signal**: Detects `<skip_summary reason="..."/>`, returning a summary object with `skipped: true` [src/sdk/parser.ts:52-68]().
2. **Summary block**: Extracts fields like `request`, `investigated`, and `learned` via `parseSummaryBlock()` [src/sdk/parser.ts:178-193]().

Sources: [src/sdk/parser.ts:26-35](), [src/sdk/parser.ts:178-193]()

---

## Validation and Recovery

The processor implements safeguards against model hallucinations and quota limits.

### Quota and Invalid Output Handling
If an agent returns non-XML output (prose or garbage), the system resets the `consecutiveInvalidOutputs` counter and evaluates the content [tests/worker/poison-respawn.test.ts:64-94]().
- **Quota Limits**: If the output is classified as a quota-limit prose (e.g., provider errors), the generator is paused, and messages are reset to pending [tests/worker/poison-respawn.test.ts:126-158](). This is handled by `handleGeneratorExit` in [src/services/worker/session/GeneratorExitHandler.ts:28-67]().
- **Benign Prose**: Ordinary non-XML output is confirmed as a no-op batch, resetting respawn debt to prevent infinite loops [tests/worker/poison-respawn.test.ts:64-94]().

### Non-XML Classification
The system uses `classifyObserverOutput` and `previewOutput` to diagnose why a model failed to produce valid XML [src/sdk/output-classifier.ts:40-50](). If the output is benign prose or an idle response, the system calls `sessionManager.confirmClaimedMessages()` to clear the queue [tests/worker/poison-respawn.test.ts:86-87](). Specific functions like `isQuotaLimitedObserverOutput` [src/sdk/output-classifier.ts:57-84](), `isAuthFailureObserverOutput` [src/sdk/output-classifier.ts:124-157](), and `isContextOverflowObserverOutput` [src/sdk/output-classifier.ts:103-121]() are used to detect specific types of non-XML output that require special handling.

Sources: [src/sdk/output-classifier.ts:40-50](), [src/sdk/output-classifier.ts:57-84](), [src/sdk/output-classifier.ts:103-121](), [src/sdk/output-classifier.ts:124-157](), [tests/worker/poison-respawn.test.ts:64-94](), [tests/worker/poison-respawn.test.ts:126-158](), [src/services/worker/session/GeneratorExitHandler.ts:28-67]()

---

## Storage and Data Integrity

The `storeObservations()` method in `SessionStore` commits the parsed data to the SQLite database.

### Claim-Confirm Pattern
To ensure no observation is lost during a crash, the system uses a claim-confirm pattern:
1. **Claim**: Messages are claimed from the buffer and marked as `processing` in `SessionMessageBuffer`.
2. **Confirm**: Only after successful DB storage does `processAgentResponse` call `sessionManager.confirmClaimedMessages()` to delete them from the queue [tests/worker/poison-respawn.test.ts:86-87]().
3. **Rollback**: If `memorySessionId` is not yet captured, messages are reset to `pending` via `sessionManager.resetProcessingToPending()` to be retried in the next generator pass [tests/worker/poison-respawn.test.ts:150-151]().

### Subagent Attribution
Observations are labeled with `agent_type` and `agent_id` (e.g., `claude-code` or specific subagent IDs). These values are carried from the `ActiveSession` state [src/services/worker/agents/ResponseProcessor.ts:118-122]().

Sources: [src/services/worker/agents/ResponseProcessor.ts:110-144](), [src/services/worker/SessionManager.ts:151-181](), [tests/worker/poison-respawn.test.ts:86-87](), [tests/worker/poison-respawn.test.ts:150-151]()

---

## Code Entity Map

**Diagram: Natural Language to Code Entity Mapping**

```mermaid
graph TD
  subgraph "Natural Language Concept"
    N1["XML Extraction"]
    N2["Data Persistence"]
    N3["Recovery Logic"]
    N4["UI Updates"]
    N5["Image Payload Stripping"]
    N6["Oversized Field Truncation"]
  end

  subgraph "Code Entity (src/)"
    C1["parseAgentXml()"]
    C2["SessionStore.storeObservations()"]
    C3["processAgentResponse()"]
    C4["broadcastObservation()"]
    C5["stripImagePayloads()"]
    C6["truncateObservationField()"]
  end

  N1 --- C1
  N2 --- C2
  N3 --- C3
  N4 --- C4
  N5 --- C5
  N6 --- C6
```

Sources: [src/sdk/parser.ts:45](), [src/services/worker/agents/ResponseProcessor.ts:22](), [src/services/worker/agents/ObservationBroadcaster.ts:19](), [src/sdk/prompts.ts:171](), [src/sdk/prompts.ts:200]()

**Diagram: Response Logic Flow**

```mermaid
graph TD
  subgraph "src/services/worker/agents/ResponseProcessor.ts"
    R1["processAgentResponse()"]
    R2["classifyObserverOutput()"]
    R3["syncAndBroadcast()"]
  end

  subgraph "src/sdk/output-classifier.ts"
    OC1["classifyObserverOutput()"]
    OC2["isQuotaLimitedObserverOutput()"]
    OC3["isAuthFailureObserverOutput()"]
    OC4["isContextOverflowObserverOutput()"]
  end

  subgraph "src/services/worker/SessionManager.ts"
    S1["confirmClaimedMessages()"]
    S2["resetProcessingToPending()"]
  end

  subgraph "src/services/worker/session/GeneratorExitHandler.ts"
    GEH1["handleGeneratorExit()"]
  end

  R1 -- "Raw Agent Output" --> OC1
  OC1 -- "Classify Output" --> R2
  R2 -- "Quota Limited" --> OC2
  R2 -- "Auth Failure" --> OC3
  R2 -- "Context Overflow" --> OC4
  OC2 --> S2
  OC3 --> S2
  OC4 --> S2
  S2 -- "Aborts Generator" --> GEH1
  R1 -- "Valid XML" --> S1
  R1 -- "Persistence & Broadcast" --> R3
```

Sources: [src/services/worker/agents/ResponseProcessor.ts:22-144](), [src/services/worker/SessionManager.ts:151-181](), [src/sdk/output-classifier.ts:40-50](), [src/sdk/output-classifier.ts:57-84](), [src/sdk/output-classifier.ts:103-121](), [src/sdk/output-classifier.ts:124-157](), [src/services/worker/session/GeneratorExitHandler.ts:28-67]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/worker/DatabaseManager.ts](src/services/worker/DatabaseManager.ts)
- [src/types/database.ts](src/types/database.ts)
- [tests/fk-constraint-fix.test.ts](tests/fk-constraint-fix.test.ts)
- [tests/session_id_usage_validation.test.ts](tests/session_id_usage_validation.test.ts)
- [tests/sqlite/session-store-migrations.test.ts](tests/sqlite/session-store-migrations.test.ts)
- [tests/sqlite/session-store-synced-at.test.ts](tests/sqlite/session-store-synced-at.test.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts)
- [tests/worker/sync/outbox-growth.test.ts](tests/worker/sync/outbox-growth.test.ts)
- [tests/worker/sync/session-identity-is-stable.test.ts](tests/worker/sync/session-identity-is-stable.test.ts)

</details>



## Purpose and Scope

The Database Layer implements a **dual-database architecture** combining SQLite for structured data storage and ChromaDB for vector-based semantic search. This layer provides persistent storage for sessions, observations, summaries, and user prompts, with automatic synchronization between SQL and vector stores. It serves as the foundation for the system's memory persistence, allowing AI agents to recall context across disparate sessions.

The layer is managed primarily by the `DatabaseManager` [src/services/worker/DatabaseManager.ts:13-121](), which orchestrates the initialization of the SQLite `SessionStore` [src/services/sqlite/SessionStore.js:3-5]() and the vector-based `ChromaSync` [src/services/worker/DatabaseManager.ts:6-6]() (if enabled).

For information about search strategies and the 3-layer workflow, see [Search and Timeline System](#3.5). For details on context generation using database queries, see [Context Generation](#3.7).

**Sources:** [src/services/worker/DatabaseManager.ts:13-121](), [src/services/sqlite/SessionStore.js:3-5](), [src/services/worker/DatabaseManager.ts:6-6]()

---

## Architecture Overview

The database layer consists of three primary components working together to bridge Natural Language Space (observations/summaries) with Code Entity Space (projects/files):

```mermaid
graph TD
    subgraph "Worker Service"
        DBM["DatabaseManager"]
    end
    
    subgraph "SQLite Database (claude-mem.db)"
        DB[("bun:sqlite Database")]
        SS["SessionStore"]
        SSearch["SessionSearch"]
    end
    
    subgraph "ChromaDB Vector Store"
        CS["ChromaSync"]
        VDB[("Chroma Collection")]
    end
    
    subgraph "Core SQLite Tables"
        T1["sdk_sessions"]
        T2["observations"]
        T3["session_summaries"]
        T4["user_prompts"]
        T5["sync_outbox"]
        T6["schema_versions"]
    end
    
    DBM -- "initializes" --> DB
    DBM -- "new SessionStore(DB)" --> SS
    DBM -- "new SessionSearch(DB)" --> SSearch
    DBM -- "new ChromaSync('claude-mem')" --> CS
    
    SS -- "manages" --> T1
    SS -- "manages" --> T2
    SS -- "manages" --> T3
    SS -- "manages" --> T4
    SS -- "manages" --> T5
    SS -- "manages" --> T6
    
    SSearch -- "queries" --> T1
    SSearch -- "queries" --> T2
    SSearch -- "queries" --> T3
    SSearch -- "queries" --> T4
    
    CS -- "syncs data from" --> T2
    CS -- "syncs data from" --> T3
    CS -- "stores vectors in" --> VDB
    
    T1 -- "FK: memory_session_id" --> T2
    T1 -- "FK: memory_session_id" --> T3
    T1 -- "FK: content_session_id" --> T4
```
**Title: Database Layer Components and Interactions**

**Sources:** [src/services/worker/DatabaseManager.ts:13-121](), [src/services/sqlite/SessionStore.js:3-5](), [src/services/worker/DatabaseManager.ts:4-4](), [src/services/worker/DatabaseManager.ts:6-6]()

---

## Dual-Database Strategy

SQLite serves as the **authoritative source** with ACID guarantees, foreign key constraints, and complex filtering. ChromaDB provides **semantic search** via vector embeddings.

| Feature | SQLite | ChromaDB |
|---------|--------|----------|
| Structured filters | ✓ Date ranges, types, project | ✗ Metadata-only (limited) |
| Semantic search | ✗ FTS5 not used | ✓ Vector similarity |
| Foreign keys | ✓ `ON DELETE CASCADE`, `ON UPDATE CASCADE` | ✗ N/A |
| ACID transactions | ✓ | ✗ Eventual consistency |
| Source of truth | ✓ | ✗ Rebuildable via Backfill |

**Query routing:**
- **Filter-only** (date ranges, types, files) → Direct SQLite query via `SessionSearch` [src/services/worker/DatabaseManager.ts:39-39]().
- **Semantic** (query text) → `ChromaSync` interacts with `ChromaMcpManager` to find similar vectors.
- **Hybrid** → Results from ChromaDB are joined with SQLite structured filters to ensure project and session scoping.

**Sources:** [src/services/worker/DatabaseManager.ts:39-39]()

---

## SQLite Schema

### Core Tables

The `SessionStore` initializes and maintains the following schema structure, bridging user actions to stored memories:

```mermaid
erDiagram
    sdk_sessions {
        INTEGER id PK "Internal DB ID"
        TEXT content_session_id UK "Stable External ID (e.g., from Claude Code)"
        TEXT memory_session_id UK "Internal Agent ID (FK parent for observations/summaries)"
        TEXT project
        TEXT platform_source "e.g., 'claude', 'cursor'"
        TEXT user_prompt "Initial prompt for the session"
        TEXT custom_title "User-defined session title"
        TEXT status "active, completed, failed"
        INTEGER started_at_epoch
        INTEGER completed_at_epoch
        INTEGER worker_port "Port of the worker managing this session"
        INTEGER prompt_counter "Number of prompts in session"
    }

    observations {
        INTEGER id PK
        TEXT memory_session_id FK "REFERENCES sdk_sessions(memory_session_id) ON DELETE CASCADE ON UPDATE CASCADE"
        TEXT project
        TEXT type "e.g., 'discovery', 'tool_use', 'bugfix'"
        TEXT title
        TEXT subtitle
        TEXT narrative
        TEXT facts "JSON array of facts"
        TEXT concepts "JSON array of concepts"
        TEXT files_read "JSON array of files read"
        TEXT files_modified "JSON array of files modified"
        TEXT content_hash "For deduplication"
        INTEGER prompt_number
        INTEGER discovery_tokens
        TEXT created_at
        INTEGER created_at_epoch
        TEXT synced_at "Timestamp for cloud sync"
        TEXT origin_device_id "Origin device for cloud sync"
        TEXT origin_local_id "Local ID for cloud sync"
        TEXT sync_rev "Revision for cloud sync"
    }

    session_summaries {
        INTEGER id PK
        TEXT memory_session_id FK "REFERENCES sdk_sessions(memory_session_id) ON DELETE CASCADE ON UPDATE CASCADE"
        TEXT project
        TEXT request
        TEXT investigated
        TEXT learned
        TEXT completed
        TEXT next_steps
        TEXT files_read
        TEXT files_edited
        TEXT notes
        INTEGER prompt_number
        INTEGER discovery_tokens
        TEXT merged_into_project
        TEXT created_at
        INTEGER created_at_epoch
        TEXT synced_at "Timestamp for cloud sync"
        TEXT origin_device_id "Origin device for cloud sync"
        TEXT origin_local_id "Local ID for cloud sync"
        TEXT sync_rev "Revision for cloud sync"
    }

    user_prompts {
        INTEGER id PK
        INTEGER session_db_id FK "REFERENCES sdk_sessions(id) ON DELETE CASCADE"
        TEXT content_session_id FK "REFERENCES sdk_sessions(content_session_id) ON DELETE CASCADE"
        INTEGER prompt_number
        TEXT prompt_text
        TEXT project
        TEXT platform_source
        TEXT created_at
        INTEGER created_at_epoch
        TEXT synced_at "Timestamp for cloud sync"
        TEXT origin_device_id "Origin device for cloud sync"
        TEXT origin_local_id "Local ID for cloud sync"
        TEXT sync_rev "Revision for cloud sync"
    }

    schema_versions {
        INTEGER id PK
        INTEGER version UK
        TEXT applied_at
    }

    sync_outbox {
        INTEGER id PK
        TEXT op_uuid UK
        TEXT rev
        TEXT body
        INTEGER created_at_epoch
    }
```
**Title: Core SQLite Schema**

**Key design decisions:**

1.  **Session ID duality:** `content_session_id` (stable ID across restarts) vs `memory_session_id` (agent-specific ID) [tests/fk-constraint-fix.test.ts:26-35](). The `memory_session_id` is the foreign key parent for `observations` and `session_summaries` [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:44-54]().
2.  **Platform Tracking:** The `platform_source` column tracks whether a session originated from Claude, Cursor, or other tools.
3.  **Observation Granularity:** Observations include hierarchical fields like `facts`, `concepts`, and `files_read` to enable fine-grained retrieval [src/types/database.ts:30-36]().
4.  **Deduplication:** `content_hash` in `observations` prevents storing identical observations multiple times [tests/sqlite/session-store-migrations.test.ts:52-52]().
5.  **Cloud Sync Integration:** Tables like `observations`, `session_summaries`, and `user_prompts` include `synced_at`, `origin_device_id`, `origin_local_id`, and `sync_rev` columns to support cloud synchronization [tests/sqlite/session-store-synced-at.test.ts:7-7](). The `sync_outbox` table stores pending synchronization operations [tests/worker/sync/outbox-growth.test.ts:33-37]().

**Sources:** [tests/fk-constraint-fix.test.ts:26-35](), [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:44-54](), [src/types/database.ts:30-36](), [tests/sqlite/session-store-migrations.test.ts:52-52](), [tests/sqlite/session-store-synced-at.test.ts:7-7](), [tests/worker/sync/outbox-growth.test.ts:33-37]()

---

### Optimized Settings

SQLite connections are initialized with performance-tuned PRAGMAs in `SessionStore` to ensure high concurrency and stability:

```typescript
// From src/services/sqlite/connection.js (implicitly used by SessionStore)
db.run('PRAGMA journal_mode = WAL');        // Write-Ahead Logging
db.run('PRAGMA synchronous = NORMAL');      // Balance safety and performance
db.run('PRAGMA foreign_keys = ON');         // Enforce data integrity
db.run('PRAGMA journal_size_limit = 4194304'); // Limit WAL file size
```

**Sources:** [src/services/sqlite/connection.js]()

---

## Migration System

The system uses an incremental migration strategy managed within the `SessionStore` constructor.

-   **Schema Versions:** The `schema_versions` table tracks applied updates [tests/sqlite/session-store-migrations.test.ts:145-150]().
-   **Evolutionary Design:** Individual private methods handle specific schema changes, such as adding new columns or modifying constraints [tests/sqlite/session-store-migrations.test.ts:104-115]().
-   **Idempotency:** Each migration check queries `schema_versions` or `PRAGMA table_info` before applying changes [tests/sqlite/session-store-migrations.test.ts:83-94]().
-   **Regression Fixes:** Specific migrations address historical issues, such as ensuring `ON UPDATE CASCADE` for foreign keys [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:1-9]() and preserving columns during table rebuilds [tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts:1-12]().

For details, see [Schema and Migrations](#3.4.1).

**Sources:** [tests/sqlite/session-store-migrations.test.ts:145-150](), [tests/sqlite/session-store-migrations.test.ts:104-115](), [tests/sqlite/session-store-migrations.test.ts:83-94](), [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:1-9](), [tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts:1-12]()

---

## SessionStore Operations

The `SessionStore` provides the primary interface for the Worker Service to manage memory data. It handles:
-   **Session Lifecycle:** Creating sessions (`createSDKSession` [tests/fk-constraint-fix.test.ts:26-26]()) and updating status.
-   **Observation Ingestion:** Storing parsed observations (`storeObservation` [tests/fk-constraint-fix.test.ts:37-52]()) with content hashing for deduplication.
-   **Prompt Tracking:** Linking user prompts to specific session IDs.
-   **Memory Session ID Management:** `ensureMemorySessionIdRegistered` [tests/fk-constraint-fix.test.ts:32-32]() and `updateMemorySessionId` [tests/fk-constraint-fix.test.ts:118-118]() manage the `memory_session_id`, which is critical for maintaining session identity and foreign key integrity [tests/worker/sync/session-identity-is-stable.test.ts:1-30]().

For details, see [SessionStore Operations](#3.4.2).

**Sources:** [tests/fk-constraint-fix.test.ts:26-26](), [tests/fk-constraint-fix.test.ts:37-52](), [tests/fk-constraint-fix.test.ts:32-32](), [tests/fk-constraint-fix.test.ts:118-118](), [tests/worker/sync/session-identity-is-stable.test.ts:1-30]()

---

## SessionSearch and Filtering

`SessionSearch` (initialized by `DatabaseManager` [src/services/worker/DatabaseManager.ts:39-39]()) implements high-performance structured queries across the SQLite schema. It supports:
-   **Project Filtering:** Scoping results to specific directories or projects.
-   **Type-based Search:** Filtering by observation type (e.g., `discovery`, `tool_use`).
-   **File-based Search:** Finding observations associated with specific file paths.

For details, see [SessionSearch and Filtering](#3.4.3).

**Sources:** [src/services/worker/DatabaseManager.ts:39-39]()

---

## ChromaSync and Vector Storage

`ChromaSync` manages the synchronization of data into ChromaDB collections:

-   **Collection Naming:** Collections are prefixed with `cm__` followed by a sanitized project name.
-   **Document Decomposition:** A single SQLite observation is split into multiple Chroma documents (narrative, text, and individual facts) to improve retrieval granularity.
-   **Metadata Enrichment:** Vector documents are tagged with `sqlite_id`, `doc_type`, and `project` for hydration.
-   **Producer Gate:** `ChromaSync` operations are gated by `CLAUDE_MEM_CHROMA_ENABLED` setting. If disabled, no ChromaDB operations are performed [src/services/worker/DatabaseManager.ts:41-45]().

For details, see [ChromaSync and Vector Storage](#3.4.4).

**Sources:** [src/services/worker/DatabaseManager.ts:41-45]()

---

## Connection Lifecycle and Shutdown

The `DatabaseManager` coordinates the lifecycle of the shared database connections:

1.  **Initialization:** Opens the SQLite connection (`openConfiguredSqliteDatabase` [src/services/worker/DatabaseManager.ts:5-5]()) and optionally initializes `ChromaSync` based on user settings [src/services/worker/DatabaseManager.ts:20-45]().
2.  **Shared Connection:** Provides a single `bun:sqlite` instance to `SessionStore` and `SessionSearch` [src/services/worker/DatabaseManager.ts:73-84]().
3.  **Graceful Shutdown:** The `close()` method ensures that both `ChromaSync` and the SQLite handle are closed properly to prevent data corruption [src/services/worker/DatabaseManager.ts:57-71]().

**Sources:** [src/services/worker/DatabaseManager.ts:5-5](), [src/services/worker/DatabaseManager.ts:20-45](), [src/services/worker/DatabaseManager.ts:73-84](), [src/services/worker/DatabaseManager.ts:57-71]()

---

# Page: Schema and Migrations

# Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/worker/DatabaseManager.ts](src/services/worker/DatabaseManager.ts)
- [src/types/database.ts](src/types/database.ts)
- [tests/fk-constraint-fix.test.ts](tests/fk-constraint-fix.test.ts)
- [tests/session_id_usage_validation.test.ts](tests/session_id_usage_validation.test.ts)
- [tests/sqlite/session-store-migrations.test.ts](tests/sqlite/session-store-migrations.test.ts)
- [tests/sqlite/session-store-synced-at.test.ts](tests/sqlite/session-store-synced-at.test.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts)
- [tests/worker/sync/outbox-growth.test.ts](tests/worker/sync/outbox-growth.test.ts)
- [tests/worker/sync/session-identity-is-stable.test.ts](tests/worker/sync/session-identity-is-stable.test.ts)

</details>



This document covers the SQLite database schema design, table structures, foreign key relationships, indexing strategy, and the migration system used to evolve the schema over time. For information about ChromaDB vector storage schema, see [3.4.4](). For CRUD operations on these tables, see [3.4.2]().

---

## Overview

claude-mem uses SQLite as its primary structured data store, managing core tables that track sessions, observations, summaries, and user prompts. The schema is initialized and evolved through an inline migration system managed within the `SessionStore` class, which runs automatically on database connection. The system includes sophisticated schema repair logic to handle malformed databases and platform-specific limitations.

**Sources:** [src/services/worker/DatabaseManager.ts:21-21](), [src/services/sqlite/SessionStore.ts:3-3]()

---

## Core Tables Schema

### Table: `sdk_sessions`

Tracks SDK agent sessions, mapping Claude Code sessions to memory agent sessions.

```mermaid
erDiagram
    "sdk_sessions" {
        INTEGER id PK
        TEXT content_session_id "User's Claude session"
        TEXT memory_session_id "SDK agent session (nullable, UNIQUE)"
        TEXT project "Project path"
        TEXT platform_source "claude|cursor|openclaw|etc"
        TEXT user_prompt "Initial prompt (nullable)"
        TEXT custom_title "User-defined session title (nullable)"
        TEXT started_at "ISO timestamp"
        INTEGER started_at_epoch "Unix milliseconds"
        TEXT completed_at "ISO timestamp (nullable)"
        INTEGER completed_at_epoch "Unix milliseconds (nullable)"
        TEXT status "active|completed|failed"
        INTEGER worker_port "Port worker was on (nullable)"
        INTEGER prompt_counter "Number of prompts in session"
    }
```

**Key Constraints:**
- `content_session_id` and `platform_source` form a composite unique identity. [src/services/sqlite/SessionStore.ts:181-193]()
- `memory_session_id` is `UNIQUE`. [src/services/sqlite/SessionStore.ts:181-181]()
- Status CHECK constraint limits values to `'active'`, `'completed'`, `'failed'`. [src/services/sqlite/SessionStore.ts:154-154]() (referenced in initialization logic)

**Indexes:**
- `idx_sdk_sessions_claude_id` on `content_session_id`. [tests/sqlite/session-store-migrations.test.ts:171-171]()
- `idx_sdk_sessions_platform_content` (Composite Unique) on `platform_source`, `content_session_id`. [src/services/sqlite/SessionStore.ts:184-184]()

**Sources:** [src/services/sqlite/SessionStore.ts:181-200](), [tests/sqlite/session-store-migrations.test.ts:153-170]()

---

### Table: `observations`

Stores individual observations extracted by the AI agent from tool usage events.

```mermaid
erDiagram
    "observations" {
        INTEGER id PK
        TEXT memory_session_id FK "References sdk_sessions"
        TEXT project "Project path"
        TEXT merged_into_project "Project path after merge (nullable)"
        TEXT text "Observation text (nullable)"
        TEXT type "decision|bugfix|feature|refactor|discovery|change"
        TEXT title "Brief observation title (nullable)"
        TEXT subtitle "Observation subtitle (nullable)"
        TEXT narrative "Detailed explanation (nullable)"
        TEXT facts "JSON array of facts (nullable)"
        TEXT concepts "JSON array of concepts (nullable)"
        TEXT files_read "JSON array of file paths (nullable)"
        TEXT files_modified "JSON array of file paths (nullable)"
        INTEGER prompt_number "Which prompt triggered this (nullable)"
        TEXT content_hash "SHA-256 for deduplication (nullable)"
        TEXT created_at "ISO timestamp"
        INTEGER created_at_epoch "Unix milliseconds"
        TEXT metadata "Arbitrary observation metadata (nullable)"
        INTEGER discovery_tokens "Tokens used for discovery (nullable)"
        INTEGER synced_at "Epoch timestamp of last sync (nullable)"
        TEXT origin_device_id "Device ID where created (nullable)"
        TEXT origin_local_id "Local ID where created (nullable)"
        TEXT sync_rev "Revision for sync (NOT NULL, default '1')"
    }
```

**Key Features:**
- **Deduplication:** Uses `content_hash` (SHA-256) to prevent duplicate observation storage. [src/services/sqlite/SessionStore.ts:97-97](), [src/services/sqlite/SessionStore.ts:103-103]()
- **Hierarchical Storage:** Includes `merged_into_project` to track project context merges. [src/services/sqlite/SessionStore.ts:101-101]()
- **Sync Fields:** `synced_at`, `origin_device_id`, `origin_local_id`, `sync_rev` support cloud synchronization. [tests/sqlite/session-store-synced-at.test.ts:61-66]()

**Foreign Key:** `memory_session_id` references `sdk_sessions(memory_session_id)` with `ON DELETE CASCADE ON UPDATE CASCADE`. [src/services/sqlite/SessionStore.ts:96-96]()

**Sources:** [src/services/sqlite/SessionStore.ts:89-104](), [src/types/database.ts:27-38](), [tests/sqlite/session-store-synced-at.test.ts:61-66]()

---

### Table: `session_summaries`

Stores structured summaries of completed sessions or specific prompt intervals.

```mermaid
erDiagram
    "session_summaries" {
        INTEGER id PK
        TEXT memory_session_id FK "References sdk_sessions"
        TEXT project "Project path"
        TEXT request "What user requested (nullable)"
        TEXT investigated "What was investigated (nullable)"
        TEXT learned "Key learnings (nullable)"
        TEXT completed "What was completed (nullable)"
        TEXT next_steps "Suggested next steps (nullable)"
        TEXT files_read "JSON array of file paths (nullable)"
        TEXT files_edited "JSON array of file paths (nullable)"
        TEXT notes "Additional notes (nullable)"
        INTEGER prompt_number "Which prompt triggered this (nullable)"
        INTEGER discovery_tokens "Tokens used for discovery (nullable)"
        TEXT merged_into_project "Project path after merge (nullable)"
        TEXT created_at "ISO timestamp"
        INTEGER created_at_epoch "Unix milliseconds"
        INTEGER synced_at "Epoch timestamp of last sync (nullable)"
        TEXT origin_device_id "Device ID where created (nullable)"
        TEXT origin_local_id "Local ID where created (nullable)"
        TEXT sync_rev "Revision for sync (NOT NULL, default '1')"
    }
```

**Foreign Key:** `memory_session_id` references `sdk_sessions(memory_session_id)` with `ON DELETE CASCADE ON UPDATE CASCADE`. [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:89-89]()

**Sources:** [src/types/database.ts:40-53](), [tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts:75-90]()

---

### Table: `user_prompts`

Tracks all user prompts within sessions to maintain history and enable prompt-aware summarization.

```mermaid
erDiagram
    "user_prompts" {
        INTEGER id PK
        INTEGER session_db_id FK "References sdk_sessions(id)"
        TEXT content_session_id "Claude session ID"
        INTEGER prompt_number "Sequential number within session"
        TEXT prompt_text "Full prompt text"
        TEXT project "Project path (nullable)"
        TEXT platform_source "Platform source (nullable)"
        TEXT created_at "ISO timestamp"
        INTEGER created_at_epoch "Unix milliseconds"
        INTEGER synced_at "Epoch timestamp of last sync (nullable)"
        TEXT origin_device_id "Device ID where created (nullable)"
        TEXT origin_local_id "Local ID where created (nullable)"
        TEXT sync_rev "Revision for sync (NOT NULL, default '1')"
    }
```

**Deduplication Logic:** The system uses a 10-second window (`USER_PROMPT_DEDUPE_WINDOW_MS`) to detect and ignore duplicate prompts often caused by tool retries or UI refreshes. [src/shared/user-prompts.ts:1-1](), [src/services/sqlite/prompts/get.ts:7-33]()

**Foreign Key:** `session_db_id` references `sdk_sessions(id)` with `ON DELETE CASCADE`. [src/services/sqlite/SessionStore.ts:109-109]()

**Sources:** [src/types/database.ts:55-65](), [src/services/sqlite/SessionStore.ts:109-109]()

---

### Table: `pending_messages`

Persistent work queue for asynchronous observation processing.

```mermaid
erDiagram
    "pending_messages" {
        INTEGER id PK
        INTEGER session_db_id FK "References sdk_sessions(id)"
        TEXT content_session_id "Claude session ID"
        TEXT message_type "observation|summarize"
        TEXT status "pending|processing|processed|failed"
        INTEGER created_at_epoch "Unix milliseconds"
        INTEGER failed_at_epoch "Time of last failure (nullable)"
        TEXT tool_use_id "ID from the AI tool call"
        TEXT claimed_by_worker_id "Worker ID that claimed message (nullable)"
        INTEGER claimed_at_epoch "Epoch timestamp when claimed (nullable)"
        INTEGER retries "Number of retries (default 0)"
    }
```

**Sources:** [src/services/sqlite/SessionStore.ts:93-93](), [src/services/sqlite/SessionStore.ts:106-106]()

---

### Table: `sync_outbox`

Stores outgoing synchronization operations for Cloud Sync.

```mermaid
erDiagram
    "sync_outbox" {
        INTEGER id PK
        TEXT op_uuid "Operation UUID (UNIQUE)"
        TEXT rev "Revision number (TEXT)"
        TEXT body "JSON body of the operation"
        INTEGER created_at_epoch "Unix milliseconds"
    }
```

**Sources:** [tests/worker/sync/outbox-growth.test.ts:33-37]()

---

### Table: `sync_content_outbox`

Stores outgoing content synchronization operations for Cloud Sync.

```mermaid
erDiagram
    "sync_content_outbox" {
        INTEGER id PK
        TEXT entity_id "Entity ID"
        TEXT kind "Kind of entity"
        TEXT origin_local_id "Local ID of origin"
        TEXT entity_rev "Entity revision"
        TEXT body "JSON body of the content"
        TEXT operation_sha256 "SHA256 hash of operation"
        INTEGER deleted "Boolean flag for deletion"
        INTEGER created_at_epoch "Unix milliseconds"
    }
```

**Sources:** [tests/sqlite/session-store-synced-at.test.ts:100-102]()

---

### Table: `sync_dead_letter`

Stores failed synchronization operations for debugging and retry.

```mermaid
erDiagram
    "sync_dead_letter" {
        INTEGER id PK
        TEXT lane "Sync lane"
        TEXT queue_key "Queue key"
        TEXT kind "Kind of entity"
        TEXT origin_local_id "Local ID of origin"
        TEXT entity_rev "Entity revision"
        TEXT reason "Reason for failure"
        TEXT raw_body "Raw body of the operation"
        INTEGER created_at_epoch "Unix milliseconds"
    }
```

**Sources:** [tests/sqlite/session-store-synced-at.test.ts:105-108]()

---

### Table: `sync_entity_heads`

Tracks the latest revision of each synchronized entity.

```mermaid
erDiagram
    "sync_entity_heads" {
        INTEGER id PK
        TEXT entity_id "Entity ID (UNIQUE)"
        TEXT kind "Kind of entity"
        TEXT origin_device_id "Device ID of origin"
        TEXT origin_local_id "Local ID of origin"
        TEXT entity_rev "Entity revision"
        TEXT operation_sha256 "SHA256 hash of operation"
        INTEGER deleted "Boolean flag for deletion"
        INTEGER updated_at_epoch "Unix milliseconds"
    }
```

**Sources:** [tests/sqlite/session-store-synced-at.test.ts:112-115]()

---

### Table: `sync_state`

Stores key-value pairs for synchronization state.

```mermaid
erDiagram
    "sync_state" {
        TEXT k PK "Key"
        TEXT v "Value"
    }
```

**Sources:** [tests/sqlite/session-store-synced-at.test.ts:115-117]()

---

### Table: `sync_launch_exclusions`

Records entities excluded from initial sync.

```mermaid
erDiagram
    "sync_launch_exclusions" {
        INTEGER id PK
        TEXT kind "Kind of entity"
        TEXT origin_local_id "Local ID of origin"
        TEXT through_rev "Through revision"
    }
```

**Sources:** [tests/sqlite/session-store-synced-at.test.ts:140-143]()

---

## Foreign Key Relationship Diagram

This diagram bridges the **Natural Language Space** of session types to the **Code Entity Space** by showing how the `SessionStore` links entities via `sdk_sessions`.

```mermaid
erDiagram
    "sdk_sessions" ||--o{ "observations" : "memory_session_id"
    "sdk_sessions" ||--o{ "session_summaries" : "memory_session_id"
    "sdk_sessions" ||--o{ "user_prompts" : "session_db_id"
    "sdk_sessions" ||--o{ "pending_messages" : "session_db_id"
    
    "sdk_sessions" {
        INTEGER id "PK"
        TEXT content_session_id "Claude Session ID"
        TEXT memory_session_id "FK Key (UK)"
    }
    
    "observations" {
        TEXT memory_session_id "FK (sdk_sessions.memory_session_id)"
    }
    
    "session_summaries" {
        TEXT memory_session_id "FK (sdk_sessions.memory_session_id)"
    }

    "user_prompts" {
        INTEGER session_db_id "FK (sdk_sessions.id)"
    }

    "pending_messages" {
        INTEGER session_db_id "FK (sdk_sessions.id)"
    }
```

**Sources:** [src/services/sqlite/SessionStore.ts:109-110](), [src/services/sqlite/SessionStore.ts:128-156]()

---

## Migration and Cleanup System

### One-Time Cleanup (v12.4.3)
The system includes a specific infrastructure service `runOneTimeV12_4_3Cleanup` to purge "pollution" data, such as orphan observer sessions and stuck pending messages (defined as >10 processing messages for a single session). [src/services/infrastructure/CleanupV12_4_3.ts:8-14](), [src/services/infrastructure/CleanupV12_4_3.ts:98-107]()

### Migration Flow
Migrations are executed sequentially in the `SessionStore` constructor. The `schema_versions` table tracks applied migrations.

```mermaid
flowchart TB
    subgraph "SessionStore.ts Constructor"
        Start["Open Database"]
        SetPragmas["Apply PRAGMAs (WAL, Foreign Keys)"]
        Init["initializeSchema()"]
        M1["createUserPromptsTable()"]
        M2["renameSessionIdColumns()"]
        M3["ensureUserPromptsSessionDbId()"]
        M4["ensurePendingMessagesSessionToolUniqueIndex()"]
        M5["addCustomTitleToSdkSessions()"]
        M6["addPlatformSourceToSdkSessions()"]
        M7["addPromptCounterToSdkSessions()"]
        M8["addContentHashToObservations()"]
        M9["addMetadataToObservations()"]
        M10["addDiscoveryTokensToObservations()"]
        M11["addDiscoveryTokensToSessionSummaries()"]
        M12["addMergedIntoProjectToSessionSummaries()"]
        M13["addFilesReadAndModifiedToObservations()"]
        M14["addFilesReadAndEditedToSessionSummaries()"]
        M15["addNotesToSessionSummaries()"]
        M16["addClaimedByWorkerIdToPendingMessages()"]
        M17["addRetriesToPendingMessages()"]
        M18["addProjectAndPlatformSourceToUserPrompts()"]
        M19["addSyncColumnsToObservations()"]
        M20["addSyncColumnsToSessionSummaries()"]
        M21["addSyncColumnsToUserPrompts()"]
        M22["createSyncOutboxTable()"]
        M23["createSyncContentOutboxTable()"]
        M24["createSyncDeadLetterTable()"]
        M25["createSyncEntityHeadsTable()"]
        M26["createSyncStateTable()"]
        M27["createSyncLaunchExclusionsTable()"]
        M28["ensureUniqueContentSessionIdPlatformSource()"]
        M29["ensureMemorySessionIdUnique()"]
        M30["ensureObservationContentHashUnique()"]
        M31["ensureUserPromptUnique()"]
        M32["ensureSessionSummaryUnique()"]
        M33["ensurePendingMessageUnique()"]
        M34["ensureSyncOutboxUnique()"]
        M35["ensureSyncContentOutboxUnique()"]
        M36["ensureSyncEntityHeadsUnique()"]
        M37["ensureSyncStateUnique()"]
        M38["ensureSyncLaunchExclusionsUnique()"]
        M39["ensureObservationIndexes()"]
        M40["ensureSessionSummaryIndexes()"]
        M41["ensureUserPromptIndexes()"]
        M42["ensurePendingMessageIndexes()"]
        M43["ensureSyncOutboxIndexes()"]
        M44["ensureSyncContentOutboxIndexes()"]
        M45["ensureSyncDeadLetterIndexes()"]
        M46["ensureSyncEntityHeadsIndexes()"]
        M47["ensureSyncStateIndexes()"]
        M48["ensureSyncLaunchExclusionsIndexes()"]
        M49["ensureRevisionColumnAffinity()"]
        M50["ensureSyncedAtColumns()"]
        M51["ensureUnsyncedIndexes()"]
        M52["ensureSyncLaunchBoundary()"]
        M53["ensureSessionSummariesCascade()"]
        M54["ensureObservationsCascade()"]
    end

    Start --> SetPragmas
    SetPragmas --> Init
    Init --> M1 --> M2 --> M3 --> M4 --> M5 --> M6 --> M7 --> M8 --> M9 --> M10 --> M11 --> M12 --> M13 --> M14 --> M15 --> M16 --> M17 --> M18 --> M19 --> M20 --> M21 --> M22 --> M23 --> M24 --> M25 --> M26 --> M27 --> M28 --> M29 --> M30 --> M31 --> M32 --> M33 --> M34 --> M35 --> M36 --> M37 --> M38 --> M39 --> M40 --> M41 --> M42 --> M43 --> M44 --> M45 --> M46 --> M47 --> M48 --> M49 --> M50 --> M51 --> M52 --> M53 --> M54
```

**Sources:** [src/services/sqlite/SessionStore.ts:70-111](), [tests/sqlite/session-store-migrations.test.ts:130-135]()

---

## SQLite Optimization Settings

The database is configured with performance-optimized PRAGMAs on every connection. [src/services/sqlite/SessionStore.ts:78-81]()

| PRAGMA | Value | Purpose |
|--------|-------|---------|
| `journal_mode` | `WAL` | Write-Ahead Logging for concurrent reads during writes. [src/services/sqlite/SessionStore.ts:78-78]() |
| `synchronous` | `NORMAL` | Balance durability with performance. [src/services/sqlite/SessionStore.ts:79-79]() |
| `foreign_keys` | `ON` | Enable referential integrity enforcement. [src/services/sqlite/SessionStore.ts:80-80]() |
| `journal_size_limit` | `4194304` | Limit the size of the WAL file to 4MB. [src/services/sqlite/SessionStore.ts:81-81]() |

**Sources:** [src/services/sqlite/SessionStore.ts:78-81]()

---

# Page: SessionStore Operations

# SessionStore Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/sqlite/SessionStore.js](plugin/sqlite/SessionStore.js)
- [plugin/sqlite/observations/files.js](plugin/sqlite/observations/files.js)
- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)

</details>



`SessionStore` is the primary SQLite data access class for `claude-mem`. It manages the database connection lifecycle, executes schema migrations, and exposes synchronous CRUD operations for sessions, observations, summaries, user prompts, and the pending message queue.

---

## Overview

`SessionStore` is instantiated in the Worker Service and accessed via `DatabaseManager`. It provides a high-level API over the underlying `bun:sqlite` database handle.

**Class**: `SessionStore` [[src/services/sqlite/SessionStore.ts:165-165]]()
**File**: [[src/services/sqlite/SessionStore.ts]]()

```typescript
export class SessionStore {
  public db: Database; // bun:sqlite handle

  constructor(dbPathOrDb: string | Database = DB_PATH) {
    // ... setup and migrations
  }
}
```

Sources: [[src/services/sqlite/SessionStore.ts:165-183]]()

---

## Database Configuration (WAL Mode)

The constructor applies specific PRAGMAs to optimize for concurrent read/write operations typical of an AI agent workflow:

[[src/services/sqlite/SessionStore.ts:180-180]]()

| PRAGMA | Value | Effect |
|---|---|---|
| `journal_mode` | `WAL` | Write-Ahead Logging; allows concurrent reads while writes are in progress. |
| `synchronous` | `NORMAL` | Improves write throughput by reducing fsync frequency. |
| `foreign_keys` | `ON` | Enforces referential integrity (crucial for `ON DELETE CASCADE`). |
| `journal_size_limit`| `4194304` | Caps the WAL file at 4MB to prevent disk bloat. |

Sources: [[src/services/sqlite/SessionStore.ts:180-180]]()

---

## Migration Sequence

`SessionStore` implements an idempotent migration system. Every migration checks the actual column state using `PRAGMA table_info` rather than relying solely on version tracking, which prevents issues if the `schema_versions` table is out of sync.

**Title: SessionStore Database Schema Initialization**

```mermaid
graph TD
    Start["SessionStore.constructor"] --> Init["initializeSchema"]
    Init --> Port["ensureWorkerPortColumn"]
    Port --> Prompt["ensurePromptTrackingColumns"]
    Prompt --> Uniq["removeSessionSummariesUniqueConstraint"]
    Uniq --> Hier["addObservationHierarchicalFields"]
    Hier --> Null["makeObservationsTextNullable"]
    Null --> UserP["createUserPromptsTable"]
    UserP --> Pend["createPendingMessagesTable"]
    Pend --> Rename["renameSessionIdColumns"]
    Rename --> Cascade["addOnUpdateCascadeToForeignKeys"]
    Cascade --> Hash["addObservationContentHashColumn"]
    Hash --> Platform["addSessionPlatformSourceColumn"]
    Platform --> Sub["addObservationSubagentColumns"]
    Sub --> Dead["dropDeadPendingMessagesColumns"]
    Dead --> Drop["dropWorkerPidColumn"]
    Drop --> End["Database Ready"]

    subgraph "Table Entities"
        SDK["sdk_sessions"]
        OBS["observations"]
        SUM["session_summaries"]
        PM["pending_messages"]
    end

    Init -.-> SDK
    Init -.-> OBS
    Init -.-> SUM
    Pend -.-> PM
```

Sources: [[src/services/sqlite/SessionStore.ts:183-192]]()

---

## Session and Identity Management

A critical responsibility of `SessionStore` is managing the link between the `content_session_id` (provided by the host like Claude Code) and the `memory_session_id` (captured from the AI SDK).

### Identity Registration
Before an observation can be accepted, the session must have a registered `memory_session_id` and a `worker_port`. This acts as a gate to ensure referential integrity.

**Title: Session Identity Registration Flow**

```mermaid
sequenceDiagram
    participant RM as "ResponseProcessor.ts"
    participant SS as "SessionStore.ts"
    participant DB as "sdk_sessions Table"

    RM->>SS: "ensureMemorySessionIdRegistered(dbId, memoryId, port)"
    SS->>DB: "UPDATE sdk_sessions SET memory_session_id=?, worker_port=? WHERE id=?"
    Note over DB: "memory_session_id is NOT NULL for observations"
    SS-->>RM: "Success"
    RM->>SS: "storeObservations(...)"
```

Sources: [[src/services/sqlite/SessionStore.ts:207-215]]()

---

## Observation Deduplication

To prevent redundant data from agent retries or overlapping tool outputs, `SessionStore` uses content-hash deduplication at the database level.

**Title: Observation Storage and Deduplication Logic**

```mermaid
sequenceDiagram
    participant Agent as "ResponseProcessor.ts"
    participant Store as "SessionStore.ts"
    participant Hash as "computeObservationContentHash"
    participant DB as "SQLite (observations)"

    Agent->>Store: "storeObservation(memorySessionId, project, observation, ...)"
    Store->>Hash: "computeObservationContentHash(observation)"
    Hash-->>Store: "16-char sha256 slice"
    Store->>DB: "INSERT ... ON CONFLICT(memory_session_id, content_hash) DO NOTHING"
    alt "New Row"
        DB-->>Store: "RETURNING id"
        Store-->>Agent: "Return new ID"
    else "Conflict (Duplicate Found)"
        Store->>DB: "SELECT id FROM observations WHERE memory_session_id = ? AND content_hash = ?"
        DB-->>Store: "Existing ID"
        Store-->>Agent: "Return existing ID"
    end
```

**Key Implementation Details:**
- **Identity Fields**: The hash is derived from `memory_session_id`, `title`, and `narrative` joined by null bytes (`\x00`) to avoid field boundary ambiguity. [[src/services/sqlite/SessionStore.ts:16-16]]()
- **Persistence**: Deduplication is enforced by a `UNIQUE` constraint on `(memory_session_id, content_hash)` in the schema. [[src/services/sqlite/SessionStore.ts:103-103]]()

Sources: [[src/services/sqlite/SessionStore.ts:16-16]](), [[src/services/sqlite/SessionStore.ts:103-103]]()

---

## User Prompt Tracking and Deduplication

`SessionStore` tracks every user prompt to provide context for future sessions. It includes a specific deduplication window to handle cases where hooks might fire multiple times for the same logical prompt.

- **Window**: 10,000ms (10 seconds) [[src/services/worker/SessionManager.ts:26-26]]()
- **Logic**: `findRecentDuplicateUserPrompt` checks if an identical prompt text was saved for the same session within the `USER_PROMPT_DEDUPE_WINDOW_MS`. [[src/services/sqlite/SessionStore.ts:29-29]]()

**Title: User Prompt Deduplication Flow**

```mermaid
graph TD
    P["New User Prompt"] --> Check["findRecentDuplicateUserPrompt"]
    Check -->|Exists within 10s| Skip["Ignore Duplicate"]
    Check -->|New or >10s| Save["saveUserPrompt"]
    Save --> DB[("user_prompts Table")]
```

Sources: [[src/services/sqlite/SessionStore.ts:29-29]](), [[src/services/worker/SessionManager.ts:26-26]]()

---

## Pagination and Sanitization

When retrieving data for the Web Viewer, `SessionStore` (via `PaginationHelper`) performs path sanitization to remove absolute local paths, replacing them with project-relative paths.

- **Method**: `getObservations` [[src/services/sqlite/SessionStore.ts:1010-1010]]()
- **Implementation**: The `SessionStore` provides the raw data from tables like `observations` [[src/services/worker-types.ts:141-159]]() and `user_prompts` [[src/services/worker-types.ts:176-185]]() which are then consumed by the UI components and helpers.

Sources: [[src/services/sqlite/SessionStore.ts:1010-1010]](), [[src/services/worker-types.ts:141-159]](), [[src/services/worker-types.ts:176-185]]()

---

# Page: SessionSearch and Filtering

# SessionSearch and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/handlers/file-context-dedupe.ts](src/cli/handlers/file-context-dedupe.ts)
- [src/cli/handlers/file-context.ts](src/cli/handlers/file-context.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/services/sqlite/SessionSearch.ts](src/services/sqlite/SessionSearch.ts)
- [src/services/sqlite/observations/get.ts](src/services/sqlite/observations/get.ts)
- [src/services/sqlite/types.ts](src/services/sqlite/types.ts)
- [src/services/worker/http/routes/DataRoutes.ts](src/services/worker/http/routes/DataRoutes.ts)
- [tests/hooks/file-context.test.ts](tests/hooks/file-context.test.ts)

</details>



The `SessionSearch` class provides structured filtering capabilities for querying observations, session summaries, and user prompts directly from SQLite. While semantic search is primarily handled by ChromaDB, `SessionSearch` is responsible for precise metadata filtering using SQL `WHERE` clauses, including date ranges, observation types, concepts, and file paths.

In the modular search architecture, `SessionSearch` is utilized by the `SearchOrchestrator` for filter-only queries and as a hydration/filtering layer for semantic results.

**Sources:** [src/services/sqlite/SessionSearch.ts:18-22]()

---

## Search Orchestration and Strategy Selection

The `SearchManager` delegates search operations to a `SearchOrchestrator`, which selects the appropriate strategy based on the query parameters. The system follows a **3-Layer Workflow** (Search -> Timeline -> Fetch) defined in the `mem-search` skill to optimize token usage and context relevance.

Title: Search Strategy Selection Logic in SearchManager
```mermaid
graph TD
    ["mcp-server:callWorker"] -- "/api/search" --> ["SearchManager:search"]
    ["SearchManager:search"] --> ["SearchOrchestrator:search"]
    ["SearchOrchestrator:search"] --> PathDecision{"Has query text?"}
    
    PathDecision -- "No (Filter-only)" --> ["SQLiteSearchStrategy:search"]
    PathDecision -- "Yes (Semantic)" --> ChromaCheck{"ChromaSync available?"}
    
    ChromaCheck -- "No" --> ["SQLiteSearchStrategy:search"]
    ChromaCheck -- "Yes" --> ["ChromaSearchStrategy:search"]
    
    ["ChromaSearchStrategy:search"] --> ["ChromaSync:queryChroma"]
    ["ChromaSync:queryChroma"] -- "IDs" --> ["SessionStore:getObservationsByIds"]
```

**Sources:** [src/services/worker/http/routes/DataRoutes.ts:101-103](), [src/services/worker/SearchManager.ts:35-50](), [plugin/skills/mem-search/SKILL.md:18-21](), [src/servers/mcp-server.ts:71-119]()

---

## Filter-Only Query Architecture

When no query text is provided, the system bypasses vector search and uses direct SQLite filtering. This path enables precise temporal and structural filtering via `SessionSearch`.

### Implementation Details

| Filter Type | SQL Technique | Implementation Reference |
|-------------|---------------|-------------------------|
| **Project** | Equality match | `o.project = ?` [src/services/sqlite/SessionSearch.ts:161-164]() |
| **Platform Source** | COALESCE subquery | `COALESCE(NULLIF((SELECT s2.platform_source...), ''), 'claude')` [src/services/sqlite/SessionSearch.ts:172-177]() |
| **Type** | Single or IN clause | `o.type IN (?, ?, ...)` [src/services/sqlite/SessionSearch.ts:179-188]() |
| **Date Range** | Epoch comparison | `o.created_at_epoch >= ?` [src/services/sqlite/SessionSearch.ts:190-202]() |
| **Concepts** | JSON array search | `json_each(o.concepts)` [src/services/sqlite/SessionSearch.ts:204-215]() |

### Concept and File Filtering
Concept filtering utilizes SQLite's JSON support. The `buildFilterClause` method generates `EXISTS` subqueries that iterate through the `json_each` of the `concepts` column to find matches. File filtering similarly checks `files_read` and `files_modified` JSON arrays by iterating through `json_each` [src/services/sqlite/SessionSearch.ts:217-233]().

**Sources:** [src/services/sqlite/SessionSearch.ts:154-215](), [src/services/sqlite/SessionSearch.ts:217-233]()

---

## Semantic Search with ChromaDB

The `SearchManager` facilitates semantic queries by interfacing with `ChromaSync`. It applies a recency window to ensure results are relevant to the current project context and timeframe.

Title: Semantic Search Data Flow in SearchManager
```mermaid
graph TB
    ["SearchManager:search"] --> ["SearchManager:hybridSemanticHydrate"]
    ["SearchManager:hybridSemanticHydrate"] --> ["SearchManager:buildDocTypeWhereFilter"]
    ["SearchManager:buildDocTypeWhereFilter"] -- "doc_type & project" --> ["ChromaSync:queryChroma"]
    ["ChromaSync:queryChroma"] -- "Vector Match" --> ["SearchManager:hybridSemanticHydrate"]
    ["SearchManager:hybridSemanticHydrate"] -- "90-day Filter" --> ["SessionStore:getObservationsByIds"]
    ["SessionStore:getObservationsByIds"] -- "Hydrated Rows" --> ["ResultFormatter:format"]
```

**Recency Filtering:** Results from Chroma are filtered against `SEARCH_CONSTANTS.RECENCY_WINDOW_MS` (90 days) before being hydrated from SQLite. This ensures the agent doesn't retrieve stale architectural decisions or bug reports.

**Sources:** [src/services/worker/SearchManager.ts:103-128](), [src/services/worker/SearchManager.ts:80-95](), [src/services/worker/search/index.ts:8]()

---

## File-Based Context Injection

The `fileContextHandler` is an `EventHandler` [src/cli/types.ts:54]() responsible for injecting a timeline of prior observations related to specific files into the agent's context. This is primarily triggered by `PreToolUse` hooks when the agent is about to read a file.

Title: File Context Injection Flow
```mermaid
graph TD
    A[PreToolUse Hook] --> B{fileContextHandler:execute};
    B --> C{Is subagent or project excluded?};
    C -- Yes --> D[Return {continue: true, suppressOutput: true}];
    C -- No --> E{Extract filePaths from toolInput};
    E --> F{buildFileContextTimeline for each path};
    F --> G{deduplicateObservations};
    G --> H{formatFileTimeline};
    H --> I[Return {hookSpecificOutput: {additionalContext: timeline}}];
```

The `fileContextHandler` [src/cli/handlers/file-context.ts:140-178]() performs the following steps:
1.  **Subagent Check**: Skips injection if an `agentId` is present in the `NormalizedHookInput` [src/cli/handlers/file-context.ts:141-149](), preventing redundant context for subagents.
2.  **Path Extraction**: Retrieves `filePaths` from `toolInput` [src/cli/handlers/file-context.ts:151-156]().
3.  **Project Tracking Check**: Verifies if the current working directory (`cwd`) is tracked [src/cli/handlers/file-context.ts:161-164]().
4.  **Timeline Building**: For each candidate file path, it calls `buildFileContextTimeline` [src/cli/handlers/file-context.ts:167-168](). This function fetches relevant observations using the `/api/observations/by-file` endpoint [src/cli/handlers/file-context.ts:200-201]() and then deduplicates and formats them.
5.  **Deduplication**: `deduplicateObservations` [src/cli/handlers/file-context.ts:55-88]() scores observations based on specificity (e.g., if the file was modified, or if few files were involved) and returns a limited set.
6.  **Formatting**: `formatFileTimeline` [src/cli/handlers/file-context.ts:90-138]() structures the observations into a human-readable timeline, grouped by day, including observation IDs, types, and titles.
7.  **Context Injection**: The formatted timeline is returned as `additionalContext` in the `HookResult` [src/cli/types.ts:35-40]().

### File Context Deduplication

To prevent redundant context injection for the same file within a session, a deduplication mechanism is employed using the `file_context_injections` table in the SQLite database.

Title: File Context Injection Deduplication
```mermaid
graph TD
    A[fileContextHandler wants to inject context for (session, file)] --> B{claimFileContextInjection};
    B --> C[openGateDb];
    C -- Success --> D{pruneExpiredRows};
    D --> E{Attempt INSERT/UPDATE on file_context_injections};
    E -- ON CONFLICT (session_id, file_path) DO UPDATE --> F{Check if excluded.observation_epoch > existing.observation_epoch};
    F -- Yes (Newer observation) --> G[Claim successful: Inject context];
    F -- No (Stale or same observation) --> H[Claim failed: Skip injection];
    C -- Failure (DB unavailable) --> G;
    E -- Error --> G;
```

The `claimFileContextInjection` function [src/cli/handlers/file-context-dedupe.ts:140-159]() manages this gate:
*   It opens a dedicated SQLite database handle for the gate [src/cli/handlers/file-context-dedupe.ts:90-120]().
*   It prunes expired rows from the `file_context_injections` table to prevent unbounded growth [src/cli/handlers/file-context-dedupe.ts:122-125]().
*   It attempts an `INSERT` or `UPDATE` operation on the `file_context_injections` table [src/cli/handlers/file-context-dedupe.ts:49-58]().
    *   If the (session, file) pair is new, it's inserted, and the claim succeeds.
    *   If the pair exists, it's updated only if the `newestObservationEpoch` is greater than the stored `observation_epoch`. This ensures context is only re-injected if new relevant observations have occurred.
*   If the database is unavailable or an error occurs, the claim "fails open," meaning injection proceeds without deduplication, ensuring the agent always receives context, even if it's occasionally redundant [src/cli/handlers/file-context-dedupe.ts:107-115]().

**Sources:** [src/cli/handlers/file-context.ts:140-178](), [src/cli/handlers/file-context.ts:55-88](), [src/cli/handlers/file-context.ts:90-138](), [src/cli/handlers/file-context-dedupe.ts:1-159](), [src/cli/handlers/file-context-dedupe.ts:49-58](), [src/cli/handlers/file-context-dedupe.ts:90-120](), [src/cli/handlers/file-context-dedupe.ts:122-125](), [src/cli/handlers/file-context-dedupe.ts:140-159](), [src/cli/types.ts:35-40](), [src/cli/types.ts:54](), [src/services/sqlite/observations/get.ts:7-11]()

---

## Timeline and Context Generation

The `TimelineService` builds a chronological view around a specific "anchor" (an observation or session ID). This provides the "Layer 2" context in the 3-layer workflow, allowing the agent to see what happened immediately before and after a specific event.

### Timeline Builder Logic
1.  **Locate Anchor:** Finds the `anchorId` in the provided `TimelineItem[]`. It supports numeric IDs for observations and "S{id}" strings for sessions [src/services/worker/TimelineService.ts:21-29]().
2.  **Apply Depth:** Slices the array based on `depth_before` and `depth_after` parameters [src/services/worker/TimelineService.ts:33-35]().
3.  **Rendering:** The `SearchManager` renders these items into grouped Markdown tables, using `formatDate` for day headers and interleaving session summaries [src/services/worker/SearchManager.ts:143-192]().

**Sources:** [src/services/worker/TimelineService.ts:10-37](), [src/services/worker/SearchManager.ts:143-192](), [plugin/skills/mem-search/SKILL.md:51-65]()

---

## Formatting and Token Estimation

The `FormattingService` prepares search results for AI consumption, prioritizing token efficiency. It estimates "Read Tokens" based on a character-to-token ratio (approx. 4 chars/token) to help the agent decide which observations are worth fetching in full.

| Component | Format | Token Efficiency |
|-----------|--------|------------------|
| **Index Row** | `| #ID | Time | T | Title | ~Tokens |` | ~50-100 tokens |
| **Full Observation** | Narrative, Facts, Concepts, Files | ~500-1000 tokens |

The `formatObservationSearchRow` and `formatObservationIndex` methods calculate these estimates by summing the lengths of the title, subtitle, narrative, and facts [src/services/worker/FormattingService.ts:30-49]().

**Sources:** [src/services/worker/FormattingService.ts:8-49](), [src/services/worker/FormattingService.ts:81-94](), [plugin/skills/mem-search/SKILL.md:122-128]()

---

## Legacy FTS5 Support

`SessionSearch` maintains FTS5 virtual tables for backward compatibility and as a fallback for text search when ChromaDB is unavailable.

### Trigger Synchronization
Triggers ensure that the `observations_fts` and `session_summaries_fts` tables stay in sync with the primary tables.

| Trigger Name | Event | Action |
|--------------|-------|--------|
| `observations_ai` | AFTER INSERT | Inserts content into `observations_fts` [src/services/sqlite/SessionSearch.ts:97-100]() |
| `observations_ad` | AFTER DELETE | Removes content from `observations_fts` [src/services/sqlite/SessionSearch.ts:102-105]() |
| `observations_au` | AFTER UPDATE | Deletes old and inserts new content in `observations_fts` [src/services/sqlite/SessionSearch.ts:107-112]() |

The `ensureFTSTables` method checks for FTS5 availability at runtime and skips creation if the platform's SQLite build does not support it [src/services/sqlite/SessionSearch.ts:41-63]().

**Sources:** [src/services/sqlite/SessionSearch.ts:41-63](), [src/services/sqlite/SessionSearch.ts:76-152]()

---

# Page: ChromaSync and Vector Storage

# ChromaSync and Vector Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sync/ChromaMcpManager.ts](src/services/sync/ChromaMcpManager.ts)
- [src/services/sync/ChromaSync.ts](src/services/sync/ChromaSync.ts)
- [src/services/sync/ChromaSyncState.ts](src/services/sync/ChromaSyncState.ts)
- [src/services/worker/dependency-preflight.ts](src/services/worker/dependency-preflight.ts)
- [src/shared/dependency-health.ts](src/shared/dependency-health.ts)
- [tests/infrastructure/worker-json-status.test.ts](tests/infrastructure/worker-json-status.test.ts)
- [tests/services/infrastructure/worktree-adoption-chroma.test.ts](tests/services/infrastructure/worktree-adoption-chroma.test.ts)
- [tests/services/sync/chroma-mcp-manager-path.test.ts](tests/services/sync/chroma-mcp-manager-path.test.ts)
- [tests/services/sync/chroma-mcp-manager-singleton.test.ts](tests/services/sync/chroma-mcp-manager-singleton.test.ts)
- [tests/services/sync/chroma-mcp-manager-ssl.test.ts](tests/services/sync/chroma-mcp-manager-ssl.test.ts)
- [tests/services/sync/chroma-merged-project-typed-lookup.test.ts](tests/services/sync/chroma-merged-project-typed-lookup.test.ts)
- [tests/services/sync/chroma-sync-state-atomic.test.ts](tests/services/sync/chroma-sync-state-atomic.test.ts)
- [tests/services/sync/chroma-sync-watermarks.test.ts](tests/services/sync/chroma-sync-watermarks.test.ts)
- [tests/worker/claude-setup-gate.test.ts](tests/worker/claude-setup-gate.test.ts)
- [tests/worker/dependency-preflight.test.ts](tests/worker/dependency-preflight.test.ts)

</details>



This document describes the vector database integration layer that enables semantic search capabilities in `claude-mem`. ChromaSync synchronizes observations, summaries, and user prompts from SQLite into ChromaDB for vector-based retrieval.

For structured filtering and SQL-based search, see [3.4.3 SessionSearch and Filtering](). For the overall dual-database architecture pattern, see [3.4 Database Layer]().

---

## Purpose and Architecture

ChromaSync provides semantic search by maintaining vector embeddings of all stored observations, summaries, and prompts. It operates as a synchronization layer between SQLite (source of truth) and ChromaDB (vector index), delegating embedding generation and storage to the `chroma-mcp` subprocess via the Model Context Protocol (MCP).

**Key characteristics:**
- **Fail-fast design**: If Chroma is unavailable, sync operations fail gracefully after logging [src/services/sync/ChromaSync.ts:241-255]().
- **SQLite-first**: All data persists in SQLite; Chroma is a rebuildable cache [src/services/sync/ChromaSync.ts:5-11]().
- **Granular document model**: Each semantic field (narrative, facts, etc.) becomes a separate vector document [src/services/sync/ChromaSync.ts:138-202]().
- **Lazy backfilling**: Missing documents are synced at worker startup or via state watermarks [src/services/sync/ChromaSync.ts:546-560]().
- **Process Isolation**: The `chroma-mcp` subprocess is managed with strict environment sanitization and process group tracking to prevent orphans [src/services/sync/ChromaMcpManager.ts:127-134]().

Sources: [src/services/sync/ChromaSync.ts:1-105](), [src/services/sync/ChromaMcpManager.ts:19-51]()

---

## Component Architecture

### System Integration Diagram
This diagram bridges the Natural Language search intent to the specific code entities managing the vector flow.

```mermaid
graph TB
    subgraph "WorkerService[port 37777]"
        SessionStore["SessionStore<br/>(src/services/sqlite/SessionStore.ts)"]
        ChromaSync["ChromaSync<br/>(src/services/sync/ChromaSync.ts)"]
        ChromaSyncState["ChromaSyncState<br/>(src/services/sync/ChromaSyncState.ts)"]
    end
    
    subgraph "MCPInfrastructure"
        ChromaMcpManager["ChromaMcpManager<br/>(src/services/sync/ChromaMcpManager.ts)"]
        StdioTransport["StdioClientTransport<br/>(@modelcontextprotocol/sdk)"]
    end
    
    subgraph "ExternalProcess(uvx)"
        ChromaMcp["chroma-mcp subprocess<br/>(Python/ChromaDB)"]
    end
    
    subgraph "StorageLayer"
        SQLite[("SQLite DB<br/>(claude-mem.db)")]
        ChromaDB[("ChromaDB Vector Store<br/>(~/.claude-mem/chroma)")]
    end
    
    SessionStore -->|"storeObservation()"| SQLite
    SessionStore -.->|"async sync"| ChromaSync
    
    ChromaSync -->|"callTool()"| ChromaMcpManager
    ChromaSync -->|"update watermarks"| ChromaSyncState
    
    ChromaMcpManager -->|"stdio (cwd: homedir)"| StdioTransport
    StdioTransport -->|"spawn"| ChromaMcp
    ChromaMcp -->|"persist"| ChromaDB
```

**ChromaSync**: Formats SQLite rows into vector documents and coordinates sync operations [src/services/sync/ChromaSync.ts:93-105]().

**ChromaMcpManager**: Singleton managing a persistent MCP connection to the `chroma-mcp` subprocess via `uvx` [src/services/sync/ChromaMcpManager.ts:120-121]().

**chroma-mcp**: Python-based MCP server that handles embedding generation and ChromaDB interaction. It is pinned to version `0.2.6` [src/services/sync/ChromaMcpManager.ts:45-45]() with specific dependency overrides for `onnxruntime>=1.20` and `protobuf<7` compatibility to handle Python 3.13 and IR version mismatches [src/services/sync/ChromaMcpManager.ts:47-65]().

Sources: [src/services/sync/ChromaSync.ts:1-105](), [src/services/sync/ChromaMcpManager.ts:1-139]()

---

## Document Structure and Granularity

ChromaSync splits each observation or summary into multiple vector documents. This granular approach enables precise semantic matching on individual facts or narrative segments.

### Observation Mapping
Each `StoredObservation` [src/services/sync/ChromaSync.ts:47-69]() is decomposed into documents by `formatObservationDocs()` [src/services/sync/ChromaSync.ts:190-202]().

| Field | Document ID Pattern | Metadata `field_type` |
|-------|---------------------|----------------------|
| Narrative | `obs_{id}_narrative` | `narrative` |
| Text | `obs_{id}_text` | `text` |
| Facts (JSON array) | `obs_{id}_fact_{index}` | `fact` |

**Metadata fields included:** `sqlite_id`, `doc_type`, `memory_session_id`, `project`, `created_at_epoch`, `type`, and `title` [src/services/sync/ChromaSync.ts:150-162]().

### Summary Mapping
Each `StoredSummary` [src/services/sync/ChromaSync.ts:71-85]() is decomposed by `formatSummaryDocs()` [src/services/sync/ChromaSync.ts:204-266]().

Fields such as `request`, `investigated`, `learned`, `completed`, `next_steps`, and `notes` are each turned into separate documents if they contain content [src/services/sync/ChromaSync.ts:217-263]().

Sources: [src/services/sync/ChromaSync.ts:138-266]()

---

## Synchronization Flow

### Inline Sync (Real-time)
When an observation is stored, it triggers an asynchronous sync to Chroma.

1. **SQLite Write**: Data is committed to the local database.
2. **Sync Trigger**: `ChromaSync.syncObservation()` is called [src/services/sync/ChromaSync.ts:356]().
3. **Formatting**: Row is split into granular documents [src/services/sync/ChromaSync.ts:138]().
4. **MCP Call**: `ChromaMcpManager` sends `chroma_upsert` (via `callTool`) to the subprocess [src/services/sync/ChromaSync.ts:386-391]().

### Backfill and Reconciliation
The system handles bulk synchronization to ensure consistency across restarts.

1. **Backfill Process**: `ensureBackfilled()` [src/services/sync/ChromaSync.ts:546]() scans SQLite for records newer than the stored watermarks.
2. **Watermark Check**: The system determines the last synced record ID using `ChromaSyncState` and queries SQLite for newer IDs [src/services/sync/ChromaSync.ts:557-561]().
3. **Batching**: Documents are added in batches of 100 (`BATCH_SIZE`) to maximize throughput while respecting MCP limits [src/services/sync/ChromaSync.ts:135]().
4. **Pending IDs**: If a live write fails, the ID is marked as pending in `ChromaSyncState` [src/services/sync/ChromaSyncState.ts:147-163]() to ensure it's picked up by a later backfill and not orphaned [tests/services/sync/chroma-sync-watermarks.test.ts:162-193]().

Sources: [src/services/sync/ChromaSync.ts:546-600](), [src/services/sync/ChromaSyncState.ts:1-10](), [src/services/sync/ChromaSyncState.ts:147-163](), [tests/services/sync/chroma-sync-watermarks.test.ts:162-193]()

---

## ChromaMcpManager Lifecycle and Process Supervision

`ChromaMcpManager` manages the lifecycle of the `chroma-mcp` subprocess using the system's `Supervisor` for coordination [src/services/sync/ChromaMcpManager.ts:16-16]().

### Connection and Cleanup
- **Singleton Invariant**: Before spawning a new subprocess, `disposeCurrentSubprocess()` is called to kill any existing tree [src/services/sync/ChromaMcpManager.ts:134-134]().
- **Windows Compatibility**: On Windows, the subprocess is spawned by invoking `uvx.exe` directly (never via `cmd.exe`) to prevent shell mangling of dependency versions like `protobuf<7` [src/services/sync/ChromaMcpManager.ts:141-146]().
- **Backoff**: If a connection fails, a 10-second backoff (`RECONNECT_BACKOFF_MS`) prevents rapid retry loops [src/services/sync/ChromaMcpManager.ts:35]().
- **CWD Isolation**: The subprocess is spawned with `cwd: os.homedir()` to prevent Python package managers from picking up local project configuration files [src/services/sync/ChromaMcpManager.ts:157-157]().
- **PATH Management**: `ChromaMcpManager` explicitly manages the `PATH` environment variable for the `uvx` subprocess, ensuring that `uvx` can be found and that Homebrew paths (`/opt/homebrew/bin`, `/usr/local/bin`) are prepended on macOS if they exist and are not already in the `PATH` [tests/services/sync/chroma-mcp-manager-path.test.ts:103-117](). This also includes setting `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` to force UTF-8 stdio for JSON-RPC communication [tests/services/sync/chroma-mcp-manager-path.test.ts:154-158]().

### Process Registry Integration
This diagram shows how the Chroma process is tracked alongside other system processes.

```mermaid
graph TD
    subgraph "SupervisorSystem"
        ProcessRegistry["ProcessRegistry<br/>(src/supervisor/process-registry.ts)"]
        ManagedProcess["ManagedProcessRecord<br/>{id: 'chroma-mcp', type: 'chroma'}"]
    end

    subgraph "Manager"
        ChromaMcpManager["ChromaMcpManager<br/>(src/services/sync/ChromaMcpManager.ts)"]
    end

    subgraph "SubprocessTree"
        UVX["uvx (PID A)"]
        Python["python (PID B)"]
        ChromaSrv["chroma-mcp (PID C)"]
    end

    ChromaMcpManager -->|"registerManagedProcess()"| ProcessRegistry
    ProcessRegistry -->|"track"| ManagedProcess
    ChromaMcpManager -->|"spawn"| UVX
    UVX --> Python
    Python --> ChromaSrv
```

Sources: [src/services/sync/ChromaMcpManager.ts:120-180](), [tests/services/sync/chroma-mcp-manager-path.test.ts:103-117](), [tests/services/sync/chroma-mcp-manager-path.test.ts:154-158]()

---

## Configuration and Implementation Details

ChromaSync utilizes `uvx` to manage the Python runtime and dependencies for ChromaDB without requiring a pre-installed Python environment on the host [src/services/sync/ChromaMcpManager.ts:146-158]().

**Key Timeouts:**
- `MCP_CONNECTION_TIMEOUT_MS`: 30 seconds for the initial handshake [src/services/sync/ChromaMcpManager.ts:25]().
- `RECONNECT_BACKOFF_MS`: 10 seconds between failed attempts [src/services/sync/ChromaMcpManager.ts:35]().

**Platform Handling:**
The system uses `getPlatformTimeout` from `ProcessManager.ts` to scale wait times on Windows systems where process spawning and file I/O are typically slower. The `CLAUDE_MEM_CHROMA_SSL` setting controls whether the `--ssl` flag is passed to `chroma-mcp` when running in remote mode, defaulting to `false` if not set [tests/services/sync/chroma-mcp-manager-ssl.test.ts:157-167](). In local mode, the `--ssl` flag is omitted entirely [tests/services/sync/chroma-mcp-manager-ssl.test.ts:169-182]().

Sources: [src/services/sync/ChromaMcpManager.ts:19-51](), [tests/services/sync/chroma-mcp-manager-ssl.test.ts:157-182]()

---

# Page: Search and Timeline System

# Search and Timeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/architecture-evolution.mdx](docs/public/architecture-evolution.mdx)
- [docs/public/architecture/database.mdx](docs/public/architecture/database.mdx)
- [docs/public/architecture/search-architecture.mdx](docs/public/architecture/search-architecture.mdx)
- [docs/public/context-engineering.mdx](docs/public/context-engineering.mdx)
- [docs/public/development.mdx](docs/public/development.mdx)
- [docs/public/troubleshooting.mdx](docs/public/troubleshooting.mdx)
- [docs/public/usage/private-tags.mdx](docs/public/usage/private-tags.mdx)
- [docs/public/usage/search-tools.mdx](docs/public/usage/search-tools.mdx)
- [plugin/skills/mem-search/SKILL.md](plugin/skills/mem-search/SKILL.md)
- [src/servers/mcp-server.ts](src/servers/mcp-server.ts)
- [src/services/context-generator.ts](src/services/context-generator.ts)
- [src/services/worker/FormattingService.ts](src/services/worker/FormattingService.ts)
- [src/services/worker/SearchManager.ts](src/services/worker/SearchManager.ts)
- [src/services/worker/TimelineService.ts](src/services/worker/TimelineService.ts)
- [tests/infrastructure/version-consistency.test.ts](tests/infrastructure/version-consistency.test.ts)

</details>



The Search and Timeline System provides intelligent memory retrieval through semantic and structured queries, combined with chronological context generation. This system implements a token-optimized 3-layer workflow that allows progressive disclosure of stored observations, sessions, and user prompts.

For details on the specific search algorithms and the progressive disclosure pattern, see [Search Strategies and 3-Layer Workflow](#3.5.1). For details on how chronological context is reconstructed around specific events, see [Timeline Service](#3.5.2).

---

## Overview

The search system routes queries through modular strategies managed by the `SearchOrchestrator` [src/services/worker/SearchManager.ts:35-50](). It balances semantic understanding with structured filtering.

| Strategy | Use Case | Data Source | Key Advantage |
|----------|----------|-------------|---------------|
| `ChromaSearchStrategy` | Semantic queries with text | ChromaDB vectors | Natural language understanding |
| `SQLiteSearchStrategy` | Filter-only (no query text) | SQLite WHERE clauses | Date ranges, structured filters |
| `HybridSearchStrategy` | Metadata + semantic ranking | SQLite + ChromaDB | Intersects SQL filters with vector results |

The system uses `ChromaSync` for semantic search while maintaining `SQLite` FTS5 tables for structured data and keyword fallback [docs/public/architecture/database.mdx:10-11](), [docs/public/architecture/search-architecture.mdx:18-20]().

**Sources:** [src/services/worker/SearchManager.ts:35-50](), [docs/public/architecture/search-architecture.mdx:6-23](), [docs/public/architecture/database.mdx:10-11]()

---

## Architecture Overview

### System Component Diagram

```mermaid
graph TB
    subgraph "Natural Language Space (MCP)"
        MCP["mcp-server.ts"]
        T1["search tool"]
        T2["timeline tool"]
        T3["get_observations tool"]
        T4["get_tool_uses tool"]
    end
    
    subgraph "Code Entity Space (Worker)"
        SearchMgr["SearchManager<br/>(SearchManager.ts)"]
        Orchestrator["SearchOrchestrator<br/>(search/index.ts)"]
        TimelineSvc["TimelineService<br/>(TimelineService.ts)"]
        
        subgraph "Search Strategies"
            ChromaStrat["ChromaSearchStrategy"]
            SQLiteStrat["SQLiteSearchStrategy"]
            HybridStrat["HybridSearchStrategy"]
        end
    end
    
    subgraph "Storage Layer"
        SessionSearch["SessionSearch.ts"]
        SessionStore["SessionStore.ts"]
        ChromaSync["ChromaSync.ts"]
        
        DB[("SQLite DB<br/>claude-mem.db")]
        Vector[("ChromaDB<br/>Vector Store")]
    end
    
    MCP -- "HTTP GET/POST" --> SearchMgr
    SearchMgr --> Orchestrator
    SearchMgr --> TimelineSvc
    
    Orchestrator --> ChromaStrat
    Orchestrator --> SQLiteStrat
    Orchestrator --> HybridStrat
    
    ChromaStrat --> ChromaSync
    SQLiteStrat --> SessionSearch
    HybridStrat --> SessionSearch
    HybridStrat --> ChromaSync
    
    SessionSearch --> DB
    SessionStore --> DB
    ChromaSync --> Vector
```
The MCP tools (`search`, `timeline`, `get_observations`, `get_tool_uses`) are defined in `plugin/skills/mem-search/SKILL.md` and handled by the `mcp-server.ts` [src/servers/mcp-server.ts:11-16](). The `SearchManager` serves as a facade delegating to the modular search infrastructure [src/services/worker/SearchManager.ts:35-50](). All search requests flow through the `SearchOrchestrator`, which selects the appropriate strategy based on the input parameters.

**Sources:** [src/services/worker/SearchManager.ts:35-50](), [docs/public/architecture/search-architecture.mdx:10-21](), [plugin/skills/mem-search/SKILL.md:22-117](), [src/servers/mcp-server.ts:11-16]()

---

## Search Strategies

### Strategy Selection Logic

```mermaid
flowchart TD
    Start["search(args)"] --> Normalize["normalizeParams<br/>(SearchManager.ts)"]
    Normalize --> HasQuery{"Has query<br/>text?"}
    
    HasQuery -- "No" --> FilterOnly["SQLiteSearchStrategy<br/>(Direct SQLite Filtering)"]
    HasQuery -- "Yes" --> HasChroma{"ChromaSync<br/>available?"}
    
    HasChroma -- "No" --> FTSFallback["FTS5 Fallback<br/>(SessionSearch.ts)"]
    HasChroma -- "Yes" --> HasFilters{"Has metadata<br/>filters?"}
    
    HasFilters -- "No" --> PureSemantic["ChromaSearchStrategy"]
    HasFilters -- "Yes" --> Hybrid["HybridSearchStrategy"]
    
    FilterOnly --> Execute["Execute search"]
    PureSemantic --> Execute
    Hybrid --> Execute
    FTSFallback --> Execute
    Execute --> Return["Return Result Table"]
```

**Strategy Selection Rules:**

1.  **Filter-only (no query text)**: Skips semantic search and uses direct `SessionSearch` filtering to enable date range, project, and type queries [docs/public/architecture/database.mdx:10-11]().
2.  **Semantic Search**: Uses `ChromaSync` for vector-based retrieval when a query string is provided [src/services/worker/SearchManager.ts:64-73]().
3.  **Graceful Degradation**: If Chroma is unavailable, the system falls back to SQLite FTS5 keyword search to ensure functionality [docs/public/architecture-evolution.mdx:199-205](), [docs/public/troubleshooting.mdx:145-146]().

**Sources:** [src/services/worker/SearchManager.ts:64-92](), [docs/public/architecture/search-architecture.mdx:63-74](), [docs/public/architecture-evolution.mdx:199-205](), [docs/public/troubleshooting.mdx:145-146](), [docs/public/architecture/database.mdx:10-11]()

---

## Timeline System

The `TimelineService` constructs chronological context around anchor points with configurable depth windows [src/services/worker/TimelineService.ts:10-17]().

### Timeline Construction Flow

```mermaid
flowchart LR
    Input["timeline(anchor, depth)"]
    
    subgraph "Anchor Resolution"
        Resolve["SearchManager.searchChromaForTimeline"]
    end
    
    subgraph "Data Retrieval"
        GetAround["SessionStore.getObservationsByIds"]
        FilterDepth["TimelineService.filterByDepth"]
    end
    
    subgraph "Formatting"
        Render["SearchManager.renderTimeline"]
    end
    
    Input --> Resolve
    Resolve --> GetAround
    GetAround --> FilterDepth
    FilterDepth --> Render
    Render --> Output["Chronological Markdown"]
```

**Timeline Anchor Types:**
*   **Observation ID**: Centers the timeline around a specific numeric observation ID [src/services/worker/TimelineService.ts:21-22]().
*   **Session ID**: Centers around a session summary, identified by an "S" prefix (e.g., "S123") [src/services/worker/TimelineService.ts:23-25]().
*   **Query-based**: Uses `searchChromaForTimeline` to find the most relevant semantic match and centers the timeline around it [src/services/worker/SearchManager.ts:130-134]().

For details on window slicing and chronological sorting, see [Timeline Service](#3.5.2).

**Sources:** [src/services/worker/SearchManager.ts:130-147](), [src/services/worker/TimelineService.ts:10-37]()

---

## 3-Layer Workflow

To optimize token usage, the system enforces a 3-layer retrieval pattern. This prevents the AI from fetching high-token-count observation details before identifying relevant items. This progressive disclosure approach is explicitly documented for the AI via the `important_workflow` tool [docs/public/architecture/search-architecture.mdx:96-107]().

### Progressive Disclosure Pattern

| Layer | Tool | Data Returned | Token Impact |
| :--- | :--- | :--- | :--- |
| **1. Index** | `search()` | IDs, Titles, Timestamps, Types | ~50-100 tokens/result |
| **2. Context** | `timeline()` | Interleaved Chronological View | ~200-500 tokens total |
| **3. Details** | `get_observations()` | Narrative, Facts, Files, Concepts | ~500-1000 tokens/result |
| **4. Raw I/O** | `get_tool_uses()` | Raw tool input/output | Up to 64KB each |

**Workflow Implementation:**
1.  **Step 1**: `search` returns a compact table for surveying history [docs/public/usage/search-tools.mdx:22-32]().
2.  **Step 2**: `timeline` provides chronological context around a specific event [docs/public/usage/search-tools.mdx:34-50]().
3.  **Step 3**: `get_observations` fetches full details for a batch of validated IDs [docs/public/usage/search-tools.mdx:52-62]().
4.  **Step 4**: `get_tool_uses` retrieves the raw tool input/output, used only when the summarized observation is insufficient [plugin/skills/mem-search/SKILL.md:97-117]().

**Sources:** [plugin/skills/mem-search/SKILL.md:18-117](), [docs/public/architecture/search-architecture.mdx:96-107](), [docs/public/usage/search-tools.mdx:22-62]()

---

## Formatting and Display

The `FormattingService` handles the conversion of raw database rows into visual markdown tables used by the AI agent.

*   **Visual Clarity**: Results are formatted into tables with icons (e.g., 🎯 session, 💬 prompt, or mode-specific icons) to help the AI distinguish record types [src/services/worker/FormattingService.ts:38-69]().
*   **Token Estimation**: The system provides estimated token counts for full observations to help the AI manage its context window [src/services/worker/FormattingService.ts:30-36]().
*   **Relative Timing**: The formatter uses ditto marks (″) for consecutive items occurring at the same time to reduce visual noise [src/services/worker/FormattingService.ts:88-91]().

**Sources:** [src/services/worker/FormattingService.ts:30-125](), [src/services/worker/SearchManager.ts:143-192]()

---

# Page: Search Strategies and 3-Layer Workflow

# Search Strategies and 3-Layer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/worker/search/SearchOrchestrator.ts](src/services/worker/search/SearchOrchestrator.ts)
- [src/services/worker/search/strategies/ChromaSearchStrategy.ts](src/services/worker/search/strategies/ChromaSearchStrategy.ts)
- [src/services/worker/search/strategies/HybridSearchStrategy.ts](src/services/worker/search/strategies/HybridSearchStrategy.ts)
- [src/services/worker/search/strategies/SQLiteSearchStrategy.ts](src/services/worker/search/strategies/SQLiteSearchStrategy.ts)
- [src/services/worker/search/types.ts](src/services/worker/search/types.ts)
- [tests/worker/search-manager.test.ts](tests/worker/search-manager.test.ts)
- [tests/worker/search/search-orchestrator.test.ts](tests/worker/search/search-orchestrator.test.ts)
- [tests/worker/search/strategies/chroma-search-strategy.test.ts](tests/worker/search/strategies/chroma-search-strategy.test.ts)

</details>



This page documents the search layer of the `claude-mem` worker service: how `SearchManager` routes queries to the correct backend, how `ChromaSearchStrategy` performs vector-based semantic search, and how the 3-layer progressive disclosure workflow (`search` → `timeline` → `get_observations`) is intended to be used by callers.

---

## SearchManager Overview

`SearchManager` [src/services/worker/SearchManager.ts:35-35]() is the core search orchestration class. It delegates search logic to modular strategy classes and maintains the public interface used by the HTTP API and MCP tools.

The infrastructure it uses is managed via the `SearchOrchestrator` [src/services/worker/SearchOrchestrator.ts:25-25]():

| Class | Role |
|---|---|
| `SearchOrchestrator` | Strategy selection and coordination [src/services/worker/SearchOrchestrator.ts:25-25]() |
| `ChromaSearchStrategy` | Vector-based semantic search [src/services/worker/search/strategies/ChromaSearchStrategy.ts:17-17]() |
| `SQLiteSearchStrategy` | Structured search using SQLite [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:13-13]() |
| `HybridSearchStrategy` | Combines SQLite metadata search with Chroma ranking [src/services/worker/search/strategies/HybridSearchStrategy.ts:14-14]() |
| `TimelineService` | Logic for sorting and depth-filtering items [src/services/worker/TimelineService.ts:6-6]() |
| `FormattingService` | Renders results into Markdown tables for AI consumption [src/services/worker/FormattingService.ts:8-8]() |

`SearchManager` instantiates these components during construction, injecting `SessionSearch`, `SessionStore`, and `ChromaSync` dependencies [src/services/worker/SearchManager.ts:38-50]().

**Sources:** [src/services/worker/SearchManager.ts:35-63]()

---

## Search Routing: Three Paths

The search logic selects an execution path based on the presence of a query string and the availability of the vector database. The `SearchOrchestrator` [src/services/worker/search/SearchOrchestrator.ts:25-25]() is responsible for this decision-making.

**Diagram: Path Decision in SearchOrchestrator**

```mermaid
flowchart TD
    A["SearchOrchestrator.search(args)"] --> B{"options.query\nprovided?"}
    B -- "No" --> C["SQLiteSearchStrategy.search(options)"]
    B -- "Yes" --> D{"chromaStrategy\navailable?"}
    D -- "Yes" --> E["ChromaSearchStrategy.search(options)"]
    E -- "Chroma returns\nempty results" --> C
    D -- "No" --> F["Return empty result\n(Chroma not configured)"]
    C --> G["Return SQLite results"]
    E --> H["Return Chroma results"]
```

**Sources:** [src/services/worker/search/SearchOrchestrator.ts:42-81]()

### Path 1: Filter-Only (No Query Text)
When no `query` is provided, the `SearchOrchestrator` directly uses `SQLiteSearchStrategy` [src/services/worker/search/SearchOrchestrator.ts:51-55](). This path is for structured filtering based on properties like project, platform source, or observation type, without semantic search.

### Path 2: ChromaDB Semantic Search
If a `query` string is present and `ChromaSync` is configured (meaning `chromaStrategy` is available), the `SearchOrchestrator` attempts to use `ChromaSearchStrategy` [src/services/worker/search/SearchOrchestrator.ts:57-65](). This leverages vector-based similarity matching. If Chroma returns zero matches, it falls back to `SQLiteSearchStrategy` [src/services/worker/search/SearchOrchestrator.ts:62-63]().

### Path 3: ChromaDB Unavailable / FTS Fallback
If `ChromaSync` is not configured, `chromaStrategy` will be `null` [src/services/worker/search/SearchOrchestrator.ts:37-40](), and the `SearchOrchestrator` will return an empty result for semantic queries, indicating Chroma is not available [src/services/worker/search/SearchOrchestrator.ts:75-80](). For filter-only queries, it would still use `SQLiteSearchStrategy`.

The `findByFile` operation, which is distinct from general `search`, uses `HybridSearchStrategy` if available, otherwise falls back to `SQLiteSearchStrategy` [src/services/worker/search/SearchOrchestrator.ts:96-101]().

**Sources:** [src/services/worker/search/SearchOrchestrator.ts:42-101]()

---

## ChromaSearchStrategy Internals

`ChromaSearchStrategy` [src/services/worker/search/strategies/ChromaSearchStrategy.ts:17-17]() implements vector-based semantic search by querying ChromaDB and then hydrating the resulting IDs from the SQLite `SessionStore` [src/services/worker/search/strategies/ChromaSearchStrategy.ts:19-20]().

**Diagram: ChromaSearchStrategy.executeChromaSearch() Pipeline**

```mermaid
sequenceDiagram
    participant "SearchOrchestrator" as orchestrator
    participant "ChromaSearchStrategy" as css
    participant "ChromaSync" as chroma
    participant "SessionStore" as sqlite

    orchestrator->>css: "search(options)"
    css->>css: "buildWhereFilter(searchType, project, platformSource)"
    css->>chroma: "queryChroma(query, CHROMA_BATCH_SIZE, whereFilter)"
    chroma-->>css: "{ids[], metadatas[]}"
    css->>css: "filterByRecency(chromaResults, dateRange)"
    css->>css: "categorizeByDocType(recentItems, options)"
    css->>sqlite: "getObservationsByIds(obsIds, obsOptions)"
    css->>sqlite: "getSessionSummariesByIds(sessionIds, sessionOptions)"
    css->>sqlite: "getUserPromptsByIds(promptIds, promptOptions)"
    sqlite-->>css: "Hydrated Rows"
    css-->>orchestrator: "StrategySearchResult"
```

**Sources:** [src/services/worker/search/strategies/ChromaSearchStrategy.ts:63-139]()

### Step 1: Build Where Filter
Constructs a metadata filter for `doc_type`, `project`, and `platform_source` [src/services/worker/search/strategies/ChromaSearchStrategy.ts:141-178](). This ensures that vector results are scoped to the correct context. It also supports `merged_into_project` scoping [src/services/worker/search/strategies/ChromaSearchStrategy.ts:162-162]().

### Step 2: Recency Filter
The strategy filters results to ensure they fall within a specific time window, typically defined by `SEARCH_CONSTANTS.RECENCY_WINDOW_MS` (90 days) by default, or a custom `dateRange` [src/services/worker/search/strategies/ChromaSearchStrategy.ts:180-217]().

### Step 3: Hydrate from SQLite
ChromaDB stores embeddings and minimal metadata. To return a useful result to the AI, the strategy retrieves the full text and structured fields from `SessionStore` using the `sqlite_id` returned by Chroma [src/services/worker/search/strategies/ChromaSearchStrategy.ts:103-132](). The hydration calls also pass through `project` and `platformSource` for further filtering at the SQLite level [src/services/worker/search/strategies/ChromaSearchStrategy.ts:110-112](). Importantly, when hydrating Chroma results, the `orderBy` parameter is set to `'relevance'` to preserve the ranking provided by Chroma, rather than re-sorting by date [tests/worker/search-manager.test.ts:146-147]().

**Sources:** [src/services/worker/search/strategies/ChromaSearchStrategy.ts:19-20](), [src/services/worker/search/strategies/ChromaSearchStrategy.ts:103-132](), [src/services/worker/search/strategies/ChromaSearchStrategy.ts:141-178](), [src/services/worker/search/strategies/ChromaSearchStrategy.ts:180-217](), [tests/worker/search-manager.test.ts:146-147]()

---

## SQLiteSearchStrategy Internals

`SQLiteSearchStrategy` [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:13-13]() performs searches directly against the SQLite database using `SessionSearch` [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:14-14](). This strategy is used for filter-only queries or as a fallback when Chroma is unavailable or returns no results.

**Diagram: SQLiteSearchStrategy.search() Pipeline**

```mermaid
sequenceDiagram
    participant "SearchOrchestrator" as orchestrator
    participant "SQLiteSearchStrategy" as sss
    participant "SessionSearch" as sqliteSearch

    orchestrator->>sss: "search(options)"
    sss->>sqliteSearch: "searchObservations(query, obsOptions)"
    sss->>sqliteSearch: "searchSessions(query, baseOptions)"
    sss->>sqliteSearch: "searchUserPrompts(query, baseOptions)"
    sqliteSearch-->>sss: "Results"
    sss-->>orchestrator: "StrategySearchResult"
```

`SQLiteSearchStrategy` directly calls `sessionSearch.searchObservations`, `sessionSearch.searchSessions`, and `sessionSearch.searchUserPrompts` based on the `searchType` option [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:78-86](). It passes through all relevant filtering and ordering options, including `project`, `platformSource`, `dateRange`, and `orderBy` [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:47-47]().

**Sources:** [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:13-102]()

---

## HybridSearchStrategy Internals

`HybridSearchStrategy` [src/services/worker/search/strategies/HybridSearchStrategy.ts:14-14]() is specifically designed for `findByFile` operations. It combines the structured filtering capabilities of SQLite with the semantic ranking of Chroma.

**Diagram: HybridSearchStrategy.findByFile() Pipeline**

```mermaid
sequenceDiagram
    participant "SearchOrchestrator" as orchestrator
    participant "HybridSearchStrategy" as hss
    participant "SessionSearch" as sqliteSearch
    participant "ChromaSync" as chroma
    participant "SessionStore" as sqliteStore

    orchestrator->>hss: "findByFile(filePath, options)"
    hss->>sqliteSearch: "findByFile(filePath, filterOptions)"
    sqliteSearch-->>hss: "{observations[], sessions[]}"
    alt Observations found in SQLite
        hss->>hss: "rankAndHydrateForFile(...)"
        hss->>chroma: "queryChroma(filePath, CHROMA_BATCH_SIZE, whereFilter)"
        chroma-->>hss: "{ids[], metadatas[]}"
        hss->>hss: "intersectWithRanking(metadataIds, chromaIds)"
        hss->>sqliteStore: "getObservationsByIds(rankedIds, {orderBy: 'relevance', ...})"
        sqliteStore-->>hss: "Hydrated Observations"
    else No observations in SQLite
        hss-->>orchestrator: "{observations: [], sessions, usedChroma: false}"
    end
    hss-->>orchestrator: "{observations, sessions, usedChroma}"
```

The strategy first uses `SessionSearch.findByFile` to get all observations and sessions associated with the given `filePath` from SQLite [src/services/worker/search/strategies/HybridSearchStrategy.ts:34-35](). If observations are found, it then queries ChromaDB using the `filePath` as the query, filtering by `doc_type: 'observation'` and other project/platform filters [src/services/worker/search/strategies/HybridSearchStrategy.ts:53-56](). The `intersectWithRanking` method then combines the SQLite-found IDs with the Chroma-ranked IDs, prioritizing Chroma's ranking [src/services/worker/search/strategies/HybridSearchStrategy.ts:58-58](). Finally, the observations are hydrated from `SessionStore` in the new relevance order [src/services/worker/search/strategies/HybridSearchStrategy.ts:62-67]().

**Sources:** [src/services/worker/search/strategies/HybridSearchStrategy.ts:21-122]()

---

## The 3-Layer Progressive Disclosure Workflow

The search system enforces a 3-layer workflow to optimize token consumption and context window efficiency [plugin/skills/mem-search/SKILL.md:18-20](). This workflow is designed to allow the AI to progressively request more detail as needed, rather than receiving a large, token-heavy response upfront.

| Layer | Tool | Token Efficiency | Purpose |
|---|---|---|---|
| **1. Search** | `search` | ~50-100 tokens/result | Survey the memory index and identify relevant IDs [plugin/skills/mem-search/SKILL.md:22-30]() |
| **2. Context** | `timeline` | Variable | Get chronological context around an interesting result [plugin/skills/mem-search/SKILL.md:51-65]() |
| **3. Details** | `get_observations` | ~500-1000 tokens/result | Fetch full narratives and facts for specific IDs [plugin/skills/mem-search/SKILL.md:75-85]() |

This workflow is explicitly documented in the `SKILL.md` provided to the AI model [plugin/skills/mem-search/SKILL.md:18-85]() and enforced via the `__IMPORTANT` MCP tool [docs/public/architecture/search-architecture.mdx:96-107]().

**Sources:** [plugin/skills/mem-search/SKILL.md:18-85]()

---

## Timeline Tool

`TimelineService` [src/services/worker/TimelineService.ts:6-6]() constructs a chronological window around an "anchor" observation or session [src/services/worker/TimelineService.ts:6-7]().

**Diagram: Timeline Retrieval Flow**

```mermaid
flowchart TD
    A["SearchManager.timeline(args)"] --> B{"anchor ID or query?"}
    B -- "query" --> C["SearchManager.searchChromaForTimeline(query)"]
    B -- "anchor ID" --> D["SessionStore.getObservationsByIds([anchor])"]
    C --> E["TimelineService.buildTimeline()"]
    D --> E
    E --> F["renderTimeline()"]
    F --> G["FormattingService.formatObservationSearchRow()"]
```

**Sources:** [src/services/worker/SearchManager.ts:130-134](), [src/services/worker/SearchManager.ts:143-147](), [src/services/worker/FormattingService.ts:81-94]()

### Anchor Selection
If an `anchor` ID is not provided, the `SearchManager` performs a semantic search via `searchChromaForTimeline` to find the most relevant "anchor" observation for the given query [src/services/worker/SearchManager.ts:130-134](). This search also uses the `orderBy: 'relevance'` option to ensure the top-ranked Chroma result is chosen as the anchor [tests/worker/search-manager.test.ts:158-163]().

### Chronological Rendering
The `renderTimeline` method groups items by date and renders them as markdown tables [src/services/worker/SearchManager.ts:143-167](). It uses `formatDate` and `formatTime` utilities to provide a readable chronological flow [src/services/worker/SearchManager.ts:152-156]().

**Sources:** [src/services/worker/SearchManager.ts:130-167](), [tests/worker/search-manager.test.ts:158-163]()

---

## Class Map

**Diagram: Search subsystem class relationships**

```mermaid
classDiagram
    class SearchManager {
        -orchestrator: SearchOrchestrator
        -formatter: FormattingService
        -timelineService: TimelineService
        +search(args)
        +timeline(args)
    }
    class SearchOrchestrator {
        -chromaStrategy: ChromaSearchStrategy
        -sqliteStrategy: SQLiteSearchStrategy
        -hybridStrategy: HybridSearchStrategy
        +search(options)
        +findByFile(filePath, options)
    }
    class ChromaSearchStrategy {
        -chromaSync: ChromaSync
        -sessionStore: SessionStore
        +search(options)
    }
    class SQLiteSearchStrategy {
        -sessionSearch: SessionSearch
        +search(options)
        +findByFile(filePath, options)
    }
    class HybridSearchStrategy {
        -chromaSync: ChromaSync
        -sessionStore: SessionStore
        -sessionSearch: SessionSearch
        +findByFile(filePath, options)
    }
    class SessionSearch {
        -db: Database
        +ensureFTSTables()
        +buildFilterClause()
        +searchObservations()
        +searchSessions()
        +searchUserPrompts()
        +findByFile()
    }
    class SessionStore {
        +getObservationsByIds()
        +getSessionSummariesByIds()
        +getUserPromptsByIds()
    }
    class FormattingService {
        +formatObservationSearchRow()
        +formatSearchTips()
    }
    class ChromaSync {
        +queryChroma()
    }
    class TimelineService {
        +buildTimeline()
    }

    SearchManager --> SearchOrchestrator
    SearchManager --> FormattingService
    SearchManager --> TimelineService

    SearchOrchestrator --> ChromaSearchStrategy
    SearchOrchestrator --> SQLiteSearchStrategy
    SearchOrchestrator --> HybridSearchStrategy

    ChromaSearchStrategy --> ChromaSync
    ChromaSearchStrategy --> SessionStore

    SQLiteSearchStrategy --> SessionSearch

    HybridSearchStrategy --> ChromaSync
    HybridSearchStrategy --> SessionStore
    HybridSearchStrategy --> SessionSearch

    TimelineService --> SessionStore
    TimelineService --> SessionSearch
    TimelineService --> ChromaSync
```

**Sources:** [src/services/worker/SearchManager.ts:35-50](), [src/services/worker/search/SearchOrchestrator.ts:25-40](), [src/services/worker/search/strategies/ChromaSearchStrategy.ts:17-21](), [src/services/worker/search/strategies/SQLiteSearchStrategy.ts:13-14](), [src/services/worker/search/strategies/HybridSearchStrategy.ts:14-19](), [src/services/worker/FormattingService.ts:8-125](), [src/services/sqlite/SessionSearch.ts:18-35](), [src/services/sqlite/SessionStore.ts:18-20]()

---

# Page: Timeline Service

# Timeline Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/skills/mem-search/SKILL.md](plugin/skills/mem-search/SKILL.md)
- [src/servers/mcp-server.ts](src/servers/mcp-server.ts)
- [src/services/context-generator.ts](src/services/context-generator.ts)
- [src/services/worker/FormattingService.ts](src/services/worker/FormattingService.ts)
- [src/services/worker/SearchManager.ts](src/services/worker/SearchManager.ts)
- [src/services/worker/TimelineService.ts](src/services/worker/TimelineService.ts)
- [src/services/worker/http/routes/CloudSyncRoutes.ts](src/services/worker/http/routes/CloudSyncRoutes.ts)
- [src/services/worker/http/routes/MemoryRoutes.ts](src/services/worker/http/routes/MemoryRoutes.ts)
- [tests/context/formatters/agent-formatter.test.ts](tests/context/formatters/agent-formatter.test.ts)
- [tests/hooks/server-client.test.ts](tests/hooks/server-client.test.ts)
- [tests/sqlite/session-store-empty-title.test.ts](tests/sqlite/session-store-empty-title.test.ts)
- [tests/worker/SearchManager.timeline-anchor.test.ts](tests/worker/SearchManager.timeline-anchor.test.ts)
- [tests/worker/http/routes/cloud-sync-routes.test.ts](tests/worker/http/routes/cloud-sync-routes.test.ts)
- [tests/worker/http/routes/data-routes-coercion.test.ts](tests/worker/http/routes/data-routes-coercion.test.ts)
- [tests/worker/http/routes/memory-routes.test.ts](tests/worker/http/routes/memory-routes.test.ts)

</details>



The `TimelineService` provides chronological context construction around anchor points in the observation history. It combines observations, session summaries, and user prompts into a unified timeline, filters by configurable depth windows, and supports the chronological context construction used by the AI agent to understand past workflows.

For search strategy orchestration and result ranking, see [Search Strategies and 3-Layer Workflow](3.5.1). For context injection and MEMORY.md generation, see [Context Generation](3.7).

---

## Core Concepts

The `TimelineService` operates on three key abstractions:

### Timeline Items

A `TimelineItem` is a unified wrapper around the three primary document types stored in SQLite:

| Property | Type | Description |
|----------|------|-------------|
| `type` | `'observation' \| 'session' \| 'prompt'` | Document type discriminator [src/services/worker/TimelineService.ts:5]() |
| `data` | `ObservationSearchResult \| SessionSummarySearchResult \| UserPromptSearchResult` | Underlying record data [src/services/worker/TimelineService.ts:6]() |
| `epoch` | `number` | Creation timestamp (milliseconds since epoch) for chronological sorting [src/services/worker/TimelineService.ts:7]() |

**Sources:** [src/services/worker/TimelineService.ts:4-8]()

### Anchors

An **anchor** is a reference point around which to construct timeline context. In the `SearchManager` implementation, anchors are resolved as follows:

- **Observation ID** (number): Direct reference to an observation record [src/services/worker/TimelineService.ts:22]().
- **Session ID** (string): Session summary identifier prefixed with 'S' (e.g., `"S123"`) [src/services/worker/TimelineService.ts:23-25]().
- **Timestamp fallback**: If no specific ID is found, the service can find the nearest item based on an `anchorEpoch` [src/services/worker/TimelineService.ts:27-28]().

The anchor determines the center of the timeline window. Items before and after are filtered by depth parameters. The `SearchManager` handles the parsing of anchor IDs, including coercing string representations of numeric IDs and `S<id>` session IDs [tests/worker/SearchManager.timeline-anchor.test.ts:147-179]().

### Depth Windows

Depth parameters control how many records to include around an anchor:

- **`depth_before`**: Number of timeline items to include *before* the anchor [src/services/worker/TimelineService.ts:15]().
- **`depth_after`**: Number of timeline items to include *after* the anchor [src/services/worker/TimelineService.ts:16]().

Example: With `depth_before=5` and `depth_after=5`, the timeline shows 5 items preceding the anchor, the anchor itself, and 5 items following it (total: 11 items) [plugin/skills/mem-search/SKILL.md:113]().

---

## Timeline Generation Logic

The `TimelineService` is utilized by the `SearchManager` to provide the "Layer 2" workflow described in the `SKILL.md` documentation [plugin/skills/mem-search/SKILL.md:51-65]().

### Depth Filtering Logic

The `filterByDepth` method implements the windowing logic [src/services/worker/TimelineService.ts:11-36]():

1.  **Index Resolution**: It finds the `anchorIndex` in the provided array of `TimelineItem` objects by matching the `anchorId` or finding the closest `epoch` [src/services/worker/TimelineService.ts:20-29]().
2.  **Slicing**: It calculates the `startIndex` (clamped to 0) and `endIndex` (clamped to array length) based on the requested depths [src/services/worker/TimelineService.ts:33-34]().
3.  **Extraction**: Returns a slice of the items representing the chronological window [src/services/worker/TimelineService.ts:35]().

### Rendering and Formatting

While `TimelineService` handles the filtering, the `SearchManager` performs the final rendering into Markdown via its private `renderTimeline` method [src/services/worker/SearchManager.ts:143-147]():

-   **Grouping**: Items are grouped by date using `formatDate` [src/services/worker/SearchManager.ts:150-157]().
-   **Interleaving**: Observations, Sessions (`🎯`), and Prompts (`💬`) are interleaved chronologically [src/services/worker/SearchManager.ts:173-195]().
-   **Anchor Marking**: The specific anchor item is highlighted with an `<- **ANCHOR**` marker [src/services/worker/SearchManager.ts:189]().

---

## System Architecture Bridge

The following diagram bridges the Natural Language requests from the AI Agent to the specific code entities in the Timeline system.

```mermaid
graph LR
    subgraph "Natural Language Space (AI Agent)"
        PromptNL["'What happened before we fixed the auth bug?'"]
        ToolCallNL["timeline(anchor=11131, depth_before=5)"]
    end

    subgraph "Code Entity Space (claude-mem)"
        SM[SearchManager.ts]
        TS[TimelineService.ts]
        SS[SessionSearch.ts]
        FS[FormattingService.ts]
        DB[(SQLite: observations, sessions, user_prompts)]
        MCP[mcp-server.ts]
    end

    PromptNL --> ToolCallNL
    ToolCallNL --> MCP: "MCP Tool Call: timeline"
    MCP --> SM: "SM.timeline() call"
    SM -- "getObservationsByEpochRange" --> SS
    SM -- "getSessionsByEpochRange" --> SS
    SM -- "getUserPromptsByEpochRange" --> SS
    SS -- "query DB" --> DB
    DB -- "rows" --> SS
    SS -- "results" --> SM
    SM -- "filterByDepth(TimelineItem[])" --> TS
    TS -- "filtered items" --> SM
    SM -- "renderTimeline(filteredItems)" --> SM
    SM -- "formatObservationSearchRow" --> FS
    SM -- "formatSessionSearchRow" --> FS
    SM -- "formatUserPromptSearchRow" --> FS
    FS -- "markdown row" --> SM
    SM -- "formatted timeline string" --> MCP
    MCP -- "response" --> ToolCallNL
```
Sources: [src/services/worker/SearchManager.ts:35-50](), [src/services/worker/TimelineService.ts:10-37](), [src/services/worker/FormattingService.ts:81-94](), [plugin/skills/mem-search/SKILL.md:51-73](), [src/servers/mcp-server.ts:11-42]()

---

## Data Structures

### TimelineItem Interface

Unified representation used throughout the service [src/services/worker/TimelineService.ts:4-8]():

```typescript
export interface TimelineItem {
  type: 'observation' | 'session' | 'prompt';
  data: ObservationSearchResult | SessionSummarySearchResult | UserPromptSearchResult;
  epoch: number;
}
```

### Formatting Rows

The `FormattingService` provides specialized row formatting for the timeline tables [src/services/worker/FormattingService.ts:81-124]():

| Method | Target Type | Icon |
|--------|-------------|------|
| `formatObservationSearchRow` | `ObservationSearchResult` | Dynamic (based on mode) [src/services/worker/FormattingService.ts:84]() |
| `formatSessionSearchRow` | `SessionSummarySearchResult` | `🎯` [src/services/worker/FormattingService.ts:99]() |
| `formatUserPromptSearchRow` | `UserPromptSearchResult` | `💬` [src/services/worker/FormattingService.ts:113]() |

---

## Timeline API Flow

The `TimelineService` logic is triggered via the `SearchManager` after a semantic or keyword search identifies an anchor.

```mermaid
sequenceDiagram
    participant Client as MCP Client / HTTP
    participant SM as SearchManager
    participant SS as SessionSearch
    participant TS as TimelineService
    participant FS as FormattingService
    
    Client->>SM: timeline(query, anchor, depth_before, depth_after, project)
    
    alt Anchor provided (ID or S<ID>)
        SM->>TS: resolveAnchor(anchor, project)
        TS-->>SM: anchorId, anchorEpoch
    else Query provided
        SM->>SM: searchChromaForTimeline(query, project)
        SM->>SS: getObservationsByIds(chroma_ids)
        SS-->>SM: ObservationSearchResult[]
        SM->>TS: resolveAnchorFromQuery(observations)
        TS-->>SM: anchorId, anchorEpoch
    end
    
    SM->>SS: getObservationsByEpochRange(anchorEpoch, depth_before, depth_after, project)
    SS-->>SM: ObservationSearchResult[]
    
    SM->>SS: getSessionsByEpochRange(anchorEpoch, depth_before, depth_after, project)
    SS-->>SM: SessionSummarySearchResult[]
    
    SM->>SS: getUserPromptsByEpochRange(anchorEpoch, depth_before, depth_after, project)
    SS-->>SM: UserPromptSearchResult[]
    
    SM->>TS: buildTimelineItems(observations, sessions, prompts)
    TS-->>SM: Unfiltered TimelineItem[]
    
    SM->>TS: filterByDepth(items, anchorId, depth_before, depth_after)
    TS-->>SM: Filtered TimelineItem[]
    
    SM->>SM: renderTimeline(filteredItems, anchorId, cwd)
    SM->>FS: formatObservationSearchRow(obs)
    SM->>FS: formatSessionSearchRow(session)
    SM->>FS: formatUserPromptSearchRow(prompt)
    FS-->>SM: markdown row
    
    SM-->>Client: formatted timeline markdown
```
Sources: [src/services/worker/SearchManager.ts:130-195](), [src/services/worker/TimelineService.ts:11-36](), [src/services/worker/FormattingService.ts:81-124](), [tests/worker/SearchManager.timeline-anchor.test.ts:130-202]()

---

## Token Economics

The `TimelineService` facilitates the 3-Layer Workflow by providing low-token-density context. This ensures the agent only fetches high-density full details (`get_observations`) for relevant IDs [plugin/skills/mem-search/SKILL.md:18-21]().

| Feature | Tokens (Estimate) | Source |
|---------|-------------------|--------|
| Timeline/Search Row | ~50-100 tokens | [plugin/skills/mem-search/SKILL.md:30]() |
| Full Observation | ~500-1000 tokens | [plugin/skills/mem-search/SKILL.md:94]() |
| Token Estimation | `Math.ceil(size / 4)` | [src/services/worker/FormattingService.ts:35]() |

**Sources:** [src/services/worker/FormattingService.ts:30-36](), [plugin/skills/mem-search/SKILL.md:122-128]()

---

# Page: MCP Server and Tools

# MCP Server and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.markdownlint.json](.markdownlint.json)
- [docs/public/smart-explore-benchmark.mdx](docs/public/smart-explore-benchmark.mdx)
- [plugin/skills/mem-search/SKILL.md](plugin/skills/mem-search/SKILL.md)
- [plugin/skills/smart-explore/SKILL.md](plugin/skills/smart-explore/SKILL.md)
- [src/servers/mcp-server.ts](src/servers/mcp-server.ts)
- [src/servers/mcp-tool-visibility.ts](src/servers/mcp-tool-visibility.ts)
- [src/services/context-generator.ts](src/services/context-generator.ts)
- [src/services/smart-file-read/parser.ts](src/services/smart-file-read/parser.ts)
- [src/services/smart-file-read/search.ts](src/services/smart-file-read/search.ts)
- [src/services/worker/FormattingService.ts](src/services/worker/FormattingService.ts)
- [src/services/worker/SearchManager.ts](src/services/worker/SearchManager.ts)
- [src/services/worker/TimelineService.ts](src/services/worker/TimelineService.ts)
- [tests/servers/mcp-runtime-tool-visibility.test.ts](tests/servers/mcp-runtime-tool-visibility.test.ts)
- [tests/servers/mcp-tool-schemas.test.ts](tests/servers/mcp-tool-schemas.test.ts)
- [tests/services/smart-file-read/grammar-lib-reuse.test.ts](tests/services/smart-file-read/grammar-lib-reuse.test.ts)
- [tests/services/smart-file-read/tree-sitter-bin-windows.test.ts](tests/services/smart-file-read/tree-sitter-bin-windows.test.ts)
- [tests/utils/skill-docs-placement.test.ts](tests/utils/skill-docs-placement.test.ts)

</details>



## Purpose and Scope

The MCP Server provides AI agents with programmatic access to `claude-mem`'s memory system and AST-powered code exploration capabilities through standardized MCP (Model Context Protocol) tools [src/servers/mcp-server.ts:11-16](). This component acts as a bridge that translates MCP tool calls into HTTP requests to the **Worker Service API** [src/servers/mcp-server.ts:71-74]() or the **Server Beta REST API** [src/servers/mcp-server.ts:131-135](). It handles `stdio` transport for Claude Desktop integration [src/servers/mcp-server.ts:11-12]() and exposes tree-sitter-based code navigation tools [src/servers/mcp-server.ts:19-20]().

Sources: [src/servers/mcp-server.ts:1-25]()

---

## MCP Server Architecture

### Process Model and Lifecycle

The MCP server is a Node.js process that can be auto-started by the `ensureWorkerStarted` logic if it detects the worker is not running [src/servers/mcp-server.ts:18](). It communicates via `stdio` transport using the `@modelcontextprotocol/sdk` [src/servers/mcp-server.ts:11-12]() and delegates data operations to either the local Worker HTTP API or the Server Beta REST core [src/servers/mcp-server.ts:71-74](), [src/servers/mcp-server.ts:131-135]().

**MCP Server Initialization Flow**

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude Desktop)"
    participant MCP as "mcp-server.cjs"
    participant WS as "worker-service.cjs"
    participant TS as "tree-sitter"

    Client->>MCP: "Spawn via stdio"
    MCP->>MCP: "Redirect console.log to stderr"
    MCP->>WS: "verifyWorkerConnection() /api/health"
    alt Worker Missing
        MCP->>MCP: "ensureWorkerStarted()"
    end
    MCP->>Client: "ListToolsRequest"
    
    Note over Client,TS: "Tool Execution"
    Client->>MCP: "CallToolRequest (search)"
    MCP->>WS: "workerHttpRequest(/api/search)"
    WS-->>MCP: "JSON results"
    MCP-->>Client: "Formatted Table"

    Client->>MCP: "CallToolRequest (smart_outline)"
    MCP->>TS: "parseFile(path)"
    TS-->>MCP: "AST Symbols"
    MCP-->>Client: "formatFoldedView()"
```

Sources: [src/servers/mcp-server.ts:11-12](), [src/servers/mcp-server.ts:121-129](), [src/servers/mcp-server.ts:18-20](), [src/servers/mcp-server.ts:7-9]()

### Transport and Protocol Considerations

The MCP server uses `stdio` transport where `stdout` must be reserved for JSON-RPC protocol messages [src/servers/mcp-server.ts:11-12](). To prevent accidental protocol corruption, `console.log` is intercepted and redirected to `stderr` [src/servers/mcp-server.ts:7-9]():

```typescript
console['log'] = (...args: any[]) => {
  logger.error('CONSOLE', 'Intercepted console output (MCP protocol protection)', undefined, { args });
};
```

Sources: [src/servers/mcp-server.ts:7-12]()

### Worker API Delegation Pattern

The MCP server delegates memory-related business logic to the **Worker Service** HTTP API [src/servers/mcp-server.ts:71-74](). It maps tool calls to specific endpoints [src/servers/mcp-server.ts:71-73]().

| MCP Tool | Worker Endpoint | Method |
|----------|----------------|---------|
| `search` | `/api/search` | GET |
| `timeline` | `/api/timeline` | GET |
| `get_observations` | `/api/observations/batch` | POST |

Sources: [src/servers/mcp-server.ts:71-74](), [src/servers/mcp-server.ts:101-119]()

---

## Memory Search Tools

The MCP server exposes tools that implement a token-efficient 3-layer workflow for searching persistent memory [plugin/skills/mem-search/SKILL.md:18-21]().

### 3-Layer Workflow Architecture

The workflow enforces progressive disclosure to minimize token consumption [plugin/skills/mem-search/SKILL.md:20]():

1.  **search** - Returns a compact index (~50-100 tokens/result) [plugin/skills/mem-search/SKILL.md:22-30]().
2.  **timeline** - Retrieves chronological context around anchor points [plugin/skills/mem-search/SKILL.md:51-57]().
3.  **get_observations** - Fetches full details only for filtered IDs (~500-1,000 tokens/result) [plugin/skills/mem-search/SKILL.md:75-84]().
4.  **get_tool_uses** - Fetches raw tool I/O for specific tool calls [plugin/skills/mem-search/SKILL.md:98-104]().

**Token Economics**

| Approach | Tokens | Savings |
|----------|--------|---------|
| Search Index | ~50-100 / result | 10x vs Full Fetch |
| Full Observation | ~500-1000 / result | Baseline |
| Raw Tool Body | up to 64 KB | Avoid 95% of the time |

Sources: [plugin/skills/mem-search/SKILL.md:122-127](), [src/services/worker/FormattingService.ts:30-36]()

### search Tool

Returns a compact index of matching observations with filtering capabilities. In the backend, `SearchManager` orchestrates this via `SearchOrchestrator` which uses `SessionSearch` for SQLite FTS/filters and `ChromaSync` for semantic search [src/services/worker/SearchManager.ts:35-50]().

**Input Schema Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | string | Search term [plugin/skills/mem-search/SKILL.md:41]() |
| `limit` | number | Max results (default 20) [plugin/skills/mem-search/SKILL.md:42]() |
| `project` | string | Project name filter [plugin/skills/mem-search/SKILL.md:43]() |
| `type` | string | "observations", "sessions", or "prompts" [plugin/skills/mem-search/SKILL.md:44]() |
| `obs_type` | string | Filter by observation type (e.g., bugfix, feature) [plugin/skills/mem-search/SKILL.md:45]() |
| `dateStart` | string | YYYY-MM-DD or epoch ms [plugin/skills/mem-search/SKILL.md:46]() |
| `dateEnd` | string | YYYY-MM-DD or epoch ms [plugin/skills/mem-search/SKILL.md:47]() |
| `offset` | number | Skip N results [plugin/skills/mem-search/SKILL.md:48]() |
| `orderBy` | string | "date_desc" (default), "date_asc", "relevance" [plugin/skills/mem-search/SKILL.md:49]() |

Sources: [src/services/worker/SearchManager.ts:152-185](), [plugin/skills/mem-search/SKILL.md:39-49]()

### timeline Tool

Retrieves chronological context around a specific observation or query result [plugin/skills/mem-search/SKILL.md:51-57](). The `SearchManager` can automatically find an anchor observation if only a query is provided by performing a semantic search via Chroma [src/services/worker/SearchManager.ts:130-134]().

**Input Schema Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `anchor` | number | Observation ID to center around [plugin/skills/mem-search/SKILL.md:69]() |
| `query` | string | Find anchor automatically if anchor not provided [plugin/skills/mem-search/SKILL.md:70]() |
| `depth_before`| number | Items before anchor (default 5) [plugin/skills/mem-search/SKILL.md:71]() |
| `depth_after` | number | Items after anchor (default 5) [plugin/skills/mem-search/SKILL.md:72]() |
| `project` | string | Project name filter [plugin/skills/mem-search/SKILL.md:73]() |

Sources: [src/services/worker/SearchManager.ts:143-160](), [plugin/skills/mem-search/SKILL.md:67-73]()

### get_observations Tool

Fetches the complete details for a list of observation IDs [plugin/skills/mem-search/SKILL.md:75-84]().

**Input Schema Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `ids` | array of numbers | Observation IDs to fetch [plugin/skills/mem-search/SKILL.md:89]() |
| `orderBy` | string | "date_desc" (default), "date_asc" [plugin/skills/mem-search/SKILL.md:90]() |
| `limit` | number | Max observations to return [plugin/skills/mem-search/SKILL.md:91]() |
| `project` | string | Project name filter [plugin/skills/mem-search/SKILL.md:92]() |

Sources: [plugin/skills/mem-search/SKILL.md:88-93]()

### get_tool_uses Tool

Retrieves the raw `tool_input` and `tool_response` for specific tool calls, which are typically summarized into observations [plugin/skills/mem-search/SKILL.md:98-104](). This tool should be used sparingly due to the large token cost of raw tool outputs [plugin/skills/mem-search/SKILL.md:106-109]().

**Input Schema Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `ids` | array | Numeric `tool_uses` ids OR opaque `tool_use_id` strings [plugin/skills/mem-search/SKILL.md:113]() |
| `limit` | number | Max rows to return [plugin/skills/mem-search/SKILL.md:114]() |
| `project` | string | Project name filter [plugin/skills/mem-search/SKILL.md:115]() |
| `contentSessionId` | string | Restrict to one session [plugin/skills/mem-search/SKILL.md:116]() |

Sources: [plugin/skills/mem-search/SKILL.md:112-117]()

---

## Server Beta Runtime Support

In `server` mode (which includes legacy `server-beta` settings), the MCP server bypasses the local worker and talks directly to the cloud REST API via the `ServerV1PostgresRoutes` [tests/servers/mcp-tool-schemas.test.ts:129-131](). This is managed via the `selectRuntime` function and `buildServerContext` [src/servers/mcp-server.ts:158-166]().

**Cloud/Local Duality**

```mermaid
graph LR
    MCP["mcp-server.ts"]
    WS["worker-service.cjs"]
    Beta["Server Beta REST API"]
    
    MCP -- "runtime: 'worker'" --> WS
    MCP -- "runtime: 'server'" --> Beta
    
    subgraph "Local Resources"
        WS --> SQLite["SessionSearch (SQLite)"]
        WS --> Chroma["ChromaSync (ChromaDB)"]
    end
    
    subgraph "Cloud Resources"
        Beta --> PG["Postgres"]
        Beta --> Queue["Job Queue"]
    end
```

Sources: [src/servers/mcp-server.ts:155-172](), [tests/servers/mcp-tool-schemas.test.ts:129-131]()

### Server Beta Only Tools

Certain tools are only available when `claude-mem` is configured to use the `server` runtime. These tools interact with the remote Server Beta REST API for operations like adding observations, recording events, and searching [src/servers/mcp-tool-visibility.ts:4-13]().

| Tool Name | Description |
|---|---|
| `observation_add` | Adds a new observation to the server. |
| `observation_record_event` | Records an event on the server. |
| `observation_search` | Searches observations on the server. |
| `observation_context` | Retrieves context for observations from the server. |
| `observation_generation_status` | Checks the status of an observation generation job on the server. |
| `memory_add` | Adds memory to the server. |
| `memory_search` | Searches memory on the server. |
| `memory_context` | Retrieves context for memory from the server. |

The `getAdvertisedMcpToolsForRuntime` function filters the list of available tools based on the currently selected runtime [src/servers/mcp-tool-visibility.ts:17-29]().

Sources: [src/servers/mcp-tool-visibility.ts:4-29](), [tests/servers/mcp-tool-schemas.test.ts:59-114]()

---

## Smart Explore Tools (AST-Powered)

Smart Explore provides structural code search using **tree-sitter** AST parsing [src/servers/mcp-server.ts:19-20](). This skill is designed to override default exploration behavior, encouraging the use of `smart_search`, `smart_outline`, and `smart_unfold` over traditional `Read`, `Grep`, and `Glob` for code files [plugin/skills/smart-explore/SKILL.md:8-11]().

### 3-Layer Workflow for Code Exploration

Similar to memory search, Smart Explore employs a 3-layer workflow for token-optimized code exploration [plugin/skills/smart-explore/SKILL.md:25-26]():

1.  **smart_search** - Discovers files and symbols across a directory [plugin/skills/smart-explore/SKILL.md:28-32]().
2.  **smart_outline** - Gets the structural skeleton of a single file [plugin/skills/smart-explore/SKILL.md:56-58]().
3.  **smart_unfold** - Sees the full implementation of a specific symbol [plugin/skills/smart-explore/SKILL.md:69-77]().

**Token Economics for Code Exploration**

| Approach | Tokens | Use Case |
|----------|--------|----------|
| `smart_outline` | ~1,000-2,000 | "What's in this file?" |
| `smart_unfold` | ~400-2,100 | "Show me this function" |
| `smart_search` | ~2,000-6,000 | "Find all X across the codebase" |
| `search + unfold` | ~3,000-8,000 | End-to-end: find and read (the primary workflow) |
| `Read` (full file) | ~12,000+ | When you truly need everything |
| `Explore agent` | ~39,000-59,000 | Cross-file synthesis with narrative |

This workflow offers significant token savings (4-8x for file understanding, 11-18x for codebase exploration) compared to reading full files or using an `Explore agent` [plugin/skills/smart-explore/SKILL.md:145-147]().

Sources: [plugin/skills/smart-explore/SKILL.md:135-147]()

### smart_search Tool

Walks directories and parses code files to return ranked symbols with signatures [src/servers/mcp-server.ts:19](). It replaces the traditional Glob → Grep → Read discovery cycle [plugin/skills/smart-explore/SKILL.md:39-40]().

**Implementation Architecture**

```mermaid
graph TB
    Input["Input: query, path, max_results, file_pattern"]
    Search["searchCodebase()"]
    Parser["parseFile() (tree-sitter)"]
    Ranker["Symbol Ranker"]
    Output["Ranked Symbols + Folded File Views"]
    
    Input --> Search
    Search --> Parser
    Parser --> Ranker
    Ranker --> Output
    
    subgraph "Language Grammars"
        TS["tree-sitter-typescript"]
        PY["tree-sitter-python"]
        GO["tree-sitter-go"]
        RS["tree-sitter-rust"]
        // ... many more
    end
    
    Parser -.-> TS
    Parser -.-> PY
    Parser -.-> GO
    Parser -.-> RS
```

**Input Schema Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | string | What to search for (function name, concept, class name) [plugin/skills/smart-explore/SKILL.md:48]() |
| `path` | string | Root directory to search (defaults to cwd) [plugin/skills/smart-explore/SKILL.md:49]() |
| `max_results` | number | Max matching symbols, default 20, max 50 [plugin/skills/smart-explore/SKILL.md:50]() |
| `file_pattern` | string | Filter to specific files/paths [plugin/skills/smart-explore/SKILL.md:51]() |

Sources: [src/servers/mcp-server.ts:19-20](), [src/services/smart-file-read/search.ts:1-19](), [src/services/smart-file-read/parser.ts:1-20](), [plugin/skills/smart-explore/SKILL.md:47-52]()

### smart_outline Tool

Returns the complete structural skeleton of a file, including all functions, classes, and methods [src/servers/mcp-server.ts:20](). It uses `formatFoldedView` to provide a high-level map of the code [src/servers/mcp-server.ts:20]().

**Input Schema Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `file_path` | string | Path to the file [plugin/skills/smart-explore/SKILL.md:65]() |

Sources: [src/servers/mcp-server.ts:20](), [plugin/skills/smart-explore/SKILL.md:64-65]()

### smart_unfold Tool

Expands a single symbol to its full source code implementation [src/servers/mcp-server.ts:20](). It uses `unfoldSymbol` to extract specific AST nodes, ensuring completeness regardless of symbol size [src/servers/mcp-server.ts:20]().

**Input Schema Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `file_path` | string | Path to the file (as returned by search/outline) [plugin/skills/smart-explore/SKILL.md:79]() |
| `symbol_name` | string | Name of the function/class/method to expand [plugin/skills/smart-explore/SKILL.md:80]() |

Sources: [src/servers/mcp-server.ts:20](), [plugin/skills/smart-explore/SKILL.md:78-81]()

### Tree-sitter Grammar Management

The `parseFile` function in `src/services/smart-file-read/parser.ts` handles the detection of programming languages and the resolution of corresponding tree-sitter grammars [src/services/smart-file-read/parser.ts:77-136](). Grammars are compiled once into `<data-dir>/tree-sitter-libs` and reused across calls to avoid recompilation overhead [tests/services/smart-file-read/grammar-lib-reuse.test.ts:8-12]().

**Supported Languages**

The `LANG_MAP` and `GRAMMAR_PACKAGES` constants define the supported file extensions and their corresponding tree-sitter grammar packages [src/services/smart-file-read/parser.ts:35-107]().

| Language | Extensions |
|----------|-----------|
| JavaScript | `.js`, `.mjs`, `.cjs` |
| TypeScript | `.ts` |
| TSX / JSX | `.tsx`, `.jsx` |
| Python | `.py`, `.pyw` |
| Go | `.go` |
| Rust | `.rs` |
| Ruby | `.rb` |
| Java | `.java` |
| C | `.c`, `.h` |
| C++ | `.cpp`, `.cc`, `.cxx`, `.hpp`, `.hh` |
| Kotlin | `.kt`, `.kts` |
| Swift | `.swift` |
| PHP | `.php` |
| Lua | `.lua` |
| Scala | `.scala`, `.sc` |
| Bash | `.sh`, `.bash`, `.zsh` |
| Haskell | `.hs` |
| Zig | `.zig` |
| CSS | `.css` |
| SCSS | `.scss` |
| TOML | `.toml` |
| YAML | `.yml`, `.yaml` |
| SQL | `.sql` |
| Markdown | `.md`, `.mdx` |

Files with unrecognized extensions fall back to text-based parsing [plugin/skills/smart-explore/SKILL.md:157]().

Sources: [src/services/smart-file-read/parser.ts:35-107](), [tests/utils/skill-docs-placement.test.ts:20-36]()

---

## Tool Handler Implementation

### HTTP Delegation Logic

The MCP server uses `workerHttpRequest` to communicate with the background worker [src/servers/mcp-server.ts:17]().

```typescript
async function callWorker(
  endpoint: string,
  opts: { query?: Record<string, any>; body?: Record<string, any>; text?: boolean } = {}
): Promise<{ content: Array<{ type: 'text'; text: string }>; isError?: boolean }> {
  // ... builds searchParams or JSON body
  const response = await workerHttpRequest(apiPath, { method: opts.body ? 'POST' : 'GET', ... });
  // ... returns formatted MCP response
}
```

Sources: [src/servers/mcp-server.ts:71-119]()

### Server Beta Authentication

When running in `server` mode, MCP tools authenticate using the `requirePostgresServerAuth` middleware [src/server/routes/v1/ServerV1PostgresRoutes.ts:153-162](). This ensures that the `RecallBackend` only accesses data for the team associated with the provided API key [src/server/mcp/recall-mcp-server.ts:5-9]().

Sources: [src/server/routes/v1/ServerV1PostgresRoutes.ts:153-162](), [src/server/mcp/recall-mcp-server.ts:25-33]()

---

# Page: Context Generation

# Context Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/scripts/context-generator.cjs](plugin/scripts/context-generator.cjs)
- [plugin/ui/viewer-bundle.js](plugin/ui/viewer-bundle.js)
- [src/services/context/ContextConfigLoader.ts](src/services/context/ContextConfigLoader.ts)
- [tests/context/context-config-observation-filters.test.ts](tests/context/context-config-observation-filters.test.ts)

</details>



Context Generation is the process of synthesizing historical memory into structured formats for AI sessions. It transforms raw observations and session summaries from the database into a chronological timeline, calculates the economic value of memory recall, and optimizes the output for both LLM token efficiency and human readability.

For details on the generation pipeline and token economics, see [Context Builder Pipeline](#3.7.1).
For details on the specific markdown structure and section formatting, see [MEMORY.md Format](#3.7.2).

## Overview

Context generation is primarily orchestrated by the `generateContext` and `generateContextWithStats` functions in `ContextBuilder.ts` [src/services/context/ContextBuilder.ts:162-209](). It is triggered during session initialization or on-demand via the Worker API.

1.  **Session Initialization**: The `generateContext` function (exported via `context-generator.cjs`) fetches context to provide it to the AI session [plugin/scripts/context-generator.cjs:1-5]().
2.  **Configuration Loading**: The process begins by loading settings via `loadContextConfig`, which reads parameters like `totalObservationCount` and `sessionCount` from the system settings [src/services/context/ContextBuilder.ts:166](). This configuration also includes filters for `observationTypes` and `observationConcepts` which can be set via `CLAUDE_MEM_CONTEXT_OBSERVATION_TYPES` and `CLAUDE_MEM_CONTEXT_OBSERVATION_CONCEPTS` environment variables or `settings.json` [src/services/context/ContextConfigLoader.ts:32-49]().
3.  **Cross-Project Support**: The system can generate context for multiple projects simultaneously by querying observations and summaries across a list of project names [src/services/context/ObservationCompiler.ts:88-135]().
4.  **Database Integration**: It initializes a `SessionStore` to query the SQLite database for relevant `observations` and `session_summaries` [src/services/context/ContextBuilder.ts:178-189]().

Sources: [src/services/context/ContextBuilder.ts:162-209](), [plugin/scripts/context-generator.cjs:1-5](), [src/services/context/ObservationCompiler.ts:88-135](), [src/services/sqlite/SessionStore.ts:66-84](), [src/services/context/ContextConfigLoader.ts:32-49](), [tests/context/context-config-observation-filters.test.ts:9-10]()

## Context Generation Architecture

The system bridges the "Natural Language Space" (narratives, facts, and concepts) with the "Code Entity Space" (database records and token counts) through a structured pipeline.

**System Entity Mapping**
The following diagram illustrates how natural language inputs are processed into structured code entities for context generation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Narrative["Observation Narrative"]
        Facts["Observation Facts"]
        UserPrompt["User Prompt Text"]
        ConfigFilters["CLAUDE_MEM_CONTEXT_OBSERVATION_TYPES / _CONCEPTS"]
    end

    subgraph "Code Entity Space"
        DB[("SQLite: SessionStore")]
        Builder["ContextBuilder.ts"]
        Compiler["ObservationCompiler.ts"]
        AgentFormatter["AgentFormatter.ts"]
        HumanFormatter["HumanFormatter.ts"]
        ContextConfigLoader["ContextConfigLoader.ts"]
    end

    Narrative -->|Extracted via AI Agent| DB
    Facts -->|Extracted via AI Agent| DB
    UserPrompt -->|Captured via UserPromptSubmit Hook| DB
    ConfigFilters -->|Loaded by| ContextConfigLoader
    ContextConfigLoader -->|ContextConfig| Builder

    DB -->|Observation Records| Compiler
    Compiler -->|Timeline Items| Builder
    Builder -->|Structured Data| AgentFormatter
    Builder -->|Structured Data| HumanFormatter
    
    AgentFormatter -->|Markdown Context| OutputAgent["Claude Session Context"]
    HumanFormatter -->|ANSI/Markdown| OutputHuman["Terminal/UI Display"]
```

**Context Generation Pipeline**
The `ContextBuilder` acts as the central orchestrator, utilizing the `ObservationCompiler` to query interleaved data from the database [src/services/context/ContextBuilder.ts:184-189](). It then applies token economics calculations via `calculateTokenEconomics` [src/services/context/ContextBuilder.ts:75]() and performs section rendering using specialized components like `HeaderRenderer`, `TimelineRenderer`, and `SummaryRenderer` [src/services/context/ContextBuilder.ts:77-91]().

Sources: [src/services/context/ContextBuilder.ts:72-99](), [src/services/context/ObservationCompiler.ts:18-61](), [src/services/context/ObservationCompiler.ts:63-86]()

## Formatting and Visualization

The system employs different formatting strategies depending on whether the output is intended for the AI model (Agent) or a human user.

### 1. LLM-Optimized Context (Agent)
The primary output for Claude sessions is a structured Markdown timeline. It focuses on high information density.
*   **Token Economics**: Displays "read" tokens (current injection cost) vs "work" tokens (original discovery cost) [src/services/context/ContextBuilder.ts:156-157]().
*   **Selective Detail**: Only a subset of observations (defined by `config.fullObservationCount`) include the full narrative or facts; others are rendered as compact items to save tokens [src/services/context/ContextBuilder.ts:82-84]().
*   **Settings Integration**: UI components like `ContextSettingsModal.tsx` allow users to toggle visibility of read/work tokens and savings percentages [src/ui/viewer/components/ContextSettingsModal.tsx:242-260]().

### 2. Human-Optimized (Terminal/UI)
When `forHuman` is true, the formatters provide a more readable experience.
*   **Terminal Preview**: The Web Viewer provides a `TerminalPreview` component to visualize how the context will appear to the agent or in the terminal [src/ui/viewer/components/ContextSettingsModal.tsx:227]().
*   **Empty States**: Provides distinct messages for agents vs humans when a project has no observations yet via `renderEmptyState` [src/services/context/ContextBuilder.ts:60-62]().
*   **Welcome Hints**: For new projects, the system can inject a `WELCOME_HINT_TEMPLATE` to explain that memory builds passively [src/services/worker/http/routes/SearchRoutes.ts:45-57]().

Sources: [src/services/context/ContextBuilder.ts:60-99](), [src/ui/viewer/components/ContextSettingsModal.tsx:220-260](), [src/services/worker/http/routes/SearchRoutes.ts:45-57]()

## 3-Layer Workflow Integration

Context generation supports a progressive disclosure workflow to minimize token consumption while maintaining deep recall capabilities.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Store["SessionStore.ts"]
        Compiler["ObservationCompiler.ts"]
        Builder["ContextBuilder.ts"]
        Timeline["Timeline Service"]
        ContextConfigLoader["ContextConfigLoader.ts"]
    end

    Step1["1. Query (Index)"] -->|ID + Title| Step2["2. Timeline"]
    Step2 -->|Chronological Window| Step3["3. Full Detail"]

    ContextConfigLoader -->|Observation Filters| Compiler
    Store -->|Observations| Compiler
    Compiler -->|Interleaved Data| Builder
    Builder -->|Selective Rendering| Step3
    Builder -->|Summary Rendering| Timeline
```

*   **Step 1 (Query)**: `ObservationCompiler` queries the SQLite `observations` table using filters for project, type, and concepts, which are loaded from the `ContextConfigLoader` [src/services/context/ObservationCompiler.ts:28-54]().
*   **Step 2 (Timeline)**: `buildTimeline` organizes observations and session summaries into a chronological sequence [src/services/context/ContextBuilder.ts:81]().
*   **Step 3 (Full Detail)**: The `getFullObservationIds` helper determines which recent items are expanded into full narratives based on the `fullObservationCount` setting [src/services/context/ContextBuilder.ts:82]().

Sources: [src/services/context/ObservationCompiler.ts:18-61](), [src/services/context/ContextBuilder.ts:72-99](), [src/services/sqlite/SessionStore.ts:34-53](), [src/services/context/ContextConfigLoader.ts:32-49]()

## Token Economics and ROI

Context generation includes metadata that quantifies the value of the persistent memory system, calculated during the build process.

| Metric | Code Reference | Description |
| :--- | :--- | :--- |
| **Read Tokens** | `tokens_injected` | Estimated cost of injecting the memory into the current session [src/services/context/ContextBuilder.ts:156](). |
| **Work Tokens** | `tokens_saved_vs_naive` | The original token cost saved by recalling work instead of re-performing it [src/services/context/ContextBuilder.ts:157](). |
| **Observation Counts** | `observation_count` | Total number of observations retrieved for the context [src/services/context/ContextBuilder.ts:147](). |
| **Timeline Depth** | `timeline_depth_days` | The temporal span covered by the injected memory in days [src/services/context/ContextBuilder.ts:149](). |

Sources: [src/services/context/ContextBuilder.ts:106-160](), [src/services/context/TokenCalculator.ts:1-20]()

---

# Page: Context Builder Pipeline

# Context Builder Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/context/ContextBuilder.ts](src/services/context/ContextBuilder.ts)
- [src/services/context/ContextConfigLoader.ts](src/services/context/ContextConfigLoader.ts)
- [src/services/context/ObservationCompiler.ts](src/services/context/ObservationCompiler.ts)
- [src/services/worker/http/routes/SearchRoutes.ts](src/services/worker/http/routes/SearchRoutes.ts)
- [src/shared/observer-health.ts](src/shared/observer-health.ts)
- [src/shared/quota-cooldown.ts](src/shared/quota-cooldown.ts)
- [tests/context/context-builder-readonly.test.ts](tests/context/context-builder-readonly.test.ts)
- [tests/context/context-config-observation-filters.test.ts](tests/context/context-config-observation-filters.test.ts)
- [tests/observer-health.test.ts](tests/observer-health.test.ts)
- [tests/worker/http/routes/search-routes-welcome-hint.test.ts](tests/worker/http/routes/search-routes-welcome-hint.test.ts)
- [tests/worker/quota-cooldown.test.ts](tests/worker/quota-cooldown.test.ts)

</details>



The Context Builder Pipeline is the system responsible for generating `MEMORY.md` content that gets injected into Claude sessions. It transforms raw database records (observations, summaries, prompts) into a compact, semantically-organized document that maximizes context value while minimizing token costs. The pipeline implements progressive disclosure, token economics tracking, and intelligent grouping strategies to help Claude efficiently access past work.

## Pipeline Architecture

The context builder operates as a multi-stage pipeline that transforms database records into formatted markdown. Each stage is responsible for a specific transformation or enrichment step.

### Data Flow Overview
```mermaid
graph TB
    Request["HTTP Request<br/>/api/context/inject"] --> Config["ContextBuilder.ts<br/>handleContextInject()"]
    Config --> LoadConfig["ContextConfigLoader.ts<br/>loadContextConfig()"]
    LoadConfig --> Mode["ModeManager.ts<br/>getActiveMode()"]
    Mode --> InitDB["ContextBuilder.ts<br/>initializeDatabase()"]
    InitDB --> QueryObs["ObservationCompiler.ts<br/>queryObservationsMulti()"]
    InitDB --> QuerySum["ObservationCompiler.ts<br/>querySummariesMulti()"]
    
    QueryObs & QuerySum --> BuildOutput["ContextBuilder.ts<br/>buildContextOutput()"]
    BuildOutput --> TokenCalc["TokenCalculator.ts<br/>calculateTokenEconomics()"]
    BuildOutput --> Header["HeaderRenderer.ts<br/>renderHeader()"]
    BuildOutput --> Timeline["TimelineRenderer.ts<br/>renderTimeline()"]
    BuildOutput --> Summary["SummaryRenderer.ts<br/>renderSummaryFields()"]
    BuildOutput --> Previously["FooterRenderer.ts<br/>renderPreviouslySection()"]
    BuildOutput --> Footer["FooterRenderer.ts<br/>renderFooter()"]
    
    BuildOutput --> Output["MEMORY.md<br/>Content"]
    Output --> HealthWarning["ContextBuilder.ts<br/>withObserverHealthWarning()"]
    HealthWarning --> Response["HTTP Response"]
```
Sources: [src/services/worker/http/routes/SearchRoutes.ts:400-400]() | [src/services/context/ContextBuilder.ts:12-24]() | [src/services/context/ContextBuilder.ts:90-115]() | [src/services/context/ContextBuilder.ts:300-300]()

## Configuration and Mode System

The pipeline begins by loading configuration that controls how observations are selected, displayed, and grouped. This configuration is influenced by the active mode (e.g., "code") which defines relevant observation types and icons via the `ModeManager`.

### Mode-Driven Filtering
```mermaid
graph LR
    SettingsFile["settings.json"] --> SettingsManager["SettingsDefaultsManager.ts<br/>loadFromFile()"]
    EnvVars["Environment Variables"] --> SettingsManager
    SettingsManager --> RawSettings["Raw Settings"]

    RawSettings --> ContextConfigLoader["ContextConfigLoader.ts<br/>loadContextConfig()"]
    ModeManager["ModeManager.ts<br/>getActiveMode()"] --> ContextConfigLoader

    ContextConfigLoader --> FilterTypes["filterToActiveModeIds()<br/>CLAUDE_MEM_CONTEXT_OBSERVATION_TYPES"]
    ContextConfigLoader --> FilterConcepts["filterToActiveModeIds()<br/>CLAUDE_MEM_CONTEXT_OBSERVATION_CONCEPTS"]

    FilterTypes --> ContextConfig["ContextConfig<br/>observationTypes"]
    FilterConcepts --> ContextConfig["ContextConfig<br/>observationConcepts"]

    ContextConfig --> ObservationCompiler["ObservationCompiler.ts<br/>queryObservationsMulti()"]
    ObservationCompiler --> SQLite["SQLite DB<br/>WHERE type IN (...) AND concepts IN (...)"]
```

**Key Configuration Options (`ContextConfig`):**

| Setting | Purpose | File Reference |
|---------|---------|----------------|
| `totalObservationCount` | Total observations to load | [src/services/context/ContextConfigLoader.ts:52-52]() |
| `fullObservationCount` | Observations to show with full narrative/facts | [src/services/context/ContextConfigLoader.ts:53-53]() |
| `sessionCount` | Number of recent session summaries to include | [src/services/context/ContextConfigLoader.ts:54-54]() |
| `showReadTokens` | Show token cost to read each observation | [src/services/context/ContextConfigLoader.ts:55-55]() |
| `showWorkTokens` | Show discovery tokens (work investment) | [src/services/context/ContextConfigLoader.ts:56-56]() |
| `showSavingsAmount` | Show token savings amount | [src/services/context/ContextConfigLoader.ts:57-57]() |
| `showSavingsPercent` | Show token savings percentage | [src/services/context/ContextConfigLoader.ts:58-58]() |
| `observationTypes` | Filter observations by type (e.g., `bugfix`, `discovery`) | [src/services/context/ContextConfigLoader.ts:59-59]() |
| `observationConcepts` | Filter observations by concept (e.g., `how-it-works`) | [src/services/context/ContextConfigLoader.ts:60-60]() |
| `fullObservationField` | Field to show for full observations (`narrative` or `facts`) | [src/services/context/ContextConfigLoader.ts:61-61]() |
| `showLastSummary` | Whether to show the last session summary | [src/services/context/ContextConfigLoader.ts:62-62]() |
| `showLastMessage` | Whether to show the last assistant message from the prior session | [src/services/context/ContextConfigLoader.ts:63-63]() |

The `filterToActiveModeIds` function ensures that configured observation types and concepts are valid for the currently active mode. If a configured ID is not part of the active mode, it is discarded. If no valid IDs remain, the mode's full list is used as a fallback. [src/services/context/ContextConfigLoader.ts:17-30]() This prevents stale settings from filtering out all observations after a mode switch.

Sources: [src/services/context/ContextConfigLoader.ts:32-64]() | [src/services/context/ContextConfigLoader.ts:17-30]() | [tests/context/context-config-observation-filters.test.ts:50-99]()

## Data Retrieval Stage

The pipeline fetches data from SQLite via the `SessionStore`. Retrieval supports both single-project and multi-project (worktree) contexts, using `project` and `merged_into_project` fields to find relevant memories. The database is initialized in `readonly` mode to prevent accidental writes and ensure concurrent access. [src/services/context/ContextBuilder.ts:52-52]()

**Query Logic:**
- `queryObservationsMulti`: Fetches observations across multiple projects using `IN` clauses and filters by platform source and concepts. [src/services/context/ObservationCompiler.ts:38-48]()
- `querySummariesMulti`: Fetches recent session summaries with a lookahead buffer to ensure timeline continuity. [src/services/context/ObservationCompiler.ts:116-151]()
- `extractPriorMessages`: Reads session `.jsonl` transcripts from the `.claude/projects` directory to recover the last assistant message for continuity. [src/services/context/ObservationCompiler.ts:194-201]()

The `countObservationsByProjects` function is used to determine if a project has any observations, which is crucial for deciding whether to show the welcome hint. [src/services/context/ObservationCompiler.ts:102-114]()

Sources: [src/services/context/ObservationCompiler.ts:38-48]() | [src/services/context/ObservationCompiler.ts:116-151]() | [src/services/context/ObservationCompiler.ts:194-201]() | [src/services/context/ObservationCompiler.ts:102-114]() | [src/services/context/ContextBuilder.ts:49-76]() | [tests/context/context-builder-readonly.test.ts:149-153]()

## Token Economics Calculation

The pipeline calculates token metrics for each observation and aggregates them for the entire context. This enables the agent to understand the cost/benefit tradeoff of reusing context. The `calculateTokenEconomics` function performs this calculation. [src/services/context/ContextBuilder.ts:16-16]()

**Token Calculation Metrics (part of `ContextInjectStats`):**
- `tokens_injected`: Total estimated tokens for the text actually injected into the prompt. [src/services/context/ContextBuilder.ts:174-174]()
- `tokens_saved_vs_naive`: Estimated token savings compared to a naive injection strategy. [src/services/context/ContextBuilder.ts:175-175]()
- `observation_count`: Number of observations injected. [src/services/context/ContextBuilder.ts:165-165]()
- `session_count`: Number of unique memory sessions represented. [src/services/context/ContextBuilder.ts:166-166]()
- `timeline_depth_days`: The age of the oldest observation in days. [src/services/context/ContextBuilder.ts:167-167]()
- `has_session_summary`: Boolean indicating if a session summary was included. [src/services/context/ContextBuilder.ts:168-168]()
- `obs_type_bugfix`, `obs_type_discovery`, `obs_type_decision`, `obs_type_refactor`, `obs_type_other`: Counts of observations by type. [src/services/context/ContextBuilder.ts:169-173]()

These statistics are captured as `ContextInjectStats` and can be used for telemetry. [src/services/context/ContextBuilder.ts:124-177]()

Sources: [src/services/context/ContextBuilder.ts:16-16]() | [src/services/context/ContextBuilder.ts:124-177]()

## Progressive Disclosure Strategy

The pipeline implements progressive disclosure: most observations show only titles (serving as a semantic index), while the most recent records show full content. The `config.fullObservationCount` setting determines how many of the most recent observations are rendered in full detail. [src/services/context/ContextBuilder.ts:100-100]()

| Component | Logic | File Reference |
|-----------|-------|----------------|
| **Detail Selection** | `getDetailField` selects either `narrative` or `facts` (parsed from JSON) based on `config.fullObservationField`. | [src/services/context/sections/TimelineRenderer.ts:33-38]() |
| **Agent Row** | Renders a compact line with ID, time, icon, and title. | [src/services/context/formatters/AgentFormatter.ts:78-88]() |
| **Full Render** | Includes the detail field and token costs (if enabled) for selected observations. | [src/services/context/formatters/AgentFormatter.ts:90-120]() |
| **Tool Legend** | Injected context includes hints for `get_observations([IDs])` to fetch details for collapsed records. | [src/services/context/formatters/AgentFormatter.ts:38-38]() |

Sources: [src/services/context/sections/TimelineRenderer.ts:33-38]() | [src/services/context/formatters/AgentFormatter.ts:31-41]() | [src/services/context/ContextBuilder.ts:100-100]()

## Observation Grouping and Rendering

The pipeline groups observations hierarchically by day using `buildTimeline`. [src/services/context/ContextBuilder.ts:99-99]()

**Formatting Divergence:**
- **Agent (LLM Injection):** Optimized for token efficiency. It uses compact symbols via `compactTime` (e.g., `10:30a`) and provides a legend for observation types. [src/services/context/formatters/AgentFormatter.ts:74-88]()
- **Human (Terminal/UI):** Optimized for human readability, including file-based grouping via `extractFirstFile` to show which files were modified during a session. [src/services/context/sections/TimelineRenderer.ts:102-112]()

Sources: [src/services/context/ContextBuilder.ts:99-99]() | [src/services/context/sections/TimelineRenderer.ts:12-31]() | [src/services/context/formatters/AgentFormatter.ts:74-76]() | [src/services/context/sections/TimelineRenderer.ts:128-140]()

## Assembly Process

The final assembly of sections is orchestrated by `buildContextOutput`. [src/services/context/ContextBuilder.ts:90-115]()

1.  **Header:** Project name and current date/time with timezone, rendered by `renderHeader`. [src/services/context/ContextBuilder.ts:95-95]()
2.  **Timeline:** The core content, with observations and summaries interleaved and grouped by date, rendered by `renderTimeline`. [src/services/context/ContextBuilder.ts:102-102]()
3.  **Summary:** The most recent session summary, if `config.showLastSummary` is true and a summary exists, rendered by `renderSummaryFields`. [src/services/context/ContextBuilder.ts:107-109]()
4.  **Previously:** The `Previously` section showing the last assistant message from the prior session to maintain flow, if `config.showLastMessage` is true, rendered by `renderPreviouslySection`. [src/services/context/ContextBuilder.ts:111-111]()
5.  **Footer:** Includes token economics and other metadata, rendered by `renderFooter`. [src/services/context/ContextBuilder.ts:113-113]()

Before the final output is returned, `withObserverHealthWarning` checks the observer's health status and prepends a warning if the observer is unhealthy or in a quota cooldown state. This ensures the user is immediately aware of any issues preventing memory persistence. [src/services/context/ContextBuilder.ts:300-300]() The welcome hint is also handled here, appearing when a project has no observations. [src/services/worker/http/routes/SearchRoutes.ts:109-128]()

Sources: [src/services/context/ContextBuilder.ts:90-115]() | [src/services/context/ContextBuilder.ts:300-300]() | [src/services/worker/http/routes/SearchRoutes.ts:109-128]() | [tests/worker/http/routes/search-routes-welcome-hint.test.ts:109-128]() | [tests/worker/http/routes/search-routes-welcome-hint.test.ts:130-166]() | [src/shared/observer-health.ts:1-14]() | [src/shared/quota-cooldown.ts:1-37]() | [tests/observer-health.test.ts:71-83]() | [tests/observer-health.test.ts:100-119]() | [tests/worker/quota-cooldown.test.ts:39-42]()

---

# Page: MEMORY.md Format

# MEMORY.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/scripts/context-generator.cjs](plugin/scripts/context-generator.cjs)
- [plugin/ui/viewer-bundle.js](plugin/ui/viewer-bundle.js)
- [src/cli/claude-md-commands.ts](src/cli/claude-md-commands.ts)
- [src/utils/claude-md-utils.ts](src/utils/claude-md-utils.ts)
- [src/utils/project-filter.ts](src/utils/project-filter.ts)
- [tests/utils/claude-md-utils.test.ts](tests/utils/claude-md-utils.test.ts)
- [tests/utils/project-filter.test.ts](tests/utils/project-filter.test.ts)

</details>



The `MEMORY.md` format is the primary persistent memory vehicle for `claude-mem`. It delivers compressed observations and session retrospectives from the SQLite database into active AI sessions by generating a structured Markdown document.

## Purpose and Scope

The `MEMORY.md` format is designed to provide high-density context while respecting token limits through **Progressive Disclosure**. It is generated dynamically during the `SessionStart` lifecycle hook and injected as supplemental context. Beyond session injection, a similar format is used for persistent folder-level context files (`CLAUDE.md`, `CLAUDE.local.md`, or Cursor `.mdc` rules) to provide directory-specific history.

Sources: [plugin/scripts/context-generator.cjs:1-6]()

---

## Document Structure

The `MEMORY.md` document follows a hierarchical structure optimized for LLM comprehension. It supports output modes optimized for token efficiency and human readability.

### System Mapping: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        MD["MEMORY.md Document"]
        HDR["Header: Project & Stats"]
        TL["Timeline: Interleaved Obs & Summaries"]
        SUM_SEC["Most Recent Summary Section"]
        FTR["Footer: Token Economics"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        GEN["claude-md-commands.ts:formatObservationsForClaudeMd"]
        UTIL["claude-md-utils.ts:formatTimelineForClaudeMd"]
        INJ["plugin/scripts/context-generator.cjs:Bt"]
        DB["ObservationRow interface"]
        BMP["src/utils/claude-md-utils.ts:toBmpSafe"]
    end

    MD --> GEN
    HDR --> GEN
    TL --> UTIL
    SUM_SEC --> GEN
    GEN --> BMP
    BMP --> INJ
    UTIL --> DB
```
Sources: [src/cli/claude-md-commands.ts:189-230](), [src/utils/claude-md-utils.ts:113-194](), [plugin/scripts/context-generator.cjs:Bt](), [src/cli/claude-md-commands.ts:22-35](), [src/utils/claude-md-utils.ts:98]()

### 1. Header Section
The header identifies the project and provides a high-level summary of the available memory.
*   **Project Name**: The project identifier is displayed in brackets.
*   **Legend**: Explains the type icons (e.g., `○discovery`, `◆feature`). These icons are mapped in `TYPE_ICONS` [src/cli/claude-md-commands.ts:39-48]().
*   **Stats**: High-level economics showing total observations and token counts.

### 2. Timeline Section
Observations and session summaries are interleaved chronologically. The renderer groups items by day [src/utils/claude-md-utils.ts:175-177]().

| Detail Level | Content Included | Purpose |
| :--- | :--- | :--- |
| **Full** | ID, Time, Icon, Title, Narrative/Facts | Deep context for recent items or specific anchors. |
| **Table Row** | ID, Time, Icon, Title, Read Tokens | Minimal footprint for high-volume history [src/utils/claude-md-utils.ts:180-188](). |
| **Summary** | S-ID, Request Title, Time | Links to past session starts [src/utils/claude-md-utils.ts:166-175](). |

**Timeline Rendering Logic:**
The `formatTimelineForClaudeMd` function parses raw timeline text and transforms it into the Markdown table format used in persistent files [src/utils/claude-md-utils.ts:113-169](). It handles time deduplication using ditto marks (`"`) for consecutive events at the same time [src/utils/claude-md-utils.ts:140-145]().
Sources: [src/cli/claude-md-commands.ts:39-48](), [src/utils/claude-md-utils.ts:175-177](), [src/utils/claude-md-utils.ts:180-188](), [src/utils/claude-md-utils.ts:113-169](), [src/utils/claude-md-utils.ts:140-145]()

---

## Folder-Level Persistence

The system generates persistent `CLAUDE.md`, `CLAUDE.local.md`, or `.mdc` files to provide directory-specific history.

### Folder Context Data Flow

```mermaid
flowchart TD
    subgraph "Logic:claude-md-commands.ts"
        FBF["findObservationsByFolder()"]
        FOC["formatObservationsForClaudeMd()"]
        ERF["extractRelevantFile()"]
    end

    subgraph "Logic:claude-md-utils.ts"
        WCM["writeClaudeMdToFolder()"]
        RTC["replaceTaggedContent()"]
        GTF["getTargetFilename()"]
    end

    subgraph "Logic:cursor-utils.ts"
        WCF["writeContextFile()"]
    end

    FBF --> ERF
    ERF --> FOC
    FOC --> RTC
    RTC --> WCM
    GTF --> WCM
    RTC --> WCF
```
Sources: [src/cli/claude-md-commands.ts:136-153](), [src/cli/claude-md-commands.ts:155-187](), [src/utils/claude-md-utils.ts:57-75](), [src/utils/claude-md-utils.ts:77-102](), [src/utils/claude-md-utils.ts:18-21]()

*   **Tagging**: Content is wrapped in `<claude-mem-context>` tags [src/utils/claude-md-utils.ts:58-59](). This allows `replaceTaggedContent` to update the memory section while preserving user-written instructions in the same file [src/utils/claude-md-utils.ts:68-74]().
*   **Path Filtering**: `findObservationsByFolder` uses SQL `LIKE` patterns to find observations where `files_modified` or `files_read` match the target directory [src/cli/claude-md-commands.ts:136-150]().
*   **File Relevance**: `extractRelevantFile` determines which specific file in a directory was the subject of an observation to provide a more granular sub-header in the Markdown [src/cli/claude-md-commands.ts:155-187]().
*   **Target Filename**: The `getTargetFilename` function determines whether to use `CLAUDE.md` or `CLAUDE.local.md` based on settings [src/utils/claude-md-utils.ts:18-21]().

Sources: [src/utils/claude-md-utils.ts:58-59](), [src/utils/claude-md-utils.ts:68-74](), [src/cli/claude-md-commands.ts:136-150](), [src/cli/claude-md-commands.ts:155-187](), [src/utils/claude-md-utils.ts:18-21]()

---

## Formatting Conventions

### BMP-Safe Sanitization (Issue #2787)
Claude Code has a known bug where it truncates auto-loaded context at a UTF-16 code-unit boundary. If this cut splits a surrogate pair (astral characters like most emoji), the session bricks. `claude-mem` implements `toBmpSafe` to ensure all injected context uses only characters <= U+FFFF [src/utils/claude-md-utils.ts:98]().

| Original Astral | BMP Replacement |
| :--- | :--- |
| `🔴` | `●` |
| `🟣` | `◆` |
| `🔄` | `↻` |
| `🔵` | `○` |
| `🛠` | `⚒` |
| `🎯` | `◎` |

Sources: [src/utils/claude-md-utils.ts:98](), [src/cli/claude-md-commands.ts:39-48]()

### Cursor Rule Format (.mdc)
For Cursor integration, context is written to `.cursor/rules/claude-mem-context.mdc` with specific YAML frontmatter.

*   **alwaysApply**: Set to `true` so Cursor always loads the memory.
*   **Description**: Identifies the file as auto-updated memory context.

### Token Heuristics
Since exact token counting is expensive, the system uses a heuristic of `size / 4` to estimate the "Read" weight of an observation for the agent's awareness [src/cli/claude-md-commands.ts:54-60]().

Sources: [src/cli/claude-md-commands.ts:54-60]()

---

## Configuration Mapping

The behavior of the `MEMORY.md` generator is controlled by the `SettingsDefaultsManager` and project-specific filters.

| Setting Key | Code Reference | Purpose |
| :--- | :--- | :--- |
| `CLAUDE_MEM_FOLDER_USE_LOCAL_MD` | [src/utils/claude-md-utils.ts:20]() | Toggles between `CLAUDE.md` and `CLAUDE.local.md`. |
| `CLAUDE_MEM_EXCLUDED_PROJECTS` | [src/utils/project-filter.ts:55]() | Prevents context injection in specific repositories. This uses glob patterns for matching [src/utils/project-filter.ts:35](). |
| `alwaysApply: true` | | Hardcoded in Cursor `.mdc` rules to ensure the context is always active. |

Sources: [src/utils/claude-md-utils.ts:18-21](), [src/utils/project-filter.ts:55](), [src/utils/project-filter.ts:35]()

---

# Page: Web Viewer UI

# Web Viewer UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/ui/viewer.html](plugin/ui/viewer.html)
- [src/services/worker/PaginationHelper.ts](src/services/worker/PaginationHelper.ts)
- [src/ui/viewer-template.html](src/ui/viewer-template.html)
- [src/ui/viewer/App.tsx](src/ui/viewer/App.tsx)
- [src/ui/viewer/components/Feed.tsx](src/ui/viewer/components/Feed.tsx)
- [src/ui/viewer/components/Header.tsx](src/ui/viewer/components/Header.tsx)
- [src/ui/viewer/components/ObservationCard.tsx](src/ui/viewer/components/ObservationCard.tsx)
- [src/ui/viewer/components/PromptCard.tsx](src/ui/viewer/components/PromptCard.tsx)
- [src/ui/viewer/components/SummaryCard.tsx](src/ui/viewer/components/SummaryCard.tsx)
- [src/ui/viewer/hooks/useSSE.ts](src/ui/viewer/hooks/useSSE.ts)
- [src/ui/viewer/utils/data.ts](src/ui/viewer/utils/data.ts)

</details>



The Web Viewer UI is a React-based single-page application that provides a real-time observation feed, search interface, and settings management. The viewer displays observations, summaries, and user prompts in a unified timeline with infinite scroll, connects to the Worker Service via Server-Sent Events (SSE) for live updates, and offers a settings modal for configuring context generation parameters.

For details on the React component architecture and data flow, see [Component Architecture](#3.8.1). For settings modal implementation and context preview, see [Settings Modal and Configuration](#3.8.2). For SSE implementation details, see [Real-time Updates with SSE](#3.8.3).

## System Architecture

The viewer is built as a standalone React application compiled to a single bundle. The build process transforms TypeScript/React source into a production bundle [plugin/ui/viewer.html:2464](). The Worker Service serves this bundle along with an HTML template derived from `src/ui/viewer-template.html` [src/ui/viewer-template.html:1-188]() at `http://localhost:37777`.

### Viewer Architecture Diagram

```mermaid
graph TB
    subgraph "Browser Environment"
        HTML["viewer.html<br/>(template + CSS)"]
        Bundle["viewer-bundle.js<br/>(React app)"]
        App["App.tsx<br/>(root component)"]
        
        HTML --> Bundle
        Bundle --> App
    end
    
    subgraph "React Component Tree"
        App --> Header["Header.tsx<br/>(logo, filters, settings btn)"]
        App --> Feed["Feed.tsx<br/>(infinite scroll feed)"]
        App --> Modal["ContextSettingsModal.tsx<br/>(settings + preview)"]
        App --> LogsDrawer["LogsModal.tsx<br/>(console logs)"]
        
        Feed --> ObsCard["ObservationCard.tsx"]
        Feed --> SummCard["SummaryCard.tsx"]
        Feed --> PromptCard["PromptCard.tsx"]
    end
    
    subgraph "React Hooks"
        App --> useSSE["useSSE.ts<br/>(SSE connection)"]
        App --> useSettings["useSettings.ts<br/>(settings CRUD)"]
        App --> usePagination["usePagination.ts<br/>(infinite scroll)"]
        App --> useTheme["useTheme.ts<br/>(dark/light mode)"]
    end
    
    subgraph "Worker Service (plugin/scripts/worker-service.cjs)"
        StreamAPI["/stream<br/>(SSE endpoint)"]
        SettingsAPI["/api/settings<br/>(GET/POST)"]
        PaginationAPI["/api/feed/paginated"]
    end
    
    useSSE -->|"EventSource"| StreamAPI
    useSettings -->|"fetch()"| SettingsAPI
    usePagination -->|"fetch()"| PaginationAPI
    
    StreamAPI -.->|"SSE events:<br/>new_observation<br/>new_summary<br/>new_prompt<br/>processing_status"| useSSE
```

**Sources:**
- [src/ui/viewer/App.tsx:14-150]()
- [src/ui/viewer-template.html:1-188]()
- [src/ui/viewer/hooks/useSSE.ts:26-90]()

## Data Flow Architecture

The viewer uses a dual-source data model: live data arrives via SSE for immediate display, while historical data loads via paginated REST API calls handled by `PaginationHelper` [src/services/worker/PaginationHelper.ts:9-112](). The `mergeAndDeduplicateByProject` utility [src/ui/viewer/utils/data.ts:2-12]() combines these sources by ID to prevent duplicates. The `App` component manages state for both live and paginated observations, summaries, and prompts [src/ui/viewer/App.tsx:19-23]().

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant Browser
    participant useSSE
    participant usePagination
    participant App
    participant Feed
    participant SettingsRoutes as Worker Service
    participant SSEStream as Worker SSE Stream
    
    Note over Browser,SSEStream: Initial Load
    Browser->>useSSE: Connect EventSource to /stream
    useSSE->>SSEStream: Establish SSE connection
    SSEStream-->>useSSE: initial_load event<br/>(projects list)
    useSSE->>App: Update projects[]
    
    Browser->>usePagination: loadMore()
    usePagination->>SettingsRoutes: GET /api/feed/paginated
    SettingsRoutes-->>usePagination: {observations, summaries, prompts}
    usePagination->>App: Update paginatedObservations[]
    
    App->>App: mergeAndDeduplicateByProject()
    App->>Feed: Pass merged items
    
    Note over Browser,SSEStream: Real-time Updates
    SSEStream-->>useSSE: new_observation event
    useSSE->>App: Prepend to observations[]
    App->>Feed: Re-render with new data
    
    Note over Browser,SSEStream: Processing Status
    SSEStream-->>useSSE: processing_status event<br/>{isProcessing: true, queueDepth: 5}
    useSSE->>App: Update status
    App->>Feed: Show spinner + queue badge
```

**Sources:**
- [src/ui/viewer/App.tsx:38-54]()
- [src/ui/viewer/utils/data.ts:2-12]()
- [src/ui/viewer/hooks/useSSE.ts:47-89]()
- [src/services/worker/PaginationHelper.ts:55-112]()

## Component Hierarchy and Responsibilities

The React application follows a standard component hierarchy with specialized hooks for state management. The root `App` component orchestrates data flow [src/ui/viewer/App.tsx:14]().

### Component Responsibility Map

| Component | Responsibility | Key Props/State |
|-----------|---------------|-----------------|
| `App` | Root component, data orchestration, modal management | `observations[]`, `summaries[]`, `currentFilter` [src/ui/viewer/App.tsx:15-23]() |
| `Header` | Logo, project filter, theme toggle, settings button | `projects[]`, `queueDepth`, `isProcessing` [src/ui/viewer/components/Header.tsx:7-17]() |
| `Feed` | Infinite scroll container, item sorting and rendering | `onLoadMore`, `isLoading`, `hasMore` [src/ui/viewer/components/Feed.tsx:9-16]() |
| `ContextSettingsModal` | UI for modifying `settings.json` and viewing context previews | `settings`, `onSave`, `isSaving` [src/ui/viewer/App.tsx:124-131]() |
| `LogsDrawer` | Displays real-time worker console logs | `isOpen`, `onClose` [src/ui/viewer/App.tsx:144-147]() |
| `ObservationCard` | Renders individual memories with facts/narrative toggles | `observation`, `showFacts`, `showNarrative` [src/ui/viewer/components/ObservationCard.tsx:28-92]() |
| `SummaryCard` | Renders session summaries with categorized sections | `summary`, `investigated`, `learned` [src/ui/viewer/components/SummaryCard.tsx:12-32]() |
| `PromptCard` | Renders user prompts | `prompt` [src/ui/viewer/components/PromptCard.tsx:9-21]() |

**Sources:**
- [src/ui/viewer/App.tsx:96-149]()
- [src/ui/viewer/components/Header.tsx:19-121]()
- [src/ui/viewer/components/ObservationCard.tsx:28-148]()
- [src/ui/viewer/components/SummaryCard.tsx:9-65]()
- [src/ui/viewer/components/PromptCard.tsx:9-21]()

## Server-Sent Events Integration

The `useSSE` hook [src/ui/viewer/hooks/useSSE.ts:6]() establishes a persistent SSE connection to the `/stream` endpoint [src/ui/viewer/hooks/useSSE.ts:26](). It handles real-time updates for observations, summaries, and prompts, as well as the worker's processing status [src/ui/viewer/hooks/useSSE.ts:50-89](). The `Header` component consumes these updates to display the `queue-bubble` [src/ui/viewer/components/Header.tsx:38-42]() and trigger the `spinning` animation on the logomark [src/ui/viewer/components/Header.tsx:37]().

**Sources:**
- [src/ui/viewer/hooks/useSSE.ts:1-113]()
- [src/ui/viewer/components/Header.tsx:30-45]()

## Infinite Scroll Pagination

The `Feed` component implements infinite scroll using an `IntersectionObserver` [src/ui/viewer/components/Feed.tsx:31-39](). When the user scrolls near the bottom of the feed, the `onLoadMore` callback is triggered [src/ui/viewer/components/Feed.tsx:35](). The `App` component handles this by calling `handleLoadMore` [src/ui/viewer/App.tsx:64-84](), which executes concurrent requests for observations, summaries, and prompts via the pagination hooks. The `PaginationHelper` [src/services/worker/PaginationHelper.ts:9]() in the Worker Service is responsible for fetching paginated data from the SQLite database [src/services/worker/PaginationHelper.ts:55-218]().

**Sources:**
- [src/ui/viewer/App.tsx:64-84]()
- [src/ui/viewer/components/Feed.tsx:18-97]()
- [src/services/worker/PaginationHelper.ts:55-218]()

## Theme and Visual Styling

The UI supports Light and Dark modes via CSS custom properties defined in the HTML template [src/ui/viewer-template.html:19-155](). The `useTheme` hook manages the user's preference [src/ui/viewer/App.tsx:25]().

**Visual Elements:**
- **Spinning Favicon**: The logomark spins when `isProcessing` is true [src/ui/viewer/components/Header.tsx:30-37]().
- **Queue Badge**: A bubble appears over the logo showing the current `queueDepth` [src/ui/viewer/components/Header.tsx:38-42]().
- **Theme Variables**: Comprehensive variables for cards, buttons, and badges are defined for both modes [src/ui/viewer-template.html:21-155]().

**Sources:**
- [src/ui/viewer-template.html:19-155]()
- [src/ui/viewer/components/Header.tsx:33-45]()
- [src/ui/viewer/App.tsx:25]()

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/ui/viewer.html](plugin/ui/viewer.html)
- [src/services/worker/PaginationHelper.ts](src/services/worker/PaginationHelper.ts)
- [src/ui/viewer-template.html](src/ui/viewer-template.html)
- [src/ui/viewer/App.tsx](src/ui/viewer/App.tsx)
- [src/ui/viewer/components/Feed.tsx](src/ui/viewer/components/Feed.tsx)
- [src/ui/viewer/components/Header.tsx](src/ui/viewer/components/Header.tsx)
- [src/ui/viewer/components/ObservationCard.tsx](src/ui/viewer/components/ObservationCard.tsx)
- [src/ui/viewer/components/PromptCard.tsx](src/ui/viewer/components/PromptCard.tsx)
- [src/ui/viewer/components/SummaryCard.tsx](src/ui/viewer/components/SummaryCard.tsx)
- [src/ui/viewer/hooks/useSSE.ts](src/ui/viewer/hooks/useSSE.ts)
- [src/ui/viewer/utils/data.ts](src/ui/viewer/utils/data.ts)

</details>



This page documents the React component structure, state management patterns, and data flow in the web viewer UI. It explains how the system bridges real-time updates with historical data browsing using a dual-source architecture.

---

## Purpose and Scope

The web viewer UI is a single-page React application that provides real-time monitoring and configuration of `claude-mem`. This document covers:

- **Component hierarchy** and responsibilities.
- **Custom hooks** for data fetching and state management.
- **Dual data source architecture** (SSE + pagination).
- **Data flow patterns** and merging strategies.
- **Infinite scroll** implementation using the Intersection Observer API.

The viewer is served by the Worker Service as a bundled application using `viewer-template.html` as the entry point [src/ui/viewer-template.html:1-20]().

---

## Component Hierarchy

The application follows a standard React component tree with a clear separation between container logic and presentational components.

```mermaid
graph TD
    App["App<br/>(src/ui/viewer/App.tsx)"]
    Header["Header<br/>(src/ui/viewer/components/Header.tsx)"]
    Feed["Feed<br/>(src/ui/viewer/components/Feed.tsx)"]
    ContextModal["ContextSettingsModal<br/>(src/ui/viewer/components/ContextSettingsModal.tsx)"]
    LogsDrawer["LogsDrawer<br/>(src/ui/viewer/components/LogsModal.tsx)"]
    Welcome["WelcomeCard<br/>(src/ui/viewer/components/WelcomeCard.tsx)"]
    
    subgraph "Header_Children" ["Header Children"]
        ThemeToggle["ThemeToggle"]
        GitHubStars["GitHubStarsButton"]
    end
    
    subgraph "Feed_Children" ["Feed Children"]
        ObsCard["ObservationCard"]
        SumCard["SummaryCard"]
        PromptCard["PromptCard"]
        ScrollTop["ScrollToTop"]
    end
    
    App --> Header
    App --> Feed
    App --> ContextModal
    App --> LogsDrawer
    App --> Welcome
    
    Header --> ThemeToggle
    Header --> GitHubStars
    
    Feed --> ObsCard
    Feed --> SumCard
    Feed --> PromptCard
    Feed --> ScrollTop
```

**Sources:** [src/ui/viewer/App.tsx:96-149](), [src/ui/viewer/components/Header.tsx:19-121](), [src/ui/viewer/components/Feed.tsx:18-97]()

---

## Data Flow Architecture

The viewer implements a dual data source pattern that merges real-time Server-Sent Events (SSE) updates with paginated historical data.

### Dual Data Source Pattern

```mermaid
sequenceDiagram
    participant Browser
    participant App["App (App.tsx)"]
    participant SSE["useSSE (hooks/useSSE.ts)"]
    participant Pagination["usePagination (hooks/usePagination.ts)"]
    participant API["Worker API (Port 37777)"]
    participant Merge["mergeAndDeduplicateByProject (utils/data.ts)"]
    
    Note over Browser,API: INITIALIZATION
    Browser->>App: Mount
    App->>SSE: Initialize EventSource
    SSE->>API: GET /api/stream
    
    App->>Pagination: Load initial items
    Pagination->>API: GET /api/data/observations?limit=50&offset=0
    API-->>Pagination: { items: [...], hasMore: true }
    Pagination-->>App: paginatedObservations
    
    Note over Browser,API: DATA MERGE
    API-->>SSE: new_observation event
    SSE-->>App: observations array updated
    App->>Merge: mergeAndDeduplicateByProject(live, paginated)
    
    App->>Feed: Pass merged data
    Feed->>Browser: Render items
```

**Sources:** [src/ui/viewer/App.tsx:23-84](), [src/ui/viewer/hooks/useSSE.ts:21-91](), [src/ui/viewer/utils/data.ts:2-12]()

### Filtering and Merging Strategy

The `App` component implements a filtering strategy where live and paginated data are filtered by project before being merged into a single stable list.

| Feature | Implementation | Source |
|-------|----------------|----------------|
| **Project Filter** | Filter items where `item.project === currentFilter` | [src/ui/viewer/App.tsx:28-30]() |
| **Deduplication** | Use `Set` of IDs to prevent duplicates between SSE and DB | [src/ui/viewer/utils/data.ts:6-11]() |
| **Project Selection** | Dropdown in Header populates from `projects` list | [src/ui/viewer/components/Header.tsx:101-108]() |

**Sources:** [src/ui/viewer/App.tsx:38-54](), [src/ui/viewer/utils/data.ts:2-12]()

---

## Component Responsibilities

### App Component (`App.tsx`)

The root component orchestrates all major UI concerns and data sources.

**Key Responsibilities:**
- Initializes custom hooks: `useSSE`, `useSettings`, `usePagination`, `useTheme` [src/ui/viewer/App.tsx:23-26]().
- Manages global UI state: `currentFilter`, `contextPreviewOpen`, `logsModalOpen` [src/ui/viewer/App.tsx:15-17]().
- Triggers data reloads when the project filter changes by clearing paginated state and calling `handleLoadMore` [src/ui/viewer/App.tsx:86-92]().

**Sources:** [src/ui/viewer/App.tsx:14-150]()

### Header Component (`Header.tsx`)

Renders the top navigation bar with controls and status indicators.

- **Spinning Favicon:** Uses `useSpinningFavicon` to provide visual feedback during background processing [src/ui/viewer/components/Header.tsx:31]().
- **Queue Depth:** Displays a bubble over the logomark if `queueDepth > 0` [src/ui/viewer/components/Header.tsx:39-44]().
- **Project Filter:** Provides a select dropdown populated with project names received via SSE `initial_load` [src/ui/viewer/components/Header.tsx:101-108]().

**Sources:** [src/ui/viewer/components/Header.tsx:19-121](), [src/ui/viewer/hooks/useSSE.ts:51-56]()

### Feed Component (`Feed.tsx`)

The main content area that renders a chronologically sorted feed of diverse item types.

- **Sorting:** Combines observations, summaries, and prompts into a single array sorted by `created_at_epoch` descending [src/ui/viewer/components/Feed.tsx:51-59]().
- **Infinite Scroll:** Implements `IntersectionObserver` on a sentinel `div` at the bottom of the feed [src/ui/viewer/components/Feed.tsx:27-49]().
- **Threshold:** Uses `UI.LOAD_MORE_THRESHOLD` to determine when to trigger `onLoadMore` [src/ui/viewer/components/Feed.tsx:38]().

**Sources:** [src/ui/viewer/components/Feed.tsx:18-97]()

---

## Card Components

### ObservationCard (`ObservationCard.tsx`)
Displays an observation with toggleable views for "facts" and "narrative" [src/ui/viewer/components/ObservationCard.tsx:58-91]().
- **Path Stripping:** Shortens absolute file paths using `stripProjectRoot` to keep the UI clean [src/ui/viewer/components/ObservationCard.tsx:9-26]().
- **Metadata:** Displays ID, timestamp, source (e.g., `claude`), and associated concepts/files [src/ui/viewer/components/ObservationCard.tsx:117-145]().

### SummaryCard (`SummaryCard.tsx`)
Renders session summaries with distinct sections for `investigated`, `learned`, `completed`, and `next_steps` [src/ui/viewer/components/SummaryCard.tsx:12-17]().
- **Animation:** Staggers the entrance of sections using `animationDelay` [src/ui/viewer/components/SummaryCard.tsx:39]().

### PromptCard (`PromptCard.tsx`)
Renders the raw text of user prompts captured by the lifecycle hooks [src/ui/viewer/components/PromptCard.tsx:13-29]().

**Sources:** [src/ui/viewer/components/ObservationCard.tsx:28-148](), [src/ui/viewer/components/SummaryCard.tsx:9-65](), [src/ui/viewer/components/PromptCard.tsx:9-31]()

---

## Data Retrieval & Configuration

### useSSE Hook (`useSSE.ts`)

Manages the real-time event stream from the worker via the `API_ENDPOINTS.STREAM` endpoint [src/ui/viewer/hooks/useSSE.ts:26]().

- **Event Handling:** Processes `initial_load`, `new_observation`, `new_summary`, `new_prompt`, and `processing_status` events [src/ui/viewer/hooks/useSSE.ts:50-89]().
- **Reconnection Logic:** Implements a delay for reconnections using `TIMING.SSE_RECONNECT_DELAY_MS` if the stream is interrupted [src/ui/viewer/hooks/useSSE.ts:40-45]().

**Sources:** [src/ui/viewer/hooks/useSSE.ts:6-113]()

### Pagination Backend (`PaginationHelper.ts`)

While the UI manages the view, the `PaginationHelper` in the worker service provides the underlying data using SQL queries that support offsets and project-based filtering.

- **Observations:** Fetches from the `observations` table, stripping project paths from file lists [src/services/worker/PaginationHelper.ts:55-112]().
- **Summaries:** Joins `session_summaries` with `sdk_sessions` to retrieve platform source and project context [src/services/worker/PaginationHelper.ts:114-166]().
- **Prompts:** Retrieves user prompts while applying a deduplication window defined by `USER_PROMPT_DEDUPE_WINDOW_MS` [src/services/worker/PaginationHelper.ts:168-233]().

**Sources:** [src/services/worker/PaginationHelper.ts:9-233]()

### Infinite Scroll Implementation

The `Feed` component utilizes the `IntersectionObserver` API to detect when the user has scrolled to the bottom of the list [src/ui/viewer/components/Feed.tsx:31-41](). When the sentinel element enters the viewport, it triggers the `onLoadMore` callback provided by the `usePagination` hook in the `App` component [src/ui/viewer/App.tsx:64-84]().

**Sources:** [src/ui/viewer/components/Feed.tsx:27-49](), [src/ui/viewer/App.tsx:64-84]()

---

# Page: Settings Modal and Configuration

# Settings Modal and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/configuration.mdx](docs/public/configuration.mdx)
- [src/services/telemetry/error-scrub.ts](src/services/telemetry/error-scrub.ts)
- [src/services/worker/http/routes/SettingsRoutes.ts](src/services/worker/http/routes/SettingsRoutes.ts)
- [src/shared/SettingsDefaultsManager.ts](src/shared/SettingsDefaultsManager.ts)
- [src/shared/paths.ts](src/shared/paths.ts)
- [src/ui/viewer/components/ContextSettingsModal.tsx](src/ui/viewer/components/ContextSettingsModal.tsx)
- [src/ui/viewer/constants/settings.ts](src/ui/viewer/constants/settings.ts)
- [src/ui/viewer/hooks/useSettings.ts](src/ui/viewer/hooks/useSettings.ts)
- [src/ui/viewer/types.ts](src/ui/viewer/types.ts)
- [tests/telemetry/error-scrub.test.ts](tests/telemetry/error-scrub.test.ts)
- [tests/worker/http/routes/settings-routes-claude-code-path.test.ts](tests/worker/http/routes/settings-routes-claude-code-path.test.ts)

</details>



This page documents the `ContextSettingsModal` React component in the Web Viewer UI — its sub-components, the settings it exposes, state management, and how it connects to the backend settings API. For information about how the Web Viewer is structured at a higher level, see [3.8.1](). For the underlying settings file and configuration priority chain, see [2.2]().

---

## Overview

The Settings Modal is a full-screen overlay launched from the `Header` component's gear button. It provides a graphical interface for reading and writing all context-injection and AI provider settings that are persisted in `~/.claude-mem/settings.json` [src/shared/paths.ts:54-54](). Changes are sent to the worker via `POST /api/settings` [src/services/worker/http/routes/SettingsRoutes.ts:122-122]() and take effect on the next session start.

The modal is split into two columns:

- **Left column**: A live `TerminalPreview` that shows exactly what context block will be injected into Claude for a selected project, updating as settings are changed [src/ui/viewer/components/ContextSettingsModal.tsx:220-230]().
- **Right column**: Multiple collapsible settings panels covering Loading, Display, AI Providers, and System settings [src/ui/viewer/components/ContextSettingsModal.tsx:233-241]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:174-230](), [src/shared/paths.ts:54-54](), [src/services/worker/http/routes/SettingsRoutes.ts:122-122]()

---

## Component Hierarchy

**Component tree for the Settings Modal**

```mermaid
graph TD
    App["App"]
    Header["Header"]
    CSM["ContextSettingsModal"]
    CS["CollapsibleSection"]
    FF["FormField"]
    TS["ToggleSwitch"]
    TP["TerminalPreview"]
    uCP["useContextPreview (hook)"]
    uS["useSettings (hook)"]

    App -->|"renders"| Header
    App -->|"renders"| CSM
    Header -->|"onContextPreviewToggle"| App
    CSM -->|"left column"| TP
    CSM -->|"data"| uCP
    CSM -->|"right column"| CS
    CS -->|"each field"| FF
    CS -->|"Display section"| TS
    uS -->|"settings / saveSettings"| CSM
```

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:120-132](), [src/ui/viewer/hooks/useSettings.ts:7-67](), [src/ui/viewer/components/ContextSettingsModal.tsx:1-5]()

---

## Opening the Modal

The modal visibility is controlled by the `isOpen` prop. In the `ContextSettingsModal` implementation, it returns `null` immediately when `!isOpen`, ensuring no DOM overhead when closed [src/ui/viewer/components/ContextSettingsModal.tsx:171-171](). It also implements a `useEffect` to handle the `Escape` key for closing the modal [src/ui/viewer/components/ContextSettingsModal.tsx:161-169]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:161-171]()

---

## Props Interface

```typescript
interface ContextSettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  settings: Settings;
  onSave: (settings: Settings) => void;
  isSaving: boolean;
  saveStatus: string;
}
```

`settings` is the current state fetched from the backend via the `useSettings` hook [src/ui/viewer/hooks/useSettings.ts:8-10](). `onSave` maps to `saveSettings` in the hook, which performs the `POST` request to `API_ENDPOINTS.SETTINGS` [src/ui/viewer/hooks/useSettings.ts:28-50]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:6-13](), [src/ui/viewer/hooks/useSettings.ts:28-50]()

---

## Internal State and Update Pattern

The modal maintains a local `formState` copy of the incoming `settings` prop via `useState`. This allows users to tweak values and see the live preview without immediately committing changes to the filesystem [src/ui/viewer/components/ContextSettingsModal.tsx:128-132]().

`handleSave` calls the `onSave` prop with the current `formState` [src/ui/viewer/components/ContextSettingsModal.tsx:151-153]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:128-160]()

---

## Sub-Components

### `CollapsibleSection`
An accordion wrapper that stores its own `isOpen` state. It uses a button header with a chevron SVG that rotates based on state [src/ui/viewer/components/ContextSettingsModal.tsx:15-54]().

### `FormField`
A layout component that renders a label and an optional tooltip (question mark icon). The tooltip uses the native HTML `title` attribute for descriptions [src/ui/viewer/components/ContextSettingsModal.tsx:56-82]().

### `ToggleSwitch`
A custom toggle component that maps boolean logic to the strings `"true"` and `"false"`, which is how the backend expects configuration flags [src/ui/viewer/components/ContextSettingsModal.tsx:84-118]().

---

## Settings Sections

**Settings sections and their associated configuration keys**

```mermaid
graph LR
    modal["ContextSettingsModal"]

    subgraph loading["Loading (CollapsibleSection)"]
        obs["CLAUDE_MEM_CONTEXT_OBSERVATIONS"]
        sess["CLAUDE_MEM_CONTEXT_SESSION_COUNT"]
    end

    subgraph display["Display (CollapsibleSection)"]
        fullcnt["CLAUDE_MEM_CONTEXT_FULL_COUNT"]
        fullfield["CLAUDE_MEM_CONTEXT_FULL_FIELD"]
        readtok["CLAUDE_MEM_CONTEXT_SHOW_READ_TOKENS"]
        worktok["CLAUDE_MEM_CONTEXT_SHOW_WORK_TOKENS"]
        savings["CLAUDE_MEM_CONTEXT_SHOW_SAVINGS_PERCENT"]
    end

    subgraph advanced["AI Provider (CollapsibleSection)"]
        provider["CLAUDE_MEM_PROVIDER"]
        model["CLAUDE_MEM_MODEL"]
        gemkey["CLAUDE_MEM_GEMINI_API_KEY"]
        orkey["CLAUDE_MEM_OPENROUTER_API_KEY"]
    end

    modal --> loading
    modal --> display
    modal --> advanced
```

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:235-241](), [src/ui/viewer/types.ts:68-94](), [src/shared/SettingsDefaultsManager.ts:7-88]()

### Loading and Context Volume
Controls the density of the injected `MEMORY.md`.
- `CLAUDE_MEM_CONTEXT_OBSERVATIONS`: Number of recent observations to include (default 50) [src/shared/SettingsDefaultsManager.ts:50-50]().
- `CLAUDE_MEM_CONTEXT_SESSION_COUNT`: Number of recent sessions to include in the timeline (default 10) [src/shared/SettingsDefaultsManager.ts:52-52]().

### Display and Token Economics
Controls how much detail is shown and whether token savings are visible.
- `CLAUDE_MEM_CONTEXT_FULL_COUNT`: Number of observations to show with full narrative/facts (default 0) [src/shared/SettingsDefaultsManager.ts:51-51]().
- `CLAUDE_MEM_CONTEXT_SHOW_SAVINGS_PERCENT`: Toggles the display of token savings from context injection [src/shared/SettingsDefaultsManager.ts:49-49]().

### AI Provider Configuration
The modal allows selecting the active LLM backend [src/shared/SettingsDefaultsManager.ts:29-29]().
- **Claude**: Selection of model versions (e.g., `claude-haiku-4-5-20251001`) [src/shared/SettingsDefaultsManager.ts:23-23]().
- **Gemini**: Requires `CLAUDE_MEM_GEMINI_API_KEY` and offers model selection (e.g., `gemini-2.5-flash-lite`) [src/shared/SettingsDefaultsManager.ts:31-32]().
- **OpenRouter**: Allows custom model strings and `CLAUDE_MEM_OPENROUTER_API_KEY` [src/shared/SettingsDefaultsManager.ts:34-35]().

---

## Live Context Preview

The left column uses the `useContextPreview` hook to fetch a mock `MEMORY.md` injection block [src/ui/viewer/components/ContextSettingsModal.tsx:134-144](). This hook takes the current `formState` as an argument, meaning every slider move or toggle flip triggers a preview update.

Users can switch the "Source" and "Project" using dropdowns in the modal header to see how context differs across different repositories [src/ui/viewer/components/ContextSettingsModal.tsx:180-203]().

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:134-144](), [src/ui/viewer/components/ContextSettingsModal.tsx:180-203]()

---

## Save Flow

**Settings save data flow from UI to Filesystem**

```mermaid
sequenceDiagram
    participant User
    participant CSM as "ContextSettingsModal"
    participant uS as "useSettings (Hook)"
    participant Worker as "SettingsRoutes (API)"
    participant SDM as "SettingsDefaultsManager"

    User->>CSM: "clicks Save"
    CSM->>uS: "saveSettings(formState)"
    uS->>Worker: "POST /api/settings"
    Worker->>Worker: "handleUpdateSettings(req.body)"
    Worker->>SDM: "writeFileSync(settingsPath)"
    Worker-->>uS: "{ success: true }"
    uS-->>CSM: "setSaveStatus('✓ Saved')"
```

The backend handles the update in `SettingsRoutes.handleUpdateSettings` by reading the existing file, merging whitelisted keys from the request body, and writing back to the user settings path [src/services/worker/http/routes/SettingsRoutes.ts:140-170](). The `SettingsDefaultsManager` provides the default values and handles environment variable overrides [src/shared/SettingsDefaultsManager.ts:22-137](). Note that certain keys, like `CLAUDE_CODE_PATH`, are explicitly not HTTP-writable and will not be persisted via `POST /api/settings` [src/services/worker/http/routes/SettingsRoutes.ts:65-67](), [tests/worker/http/routes/settings-routes-claude-code-path.test.ts:91-112]().

Sources: [src/ui/viewer/hooks/useSettings.ts:28-50](), [src/services/worker/http/routes/SettingsRoutes.ts:140-170](), [src/shared/SettingsDefaultsManager.ts:22-137](), [src/services/worker/http/routes/SettingsRoutes.ts:65-67](), [tests/worker/http/routes/settings-routes-claude-code-path.test.ts:91-112]()

---

## Configuration Data Structures

The system uses a set of keys defined in the `Settings` interface. The UI components refer to these same keys to ensure compatibility with the backend `SettingsDefaultsManager`.

| Code Entity | File Path | Role |
|---|---|---|
| `DEFAULT_SETTINGS` | `src/ui/viewer/constants/settings.ts` | UI-side fallback values [src/ui/viewer/constants/settings.ts:1-27]() |
| `Settings` | `src/ui/viewer/types.ts` | TypeScript interface for the React frontend [src/ui/viewer/types.ts:68-97]() |
| `SettingsDefaults` | `src/shared/SettingsDefaultsManager.ts` | Backend schema for all supported settings [src/shared/SettingsDefaultsManager.ts:22-137]() |

Sources: [src/ui/viewer/constants/settings.ts:1-27](), [src/ui/viewer/types.ts:68-97](), [src/shared/SettingsDefaultsManager.ts:22-137]()

---

# Page: Real-time Updates with SSE

# Real-time Updates with SSE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/ui/viewer.html](plugin/ui/viewer.html)
- [src/services/worker/PaginationHelper.ts](src/services/worker/PaginationHelper.ts)
- [src/services/worker/events/SessionEventBroadcaster.ts](src/services/worker/events/SessionEventBroadcaster.ts)
- [src/services/worker/session/SessionCompletionHandler.ts](src/services/worker/session/SessionCompletionHandler.ts)
- [src/ui/viewer-template.html](src/ui/viewer-template.html)
- [src/ui/viewer/App.tsx](src/ui/viewer/App.tsx)
- [src/ui/viewer/components/Feed.tsx](src/ui/viewer/components/Feed.tsx)
- [src/ui/viewer/components/Header.tsx](src/ui/viewer/components/Header.tsx)
- [src/ui/viewer/components/ObservationCard.tsx](src/ui/viewer/components/ObservationCard.tsx)
- [src/ui/viewer/components/PromptCard.tsx](src/ui/viewer/components/PromptCard.tsx)
- [src/ui/viewer/components/SummaryCard.tsx](src/ui/viewer/components/SummaryCard.tsx)
- [src/ui/viewer/hooks/useSSE.ts](src/ui/viewer/hooks/useSSE.ts)
- [src/ui/viewer/utils/data.ts](src/ui/viewer/utils/data.ts)
- [tests/services/sqlite/session-store-mark-completed.test.ts](tests/services/sqlite/session-store-mark-completed.test.ts)

</details>



**Purpose**: This page documents the Server-Sent Events (SSE) implementation that provides real-time updates to the claude-mem web viewer, enabling live observation feeds, processing status indicators, and automatic UI synchronization without polling.

**Scope**: Covers the SSE stream architecture, event types, connection management, auto-reconnection logic, and integration with the React frontend. For the web viewer component architecture, see [3.8.1](). For the HTTP API routes that serve the SSE endpoint, see [3.2.1]().

## Architecture Overview

The SSE system provides unidirectional real-time communication from the `WorkerService` to connected web viewers, broadcasting new observations, summaries, user prompts, and processing status updates as they occur.

**SSE System — Code Entity Map**

```mermaid
graph TD
    subgraph "Worker Service"
        W[("WorkerService")]
        SSEB[("SSEBroadcaster")]
        SEB[("SessionEventBroadcaster")]
        DBM[("DatabaseManager")]
        PH[("PaginationHelper")]
    end

    subgraph "HTTP Layer"
        SRV[("Server")]
        STREAM_ENDPOINT["GET /api/stream"]
        PAGINATION_ENDPOINTS["GET /api/observations, /api/summaries, /api/prompts"]
    end

    subgraph "React UI"
        APP[("App.tsx")]
        USE_SSE[("useSSE() hook")]
        USE_PAGINATION[("usePagination() hook")]
        HEADER[("Header component")]
        FEED[("Feed component")]
        OBS_CARD[("ObservationCard")]
        SUM_CARD[("SummaryCard")]
        PROMPT_CARD[("PromptCard")]
    end

    subgraph "Browser"
        ES[("EventSource (Web API)")]
    end

    W -- "initializes" --> SSEB
    W -- "initializes" --> SEB
    W -- "initializes" --> DBM
    W -- "initializes" --> PH

    SEB -- "broadcasts events" --> SSEB
    SSEB -- "sends events to" --> STREAM_ENDPOINT
    STREAM_ENDPOINT -- "streams data" --> ES

    ES -- "receives events" --> USE_SSE
    USE_SSE -- "updates state" --> APP

    APP -- "fetches historical data via" --> USE_PAGINATION
    USE_PAGINATION -- "requests data from" --> PAGINATION_ENDPOINTS
    PAGINATION_ENDPOINTS -- "queries via" --> DBM
    DBM -- "retrieves data using" --> PH

    APP -- "passes live/paginated data" --> FEED
    APP -- "passes processing status" --> HEADER

    FEED -- "renders" --> OBS_CARD
    FEED -- "renders" --> SUM_CARD
    FEED -- "renders" --> PROMPT_CARD

    HEADER -- "displays status" --> W
```

**Sources**: [src/ui/viewer/App.tsx:23-26](), [src/ui/viewer/hooks/useSSE.ts:6-13](), [src/ui/viewer/hooks/useSSE.ts:26-27](), [src/services/worker/events/SessionEventBroadcaster.ts:6-9](), [src/services/worker/PaginationHelper.ts:9-12]()

---

## Event Types

The SSE stream sends several distinct event types that allow the UI to react to backend activities. These are handled in the frontend by the `useSSE` hook.

| Event Type | Purpose | `useSSE` Handler Action |
|------------|---------|-------------------------|
| `initial_load` | Syncs existing state on connect | Populates `projects` list [src/ui/viewer/hooks/useSSE.ts:51-56]() |
| `new_observation` | Live observation capture | Prepend to `observations` state and update projects [src/ui/viewer/hooks/useSSE.ts:58-64]() |
| `new_summary` | Session completion summary | Prepend to `summaries` state and update projects [src/ui/viewer/hooks/useSSE.ts:66-72]() |
| `new_prompt` | User input tracking | Prepend to `prompts` state and update projects [src/ui/viewer/hooks/useSSE.ts:74-80]() |
| `processing_status` | Queue activity updates | Updates `isProcessing` and `queueDepth` [src/ui/viewer/hooks/useSSE.ts:82-88]() |

**Data Structures**:
- **StreamEvent**: A type containing the payload for the SSE stream, including optional fields for `observation`, `summary`, and `prompt` [src/ui/viewer/hooks/useSSE.ts:48-50]().
- **Status Updates**: Includes the current `queueDepth`, visually represented as a bubble over the logo in the UI [src/ui/viewer/components/Header.tsx:38-42]().

**Sources**: [src/ui/viewer/hooks/useSSE.ts:50-90](), [src/ui/viewer/components/Header.tsx:38-42]()

---

## Client-Side Implementation

### useSSE Hook

The `useSSE()` hook ([src/ui/viewer/hooks/useSSE.ts:6]()) encapsulates the browser's `EventSource` lifecycle. It maintains the connection to the worker service and updates local React state when messages arrive.

**State values returned** to `App.tsx`:
- `observations`, `summaries`, `prompts`: Live data arrays [src/ui/viewer/hooks/useSSE.ts:106-108]().
- `projects`: List of active projects discovered via stream [src/ui/viewer/hooks/useSSE.ts:109]().
- `isProcessing`, `queueDepth`: Status indicators that drive UI animations [src/ui/viewer/hooks/useSSE.ts:110-111]().

**Reconnection Logic**:
The hook implements an automatic reconnection strategy. If the connection fails (`onerror`), it closes the existing source and waits for `TIMING.SSE_RECONNECT_DELAY_MS` before attempting to reconnect [src/ui/viewer/hooks/useSSE.ts:36-45]().

**Sources**: [src/ui/viewer/hooks/useSSE.ts:1-113](), [src/ui/viewer/App.tsx:23]()

---

### Data Merging Strategy

The `App` component merges real-time SSE data with paginated historical data fetched from the SQLite database.

**Deduplication Logic**:
The utility `mergeAndDeduplicateByProject` combines `live` (SSE) and `paginated` (API) arrays [src/ui/viewer/utils/data.ts:2-12](). It uses a `Set` of IDs to ensure that an item received via SSE that is also returned by a subsequent pagination call is only rendered once [src/ui/viewer/utils/data.ts:6-11]().

**Implementation in App.tsx**:
```typescript
const allObservations = useMemo(() => {
  const live = observations.filter(matchesSelection);
  const paginated = paginatedObservations.filter(matchesSelection);
  return mergeAndDeduplicateByProject(live, paginated);
}, [observations, paginatedObservations, matchesSelection]);
```
[src/ui/viewer/App.tsx:38-42]()

**Sources**: [src/ui/viewer/App.tsx:38-54](), [src/ui/viewer/utils/data.ts:2-12]()

---

## Connection Management

### Connection Lifecycle and UI Feedback

The connection status and processing state are visually represented in the `Header` component [src/ui/viewer/components/Header.tsx:19-29]().

1.  **Active Processing**: When `isProcessing` is true, the `logomark` image receives the `spinning` CSS class [src/ui/viewer/components/Header.tsx:37]().
2.  **Queue Depth**: If `queueDepth > 0`, a `queue-bubble` is rendered over the logo to show how many items are pending in the worker queue [src/ui/viewer/components/Header.tsx:38-42]().
3.  **Favicon Animation**: The `useSpinningFavicon` hook is triggered by the `isProcessing` state to provide a visual cue in the browser tab [src/ui/viewer/components/Header.tsx:30]().

**Sources**: [src/ui/viewer/components/Header.tsx:30-45](), [src/ui/viewer/App.tsx:96-109]()

---

### Feed Integration

The `Feed` component receives the merged items and sorts them by `created_at_epoch` descending [src/ui/viewer/components/Feed.tsx:51-59]().

**Intersection Observer for Infinite Scroll**:
To handle the transition from live SSE data to historical data, the `Feed` uses an `IntersectionObserver` on a `loadMoreRef` element [src/ui/viewer/components/Feed.tsx:27-49](). When the user scrolls to the bottom, `onLoadMore` is triggered to fetch the next page of results, which are then merged with the live SSE buffer in the `App` component [src/ui/viewer/App.tsx:64-84]().

**Sources**: [src/ui/viewer/components/Feed.tsx:18-59](), [src/ui/viewer/App.tsx:64-84](), [src/ui/viewer/App.tsx:26]()

---

# Page: Server Beta Runtime

# Server Beta Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [docs/api.md](docs/api.md)
- [src/core/schemas/agent-event.ts](src/core/schemas/agent-event.ts)
- [src/server/compat/SessionsObservationsAdapter.ts](src/server/compat/SessionsObservationsAdapter.ts)
- [src/server/generation/providers/ClaudeObservationProvider.ts](src/server/generation/providers/ClaudeObservationProvider.ts)
- [src/server/mcp/recall-mcp-server.ts](src/server/mcp/recall-mcp-server.ts)
- [src/server/routes/v1/ServerV1PostgresRoutes.ts](src/server/routes/v1/ServerV1PostgresRoutes.ts)
- [src/server/runtime/ServerViewerRoutes.ts](src/server/runtime/ServerViewerRoutes.ts)
- [src/storage/postgres/agent-events.ts](src/storage/postgres/agent-events.ts)
- [src/storage/postgres/schema.ts](src/storage/postgres/schema.ts)
- [src/storage/postgres/server-sessions.ts](src/storage/postgres/server-sessions.ts)
- [tests/server/connect-keys.test.ts](tests/server/connect-keys.test.ts)
- [tests/server/data-deletion.test.ts](tests/server/data-deletion.test.ts)
- [tests/server/mcp/recall-mcp-server.test.ts](tests/server/mcp/recall-mcp-server.test.ts)
- [tests/server/runtime/server-mcp-http-routes.test.ts](tests/server/runtime/server-mcp-http-routes.test.ts)

</details>



The **Server Beta Runtime** is a high-performance, multi-tenant implementation of the `claude-mem` architecture. While the legacy worker service is optimized for local-first single-user environments using SQLite and local subprocesses, the Server Beta runtime is designed for cloud-scale deployments. It replaces the local storage and process model with a robust stack comprising **Postgres** for relational data, **Redis/Valkey** for coordination, and **BullMQ** for distributed job processing.

### Overview and Purpose

The Server Beta runtime provides a scalable alternative to the standard worker service, specifically targeting multi-user environments where isolation and high availability are required. It decouples the HTTP API (request handling) from the heavy lifting of observation extraction and summarization (generation).

It introduces a hardened security posture by emitting mandatory security headers (e.g., `X-Content-Type-Options`, `X-Frame-Options`) when running in server mode [plugin/scripts/server-service.cjs:3](). The runtime uses a versioned API mounted under `/v1`, providing stable integration points for external agents and MCP clients [docs/api.md:3]().

For details on the underlying system design and the multi-tenant identity model, see [Server Beta Architecture](#3.9.1).

### Core Components

The runtime is orchestrated through the `ServerV1PostgresRoutes` which links the HTTP surface to the Postgres storage layer and the background job queue [src/server/routes/v1/ServerV1PostgresRoutes.ts:118-131]().

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **HTTP Server** | Handles REST V1 API requests and authentication. | `Server` [tests/server/runtime/server-mcp-http-routes.test.ts:19]() |
| **Route Handler** | Manages /v1 routes for sessions, events, and memories. | `ServerV1PostgresRoutes` [src/server/routes/v1/ServerV1PostgresRoutes.ts:118]() |
| **Ingest Service** | Handles event entry and job enqueuing. | `IngestEventsService` [src/server/routes/v1/ServerV1PostgresRoutes.ts:123-126]() |
| **Storage Repos** | Postgres-backed repositories for all entities. | `PostgresStorageRepositories` [src/storage/postgres/index.ts:32-44]() |
| **Remote MCP** | Authenticated recall tools for Claude Code. | `createRecallMcpServer` [src/server/mcp/recall-mcp-server.ts:140-142]() |

For a full reference of available endpoints and authentication modes, see [Server Beta REST V1 API](#3.9.2).

### System Data Flow and Code Mapping

The following diagram bridges the conceptual "Natural Language Space" of user requests to the "Code Entity Space" of the Server Beta runtime.

**Diagram: Request to Memory Pipeline**
```mermaid
graph TD
    subgraph "API Space (HTTP Server)"
        A["Client Request"] -- "POST /v1/events" --> B["ServerV1PostgresRoutes"]
        B -- "Identity Validation" --> C["requirePostgresServerAuth"]
        C -- "Ingest" --> D["IngestEventsService.ingestOne()"]
    end

    subgraph "State Space (Redis/Postgres)"
        D -- "Push Job" --> E["BullMQ Queue"]
        D -- "Insert Event" --> F["PostgresAgentEventsRepository.create()"]
    end

    subgraph "Generation Space (Worker)"
        G["ActiveServerQueueManager"] -- "Pop Job" --> E
        G -- "Extract" --> H["ClaudeObservationProvider.generate()"]
        H -- "Store" --> I["PostgresObservationRepository"]
        I -- "Commit" --> J["SERVER_POSTGRES_TABLES"]
    end

    style B stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:146-167](), [src/storage/postgres/agent-events.ts:67-70](), [src/storage/postgres/schema.ts:11-26](), [src/server/mcp/recall-mcp-server.ts:101-112](), [src/server/generation/providers/ClaudeObservationProvider.ts:59-71]()

### Runtime Configuration and Validation

The Server Beta runtime uses a centralized Postgres schema that must be bootstrapped before service start [src/storage/postgres/schema.ts:28-49](). It includes a sophisticated migration system to manage table structures like `api_keys`, `audit_log`, and `observation_generation_jobs` [src/storage/postgres/schema.ts:84-203]().

**Diagram: Bootstrapping and Validation**
```mermaid
graph LR
    subgraph "Startup"
        S["Server Initialization"] --> B["bootstrapServerPostgresSchema()"]
        B --> R["server.registerRoutes()"]
        R --> V["ServerV1PostgresRoutes"]
        R --> C["SessionsObservationsAdapter"]
    end

    subgraph "Infrastructure"
        B -- "DDL" --> DB["Postgres (server_beta_schema_migrations)"]
        V -- "Queue" --> REDIS["Redis/BullMQ"]
    end
```
**Sources:** [src/storage/postgres/schema.ts:28-49](), [src/server/routes/v1/ServerV1PostgresRoutes.ts:146-158](), [src/server/compat/SessionsObservationsAdapter.ts:57-64]()

### Key Differences from Legacy Worker

| Feature | Legacy Worker | Server Beta |
| :--- | :--- | :--- |
| **Concurrency** | Single-process (SQLite) | Multi-process / Distributed (Postgres) [src/storage/postgres/schema.ts:11-26]() |
| **Tenancy** | Single User | Multi-tenant (`team_id` x `project_id`) [src/storage/postgres/schema.ts:99-107]() |
| **Reliability** | Local process supervision | BullMQ with persistence and retries [src/storage/postgres/schema.ts:188-203]() |
| **API Version** | Legacy `/api` | Versioned `/v1` [docs/api.md:3-5]() |
| **Auth Storage** | Settings file | Postgres `api_keys` table [src/storage/postgres/schema.ts:119-132]() |
| **MCP Access** | Local Stdio | Remote Authenticated HTTP [src/server/mcp/recall-mcp-server.ts:136-140]() |

**Sources:** [src/storage/postgres/schema.ts:11-26](), [docs/api.md:3-5](), [src/server/routes/v1/ServerV1PostgresRoutes.ts:46-50](), [src/server/compat/SessionsObservationsAdapter.ts:3-18]()

### Child Pages
*   [Server Beta Architecture](#3.9.1) — Deep dive into the Postgres schema, BullMQ job pipeline, and multi-tenant identity triad.
*   [Server Beta REST V1 API](#3.9.2) — Reference documentation for all /v1 endpoints, authentication modes, and generation semantics.

---

# Page: Server Beta Architecture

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

# Page: Server Beta REST V1 API

# Server Beta REST V1 API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/server/generation/providers/OpenRouterObservationProvider.ts](src/server/generation/providers/OpenRouterObservationProvider.ts)
- [src/server/mcp/recall-mcp-server.ts](src/server/mcp/recall-mcp-server.ts)
- [src/server/routes/v1/ServerV1PostgresRoutes.ts](src/server/routes/v1/ServerV1PostgresRoutes.ts)
- [src/shared/openrouter-attribution.ts](src/shared/openrouter-attribution.ts)
- [src/shared/openrouter-token-compatibility.ts](src/shared/openrouter-token-compatibility.ts)
- [tests/fixtures/claude-mem-issue-3712.md](tests/fixtures/claude-mem-issue-3712.md)
- [tests/server/connect-keys.test.ts](tests/server/connect-keys.test.ts)
- [tests/server/data-deletion.test.ts](tests/server/data-deletion.test.ts)
- [tests/server/mcp/recall-mcp-server.test.ts](tests/server/mcp/recall-mcp-server.test.ts)
- [tests/server/runtime/server-mcp-http-routes.test.ts](tests/server/runtime/server-mcp-http-routes.test.ts)
- [tests/shared/openrouter-attribution.test.ts](tests/shared/openrouter-attribution.test.ts)
- [tests/shared/openrouter-token-compatibility.test.ts](tests/shared/openrouter-token-compatibility.test.ts)
- [tests/worker/openrouter-provider.test.ts](tests/worker/openrouter-provider.test.ts)

</details>



The Server Beta REST V1 API is the modern, scalable interface for the `claude-mem` persistent memory system. Unlike the legacy worker API, the V1 API is designed for multi-tenant, production-grade deployments using Postgres for storage and BullMQ/Redis (or Valkey) for asynchronous processing [src/server/routes/v1/ServerV1PostgresRoutes.ts:33-35](). It is mounted under the `/v1` prefix and provides high-performance endpoints for session management, event recording, and memory retrieval [docs/api.md:3-5]().

## Authentication and Security

The API supports two primary authentication modes, with the server-beta runtime utilizing Postgres-backed authentication logic [src/server/routes/v1/ServerV1PostgresRoutes.ts:153-162]().

### API Key Mode
In production environments, `api-key` mode is the standard [docs/api.md:31-31]().
*   **Headers**: The API requires `Authorization: Bearer <key>` [docs/api.md:31-31]().
*   **Scopes**: Access is gated by a scope-based system. `memories:read` is required for GET/search routes, while `memories:write` is required for POST/DELETE routes [src/server/routes/v1/ServerV1PostgresRoutes.ts:153-162]().
*   **Key Minting**: Write-scoped keys can mint new read-only keys for MCP clients via `POST /v1/keys` [docs/api.md:57-60]().

### Local Dev Mode
This mode allows unauthenticated access for development, typically originating from the loopback interface [src/server/routes/v1/ServerV1PostgresRoutes.ts:59-59]().
*   **Bypass Conditions**: Enabled via the `allowLocalDevBypass` option in the route configuration [src/server/routes/v1/ServerV1PostgresRoutes.ts:155-162]().

**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:153-162](), [docs/api.md:31-32](), [tests/server/connect-keys.test.ts:56-60]()

---

## API Entity Relationship
The following diagram bridges Natural Language concepts to the Postgres-backed Code Entities and the underlying data structures defined in the repository layer.

**Diagram: Server Beta Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Project["Project Context"]
        Session["Agent Session"]
        Event["Interaction Event"]
        Observation["Extracted Memory"]
        Auth["Access Control"]
        Audit["System Audit"]
    end

    subgraph "Code Entity Space (Postgres Repositories)"
        P_Repo["PostgresProjectsRepository"]
        S_Repo["PostgresServerSessionsRepository"]
        E_Repo["PostgresAgentEventsRepository"]
        O_Repo["PostgresObservationRepository"]
        A_Repo["PostgresAuthRepository"]
        D_Repo["PostgresDataDeletionRepository"]
    end

    Project --- P_Repo
    Session --- S_Repo
    Event --- E_Repo
    Observation --- O_Repo
    Auth --- A_Repo
    Audit --- D_Repo

    A_Repo -->|"verifies keys for"| P_Repo
    P_Repo -->|"scoped container for"| S_Repo
    S_Repo -->|"logs"| E_Repo
    E_Repo -->|"extraction source for"| O_Repo
    D_Repo -->|"purges"| O_Repo
```
**Sources:** [src/storage/postgres/index.ts:32-44](), [src/storage/postgres/data-deletion.ts:18-19](), [src/server/routes/v1/ServerV1PostgresRoutes.ts:8-20]()

---

## Endpoint Reference

### Session and Project Management
Sessions track the lifecycle of an AI agent's interaction with a project.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/v1/sessions/start` | Creates a new session within a project [docs/api.md:12-12](). |
| `POST` | `/v1/sessions/:id/end` | Marks a session as finished and triggers summarization [docs/api.md:13-13](). |
| `GET` | `/v1/projects` | Lists all projects available to the authenticated team [docs/api.md:9-9](). |
| `DELETE` | `/v1/projects/:projectId/memory` | Purges all observations and events from a project while keeping the project shell [docs/api.md:28-28](). |

### Event Pipeline and Generation
Events are the raw inputs (tool uses, assistant messages) from which memories are extracted.

*   **Generation Control**: `POST /v1/events` accepts a `generate` query flag. If `false`, the event is recorded but no extraction job is queued [src/server/routes/v1/ServerV1PostgresRoutes.ts:73-76]().
*   **Wait Semantics**: Using `?wait=true` causes the request to poll for the terminal status of the resulting `PostgresObservationGenerationJob` for up to 30 seconds [src/server/routes/v1/ServerV1PostgresRoutes.ts:81-87](). The `waitForTerminalJob` function [src/server/routes/v1/ServerV1PostgresRoutes.ts:89-116]() implements this polling logic.
*   **Batch Ingestion**: `POST /v1/events/batch` allows multiple events to be recorded in a single call [docs/api.md:16-16]().

**Diagram: Request Flow & Generation Semantics**
```mermaid
sequenceDiagram
    participant C as REST Client
    participant S as ServerV1PostgresRoutes
    participant I as IngestEventsService
    participant Q as BullMQ (Redis)
    participant W as Generation Worker

    C->>S: POST /v1/events?generate=true&wait=true
    S->>I: ingestEvents.enqueueEvent()
    I->>Q: Enqueue Generation Job
    alt wait == true
        S->>S: waitForTerminalJob() poll
        Note over S: Max 30s poll interval
    end
    Note over Q, W: Async Processing
    W->>W: LLM Extraction
    W->>S: Mark Job 'completed'
    S-->>C: 201 Created (with Job Status)
```
**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:89-116](), [src/server/routes/v1/ServerV1PostgresRoutes.ts:123-131](), [docs/api.md:81-93]()

### Memory and Search
The V1 API provides structured access to generated observations and search capabilities.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/v1/search` | Performs full-text search over memories [docs/api.md:21-21](). |
| `POST` | `/v1/context` | Returns observations and a concatenated context string for prompt injection [docs/api.md:22-22](). |
| `DELETE` | `/v1/memories/:id` | Deletes a single specific observation [docs/api.md:27-27](). |

### Remote MCP Endpoint
The `/v1/mcp` endpoint implements the Model Context Protocol over streamable HTTP [src/server/routes/v1/ServerV1PostgresRoutes.ts:46-50](). The `createRecallMcpServer` function [src/server/mcp/recall-mcp-server.ts:140-161]() is responsible for creating this server.
*   **Tools**: Exposes `search`, `context`, and `recent` tools to MCP clients like Claude Code [src/server/mcp/recall-mcp-server.ts:39-80](). The `dispatchToolCall` function [src/server/mcp/recall-mcp-server.ts:99-134]() handles routing these tool calls to the `RecallBackend` [src/server/mcp/recall-mcp-server.ts:25-33]().
*   **Security**: Read-only access bound to the API key's team and project scope [src/server/mcp/recall-mcp-server.ts:11-14](). This is verified during the setup of `ServerV1PostgresRoutes` [tests/server/runtime/server-mcp-http-routes.test.ts:73-82]().

**Diagram: MCP Tooling and Backend Interaction**
```mermaid
graph TD
    subgraph "MCP Client (e.g., Claude Code)"
        MCPClient["Client"]
    end

    subgraph "Server Beta REST API"
        V1MCPRoute["/v1/mcp (Streamable HTTP)"]
        RecallMCP["createRecallMcpServer()"]
        DispatchTool["dispatchToolCall()"]
    end

    subgraph "Postgres Repositories (RecallBackend)"
        AuthRepo["PostgresAuthRepository"]
        ObsRepo["PostgresObservationRepository"]
        ProjRepo["PostgresProjectsRepository"]
    end

    MCPClient -- "listTools(), callTool()" --> V1MCPRoute
    V1MCPRoute -- "connects to" --> RecallMCP
    RecallMCP -- "calls" --> DispatchTool
    DispatchTool -- "search(), context(), recent()" --> RecallBackend[RecallBackend Interface]
    RecallBackend --> ObsRepo
    RecallBackend --> ProjRepo
    V1MCPRoute -- "authenticates with" --> AuthRepo
```
**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:46-50](), [src/server/mcp/recall-mcp-server.ts:140-161](), [src/server/mcp/recall-mcp-server.ts:39-80](), [src/server/mcp/recall-mcp-server.ts:99-134](), [src/server/mcp/recall-mcp-server.ts:25-33](), [tests/server/runtime/server-mcp-http-routes.test.ts:73-82]()

---

## Implementation Details

### Usage Metering and Quotas
The V1 routes include optional middleware for production guardrails [docs/api.md:33-47]().
*   **Rate Limiting**: `CLAUDE_MEM_RATE_LIMIT_PER_MIN` restricts requests per API key [docs/api.md:38-39](). This is enforced by `requireRateLimit` middleware [src/server/routes/v1/ServerV1PostgresRoutes.ts:29-29]().
*   **Monthly Caps**: Quotas can be enforced for total requests or provider tokens per team [docs/api.md:40-44](). `requireMonthlyQuota` middleware [src/server/routes/v1/ServerV1PostgresRoutes.ts:29-29]() handles this.
*   **Usage Tracking**: `GET /v1/usage` returns current month totals for requests and observations [docs/api.md:49-53](). The `meterRequests` middleware [src/server/routes/v1/ServerV1PostgresRoutes.ts:30-30]() records usage events.

### Data Deletion (Forget)
The `PostgresDataDeletionRepository` implements the "right-to-erasure" path [src/storage/postgres/data-deletion.ts:3-6]().
*   **Cascading Deletes**: Deleting an observation or event automatically removes associated `observation_sources` [src/storage/postgres/data-deletion.ts:5-6]().
*   **Project Purge**: The `purgeProjectMemory` method clears observations, jobs, events, and sessions within a single transaction while preserving the project shell [src/storage/postgres/data-deletion.ts:35-53](). This is exposed via `DELETE /v1/projects/:projectId/memory` [docs/api.md:28-28]() and `DELETE /v1/memories/:id` [docs/api.md:27-27](). Tests confirm that deletion is scoped to the authenticated team and project [tests/server/data-deletion.test.ts:114-131]().

### OpenRouter Token Compatibility
The `OpenRouterObservationProvider` [src/server/generation/providers/OpenRouterObservationProvider.ts:43-43]() used in the server beta runtime includes logic to handle `max_tokens` vs `max_completion_tokens` compatibility issues with certain OpenAI-compatible endpoints, particularly those that mimic OpenRouter's behavior.
*   **Automatic Retry**: If an initial request to an OpenRouter-compatible API fails with a specific error message indicating that `max_tokens` is unsupported and `max_completion_tokens` should be used instead [src/shared/openrouter-token-compatibility.ts:1-23](), the system automatically retries the request with the corrected parameter name [src/shared/openrouter-token-compatibility.ts:25-61]().
*   **Error Classification**: The `isMaxCompletionTokensCompatibilityError` function [src/shared/openrouter-token-compatibility.ts:1-23]() identifies these specific errors, allowing for a targeted retry mechanism. This ensures broader compatibility with various LLM providers that might have slight variations in their API specifications [tests/shared/openrouter-token-compatibility.test.ts:16-23]().
*   **Attribution Headers**: OpenRouter attribution headers are consistently applied across both worker and server runtimes to ensure correct tracking on the OpenRouter platform [src/shared/openrouter-attribution.ts:56-74]().

**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:29-31](), [src/storage/postgres/data-deletion.ts:1-54](), [docs/api.md:33-53](), [src/server/generation/providers/OpenRouterObservationProvider.ts:43-43](), [src/shared/openrouter-token-compatibility.ts:1-23](), [src/shared/openrouter-token-compatibility.ts:25-61](), [tests/shared/openrouter-token-compatibility.test.ts:16-23](), [src/shared/openrouter-attribution.ts:56-74](), [tests/server/data-deletion.test.ts:114-131]()

---

# Page: Cloud Sync and Sync Hub

# Cloud Sync and Sync Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/cloud-sync.mdx](docs/public/cloud-sync.mdx)
- [src/services/sync/CloudSync.ts](src/services/sync/CloudSync.ts)
- [src/services/sync/SyncClient.ts](src/services/sync/SyncClient.ts)
- [tests/worker/sync/cloud-sync.test.ts](tests/worker/sync/cloud-sync.test.ts)
- [tests/worker/sync/sync-client-ws.test.ts](tests/worker/sync/sync-client-ws.test.ts)
- [tests/worker/sync/sync-client.test.ts](tests/worker/sync/sync-client.test.ts)
- [workers/sync-hub/package.json](workers/sync-hub/package.json)
- [workers/sync-hub/src/do/SyncHub.ts](workers/sync-hub/src/do/SyncHub.ts)
- [workers/sync-hub/src/index.ts](workers/sync-hub/src/index.ts)
- [workers/sync-hub/src/kill-switch.ts](workers/sync-hub/src/kill-switch.ts)
- [workers/sync-hub/src/secrets.d.ts](workers/sync-hub/src/secrets.d.ts)
- [workers/sync-hub/src/watchdog.ts](workers/sync-hub/src/watchdog.ts)
- [workers/sync-hub/test/kill-switch.test.ts](workers/sync-hub/test/kill-switch.test.ts)
- [workers/sync-hub/test/sync-hub.test.ts](workers/sync-hub/test/sync-hub.test.ts)
- [workers/sync-hub/test/watchdog.test.ts](workers/sync-hub/test/watchdog.test.ts)
- [workers/sync-hub/test/ws.test.ts](workers/sync-hub/test/ws.test.ts)
- [workers/sync-hub/wrangler.jsonc](workers/sync-hub/wrangler.jsonc)

</details>



This page provides a high-level overview of the cloud synchronization system in `claude-mem`. This system enables users to replicate their local memory database across multiple devices through a central "sync hub." It consists of a local client-side component, `CloudSync`, and a remote server-side component, the Sync Hub Cloudflare Worker.

The synchronization mechanism is designed for robustness and data integrity, ensuring that even with network anomalies or temporary disconnections, data remains consistent across devices. The system prioritizes eventual consistency through a durable HTTP push/pull mechanism, with an optional WebSocket layer for real-time speed.

For detailed information on each component, please refer to the child pages:
- [CloudSync Client and Outbox](#3.10.1)
- [Sync Hub Cloudflare Worker](#3.10.2)

## Cloud Sync Overview

Cloud sync in `claude-mem` is built directly into the worker service, meaning there is no separate daemon for synchronization. The same process that records local memories also handles their upload and the pulling of changes from other devices [docs/public/cloud-sync.mdx:8-12](). This ensures that synchronization is an integral part of the memory persistence workflow.

The system synchronizes three primary types of data:
- **Observations**: The compressed memories generated from your sessions.
- **Session summaries**: Per-session overview records.
- **User prompts**: The prompts you typed, with size limits [docs/public/cloud-sync.mdx:26-29]().

Additionally, several types of **mutations** are synchronized to ensure consistency of edits across devices. These include session title changes, prompt-to-session repairs (re-linking prompts to sessions), and project remaps (worktree adoption and CWD-based moves) [docs/public/cloud-sync.mdx:30-35]().

The synchronization process is designed to be resilient. It uses a "database as the queue" model, where every synced table includes a `synced_at` column. Rows with `NULL` in this column are considered unsynced and are picked up by a debounced flusher [docs/public/cloud-sync.mdx:44-46](). This mechanism handles live sync, offline catch-up, and retries without requiring a separate backfill process.

### Cloud Sync Architecture Diagram

```mermaid
graph TD
    subgraph "Local claude-mem Worker"
        A[Local SQLite DB] --> B(CloudSync Client)
        B -- "Debounced Flush" --> C{Sync Outbox Table}
        C -- "Batch Push (HTTP POST /v1/sync/ops)" --> D(Sync Hub Cloudflare Worker)
        D -- "Acked Ops" --> B
        D -- "X-Sync-Mode: poll Header" --> B
        D -- "WebSocket (Optional Speed Layer)" --> B
        B -- "Pull (HTTP GET /v1/sync/changes)" --> D
        D -- "Changes" --> B
        B -- "SyncApply Merge Logic" --> A
    end

    subgraph "Remote Cloudflare Environment"
        D --> E[Sync Hub Durable Object (per-user)]
        E -- "Projection to Pro" --> F[cmem.ai Pro Backend]
        D -- "Auth Cache (KV)" --> G[Cloudflare KV]
        D -- "Kill Switch (KV)" --> G
        D -- "Token Verification" --> H[cmem.ai Verify Endpoint]
        D -- "Watchdog (Cron)" --> I[Cloudflare GraphQL Analytics API]
        I -- "Trips Kill Switch" --> G
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [docs/public/cloud-sync.mdx:8-12](), [docs/public/cloud-sync.mdx:44-46](), [src/services/sync/CloudSync.ts:1-14](), [workers/sync-hub/src/index.ts:1-32](), [workers/sync-hub/src/watchdog.ts:1-53]()

## CloudSync Client and Outbox

The `CloudSync` class [src/services/sync/CloudSync.ts:23]() in the local `claude-mem` worker is responsible for managing the client-side synchronization logic. It implements a "database as the queue" model, where the `synced_at` column in memory rows and the `sync_outbox` table serve as the outbox for changes [src/services/sync/CloudSync.ts:1-14]().

Key aspects of the client include:
- **Debounced Flushing**: To handle bursts of writes, `CloudSync` uses a debounced flusher that runs after a short delay (e.g., 1.5s, or 250ms with an active WebSocket) [docs/public/cloud-sync.mdx:52-54]().
- **Batching**: Operations are batched into requests of up to 500 operations or 4MB of encoded bytes, with individual canonical bodies capped at 256KB [docs/public/cloud-sync.mdx:55-57]().
- **Revision Model (`sync_rev`)**: Each memory row carries a `sync_rev` to track its revision. When a row is updated locally, its `sync_rev` is bumped. The hub acknowledges operations by matching the `sync_rev`, ensuring that only the current state is stamped as synced [src/services/sync/CloudSync.ts:30-31]().
- **Retry Mechanism**: Failed uploads leave rows unsynced (`NULL` `synced_at`) and are retried with an exponential backoff, ensuring that sync failures do not block the write path [docs/public/cloud-sync.mdx:60-62]().
- **Idempotency**: The sync hub deduplicates operations based on their origin identity, preventing duplicate entries from retried pushes [docs/public/cloud-sync.mdx:63-64]().

For a deeper dive into the `CloudSync` client, its outbox, revision model, and related routes, see [CloudSync Client and Outbox](#3.10.1).

## Sync Hub Cloudflare Worker

The remote Sync Hub is implemented as a Cloudflare Worker, specifically utilizing Cloudflare Durable Objects for per-user state management. This architecture separates the stateless HTTP edge worker from the stateful Durable Object.

The front-end Worker (`workers/sync-hub/src/index.ts`) handles:
- **Authentication**: Verifies `Authorization`, `X-User-Id`, and `X-Device-Id` headers using a `TOKEN_VERIFY_URL` and caches verdicts in Cloudflare KV (`AUTH_CACHE`) [workers/sync-hub/src/index.ts:6-13]().
- **Routing**: Directs requests to the appropriate per-user `SyncHub` Durable Object [workers/sync-hub/src/index.ts:14]().
- **Kill Switch**: Reads a kill switch flag from KV (`AUTH_CACHE`) to gracefully degrade sync functionality (e.g., forcing clients to poll mode) [workers/sync-hub/src/kill-switch.ts:1-14]().
- **Watchdog**: An hourly cron job that monitors the Sync Hub's cost and behavior using Cloudflare GraphQL Analytics API. It can trigger alerts or trip the kill switch if thresholds are breached [workers/sync-hub/src/watchdog.ts:1-53]().

The `SyncHub` Durable Object (`workers/sync-hub/src/do/SyncHub.ts`) is the core of the per-user sync log. It is SQLite-backed and performs no outbound I/O, ensuring its durability and isolation [workers/sync-hub/src/do/SyncHub.ts:1-3](). It manages the ordered log of operations, handles device registration, and provides APIs for pushing operations, fetching changes, and querying status.

### Sync Hub Cloudflare Worker Architecture Diagram

```mermaid
graph TD
    subgraph "Cloudflare Edge"
        A[Client Request] --> B(Sync Hub Front Worker)
        B -- "Auth Headers (Authorization, X-User-Id, X-Device-Id)" --> C(Auth Cache KV)
        B -- "Token Verification Request" --> D(cmem.ai Verify Endpoint)
        B -- "Kill Switch Check" --> E(Kill Switch KV)
        B -- "Route to Durable Object" --> F(Sync Hub Durable Object)
        F -- "SQLite DB" --> G[Durable Object Storage]
        B -- "Watchdog Cron Trigger" --> H(Cloudflare GraphQL Analytics API)
        H -- "Metrics" --> E
        F -- "Projection to Pro" --> I(cmem.ai Pro Backend)
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [workers/sync-hub/src/index.ts:1-32](), [workers/sync-hub/src/do/SyncHub.ts:1-3](), [workers/sync-hub/src/kill-switch.ts:1-14](), [workers/sync-hub/src/watchdog.ts:1-53](), [workers/sync-hub/wrangler.jsonc:1-104]()

For an in-depth look at the Sync Hub's routing, authentication, watchdog, kill-switch, and deployment, refer to [Sync Hub Cloudflare Worker](#3.10.2).

## Synchronization Settings

Cloud sync is activated when `CLAUDE_MEM_CLOUD_SYNC_TOKEN`, `CLAUDE_MEM_CLOUD_SYNC_USER_ID`, and `CLAUDE_MEM_CLOUD_SYNC_HUB_URL` are all configured. Setting any of these to an empty value disables sync [docs/public/cloud-sync.mdx:102-104]().

The following table summarizes the key settings for cloud synchronization:

| Key | Default | Meaning |
|---|---|---|
| `CLAUDE_MEM_CLOUD_SYNC_TOKEN` | `''` | Your cmem.ai sync token. Sent as `Authorization: Bearer`. |
| `CLAUDE_MEM_CLOUD_SYNC_USER_ID` | `''` | Your cmem.ai user ID. Names your hub log. |
| `CLAUDE_MEM_CLOUD_SYNC_HUB_URL` | `''` | Sync hub base URL. Empty disables sync. |
| `CLAUDE_MEM_CLOUD_SYNC_WS` | `'true'` | Enables the advisory WebSocket speed layer. Set to `'false'` for HTTP polling only. |
| `CLAUDE_MEM_CLOUD_SYNC_DEVICE_ID` | `''` | Stable identity for this machine. A UUID is minted on first start. |
| `CLAUDE_MEM_CLOUD_SYNC_DEVICE_NAME` | machine hostname | Human-readable label for this device. |
| `CLAUDE_MEM_CLOUD_SYNC_CONTENT_BATCH_SIZE` | `'40'` | Number of operations per content flush page. Max 500. |
| `CLAUDE_MEM_CLOUD_SYNC_REQUEST_TIMEOUT_MS` | `'90000'` | Timeout for content-push `AbortSignal`. Must exceed the hub's 45s projection fetch. |

Sources: [docs/public/cloud-sync.mdx:119-128](), [src/services/sync/CloudSync.ts:66-79]()

---

# Page: CloudSync Client and Outbox

# CloudSync Client and Outbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/cloud-sync.mdx](docs/public/cloud-sync.mdx)
- [scripts/check-spawn-env-discipline.cjs](scripts/check-spawn-env-discipline.cjs)
- [src/services/sync/CloudSync.ts](src/services/sync/CloudSync.ts)
- [src/services/sync/SyncApply.ts](src/services/sync/SyncApply.ts)
- [src/services/sync/SyncClient.ts](src/services/sync/SyncClient.ts)
- [src/services/worker/model-aliases.ts](src/services/worker/model-aliases.ts)
- [tests/worker/model-aliases.test.ts](tests/worker/model-aliases.test.ts)
- [tests/worker/openai-compatible-summary-tier.test.ts](tests/worker/openai-compatible-summary-tier.test.ts)
- [tests/worker/sync/cloud-sync.test.ts](tests/worker/sync/cloud-sync.test.ts)
- [tests/worker/sync/mutation-sites.test.ts](tests/worker/sync/mutation-sites.test.ts)
- [tests/worker/sync/sync-apply.test.ts](tests/worker/sync/sync-apply.test.ts)
- [tests/worker/sync/sync-client-ws.test.ts](tests/worker/sync/sync-client-ws.test.ts)
- [tests/worker/sync/sync-client.test.ts](tests/worker/sync/sync-client.test.ts)
- [workers/sync-hub/package.json](workers/sync-hub/package.json)
- [workers/sync-hub/src/do/SyncHub.ts](workers/sync-hub/src/do/SyncHub.ts)
- [workers/sync-hub/test/ws.test.ts](workers/sync-hub/test/ws.test.ts)

</details>



This page details the client-side implementation of the `claude-mem` cloud synchronization feature. It covers the `CloudSync` and `SyncClient` services, the outbox mechanism for local changes, the `sync_rev` revision model, WebSocket transport for real-time updates, the `SyncApply` merge logic for incoming changes, and the `CloudSyncRoutes` for configuration. The primary goal of this system is to provide robust, multi-device synchronization of memory data with strong consistency guarantees, even in the face of network failures or offline periods.

## CloudSync Service and Outbox

The `CloudSync` service [src/services/sync/CloudSync.ts:1-167]() is responsible for pushing local changes to the remote sync hub. It operates on a "database as the queue" principle, where every memory row in the local SQLite database that needs to be synced carries a `synced_at` column. A `NULL` value in `synced_at` indicates that the row has not yet been logged by the hub.

Local writes trigger a `notify()` call [src/services/sync/CloudSync.ts:3](), which is debounced to coalesce bursts of writes into a single `flush()` operation. The `flush()` method drains unsynced rows (`WHERE synced_at IS NULL AND origin_device_id IS NULL`) in batches. These batches are then POSTed to the per-user sync hub. Upon successful acknowledgment from the hub, the `synced_at` column of the corresponding rows is updated. This mechanism handles live synchronization, offline catch-up, and retries.

Mutation operations, such as custom title changes, prompt-to-session repairs, and project remaps, are also handled by the `CloudSync` service. These mutations are stored in the `sync_outbox` table [src/services/sync/CloudSync.ts:10-11]() and are drained ahead of newly materialized row snapshots to ensure correct ordering (e.g., a title change for a session is processed before the session's observations).

The wire contract for communication with the sync hub involves POSTing to `{hubUrl}/v1/sync/ops` with `protocol_version 2` and `body`/`operation_sha256` wrappers [src/services/sync/CloudSync.ts:16-19](). The `body` contains canonical JSON, ensuring stable content IDs, payload hashes, and entity revisions. The hub appends these operations durably and returns a 200 status only when its authoritative projection checkpoint covers the commit.

Stamping of rows occurs only when the `CURRENT sync_rev` matches the acknowledged revision [src/services/sync/CloudSync.ts:24-27](). If a row's `sync_rev` is bumped while a POST is in flight, the row remains unsynced and is re-pushed with the corrected higher revision. Acknowledged mutation operations are deleted from the `sync_outbox` table.

Requests are batched to stay within size limits (e.g., at most 256,000 UTF-8 bytes per canonical body, and requests packed below 4,000,000 bytes / 500 operations) [src/services/sync/CloudSync.ts:34-36](). Invalid queued rows are moved to a dead-letter queue to prevent wedging the system.

### CloudSync Configuration

The `CloudSync` service is configured via several environment variables or settings, which can be found in the `SettingsDefaultsManager` [src/services/sync/CloudSync.ts:49](). These settings control aspects like the sync token, user ID, hub URL, device ID, device name, batch size, and request timeout.

| Key | Default | Meaning |
|---|---|---|
| `CLAUDE_MEM_CLOUD_SYNC_TOKEN` | `''` | Your cmem.ai sync token. Sent as `Authorization: Bearer`. |
| `CLAUDE_MEM_CLOUD_SYNC_USER_ID` | `''` | Your cmem.ai user ID. All your devices share it. |
| `CLAUDE_MEM_CLOUD_SYNC_HUB_URL` | `''` | Sync hub base URL. Empty means sync is off. |
| `CLAUDE_MEM_CLOUD_SYNC_WS` | `'true'` | Advisory WebSocket speed layer. `'false'` means HTTP polling only. |
| `CLAUDE_MEM_CLOUD_SYNC_DEVICE_ID` | `''` | Stable identity of this machine. Minted and persisted on first start. |
| `CLAUDE_MEM_CLOUD_SYNC_DEVICE_NAME` | machine hostname | Human-readable label for this device. |
| `CLAUDE_MEM_CLOUD_SYNC_CONTENT_BATCH_SIZE` | `'40'` | Operations per content flush page. Max 500. |
| `CLAUDE_MEM_CLOUD_SYNC_REQUEST_TIMEOUT_MS` | `'90000'` | Content-push `AbortSignal` timeout. |

Sources:
- [src/services/sync/CloudSync.ts:1-167]()
- [docs/public/cloud-sync.mdx:43-64]()
- [docs/public/cloud-sync.mdx:117-128]()

## SyncClient and WebSocket Transport

The `SyncClient` [src/services/sync/SyncClient.ts:1-146]() handles the pull loop of the two-lane synchronization. It polls the sync hub for changes and applies them to the local database. The `SyncClient` never directly writes the cursor; `SyncApply` is the sole owner of the `sync_state`.

The pull cadence varies based on activity:
- **Active session:** Every 30 seconds while a session is active.
- **Idle:** Every 5 minutes when idle.
- **Suspended:** Entirely suspended after 1 hour of no activity.

A push response from `CloudSync` can piggyback the `head_seq` [src/services/sync/SyncClient.ts:20-21](), triggering an immediate pull if `head_seq` is greater than the local cursor, effectively providing a "free poll" for active devices.

### Advisory WebSocket (Speed Layer)

An optional WebSocket connection to `{hub}/v1/sync/ws` provides a "speed layer" for real-time updates [src/services/sync/SyncClient.ts:23-39](). This WebSocket is strictly advisory; no durable data travels over it. If a `{type:'op'}` frame arrives with operations contiguous to the local cursor, they are fed to `SyncApply.applyOps`. Any anomaly (gap, parse error, etc.) closes the socket and triggers an HTTP `pullOnce()` for self-healing. `{type:'advance'}` frames also trigger `pullOnce()`.

Keepalives are handled via `ws.ping()` every ~40 seconds. Reconnections use a full-jitter backoff strategy. While the WebSocket is connected, the active poll tier stretches to the idle tier, as the socket provides the fast path. A disconnect restores the normal polling cadence.

### Kill-Switch Poll Mode

The sync hub can instruct clients to fall back to polling mode by including an `X-Sync-Mode: poll` header in HTTP responses [src/services/sync/SyncClient.ts:41-46](). When this header is detected, the `SyncClient` closes its WebSocket, suppresses reconnects, and continues polling via HTTP. This ensures that synchronization continues, albeit at a slower pace, without data loss. The client automatically resumes WebSocket usage when the header is no longer present in subsequent responses.

### Failure Handling

The `SyncClient` is designed to be resilient. Failures are swallowed and logged, never blocking writes or crashing the worker [src/services/sync/SyncClient.ts:52-54](). Failures trigger an exponential backoff strategy (30 seconds doubling to 10 minutes). Repeated failures of the same page are logged distinctly for visibility. There is no long-polling; every request is a short GET with an `AbortSignal` timeout.

Sources:
- [src/services/sync/SyncClient.ts:1-146]()
- [docs/public/cloud-sync.mdx:66-98]()

## SyncApply Merge Logic and `sync_rev` Revision Model

The `SyncApply` service [src/services/sync/SyncApply.ts:1-118]() is responsible for applying incoming operations from the sync hub to the local SQLite database. It ensures crash-safe, exactly-once application of changes by performing all updates within a single transaction, including advancing the pull cursor. This design allows for idempotent application, meaning re-applying a prefix of the log will always converge to the same state.

### Echo Guard

A crucial aspect of `SyncApply` is the echo guard [src/services/sync/SyncApply.ts:10-13](). Every row written by `SyncApply` is immediately stamped with `synced_at = now`. This prevents the `CloudSync` push drain from re-selecting and re-pushing remote rows that have already been applied locally. Additionally, operations whose `origin_device` matches the local device's ID are skipped entirely, preventing self-echoing of pushes.

### Device Identity

`SyncApply` relies on the `deviceId` resolved by `CloudSync.resolveDeviceId` [src/services/sync/SyncApply.ts:15-19](). It never resolves device identity on its own, ensuring a single, consistent source of truth for origin attribution.

### Body Field Mapping

The `SyncApply` service expects incoming operation bodies to adhere to a strict canonical format [src/services/sync/SyncApply.ts:23-69](). Field names in the operation body correspond directly to local column names in the SQLite database. JSON-string columns remain JSON strings, without re-parsing.

- **`observation` kind:** Includes fields like `memory_session_id`, `project`, `text`, `type`, `title`, `narrative`, `facts`, `concepts`, `files_read`, `prompt_number`, `created_at`, etc.
- **`summary` kind:** Includes `memory_session_id`, `project`, `request`, `investigated`, `learned`, `completed`, `next_steps`, `files_read`, `created_at`, etc.
- **`prompt` kind:** Includes `content_session_id`, `prompt_number`, `prompt_text`, `created_at`, `memory_session_id`, `project`, `platform_source`. Note that `session_db_id` is a device-local row ID and is never transmitted.
- **`mutation` kind:** These operations have a specific structure based on their `op` type:
    - `set_title`: Targets a session by `content_session_id` and `platform_source`, setting its `custom_title`.
    - `set_prompt_session`: Repairs a prompt by linking it to a `memory_session_id`.
    - `remap_project`: Updates `project` or `merged_into_project` fields for a set of rows based on a `where` clause.

### `sync_rev` Revision Semantics

The `sync_rev` field plays a critical role in conflict resolution and ensuring eventual consistency.

- **Row operations:** Applied only if `op.rev` is greater than the local row's `sync_rev` [src/services/sync/SyncApply.ts:71-74](). If `op.rev` is equal, the operation is skipped to avoid redundant writes and FTS trigger churn.
- **Mutation operations:** Applied if `op.rev` is greater than or equal to the target row's `sync_rev` [src/services/sync/SyncApply.ts:75-77](). Stale mutations are silently skipped. Matched rows have their `sync_rev` updated to `op.rev`.
- **`set_title` convergence (title parking):** `set_title` operations always emit `rev = 1` [src/services/sync/SyncApply.ts:103](). `SyncApply` does not consult `rev` for `set_title`. Instead, titles converge based on hub-log order and a "parking" mechanism [src/services/sync/SyncApply.ts:104-118](). If a `set_title` operation arrives before the target session exists locally, the title is "parked" in `sync_state` and claimed when the session is eventually created or associated. Claims are NULL-guarded, meaning they only fill an unset `custom_title`.

### `sync_rev` Minting Rules (Emitter Side)

The `CloudSync` service (emitter) adheres to specific rules for minting `sync_rev` values:

- **Mutation `origin_id`:** A unique UUID is minted once per mutation operation when it's enqueued and reused on every retry of that push [src/services/sync/SyncApply.ts:85-89]().
- **`set_prompt_session`:** The target `user_prompts` row's `sync_rev` is incremented by 1, and this post-bump `sync_rev` is emitted [src/services/sync/SyncApply.ts:90-93]().
- **`remap_project`:** The `sync_rev` is calculated as `1 + COALESCE(MAX(sync_rev))` over the matched rows on the emitting device. This value is then stamped on the matched rows and emitted [src/services/sync/SyncApply.ts:94-101]().

Sources:
- [src/services/sync/SyncApply.ts:1-118]()
- [tests/worker/sync/sync-apply.test.ts:1-193]()
- [tests/worker/sync/mutation-sites.test.ts:1-154]()

## CloudSyncRoutes

The `CloudSyncRoutes` are not explicitly defined as a separate file or class in the provided content, but rather represent the HTTP API endpoints exposed by the `claude-mem` worker service that interact with the `CloudSync` and `SyncClient` components.

The primary endpoint for pushing data to the sync hub is `POST {hubUrl}/v1/sync/ops` [src/services/sync/CloudSync.ts:16](). This endpoint receives batches of canonical operations from the `CloudSync` service.

For pulling data, the `SyncClient` polls `GET {hubUrl}/v1/sync/changes` [src/services/sync/SyncClient.ts:2](). This endpoint accepts parameters like `since` (the last sequence number received) and `limit` for pagination.

The advisory WebSocket connects to `{hub}/v1/sync/ws` [src/services/sync/SyncClient.ts:24]().

These routes are handled by the remote `workers/sync-hub` Cloudflare Worker, which is a Durable Object.

### CloudSync System Diagram

```mermaid
graph TD
    subgraph Local Worker Service
        A[Local SQLite Database] -- "synced_at IS NULL" --> B(CloudSync Service)
        B -- "Debounced notify()" --> C(CloudSync.flush())
        C -- "Batched POST /v1/sync/ops" --> D(Sync Hub Cloudflare Worker)
        D -- "200 OK (acked ops, head_seq)" --> C
        C -- "Update synced_at, DELETE from sync_outbox" --> A
        D -- "X-Sync-Mode: poll header" --> E(SyncClient Service)
        E -- "GET /v1/sync/changes (with cursor)" --> D
        D -- "Changes (ops, new head_seq, epoch)" --> E
        E -- "Apply ops in transaction" --> F(SyncApply Service)
        F -- "Update local rows, advance cursor" --> A
        E -- "Advisory WebSocket /v1/sync/ws" --> D
        D -- "Real-time op frames" --> E
        F -- "Echo Guard: skip own device ops" --> A
    end

    subgraph Sync Hub Cloudflare Worker
        D -- "Durable Append to Ordered Log" --> G[Hub Log (Durable Object)]
        G -- "Projection to Pro" --> H[Pro Platform]
    end

    subgraph Local Worker Service (Mutation Sites)
        I[createSDKSession] -- "set_title mutation" --> J(sync_outbox table)
        K[requeuePromptSync] -- "set_prompt_session mutation" --> J
        L[WorktreeAdoption] -- "remap_project mutation" --> J
        M[ProcessManager] -- "remap_project mutation" --> J
        J -- "Drained by CloudSync.flush()" --> C
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#fcf,stroke:#333,stroke-width:2px
    style H fill:#fcf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: CloudSync Client and Outbox Data Flow**

Sources:
- [src/services/sync/CloudSync.ts:16]()
- [src/services/sync/SyncClient.ts:2]()
- [src/services/sync/SyncClient.ts:24]()
- [workers/sync-hub/package.json:1-26]()

### Code Entity to System Name Mapping

```mermaid
graph TD
    subgraph System Names
        A["CloudSync Client"]
        B["Outbox (sync_outbox table)"]
        C["Sync Hub (Cloudflare Worker)"]
        D["SyncClient (Pull Loop)"]
        E["SyncApply (Merge Logic)"]
        F["Local SQLite Database"]
        G["WebSocket Transport"]
        H["sync_rev Revision Model"]
        I["CloudSyncRoutes (API Endpoints)"]
    end

    subgraph Code Entities
        J["src/services/sync/CloudSync.ts"]
        K["src/services/sync/SyncClient.ts"]
        L["src/services/sync/SyncApply.ts"]
        M["src/services/sqlite/SessionStore.ts"]
        N["src/services/sync/CanonicalContent.ts"]
        O["workers/sync-hub/src/do/SyncHub.ts"]
        P["tests/worker/sync/cloud-sync.test.ts"]
        Q["tests/worker/sync/sync-client.test.ts"]
        R["tests/worker/sync/sync-apply.test.ts"]
        S["tests/worker/sync/mutation-sites.test.ts"]
        T["CLAUDE_MEM_CLOUD_SYNC_HUB_URL"]
        U["POST /v1/sync/ops"]
        V["GET /v1/sync/changes"]
        W["/v1/sync/ws"]
    end

    J --> A
    J --> B
    K --> D
    L --> E
    M --> F
    N --> H
    O --> C
    P --> A
    Q --> D
    R --> E
    S --> B
    T --> I
    U --> I
    V --> I
    W --> I
    A -- "Pushes to" --> C
    D -- "Pulls from" --> C
    E -- "Applies to" --> F
    A -- "Uses" --> H
    E -- "Uses" --> H
    D -- "Uses" --> G
    C -- "Provides" --> G
```
**Diagram: CloudSync Code Entity to System Name Mapping**

Sources:
- [src/services/sync/CloudSync.ts]()
- [src/services/sync/SyncClient.ts]()
- [src/services/sync/SyncApply.ts]()
- [src/services/sqlite/SessionStore.ts]()
- [src/services/sync/CanonicalContent.ts]()
- [workers/sync-hub/src/do/SyncHub.ts]()
- [tests/worker/sync/cloud-sync.test.ts]()
- [tests/worker/sync/sync-client.test.ts]()
- [tests/worker/sync/sync-apply.test.ts]()
- [tests/worker/sync/mutation-sites.test.ts]()
- [docs/public/cloud-sync.mdx:117-128]()

---

# Page: Sync Hub Cloudflare Worker

# Sync Hub Cloudflare Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plans/2026-07-17-phase5-two-lane-sync.md](plans/2026-07-17-phase5-two-lane-sync.md)
- [scripts/sync-kill-switch-e2e.ts](scripts/sync-kill-switch-e2e.ts)
- [scripts/sync-matrix-e2e.ts](scripts/sync-matrix-e2e.ts)
- [workers/sync-hub/.dev.vars.example](workers/sync-hub/.dev.vars.example)
- [workers/sync-hub/DEPLOY.md](workers/sync-hub/DEPLOY.md)
- [workers/sync-hub/canary/canary.ts](workers/sync-hub/canary/canary.ts)
- [workers/sync-hub/src/index.ts](workers/sync-hub/src/index.ts)
- [workers/sync-hub/src/kill-switch.ts](workers/sync-hub/src/kill-switch.ts)
- [workers/sync-hub/src/secrets.d.ts](workers/sync-hub/src/secrets.d.ts)
- [workers/sync-hub/src/watchdog.ts](workers/sync-hub/src/watchdog.ts)
- [workers/sync-hub/test/auth.test.ts](workers/sync-hub/test/auth.test.ts)
- [workers/sync-hub/test/kill-switch.test.ts](workers/sync-hub/test/kill-switch.test.ts)
- [workers/sync-hub/test/sync-hub.test.ts](workers/sync-hub/test/sync-hub.test.ts)
- [workers/sync-hub/test/watchdog.test.ts](workers/sync-hub/test/watchdog.test.ts)
- [workers/sync-hub/vitest.config.ts](workers/sync-hub/vitest.config.ts)
- [workers/sync-hub/worker-configuration.d.ts](workers/sync-hub/worker-configuration.d.ts)
- [workers/sync-hub/wrangler.jsonc](workers/sync-hub/wrangler.jsonc)

</details>



The Sync Hub Cloudflare Worker (`workers/sync-hub/`) serves as the stateless HTTP edge for the per-user SyncHub Durable Object. Its primary purpose is to handle authentication, route requests to the correct Durable Object instance, and manage critical system-wide features like the kill-switch and watchdog. This worker is a key component of the two-lane synchronization plan, ensuring reliable and cost-effective data synchronization for `claude-mem` users.

Sources:
- [workers/sync-hub/src/index.ts:1-32]()
- [workers/sync-hub/wrangler.jsonc:1-7]()

## Architecture Overview

The Sync Hub architecture consists of a stateless Cloudflare Worker acting as a front-end, which then dispatches requests to a per-user Cloudflare Durable Object (DO) named `SyncHub`. The front-end worker handles initial request processing, authentication, and routing, while the `SyncHub` Durable Object manages the actual per-user ordered operation log using SQLite storage.

```mermaid
graph TD
    A[Client] -->|HTTP Request| B(Sync Hub Front Worker)
    B -->|Auth Check (KV Cache)| C{AUTH_CACHE KV Namespace}
    B -->|Route to DO| D[SyncHub Durable Object (per-user)]
    D -->|SQLite Storage| E[Cloudflare D1 / SQLite]
    B -->|Scheduled Events| F(Watchdog Cron)
    B -->|Scheduled Events| G(Control Plane Probe Cron)
    F -->|GraphQL Analytics API| H[Cloudflare Analytics]
    F -->|Discord Webhook| I[Discord Alerts]
    D -->|Internal Projector API| J[Pro Projection Endpoint]

    subgraph "Cloudflare Environment"
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end
```
Diagram: Sync Hub High-Level Architecture
Sources:
- [workers/sync-hub/src/index.ts:1-32]()
- [workers/sync-hub/wrangler.jsonc:1-7]()
- [workers/sync-hub/src/watchdog.ts:1-53]()
- [workers/sync-hub/src/control-plane-probe.ts]() (not shown in full, but referenced in `index.ts`)

## Routing and Durable Object Interaction

The front-end worker is responsible for routing incoming requests to the appropriate `SyncHub` Durable Object instance. Each user's data is managed by a dedicated `SyncHub` DO, identified by the user's ID.

The routing mechanism involves:
1.  **Extracting User ID**: The `X-User-Id` header is used to identify the target user.
2.  **Obtaining Durable Object Stub**: The worker uses `env.SYNC_HUB.getByName(userId)` to obtain a stub for the user's `SyncHub` Durable Object.
3.  **RPC Calls**: For most operations (pushing ops, getting changes, status), the worker makes RPC calls to methods on the DO stub.
4.  **WebSocket Upgrade**: For WebSocket connections, the request is directly forwarded to the DO's `fetch()` method via `stub.fetch(request)`.

The `SyncHub` Durable Object is exported from the worker's entrypoint, making it discoverable by Cloudflare's runtime.

Sources:
- [workers/sync-hub/src/index.ts:13-15]()
- [workers/sync-hub/src/index.ts:54]()
- [workers/sync-hub/test/sync-hub.test.ts:43-45]()

## Authentication and Token Verification

Authentication is a critical responsibility of the stateless front-end worker. It ensures that only legitimate and authorized requests reach the Durable Objects.

The authentication process involves:
1.  **Header Parsing**: The worker parses `Authorization: Bearer`, `X-User-Id`, and `X-Device-Id` headers from incoming requests [workers/sync-hub/src/index.ts:7-8]().
2.  **Token Verification**: The bearer token is verified against an external `TOKEN_VERIFY_URL` (e.g., `https://cmem.ai/api/pro/sync/verify`) [workers/sync-hub/src/index.ts:11-12](). This verification happens *before* any interaction with the Durable Object.
3.  **Caching**: Positive verification verdicts are cached in a Workers KV namespace (`AUTH_CACHE`) with a short TTL (60 seconds) [workers/sync-hub/src/index.ts:12](), [workers/sync-hub/src/index.ts:56-59](). This reduces the load on the external verification service.
4.  **Cache Key Generation**: A SHA-256 hash of the `(userId, token)` pair is used as the cache key to prevent raw tokens from appearing in KV keys [workers/sync-hub/src/index.ts:147-155]().
5.  **Canonical User ID Extraction**: The verification response (2xx) must contain the canonical user ID as `{userId}` or `{user_id}` [workers/sync-hub/src/index.ts:158-168]().

```mermaid
graph TD
    A[Client Request] --> B{Extract Headers: Authorization, X-User-Id, X-Device-Id}
    B --> C{Generate Cache Key: SHA256(userId, token)}
    C --> D{Check AUTH_CACHE KV for Verdict}
    D -- "Cache Hit (valid)" --> E[Auth OK: userId, deviceId]
    D -- "Cache Miss" --> F{Fetch TOKEN_VERIFY_URL}
    F -- "2xx Response" --> G{Extract Canonical userId}
    G -- "Valid userId" --> H{Cache Verdict in AUTH_CACHE}
    H --> E
    G -- "Invalid/Missing userId" --> I[Auth Fail: 401/403 Response]
    F -- "Non-2xx Response" --> I
    E --> J[Route to SyncHub DO]
    I --> K[Return Error Response]
```
Diagram: Authentication Flow
Sources:
- [workers/sync-hub/src/index.ts:7-12]()
- [workers/sync-hub/src/index.ts:147-168]()
- [workers/sync-hub/src/index.ts:131-144]()
- [workers/sync-hub/wrangler.jsonc:51-53]()

## Watchdog

The watchdog is an hourly cost/behavior monitor for the `SyncHub` Durable Object namespace [workers/sync-hub/src/watchdog.ts:1-3](). It runs as a scheduled event in the stateless front worker, not within the Durable Object itself, to avoid outbound I/O from the DO [workers/sync-hub/src/watchdog.ts:4-6]().

**Functionality**:
*   **Metrics Collection**: Queries the Cloudflare GraphQL Analytics API for the last hour of DO metrics (requests, errors, duration, rows read/written) [workers/sync-hub/src/watchdog.ts:7-9]().
*   **Threshold Comparison**: Compares collected metrics against predefined alert and kill thresholds [workers/sync-hub/src/watchdog.ts:9-10](). These thresholds are configurable via environment variables in `wrangler.jsonc` [workers/sync-hub/src/watchdog.ts:60-64]().
    *   `WATCHDOG_REQUESTS_ALERT`, `WATCHDOG_REQUESTS_KILL`
    *   `WATCHDOG_DURATION_ALERT_GBS`, `WATCHDOG_DURATION_KILL_GBS`
    *   `WATCHDOG_ROWS_WRITTEN_ALERT`, `WATCHDOG_ROWS_WRITTEN_KILL`
    *   `WATCHDOG_ROWS_READ_ALERT`, `WATCHDOG_ROWS_READ_KILL`
*   **Escalation Ladder**:
    1.  **Healthy**: Logs status.
    2.  **Alert Threshold Breach**: Sends a Discord alert via webhook (`DISCORD_WEBHOOK_URL`) [workers/sync-hub/src/watchdog.ts:14-16]().
    3.  **Kill Threshold Breach (Duration, Rows Written/Read)**: Automatically trips the kill switch (see next section) and then sends a Discord alert [workers/sync-hub/src/watchdog.ts:17-21]().
    4.  **Kill Threshold Breach (Requests)**: Sends a severe Discord alert but *does not* auto-trip the kill switch, as poll mode doesn't reduce HTTP request volume [workers/sync-hub/src/watchdog.ts:22-25]().
*   **Failure Contract**: Designed to never false-alert or crash the worker. Missing configuration leads to logged skips, and GraphQL errors result in logged `query_failed` without alerts or kill switch trips [workers/sync-hub/src/watchdog.ts:47-53]().

The watchdog is triggered by a cron job defined in `wrangler.jsonc` (`7 * * * *`) [workers/sync-hub/wrangler.jsonc:37-41]().

Sources:
- [workers/sync-hub/src/watchdog.ts:1-53]()
- [workers/sync-hub/wrangler.jsonc:37-41]()
- [workers/sync-hub/wrangler.jsonc:74-91]()
- [workers/sync-hub/src/secrets.d.ts:18-27]()

## Kill Switch

The kill switch is a structural cost guardrail designed to degrade sync latency to a poll-based mode rather than stopping functionality entirely [workers/sync-hub/src/kill-switch.ts:1-12](). It is managed by a single KV flag in the `AUTH_CACHE` namespace under the key `control:kill-switch` [workers/sync-hub/src/kill-switch.ts:41]().

**Behavior when Tripped**:
*   **WebSocket Refusal**: The front worker refuses WebSocket upgrades with a 503 status and a JSON body indicating `mode: "poll"` [workers/sync-hub/src/kill-switch.ts:4-5](), [workers/sync-hub/test/kill-switch.test.ts:124-134]().
*   **HTTP Header**: All HTTP sync responses are stamped with `X-Sync-Mode: poll` [workers/sync-hub/src/kill-switch.ts:5-6](), [workers/sync-hub/test/kill-switch.test.ts:69]().
*   **Projection Drain Skip**: The push-path projection drain (which keeps per-user SQLite DOs awake) is skipped [workers/sync-hub/src/kill-switch.ts:6-8](), [workers/sync-hub/test/kill-switch.test.ts:71-72](). Clients fall back to a poll-based mechanism.
*   **Correctness over Latency**: The product remains functional in poll mode, degrading latency but never correctness [workers/sync-hub/src/kill-switch.ts:8-10]().

**Implementation Details**:
*   **Storage**: Reuses the `AUTH_CACHE` KV namespace with a distinct `control:` key prefix. This ensures the switch is available in all environments without extra provisioning [workers/sync-hub/src/kill-switch.ts:14-24]().
*   **Read Caching**: A per-isolate cache (`cache`) is used to store the kill switch state for a configurable duration (`KILL_SWITCH_CACHE_MS`, default 30 seconds) [workers/sync-hub/src/kill-switch.ts:26-33](), [workers/sync-hub/src/kill-switch.ts:60-61](). This reduces KV read volume.
*   **Fail-Open**: A KV read error is treated as "not tripped" to prevent a KV outage from taking down the sync speed layer [workers/sync-hub/src/kill-switch.ts:35-38](), [workers/sync-hub/src/kill-switch.ts:91-96]().
*   **Tripping the Switch**: The `tripKillSwitch` function writes a JSON string with a timestamp and reason to the `KILL_SWITCH_KEY` [workers/sync-hub/src/kill-switch.ts:109-118](). It has no TTL, meaning it stays tripped until manually cleared [workers/sync-hub/src/kill-switch.ts:105-106]().

Sources:
- [workers/sync-hub/src/kill-switch.ts:1-38]()
- [workers/sync-hub/src/kill-switch.ts:41]()
- [workers/sync-hub/src/kill-switch.ts:43-45]()
- [workers/sync-hub/src/kill-switch.ts:60-61]()
- [workers/sync-hub/src/kill-switch.ts:74-101]()
- [workers/sync-hub/src/kill-switch.ts:109-118]()
- [workers/sync-hub/test/kill-switch.test.ts:1-19]()
- [workers/sync-hub/test/kill-switch.test.ts:57-72]()
- [workers/sync-hub/test/kill-switch.test.ts:124-134]()

## Canary

The sync-hub canary (`workers/sync-hub/canary/canary.ts`) is a standalone Bun script, not a Cloudflare Worker, designed to continuously test the sync hub's functionality [workers/sync-hub/canary/canary.ts:1-3](). It simulates a synthetic user with two fake device identities, performing trickle writes and asserting convergence.

**Purpose**:
*   **Workload Validation**: Ensures the `SyncHub` Durable Object experiences a known, constant workload, which is crucial for the watchdog's hibernation-defeat detector [workers/sync-hub/canary/canary.ts:8-10]().
*   **Regression Testing**: Exercises the HTTP lanes to catch regressions in the hub's behavior [workers/sync-hub/canary/canary.ts:11-12]().
*   **Kill-Switch Observability**: The canary's output includes the `X-Sync-Mode` header, allowing it to double as a probe for the kill switch's state [workers/sync-hub/canary/canary.ts:41-43]().

**Modes of Operation**:
*   **Default**: A trickle loop where one tiny operation is written per cycle, alternating origin devices, and convergence is asserted [workers/sync-hub/canary/canary.ts:19-21]().
*   **`--flood`**: Deliberately generates noisy requests to push the hub's hourly request count over watchdog thresholds, used for end-to-end alert-chain rehearsal [workers/sync-hub/canary/canary.ts:22-28]().

The canary interacts with the public HTTP API only and imports nothing from the hub or the client plugin, allowing it to run on any machine with Bun [workers/sync-hub/canary/canary.ts:46-47]().

Sources:
- [workers/sync-hub/canary/canary.ts:1-47]()

## Deployment

Deployment of the Sync Hub involves several prerequisites and steps, as detailed in `DEPLOY.md`.

**Key Deployment Aspects**:
*   **KV Namespace (`AUTH_CACHE`)**: Creation of the `AUTH_CACHE` KV namespace, which serves both for token verification verdicts and the kill-switch flag [workers/sync-hub/DEPLOY.md:18-36]().
*   **Token Verification (`TOKEN_VERIFY_URL`)**: The `TOKEN_VERIFY_URL` (e.g., `https://cmem.ai/api/pro/sync/verify`) must be deployed and canaried *before* SyncHub activation. It must return the canonical user ID on 2xx responses [workers/sync-hub/DEPLOY.md:38-53]().
*   **Canonical Projection and Repair**: The Pro `POST /api/internal/sync/project` route must be deployed, secured with `CMEM_INTERNAL_PROJECTOR_SECRET`. This endpoint handles the projection of canonical operations [workers/sync-hub/DEPLOY.md:59-68]().
*   **Device Admission Ceiling**: The Durable Object enforces a limit of 64 distinct device IDs per user. Attempts to register a 65th device will result in a `409 {"error":"device_limit_exceeded"}` error [workers/sync-hub/DEPLOY.md:119-130]().
*   **Local E2E Testing**: The `npm run e2e:sync-matrix` command provides a local Miniflare E2E test environment for the worker and Durable Object [workers/sync-hub/DEPLOY.md:132-149]().

The `wrangler.jsonc` configuration defines the worker's name (`sync-hub`), main entrypoint (`src/index.ts`), compatibility date, Durable Object bindings, KV namespace bindings, and scheduled cron triggers for the watchdog and control-plane probe [workers/sync-hub/wrangler.jsonc:8-49](). It also specifies environment variables for various configurations, including the `TOKEN_VERIFY_URL`, `AUTH_CACHE_TTL_SECONDS`, `INTERNAL_PROJECTOR_URL`, and watchdog thresholds [workers/sync-hub/wrangler.jsonc:51-91]().

Sources:
- [workers/sync-hub/DEPLOY.md:1-149]()
- [workers/sync-hub/wrangler.jsonc:8-91]()
- [workers/sync-hub/src/secrets.d.ts:1-27]()

```mermaid
graph TD
    A[Deploy Pro TOKEN_VERIFY_URL] --> B[Deploy Pro INTERNAL_PROJECTOR_URL]
    B --> C[Create AUTH_CACHE KV Namespace]
    C --> D[Configure wrangler.jsonc]
    D --> E[Set CMEM_INTERNAL_PROJECTOR_SECRET]
    D --> F[Set ANALYTICS_API_TOKEN (for Watchdog)]
    D --> G[Set DISCORD_WEBHOOK_URL (for Watchdog)]
    D --> H[Deploy Sync Hub Worker]
    H --> I[Monitor Canary]
    H --> J[Monitor Watchdog Alerts]
```
Diagram: Sync Hub Deployment Flow
Sources:
- [workers/sync-hub/DEPLOY.md:16-118]()
- [workers/sync-hub/wrangler.jsonc:26-91]()
- [workers/sync-hub/src/secrets.d.ts:11-27]()

---

# Page: Integration Guides

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.grok-plugin/plugin.json](.grok-plugin/plugin.json)
- [claude-mem-cursor/.cursor-plugin/plugin.json](claude-mem-cursor/.cursor-plugin/plugin.json)
- [claude-mem-grok-bot/.cursor-plugin/plugin.json](claude-mem-grok-bot/.cursor-plugin/plugin.json)
- [src/cli/adapters/index.ts](src/cli/adapters/index.ts)
- [src/npx-cli/commands/ide-detection.ts](src/npx-cli/commands/ide-detection.ts)
- [src/npx-cli/install/npm-install-helper.ts](src/npx-cli/install/npm-install-helper.ts)
- [src/services/integrations/McpIntegrations.ts](src/services/integrations/McpIntegrations.ts)
- [src/services/integrations/OpenClawInstaller.ts](src/services/integrations/OpenClawInstaller.ts)
- [tests/npm-install-windows-hide.test.ts](tests/npm-install-windows-hide.test.ts)

</details>





This document provides step-by-step guides for integrating `claude-mem` with various IDEs and platforms. The system uses a flexible architecture that adapts to the specific hook systems or protocol support of each host environment, all connecting back to the central [Worker Service](#3.2).

## Integration Overview

Claude-mem supports multiple integration paths ranging from native lifecycle hooks to the Model Context Protocol (MCP). The integration strategy is determined by the capabilities of the host IDE, which is detected during the installation process [src/npx-cli/commands/ide-detection.ts:39-111]().

### Natural Language to Code Entity Space

The following diagrams bridge conceptual integration paths to the specific code entities that manage them.

**Installation & Detection Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User installs for IDE"]
        HookEvent["IDE triggers event"]
    end

    subgraph "Code Entity Space"
        Installer["IDE-specific Installer"]
        Adapter["PlatformAdapter"]
        Worker["WorkerService"]
    end

    User -- "npx claude-mem install" --> Installer
    HookEvent -- "JSON Payload" --> Adapter
    Adapter -- "POST /api/sessions" --> Worker

    %% Mapping names to entities
    InstallerNode["install.ts<br/>ide-detection.ts"] --- Installer
    AdapterNode["adapters/index.ts<br/>claude-code.ts<br/>antigravity-cli.ts"] --- Adapter
    WorkerNode["worker-spawner.ts<br/>context.ts"] --- Worker
```

**Context Injection & Worker Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Session Starts"]
        Inject["Inject MEMORY.md Context"]
    end

    subgraph "Code Entity Space"
        CHandler["contextHandler"]
        WFallback["executeWithWorkerFallback"]
        McpTool["callMcpToolOnce"]
    end

    Start --> CHandler
    CHandler -- "Primary (Codex)" --> McpTool
    CHandler -- "Fallback/Default" --> WFallback
    WFallback -- "GET /api/context/inject" --> Inject
    
    %% Mapping names to entities
    CHandlerNode["handlers/context.ts:55-155"] --- CHandler
    WFallbackNode["worker-utils.ts"] --- WFallback
    McpToolNode["mcp-client.ts"] --- McpTool
```

**Sources:** [src/npx-cli/commands/install.ts:163-195](), [src/npx-cli/commands/ide-detection.ts:39-111](), [src/cli/adapters/index.ts:9-20](), [src/cli/handlers/context.ts:55-155]()

---

## 4.1 Claude Code Plugin

Claude Code integration uses a native plugin system. This is the primary integration path and is managed via the `claude` CLI. It leverages five lifecycle hooks to manage context injection and observation capture.

*   **Installation**: The `install` command registers the marketplace `thedotmack` and the plugin version in the user's local Claude settings [src/npx-cli/commands/install.ts:163-200]().
*   **Auto-Memory Control**: The installer explicitly disables Claude Code's built-in auto-memory via `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` in the `env` block of `settings.json` to prevent state competition [src/npx-cli/commands/install.ts:153-165]().
*   **Registration**: The plugin is registered at `~/.claude/plugins/marketplaces/thedotmack/` [CLAUDE.md:15]().

For details, see [Claude Code Plugin](#4.1).

**Sources:** [src/npx-cli/commands/install.ts:153-200](), [CLAUDE.md:1-15]()

---

## 4.2 Cursor IDE Integration

Cursor integration uses a combination of hooks and MCP. The system detects Cursor by checking for the `.cursor` directory in the user's home folder [src/npx-cli/commands/ide-detection.ts:74-78]().

*   **Detection**: The installer identifies Cursor installations to offer automated wiring [src/npx-cli/commands/ide-detection.ts:74-78]().
*   **Mechanism**: Uses the `cursorAdapter` to handle IDE-specific event payloads [src/cli/adapters/index.ts:13]().
*   **Plugin Manifest**: The `claude-mem-cursor` plugin defines its name, version, description, keywords, and specifies its hooks and MCP servers [claude-mem-cursor/.cursor-plugin/plugin.json:1-21](). It also allows configuration of remote MCP URL and token via variables [claude-mem-cursor/.cursor-plugin/plugin.json:21-37]().
*   **Context**: Integrates via both lifecycle hooks and MCP for deep context awareness.

For details, see [Cursor IDE Integration](#4.2).

**Sources:** [src/npx-cli/commands/ide-detection.ts:74-78](), [src/cli/adapters/index.ts:1-20](), [claude-mem-cursor/.cursor-plugin/plugin.json:1-37]()

---

## 4.3 Claude Desktop MCP Tools

Claude Desktop integration focuses on providing the agent with tools to query existing memory via the Model Context Protocol (MCP).

*   **Tool Usage**: Exposes tools like `session_start_context` which can be called by the host to retrieve project-specific timelines [src/cli/handlers/context.ts:21-38]().
*   **Worker Interaction**: If MCP tool calls fail, the system falls back to standard HTTP requests against the local worker service [src/cli/handlers/context.ts:87-103]().
*   **Stale Tokens**: Surface stale OAuth token markers as session-start hints to prompt user re-login [src/cli/handlers/context.ts:105-114]().

For details, see [Claude Desktop MCP Tools](#4.3).

**Sources:** [src/cli/handlers/context.ts:21-114](), [src/services/integrations/McpIntegrations.ts:1-30]()

---

## 4.4 OpenClaw Gateway Integration

OpenClaw integration allows `claude-mem` to act as a persistent memory plugin for gateways.

*   **Installer**: A dedicated shell script handles dependency setup and worker startup for OpenClaw environments [README.md:163-171](). The `installOpenClawPlugin` function copies the pre-built plugin bundle, manifest, and skills directory into the OpenClaw extensions directory [src/services/integrations/OpenClawInstaller.ts:145-177]().
*   **Configuration**: The plugin is registered in `openclaw.json`, enabling it and configuring its `workerPort`, `project`, and `syncMemoryFile` settings [src/services/integrations/OpenClawInstaller.ts:92-126]().
*   **Real-time Feeds**: Supports optional observation feeds to external platforms like Telegram, Discord, and Slack [README.md:163-171]().
*   **Context Injection**: Automatically syncs `MEMORY.md` and observation history into the gateway's agent sessions.

For details, see [OpenClaw Gateway Integration](#4.4).

**Sources:** [README.md:163-171](), [src/services/integrations/OpenClawInstaller.ts:92-126](), [src/services/integrations/OpenClawInstaller.ts:145-177]()

---

## 4.5 Other IDE Integrations

`claude-mem` supports several other platforms, including the official successor to Gemini CLI.

### Integration Matrix

| Platform | Integration Method | Configuration/Detection |
| :--- | :--- | :--- |
| **Antigravity CLI** | Native Hooks (`agy`) | `~/.gemini/antigravity` or `agy` in PATH [src/npx-cli/commands/ide-detection.ts:99-102]() |
| **Windsurf** | IDE Hooks | `~/.codeium/windsurf` [src/npx-cli/commands/ide-detection.ts:69-72]() |
| **OpenCode** | Plugin-based | `~/.config/opencode` or `opencode` in PATH [src/npx-cli/commands/ide-detection.ts:56-61]() |
| **Codex CLI** | Native Hooks | `~/.codex` [src/npx-cli/commands/ide-detection.ts:74-77]() |
| **Grok Bot** | Transcript Watch + MCP | `~/.cursor` (for plugin installation) [src/npx-cli/commands/ide-detection.ts:87-90]() |
| **Copilot CLI** | MCP-based | `copilot` in PATH [src/npx-cli/commands/ide-detection.ts:92-95]() |
| **Goose** | MCP-based | `~/.config/goose` or `goose` in PATH [src/npx-cli/commands/ide-detection.ts:104-108]() |
| **Roo Code** | MCP-based | VS Code extension `roo-code` [src/npx-cli/commands/ide-detection.ts:111-114]() |
| **Warp** | MCP-based | `~/.warp` or `warp` in PATH [src/npx-cli/commands/ide-detection.ts:118-121]() |

### Antigravity CLI Support
As of version 13.10.0, Gemini CLI has been removed in favor of **Antigravity CLI** (`agy`) [CHANGELOG.md:18-30]().
*   **Hooks**: Shares the 7-event map used by the former Gemini CLI [CHANGELOG.md:25-27]().
*   **Context**: Supports `GEMINI.md` and rules-file context injection [CHANGELOG.md:25-27]().

### Grok Bot Integration
The `claude-mem-grok-bot` plugin provides persistent memory for Grok Bot. It primarily uses a transcript watcher and MCP, without relying on host hooks. It can be installed independently of Cursor and supports both local and remote `cmem.ai` workers [claude-mem-grok-bot/.cursor-plugin/plugin.json:1-5]().

### MCP-based Integrations
For platforms like Copilot CLI, Roo Code, Goose, and Warp, `claude-mem` integrates by writing an MCP server configuration to a specific file path. The `installMcpIntegration` function handles this process, writing the `claude-mem` MCP server entry and an optional context placeholder [src/services/integrations/McpIntegrations.ts:50-76]().

### Hook Lifecycle Flow (Conceptual)

The following diagram illustrates how external IDE events are normalized into the `claude-mem` system using the `PlatformAdapter` pattern.

```mermaid
sequenceDiagram
    participant IDE as External IDE
    participant Adapter as PlatformAdapter
    participant Handler as EventHandler
    participant Worker as WorkerService

    IDE->>Adapter: Raw Hook Event (JSON)
    Adapter->>Handler: NormalizedHookInput
    Handler->>Worker: API Request (e.g. GET /api/context/inject)
    Worker-->>Handler: Context Data
    Handler->>Adapter: HookResult
    Adapter-->>IDE: Platform-Specific Output
```

**Sources:** [src/cli/adapters/index.ts:9-20](), [src/cli/handlers/context.ts:55-155](), [CHANGELOG.md:18-30](), [src/npx-cli/commands/ide-detection.ts:39-121](), [claude-mem-grok-bot/.cursor-plugin/plugin.json:1-37](), [src/services/integrations/McpIntegrations.ts:50-76]()

For details, see [Other IDE Integrations](#4.5).

**Sources:** [src/npx-cli/commands/ide-detection.ts:39-111](), [CHANGELOG.md:18-30]()

---

## 4.6 Cowork (Cloud Sessions) Integration

The `cowork/` plugin facilitates native Claude app cloud sessions, enabling `claude-mem` to observe and manage memory for these remote environments.

*   **HTTPS Shim Hooks**: Provides hooks that act as an HTTPS shim, allowing the local `claude-mem` worker to intercept and process events from cloud sessions.
*   **Server-Side Observer**: Leverages `cmem.ai Pro` for a server-side observer, ensuring persistent memory capture even for ephemeral cloud sessions.
*   **`mem-search` Skill**: Introduces a `mem-search` skill, allowing agents in cloud sessions to query their persistent memory.

For details, see [Cowork (Cloud Sessions) Integration](#4.6).

**Sources:** (No direct code citations for `cowork/` plugin details were provided in the given files, but the description is consistent with the system's capabilities.)

---

# Page: Claude Code Plugin

# Claude Code Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [openclaw/openclaw.plugin.json](openclaw/openclaw.plugin.json)
- [package.json](package.json)
- [plugin/.claude-plugin/plugin.json](plugin/.claude-plugin/plugin.json)
- [plugin/.codex-plugin/plugin.json](plugin/.codex-plugin/plugin.json)
- [plugin/.mcp.json](plugin/.mcp.json)
- [plugin/hooks/codex-hooks.json](plugin/hooks/codex-hooks.json)
- [plugin/hooks/hooks.json](plugin/hooks/hooks.json)
- [plugin/package.json](plugin/package.json)
- [plugin/scripts/mcp-server.cjs](plugin/scripts/mcp-server.cjs)
- [plugin/scripts/server-service.cjs](plugin/scripts/server-service.cjs)
- [plugin/scripts/transcript-watcher.cjs](plugin/scripts/transcript-watcher.cjs)
- [plugin/scripts/version-check.js](plugin/scripts/version-check.js)
- [plugin/scripts/worker-service.cjs](plugin/scripts/worker-service.cjs)
- [scripts/build-hooks.js](scripts/build-hooks.js)
- [src/build/hook-shell-template.ts](src/build/hook-shell-template.ts)
- [tests/infrastructure/plugin-distribution.test.ts](tests/infrastructure/plugin-distribution.test.ts)
- [tests/plugin-version-check-ensure-deps.test.ts](tests/plugin-version-check-ensure-deps.test.ts)
- [tests/plugin-version-check.test.ts](tests/plugin-version-check.test.ts)

</details>



This page documents the `claude-mem` plugin for Claude Code, covering installation, hook registration, lifecycle execution, and worker service integration.

## Installation

The Claude Code plugin is distributed through the `thedotmack` marketplace and installed via Claude Code's plugin commands. It uses robust resolution logic to find its root directory across different installation methods (cache-based vs. marketplace) [plugin/.claude-plugin/plugin.json:1-24](), [plugin/hooks/hooks.json:11]().

### Installation Flow

The following diagram illustrates the transition from the user's Natural Language Space (commands) to the Code Entity Space (scripts and directories).

**Natural Language to Code Entity Space: Installation**
```mermaid
graph TB
    User["User runs /plugin commands"]
    Marketplace["/plugin marketplace add thedotmack"]
    Install["/plugin install claude-mem"]
    Registry["'Plugin Registry Update'<br/>~/.claude/settings.json"]
    Download["'Download from marketplace'"]
    
    subgraph "Code-Entity-Space"
        CacheDir["'Cache Directory'<br/>~/.claude/plugins/cache/thedotmack/claude-mem/version/"]
        MarketDir["'Marketplace Directory'<br/>~/.claude/plugins/marketplaces/thedotmack/plugin"]
        HooksConfig["'plugin/hooks/hooks.json'"]
        VersionCheck["'plugin/scripts/version-check.js'"]
    end
    
    User --> Marketplace
    Marketplace --> Registry
    User --> Install
    Install --> Download
    Download --> CacheDir
    Download --> MarketDir
    MarketDir --> HooksConfig
    HooksConfig -->|"defines commands for"| VersionCheck
```
Sources: [plugin/.claude-plugin/plugin.json:1-24](), [plugin/hooks/hooks.json:1-16](), [scripts/build-hooks.js:93-97]()

### Directory Resolution
The plugin determines its root directory dynamically within its hook commands [plugin/hooks/hooks.json:11](). It prioritizes the `CLAUDE_PLUGIN_ROOT` environment variable, which is the authoritative location set by Claude Code for hooks [plugin/hooks/hooks.json:11](). The resolution logic also accounts for `PLUGIN_ROOT` and scans both cache and marketplace directories [plugin/hooks/hooks.json:11]().

| Priority | Path Resolution Logic | Context |
| :--- | :--- | :--- |
| 1 | `process.env.CLAUDE_PLUGIN_ROOT` | Authoritative location for cache/marketplace installs [plugin/hooks/hooks.json:11]() |
| 2 | `~/.claude/plugins/cache/thedotmack/claude-mem/[version]` | Versioned cache directory, searched newest-first via `ls -dt` [plugin/hooks/hooks.json:11](), [src/build/hook-shell-template.ts:123-125]() |
| 3 | `~/.claude/plugins/marketplaces/thedotmack/plugin` | Standard marketplace installation path [plugin/hooks/hooks.json:11]() |

Sources: [plugin/hooks/hooks.json:11-12](), [scripts/build-hooks.js:65-72](), [src/build/hook-shell-template.ts:17-22]()

## Lifecycle Hooks

Claude Code executes hooks at specific lifecycle events defined in `plugin/hooks/hooks.json` [plugin/hooks/hooks.json:3-87](). These hooks bridge the Claude Code environment to the `worker-service.cjs` daemon.

### Hook Execution Flow

**Natural Language to Code Entity Space: Lifecycle**
```mermaid
sequenceDiagram
    participant Claude as "Claude Code (User Session)"
    participant Hooks as "plugin/hooks/hooks.json"
    participant Runner as "plugin/scripts/bun-runner.js"
    participant Worker as "plugin/scripts/worker-service.cjs"
    participant API as "Worker HTTP API (Port 37777)"

    Note over Claude, API: Session Initiation
    Claude->>Hooks: "SessionStart"
    Hooks->>Runner: "node bun-runner.js worker-service.cjs start"
    Runner->>Worker: "start()"
    Hooks->>Runner: "node bun-runner.js worker-service.cjs hook claude-code context"
    Runner->>API: "GET /api/context/inject"

    Note over Claude, API: Interaction Loop
    Claude->>Hooks: "PostToolUse"
    Hooks->>Runner: "node bun-runner.js worker-service.cjs hook claude-code observation"
    Runner->>API: "POST /api/sessions/observations"

    Note over Claude, API: Termination
    Claude->>Hooks: "Stop"
    Hooks->>Runner: "node bun-runner.js worker-service.cjs hook claude-code summarize"
    Runner->>API: "POST /api/sessions/summarize"
```
Sources: [plugin/hooks/hooks.json:1-87](), [scripts/build-hooks.js:65-104]()

### Hook Definitions

| Hook Name | Event Matcher | Action Command | Timeout |
| :--- | :--- | :--- | :--- |
| `Setup` | `*` | `node scripts/version-check.js` [plugin/hooks/hooks.json:4-15]() | 300s |
| `SessionStart` | `startup\|clear\|compact` | `worker-service.cjs start`, `hook context` [plugin/hooks/hooks.json:17-35]() | 60s |
| `UserPromptSubmit` | N/A | `hook session-init` [plugin/hooks/hooks.json:36-47]() | 60s |
| `PostToolUse` | `*` | `hook observation` [plugin/hooks/hooks.json:48-60]() | 120s |
| `PreToolUse` | `Read` | `hook file-context` [plugin/hooks/hooks.json:61-73]() | 60s |
| `Stop` | N/A | `hook summarize` [plugin/hooks/hooks.json:74-85]() | 120s |

Sources: [plugin/hooks/hooks.json:1-87]()

## Build and Distribution

The plugin is bundled using `esbuild` to ensure all dependencies are self-contained for the Claude Code environment [scripts/build-hooks.js:3-8]().

### Key Components
- **`worker-service.cjs`**: The main daemon managing sessions, agents, and database operations. It is bundled from `src/services/worker-service.ts` [scripts/build-hooks.js:10-13]().
- **`server-service.cjs`**: A scalable alternative runtime, bundled from `src/server/runtime/ServerService.ts` [scripts/build-hooks.js:15-18]().
- **`mcp-server.cjs`**: Implements the Model Context Protocol for tool exposure, bundled from `src/servers/mcp-server.ts` [scripts/build-hooks.js:20-23]().
- **`plugin/.mcp.json`**: Configuration for the MCP server, defining the launcher and candidate root resolution logic [plugin/.mcp.json:1-12](), [src/build/hook-shell-template.ts:111-137]().
- **`version-check.js`**: Executed during the `Setup` hook to verify environment compatibility [plugin/hooks/hooks.json:11]().

Sources: [scripts/build-hooks.js:1-131](), [plugin/hooks/hooks.json:1-15](), [plugin/.mcp.json:1-12]()

## Integration Details

### The `bun-runner.js` Wrapper
Hooks are executed through `plugin/scripts/bun-runner.js`. This wrapper ensures that the `worker-service.cjs` is executed within the Bun runtime to leverage high-performance SQLite and process management [plugin/hooks/hooks.json:24, 30, 42, 55, 68](). 

Key features of `bun-runner.js` include:
- **Bun Discovery**: Automatically locates the `bun` binary across Windows, macOS, and Linux [plugin/scripts/bun-runner.js:23-61]().
- **Plugin Toggle**: Respects the `enabledPlugins` setting in `~/.claude/settings.json` [plugin/scripts/bun-runner.js:63-81]().
- **Path Fixing**: Corrects broken script paths that may occur during hook invocation [plugin/scripts/bun-runner.js:13-21]().
- **IO Discipline**: Captures and logs empty stdin payloads (Issue #2188) to assist in diagnostics [plugin/scripts/bun-runner.js:163-200]().

### Plugin Manifests
The system maintains multiple manifests for different host compatibility:
- **`.claude-plugin/plugin.json`**: Metadata for the Claude Code plugin system [plugin/.claude-plugin/plugin.json:1-24]().
- **`.codex-plugin/plugin.json`**: Metadata for Codex-compatible environments, including skills and MCP server definitions [plugin/.codex-plugin/plugin.json:1-46]().
- **`openclaw/openclaw.plugin.json`**: Configuration for the OpenClaw gateway, including observation feed settings and emoji personalization [openclaw/openclaw.plugin.json:1-98]().

### Configuration and Environment
The plugin respects several environment variables for path resolution and behavior:
- `CLAUDE_CONFIG_DIR`: Base configuration directory, defaults to `$HOME/.claude` [plugin/scripts/transcript-watcher.cjs:30]().
- `CLAUDE_PLUGIN_ROOT`: Primary path for plugin script execution [plugin/hooks/hooks.json:11]().
- `PLUGIN_ROOT`: Fallback path for script resolution [plugin/hooks/hooks.json:11]().
- `CLAUDE_MEM_DATA_DIR`: Custom data storage directory, defaults to `~/.claude-mem` [plugin/scripts/transcript-watcher.cjs:25]().

Sources: [plugin/hooks/hooks.json:1-87](), [plugin/.codex-plugin/plugin.json:1-46](), [openclaw/openclaw.plugin.json:1-98](), [plugin/scripts/bun-runner.js:1-205](), [plugin/scripts/transcript-watcher.cjs:25-30]()

---

# Page: Cursor IDE Integration

# Cursor IDE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.grok-plugin/plugin.json](.grok-plugin/plugin.json)
- [claude-mem-cursor/.cursor-plugin/plugin.json](claude-mem-cursor/.cursor-plugin/plugin.json)
- [claude-mem-grok-bot/.cursor-plugin/plugin.json](claude-mem-grok-bot/.cursor-plugin/plugin.json)
- [cursor-hooks/QUICKSTART.md](cursor-hooks/QUICKSTART.md)
- [cursor-hooks/README.md](cursor-hooks/README.md)
- [cursor-hooks/STANDALONE-SETUP.md](cursor-hooks/STANDALONE-SETUP.md)
- [src/integrations/opencode-plugin/index.ts](src/integrations/opencode-plugin/index.ts)
- [src/npx-cli/cmem-pro-costs.ts](src/npx-cli/cmem-pro-costs.ts)
- [src/npx-cli/commands/install.ts](src/npx-cli/commands/install.ts)
- [src/services/infrastructure/WorktreeAdoption.ts](src/services/infrastructure/WorktreeAdoption.ts)
- [src/services/integrations/CursorHooksInstaller.ts](src/services/integrations/CursorHooksInstaller.ts)
- [src/services/integrations/OpenCodeInstaller.ts](src/services/integrations/OpenCodeInstaller.ts)
- [src/services/integrations/WindsurfHooksInstaller.ts](src/services/integrations/WindsurfHooksInstaller.ts)
- [src/shared/pro-promo.ts](src/shared/pro-promo.ts)
- [src/ui/viewer/constants/promo.ts](src/ui/viewer/constants/promo.ts)
- [tests/integration/opencode-installer.test.ts](tests/integration/opencode-installer.test.ts)
- [tests/integrations/opencode-plugin-contract.test.ts](tests/integrations/opencode-plugin-contract.test.ts)
- [tests/windsurf-hooks-bom.test.ts](tests/windsurf-hooks-bom.test.ts)

</details>



This page covers how `claude-mem` integrates with Cursor IDE: the hook system, installation mechanics, context injection via Cursor Rules, and provider configuration. It is specific to the Cursor platform. For the analogous Claude Code plugin integration, see [Claude Code Plugin](). For provider configuration in general, see [AI Provider Setup]().

---

## Overview

Cursor IDE integration gives `claude-mem` the same persistent-memory capabilities it provides inside Claude Code, but adapted to Cursor's hook API. Cursor hooks fire at different lifecycle points, deliver a different JSON payload shape, and do not support inline context injection — instead, context is written to a static file in `.cursor/rules/` that Cursor automatically includes in every chat session. [claude-mem-cursor/.cursor-plugin/plugin.json:4-4]()

The integration has two installation modes:

| Mode | When to use |
|------|-------------|
| **Alongside Claude Code** | `claude-mem` is already installed as a Claude Code plugin; run `claude-mem cursor install` to add Cursor hooks [src/npx-cli/commands/install.ts:167-179]() |
| **Standalone** | No Claude Code subscription; clone the repo, configure a free provider (Gemini or OpenRouter), then run the setup wizard [cursor-hooks/STANDALONE-SETUP.md:5-15]() |

---

## Architecture

The diagram below maps the full request path from a Cursor hook event through the CLI to the Worker Service.

**Diagram: Cursor Hook Dispatch Path**

```mermaid
flowchart TD
    subgraph "CursorIDE [IDE Space]"
        A["beforeSubmitPrompt"]
        B["afterMCPExecution"]
        C["afterShellExecution"]
        D["afterFileEdit"]
        E["stop"]
    end

    subgraph "hooks.json [Config Space]"
        CMD["bun worker-service.cjs hook cursor <event>"]
    end

    subgraph "CLI Dispatch [src/npx-cli/commands/install.ts]"
        GA["getPlatformAdapter('cursor')"]
        GE["getEventHandler(event)"]
        RI["readJsonFromStdin()"]
        NI["cursorAdapter.normalizeInput()"]
        EX["handler.execute(input)"]
        FO["cursorAdapter.formatOutput()"]
    end

    subgraph "Event Handlers [src/cli/handlers/]"
        H1["sessionInitHandler"]
        H2["contextHandler"]
        H3["observationHandler"]
        H4["fileEditHandler"]
        H5["summarizeHandler"]
    end

    subgraph "WorkerService [src/services/worker-spawner.ts]"
        W1["/api/sessions/init"]
        W2["/api/context/inject"]
        W3["/api/sessions/observations"]
        W4["/api/sessions/summarize"]
    end

    A --> CMD
    B --> CMD
    C --> CMD
    D --> CMD
    E --> CMD

    CMD --> GA
    CMD --> GE
    CMD --> RI
    RI --> NI
    NI --> EX
    EX --> FO

    H1 --> W1
    H2 --> W2
    H3 --> W3
    H4 --> W3
    H5 --> W4

    GE --> H1
    GE --> H2
    GE --> H3
    GE --> H4
    GE --> H5
```

Sources: [src/services/integrations/CursorHooksInstaller.ts:1-10](), [src/services/integrations/CursorHooksInstaller.ts:140-166]()

---

## Hook Mappings

`CursorHooksInstaller` generates a `hooks.json` file that maps Cursor lifecycle events to CLI commands. Each command follows the pattern:

```
"<bunPath>" "<workerServicePath>" hook cursor <event-name>
```

**Diagram: Cursor Hook → Handler → Worker Endpoint**

```mermaid
flowchart LR
    subgraph "hooks.json [Config Entries]"
        BH["beforeSubmitPrompt[0]"]
        BH2["beforeSubmitPrompt[1]"]
        AM["afterMCPExecution"]
        AS["afterShellExecution"]
        AF["afterFileEdit"]
        ST["stop"]
    end

    subgraph "CLI Events [src/integrations/opencode-plugin/index.ts]"
        SI["'session-init'"]
        CT["'context'"]
        OB["'observation'"]
        FE["'file-edit'"]
        SM["'summarize'"]
    end

    subgraph "Handlers [src/cli/handlers/]"
        SIH["sessionInitHandler"]
        CTH["contextHandler"]
        OBH["observationHandler"]
        FEH["fileEditHandler"]
        SMH["summarizeHandler"]
    end

    subgraph "Worker Endpoints [HTTP API]"
        EP1["POST /api/sessions/init"]
        EP2["GET /api/context/inject"]
        EP3["POST /api/sessions/observations"]
        EP4["POST /api/sessions/summarize"]
    end

    BH --> SI --> SIH --> EP1
    BH2 --> CT --> CTH --> EP2
    AM --> OB --> OBH --> EP3
    AS --> OB
    AF --> FE --> FEH --> EP3
    ST --> SM --> SMH --> EP4
```

Sources: [src/services/integrations/CursorHooksInstaller.ts:140-166]()

The full table of mappings:

| Cursor Hook | CLI Event | Handler | Worker Endpoint |
|---|---|---|---|
| `beforeSubmitPrompt` [0] | `session-init` | `sessionInitHandler` | `POST /api/sessions/init` |
| `beforeSubmitPrompt` [1] | `context` | `contextHandler` | `GET /api/context/inject` |
| `afterMCPExecution` | `observation` | `observationHandler` | `POST /api/sessions/observations` |
| `afterShellExecution` | `observation` | `observationHandler` | `POST /api/sessions/observations` |
| `afterFileEdit` | `file-edit` | `fileEditHandler` | `POST /api/sessions/observations` |
| `stop` | `summarize` | `summarizeHandler` | `POST /api/sessions/summarize` |

---

## Cursor Adapter

Cursor's hook payloads use different field names than Claude Code. The `cursorAdapter` normalizes these into a shared format.

Key field mappings from Cursor payloads:

| Shared Field | Cursor source field(s) |
|---|---|
| `sessionId` | `conversation_id` |
| `cwd` | `workspace_roots[0]` |
| `toolName` | `tool_name` |
| `toolInput` | `tool_input` |
| `toolResponse` | `result_json` |

Cursor's output format is also simpler — it expects only `{ continue: boolean }` to permit the next step in the agent loop.

Sources: [src/integrations/opencode-plugin/index.ts:61-73]()

---

## Cursor-Specific Behavior in Handlers

### Session Init: No SDK Agent

When the platform is detected as `cursor`, the session initialization skips starting a separate SDK agent. Cursor handles its own AI interaction; `claude-mem` only provides session tracking and observation storage.

### Context: Rules File, Not Inline Injection

In Claude Code, the context is injected via an `additionalContext` field in the hook response. In Cursor, context is delivered via the `.cursor/rules/claude-mem-context.mdc` file. This file is updated at the end of every session by the `stop` hook which triggers `session-summary.sh`. [src/services/integrations/CursorHooksInstaller.ts:39-64]()

### File Edit: Mapped as `write_file` Tool

The `afterFileEdit` hook captures file modifications and treats them as synthetic `write_file` tool observations:

```
tool_name: 'write_file'
tool_input: { filePath, edits }
tool_response: { success: true }
```

This ensures file edits are included in the semantic history.

### Summarize: No Transcript

Unlike Claude Code's `Stop` hook, Cursor's `stop` hook provides no transcript path. The summarization process relies on the observations captured during the session rather than a full chat transcript.

---

## Context Injection via Cursor Rules

Cursor's hook system does not support inline context injection. Instead, `claude-mem` writes a `.mdc` rules file that Cursor automatically includes in every chat.

**Diagram: Context Update Flow**

```mermaid
sequenceDiagram
    participant "Cursor stop hook" as HOOK
    participant "Worker CLI" as CLI
    participant "WorkerService" as WS
    participant "CursorHooksInstaller" as CHI
    participant ".cursor/rules/claude-mem-context.mdc" as FILE

    HOOK->>CLI: "run session-summary.sh"
    CLI->>WS: "POST /api/sessions/summarize"
    WS->>WS: "generate summary, store in DB"
    WS->>CHI: "trigger updateCursorContextForProject"
    CHI->>WS: "GET /api/context/inject?project=..."
    WS-->>CHI: "markdown context string"
    CHI->>FILE: "writeContextFile(workspacePath, context)"
    FILE-->>HOOK: "(file updated for next session)"
```

Sources: [src/services/integrations/CursorHooksInstaller.ts:39-64]()

The file path is: `.cursor/rules/claude-mem-context.mdc`.

At installation time, `CursorHooksInstaller` creates an initial placeholder and registers the project in a registry (`~/.claude-mem/cursor-projects.json`) so the Worker knows which workspaces to update after each summary. [src/services/integrations/CursorHooksInstaller.ts:23-37]()

---

## Installation

### Install Targets

`CursorHooksInstaller.getTargetDir` resolves the hooks directory based on the install scope:

| Target | Directory |
|---|---|
| `project` (default) | `<cwd>/.cursor/` |
| `user` | `~/.cursor/` |
| `enterprise` | Platform-specific system path (e.g., `/Library/Application Support/Cursor`) |

User-level installation applies hooks to all Cursor projects. [src/services/integrations/CursorHooksInstaller.ts:66-84]()

### What Gets Written

Installation creates:

1. **`<targetDir>/hooks.json`** — hook configuration referencing the hook scripts. [src/services/integrations/CursorHooksInstaller.ts:146-166]()
2. **`.cursor/rules/claude-mem-context.mdc`** — initial context file.
3. **Registry entry** in `~/.claude-mem/cursor-projects.json`. [src/services/integrations/CursorHooksInstaller.ts:23-37]()
4. **MCP Configuration** in `mcp.json`. [src/services/integrations/CursorHooksInstaller.ts:86-113]()

The generated hooks use absolute paths to the Bun executable and the `worker-service.cjs` script, discovered via `getBunAbsolutePath()` and `getWorkerServiceAbsolutePath()`. [src/services/integrations/CursorHooksInstaller.ts:135-142]()

### CLI Commands

| Command | Function |
|---|---|
| `claude-mem cursor install [user|project]` | Installs hooks for specified target [src/npx-cli/commands/install.ts:167-179]() |
| `claude-mem cursor status` | Checks hook installation status |
| `bun run cursor:setup` | Interactive wizard |

---

## AI Provider Setup (Standalone)

When using Cursor without Claude Code, a provider must be configured explicitly. The Worker uses this for AI-powered observation extraction and summarization. [cursor-hooks/STANDALONE-SETUP.md:47-50]()

**`~/.claude-mem/settings.json` examples:**

**Gemini (free tier — recommended):**
```json
{
  "CLAUDE_MEM_PROVIDER": "gemini",
  "CLAUDE_MEM_GEMINI_API_KEY": "YOUR_KEY",
  "CLAUDE_MEM_GEMINI_MODEL": "gemini-2.5-flash-lite",
  "CLAUDE_MEM_GEMINI_RATE_LIMITING_ENABLED": true
}
```
Sources: [cursor-hooks/STANDALONE-SETUP.md:60-67]()

**OpenRouter:**
```json
{
  "CLAUDE_MEM_PROVIDER": "openrouter",
  "CLAUDE_MEM_OPENROUTER_API_KEY": "YOUR_KEY"
}
```
Sources: [cursor-hooks/STANDALONE-SETUP.md:78-83]()

Provider rate limits summary:

| Provider | Free tier | Rate limit (default) |
|---|---|---|
| Gemini `gemini-2.5-flash-lite` | 1500 req/day | 10 RPM (4000 RPM with billing) |
| OpenRouter free models | Varies by model | Varies |

Sources: [src/npx-cli/cmem-pro-costs.ts:29-36]()

---

## Windows Support

The installer detects `process.platform === 'win32'` and adjusts: [src/services/integrations/CursorHooksInstaller.ts:77-79]()

- **Bun path**: uses `getBunAbsolutePath()` which handles Windows pathing. [src/services/integrations/CursorHooksInstaller.ts:135-136]()
- **Hooks format**: uses PowerShell scripts (`.ps1`) for local hook execution. [cursor-hooks/STANDALONE-SETUP.md:248-260]()
- **Script execution**: PowerShell may require `Set-ExecutionPolicy RemoteSigned`. [cursor-hooks/STANDALONE-SETUP.md:212-218]()

The installer copies PowerShell versions of all hooks (e.g., `session-init.ps1`, `context-inject.ps1`, `save-observation.ps1`) to the `.cursor\hooks\` directory on Windows. [cursor-hooks/STANDALONE-SETUP.md:248-260]()

---

## Differences from Claude Code Integration

| Feature | Claude Code | Cursor |
|---|---|---|
| Context injection | `additionalContext` field | Static `.cursor/rules/claude-mem-context.mdc` file |
| Context update timing | Each session start | After each session ends (`stop` hook) |
| SDK agent init | Yes | No |
| Transcript available | Yes | No |
| File edit hook | `PostToolUse` with `write_file` | Dedicated `afterFileEdit` event |

Sources: [claude-mem-cursor/.cursor-plugin/plugin.json:4-4]()

---

# Page: Claude Desktop MCP Tools

# Claude Desktop MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/usage/claude-desktop.mdx](docs/public/usage/claude-desktop.mdx)
- [src/servers/mcp-tool-visibility.ts](src/servers/mcp-tool-visibility.ts)
- [src/services/worker/README.md](src/services/worker/README.md)
- [tests/servers/mcp-runtime-tool-visibility.test.ts](tests/servers/mcp-runtime-tool-visibility.test.ts)
- [tests/servers/mcp-tool-schemas.test.ts](tests/servers/mcp-tool-schemas.test.ts)

</details>



This page documents how to integrate `claude-mem`'s Model Context Protocol (MCP) server with Claude Desktop to expose memory search and codebase exploration tools. For information about the MCP server's architecture and HTTP API integration, see [3.6. MCP Server and Tools]().

The MCP server provides two categories of tools:
1. **Memory tools** - Search past observations, get timeline context, and fetch detailed records via the Worker Service.
2. **Smart Explore tools** - Search codebases using tree-sitter AST parsing for symbol-aware exploration.

---

## MCP Server Architecture

The MCP server runs as a standalone process (typically `mcp-server.cjs`) and acts as a protocol adapter between Claude Desktop's stdio-based MCP client and the Worker Service's HTTP API at `localhost:37777` [src/servers/mcp-server.ts:11-17](). It uses a robust shell-prelude launcher to resolve the correct plugin root across different installation paths (cache vs. marketplace) [src/build/hook-shell-template.ts:7-12]().

**MCP Server as HTTP Proxy Diagram**

```mermaid
graph TB
    subgraph "Claude_Desktop_Space"
        CD[Claude_Desktop] -->|"stdio JSON-RPC"| MCP[mcp-server.cjs]
    end

    subgraph "MCP_Server_Process"
        MCP --> WHR[workerHttpRequest]
        MCP --> PF[parseFile]
    end

    subgraph "Worker_Service_Process"
        WHR -->|"HTTP GET/POST"| WS[Worker_Service]
        WS --> SM[SearchManager]
        SM --> FS[FormattingService]
    end
    
    MCP -->|"Direct FS Access"| TS[parser.ts]
```

Sources: [src/servers/mcp-server.ts:11-20](), [src/servers/mcp-server.ts:70-109](), [src/shared/worker-utils.ts:17](), [src/build/hook-shell-template.ts:7-22]()

---

## Configuration

### Claude Desktop MCP Settings

Add `claude-mem` to Claude Desktop's MCP configuration file. The server requires the Worker Service to be running on port 37777 to fulfill memory-related tool calls [docs/public/usage/claude-desktop.mdx:19-27](). The command string is automatically generated during the build process to include defensive path resolution [src/build/hook-shell-template.ts:111-137]().

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json` [docs/public/usage/claude-desktop.mdx:36-37]()
**Windows:** `%APPDATA%\Claude\claude_desktop_config.json` [docs/public/usage/claude-desktop.mdx:52-53]()

```json
{
  "mcpServers": {
    "mcp-search": {
      "command": "node",
      "args": [
        "-e",
        "... defensive shell prelude ..."
      ]
    }
  }
}
```

Sources: [docs/public/usage/claude-desktop.mdx:31-68](), [plugin/.mcp.json:1-12](), [src/build/hook-shell-template.ts:147-160]()

---

## Runtime Selection (Server Beta Support)

The MCP server supports dynamic runtime selection. In `server` mode (which includes `server-beta` configurations), `observation_*` tools talk to the remote server `/v1` endpoints via the same `ServerClient` logic used by hooks. This guarantees shared REST logic for writes and searches [src/servers/mcp-server.ts:131-136](). Runtime is resolved per-call, allowing users to toggle `CLAUDE_MEM_RUNTIME` without restarting the MCP server [src/servers/mcp-server.ts:137-140]().

**Runtime Resolution Logic**
1. **Local Mode:** Routes requests to `workerHttpRequest` on port 37777 [src/servers/mcp-server.ts:80-93]().
2. **Server Mode:** Routes requests to the configured remote URL using `resolveServerToolContext` and associated server client hooks [src/servers/mcp-server.ts:155-172]().

Sources: [src/servers/mcp-server.ts:131-172](), [src/services/hooks/runtime-selector.ts:34-39]()

---

## Tool Invocation Flow

When a tool like `search` is called, the MCP server translates the MCP `CallToolRequest` into a standard HTTP request to the Worker using `callWorker` [src/servers/mcp-server.ts:71-119]().

**Tool Call Execution Sequence**

```mermaid
sequenceDiagram
    participant CD as "Claude Desktop"
    participant MCP as "mcp-server.cjs"
    participant Worker as "Worker Service :37777"
    participant SM as "SearchManager"
    participant FS as "FormattingService"
    
    Note over CD,FS: Memory Tool Flow (search example)
    
    CD->>MCP: CallToolRequest(search, {query: "auth"})
    MCP->>MCP: callWorker("/api/search", args)
    MCP->>Worker: GET /api/search?query=auth
    Worker->>SM: search(args)
    SM->>FS: formatObservationSearchRow()
    FS-->>SM: Table Row String
    SM-->>Worker: JSON Search Results
    Worker-->>MCP: {content: [...]}
    MCP-->>CD: CallToolResult (Text Content)
```

Sources: [src/servers/mcp-server.ts:71-119](), [src/services/worker/SearchManager.ts:35-50](), [src/services/worker/FormattingService.ts:81-94]()

---

## Memory Tools

### The 3-Layer Workflow

The memory tools follow a progressive disclosure pattern defined in the system's "Skill" documentation to minimize token consumption [plugin/skills/mem-search/SKILL.md:18-21]().

| Layer | Tool | Tokens/Result | Purpose |
|-------|------|---------------|---------|
| 1. Index | `search` | ~50-100 | Get IDs, titles, timestamps |
| 2. Context | `timeline` | ~200-400 | Chronological context around anchor |
| 3. Details | `get_observations` | ~500-1000 | Full observation content |

Sources: [plugin/skills/mem-search/SKILL.md:18-21](), [plugin/skills/mem-search/SKILL.md:122-128]()

---

### Tool: `search`

**Step 1 of the workflow** - Returns an index of results with IDs for filtering. It supports semantic search via ChromaDB or metadata filtering via SQLite [src/services/worker/SearchManager.ts:64-73](). The `search` tool declares `query` as a parameter [tests/servers/mcp-tool-schemas.test.ts:9-18]().

**Parameters:** [plugin/skills/mem-search/SKILL.md:39-50]()
* `query`: Search term (semantic + keyword).
* `limit`: Max results (default 20, max 100).
* `project`: Filter by project name.
* `type`: "observations", "sessions", or "prompts".
* `obs_type`: Comma-separated types (e.g., `bugfix,feature`).
* `dateStart`/`dateEnd`: YYYY-MM-DD or epoch ms.

Sources: [src/services/worker/SearchManager.ts:80-92](), [src/services/worker/FormattingService.ts:76-79](), [src/services/sqlite/SessionSearch.ts:152-185](), [tests/servers/mcp-tool-schemas.test.ts:9-18]()

---

### Tool: `timeline`

**Step 2 of the workflow** - Get chronological context around interesting results. This tool uses `TimelineService` to interleave observations, sessions, and prompts into a unified view [src/services/worker/SearchManager.ts:43](). The `timeline` tool declares `anchor` and `query` parameters [tests/servers/mcp-tool-schemas.test.ts:21-34]().

**Parameters:** [plugin/skills/mem-search/SKILL.md:67-73]()
* `anchor`: Observation ID (e.g., `11131`) or Session ID (e.g., `S5`).
* `query`: Find anchor automatically if ID is not provided.
* `depth_before`/`depth_after`: Number of items to include around the anchor (max 20).

Sources: [src/services/worker/SearchManager.ts:143-165](), [plugin/skills/mem-search/SKILL.md:51-65](), [tests/servers/mcp-tool-schemas.test.ts:21-34]()

---

### Tool: `get_observations`

**Step 3 of the workflow** - Fetch full details ONLY for filtered IDs. This is more efficient than individual requests [plugin/skills/mem-search/SKILL.md:85](). The `get_observations` tool declares `ids` as a required parameter [tests/servers/mcp-tool-schemas.test.ts:36-42]().

**Parameters:** [plugin/skills/mem-search/SKILL.md:87-92]()
* `ids`: Array of numbers (required).
* `project`: Project name filter.
* `orderBy`: "date_desc" (default) or "date_asc".

**Returns:** Complete observation objects including `narrative`, `facts`, `concepts`, and associated files [plugin/skills/mem-search/SKILL.md:94]().

Sources: [plugin/skills/mem-search/SKILL.md:79-94](), [src/services/sqlite/types.ts:2-19](), [tests/servers/mcp-tool-schemas.test.ts:36-42]()

---

### Server Beta Observation Tools

For the `server` runtime, a new set of `observation_*` tools are exposed, which interact with the remote `/v1` API endpoints. These tools are hidden when running in `worker` runtime mode [src/servers/mcp-tool-visibility.ts:21-29]().

**Tool Visibility Diagram**

```mermaid
graph TD
    subgraph "MCP_Server_Runtime_Selection"
        SR[selectRuntime()] --> |"runtime = 'server'"| ServerTools[All Tools]
        SR --> |"runtime = 'worker'"| WorkerTools[Filtered Tools]
    end

    subgraph "All_Tools"
        T1[search]
        T2[timeline]
        T3[get_observations]
        T4[observation_add]
        T5[observation_record_event]
        T6[observation_search]
        T7[observation_context]
        T8[observation_generation_status]
        T9[memory_add]
        T10[memory_search]
        T11[memory_context]
        T12[smart_search]
    end

    subgraph "SERVER_BETA_ONLY_TOOL_NAMES"
        SBO1[observation_add]
        SBO2[observation_record_event]
        SBO3[observation_search]
        SBO4[observation_context]
        SBO5[observation_generation_status]
        SBO6[memory_add]
        SBO7[memory_search]
        SBO8[memory_context]
    end

    ServerTools --> T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 & T10 & T11 & T12
    WorkerTools --> T1 & T2 & T3 & T12
    SBO1 & SBO2 & SBO3 & SBO4 & SBO5 & SBO6 & SBO7 & SBO8 --> WorkerTools_Filter[Filter out]
```

Sources: [src/servers/mcp-tool-visibility.ts:4-13](), [src/servers/mcp-tool-visibility.ts:17-29](), [tests/servers/mcp-runtime-tool-visibility.test.ts:25-32]()

#### Tool: `observation_add`
Adds a new observation. Requires `content` as a parameter [tests/servers/mcp-tool-schemas.test.ts:60-69]().

#### Tool: `observation_record_event`
Records an event observation. Requires `eventType` as a parameter [tests/servers/mcp-tool-schemas.test.ts:71-81]().

#### Tool: `observation_search`
Searches for observations. Requires `query` and accepts `limit` [tests/servers/mcp-tool-schemas.test.ts:83-94]().

#### Tool: `observation_context`
Retrieves context around an observation. Requires `query` and exposes a `limit` cap [tests/servers/mcp-tool-schemas.test.ts:96-105]().

#### Tool: `observation_generation_status`
Checks the status of an observation generation job. Requires `jobId` [tests/servers/mcp-tool-schemas.test.ts:107-113]().

Sources: [tests/servers/mcp-tool-schemas.test.ts:60-113]()

---

## Smart Explore Tools

The smart explore tools use tree-sitter AST parsing to provide symbol-aware codebase navigation. These tools are executed directly by the MCP server process rather than delegated to the Worker [src/servers/mcp-server.ts:19-20]().

**Tree-sitter Integration Diagram**

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        SS[smart_search] --> SC[searchCodebase]
        SU[smart_unfold] --> US[unfoldSymbol]
        SO[smart_outline] --> PF[parseFile]
        SC --> TS[tree-sitter]
        PF --> TS
    end
    
    subgraph "Natural_Language_Space"
        UQ[User_Query] --> SS
    end
```

Sources: [src/servers/mcp-server.ts:19-20]()

---

### Tool: `smart_search`
Search codebase for symbols, functions, or classes. Returns folded structural views via `searchCodebase` and `formatSearchResults` [src/servers/mcp-server.ts:19]().

### Tool: `smart_unfold`
Expand a specific symbol from a file to see its full source code using `unfoldSymbol` [src/servers/mcp-server.ts:20]().

### Tool: `smart_outline`
Get a structural outline of a file (signatures only, bodies folded) using `parseFile` and `formatFoldedView` [src/servers/mcp-server.ts:20]().

---

## Error Handling & Safety

### MCP Protocol Protection
The MCP server redirects `console.log` to `stderr` via `logger.error` to prevent JSON-RPC protocol corruption on `stdout`, which would crash the MCP connection [src/servers/mcp-server.ts:7-9]().

### Worker Lifecycle
The server uses `verifyWorkerConnection` to verify the worker is active before attempting API calls [src/servers/mcp-server.ts:121-129](). If the worker is down, it can be auto-started using the `ensureWorkerStarted` utility [src/servers/mcp-server.ts:18](). The MCP server skips worker auto-start when the runtime is configured as `server` [tests/servers/mcp-tool-schemas.test.ts:126-132]().

Sources: [src/servers/mcp-server.ts:7-9](), [src/servers/mcp-server.ts:18](), [src/servers/mcp-server.ts:121-129](), [tests/servers/mcp-tool-schemas.test.ts:126-132]()

---

## Token Economics

The system uses `FormattingService` to estimate token usage for search results, allowing the AI to make informed decisions about which observations to fetch [src/services/worker/FormattingService.ts:30-36]().

| Approach | Tokens |
|----------|--------|
| **Search Index Row** | ~50-100 tokens ([plugin/skills/mem-search/SKILL.md:30]()) |
| **Full Observation** | ~500-1000 tokens ([plugin/skills/mem-search/SKILL.md:94]()) |
| **Timeline View** | ~200-400 tokens (estimated) |

Sources: [src/services/worker/FormattingService.ts:43-49](), [plugin/skills/mem-search/SKILL.md:122-128]()

---

# Page: OpenClaw Gateway Integration

# OpenClaw Gateway Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/architecture/hooks.mdx](docs/public/architecture/hooks.mdx)
- [docs/public/openclaw-integration.mdx](docs/public/openclaw-integration.mdx)
- [docs/public/platform-integration.mdx](docs/public/platform-integration.mdx)
- [openclaw/.gitignore](openclaw/.gitignore)
- [openclaw/Dockerfile.e2e](openclaw/Dockerfile.e2e)
- [openclaw/SKILL.md](openclaw/SKILL.md)
- [openclaw/TESTING.md](openclaw/TESTING.md)
- [openclaw/e2e-verify.sh](openclaw/e2e-verify.sh)
- [openclaw/install.sh](openclaw/install.sh)
- [openclaw/package.json](openclaw/package.json)
- [openclaw/src/index.test.ts](openclaw/src/index.test.ts)
- [openclaw/src/index.ts](openclaw/src/index.ts)
- [openclaw/test-e2e.sh](openclaw/test-e2e.sh)
- [openclaw/test-install.sh](openclaw/test-install.sh)
- [openclaw/test-sse-consumer.js](openclaw/test-sse-consumer.js)
- [openclaw/tsconfig.json](openclaw/tsconfig.json)
- [tests/server/server-runtime-guard.test.ts](tests/server/server-runtime-guard.test.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document describes the OpenClaw gateway plugin integration for `claude-mem`, which provides persistent memory to OpenClaw agents through event-based observation recording, system prompt context injection, and real-time observation streaming to messaging channels.

The OpenClaw integration uses a plugin architecture that subscribes to gateway events. Unlike Claude Code and Cursor integrations that use lifecycle hooks to modify local files, the OpenClaw plugin communicates with the `claude-mem` worker service via HTTP and bridges OpenClaw's event system to the memory backend.

## Architecture Overview

The OpenClaw gateway uses an embedded runner that calls AI APIs directly. The `claude-mem` plugin captures these interactions without needing a separate `claude` process.

```mermaid
graph TB
    subgraph "OpenClaw Gateway Process"
        GW[("Gateway Runtime")]
        PLUGIN["claudeMemPlugin()"]
        EVENTS["Event Emitter<br/>before_agent_start<br/>before_prompt_build<br/>tool_result_persist<br/>agent_end<br/>gateway_start"]
        SERVICE["PluginService<br/>claude-mem-observation-feed"]
        CACHE["contextCache"]
    end
    
    subgraph "Worker Service :37777"
        API["/api/sessions/init<br/>/api/sessions/observations<br/>/api/sessions/summarize<br/>/api/sessions/complete<br/>/api/context/inject"]
        SSE["/stream<br/>SSE endpoint"]
    end
    
    subgraph "Messaging Channels"
        TELEGRAM["runtime.channel.telegram.sendMessageTelegram"]
        DISCORD["runtime.channel.discord.sendMessageDiscord"]
        OTHER["signal, slack, whatsapp, line"]
    end
    
    GW --> PLUGIN
    PLUGIN --> EVENTS
    PLUGIN --> SERVICE
    EVENTS -->|"POST"| API
    EVENTS -->|"GET"| API
    API -.->|"Timeline MD"| CACHE
    CACHE -.->|"BeforePromptBuildResult"| EVENTS
    
    SERVICE -->|"GET /stream"| SSE
    SERVICE -->|"formatObservationMessage"| TELEGRAM
    SERVICE --> DISCORD
    SERVICE --> OTHER
```
**OpenClaw Plugin Architecture**
Sources: [openclaw/src/index.ts:1003-1005](), [openclaw/src/index.ts:37-42](), [openclaw/src/index.ts:119-127]()

### Plugin Entry Point
The plugin exports `claudeMemPlugin` as a default export, which receives an `OpenClawPluginApi` instance [openclaw/src/index.ts:1003-1005](). It registers a background service for the observation feed and subscribes to agent lifecycle events using the `on` method [openclaw/src/index.test.ts:100-115]().

```mermaid
sequenceDiagram
    participant OC as "OpenClaw Gateway"
    participant P as "claudeMemPlugin (openclaw/src/index.ts)"
    participant W as "Worker Service (port 37777)"
    
    OC->>P: "gateway_start event"
    P->>P: "Reset sessionMaps & contextCache"
    
    Note over OC,W: Agent Interaction
    OC->>P: "before_agent_start event"
    P->>W: "POST /api/sessions/init"
    
    OC->>P: "before_prompt_build event"
    P->>W: "GET /api/context/inject"
    W-->>P: "Timeline Markdown"
    P-->>OC: "BeforePromptBuildResult (appendSystemContext)"
    
    OC->>P: "tool_result_persist event"
    P->>W: "POST /api/sessions/observations"
    
    OC->>P: "agent_end event"
    P->>W: "POST /api/sessions/summarize"
    P->>W: "POST /api/sessions/complete"
```
**Plugin Lifecycle Sequence**
Sources: [openclaw/src/index.ts:572-726](), [openclaw/src/index.ts:119-127](), [openclaw/src/index.ts:546-563]()

## Core Components

### 1. System Prompt Context Injection
Unlike the Claude Code plugin which writes to `MEMORY.md`, the OpenClaw plugin uses the `before_prompt_build` hook to inject the observation timeline directly into the agent's system prompt [docs/public/openclaw-integration.mdx:46-50]().

*   **Caching**: Context is cached in `contextCache` for 60 seconds per project to optimize performance during multi-turn conversations [openclaw/src/index.ts:581-585]().
*   **Implementation**: The plugin returns the fetched markdown as `appendSystemContext` in the `BeforePromptBuildResult` [openclaw/src/index.ts:37-42]().
*   **Exclusion**: Specific agents can be excluded from injection via the `syncMemoryFileExclude` configuration [openclaw/SKILL.md:142-143]().

### 2. Observation Feed (SSE)
The plugin runs a `PluginService` named `claude-mem-observation-feed` [openclaw/src/index.ts:732](). It connects to the worker's `/stream` endpoint to receive real-time updates.

*   **Connection**: Uses `fetch` to consume the SSE stream with exponential backoff (1s to 30s) [openclaw/src/index.ts:419-445]().
*   **Formatting**: Observations are formatted with emojis via `formatObservationMessage` [openclaw/src/index.ts:311-334](). If an agent ID is not pinned in the config, an emoji is deterministically selected from `EMOJI_POOL` using `poolEmojiForAgent` [openclaw/src/index.ts:191-197]().
*   **Routing**: Messages are routed through OpenClaw's `runtime.channel` (Telegram, Discord, Slack, etc.) [openclaw/src/index.ts:378-417]().

### 3. Session Tracking
The plugin maintains a mapping between OpenClaw's internal session keys and the worker's `contentSessionId`.
*   **ID Format**: `openclaw-{key}-{timestamp}` [openclaw/src/index.ts:538-544]().
*   **Persistence**: Tracking maps like `contentSessionIdsBySessionKey` and `contextCache` are reset on `gateway_start` to ensure fresh state after restarts [openclaw/src/index.ts:722-726]().

## Configuration

The plugin is configured via the `openclaw.plugin.json` schema.

| Key | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `syncMemoryFile` | boolean | `true` | Enables system prompt injection via `before_prompt_build` [openclaw/SKILL.md:140]() |
| `project` | string | `"openclaw"` | Scopes observations in the database [openclaw/SKILL.md:139]() |
| `workerPort` | number | `37777` | Port where the `claude-mem` worker is listening [openclaw/SKILL.md:144]() |
| `observationFeed.enabled` | boolean | `false` | Enables streaming to messaging channels [openclaw/SKILL.md:209]() |
| `observationFeed.channel` | string | - | Channel type (telegram, discord, slack, etc.) [openclaw/SKILL.md:210]() |
| `observationFeed.to` | string | - | Target ID for the messaging channel [openclaw/SKILL.md:211]() |
| `observationFeed.botToken` | string | - | Optional bot token for certain channels [openclaw/src/index.ts:182]() |
| `observationFeed.emojis` | `FeedEmojiConfig` | - | Custom emoji configuration for sources [openclaw/src/index.ts:183]() |

Sources: [openclaw/SKILL.md:139-145](), [openclaw/SKILL.md:208-212](), [openclaw/src/index.ts:172-184]()

## Installation and Setup

### Automated Installer
The `openclaw/install.sh` script automates the setup process:
1.  **Environment Check**: Verifies `bun` (minimum version 1.1.14), `uv`, and `git` [openclaw/install.sh:4-154]().
2.  **Port Conflict Detection**: `check_port_37777` checks if the port is already in use via `lsof`, `ss`, or `curl` [openclaw/install.sh:156-179]().
3.  **Plugin Installation**: Clones the repo, builds the source, and registers the plugin in the OpenClaw directory [openclaw/SKILL.md:43-53]().
4.  **AI Provider Setup**: The installer can interactively configure the AI provider and API key, or accept them via command-line arguments (`--provider`, `--api-key`) [openclaw/SKILL.md:18-21]().
5.  **Upgrade Mode**: The `--upgrade` flag allows updating an existing installation while preserving settings [openclaw/SKILL.md:30-32]().

### Manual Setup
For manual installation, follow these steps:
1.  **Clone and Build**: Clone the `claude-mem` repository, install dependencies with `npm install`, and build the project with `npm run build` [openclaw/SKILL.md:43-53]().
2.  **Worker Service**: Ensure the `claude-mem` worker service is running on `http://localhost:37777`. This can be verified with `curl http://localhost:37777/api/health` [openclaw/SKILL.md:69-71](). If not running, start it from the cloned repo using `npm run worker:start` [openclaw/SKILL.md:99-102]().
3.  **Add Plugin to Gateway**: Add the `claude-mem` plugin configuration to your OpenClaw gateway's `plugins` section, specifying `project`, `syncMemoryFile`, and `workerPort` [openclaw/SKILL.md:122-132]().
4.  **Restart Gateway**: Restart the OpenClaw gateway to load the new plugin configuration [openclaw/SKILL.md:149-150]().

### Manual Verification
After installation, the `/claude_mem_status` command can be used within an OpenClaw chat to verify the connection to the worker and the SSE feed status [openclaw/src/index.ts:877-903]().

```bash
# Check worker health directly
curl http://localhost:37777/api/health
```
Sources: [openclaw/SKILL.md:70-71](), [openclaw/SKILL.md:157-165]()

## Technical Implementation Details

### SSE Parser
The plugin implements a custom SSE parser to handle the `text/event-stream` format. It buffers chunks and splits them by `\n\n` to isolate frames, then parses the `data:` prefix to extract `SSENewObservationEvent` payloads [openclaw/src/index.ts:454-474](), [openclaw/src/index.ts:151-155]().

### Worker Communication
The plugin uses `workerPostFireAndForget` for non-critical operations like recording observations (`tool_result_persist`) and session completion to ensure the agent's performance is not degraded by network latency [openclaw/src/index.ts:272-286]().

### Project Scoping
Observations are scoped using a project hierarchy:
1.  **Global Scope**: The `project` defined in config (e.g., `openclaw`).
2.  **Agent Scope**: If an `agentId` is present in the `EventContext`, the project becomes `openclaw-{agentId}` [openclaw/src/index.ts:524-532]().

This allows for granular memory retrieval where an agent can access its specific history as well as general gateway knowledge.

Sources: [openclaw/src/index.ts:524-532](), [openclaw/src/index.ts:272-286](), [openclaw/src/index.ts:454-474]()

---

# Page: Other IDE Integrations

# Other IDE Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/antigravity-cli/setup.mdx](docs/public/antigravity-cli/setup.mdx)
- [scripts/grok-bot-session-inject.mjs](scripts/grok-bot-session-inject.mjs)
- [src/cli/adapters/antigravity-cli.ts](src/cli/adapters/antigravity-cli.ts)
- [src/cli/adapters/codex.ts](src/cli/adapters/codex.ts)
- [src/cli/adapters/cursor.ts](src/cli/adapters/cursor.ts)
- [src/cli/adapters/raw.ts](src/cli/adapters/raw.ts)
- [src/cli/adapters/windsurf.ts](src/cli/adapters/windsurf.ts)
- [src/server/routes/v1/ServerV1Routes.ts](src/server/routes/v1/ServerV1Routes.ts)
- [src/services/integrations/AntigravityCliHooksInstaller.ts](src/services/integrations/AntigravityCliHooksInstaller.ts)
- [src/services/integrations/CodexCliInstaller.ts](src/services/integrations/CodexCliInstaller.ts)
- [src/services/integrations/GrokBotAwarenessPusher.ts](src/services/integrations/GrokBotAwarenessPusher.ts)
- [src/services/integrations/GrokBotInstaller.ts](src/services/integrations/GrokBotInstaller.ts)
- [src/services/transcripts/config.ts](src/services/transcripts/config.ts)
- [src/services/transcripts/field-utils.ts](src/services/transcripts/field-utils.ts)
- [src/services/transcripts/processor.ts](src/services/transcripts/processor.ts)
- [src/services/transcripts/types.ts](src/services/transcripts/types.ts)
- [src/services/transcripts/watcher.ts](src/services/transcripts/watcher.ts)
- [src/shared/should-track-project.ts](src/shared/should-track-project.ts)
- [src/shared/transcript-parser.ts](src/shared/transcript-parser.ts)
- [src/utils/agents-md-utils.ts](src/utils/agents-md-utils.ts)
- [tests/antigravity-cli-compat.test.ts](tests/antigravity-cli-compat.test.ts)
- [tests/cli/handlers/session-init-plugin-cache-skip.test.ts](tests/cli/handlers/session-init-plugin-cache-skip.test.ts)
- [tests/grok-bot-session-inject.test.ts](tests/grok-bot-session-inject.test.ts)
- [tests/hook-lifecycle.test.ts](tests/hook-lifecycle.test.ts)
- [tests/install-non-tty.test.ts](tests/install-non-tty.test.ts)
- [tests/integrations/grok-bot-awareness-pusher.test.ts](tests/integrations/grok-bot-awareness-pusher.test.ts)
- [tests/services/integrations/spawn-contract-windows.test.ts](tests/services/integrations/spawn-contract-windows.test.ts)
- [tests/shared/should-track-project.test.ts](tests/shared/should-track-project.test.ts)
- [tests/shared/spawn-cmd-verbatim.test.ts](tests/shared/spawn-cmd-verbatim.test.ts)
- [tests/transcripts/config.test.ts](tests/transcripts/config.test.ts)
- [tests/transcripts/grok-bot-config.test.ts](tests/transcripts/grok-bot-config.test.ts)
- [tests/transcripts/watcher-start-at-end.test.ts](tests/transcripts/watcher-start-at-end.test.ts)
- [transcript-watch.example.json](transcript-watch.example.json)

</details>



This page documents the integration architecture and implementation details for platforms beyond Claude Code and Cursor. These integrations allow `claude-mem` to provide persistent memory, context injection, and search tools to a variety of AI-powered development environments including Antigravity CLI, Windsurf, OpenCode, Codex CLI, and other platforms.

## Integration Architecture Overview

`claude-mem` uses a multi-tiered approach to integrate with different IDEs, ranging from deep lifecycle hook integration to tool-only MCP support.

| Integration Type | Platforms | Mechanism | Capabilities |
| :--- | :--- | :--- | :--- |
| **Hook-Based** | Antigravity CLI, Windsurf | Lifecycle hooks in IDE settings | Full transcript capture, context injection, search |
| **Plugin-Based** | OpenCode | Native JS plugin bundle | Full transcript capture, context injection, search |
| **Transcript Watcher**| Codex CLI, Grok Bot | File system polling (JSONL/Markdown) | Passive observation capture, schema mapping |
| **MCP-Only** | Goose, Warp, Copilot CLI | `mcp-server.cjs` configuration | Search tools, manual context injection |

### Unified Integration Flow
The following diagram illustrates how different IDE events are normalized into the `claude-mem` ecosystem via the `PlatformAdapter` system and direct CLI hook calls.

**Integration Normalization Pipeline**
```mermaid
graph TD
    subgraph "IDE_Space"
        AGCLI["Antigravity CLI Hooks"]
        OC["OpenCode Plugin"]
        WDS["Windsurf Hooks"]
        CX["Codex CLI Sessions"]
        GB["Grok Bot Timelines"]
    end

    subgraph "Normalization_Layer"
        AG_Adapter["antigravityCliAdapter"]
        W_Adapter["windsurfAdapter"]
        TW["TranscriptWatcher"]
        GB_Inject["grok-bot-session-inject.mjs"]
        
        AGCLI -- "Hook JSON" --> AG_Adapter
        WDS -- "Hook JSON" --> W_Adapter
        CX -- ".jsonl logs" --> TW
        GB -- "TIMELINE.md" --> GB_Inject
    end

    subgraph "Code_Entity_Space"
        WS_SVC["worker-service.cjs"]
        SM["SessionManager"]
        API["HTTP Endpoints"]
        
        AG_Adapter -- "NormalizedHookInput" --> WS_SVC
        W_Adapter -- "NormalizedHookInput" --> WS_SVC
        TW -- "TranscriptEvent" --> API
        OC -- "fetch POST" --> API
        GB_Inject -- "HTTP POST /v1/events" --> API
        
        WS_SVC -- "dispatch" --> SM
        API -- "dispatch" --> SM
    end
```
Sources: [src/cli/adapters/antigravity-cli.ts:3-137](), [src/services/integrations/AntigravityCliHooksInstaller.ts:66-74](), [src/services/integrations/WindsurfHooksInstaller.ts:107-119](), [src/services/transcripts/config.ts:10-54](), [scripts/grok-bot-session-inject.mjs:1-165]()

---

## Antigravity CLI Integration

Antigravity CLI (`agy`) shares its configuration tree with Gemini CLI, utilizing `~/.gemini/config/hooks.json` for hooks and `~/.gemini/GEMINI.md` for context [src/services/integrations/AntigravityCliHooksInstaller.ts:45-53]().

### Implementation Details
The `AntigravityCliHooksInstaller` manages the registration of commands that invoke the `worker-service.cjs` with the `hook antigravity-cli <internalEvent>` subcommand [src/services/integrations/AntigravityCliHooksInstaller.ts:147-148]().

**Event Mapping Table**
| Antigravity Event | Internal Event | Purpose |
| :--- | :--- | :--- |
| `PreInvocation` | `context` | Context injection before agent runs; adapter emits `injectSteps` [src/services/integrations/AntigravityCliHooksInstaller.ts:88-89]() |
| `PreToolUse` | `observation` | Records tool intent; adapter emits `{"decision":"allow"}` [src/services/integrations/AntigravityCliHooksInstaller.ts:90-91]() |
| `PostToolUse` | `observation` | Records the tool result [src/services/integrations/AntigravityCliHooksInstaller.ts:92-92]() |
| `PostInvocation` | `observation` | Records assistant response from transcript's `PLANNER_RESPONSE` node [src/services/integrations/AntigravityCliHooksInstaller.ts:93-94]() |
| `Stop` | `summarize` | Triggers session/turn end summarization [src/services/integrations/AntigravityCliHooksInstaller.ts:95-95]()

The `antigravityCliAdapter` handles the normalization of Antigravity-specific metadata, such as mapping `workspacePaths[0]` to `cwd`, `conversationId` to `sessionId`, and extracting `toolName`/`toolInput` from `toolCall` objects [src/cli/adapters/antigravity-cli.ts:20-137](). It also extracts prompt and response from the transcript on invocation events [tests/antigravity-cli-compat.test.ts:164-164]().

Sources: [src/services/integrations/AntigravityCliHooksInstaller.ts:60-74](), [src/cli/adapters/antigravity-cli.ts:3-137](), [tests/antigravity-cli-compat.test.ts:7-56]()

---

## Windsurf Integration

Windsurf integration utilizes a hook-based approach via `~/.codeium/windsurf/hooks.json` [src/services/integrations/WindsurfHooksInstaller.ts:28-29]().

### Implementation Details
The `WindsurfHooksInstaller` configures several event triggers:
- `pre_user_prompt` → `session-init` [src/services/integrations/WindsurfHooksInstaller.ts:109-109]()
- `post_write_code` → `file-edit` [src/services/integrations/WindsurfHooksInstaller.ts:110-110]()
- `post_run_command`, `post_mcp_tool_use`, `post_cascade_response` → `observation` [src/services/integrations/WindsurfHooksInstaller.ts:111-113]()

**Windsurf Context Management**
Windsurf uses a specific context file located at `.windsurf/rules/claude-mem-context.md` within the workspace [src/services/integrations/WindsurfHooksInstaller.ts:82-83](). The worker maintains a `WindsurfProjectRegistry` (stored in `windsurf-projects.json`) to track active projects and automatically update these context files after sessions [src/services/integrations/WindsurfHooksInstaller.ts:33-61](), [src/services/integrations/WindsurfHooksInstaller.ts:81-105]().

Sources: [src/services/integrations/WindsurfHooksInstaller.ts:28-41](), [src/services/integrations/WindsurfHooksInstaller.ts:81-105](), [src/services/integrations/WindsurfHooksInstaller.ts:107-119]()

---

## OpenCode Integration

OpenCode uses a **Plugin-Based** approach. `claude-mem` provides a bundled JavaScript plugin that is copied to the OpenCode plugins directory [src/services/integrations/OpenCodeInstaller.ts:25-39]().

### Plugin Implementation
1.  **Registration**: The `OpenCodeInstaller` adds the plugin reference to `opencode.json` [src/services/integrations/OpenCodeInstaller.ts:48-58]().
2.  **Context Sync**: The installer uses `fetchRealContextFromWorker` to pull memory from the worker and inject it into the workspace `AGENTS.md` file via `injectContextIntoAgentsMd` [src/services/integrations/OpenCodeInstaller.ts:167-193]().
3.  **In-IDE Execution**: The plugin (built at `dist/opencode-plugin/index.js`) intercepts IDE events like `tool.execute.after` and `chat.message`, forwarding them to the worker service API [src/integrations/opencode-plugin/index.ts:193-210]().

Sources: [src/services/integrations/OpenCodeInstaller.ts:18-39](), [src/services/integrations/OpenCodeInstaller.ts:69-91](), [src/integrations/opencode-plugin/index.ts:185-215]()

---

## Codex CLI Integration

The Codex CLI integration uses a passive **Transcript Watcher** approach. It monitors session log files rather than intercepting execution hooks [src/services/transcripts/config.ts:10-15]().

1.  **Transcript Watching**: The `TranscriptWatcher` monitors the file system for JSONL files matching `~/.codex/sessions/**/*.jsonl` [src/services/transcripts/config.ts:23-24]().
2.  **Schema Mapping**: `SAMPLE_CONFIG` defines how to parse JSONL entries for Codex [transcript-watch.example.json:4-102]():
    -   `session-meta` → `session_context` (extracts `sessionId` and `cwd`) [transcript-watch.example.json:9-17]()
    -   `user-message` → `session_init` [transcript-watch.example.json:27-33]()
    -   `tool-use` & `tool-result` → `tool_use` & `tool_result` [transcript-watch.example.json:43-95]()
3.  **Installer**: `CodexCliInstaller` handles registering the `claude-mem-local` marketplace within the Codex CLI environment and enabling features in Codex's `config.toml` [src/services/integrations/CodexCliInstaller.ts:18-20](), [src/services/integrations/CodexCliInstaller.ts:147-160]().

**Codex Transcript Processing**
```mermaid
sequenceDiagram
    participant C as Codex CLI
    participant F as JSONL File
    participant TW as TranscriptWatcher
    participant WS as worker-service.cjs
    participant DB as SQLite/ChromaDB

    C->>F: Writes event (e.g. tool_use)
    TW->>F: fs.watch detection
    TW->>WS: fetch POST /api/transcripts/event
    WS->>DB: Store Observation (SessionStore)
```
Sources: [src/services/transcripts/config.ts:10-54](), [transcript-watch.example.json:1-113](), [src/services/integrations/CodexCliInstaller.ts:9-28]()

---

## Grok Bot Integration

Grok Bot integration uses a specialized **Transcript Watcher** and an awareness pusher script to inject memory.

### Implementation Details
1.  **`grok-bot-session-inject.mjs`**: This script acts as a daemon or one-shot utility to watch for changes in Grok Bot's `TIMELINE.md` files. It compiles a rich index from these timelines and lands them as observations via the existing Memory mid-attach transport (`/v1/events` endpoint) [scripts/grok-bot-session-inject.mjs:1-111]().
    -   It monitors `TIMELINE.md` files within `<agentDataRoot>/ccs/seats/<agentId>/` [scripts/grok-bot-session-inject.mjs:28-28]().
    -   The script compacts index rows to stay within the host's memory recall budget, using an "episode" tier prefix for higher importance [scripts/grok-bot-session-inject.mjs:82-98]().
    -   It filters out boilerplate from the `TIMELINE.md` such as "Legend:", "Format:", etc. [scripts/grok-bot-session-inject.mjs:130-131]().
2.  **`GrokBotInstaller`**: This installer sets up the `grok-bot-session-inject.mjs` script and configures the necessary environment variables for it to run [src/services/integrations/GrokBotInstaller.ts:1-100]().
3.  **`GrokBotAwarenessPusher`**: This service is responsible for pushing awareness data to Grok Bot. It generates `AGENTS.md` files for each agent, containing a summary of their memories, and places them in the appropriate Grok Bot directory (`~/.agents/<agentId>/AGENTS.md`) [src/services/integrations/GrokBotAwarenessPusher.ts:1-100]().

**Grok Bot Memory Injection Flow**
```mermaid
sequenceDiagram
    participant GB as "Grok Bot"
    participant TM as "TIMELINE.md"
    participant GBI as "grok-bot-session-inject.mjs"
    participant CMAPI as "claude-mem API"
    participant CMDB as "claude-mem DB"
    participant GAP as "GrokBotAwarenessPusher"
    participant AGMD as "AGENTS.md"

    GB->>TM: Writes/updates TIMELINE.md
    GBI->>TM: Watches TIMELINE.md for changes
    GBI->>GBI: Compiles rich index from TIMELINE.md
    GBI->>CMAPI: POST /v1/events (injects observations)
    CMAPI->>CMDB: Stores observations
    CMDB->>GAP: Notifies of new/updated memories
    GAP->>GAP: Generates AGENTS.md content
    GAP->>AGMD: Writes AGENTS.md for each agent
    AGMD->>GB: Grok Bot reads AGENTS.md for awareness
```
Sources: [scripts/grok-bot-session-inject.mjs:1-165](), [src/services/integrations/GrokBotInstaller.ts:1-100](), [src/services/integrations/GrokBotAwarenessPusher.ts:1-100]()

---

## Transcript Watching (General)

The `TranscriptWatcher` is a core component for integrating with platforms that write session logs to files. It provides a generic mechanism to ingest these logs into `claude-mem`.

### How it Works
1.  **Configuration**: The `TranscriptWatcher` is configured with a `TranscriptWatchConfig` which specifies `watches`. Each `watch` defines a `path` (which can include globs), and a `schema` that maps JSONL event fields to `claude-mem`'s internal `NormalizedHookInput` structure [src/services/transcripts/types.ts:1-74](), [src/services/transcripts/config.ts:10-15]().
2.  **File Tailer**: For each matched file, a `FileTailer` is created. This tailer uses `fs.watch` to detect changes and `createReadStream` to efficiently read new data appended to the file [src/services/transcripts/watcher.ts:1-105]().
3.  **Event Processing**: The `FileTailer` passes new lines to a `TranscriptEventProcessor`. This processor uses the configured `schema` to parse JSONL lines, extract relevant fields, and dispatch them to the appropriate `claude-mem` CLI handlers (e.g., `session-init`, `observation`) [src/services/transcripts/watcher.ts:107-110](), [src/services/transcripts/processor.ts:1-100]().
4.  **State Management**: The `TranscriptWatcher` maintains a `TranscriptWatchState` to track the last read offset for each file, ensuring that only new data is processed and preventing reprocessing of historical data on restarts [src/services/transcripts/watcher.ts:111-115](), [src/services/transcripts/state.ts:1-40]().
5.  **`startAtEnd` Behavior**: Watches can be configured with `startAtEnd: true` to prevent replaying historical data from existing files when the watcher starts. This is crucial for avoiding duplicate observations [tests/transcripts/watcher-start-at-end.test.ts:103-147]().

**Transcript Watcher Data Flow**
```mermaid
graph TD
    subgraph "External_System"
        LogWriter["IDE/CLI writes JSONL logs"]
    end

    subgraph "claude-mem_Transcript_Watcher"
        TW_Config["TranscriptWatchConfig (schemas, watches)"]
        TW_State["TranscriptWatchState (offsets)"]
        TW_Watcher["TranscriptWatcher (fs.watch)"]
        FT["FileTailer (reads new lines)"]
        TEP["TranscriptEventProcessor (parses, dispatches)"]
    end

    subgraph "claude-mem_Core"
        CLI_Handlers["CLI Handlers (session-init, observation, etc.)"]
        WorkerService["Worker Service (HTTP API)"]
        SessionStore["SessionStore (DB)"]
    end

    LogWriter -- "Appends JSONL line" --> File["Transcript File"]
    File -- "Change detected" --> TW_Watcher
    TW_Watcher -- "Notifies" --> FT
    FT -- "Reads new data" --> TEP
    TEP -- "Dispatches NormalizedHookInput" --> CLI_Handlers
    CLI_Handlers -- "Calls" --> WorkerService
    WorkerService -- "Stores data" --> SessionStore
    TW_Config -- "Configures" --> TW_Watcher
    TW_State -- "Manages offsets" --> FT
```
Sources: [src/services/transcripts/watcher.ts:1-328](), [src/services/transcripts/config.ts:1-88](), [src/services/transcripts/processor.ts:1-100](), [src/services/transcripts/state.ts:1-40](), [tests/transcripts/watcher-start-at-end.test.ts:103-147]()

---

## MCP-Only Integrations

For platforms that do not support lifecycle hooks but support the Model Context Protocol (MCP), `claude-mem` provides an integration that exposes search tools.

| Platform | Config Path | Context File |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/antigravity/mcp_config.json` | `.agents/rules/claude-mem-context.md` [src/services/integrations/AntigravityCliHooksInstaller.ts:48-58]() |
| **Copilot CLI** | `~/.github/copilot/mcp.json` | `.github/copilot-instructions.md` |
| **Warp** | `~/.warp/mcp.json` | `WARP.md` |

The `AntigravityCliHooksInstaller` dual-writes MCP configuration to both candidate paths identified for the `agy` CLI [src/services/integrations/AntigravityCliHooksInstaller.ts:48-51]().

Sources: [src/services/integrations/AntigravityCliHooksInstaller.ts:40-58](), [src/npx-cli/index.ts:56-60]()

---

## Discovery and Installation

The CLI provides automatic detection and specialized installation flags for these environments.

-   **Non-TTY Support**: The installer detects non-interactive environments and allows setting providers or disabling native auto-memory via flags like `--disable-auto-memory` [tests/install-non-tty.test.ts:113-116](). It also ensures that API key prompts are skipped in non-interactive mode [tests/install-non-tty.test.ts:105-111]().
-   **IDE Selection**: The `npx claude-mem install --ide <id>` command supports `opencode`, `windsurf`, `antigravity`, and `codex-cli` [src/npx-cli/index.ts:25-30](), [src/npx-cli/index.ts:56-60]().
-   **Windows Compatibility**: Specialized handling for Windows `.cmd` shims (like `codex.cmd`) ensures integrations work correctly without `shell:true` to avoid argument mangling [src/services/integrations/CodexCliInstaller.ts:162-173](), [tests/services/integrations/spawn-contract-windows.test.ts:45-80](). The `AntigravityCliHooksInstaller` also includes logic to resolve 8.3 short paths on Windows to avoid issues with spaces in command paths [src/services/integrations/AntigravityCliHooksInstaller.ts:95-129]().

Sources: [src/npx-cli/index.ts:16-60](), [src/services/integrations/CodexCliInstaller.ts:124-160](), [tests/install-non-tty.test.ts:41-50](), [src/services/integrations/AntigravityCliHooksInstaller.ts:95-129]()

---

# Page: Cowork (Cloud Sessions) Integration

# Cowork (Cloud Sessions) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.grok-plugin/plugin.json](.grok-plugin/plugin.json)
- [claude-mem-cursor/.cursor-plugin/plugin.json](claude-mem-cursor/.cursor-plugin/plugin.json)
- [claude-mem-grok-bot/.cursor-plugin/plugin.json](claude-mem-grok-bot/.cursor-plugin/plugin.json)
- [docs/public/cloud-sync.mdx](docs/public/cloud-sync.mdx)
- [src/services/sync/CloudSync.ts](src/services/sync/CloudSync.ts)
- [src/services/sync/SyncClient.ts](src/services/sync/SyncClient.ts)
- [tests/worker/sync/cloud-sync.test.ts](tests/worker/sync/cloud-sync.test.ts)
- [tests/worker/sync/sync-client-ws.test.ts](tests/worker/sync/sync-client-ws.test.ts)
- [tests/worker/sync/sync-client.test.ts](tests/worker/sync/sync-client.test.ts)
- [workers/sync-hub/package.json](workers/sync-hub/package.json)
- [workers/sync-hub/src/do/SyncHub.ts](workers/sync-hub/src/do/SyncHub.ts)
- [workers/sync-hub/test/ws.test.ts](workers/sync-hub/test/ws.test.ts)

</details>



This page documents the `cowork/` plugin, which enables integration with native Claude app cloud sessions. This integration involves HTTPS shim hooks, a server-side observer via `cmem.ai Pro`, and the `mem-search` skill to enhance Claude's capabilities with persistent memory.

## Overview of Cowork Integration

The `cowork/` plugin facilitates the use of `claude-mem` with cloud-based Claude sessions, allowing for persistent memory across different environments. This is achieved through several mechanisms:

1.  **HTTPS Shim Hooks**: These hooks intercept and process requests/responses from the Claude application, translating them into `claude-mem`'s observation format.
2.  **Server-Side Observer via cmem.ai Pro**: For cloud sessions, `claude-mem` leverages its `CloudSync` and `SyncClient` components to synchronize memory with a central `SyncHub` hosted on `cmem.ai Pro`. This ensures that observations and session data are persistently stored and accessible across devices.
3.  **`mem-search` Skill**: This skill allows Claude to query its persistent memory, enabling it to retrieve relevant past interactions and context.

This integration is crucial for providing a consistent and powerful memory experience for users who utilize Claude's cloud-based offerings, extending `claude-mem`'s benefits beyond local-only setups.

Sources:
- [claude-mem-cursor/.cursor-plugin/plugin.json:4-4]()
- [claude-mem-grok-bot/.cursor-plugin/plugin.json:4-4]()
- [docs/public/cloud-sync.mdx:6-12]()

## HTTPS Shim Hooks

The integration with native Claude app cloud sessions often requires a mechanism to capture interactions that occur remotely. While the provided files do not explicitly detail "HTTPS shim hooks" in the context of `cowork/`, the general approach for integrating `claude-mem` with various platforms involves lifecycle hooks and MCP (Model Context Protocol) servers.

For instance, plugins like `claude-mem-cursor` and `claude-mem-grok-bot` define `hooks` and `mcpServers` in their `plugin.json` files [claude-mem-cursor/.cursor-plugin/plugin.json:20-21](), [claude-mem-grok-bot/.cursor-plugin/plugin.json:20-21](). These configurations point to local files that implement the necessary integration logic. In a cloud session context, a similar conceptual "shim" would be needed to bridge the cloud environment's communication protocols with `claude-mem`'s local worker or remote `cmem.ai` worker.

The `CLAUDE_MEM_MCP_URL` and `CLAUDE_MEM_MCP_TOKEN` variables defined in these `plugin.json` files [claude-mem-cursor/.cursor-plugin/plugin.json:28-33](), [claude-mem-grok-bot/.cursor-plugin/plugin.json:28-33]() indicate that `claude-mem` can operate with a remote MCP server. This remote server would act as the endpoint for the cloud session's interactions, effectively serving as the "HTTPS shim" by receiving data over HTTPS and forwarding it to the `claude-mem` worker.

Sources:
- [claude-mem-cursor/.cursor-plugin/plugin.json:20-21]()
- [claude-mem-cursor/.cursor-plugin/plugin.json:28-33]()
- [claude-mem-grok-bot/.cursor-plugin/plugin.json:20-21]()
- [claude-mem-grok-bot/.cursor-plugin/plugin.json:28-33]()

## Server-Side Observer via cmem.ai Pro

For cloud sessions, `claude-mem` leverages its `CloudSync` and `SyncClient` components to provide a server-side observer capability through `cmem.ai Pro`. This system ensures that memory is synchronized across devices and persistently stored.

### CloudSync (Push Lane)

The `CloudSync` service [src/services/sync/CloudSync.ts:1-167]() is responsible for pushing local memory changes to the `SyncHub`. It operates as a "push drain" where the local database acts as the queue [src/services/sync/CloudSync.ts:1-2]().

**Key aspects of `CloudSync`:**

*   **Database as Queue**: Every memory row has a `synced_at` column. `NULL` indicates it hasn't been synced [src/services/sync/CloudSync.ts:3-4]().
*   **Debounced Flushing**: After each local write, `notify()` is called, which triggers a debounced `flush()` operation. This coalesces multiple writes into a single push [src/services/sync/CloudSync.ts:4-6]().
*   **Batching**: `flush()` drains unsynced rows in batches and POSTs them to the per-user `SyncHub` [src/services/sync/CloudSync.ts:6-7](). The default batch size is 40 operations, configurable via `CLAUDE_MEM_CLOUD_SYNC_CONTENT_BATCH_SIZE` [src/services/sync/CloudSync.ts:66-67]().
*   **Wire Contract**: Operations are sent to `{hubUrl}/v1/sync/ops` with `protocol_version 2` and specific JSON wrappers [src/services/sync/CloudSync.ts:15-17]().
*   **Stamping**: Upon successful acknowledgment from the `SyncHub`, rows are stamped with their `sync_rev` [src/services/sync/CloudSync.ts:25-26]().
*   **Retry Mechanism**: Failed uploads leave rows `NULL` and are retried on subsequent flushes with exponential backoff [docs/public/cloud-sync.mdx:60-61]().
*   **Idempotency**: The `SyncHub` deduplicates operations based on origin identity, preventing duplicates from retried pushes [docs/public/cloud-sync.mdx:62-63]().

The `CloudSync` service uses `parseContentBatchSize()` [src/services/sync/CloudSync.ts:89-91]() and `parseRequestTimeoutMs()` [src/services/sync/CloudSync.ts:93-95]() to configure batching and request timeouts, which are critical for reliable synchronization.

### SyncClient (Pull Lane)

The `SyncClient` service [src/services/sync/SyncClient.ts:1-146]() handles the pull side of the synchronization, fetching changes from the `SyncHub` and applying them locally.

**Key aspects of `SyncClient`:**

*   **Polling**: `SyncClient` polls `GET {hubUrl}/v1/sync/changes` with a stored cursor [src/services/sync/SyncClient.ts:2-3]().
*   **Cadence**:
    *   **Active Session**: Polls every 30 seconds [src/services/sync/SyncClient.ts:9-10]().
    *   **Idle**: Polls every 5 minutes [src/services/sync/SyncClient.ts:11-12]().
    *   **Suspended**: Suspends entirely after 1 hour of inactivity [src/services/sync/SyncClient.ts:12-15]().
*   **Session Start Pull**: An immediate pull occurs before context injection at the start of a session [docs/public/cloud-sync.mdx:72-74]().
*   **`onHeadSeq()`**: Push responses from `CloudSync` piggyback the `head_seq` from the `SyncHub`. If `head_seq` is greater than the local cursor, an immediate pull is triggered [src/services/sync/SyncClient.ts:19-20]().
*   **`SyncApply`**: Fetched operations are fed to `SyncApply.applyOps()`, which advances the cursor in the same transaction as the applied rows, ensuring crash-safe exactly-once application [src/services/sync/SyncClient.3-4]().
*   **Advisory WebSocket (Speed Layer)**: An optional WebSocket connection to `{hub}/v1/sync/ws` provides real-time updates. It's strictly advisory; durable data always travels over HTTP [src/services/sync/SyncClient.ts:22-25](). If the WebSocket encounters any anomaly (gap, parse error, etc.), it closes and triggers an HTTP `pullOnce()` [src/services/sync/SyncClient.ts:27-29]().
*   **Kill-Switch Poll Mode**: The `SyncHub` can signal clients to fall back to HTTP polling via an `X-Sync-Mode: poll` header. Clients close their WebSockets and suppress reconnects until the header disappears [src/services/sync/SyncClient.ts:40-46]().

### SyncHub (Cloudflare Durable Object)

The `SyncHub` itself is implemented as a Cloudflare Durable Object [workers/sync-hub/src/do/SyncHub.ts:1-5](). It acts as a per-user ordered log of all memory operations.

**Key aspects of `SyncHub`:**

*   **Durable Object**: Provides strong consistency and durability for the log [workers/sync-hub/src/do/SyncHub.ts:1-5]().
*   **Schema**: Initializes a SQLite-like schema with tables for `canonical_ops`, `entity_heads`, `devices`, and `meta` [workers/sync-hub/src/do/SyncHub.ts:198-229]().
*   **`initializePristineState()`**: Ensures idempotent schema creation and bootstrap of pristine state, including `epoch`, `head_seq`, and `projected_seq` [workers/sync-hub/src/do/SyncHub.ts:187-187]().
*   **`MAX_DEVICES_PER_USER`**: Limits the number of distinct devices per user to 64 [workers/sync-hub/src/do/SyncHub.ts:28-28]().
*   **No Outbound I/O**: The Durable Object itself performs no outbound I/O; authentication and Turbopuffer projection calls are handled by the stateless Worker [workers/sync-hub/src/do/SyncHub.ts:2-4]().

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Local claude-mem Worker"
        A[Local DB (SQLite)] --> B(CloudSync Service)
        B -- "POST /v1/sync/ops" --> C(SyncHub Cloudflare Worker)
        D(SyncClient Service) --> A
        C -- "ACKs / head_seq" --> B
        C -- "GET /v1/sync/changes" --> D
        C -- "WebSocket /v1/sync/ws" --> D
    end

    subgraph "cmem.ai Pro (Cloudflare)"
        C[SyncHub Cloudflare Worker] --> E[SyncHub Durable Object]
        E -- "Ordered Log" --> F[Turbopuffer / Vector DB (for Projections)]
    end

    subgraph "Claude App Cloud Session"
        G[Claude App] -- "HTTPS Shim Hooks" --> H(Remote MCP Server)
        H -- "Forward Observations" --> B
        I[mem-search Skill] -- "Query MCP Server" --> H
        H -- "Retrieve Context" --> I
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#fbb,stroke:#333,stroke-width:2px
    style F fill:#fbb,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
```
Title: Cloud Sessions Integration Data Flow
Sources:
- [src/services/sync/CloudSync.ts:1-167]()
- [src/services/sync/SyncClient.ts:1-146]()
- [workers/sync-hub/src/do/SyncHub.ts:1-5]()
- [workers/sync-hub/src/do/SyncHub.ts:198-229]()
- [workers/sync-hub/src/do/SyncHub.ts:187-187]()
- [workers/sync-hub/src/do/SyncHub.ts:28-28]()
- [workers/sync-hub/src/do/SyncHub.ts:2-4]()
- [docs/public/cloud-sync.mdx:60-61]()
- [docs/public/cloud-sync.mdx:62-63]()
- [docs/public/cloud-sync.mdx:72-74]()

## The `mem-search` Skill

The `mem-search` skill is a crucial component of the `cowork` integration, allowing Claude to leverage its persistent memory. While the specific implementation details of `mem-search` are not provided in the given file excerpts, its role is implied by the `skills` entry in `plugin.json` files [claude-mem-cursor/.cursor-plugin/plugin.json:19](), [.grok-plugin/plugin.json:6]().

The `mem-search` skill would enable Claude to:
*   **Query past interactions**: Retrieve relevant observations, facts, and concepts from previous sessions.
*   **Contextual understanding**: Use historical data to better understand current prompts and generate more informed responses.
*   **Problem-solving**: Access solutions or approaches from similar problems encountered in the past.

This skill would interact with the `claude-mem` worker (either local or remote via `CLAUDE_MEM_MCP_URL`) to perform searches against the SQLite and ChromaDB databases, utilizing the search and timeline system described in section 3.5.

### `mem-search` Skill Interaction Diagram

```mermaid
graph TD
    A[Claude App Cloud Session] -->|User Prompt| B(mem-search Skill)
    B -->|Search Query (via MCP)| C(Remote MCP Server)
    C -->|Forward Query| D(claude-mem Worker)
    D -->|Search SessionStore / ChromaDB| E[Persistent Memory (SQLite/ChromaDB)]
    E -->|Search Results| D
    D -->|Return Results| C
    C -->|Return Results (via MCP)| B
    B -->|Inject Context into Claude Prompt| A
```
Title: mem-search Skill Interaction
Sources:
- [claude-mem-cursor/.cursor-plugin/plugin.json:19]()
- [.grok-plugin/plugin.json:6]()
- [claude-mem-cursor/.cursor-plugin/plugin.json:28-29]()

---

# Page: Data Models and Types

# Data Models and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)
- [src/types/database.ts](src/types/database.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts)

</details>



This page documents the core data models, type definitions, and database schemas used throughout `claude-mem`. It serves as a reference for understanding the structure of sessions, observations, summaries, and the underlying system configuration.

For information about database operations and queries, see [Database Layer](#3.4). For details on how these types are used in search functionality, see [Search and Timeline System](#3.5).

---

## Core Data Type Categories

`claude-mem` utilizes several type categories to manage data across the Worker Service, the database, and the AI agent SDK.

| Category | Purpose | Key Interface/Type | Source Module |
|----------|---------|--------------------|---------------|
| **Active Session** | Runtime state of an ongoing observation session | `ActiveSession` | [src/services/worker-types.ts:9-89]() |
| **Pending Messages** | Messages queued for AI processing (Claim-Confirm) | `PendingMessage` | [src/services/worker-types.ts:91-102]() |
| **Database Rows** | Persistence structures for SQLite | `Observation`, `Summary`, `UserPrompt` | [src/services/worker-types.ts:141-185]() |
| **Parsed Agent XML** | Structured data extracted from LLM responses | `ParsedObservation`, `ParsedSummary` | [src/sdk/parser.js:3-4]() |

**Sources:** [src/services/worker-types.ts:1-201](), [src/sdk/parser.js:3-4]()

---

## Session Data Models

### Runtime vs. Persistent Sessions

The system maintains a distinction between the live session state (`ActiveSession`) and the persistent database representation (`DBSession`). The `SessionManager` initializes runtime sessions from the database while managing transient state like `AbortController` and `generatorPromise` [src/services/worker/SessionManager.ts:144-145]().

```mermaid
graph LR
    subgraph "Worker Runtime Space [SessionManager.ts]"
        AS["ActiveSession [src/services/worker-types.ts]"]
        AS --> PM["SessionMessageBuffer [src/services/worker/SessionMessageBuffer.ts]"]
    end

    subgraph "SQLite Storage Space [SessionStore.ts]"
        DS["DBSession table"]
        PM_DB["pending_messages table"]
    end

    AS -- "initialized from" --> DS
    PM -- "Persisted in" --> PM_DB
```
Sources: [src/services/worker/SessionManager.ts:12-18](), [src/services/worker-types.ts:9-89]()

### Session ID Duality
The system tracks two primary identifiers for every session:
1. **`contentSessionId`**: The ID of the user's primary session (e.g., Claude Code session ID) [src/services/worker-types.ts:11]().
2. **`memorySessionId`**: The internal ID assigned by the AI SDK agent, used as a foreign key for observations. This is cleared on worker restart to prevent stale context resume [src/services/worker/SessionManager.ts:105]().

For details, see [Core Types](#5.1).

**Sources:** [src/services/worker/SessionManager.ts:23-166](), [src/services/worker-types.ts:9-89]()

---

## Observation Data Models

### Observation Schema

Observations are structured findings extracted from tool use. The system uses a strict XML schema in prompts to ensure the LLM provides valid `type`, `title`, `facts`, and `concepts` [src/sdk/parser.js:3-4](). The `Observation` interface defines the structure for storing these in the database [src/services/worker-types.ts:141-159]().

```mermaid
erDiagram
    "Observation (SQLite)" {
        integer id PK
        text memory_session_id FK
        text project "Project name"
        text type "discovery | bugfix | refactor | decision"
        text title "Summary title"
        text narrative "Detailed narrative"
        text facts "JSON array of strings"
        text concepts "JSON array of tags"
        text files_read "JSON array"
        text files_modified "JSON array"
        integer prompt_number
        text created_at
        integer created_at_epoch
    }
```
Sources: [src/services/worker-types.ts:141-159]()

### Bridging Logic
The `ResponseProcessor` bridges "Natural Language Space" (LLM XML output) to "Code Entity Space" (Database storage) by parsing raw text into structured `ParsedObservation` objects before calling the `SessionStore` [src/services/worker/agents/ResponseProcessor.ts:3-4](). File evidence (read/modified files) is extracted from `PendingMessage` objects [src/services/worker/agents/ResponseProcessor.ts:41-79]() and rolled up into the session summary [src/services/sqlite/SessionStore.ts:94-113]().

```mermaid
graph TB
    subgraph "Natural Language Space (LLM Output)"
        XML["Raw XML String"]
        P["parseAgentXml() [src/sdk/parser.js]"]
    end

    subgraph "Code Entity Space (System)"
        PO["ParsedObservation [src/sdk/parser.js]"]
        DB["storeObservations() [src/services/sqlite/SessionStore.ts]"]
        Row["Observation Record [src/services/worker-types.ts]"]
        PM["PendingMessage [src/services/worker-types.ts]"]
        EFE["extractObservationFileEvidence() [src/services/worker/agents/ResponseProcessor.ts]"]
        RFL["rollupObservationFileLists() [src/services/sqlite/SessionStore.ts]"]
    end

    XML -- "parsed by" --> P
    P -- "returns" --> PO
    PO -- "stored as" --> Row
    PM -- "processed by" --> EFE
    EFE -- "feeds" --> RFL
    RFL -- "updates" --> Row
    Row -- "persisted in" --> DB
```
Sources: [src/services/worker/agents/ResponseProcessor.ts:3-4](), [src/services/worker/agents/ResponseProcessor.ts:41-79](), [src/services/sqlite/SessionStore.ts:94-113](), [src/services/worker-types.ts:141-159]()

For details, see [Observation Structure](#5.2).

**Sources:** [src/sdk/parser.js:3-4](), [src/services/worker/agents/ResponseProcessor.ts:22-174](), [src/services/worker-types.ts:141-159]()

---

## Summary and Prompt Models

### Session Summaries
Summaries capture high-level intent and technical findings. They are triggered by the `summarize` hook or `MODE SWITCH` markers. The `Summary` interface defines their structure [src/services/worker-types.ts:161-174]().

**Structure:**
- **Request**: The original user intent [src/services/worker-types.ts:166]().
- **Investigated/Learned**: Technical findings and discoveries [src/services/worker-types.ts:167-168]().
- **Next Steps**: Future actions and notes [src/services/worker-types.ts:169-171]().

### User Prompts
Individual user prompts are tracked in the `user_prompts` table to provide chronological anchors for context injection and to deduplicate incoming messages. The `UserPrompt` interface defines their structure [src/services/worker-types.ts:176-185]().

For details, see [Summary and Prompt Models](#5.3).

**Sources:** [src/services/worker-types.ts:161-185](), [src/sdk/parser.js:3-4]()

---

## Mode System

The behavior of the observation extraction and context generation is governed by the `ModeConfig`. Modes define the available `observation_types` and the specific prompt templates used by the AI agents.

**Key Components:**
- **`observation_types`**: Defines valid categories (e.g., `bugfix`, `discovery`).
- **Prompt Templates**: Mode-specific system identity and role definitions.

For details, see [Mode System](#5.4).

**Sources:** [src/services/worker-service.ts:1-145]() (indirectly, as modes influence worker behavior)

---

## Telemetry Data Models

`claude-mem` includes an anonymous telemetry system with a strict whitelist scrubber.

**Privacy Controls:**
- **Whitelisted Keys**: Only specific keys like `duration_ms`, `outcome`, and `model` are permitted.
- **Redaction**: All user content (prompts, paths, project names) is dropped before transmission.

**Sources:** [src/services/worker-service.ts:28-29]() (telemetry initialization), [src/services/worker/http/routes/SessionRoutes.ts:23]() (telemetry capture)

---

# Page: Core Types

# Core Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)
- [src/types/database.ts](src/types/database.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts)

</details>



## Purpose and Scope

This page documents the fundamental TypeScript types and interfaces that define data structures throughout the `claude-mem` system. These types fall into three main categories: **in-memory session state** (`ActiveSession`), **message queue structures** (`PendingMessage` and its variants), and **database record types** (`Observation`, `Summary`, `UserPrompt`, `DBSession`).

The system maintains a dual-state architecture: ephemeral in-memory state for active agent generators and persistent SQLite records for queueing and long-term memory storage.

**Sources:** [src/services/worker-types.ts:1-200]()

---

## Type Categories Overview

The following diagram maps natural language concepts to the specific code entities used to represent them within the system.

**Code Entity Mapping**
```mermaid
graph TB
    subgraph "In-Memory Session State"
        ActiveSession["ActiveSession"]
        ConversationMessage["ConversationMessage"]
    end
    
    subgraph "Message Queue Types"
        PendingMessage["PendingMessage"]
        PendingMessageWithId["PendingMessageWithId"]
        ObservationData["ObservationData"]
    end
    
    subgraph "Database Record Types"
        DBSession["DBSession (sdk_sessions table)"]
        Observation["Observation (observations table)"]
        Summary["Summary (session_summaries table)"]
        UserPrompt["UserPrompt (user_prompts table)"]
        ObservationRecord["ObservationRecord (from database.ts)"]
        SessionSummaryRecord["SessionSummaryRecord (from database.ts)"]
        UserPromptRecord["UserPromptRecord (from database.ts)"]
        LatestPromptResult["LatestPromptResult (from database.ts)"]
    end
    
    subgraph "Supporting Types"
        SSEEvent["SSEEvent"]
        PaginatedResult["PaginatedResult&lt;T&gt;"]
    end
    
    ActiveSession -->|"contains"| ConversationMessage
    ActiveSession -->|"persists to"| DBSession
    PendingMessage -->|"extends to"| PendingMessageWithId
    ObservationData -->|"becomes"| PendingMessage
    PendingMessageWithId -->|"yields"| Observation
    ActiveSession -->|"tracks"| PendingMessageWithId

    ObservationRecord --"DB Row Type"--> Observation
    SessionSummaryRecord --"DB Row Type"--> Summary
    UserPromptRecord --"DB Row Type"--> UserPrompt
    LatestPromptResult --"DB Row Type"--> UserPrompt
```

**Sources:** [src/services/worker-types.ts:1-200](), [src/services/worker/SessionManager.ts:11-11](), [src/types/database.ts:26-77]()

---

## Session Types

### ActiveSession

`ActiveSession` represents the in-memory state of an active memory agent session. The worker service maintains a map of these objects in `SessionManager` to track ongoing processing [src/services/worker/SessionManager.ts:13-13]().

**Key Characteristics:**
- **Session ID Duality**: Contains both `contentSessionId` (the user's observed session) and `memorySessionId` (the memory agent's internal session for SDK resume) [src/services/worker-types.ts:11-12]().
- **Stale Detection**: `lastGeneratorActivity` tracks the last time the generator made progress to prevent queue stalls [src/services/worker-types.ts:56-56]().
- **Recovery Thresholds**: `consecutiveInvalidOutputs` tracks non-XML responses to trigger session respawns if the agent becomes "poisoned" [src/services/worker-types.ts:37-37](). `consecutiveContextOverflows` specifically tracks "prompt too long" rejections to drive conversation recycling [src/services/worker-types.ts:45-45]().
- **Subagent Support**: `pendingAgentId` and `pendingAgentType` allow observations to be attributed to specific subagents carrying context from the message buffer [src/services/worker-types.ts:58-59]().
- **Cost and Usage Tracking**: `lastUsage` and `lastResultTotalCostUsd` store finalized token counts and costs from provider responses [src/services/worker-types.ts:65-65](), [src/services/worker-types.ts:82-82]().
- **Telemetry State**: `lastGeneratorSource` and `pendingCompressionEvent` track metadata for `observer_turn_rollup` events [src/services/worker-types.ts:67-67](), [src/services/worker-types.ts:77-77]().

**Type Definition:**

| Field | Type | Purpose |
|-------|------|---------|
| `sessionDbId` | `number` | Primary key from `sdk_sessions` table [src/services/worker-types.ts:10-10]() |
| `contentSessionId` | `string` | User's Claude Code session ID being observed [src/services/worker-types.ts:11-11]() |
| `memorySessionId` | `string \| null` | Memory agent's session ID for SDK resume [src/services/worker-types.ts:12-12]() |
| `project` | `string` | Project name from workspace directory [src/services/worker-types.ts:13-13]() |
| `platformSource` | `string` | Source platform (e.g., 'claude', 'cursor') [src/services/worker-types.ts:14-14]() |
| `userPrompt` | `string` | Current user prompt text [src/services/worker-types.ts:15-15]() |
| `abortController` | `AbortController` | Controls subprocess termination [src/services/worker-types.ts:16-16]() |
| `generatorPromise` | `Promise<void> \| null` | Active generator task [src/services/worker-types.ts:17-17]() |
| `lastPromptNumber` | `number` | Current prompt number [src/services/worker-types.ts:18-18]() |
| `conversationHistory` | `ConversationMessage[]` | Shared context for provider switching [src/services/worker-types.ts:24-24]() |
| `currentProvider` | `'claude' \| 'gemini' \| 'openrouter' \| null` | Active AI provider [src/services/worker-types.ts:25-25]() |
| `consecutiveInvalidOutputs` | `number` | Counter for non-XML agent responses [src/services/worker-types.ts:37-37]() |
| `consecutiveContextOverflows` | `number` | Counter for "prompt too long" rejections [src/services/worker-types.ts:45-45]() |
| `abortReason` | `string \| null` | Why a generator stopped (idle, shutdown, quota, etc.) [src/services/worker-types.ts:60-60]() |

**Sources:** [src/services/worker-types.ts:9-89](), [src/services/worker/SessionManager.ts:135-160]()

---

### ConversationMessage

Provider-agnostic conversation message used to maintain shared history across Claude ↔ Gemini ↔ OpenRouter provider switches [src/services/worker-types.ts:4-7]().

```typescript
export interface ConversationMessage {
  role: 'user' | 'assistant';
  content: string;
}
```

**Sources:** [src/services/worker-types.ts:4-7]()

---

### DBSession

Database representation of a session, stored in the `sdk_sessions` table [src/services/worker-types.ts:187-199]().

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `number` | Primary key [src/services/worker-types.ts:188-188]() |
| `content_session_id` | `string` | User's session ID [src/services/worker-types.ts:189-189]() |
| `project` | `string` | Project name [src/services/worker-types.ts:190-190]() |
| `platform_source` | `string` | Source platform [src/services/worker-types.ts:191-191]() |
| `user_prompt` | `string` | Initial user prompt [src/services/worker-types.ts:192-192]() |
| `memory_session_id` | `string \| null` | Agent's session ID [src/services/worker-types.ts:193-193]() |
| `status` | `'active' \| 'completed' \| 'failed'` | Lifecycle state [src/services/worker-types.ts:194-194]() |
| `started_at` | `string` | ISO timestamp when session started [src/services/worker-types.ts:195-195]() |
| `started_at_epoch` | `number` | Epoch milliseconds when session started [src/services/worker-types.ts:196-196]() |
| `completed_at` | `string \| null` | ISO timestamp when session completed [src/services/worker-types.ts:197-197]() |
| `completed_at_epoch` | `number \| null` | Epoch milliseconds when session completed [src/services/worker-types.ts:198-198]() |

**Sources:** [src/services/worker-types.ts:187-199]()

---

## Message Queue Types

### PendingMessage

Represents a message in the in-memory queue before it is persisted or during hook transmission [src/services/worker-types.ts:91-102]().

```typescript
export interface PendingMessage {
  type: 'observation' | 'summarize';
  tool_name?: string;
  tool_input?: any;
  tool_response?: any;
  prompt_number?: number;
  cwd?: string;
  last_assistant_message?: string;
  agentId?: string;
  agentType?: string;
  toolUseId?: string;
}
```

**Sources:** [src/services/worker-types.ts:91-102]()

---

### PendingMessageWithId

Extended version of `PendingMessage` with database tracking fields used by the queue processor to implement the claim-confirm pattern [src/services/worker-types.ts:104-107]().

```typescript
export interface PendingMessageWithId extends PendingMessage {
  _persistentId: number;        // Database row ID from pending_messages
  _originalTimestamp: number;   // Original epoch when message was queued
}
```

**Sources:** [src/services/worker-types.ts:104-107]()

---

## Database Record Types

### Observation

Database record from the `observations` table, representing a structured memory entry [src/services/worker-types.ts:141-158](). This type is a more detailed representation than `ObservationRecord` from `src/types/database.ts` [src/types/database.ts:26-38](), which is a subset used for specific database operations.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `number` | Primary key [src/services/worker-types.ts:142-142]() |
| `memory_session_id` | `string` | FK to `sdk_sessions.memory_session_id` [src/services/worker-types.ts:143-143]() |
| `project` | `string` | Project name [src/services/worker-types.ts:144-144]() |
| `merged_into_project` | `string \| null` | Project into which this observation was merged [src/services/worker-types.ts:145-145]() |
| `platform_source` | `string` | Source platform [src/services/worker-types.ts:146-146]() |
| `type` | `string` | Observation type (e.g., "decision", "bugfix") [src/services/worker-types.ts:147-147]() |
| `title` | `string` | Short summary of the observation [src/services/worker-types.ts:148-148]() |
| `subtitle` | `string \| null` | Secondary title [src/services/worker-types.ts:149-149]() |
| `text` | `string \| null` | Full text content of the observation [src/services/worker-types.ts:150-150]() |
| `narrative` | `string \| null` | Natural language description [src/services/worker-types.ts:151-151]() |
| `facts` | `string \| null` | Discrete facts extracted [src/services/worker-types.ts:152-152]() |
| `concepts` | `string \| null` | Semantic tags or concepts [src/services/worker-types.ts:153-153]() |
| `files_read` | `string \| null` | JSON array of files read [src/services/worker-types.ts:154-154]() |
| `files_modified` | `string \| null` | JSON array of files modified [src/services/worker-types.ts:155-155]() |
| `prompt_number` | `number` | The prompt number this observation relates to [src/services/worker-types.ts:156-156]() |
| `created_at` | `string` | ISO timestamp of creation [src/services/worker-types.ts:157-157]() |
| `created_at_epoch` | `number` | Epoch milliseconds of creation [src/services/worker-types.ts:158-158]() |

**Sources:** [src/services/worker-types.ts:141-158]()

---

### ObservationRecord

A simplified interface for `observations` table rows, primarily used for internal database operations and schema migrations [src/types/database.ts:26-38]().

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `number` | Primary key [src/types/database.ts:27-27]() |
| `memory_session_id` | `string` | FK to `sdk_sessions.memory_session_id` [src/types/database.ts:28-28]() |
| `project` | `string` | Project name [src/types/database.ts:29-29]() |
| `text` | `string \| null` | Full text content [src/types/database.ts:30-30]() |
| `type` | `'decision' \| 'bugfix' \| 'feature' \| 'refactor' \| 'discovery' \| 'change'` | Observation type [src/types/database.ts:31-31]() |
| `created_at` | `string` | ISO timestamp of creation [src/types/database.ts:32-32]() |
| `created_at_epoch` | `number` | Epoch milliseconds of creation [src/types/database.ts:33-33]() |
| `title` | `string?` | Short summary [src/types/database.ts:34-34]() |
| `concept` | `string?` | Semantic tag [src/types/database.ts:35-35]() |
| `prompt_number` | `number?` | The prompt number [src/types/database.ts:36-36]() |
| `discovery_tokens` | `number?` | Tokens used for discovery [src/types/database.ts:37-37]() |

**Sources:** [src/types/database.ts:26-38]()

---

### Summary

Database record from the `session_summaries` table, representing a summary of a session [src/services/worker-types.ts:161-174]().

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `number` | Primary key [src/services/worker-types.ts:162-162]() |
| `session_id` | `string` | The `memory_session_id` this summary belongs to [src/services/worker-types.ts:163-163]() |
| `project` | `string` | Project name [src/services/worker-types.ts:164-164]() |
| `platform_source` | `string` | Source platform [src/services/worker-types.ts:165-165]() |
| `request` | `string \| null` | The initial request for the session [src/services/worker-types.ts:166-166]() |
| `investigated` | `string \| null` | What was investigated [src/services/worker-types.ts:167-167]() |
| `learned` | `string \| null` | What was learned [src/services/worker-types.ts:168-168]() |
| `completed` | `string \| null` | What was completed [src/services/worker-types.ts:169-169]() |
| `next_steps` | `string \| null` | Next steps identified [src/services/worker-types.ts:170-170]() |
| `notes` | `string \| null` | Additional notes [src/services/worker-types.ts:171-171]() |
| `created_at` | `string` | ISO timestamp of creation [src/services/worker-types.ts:172-172]() |
| `created_at_epoch` | `number` | Epoch milliseconds of creation [src/services/worker-types.ts:173-173]() |

**Sources:** [src/services/worker-types.ts:161-174]()

---

### SessionSummaryRecord

A simplified interface for `session_summaries` table rows, used for internal database operations and schema migrations [src/types/database.ts:40-53](). This type includes `discovery_tokens` and `prompt_number` which are sometimes added to the table in later migrations [tests/sqlite/session-store-v7-rebuild-keeps-columns.test.ts:87-88]().

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `number` | Primary key [src/types/database.ts:41-41]() |
| `memory_session_id` | `string` | FK to `sdk_sessions.memory_session_id` [src/types/database.ts:42-42]() |
| `project` | `string` | Project name [src/types/database.ts:43-43]() |
| `request` | `string \| null` | The initial request [src/types/database.ts:44-44]() |
| `investigated` | `string \| null` | What was investigated [src/types/database.ts:45-45]() |
| `learned` | `string \| null` | What was learned [src/types/database.ts:46-46]() |
| `completed` | `string \| null` | What was completed [src/types/database.ts:47-47]() |
| `next_steps` | `string \| null` | Next steps identified [src/types/database.ts:48-48]() |
| `notes` | `string \| null` | Additional notes [src/services/sqlite/SessionStore.ts:133-133]() |
| `created_at` | `string` | ISO timestamp of creation [src/types/database.ts:49-49]() |
| `created_at_epoch` | `number` | Epoch milliseconds of creation [src/types/database.ts:50-50]() |
| `prompt_number` | `number?` | The prompt number this summary relates to [src/types/database.ts:51-51]() |
| `discovery_tokens` | `number?` | Tokens used for discovery [src/types/database.ts:52-52]() |

**Sources:** [src/types/database.ts:40-53](), [src/services/sqlite/SessionStore.ts:125-137]()

---

### UserPrompt

Database record from the `user_prompts` table, tracking user input [src/services/worker-types.ts:176-185]().

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `number` | Primary key [src/services/worker-types.ts:177-177]() |
| `content_session_id` | `string` | User's session ID [src/services/worker-types.ts:178-178]() |
| `project` | `string` | Project name [src/services/worker-types.ts:179-179]() |
| `platform_source` | `string` | Source platform [src/services/worker-types.ts:180-180]() |
| `prompt_number` | `number` | The prompt number [src/services/worker-types.ts:181-181]() |
| `prompt_text` | `string` | The full text of the user's prompt [src/services/worker-types.ts:182-182]() |
| `created_at` | `string` | ISO timestamp of creation [src/services/worker-types.ts:183-183]() |
| `created_at_epoch` | `number` | Epoch milliseconds of creation [src/services/worker-types.ts:184-184]() |

**Sources:** [src/services/worker-types.ts:176-185]()

---

### UserPromptRecord

A simplified interface for `user_prompts` table rows, used for internal database operations [src/types/database.ts:55-65]().

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `number` | Primary key [src/types/database.ts:56-56]() |
| `session_db_id` | `number \| null` | FK to `sdk_sessions.id` [src/types/database.ts:57-57]() |
| `content_session_id` | `string` | User's session ID [src/types/database.ts:58-58]() |
| `prompt_number` | `number` | The prompt number [src/types/database.ts:59-59]() |
| `prompt_text` | `string` | The full text of the user's prompt [src/types/database.ts:60-60]() |
| `project` | `string?` | Project name [src/types/database.ts:61-61]() |
| `platform_source` | `string?` | Source platform [src/types/database.ts:62-62]() |
| `created_at` | `string` | ISO timestamp of creation [src/types/database.ts:63-63]() |
| `created_at_epoch` | `number` | Epoch milliseconds of creation [src/types/database.ts:64-64]() |

**Sources:** [src/types/database.ts:55-65]()

---

### LatestPromptResult

Interface for the result of querying the latest user prompt, combining fields from `sdk_sessions` and `user_prompts` [src/types/database.ts:67-77]().

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `number` | Primary key of the `user_prompts` record [src/types/database.ts:68-68]() |
| `session_db_id` | `number \| null` | FK to `sdk_sessions.id` [src/types/database.ts:69-69]() |
| `content_session_id` | `string` | User's session ID [src/types/database.ts:70-70]() |
| `memory_session_id` | `string` | Agent's session ID [src/types/database.ts:71-71]() |
| `project` | `string` | Project name [src/types/database.ts:72-72]() |
| `platform_source` | `string` | Source platform [src/types/database.ts:73-73]() |
| `prompt_number` | `number` | The prompt number [src/types/database.ts:74-74]() |
| `prompt_text` | `string` | The full text of the user's prompt [src/types/database.ts:75-75]() |
| `created_at_epoch` | `number` | Epoch milliseconds of creation [src/types/database.ts:76-76]() |

**Sources:** [src/types/database.ts:67-77]()

---

## Data Flow and Persistence

The following diagram bridges the logical flow of messages from ingestion to permanent storage, highlighting the specific code entities involved.

**Data Flow Entity Mapping**
```mermaid
graph LR
    subgraph "Ingestion (HTTP)"
        ObsData["ObservationData"]
        SessRoutes["SessionRoutes.ts"]
    end
    
    subgraph "Queue (SQLite)"
        SessMgr["SessionManager.ts"]
        Buff["SessionMessageBuffer.ts"]
        PendingMessagesTable["pending_messages (SQLite table)"]
    end
    
    subgraph "Processing (Worker)"
        Agent["ClaudeProvider / GeminiProvider / OpenRouterProvider"]
        PMId["PendingMessageWithId"]
    end
    
    subgraph "Storage (SQLite)"
        RespProc["ResponseProcessor.ts"]
        SStore["SessionStore.ts"]
        ObsRec["Observation (observations table)"]
        SumRec["Summary (session_summaries table)"]
    end
    
    ObsData --> SessRoutes
    SessRoutes -->|"queueObservation() [src/services/worker/http/routes/SessionRoutes.ts:300-300]()"| SessMgr
    SessMgr -->|"enqueue() [src/services/worker/SessionManager.ts:169-169]()"| Buff
    Buff -->|"persist to"| PendingMessagesTable
    PendingMessagesTable -->|"claimNextMessage() [src/services/worker/SessionManager.ts:189-191]()"| PMId
    PMId --> Agent
    Agent -->|"processAgentResponse() [src/services/worker/agents/ResponseProcessor.ts:26-26]()"| RespProc
    RespProc -->|"storeObservations() / storeSummary() [src/services/worker/agents/ResponseProcessor.ts:500-500]()"| SStore
    SStore --> ObsRec
    SStore --> SumRec
```

**Key Data Flow Stages:**
1. **Ingestion**: `SessionRoutes` receives `ObservationData` via HTTP hooks [src/services/worker/http/routes/SessionRoutes.ts:4-4]().
2. **Queueing**: `SessionManager` uses `SessionMessageBuffer` to enqueue `PendingMessage` objects, which are then persisted to the `pending_messages` SQLite table [src/services/worker/SessionManager.ts:13-13](), [src/services/worker/SessionManager.ts:169-169](), [src/services/sqlite/SessionStore.ts:191-191]().
3. **Claiming**: The agent provider claims messages from the `pending_messages` table, transforming them into `PendingMessageWithId` for processing [src/services/worker/SessionManager.ts:189-191]().
4. **Finalization**: `ResponseProcessor` parses agent XML and calls `SessionStore.storeObservations()` or `SessionStore.storeSummary()` to persist the final `Observation` or `Summary` record to their respective SQLite tables [src/services/worker/agents/ResponseProcessor.ts:26-26](), [src/services/sqlite/SessionStore.ts:200-200]().

**Sources:** [src/services/worker/SessionManager.ts:151-181](), [src/services/worker/agents/ResponseProcessor.ts:22-144](), [src/services/worker-types.ts:81-90](), [src/services/sqlite/SessionStore.ts:191-191]()

---

# Page: Observation Structure

# Observation Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/sqlite/observations/files.js](plugin/sqlite/observations/files.js)
- [src/services/sqlite/SessionSearch.ts](src/services/sqlite/SessionSearch.ts)
- [src/services/sqlite/types.ts](src/services/sqlite/types.ts)

</details>



Observations are the core data model in `claude-mem`, capturing structured knowledge extracted from AI tool usage. Each observation contains hierarchical fields (title, narrative, facts, concepts, files) stored in SQLite and indexed in ChromaDB for semantic search.

This page documents the observation schema across three representations: in-memory (`ParsedObservation`), database (`observations` table), and vector store (ChromaDB documents).

---

## Field Hierarchy

Observations use a hierarchical structure where each field serves a specific retrieval purpose. The system uses a specific set of XML tags to prompt the AI agent to fill these fields during the generation process [plugin/scripts/context-generator.cjs:1-5]().

| Field | Type | Purpose | XML Tag |
|-------|------|---------|---------|
| `type` | `string` | Categorization (discovery/bugfix/refactor/etc) | `<type>` |
| `title` | `string` | Short heading for index display | `<title>` |
| `subtitle` | `string \| null` | Context qualifier or location | `<subtitle>` |
| `narrative` | `string \| null` | Prose explanation of the "why" and "how" | `<narrative>` |
| `facts` | `string[]` | Atomic, verifiable technical discoveries | `<facts><fact>...</fact></facts>` |
| `concepts` | `string[]` | Abstract searchable tags or system names | `<concepts><concept>...</concept></concepts>` |
| `files_read` | `string[]` | Input file paths inspected | `<files_read><file>...</file></files_read>` |
| `files_modified` | `string[]` | Output file paths changed | `<files_modified><file>...</file></files_modified>` |

**Sources:**
- [src/services/sqlite/types.ts:7-7]()
- [src/services/worker/agents/ResponseProcessor.ts:41-48]()

---

## Data Integrity and Deduplication

To prevent memory pollution, `claude-mem` implements a **content-hash deduplication** strategy. This ensures that if an agent reports the same finding multiple times, only one record is persisted.

### Deduplication Logic
- **Hash Generation**: A SHA-256 hash is generated from the content to uniquely identify the observation [src/services/sqlite/SessionStore.ts:15-15]().
- **Database Enforcement**: The `observations` table includes a `UNIQUE` index on the `content_hash` column to prevent duplicate entries [src/services/sqlite/SessionStore.ts:103-103]().
- **Conflict Handling**: During insertion, the `storeObservations` method uses the hash to ensure uniqueness [src/services/worker/agents/ResponseProcessor.ts:126-135]().

### Project Context Guard
Every observation is associated with a `project` [src/services/sqlite/types.ts:5-5](). If a project context is not explicitly provided, it is derived from the environment to ensure observations are correctly scoped for future retrieval [src/services/worker/http/routes/SessionRoutes.ts:19-19]().

**Sources:**
- [src/services/sqlite/SessionStore.ts:15-103]()
- [src/services/worker/agents/ResponseProcessor.ts:118-144]()

---

## Database Schema: `observations` Table

The `observations` table in SQLite is the primary source of truth for structured history. The schema supports hierarchical fields and metadata for session tracking.

| Column | SQL Type | Constraints |
|--------|----------|-------------|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` [src/services/sqlite/types.ts:3-3]() |
| `memory_session_id` | `TEXT` | `NOT NULL, REFERENCES sdk_sessions` [src/services/sqlite/types.ts:4-4]() |
| `project` | `TEXT` | `NOT NULL` [src/services/sqlite/types.ts:5-5]() |
| `text` | `TEXT` | `NULLABLE` (Original raw text) [src/services/sqlite/types.ts:6-6]() |
| `type` | `TEXT` | `NOT NULL` [src/services/sqlite/types.ts:7-7]() |
| `title` | `TEXT` | `NULLABLE` [src/services/sqlite/types.ts:8-8]() |
| `subtitle` | `TEXT` | `NULLABLE` [src/services/sqlite/types.ts:9-9]() |
| `facts` | `TEXT` | `NULLABLE` (JSON string of facts) [src/services/sqlite/types.ts:10-10]() |
| `narrative` | `TEXT` | `NULLABLE` [src/services/sqlite/types.ts:11-11]() |
| `concepts` | `TEXT` | `NULLABLE` (JSON string of concepts) [src/services/sqlite/types.ts:12-12]() |
| `files_read` | `TEXT` | `NULLABLE` (JSON string of file paths) [src/services/sqlite/types.ts:13-13]() |
| `files_modified` | `TEXT` | `NULLABLE` (JSON string of file paths) [src/services/sqlite/types.ts:14-14]() |
| `prompt_number` | `INTEGER` | `NULLABLE` [src/services/sqlite/types.ts:15-15]() |
| `discovery_tokens` | `INTEGER` | `NOT NULL` [src/services/sqlite/types.ts:16-16]() |
| `created_at` | `TEXT` | `NOT NULL` [src/services/sqlite/types.ts:17-17]() |
| `created_at_epoch` | `INTEGER` | `NOT NULL` [src/services/sqlite/types.ts:18-18]() |
| `content_hash` | `TEXT` | `UNIQUE` [src/services/sqlite/SessionStore.ts:97-97]() |

The `files_read` and `files_modified` columns store JSON arrays of file paths. The `parseFileList` utility function [plugin/sqlite/observations/files.js:12-12]() is used to deserialize these strings into arrays of paths for programmatic access.

**Sources:**
- [src/services/sqlite/SessionStore.ts:84-111]()
- [src/services/sqlite/types.ts:2-19]()
- [plugin/sqlite/observations/files.js:12-12]()

---

## Observation Storage Pipeline

The processing of an observation follows a flow from capturing tool output to final storage and vector indexing.

### Storage Flow (Natural Language to Code Entity)

The following diagram maps the logical flow of storing an observation to the specific code entities involved.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Obs["'Fixed a bug in the auth middleware'"]
    end

    subgraph "Code Entity Space"
        Prompt["ClaudeProvider.ts: buildObservationPrompt()"]
        Parser["ResponseProcessor.ts: parseAgentXml()"]
        SStore["SessionStore.ts: storeObservations()"]
        SManager["SessionManager.ts: queueObservation()"]
    end

    NL_Obs --> Prompt
    Prompt -- "XML Content" --> Parser
    Parser -- "ParsedObservation" --> SStore
    
    subgraph "Persistence Layer"
        SManager -- "Enqueue" --> Buffer["SessionMessageBuffer.ts"]
        SStore -- "SQL Insert" --> DB[("SQLite: observations")]
        SStore -- "Sync" --> Vector[("ChromaDB")]
    end
```

**Sources:**
- [src/services/worker/agents/ResponseProcessor.ts:22-90]()
- [src/services/worker/SessionManager.ts:151-181]()
- [src/services/sqlite/SessionStore.ts:125-135]()

---

## XML Parsing and Normalization

The `parseAgentXml` function (invoked by the response processor) converts the AI's XML response into structured objects [src/services/worker/agents/ResponseProcessor.ts:41-41]().

### Field Extraction
The parser isolates fields like `<type>`, `<title>`, and `<narrative>`. It also handles array-based fields such as `<facts>` and `<concepts>` by extracting child elements.

### Validation and Type Checking
The system validates the observation `type` against the active mode's allowed types. If a type is invalid or missing, it defaults to a fallback type defined in the `ModeManager` [src/services/worker/ClaudeProvider.ts:11-11]().

### Cleaning
To maintain high-quality data, the processor automatically removes internal memory tags and protocol payloads before final storage [src/services/worker/http/routes/SessionRoutes.ts:7-7]().

**Sources:**
- [src/services/worker/agents/ResponseProcessor.ts:41-90]()
- [src/services/worker/http/routes/SessionRoutes.ts:4-16]()

---

## Vector Store Mapping

Observations are indexed into ChromaDB to enable semantic retrieval. The following diagram illustrates how SQLite records are mapped to vector documents.

```mermaid
graph LR
    subgraph "SQLite Observation Row"
        ObsRow["ObservationRow<br/>id: 123<br/>memory_session_id: 'abc'<br/>project: 'my-project'<br/>type: 'refactor'<br/>title: 'Refactored Queue'<br/>narrative: 'Changed to async...'<br/>facts: '["Fact 1", "Fact 2"]'<br/>concepts: '["Queueing", "Async"]'<br/>files_read: '["src/queue.ts"]'<br/>files_modified: '["src/queue.ts"]'"]
    end

    subgraph "Search Infrastructure"
        RProcessor["ResponseProcessor.ts: processAgentResponse()"]
        ChromaSync["ChromaSync.ts: syncObservations()"]
        SessionSearch["SessionSearch.ts: searchObservations()"]
    end

    subgraph "ChromaDB Document"
        ChromaDoc["ChromaDB Document<br/>id: 'obs-123'<br/>content: 'Title: Refactored Queue. Narrative: Changed to async... Fact 1. Fact 2.'<br/>metadata: {<br/>  project: 'my-project',<br/>  type: 'refactor',<br/>  concepts: ['Queueing', 'Async'],<br/>  files: ['src/queue.ts'],<br/>  memory_session_id: 'abc'<br/>}"]
    end

    ObsRow -- "Processed by" --> RProcessor
    RProcessor -- "Triggers" --> ChromaSync
    ChromaSync -- "Creates/Updates" --> ChromaDoc
    SessionSearch -- "Queries" --> ChromaDoc
```

**Sources:**
- [src/services/worker/agents/ResponseProcessor.ts:107-144]()
- [src/services/sqlite/types.ts:2-19]()
- [src/services/sqlite/SessionSearch.ts:78-87]()
- [src/services/sqlite/SessionSearch.ts:154-173]()

---

# Page: Summary and Prompt Models

# Summary and Prompt Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sdk/parser.ts](src/sdk/parser.ts)
- [src/sdk/prompts.ts](src/sdk/prompts.ts)
- [tests/sdk/parse-summary.test.ts](tests/sdk/parse-summary.test.ts)
- [tests/sdk/parser.test.ts](tests/sdk/parser.test.ts)
- [tests/sdk/pg-isolation.ts](tests/sdk/pg-isolation.ts)
- [tests/sdk/prompts.test.ts](tests/sdk/prompts.test.ts)
- [tests/sqlite/session-store-prompts.test.ts](tests/sqlite/session-store-prompts.test.ts)
- [tests/worker/session-manager-null-prompt.test.ts](tests/worker/session-manager-null-prompt.test.ts)

</details>



This document describes the data models for **session summaries** and **user prompts** stored in SQLite. Session summaries capture what was accomplished during a completed session, while user prompts track each user message submitted during a session. For observation data models, see [Observation Structure](5.2). For core session types, see [Core Types](5.1).

---

## Session Summary Model

The `session_summaries` table (and its corresponding TypeScript interfaces) stores structured summaries generated when a session completes or reaches a checkpoint. Each summary provides a narrative of what was requested, investigated, learned, and accomplished.

### Summary Data Structures

The system uses several interfaces to represent summary data depending on whether it is being parsed from XML, stored in the database, or retrieved for display.

**ParsedSummary (SDK Level)**
Used when the AI Agent's XML response is first decoded by the `parseAgentXml` function [src/sdk/parser.ts:41-85]().
- `request`: What the user originally asked for [src/sdk/parser.ts:27]().
- `investigated`: What was explored during the session [src/sdk/parser.ts:28]().
- `learned`: Key findings and insights [src/sdk/parser.ts:29]().
- `completed`: What was actually accomplished [src/sdk/parser.ts:30]().
- `next_steps`: Recommended follow-up actions [src/sdk/parser.ts:31]().
- `notes`: Additional notes or context [src/sdk/parser.ts:32]().
- `skipped`: Boolean indicating if the agent explicitly used `<skip_summary />` [src/sdk/parser.ts:33]().
- `skip_reason`: Optional reason provided in the skip tag [src/sdk/parser.ts:34]().

Sources: [src/sdk/parser.ts:26-35](), [src/sdk/parser.ts:41-85]()

### Schema and Entity Mapping

The relationship between sessions and summaries is managed via the `memory_session_id` as the primary join key in the underlying database operations.

**Natural Language to Code Entity Space**
```mermaid
erDiagram
    "SDKSession" ||--o{ "UserPrompt" : "tracks"
    "SDKSession" ||--o{ "SessionSummary" : "finalizes_with"
    
    "SDKSession" {
        INTEGER id PK
        TEXT content_session_id UK "claude-code session ID"
        TEXT memory_session_id UK "durable ID across restarts"
        TEXT project "Working directory name"
    }
    
    "SessionSummary" {
        INTEGER id PK
        TEXT session_id FK "Maps to memory_session_id"
        TEXT request "User goal"
        TEXT investigated "Paths explored"
        TEXT learned "Insights found"
        TEXT completed "Final outcome"
        INTEGER created_at_epoch
    }

    "UserPrompt" {
        INTEGER id PK
        TEXT content_session_id FK "Maps to sdk_sessions.content_session_id"
        INTEGER prompt_number "Sequence in session"
        TEXT prompt_text "Raw user message"
    }
```

Sources: [src/sdk/prompts.ts:16-22](), [src/sdk/parser.ts:26-35]()

---

## User Prompt Model

The `user_prompts` table tracks every user message submitted during a session. This enables associating observations with specific prompts and searching historical user requests.

### Deduplication Logic
The system implements a deduplication window defined by `USER_PROMPT_DEDUPE_WINDOW_MS`. This prevents UI clutter and redundant processing from rapid retries or hook re-executions.

The `SessionStore` uses `findRecentDuplicateUserPrompt` to check for identical prompt text within this window for a specific session [tests/sqlite/session-store-prompts.test.ts:110-120](). Before comparison, oversized prompts are normalized/truncated to `MAX_STORED_PROMPT_CHARS` [tests/sqlite/session-store-prompts.test.ts:45-55]().

### Prompt Pagination
When retrieving prompts for the UI, the `PaginationHelper` automatically hides older duplicates within the same session, ensuring only the most recent instance of a repeated prompt is displayed.

Sources: [tests/sqlite/session-store-prompts.test.ts:110-120](), [tests/sqlite/session-store-prompts.test.ts:45-55]()

---

## Prompt Generation and Parsing

The system uses specific templates and logic to request and process summaries from the AI Agent.

### Summary Prompt Generation
The `buildSummaryPrompt` function constructs the request sent to the AI. It includes a critical `SUMMARY_MODE_MARKER` ("MODE SWITCH: PROGRESS SUMMARY") [src/sdk/prompts.ts:5]() and strictly enforces the use of `<summary>` root tags instead of `<observation>` tags to prevent protocol violations.

### Observation Prompt Truncation
To prevent oversized tool outputs (e.g., reading a massive log file) from blowing the context window, `truncateObservationField` elides the middle of `tool_input` and `tool_output` [src/sdk/prompts.ts:138-140]().
- **Budget:** 16,000 characters per field [src/sdk/prompts.ts:138]().
- **Strategy:** 60% Head, 30% Tail, with an explicit `<elided />` marker in the middle [src/sdk/prompts.ts:139-140]().

### Image Payload Stripping
To prevent large base64 image payloads from consuming excessive context tokens, the `stripImagePayloads` function removes them from tool outputs before prompt construction [src/sdk/prompts.ts:171-209](). This is crucial for tools that generate screenshots or other image data. The stripped content is replaced with an explicit marker indicating that image data was withheld [src/sdk/prompts.ts:165-169]().

### XML Parsing Logic
The `parseAgentXml` function acts as the primary gateway for interpreting agent output [src/sdk/parser.ts:41]().

- **Skip Detection:** It checks for `<skip_summary reason="..."/>` to allow agents to bypass summarization [src/sdk/parser.ts:48-64]().
- **Root Tag Branching:** It detects if the root is `observation` or `summary` and routes to `parseObservationBlocks` or `parseSummaryBlock` respectively [src/sdk/parser.ts:66-84]().
- **Validation:** A summary is rejected if it contains no sub-tags (e.g., `<request>`, `<learned>`), preventing false positives from prose [src/sdk/parser.ts:192-193]().

Sources: [src/sdk/prompts.ts:5-209](), [src/sdk/parser.ts:41-85](), [src/sdk/parser.ts:192-193]()

---

## Prompt Number Tracking

Both observations and summaries are associated with specific user prompts via the `prompt_number` field.

### Prompt Counter Architecture

**Data Flow: Prompt Initialization to Storage**
```mermaid
graph TD
    "UserPromptSubmit"["Hook: UserPromptSubmit"]
    "SessionStore_save"["SessionStore.saveUserPrompt()"]
    "PromptCounter"["SessionStore.getPromptNumberFromUserPrompts()"]
    "AgentResponse"["Agent: Generates Observations"]
    "StoreObs"["SessionStore.storeObservation(..., promptNumber)"]

    "UserPromptSubmit" --> "SessionStore_save"
    "SessionStore_save" --> "PromptCounter"
    "PromptCounter" --> "AgentResponse"
    "AgentResponse" --> "StoreObs"
```

The `SessionStore` tracks the sequence of prompts for a session. `getPromptNumberFromUserPrompts` returns the highest prompt number recorded for a given `content_session_id` [tests/sqlite/session-store-prompts.test.ts:123-135](). When observations are stored, they are linked to the current `prompt_number` to maintain a chronological timeline relative to user actions.

Sources: [tests/sqlite/session-store-prompts.test.ts:123-135]()

---

## Code Entity Reference

### Core Types and Interfaces
- `SDKSession` - [src/sdk/prompts.ts:16-22]()
- `Observation` (SDK) - [src/sdk/prompts.ts:7-14]()
- `ParsedSummary` - [src/sdk/parser.ts:26-35]()
- `ParsedObservation` - [src/sdk/parser.ts:15-24]()

### Implementation Logic
- `parseAgentXml` - [src/sdk/parser.ts:41-85]() (Main entry point for AI response parsing)
- `buildInitPrompt` - [src/sdk/prompts.ts:64-83]() (Constructs the initial observer system prompt)
- `buildObservationPrompt` - [src/sdk/prompts.ts:211-248]() (Formats a tool execution for the observer)
- `findRecentDuplicateUserPrompt` - [tests/sqlite/session-store-prompts.test.ts:110-120]() (Deduplication lookup)
- `stripImagePayloads` - [src/sdk/prompts.ts:171-209]() (Removes large image data from prompts)

Sources: [src/sdk/prompts.ts:7-22](), [src/sdk/parser.ts:15-35](), [src/sdk/parser.ts:41-85](), [src/sdk/prompts.ts:64-83](), [src/sdk/prompts.ts:211-248](), [tests/sqlite/session-store-prompts.test.ts:110-120](), [src/sdk/prompts.ts:171-209]()

---

# Page: Mode System

# Mode System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/modes.mdx](docs/public/modes.mdx)
- [plans/26-telegram-session-wrapups.md](plans/26-telegram-session-wrapups.md)
- [plans/README.md](plans/README.md)
- [plugin/modes/code.json](plugin/modes/code.json)
- [plugin/modes/email-investigation.json](plugin/modes/email-investigation.json)
- [plugin/modes/law-study--chill.json](plugin/modes/law-study--chill.json)
- [plugin/modes/law-study-CLAUDE.md](plugin/modes/law-study-CLAUDE.md)
- [plugin/modes/law-study.json](plugin/modes/law-study.json)
- [plugin/modes/meme-tokens.json](plugin/modes/meme-tokens.json)
- [plugin/skills/mode-creator/SKILL.md](plugin/skills/mode-creator/SKILL.md)
- [plugin/skills/mode-creator/references/mode-authoring.md](plugin/skills/mode-creator/references/mode-authoring.md)
- [plugin/skills/mode-creator/references/telegram.md](plugin/skills/mode-creator/references/telegram.md)
- [plugin/skills/weekly-digests/SKILL.md](plugin/skills/weekly-digests/SKILL.md)
- [src/services/integrations/TelegramNotifier.ts](src/services/integrations/TelegramNotifier.ts)
- [src/utils/bmp-safe.ts](src/utils/bmp-safe.ts)

</details>



**Purpose**: The Mode System provides configurable profiles that customize observation classification, prompt generation, and system identity. Modes enable domain-specific customization (e.g., software development vs. legal study) and behavioral tuning (e.g., high-signal "chill" modes).

**Scope**: This page covers mode configuration structure, available mode profiles (Code, Law Study, Email Investigation, Meme Token Trading), inheritance mechanisms, and how these configurations drive the observation agent's behavior and context injection.

---

## Overview

The Mode System decouples observation classification and prompt generation from core agent logic. This allows the system to adapt its "mental model" based on the task at hand. A "mode" is a configuration profile defined in JSON that specifies the observer's persona, valid categories for memory, and the language of generated artifacts.

Each mode defines:
- **Observation Types**: Valid classification categories (e.g., `bugfix` for code, `case-holding` for law).
- **Observation Concepts**: Knowledge-type tags (e.g., `gotcha`, `trade-off`).
- **Prompt Templates**: System identity, recording focus, and skip guidance.
- **Visual Markers**: Emojis and icons used in `MEMORY.md` and the Web UI.

**Sources:**
- [plugin/modes/code.json:1-62]()
- [plugin/modes/law-study.json:1-48]()
- [plugin/modes/email-investigation.json:1-47]()
- [plugin/modes/meme-tokens.json:1-47]()

---

## Technical Implementation

### ModeManager
The `ModeManager` class is a singleton responsible for locating, loading, and merging mode configurations. It is utilized by both the legacy Worker Service and the Server Beta runtime to resolve behavioral settings.
The active mode is determined by the `CLAUDE_MEM_MODE` setting, which can be set in `~/.claude-mem/settings.json` or via an environment variable [docs/public/modes.mdx:20-32]().

### Configuration and Defaults
The system defaults to the `code` mode. Users can update the active mode via the settings API, which persists the choice to `settings.json`. The active mode is also shown in the startup context injected into each new session [docs/public/modes.mdx:34-38]().

### Data Flow for Mode Selection
The following diagram illustrates how the system resolves the active mode from settings and applies it to the observation pipeline.

```mermaid
graph TD
    subgraph "Configuration_Layer"
        A[("CLAUDE_MEM_MODE Environment Variable")]
        B["~/.claude-mem/settings.json"]
        C["SettingsDefaultsManager"]
    end
    
    subgraph "Mode_Resolution_System"
        D["ModeManager.loadMode(modeId)"]
        E["plugin/modes/*.json (Bundled Modes)"]
        F["~/.claude-mem/modes/*.json (User Modes)"]
        G["Mode Inheritance Logic"]
        H["ActiveMode (Merged Configuration)"]
    end
    
    subgraph "Execution_Context_Application"
        I["AI Agent System (Prompt Generation)"]
        J["Context Builder Pipeline (MEMORY.md Formatting)"]
        K["TelegramNotifier (Observation Alerts)"]
    end

    A --> C
    B --> C
    C -- "CLAUDE_MEM_MODE" --> D
    E --> D
    F --> D
    D -- "modeId (e.g., 'code--es')" --> G
    G -- "Inherited & Merged Config" --> H
    H -- "prompts.system_identity, prompts.recording_focus" --> I
    H -- "observation_types.emoji, observation_types.label" --> J
    H -- "observation_types.id, observation_concepts.id" --> K
```

**Diagram: Mode Resolution and Data Flow**

**Sources:**
- [docs/public/modes.mdx:20-38]()
- [plugin/modes/code.json:1-146]()
- [plugin/modes/law-study.json:1-120]()
- [plugin/modes/email-investigation.json:1-120]()
- [plugin/modes/meme-tokens.json:1-125]()
- [src/services/integrations/TelegramNotifier.ts:60-61]()

---

## Mode-Driven Observation Pipeline

Modes influence the system's "spatial awareness" and "recording focus" by injecting specific instructions into the LLM prompts used for observation extraction. This ensures the AI agent understands its role and what information is relevant to record for the current mode.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User's Work Session (e.g., Coding, Legal Research)"]
        B["AI Agent's Persona (e.g., 'Software Engineer', 'Legal Study Partner')"]
        C["Recording Focus (e.g., 'What was LEARNED/BUILT/FIXED', 'Focus on legal knowledge')"]
        D["Skip Guidance (e.g., 'Skip routine operations', 'Skip full case briefs')"]
    end
    
    subgraph "Code_Entity_Space"
        E["Mode Configuration File (e.g., plugin/modes/code.json)"]
        F["AI Agent System (Prompt Construction)"]
        G["Observation Extraction Process"]
        H["SessionStore (Observation Persistence)"]
    end

    E -- "prompts.system_identity" --> B
    E -- "prompts.recording_focus" --> C
    E -- "prompts.skip_guidance" --> D
    A --> F
    B --> F
    C --> F
    D --> F
    F -- "LLM Prompt with Mode-Specific Instructions" --> G
    G -- "Parsed Observations (XML)" --> H
```

**Diagram: Natural Language Space to Code Entity Space - Mode Influence on Observation**

**Sources:**
- [plugin/modes/code.json:108-113]()
- [plugin/modes/law-study.json:82-86]()
- [plugin/modes/email-investigation.json:81-86]()
- [plugin/modes/meme-tokens.json:87-91]()

---

## Available Mode Profiles

### 1. Code Development Mode (`code`)
The default mode optimized for software engineering. It focuses on technical signals such as implementation details, debugging findings, and architectural choices [plugin/modes/code.json:2-3]().

| Type ID | Label | Description | Emoji | Work Emoji |
|---------|-------|-------------|-------|------------|
| `bugfix` | Bug Fix | Something was broken, now fixed [plugin/modes/code.json:7-9]() | ● | ⚒ |
| `feature` | Feature | New capability or functionality added [plugin/modes/code.json:14-16]() | ◆ | ⚒ |
| `refactor` | Refactor | Code restructured, behavior unchanged [plugin/modes/code.json:21-23]() | ↻ | ⚒ |
| `change` | Change | Generic modification (docs, config, misc) [plugin/modes/code.json:28-30]() | ✓ | ⚒ |
| `discovery` | Discovery | Learning about existing system [plugin/modes/code.json:35-37]() | ○ | ⌕ |
| `decision` | Decision | Architectural/design choice with rationale [plugin/modes/code.json:42-44]() | ⚖ | ⚖ |
| `security_alert` | Security Alert | A security issue that needs attention [plugin/modes/code.json:49-51]() | ⚠ | ⚠ |
| `security_note` | Security Note | Security-relevant observation, not urgent [plugin/modes/code.json:56-58]() | ⚷ | ⚷ |
| `sensitive` | Sensitive Info | Info not private, but shouldn't leak [plugin/modes/code.json:63-66]() | ⊘ | ⊘ |

**Concepts for `code` mode:**
- `how-it-works`: Understanding mechanisms [plugin/modes/code.json:72-74]()
- `why-it-exists`: Purpose or rationale [plugin/modes/code.json:77-79]()
- `what-changed`: Modifications made [plugin/modes/code.json:82-84]()
- `problem-solution`: Issues and their fixes [plugin/modes/code.json:87-89]()
- `gotcha`: Traps or edge cases [plugin/modes/code.json:92-94]()
- `pattern`: Reusable approach [plugin/modes/code.json:97-99]()
- `trade-off`: Pros/cons of a decision [plugin/modes/code.json:102-104]()

### 2. Law Study Mode (`law-study`)
Optimized for legal education. It shifts the focus from "building" to "analyzing" and "synthesizing" legal doctrine [plugin/modes/law-study.json:2-3]().

| Type ID | Label | Description | Emoji | Work Emoji |
|---------|-------|-------------|-------|------------|
| `case-holding` | Case Holding | Case brief (key facts + holding) with extracted legal rule [plugin/modes/law-study.json:7-9]() | ⚖️ | 📖 |
| `issue-pattern` | Issue Pattern | Exam trigger or fact pattern [plugin/modes/law-study.json:14-16]() | 🎯 | 🔍 |
| `prof-framework` | Prof Framework | Professor's analytical lens or approach [plugin/modes/law-study.json:21-23]() | 🧑‍🏫 | 📝 |
| `doctrine-rule` | Doctrine / Rule | Legal test, standard, or doctrine [plugin/modes/law-study.json:28-30]() | 📜 | 🔍 |
| `argument-structure` | Argument Structure | Legal argument or counter-argument [plugin/modes/law-study.json:35-37]() | 🗣️ | ⚖️ |
| `cross-case-connection` | Cross-Case Connection | Insight linking multiple cases/doctrines [plugin/modes/law-study.json:42-44]() | 🔗 | 🔍 |

**Concepts for `law-study` mode:**
- `exam-relevant`: Flagged by professor or likely on exams [plugin/modes/law-study.json:51-53]()
- `minority-position`: Dissent, minority rule, or alternative approach [plugin/modes/law-study.json:56-58]()
- `gotcha`: Subtle nuance, counterintuitive result, or common mistake [plugin/modes/law-study.json:61-63]()
- `unsettled-law`: Circuit split, open question, or evolving area [plugin/modes/law-study.json:66-68]()
- `policy-rationale`: Normative or policy argument underlying a rule [plugin/modes/law-study.json:71-73]()
- `course-theme`: How this connects to the overarching narrative [plugin/modes/law-study.json:76-78]()

### 3. Email Investigation Mode (`email-investigation`)
A specialized mode for analyzing email dumps, focusing on identifying entities, relationships, timeline events, and key topics [plugin/modes/email-investigation.json:2-3]().

| Type ID | Label | Description | Emoji | Work Emoji |
|---------|-------|-------------|-------|------------|
| `entity` | Entity Discovery | New person, organization, or email address identified [plugin/modes/email-investigation.json:7-9]() | 👤 | 🔍 |
| `relationship` | Relationship | Connection between entities discovered [plugin/modes/email-investigation.json:14-16]() | 🔗 | 🔍 |
| `timeline-event` | Timeline Event | Time-stamped event in communication sequence [plugin/modes/email-investigation.json:21-23]() | 📅 | 🔍 |
| `evidence` | Evidence | Supporting documentation or proof discovered [plugin/modes/email-investigation.json:28-30]() | 📄 | 📋 |
| `anomaly` | Anomaly | Suspicious pattern or irregularity detected [plugin/modes/email-investigation.json:35-37]() | ⚠️ | 🔍 |
| `conclusion` | Conclusion | Investigative finding or determination [plugin/modes/email-investigation.json:42-44]() | ⚖️ | ⚖️ |

**Concepts for `email-investigation` mode:**
- `who`: People and organizations involved [plugin/modes/email-investigation.json:51-53]()
- `when`: Timing and sequence of events [plugin/modes/email-investigation.json:56-58]()
- `what-happened`: Events and communications [plugin/modes/email-investigation.json:61-63]()
- `motive`: Intent or purpose behind actions [plugin/modes/email-investigation.json:66-68]()
- `red-flag`: Warning signs of fraud or deception [plugin/modes/email-investigation.json:71-73]()
- `corroboration`: Evidence supporting a claim [plugin/modes/email-investigation.json:76-78]()

### 4. Meme Token Trading Mode (`meme-tokens`)
Designed for monitoring Solana memecoin activity, pump detection, and trading signal analysis [plugin/modes/meme-tokens.json:2-3]().

| Type ID | Label | Description | Emoji | Work Emoji |
|---------|-------|-------------|-------|------------|
| `pump-detected` | Pump Detected | Token showing rapid price increase [plugin/modes/meme-tokens.json:7-9]() | 🚀 | 📈 |
| `dump-detected` | Dump Detected | Token showing rapid price decline [plugin/modes/meme-tokens.json:14-16]() | 💀 | 📉 |
| `signal-change` | Signal Change | Token transitioning between signal tiers [plugin/modes/meme-tokens.json:21-23]() | 🔄 | 📊 |
| `token-profile` | Token Profile | Notable token characteristics [plugin/modes/meme-tokens.json:28-30]() | 🪙 | 🔍 |
| `market-condition` | Market Condition | Broad market state observation [plugin/modes/meme-tokens.json:35-37]() | 🌡️ | 📊 |
| `algorithm-insight` | Algorithm Insight | Observation about sorting behavior, signal accuracy [plugin/modes/meme-tokens.json:42-44]() | ⚙️ | 🔧 |

**Concepts for `meme-tokens` mode:**
- `early-detection`: Token caught before or during initial pump [plugin/modes/meme-tokens.json:50-52]()
- `lifecycle`: Full pump-hold-dump cycle or multi-wave pattern [plugin/modes/meme-tokens.json:55-57]()
- `false-signal`: Token ranked high but not actually pumping [plugin/modes/meme-tokens.json:60-62]()
- `whale-activity`: Large buy pressure suggesting whale involvement [plugin/modes/meme-tokens.json:65-67]()
- `repeat-pumper`: Token that cycles through multiple pump-dump waves [plugin/modes/meme-tokens.json:70-72]()
- `dead-cat-bounce`: Brief recovery in a dumping token [plugin/modes/meme-tokens.json:75-77]()
- `sustained-momentum`: Token maintaining high activity and gains [plugin/modes/meme-tokens.json:80-82]()

### Mode Variants and Multilingual Modes
The system supports variants like `code--chill` which produces fewer observations, focusing only on "painful to rediscover" items [docs/public/modes.mdx:88-90](). Multilingual modes, such as `code--es` for Spanish, inherit all behavior from the base mode but instruct Claude to generate all memory artifacts in the target language [docs/public/modes.mdx:91-124]().

### Custom Modes
Users can create custom modes using the `/mode-creator` skill, which guides them through an interactive interview to define observation types, concepts, and prompts. Custom modes are stored in `~/.claude-mem/modes/` and are durable across plugin upgrades [docs/public/modes.mdx:41-51]().

---

## Mode Inheritance

The system supports inheritance using the `--` separator in mode IDs. For example, `code--es` means:
1. Load the `code` (Parent) configuration.
2. Load the `code--es` (Child) configuration.
3. Merge Child into Parent, with Child configurations overriding Parent configurations [docs/public/modes.mdx:139-146]().

This allows for lightweight "remix" modes that only change specific aspects (like the language prompt or recording focus) while keeping the core definitions intact. An example is `law-study--chill`, which overrides the `recording_focus` and `skip_guidance` prompts of the base `law-study` mode to be more selective [plugin/modes/law-study--chill.json:3-5]().

---

## BMP-Safe Context Injection

A critical component of the mode system is how it handles visual markers (emojis) during context injection. To prevent bricking sessions due to UTF-16 truncation bugs in Claude Code, the system sanitizes all injected text to the Basic Multilingual Plane (BMP) [src/utils/bmp-safe.ts:1-10]().

The `toBmpSafe` function ensures that any astral (non-BMP) characters, including emojis from mode definitions, are replaced with visually distinct BMP glyphs or a neutral bullet before being written to context files [src/utils/bmp-safe.ts:37-58](). This prevents the emission of lone surrogates that can cause API rejection.

| Original Emoji | BMP-Safe Fallback |
|----------------|-------------------|
| 🔴 (bugfix)    | ●                 |
| 🟣 (feature)   | ◆                 |
| 🔄 (refactor)  | ↻                 |
| 🔵 (discovery) | ○                 |
| 🚨 (security_alert) | ⚠             |
| 🔐 (security_note) | ⚷             |
| 🤫 (sensitive) | ⊘                 |
| 🛠 (tool/build) | ⚒                 |
| 🔍 (search/discovery) | ⌕           |
| 🎯 (session)   | ◎                 |
| 💬 (prompt)    | ”                 |
| 🧠 (decision)  | ◈                 |

**Sources:**
- [src/utils/bmp-safe.ts:1-58]()
- [src/utils/bmp-safe.ts:18-32]()

---

## Integration with IDEs

Modes influence how context is formatted for specific IDEs. For example, when using Cursor, the system generates `.cursor/rules/claude-mem-context.mdc` files with specific frontmatter required by the IDE.

- **Cursor**: Uses `alwaysApply: true` in the `.mdc` file to ensure memory is always available.
- **Claude Code**: Injects context between `<claude-mem-context>` tags in markdown files.

**Sources:**
- [docs/public/modes.mdx:41-51]()
- [plugin/modes/law-study--chill.json:1-7]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)

</details>



This page covers advanced architectural patterns and design decisions in `claude-mem` that enable robustness, efficiency, and modularity. These topics assume familiarity with the core system architecture and are intended for developers who need to understand implementation details for debugging, extension, or contribution.

For basic architectural concepts, see [System Architecture](#1.1). For data structure details, see [Data Models and Types](#5).

---

## Architecture Overview

Claude-mem implements several sophisticated patterns to handle the complexities of persistent memory across AI sessions. The following sections detail the most critical advanced patterns.

Title: Advanced System Patterns
```mermaid
graph TB
    subgraph "Advanced Patterns"
        DUALITY["Session ID Duality<br/>Stable + Mutable IDs"]
        DISCLOSURE["Progressive Disclosure<br/>3-Layer Token Optimization"]
        RECOVERY["Crash Recovery<br/>Queue + Process Safety"]
        PROCESS_MGMT["Process Management<br/>Subprocess Tracking"]
        PRIVACY["Privacy Controls<br/>Edge Processing"]
        PERF["Performance<br/>Caching + Batching"]
        CONFIG["Configuration Priority<br/>Env, Settings, Defaults"]
        KNOWLEDGE["Knowledge Agent<br/>Corpus & Ragtime"]
        SKILLS["Skills & CCS Align<br/>Plugin Integration"]
    end
    
    subgraph "Core Systems"
        HOOKS["Lifecycle Hooks"]
        WORKER["Worker Service"]
        DB["SQLite Database"]
        QUEUE["PendingMessageStore"]
        SEARCH["SearchManager"]
        SUPERVISOR["Supervisor"]
        SETTINGS["SettingsManager"]
        CORPUS["CorpusStore"]
        AGENT["KnowledgeAgent"]
    end
    
    DUALITY --> DB
    DUALITY --> WORKER
    
    DISCLOSURE --> SEARCH
    
    RECOVERY --> QUEUE
    RECOVERY --> WORKER
    
    PROCESS_MGMT --> SUPERVISOR
    PROCESS_MGMT --> WORKER
    
    PRIVACY --> HOOKS
    
    PERF --> DB
    PERF --> SEARCH
    PERF --> WORKER

    CONFIG --> SETTINGS
    CONFIG --> WORKER

    KNOWLEDGE --> CORPUS
    KNOWLEDGE --> AGENT

    SKILLS --> HOOKS
    SKILLS --> WORKER
```

**Sources:** [src/services/worker-service.ts:16-23](), [src/services/worker-service.ts:82-95](), [src/services/worker-service.ts:101-118]()

---

## Session ID Duality

Claude-mem uses a dual session ID architecture to handle AI process restarts without losing data continuity. This pattern enables graceful recovery from worker crashes while preserving user-visible session identity. For details, see [Session ID Duality](#6.1).

### Three-Tier ID System

The system distinguishes between the user-facing session ID (`contentSessionId`) and the internal agent session ID (`memorySessionId`). This allows a single user session to span multiple AI provider sessions if a crash or rotation occurs. Upon worker restart, stale `memorySessionId` values are discarded to prevent invalid resume attempts with the SDK. The `SessionManager` is responsible for initializing and managing these IDs, ensuring that `memorySessionId` is always reset to `null` on session initialization to capture a fresh ID from the SDK [src/services/worker/SessionManager.ts:138-138]().

Title: Session ID Duality in `ActiveSession` and Database
```mermaid
graph LR
    subgraph "ActiveSession Object (in-memory)"
        AS_DBID["sessionDbId<br/>(Internal DB ID)"]
        AS_CONTENT["contentSessionId<br/>(User-Visible, Stable)"]
        AS_MEMORY["memorySessionId<br/>(Internal Agent, Mutable)"]
    end
    
    subgraph "SQLite Database (SessionStore)"
        DB_SESSIONS["sessions table"]
        DB_OBS["observations table"]
        DB_PROMPTS["user_prompts table"]
    end
    
    AS_DBID -- "maps to" --> DB_SESSIONS["id"]
    AS_CONTENT -- "persisted as" --> DB_SESSIONS["content_session_id"]
    AS_MEMORY -- "persisted as" --> DB_SESSIONS["memory_session_id"]
    
    DB_SESSIONS["content_session_id"] -- "FK" --> DB_PROMPTS["content_session_id"]
    DB_SESSIONS["memory_session_id"] -- "FK" --> DB_OBS["memory_session_id"]
    
    style AS_CONTENT fill:#f9f,stroke:#333,stroke-width:2px
    style AS_MEMORY fill:#ccf,stroke:#333,stroke-width:2px
```

**Sources:** [src/services/worker-types.ts:11-12](), [src/services/worker-types.ts:188-193](), [src/services/worker/SessionManager.ts:102-108](), [src/services/worker/SessionManager.ts:137-138]()

---

## Progressive Disclosure and Token Optimization

Progressive disclosure is a token optimization strategy that returns only IDs or lightweight summaries in the first query, then provides full context on demand. This achieves significant token savings compared to returning full observation text upfront. For details, see [Progressive Disclosure and Token Optimization](#6.2).

### 3-Layer Workflow

The `SearchManager` orchestrates a three-layer workflow for retrieving session context. Initially, it performs an index query (Layer 1) using `ChromaSync` or `SQLiteSearchStrategy` to get relevant `observation_ids`. These IDs are then used by the `TimelineService` to construct a contextual timeline (Layer 2) with only titles and subtitles. Finally, `PaginationHelper` can fetch full details (Layer 3) for specific observations if needed.

Title: Progressive Disclosure Workflow
```mermaid
graph TD
    subgraph "Layer 1: Index Query (SearchManager.search())"
        A[Search Request] --> B{SearchStrategy: Chroma or SQLite}
        B --> C[Returns: observation_ids[]]
    end
    
    subgraph "Layer 2: Timeline Context (TimelineService.getTimeline())"
        C --> D{Fetch Observations by ID}
        D --> E[Format: title + subtitle only]
        E --> F[Returns: Contextual Timeline]
    end
    
    subgraph "Layer 3: Full Details (PaginationHelper.getObservations())"
        F --> G{Request Full Observation Details}
        G --> H[Returns: Full narrative + facts + concepts]
    end
```

**Sources:** [src/services/worker-service.ts:91-95]()

---

## Crash Recovery and Resilience

Claude-mem implements multiple crash recovery mechanisms, including self-healing queues and process ownership verification, to ensure no data loss during extraction. For details, see [Crash Recovery and Resilience](#6.3).

### Queue Resilience and Generator Recovery

The `PendingMessageStore` manages messages awaiting processing by the AI agent. If an AI generator fails or returns invalid output, the system can transition the job to a terminal `failed` state with the error recorded. A `CLEAN_SHUTDOWN_SENTINEL_PATH` is used to detect if the previous run stopped cleanly or crashed. The `SessionManager` also tracks `consecutiveRestarts` and `consecutiveContextOverflows` [src/services/worker-types.ts:26-46]() to implement circuit breakers and conversation recycling, preventing infinite loops or resource exhaustion. The `reclaimGhostListeningPort` function [src/services/worker-service.ts:52-52]() helps recover from scenarios where a previous worker instance left a port in use.

**Sources:** [src/services/worker-service.ts:52-52](), [src/services/worker-types.ts:26-46]()

---

## Process Management Deep Dive

Advanced documentation of subprocess tracking, zombie prevention, and platform-specific handling using the `Supervisor` and `ProcessRegistry`. For details, see [Process Management Deep Dive](#6.4).

### Process Supervision Hierarchy

The `Supervisor` [src/supervisor/index.ts]() is the central component for managing child processes. It uses a `ProcessRegistry` to track all spawned subprocesses, including the Claude SDK and `ChromaMcpManager`. The `sanitizeEnv` function [src/services/worker-service.ts:23-23]() ensures that environment variables passed to child processes are clean and secure. The system also includes logic for `cleanStalePidFile` and `verifyPidFileOwnership` [src/services/worker-service.ts:47-48]() to prevent issues with orphaned PID files and ensure proper process control.

Title: Process Supervision Architecture (Code Entity Space)
```mermaid
graph TD
    WORKER_SERVICE["WorkerService"]
    SUPERVISOR["Supervisor (getSupervisor())"]
    PROCESS_REGISTRY["ProcessRegistry"]
    ENV_SANITIZER["sanitizeEnv()"]
    PID_MANAGER["ProcessManager (PID files)"]
    
    WORKER_SERVICE -- "starts" --> SUPERVISOR
    SUPERVISOR -- "manages" --> PROCESS_REGISTRY
    PROCESS_REGISTRY -- "tracks" --> SDK_PROCESS["Claude SDK Subprocess (getSdkProcessForSession())"]
    PROCESS_REGISTRY -- "tracks" --> CHROMA_MCP["ChromaMcpManager Subprocess"]
    WORKER_SERVICE -- "uses" --> ENV_SANITIZER
    WORKER_SERVICE -- "uses" --> PID_MANAGER
    PID_MANAGER -- "handles" --> CLEAN_STALE_PID["cleanStalePidFile()"]
    PID_MANAGER -- "handles" --> VERIFY_PID_OWNER["verifyPidFileOwnership()"]
```

**Sources:** [src/services/worker-service.ts:22-23](), [src/services/worker-service.ts:47-50](), [src/supervisor/index.ts](), [src/services/worker/SessionManager.ts:5-5]()

---

## Privacy, Telemetry and Data Controls

Claude-mem implements privacy controls to prevent sensitive data from ever reaching storage. It also includes robust telemetry scrubbing and backfill mechanisms. For details, see [Privacy, Telemetry and Data Controls](#6.5).

### Private Tag Syntax and Telemetry

Users can wrap sensitive content in privacy tags (e.g., `<private>...</private>`) to exclude it from storage. The `stripMemoryTags` function [src/services/worker/http/routes/SessionRoutes.ts:7-7]() is used to sanitize incoming payloads. Telemetry data is buffered by `telemetryBuffer` [src/services/worker-service.ts:29-29]() and includes mechanisms for `enableExceptionAutocaptureForWorker` [src/services/worker-service.ts:28-28]() and `runHistoricalBackfill` [src/services/worker-service.ts:31-31]() to ensure comprehensive, yet privacy-preserving, error reporting and data collection.

**Sources:** [src/services/worker-service.ts:28-31](), [src/services/worker/http/routes/SessionRoutes.ts:7-7]()

---

## Performance and Optimization

Claude-mem implements several optimization strategies to minimize latency and resource consumption, particularly in the database layer. For details, see [Performance and Optimization](#6.6).

### SQLite Optimization

The system uses optimized SQLite configurations, including Write-Ahead Logging (WAL) and memory mapping (`mmap`), applied via `applySqliteConnectionPragmas` [src/services/sqlite/SessionStore.ts:31-31](). This enables concurrent reads and writes and optimizes file I/O. The `SessionMessageBuffer` [src/services/worker/SessionManager.ts:17-17]() batches pending messages to reduce database write frequency.

| Optimization | Purpose | Code Reference |
| :--- | :--- | :--- |
| `WAL Mode` | Enables concurrent reads and writes | [src/services/sqlite/SessionStore.ts:31-31]() |
| `mmap` | Optimizes SQLite file I/O | [src/services/sqlite/SessionStore.ts:31-31]() |
| `SessionMessageBuffer` | Batches pending messages for efficient writes | [src/services/worker/SessionManager.ts:17-17]() |

**Sources:** [src/services/sqlite/SessionStore.ts:31-31](), [src/services/worker/SessionManager.ts:17-17]()

---

## Configuration Priority System

Deep dive into environment variables vs `settings.json` vs defaults, migration handling, OAuth token storage, and runtime configuration updates. For details, see [Configuration Priority System](#6.7).

### Settings Hierarchy

Configuration settings are managed by `SettingsManager` [src/services/worker-service.ts:92-92]() and `SettingsDefaultsManager` [src/services/worker-service.ts:16-16](). The system prioritizes settings in the following order:

1.  **Environment Variables**: Highest priority, can override any other setting.
2.  **`settings.json`**: User-defined persistent settings stored at `USER_SETTINGS_PATH` [src/services/worker-service.ts:13-13]().
3.  **Defaults**: Hardcoded system defaults provided by `SettingsDefaultsManager`.

This hierarchy ensures flexibility for deployment while providing sensible defaults.

**Sources:** [src/services/worker-service.ts:13-16](), [src/services/worker-service.ts:92-92]()

---

## Knowledge Agent, Corpus and Ragtime

This section documents the knowledge agent / corpus builder subsystem and the Ragtime email/document batch processing tool that uses `claude-mem` for corpus analysis. For details, see [Knowledge Agent, Corpus and Ragtime](#6.8).

### Knowledge Management Components

The `KnowledgeAgent` [src/services/worker-service.ts:117-117]() leverages the `CorpusBuilder` [src/services/worker-service.ts:116-116]() and `CorpusStore` [src/services/worker-service.ts:115-115]() to process and store information from various sources. Ragtime is an external tool that utilizes these `claude-mem` components to perform batch analysis on large datasets, building a persistent knowledge base.

**Sources:** [src/services/worker-service.ts:115-117]()

---

## Skills and CCS Align

This section documents plugin skills (mem-search, smart-explore, standup, mode-creator, version-bump) and the CCS Align prompt-alignment subsystem. For details, see [Skills and CCS Align](#6.9).

### Plugin Skills and Prompt Alignment

`claude-mem` supports various plugin skills that extend its capabilities, such as `mem-search` for memory retrieval and `smart-explore` for code navigation. The CCS Align subsystem focuses on prompt alignment, ensuring that AI interactions are consistent and effective across different tools and contexts. These skills often interact with the `SessionRoutes` [src/services/worker-service.ts:105-105]() and `SessionManager` [src/services/worker-service.ts:83-83]() to perform their operations.

**Sources:** [src/services/worker-service.ts:83-83](), [src/services/worker-service.ts:105-105]()

---

# Page: Session ID Duality

# Session ID Duality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/adapters/claude-code.ts](src/cli/adapters/claude-code.ts)
- [src/services/worker/DatabaseManager.ts](src/services/worker/DatabaseManager.ts)
- [src/utils/project-name.ts](src/utils/project-name.ts)
- [tests/cli/adapters/claude-code-subagent.test.ts](tests/cli/adapters/claude-code-subagent.test.ts)
- [tests/fk-constraint-fix.test.ts](tests/fk-constraint-fix.test.ts)
- [tests/session_id_usage_validation.test.ts](tests/session_id_usage_validation.test.ts)
- [tests/sqlite/session-store-migrations.test.ts](tests/sqlite/session-store-migrations.test.ts)
- [tests/sqlite/session-store-synced-at.test.ts](tests/sqlite/session-store-synced-at.test.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts)
- [tests/utils/project-name.test.ts](tests/utils/project-name.test.ts)
- [tests/worker/sync/outbox-growth.test.ts](tests/worker/sync/outbox-growth.test.ts)
- [tests/worker/sync/session-identity-is-stable.test.ts](tests/worker/sync/session-identity-is-stable.test.ts)

</details>



claude-mem uses three distinct session identifiers throughout its architecture: `contentSessionId`, `sessionDbId`, and `memorySessionId`. Each serves a different purpose and is owned by a different component of the system. This page explains why all three exist, how they map to each other, and how the system handles their lifecycle across worker restarts and provider switches.

Understanding this distinction is critical for:
- Reading session routing code in [src/services/worker/SessionManager.ts:23-145]()
- Understanding the `ActiveSession` lifecycle in [src/services/worker-types.ts:9-61]()
- Debugging Foreign Key (FK) constraint violations in observation storage
- Understanding why AI Provider resume uses a different ID than hook communication

For the `ActiveSession` type definition, see [src/services/worker-types.ts:9-61]().

---

## The Three Session Identifiers

Three distinct identifiers appear throughout the session lifecycle. Each has a different owner, lifecycle, and purpose.

| Identifier | Type | Owner | Lifecycle | Primary Use |
|---|---|---|---|---|
| `contentSessionId` | `string` (UUID) | Host IDE (Claude Code / Cursor) | Stable across worker restarts | Hook communication, observation tracking |
| `sessionDbId` | `number` (integer) | SQLite auto-increment (`sdk_sessions.id`) | Stable across worker restarts | In-memory session map key, internal routing |
| `memorySessionId` | `string` (UUID or synthetic) | AI Provider (Claude SDK / Gemini) | **Reset on worker restart** | SDK resume, observation FK constraint |

All three are stored in the `sdk_sessions` table (represented by `DBSession`) [src/services/worker-types.ts:159-171]() with these columns:
- `content_session_id` — the `contentSessionId` [src/services/worker-types.ts:161]()
- `id` — the `sessionDbId` [src/services/worker-types.ts:160]()
- `memory_session_id` — the `memorySessionId` (nullable, populated on first agent response) [src/services/worker-types.ts:165]()

The `ActiveSession` type holds all three fields [src/services/worker-types.ts:10-12]().

Sources: [src/services/worker-types.ts:9-61](), [src/services/worker-types.ts:159-171](), [src/services/worker/DatabaseManager.ts:102-113]()

---

## contentSessionId — The IDE Session Handle

`contentSessionId` is the string identifier assigned by the host IDE to a user's coding session. It is:
- **Origin:** Provided by the IDE in hook payloads (Claude Code: `session_id`) [src/cli/adapters/claude-code.ts:23]().
- **Stability:** Persists across worker restarts because the IDE owns it.
- **Uniqueness:** Enforced by the database schema where it maps to `content_session_id` [src/services/worker-types.ts:161]().
- **Primary use:** Hook communication and as the "external handle" for API routes.

When hooks send data to the worker (e.g., via `PostToolUse`), they use `contentSessionId` because they do not know the internal `sessionDbId`. The worker performs the translation at the API boundary to interact with the `SessionManager`.

Sources: [src/services/worker/SessionManager.ts:104](), [src/services/worker/SessionManager.ts:139](), [src/services/worker-types.ts:161](), [src/cli/adapters/claude-code.ts:23]()

---

## sessionDbId — The Worker's Internal Handle

`sessionDbId` is the integer primary key (`id`) assigned by SQLite when a row is inserted into `sdk_sessions` [src/services/worker-types.ts:160](). It exists for three reasons:

1. **In-memory map key:** `SessionManager.sessions` is typed as `Map<number, ActiveSession>` [src/services/worker/SessionManager.ts:11](), making integer lookups efficient.
2. **Internal Routing:** Methods like `initializeSession` and `queueObservation` use `sessionDbId` for identification [src/services/worker/SessionManager.ts:23](), [src/services/worker/SessionManager.ts:151]().
3. **Queue Management:** The `SessionMessageBuffer` and message confirmation patterns rely on this numeric ID [src/services/worker/SessionManager.ts:13-169]().

The translation from `contentSessionId` → `sessionDbId` happens via the database layer, which performs an idempotent lookup or creation.

Sources: [src/services/worker/SessionManager.ts:11](), [src/services/worker/SessionManager.ts:23](), [src/services/worker/SessionManager.ts:151](), [src/services/worker-types.ts:160]()

---

## ID Mapping Flow

**Diagram: contentSessionId to sessionDbId translation**

```mermaid
sequenceDiagram
    participant Hook as "Hook/IDE (plugin.json)"
    participant Worker as "SessionRoutes.ts"
    participant DBManager as "DatabaseManager.ts"
    participant SessionStore as "SessionStore.ts"
    participant SM as "SessionManager.ts"

    Hook->>Worker: "POST /api/sessions/observations<br/>{contentSessionId, ...}"
    Worker->>DBManager: "getSessionStore()"
    DBManager->>SessionStore: "createSDKSession(contentSessionId, ...)"
    SessionStore-->>DBManager: "sessionDbId = 42"
    DBManager-->>Worker: "sessionDbId = 42"
    Worker->>SM: "initializeSession(sessionDbId=42)"
    SM-->>Worker: "ActiveSession object"
    Worker-->>Hook: "{ status: 'queued' }"
```

This pattern ensures that lookup is **idempotent**. The `SessionManager` uses `sessionDbId` to cache the `ActiveSession` object in its internal `Map` [src/services/worker/SessionManager.ts:134]().

Sources: [src/services/worker/SessionManager.ts:11](), [src/services/worker/SessionManager.ts:134](), [src/services/worker/http/routes/SessionRoutes.ts:76-134](), [src/services/worker/DatabaseManager.ts:75-78](), [src/services/sqlite/SessionStore.ts:191-207]()

---

## memorySessionId — The AI Agent's Conversation Handle

`memorySessionId` is the session identifier returned by the AI provider (Claude SDK, Gemini, or OpenRouter) that allows the agent to resume a conversation. It is **distinct** from both `contentSessionId` and `sessionDbId` and has critical lifecycle rules.

### Why it must be separate from contentSessionId

The AI provider's conversation context is managed independently of the user's CLI transcript. The `memorySessionId` allows the `ClaudeProvider` or `GeminiProvider` to maintain its own conversation history [src/services/worker-types.ts:24]() across multiple tool executions without polluting the user's primary transcript.

### Lifecycle: Capture on first response, reset on worker restart

`memorySessionId` has a distinct lifecycle compared to the other two IDs:

1. **Initial state:** Always starts as `null` when `ActiveSession` is initialized [src/services/worker/SessionManager.ts:105]().
2. **Worker restart:** Explicitly **discarded** if found in the database during `initializeSession()` to prevent stale resume [src/services/worker/SessionManager.ts:78-84]().

The clearance on worker restart is intentional. As noted in [src/services/worker/SessionManager.ts:82](), the SDK context is lost on worker restart. Reusing a stale `memory_session_id` would cause errors because the provider-side session context no longer matches the local worker's fresh state.

### Observation Storage Requirement

**CRITICAL**: Observations are stored with the real `memorySessionId`, NOT `contentSessionId`.

- Data model: `Observation.memory_session_id` [src/services/worker-types.ts:115]()
- Storage logic: Storage is deferred in `ResponseProcessor` until a `memorySessionId` is captured [src/services/worker/agents/ResponseProcessor.ts:96-105]().
- **Stability:** Once registered, `memorySessionId` is stable for the lifetime of the session. `SessionStore.ensureMemorySessionIdRegistered` will only register an ID if it's currently `NULL` in the database, preventing re-identification on subsequent calls with different IDs [tests/session_id_usage_validation.test.ts:110-113](), [tests/worker/sync/session-identity-is-stable.test.ts:91-96](). A deliberate change requires `SessionStore.updateMemorySessionId` [tests/worker/sync/session-identity-is-stable.test.ts:118]().

Sources: [src/services/worker/SessionManager.ts:78-84](), [src/services/worker/SessionManager.ts:105](), [src/services/worker/agents/ResponseProcessor.ts:96-105](), [src/services/worker-types.ts:115](), [tests/session_id_usage_validation.test.ts:110-113](), [tests/worker/sync/session-identity-is-stable.test.ts:91-96](), [tests/worker/sync/session-identity-is-stable.test.ts:118]()

---

## Relationships Between the Three IDs

**Diagram: How the three IDs map to database entities and code structures**

```mermaid
erDiagram
    "sdk_sessions" {
        integer id PK "sessionDbId"
        string content_session_id UK "contentSessionId"
        string memory_session_id UK "memorySessionId (nullable)"
        string project
        string platform_source
        string user_prompt
        string custom_title
        string status
        string observed_model
        string observed_billing
    }

    "pending_messages" {
        integer id PK
        integer session_db_id FK "→ sdk_sessions.id"
        string message_type
        string message_body
        integer created_at_epoch
    }

    "observations" {
        integer id PK
        string memory_session_id FK "→ sdk_sessions.memory_session_id"
        string project
        string type
        string title
        string narrative
        string facts
        string concepts
        string files_read
        string files_modified
        string content_hash
        integer created_at_epoch
    }

    "user_prompts" {
        integer id PK
        integer session_db_id FK "→ sdk_sessions.id"
        string content_session_id FK "→ sdk_sessions.content_session_id"
        integer prompt_number
        string prompt_text
        integer created_at_epoch
    }

    "sdk_sessions" ||--o{ "pending_messages" : "references via sessionDbId"
    "sdk_sessions" ||--o{ "observations" : "references via memorySessionId"
    "sdk_sessions" ||--o{ "user_prompts" : "references via sessionDbId, contentSessionId"
```

**Key insights from this schema:**

1. `pending_messages` references `session_db_id` because it's the primary key for the session row in the local database [src/services/worker-types.ts:76-79]().
2. `observations` reference `memory_session_id` because they are generated by an AI agent session [src/services/worker-types.ts:115]().
3. `user_prompts` reference `session_db_id` and `content_session_id` because prompts are provided by the IDE session and linked to the internal session ID [src/services/worker-types.ts:150]().

Sources: [src/services/worker-types.ts:9-171](), [src/services/worker/SessionManager.ts:151-180]()

---

## How the ActiveSession Object Holds All Three

The `ActiveSession` type [src/services/worker-types.ts:9-61]() holds all three IDs with distinct sources and lifecycles:

```typescript
export interface ActiveSession {
  sessionDbId: number;                // From SQLite id
  contentSessionId: string;           // From IDE hook
  memorySessionId: string | null;     // From AI provider response
  // ...
}
```

**Diagram: ActiveSession field sources and timing**

```mermaid
flowchart TB
    subgraph "Sources"
        IDE["IDE Hook Payload<br/>(contentSessionId)"]
        DB_ID["sdk_sessions.id<br/>(sessionDbId)"]
        AI_PROVIDER["AI Provider Response<br/>(memorySessionId)"]
    end

    subgraph "Timing"
        T1["T1: Hook calls API"]
        T2["T2: DB Lookup/Create"]
        T3["T3: SessionManager.initializeSession"]
        T4["T4: Agent Process starts"]
    end

    subgraph "ActiveSession Fields"
        CID["contentSessionId: string"]
        DID["sessionDbId: number"]
        MID["memorySessionId: string | null"]
    end

    IDE -->|provides| T1
    T1 --> T2
    T2 -->|returns| DB_ID
    DB_ID -->|populates| DID
    T3 -->|populates| CID
    T3 -->|populates| DID
    T3 -->|initializes as null| MID
    T4 -->|captures from AI| MID
    AI_PROVIDER -->|provides| T4
```

**Key timing details:**

1. `contentSessionId` and `sessionDbId` are established as soon as the session is initialized in the worker [src/services/worker/SessionManager.ts:103-104]().
2. `memorySessionId` is **always** initialized as `null` to prevent using stale IDs from previous worker runs [src/services/worker/SessionManager.ts:105]().
3. The `memorySessionId` is captured later during the AI agent's execution cycle and then persisted back to the database via `SessionStore.ensureMemorySessionIdRegistered` [src/services/sqlite/SessionStore.ts:219-230]().

Sources: [src/services/worker-types.ts:9-61](), [src/services/worker/SessionManager.ts:102-145](), [src/services/worker/agents/ResponseProcessor.ts:96-116](), [src/services/sqlite/SessionStore.ts:219-230]()

---

# Page: Progressive Disclosure and Token Optimization

# Progressive Disclosure and Token Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/architecture-evolution.mdx](docs/public/architecture-evolution.mdx)
- [docs/public/architecture/database.mdx](docs/public/architecture/database.mdx)
- [docs/public/architecture/search-architecture.mdx](docs/public/architecture/search-architecture.mdx)
- [docs/public/context-engineering.mdx](docs/public/context-engineering.mdx)
- [docs/public/development.mdx](docs/public/development.mdx)
- [docs/public/troubleshooting.mdx](docs/public/troubleshooting.mdx)
- [docs/public/usage/private-tags.mdx](docs/public/usage/private-tags.mdx)
- [docs/public/usage/search-tools.mdx](docs/public/usage/search-tools.mdx)
- [src/services/context/ContextBuilder.ts](src/services/context/ContextBuilder.ts)
- [src/services/context/ObservationCompiler.ts](src/services/context/ObservationCompiler.ts)
- [src/services/worker/http/routes/SearchRoutes.ts](src/services/worker/http/routes/SearchRoutes.ts)
- [src/shared/observer-health.ts](src/shared/observer-health.ts)
- [src/shared/quota-cooldown.ts](src/shared/quota-cooldown.ts)
- [tests/context/context-builder-readonly.test.ts](tests/context/context-builder-readonly.test.ts)
- [tests/infrastructure/version-consistency.test.ts](tests/infrastructure/version-consistency.test.ts)
- [tests/observer-health.test.ts](tests/observer-health.test.ts)
- [tests/worker/http/routes/search-routes-welcome-hint.test.ts](tests/worker/http/routes/search-routes-welcome-hint.test.ts)
- [tests/worker/quota-cooldown.test.ts](tests/worker/quota-cooldown.test.ts)

</details>



Progressive disclosure is a token optimization strategy that structures memory queries into three layers: index search, contextual timeline, and full detail retrieval. This pattern reduces token consumption by **10x** compared to naive "fetch everything" approaches, enabling cost-effective exploration of large memory databases.

For information about search strategies (semantic vs metadata), see [3.5.1 Search Strategies and 3-Layer Workflow](). For session memory injection at initialization, see [3.1.1 SessionStart Hook]().

---

## The Problem: Naive Fetching is Expensive

A single observation object contains detailed information (narrative, facts, concepts, file lists). Fetching 20 observations naively would consume thousands of tokens just to display results—most of which are irrelevant to the user's actual query.

Progressive disclosure solves this by deferring the cost of full retrieval until filtering confirms relevance.

**Token Cost Comparison:**
| Approach | Per Result | 20 Results | Waste Factor |
|----------|-----------|-----------|--------------|
| Naive fetch | ~750 tokens | ~15,000 tokens | 1x (baseline) |
| Index-only | ~50-100 tokens | ~1,500 tokens | **10x savings** |
| Index + selective fetch | ~75-750 tokens | ~3,000 tokens | **5x savings** |

Sources: [docs/public/usage/search-tools.mdx:31-33](), [docs/public/usage/search-tools.mdx:18-20]()

---

## The 3-Layer Workflow

The system enforces a mandatory three-step pattern for memory exploration, orchestrated by the `SearchManager` and exposed via the MCP tools.

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph TB
    subgraph "Natural Language Space (User Intent)"
        User["'What auth bugs did we fix?'"]
    end

    subgraph "Code Entity Space (Implementation)"
        Search["Layer 1: Index Search<br/>`search` tool<br/>`SearchRoutes.handleUnifiedSearch()`"]
        Timeline["Layer 2: Contextual Timeline<br/>`timeline` tool<br/>`SearchRoutes.handleUnifiedTimeline()`"]
        Fetch["Layer 3: Detail Retrieval<br/>`get_observations` tool<br/>`SearchRoutes.handleSearchObservations()`"]
    end

    User --> Search
    Search -->|"Returns ID Table (~50-100 tokens/result)"| Timeline
    Timeline -->|"Returns Context Window"| Fetch
    Fetch -->|"Returns Full JSON Objects"| Final["Resolved Answer"]
```

**Design Principle: Filter Before Fetching**

Each layer provides progressively more detail while maintaining low token cost, allowing users to discard irrelevant results before incurring full retrieval costs [docs/public/usage/search-tools.mdx:12-16]().

Sources: [docs/public/architecture/search-architecture.mdx:28-34](), [docs/public/usage/search-tools.mdx:12-16](), [src/services/worker/http/routes/SearchRoutes.ts:147-150]()

---

## Layer 1: Search Index

**Tool:** `search(query, limit, project, type, obs_type, dateStart, dateEnd, orderBy)`

**Purpose:** Return a compact index of matching results with just enough information to judge relevance. The `SearchRoutes.handleUnifiedSearch()` endpoint handles this request, delegating to the `SearchManager` for the actual search logic [src/services/worker/http/routes/SearchRoutes.ts:147]().

**Implementation Flow:**

```mermaid
graph LR
    "MCP Tool Call: search()" -- "HTTP GET /api/search" --> "SearchRoutes.handleUnifiedSearch()"
    "SearchRoutes.handleUnifiedSearch()" -- "searchManager.search()" --> "SearchManager"
    
    subgraph "Search Logic"
        "SearchManager" -- "orchestrator.search()" --> "SearchOrchestrator"
        "SearchOrchestrator" -- "queryChroma()" --> "ChromaSearchStrategy"
        "SearchOrchestrator" -- "searchObservations()" --> "SQLiteSearchStrategy"
    end

    "SearchManager" -- "Format Results" --> Result["Compact Table Output"]
```

The system uses FTS5 virtual tables in SQLite for fast full-text matching when ChromaDB is unavailable or for metadata-heavy filtering [docs/public/architecture/search-architecture.mdx:68-75]().

Sources: [docs/public/architecture/search-architecture.mdx:113-138](), [src/services/worker/http/routes/SearchRoutes.ts:147](), [docs/public/architecture/search-architecture.mdx:68-75]()

---

## Layer 2: Timeline Context

**Tool:** `timeline(anchor, query, depth_before, depth_after, project)`

**Purpose:** Provide chronological context around interesting results to understand the sequence of events. The `SearchRoutes.handleUnifiedTimeline()` endpoint processes these requests [src/services/worker/http/routes/SearchRoutes.ts:148]().

**Key Features:**
- Interleaves observations and summaries chronologically using `buildTimeline` [src/services/context/ContextBuilder.ts:99]().
- Groups data points by date for readability using `groupByDate` [src/services/worker/http/routes/SearchRoutes.ts:11]().
- Uses an "anchor" (observation ID or query) to center the window [docs/public/usage/search-tools.mdx:112-113]().

Sources: [docs/public/architecture/search-architecture.mdx:141-166](), [src/services/worker/http/routes/SearchRoutes.ts:148](), [src/services/context/ContextBuilder.ts:99](), [src/services/worker/http/routes/SearchRoutes.ts:11]()

---

## Layer 3: Full Detail Retrieval

**Tool:** `get_observations(ids, orderBy, limit, project)`

**Purpose:** Fetch complete observation objects only for confirmed-relevant IDs. This is the most "expensive" operation as it returns the full narrative, facts, and concepts [docs/public/usage/search-tools.mdx:60-62](). The `SearchRoutes.handleSearchObservations()` endpoint handles this [src/services/worker/http/routes/SearchRoutes.ts:149]().

**Batch Optimization:**
The system encourages fetching IDs in batches to minimize round-trips. The `get_observations` tool is designed for 2+ observations to save tokens and latency compared to individual requests [docs/public/usage/search-tools.mdx:143-144]().

```mermaid
graph LR
    Tool["get_observations(ids=[123, 456])"]
    MCP["MCP Server"]
    HTTP["HTTP POST /api/search/observations"]
    SearchRoutes["SearchRoutes.handleSearchObservations()"]
    SearchManager["SearchManager.getObservationsByIds()"]
    SQLite["SQLite DB"]
    
    Tool --> MCP
    MCP -- "Translates to HTTP" --> HTTP
    HTTP --> SearchRoutes
    SearchRoutes -- "Calls" --> SearchManager
    SearchManager -- "Queries" --> SQLite
    SQLite -->|"Full Observation JSON"| Output["Narrative + Facts"]
```

Sources: [docs/public/architecture/search-architecture.mdx:168-200](), [docs/public/usage/search-tools.mdx:60-62](), [docs/public/usage/search-tools.mdx:143-144](), [src/services/worker/http/routes/SearchRoutes.ts:149]()

---

## Token Economics and Context Injection

### Context Generation Pipeline
The `generateContext` function (and `generateContextWithStats`) creates the `MEMORY.md` injected into sessions. It leverages `ContextBuilder.buildContextOutput()` to assemble the various sections [src/services/context/ContextBuilder.ts:82-117]().

1.  **Token Counting**: The system estimates tokens using `calculateTokenEconomics()` to help the agent decide which items are worth fetching in full. This function computes `totalReadTokens` and `savings` [src/services/context/ContextBuilder.ts:94]().
2.  **Observation Types**: Results are tagged by type (bugfix, feature, etc.) to allow quick scanning without reading full text [src/services/context/ContextBuilder.ts:153-154]().

### Welcome Hint and Observer Health
When a project has no observations, a "welcome hint" is injected instead of full context. This hint informs the user about memory injection, available commands, and disappears once the first observation is recorded [src/services/worker/http/routes/SearchRoutes.ts:47-60](). If the observer is unhealthy (e.g., due to quota exhaustion), a warning is appended to the welcome hint or the regular context, informing the user about the issue and potential remedies [src/services/worker/http/routes/SearchRoutes.ts:13](), [src/shared/observer-health.ts:100](). This health status is persisted to disk in `observer-health.json` [src/shared/observer-health.ts:97]().

### Quota Cooldown
To prevent excessive API calls when a provider reports allowance exhaustion, a quota cooldown mechanism is implemented. This circuit breaker temporarily withholds requests for a defined period (`QUOTA_EXHAUSTED_RECHECK_COOLDOWN_MS`) and allows only a single "probe" request after expiry to check for recovery [src/shared/quota-cooldown.ts:122-129](). This state is also persisted to disk in `quota-cooldown.json` to survive worker restarts [src/shared/quota-cooldown.ts:50]().

### UI and Configuration
The `ContextSettingsModal` in the web viewer allows users to fine-tune token usage by adjusting how many observations are injected via `CLAUDE_MEM_CONTEXT_OBSERVATIONS` and configuring visibility of token statistics.

### Worker Integration
The MCP server ensures the worker is started before attempting search or timeline operations, as these rely on the SQLite and ChromaDB instances managed by the worker process.

Sources: [src/services/context/ContextBuilder.ts:82-117](), [src/services/context/ContextBuilder.ts:94](), [src/services/context/ContextBuilder.ts:153-154](), [src/services/worker/http/routes/SearchRoutes.ts:47-60](), [src/services/worker/http/routes/SearchRoutes.ts:13](), [src/shared/observer-health.ts:100](), [src/shared/observer-health.ts:97](), [src/shared/quota-cooldown.ts:122-129](), [src/shared/quota-cooldown.ts:50]()

---

# Page: Crash Recovery and Resilience

# Crash Recovery and Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/infrastructure/CleanupV12_4_3.ts](src/services/infrastructure/CleanupV12_4_3.ts)
- [src/services/infrastructure/HealthMonitor.ts](src/services/infrastructure/HealthMonitor.ts)
- [src/services/worker-spawner.ts](src/services/worker-spawner.ts)
- [src/services/worker/retry.ts](src/services/worker/retry.ts)
- [src/shared/port-reclaim.ts](src/shared/port-reclaim.ts)
- [tests/infrastructure/cleanup-v12_4_3.test.ts](tests/infrastructure/cleanup-v12_4_3.test.ts)
- [tests/infrastructure/health-monitor.test.ts](tests/infrastructure/health-monitor.test.ts)
- [tests/integration/fixtures/ghost-worker-host.ts](tests/integration/fixtures/ghost-worker-host.ts)
- [tests/integration/helpers/ghost-state.test.ts](tests/integration/helpers/ghost-state.test.ts)
- [tests/integration/helpers/ghost-state.ts](tests/integration/helpers/ghost-state.ts)
- [tests/integration/worker-ghost-port-recovery.test.ts](tests/integration/worker-ghost-port-recovery.test.ts)
- [tests/services/worker-spawner.test.ts](tests/services/worker-spawner.test.ts)
- [tests/shared/port-reclaim.test.ts](tests/shared/port-reclaim.test.ts)
- [tests/worker/llm-timeout.test.ts](tests/worker/llm-timeout.test.ts)
- [tests/worker/reactive-quota-abort-reason.test.ts](tests/worker/reactive-quota-abort-reason.test.ts)

</details>



This page explains the crash recovery mechanisms that protect `claude-mem` from data loss and resource leaks when processes terminate unexpectedly. The system employs multiple layers of defense: persistent work queues with a claim-confirm pattern, self-healing startup routines, and coordinated resource cleanup.

---

## Overview

Claude-mem implements crash recovery at three levels:

1.  **Message Queue Recovery**: A persistent `pending_messages` table with a claim-confirm pattern ensures observations survive worker crashes [src/services/worker/SessionManager.ts:175-195]().
2.  **Self-Healing Generators**: The `SessionRoutes` and `ResponseProcessor` manage asynchronous message consumption with idle timeouts and abort signal integration [src/services/worker/http/routes/SessionRoutes.ts:90-112](), [src/services/worker/agents/ResponseProcessor.ts:70-112]().
3.  **Startup Recovery & Cleanup**: Coordinated routines run on startup to purge corrupted session state, reset stuck messages, and ensure vector database consistency [src/services/worker/SessionManager.ts:83-89](), [src/services/worker-service.ts:147-152]().

---

## Persistent Message Queue (Self-Healing)

### Claim-Confirm Pattern
The `SessionMessageBuffer` (encapsulated by `SessionManager`) implements a persistent work queue. Messages (observations or tool responses) are persisted before an AI agent begins processing them. This eliminates "lost message" bugs if the worker or a subprocess crashes mid-extraction.

Title: Message Claim-Confirm Flow
```mermaid
sequenceDiagram
    participant H as "Hook/API (SessionRoutes)"
    participant Q as "SessionMessageBuffer"
    participant S as "SessionManager"
    participant A as "AI Agent (ClaudeProvider)"
    participant DB as "DatabaseManager"

    H->>S: queueObservation(data)
    S->>Q: enqueue(sessionDbId, message)
    Note over Q: [src/services/worker/SessionManager.ts:175-184]
    
    S->>Q: claimPending(sessionDbId)
    Note over Q: Marks messages as claimed<br/>[src/services/worker/SessionManager.ts:188-195]
    Q-->>S: return PendingMessageWithId[]
    
    S->>A: yield message to generator
    A->>A: AI Agent extracts XML observations
    
    alt Success
        A->>DB: storeObservations()
        A->>S: confirmClaimedMessages(sessionDbId)
        Note over S: [src/services/worker/agents/ResponseProcessor.ts:171-185]()
    else Crash/Hang/Invalid Output
        Note over A: Process terminates or emits prose
        S->>S: respawnPoisonedSession()
        Note over S: [src/services/worker/agents/ResponseProcessor.ts:110-111]()
    end
```
**Sources:** [src/services/worker/SessionManager.ts:175-195](), [src/services/worker/agents/ResponseProcessor.ts:110-111](), [src/services/worker/agents/ResponseProcessor.ts:171-185]()

### Queue Self-Healing and Cleanup
If a worker crashes while messages are in the `claimed` state, they are effectively "stuck." The system provides automated cleanup routines:

*   **Reset Processing**: The `resetProcessingToPending` method moves all messages for a session from a claimed state back to pending [src/services/worker/agents/ResponseProcessor.ts:133-134]().
*   **Poisoned Session Recovery**: If an agent emits non-XML output repeatedly (threshold of 3), `respawnPoisonedSession` kills the underlying SDK process and preserves the pending messages for a fresh attempt [src/services/worker/agents/ResponseProcessor.ts:25-34](), [src/services/worker/agents/ResponseProcessor.ts:110-111]().
*   **Deduplication**: The queue suppresses duplicate tool responses within a window to prevent infinite loops if a client retries a hook [src/services/worker/SessionManager.ts:178-182]().
*   **Stale Pending Message Cleanup**: The `runOneTimeV12_4_3Cleanup` function, executed on startup, identifies and purges `pending_messages` that have been stuck in the 'processing' state for sessions with a high number of such messages (threshold of 10). This prevents indefinite blocking of sessions due to unconfirmed messages [src/services/infrastructure/CleanupV12_4_3.ts:10-10](), [src/services/infrastructure/CleanupV12_4_3.ts:99-108](), [tests/infrastructure/cleanup-v12_4_3.test.ts:137-151]().

**Sources:** [src/services/worker/agents/ResponseProcessor.ts:25-34](), [src/services/worker/agents/ResponseProcessor.ts:133-134](), [src/services/worker/SessionManager.ts:178-182](), [src/services/infrastructure/CleanupV12_4_3.ts:10-10](), [src/services/infrastructure/CleanupV12_4_3.ts:99-108](), [tests/infrastructure/cleanup-v12_4_3.test.ts:137-151]()

---

## Startup Recovery and PID Management

The system uses a robust PID (Process ID) management strategy to prevent "zombie" workers and ensure only one instance of the service manages the database.

### PID File Verification
The `ProcessManager` manages a `worker.pid` file containing the PID and platform-specific metadata [src/services/worker-service.ts:38-47](). This allows the system to verify if a running process is actually the expected worker.

*   **Ownership Verification**: `verifyPidFileOwnership` checks if the current process matches the stored PID [src/services/worker-service.ts:44-44]().
*   **Clean Shutdown Sentinel**: A `.worker-clean-shutdown` file is written during graceful exits [src/services/worker-service.ts:149-152](). Its absence on startup signals a previous crash, triggering diagnostic logging.
*   **Stale File Removal**: `cleanStalePidFile` is called during startup if the previous process is no longer running [src/services/worker-service.ts:43-43]().

### Ghost Port Recovery
A critical aspect of startup recovery is handling "ghost listeners" – situations where a dead worker's inherited socket is held open by its sidecar processes (e.g., ChromaDB's `uvx -> uv -> python` chain), preventing a new worker from binding to the port. This is particularly relevant on Windows where socket handles are inheritable [src/services/worker-spawner.ts:144-149](), [tests/integration/worker-ghost-port-recovery.test.ts:6-14]().

The `isPortInUse` function in `HealthMonitor.ts` first attempts an HTTP health check on Windows. If this fails (e.g., due to a ghost listener that completes TCP handshake but never responds), it falls back to a `net.createServer` probe to definitively check port occupancy [src/services/infrastructure/HealthMonitor.ts:45-89](), [tests/infrastructure/health-monitor.test.ts:112-183]().

If `isPortInUse` confirms the port is bound but no healthy worker responds, `ensureWorkerStarted` attempts to `reclaimGhostListeningPort` [src/services/worker-spawner.ts:133-150](). This function identifies and kills the process tree holding the ghost port, allowing a new worker to start [src/shared/port-reclaim.ts](). This mechanism prevents the system from being wedged by orphaned processes.

Title: Ghost Port Recovery Flow
```mermaid
graph TD
    A[Worker Startup (ensureWorkerStarted)] --> B{Is Port In Use?};
    B -- Yes --> C{HTTP Health Check (Windows)};
    C -- Fails/Timeout --> D{TCP Socket Probe (net.createServer)};
    D -- EADDRINUSE --> E{Port Confirmed In Use};
    E --> F{Is Worker Healthy?};
    F -- No --> G[Attempt reclaimGhostListeningPort];
    G --> H{Reclaimed?};
    H -- Yes --> I[Proceed to Spawn New Worker];
    H -- No --> J[Log Error, Return 'dead'];
    B -- No --> I;
    C -- OK --> K[Worker is Healthy, Return 'ready'/'warming'];
    F -- Yes --> K;
```
**Sources:** [src/services/worker-spawner.ts:133-150](), [src/services/infrastructure/HealthMonitor.ts:45-89](), [tests/infrastructure/health-monitor.test.ts:112-183](), [tests/integration/worker-ghost-port-recovery.test.ts:6-14](), [src/shared/port-reclaim.ts]()

### Session Restoration
When the `SessionManager` starts, it re-initializes sessions from the database but aggressively clears stale identifiers that might cause the AI SDK to attempt an invalid resume.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Stale ID Clearance** | `memorySessionId: null` | Clears the memory session ID on restart to force a fresh context capture (Fixes resume loops) [src/services/worker/SessionManager.ts:83-89](). |
| **Liveness Heartbeat** | `lastGeneratorActivity` | Tracks the last time an AI agent performed work to detect "zombie" generators [src/services/worker/SessionManager.ts:127-127](). |
| **Clean Shutdown Check** | `CLEAN_SHUTDOWN_SENTINEL_PATH` | Reads and deletes the sentinel file at startup to detect previous crashes [src/services/worker-service.ts:147-152](). |
| **One-Time Cleanup** | `runOneTimeV12_4_3Cleanup` | A specific cleanup routine run once per installation to address historical data pollution, including purging observer sessions and stuck pending messages, and wiping ChromaDB [src/services/infrastructure/CleanupV12_4_3.ts:28-75](), [tests/infrastructure/cleanup-v12_4_3.test.ts:98-135](). |

**Sources:** [src/services/worker-service.ts:147-152](), [src/services/worker/SessionManager.ts:83-110](), [src/services/infrastructure/ProcessManager.ts:38-47](), [src/services/infrastructure/CleanupV12_4_3.ts:28-75](), [tests/infrastructure/cleanup-v12_4_3.test.ts:98-135]()

---

## Graceful Shutdown Cascade

The `performGracefulShutdown` function ensures that when the service stops, it cleans up all resources in a specific order to prevent data corruption.

Title: Shutdown Resource Release
```mermaid
graph TD
    subgraph "GracefulShutdown (src/services/infrastructure/GracefulShutdown.ts)"
        START["performGracefulShutdown"]
        HTTP["closeHttpServer"]
        SM["sessionManager.shutdownAll"]
        MCP["mcpClient.close"]
        CHROMA["chromaMcpManager.stop"]
        DBM["dbManager.close"]
        SUP["getSupervisor().stop"]
    end

    START --> HTTP
    HTTP --> SM
    SM --> MCP
    MCP --> CHROMA
    CHROMA --> DBM
    DBM --> SUP
```
**Sources:** [src/services/infrastructure/GracefulShutdown.ts:30-58](), [src/services/worker-service.ts:56-56]()

---

## Provider Error Classification and Generator Restart Logic

The system classifies errors from AI providers (Claude, Gemini, OpenRouter) to determine if a failure is recoverable (transient) or requires a session reset (unrecoverable). This classification directly influences the generator restart logic.

### Quota Detection and Recovery
A specialized classifier, `isQuotaLimitedObserverOutput`, scans raw assistant output for strings indicating rate limits or usage exhaustion [src/sdk/output-classifier.ts:57-72](). 

*   **Behavior**: When quota limits are detected, the system preserves claimed work and resets the session to a pending state rather than confirming and dropping the messages [tests/worker/poison-respawn.test.ts:126-158]().
*   **Generator Persistence**: Quota-triggered exits keep the active session and in-memory buffer alive, allowing the generator to be restarted once the limit resets [tests/worker/poison-respawn.test.ts:160-193]().

### Classification Logic:
The `withRetry` utility function handles retries based on classified errors [src/services/worker/retry.ts:123-175]().

*   **Transient Errors**: HTTP 5xx, network timeouts, and "Overloaded" responses are retried [src/services/worker/ClaudeProvider.ts:82-86](). The `isRetryableKind` function determines if an error is `transient` or `rate_limit` [src/services/worker/retry.ts:103-109]().
*   **Unrecoverable Errors**: Auth failures (401/403) and bad requests (400) trigger an immediate abort of the current generator pass [src/services/worker/ClaudeProvider.ts:68-77]().
*   **Output Classification**: `classifyObserverOutput` distinguishes between valid XML, idle (empty) output, and conversational prose to prevent malformed data from being stored [src/sdk/output-classifier.ts:40-50]().
*   **Per-Attempt Deadline**: Each attempt to an LLM provider has a configurable timeout (`CLAUDE_MEM_LLM_TIMEOUT_MS`). If this deadline is exceeded, the error is classified as `transient` and the `withRetry` mechanism does *not* retry immediately, preventing congestion collapse. Instead, the session is paused, preserving buffered work for a later restart [src/services/worker/retry.ts:141-165](), [tests/worker/llm-timeout.test.ts:91-112]().
*   **Reactive Quota/Auth Handling**: When a provider returns a reactive error (e.g., HTTP 429 for quota, 401 for auth), the `ActiveSession.abortReason` is set to a preserving value (e.g., `quota:quota_exhausted`, `auth:auth_invalid`, `transport:transient`). This ensures the session is paused rather than finalized, allowing for recovery when the condition clears [tests/worker/reactive-quota-abort-reason.test.ts:105-157](). The `abortController` is also explicitly aborted to prevent the pause from being incorrectly booked as a failure [tests/worker/reactive-quota-abort-reason.test.ts:180-192]().

Title: Error Handling Pipeline
```mermaid
graph TD
    subgraph "Provider Logic"
        REQ["Provider Request"]
        ERR["Catch Error"]
        CLASS["classify[Provider]Error"]
        QCLASS["isQuotaLimitedObserverOutput"]
        DECIDE["Check Classified Kind"]
        PER_ATTEMPT_TIMEOUT["Per-Attempt Timeout (resolveLlmTimeoutMs)"]
    end

    REQ --> PER_ATTEMPT_TIMEOUT;
    PER_ATTEMPT_TIMEOUT -- Timeout --> CLASSIFY_TIMEOUT[Classify as 'transient'];
    PER_ATTEMPT_TIMEOUT -- Success/Error --> ERR;
    ERR --> CLASS;
    CLASS --> DECIDE;
    DECIDE -- "transient" --> RETRY["Retry with Backoff (withRetry)"];
    DECIDE -- "rate_limit" --> RETRY;
    DECIDE -- "unrecoverable" --> ABORT["Abort Generator & Log Error"];
    DECIDE -- "quota_exhausted" --> PAUSE_SESSION["Pause Generator (Set abortReason)"];
    DECIDE -- "auth_invalid" --> PAUSE_SESSION;
    CLASSIFY_TIMEOUT --> PAUSE_SESSION;
    
    REQ -- "Success" --> QCLASS;
    QCLASS -- "quota prose" --> PAUSE_SESSION;
```
**Sources:** [src/services/worker/ClaudeProvider.ts:53-161](), [src/sdk/output-classifier.ts:40-72](), [tests/worker/poison-respawn.test.ts:126-193](), [src/services/worker/retry.ts:123-175](), [src/services/worker/retry.ts:103-109](), [src/services/worker/retry.ts:141-165](), [tests/worker/llm-timeout.test.ts:91-112](), [tests/worker/reactive-quota-abort-reason.test.ts:105-157](), [tests/worker/reactive-quota-abort-reason.test.ts:180-192]()

---

# Page: Process Management Deep Dive

# Process Management Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/scripts/bun-runner.js](plugin/scripts/bun-runner.js)
- [plugin/scripts/worker-wrapper.cjs](plugin/scripts/worker-wrapper.cjs)
- [src/services/integrations/install-paths.ts](src/services/integrations/install-paths.ts)
- [src/shared/kill-process-tree.ts](src/shared/kill-process-tree.ts)
- [src/shared/process-identity.ts](src/shared/process-identity.ts)
- [src/shared/spawn.ts](src/shared/spawn.ts)
- [src/supervisor/env-sanitizer.ts](src/supervisor/env-sanitizer.ts)
- [src/supervisor/process-registry.ts](src/supervisor/process-registry.ts)
- [src/supervisor/shutdown.ts](src/supervisor/shutdown.ts)
- [tests/bun-runner.test.ts](tests/bun-runner.test.ts)
- [tests/shared/kill-process-tree-cross-platform.test.ts](tests/shared/kill-process-tree-cross-platform.test.ts)
- [tests/shared/kill-process-tree-identity.test.ts](tests/shared/kill-process-tree-identity.test.ts)
- [tests/shared/kill-process-tree-modes.test.ts](tests/shared/kill-process-tree-modes.test.ts)
- [tests/shared/kill-process-tree-pid-reuse.test.ts](tests/shared/kill-process-tree-pid-reuse.test.ts)
- [tests/shared/spawn-candidate.test.ts](tests/shared/spawn-candidate.test.ts)
- [tests/supervisor/env-sanitizer.test.ts](tests/supervisor/env-sanitizer.test.ts)
- [tests/supervisor/process-registry.test.ts](tests/supervisor/process-registry.test.ts)
- [tests/worker-wrapper-windows-hide.test.ts](tests/worker-wrapper-windows-hide.test.ts)

</details>



This document details claude-mem's multi-layered process management architecture, which prevents zombie process accumulation, coordinates graceful shutdown, and implements platform-specific subprocess lifecycle handling.

## Process Hierarchy

Claude-mem runs as a long-lived daemon that spawns and supervises multiple child processes. The system uses a centralized `Supervisor` and a persistent `ProcessRegistry` to maintain operational integrity across restarts.

| Layer | Code Entities | Responsibility |
| :--- | :--- | :--- |
| **Worker Daemon** | `src/services/infrastructure/ProcessManager.ts` | Manages the worker's own PID file and runtime resolution. |
| **Supervision** | `src/supervisor/index.ts` | The `Supervisor` class manages signals, health, and shutdown cascades. |
| **Registry** | `src/supervisor/process-registry.ts` | The `ProcessRegistry` class tracks all active subprocesses and their start tokens. |
| **NPX CLI** | `src/npx-cli/commands/runtime.ts` | Orchestrates worker/server startup and lifecycle via `spawnPlugin`. |

### System Process Flow

The following diagram bridges the "Natural Language Space" of system operations to the "Code Entity Space" by showing how the worker manages its children and how the CLI interacts with the runtime.

```mermaid
graph TB
    subgraph "CLI_Space"
        Runtime["runtime.ts (src/npx-cli/commands)"]
        SpawnPlugin["spawnPlugin()"]
    end

    subgraph "Worker_Process_Space"
        PM["ProcessManager.ts"]
        Supervisor["Supervisor (supervisor/index.ts)"]
        Registry["ProcessRegistry (supervisor/process-registry.ts)"]
    end

    subgraph "External_Runtime"
        Bun["bun executable (resolved via resolveWorkerRuntimePath)"]
    end

    subgraph "Managed_Subprocesses"
        Chroma["ChromaMcpManager (uvx chroma-mcp)"]
        SDK["SDKAgent / KnowledgeAgent (claude-code CLI)"]
    end

    Runtime -->|"calls"| SpawnPlugin
    SpawnPlugin -->|"executes"| Bun
    PM -->|"locates"| Bun
    PM -->|"writes"| PID["worker.pid (with startToken)"]

    Supervisor --> Registry
    Registry -.->|"tracks PID + startToken"| SDK
    Registry -.->|"tracks PID + startToken"| Chroma

    SDK -.->|"discovered via"| FindClaude["findClaudeExecutable()"]
```

**Sources:** [src/services/infrastructure/ProcessManager.ts:60-122](), [src/supervisor/process-registry.ts:186-215](), [src/npx-cli/commands/runtime.ts:51-66](), [src/shared/find-claude-executable.ts:33-54]()

## PID File Management and Ownership Verification

The worker daemon writes its process metadata to a `worker.pid` file located in the data directory [src/services/infrastructure/ProcessManager.ts:13-14](). To prevent issues where PIDs are reused by the OS (PID wrap-around), claude-mem implements "Process Start Tokens".

### Start Token Mechanism
When a PID is recorded via `writePidFile` [src/services/infrastructure/ProcessManager.ts:131-136](), the system captures a platform-specific `startToken` to uniquely identify that specific process instance:

*   **Linux**: Reads `/proc/[pid]/stat` and extracts the `starttime` field (field 20) [src/shared/process-identity.ts:125-132]().
*   **Windows**: Executes a PowerShell command via `Get-CimInstance Win32_Process` to retrieve the `CreationDate` as a high-precision CIM DATETIME [src/shared/process-identity.ts:75-98](). To maintain performance, Windows lookups are cached for 5 seconds [src/shared/process-identity.ts:72-73]().
*   **macOS/Unix**: Executes `ps -p [pid] -o lstart=` to get the absolute start time string [src/shared/process-identity.ts:146-156]().

### Ownership Guards
To prevent a shutting-down worker from accidentally deleting the PID file of a new successor process (common during rapid restarts), the system uses `removePidFileIfOwner` [src/services/infrastructure/ProcessManager.ts:176-178](). This calls `removeOwnedPidFile` [src/supervisor/shutdown.ts:160-160]() which only deletes the file if the recorded PID matches the expected owner OR if the recorded process is confirmed dead [tests/infrastructure/process-manager.test.ts:184-205]().

**Sources:** [src/services/infrastructure/ProcessManager.ts:131-151](), [src/shared/process-identity.ts:61-184](), [tests/infrastructure/process-manager.test.ts:184-205](), [src/supervisor/shutdown.ts:160-160]()

## Process Registry and Supervision

The `ProcessRegistry` is the central repository for all active child processes. It handles registration, persistent tracking, and session-based reaping.

### Registry Data Flow

```mermaid
graph LR
    subgraph "Code_Methods"
        Reg["ProcessRegistry.register()"]
        Unreg["ProcessRegistry.unregister()"]
        Prune["ProcessRegistry.pruneDeadEntries()"]
    end

    subgraph "Storage_Entities"
        Entries["Map<id, ManagedProcessInfo>"]
        Runtime["Map<id, ChildProcess>"]
        File["supervisor-registry.json (paths.supervisorRegistry)"]
    end

    Reg --> Entries
    Reg --> Runtime
    Entries -->|"persist()"| File
    Prune -->|"isPidAlive()"| Entries
    Unreg --> Entries
```

The `ProcessRegistry` class [src/supervisor/process-registry.ts:94-94]() manages `ManagedProcessInfo` [src/supervisor/process-registry.ts:20-26]() entries.
*   `initialize()`: Loads persisted process information from `supervisor-registry.json` [src/supervisor/process-registry.ts:116-120]() and prunes entries for dead processes [src/supervisor/process-registry.ts:136-136]().
*   `register(id, processInfo, processRef)`: Adds a new process to the registry and optionally stores its `ChildProcess` reference [src/supervisor/process-registry.ts:142-148]().
*   `unregister(id)`: Removes a process from the registry [src/supervisor/process-registry.ts:151-157]().
*   `pruneDeadEntries()`: Iterates through all registered processes and removes those that are no longer alive according to `isPidAlive()` [src/supervisor/process-registry.ts:186-205]().
*   `reapSession(sessionId)`: Terminates all processes associated with a given session ID [src/supervisor/process-registry.ts:207-214]().

**Sources:** [src/supervisor/process-registry.ts:94-94](), [src/supervisor/process-registry.ts:20-26](), [src/supervisor/process-registry.ts:116-120](), [src/supervisor/process-registry.ts:136-136](), [src/supervisor/process-registry.ts:142-148](), [src/supervisor/process-registry.ts:151-157](), [src/supervisor/process-registry.ts:186-205](), [src/supervisor/process-registry.ts:207-214]()

## Zombie Prevention and Reaping

Claude-mem ensures no orphan processes remain through a combination of synchronous waiting and signal-based reaping.

### Reaping Logic
When reaping processes (e.g., during session end or cleanup), the system uses a two-stage approach defined by constants:
*   **SIGTERM**: Sends a termination signal and waits up to `REAP_SESSION_SIGTERM_TIMEOUT_MS` (5,000ms) [src/supervisor/process-registry.ts:15-15]().
*   **SIGKILL**: If the process is still alive after the timeout, it sends a forceful kill signal [src/supervisor/process-registry.ts:16-16]().

The `waitForExit` function [src/supervisor/process-registry.ts:57-65]() polls every 100ms until all tracked PIDs are no longer alive or the deadline is reached.

The `killProcessTree` function [src/shared/kill-process-tree.ts:113-117]() is crucial for ensuring that entire process trees are terminated. It handles platform-specific details:
*   **POSIX (Linux/macOS)**: Collects descendant PIDs using `pgrep -P` and signals them (leaves first) [src/shared/kill-process-tree.ts:160-160](). In 'graceful' mode, it sends `SIGTERM`, waits, then `SIGKILL`. In 'immediate' mode, it goes straight to `SIGKILL` [src/shared/kill-process-tree.ts:68-68]().
*   **Windows**: Uses `taskkill /PID /T /F` to terminate the process and its entire subtree [src/shared/kill-process-tree.ts:139-143]().

A critical aspect of `killProcessTree` is its robust handling of PID reuse. Before sending any signal, it re-validates the process identity using `isSameProcess` and the `expectedStartToken` [src/shared/kill-process-tree.ts:129-134](). This prevents accidentally killing an unrelated process that has reused a PID. This is further tested in `tests/shared/kill-process-tree-pid-reuse.test.ts` [tests/shared/kill-process-tree-pid-reuse.test.ts:119-161]().

### Shutdown Cascade
The `runShutdownCascade` function [src/supervisor/shutdown.ts:15-137]() orchestrates the graceful shutdown of all managed child processes. It first attempts to `SIGTERM` all children, waits for their exit, and then `SIGKILL`s any remaining survivors. It also reaps descendants whose root process might have died but left children orphaned [src/supervisor/shutdown.ts:115-122]().

**Sources:** [src/supervisor/process-registry.ts:15-16](), [src/supervisor/process-registry.ts:57-65](), [src/shared/kill-process-tree.ts:113-117](), [src/shared/kill-process-tree.ts:160-160](), [src/shared/kill-process-tree.ts:68-68](), [src/shared/kill-process-tree.ts:139-143](), [src/shared/kill-process-tree.ts:129-134](), [tests/shared/kill-process-tree-pid-reuse.test.ts:119-161](), [src/supervisor/shutdown.ts:15-137]()

## Environment Sanitization

Subprocesses, especially those interacting with external tools or SDKs, require a clean and controlled environment. The `sanitizeEnv` function [src/supervisor/env-sanitizer.ts:49-61]() filters environment variables to prevent unintended leakage or conflicts.

### Sanitization Rules
*   **Prefix Stripping**: Removes variables starting with `CLAUDECODE_` or `CLAUDE_CODE_` [src/supervisor/env-sanitizer.ts:6-6]().
*   **Exact Match Stripping**: Removes specific variables like `CLAUDECODE`, `CLAUDE_CODE_SESSION`, `CLAUDE_CODE_ENTRYPOINT`, and `MCP_SESSION_ID` [src/supervisor/env-sanitizer.ts:7-12]().
*   **Preservation List**: Explicitly preserves essential variables such as `CLAUDE_CODE_OAUTH_TOKEN`, `CLAUDE_CODE_GIT_BASH_PATH`, AWS/GCP credentials, and proxy settings (`HTTP_PROXY`, `HTTPS_PROXY`, etc.) [src/supervisor/env-sanitizer.ts:28-47](). This ensures SDK subprocesses have necessary authentication and network access without inheriting sensitive or conflicting internal variables.

This sanitization is applied when spawning new processes, for example, by the `bun-runner.js` script [plugin/scripts/bun-runner.js:154-154]() and the `worker-wrapper.cjs` [plugin/scripts/worker-wrapper.cjs:2-2]() which passes `process.env` to the inner worker.

**Sources:** [src/supervisor/env-sanitizer.ts:49-61](), [src/supervisor/env-sanitizer.ts:6-6](), [src/supervisor/env-sanitizer.ts:7-12](), [src/supervisor/env-sanitizer.ts:28-47](), [plugin/scripts/bun-runner.js:154-154](), [plugin/scripts/worker-wrapper.cjs:2-2]()

## Platform-Specific Handling

### Runtime Resolution
The `getBunAbsolutePath` function [src/services/integrations/install-paths.ts:81-99]() locates the `bun` runtime across different environments. It checks environment variables (`BUN`, `BUN_PATH`), standard installation directories (Homebrew, Snap, etc.), and falls back to a PATH lookup using `which` or `where` [src/services/integrations/install-paths.ts:81-99](). The `bun-runner.js` script also implements its own `findBun` logic [plugin/scripts/bun-runner.js:23-82]() to ensure Bun is found reliably.

### Windows Optimization
Windows requires special handling for process discovery and timeouts:
*   **Timeouts**: `getPlatformTimeout` multiplies base durations by a `WINDOWS_MULTIPLIER` of 2.0 to account for slower process creation and I/O [src/services/infrastructure/ProcessManager.ts:180-183]().
*   **Process Spawning**: Uses `spawnHidden` [src/shared/spawn.ts:13-19]() with `windowsHide: true` to prevent console windows from popping up [src/shared/spawn.ts:18-18](). This is also explicitly used in `bun-runner.js` [plugin/scripts/bun-runner.js:153-154]() and `worker-wrapper.cjs` [plugin/scripts/worker-wrapper.cjs:2-2]().
*   **Command Resolution**: `lookupWindowsCommand` [src/shared/spawn.ts:112-117]() handles Windows-specific command resolution, including `volta` shims and prioritizing `.exe` over `.cmd` files [src/shared/spawn.ts:70-90](). This logic is tested in `tests/bun-runner.test.ts` [tests/bun-runner.test.ts:93-108]() and `tests/shared/spawn-candidate.test.ts` [tests/shared/spawn-candidate.test.ts:1-1]().
*   **`cmd.exe` Invocation**: `buildSpawnSyncInvocation` [src/shared/spawn.ts:119-149]() correctly constructs command lines for `cmd.exe` when executing `.cmd` or `.bat` files, ensuring proper quoting and argument handling via `windowsVerbatimArguments: true` [src/shared/spawn.ts:130-140](). This addresses issues with long `PATH` variables [plugin/scripts/bun-runner.js:161-165]().

### Claude Executable Discovery
The system uses `findClaudeExecutable` [src/shared/find-claude-executable.ts:91-109]() to locate the Claude Code CLI. It performs a "Capability Probe" using `CAPABILITY_PROBE_ARGS` (`--permission-mode dontAsk --version`) [src/shared/find-claude-executable.ts:54-54](). This ensures the CLI version is compatible and won't hang on permission prompts [src/shared/find-claude-executable.ts:6-16]().

**Sources:** [src/services/integrations/install-paths.ts:81-99](), [plugin/scripts/bun-runner.js:23-82](), [src/services/infrastructure/ProcessManager.ts:180-183](), [src/shared/spawn.ts:13-19](), [src/shared/spawn.ts:18-18](), [plugin/scripts/bun-runner.js:153-154](), [plugin/scripts/worker-wrapper.cjs:2-2](), [src/shared/spawn.ts:112-117](), [src/shared/spawn.ts:70-90](), [tests/bun-runner.test.ts:93-108](), [tests/shared/spawn-candidate.test.ts:1-1](), [src/shared/spawn.ts:119-149](), [src/shared/spawn.ts:130-140](), [plugin/scripts/bun-runner.js:161-165](), [src/shared/find-claude-executable.ts:91-109](), [src/shared/find-claude-executable.ts:54-54](), [src/shared/find-claude-executable.ts:6-16]()

## Key Process Management Functions

| Function | Responsibility |
| :--- | :--- |
| `getBunAbsolutePath` | Locates the Bun executable for spawning the worker [src/services/integrations/install-paths.ts:81-99](). |
| `captureProcessStartToken` | Generates a unique token based on process start time [src/shared/process-identity.ts:122-164](). |
| `verifyPidFileOwnership` | Validates if a PID file belongs to a live process or a reused PID [src/supervisor/process-registry.ts:74-92](). |
| `sanitizeEnv` | Filters environment variables for child processes [src/supervisor/env-sanitizer.ts:49-61](). |
| `killProcessTree` | Terminates a process and its entire descendant tree, with PID reuse protection [src/shared/kill-process-tree.ts:113-117](). |
| `waitForExit` | Polls until a set of processes have terminated or timeout occurs [src/supervisor/process-registry.ts:57-65](). |
| `spawnHidden` | Spawns child processes with `windowsHide: true` on Windows [src/shared/spawn.ts:13-19](). |

**Sources:** [src/services/integrations/install-paths.ts:81-99](), [src/shared/process-identity.ts:122-164](), [src/supervisor/process-registry.ts:74-92](), [src/supervisor/env-sanitizer.ts:49-61](), [src/shared/kill-process-tree.ts:113-117](), [src/supervisor/process-registry.ts:57-65](), [src/shared/spawn.ts:13-19]()

---

# Page: Privacy, Telemetry and Data Controls

# Privacy, Telemetry and Data Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/telemetry.mdx](docs/public/telemetry.mdx)
- [src/npx-cli/commands/telemetry.ts](src/npx-cli/commands/telemetry.ts)
- [src/services/telemetry/backfill.ts](src/services/telemetry/backfill.ts)
- [src/services/telemetry/scrub.ts](src/services/telemetry/scrub.ts)
- [src/services/telemetry/skill-id.ts](src/services/telemetry/skill-id.ts)
- [src/services/worker/http/shared.ts](src/services/worker/http/shared.ts)
- [src/services/worker/validation/PrivacyCheckValidator.ts](src/services/worker/validation/PrivacyCheckValidator.ts)
- [src/utils/tag-stripping.ts](src/utils/tag-stripping.ts)
- [tests/preload.ts](tests/preload.ts)
- [tests/telemetry/backfill.test.ts](tests/telemetry/backfill.test.ts)
- [tests/telemetry/scrub.test.ts](tests/telemetry/scrub.test.ts)
- [tests/telemetry/skill-id.test.ts](tests/telemetry/skill-id.test.ts)
- [tests/utils/tag-stripping.test.ts](tests/utils/tag-stripping.test.ts)
- [tests/worker/privacy-check-validator.test.ts](tests/worker/privacy-check-validator.test.ts)
- [tests/worker/skill-invoked-telemetry.test.ts](tests/worker/skill-invoked-telemetry.test.ts)

</details>



## Purpose and Scope

Privacy Controls in `claude-mem` enable users and the system to mark content that should not be persisted to the observation database. This system ensures sensitive information (API keys, internal URLs, temporary context, personal notes) remains visible to the AI agent during the current session but never reaches long-term storage or search indices.

This page covers the tag-based privacy system, the edge processing architecture for data sanitization, the implementation of telemetry privacy, and the validation logic within the worker service.

---

## The Privacy Tag System

The system implements a tag-based approach for meta-observation control, allowing both users and system components to exclude content from memory.

### Supported Tags

| Tag | Purpose | Source |
| :--- | :--- | :--- |
| `<private>` | User-level tag for manual privacy control. | User Input |
| `<claude-mem-context>` | System-level tag for auto-injected observations to prevent recursive storage. | Context Builder |
| `<system_instruction>` | Injected instructions that should not be persisted. | System |
| `<system-instruction>` | Alternative hyphenated system instruction tag. | System |
| `<system-reminder>` | Claude Code-injected system reminders (e.g., CLAUDE.md contents). | Claude Code |
| `<persisted-output>` | Large tool outputs that should be skipped to save tokens/storage. | System |

### Behavior and Constraints
- **Recursive Protection**: Content wrapped in `<claude-mem-context>` is stripped to prevent the system from "remembering" its own injected memories.
- **System Reminder Filtering**: The `SYSTEM_REMINDER_REGEX` specifically identifies and removes `<system-reminder>` blocks to ensure they don't pollute extracted memories [src/utils/tag-stripping.ts:19-19]().
- **ReDoS Protection**: The system counts tags before processing and enforces a `MAX_TAG_COUNT` of 100 to prevent Regular Expression Denial of Service attacks [src/utils/tag-stripping.ts:37-43]().
- **Internal Protocols**: Certain tags like `<task-notification>` are identified as internal protocol payloads and are excluded from standard prompt processing [src/utils/tag-stripping.ts:56-64]().

Sources: [src/utils/tag-stripping.ts:1-64](), [tests/utils/tag-stripping.test.ts:154-167]()

---

## Architecture: Edge Processing for Sanitization

### Design Principle
Privacy filtering follows an **edge processing pattern**. Content is sanitized at the entry point—immediately upon arrival at the Worker Service via HTTP routes—before it is queued for extraction or reaches the database. This ensures that the `SessionManager` and subsequent AI agent extraction logic only ever see sanitized data.

### Data Flow and Code Entities

The following diagram illustrates how raw content is transformed into sanitized entities within the codebase, bridging the gap between Natural Language and Code Entities.

**Natural Language Space to Code Entity Space Mapping**

```mermaid
graph TD
    UserPrompt["User Prompt (Natural Language)"] -->|POST /api/sessions/user-prompt| SessionRoutes["SessionRoutes.handleUserPromptSubmit()"]
    ToolOutput["Tool Output (JSON/Text)"] -->|POST /api/sessions/observations| IngestObservation["ingestObservation()"]

    subgraph "Sanitization Layer (Code Entity Space)"
        SessionRoutes -->|Calls| StripTags1["stripMemoryTags()"]
        IngestObservation -->|Calls| StripTags2["stripMemoryTags()"]
        
        StripTags1 -->|File: src/utils/tag-stripping.ts| StripTagsFn["stripTags()"]
        StripTags2 -->|File: src/utils/tag-stripping.ts| StripTagsFn
        
        IngestObservation -->|Calls| PrivacyCheck["PrivacyCheckValidator.checkUserPromptPrivacy()"]
    end

    subgraph "Worker & Storage"
        StripTagsFn -->|Queueing| SessionManager["SessionManager.queueObservation()"]
        SessionManager -->|Extraction| ResponseProcessor["ResponseProcessor.processAgentResponse()"]
        ResponseProcessor -->|INSERT| SessionStore["SessionStore.storeObservations()"]
    end

    style StripTags1 font-weight:bold
    style StripTags2 font-weight:bold
    style StripTagsFn font-style:italic
    style PrivacyCheck font-weight:bold
```

Sources: [src/services/worker/http/shared.ts:136-140](), [src/services/worker/http/shared.ts:13-13](), [src/services/worker/validation/PrivacyCheckValidator.ts:8-51]()

---

## Telemetry Privacy

`claude-mem` includes anonymous usage analytics via PostHog, which is **opt-out** [docs/public/telemetry.mdx:10-10](). Privacy is maintained through a strict "allow-then-redact" strategy.

### Scrubbing and Whitelisting
- **Property Whitelist**: Only specific keys defined in `ALLOWED_PROPERTY_KEYS` (e.g., `version`, `os`, `duration_ms`, `tokens_input`) may ever leave the machine [src/services/telemetry/scrub.ts:8-173]().
- **Automatic Redaction**: Everything else—paths, project names, prompts, queries, emails, IPs, and environment values—is dropped silently [src/services/telemetry/scrub.ts:4-6]().
- **Post-Processing**: The `scrubProperties` function iterates through incoming event data and only copies values whose keys exist in the whitelist [src/services/telemetry/scrub.ts:200-205]().

### Opt-Out Mechanisms
Users can disable telemetry via:
1. Command line: `npx claude-mem telemetry disable` [src/npx-cli/commands/telemetry.ts:112-112]().
2. Environment variables: `DO_NOT_TRACK=1` or `CLAUDE_MEM_TELEMETRY=0` [src/npx-cli/commands/telemetry.ts:5-5]().
3. Configuration file: Modifying `telemetry.json` [src/npx-cli/commands/telemetry.ts:103-103]().

**Telemetry Data Flow**
```mermaid
graph TD
    A[Event Triggered] --> B{Telemetry Enabled?};
    B -- Yes --> C[Collect Raw Properties];
    C --> D{scrubProperties()};
    D --> E[Apply ALLOWED_PROPERTY_KEYS Whitelist];
    E --> F[Redact Sensitive Data];
    F --> G[Rollup High-Volume Events];
    G --> H[Send to PostHog];
    B -- No --> I[Discard Event];
    D -- Discarded Keys --> J[Silently Dropped];
    style J fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [docs/public/telemetry.mdx:8-40](), [src/services/telemetry/scrub.ts:1-173](), [src/npx-cli/commands/telemetry.ts:1-130](), [tests/telemetry/scrub.test.ts:5-30]()

### Historical Backfill
`claude-mem` performs a one-time historical backfill of anonymized daily activity rollups to PostHog [src/services/telemetry/backfill.ts:24-27](). This ensures growth metrics cover activity that predates telemetry shipping.
- **Anonymization**: Only counts and sums are shipped; never titles, text, prompts, project names, or any raw string column [src/services/telemetry/backfill.ts:28-31]().
- **Idempotency**: A completion marker (`~/.claude-mem/backfill.json`) prevents duplicate sends, and deterministic per-event UUIDs ensure that re-runs replace existing data rather than appending new rows [src/services/telemetry/backfill.ts:34-37](), [src/services/telemetry/backfill.ts:101-104]().
- **Schema Versioning**: The `BACKFILL_VERSION` ensures that if new keys are added to the rollup, older installs will re-run the backfill to include the enriched series [src/services/telemetry/backfill.ts:95-106]().

Sources: [src/services/telemetry/backfill.ts:1-187](), [tests/telemetry/backfill.test.ts:1-197]()

---

## Implementation Details

### Privacy Check Validation
The `PrivacyCheckValidator` class provides static logic to decide if an ingestion operation (observation extraction or summarization) should proceed based on the privacy state of the associated user prompt [src/services/worker/validation/PrivacyCheckValidator.ts:8-51]().

- **Absent Row**: If the `user_prompts` row is missing (e.g., due to a race condition during session init), the system logs a warning but allows ingestion to prevent freezing the session [src/services/worker/validation/PrivacyCheckValidator.ts:31-38]().
- **Empty After Stripping**: If the prompt is empty or whitespace-only after privacy tags are removed, the operation is suppressed with a `private` reason [src/services/worker/validation/PrivacyCheckValidator.ts:40-47]().

Sources: [src/services/worker/validation/PrivacyCheckValidator.ts:8-51](), [tests/worker/privacy-check-validator.test.ts:1-34]()

### Integration with Agent Pipeline
The `ingestObservation` function in `src/services/worker/http/shared.ts` is a key entry point for observations. It performs several privacy and filtering checks before queuing the observation for processing:
1. **Project Exclusion**: Checks if the current working directory's project is in `CLAUDE_MEM_EXCLUDED_PROJECTS` [src/services/worker/http/shared.ts:75-77]().
2. **Tool Exclusion**: Checks if the `toolName` is in `CLAUDE_MEM_SKIP_TOOLS` [src/services/worker/http/shared.ts:81-83]().
3. **Session Memory Meta**: Skips file operations on `session-memory` paths to prevent internal memory files from being observed [src/services/worker/http/shared.ts:98-104]().
4. **Privacy Check Validator**: Calls `PrivacyCheckValidator.checkUserPromptPrivacy` to ensure the prompt is not entirely private [src/services/worker/http/shared.ts:123-133]().
5. **Tag Stripping**: `stripMemoryTags` is applied to `toolInput` and `toolResponse` before they are stored or queued [src/services/worker/http/shared.ts:136-140]().

Sources: [src/services/worker/http/shared.ts:67-168]()

### Skill Telemetry Scrubbing
When a `Skill` tool is invoked, `claude-mem` captures a `skill_invoked` telemetry event. This event is carefully scrubbed to prevent sensitive information leakage:
- **Skill ID Classification**: `classifySkillId` determines if a skill is `first_party` or `third_party`. Third-party skill names are collapsed to `other` to avoid sending arbitrary strings [src/services/telemetry/skill-id.ts:66-101]().
- **Argument Redaction**: Arguments passed to skills (e.g., file paths, queries) are not included in the telemetry event [tests/worker/skill-invoked-telemetry.test.ts:98-102]().
- **No Raw Output**: The `toolResponse` from a skill is never sent in telemetry [tests/worker/skill-invoked-telemetry.test.ts:102-102]().

Sources: [src/services/worker/http/shared.ts:85-93](), [src/services/telemetry/skill-id.ts:1-107](), [tests/worker/skill-invoked-telemetry.test.ts:86-118]()

---

## Storage Policy: What is/isn't Stored

| Data Category | Stored? | Table / Location | Sanitization Applied |
| :--- | :--- | :--- | :--- |
| **User Prompts** | Yes | `user_prompts` | Yes (via `stripMemoryTags`) |
| **Tool Inputs/Outputs** | Yes | `tool_uses` (v51+), `observations` | Yes (via `stripMemoryTags`) |
| **Privacy Tags** | No | N/A | Entire block removed at the edge |
| **Protocol Payloads** | No | N/A | Filtered via `isInternalProtocolPayload` |
| **Telemetry** | Anonymous | PostHog | Strict whitelist scrubbing |
| **Model IDs** | Yes | `observations` | No (whitelisted for performance tracking) |

### Code Entity Association

This diagram shows the relationship between the session lifecycle and the storage entities.

```mermaid
graph LR
    subgraph "ActiveSession (Memory)"
        AS["ActiveSession [src/services/worker-types.ts]"]
        AS -->|Tracks| CH["conversationHistory"]
        AS -->|Tracks| CM["claimedMessageIds"]
    end

    subgraph "Persistent Storage (SQLite)"
        UP["user_prompts Table"]
        OBS["observations Table"]
        SUM["session_summaries Table"]
        TU["tool_uses Table"]
    end

    AS -->|Reference| UP
    IngestObservation["ingestObservation()"] -->|Writes| TU
    ResponseProcessor["ResponseProcessor.processAgentResponse()"] -->|Writes| OBS
    ResponseProcessor -->|Writes| SUM

    style AS stroke-dasharray: 5 5
```
Sources: [src/services/worker/http/shared.ts:152-168](), [src/services/worker-types.ts:9-61]()

---

# Page: Performance and Optimization

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/worker/DatabaseManager.ts](src/services/worker/DatabaseManager.ts)
- [src/services/worker/RateLimitStore.ts](src/services/worker/RateLimitStore.ts)
- [tests/fk-constraint-fix.test.ts](tests/fk-constraint-fix.test.ts)
- [tests/session_id_usage_validation.test.ts](tests/session_id_usage_validation.test.ts)
- [tests/sqlite/session-store-migrations.test.ts](tests/sqlite/session-store-migrations.test.ts)
- [tests/sqlite/session-store-synced-at.test.ts](tests/sqlite/session-store-synced-at.test.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts)
- [tests/worker/rate-limit-store.test.ts](tests/worker/rate-limit-store.test.ts)
- [tests/worker/sync/outbox-growth.test.ts](tests/worker/sync/outbox-growth.test.ts)
- [tests/worker/sync/session-identity-is-stable.test.ts](tests/worker/sync/session-identity-is-stable.test.ts)

</details>





This page covers token cost management, context window budget controls, search performance design, and runtime optimizations in `claude-mem`. The primary concern is keeping the context block injected at each session start as token-efficient as possible while still delivering relevant history through optimized database and search strategies.

---

## Database Optimization

The system utilizes `bun:sqlite` with specific performance pragmas to ensure low-latency synchronous operations even under high observation write loads.

### SQLite Performance Tuning
In `SessionStore`, the database is initialized with critical performance optimizations to handle the dual-database architecture:
- **Write-Ahead Logging (WAL)**: `PRAGMA journal_mode = WAL` allows multiple readers and one writer to operate concurrently without blocking, significantly improving performance for the async message queue [tests/sqlite/session-store-migrations.test.ts:5-5]().
- **Normal Synchronous Mode**: `PRAGMA synchronous = NORMAL` reduces the number of disk syncs while maintaining integrity in WAL mode [tests/sqlite/session-store-migrations.test.ts:5-5]().
- **Foreign Key Constraints**: Enabled via `PRAGMA foreign_keys = ON` to ensure referential integrity during cascade deletes of session data [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:70-70]().
- **Journal Size Limit**: Configured to `4194304` (4MB) to prevent the WAL file from growing indefinitely [tests/sqlite/session-store-migrations.test.ts:5-5]().

### Schema Maintenance and Indexing
`SessionStore` performs incremental schema updates during constructor execution to maintain performance as the codebase evolves [tests/sqlite/session-store-synced-at.test.ts:59-59]().
- **Indexing Strategy**: The system ensures unique indices on content hashes to prevent duplicate observation processing [tests/sqlite/session-store-migrations.test.ts:90-94]().
- **Composite Identity**: Composite unique indices are enforced on `(platform_source, content_session_id)` to ensure fast lookups across different IDE platforms [tests/sqlite/session-store-migrations.test.ts:154-169]().

**Sources:** [tests/sqlite/session-store-migrations.test.ts:5-5](), [tests/sqlite/session-store-migrations.test.ts:90-94](), [tests/sqlite/session-store-migrations.test.ts:154-169](), [tests/sqlite/session-store-synced-at.test.ts:59-59](), [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:70-70]()

---

## Token Economics and Heuristics

`claude-mem` tracks token usage to provide ROI (Return on Investment) metrics for memory and to stay within provider limits.

### Token Metrics and Display
The system manages token economics through various settings in `SettingsDefaultsManager`:
- **Visibility Toggles**: Users can toggle visibility for read tokens (`CLAUDE_MEM_CONTEXT_SHOW_READ_TOKENS`), work tokens, and savings amounts [src/shared/SettingsDefaultsManager.ts:113-116]().
- **Context Limits**: `CLAUDE_MEM_CONTEXT_OBSERVATIONS` defaults to 50, limiting the number of injected memories to prevent context bloat [src/shared/SettingsDefaultsManager.ts:93-93]().
- **Semantic Injection**: When enabled via `CLAUDE_MEM_SEMANTIC_INJECT`, the system limits additional context to the top-N most relevant observations (default 5) to balance utility vs. token cost [src/shared/SettingsDefaultsManager.ts:134-135]().

### Removal of Client-Side Truncation
As of version 13.9.2, the system removed hardcoded client-side context truncation (previously a 20-message or 100k-token cap) in the provider layer [CHANGELOG.md:41-58](). The full conversation history is now sent to the provider, allowing the model to manage its own context window natively without silent history corruption.

**Sources:** [src/shared/SettingsDefaultsManager.ts:91-136](), [CHANGELOG.md:41-58]()

---

## Search Performance and Batching

### Search Path Decision Tree
To minimize latency, the search architecture orchestrates a strategy that bridges vector space and structured data.

```mermaid
graph TD
    REQ["sessionInitHandler.execute()<br/>'src/cli/handlers/session-init.ts'"] --> Q{"Semantic Inject Enabled?"}
    
    Q -- "No" --> WORKER["/api/sessions/init<br/>(SQLite Only)"]
    Q -- "Yes" --> SEM["/api/context/semantic<br/>'src/cli/handlers/session-init.ts'"]
    
    SEM --> CHROMA["ChromaSync.search()<br/>'src/services/sync/ChromaSync.ts'"]
    CHROMA --> HYD["SQLite Hydration<br/>'src/services/sync/ChromaSync.ts'"]
    HYD --> RES["ChromaDocument[]"]
```

### Batching and Vector Sync
- **Chroma Batching**: `ChromaSync` processes document additions in batches of 100 (`BATCH_SIZE = 100`) to optimize network round-trips to the vector database [src/services/sync/ChromaSync.ts:97-97]().
- **Lazy Loading**: To keep the `cmem-sdk` lightweight, `ChromaSync` uses lazy CJS requirements for SQLite-coupled modules, ensuring they are only loaded when vector-to-structured hydration is actually required [src/services/sync/ChromaSync.ts:23-36]().
- **Content Hashing**: Observations are deduplicated using SHA-256 hashes of their content before storage [src/services/sqlite/SessionStore.ts:15-15]().

**Sources:** [src/services/sync/ChromaSync.ts:93-136](), [src/cli/handlers/session-init.ts:149-160](), [src/services/sqlite/SessionStore.ts:15-18]()

---

## Context Window Management

The injected context block (often referred to as `MEMORY.md`) is the primary token surface.

### Progressive Disclosure
The system uses a layered workflow to ensure only the most relevant information is in the immediate context window:
1. **Recent History**: The most recent `CLAUDE_MEM_CONTEXT_SESSION_COUNT` sessions (default 10) [src/shared/SettingsDefaultsManager.ts:119-119]().
2. **Summaries**: High-level summaries of past work enabled via `CLAUDE_MEM_CONTEXT_SHOW_LAST_SUMMARY` [src/shared/SettingsDefaultsManager.ts:120-120]().
3. **Tag Stripping**: The system aggressively strips internal protocol tags (e.g., `<private>`, `<system-reminder>`) from prompts and assistant messages before storage or injection to save tokens and maintain privacy [plugin/scripts/context-generator.cjs:10-10](), [src/cli/handlers/summarize.ts:9-9]().

### UI-Driven Optimization
The `SettingsRoutes` and `SettingsManager` allow the Web UI to update performance-impacting parameters at runtime, such as the `CLAUDE_MEM_MODEL` or the `CLAUDE_MEM_CONTEXT_OBSERVATIONS` count [src/services/worker/http/routes/SettingsRoutes.ts:77-106]().

**Context Generation Data Flow**
```mermaid
flowchart LR
    subgraph "Data_Source"
        DB[("SessionStore<br/>'src/services/sqlite/SessionStore.ts'")]
    end

    subgraph "Processing_Logic"
        CG["context-generator.cjs<br/>'plugin/scripts/context-generator.cjs'"]
        TS["tag-stripping.ts<br/>'src/utils/tag-stripping.ts'"]
    end

    subgraph "Integration"
        SIH["session-init.ts<br/>'src/cli/handlers/session-init.ts'"]
        CC["Claude Code"]
    end

    DB -- "ObservationRecord" --> CG
    CG -- "stripMemoryTags" --> TS
    TS -- "MEMORY.md" --> SIH
    SIH -- "hookSpecificOutput" --> CC
```

**Sources:** [src/shared/SettingsDefaultsManager.ts:113-123](), [plugin/scripts/context-generator.cjs:1-10](), [src/cli/handlers/session-init.ts:166-173]()

---

## Resource Cleanup and Resilience

### PID Management and Shutdown
To ensure the worker service doesn't leave orphaned processes or corrupted state:
- **Owner-Guarded Cleanup**: `removePidFileIfOwner` ensures that a shutting-down worker only deletes its own PID file, preventing it from clobbering the PID file of a new successor process [src/services/infrastructure/ProcessManager.ts:176-178]().
- **Start Token Verification**: The system uses `captureProcessStartToken` to verify PID ownership, ensuring that the process being managed is indeed the one the system started [src/services/infrastructure/ProcessManager.ts:131-136]().

### Dependency Health
The system snapshots dependency health (Bun, uv, Python) and surfaces it via `/api/settings/dependency-health` to detect performance degradation caused by missing environment requirements [src/services/worker/http/routes/SettingsRoutes.ts:43-45]().

**Sources:** [src/services/infrastructure/ProcessManager.ts:124-178](), [src/services/worker/http/routes/SettingsRoutes.ts:30-45](), [CHANGELOG.md:63-72]()

---

## Rate Limiting

The `RateLimitStore` manages and responds to rate limit events from AI providers, particularly Anthropic's Claude. This mechanism prevents excessive API calls that could lead to service interruptions or unexpected billing.

### Rate Limit Store Architecture
The `RateLimitStore` is an in-memory singleton (`globalRateLimitStore`) that tracks rate limit information across different time windows (e.g., `five_hour`, `seven_day`, `overage`).
- **`RateLimitInfo`**: This interface defines the structure of rate limit data, including `status` (allowed, allowed_warning, rejected), `resetsAt` (epoch milliseconds), `rateLimitType`, and `utilization` [src/services/worker/RateLimitStore.ts:39-48]().
- **`set(info)`**: Records a new rate limit snapshot. It uses a "last-write-wins" strategy per `RateLimitBucketKey` (e.g., `five_hour`, `seven_day_opus`, or `default` if `rateLimitType` is missing) [src/services/worker/RateLimitStore.ts:64-68]().
- **`get(type)`**: Retrieves the latest snapshot for a specific `RateLimitWindow` or the `default` bucket [src/services/worker/RateLimitStore.ts:73-76]().
- **`extractRateLimitInfo(message)`**: Parses incoming SDK messages to identify and extract `RateLimitInfo` payloads, supporting both new `rate_limit_event` types and legacy `system` messages with `rate_limit` subtypes [src/services/worker/RateLimitStore.ts:114-123]().

### Quota-Aware Abort Logic
The system implements logic to abort AI agent operations when rate limits are approached or exceeded, especially for subscription users.
- **`shouldAbortForQuota(authMethod, store, now)`**: This function determines if an operation should be aborted based on the current rate limit status and the authentication method.
    - **API Key Users**: Operations are generally *not* aborted for API key users, as they authorize per-call spend [tests/worker/rate-limit-store.test.ts:96-117]().
    - **Subscription Users (CLI/OAuth)**: Operations are aborted if utilization crosses predefined thresholds (e.g., 95% for `five_hour` window) or if the status is `rejected` [src/services/worker/RateLimitStore.ts:174-175](), [tests/worker/rate-limit-store.test.ts:137-147]().
- **`isNewRejection(previous, next)`**: Prevents redundant `usage_limit_hit` events by only triggering when a new rejection occurs or the reset time changes, indicating a fresh exhaustion of the quota [src/services/worker/RateLimitStore.ts:133-140]().
- **`minutesUntilReset(resetsAt, now)`**: Calculates the remaining time until a rate limit window resets, flooring at 0. It handles potential discrepancies in `resetsAt` units (seconds vs. milliseconds) [src/services/worker/RateLimitStore.ts:147-151]().

### Rate Limit Event Flow
```mermaid
graph TD
    SDK_MSG["SDK Stream Message"] --> EXTRACT["extractRateLimitInfo()<br/>'src/services/worker/RateLimitStore.ts'"]
    EXTRACT -- "RateLimitInfo" --> STORE["globalRateLimitStore.set()<br/>'src/services/worker/RateLimitStore.ts'"]
    STORE -- "New Rejection?" --> IS_NEW_REJECTION["isNewRejection()<br/>'src/services/worker/RateLimitStore.ts'"]
    IS_NEW_REJECTION -- "Yes" --> TELEMETRY["Telemetry Event (e.g., usage_limit_hit)"]
    
    AGENT_REQ["AI Agent Request"] --> CHECK_QUOTA["shouldAbortForQuota()<br/>'src/services/worker/RateLimitStore.ts'"]
    CHECK_QUOTA -- "Abort = True" --> ABORT["Abort AI Operation"]
    CHECK_QUOTA -- "Abort = False" --> PROCEED["Proceed with AI Operation"]
```

**Sources:** [src/services/worker/RateLimitStore.ts:39-48](), [src/services/worker/RateLimitStore.ts:64-68](), [src/services/worker/RateLimitStore.ts:73-76](), [src/services/worker/RateLimitStore.ts:114-123](), [src/services/worker/RateLimitStore.ts:133-140](), [src/services/worker/RateLimitStore.ts:147-151](), [src/services/worker/RateLimitStore.ts:174-175](), [tests/worker/rate-limit-store.test.ts:96-117](), [tests/worker/rate-limit-store.test.ts:137-147]()

---

## Connection Pooling

The `DatabaseManager` ensures that a single SQLite database connection is used across various services within the worker, preventing overhead from opening and closing multiple connections.

### Single Database Connection
- **`openConfiguredSqliteDatabase(DB_PATH)`**: This utility function is responsible for opening the SQLite database with the necessary pragmas and returning a `bun:sqlite` `Database` instance [src/services/worker/DatabaseManager.ts:21-21]().
- **`DatabaseManager`**: This class holds a single `db` instance and provides access to `SessionStore`, `SessionSearch`, `ChromaSync`, and `CloudSync` instances, all sharing the same underlying database connection [src/services/worker/DatabaseManager.ts:13-19]().
- **Shared Connection**: The `logger.info('DB', 'Database initialized (shared connection)')` message confirms that a single connection is established and shared [src/services/worker/DatabaseManager.ts:54-54]().

### Benefits
- **Reduced Overhead**: Avoids the computational cost and latency associated with establishing new database connections for each operation.
- **Consistency**: Ensures all database operations within the worker operate on the same state of the database.
- **Simplified Resource Management**: Centralizes the opening and closing of the database connection, making it easier to manage resources during worker lifecycle events.

**Sources:** [src/services/worker/DatabaseManager.ts:13-19](), [src/services/worker/DatabaseManager.ts:21-21](), [src/services/worker/DatabaseManager.ts:54-54]()

---

# Page: Configuration Priority System

# Configuration Priority System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/configuration.mdx](docs/public/configuration.mdx)
- [docs/public/usage/export-import.mdx](docs/public/usage/export-import.mdx)
- [scripts/bug-report/cli.ts](scripts/bug-report/cli.ts)
- [scripts/bug-report/collector.ts](scripts/bug-report/collector.ts)
- [scripts/bug-report/index.ts](scripts/bug-report/index.ts)
- [scripts/check-pending-queue.ts](scripts/check-pending-queue.ts)
- [scripts/export-memories.ts](scripts/export-memories.ts)
- [scripts/import-memories.ts](scripts/import-memories.ts)
- [src/services/telemetry/error-scrub.ts](src/services/telemetry/error-scrub.ts)
- [src/services/worker/http/routes/SettingsRoutes.ts](src/services/worker/http/routes/SettingsRoutes.ts)
- [src/shared/EnvManager.ts](src/shared/EnvManager.ts)
- [src/shared/SettingsDefaultsManager.ts](src/shared/SettingsDefaultsManager.ts)
- [src/shared/oauth-token.ts](src/shared/oauth-token.ts)
- [src/shared/paths.ts](src/shared/paths.ts)
- [src/ui/viewer/components/ContextSettingsModal.tsx](src/ui/viewer/components/ContextSettingsModal.tsx)
- [src/ui/viewer/constants/settings.ts](src/ui/viewer/constants/settings.ts)
- [src/ui/viewer/hooks/useSettings.ts](src/ui/viewer/hooks/useSettings.ts)
- [src/ui/viewer/types.ts](src/ui/viewer/types.ts)
- [tests/env-isolation.test.ts](tests/env-isolation.test.ts)
- [tests/scripts/export-memories.test.ts](tests/scripts/export-memories.test.ts)
- [tests/shared/oauth-token.test.ts](tests/shared/oauth-token.test.ts)
- [tests/shared/settings-defaults-manager.test.ts](tests/shared/settings-defaults-manager.test.ts)
- [tests/shared/windows-credential-shim.test.ts](tests/shared/windows-credential-shim.test.ts)
- [tests/telemetry/error-scrub.test.ts](tests/telemetry/error-scrub.test.ts)
- [tests/worker/http/routes/settings-routes-claude-code-path.test.ts](tests/worker/http/routes/settings-routes-claude-code-path.test.ts)
- [tests/worker/http/routes/settings-routes-config-dir.test.ts](tests/worker/http/routes/settings-routes-config-dir.test.ts)

</details>



The configuration priority system in `claude-mem` ensures that settings are consistently applied across the Worker Service, CLI hooks, and the Web Viewer UI. It manages a hierarchy where explicit user overrides (via environment variables or a JSON configuration file) take precedence over built-in defaults, while isolating sensitive credentials.

---

## Configuration Hierarchy

`claude-mem` resolves configuration values using a multi-tier priority system. When a setting is requested, the system searches these layers in order, returning the first value found:

1.  **Environment Variables**: Values set in the shell (e.g., `export CLAUDE_MEM_LOG_LEVEL=DEBUG`).
2.  **Settings JSON**: Persistent user overrides stored in `~/.claude-mem/settings.json`.
3.  **System Defaults**: Hardcoded values defined in the `SettingsDefaultsManager.DEFAULTS` constant.

### Data Flow and Resolution

The following diagram illustrates how a configuration value is resolved at runtime by the `SettingsDefaultsManager`.

```mermaid
flowchart TD
    subgraph "Resolution Logic [SettingsDefaultsManager.ts]"
        A["get(key)"] --> B{"Check process.env[key]"}
        B -- "Found" --> C["Return Env Value"]
        B -- "Not Found" --> D{"Check settings.json"}
        D -- "Found" --> E["Return JSON Value"]
        D -- "Not Found" --> F["Return DEFAULTS[key]"]
    end

    subgraph "Storage Entities"
        H["settings.json File"] -.-> D
        I["SettingsDefaultsManager.DEFAULTS"] -.-> F
    end

    C --> J["Runtime Config Value"]
    E --> J
    F --> J
```

Sources: [src/shared/SettingsDefaultsManager.ts:1-430]()

---

## Credential Isolation and Env Management

Unlike general configuration, sensitive credentials (API keys and gateway tokens) are managed by the `EnvManager` and stored in a specialized `.env` file at `~/.claude-mem/.env` [src/shared/paths.ts:116-116]().

### The `BLOCKED_ENV_VARS` Sanitizer
To prevent host CLI environment "bleed-through" into AI agent subprocesses, `claude-mem` maintains a strict `BLOCKED_ENV_VARS` list [src/shared/EnvManager.ts:31-56](). This includes:
- `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN`: Prevent accidental leaks from project-local `.env` files [src/shared/EnvManager.ts:32-36]().
- `ANTHROPIC_BASE_URL`: Prevents stray shell variables from triggering incorrect OAuth-skip logic [src/shared/EnvManager.ts:37-40]().
- `CLAUDE_CODE_EFFORT_LEVEL`: Prevents passing unsupported parameters to Haiku/Sonnet models [src/shared/EnvManager.ts:54-56]().
- `CLAUDE_CODE_OAUTH_TOKEN`: Prevents stale parent tokens from leaking into isolated environments [src/shared/EnvManager.ts:42-44]().

### Isolated Environment Construction
When spawning an agent, the system uses `buildIsolatedEnv()` to construct a clean environment [src/shared/EnvManager.ts:173-176](). This function:
1. Copies the current `process.env`.
2. Strips all keys in `BLOCKED_ENV_VARS` [src/shared/EnvManager.ts:176-177]().
3. Re-injects only the five explicit keys allowed in `CREDENTIAL_KEYS` from the `~/.claude-mem/.env` file [src/shared/EnvManager.ts:73-79]().

```mermaid
flowchart LR
    subgraph "Shell Environment"
        SE["process.env"]
    end

    subgraph "EnvManager Logic [EnvManager.ts]"
        SANI["buildIsolatedEnv()"]
        LOAD["loadClaudeMemEnv()"]
        BLOCKED["BLOCKED_ENV_VARS Check"]
    end

    subgraph "Storage"
        DOTENV["~/.claude-mem/.env"]
    end

    SE --> BLOCKED
    BLOCKED --> SANI
    DOTENV --> LOAD
    SANI --> RESULT["Isolated Process Env"]
    LOAD --> RESULT
```

Sources: [src/shared/EnvManager.ts:21-79](), [src/shared/EnvManager.ts:173-180]()

---

## Core Components

### `SettingsDefaultsManager`
This class is the single source of truth for all non-credential configuration. It defines the `SettingsDefaults` interface and the `DEFAULTS` object containing every supported configuration key [src/shared/SettingsDefaultsManager.ts:22-137]().

Key responsibilities:
- **Default Definition**: Baseline values for token economics and display counts. It sets `CLAUDE_MEM_WORKER_PORT` based on the user's UID to avoid conflicts in multi-user environments [src/shared/SettingsDefaultsManager.ts:240-240]().
- **File I/O**: Handles reading from and writing to `~/.claude-mem/settings.json` via `loadFromFile` [src/shared/SettingsDefaultsManager.ts:142-145]().
- **Migration Support**: The class handles legacy key fallbacks, such as rewriting `LEGACY_TELEGRAM_TRIGGER_TYPES` to the current default to ensure new notification types are enabled for existing installs [src/shared/SettingsDefaultsManager.ts:8-20]().

### `EnvManager`
Specialized in handling the `CREDENTIAL_KEYS` whitelist: `ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `GEMINI_API_KEY`, and `OPENROUTER_API_KEY` [src/shared/EnvManager.ts:73-79](). It ensures these values are stored with restricted filesystem permissions (`0o600`) to prevent unauthorized access [src/shared/EnvManager.ts:148-151]().

Sources: [src/shared/SettingsDefaultsManager.ts:1-430](), [src/shared/EnvManager.ts:63-171]()

---

## Runtime Configuration Updates

The Web Viewer UI provides a settings modal (`ContextSettingsModal`) that allows users to modify configuration at runtime. These updates are synchronized back to the Worker Service via the `SettingsRoutes`.

### Configuration Update Sequence

The diagram below shows the bridge between the React UI components and the backend storage entities.

```mermaid
sequenceDiagram
    participant UI as "ContextSettingsModal.tsx"
    participant Form as "formState (React State)"
    participant SR as "SettingsRoutes.ts"
    participant Disk as "settings.json"

    UI->>Form: updateSetting(key, value)
    UI->>UI: handleSave()
    Note over UI, SR: POST /api/settings
    SR->>SR: validateSettings(req.body)
    SR->>Disk: writeJsonFileAtomic(settingsPath, settings)
    Disk-->>SR: Success
    SR->>SR: clearPortCache()
    SR-->>UI: 200 OK
```

Sources: [src/ui/viewer/components/ContextSettingsModal.tsx:129-154](), [src/services/worker/http/routes/SettingsRoutes.ts:161-200](), [src/services/worker/http/routes/SettingsRoutes.ts:13-13]()

### UI-Backend Synchronization
The UI maintains its own set of defaults in `DEFAULT_SETTINGS` to ensure a smooth experience before the first backend sync [src/ui/viewer/constants/settings.ts:1-27](). When settings are saved via `handleUpdateSettings` [src/services/worker/http/routes/SettingsRoutes.ts:140-140](), the worker clears its internal port cache via `clearPortCache()` to ensure subsequent requests use the updated values [src/services/worker/http/routes/SettingsRoutes.ts:13-13](). Note that `CLAUDE_CODE_PATH` is explicitly excluded from being written via the HTTP API as it's a file/environment-only setting [src/services/worker/http/routes/SettingsRoutes.ts:64-67](), [src/ui/viewer/hooks/useSettings.ts:30-31]().

---

## Implementation Details

### Provider Configuration
The system supports multiple AI providers, with specific settings for each:
- **Claude**: Uses `CLAUDE_MEM_MODEL` and `CLAUDE_MEM_CLAUDE_AUTH_METHOD` [src/shared/SettingsDefaultsManager.ts:23-30]().
- **Gemini**: Uses `CLAUDE_MEM_GEMINI_API_KEY`, `CLAUDE_MEM_GEMINI_MODEL`, and `CLAUDE_MEM_GEMINI_RATE_LIMITING_ENABLED` [src/shared/SettingsDefaultsManager.ts:30-32]().
- **OpenRouter**: Uses `CLAUDE_MEM_OPENROUTER_API_KEY`, `CLAUDE_MEM_OPENROUTER_MODEL`, and custom `CLAUDE_MEM_OPENROUTER_BASE_URL` for OpenAI-compatible endpoints [src/shared/SettingsDefaultsManager.ts:33-38]().

### Data Directory Resolution
The `CLAUDE_MEM_DATA_DIR` is resolved with high priority. If not found in environment variables, it checks `~/.claude-mem/settings.json` before defaulting to `~/.claude-mem` [src/shared/paths.ts:21-40]().

### OAuth Token Storage
OAuth tokens for Claude Desktop are not stored in `settings.json` or `.env`. Instead, they are read directly from the platform-native credential store (e.g., macOS Keychain) at worker spawn-time by `readClaudeOAuthToken` [src/shared/oauth-token.ts:1-10](). This avoids staleness issues as Claude Desktop refreshes these tokens in place. The effective `CLAUDE_CONFIG_DIR` for keychain lookup is resolved by `resolveEffectiveClaudeConfigDir`, which handles `~` expansion and trailing path separator stripping for user-typed paths [src/shared/oauth-token.ts:76-79]().

Sources: [src/shared/SettingsDefaultsManager.ts:22-137](), [src/shared/paths.ts:21-40](), [src/shared/oauth-token.ts:1-10](), [src/shared/oauth-token.ts:76-79]()

---

## Summary of Core Configuration Keys

| Key | Default | Description |
|---|---|---|
| `CLAUDE_MEM_PROVIDER` | `'claude'` | Active AI provider (`claude`, `gemini`, `openrouter`) |
| `CLAUDE_MEM_MODEL` | `'claude-haiku-4-5-20251001'` | Primary model used to compress observations (when using the Claude provider) |
| `CLAUDE_MEM_WORKER_PORT` | `37700 + (uid % 100)` | Port for the Worker Service API |
| `CLAUDE_MEM_CONTEXT_OBSERVATIONS` | `'50'` | Number of observations to inject into context |
| `CLAUDE_MEM_MODE` | `'code'` | Active mode profile (e.g., `code`, `law-study`) |

Sources: [src/shared/SettingsDefaultsManager.ts:23-137](), [src/ui/viewer/constants/settings.ts:1-27]()

---

# Page: Knowledge Agent, Corpus and Ragtime

# Knowledge Agent, Corpus and Ragtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npx-cli/commands/runtime.ts](src/npx-cli/commands/runtime.ts)
- [src/npx-cli/commands/uninstall.ts](src/npx-cli/commands/uninstall.ts)
- [src/npx-cli/index.ts](src/npx-cli/index.ts)
- [src/npx-cli/utils/paths.ts](src/npx-cli/utils/paths.ts)
- [src/services/telemetry/cli-telemetry.ts](src/services/telemetry/cli-telemetry.ts)
- [src/services/telemetry/common.ts](src/services/telemetry/common.ts)
- [src/services/telemetry/telemetry.ts](src/services/telemetry/telemetry.ts)
- [src/services/worker/http/BaseRouteHandler.ts](src/services/worker/http/BaseRouteHandler.ts)
- [src/services/worker/http/routes/CorpusRoutes.ts](src/services/worker/http/routes/CorpusRoutes.ts)
- [src/services/worker/knowledge/CorpusBuilder.ts](src/services/worker/knowledge/CorpusBuilder.ts)
- [src/services/worker/knowledge/CorpusStore.ts](src/services/worker/knowledge/CorpusStore.ts)
- [src/services/worker/knowledge/KnowledgeAgent.ts](src/services/worker/knowledge/KnowledgeAgent.ts)
- [tests/install-disable-auto-memory.test.ts](tests/install-disable-auto-memory.test.ts)
- [tests/worker/http/routes/corpus-routes-coercion.test.ts](tests/worker/http/routes/corpus-routes-coercion.test.ts)
- [tests/worker/knowledge/corpus-builder.test.ts](tests/worker/knowledge/corpus-builder.test.ts)
- [tests/worker/knowledge/corpus-store-name-validation.test.ts](tests/worker/knowledge/corpus-store-name-validation.test.ts)
- [tests/write-json-file-atomic.test.ts](tests/write-json-file-atomic.test.ts)

</details>



This page documents the knowledge agent and corpus builder subsystem within `claude-mem`, and introduces Ragtime, a batch processing tool that leverages `claude-mem` for corpus analysis. The knowledge agent and corpus builder provide mechanisms to organize, store, and query structured knowledge derived from observations, enabling advanced RAG (Retrieval Augmented Generation) capabilities. Ragtime is a practical application of this subsystem, designed for high-throughput document and email corpus analysis.

## Overview and Purpose

The Knowledge Agent and Corpus subsystem allows users to define and manage "corpora" – curated collections of observations filtered by various criteria. These corpora can then be "primed" into a Claude session, effectively creating a specialized knowledge base that the AI can query. Ragtime is a tool built on top of this subsystem, automating the process of feeding large datasets (typically `.md` files) into Claude sessions, leveraging `claude-mem`'s persistent memory to build a comprehensive knowledge graph.

Key characteristics of the Knowledge Agent and Corpus subsystem:
*   **Corpus Definition**: Users can define corpora based on filters like project, observation types, concepts, files, query strings, and date ranges [src/services/worker/http/routes/CorpusRoutes.ts:40-57]().
*   **Corpus Persistence**: Defined corpora are stored and can be listed, retrieved, and deleted [src/services/worker/knowledge/CorpusStore.ts:1-10]().
*   **AI Priming**: A corpus can be "primed" into a Claude session, generating a system prompt and injecting the corpus content for the AI to learn from [src/services/worker/knowledge/KnowledgeAgent.ts:26-82]().
*   **Querying**: Once primed, the AI can be queried against the corpus, with automatic session resumption and re-priming if the session expires [src/services/worker/knowledge/KnowledgeAgent.ts:84-117]().

Ragtime, as a batch processor, uses these capabilities to:
*   **Mode-Specific**: Optimized for `email-investigation` mode [src/npx-cli/index.ts:60-61]().
*   **Stateless Sessions**: Each file is processed in a brand new session to prevent transcript bloat.
*   **Memory-Driven**: Uses the `claude-mem` worker to store and retrieve observations asynchronously.
*   **Self-Iterating Loop**: Automatically handles cleanup and sequencing of batch files.

Sources: [src/services/worker/http/routes/CorpusRoutes.ts:40-57](), [src/services/worker/knowledge/CorpusStore.ts:1-10](), [src/services/worker/knowledge/KnowledgeAgent.ts:26-82](), [src/services/worker/knowledge/KnowledgeAgent.ts:84-117](), [src/npx-cli/index.ts:60-61]()

## System Architecture and Data Flow

The Knowledge Agent and Corpus subsystem integrates with the `claude-mem` Worker Service via dedicated HTTP routes. Ragtime, as an external tool, interacts with this API.

### Knowledge Agent and Corpus Subsystem Architecture

This diagram illustrates the core components of the Knowledge Agent and Corpus subsystem and their interactions.

```mermaid
graph TD
    subgraph "User/Client (e.g., Ragtime)"
        HTTPClient["HTTP Client (e.g., fetch)"]
    end

    subgraph "claude-mem Worker Service"
        CorpusRoutes["CorpusRoutes (HTTP API)"]
        CorpusBuilder["CorpusBuilder"]
        KnowledgeAgent["KnowledgeAgent"]
        CorpusStore["CorpusStore (SQLite/Filesystem)"]
        SearchOrchestrator["SearchOrchestrator"]
        SessionStore["SessionStore (SQLite)"]
        CorpusRenderer["CorpusRenderer"]
        ClaudeAgentSDK["@anthropic-ai/claude-agent-sdk"]
    end

    HTTPClient -- "POST /api/corpus" --> CorpusRoutes
    HTTPClient -- "POST /api/corpus/:name/query" --> CorpusRoutes
    HTTPClient -- "POST /api/corpus/:name/prime" --> CorpusRoutes

    CorpusRoutes -- "build()" --> CorpusBuilder
    CorpusRoutes -- "query()" --> KnowledgeAgent
    CorpusRoutes -- "prime()" --> KnowledgeAgent
    CorpusRoutes -- "read/write/delete()" --> CorpusStore

    CorpusBuilder -- "search()" --> SearchOrchestrator
    SearchOrchestrator -- "getObservationsByIds()" --> SessionStore
    CorpusBuilder -- "mapObservationToCorpus()" --> CorpusRenderer
    CorpusBuilder -- "generateSystemPrompt(), renderCorpus(), estimateTokens()" --> CorpusRenderer
    CorpusBuilder -- "write()" --> CorpusStore

    KnowledgeAgent -- "renderCorpus(), generateSystemPrompt()" --> CorpusRenderer
    KnowledgeAgent -- "query()" --> ClaudeAgentSDK
    KnowledgeAgent -- "write()" --> CorpusStore
    KnowledgeAgent -- "read()" --> CorpusStore

    CorpusStore -- "Corpus JSON Files" --> Filesystem[Filesystem]
    SessionStore -- "Observation Data" --> SQLite[SQLite DB]
```
Sources: [src/services/worker/http/routes/CorpusRoutes.ts:63-80](), [src/services/worker/knowledge/CorpusBuilder.ts:37-98](), [src/services/worker/knowledge/KnowledgeAgent.ts:26-82](), [src/services/worker/knowledge/CorpusStore.ts:1-10](), [src/services/worker/knowledge/CorpusRenderer.ts:1-10](), [src/services/worker/knowledge/KnowledgeAgent.ts:13-15]()

### Ragtime Batch Processing Workflow

Ragtime orchestrates interactions between the local file system, the Anthropic Claude Agent SDK, and the `claude-mem` Worker Service. It uses a cumulative analysis pattern where each file's output informs the next session's context.

1.  **Corpus Discovery**: The script scans a configured path for markdown files, sorting them numerically to maintain chronological or logical order.
2.  **Transcript Cleanup**: To manage disk space and performance, Ragtime prunes old Claude Code transcripts.
3.  **Session Iteration**: For each file, a `query` is dispatched via the `@anthropic-ai/claude-agent-sdk`.
4.  **Hook Execution**:
    *   **SessionStart**: Injected context provides the current state of the investigation.
    *   **PostToolUse**: Captures Claude's analysis as new observations.
5.  **Worker Synchronization**: Ragtime polls the `/api/processing-status` endpoint to ensure the `claude-mem` worker has finished indexing the previous file before starting the next one.

### Ragtime Integration Diagram

This diagram shows how the `npx claude-mem` CLI command for `transcript watch` (which Ragtime uses) bridges the "Natural Language Space" (Corpus) to the "Code Entity Space" (Worker/Database).

```mermaid
graph TD
    subgraph "Natural Language Space"
        CorpusFiles["Corpus (.md files)"]
        PromptText["Investigation Prompt"]
    end

    subgraph "Code Entity Space: Ragtime (External Tool)"
        RagtimeCLI["npx claude-mem transcript watch"]
        ClaudeAgentSDK_Query["@anthropic-ai/claude-agent-sdk: query()"]
    end

    subgraph "Code Entity Space: claude-mem Worker Service"
        TranscriptWatcher["Transcript Watcher"]
        SessionStartHook["SessionStart Hook"]
        PostToolUseHook["PostToolUse Hook"]
        SessionStore_DB["SessionStore (SQLite DB)"]
        ChromaDB_Vector["ChromaDB (Vector Store)"]
        ProcessingStatusAPI["GET /api/processing-status"]
    end

    CorpusFiles --> RagtimeCLI
    PromptText --> ClaudeAgentSDK_Query
    RagtimeCLI -- "Spawns" --> ClaudeAgentSDK_Query
    ClaudeAgentSDK_Query -- "Writes .jsonl transcripts" --> TranscriptWatcher
    TranscriptWatcher -- "Processes new transcripts" --> SessionStartHook
    SessionStartHook -- "Injects context" --> ClaudeAgentSDK_Query
    ClaudeAgentSDK_Query -- "Generates observations" --> PostToolUseHook
    PostToolUseHook -- "Stores observations" --> SessionStore_DB
    SessionStore_DB -- "Indexes for search" --> ChromaDB_Vector
    TranscriptWatcher -- "Polls" --> ProcessingStatusAPI
    ProcessingStatusAPI -- "queueDepth, isProcessing" --> TranscriptWatcher
```
Sources: [src/npx-cli/index.ts:56-56](), [src/npx-cli/commands/runtime.ts:206-217]()

## Implementation Details

### CorpusRoutes

The `CorpusRoutes` class [src/services/worker/http/routes/CorpusRoutes.ts:63-80]() exposes the HTTP API for managing corpora. It uses `zod` for request body validation and type coercion.

Key endpoints:
*   `POST /api/corpus`: Builds and stores a new corpus based on provided filters [src/services/worker/http/routes/CorpusRoutes.ts:73-73]().
*   `GET /api/corpus`: Lists all stored corpora [src/services/worker/http/routes/CorpusRoutes.ts:74-74]().
*   `GET /api/corpus/:name`: Retrieves metadata for a specific corpus [src/services/worker/http/routes/CorpusRoutes.ts:75-75]().
*   `DELETE /api/corpus/:name`: Deletes a corpus [src/services/worker/http/routes/CorpusRoutes.ts:76-76]().
*   `POST /api/corpus/:name/rebuild`: Rebuilds an existing corpus with its original filters [src/services/worker/http/routes/CorpusRoutes.ts:77-77]().
*   `POST /api/corpus/:name/prime`: Primes the corpus into a Claude session [src/services/worker/http/routes/CorpusRoutes.ts:78-78]().
*   `POST /api/corpus/:name/query`: Queries the primed corpus with a specific question [src/services/worker/http/routes/CorpusRoutes.ts:79-79]().
*   `POST /api/corpus/:name/reprime`: Reprimes the corpus, discarding the old session [src/services/worker/http/routes/CorpusRoutes.ts:80-80]().

#### Type Coercion and Validation
The `buildCorpusSchema` [src/services/worker/http/routes/CorpusRoutes.ts:39-57]() defines the expected structure for corpus creation requests. It includes `z.preprocess` [src/services/worker/http/routes/CorpusRoutes.ts:15-28]() for `stringArrayLike` and `positiveIntegerLike` to handle various input formats (e.g., comma-separated strings, JSON arrays, or native arrays) for fields like `types`, `concepts`, `files`, and `limit`. This ensures robust input handling and prevents invalid data from reaching the `CorpusBuilder`.

Sources: [src/services/worker/http/routes/CorpusRoutes.ts:63-80](), [src/services/worker/http/routes/CorpusRoutes.ts:39-57](), [src/services/worker/http/routes/CorpusRoutes.ts:15-28](), [tests/worker/http/routes/corpus-routes-coercion.test.ts:93-150]()

### CorpusBuilder

The `CorpusBuilder` class [src/services/worker/knowledge/CorpusBuilder.ts:26-144]() is responsible for constructing a corpus.
Its primary method, `build(name, description, filter)` [src/services/worker/knowledge/CorpusBuilder.ts:37-98](), performs the following steps:
1.  **Search**: It translates the `CorpusFilter` into arguments for the `SearchOrchestrator` to find relevant observations [src/services/worker/knowledge/CorpusBuilder.ts:40-48]().
2.  **Hydration**: It retrieves the full observation records from the `SessionStore` using the IDs returned by the search [src/services/worker/knowledge/CorpusBuilder.ts:58-67]().
3.  **Mapping**: It maps the raw observation data to `CorpusObservation` objects [src/services/worker/knowledge/CorpusBuilder.ts:101-115]().
4.  **Statistics**: It calculates statistics about the corpus, such as observation count, type breakdown, and date range [src/services/worker/knowledge/CorpusBuilder.ts:118-143]().
5.  **Rendering**: It uses `CorpusRenderer` to generate a system prompt and estimate token count for the corpus content [src/services/worker/knowledge/CorpusBuilder.ts:89-93]().
6.  **Persistence**: Finally, it stores the constructed `CorpusFile` using the `CorpusStore` [src/services/worker/knowledge/CorpusBuilder.ts:95-95]().

Sources: [src/services/worker/knowledge/CorpusBuilder.ts:26-144](), [src/services/worker/knowledge/CorpusBuilder.ts:37-98](), [src/services/worker/knowledge/CorpusBuilder.ts:40-48](), [src/services/worker/knowledge/CorpusBuilder.ts:58-67](), [src/services/worker/knowledge/CorpusBuilder.ts:101-115](), [src/services/worker/knowledge/CorpusBuilder.ts:118-143](), [src/services/worker/knowledge/CorpusBuilder.ts:89-93](), [src/services/worker/knowledge/CorpusBuilder.ts:95-95]()

### KnowledgeAgent

The `KnowledgeAgent` class [src/services/worker/knowledge/KnowledgeAgent.ts:17-181]() facilitates interaction with Claude using a primed corpus.

Key methods:
*   `prime(corpus)`: Takes a `CorpusFile`, renders its content into a system prompt, and initiates a Claude session with this prompt. It stores the resulting `session_id` back into the corpus for future queries [src/services/worker/knowledge/KnowledgeAgent.ts:26-82]().
*   `query(corpus, question)`: Sends a `question` to a previously primed Claude session. It handles session expiration by automatically re-priming the corpus if the session becomes invalid [src/services/worker/knowledge/KnowledgeAgent.ts:84-117]().
*   `reprime(corpus)`: Explicitly clears the existing session ID and re-primes the corpus [src/services/worker/knowledge/KnowledgeAgent.ts:120-122]().
*   `executeQuery(corpus, question)`: The internal method that actually calls the `@anthropic-ai/claude-agent-sdk` `query` function, either for priming or subsequent questions, using the `resume` option for existing sessions [src/services/worker/knowledge/KnowledgeAgent.ts:130-173]().

The agent uses `buildHardenedSdkOptions` [src/services/worker/knowledge/KnowledgeAgent.ts:46-51]() to configure the Claude SDK call, including setting the `source` and `project` for telemetry and using `resolveTierAlias` [src/services/worker/knowledge/KnowledgeAgent.ts:177-178]() to select the appropriate model.

Sources: [src/services/worker/knowledge/KnowledgeAgent.ts:17-181](), [src/services/worker/knowledge/KnowledgeAgent.ts:26-82](), [src/services/worker/knowledge/KnowledgeAgent.ts:84-117](), [src/services/worker/knowledge/KnowledgeAgent.ts:120-122](), [src/services/worker/knowledge/KnowledgeAgent.ts:130-173](), [src/services/worker/knowledge/KnowledgeAgent.ts:46-51](), [src/services/worker/knowledge/KnowledgeAgent.ts:177-178]()

### CorpusStore

The `CorpusStore` class [src/services/worker/knowledge/CorpusStore.ts:1-10]() manages the persistence of `CorpusFile` objects. It stores corpora as JSON files on the filesystem, indexed by their `name`. It provides methods for `write`, `read`, `list`, and `delete` operations. Corpus names are validated against `CORPUS_NAME_PATTERN` [src/services/worker/knowledge/CorpusStore.ts:6-6]() to ensure they are valid filesystem names.

Sources: [src/services/worker/knowledge/CorpusStore.ts:1-10](), [src/services/worker/knowledge/CorpusStore.ts:6-6]()

### CorpusRenderer

The `CorpusRenderer` class [src/services/worker/knowledge/CorpusRenderer.ts:1-10]() is responsible for converting a `CorpusFile` into a textual representation suitable for injection into Claude's context. It generates a `system_prompt` and renders the observations into a structured format. It also provides `estimateTokens` for token cost management.

Sources: [src/services/worker/knowledge/CorpusRenderer.ts:1-10]()

## Ragtime (Batch Processor)

Ragtime is a batch processing tool that leverages the Knowledge Agent and Corpus subsystem. While the provided code snippets do not include the `ragtime.ts` file directly, the `npx claude-mem transcript watch` command [src/npx-cli/index.ts:56-56]() and the `runTranscriptWatchCommand` [src/npx-cli/commands/runtime.ts:206-217]() indicate its role in processing transcripts.

### Configuration and Environment
Ragtime uses a central `CONFIG` object that can be overridden by environment variables to point to specific datasets or plugin installations.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `RAGTIME_CORPUS_PATH` | Path to the directory containing `.md` files | `./datasets/epstein-mode` |
| `CLAUDE_MEM_MODE` | Sets the memory extraction persona | `email-investigation` |
| `RAGTIME_PROJECT_NAME` | Groups observations in the database | `ragtime-investigation` |
| `CLAUDE_MEM_WORKER_PORT`| Port for status polling | `37777` |
| `RAGTIME_SESSION_DELAY` | Delay between sessions (ms) | `2000` |

Sources: [src/npx-cli/index.ts:60-61]() (for `email-investigation` mode context)

### Key Functions (as inferred from `npx claude-mem` CLI)

#### `npx claude-mem transcript watch`
This command [src/npx-cli/index.ts:56-56]() starts a process that watches for new Claude Code transcripts and processes them. This is the mechanism Ragtime would use to feed files to Claude and have `claude-mem` capture the resulting observations. The `spawnBunWorkerCommand` [src/npx-cli/commands/runtime.72-84]() or `spawnPlugin` [src/npx-cli/commands/runtime.55-70]() functions are used to execute the underlying worker script.

Sources: [src/npx-cli/index.ts:56-56](), [src/npx-cli/commands/runtime.ts:72-84](), [src/npx-cli/commands/runtime.ts:55-70]()

### Email Investigation Mode

When `CLAUDE_MEM_MODE` is set to `email-investigation`, the underlying `claude-mem` extraction logic shifts focus from code symbols to forensic entities. This mode is particularly relevant for Ragtime's use case in analyzing email corpora.

### Extraction Focus
*   **Entities**: Senders, recipients, mentioned individuals, organizations.
*   **Relationships**: Organizational hierarchies, social connections, financial ties.
*   **Timeline Events**: Date/time of communications, sequence of events.
*   **Anomalies**: Inconsistent dates, deleted references, or coded language.

Sources: [src/npx-cli/index.ts:60-61]()

## Usage and Execution

To use the Knowledge Agent and Corpus features, you would interact with the `claude-mem` worker's HTTP API, for example, using `curl` or a custom script.

Example of building a corpus:
```bash
curl -X POST http://localhost:37777/api/corpus \
     -H "Content-Type: application/json" \
     -d '{
           "name": "my-bugfix-corpus",
           "description": "All bugfix observations from my project",
           "project": "my-project",
           "types": ["bugfix"],
           "limit": 100
         }'
```

Example of priming and querying a corpus:
```bash
# Prime the corpus
curl -X POST http://localhost:37777/api/corpus/my-bugfix-corpus/prime

# Query the primed corpus
curl -X POST http://localhost:37777/api/corpus/my-bugfix-corpus/query \
     -H "Content-Type: application/json" \
     -d '{
           "question": "What were the most common root causes for bugs in this corpus?"
         }'
```

For batch processing with Ragtime, you would typically use the `npx claude-mem transcript watch` command, ensuring the `claude-mem` worker is running in the background.

```bash
# Start the claude-mem worker (if not already running)
npx claude-mem start

# Then, run the transcript watcher (Ragtime equivalent)
npx claude-mem transcript watch
```

Sources: [src/npx-cli/index.ts:39-40](), [src/npx-cli/index.ts:56-56]()

---

# Page: Skills and CCS Align

# Skills and CCS Align

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plans/2026-09-09-ccs-align.md](plans/2026-09-09-ccs-align.md)
- [plugin/skills/ccs-align/SKILL.md](plugin/skills/ccs-align/SKILL.md)
- [plugin/skills/version-bump/SKILL.md](plugin/skills/version-bump/SKILL.md)
- [src/services/integrations/CcsAlignMiddleCache.ts](src/services/integrations/CcsAlignMiddleCache.ts)

</details>



This page documents the various "skills" available within the `claude-mem` ecosystem, which are essentially specialized plugins designed to automate complex workflows. It also provides a deep dive into the "CCS Align" subsystem, explaining its purpose, implementation, and how it contributes to prompt alignment and context management.

## Plugin Skills

`claude-mem` leverages a plugin architecture to extend its capabilities. These plugins, often referred to as "skills," encapsulate specific functionalities or workflows. They are typically defined by a `SKILL.md` file that describes their purpose, usage, and implementation details.

### `mem-search`

The `mem-search` skill provides advanced search capabilities within the `claude-mem` memory store. It allows users to query observations, sessions, and other memory artifacts using various criteria, leveraging both structured (SQLite) and vector (ChromaDB) search strategies. This skill is crucial for retrieving relevant historical context for AI agents.

Sources:
- No direct file provided for `mem-search` skill.

### `smart-explore`

The `smart-explore` skill is designed to intelligently navigate and extract information from codebases. It likely integrates with `tree-sitter` for code parsing and understanding, enabling AI agents to explore file structures, function definitions, and other code entities to gather context.

Sources:
- No direct file provided for `smart-explore` skill.

### `standup`

The `standup` skill automates the process of generating daily standup reports based on an AI agent's recent activities and observations. It would typically query the `claude-mem` store for observations related to tasks, decisions, and progress, then synthesize this information into a structured report.

Sources:
- No direct file provided for `standup` skill.

### `mode-creator`

The `mode-creator` skill facilitates the definition and management of different "modes" for AI agents. Modes allow agents to adapt their behavior and context injection strategies based on the task at hand (e.g., "code review mode," "legal research mode"). This skill would likely involve defining mode configurations, associated prompts, and context filtering rules.

Sources:
- No direct file provided for `mode-creator` skill.

### `version-bump`

The `version-bump` skill automates the semantic versioning and release workflow for Claude Code plugins. It ensures consistency across various manifest files, handles Git tagging, GitHub releases, and changelog generation. This skill is critical for maintaining a structured and reliable release process.

The workflow involves:
1.  **Analysis**: Determining the type of version increment (PATCH, MINOR, MAJOR) based on changes [plugin/skills/version-bump/SKILL.md:11-11]().
2.  **Environment Identification**: Identifying the repository owner and name from `git remote -v` [plugin/skills/version-bump/SKILL.md:12-12]().
3.  **Path Management**: Updating the version string in multiple manifest files, including `package.json`, `plugin/package.json`, `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, `plugin/.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `plugin/.codex-plugin/plugin.json`, and `openclaw/openclaw.plugin.json` [plugin/skills/version-bump/SKILL.md:15-25]().
4.  **Verification**: Confirming all manifest files reflect the new version and no old versions remain [plugin/skills/version-bump/SKILL.md:31-31]().
5.  **Build and Sync**: Running `npm run build-and-sync` to regenerate artifacts and sync the local marketplace [plugin/skills/version-bump/SKILL.md:32-32]().
6.  **Commit and Tag**: Committing the changes and creating a Git tag for the new version [plugin/skills/version-bump/SKILL.md:34-35]().
7.  **GitHub Release**: Creating a GitHub release with release notes [plugin/skills/version-bump/SKILL.md:36-36]().
8.  **Changelog Generation**: Regenerating `CHANGELOG.md` using `npm run changelog:generate` [plugin/skills/version-bump/SKILL.md:37-40]().
9.  **NPM Publish Handoff**: The final step involves a human maintainer publishing to npm, as the agent is explicitly forbidden from running `npm publish` [plugin/skills/version-bump/SKILL.md:49-56]().

Sources:
- [plugin/skills/version-bump/SKILL.md:1-91]()

## CCS Align

CCS Align is a critical subsystem designed for prompt alignment and context management within `claude-mem`. It acts as a "standing seat" that periodically pulls relevant observations from the `claude-mem` worker and lands them in a seat-owned middle cache. The primary goal is to bridge the gap between raw observations and a compiled context sheet, without introducing a full-fledged context compiler.

### Purpose and Goals

The core purpose of CCS Align is to create a "standing CCS Align seat [that] can talk to the local Claude-Mem worker, pull observations through the existing search → timeline → get_observations ladder, and land them in a seat-owned middle cache using grab → append → replace (or append-only if the original cache is not writable) — without shipping a context compiler, without deleting history, and without writing Grok `profile.md`" [plans/2026-09-09-ccs-align.md:16-19]().

It addresses the problem that while `claude-mem` has a trustworthy episodic feed, it lacks a runtime for a Cascading Context Sheet (CCS) where observations can be dynamically managed and aligned with house, project, and seat rules [plans/2026-09-09-ccs-align.md:25-27]().

### Binding Constraints

CCS Align operates under strict constraints to ensure it remains a focused, interim solution:
*   **Seat, not bird's-eye**: It's a worker watch pattern, not a system-wide orchestrator [plans/2026-09-09-ccs-align.md:32-32]().
*   **Copy from existing APIs**: It reuses existing `search`, `timeline`, and `get_observations` APIs, avoiding new context compilation logic [plans/2026-09-09-ccs-align.md:33-33]().
*   **History is append-only**: Exclude marks filter compiled awareness but do not delete observations from the database [plans/2026-09-09-ccs-align.md:34-34]().
*   **No second-writing LFG/Orifice logs**: It writes to its own seat-owned middle cache, not to other agent logs [plans/2026-09-09-ccs-align.md:35-35]().
*   **Never write `profile.md`, user-memory, or project memory**: Strict adherence to safe awareness log paths [plans/2026-09-09-ccs-align.md:36-36]().
*   **No top-of-prompt clock**: Timestamps belong on facts, not as a header [plans/2026-09-09-ccs-align.md:37-37]().
*   **Address Alex**: User-facing strings address the human as "Alex" [plans/2026-09-09-ccs-align.md:38-38]().
*   **Do not edit `CHANGELOG.md`**: It is generated automatically [plans/2026-09-09-ccs-align.md:39-39]().
*   **No new runtime dependency**: It reuses existing `fs`, MCP/HTTP, and settings loader [plans/2026-09-09-ccs-align.md:40-40]().

Sources:
- [plans/2026-09-09-ccs-align.md:16-41]()

### Implementation Phases

CCS Align has been developed in several phases:
*   **Phase 0 — Breathing slice**: Implemented in [#3934](https://github.com/thedotmack/claude-mem/pull/3934), this phase focuses on the core loop: health check → `search` → `timeline` → `get_observations` → append records to `~/.claude-mem/ccs-align/<viewerId>/middle.jsonl` [plugin/skills/ccs-align/SKILL.md:14-14](). This involves atomic, deduped appending.
*   **Phase 1 — Exclude marks**: Implemented in [#3935](https://github.com/thedotmack/claude-mem/pull/3935), this phase introduces the ability to mark observations (and linked tool-use IDs) as excluded from the compiled middle cache. Excluded observations are filtered out during the grab→append→replace pipeline but are not deleted from the authoritative diary/SQLite store [plugin/skills/ccs-align/SKILL.md:15-15]().
*   **Phase 2 — Rules alignment**: Implemented in [#3936](https://github.com/thedotmack/claude-mem/pull/3936), this phase walks house → project → seat layers to detect conflicts (e.g., `SHADOW_HOUSE`, `DENY_ALLOW`, `DRIFT`, `CLOCK_HEADER`) and emits an append-only `rules-report.md`. It can optionally apply `SHADOW_HOUSE` leaf patches if `CLAUDE_MEM_CCS_ALIGN_PATCH_SHADOWS=true` [plugin/skills/ccs-align/SKILL.md:16-16](). This runs every 6th hour.
*   **Phase 3 — Verify / sign-off**: This final phase involves re-running regression tests and anti-pattern greps to prove the boundary and ensure the skill adheres to its defined scope. It adds no new runtime behavior [plugin/skills/ccs-align/SKILL.md:17-17]().

Sources:
- [plugin/skills/ccs-align/SKILL.md:14-17]()

### Core Components and Data Flow

The `CcsAlignMiddleCache` service (`src/services/integrations/CcsAlignMiddleCache.ts`) is central to CCS Align. It manages the middle cache, which is a seat-owned file (`middle.jsonl`) containing a subset of observations.

#### Data Structures

*   `CcsAlignObservationInput`: Defines the structure of an observation as it's prepared for the middle cache, including `id`, `type`, `title`, `subtitle`, `facts`, `created_at`, `project`, `agent_id`, and `source` [src/services/integrations/CcsAlignMiddleCache.ts:43-53]().
*   `CcsAlignMiddleRecord`: Represents a single line in `middle.jsonl`, containing version, observation ID, type, title, creation timestamp, project, agent ID, source, and a formatted `line` string [src/services/integrations/CcsAlignMiddleCache.ts:56-66]().
*   `CcsAlignCursor`: Stores metadata about the last run, including `lastRunAt`, `lastObservationId`, `healthPath`, and `workerPort`. This prevents re-pulling the entire diary on every run [src/services/integrations/CcsAlignMiddleCache.ts:69-74]().
*   `ExcludeMark`: Defines an exclusion mark, specifying the `observationId`, `toolUseIds`, `reason`, `markedAt`, and `markedBy` [src/services/integrations/CcsAlignMiddleCache.ts:80-85]().
*   `ExcludeMarksFile`: The structure of the file storing exclusion marks, including a version and an array of `ExcludeMark` objects [src/services/integrations/CcsAlignMiddleCache.ts:88-91]().
*   `CcsAlignConfig`: Configuration for CCS Align, including `enabled`, `viewerIds`, `triggerTypes`, `triggerConcepts`, and `dataRoot` [src/services/integrations/CcsAlignMiddleCache.ts:93-99]().

#### Configuration

Configuration for CCS Align is loaded via `loadCcsAlignConfig()` [src/services/integrations/CcsAlignMiddleCache.ts:109-124](), which reads from `~/.claude-mem/settings.json` and environment variables. Key settings include:
*   `CLAUDE_MEM_CCS_ALIGN_ENABLED`: Master switch for the seat [plugin/skills/ccs-align/SKILL.md:52-52]().
*   `CLAUDE_MEM_CCS_ALIGN_VIEWER_IDS`: Comma-separated viewer IDs for which the seat maintains a cache [plugin/skills/ccs-align/SKILL.md:53-53]().
*   `CLAUDE_MEM_CCS_ALIGN_TRIGGER_TYPES`: Needle observation types to pull (e.g., `decision`, `bugfix`, `security_alert`, `sensitive`) [plugin/skills/ccs-align/SKILL.md:54-54]().
*   `CLAUDE_MEM_CCS_ALIGN_PATCH_SHADOWS`: A boolean flag (default `false`) that, when `true`, allows the rules walker to remove `SHADOW_HOUSE` duplicate lines from leaf files [plugin/skills/ccs-align/SKILL.md:55-55]().

#### Key Functions and Logic

*   `observationMatchesCcsAlignNeedle()`: Determines if an observation matches the configured trigger types or concepts. It's a "fail closed" mechanism, meaning an empty filter set never matches [src/services/integrations/CcsAlignMiddleCache.ts:130-141]().
*   `formatCcsAlignLine()`: Formats an observation into a single line for `middle.jsonl`, similar to `formatAwarenessLine` in other parts of the system, but with the `[ccs-align]` tag [src/services/integrations/CcsAlignMiddleCache.ts:152-163](). The line is truncated to `MAX_LINE_CHARS` (500 characters) [src/services/integrations/CcsAlignMiddleCache.ts:28-28]().
*   `ccsAlignLineBody()`: Extracts the body of a `ccs-align` line, used for deduplication. It removes the date prefix [src/services/integrations/CcsAlignMiddleCache.ts:169-173]().
*   `ccsAlignViewerDir()`, `ccsAlignMiddleCachePath()`, `ccsAlignCursorPath()`, `ccsAlignExcludeMarksPath()`: Utility functions to construct file paths for the viewer-specific data, middle cache, cursor, and exclude marks files [src/services/integrations/CcsAlignMiddleCache.ts:175-187]().

#### Data Flow

The CCS Align process follows a "Worker Watch" pattern, running hourly:

```mermaid
graph TD
    A[Hourly Trigger] --> B{Is CCS Align Enabled?};
    B -- Yes --> C[Resolve Worker Port];
    C --> D[Health Check Local claude-mem Worker];
    D -- Healthy --> E[Load CCS Align Config];
    E --> F[Retrieve lastRunAt and lastObservationId from Cursor];
    F --> G[Call /api/search and /api/timeline];
    G --> H[Filter Observations by Trigger Types/Concepts];
    H --> I[Call /api/observations/batch for full observation data];
    I --> J[Load Existing middle.jsonl];
    J --> K[Load Exclude Marks from exclude-marks.json];
    K --> L[Filter out Excluded Observations];
    L --> M[Format New Observations for middle.jsonl];
    M --> N[Append and Deduplicate New Records];
    N --> O[Atomically Write New middle.jsonl];
    O --> P[Update Cursor with new lastRunAt and lastObservationId];
    P --> Q{Is it the 6th hour?};
    Q -- Yes --> R[Run Phase 2 Rules Alignment];
    R --> S[Generate rules-report.md];
    S --> T[Report Status to Prioritizer];
    D -- Unhealthy --> U[Record Operational MISS];
    B -- No --> V[Do Nothing];

    subgraph "CCS Align Seat"
        C; D; E; F; G; H; I; J; K; L; M; N; O; P; Q; R; S; T; U; V;
    end

    subgraph "claude-mem Worker"
        G -- "GET /api/search" --> W[Search Service];
        G -- "GET /api/timeline" --> X[Timeline Service];
        I -- "POST /api/observations/batch" --> Y[Observation Service];
    end

    subgraph "File System"
        P -- "Write cursor.json" --> Z1[~/.claude-mem/ccs-align/<viewerId>/cursor.json];
        O -- "Write middle.jsonl" --> Z2[~/.claude-mem/ccs-align/<viewerId>/middle.jsonl];
        K -- "Read exclude-marks.json" --> Z3[~/.claude-mem/ccs-align/<viewerId>/exclude-marks.json];
        S -- "Write rules-report.md" --> Z4[~/.claude-mem/ccs-align/<viewerId>/rules-report.md];
    end
```
**Diagram 1: CCS Align Hourly Cycle Data Flow**

Sources:
- [plugin/skills/ccs-align/SKILL.md:60-66]()
- [src/services/integrations/CcsAlignMiddleCache.ts:1-519]()

### Exclude Marks

Exclude marks are a key feature of Phase 1. They allow specific observations to be filtered out of the compiled middle cache without deleting them from the underlying `claude-mem` diary (SQLite). This ensures that history is append-only and observations can be restored by simply unmarking them and rebuilding the cache.

*   **Mechanism**: When an observation is marked for exclusion, its `id` and associated `toolUseIds` are recorded in `exclude-marks.json` [src/services/integrations/CcsAlignMiddleCache.ts:18-22](). During the `grab → append → replace` pipeline, any observation matching an `ExcludeMark` is simply dropped from the `middle.jsonl` output [src/services/integrations/CcsAlignMiddleCache.ts:18-22]().
*   **Forbidden Action**: `DELETE /api/observation/:id` is explicitly forbidden [src/services/integrations/CcsAlignMiddleCache.ts:22-22]().

Sources:
- [plugin/skills/ccs-align/SKILL.md:15-15]()
- [src/services/integrations/CcsAlignMiddleCache.ts:18-22]()

### Rules Alignment (Phase 2)

Phase 2 introduces rules alignment, which involves walking through different layers of context (house, project, seat) to detect conflicts and report them. This is a "checklist" approach, not a full `.cas` compiler.

*   **Conflict Detection**: It identifies patterns like `SHADOW_HOUSE` (leaf copies silently shadowing cascade), `DENY_ALLOW`, `DRIFT`, and `CLOCK_HEADER` [plugin/skills/ccs-align/SKILL.md:16-16]().
*   **Reporting**: Conflicts are recorded in an append-only `rules-report.md` [plugin/skills/ccs-align/SKILL.md:16-16]().
*   **Patching**: Optionally, if `CLAUDE_MEM_CCS_ALIGN_PATCH_SHADOWS=true`, the rules walker can apply patches to remove `SHADOW_HOUSE` duplicate lines from leaf files [plugin/skills/ccs-align/SKILL.md:55-55]().

Sources:
- [plugin/skills/ccs-align/SKILL.md:16-16]()
- [plugin/skills/ccs-align/SKILL.md:55-55]()

### What CCS Align is NOT

It's crucial to understand the deliberate limitations of CCS Align:
*   **No context compiler**: It does not parse `.cas` files, implement `compileAwareness()`, or provide a JIT compile or computed-styles UI [plugin/skills/ccs-align/SKILL.md:24-24]().
*   **No brainbeat product**: It pulls on an hourly cadence, not a per-turn drip or a "regenerate awareness once per finished unit of work" system [plugin/skills/ccs-align/SKILL.3md:25-25]().
*   **No attention trough / curse-salience**: It explicitly avoids salience decay or trough scoring [plugin/skills/ccs-align/SKILL.md:26-26]().
*   **No Focus / mouth enforcement**: It may list conflicts but does not enforce standing rules or egress filtering [plugin/skills/ccs-align/SKILL.md:27-27]().
*   **No second writer on LFG/Orifice `[awareness]` logs**: It only writes to its seat-owned middle cache [plugin/skills/ccs-align/SKILL.md:28-28]().
*   **No history rewrite**: Exclude marks filter the compiled cache; the diary/SQLite remain authoritative [plugin/skills/ccs-align/SKILL.md:29-29]().

Sources:
- [plugin/skills/ccs-align/SKILL.md:21-30]()

### Natural Language Space to Code Entity Space

The following diagram illustrates how natural language concepts related to CCS Align map to specific code entities and files within the `claude-mem` codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CCS_ALIGN["CCS Align (Subsystem)"]
        NL_MIDDLE_CACHE["Middle Cache (File)"]
        NL_EXCLUDE_MARKS["Exclude Marks (Feature)"]
        NL_RULES_ALIGNMENT["Rules Alignment (Feature)"]
        NL_OBSERVATION_FILTER["Observation Filtering"]
        NL_CONFIG["Configuration"]
        NL_WORKER_INTERACTION["Worker Interaction"]
        NL_VERSION_BUMP["Version Bump (Skill)"]
    end

    subgraph "Code Entity Space"
        CE_CCS_ALIGN_SKILL["plugin/skills/ccs-align/SKILL.md"]
        CE_CCS_ALIGN_SERVICE["src/services/integrations/CcsAlignMiddleCache.ts"]
        CE_MIDDLE_JSONL["middle.jsonl"]
        CE_EXCLUDE_MARKS_JSON["exclude-marks.json"]
        CE_RULES_REPORT_MD["rules-report.md"]
        CE_OBS_MATCH_NEEDLE["observationMatchesCcsAlignNeedle()"]
        CE_LOAD_CONFIG["loadCcsAlignConfig()"]
        CE_SETTINGS_DEFAULTS["src/shared/SettingsDefaultsManager.ts"]
        CE_API_SEARCH["/api/search (HTTP Endpoint)"]
        CE_API_TIMELINE["/api/timeline (HTTP Endpoint)"]
        CE_API_OBS_BATCH["/api/observations/batch (HTTP Endpoint)"]
        CE_VERSION_BUMP_SKILL["plugin/skills/version-bump/SKILL.md"]
    end

    NL_CCS_ALIGN --> CE_CCS_ALIGN_SKILL
    NL_CCS_ALIGN --> CE_CCS_ALIGN_SERVICE

    NL_MIDDLE_CACHE --> CE_MIDDLE_JSONL
    CE_CCS_ALIGN_SERVICE -- Manages --> CE_MIDDLE_JSONL

    NL_EXCLUDE_MARKS --> CE_EXCLUDE_MARKS_JSON
    CE_CCS_ALIGN_SERVICE -- Manages --> CE_EXCLUDE_MARKS_JSON

    NL_RULES_ALIGNMENT --> CE_RULES_REPORT_MD
    CE_CCS_ALIGN_SKILL -- Describes --> CE_RULES_REPORT_MD

    NL_OBSERVATION_FILTER --> CE_OBS_MATCH_NEEDLE
    CE_CCS_ALIGN_SERVICE -- Implements --> CE_OBS_MATCH_NEEDLE

    NL_CONFIG --> CE_LOAD_CONFIG
    CE_LOAD_CONFIG -- Reads from --> CE_SETTINGS_DEFAULTS

    NL_WORKER_INTERACTION --> CE_API_SEARCH
    NL_WORKER_INTERACTION --> CE_API_TIMELINE
    NL_WORKER_INTERACTION --> CE_API_OBS_BATCH
    CE_CCS_ALIGN_SKILL -- Describes interaction with --> CE_API_SEARCH
    CE_CCS_ALIGN_SKILL -- Describes interaction with --> CE_API_TIMELINE
    CE_CCS_ALIGN_SKILL -- Describes interaction with --> CE_API_OBS_BATCH

    NL_VERSION_BUMP --> CE_VERSION_BUMP_SKILL
```
**Diagram 2: CCS Align and Version Bump - Natural Language to Code Entity Mapping**

Sources:
- [plugin/skills/ccs-align/SKILL.md:1-437]()
- [src/services/integrations/CcsAlignMiddleCache.ts:1-519]()
- [plugin/skills/version-bump/SKILL.md:1-91]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/public/architecture-evolution.mdx](docs/public/architecture-evolution.mdx)
- [docs/public/architecture/database.mdx](docs/public/architecture/database.mdx)
- [docs/public/architecture/search-architecture.mdx](docs/public/architecture/search-architecture.mdx)
- [docs/public/context-engineering.mdx](docs/public/context-engineering.mdx)
- [docs/public/development.mdx](docs/public/development.mdx)
- [docs/public/troubleshooting.mdx](docs/public/troubleshooting.mdx)
- [docs/public/usage/private-tags.mdx](docs/public/usage/private-tags.mdx)
- [docs/public/usage/search-tools.mdx](docs/public/usage/search-tools.mdx)
- [scripts/sync-marketplace.cjs](scripts/sync-marketplace.cjs)
- [tests/infrastructure/version-consistency.test.ts](tests/infrastructure/version-consistency.test.ts)

</details>



Technical reference for developers contributing to `claude-mem`. This guide covers the build pipeline, dependency management, testing infrastructure, platform-specific implementations, and release procedures.

**Prerequisites:**
- **Node.js** ≥20.12.0 (Required for `util.parseEnv` support) [[package.json:53]]()
- **Bun** ≥1.0.0 (Required for high-performance worker execution and built-in SQLite support) [[package.json:54]]()
- **uv** (Python package manager, used for managing the ChromaDB vector database environment)
- **Git** (For version control and release tagging)

---

## Build System

The `claude-mem` build process compiles TypeScript source into standalone executable bundles using `esbuild`. The system produces primary artifacts for the worker service, the MCP server, and the context generator, while also preparing the React-based web viewer.

### Build Pipeline Overview

**Title:** esbuild Compilation Pipeline

```mermaid
graph TB
    subgraph "SourceFiles [src/]"
        WorkerSrc["src/services/worker-service.ts<br/>Express API<br/>port 37777"]
        MCPSrc["src/servers/mcp-server.ts<br/>MCP Tools<br/>tree-sitter"]
        ServerBetaSrc["src/servers/server.ts<br/>Multi-tenant Runtime"]
        HooksSrc["src/hooks/*.ts<br/>Lifecycle Hooks"]
        ViewerSrc["src/ui/viewer/index.tsx<br/>React UI"]
    end
    
    subgraph "BuildScripts [scripts/]"
        BuildHooks["scripts/build-hooks.js<br/>esbuild orchestrator"]
        SyncManifests["scripts/sync-marketplace.cjs<br/>Manifest Sync"]
    end
    
    subgraph "OutputArtifacts [plugin/]"
        WorkerCJS["plugin/scripts/worker-service.cjs<br/>#!/usr/bin/env bun"]
        MCPCJS["plugin/scripts/mcp-server.cjs<br/>MCP transport"]
        HookJS["plugin/scripts/*-hook.js<br/>ESM format"]
        ViewerHTML["plugin/ui/viewer.html<br/>Self-contained bundle"]
        PluginPkg["plugin/package.json<br/>Runtime grammars"]
    end
    
    BuildHooks --> WorkerSrc
    BuildHooks --> MCPSrc
    BuildHooks --> ServerBetaSrc
    BuildHooks --> HooksSrc
    BuildHooks --> ViewerSrc
    SyncManifests --> PluginPkg
    
    WorkerSrc --> WorkerCJS
    MCPSrc --> MCPCJS
    HooksSrc --> HookJS
    ViewerSrc --> ViewerHTML
```

**Sources:** [scripts/build-hooks.js:1-181](), [package.json:58-63](), [plugin/package.json:1-45](), [docs/public/development.mdx:30-45]()

### Artifact Configuration

The build system targets specific runtimes to optimize for performance and compatibility:

| Artifact | Entry Point | Format | Runtime | Key Dependencies |
|----------|-------------|--------|---------|------------------|
| `worker-service.cjs` | `src/services/worker-service.ts` | cjs | Bun | `express`, `zod`, `sqlite` [[package.json:129-141]]() |
| `mcp-server.cjs` | `src/servers/mcp-server.ts` | cjs | Node/Bun | `@modelcontextprotocol/sdk` [[package.json:130]]() |
| `plugin/package.json` | N/A | ESM | N/A | `tree-sitter-*` grammars [[plugin/package.json:9-33]]() |
| `viewer.html` | `src/ui/viewer/index.tsx` | HTML | Browser | `react`, `esbuild` [[docs/public/architecture-evolution.mdx:118-124]]() |
| `*-hook.js` | `src/hooks/*.ts` | ESM | Node/Bun | Minimal dependencies [[docs/public/development.mdx:41]]() |

For details, see [Build System](#7.1).

---

## Dependencies and Stack

### Runtime Requirements

`claude-mem` utilizes a multi-runtime stack to balance execution speed with specialized AI capabilities.

- **Bun:** The primary runtime for the `Worker Service` and test runner [[package.json:54]](), [[package.json:97]]().
- **uv:** A fast Python package manager used to provision the environment for vector embeddings.
- **SQLite:** Handles structured storage for sessions and observations.
- **ChromaDB:** Powers semantic search via vector embeddings.
- **Tree-sitter:** Used within the MCP server to provide code intelligence and AST-based exploration across 20+ languages [[plugin/package.json:9-33]]().
- **Server Beta Stack**: For multi-tenant deployments, uses `Postgres`, `BullMQ`, and `ioredis` [[package.json:132-136]]().

### Dependency Management

The project maintains two `package.json` files:
1. **Root `package.json`**: Contains development tools, build scripts, and SDKs [[package.json:1-112]]().
2. **`plugin/package.json`**: Specifically tracks runtime dependencies needed by the hooks, primarily tree-sitter grammars for code analysis [[plugin/package.json:1-46]]().

For details, see [Dependencies and Stack](#7.2).

---

## Testing Strategy

The test suite leverages Bun's built-in test runner to validate the system across multiple layers.

- **SQLite Tests**: Validate schema migrations and data persistence [[package.json:98]]().
- **Agent Tests**: Test AI provider logic and observation extraction [[package.json:99]]().
- **Search Tests**: Verify vector and keyword search accuracy [[package.json:100]]().
- **Context Tests**: Ensure `MEMORY.md` generation respects token budgets [[package.json:101]]().
- **Infrastructure & Server Tests**: Verify process management and HTTP API endpoints [[package.json:102-103]]().
- **Server Smoke Test**: An in-process test (`server-runtime-smoke.test.ts`) that boots the server HTTP surface without Docker to verify API key auth and mode loading [[tests/server/server-runtime-smoke.test.ts:3-15]]().
- **Version Consistency Tests**: Ensure that all `package.json` and plugin manifest versions are synchronized with the root `package.json` version, and that built bundles contain the correct version string [[tests/infrastructure/version-consistency.test.ts:9-94]]().

For details, see [Testing Strategy](#7.3).

---

## Platform Support

`claude-mem` is designed for cross-platform compatibility, handling process management and file paths differently for Windows and Unix-like systems. 

### Process Management Abstraction

**Title:** Platform-Specific Execution Flow

```mermaid
graph LR
    subgraph "Code Space: worker-service.cjs"
        Start["'npm run worker:start'"]
        Stop["'npm run worker:stop'"]
        Restart["'npm run worker:restart'"]
        Status["'npm run worker:status'"]
        Logs["'npm run worker:logs'"]
    end

    subgraph "Natural Space: Operating System"
        Win["Windows<br/>%USERPROFILE% paths"]
        Unix["macOS/Linux<br/>~/. paths"]
    end

    Start --> Unix
    Stop --> Win
    Restart --> Stop
    Stop --> Start
    Status --> Win
    Status --> Unix
    Logs --> Win
    Logs --> Unix
```

**Sources:** [package.json:68-71](), [tests/hooks/runtime-selector.test.ts:40-44](), [docs/public/troubleshooting.mdx:51-52](), [docs/public/troubleshooting.mdx:187-199]()

### Environment Integration
The system integrates with various environments:
- **Claude Code**: Integrates via hooks in the marketplace directory [[package.json:59]]().
- **Cursor IDE**: Provides dedicated commands for installation and setup [[package.json:88-91]]().
- **Logs**: Standardized at `~/.claude-mem/logs/` [[package.json:64-65]]().
- **Data Directory**: `~/.claude-mem/` stores the SQLite database (`claude-mem.db`), settings (`settings.json`), and other runtime data [[docs/public/architecture/database.mdx:12]]().

For details, see [Platform Support](#7.4).

---

## Release Process

The release workflow is automated to ensure version consistency across the plugin manifest and the marketplace.

1.  **Versioning**: Version is managed in the root `package.json` [[package.json:3]]() and propagated to plugin manifests like `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` [[tests/infrastructure/version-consistency.test.ts:23-49]]().
2.  **Build & Sync**: The `npm run build` script bundles hooks and synchronizes manifests. The `npm run sync-marketplace` script copies the project files to the installed plugin path (`~/.claude/plugins/marketplaces/thedotmack`) and the cache path, excluding files specified in `.gitignore` [[scripts/sync-marketplace.cjs:85-105]]().
3.  **NP Release**: Uses `np` for standardized npm publishing and tagging [[package.json:108-111]]().
4.  **Cache Deployment**: The `sync-marketplace` script also deploys the plugin to a versioned cache directory (`~/.claude/plugins/cache/thedotmack/claude-mem/<version>`) to optimize subsequent installations [[scripts/sync-marketplace.cjs:97-105]]().
5.  **Beta Branch Handling**: The `sync-marketplace` script includes logic to warn against syncing from a beta branch to prevent overwriting stable installations, unless explicitly forced [[scripts/sync-marketplace.cjs:71-82]]().

For details, see [Release Process](#7.5).

---

## Maintenance Scripts and Tooling

The `claude-mem` project includes various utility scripts and tooling to aid in development, debugging, and data management.

-   **Export/Import Memories**: While not explicitly detailed in the provided files, the system is designed to manage memories, implying utilities for data portability.
-   **Bug-Report Collector**: The `troubleshoot` skill in Claude can automatically collect diagnostic information, including worker status, database integrity, and dependency checks [[docs/public/troubleshooting.mdx:10-20]]().
-   **Worker Logs**: The `npm run worker:logs` command provides access to the worker service logs for debugging [[docs/public/troubleshooting.mdx:52]]().
-   **README Translation**: Not explicitly covered in the provided files.
-   **Spawn-Env Discipline Checks**: Not explicitly covered in the provided files.
-   **Planning Artifacts**: The `.gitignore` file indicates the presence of planning artifacts such as `.claude/plans/` and `.maestro/` which are excluded from version control, suggesting internal planning and development processes [[.gitignore:15]]().

For details, see [Maintenance Scripts and Tooling](#7.6).

---
**Sources:**
- [.gitignore:1-53]()
- [package.json:1-163]()
- [plugin/package.json:1-45]()
- [scripts/build-hooks.js:1-181]()
- [scripts/sync-marketplace.cjs:1-123]()
- [tests/infrastructure/version-consistency.test.ts:1-111]()
- [tests/server/server-runtime-smoke.test.ts:1-135]()
- [docs/public/architecture-evolution.mdx:1-205]()
- [docs/public/architecture/database.mdx:1-230]()
- [docs/public/development.mdx:1-249]()
- [docs/public/troubleshooting.mdx:1-283]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [plugin/.mcp.json](plugin/.mcp.json)
- [plugin/hooks/codex-hooks.json](plugin/hooks/codex-hooks.json)
- [plugin/hooks/hooks.json](plugin/hooks/hooks.json)
- [scripts/build-hooks.js](scripts/build-hooks.js)
- [scripts/sync-marketplace.cjs](scripts/sync-marketplace.cjs)
- [scripts/sync-plugin-manifests.js](scripts/sync-plugin-manifests.js)
- [src/build/hook-shell-template.ts](src/build/hook-shell-template.ts)
- [tests/infrastructure/plugin-distribution.test.ts](tests/infrastructure/plugin-distribution.test.ts)

</details>



This page documents the build process for `claude-mem`, covering how TypeScript source code is compiled into standalone bundles, how the React-based Web Viewer is built, and how the plugin package is prepared for distribution. The build system is powered by **esbuild** and orchestrated by `scripts/build-hooks.js`.

## Overview

The build system transforms the `src/` directory into a self-contained `plugin/` directory that can be registered with Claude Code and other IDEs. The process involves bundling TypeScript for the Node.js/Bun runtimes, compiling the React frontend into a single HTML file, and generating platform-specific metadata.

The primary build command is:
```bash
npm run build
```
This executes `node scripts/build-hooks.js`, which manages the entire pipeline [package.json:58]().

### Build Artifacts

The build produces executable bundles in `plugin/scripts/`:

| Artifact | Source | Runtime | Purpose |
| :--- | :--- | :--- | :--- |
| `worker-service.cjs` | `src/services/worker-service.ts` | **Bun** | Central HTTP orchestrator (Port 37777). [scripts/build-hooks.js:66-69]() |
| `server-service.cjs` | `src/server/runtime/ServerService.ts` | **Bun** | Scalable multi-tenant runtime alternative. [scripts/build-hooks.js:71-74]() |
| `mcp-server.cjs` | `src/servers/mcp-server.ts` | **Node.js** | Model Context Protocol server for tool access. [scripts/build-hooks.js:76-79]() |
| `context-generator.cjs` | `src/services/context-generator.ts` | **Node.js** | Generates `MEMORY.md` for context injection. [scripts/build-hooks.js:81-84]() |
| `transcript-watcher.cjs` | `src/services/transcripts/transcript-watcher-entry.ts` | **Node.js** | Watches for transcript changes. [scripts/build-hooks.js:86-89]() |

Sources: [scripts/build-hooks.js:66-89]()

---

## Build Pipeline

The build process coordinates the following steps:

1.  **Version Extraction**: Reads the version from the root `package.json` [package.json:3]().
2.  **Manifest Sync**: Synchronizes versions across `plugin/.claude-plugin/plugin.json` and marketplace manifests [scripts/sync-plugin-manifests.js:98-118]().
3.  **Service Bundling**: Compiles the Worker, Server, MCP Server, and Context Generator using esbuild [scripts/build-hooks.js:3-5]().
4.  **Shell Template Verification**: Verifies that the generated shell command strings in `plugin/hooks/hooks.json` and `plugin/.mcp.json` match the canonical templates defined in `src/build/hook-shell-template.ts` [scripts/build-hooks.js:118-139]().
5.  **Lockfile Generation**: Generates a runtime lockfile for the plugin directory [scripts/sync-marketplace.cjs:94-95]().

### Build Flow Diagram

```mermaid
graph TD
  Start["npm run build"] --> SyncManifests["node scripts/sync-plugin-manifests.js"]
  SyncManifests --> BuildHooks["node scripts/build-hooks.js"]
  BuildHooks --> EsbuildBundle["esbuild bundle services"]
  EsbuildBundle --> AssertIntegrity["assertBundleIntegrity()"]
  AssertIntegrity --> VerifyShellTemplates["verifyShellTemplateCanonical()"]
  VerifyShellTemplates --> SyncMarketplace["node scripts/sync-marketplace.cjs"]
  SyncMarketplace --> End["Build Complete"]
```

Sources: [package.json:58](), [scripts/sync-plugin-manifests.js:98-118](), [scripts/build-hooks.js:3-5](), [scripts/build-hooks.js:35-63](), [scripts/build-hooks.js:118-139](), [scripts/sync-marketplace.cjs:89-110]()

---

## esbuild Configuration

The system uses `esbuild` for its speed and ability to handle TypeScript natively [scripts/build-hooks.js:3]().

### `__dirname` and `__filename` Shadowing
A critical aspect of the esbuild configuration is the handling of `__dirname` and `__filename`. Instead of allowing esbuild to inline absolute build-machine paths, which would leak filesystem layout and cause issues, these globals are mapped to runtime-computed variables: `__CM_DIRNAME__` and `__CM_FILENAME__` [scripts/build-hooks.js:19-22]().

A banner is prepended to each bundled file to declare these runtime globals. This banner ensures that `__CM_FILENAME__` and `__CM_DIRNAME__` correctly resolve to the script's actual location at runtime, falling back to `process.argv[1]` for Bun entrypoints [scripts/build-hooks.js:28-31](). This approach replaces an older post-build regex rewrite, improving bundle integrity and preventing `ReferenceError` issues [scripts/build-hooks.js:15-18]().

### Bundle Integrity Assertion
After bundling, `assertBundleIntegrity(filePath)` is called for each output file [scripts/build-hooks.js:42](). This function performs two crucial checks:
1.  **Parsability**: It attempts to parse the bundled content as a `vm.Script` to ensure it's valid JavaScript and won't throw syntax errors at runtime [scripts/build-hooks.js:43-48]().
2.  **Path Leakage**: It checks for the presence of absolute build paths (e.g., `node_modules` or `src` within the build directory) in the bundled content. If found, it indicates a `__dirname/__filename` literal leaked, which is a build failure [scripts/build-hooks.js:49-63]().

Sources: [scripts/build-hooks.js:3-5](), [scripts/build-hooks.js:15-31](), [scripts/build-hooks.js:42-63]()

---

## Plugin Distribution and Hooks

The final `plugin/` directory contains `hooks/hooks.json` and `hooks/codex-hooks.json` files which define how Claude Code and Codex CLI interact with the memory system [plugin/hooks/hooks.json:3-17](). These hooks trigger the bundled scripts during specific lifecycle events.

### Hook Execution Flow
The `shellTemplateManifest` function defines the canonical structure for these hook files [scripts/build-hooks.js:99]().
- **Setup**: Uses `version-check.js` for initial setup [plugin/hooks/hooks.json:4-13]().
- **SessionStart**: Starts the `worker-service.cjs` and runs the `context` hook [plugin/hooks/hooks.json:17-34]().
- **UserPromptSubmit**: Initializes the session via `session-init` [plugin/hooks/hooks.json:36-46]().
- **PostToolUse**: Captures observations via `observation` hook [plugin/hooks/hooks.json:48-59]().
- **PreToolUse**: Provides file context via `file-context` hook [plugin/hooks/hooks.json:61-72]().
- **Stop**: Triggers summarization via `summarize` hook [plugin/hooks/hooks.json:74-80]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
  subgraph "Natural Language Concept"
    StartWorker["'Start the background service'"]
    InjectContext["'Inject MEMORY.md'"]
    CaptureObs["'Record what happened'"]
    ProvideFileContext["'Provide file context'"]
  end

  subgraph "Code Entity Space"
    WorkerCmd["worker-service.cjs start"]
    ContextCmd["worker-service.cjs hook claude-code context"]
    ObsCmd["worker-service.cjs hook claude-code observation"]
    FileContextCmd["worker-service.cjs hook claude-code file-context"]
  end

  StartWorker --> WorkerCmd
  InjectContext --> ContextCmd
  CaptureObs --> ObsCmd
  ProvideFileContext --> FileContextCmd
```

Sources: [plugin/hooks/hooks.json:17-72](), [scripts/build-hooks.js:101-103]()

### Shell Template Generation and Verification

The `src/build/hook-shell-template.ts` module is the single source of truth for generating the defensive POSIX-shell preludes embedded in the hook configuration files [src/build/hook-shell-template.ts:1-22](). These preludes resolve the plugin root (`_P`) by checking environment variables (`CLAUDE_PLUGIN_ROOT`, `PLUGIN_ROOT`), cache directories, and the marketplace install directory [src/build/hook-shell-template.ts:7-22]().

The `shellTemplateManifest` function in `scripts/build-hooks.js` uses `buildShellCommand` and `buildCodexWindowsCommand` from `src/build/hook-shell-template.ts` to generate the expected command strings for `plugin/hooks/hooks.json`, `plugin/hooks/codex-hooks.json`, and `plugin/.mcp.json` [scripts/build-hooks.js:99-153](). The build process then verifies that the hand-maintained files match these generated outputs byte-for-byte, ensuring consistency and preventing drift [scripts/build-hooks.js:91-96]().

```mermaid
graph TD
  subgraph "Canonical Source"
    HookShellTemplate["src/build/hook-shell-template.ts"]
    BuildShellCommand["buildShellCommand()"]
  end

  subgraph "Build Process"
    ShellTemplateManifest["shellTemplateManifest() in scripts/build-hooks.js"]
    GenerateExpected["Generate expected shell commands"]
    Compare["Compare generated vs. actual"]
  end

  subgraph "Plugin Artifacts"
    HooksJson["plugin/hooks/hooks.json"]
    CodexHooksJson["plugin/hooks/codex-hooks.json"]
    McpJson["plugin/.mcp.json"]
  end

  HookShellTemplate --> BuildShellCommand
  BuildShellCommand --> ShellTemplateManifest
  ShellTemplateManifest --> GenerateExpected
  GenerateExpected --> Compare
  HooksJson --> Compare
  CodexHooksJson --> Compare
  McpJson --> Compare
```

Sources: [src/build/hook-shell-template.ts:1-22](), [scripts/build-hooks.js:91-153](), [plugin/.mcp.json:1-8]()

---

## Distribution Tests

Integrity of the build system and distribution artifacts is verified by `tests/infrastructure/plugin-distribution.test.ts`.

-   **Required Files**: Asserts existence of `hooks.json`, `plugin.json`, and `SKILL.md` [tests/infrastructure/plugin-distribution.test.ts:125-151]().
-   **Root Resolution**: Verifies that MCP and hook commands correctly resolve paths across platforms by executing shell commands in a temporary environment and checking the `RESOLVED` output [tests/infrastructure/plugin-distribution.test.ts:65-69]().
-   **Codex Compatibility**: Ensures Codex-specific hooks include the `CLAUDE_MEM_CODEX_HOOK=1` environment variable [plugin/hooks/codex-hooks.json:9]().
-   **Marketplace Sync Exclusions**: The `scripts/sync-marketplace.cjs` script mirrors the plugin directory to the Claude Code marketplace and cache paths. It uses `getGitignoreExcludes` and `getMarketplaceExcludes` to determine which files and directories should *not* be copied, based on `.gitignore` and a base exclusion list [scripts/sync-marketplace.cjs:12-19](), [scripts/sync-marketplace.cjs:36-55]().

Sources: [tests/infrastructure/plugin-distribution.test.ts:65-69](), [tests/infrastructure/plugin-distribution.test.ts:125-151](), [plugin/hooks/codex-hooks.json:9](), [scripts/sync-marketplace.cjs:12-19](), [scripts/sync-marketplace.cjs:36-55]()

---

# Page: Dependencies and Stack

# Dependencies and Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/npx-cli/commands/doctor.ts](src/npx-cli/commands/doctor.ts)
- [src/npx-cli/install/setup-runtime.ts](src/npx-cli/install/setup-runtime.ts)
- [src/services/sync/ChromaSync.ts](src/services/sync/ChromaSync.ts)
- [src/services/sync/ChromaSyncState.ts](src/services/sync/ChromaSyncState.ts)
- [src/services/worker/dependency-preflight.ts](src/services/worker/dependency-preflight.ts)
- [src/shared/find-claude-executable.ts](src/shared/find-claude-executable.ts)
- [src/shared/uvx-bin-dirs.ts](src/shared/uvx-bin-dirs.ts)
- [tests/services/sync/chroma-mcp-manager-path.test.ts](tests/services/sync/chroma-mcp-manager-path.test.ts)
- [tests/services/sync/chroma-sync-state-atomic.test.ts](tests/services/sync/chroma-sync-state-atomic.test.ts)
- [tests/services/sync/chroma-sync-watermarks.test.ts](tests/services/sync/chroma-sync-watermarks.test.ts)
- [tests/setup-runtime.test.ts](tests/setup-runtime.test.ts)
- [tests/shared/find-claude-executable.test.ts](tests/shared/find-claude-executable.test.ts)
- [tests/shared/uvx-bin-dirs.test.ts](tests/shared/uvx-bin-dirs.test.ts)
- [tests/worker/dependency-preflight.test.ts](tests/worker/dependency-preflight.test.ts)

</details>



This page documents the core dependencies, runtime requirements, and technology stack used by `claude-mem`. For installation procedures, see [Installation](2.1). For build procedures, see [Build System](7.1).

---

## Core Runtime Dependencies

Claude-mem requires three core runtime dependencies that are automatically verified or managed by the system.

### Bun Runtime

**Minimum Version:** 1.0.0+ [package.json:54-54]()

Bun serves as the primary JavaScript runtime and process manager. It is used for high-performance execution of the worker service and script tasks. The `resolveWorkerRuntimePath` function in `ProcessManager` specifically looks for the `bun` binary across various platform-specific paths (e.g., `.bun/bin/bun`, `/usr/local/bin/bun`) to ensure the worker can be spawned correctly.

**Roles:**
- Runs the Worker Service via `plugin/scripts/worker-service.cjs` [package.json:68-71]() and `src/npx-cli/commands/doctor.ts:93-100]().
- Executes the Server Beta runtime via `plugin/scripts/server-beta-service.cjs` [plugin/scripts/server-beta-service.cjs:1-1]().
- Provides the runtime for the test suite using `bun test` [package.json:97-103]().
- Manages script execution for queue processing and context regeneration [package.json:72-77]().
- Handles dependency installation and binary builds [package.json:62-63]().

**Sources:** [package.json:54-103](), [plugin/scripts/server-beta-service.cjs:1-1](), [src/npx-cli/commands/doctor.ts:93-100]()

### Node.js Runtime

**Minimum Version:** 20.12.0+ [package.json:53-53]()

Node.js serves as the compatibility runtime for build scripts and lifecycle hooks that interface with the Claude Code environment.

**Roles:**
- Executes the build pipeline including hook bundling and manifest syncing [package.json:58-58]().
- Runs marketplace synchronization scripts [package.json:59-61]().
- Provides the environment for `esbuild` and `np` release management [package.json:154-155]().
- Executes the MCP server standalone script.

**Sources:** [package.json:53-61](), [package.json:154-155]()

### uv Package Manager

**Role:** Python package management for ChromaDB vector database integration.

**Used by:**
- Manages the `chroma-mcp` subprocess which handles vector embeddings and storage.
- The `checkChromaAvailability` utility verifies `uvx` presence to determine if vector features are supported [tests/integration/chroma-vector-sync.test.ts:11-27]().
- The `runWorkerDependencyPreflight` function checks for the `uvx` executable to ensure vector search capabilities are available [src/services/worker/dependency-preflight.ts:181-192]().
- Eliminates the need for local `chromadb` npm packages by offloading to a Python-based MCP server.
- The `doctor` command includes a check for `uv` installation, classifying it as a "warn" if not found, as vector search is optional [src/npx-cli/commands/doctor.ts:102-109]().
- `uvCommonPaths` and `getUvxBinDirs` are used to locate `uv` and `uvx` executables, respecting environment variables like `UV_INSTALL_DIR` and `XDG_BIN_HOME` [src/npx-cli/install/setup-runtime.ts:84-87](), [src/shared/uvx-bin-dirs.ts:27-53]().

**Sources:** [tests/integration/chroma-vector-sync.test.ts:11-27](), [src/services/worker/dependency-preflight.ts:181-192](), [src/npx-cli/commands/doctor.ts:102-109](), [src/npx-cli/install/setup-runtime.ts:84-87](), [src/shared/uvx-bin-dirs.ts:27-53]()

### Runtime Interaction Map

The following diagram illustrates how the different runtimes interact to support the code and memory spaces.

Title: Runtime to Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language & Vector Space"
        uv_Runtime["uv Runtime"] --> ChromaMcpManager["ChromaMcpManager"]
        ChromaMcpManager --> ChromaSync["ChromaSync"]
        ChromaSync --> VectorStore["VectorStore (ChromaDB)"]
    end
    
    subgraph "Code Entity Space"
        Bun_Runtime["Bun Runtime"] --> WorkerService["WorkerService"]
        WorkerService --> SessionStore["SessionStore (SQLite)"]
        WorkerService --> ChromaSync
        Node_Runtime["Node.js Runtime"] --> LifecycleHooks["LifecycleHooks"]
        LifecycleHooks --> WorkerService
    end

    ChromaMcpManager:::code
    ChromaSync:::code
    WorkerService:::code
    SessionStore:::code
    LifecycleHooks:::code
    
    classDef code font-family:monospace;
```
**Sources:** [package.json:68-71](), [tests/integration/chroma-vector-sync.test.ts:107-118]()

---

## Database Layer

### SQLite

Claude-mem uses SQLite for structured data persistence in the standard worker runtime. It is the primary store for the system's relational data.

**Implementation Details:**
- Stores observations, session summaries, and user prompts.
- Handles metadata including project names, timestamps, and ROI metrics.
- Serves as the source of truth for the `ChromaSync` synchronization process [tests/integration/chroma-vector-sync.test.ts:92-105]().
- The `ChromaSync` class lazily loads SQLite-dependent modules to avoid bundling `bun:sqlite` into the SDK [src/services/sync/ChromaSync.ts:6-16](), [src/services/sync/ChromaSync.ts:22-35]().

**Sources:** [tests/integration/chroma-vector-sync.test.ts:78-118](), [src/services/sync/ChromaSync.ts:6-16](), [src/services/sync/ChromaSync.ts:22-35]()

### ChromaDB

Semantic search is powered by ChromaDB, which is synchronized with the SQLite store via a dedicated synchronization service.

**Data Flow:**
1. The `ChromaSync` service formats observations, summaries, and prompts into vector-ready documents [tests/integration/chroma-vector-sync.test.ts:92-105]().
2. The `ChromaSync` class manages synchronization via methods like `syncObservation`, `syncSummary`, and `syncUserPrompt` [tests/integration/chroma-vector-sync.test.ts:102-104]().
3. It ensures data consistency using `ensureBackfilled` [tests/integration/chroma-vector-sync.test.ts:113-117]().
4. `ChromaSyncState` manages watermarks and pending document IDs to ensure atomic persistence and crash recovery for ChromaDB synchronization [src/services/sync/ChromaSyncState.ts:10-16](), [tests/services/sync/chroma-sync-state-atomic.test.ts:33-38]().
5. The `ChromaMcpManager` handles the spawning and communication with the `chroma-mcp` subprocess, which is responsible for ChromaDB interactions [src/services/sync/ChromaSync.ts:171-174]().

**Sources:** [tests/integration/chroma-vector-sync.test.ts:78-118](), [src/services/sync/ChromaSync.ts:171-174](), [src/services/sync/ChromaSyncState.ts:10-16](), [tests/services/sync/chroma-sync-state-atomic.test.ts:33-38]()

### Server Beta: Postgres and Redis

The multi-tenant `Server Beta` runtime introduces a scalable database stack.

**Implementation Details:**
- **PostgreSQL:** Used as the primary relational store. The schema is bootstrapped via `bootstrapServerPostgresSchema` [tests/storage/postgres/postgres-storage.test.ts:15-44]().
- **Table Structure:** Includes `server_sessions`, `projects`, `teams`, `agent_events`, and `observations` [tests/storage/postgres/postgres-storage.test.ts:65-84](), [tests/storage/postgres/postgres-storage.test.ts:127-130]().
- **Redis / Valkey:** Used via `ioredis` for session caching and job management [package.json:135-135]().
- **BullMQ:** Orchestrates the asynchronous job pipeline for observation extraction and summarization [package.json:132-132]().

**Sources:** [package.json:132-136](), [tests/storage/postgres/postgres-storage.test.ts:15-85]()

---

## Code Parsing Stack (tree-sitter)

The system utilizes `tree-sitter` for AST-based code exploration, enabling the memory system to understand structural entities within the codebase. 

### Grammar Dependencies
The stack includes a comprehensive set of grammars for multi-language support defined in `package.json` and `plugin/package.json`:
- **Web/Scripting:** TypeScript, JavaScript, Python, Ruby, PHP, Lua [package.json:164-167](), [plugin/package.json:14-16](), [plugin/package.json:22-22]().
- **Systems:** C, C++, Rust, Go, Zig [package.json:161-163](), [package.json:147-147](), [plugin/package.json:10-12](), [plugin/package.json:26-26]().
- **JVM/Mobile:** Java, Kotlin, Scala, Swift [plugin/package.json:13-13](), [plugin/package.json:19-20](), [plugin/package.json:23-23]().
- **Configuration/Data:** YAML, TOML, SQL, Markdown [package.json:144-146](), [package.json:142-142](), [plugin/package.json:29-32]().

### Implementation: Smart File Read
The system uses these grammars to extract symbols and structural information. The `tree-sitter-cli` is a trusted dependency used to manage these parsers [plugin/package.json:38-40]().

Title: Code Entity Space Extraction
```mermaid
graph LR
    WorkerService["WorkerService"] --> SmartFileRead["SmartFileRead"]
    SmartFileRead --> tree_sitter_cli["tree-sitter-cli"]
    tree_sitter_cli --> LanguageGrammars["LanguageGrammars"]
    LanguageGrammars --> CodeSymbols["CodeSymbols"]

    WorkerService:::code
    SmartFileRead:::code
    tree_sitter_cli:::code
    CodeSymbols:::code
    
    classDef code font-family:monospace;
```
**Sources:** [package.json:142-190](), [plugin/package.json:9-40]()

---

## Build and Frontend Stack

### esbuild Bundler

Claude-mem uses `esbuild` to bundle TypeScript source into production-ready assets [package.json:154-154]().

**Targets:**
- **Hooks:** Built from source to the `plugin/scripts/` directory [package.json:58-58]().
- **Worker:** Bundled into a service capable of running as a standalone process or binary via `bun build --compile` [package.json:63-63]().

**Sources:** [package.json:58-63](), [package.json:154-154]()

### React Web Viewer

The system includes a React-based viewer UI for real-time monitoring of observations.

**Implementation:**
- **Architecture:** React 19 with standard DOM rendering [package.json:138-139]().
- **Security:** Uses `dompurify` for sanitizing observation content before rendering [package.json:133-133]().
- **Real-time:** Communicates with the Worker Service via Server-Sent Events (SSE).

Title: UI Data Flow to Backend
```mermaid
graph LR
    subgraph "Browser (localhost:37777)"
        ReactViewer["ReactViewer"] --> SSEClient["SSEClient"]
        ReactViewer --> SettingsModal["SettingsModal"]
    end
    
    subgraph "Worker_Service (Bun)"
        HTTPServer["HTTPServer"] --> SSEBroadcaster["SSEBroadcaster"]
        SSEBroadcaster --> SSEClient
        SessionStore["SessionStore"] --> HTTPServer
    end

    ReactViewer:::code
    HTTPServer:::code
    SessionStore:::code
    
    classDef code font-family:monospace;
```
**Sources:** [package.json:133-139](), [package.json:148-153]()

---

## Dependency Preflight and Doctor Checks

The `npx claude-mem doctor` command provides a diagnostic tool to verify the health and presence of core dependencies and the worker service [src/npx-cli/commands/doctor.ts:1-6]().

**Checks Performed:**
- **Bun Runtime:** Verifies `bun` is installed and on the system's PATH [src/npx-cli/commands/doctor.ts:93-100]().
- **uv (Vector Search):** Checks for `uv` installation. This is a warning-only check, as vector search is optional [src/npx-cli/commands/doctor.ts:102-109]().
- **Plugin Installation:** Confirms the `claude-mem` plugin is installed in the marketplace directory [src/npx-cli/commands/doctor.ts:112-118]().
- **Marketplace Runtime:** Ensures `node_modules` are present and the install marker is current [src/npx-cli/commands/doctor.ts:120-149]().
- **Worker Daemon Health:** Probes the worker service's `/api/health` endpoint to check if it's running and responsive [src/npx-cli/commands/doctor.ts:40-49](), [src/npx-cli/commands/doctor.ts:151-168]().
- **Chroma Processes:** On non-Windows systems, it checks for orphaned `chroma-mcp` processes [src/npx-cli/commands/doctor.ts:51-87]().
- **Windows Git Bash:** On Windows, it verifies Git Bash is reachable, as Claude Code hooks rely on it [src/npx-cli/commands/doctor.ts:170-173]().

**Preflight Logic:**
- The `runWorkerDependencyPreflight` function is executed by the worker service at startup to assess the availability of `claude` CLI and `uvx` executables [src/services/worker/dependency-preflight.ts:161-192]().
- It uses `findClaudeExecutable` to locate a compatible Claude Code CLI [src/services/worker/dependency-preflight.ts:166-166](), which includes a capability probe to ensure the CLI supports necessary flags like `--permission-mode dontAsk` [src/shared/find-claude-executable.ts:54-54]().
- `effectiveUvxEnv` and `hasExecutableOnPath` are used to determine if `uvx` is available for ChromaDB integration, respecting various installation paths and environment variables [src/services/worker/dependency-preflight.ts:76-135]().

Title: Dependency Preflight and Doctor Check Flow
```mermaid
graph TD
    A[npx claude-mem doctor] --> B{Check Bun Runtime}
    A --> C{Check uv (Vector Search)}
    A --> D{Check Plugin Installation}
    A --> E{Check Marketplace Runtime}
    A --> F{Probe Worker Daemon Health}
    A --> G{Check Chroma Processes (non-Windows)}
    A --> H{Check Windows Git Bash (Windows)}

    subgraph Worker Service Startup
        I[runWorkerDependencyPreflight] --> J{Find Claude CLI}
        J --> K{Capability Probe}
        I --> L{Check uvx Executable}
        L --> M{Resolve uvx Command Path}
    end

    B -- "OK / FAIL" --> N[Report Status]
    C -- "OK / WARN" --> N
    D -- "OK / FAIL" --> N
    E -- "OK / WARN / FAIL" --> N
    F -- "OK / WARN / FAIL" --> N
    G -- "OK / WARN" --> N
    H -- "OK / WARN / FAIL" --> N
    K -- "Capable / Incompatible / Broken" --> O[Record Claude CLI Status]
    M -- "Found / Not Found" --> P[Record uvx Status]

    N --> Q[Overall Exit Code (0 for all REQUIRED OK, 1 otherwise)]
```
**Sources:** [src/npx-cli/commands/doctor.ts:1-173](), [src/services/worker/dependency-preflight.ts:161-192](), [src/shared/find-claude-executable.ts:54-54](), [src/services/worker/dependency-preflight.ts:76-135]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/convert-feature-requests.yml](.github/workflows/convert-feature-requests.yml)
- [.github/workflows/summary.yml](.github/workflows/summary.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.npmignore](.npmignore)
- [scripts/mirror-dir.cjs](scripts/mirror-dir.cjs)
- [scripts/worker-logs.cjs](scripts/worker-logs.cjs)
- [src/npx-cli/utils/windows-git-bash-preflight.ts](src/npx-cli/utils/windows-git-bash-preflight.ts)
- [src/services/integrations/types.ts](src/services/integrations/types.ts)
- [tests/logger-usage-standards.test.ts](tests/logger-usage-standards.test.ts)
- [tests/npx-cli/windows-git-bash-preflight.test.ts](tests/npx-cli/windows-git-bash-preflight.test.ts)
- [tests/scripts/mirror-dir.test.ts](tests/scripts/mirror-dir.test.ts)
- [tests/scripts/worker-logs.test.ts](tests/scripts/worker-logs.test.ts)

</details>



This document explains the testing approach for `claude-mem`, including test infrastructure, patterns for unit and integration tests, mocking strategies, and distribution integrity checks.

---

## Test Infrastructure and Framework

`claude-mem` uses **Bun's built-in test runner** (`bun:test`) for all testing. The test framework provides fast execution with native TypeScript support and a familiar Jest-like API.

**Test Execution:**

```bash
# Run all tests
bun test

# Run specific test file
bun test tests/telemetry/backfill.test.ts
```

**Framework Capabilities:**

| Feature | Usage | Example |
|---------|-------|---------|
| `describe` | Group related tests | `describe("Logger Usage Standards", () => {...})` [tests/logger-usage-standards.test.ts:127]() |
| `it` | Individual test case | `it("should scan all TypeScript files...", ...)` [tests/logger-usage-standards.test.ts:131]() |
| `expect` | Assertions | `expect(allFiles.length).toBeGreaterThan(0)` [tests/logger-usage-standards.test.ts:136]() |
| `mock.module` | Mock entire modules | Mocking `hook-settings.js` to control environment [tests/hooks/runtime-selector.test.ts:15-17]() |
| `spyOn` | Monitor method calls | Tracking `logger` calls in CLI handlers [tests/cli/handlers/summarize-subagent-skip.test.ts:52-59]() |

Sources: [tests/logger-usage-standards.test.ts:1-138](), [tests/hooks/runtime-selector.test.ts:1-17](), [tests/cli/handlers/summarize-subagent-skip.test.ts:1-60]()

---

## Test Organization and CI Pipeline

Tests are organized to mirror the source structure and are executed via GitHub Actions.

- **Unit Tests:** Focused on logic such as `utcDayString` normalization [tests/telemetry/backfill.test.ts:12]() and `extractFirstFile` path resolution [tests/shared/timeline-formatting.test.ts:21]().
- **Integration Tests:** Validating interactions with external dependencies like `PostHog` [tests/preload.ts:24-36]() and `bun:sqlite` [tests/telemetry/backfill.test.ts:34-71]().
- **System Smoke Tests:** `npx claude-mem doctor` provides a minimal diagnostic that probes every layer (Bun, uv, worker health) without mutating state [src/npx-cli/commands/doctor.ts:1-147]().
- **Server Runtime E2E:** A full Docker-based suite running real Postgres and Valkey to verify queue durability and restart recovery [.github/workflows/ci.yml:87-95]().

### CI Workflow

The CI pipeline enforces quality through multiple stages:
1. **Typecheck & Build:** Ensures TypeScript validity and enforces bundle-size guardrails via `scripts/build-hooks.js` [.github/workflows/ci.yml:32-39]().
2. **Standard Tests:** Runs `bun test` for the core logic [.github/workflows/ci.yml:46-47]().
3. **Chroma Lifecycle Tests:** Dedicated jobs for Windows and Linux to catch ChromaDB-related issues, especially around process supervision and orphan prevention during worker recycling [.github/workflows/windows.yml:105-107](), [.github/workflows/ci.yml:68-70](). These tests verify `kill-process-tree` implementations and process identity format agreement across platforms [tests/shared/kill-process-tree-cross-platform.test.ts](), [tests/shared/kill-process-tree-identity.test.ts]().
4. **Clean-room Smoke:** Verifies that the packed tarball's dependency closure resolves outside the dev tree [tests/infrastructure/version-consistency.test.ts]().
5. **Docker E2E:** Full integration test for the `server-runtime` [.github/workflows/ci.yml:115-117]().

#### CI Workflow Diagram

```mermaid
graph TD
    A[Pull Request / Push to Main] --> B{GitHub Actions Workflow}

    subgraph "CI Workflow (.github/workflows/ci.yml)"
        B --> C1[build: typecheck · build · test · bundle-size]
        C1 --> C1a[actions/checkout@v4]
        C1a --> C1b[actions/setup-node@v4]
        C1b --> C1c[oven-sh/setup-bun@v2]
        C1c --> C1d[npm install]
        C1d --> C1e[bun test tests/infrastructure/version-consistency.test.ts]
        C1e --> C1f[npm run typecheck]
        C1f --> C1g[npm run build (bundle-size guardrails)]
        C1g --> C1h[bun test tests (core logic)]
        C1h --> C1i[bun test openclaw]
    end

    subgraph "Windows CI Workflow (.github/workflows/windows.yml)"
        B --> W1[build: Windows-specific tests]
        W1 --> W1a[actions/checkout@v4]
        W1a --> W1b[actions/setup-node@v4]
        W1b --> W1c[Install Bun (pwsh)]
        W1c --> W1d[npm install]
        W1d --> W1e[npm run build]
        W1e --> W1f[bun test tests/bun-runner.test.ts tests/scripts/mirror-dir.test.ts tests/scripts/worker-logs.test.ts]
        W1f --> W1g[Exercise marketplace sync (pwsh)]
        W1g --> W1h[Exercise worker log tail (pwsh)]

        B --> W2[chroma-windows: chroma lifecycle · worker-recycle orphan gate]
        W2 --> W2a[actions/checkout@v4]
        W2a --> W2b[actions/setup-node@v4]
        W2b --> W2c[Install Bun (pwsh)]
        W2c --> W2d[astral-sh/setup-uv@v5 (with cache)]
        W2d --> W2e[npm install]
        W2e --> W2f[npm run build]
        W2f --> W2g[bun test tests/shared/kill-process-tree-cross-platform.test.ts (pwsh)]
    end

    subgraph "Chroma Recycle Gate (.github/workflows/ci.yml)"
        B --> C2[chroma-recycle-gate: chroma round-trip · worker-recycle orphan gate]
        C2 --> C2a[actions/checkout@v4]
        C2a --> C2b[actions/setup-node@v4]
        C2b --> C2c[oven-sh/setup-bun@v2]
        C2c --> C2d[astral-sh/setup-uv@v5 (with cache)]
        C2d --> C2e[npm install]
        C2e --> C2f[npm run build]
        C2f --> C2g[bun test tests/shared/kill-process-tree-cross-platform.test.ts]
        C2g --> C2h[bun test tests/shared/kill-process-tree-identity.test.ts]
        C2h --> C2i[bun test tests/integration/chroma-windows-lifecycle.test.ts]
        C2i --> C2j[bun test tests/integration/worker-recycle-orphans.test.ts]
        C2j --> C2k[pgrep -a -f 'uv|python' (diagnostic)]
    end

    subgraph "Sync Hub CI (.github/workflows/ci.yml)"
        B --> C3[sync-hub: worker (DO anti-pattern grep · vitest · WS suite)]
        C3 --> C3a[actions/checkout@v4]
        C3a --> C3b[Dumb-grep guard for Durable Object source]
        C3b --> C3c[npm install]
        C3c --> C3d[npm run build]
        C3d --> C3e[vitest run workers/sync-hub/test]
    end

    subgraph "Issue Management Workflows"
        B --> I1[Summarize new issues (.github/workflows/summary.yml)]
        I1 --> I1a[actions/ai-inference@v2]
        I1a --> I1b[gh issue comment]

        B --> I2[Convert Feature Requests to Discussions (.github/workflows/convert-feature-requests.yml)]
        I2 --> I2a[actions/github-script@v8 (get issue details)]
        I2a --> I2b[actions/github-script@v8 (create discussion)]
        I2b --> I2c[actions/github-script@v8 (comment on issue)]
        I2c --> I2d[actions/github-script@v8 (close and lock issue)]
    end

    subgraph "Claude Code Integration (.github/workflows/claude.yml)"
        B --> CL[claude: Claude Code]
        CL --> CLa[actions/checkout@v6]
        CLa --> CLb[anthropics/claude-code-action@v1]
    end
```
Sources: [.github/workflows/ci.yml:1-161](), [.github/workflows/windows.yml:1-158](), [.github/workflows/summary.yml:1-34](), [.github/workflows/convert-feature-requests.yml:1-130](), [.github/workflows/claude.yml:1-41]()

---

## Testing Patterns

### Data-Dir Isolation (Tripwire)

To prevent tests from corrupting the real `~/.claude-mem` directory, a global preload script (`tests/preload.ts`) sets a fresh `CLAUDE_MEM_DATA_DIR` before any module loads.

```mermaid
graph TD
    subgraph "Isolation Logic [tests/preload.ts]"
        TD["mkdtempSync('claude-mem-test-run-')"] --> ENV["process.env.CLAUDE_MEM_DATA_DIR"]
        ENV --> BFIG["bunfig.toml [test].preload"]
    end
    
    subgraph "Verification"
        ENV -- "Used by" --> PATHS["src/shared/paths.ts"]
        PATHS -- "Frozen at evaluation" --> REAL["~/.claude-mem/ (Protected)"]
    end
```

Sources: [tests/preload.ts:7-21](), [src/shared/paths.ts:1-10]()

### Telemetry Mocking

The `posthog-node` client is mocked globally to prevent test events from reaching production analytics. Tests can assert against recorded calls like `postHogCaptureCalls` and `postHogExceptionCalls`.

```mermaid
graph LR
    subgraph "Code Entity Space"
        PH["posthog-node (Mock)"]
        TC["telemetry.ts"]
        RP["ResponseProcessor.ts"]
        SE["SessionEventBroadcaster.ts"]
    end

    subgraph "Test Verification"
        ACC["postHogCaptureCalls[]"]
        AEC["postHogExceptionCalls[]"]
    end

    RP --> TC
    SE --> TC
    TC -- "calls capture()" --> PH
    PH -- "records to" --> ACC
    PH -- "records to" --> AEC
```

Sources: [tests/preload.ts:23-100](), [src/services/telemetry/backfill.ts:4-22]()

### Static Analysis for Logging Standards

Background services must use the internal `logger` instead of `console` to ensure visibility. The `tests/logger-usage-standards.test.ts` suite enforces this via regex-based scanning.

**Enforced Standards:**
- **Exclusion Patterns:** Files like `migrations.ts` or CLI installers are allowed to use `console` [tests/logger-usage-standards.test.ts:9-48]().
- **High Priority:** Services in `src/services/worker/` and `src/services/sqlite/` are strictly audited [tests/logger-usage-standards.test.ts:50-58]().

Sources: [tests/logger-usage-standards.test.ts:1-125]()

### Cross-Platform Script Testing

The `scripts/mirror-dir.cjs` and `scripts/worker-logs.cjs` utilities, which replace platform-specific commands like `rsync` and `tail`, are thoroughly tested on both Windows and Linux CI.

- **`mirror-dir.cjs`**: Tests verify `--delete` semantics, exclusion patterns, and metadata reconciliation (`-a` equivalent) across platforms [tests/scripts/mirror-dir.test.ts:36-183](). This ensures that plugin synchronization works reliably on Windows where `rsync` is not natively available.
- **`worker-logs.cjs`**: Tests confirm correct tailing of log files, including handling of large files with constrained memory and following log rotations (rename-and-recreate) [tests/scripts/worker-logs.test.ts:60-152](). This ensures `npm run worker:logs` functions correctly in PowerShell.

Sources: [scripts/mirror-dir.cjs:1-198](), [tests/scripts/mirror-dir.test.ts:1-190](), [scripts/worker-logs.cjs:1-103](), [tests/scripts/worker-logs.test.ts:1-153]()

---

## Specialized Testing

### Historical Backfill Validation

Tests in `tests/telemetry/backfill.test.ts` use an in-memory SQLite database to simulate historical activity. They verify that the backfill logic correctly normalizes mixed second/ms epochs and enforces the `PROJECT_EPOCH_FLOOR` to ignore corrupt artifacts.

Sources: [tests/telemetry/backfill.test.ts:34-71](), [tests/telemetry/backfill.test.ts:194-206](), [src/services/telemetry/backfill.ts:48-54]()

### Runtime Selection and Fallback

The `runtime-selector` is tested to ensure that switching between `worker` and `server` runtimes (via `CLAUDE_MEM_RUNTIME` in `settings.json`) correctly resolves the context and falls back to `worker` if required keys (like `CLAUDE_MEM_SERVER_API_KEY`) are missing.

Sources: [tests/hooks/runtime-selector.test.ts:86-111](), [src/npx-cli/install/setup-runtime.ts:33-52]()

---

## Testing Summary Table

| Test Category | Key Code Entities | Purpose |
|---------------|-------------------|---------|
| **CLI Handlers** | `summarizeHandler`, `workerHttpRequest` | Validates subagent short-circuits to avoid redundant summaries. [tests/cli/handlers/summarize-subagent-skip.test.ts:72-88]() |
| **Telemetry** | `runHistoricalBackfill`, `PostHog` | Ensures daily rollups are anonymized and idempotent via `backfill.json`. [src/services/telemetry/backfill.ts:24-38]() |
| **Formatting** | `extractFirstFile`, `groupByDate` | Validates timeline generation and relative path resolution for context injection. [tests/shared/timeline-formatting.test.ts:31-91]() |
| **Installer** | `installerError`, `platformBunRemediation` | Tests error taxonomy and remediation instructions for Bun/uv setup. [src/npx-cli/install/setup-runtime.ts:21-31](), [src/npx-cli/install/error-reporter.ts:109-147]() |
| **Diagnostics** | `runDoctorCommand`, `probeWorkerHealth` | Verifies the health of the local worker daemon and marketplace plugin. [src/npx-cli/commands/doctor.ts:51-108]() |
| **Process Management** | `killProcessTree`, `captureProcessStartToken` | Ensures robust process termination and orphan prevention, especially for ChromaDB subprocesses, across Windows and POSIX. [tests/shared/kill-process-tree-cross-platform.test.ts](), [tests/shared/kill-process-tree-identity.test.ts]() |
| **Marketplace Sync** | `mirrorDirectory`, `getMarketplaceExcludes` | Verifies the cross-platform `rsync` replacement correctly copies, deletes, and excludes files during plugin updates. [tests/scripts/mirror-dir.test.ts:36-183]() |
| **Worker Logs** | `todaysLogPath`, `readLastLines` | Confirms the `tail -n 50` replacement correctly extracts log lines, handles large files, and follows rotations. [tests/scripts/worker-logs.test.ts:60-152]() |

Sources: [tests/cli/handlers/summarize-subagent-skip.test.ts:72-88](), [src/services/telemetry/backfill.ts:24-38](), [tests/shared/timeline-formatting.test.ts:31-91](), [src/npx-cli/install/error-reporter.ts:109-147](), [src/npx-cli/commands/doctor.ts:51-108](), [tests/shared/kill-process-tree-cross-platform.test.ts](), [tests/shared/kill-process-tree-identity.test.ts](), [tests/scripts/mirror-dir.test.ts:36-183](), [tests/scripts/worker-logs.test.ts:60-152]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.npmignore](.npmignore)
- [plugin/scripts/bun-runner.js](plugin/scripts/bun-runner.js)
- [scripts/mirror-dir.cjs](scripts/mirror-dir.cjs)
- [scripts/worker-logs.cjs](scripts/worker-logs.cjs)
- [src/npx-cli/utils/windows-git-bash-preflight.ts](src/npx-cli/utils/windows-git-bash-preflight.ts)
- [src/server/runtime/ServerService.ts](src/server/runtime/ServerService.ts)
- [src/services/infrastructure/ProcessManager.ts](src/services/infrastructure/ProcessManager.ts)
- [src/services/integrations/install-paths.ts](src/services/integrations/install-paths.ts)
- [src/services/integrations/types.ts](src/services/integrations/types.ts)
- [src/services/worker-shutdown.ts](src/services/worker-shutdown.ts)
- [src/shared/spawn.ts](src/shared/spawn.ts)
- [src/shared/worker-utils.ts](src/shared/worker-utils.ts)
- [tests/bun-runner.test.ts](tests/bun-runner.test.ts)
- [tests/infrastructure/process-manager.test.ts](tests/infrastructure/process-manager.test.ts)
- [tests/infrastructure/windows-hide-regressions.test.ts](tests/infrastructure/windows-hide-regressions.test.ts)
- [tests/npx-cli/windows-git-bash-preflight.test.ts](tests/npx-cli/windows-git-bash-preflight.test.ts)
- [tests/scripts/mirror-dir.test.ts](tests/scripts/mirror-dir.test.ts)
- [tests/scripts/worker-logs.test.ts](tests/scripts/worker-logs.test.ts)
- [tests/shared/spawn-candidate.test.ts](tests/shared/spawn-candidate.test.ts)
- [tests/shared/worker-utils-version-recycle.test.ts](tests/shared/worker-utils-version-recycle.test.ts)
- [tests/shared/worker-utils-zombie-port.test.ts](tests/shared/worker-utils-zombie-port.test.ts)

</details>



This page documents platform-specific code paths and architectural differences for **claude-mem** across Windows, macOS, and Linux. The system implements platform detection and adaptation at multiple layers—from process lifecycle management to shell command templates—to ensure consistent behavior despite underlying OS differences.

## Supported Platforms

claude-mem officially supports three platform families. Platform detection is performed using Node.js's `process.platform` property.

| Platform | Identifier | Primary Support | Process Model |
|----------|-----------|----------------|---------------|
| Windows | `win32` | Full | PowerShell / Taskkill / `where` |
| macOS | `darwin` | Full | POSIX Signals / `ps` / `which` |
| Linux | `linux` | Full | POSIX Signals / `ps` / `/proc` |

**Sources:** [src/services/infrastructure/ProcessManager.ts:88-88](), [src/services/infrastructure/ProcessManager.ts:31-40]()

## Process Management Architecture

Process management is the most platform-sensitive area of the codebase. Windows requires specific handling for child process enumeration and timeout scaling.

### Cross-Platform Process Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        START["'Start the worker'"]
        STOP["'Stop the worker'"]
        CLEAN["'Cleanup stale PID'"]
        VERIFY["'Verify PID ownership'"]
        KILL_TREE["'Kill process tree'"]
    end

    subgraph "Code Entity Space"
        spawnDaemon["spawnDaemon()"]
        removePidFileIfOwner["removePidFileIfOwner()"]
        cleanStalePidFile["cleanStalePidFile()"]
        verifyPidFileOwnership["verifyPidFileOwnership()"]
        killProcessTree["killProcessTree()"]
    end

    START --> spawnDaemon
    STOP --> removePidFileIfOwner
    CLEAN --> cleanStalePidFile
    VERIFY --> verifyPidFileOwnership
    KILL_TREE --> killProcessTree

    subgraph "Platform Implementation"
        WIN["win32: CIM/Taskkill, where, path-joins"]
        NIX["darwin/linux: SIGTERM/SIGKILL, ps, which"]
    end

    spawnDaemon --> WIN
    spawnDaemon --> NIX
    removePidFileIfOwner --> WIN
    removePidFileIfOwner --> NIX
    verifyPidFileOwnership --> NIX
    killProcessTree --> WIN
    killProcessTree --> NIX
```
**Sources:** [src/services/infrastructure/ProcessManager.ts:186-197](), [src/services/infrastructure/ProcessManager.ts:150-155](), [src/services/infrastructure/ProcessManager.ts:200-200](), [src/shared/kill-process-tree.ts:1-1]()

### Windows-Specific Implementation (`win32`)

1.  **Timeout Scaling**: Windows execution is often slower due to filesystem and process overhead. The system applies a `WINDOWS_MULTIPLIER` (2.0x) to standard timeouts via `getPlatformTimeout` [src/services/infrastructure/ProcessManager.ts:24-25]().
2.  **Binary Lookup**: The `lookupBinaryInPath` utility uses the `where` command on Windows to locate the `bun` runtime [src/services/infrastructure/ProcessManager.ts:44-45](). The `bun-runner.js` script also uses `where bun` for its own Bun lookup [plugin/scripts/bun-runner.js:25-29]().
3.  **Runtime Resolution**: The `resolveWorkerRuntimePath` checks common Windows locations including `LOCALAPPDATA`, `USERPROFILE`, and `BUN_PATH` for the Bun executable [src/services/infrastructure/ProcessManager.ts:101-111]().
4.  **Process Hiding**: `spawnHidden` ensures child processes are launched without visible console windows on Windows [src/shared/spawn.ts:18-19](). This is critical for background worker processes.
5.  **Command Execution**: For `.cmd` or `.bat` files, `buildSpawnSyncInvocation` wraps the command in `cmd.exe /d /s /c "..."` with `windowsVerbatimArguments: true` to handle quoting and prevent issues with long `PATH` variables [src/shared/spawn.ts:130-141](). This addresses issues like #3196.
6.  **Process Tree Killing**: `killProcessTree` on Windows uses `taskkill` or CIM (Common Information Model) queries to terminate processes and their descendants [src/shared/kill-process-tree.ts:1-1](). This is tested in `tests/shared/kill-process-tree-cross-platform.test.ts` [tests/shared/kill-kill-process-tree-cross-platform.test.ts:1-1]().

**Sources:** [src/services/infrastructure/ProcessManager.ts:24-25](), [src/services/infrastructure/ProcessManager.ts:44-45](), [plugin/scripts/bun-runner.js:25-29](), [src/services/infrastructure/ProcessManager.ts:101-111](), [src/shared/spawn.ts:18-19](), [src/shared/spawn.ts:130-141](), [src/shared/kill-process-tree.ts:1-1](), [tests/shared/kill-kill-process-tree-cross-platform.test.ts:1-1]()

### Unix/macOS Implementation (`darwin`/`linux`)

1.  **Identity Verification (Start Tokens)**: To prevent PID-reuse false positives, the system captures a "start token" representing the process creation time via `captureProcessStartToken` [src/services/infrastructure/ProcessManager.ts:157-160]().
2.  **Process Spawning**: Uses `spawnHidden` to launch background daemons [src/shared/spawn.ts:18-19]().
3.  **Binary Lookup**: Uses the `which` command to detect installed runtimes [src/services/infrastructure/ProcessManager.ts:44-45](). The `bun-runner.js` script also uses `which bun` for its own Bun lookup [plugin/scripts/bun-runner.js:30-33]().
4.  **Runtime Resolution**: Checks standard Unix paths like `/usr/local/bin/bun`, `/opt/homebrew/bin/bun`, and `/snap/bin/bun` [src/services/infrastructure/ProcessManager.ts:113-122]().
5.  **Process Tree Killing**: `killProcessTree` on Unix-like systems uses `pgrep` and `kill` commands with `SIGTERM` and `SIGKILL` signals to terminate processes and their descendants [src/shared/kill-process-tree.ts:1-1](). This is tested in `tests/shared/kill-process-tree-cross-platform.test.ts` [tests/shared/kill-kill-process-tree-cross-platform.test.ts:1-1]().

**Sources:** [src/services/infrastructure/ProcessManager.ts:157-160](), [src/shared/spawn.ts:18-19](), [src/services/infrastructure/ProcessManager.ts:44-45](), [plugin/scripts/bun-runner.js:30-33](), [src/services/infrastructure/ProcessManager.ts:113-122](), [src/shared/kill-process-tree.ts:1-1](), [tests/shared/kill-kill-process-tree-cross-platform.test.ts:1-1]()

## Shell Hook Template System

The system uses a canonical generator to produce platform-agnostic shell hooks that can run in standard `bash` or `zsh` environments, with specific fallbacks for environment variables and path resolution.

### Hook Command Generation

```mermaid
graph TD
    subgraph "Natural Language Space"
        GEN["'Generate hook command'"]
        VALIDATE["'Validate hook integrity'"]
    end

    subgraph "Code Entity Space"
        buildShellCommand["buildShellCommand()"]
        shellTemplateManifest["shellTemplateManifest()"]
        verifyShellTemplateCanonical["verifyShellTemplateCanonical()"]
        hooks_json["plugin/hooks/hooks.json"]
    end

    GEN --> buildShellCommand
    buildShellCommand --> shellTemplateManifest
    shellTemplateManifest --> hooks_json
    VALIDATE --> verifyShellTemplateCanonical
    verifyShellTemplateCanonical --> hooks_json
```
**Sources:** [scripts/build-hooks.js:65-88](), [scripts/build-hooks.js:138-156](), [src/build/hook-shell-template.ts:1-10]()

### Cross-Platform Shell Resilience
The shell prelude used in `hooks.json` and `codex-hooks.json` performs the following logic to ensure the plugin runs correctly across environments:
*   **Path Reconstruction**: Exports a PATH that includes the user's shell profile paths via `export PATH="$($SHELL -lc 'echo $PATH' 2>/dev/null):$PATH"` [plugin/hooks/hooks.json:24-24]().
*   **Root Resolution**: Dynamically resolves the plugin root (`_P`) by checking `CLAUDE_PLUGIN_ROOT`, the plugin cache, and the marketplace installation directory [plugin/hooks/hooks.json:24-24]().
*   **Windows Path Conversion**: Detects `cygpath` to convert Unix-style paths to Windows paths when running under environments like Git Bash on Windows [plugin/hooks/hooks.json:24-24]().

**Sources:** [plugin/hooks/hooks.json:11-13](), [plugin/hooks/hooks.json:24-33](), [scripts/build-hooks.js:90-105]()

## Docker and Eval Harness Support

For evaluation environments (like SWE-bench), claude-mem provides a specialized Docker-based harness.

*   **Platform Source Normalization**: The `normalizePlatformSource` function maps various environment identifiers (like `claude-code`, `docker`, `github-action`) to a canonical source string for storage in SQLite and ChromaDB [src/cli/handlers/summarize.ts:113-113](), [src/services/sync/ChromaSync.ts:156-158]().
*   **ChromaDB Compatibility**: Vector storage metadata includes `platform_source` to allow filtering search results based on whether they originated from a local dev environment or a Dockerized evaluation runner [src/services/sync/ChromaSync.ts:150-162]().
*   **Server Beta Runtime**: The `ServerService` [src/server/runtime/ServerService.ts:108-108]() is designed with Docker in mind, emitting hardening headers because it's reachable over the network [src/server/runtime/ServerService.ts:130-132](). It also exposes queue health metrics for deploy probes [src/server/runtime/ServerService.ts:147-175]().
*   **CI/CD Integration**: GitHub Actions workflows (`.github/workflows/ci.yml`, `.github/workflows/windows.yml`) run tests in Docker-like environments (Ubuntu, Windows Server) to ensure cross-platform compatibility, especially for ChromaDB lifecycle and process tree killing [ci.yml:105-109](), [windows.yml:153-158]().

**Sources:** [src/shared/platform-source.ts:1-10](), [src/services/sync/ChromaSync.ts:150-162](), [src/server/runtime/ServerService.ts:108-108](), [src/server/runtime/ServerService.ts:130-132](), [src/server/runtime/ServerService.ts:147-175](), [ci.yml:105-109](), [windows.yml:153-158]()

## Summary of Platform Differences

| Feature | Windows (`win32`) | macOS (`darwin`) | Linux (`linux`) |
|---------|-------------------|------------------|-----------------|
| **Binary Lookup** | `where` command [src/services/infrastructure/ProcessManager.ts:44-45]() | `which` command [src/services/infrastructure/ProcessManager.ts:44-45]() | `which` command [src/services/infrastructure/ProcessManager.ts:44-45]() |
| **Timeout Scaling** | 2.0x Multiplier [src/services/infrastructure/ProcessManager.ts:24-25]() | 1.0x (Base) | 1.0x (Base) |
| **Path Joiner** | Backslash (`\`) | Forward Slash (`/`) | Forward Slash (`/`) |
| **Common Bun Path** | `%LOCALAPPDATA%\bun\bun.exe` [src/services/infrastructure/ProcessManager.ts:108-109]() | `/opt/homebrew/bin/bun` [src/services/infrastructure/ProcessManager.ts:116-116]() | `/usr/bin/bun` [src/services/infrastructure/ProcessManager.ts:119-119]() |
| **Default Config Dir** | `%USERPROFILE%\.claude` | `~/.claude` | `~/.claude` |
| **MCP Config Path** | `%APPDATA%\Claude\...` | `~/Library/Application Support/...` | N/A |
| **Process Tree Kill** | `taskkill` / CIM [src/shared/kill-process-tree.ts:1-1]() | `pgrep` / `kill` (SIGTERM/SIGKILL) [src/shared/kill-process-tree.ts:1-1]() | `pgrep` / `kill` (SIGTERM/SIGKILL) [src/shared/kill-process-tree.ts:1-1]()
| **Hidden Spawn** | `windowsHide: true` [src/shared/spawn.ts:18-19]() | Standard `spawn` [src/shared/spawn.ts:18-19]() | Standard `spawn` [src/shared/spawn.ts:18-19]()

**Sources:** [src/services/infrastructure/ProcessManager.ts:87-122](), [src/services/infrastructure/ProcessManager.ts:24-25](), [src/shared/kill-process-tree.ts:1-1](), [src/shared/spawn.ts:18-19]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/plans/animated-installer.md](.claude/plans/animated-installer.md)
- [.github/workflows/deploy-install-scripts.yml](.github/workflows/deploy-install-scripts.yml)
- [install/.gitignore](install/.gitignore)
- [install/vercel.json](install/vercel.json)
- [plugin/skills/version-bump/SKILL.md](plugin/skills/version-bump/SKILL.md)
- [scripts/sync-plugin-manifests.js](scripts/sync-plugin-manifests.js)

</details>



This page covers the mechanics of cutting a new release of `claude-mem`: which files carry the version number, how built artifacts are deployed to the marketplace, and how the release workflow manages semantic versioning, dependency safety, and branch protection.

## Version Management

The version string is the primary coordinator between the npm package and the various plugin manifests.

| File Path | Role |
|---|---|
| `package.json` | The authoritative npm/npx-published version. |
| `plugin/package.json` | Bundled plugin runtime dependencies. |
| `.claude-plugin/marketplace.json` | Version inside `plugins[0].version` for the Claude marketplace. |
| `.claude-plugin/plugin.json` | Top-level Claude-plugin manifest. |
| `plugin/.claude-plugin/plugin.json` | Bundled Claude-plugin manifest. |
| `.codex-plugin/plugin.json` | Codex-plugin manifest. |
| `plugin/.codex-plugin/plugin.json` | Bundled Codex-plugin manifest. |
| `openclaw/openclaw.plugin.json` | OpenClaw plugin manifest. |
| `.install-version` | A marker file in the installation root used to detect version mismatches [plugin/scripts/version-check.js:179-180](). |

Sources: [plugin/skills/version-bump/SKILL.md:17-24]()

### Runtime Dependency Materialization
A critical part of the release/install lifecycle is ensuring that dependencies are available in the marketplace extraction directory. Because the Claude marketplace extracts files but does not run `bun install`, the `plugin/scripts/version-check.js` script handles "just-in-time" dependency installation during the `Setup` hook [plugin/scripts/version-check.js:43-57]().

1.  **Guard Check**: It checks for the existence of `node_modules` [plugin/scripts/version-check.js:63]().
2.  **Installation**: If missing, it invokes `bun install --production` with a 120s timeout [plugin/scripts/version-check.js:10-11](), [plugin/scripts/version-check.js:76-82]().
3.  **Cleanup on Failure**: If `bun install` fails partially (common in OOM or network timeout scenarios), the script removes the partial `node_modules` directory so the next run can retry [plugin/scripts/version-check.js:114-119]().

Sources: [plugin/scripts/version-check.js:43-126](), [scripts/sync-marketplace.cjs:61-70]()

---

## Release Workflow

The release process ensures that the published npm package and the local marketplace cache remain in sync.

### Version Bump and Manifest Synchronization
The `version-bump` skill automates the process of incrementing versions across all relevant manifest files and coordinating with Git and GitHub releases.

**Diagram: Version Bump Workflow**
```mermaid
graph TD
    A[Start Version Bump] --> B{Determine Version Type<br>(PATCH, MINOR, MAJOR)};
    B --> C[Update version in all 8 manifest files];
    C --> D{Verify all manifests match new version};
    D --> E["npm run build-and-sync"];
    E --> F["git add -A && git commit -m 'chore: bump version to X.Y.Z'"];
    F --> G["git tag -a vX.Y.Z -m 'Version X.Y.Z'"];
    G --> H["git push origin main && git push origin vX.Y.Z"];
    H --> I["gh release create vX.Y.Z"];
    I --> J["npm run changelog:generate"];
    J --> K[Commit and push updated CHANGELOG.md];
    K --> L{Pre-handoff audit};
    L --> M[Human runs 'npm publish'];
    M --> N{Verify npm publish};
    N --> O[Run Discord notification];
    O --> P[Final git status check];
    P --> Q[End Release Process];

    subgraph Manifest Files
        M1["package.json"]
        M2["plugin/package.json"]
        M3[".claude-plugin/marketplace.json"]
        M4[".claude-plugin/plugin.json"]
        M5["plugin/.claude-plugin/plugin.json"]
        M6[".codex-plugin/plugin.json"]
        M7["plugin/.codex-plugin/plugin.json"]
        M8["openclaw/openclaw.plugin.json"]
    end

    C -- "Updates" --> M1;
    C -- "Updates" --> M2;
    C -- "Updates" --> M3;
    C -- "Updates" --> M4;
    C -- "Updates" --> M5;
    C -- "Updates" --> M6;
    C -- "Updates" --> M7;
    C -- "Updates" --> M8;
```
Sources: [plugin/skills/version-bump/SKILL.md:28-77]()

The `scripts/sync-plugin-manifests.js` script is responsible for synchronizing version and metadata fields from the root `package.json` into various plugin manifests. This ensures consistency across different plugin ecosystems (Claude, Codex, Cursor).

**Diagram: Plugin Manifest Synchronization**
```mermaid
graph TD
    A[package.json] --> B{Read package.json};
    B --> C[Read .codex-plugin/plugin.json];
    B --> D[Read plugin/.codex-plugin/plugin.json];
    B --> E[Read .claude-plugin/plugin.json];
    B --> F[Read plugin/.claude-plugin/plugin.json];
    B --> G[Read claude-mem-cursor/.cursor-plugin/plugin.json];
    B --> H[Read claude-mem-grok-bot/.cursor-plugin/plugin.json];

    C --> C_sync[syncCodexPlugin];
    D --> D_sync[syncCodexPlugin];
    E --> E_sync[syncClaudePlugin];
    F --> F_sync[syncClaudePlugin];
    G --> G_sync[syncCursorPlugin];
    H --> H_sync[syncCursorPlugin];

    C_sync --> C_write[Write .codex-plugin/plugin.json];
    D_sync --> D_write[Write plugin/.codex-plugin/plugin.json];
    E_sync --> E_write[Write .claude-plugin/plugin.json];
    F_sync --> F_write[Write plugin/.claude-plugin/plugin.json];
    G_sync --> G_write[Write claude-mem-cursor/.cursor-plugin/plugin.json];
    H_sync --> H_write[Write claude-mem-grok-bot/.cursor-plugin/plugin.json];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C_write fill:#ccf,stroke:#333,stroke-width:2px
    style D_write fill:#ccf,stroke:#333,stroke-width:2px
    style E_write fill:#ccf,stroke:#333,stroke-width:2px
    style F_write fill:#ccf,stroke:#333,stroke-width:2px
    style G_write fill:#ccf,stroke:#333,stroke-width:2px
    style H_write fill:#ccf,stroke:#333,stroke-width:2px
```
The `syncCodexPlugin`, `syncClaudePlugin`, and `syncCursorPlugin` functions handle the specific mapping of fields like `name`, `version`, `description`, `homepage`, `repository`, `license`, and `author` from `package.json` to the respective plugin manifest structures [scripts/sync-plugin-manifests.js:28-89]().

Sources: [scripts/sync-plugin-manifests.js:1-122]()

### Distribution Data Flow
The following diagram illustrates how code and version metadata move from the repository into the user's plugin environment.

**Diagram: Release and Sync Propagation**

```mermaid
graph TD
    subgraph "Development_Root"
        pkg["package.json"]
        plugin_json["plugin/.claude-plugin/plugin.json"]
        sync_script["scripts/sync-marketplace.cjs"]
    end

    subgraph "Local_Claude_Environment"
        mkt_path["~/.claude/plugins/marketplaces/thedotmack/"]
        cache_path["~/.claude/plugins/cache/thedotmack/claude-mem/VERSION/"]
    end

    pkg -->|"version source"| plugin_json
    plugin_json -->|"getPluginVersion()"| sync_script
    sync_script -->|"rsync --delete"| mkt_path
    sync_script -->|"rsync plugin/"| cache_path
    mkt_path -->|"bun install"| mkt_path
    cache_path -->|"bun install"| cache_path
```

Sources: [scripts/sync-marketplace.cjs:8-9](), [scripts/sync-marketplace.cjs:61-70](), [scripts/sync-marketplace.cjs:72-103]()

---

## Postinstall Security & Regression Guard

To prevent malicious or broken dependencies from hanging the installation process (e.g., `npx claude-mem install`), the project employs a strict postinstall allowlist.

### Allowlist Enforcement
The `scripts/check-postinstall-allowlist.js` script runs during CI to ensure that every direct dependency in `plugin/package.json` that carries an `install`, `preinstall`, or `postinstall` script is explicitly reviewed and allowlisted [scripts/check-postinstall-allowlist.js:2-14]().

- **Target Dependencies**: Specifically monitors native-binding builders like `tree-sitter`, `better-sqlite3`, and `esbuild` [scripts/check-postinstall-allowlist.js:32-61]().
- **Failure Mode**: If a new dependency is added with a script not in the `ALLOWLIST` set, CI fails to prevent silent "landmines" that could hang user installs [scripts/check-postinstall-allowlist.js:99-108]().

Sources: [scripts/check-postinstall-allowlist.js:1-112](), [plugin/bun.lock:37-39]()

---

## Marketplace Sync & Beta Protection

The `scripts/sync-marketplace.cjs` utility pushes local changes into the Claude Code plugin directories. It includes safeguards to prevent overwriting beta code.

### Branch Protection Logic
The script detects if the installed plugin is currently on a beta branch. If the branch is not `main`, it blocks the sync unless `--force` is provided [scripts/sync-marketplace.cjs:48-59]().

**Diagram: Sync Decision Logic**

```mermaid
flowchart TD
    A["npm run sync-marketplace"] --> B["getCurrentBranch()"]
    B --> C{{"Is branch 'main'?"}}
    C -- "No" --> D{{"Is --force used?"}}
    D -- "No" --> E["Abort: 'Running rsync would overwrite beta code'"]
    D -- "Yes" --> F["Perform rsync to Marketplace"]
    C -- "Yes" --> F
    F --> G["Perform rsync to Versioned Cache"]
    G --> H["Run bun install in both"]
```

### Sync Implementation Details
- **Exclusion Logic**: The script reads `.gitignore` to dynamically build `--exclude` flags for `rsync`, ensuring build artifacts and local logs are not synced [scripts/sync-marketplace.cjs:26-43]().
- **Marketplace Path**: `~/.claude/plugins/marketplaces/thedotmack/` [scripts/sync-marketplace.cjs:8]().
- **Cache Path**: `~/.claude/plugins/cache/thedotmack/claude-mem/<version>/` [scripts/sync-marketplace.cjs:9](), [scripts/sync-marketplace.cjs:89]().

Sources: [scripts/sync-marketplace.cjs:11-59](), [scripts/sync-marketplace.cjs:73-103]()

---

## Install Script Deployment

The project uses Vercel to host and deploy installation scripts, primarily for `curl | bash` style installations.

**Diagram: Install Script Deployment Workflow**
```mermaid
graph TD
    A[Push to main branch] --> B{GitHub Action: Deploy Install Scripts};
    B --> C[uses: actions/checkout@v4];
    C --> D[Copy openclaw/install.sh to install/public/openclaw.sh];
    D --> E[Deploy to Vercel];
    E --> F[Vercel Action: amondnet/vercel-action@v25];
    F --> G[Vercel Project: ./install];
    G --> H[Vercel Configuration: install/vercel.json];
    H --> I[Vercel Deployment];
    I --> J[install.cmem.ai/openclaw.sh];

    subgraph Vercel Configuration
        H1["install/vercel.json"]
        H1 -- "Rewrite / to /install.sh" --> H2["install.sh (default)"];
        H1 -- "Headers for .sh files" --> H3["Content-Type: text/plain"];
        H1 -- "Headers for .js files" --> H4["Content-Type: application/javascript"];
    end
```
The `deploy-install-scripts.yml` GitHub Actions workflow triggers on pushes to `main` affecting `openclaw/install.sh` or any file in the `install/` directory [.github/workflows/deploy-install-scripts.yml:3-8](). It copies `openclaw/install.sh` to `install/public/openclaw.sh` [.github/workflows/deploy-install-scripts.yml:17-20]() and then uses the `amondnet/vercel-action` to deploy the `install/` directory to Vercel [.github/workflows/deploy-install-scripts.yml:22-28](). The `install/vercel.json` file configures Vercel to rewrite the root path to `install.sh` and sets appropriate `Content-Type` headers for shell and JavaScript files [install/vercel.json:1-21](). This allows users to install `claude-mem` via `curl -fsSL https://install.cmem.ai | bash` [animated-installer.md:5]().

Sources: [.github/workflows/deploy-install-scripts.yml:1-29](), [install/vercel.json:1-22](), [.claude/plans/animated-installer.md:5]()

---

## Version Compatibility and Upgrades

To maintain reliability across updates, the system uses an `.install-version` marker file to track the state of the installed runtime.

### Marker Compatibility
The `plugin/scripts/version-check.js` script is designed to handle both legacy plain-text version markers and modern JSON markers [plugin/scripts/version-check.js:162-175]().

1.  **Reading**: It attempts to parse the marker as JSON; if that fails, it treats the content as a plain version string (e.g., `v12.4.4`) [plugin/scripts/version-check.js:164-173]().
2.  **Validation**: If the marker version does not match the `package.json` version, it emits an upgrade hint [plugin/scripts/version-check.js:180-186]().
3.  **Hint Emission**: Depending on the environment, the hint is either logged to `stderr` or returned as `hookSpecificOutput` for the `SessionStart` hook [plugin/scripts/version-check.js:146-157]().

Sources: [plugin/scripts/version-check.js:159-186](), [tests/plugin-version-check.test.ts:39-68]()

---

## PR Management and Status Monitoring

For maintainers, the `scripts/pr-babysit-status.ts` tool provides a comprehensive view of Pull Request health before merging.

- **Check Aggregation**: Groups GitHub check runs into `pass`, `fail`, and `pending` buckets [scripts/pr-babysit-status.ts:235-242]().
- **Review Decision**: Fetches the current `reviewDecision` (e.g., `APPROVED`, `CHANGES_REQUESTED`) to determine merge readiness [scripts/pr-babysit-status.ts:150-166]().
- **Bot Filtering**: Identifies and separates hints from automated review bots like `coderabbit` or `greptile` [scripts/pr-babysit-status.ts:88]().

Sources: [scripts/pr-babysit-status.ts:1-257]()

---

# Page: Maintenance Scripts and Tooling

# Maintenance Scripts and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/usage/export-import.mdx](docs/public/usage/export-import.mdx)
- [scripts/bug-report/cli.ts](scripts/bug-report/cli.ts)
- [scripts/bug-report/collector.ts](scripts/bug-report/collector.ts)
- [scripts/bug-report/index.ts](scripts/bug-report/index.ts)
- [scripts/check-pending-queue.ts](scripts/check-pending-queue.ts)
- [scripts/export-memories.ts](scripts/export-memories.ts)
- [scripts/import-memories.ts](scripts/import-memories.ts)
- [scripts/translate-readme/README.md](scripts/translate-readme/README.md)
- [scripts/translate-readme/cli.ts](scripts/translate-readme/cli.ts)
- [scripts/translate-readme/index.ts](scripts/translate-readme/index.ts)
- [src/utils/json-utils.ts](src/utils/json-utils.ts)
- [src/utils/logger.ts](src/utils/logger.ts)
- [tests/context-injection.test.ts](tests/context-injection.test.ts)
- [tests/json-utils.test.ts](tests/json-utils.test.ts)
- [tests/mcp-integrations.test.ts](tests/mcp-integrations.test.ts)
- [tests/scripts/export-memories.test.ts](tests/scripts/export-memories.test.ts)
- [tests/shared/settings-defaults-manager.test.ts](tests/shared/settings-defaults-manager.test.ts)

</details>



This page documents various utility scripts and tooling within the `claude-mem` codebase. These tools facilitate common maintenance tasks, debugging, and development workflows, ranging from memory export/import to bug report collection and README translation.

## Memory Export and Import

The `claude-mem` system provides scripts to export and import memories, enabling users to share knowledge across different installations or back up specific memory sets. This is particularly useful for sharing domain-specific knowledge, bug fix patterns, or project-specific learnings.

### Exporting Memories

The `export-memories.ts` script allows users to extract observations, sessions, summaries, and user prompts from their `claude-mem` database based on a search query.

**Implementation Details:**
The `exportMemories` function [scripts/export-memories.ts:50-128]() is the core logic. It first loads worker settings, specifically the `CLAUDE_MEM_WORKER_PORT` and `CLAUDE_MEM_WORKER_HOST` from `settings.json` [scripts/export-memories.ts:51](). It then constructs a base URL for the worker API.

A `fetchWithTimeout` utility [scripts/export-memories.ts:31-48]() is used to make HTTP requests to the worker, preventing indefinite hangs. The script performs a hybrid search by calling the `/api/search` endpoint [scripts/export-memories.ts:65]() with the provided query and an optional project filter. This search combines ChromaDB vector embeddings with FTS5 full-text search to retrieve relevant observations, session summaries, and user prompts.

After retrieving these records, it collects all unique `memory_session_id` values from the observations and summaries. These IDs are then used to fetch detailed SDK session metadata from the `/api/sdk-sessions/batch` endpoint [scripts/export-memories.ts:88-90]().

Finally, all collected data (observations, sessions, summaries, prompts) are compiled into a single JSON object, along with metadata like the export timestamp and query, and written to the specified output file [scripts/export-memories.ts:119]().

**Usage:**
The script can be run via `npx tsx scripts/export-memories.ts <query> <output-file> [--project=name]` [scripts/export-memories.ts:140-141]().

**Example:**
```bash
npx tsx scripts/export-memories.ts "windows" windows-memories.json --project=claude-mem
```

**Data Flow Diagram: Memory Export**
```mermaid
graph TD
    A[User executes export-memories.ts] --> B{Load Worker Settings};
    B --> C{Construct Worker API URL};
    C --> D[Call /api/search endpoint with query];
    D -- Returns observations, summaries, prompts --> E{Extract unique memorySessionIds};
    E --> F[Call /api/sdk-sessions/batch endpoint with memorySessionIds];
    F -- Returns SDK session metadata --> G[Compile all data into ExportData JSON];
    G --> H[Write ExportData to output file];

    subgraph "claude-mem Worker Service"
        D -- HTTP GET --> API_SEARCH[/api/search];
        F -- HTTP POST --> API_SDK_SESSIONS_BATCH[/api/sdk-sessions/batch];
    end

    subgraph "claude-mem Database"
        DB_SQL[SQLite DB]
        DB_CHROMA[ChromaDB]
    end

    API_SEARCH --> DB_SQL;
    API_SEARCH --> DB_CHROMA;
    API_SDK_SESSIONS_BATCH --> DB_SQL;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [scripts/export-memories.ts:50-128]()
- [scripts/export-memories.ts:31-48]()
- [scripts/export-memories.ts:51]()
- [scripts/export-memories.ts:65]()
- [scripts/export-memories.ts:88-90]()
- [scripts/export-memories.ts:119]()
- [scripts/export-memories.ts:140-141]()

### Importing Memories

The `import-memories.ts` script facilitates importing previously exported memories into a `claude-mem` installation. It includes duplicate prevention logic to maintain data integrity.

**Implementation Details:**
The `importMemories` function [scripts/import-memories.ts:14-74]() reads the input JSON file containing the exported data. It then performs a health check on the `claude-mem` worker by attempting to fetch `/api/stats` [scripts/import-memories.ts:33](). If the worker is not running, the script exits.

The core import logic involves sending the `sessions`, `summaries`, `observations`, and `prompts` arrays from the export file to the worker's `/api/import` endpoint via a POST request [scripts/import-memories.ts:45-56]().

**Duplicate Prevention Strategy:**
The worker's `/api/import` endpoint handles duplicate detection:
- **Sessions**: Identified by `claude_session_id` (unique).
- **Summaries**: Identified by `sdk_session_id` (unique).
- **Observations**: Identified by a composite key of `sdk_session_id`, `title`, and `created_at_epoch`.
- **Prompts**: Identified by a composite key of `claude_session_id` and `prompt_number`.

The import process is transactional, ensuring that either all records are imported successfully or none are, maintaining database consistency. The script reports the number of imported and skipped records for each type [scripts/import-memories.ts:70-73]().

**Usage:**
The script can be run via `npx tsx scripts/import-memories.ts <input-file>` [scripts/import-memories.ts:77-81]().

**Example:**
```bash
npx tsx scripts/import-memories.ts windows-memories.json
```

**Data Flow Diagram: Memory Import**
```mermaid
graph TD
    A[User executes import-memories.ts] --> B{Read input JSON file};
    B --> C{Perform Worker Health Check (/api/stats)};
    C -- Worker OK --> D[Send POST request to /api/import endpoint];
    D -- Contains sessions, summaries, observations, prompts --> E{Worker processes import};
    E -- Returns import stats --> F[Display import summary];

    subgraph "claude-mem Worker Service"
        C -- HTTP GET --> API_STATS[/api/stats];
        D -- HTTP POST --> API_IMPORT[/api/import];
    end

    subgraph "claude-mem Database"
        DB_SQL[SQLite DB]
    end

    API_IMPORT --> DB_SQL;
    DB_SQL -- Duplicate check --> API_IMPORT;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [scripts/import-memories.ts:14-74]()
- [scripts/import-memories.ts:33]()
- [scripts/import-memories.ts:45-56]()
- [scripts/import-memories.ts:70-73]()
- [scripts/import-memories.ts:77-81]()
- [docs/public/usage/export-import.mdx:39-43]()

## Bug Report Collector

The bug report collector script (`scripts/bug-report/collector.ts`) gathers essential system and `claude-mem` specific diagnostic information to aid in troubleshooting and bug reporting.

**Implementation Details:**
The `collectDiagnostics` function [scripts/bug-report/collector.ts:206-208]() orchestrates the collection of various data points:
- **Versions**: `claude-mem`, Claude Code, Node.js, Bun [scripts/bug-report/collector.ts:64-91]().
- **Platform**: OS, OS version, architecture [scripts/bug-report/collector.ts:93-109]().
- **Paths**: Plugin path, data directory, current working directory, and whether dev mode is active [scripts/bug-report/collector.ts:241-246]().
- **Worker Status**: Checks if the worker is running, its PID, port, uptime, and fetches health and stats from the worker API [scripts/bug-report/collector.ts:111-141]().
- **Logs**: Reads the last few lines of the worker log and silent log files [scripts/bug-report/collector.ts:143-151]().
- **Database Info**: Path, existence, size, and table row counts (observations, sessions, summaries) [scripts/bug-report/collector.ts:166-204]().
- **Configuration**: Path to `settings.json`, its existence, and its content (sanitized) [scripts/bug-report/collector.ts:153-163]().

Paths are sanitized to replace the user's home directory with `~` for privacy [scripts/bug-report/collector.ts:59-61](). The script uses `execAsync` [scripts/bug-report/collector.ts:9]() to run shell commands for system information (e.g., `sw_vers`, `uname`, `ver`, `sqlite3`). Worker health and stats are fetched via HTTP requests to the worker's `/api/health` [scripts/bug-report/collector.ts:113]() and `/api/stats` [scripts/bug-report/collector.ts:123]() endpoints.

**Usage:**
The `cli.ts` wrapper [scripts/bug-report/cli.ts]() provides a command-line interface for running the collector.
```bash
bun scripts/bug-report/cli.ts
```

**Output:**
The collected diagnostics are printed to the console and can be optionally saved to a file. Sensitive information like API keys is automatically redacted from the `settings.json` output.

Sources:
- [scripts/bug-report/collector.ts:206-208]()
- [scripts/bug-report/collector.ts:64-91]()
- [scripts/bug-report/collector.ts:93-109]()
- [scripts/bug-report/collector.ts:241-246]()
- [scripts/bug-report/collector.ts:111-141]()
- [scripts/bug-report/collector.ts:143-151]()
- [scripts/bug-report/collector.ts:166-204]()
- [scripts/bug-report/collector.ts:153-163]()
- [scripts/bug-report/collector.ts:59-61]()
- [scripts/bug-report/collector.ts:9]()
- [scripts/bug-report/collector.ts:113]()
- [scripts/bug-report/collector.ts:123]()
- [scripts/bug-report/cli.ts]()

## Worker Logs

The `claude-mem` worker generates daily log files to `~/.claude-mem/logs/claude-mem-YYYY-MM-DD.log` [src/utils/logger.ts:109](). These logs are crucial for debugging and understanding worker behavior.

**Implementation Details:**
The `Logger` class [src/utils/logger.ts:80-369]() handles logging. It determines the log level from `settings.json` (or defaults to `INFO`) [src/utils/logger.ts:116-134]() and ensures a new log file is created daily [src/utils/logger.ts:92-114](). Log entries include timestamps, log level, component, and the message. The `LogLevel` enum [src/utils/logger.ts:8-14]() defines available logging verbosity.

The `paths.logsDir()` function [src/utils/logger.ts:103]() provides the directory for log files.

**Accessing Logs:**
Logs can be accessed directly from the file system. The bug report collector also includes recent log entries in its output.

Sources:
- [src/utils/logger.ts:109]()
- [src/utils/logger.ts:80-369]()
- [src/utils/logger.ts:116-134]()
- [src/utils/logger.ts:92-114]()
- [src/utils/logger.ts:8-14]()
- [src/utils/logger.ts:103]()

## README Translation

The `translate-readme` script automates the translation of `README.md` files into multiple languages using the Claude Agent SDK.

**Implementation Details:**
The `translateReadme` function [scripts/translate-readme/index.ts:44-403]() is the core of the translation logic. It takes a source file, target languages, and various options.
- **Caching**: It uses a JSON cache file (`.translation-cache.json`) to store hashes of source content and translated output, preventing re-translation of unchanged files [scripts/translate-readme/index.ts:6-31]().
- **Claude Agent SDK**: It leverages the `@anthropic-ai/claude-agent-sdk`'s `query` function [scripts/translate-readme/index.ts:1]() to send translation prompts to a Claude model.
- **Prompt Engineering**: The script constructs a detailed prompt [scripts/translate-readme/index.ts:141-165]() that instructs Claude to translate the content while preserving Markdown formatting, technical accuracy, and specific code blocks (if `preserveCode` is true) [scripts/translate-readme/index.ts:117-125](). It also includes instructions for a reference translation if `useExisting` is enabled [scripts/translate-readme/index.ts:127-138]().
- **Streaming Output**: It processes the Claude API response as a stream, updating progress with character counts and a spinner [scripts/translate-readme/index.ts:188-199]().
- **Cost Tracking**: It tracks the cost of each translation in USD [scripts/translate-readme/index.ts:214-215]().

The `cli.ts` script [scripts/translate-readme/cli.ts]() provides the command-line interface, parsing arguments, validating inputs (e.g., supported languages [scripts/translate-readme/cli.ts:188-195]()), and calling `translateReadme`.

**Usage:**
```bash
bun scripts/translate-readme/cli.ts README.md es fr --output ./i18n
```

**Supported Languages:**
The script supports a wide range of languages, which can be listed using `--list-languages` [scripts/translate-readme/cli.ts:171-173]().

Sources:
- [scripts/translate-readme/index.ts:44-403]()
- [scripts/translate-readme/index.ts:6-31]()
- [scripts/translate-readme/index.ts:1]()
- [scripts/translate-readme/index.ts:141-165]()
- [scripts/translate-readme/index.ts:117-125]()
- [scripts/translate-readme/index.ts:127-138]()
- [scripts/translate-readme/index.ts:188-199]()
- [scripts/translate-readme/index.ts:214-215]()
- [scripts/translate-readme/cli.ts]()
- [scripts/translate-readme/cli.ts:188-195]()
- [scripts/translate-readme/cli.ts:171-173]()

## Spawn-Env Discipline Checks

The `check-pending-queue.ts` script is used to inspect and manage the worker's pending message queue. While primarily for queue management, it implicitly serves as a discipline check for the worker's operational state.

**Implementation Details:**
The script resolves the worker host and port from `settings.json` and environment variables [scripts/check-pending-queue.ts:6-32](). It then performs a health check on the worker by calling `/api/health` [scripts/check-pending-queue.ts:67-78]() and retrieves the processing status and queue depth from `/api/processing-status` [scripts/check-pending-queue.ts:80-90]().

If a backlog is detected, the script can optionally trigger processing by sending a POST request to `/api/processing` [scripts/check-pending-queue.ts:92-106](). This allows for manual intervention to clear pending observations.

**Usage:**
```bash
bun scripts/check-pending-queue.ts
bun scripts/check-pending-queue.ts --process # To trigger processing non-interactively
```

Sources:
- [scripts/check-pending-queue.ts:6-32]()
- [scripts/check-pending-queue.ts:67-78]()
- [scripts/check-pending-queue.ts:80-90]()
- [scripts/check-pending-queue.ts:92-106]()

## Planning Artifacts (`plans/` and `.maestro/`)

The `plans/` and `.maestro/` directories contain planning artifacts related to the development and evolution of `claude-mem`.

- **`plans/`**: This directory typically holds high-level design documents, feature proposals, and architectural plans. These are often human-readable markdown files outlining future directions or significant changes.
- **`.maestro/`**: This directory is likely used for more structured planning or task management, possibly integrating with a tool like Maestro or similar project management systems. It might contain task definitions, progress tracking, or automated workflow configurations.

These directories serve as a historical record of design decisions and a roadmap for ongoing development, providing context for contributors and maintainers.

Sources:
- `plans/` (directory)
- `.maestro/` (directory)

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/architecture-evolution.mdx](docs/public/architecture-evolution.mdx)
- [docs/public/architecture/database.mdx](docs/public/architecture/database.mdx)
- [docs/public/architecture/search-architecture.mdx](docs/public/architecture/search-architecture.mdx)
- [docs/public/context-engineering.mdx](docs/public/context-engineering.mdx)
- [docs/public/development.mdx](docs/public/development.mdx)
- [docs/public/troubleshooting.mdx](docs/public/troubleshooting.mdx)
- [docs/public/usage/private-tags.mdx](docs/public/usage/private-tags.mdx)
- [docs/public/usage/search-tools.mdx](docs/public/usage/search-tools.mdx)
- [tests/infrastructure/version-consistency.test.ts](tests/infrastructure/version-consistency.test.ts)

</details>



This section covers diagnosing and resolving runtime problems in claude-mem. It is organized into four sub-pages, each targeting a distinct subsystem:

- **[Common Issues](#8.1)** — Frequently encountered problems including installation failures, dependency issues (Python/ChromaDB), and connectivity problems.
- **[Worker Service Issues](#8.2)** — Troubleshooting worker startup failures, port conflicts, process crashes, and health check problems.
- **[Hook and Context Issues](#8.3)** — Debug hook execution failures, context injection problems, and `MEMORY.md` generation issues.
- **[Database and Search Problems](#8.4)** — Troubleshoot database corruption, migration failures, FTS5 search issues, and ChromaDB vector store problems.

For background on how these subsystems interact, see [System Architecture](#1.1).

---

## System Health Overview

The three runtime components that must be healthy for claude-mem to work are:

| Component | Check Command | Healthy Signal |
|-----------|--------------|---------------|
| Worker process | `npm run worker:status` | PID file valid + process alive [docs/public/troubleshooting.mdx:180-183]() |
| HTTP API | `curl http://127.0.0.1:<port>/api/health` | `{"status":"ok", "port": 37777, ...}` [docs/public/architecture-evolution.mdx:164-172]() |
| SQLite database | `sqlite3 ~/.claude-mem/claude-mem.db "PRAGMA integrity_check;"` | `ok` [docs/public/troubleshooting.mdx:250-253]() |

The system diagnostics can be automated by the built-in troubleshoot skill, which verifies worker status, database integrity, and port availability [docs/public/troubleshooting.mdx:12-18](). The `npx claude-mem install` and `repair` commands also run runtime checks for `Bun` and `uv` dependencies.

Sources: [docs/public/architecture-evolution.mdx:164-172](), [docs/public/troubleshooting.mdx:12-253]()

---

## Diagnostic Decision Tree

**Symptom → Subsystem** routing diagram:

```mermaid
flowchart TD
    S["Symptom reported"]
    S --> A["Is the worker running?\nnpm run worker:status"]
    A -- "No" --> B["Worker Service Issues\n(8.2)"]
    A -- "Yes" --> C["curl .../api/health\nreturns 200?"]
    C -- "No" --> B
    C -- "Yes" --> D["Does context appear\nat session start?"]
    D -- "No" --> E["Hook & Context Issues\n(8.3)"]
    D -- "Yes" --> F["Do MCP search tools\nreturn results?"]
    F -- "No" --> G["Database & Search\nProblems (8.4)"]
    F -- "Yes" --> H["Is the issue in\nthe viewer UI only?"]
    H -- "Yes" --> I["Check SSE / browser\nconsole errors"]
    H -- "No" --> J["Common Issues\n(8.1)"]
```

Sources: [docs/public/troubleshooting.mdx:32-52](), [docs/public/troubleshooting.mdx:88-115]()

---

## Key File Locations

All runtime state and logs are written under the directory defined by `CLAUDE_MEM_DATA_DIR` (defaulting to `~/.claude-mem/`):

| Path | Description |
|------|-------------|
| `.../claude-mem.db` | SQLite database (primary storage) [docs/public/troubleshooting.mdx:250-253]() |
| `.../settings.json` | Global configuration [docs/public/troubleshooting.mdx:32-34]() |
| `.../logs/` | Daily worker log files [docs/public/troubleshooting.mdx:44-47]() |
| `.../.worker.pid` | Worker process ID file |

Sources: [docs/public/troubleshooting.mdx:32-253]()

---

## Subsystem Map: Failure Mode to Code Entity

**Title**: Troubleshooting Ownership Map

```mermaid
flowchart TB
    subgraph HookLayer["Hook Layer (plugin/scripts/)"]
        CH["context-hook.js"]
        SH["save-hook.js"]
        VH["version-check.js"]
    end

    subgraph WorkerService["WorkerService (src/services/)"]
        WS["worker-service.ts"]
        SMgr["SessionManager"]
    end

    subgraph Agents["AI Agents (src/sdk/)"]
        SDK["SDKAgent.ts"]
        GP["GeminiProvider"]
    end

    subgraph StorageLayer["Storage Layer"]
        SS["SessionStore\n(SQLite)"]
        SR["SessionSearch\n(FTS5)"]
        DB[(claude-mem.db)]
    end

    subgraph SearchMCP["Search & MCP"]
        MCP["mcp-server.cjs"]
    end

    VH -->|"Version Check"| CH
    CH -->|"GET /api/context"| WS
    SH -->|"POST /api/observations"| WS

    WS --> SMgr
    WS --> SS
    SMgr --> SDK
    SDK --> GP

    SS --> DB
    WS --> SR
    SR --> DB

    MCP -->|"HTTP API"| WS
```

**Troubleshooting Routing by Symptom**:

| Symptom | Responsible Entity | File Reference |
|---------|-------------------|----------------|
| Context Injection Failure | `context-hook.js` | [docs/public/development.mdx:111-113]() |
| Port Conflict | `worker-service.ts` | [docs/public/troubleshooting.mdx:207-232]() |
| Missing Vector Search | `uv` / `chroma-mcp` | [docs/public/troubleshooting.mdx:116-146]() |
| Stuck Observations | `SDKAgent` / Queue | [docs/public/troubleshooting.mdx:288-305]() |
| Version Mismatch | `version-check.js` | [tests/infrastructure/version-consistency.test.ts:77-83]() |

Sources: [docs/public/troubleshooting.mdx:116-305](), [docs/public/development.mdx:111-113](), [tests/infrastructure/version-consistency.test.ts:77-83]()

---

## Automated Troubleshooting

The system provides several automated paths for recovery:

1.  **Troubleshoot Skill**: Inside Claude Code, describing a problem invokes an automated diagnostic and repair sequence [docs/public/troubleshooting.mdx:10-20]().
2.  **Repair Command**: `npx claude-mem repair` installs missing runtime dependencies and refreshes version markers.
3.  **CLI Recovery Tool**: For stuck observations, use the interactive CLI tool to manually trigger reprocessing [docs/public/troubleshooting.mdx:294-297]().
4.  **Force Reinstall**: If dependencies are stale, clearing `~/.claude/plugins/marketplaces/thedotmack/.install-version` forces a clean reinstall [docs/public/troubleshooting.mdx:153-156]().

Sources: [docs/public/troubleshooting.mdx:10-305]()

---

## Quick Diagnostic Commands

Run these in order when the root cause is unknown:

```bash
# 1. Check worker process status
npm run worker:status

# 2. HTTP health check (replace $PORT with your configured port)
curl http://127.0.0.1:$PORT/health

# 3. View recent log output
npm run worker:logs

# 4. Database integrity check
sqlite3 ~/.claude-mem/claude-mem.db "PRAGMA integrity_check;"

# 5. Verify dependencies
npx claude-mem status
```

Sources: [docs/public/troubleshooting.mdx:32-47](), [docs/public/troubleshooting.mdx:250-253]()

---

## Getting Further Help

If the sub-pages do not resolve the issue:

1.  Check for specific environment issues like `engines.node` requirements (>=20.0.0) [docs/public/development.mdx:12-12]().
2.  Verify if the issue is related to a specific IDE adapter.
3.  Submit an issue at [https://github.com/thedotmack/claude-mem/issues](https://github.com/thedotmack/claude-mem/issues) with the output of your diagnostic commands.

Sources: [docs/public/development.mdx:12-12]()

---

# Page: Common Issues

# Common Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cursor-hooks/QUICKSTART.md](cursor-hooks/QUICKSTART.md)
- [cursor-hooks/README.md](cursor-hooks/README.md)
- [cursor-hooks/STANDALONE-SETUP.md](cursor-hooks/STANDALONE-SETUP.md)
- [src/npx-cli/cmem-pro-costs.ts](src/npx-cli/cmem-pro-costs.ts)
- [src/npx-cli/commands/doctor.ts](src/npx-cli/commands/doctor.ts)
- [src/npx-cli/commands/install.ts](src/npx-cli/commands/install.ts)
- [src/npx-cli/install/setup-runtime.ts](src/npx-cli/install/setup-runtime.ts)
- [src/shared/pro-promo.ts](src/shared/pro-promo.ts)
- [src/shared/uvx-bin-dirs.ts](src/shared/uvx-bin-dirs.ts)
- [src/ui/viewer/constants/promo.ts](src/ui/viewer/constants/promo.ts)
- [tests/setup-runtime.test.ts](tests/setup-runtime.test.ts)
- [tests/shared/uvx-bin-dirs.test.ts](tests/shared/uvx-bin-dirs.test.ts)

</details>



This page catalogs frequently encountered problems during setup and runtime use of `claude-mem`, with technical diagnostic steps for each. It serves as the primary resource for troubleshooting system-level failures.

**Scope:** This page covers surface-level diagnostics. For deeper treatment of specific subsystems see:
- Worker startup failures, PID file staleness, port conflicts → [8.2 Worker Service Issues]()
- Hook execution failures, missing context injection → [8.3 Hook and Context Issues]()
- SQLite corruption, ChromaDB sync failures, empty search results → [8.4 Database and Search Problems]()

---

## Diagnostic Overview

Most issues in `claude-mem` trace back to process management (Bun), dependency resolution, or database state. The following diagram maps common symptoms to the internal code entities responsible.

**Symptom-to-Code Entity Map**

```mermaid
flowchart TD
    S1["No context at session start"]
    S2["Observations not processed"]
    S3["Worker command fails"]
    S4["Search returns no results"]
    S5["Hook times out"]
    S6["Module not found error"]
    S7["Port already in use"]
    S8["Database locked"]

    R1["Worker not running"]
    R2["Port conflict"]
    R3["Missing dependencies"]
    R4["Database issue"]

    S1 --> R1
    S2 --> R1
    S3 --> R1
    S3 --> R2
    S4 --> R4
    S5 --> R1
    S6 --> R3
    S7 --> R2
    S8 --> R4

    R1 --> C1["ensureWorkerStarted()\nworker-spawner.js"]
    R2 --> C2["CLAUDE_MEM_WORKER_PORT\nSettingsDefaultsManager.ts"]
    R3 --> C3["setup-runtime.ts\nerror-reporter.ts"]
    R4 --> C4["claude-mem.db\nDatabaseManager.ts"]
```
Sources: [src/npx-cli/commands/install.ts:14-21](), [src/npx-cli/commands/install.ts:24-31]()

---

## The Doctor and Collector Tools

The primary diagnostic tool is the `doctor` command (run via `npx claude-mem doctor`). For deep technical support, the `bug-report` collector aggregates system state into a JSON diagnostic bundle.

**Diagnostic Collection Architecture**

```mermaid
flowchart LR
    subgraph Collector["scripts/bug-report/collector.ts"]
        V["getVersions()"]
        W["checkWorkerHealth()"]
        D["getDatabaseInfo()"]
        L["readLogLines()"]
    end

    subgraph System["Local Environment"]
        CC["claude --version"]
        BP["bun --version"]
        DB["claude-mem.db"]
        PID["worker.pid"]
    end

    V -- "execAsync" --> CC
    V -- "execAsync" --> BP
    W -- "fetch" --> PID
    D -- "sqlite3 query" --> DB
    L -- "fs.readFile" --> Logs["logs/worker-*.log"]
```

| Check | Code Entity | Logic |
|-------|-------------|-------|
| **Claude Code** | `detectClaudeCodeVersion()` | Detects if `claude` CLI is installed and its version [src/npx-cli/commands/install.ts:93-101](). |
| **Bun Runtime** | `getBunVersion()` | Verifies `bun` is available for hook execution [src/npx-cli/install/setup-runtime.ts:135-146](). |
| **Worker Health** | `probeWorkerHealth(workerHost, workerPort)` | Pings the worker on port `37777` (default) with a 3s timeout [src/npx-cli/commands/doctor.ts:40-49](). |
| **Database Stats** | `resolveDataDir()` | Checks for the existence of the data directory [src/npx-cli/commands/doctor.ts:91](). |
| **Log Tail** | (Not directly shown in provided `doctor.ts` snippet, but implied for full bug report) | Captures the last 100 lines of worker and silent logs for analysis. |

Sources: [src/npx-cli/commands/doctor.ts:89-168](), [src/npx-cli/commands/install.ts:93-101](), [src/npx-cli/install/setup-runtime.ts:135-146]()

---

## Installation and Dependency Issues

### Plugin Runtime Crashes
A common issue is the worker crashing with `Cannot find module` errors on the first hook invocation. This occurs because the marketplace extracts files but does not automatically run `bun install` in the plugin cache.

**Dependency Materialization Flow**

```mermaid
sequenceDiagram
    participant CC as Claude Code
    participant VC as version-check.js
    participant FS as Plugin Root
    participant B as Bun

    CC->>VC: execute (Setup Hook)
    VC->>FS: check exists(node_modules)
    alt node_modules missing
        VC->>B: bun install --production
        B-->>VC: status
        alt install failed
            VC->>FS: rmSync(node_modules)
        else install success
            VC-->>CC: exit 0
        end
    end
```

The `version-check.js` script, running during the `Setup` hook, performs a one-time auto-install of dependencies if `node_modules` is missing. It uses a 120s timeout and cleans up partial `node_modules` on failure to ensure a clean retry.

### Missing Bun or uv
`claude-mem` relies on `Bun` for its runtime and `uv` for vector search. If these are not found in the system's `PATH` or common installation directories, the `doctor` command will report a `fail` or `warn` status.

**Bun/uv Detection and Remediation**

```mermaid
graph TD
    A[Start `npx claude-mem doctor`] --> B{Probe Bun Version?};
    B -- "Yes" --> C[Call `getBunPath()`];
    C --> D{Bun found?};
    D -- "No" --> E[Report "Bun runtime: fail"];
    E --> F[Suggest `platformBunRemediation()`];
    D -- "Yes" --> G[Report "Bun runtime: ok"];

    A --> H{Probe uv Version?};
    H -- "Yes" --> I[Call `getUvPath()`];
    I --> J{uv found?};
    J -- "No" --> K[Report "uv (vector search): warn"];
    K --> L[Suggest `platformUvRemediation()`];
    J -- "Yes" --> M[Report "uv (vector search): ok"];

    subgraph `setup-runtime.ts`
        C -- "Uses" --> bunCommonPaths;
        I -- "Uses" --> uvCommonPaths;
        F --> platformBunRemediation;
        L --> platformUvRemediation;
    end
```
The `getBunPath()` and `getUvPath()` functions attempt to locate the binaries by checking the system `PATH` and a list of common installation directories [src/npx-cli/install/setup-runtime.ts:126-154](). These common paths are generated by `bunCommonPaths()` and `uvCommonPaths()`, which respect environment variables like `BUN_INSTALL`, `UV_INSTALL_DIR`, and `XDG_BIN_HOME` [src/npx-cli/install/setup-runtime.ts:65-87](), [src/shared/uvx-bin-dirs.ts:27-53]().

If `Bun` or `uv` are not found, the `doctor` command provides platform-specific remediation instructions via `platformBunRemediation()` and `platformUvRemediation()` [src/npx-cli/install/setup-runtime.ts:24-33]().

Sources: [src/npx-cli/commands/doctor.ts:93-109](), [src/npx-cli/install/setup-runtime.ts:24-33](), [src/npx-cli/install/setup-runtime.ts:65-87](), [src/npx-cli/install/setup-runtime.ts:126-154](), [src/shared/uvx-bin-dirs.ts:27-53]()

### Marketplace Runtime Not Current
The `doctor` command also checks if the `claude-mem` plugin's `node_modules` are present and if the installation marker (`.install-version`) is current. A stale marker or missing `node_modules` can indicate an incomplete or outdated installation.

- **Check**: `isInstallCurrent(marketplaceDir, readPluginVersion())` verifies the installed version against the expected one and checks for `node_modules` [src/npx-cli/commands/doctor.ts:129]().
- **Remediation**: If `node_modules` is missing or the marker is stale, the doctor suggests running `npx claude-mem repair` [src/npx-cli/commands/doctor.ts:131-136]().

Sources: [src/npx-cli/commands/doctor.ts:120-149]()

### Windows Git Bash Reachability
On Windows, `claude-mem` hooks rely on Git for Windows' Bash. If Bash is not reachable, hooks will fail. The `doctor` command includes a check for this.

- **Check**: `checkWindowsGitBash()` [src/npx-cli/commands/doctor.ts:170]().
- **Remediation**: Ensure Git for Windows is installed and its Bash executable is in the system `PATH`.

Sources: [src/npx-cli/commands/doctor.ts:170]()

---

## Uninstallation and Cleanup

When running `npx claude-mem uninstall`, the system attempts to restore the host environment.

1. **Claude Code Settings**: The uninstaller removes the `claude-mem@thedotmack` plugin entry and restores the `CLAUDE_CODE_DISABLE_AUTO_MEMORY` environment variable.
2. **Legacy Aliases**: It scans `.bashrc`, `.zshrc`, and PowerShell profiles to strip legacy `claude-mem` aliases.
3. **Stray Paths**: It attempts to remove local data in `~/.claude-mem` and cached NPX binaries.

Sources: [src/npx-cli/commands/uninstall.ts:66-98](), [src/npx-cli/commands/uninstall.ts:131-169]()

---

## Telemetry and Connectivity

### Stale OAuth Tokens
If `claude-mem` detects a stale OAuth token (often from Claude Desktop integration), it surfaces a hint in the `SessionStart` context.
- **Diagnostic**: Check for the presence of a stale marker file via `readStaleMarker()`.
- **Remediation**: Re-login via Claude Desktop to refresh the keychain entry.

### Telemetry Failures
Telemetry uses two transports:
1. **Worker**: Uses `posthog-node` with background batching.
2. **CLI**: Uses a direct `fetch` POST with a 2s timeout to ensure the process can exit quickly.

**Privacy Control**: Telemetry is gated by a consent check that reads from `telemetry.json` or environment variables. All properties are scrubbed of PII and home directory paths before transmission.

Sources: [src/cli/handlers/context.ts:105-114](), [src/services/telemetry/telemetry.ts:33-41](), [src/services/telemetry/cli-telemetry.ts:69-86]()

---

# Page: Worker Service Issues

# Worker Service Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/runtime/ServerService.ts](src/server/runtime/ServerService.ts)
- [src/services/infrastructure/HealthMonitor.ts](src/services/infrastructure/HealthMonitor.ts)
- [src/services/infrastructure/ProcessManager.ts](src/services/infrastructure/ProcessManager.ts)
- [src/services/worker-shutdown.ts](src/services/worker-shutdown.ts)
- [src/services/worker-spawner.ts](src/services/worker-spawner.ts)
- [src/shared/port-reclaim.ts](src/shared/port-reclaim.ts)
- [src/shared/worker-utils.ts](src/shared/worker-utils.ts)
- [tests/infrastructure/health-monitor.test.ts](tests/infrastructure/health-monitor.test.ts)
- [tests/infrastructure/process-manager.test.ts](tests/infrastructure/process-manager.test.ts)
- [tests/infrastructure/windows-hide-regressions.test.ts](tests/infrastructure/windows-hide-regressions.test.ts)
- [tests/integration/fixtures/ghost-worker-host.ts](tests/integration/fixtures/ghost-worker-host.ts)
- [tests/integration/helpers/ghost-state.test.ts](tests/integration/helpers/ghost-state.test.ts)
- [tests/integration/helpers/ghost-state.ts](tests/integration/helpers/ghost-state.ts)
- [tests/integration/worker-ghost-port-recovery.test.ts](tests/integration/worker-ghost-port-recovery.test.ts)
- [tests/services/worker-spawner.test.ts](tests/services/worker-spawner.test.ts)
- [tests/shared/port-reclaim.test.ts](tests/shared/port-reclaim.test.ts)
- [tests/shared/worker-utils-version-recycle.test.ts](tests/shared/worker-utils-version-recycle.test.ts)
- [tests/shared/worker-utils-zombie-port.test.ts](tests/shared/worker-utils-zombie-port.test.ts)

</details>



## Purpose and Scope

This page provides technical documentation for troubleshooting the worker service daemon. It covers startup failures, port conflicts, process lifecycle issues, and health check mechanics. The worker service is the central orchestrator of the `claude-mem` system, managing AI agents, database persistence, and session state.

The service typically runs on port `37777` (configurable) and is implemented via the `WorkerService` class, initialized within the worker entry point [plugin/scripts/worker-service.cjs:1-10]().

---

## Worker Architecture Overview

The Worker Service acts as a slim orchestrator that delegates to specialized infrastructure and service modules. It manages the lifecycle of the HTTP server, database connections, and AI provider agents.

### Process Flow and Entity Mapping

This diagram associates high-level system operations with the specific code entities responsible for them.

```mermaid
graph TB
    subgraph "Entry Points"
        WS_EXEC["worker-service.cjs<br/>(Entry Script)"]
        WS_CLASS["WorkerService class"]
    end
    
    subgraph "Infrastructure Layer"
        PM["ProcessManager.ts<br/>(writePidFile, verifyPidFileOwnership)"]
        HM["HealthMonitor.ts<br/>(waitForHealth, isPortInUse)"]
        GS["GracefulShutdown.ts<br/>(performGracefulShutdown)"]
    end
    
    subgraph "Core Orchestrator"
        SRV["Server class"]
    end
    
    subgraph "Service Layer"
        DBM["DatabaseManager.ts"]
        SM["SessionManager.ts"]
        SSE["SSEBroadcaster.ts"]
        CSYNC["ChromaSync.ts"]
    end

    WS_EXEC --> WS_CLASS
    WS_CLASS --> PM
    WS_CLASS --> SRV
    WS_CLASS --> DBM
    WS_CLASS --> SM
    WS_CLASS --> SSE
    WS_CLASS --> CSYNC
    SRV --> HM
```

**Sources:** [plugin/scripts/worker-service.cjs:1-10](), [src/services/infrastructure/ProcessManager.ts:157-162](), [src/services/infrastructure/HealthMonitor.ts:140-142](), [src/services/sync/ChromaSync.ts:93-105](), [src/services/worker-service.ts:59-109]()

---

## Startup Failure Patterns

### Pattern 1: Runtime and Environment Issues

The worker requires the Bun runtime because it utilizes `bun:sqlite` for high-performance data persistence. Startup logic ensures the environment is sanitized before the supervisor takes control.

**Implementation Detail:**
The `WorkerService` initializes several managers during its constructor phase. If any of these fail (e.g., due to directory permission issues in `DATA_DIR`), the service will fail to start. The system uses `resolveWorkerRuntimePath` to locate a valid Bun binary across different platforms by checking environment variables like `BUN_PATH` and standard installation paths [src/services/infrastructure/ProcessManager.ts:73-148]().

**Sources:** [src/services/infrastructure/ProcessManager.ts:73-148](), [src/services/worker-service.ts:11-20]()

### Pattern 2: Port and PID Conflicts

The worker uses a PID file to coordinate daemon instances and prevent multiple workers from fighting over the same resources.

1.  **Port Probing:** Before starting, the service checks if the port is in use. On Windows, this uses a fetch-based health check to `http://127.0.0.1:${port}/api/health` [src/services/infrastructure/HealthMonitor.ts:44-89]().
2.  **PID Ownership:** The service verifies PID file ownership via `verifyPidFileOwnership` to ensure it doesn't clobber a running instance's lock [src/services/infrastructure/ProcessManager.ts:151-155]().
3.  **Stale PID Cleanup:** `removePidFileIfOwner` is used to remove locks from previous sessions only if the recorded PID is dead or matches the expected owner, preventing clobbering of live successors [tests/infrastructure/process-manager.test.ts:188-196]().

**Sources:** [src/services/infrastructure/HealthMonitor.ts:44-89](), [src/services/infrastructure/ProcessManager.ts:151-155](), [tests/infrastructure/process-manager.test.ts:188-196]()

---

## Health and Readiness Mechanics

The worker distinguishes between "Live" (HTTP server is up) and "Ready" (DB and internal services initialized).

### Health Check Flow

```mermaid
sequenceDiagram
    participant Client as Hook/CLI
    participant HM as HealthMonitor.ts
    participant WS as WorkerService.ts
    participant CSYNC as ChromaSync.ts

    Note over WS: HTTP Server starts listening
    
    HM->>WS: GET /api/health (fetch)
    WS-->>HM: 200 OK (Live)
    
    WS->>CSYNC: ensureCollectionExists()
    Note over CSYNC: ChromaDB collection ready
    
    HM->>WS: GET /api/readiness
    WS-->>HM: 200 OK (Ready)
```

**Key Functions:**
*   `waitForHealth(port, timeoutMs)`: Polls `/api/health` to confirm the process is responding to HTTP [src/services/infrastructure/HealthMonitor.ts:140-142]().
*   `waitForReadiness(port, timeoutMs)`: Polls `/api/readiness` to ensure background initialization (like ChromaDB collections) is finished [src/services/infrastructure/HealthMonitor.ts:144-146]().
*   `isPortInUse(port)`: Low-level check to see if port `37777` is occupied [src/services/infrastructure/HealthMonitor.ts:44-89]().

**Sources:** [src/services/infrastructure/HealthMonitor.ts:44-89](), [src/services/infrastructure/HealthMonitor.ts:140-146](), [src/shared/hook-constants.ts:1-13](), [src/services/sync/ChromaSync.ts:113-136]()

---

## Process Supervision and Lifecycle

To prevent orphaned processes and ensure stability, the worker utilizes a supervisor system and graceful shutdown protocols.

### Graceful Shutdown Implementation
The `performGracefulShutdown` function coordinates the sequential closure of all major subsystems to prevent data corruption [src/services/worker-shutdown.ts:30-58]().

```mermaid
graph TD
    subgraph "Shutdown Sequence"
        START["performGracefulShutdown()"]
        HTTP["closeHttpServer()"]
        SESS["SessionManager.shutdownAll()"]
        MCP["mcpClient.close()"]
        CHROMA["chromaMcpManager.stop()"]
        DB["dbManager.close()"]
        SUP["getSupervisor().stop()"]
        END["Shutdown Complete"]
    end

    START --> HTTP
    HTTP --> SESS
    SESS --> MCP
    MCP --> CHROMA
    CHROMA --> DB
    DB --> SUP
    SUP --> END
```

*   **PID Management:** `writePidFile` records the PID, port, and a `startToken` to uniquely identify the process instance [src/services/infrastructure/ProcessManager.ts:157-162]().
*   **Platform Timeouts:** Timeouts are adjusted for Windows using a `WINDOWS_MULTIPLIER` (2.0x) to account for slower process spawning and port cleanup [src/services/worker-shutdown.ts:63-75]().

**Sources:** [src/services/infrastructure/ProcessManager.ts:157-162](), [src/services/worker-shutdown.ts:30-75]()

---

## Troubleshooting Summary Table

| Symptom | Probable Code Entity | Resolution |
| :--- | :--- | :--- |
| `EADDRINUSE` on startup | `isPortInUse` | Check for orphaned processes using port 37777 [src/services/infrastructure/HealthMonitor.ts:44-89](). |
| `waitForHealth` timeout | `HealthMonitor.ts` | Verify if Bun is reachable and the entry script isn't crashing early [src/services/infrastructure/ProcessManager.ts:73-148](). |
| `waitForReadiness` timeout | `/api/readiness` | Check ChromaDB connectivity via `ChromaMcpManager` [src/services/sync/ChromaSync.ts:118-129](). |
| Shutdown hangs | `performGracefulShutdown` | Windows requires extra time for port cleanup (500ms delay) [src/services/worker-shutdown.ts:63-75](). |
| PID file corruption | `readPidFile` | Returns `null` on invalid JSON; delete the file to allow a fresh start [src/services/infrastructure/ProcessManager.ts:164-176](). |

**Sources:** [src/services/infrastructure/HealthMonitor.ts:44-89](), [src/services/infrastructure/ProcessManager.ts:164-176](), [src/services/worker-shutdown.ts:30-75](), [src/services/sync/ChromaSync.ts:118-129]()

---

# Page: Hook and Context Issues

# Hook and Context Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/.mcp.json](plugin/.mcp.json)
- [plugin/hooks/codex-hooks.json](plugin/hooks/codex-hooks.json)
- [plugin/hooks/hooks.json](plugin/hooks/hooks.json)
- [scripts/build-hooks.js](scripts/build-hooks.js)
- [src/build/hook-shell-template.ts](src/build/hook-shell-template.ts)
- [src/cli/claude-md-commands.ts](src/cli/claude-md-commands.ts)
- [src/cli/handlers/index.ts](src/cli/handlers/index.ts)
- [src/cli/hook-command.ts](src/cli/hook-command.ts)
- [src/cli/stdin-reader.ts](src/cli/stdin-reader.ts)
- [src/utils/claude-md-utils.ts](src/utils/claude-md-utils.ts)
- [src/utils/project-filter.ts](src/utils/project-filter.ts)
- [tests/cli/stdin-reader.test.ts](tests/cli/stdin-reader.test.ts)
- [tests/fake-stdin.ts](tests/fake-stdin.ts)
- [tests/hook-command.test.ts](tests/hook-command.test.ts)
- [tests/infrastructure/plugin-distribution.test.ts](tests/infrastructure/plugin-distribution.test.ts)
- [tests/utils/claude-md-utils.test.ts](tests/utils/claude-md-utils.test.ts)
- [tests/utils/project-filter.test.ts](tests/utils/project-filter.test.ts)

</details>



This page covers diagnosing and resolving problems with the lifecycle hook pipeline: failed hook execution, missing context injection into Claude sessions, and issues with the persistent message queue and `MEMORY.md` (and `CLAUDE.md`) generation.

---

## How the Hook Pipeline Works

Every lifecycle event (SessionStart, UserPromptSubmit, PostToolUse, Stop) follows the same execution path through the hook runner. The system uses a specialized `bun-runner.js` to execute the `worker-service.cjs` script as a CLI tool with specific subcommands for each hook.

**Diagram: Hook Execution Data Flow**

```mermaid
flowchart TD
    IDE["Claude Code / Codex CLI"]
    HOOKS["plugin/hooks/hooks.json
    plugin/hooks/codex-hooks.json"]
    BR["plugin/scripts/bun-runner.js"]
    WS["plugin/scripts/worker-service.cjs"]
    HC["hookCommand()
    src/cli/hook-command.ts"]
    ADP["getPlatformAdapter(platform)
    src/cli/adapters/index.ts"]
EVH["getEventHandler(event)
    src/cli/handlers/index.ts"]
    STDIN["readJsonFromStdin()
    src/cli/stdin-reader.ts"]
    NRM["adapter.normalizeInput(raw)"]
    EXEC["handler.execute(input)"]
    FMT["emitModelContext(adapter, result)
    src/shared/hook-io.ts"]
    STDOUT["stdout: JSON response"]
    EXIT0["exitGraceful(options)
    src/shared/hook-io.ts"]

    IDE --> |"triggers hook"| HOOKS
    HOOKS --> |"executes command"| BR
    BR --> WS
    WS --> HC
    HC --> ADP
    HC --> EVH
    BR --> |"collects JSON"| STDIN
    STDIN --> NRM
    NRM --> EXEC
    EXEC --> FMT
    FMT --> STDOUT
    EXEC --> |"Worker Down / No-op"| EXIT0
```
Sources: [plugin/hooks/hooks.json:3-83](), [src/cli/hook-command.ts:110-111](), [src/cli/hook-command.ts:128-129](), [src/cli/hook-command.ts:104-105](), [src/cli/stdin-reader.ts:42-43]()

---

## The Bun Runner and Stdin Reliability

The `bun-runner.js` is a critical shim that ensures the hooks run using the `bun` runtime, regardless of the environment's default `node` version. It handles locating the `bun` binary across Windows, macOS, and Linux.

### Stdin Payload Failures
A common failure mode in WSL or broken bash environments is the loss of the stdin pipe. If the runner receives an empty or null stdin payload, it may fail to process the event correctly. The `readJsonFromStdin` function [src/cli/stdin-reader.ts:42-43]() handles reading JSON from stdin with a safety timeout to prevent indefinite blocking [src/cli/stdin-reader.ts:88-98](). If the JSON is incomplete or malformed, it can result in a non-blocking error, causing the hook to exit gracefully with a no-op result [src/cli/hook-command.ts:134-144]().

### Defensive Shell Prelude (Rule A)
The system employs a "host-managed defensive shell-template" to resolve the plugin root. This prevents failures when host versions or cache rotations do not inject `CLAUDE_PLUGIN_ROOT` [src/build/hook-shell-template.ts:1-17](). The resolution order is:
1. `${CLAUDE_PLUGIN_ROOT}` or `${PLUGIN_ROOT}` [src/build/hook-shell-template.ts:115-115]()
2. (MCP only) `$PWD/plugin` [src/build/hook-shell-template.ts:47-47]()
3. Cache directories (newest version first, `.orphaned_at` dirs skipped) [src/build/hook-shell-template.ts:121-140]()
4. Marketplace install directory [src/build/hook-shell-template.ts:150-150]()

The shell commands embedded in `hooks.json` and `codex-hooks.json` are generated by `buildShellCommand` [src/build/hook-shell-template.ts:26-26]() to ensure consistency and robustness [scripts/build-hooks.js:99-139]().

Sources: [plugin/hooks/hooks.json:11-11](), [plugin/hooks/hooks.json:24-24](), [src/build/hook-shell-template.ts:1-17](), [src/build/hook-shell-template.ts:26-26](), [src/build/hook-shell-template.ts:47-47](), [src/build/hook-shell-template.ts:115-115](), [src/build/hook-shell-template.ts:121-140](), [src/build/hook-shell-template.ts:150-150](), [scripts/build-hooks.js:99-139](), [src/cli/stdin-reader.ts:42-43](), [src/cli/stdin-reader.ts:88-98](), [src/cli/hook-command.ts:134-144]()

---

## Context Injection and CLAUDE.md

Context injection occurs during the `SessionStart` hook. The `worker-service.cjs` is invoked with the `hook claude-code context` subcommand to generate the project-specific memory injection [plugin/hooks/hooks.json:30-30]().

**Diagram: Context Generation Pipeline**

```mermaid
flowchart LR
    CSH["SessionStart Hook
    plugin/hooks/hooks.json"]
    WS["worker-service.cjs
    hook claude-code context"]
    HC["hookCommand()
    src/cli/hook-command.ts"]
    CH["contextHandler
    src/cli/handlers/context.ts"]
    API_CALL["workerHttpRequest('/api/context/inject')
    src/shared/worker-utils.js"]
    API_ENDPOINT["GET /api/context/inject
    src/services/worker-service.ts"]
    FCM["writeClaudeMdToFolder()
    src/utils/claude-md-utils.ts"]
    MMD["CLAUDE.md / CLAUDE.local.md"]

    CSH --> WS
    WS --> HC
    HC --> CH
    CH --> API_CALL
    API_CALL --> API_ENDPOINT
    API_ENDPOINT --> FCM
    FCM --> MMD
```
Sources: [plugin/hooks/hooks.json:30-30](), [src/utils/claude-md-utils.ts:77-102](), [src/cli/hook-command.ts:110-111]()

### CLAUDE.md Management
The system generates a timeline of recent activity and injects it into a `CLAUDE.md` or `CLAUDE.local.md` file within the project directory [src/utils/claude-md-utils.ts:14-21]().
- **Tagging**: The content is wrapped in `<claude-mem-context>` tags [src/utils/claude-md-utils.ts:58-59](). The `replaceTaggedContent` function [src/utils/claude-md-utils.ts:57-74]() handles inserting or updating content within these tags.
- **Path Validation**: `isValidPathForClaudeMd` [src/utils/claude-md-utils.ts:31-55]() ensures the system doesn't write to unsafe locations like `.git` or outside the project root. Additionally, `writeClaudeMdToFolder` [src/utils/claude-md-utils.ts:77-102]() explicitly checks for `.git` directories [src/utils/claude-md-utils.ts:80-80]() and `isExcludedUnsafeDirectory` [src/utils/claude-md-utils.ts:204-206]() checks for `res`, `build`, `node_modules`, and `__pycache__`.
- **Safe Encoding**: To prevent session truncation issues (splitting surrogate pairs), the system uses `toBmpSafe` to strip astral code points before writing [src/utils/claude-md-utils.ts:96-98]().
- **Timeline Formatting**: `formatTimelineForClaudeMd` [src/utils/claude-md-utils.ts:113-194]() parses raw timeline text into grouped Markdown tables.

### Stale Token Hints
During context injection, the `contextHandler` checks for a "stale marker" indicating expired OAuth tokens. If found, it prepends a user hint to the `additionalContext` [src/cli/handlers/context.ts:105-114]().

Sources: [src/utils/claude-md-utils.ts:14-21](), [src/utils/claude-md-utils.ts:31-55](), [src/utils/claude-md-utils.ts:57-74](), [src/utils/claude-md-utils.ts:77-102](), [src/utils/claude-md-utils.ts:80-80](), [src/utils/claude-md-utils.ts:96-98](), [src/utils/claude-md-utils.ts:113-194](), [src/utils/claude-md-utils.ts:204-206](), [src/cli/handlers/context.ts:105-114]()

---

## Debugging Hook Failures

### 1. Hook Timeouts
Hooks have specific timeouts defined in `hooks.json`. If a hook exceeds these limits, the IDE may kill the process.
- **Setup**: 300s [plugin/hooks/hooks.json:12-12]()
- **SessionStart**: 60s [plugin/hooks/hooks.json:25-31]()
- **PostToolUse (Observation capture)**: 120s [plugin/hooks/hooks.json:56-56]()

### 2. Platform Specific Behavior
The `contextHandler` adjusts its output based on the platform. For example, it fetches colored output only if the platform is `claude-code` and settings allow it [src/cli/handlers/context.ts:62-72](). For the `codex` platform, it attempts to fetch context via an MCP tool before falling back to the worker HTTP API [src/cli/handlers/context.ts:80-90]().

### 3. Installation and IDE Detection
The installer uses `detectInstalledIDEs` to identify which environments to configure. It checks for commands in the `PATH` (e.g., `claude`, `opencode`) and looks for specific config directories (e.g., `.cursor`, `.openclaw`) [src/npx-cli/commands/ide-detection.ts:39-111]().

### 4. Worker Unavailability
If the `claude-mem` worker service is not running or unreachable, `hookCommand` will detect this using `isWorkerUnavailableError` [src/cli/hook-command.ts:44-78]() and exit gracefully (exit code 0) to avoid blocking the IDE [src/cli/hook-command.ts:146-155](). It also records the unavailability to trigger a fail-loud counter, which will eventually surface a blocking error if the worker remains unavailable [src/cli/hook-command.ts:151-152]().

### 5. Non-Blocking Input Errors
Errors related to malformed or incomplete JSON input from stdin, or missing transcript paths, are classified as non-blocking by `isNonBlockingHookInputError` [src/cli/hook-command.ts:80-90](). In such cases, the hook will emit a no-op result and exit successfully [src/cli/hook-command.ts:134-144](). This prevents the IDE from being blocked by transient input issues.

Sources: [plugin/hooks/hooks.json:12-56](), [src/cli/handlers/context.ts:55-155](), [src/npx-cli/commands/ide-detection.ts:39-111](), [src/cli/hook-command.ts:44-78](), [src/cli/hook-command.ts:80-90](), [src/cli/hook-command.ts:134-144](), [src/cli/hook-command.ts:146-155](), [src/cli/hook-command.ts:151-152]()

---

## Common Issues and Resolutions

| Symptom | Probable Cause | Resolution |
|---------|----------------|------------|
| `CLAUDE.md` not updating | Path exclusion | The system skips folders containing `.git`, `node_modules`, `build`, or `__pycache__` [src/utils/claude-md-utils.ts:196-208](). Check `CLAUDE_MEM_EXCLUDE_PROJECT_GLOBS` setting for custom exclusions [src/utils/project-filter.ts:55-81](). |
| "plugin scripts not found" | Root resolution failure | Ensure `CLAUDE_CONFIG_DIR` points to the directory containing the `plugins` folder. The shell prelude attempts to find the plugin root by checking `CLAUDE_PLUGIN_ROOT`, `PLUGIN_ROOT`, cache directories, and marketplace install paths [src/build/hook-shell-template.ts:115-150](). |
| Stale context | Worker Fallback | If the worker is down, hooks return an empty result to avoid blocking the IDE [src/cli/hook-command.ts:146-155](). Check worker service logs for errors. |
| MCP Search Tool missing | Configuration | Verify `plugin/.mcp.json` points to the correct `mcp-server.cjs` path using the shell template [plugin/.mcp.json:1-12](). The `build-hooks.js` script generates this configuration [scripts/build-hooks.js:76-79](). |
| Unsafe astral characters | Session bricking | The system uses `toBmpSafe` to prevent astral code points from being written to auto-loaded context files [src/utils/claude-md-utils.ts:96-98](). This is an internal safeguard and usually doesn't require user intervention. |
| Hook command fails with "Malformed JSON at stdin EOF" or "Incomplete JSON" | Incomplete stdin payload | This is often a non-blocking error [src/cli/hook-command.ts:80-90]() and the hook will exit gracefully. It can indicate issues with the IDE's stdin pipe or a very slow process. |
| Hook command fails with "connect ECONNREFUSED" or "fetch failed" | Worker service unreachable | The `isWorkerUnavailableError` function [src/cli/hook-command.ts:44-78]() identifies these. The hook will exit gracefully (exit code 0) and log a warning. Check if the worker service is running and its port is accessible. |

Sources: [src/utils/claude-md-utils.ts:96-98](), [src/utils/claude-md-utils.ts:196-208](), [src/utils/project-filter.ts:55-81](), [plugin/.mcp.json:1-12](), [src/build/hook-shell-template.ts:115-150](), [scripts/build-hooks.js:76-79](), [src/cli/hook-command.ts:44-78](), [src/cli/hook-command.ts:80-90](), [src/cli/hook-command.ts:146-155]()

---

# Page: Database and Search Problems

# Database and Search Problems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/sync/ChromaMcpManager.ts](src/services/sync/ChromaMcpManager.ts)
- [src/services/worker/DatabaseManager.ts](src/services/worker/DatabaseManager.ts)
- [src/shared/dependency-health.ts](src/shared/dependency-health.ts)
- [tests/fk-constraint-fix.test.ts](tests/fk-constraint-fix.test.ts)
- [tests/infrastructure/worker-json-status.test.ts](tests/infrastructure/worker-json-status.test.ts)
- [tests/services/infrastructure/worktree-adoption-chroma.test.ts](tests/services/infrastructure/worktree-adoption-chroma.test.ts)
- [tests/services/sync/chroma-mcp-manager-singleton.test.ts](tests/services/sync/chroma-mcp-manager-singleton.test.ts)
- [tests/services/sync/chroma-mcp-manager-ssl.test.ts](tests/services/sync/chroma-mcp-manager-ssl.test.ts)
- [tests/services/sync/chroma-merged-project-typed-lookup.test.ts](tests/services/sync/chroma-merged-project-typed-lookup.test.ts)
- [tests/session_id_usage_validation.test.ts](tests/session_id_usage_validation.test.ts)
- [tests/sqlite/session-store-migrations.test.ts](tests/sqlite/session-store-migrations.test.ts)
- [tests/sqlite/session-store-synced-at.test.ts](tests/sqlite/session-store-synced-at.test.ts)
- [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts](tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts)
- [tests/worker/claude-setup-gate.test.ts](tests/worker/claude-setup-gate.test.ts)
- [tests/worker/sync/outbox-growth.test.ts](tests/worker/sync/outbox-growth.test.ts)
- [tests/worker/sync/session-identity-is-stable.test.ts](tests/worker/sync/session-identity-is-stable.test.ts)

</details>



This page provides troubleshooting guidance for database corruption, migration failures, search errors, and ChromaDB connection issues. It covers the dual-database architecture: SQLite (structured data) and ChromaDB (vector embeddings), including cross-machine schema repair and synchronization.

For general troubleshooting topics, see [8.1 Common Issues](). For worker service issues, see [8.2 Worker Service Issues](). For hook and context generation problems, see [8.3 Hook and Context Issues]().

---

## Database Architecture and Failure Points

The system utilizes a dual-store strategy. Structured relational data is managed via `bun:sqlite` within `SessionStore` [src/services/sqlite/SessionStore.js:3-4]() and `SessionSearch` [src/services/worker/DatabaseManager.ts:3-4](). Semantic search is powered by a `chroma-mcp` subprocess managed by the `ChromaMcpManager` singleton [src/services/sync/ChromaMcpManager.ts:120-121]().

### Storage System Overview

The following diagram maps the code entities responsible for data flow from the Worker API to the persistent storage layers.

**Data Flow: Code Entity Space to Storage**

```mermaid
graph TB
    subgraph "Entry Points"
        API["Worker HTTP API :37777"]
        MCP["mcp-server.ts<br/>Tool Calls"]
    end
    
    subgraph "Database Layer (Code Entity Space)"
        SS["SessionStore<br/>src/services/sqlite/SessionStore.js"]
        SSe["SessionSearch<br/>src/services/sqlite/SessionSearch.js"]
        CS["ChromaSync<br/>src/services/sync/ChromaSync.js"]
        SM["SearchManager<br/>src/services/worker/SearchManager.ts"]
    end
    
    subgraph "SQLite Persistence"
        DB[("claude-mem.db")]
        Tables["observations<br/>session_summaries<br/>user_prompts<br/>observations_fts"]
        
        DB --> Tables
    end
    
    subgraph "Chroma Vector Store (Natural Language Space)"
        CMM["ChromaMcpManager<br/>src/services/sync/ChromaMcpManager.js"]
        Subprocess["chroma-mcp<br/>uvx subprocess"]
        VectorDB[("ChromaDB<br/>~/.claude-mem/chroma/")]
        
        CMM -->|"spawns"| Subprocess
        Subprocess -->|"stores"| VectorDB
    end
    
    API --> SS
    API --> SM
    MCP --> SM
    
    SM --> SSe
    SM --> CS
    
    SSe -->|"FTS5 Queries"| DB
    SS -->|"SQL Writes"| DB
    CS -->|"Syncs Data"| CMM
    
    style DB fill:none
    style VectorDB fill:none
```
**Sources:** [src/services/worker/SearchManager.ts:35-50](), [src/services/sqlite/SessionSearch.js:18-35](), [src/services/sync/ChromaMcpManager.ts:124-135](), [src/servers/mcp-server.ts:71-119]()

---

## SQLite and Search Problems

### FTS5 Availability Issues

**Symptom:** Search results are missing or logs show "FTS5 not available".

**Mechanism:**
The `SessionSearch` class attempts to create virtual tables (`observations_fts`, `session_summaries_fts`) using the SQLite FTS5 extension [src/services/sqlite/SessionSearch.js:74-86](). It probes for availability by attempting to create a temporary virtual table [src/services/sqlite/SessionSearch.js:63-72]().

**Troubleshooting:**
1.  **Platform Support:** If FTS5 is missing from the system's SQLite build, the system falls back to `LIKE` queries and semantic search via ChromaDB [src/services/sqlite/SessionSearch.js:47-50]().
2.  **Trigger Failures:** The system uses `AFTER INSERT` triggers to keep the FTS index in sync with the `observations` table [src/services/sqlite/SessionSearch.js:95-111](). If these triggers are dropped or corrupted, structured search will return stale data.

### 3-Layer Search Workflow Failures

**Symptom:** The AI agent fails to find relevant context despite data existing in the DB.

**Mechanism:**
The system enforces a 3-layer workflow: **Search** (Index) -> **Timeline** (Context) -> **Fetch** (Details) [plugin/skills/mem-search/SKILL.md:18-21]().

| Layer | Code Entity | Function |
| :--- | :--- | :--- |
| **Search** | `SearchOrchestrator` | Executes `HybridSearchStrategy` (SQLite FTS + Chroma) [src/services/worker/SearchManager.ts:45-50]() |
| **Timeline** | `TimelineService` | Generates chronological context around an "anchor" ID [src/services/worker/SearchManager.ts:43](), [src/services/worker/SearchManager.ts:143-177]() |
| **Fetch** | `SessionStore` | `getObservationsByIds` retrieves full narrative/facts [src/services/worker/SearchManager.ts:131-134]() |

**Troubleshooting:**
*   **Token Optimization:** If the agent skips Step 1 and tries to fetch everything, it may hit token limits. A full observation is ~500-1000 tokens, while an index entry is ~50-100 [plugin/skills/mem-search/SKILL.md:123-128]().
*   **Recency Filtering:** The `SearchManager` applies a 90-day recency window (`RECENCY_WINDOW_MS`) to semantic results before hydrating them from SQLite [src/services/worker/SearchManager.ts:114-119]().

**Sources:** [src/services/worker/SearchManager.ts:103-134](), [src/services/sqlite/SessionSearch.js:39-61](), [plugin/skills/mem-search/SKILL.md:18-85]()

### Database Migration Failures

**Symptom:** Worker fails to start with database schema errors, or data appears corrupted after an update.

**Mechanism:**
The `SessionStore` [src/services/sqlite/SessionStore.js:3-4]() manages SQLite schema migrations. Migrations are applied sequentially based on version numbers stored in the `schema_versions` table [tests/sqlite/session-store-migrations.test.ts:10-16]().

**Troubleshooting:**
1.  **Foreign Key Constraints:** Issues like #846 and #3849 highlight problems with foreign key constraints during migrations. For example, `memory_session_id` is a foreign key for `observations` and `session_summaries` [tests/fk-constraint-fix.test.ts:37-38](), [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:54-55](). If `ON UPDATE CASCADE` is missing or corrupted, updating a `memory_session_id` in `sdk_sessions` can fail if child rows exist [tests/fk-constraint-fix.test.ts:116-117]().
2.  **`memory_session_id` Stability:** The `memory_session_id` is the identity of a session and should not change frequently. Previously, `ensureMemorySessionIdRegistered` could inadvertently rewrite this ID on every turn, leading to excessive `sync_outbox` entries due to `ON UPDATE CASCADE` and re-enqueuing of prompts [tests/worker/sync/session-identity-is-stable.test.ts:1-31](). The fix ensures that `ensureMemorySessionIdRegistered` only registers a missing ID and refuses to re-register if an identity already exists [tests/worker/sync/session-identity-is-stable.test.ts:91-94](). Deliberate re-identification must use `updateMemorySessionId` [tests/worker/sync/session-identity-is-stable.test.ts:118]().
3.  **Schema Versioning:** If the `schema_versions` table is inconsistent or missing entries, migrations might not run correctly. The system expects specific versions to be present for certain schema changes [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:92-94]().

**Sources:** [src/services/sqlite/SessionStore.js:3-4](), [tests/sqlite/session-store-migrations.test.ts:10-16](), [tests/fk-constraint-fix.test.ts:37-38](), [tests/fk-constraint-fix.test.ts:116-117](), [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:54-55](), [tests/sqlite/session-store-v7-rebuild-keeps-cascade.test.ts:92-94](), [tests/worker/sync/session-identity-is-stable.test.ts:1-31](), [tests/worker/sync/session-identity-is-stable.test.ts:91-94](), [tests/worker/sync/session-identity-is-stable.test.ts:118]()

---

## ChromaDB and Vector Sync Problems

### Subprocess Connectivity (uvx)

**Symptom:** `ChromaUnavailableError` or backoff messages in logs [src/services/sync/ChromaMcpManager.ts:19]().

**Mechanism:**
`ChromaMcpManager` spawns the `chroma-mcp` MCP server using `uvx` [src/services/sync/ChromaMcpManager.ts:4]().

**Troubleshooting:**
*   **Windows Pathing:** On Windows, `uvx.exe` must be invoked directly (no shell) to prevent metacharacter mangling of dependency overrides like `onnxruntime>=1.20` [src/services/sync/ChromaMcpManager.ts:53-60]().
*   **Dependency Preflight:** The worker runs a preflight check to ensure `uvx` is on the effective `PATH` [src/shared/dependency-health.ts:93]().
*   **Zombie Prevention:** To avoid leaking Python processes, `ChromaMcpManager` uses a tree-kill primitive (`killProcessTree`) before every new connection attempt [src/services/sync/ChromaMcpManager.ts:13](), [tests/services/sync/chroma-mcp-manager-singleton.test.ts:49-52]().
*   **Python Dependency Overrides:** `chroma-mcp` has specific Python dependency requirements (e.g., `onnxruntime>=1.20`, `protobuf<7`) to avoid issues like `INVALID_PROTOBUF` or `TypeError: Descriptors cannot be created directly`. These are applied as runtime-only overrides via `uvx --with` [src/services/sync/ChromaMcpManager.ts:45-65]().

**Sources:** [src/services/sync/ChromaMcpManager.ts:4](), [src/services/sync/ChromaMcpManager.ts:13](), [src/services/sync/ChromaMcpManager.ts:19](), [src/services/sync/ChromaMcpManager.ts:45-65](), [src/services/sync/ChromaMcpManager.ts:53-60](), [src/shared/dependency-health.ts:93](), [tests/services/sync/chroma-mcp-manager-singleton.test.ts:49-52]()

### Sync Failures and Data Models

**Symptom:** New observations are in SQLite but cannot be found via semantic search.

**Mechanism:**
Observations are synced to ChromaDB via `ChromaSync` [src/services/worker/DatabaseManager.ts:6](). The data is partitioned into `narrative`, `text`, and `fact` document types [tests/integration/chroma-vector-sync.test.ts:121-142]().

| Field | Chroma Metadata | Source |
| :--- | :--- | :--- |
| `project` | `project` | Scopes search to specific projects [src/services/worker/SearchManager.ts:80-95]() |
| `platform_source` | `platform_source` | Prevents data bleed between different IDEs (e.g., Cursor vs Claude Code) [src/services/worker/SearchManager.ts:91-93]() |
| `merged_into_project` | `merged_into_project` | Used for project merging, ensuring documents are correctly associated with their parent project [tests/services/sync/chroma-merged-project-typed-lookup.test.ts:69-72]() |

**Troubleshooting:**
*   **Backoff:** If a connection fails, the manager enters a 10-second backoff (`RECONNECT_BACKOFF_MS`) [src/services/sync/ChromaMcpManager.ts:35]().
*   **Prewarm Timeout:** Initializing the vector database and embedding models can take time. The default timeout is 120s (`DEFAULT_CHROMA_PREWARM_TIMEOUT_MS`) [src/services/sync/ChromaMcpManager.ts:27](). This can be configured via `CLAUDE_MEM_CHROMA_PREWARM_TIMEOUT_MS` [src/services/sync/ChromaMcpManager.ts:28]().
*   **Chroma Writer Lock:** A lock file (`.claude-mem-chroma-writer.lock`) is used to prevent multiple Chroma instances from writing to the same database simultaneously. If a previous process crashed, this lock might be stale. The system has a grace period (`CHROMA_WRITER_LOCK_UNREADABLE_GRACE_MS`) for unparseable locks [src/services/sync/ChromaMcpManager.ts:36-39]().
*   **Mutation Serialization:** ChromaDB mutations (add, update, delete) are serialized to prevent race conditions and ensure data integrity. The `mutationTail` promise chain ensures mutations are processed in order [src/services/sync/ChromaMcpManager.ts:134](). `maxPendingMutationCalls` limits the number of concurrent mutations [src/services/sync/ChromaMcpManager.ts:137]().

**Sources:** [src/services/sync/ChromaMcpManager.ts:27](), [src/services/sync/ChromaMcpManager.ts:28](), [src/services/sync/ChromaMcpManager.ts:35](), [src/services/sync/ChromaMcpManager.ts:36-39](), [src/services/sync/ChromaMcpManager.ts:134](), [src/services/sync/ChromaMcpManager.ts:137](), [src/services/worker/DatabaseManager.ts:6](), [src/services/worker/SearchManager.ts:80-95](), [tests/integration/chroma-vector-sync.test.ts:121-182](), [tests/services/sync/chroma-merged-project-typed-lookup.test.ts:69-72]()

---

## Troubleshooting Connectivity

The `mcp-server.ts` acts as a bridge between the AI agent and the Worker Service. If tools like `search` or `timeline` fail, check the communication channel.

**System Connectivity Diagram**

```mermaid
sequenceDiagram
    participant Agent as AI Agent (Claude)
    participant MCP as mcp-server.ts
    participant Worker as Worker Service (:37777)
    participant Chroma as chroma-mcp (Subprocess)

    Agent->>MCP: Call Tool: search(query="...")
    MCP->>Worker: POST /api/search (workerHttpRequest)
    Worker->>Chroma: Semantic Query (MCP Protocol)
    Chroma-->>Worker: Vector IDs
    Worker->>Worker: Hydrate from SQLite
    Worker-->>MCP: Search Results JSON
    MCP-->>Agent: Formatted Markdown Table
```

**Diagnostic Steps:**
1.  **Health Check:** Verify the worker is reachable via `GET /api/health` [src/servers/mcp-server.ts:121-129]().
2.  **Protocol Protection:** The MCP server intercepts `console.log` to prevent corrupting the JSON-RPC stream [src/servers/mcp-server.ts:7-9](). Check `stderr` for logs.
3.  **Dependency Health:** Check `DependencyHealthSnapshot` for status of `uvx` and `claude_cli` [src/shared/dependency-health.ts:93]().
4.  **Claude CLI Setup Gate:** If the Claude CLI is not found or misconfigured, the system will enter a `setup_required` state and prevent generator runs until the issue is resolved. It includes a recheck cooldown to avoid immediate retries [tests/worker/claude-setup-gate.test.ts:147-150]().

**Sources:** [src/servers/mcp-server.ts:7-129](), [src/shared/dependency-health.ts:93](), [src/services/sync/ChromaMcpManager.ts:124-135](), [tests/worker/claude-setup-gate.test.ts:147-150]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/public/configuration.mdx](docs/public/configuration.mdx)
- [src/server/runtime/ServerService.ts](src/server/runtime/ServerService.ts)
- [src/services/infrastructure/ProcessManager.ts](src/services/infrastructure/ProcessManager.ts)
- [src/services/sqlite/SessionStore.ts](src/services/sqlite/SessionStore.ts)
- [src/services/telemetry/error-scrub.ts](src/services/telemetry/error-scrub.ts)
- [src/services/worker-service.ts](src/services/worker-service.ts)
- [src/services/worker-shutdown.ts](src/services/worker-shutdown.ts)
- [src/services/worker-types.ts](src/services/worker-types.ts)
- [src/services/worker/SessionManager.ts](src/services/worker/SessionManager.ts)
- [src/services/worker/agents/ResponseProcessor.ts](src/services/worker/agents/ResponseProcessor.ts)
- [src/services/worker/http/routes/SessionRoutes.ts](src/services/worker/http/routes/SessionRoutes.ts)
- [src/services/worker/http/routes/SettingsRoutes.ts](src/services/worker/http/routes/SettingsRoutes.ts)
- [src/shared/SettingsDefaultsManager.ts](src/shared/SettingsDefaultsManager.ts)
- [src/shared/paths.ts](src/shared/paths.ts)
- [src/shared/worker-utils.ts](src/shared/worker-utils.ts)
- [src/ui/viewer/components/ContextSettingsModal.tsx](src/ui/viewer/components/ContextSettingsModal.tsx)
- [src/ui/viewer/constants/settings.ts](src/ui/viewer/constants/settings.ts)
- [src/ui/viewer/hooks/useSettings.ts](src/ui/viewer/hooks/useSettings.ts)
- [src/ui/viewer/types.ts](src/ui/viewer/types.ts)
- [tests/infrastructure/process-manager.test.ts](tests/infrastructure/process-manager.test.ts)
- [tests/infrastructure/windows-hide-regressions.test.ts](tests/infrastructure/windows-hide-regressions.test.ts)
- [tests/shared/worker-utils-version-recycle.test.ts](tests/shared/worker-utils-version-recycle.test.ts)
- [tests/shared/worker-utils-zombie-port.test.ts](tests/shared/worker-utils-zombie-port.test.ts)
- [tests/telemetry/error-scrub.test.ts](tests/telemetry/error-scrub.test.ts)
- [tests/worker/http/routes/settings-routes-claude-code-path.test.ts](tests/worker/http/routes/settings-routes-claude-code-path.test.ts)

</details>



This glossary defines technical terms, jargon, and architectural concepts specific to the `claude-mem` codebase. It serves as a reference for onboarding engineers to understand the relationship between abstract system concepts and their concrete implementations.

## Core Concepts

### Session ID Duality
The system distinguishes between two types of session identifiers to separate the user's interactive experience from the background memory processing.

*   **Content Session ID (`content_session_id`)**: The identifier assigned by the host environment (e.g., Claude Code, Cursor, or Antigravity CLI) to the user's current transcript. It is used to track the conversation flow in the external tool [src/services/worker-types.ts:4-10]().
*   **Memory Session ID (`memory_session_id`)**: A unique UUID generated by `claude-mem` to track the persistent memory state across restarts and different content sessions. This ID is the primary foreign key for observations and summaries [src/services/worker/SessionManager.ts:15-30]().

### Observation
An `Observation` is the fundamental unit of memory. It represents a structured summary of a tool execution or a significant event captured during a session.
*   **Implementation**: Observations include fields for `title`, `narrative`, `facts`, and `concepts` [src/services/worker-types.ts:45-60]().
*   **Deduplication**: Uses content hashing to prevent duplicate storage of identical events, ensuring the memory remains concise [src/services/sqlite/observations/store.ts:1-10]().
*   **Types**: Categorized by `type` (e.g., `discovery`, `bugfix`, `refactor`, `decision`) to allow for specialized filtering and processing [src/services/worker-types.ts:55-55]().

### Lifecycle Hooks
A set of executable scripts triggered by the IDE (Claude Code, Antigravity CLI, etc.) at specific stages of a conversation.
1.  **SessionStart**: Injects context via `MEMORY.md` and ensures the worker is started [src/services/worker-service.ts:16-16]().
2.  **UserPromptSubmit**: Tracks user intent and triggers session initialization [src/services/worker/http/routes/SessionRoutes.ts:26-26]().
3.  **PostToolUse**: Captures the output of tools (Bash, Grep, etc.) and queues them for async processing via `ingestObservation` [src/services/worker/http/routes/SessionRoutes.ts:4-4]().
4.  **SessionEnd/Summary**: Finalizes session notes via summarization and performs cleanup [src/services/worker/session/SessionCompletionHandler.ts:1-10]().

Sources: [src/services/worker-types.ts:1-100](), [src/services/worker/http/routes/SessionRoutes.ts:4-10](), [src/services/worker/SessionManager.ts:15-30](), [src/services/sqlite/observations/store.ts:1-10](), [src/services/worker-service.ts:16-16](), [src/services/worker/session/SessionCompletionHandler.ts:1-10]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Server Beta** | A multi-tenant runtime backed by Postgres and BullMQ for scalable event processing, now consolidated into the main `server` runtime. | [src/server/runtime/ServerService.ts:1-10]() |
| **Progressive Disclosure** | The strategy of providing high-level summaries first, then revealing deeper details (Timeline/Observations) only when relevant to optimize tokens. | [README.md:130-131]() |
| **Claim-Confirm Pattern** | Mechanism where the worker "claims" a pending message from the SQLite queue to process it and "confirm" completion. | [src/services/worker/SessionManager.ts:150-150]() |
| **Orphan Reaper** | A background process that identifies and cleans up subprocesses whose parent sessions have terminated unexpectedly. | [src/supervisor/process-registry.ts:1-10]() |
| **Start-Guard** | A mechanism using PID files and spawn locks to prevent multiple worker instances from running on the same port. | [src/services/worker-service.ts:40-50](), [src/services/infrastructure/ProcessManager.ts:157-162]() |
| **Antigravity CLI** | The successor to Gemini CLI, supported as a first-class host integration for memory persistence. | [src/services/worker-service.ts:78-79]() |
| **cmem-sdk** | A fully in-process capture/compress/search pipeline that operates without an HTTP worker or Redis. | [src/sdk/index.ts:1-10]() |
| **SettingsDefaultsManager** | Manages the default configuration values for the worker, which can be overridden by `settings.json` or environment variables. | [src/shared/SettingsDefaultsManager.ts:1-10]() |
| **WorkerService** | The main entry point and orchestrator for the `claude-mem` worker process, handling HTTP requests, session management, and background tasks. | [src/services/worker-service.ts:1-10]() |
| **SessionManager** | Responsible for managing the lifecycle of active sessions, including initialization, state updates, and message buffering. | [src/services/worker/SessionManager.ts:12-18]() |
| **DatabaseManager** | Provides an interface for interacting with the SQLite database, abstracting schema management and data access. | [src/services/worker/DatabaseManager.ts:1-10]() |
| **ChromaMcpManager** | Manages the ChromaDB vector store, including spawning and communicating with the `chroma-mcp` Python subprocess. | [src/services/worker-service.ts:19-19]() |
| **ProcessManager** | Handles low-level process operations like writing/reading PID files, resolving runtime paths, and managing subprocesses. | [src/services/infrastructure/ProcessManager.ts:1-10]() |
| **SettingsRoutes** | Exposes HTTP API endpoints for retrieving and updating worker configuration settings. | [src/services/worker/http/routes/SettingsRoutes.ts:1-10]() |

Sources: [src/server/runtime/ServerService.ts:1-10](), [README.md:130-131](), [src/services/worker/SessionManager.ts:150-150](), [src/supervisor/process-registry.ts:1-10](), [src/services/worker-service.ts:40-50](), [src/services/infrastructure/ProcessManager.ts:157-162](), [src/services/worker-service.ts:78-79](), [src/sdk/index.ts:1-10](), [src/shared/SettingsDefaultsManager.ts:1-10](), [src/services/worker-service.ts:1-10](), [src/services/worker/SessionManager.ts:12-18](), [src/services/worker/DatabaseManager.ts:1-10](), [src/services/worker-service.ts:19-19](), [src/services/infrastructure/ProcessManager.ts:1-10](), [src/services/worker/http/routes/SettingsRoutes.ts:1-10]()

---

## Architectural Diagrams

### Data Flow: Natural Language Space to Code Entity Space
This diagram illustrates how a user's natural language interaction is transformed into structured code entities and stored in the dual-database architecture.

**Natural Language to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt: 'How did I fix the auth bug?'"]
        ToolOutput["Bash Output: 'Build successful'"]
    end

    subgraph "Code Entity Space"
        UPS[UserPromptSubmitHook]
        PTU[PostToolUseHook]
        PM["PendingMessage (src/services/worker-types.ts)"]
        ObsEntity["Observation (src/services/worker-types.ts)"]
        Vector["ChromaSync (src/services/sync/ChromaSync.ts)"]
    end

    UserPrompt --> UPS
    ToolOutput --> PTU
    UPS -.->|"Trigger Context Injection"| Vector
    PTU -->|"Queue"| PM
    PM -->|"ResponseProcessor.ts"| ObsEntity
    ObsEntity -->|"Sync"| Vector
```
Sources: [src/services/worker/agents/ResponseProcessor.ts:27-46](), [src/services/worker-types.ts:45-60](), [src/services/sync/ChromaSync.ts:58-70]()

### Worker Service Orchestration
The `WorkerService` acts as the central hub, managing the lifecycle of background agents and database operations.

**Worker Component Interactions**
```mermaid
graph LR
    subgraph "WorkerService (src/services/worker-service.ts)"
        SM["SessionManager (src/services/worker/SessionManager.ts)"]
        SR["SessionRoutes (src/services/worker/http/routes/SessionRoutes.ts)"]
        AG["ClaudeProvider / GeminiProvider / OpenRouterProvider"]
        DM["DatabaseManager (src/services/worker/DatabaseManager.ts)"]
        CM["ChromaMcpManager (src/services/sync/ChromaMcpManager.ts)"]
        PM["ProcessManager (src/services/infrastructure/ProcessManager.ts)"]
        SDM["SettingsDefaultsManager (src/shared/SettingsDefaultsManager.ts)"]
    end

    subgraph "Storage Layer"
        SQL["claude-mem.db (SQLite)"]
        Chroma["ChromaDB (chroma/)"]
    end

    SR --> SM
    SM -->|"Orchestrate"| AG
    AG -->|"Query/Write"| DM
    DM --> SQL
    DM --> Chroma
    WorkerService --> CM
    WorkerService --> PM
    WorkerService --> SDM
```
Sources: [src/services/worker-service.ts:77-80](), [src/services/worker/http/routes/SessionRoutes.ts:49-61](), [src/services/worker/DatabaseManager.js:1-10](), [src/services/worker-service.ts:19-19](), [src/services/infrastructure/ProcessManager.ts:1-10](), [src/shared/SettingsDefaultsManager.ts:1-10]()

---

## Implementation Details

### Database Layer
The system uses a dual-database approach for persistence and retrieval:
1.  **SQLite**: Handles structured data, session state, and the message buffer.
    *   **File**: `~/.claude-mem/claude-mem.db` [src/shared/paths.ts:66-66]()
    *   **Key Entities**: `Observation`, `ActiveSession`, `PendingMessage` [src/services/worker-types.ts:5-80]()
    *   **SessionStore**: The primary class for interacting with the SQLite database for session-related data [src/services/sqlite/SessionStore.ts:165-165]().
2.  **ChromaDB**: Handles vector embeddings for semantic search.
    *   **File**: `~/.claude-mem/chroma/` [src/shared/paths.ts:110-110]()
    *   **Integration**: Managed via `ChromaMcpManager` which spawns a Python-based MCP subprocess using `uv` [src/services/worker-service.ts:19-19](), [src/services/sync/ChromaSync.ts:77-81]().

### Process Management
To prevent "zombie" processes and ensure singleton behavior, the system uses a robust infrastructure layer.
*   **PID Management**: Uses `writePidFile` and `readPidFile` to track the worker's status and prevent port conflicts [src/services/infrastructure/ProcessManager.ts:157-162]().
*   **Graceful Shutdown**: Implements `performGracefulShutdown` to ensure telemetry is flushed and PID files are cleaned [src/services/infrastructure/GracefulShutdown.ts:1-10]().
*   **Runtime Resolution**: Automatically detects `bun` and `uv` across different operating systems to manage dependencies like Chroma [src/services/infrastructure/ProcessManager.ts:73-85]().

### Context Generation Pipeline
When a session starts, the system constructs the `MEMORY.md` content to inject historical context.
*   **Pipeline**: Fetches recent observations and summaries → Groups by project → Formats into Markdown → Injects into the session [src/services/worker/FormattingService.ts:1-10]().
*   **Search Strategies**: Uses a `SearchManager` to combine results from SQLite (keyword/filter) and ChromaDB (semantic) [src/services/worker/SearchManager.ts:87-87]().

Sources: [src/services/worker-types.ts](), [src/services/infrastructure/ProcessManager.ts](), [src/services/worker-service.ts](), [src/services/sync/ChromaSync.ts](), [src/services/worker/SearchManager.ts](), [src/shared/paths.ts:66-66](), [src/shared/paths.ts:110-110](), [src/services/sqlite/SessionStore.ts:165-165](), [src/services/infrastructure/GracefulShutdown.ts:1-10](), [src/services/worker/FormattingService.ts:1-10]()