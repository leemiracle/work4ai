<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page SessionStore Operations · fetched 2026-11-13 -->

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

