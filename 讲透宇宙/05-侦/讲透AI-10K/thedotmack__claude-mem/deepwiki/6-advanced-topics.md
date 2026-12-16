<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · page 6 Advanced Topics · fetched 2026-11-19 -->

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

