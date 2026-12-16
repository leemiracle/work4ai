<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · page 1 Overview · fetched 2026-11-19 -->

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

