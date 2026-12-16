<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · extra page Rollout Persistence and Replay · fetched 2026-11-13 -->

# Rollout Persistence and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/request_processors/rollout.rs](codex-rs/app-server/src/request_processors/rollout.rs)
- [codex-rs/app-server/src/request_processors/thread_delete.rs](codex-rs/app-server/src/request_processors/thread_delete.rs)
- [codex-rs/app-server/tests/suite/conversation_summary.rs](codex-rs/app-server/tests/suite/conversation_summary.rs)
- [codex-rs/app-server/tests/suite/v2/remote_thread_store.rs](codex-rs/app-server/tests/suite/v2/remote_thread_store.rs)
- [codex-rs/app-server/tests/suite/v2/thread_delete.rs](codex-rs/app-server/tests/suite/v2/thread_delete.rs)
- [codex-rs/app-server/tests/suite/v2/thread_list.rs](codex-rs/app-server/tests/suite/v2/thread_list.rs)
- [codex-rs/app-server/tests/suite/v2/thread_read.rs](codex-rs/app-server/tests/suite/v2/thread_read.rs)
- [codex-rs/app-server/tests/suite/v2/thread_timeline.rs](codex-rs/app-server/tests/suite/v2/thread_timeline.rs)
- [codex-rs/app-server/tests/suite/v2/thread_unarchive.rs](codex-rs/app-server/tests/suite/v2/thread_unarchive.rs)
- [codex-rs/rollout-trace/Cargo.toml](codex-rs/rollout-trace/Cargo.toml)
- [codex-rs/rollout-trace/src/compaction.rs](codex-rs/rollout-trace/src/compaction.rs)
- [codex-rs/rollout-trace/src/inference.rs](codex-rs/rollout-trace/src/inference.rs)
- [codex-rs/rollout-trace/src/lib.rs](codex-rs/rollout-trace/src/lib.rs)
- [codex-rs/rollout-trace/src/mcp.rs](codex-rs/rollout-trace/src/mcp.rs)
- [codex-rs/rollout-trace/src/model/conversation.rs](codex-rs/rollout-trace/src/model/conversation.rs)
- [codex-rs/rollout-trace/src/model/mod.rs](codex-rs/rollout-trace/src/model/mod.rs)
- [codex-rs/rollout-trace/src/model/runtime.rs](codex-rs/rollout-trace/src/model/runtime.rs)
- [codex-rs/rollout-trace/src/protocol_event.rs](codex-rs/rollout-trace/src/protocol_event.rs)
- [codex-rs/rollout-trace/src/raw_event.rs](codex-rs/rollout-trace/src/raw_event.rs)
- [codex-rs/rollout-trace/src/reducer/acceptance_tests.rs](codex-rs/rollout-trace/src/reducer/acceptance_tests.rs)
- [codex-rs/rollout-trace/src/reducer/code_cell.rs](codex-rs/rollout-trace/src/reducer/code_cell.rs)
- [codex-rs/rollout-trace/src/reducer/code_cell_tests.rs](codex-rs/rollout-trace/src/reducer/code_cell_tests.rs)
- [codex-rs/rollout-trace/src/reducer/conversation.rs](codex-rs/rollout-trace/src/reducer/conversation.rs)
- [codex-rs/rollout-trace/src/reducer/conversation/normalize.rs](codex-rs/rollout-trace/src/reducer/conversation/normalize.rs)
- [codex-rs/rollout-trace/src/reducer/conversation_tests.rs](codex-rs/rollout-trace/src/reducer/conversation_tests.rs)
- [codex-rs/rollout-trace/src/reducer/inference_tests.rs](codex-rs/rollout-trace/src/reducer/inference_tests.rs)
- [codex-rs/rollout-trace/src/reducer/mod.rs](codex-rs/rollout-trace/src/reducer/mod.rs)
- [codex-rs/rollout-trace/src/reducer/thread.rs](codex-rs/rollout-trace/src/reducer/thread.rs)
- [codex-rs/rollout-trace/src/reducer/tool.rs](codex-rs/rollout-trace/src/reducer/tool.rs)
- [codex-rs/rollout-trace/src/reducer/tool/agents.rs](codex-rs/rollout-trace/src/reducer/tool/agents.rs)
- [codex-rs/rollout-trace/src/reducer/tool/agents_tests.rs](codex-rs/rollout-trace/src/reducer/tool/agents_tests.rs)
- [codex-rs/rollout-trace/src/reducer/tool/terminal.rs](codex-rs/rollout-trace/src/reducer/tool/terminal.rs)
- [codex-rs/rollout-trace/src/reducer/tool/terminal_tests.rs](codex-rs/rollout-trace/src/reducer/tool/terminal_tests.rs)
- [codex-rs/rollout-trace/src/thread.rs](codex-rs/rollout-trace/src/thread.rs)
- [codex-rs/rollout-trace/src/thread_tests.rs](codex-rs/rollout-trace/src/thread_tests.rs)
- [codex-rs/rollout-trace/src/writer.rs](codex-rs/rollout-trace/src/writer.rs)
- [codex-rs/rollout/Cargo.toml](codex-rs/rollout/Cargo.toml)
- [codex-rs/rollout/src/compression.rs](codex-rs/rollout/src/compression.rs)
- [codex-rs/rollout/src/compression/error_metrics.rs](codex-rs/rollout/src/compression/error_metrics.rs)
- [codex-rs/rollout/src/compression/read_metrics.rs](codex-rs/rollout/src/compression/read_metrics.rs)
- [codex-rs/rollout/src/compression_tests.rs](codex-rs/rollout/src/compression_tests.rs)
- [codex-rs/rollout/src/lib.rs](codex-rs/rollout/src/lib.rs)
- [codex-rs/rollout/src/list.rs](codex-rs/rollout/src/list.rs)
- [codex-rs/rollout/src/metadata.rs](codex-rs/rollout/src/metadata.rs)
- [codex-rs/rollout/src/metadata_tests.rs](codex-rs/rollout/src/metadata_tests.rs)
- [codex-rs/rollout/src/ordinal.rs](codex-rs/rollout/src/ordinal.rs)
- [codex-rs/rollout/src/policy.rs](codex-rs/rollout/src/policy.rs)
- [codex-rs/rollout/src/recorder.rs](codex-rs/rollout/src/recorder.rs)
- [codex-rs/rollout/src/recorder_tests.rs](codex-rs/rollout/src/recorder_tests.rs)
- [codex-rs/rollout/src/rollout_reference_index.rs](codex-rs/rollout/src/rollout_reference_index.rs)
- [codex-rs/rollout/src/rollout_reference_index_tests.rs](codex-rs/rollout/src/rollout_reference_index_tests.rs)
- [codex-rs/rollout/src/search.rs](codex-rs/rollout/src/search.rs)
- [codex-rs/rollout/src/search_tests.rs](codex-rs/rollout/src/search_tests.rs)
- [codex-rs/rollout/src/session_index.rs](codex-rs/rollout/src/session_index.rs)
- [codex-rs/rollout/src/session_index_tests.rs](codex-rs/rollout/src/session_index_tests.rs)
- [codex-rs/rollout/src/state_db.rs](codex-rs/rollout/src/state_db.rs)
- [codex-rs/rollout/src/state_db_tests.rs](codex-rs/rollout/src/state_db_tests.rs)
- [codex-rs/rollout/src/tests.rs](codex-rs/rollout/src/tests.rs)
- [codex-rs/state/src/extract.rs](codex-rs/state/src/extract.rs)
- [codex-rs/state/src/model/thread_metadata.rs](codex-rs/state/src/model/thread_metadata.rs)
- [codex-rs/state/src/runtime/test_support.rs](codex-rs/state/src/runtime/test_support.rs)
- [codex-rs/state/src/runtime/thread_read_state.rs](codex-rs/state/src/runtime/thread_read_state.rs)
- [codex-rs/state/src/runtime/thread_read_state_tests.rs](codex-rs/state/src/runtime/thread_read_state_tests.rs)
- [codex-rs/state/src/runtime/threads.rs](codex-rs/state/src/runtime/threads.rs)
- [codex-rs/thread-store/Cargo.toml](codex-rs/thread-store/Cargo.toml)
- [codex-rs/thread-store/src/in_memory.rs](codex-rs/thread-store/src/in_memory.rs)
- [codex-rs/thread-store/src/lib.rs](codex-rs/thread-store/src/lib.rs)
- [codex-rs/thread-store/src/live_thread.rs](codex-rs/thread-store/src/live_thread.rs)
- [codex-rs/thread-store/src/local/archive_thread.rs](codex-rs/thread-store/src/local/archive_thread.rs)
- [codex-rs/thread-store/src/local/compression_writer_tests.rs](codex-rs/thread-store/src/local/compression_writer_tests.rs)
- [codex-rs/thread-store/src/local/delete_thread.rs](codex-rs/thread-store/src/local/delete_thread.rs)
- [codex-rs/thread-store/src/local/helpers.rs](codex-rs/thread-store/src/local/helpers.rs)
- [codex-rs/thread-store/src/local/list_threads.rs](codex-rs/thread-store/src/local/list_threads.rs)
- [codex-rs/thread-store/src/local/live_writer.rs](codex-rs/thread-store/src/local/live_writer.rs)
- [codex-rs/thread-store/src/local/mod.rs](codex-rs/thread-store/src/local/mod.rs)
- [codex-rs/thread-store/src/local/model_context.rs](codex-rs/thread-store/src/local/model_context.rs)
- [codex-rs/thread-store/src/local/model_context_tests.rs](codex-rs/thread-store/src/local/model_context_tests.rs)
- [codex-rs/thread-store/src/local/paginated_fork.rs](codex-rs/thread-store/src/local/paginated_fork.rs)
- [codex-rs/thread-store/src/local/pending_thread_metadata_tests.rs](codex-rs/thread-store/src/local/pending_thread_metadata_tests.rs)
- [codex-rs/thread-store/src/local/read_thread.rs](codex-rs/thread-store/src/local/read_thread.rs)
- [codex-rs/thread-store/src/local/revert_thread.rs](codex-rs/thread-store/src/local/revert_thread.rs)
- [codex-rs/thread-store/src/local/revert_thread_tests.rs](codex-rs/thread-store/src/local/revert_thread_tests.rs)
- [codex-rs/thread-store/src/local/rollout_lineage.rs](codex-rs/thread-store/src/local/rollout_lineage.rs)
- [codex-rs/thread-store/src/local/rollout_lineage/ancestor_reads.rs](codex-rs/thread-store/src/local/rollout_lineage/ancestor_reads.rs)
- [codex-rs/thread-store/src/local/rollout_lineage_tests.rs](codex-rs/thread-store/src/local/rollout_lineage_tests.rs)
- [codex-rs/thread-store/src/local/search_threads.rs](codex-rs/thread-store/src/local/search_threads.rs)
- [codex-rs/thread-store/src/local/thread_history.rs](codex-rs/thread-store/src/local/thread_history.rs)
- [codex-rs/thread-store/src/local/thread_history/read.rs](codex-rs/thread-store/src/local/thread_history/read.rs)
- [codex-rs/thread-store/src/local/thread_history/read_tests.rs](codex-rs/thread-store/src/local/thread_history/read_tests.rs)
- [codex-rs/thread-store/src/local/thread_history/search.rs](codex-rs/thread-store/src/local/thread_history/search.rs)
- [codex-rs/thread-store/src/local/thread_history/segment_paging.rs](codex-rs/thread-store/src/local/thread_history/segment_paging.rs)
- [codex-rs/thread-store/src/local/thread_history/turn_lookup.rs](codex-rs/thread-store/src/local/thread_history/turn_lookup.rs)
- [codex-rs/thread-store/src/local/thread_history_materialization.rs](codex-rs/thread-store/src/local/thread_history_materialization.rs)
- [codex-rs/thread-store/src/local/thread_history_materialization_pipeline.rs](codex-rs/thread-store/src/local/thread_history_materialization_pipeline.rs)
- [codex-rs/thread-store/src/local/thread_history_materialization_tests.rs](codex-rs/thread-store/src/local/thread_history_materialization_tests.rs)
- [codex-rs/thread-store/src/local/unarchive_thread.rs](codex-rs/thread-store/src/local/unarchive_thread.rs)
- [codex-rs/thread-store/src/local/update_thread_metadata.rs](codex-rs/thread-store/src/local/update_thread_metadata.rs)
- [codex-rs/thread-store/src/store.rs](codex-rs/thread-store/src/store.rs)
- [codex-rs/thread-store/src/thread_metadata_sync.rs](codex-rs/thread-store/src/thread_metadata_sync.rs)
- [codex-rs/thread-store/src/types.rs](codex-rs/thread-store/src/types.rs)

