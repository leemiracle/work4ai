<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 8 State Persistence and Rollout · fetched 2026-11-19 -->

# State Persistence and Rollout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/request_processors/thread_goal_processor.rs](codex-rs/app-server/src/request_processors/thread_goal_processor.rs)
- [codex-rs/core/src/context_manager/history.rs](codex-rs/core/src/context_manager/history.rs)
- [codex-rs/core/src/context_manager/history_tests.rs](codex-rs/core/src/context_manager/history_tests.rs)
- [codex-rs/core/src/context_manager/mod.rs](codex-rs/core/src/context_manager/mod.rs)
- [codex-rs/core/src/context_manager/normalize.rs](codex-rs/core/src/context_manager/normalize.rs)
- [codex-rs/core/src/session/rollout_reconstruction_tests.rs](codex-rs/core/src/session/rollout_reconstruction_tests.rs)
- [codex-rs/core/tests/suite/resume_warning.rs](codex-rs/core/tests/suite/resume_warning.rs)
- [codex-rs/core/tests/suite/sqlite_state.rs](codex-rs/core/tests/suite/sqlite_state.rs)
- [codex-rs/rollout/Cargo.toml](codex-rs/rollout/Cargo.toml)
- [codex-rs/rollout/src/compression.rs](codex-rs/rollout/src/compression.rs)
- [codex-rs/rollout/src/compression_tests.rs](codex-rs/rollout/src/compression_tests.rs)
- [codex-rs/rollout/src/lib.rs](codex-rs/rollout/src/lib.rs)
- [codex-rs/rollout/src/metadata_tests.rs](codex-rs/rollout/src/metadata_tests.rs)
- [codex-rs/rollout/src/recorder.rs](codex-rs/rollout/src/recorder.rs)
- [codex-rs/rollout/src/recorder_tests.rs](codex-rs/rollout/src/recorder_tests.rs)
- [codex-rs/rollout/src/search.rs](codex-rs/rollout/src/search.rs)
- [codex-rs/rollout/src/session_index.rs](codex-rs/rollout/src/session_index.rs)
- [codex-rs/rollout/src/session_index_tests.rs](codex-rs/rollout/src/session_index_tests.rs)
- [codex-rs/rollout/src/state_db_tests.rs](codex-rs/rollout/src/state_db_tests.rs)
- [codex-rs/rollout/src/tests.rs](codex-rs/rollout/src/tests.rs)
- [codex-rs/state/Cargo.toml](codex-rs/state/Cargo.toml)
- [codex-rs/state/migrations/0002_logs.sql](codex-rs/state/migrations/0002_logs.sql)
- [codex-rs/state/migrations/0010_logs_process_id.sql](codex-rs/state/migrations/0010_logs_process_id.sql)
- [codex-rs/state/migrations/0023_drop_logs.sql](codex-rs/state/migrations/0023_drop_logs.sql)
- [codex-rs/state/src/bin/logs_client.rs](codex-rs/state/src/bin/logs_client.rs)
- [codex-rs/state/src/extract.rs](codex-rs/state/src/extract.rs)
- [codex-rs/state/src/lib.rs](codex-rs/state/src/lib.rs)
- [codex-rs/state/src/log_db.rs](codex-rs/state/src/log_db.rs)
- [codex-rs/state/src/log_db_filter_tests.rs](codex-rs/state/src/log_db_filter_tests.rs)
- [codex-rs/state/src/model/log.rs](codex-rs/state/src/model/log.rs)
- [codex-rs/state/src/model/memories.rs](codex-rs/state/src/model/memories.rs)
- [codex-rs/state/src/model/mod.rs](codex-rs/state/src/model/mod.rs)
- [codex-rs/state/src/model/thread_metadata.rs](codex-rs/state/src/model/thread_metadata.rs)
- [codex-rs/state/src/runtime.rs](codex-rs/state/src/runtime.rs)
- [codex-rs/state/src/runtime/agent_jobs.rs](codex-rs/state/src/runtime/agent_jobs.rs)
- [codex-rs/state/src/runtime/backfill.rs](codex-rs/state/src/runtime/backfill.rs)
- [codex-rs/state/src/runtime/goals.rs](codex-rs/state/src/runtime/goals.rs)
- [codex-rs/state/src/runtime/logs.rs](codex-rs/state/src/runtime/logs.rs)
- [codex-rs/state/src/runtime/memories.rs](codex-rs/state/src/runtime/memories.rs)
- [codex-rs/state/src/runtime/test_support.rs](codex-rs/state/src/runtime/test_support.rs)
- [codex-rs/state/src/runtime/threads.rs](codex-rs/state/src/runtime/threads.rs)
- [codex-rs/thread-store/src/local/search_threads.rs](codex-rs/thread-store/src/local/search_threads.rs)

