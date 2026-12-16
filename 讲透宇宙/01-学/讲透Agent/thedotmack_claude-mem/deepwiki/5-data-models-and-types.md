<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · page 5 Data Models and Types · fetched 2026-11-13 -->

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