</details>



## Purpose and Scope

This document describes the rollout persistence and replay subsystem in Codex. It details the rollout file format, event persistence filters, session resumption and reconstruction, the responsibilities of the `rollout` and `rollout-trace` crates, and thread history materialization handled by `LocalThreadStore`. These components ensure conversation histories and session states are durably recorded, efficiently indexed in SQLite, and safely replayed for resumption or diagnostics.

---

## Rollout File Format

Codex persists conversation history and session metadata in **rollout files**, which are structured as JSON Lines (JSONL) documents. Each line encodes a `RolloutLine` wrapping a `RolloutItem` [codex-rs/rollout/src/lib.rs:54-76]().

- **Storage layout:** Rollout files are organized hierarchically by date under the sessions directory:  
  `~/.codex/sessions/YYYY/MM/DD/rollout-TIMESTAMP-UUID.jsonl`  
  This layout is managed by the rollout subsystem, primarily through `RolloutRecorder`, which writes session records asynchronously [codex-rs/rollout/src/recorder.rs:77-87]().

### RolloutLine Structure

```rust
pub struct RolloutLine {
    pub timestamp: String,          // RFC3339 timestamp, e.g. "2026-07-09T00:00:00Z"
    pub ordinal: Option<u64>,       // Optional monotonic sequence number within the rollout
    pub item: RolloutItem,          // The payload item representing an event or metadata
}
```