</details>



State persistence in Open Interpreter is divided into two primary mechanisms: the **Rollout Store**, which provides a durable, append-only transaction log of every conversation event, and the **SQLite State Runtime**, which maintains a searchable index of thread metadata, system logs, memories, and goals.

## High-Level Architecture

The system ensures that even if the SQLite index is deleted, the full conversation state can be reconstructed from the raw rollout files. The `StateRuntime` coordinates the extraction of metadata from these rollouts into relational tables.

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level persistence concepts map to the underlying Rust implementation.

**Persistence Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Conversation History"]
        B["System Logs"]
        C["Agent Goals"]
        D["Long-term Memories"]
    end

    subgraph "Code Entity Space"
        A --> E["RolloutItem (.jsonl)"]
        B --> F["LogDbLayer (SQLite)"]
        C --> G["GoalStore (SQLite)"]
        D --> H["MemoryStore (SQLite)"]
        
        E --> I["codex_rollout::recorder::RolloutRecorder"]
        F --> J["codex_state::log_db::LogDbLayer"]
        G --> K["codex_state::runtime::goals::GoalStore"]
        H --> L["codex_state::runtime::memories::MemoryStore"]
    end
    
    I -- "reconstructs" --> M["CodexThread"]
    J -- "manages" --> N["StateRuntime"]
    K -- "manages" --> N
    L -- "manages" --> N
