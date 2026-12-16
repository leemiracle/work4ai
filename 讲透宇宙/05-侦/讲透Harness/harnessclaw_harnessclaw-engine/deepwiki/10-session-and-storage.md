<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 10 Session and Storage · fetched 2026-11-13 -->

# Session and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/session/manager.go](internal/engine/session/manager.go)
- [internal/engine/session/persist.go](internal/engine/session/persist.go)
- [internal/engine/session/persist_test.go](internal/engine/session/persist_test.go)
- [internal/engine/session/session.go](internal/engine/session/session.go)
- [internal/storage/memory/memory.go](internal/storage/memory/memory.go)
- [internal/storage/sqlite/sqlite.go](internal/storage/sqlite/sqlite.go)
- [internal/storage/sqlite/sqlite_test.go](internal/storage/sqlite/sqlite_test.go)

</details>



This page provides a high-level overview of how the HarnessClaw engine manages conversation state and persistent data. The system distinguishes between **Sessions**, which track the active conversation history and LLM context, and **Tasks**, which represent structured units of work managed by agents.

## Session Lifecycle and Management

The session system is responsible for maintaining the continuity of conversations across multiple turns. Every interaction with the engine occurs within the context of a `Session` [internal/engine/session/session.go:22-44]().

### Session States
Sessions progress through a lifecycle managed by the `session.Manager` [internal/engine/session/manager.go:24-30]():
*   **Active**: The session is currently in memory and being used by an engine loop [internal/engine/session/session.go:15]().
*   **Idle**: The session has not received updates for a duration exceeding `maxIdle` [internal/engine/session/manager.go:30]().
*   **Archived**: The session has been removed from active memory and persisted to the backend [internal/engine/session/session.go:17]().
*   **Terminated**: The session is closed and marked for eventual deletion [internal/engine/session/session.go:18]().

### The Session Manager
The `Manager` acts as the central coordinator for session operations. It handles `GetOrCreate` logic, which attempts to find a session in memory, failing which it searches the persistent `Store` [internal/engine/session/manager.go:45-88](). 

A critical feature of the manager is the **Debounced Persistence** system. To prevent `SQLITE_BUSY` errors caused by rapid mutations (e.g., during LLM streaming), the manager binds each session to a `persistWorker` [internal/engine/session/persist.go:39-48](). This worker coalesces multiple changes within a `persistDebounce` window (500ms) into a single disk write [internal/engine/session/persist.go:11-16]().

For details on the manager implementation and thread-safety, see [Session Management](#10.1).

---

## Storage Backends

The engine abstracts persistence through the `Store` interface [internal/engine/session/manager.go:17-21](). This allows the system to switch between different storage implementations.

| Backend | Purpose | File Reference |
| :--- | :--- | :--- |
| **SQLite** | Primary production storage. Uses WAL mode and a single-connection pool to ensure write serialization [internal/storage/sqlite/sqlite.go:49-79](). | [internal/storage/sqlite/sqlite.go:22-24]() |
| **In-Memory** | Lightweight store used for unit testing. | [internal/storage/memory/memory.go:14-17]() |

### Code Relationship: Session Persistence
The following diagram illustrates how the `Manager` interacts with the `Store` and the debounced `persistWorker`.

**Session Persistence Flow**
```mermaid
graph TD
    subgraph "Session Logic Space"
        Manager["session.Manager"]
        Sess["session.Session"]
        Worker["session.persistWorker"]
    end

    subgraph "Persistence Space"
        StoreInterface["session.Store (Interface)"]
        SQLStore["sqlite.Store"]
    end

    Manager -- "GetOrCreate" --> Sess
    Manager -- "bindOnChange" --> Worker
    Sess -- "AddMessage()" --> Worker : "notify()"
    Worker -- "coalesces updates" --> Worker
    Worker -- "SaveSession()" --> StoreInterface
    StoreInterface -- "implemented by" --> SQLStore
    
    SQLStore -- "db.Exec(INSERT OR REPLACE)" --> DB[("sqlite.db")]
```
Sources: [internal/engine/session/manager.go:17-42](), [internal/engine/session/persist.go:39-75](), [internal/storage/sqlite/sqlite.go:108-151]()

---

## Task Store

The `TaskStore` is a specialized storage layer for the `Task` model. Unlike session history, which is largely linear, tasks represent structured data used by agents to track progress, ownership, and dependencies.

### Task Lifecycle
Tasks move through three primary statuses: `pending`, `in_progress`, and `completed`. They are isolated by `ScopeID`, allowing multiple independent projects or agent teams to operate within the same engine instance without data leakage.

### Integration with Tools
The Task Store is primarily accessed by:
*   **Task Tools**: `TaskCreate`, `TaskUpdate`, and `TaskList` allow L2/L3 agents to manage their own work queues.
*   **Team Tools**: Used by orchestrators to assign tasks to specific sub-agents.

For details on the Task model and scope-based isolation, see [Task Store](#10.2).

---

## Data Model Overview

The following table maps natural language concepts to the specific code entities used for storage and session tracking.

| Concept | Code Entity | Key Fields |
| :--- | :--- | :--- |
| **Conversation History** | `session.Session` | `ID`, `Messages`, `TotalInputTokens`, `TotalOutputTokens` [internal/engine/session/session.go:22-38]() |
| **Persistence Hook** | `onChange` | Callback function triggered on message mutation [internal/engine/session/session.go:43-51]() |
| **Storage Record** | `sessions` table | `id`, `state`, `messages` (JSON), `metadata` (JSON) [internal/storage/sqlite/sqlite.go:88-99]() |
| **Session Listing** | `session.SessionSummary` | `ID`, `MessageCount`, `UpdatedAt`, `ChannelName` [internal/engine/session/session.go:104-112]() |

**Code Entity Mapping**
```mermaid
classDiagram
    class Session {
        +String ID
        +State State
        +Message[] Messages
        +Int TotalInputTokens
        +SetOnChange(fn)
        +AddMessage(msg)
    }
    class Manager {
        +Map active
        +Map workers
        +Store store
        +GetOrCreate()
        +CleanupIdle()
    }
    class persistWorker {
        +chan dirty
        +loop()
        +flush()
    }
    Manager --> Session : "manages"
    Manager --> persistWorker : "spawns per session"
    persistWorker ..> Session : "reads state"
```
Sources: [internal/engine/session/session.go:22-44](), [internal/engine/session/manager.go:24-31](), [internal/engine/session/persist.go:39-48]()

---

## Configuration

Session behavior is governed by the global configuration:
*   **Idle Cleanup**: `CleanupIdle` uses a `maxIdle` duration to archive inactive sessions [internal/engine/session/manager.go:179-213]().
*   **SQLite Optimization**: The backend uses `PRAGMA journal_mode=WAL` and `busy_timeout=5000` to handle concurrent access [internal/storage/sqlite/sqlite.go:63-67]().
*   **Token Tracking**: Sessions track `TotalInputTokens` and `TotalOutputTokens` for usage monitoring [internal/engine/session/session.go:32-33]().

Sources: [internal/engine/session/manager.go:30-41](), [internal/storage/sqlite/sqlite.go:49-79](), [internal/engine/session/session.go:59-71]()

---