- Each record contains an exact timestamp and a monotonic ordinal to maintain a stable, ordered sequence within a session file [codex-rs/rollout/src/lib.rs:54-76]().
- The `RolloutItem` enum captures all persisted records: metadata, events, model responses, compacted summaries, and tool interactions [codex-rs/rollout/src/lib.rs:29-41]().

### Compression and Materialization

- Cold or inactive rollout files are compressed using Zstandard (`.jsonl.zst`) to minimize storage footprint [codex-rs/rollout/src/compression.rs:26]().
- When an active session requires appending new items to a compressed rollout, Codex transparently **materializes** (decompresses) the file back into plain `.jsonl` format [codex-rs/rollout/src/compression.rs:99-112]().
- Line readers handle both compressed and plain files interchangeably, applying brief retries on `NotFound` errors during representation transitions [codex-rs/rollout/src/compression.rs:67-81]().

Sources:
- [codex-rs/rollout/src/recorder.rs:77-87]()
- [codex-rs/rollout/src/lib.rs:29-41]()
- [codex-rs/rollout/src/lib.rs:54-76]()
- [codex-rs/rollout/src/compression.rs:26]()
- [codex-rs/rollout/src/compression.rs:67-81]()
- [codex-rs/rollout/src/compression.rs:99-112]()

