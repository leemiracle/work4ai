<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Schema and Migrations · fetched 2026-11-19 -->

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