```
**Sources:** [codex-rs/state/src/lib.rs:1-6](), [codex-rs/state/src/runtime.rs:156-165](), [codex-rs/rollout/src/recorder.rs:77-82]()

---

## SQLite State Runtime
The `StateRuntime` is the central coordinator for persistent metadata. It manages four distinct SQLite database files located in the `codex_home` directory:
1.  **`state_5.sqlite`**: Contains `threads` metadata and `thread_spawn_edges` [codex-rs/state/src/runtime.rs:115-121]().
2.  **`logs_2.sqlite`**: A high-volume database dedicated to system tracing to prevent lock contention with the main state [codex-rs/state/src/runtime.rs:123-129]().
3.  **`goals_1.sqlite`**: Stores agent objectives and goal accounting [codex-rs/state/src/runtime.rs:131-137]().
4.  **`memories_1.sqlite`**: Stores `stage1_outputs` and memory pipeline jobs [codex-rs/state/src/runtime.rs:139-145]().

### Core Responsibilities
*   **Migrations**: Automatically handles schema updates via specific migrators for each DB kind (e.g., `runtime_state_migrator`) [codex-rs/state/src/runtime.rs:197-200]().
*   **Thread Indexing**: Extracts summaries from rollouts using `apply_rollout_item` to populate the `threads` table for fast listing and filtering [codex-rs/state/src/extract.rs:15-33]().
*   **Log Ingestion**: Uses `LogDbLayer` to capture `tracing` events and batch-insert them into the logs database [codex-rs/state/src/log_db.rs:104-107]().
*   **Memory Management**: Orchestrates `memory_stage1` and `memory_consolidate_global` jobs to build a searchable knowledge base from conversation history [codex-rs/state/src/runtime/memories.rs:18-20]().

For details, see [SQLite State Runtime](#8.1).

**Sources:** [codex-rs/state/src/runtime.rs:147-165](), [codex-rs/state/src/lib.rs:97-100](), [codex-rs/state/src/log_db.rs:122-138]()

---

## Rollout Recording and Session Resume
Every thread is backed by a `.jsonl` rollout file. This file is the "source of truth" for the conversation.

### The Rollout Pipeline
When a session runs, the `RolloutRecorder` appends `RolloutItem` entries to the file [codex-rs/rollout/src/recorder.rs:77-82](). These items include:
*   **`EventMsg`**: UI events, user messages, and assistant responses [codex-rs/state/src/extract.rs:99-100]().
*   **`TurnContext`**: Snapshots of the environment, including `cwd`, `model`, and `sandbox_policy` [codex-rs/state/src/extract.rs:88-97]().
*   **`SessionMeta`**: Static metadata like the `agent_nickname` and `cli_version` [codex-rs/state/src/extract.rs:59-86]().

### Resume and Fork
*   **Resume**: Re-reads the `.jsonl` file to reconstruct the `CodexThread` state. It warns the user if the current configuration (e.g., the model) differs from the context stored in the rollout [codex-rs/core/tests/suite/resume_warning.rs:87-130]().
*   **Fork**: Creates a new rollout file by copying the history of an existing thread up to a specific point, allowing for branching conversations. The `RolloutRecorderParams` handle both `Create` and `Resume` scenarios [codex-rs/rollout/src/recorder.rs:85-104]().

For details, see [Rollout Recording and Session Resume](#8.2).

**Sources:** [codex-rs/state/src/extract.rs:15-29](), [codex-rs/rollout/src/recorder.rs:1-15](), [codex-rs/core/tests/suite/resume_warning.rs:55-84]()

---

## Persistence Workflow Diagram

This diagram shows the flow of data from a running `CodexThread` into both the append-only rollout and the indexed SQLite state.

**Data Flow Architecture**
```mermaid
sequenceDiagram
    participant T as CodexThread
    participant R as RolloutRecorder
    participant S as StateRuntime (SQLite)
    participant L as LogDbLayer

    T->>R: Emit RolloutItem
    R->>R: Append to .jsonl
    R->>S: apply_rollout_item()
    S->>S: Update "threads" table
    
    Note over T,L: Background Logging
    T->>L: tracing::event!()
    L->>L: Batch LogEntry (LOG_BATCH_SIZE=128)
    L->>S: Insert into "logs_2.sqlite"
```
**Sources:** [codex-rs/state/src/extract.rs:15-33](), [codex-rs/state/src/log_db.rs:49-51](), [codex-rs/state/src/log_db.rs:122-138]()

## Summary of State Tables

| Table | Database File | Purpose |
| :--- | :--- | :--- |
| `threads` | `state_5.sqlite` | Searchable metadata (title, model, tokens, dates) [codex-rs/state/src/runtime/threads.rs:9-40](). |
| `thread_spawn_edges` | `state_5.sqlite` | Parent-child relationships for multi-agent threads [codex-rs/state/src/runtime/threads.rs:81-105](). |
| `jobs` | `memories_1.sqlite` | Background task queue for memory extraction stages [codex-rs/state/src/runtime/memories.rs:111-128](). |
| `stage1_outputs` | `memories_1.sqlite` | Processed memories extracted from rollouts [codex-rs/state/src/runtime/memories.rs:68-81](). |
| `logs` | `logs_2.sqlite` | System-wide trace events and debug logs [codex-rs/state/src/log_db.rs:1-7](). |

**Sources:** [codex-rs/state/src/runtime.rs:115-145](), [codex-rs/state/src/runtime/memories.rs:18-20](), [codex-rs/state/src/runtime/threads.rs:81-86]()

---