---

## RolloutItem Types and Metadata Extraction

`RolloutItem` variants interact with thread metadata differently:

| Variant | Description | Thread Metadata Effect |
| :--- | :--- | :--- |
| `SessionMeta` | Session-level info describing thread IDs, source, and git state | Updates thread metadata in SQLite and in-memory structures [codex-rs/state/src/extract.rs:85-127]() |
| `TurnContext` | Turn environment and model configuration snapshot | Updates model, sandbox policy, and reasoning effort [codex-rs/state/src/extract.rs:129-138]() |
| `EventMsg` | Protocol events (`UserMessage`, `TokenCount`, `ThreadGoalUpdated`, etc.) | Mutates token counts, previews, or thread goals [codex-rs/state/src/extract.rs:139-162]() |
| `ResponseItem` | Tool execution or model output items | Does *not* update SQLite metadata directly [codex-rs/state/src/extract.rs:54-83]() |
| `Compacted`, `WorldState`, etc. | Compaction summaries, background state records | No direct metadata effect [codex-rs/state/src/extract.rs:54-83]() |

The function `apply_rollout_item` interprets these variants and mutates an in-memory `ThreadMetadata` structure, keeping persistent state synchronized with recorded history [codex-rs/state/src/extract.rs:28-51]().

Sources:
- [codex-rs/state/src/extract.rs:28-51]()
- [codex-rs/state/src/extract.rs:54-83]()
- [codex-rs/state/src/extract.rs:85-162]()

