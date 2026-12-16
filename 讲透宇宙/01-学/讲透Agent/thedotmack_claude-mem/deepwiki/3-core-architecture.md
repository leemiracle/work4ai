<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · page 3 Core Architecture · fetched 2026-11-13 -->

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