---

## Rollout Persistence Filters

To prevent unnecessary database growth and keep history concise:

- The predicate function `rollout_item_affects_thread_metadata` identifies which rollout items mutate persistent thread metadata (e.g., `SessionMeta`, `TurnContext`, and specific `EventMsg` variants) [codex-rs/state/src/extract.rs:54-83]().
- The rollout crate only persists canonical items to disk, filtering transient or redundant events [codex-rs/rollout/src/lib.rs:152-156]().
- Token usage events (`TokenCount`) update token counters tracked per thread [codex-rs/state/src/extract.rs:141-146]().

Sources:
- [codex-rs/state/src/extract.rs:54-83]()
- [codex-rs/state/src/extract.rs:141-146]()
- [codex-rs/rollout/src/lib.rs:152-156]()

---

## RolloutRecorder Architecture

The `RolloutRecorder` provides an asynchronous, background writer interface for persisting rollout items, decoupling the execution loop from disk I/O [codex-rs/rollout/src/recorder.rs:83-87]().

- It communicates via an asynchronous channel using `tokio::sync::mpsc::Sender<RolloutCmd>` [codex-rs/rollout/src/recorder.rs:84]().
- Handled commands include `AddItems(Vec<RolloutItem>)`, `Persist`, `Flush`, `Shutdown`, and `Discard` [codex-rs/rollout/src/recorder.rs:127-145]().
- `RolloutWriterTask` owns the background task handle and tracks terminal failure states [codex-rs/rollout/src/recorder.rs:148-191]().

### Diagram: RolloutRecorder Data Flow (Code Entity Space)

```mermaid
graph TB
    subgraph "Agent Core"
        CodexCore["codex_core::Session"]
    end

    subgraph "Rollout Crate [codex_rollout]"
        Recorder["codex_rollout::RolloutRecorder"]
        CmdSender["tokio::sync::mpsc::Sender<RolloutCmd>"]
        WriterTask["codex_rollout::RolloutWriterTask"]
    end

    subgraph "Filesystem"
        JsonlFile["sessions/YYYY/MM/DD/rollout-*.jsonl"]
    end

    CodexCore -->|"record_canonical_items()"| Recorder
    Recorder -->|"enqueue RolloutCmd::AddItems"| CmdSender
    CmdSender --> WriterTask
    WriterTask -->|"writes lines asynchronously"| JsonlFile
```

Sources:
- [codex-rs/rollout/src/recorder.rs:83-191]()

---

## Session Metadata and SQLite Indexing

Thread metadata is simultaneously indexed in an SQLite database managed by `StateRuntime` [codex-rs/state/src/runtime/threads.rs:12-72]().

- Metadata fields include thread creation and update timestamps, rollout paths, model identifiers, sandbox policies, originators, and archival status [codex-rs/state/src/runtime/threads.rs:13-63]().
- Rollout items affecting metadata trigger transactional updates to the SQLite index for fast queries and thread listing operations [codex-rs/state/src/extract.rs:54-83]().
- Spawn edges and parent-child relationships between primary threads and sub-agents are recorded in dedicated SQLite tables [codex-rs/state/src/runtime/threads.rs:154-178]().

Sources:
- [codex-rs/state/src/extract.rs:54-83]()
- [codex-rs/state/src/runtime/threads.rs:12-72]()
- [codex-rs/state/src/runtime/threads.rs:154-178]()

---

## Session Resumption and Replay

Codex supports resuming existing sessions via `ResumeThreadParams` [codex-rs/thread-store/src/types.rs:124-141]().

- `ResumeThreadParams` specifies the `thread_id`, optional known `rollout_path`, previously loaded replay history, and persistence metadata [codex-rs/thread-store/src/types.rs:126-141]().
- When resumed, the store verifies history revisions and reopens the rollout writer under proper synchronization locks.

Sources:
- [codex-rs/thread-store/src/types.rs:124-141]()

---

## Rollout-Tracing and Diagnostics

The rollout ecosystem provides diagnostic and indexing utilities:

- `ReverseJsonlScanner` scans rollout JSONL files backward to inspect recent events without reading entire files [codex-rs/rollout/src/lib.rs:160-161]().
- Full-text search helpers (`search_rollout_paths`, `search_rollout_matches`) facilitate historical event investigation [codex-rs/rollout/src/lib.rs:163-165]().
- `RolloutMaintenanceGuard` coordinates exclusive access for background tasks like compression and archiving to prevent race conditions [codex-rs/rollout/src/lib.rs:141-142]().

Sources:
- [codex-rs/rollout/src/lib.rs:141-142]()
- [codex-rs/rollout/src/lib.rs:160-165]()

---

## Thread-Store History Materialization

`LocalThreadStore` implements durable thread persistence by combining JSONL rollout files and SQLite indexes [codex-rs/thread-store/src/local/mod.rs:135-147]().

- Live appends write to canonical JSONL history while derived metadata updates are applied to SQLite via `update_thread_metadata` [codex-rs/thread-store/src/local/mod.rs:142-147]().
- `read_thread` merges SQLite metadata with rollout history to reconstruct thread state when full history is requested [codex-rs/thread-store/src/local/read_thread.rs:32-109]().

### Diagram: Thread-Store Materialization (Code Entity Space)

```mermaid
graph LR
    subgraph "Thread Store [codex_thread_store::local]"
        Store["codex_thread_store::LocalThreadStore"]
        WriterLocks["codex_rollout::WriterLockCoordinator"]
        Recorder["codex_rollout::RolloutRecorder"]
    end

    subgraph "State DB [codex_state]"
        Runtime["codex_state::StateRuntime"]
        DbHandle["codex_rollout::StateDbHandle"]
    end

    subgraph "Filesystem"
        Jsonl["rollout-UUID.jsonl"]
    end

    Store --> WriterLocks
    Store --> Recorder
    Store --> DbHandle
    Recorder --> Jsonl
    DbHandle --> Runtime
    Store -->|"read_thread() merges"| Jsonl & Runtime
```

Sources:
- [codex-rs/thread-store/src/local/mod.rs:135-155]()
- [codex-rs/thread-store/src/local/read_thread.rs:32-137]()

---

