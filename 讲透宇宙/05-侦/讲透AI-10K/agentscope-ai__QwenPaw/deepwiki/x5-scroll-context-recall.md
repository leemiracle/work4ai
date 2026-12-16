<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · extra page Scroll Context & Recall · fetched 2026-11-19 -->

# Scroll Context & Recall

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/qwenpaw/agents/command_handler.py](src/qwenpaw/agents/command_handler.py)
- [src/qwenpaw/agents/context/__init__.py](src/qwenpaw/agents/context/__init__.py)
- [src/qwenpaw/agents/context/scroll/history.py](src/qwenpaw/agents/context/scroll/history.py)
- [src/qwenpaw/agents/context/scroll/manager.py](src/qwenpaw/agents/context/scroll/manager.py)
- [src/qwenpaw/agents/context/scroll/recall_tool.py](src/qwenpaw/agents/context/scroll/recall_tool.py)
- [src/qwenpaw/agents/context/scroll/repl.py](src/qwenpaw/agents/context/scroll/repl.py)
- [src/qwenpaw/agents/context/scroll/sync.py](src/qwenpaw/agents/context/scroll/sync.py)
- [src/qwenpaw/runtime/builder.py](src/qwenpaw/runtime/builder.py)
- [src/qwenpaw/runtime/prompt_contributors.py](src/qwenpaw/runtime/prompt_contributors.py)
- [tests/unit/agents/context/test_history_store.py](tests/unit/agents/context/test_history_store.py)
- [tests/unit/agents/context/test_scroll_first_run.py](tests/unit/agents/context/test_scroll_first_run.py)
- [tests/unit/agents/context/test_scroll_manager.py](tests/unit/agents/context/test_scroll_manager.py)
- [tests/unit/agents/test_command_handler.py](tests/unit/agents/test_command_handler.py)
- [tests/unit/runtime/test_builder_scroll_migration.py](tests/unit/runtime/test_builder_scroll_migration.py)
- [tests/unit/runtime/test_prompt_contributors.py](tests/unit/runtime/test_prompt_contributors.py)
- [website/public/docs/context.en.md](website/public/docs/context.en.md)
- [website/public/docs/context.zh.md](website/public/docs/context.zh.md)

</details>



## Purpose & Scope

Scroll is an injectable context-management strategy that writes live turns to durable conversation history and maintains an eviction index in the active context window. It provides structured and Python-based recall paths into that history. This page covers strategy wiring, durable persistence, eviction bookkeeping, recall tools, cross-turn synchronization, and pressure-driven tool-result folding. `[src/qwenpaw/agents/context/__init__.py:1-11]`, `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`

Sources: `[src/qwenpaw/agents/context/__init__.py:1-11]`, `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`

---

## Natural Language to Code Entity Mapping

Scroll’s conceptual entities map directly to runtime classes and functions: `ScrollContextManager` coordinates durable writes and compression, `HistoryStore` manages the SQLite history store, `EvictionIndex` tracks evicted history ranges, and `recall_history` provides structured querying. `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:45-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`

**Diagram: Scroll concepts mapped to implementation entities**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        WorkingContext["Working context"]
        DurableHistory["Durable conversation history"]
        EvictedContext["Evicted context navigation"]
        OnDemandRecall["On-demand recall"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        ScrollContextManager["ScrollContextManager"]
        HistoryStore["HistoryStore"]
        EvictionIndex["EvictionIndex"]
        RecallHistory["recall_history"]
        MemorySpace["MemorySpace"]
    end
    WorkingContext --> ScrollContextManager
    ScrollContextManager --> HistoryStore
    DurableHistory --> HistoryStore
    EvictedContext --> EvictionIndex
    OnDemandRecall --> RecallHistory
    RecallHistory --> MemorySpace
    MemorySpace --> HistoryStore
```
Sources: `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:45-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`

---

## Scroll Context Strategy Overview

Scroll is opt-in via `build_scroll_components`: it returns `None` when the strategy is not `"scroll"` or no workspace is available, falling back to native context management. When active, it wires a context manager, a Python recall tool (`recall_history_python`), and a structured recall tool (`recall_history`). `[src/qwenpaw/agents/context/__init__.py:1-11]`, `[src/qwenpaw/agents/context/__init__.py:69-77]`, `[src/qwenpaw/agents/context/__init__.py:138-167]`

The write-through strategy persists live turns to durable history immediately. Compression retains the active turn and recent tail, updates a continuation summary, and folds evicted middle turns into an `EvictionIndex`. `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`

**Diagram: Pressure handling and compression pipeline mapped to code entities**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LiveTurn["Live turn enters context"]
        Persist["Persist turn durably"]
        Pressure["Context window pressure"]
        Compress["Keep recent tail and active turn"]
        IndexEvicted["Index evicted middle turns"]
        Preserve["Keep raw history as source"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        OnSave["ScrollContextManager.on_save"]
        HistoryStore["HistoryStore"]
        CompressMethod["ScrollContextManager.compress"]
        ContinuationSummary["ContinuationSummary"]
        EvictionIndex["EvictionIndex"]
        SeqProvenance["_seq_by_id and durable seq"]
    end
    LiveTurn --> OnSave --> HistoryStore --> Persist
    Pressure --> CompressMethod
    CompressMethod --> ContinuationSummary
    CompressMethod --> EvictionIndex
    CompressMethod --> SeqProvenance
    HistoryStore --> Preserve
    EvictionIndex --> IndexEvicted
```
Sources: `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:39-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/manager.py:140-159]`

---

## Strategy Wiring

`build_scroll_components`inspects `agent_config.running.light_context_config`. If configured for scroll, it opens or accepts an existing `HistoryStore`, instantiates `ScrollContextManager`, and binds recall components. `[src/qwenpaw/agents/context/__init__.py:69-77]`, `[src/qwenpaw/agents/context/__init__.py:138-167]`

The Python recall REPL executes model-authored code. Its unsandboxed execution mode is default-deny, requiring both the environment variable `QWENPAW_ALLOW_UNSANDBOXED_RECALL` and the agent configuration flag `allow_unsandboxed`. `[src/qwenpaw/agents/context/__init__.py:37-58]`, `[src/qwenpaw/agents/context/scroll/repl.py:100-115]`

**Diagram: Scroll component wiring and recall boundaries**
```mermaid
flowchart LR
    AgentConfig["agent_config.running.light_context_config"]
    Builder["build_scroll_components"]
    History["HistoryStore"]
    Manager["ScrollContextManager"]
    Structured["recall_history"]
    PythonTool["recall_history_python"]
    MemorySpace["MemorySpace"]
    Sandbox["PolicyGuardedTool sandbox"]
    EnvGate["QWENPAW_ALLOW_UNSANDBOXED_RECALL"]
    AgentConfig --> Builder
    Builder --> History
    Builder --> Manager
    Builder --> Structured
    Builder --> PythonTool
    Structured --> MemorySpace
    PythonTool --> Sandbox
    EnvGate --> PythonTool
```
Sources: `[src/qwenpaw/agents/context/__init__.py:37-58]`, `[src/qwenpaw/agents/context/__init__.py:69-77]`, `[src/qwenpaw/agents/context/__init__.py:138-167]`, `[src/qwenpaw/agents/context/scroll/repl.py:100-115]`

---

## Storage Layout & Durable History

`HistoryStore` provides file-backed storage in SQLite. The `conversation_history` schema mandates `seq`, `session_id`, and `kind`, alongside optional agent data, roles, tool parameters, serialized blocks, metadata, and deduplication keys. `[src/qwenpaw/agents/context/scroll/history.py:1-3]`, `[src/qwenpaw/agents/context/scroll/history.py:32-53]`

`seq` serves as an `INTEGER PRIMARY KEY` alias for `rowid`. Transactions use `BEGIN IMMEDIATE` with contention retry mechanisms (`_retry_contention`) to handle concurrent access across worker and gateway processes. `[src/qwenpaw/agents/context/scroll/history.py:110-152]`, `[src/qwenpaw/agents/context/scroll/history.py:156-177]`

| Element | Role |
|---|---|
| `conversation_history` | Durable table storing turns, messages, and tool outputs. `[src/qwenpaw/agents/context/scroll/history.py:32-53]` |
| `seq` | Autoincrement sequence primary key (`rowid` alias). `[src/qwenpaw/agents/context/scroll/history.py:156-177]` |
| `session_id`, `agent_id` | Partitioning identifiers for conversation lineage. `[src/qwenpaw/agents/context/scroll/history.py:40-52]` |
| `dedup_key` | Idempotency key preventing duplicate appends during migration or resume. `[src/qwenpaw/agents/context/scroll/history.py:40-53]`, `[tests/unit/agents/context/test_history_store.py:212-223]` |
| `created_at` | Timestamp column indexed by `ch_created_at` for time-bounded queries. `[src/qwenpaw/agents/context/scroll/history.py:40-53]`, `[tests/unit/agents/context/test_history_store.py:49-60]` |

Sources: `[src/qwenpaw/agents/context/scroll/history.py:1-3]`, `[src/qwenpaw/agents/context/scroll/history.py:32-53]`, `[src/qwenpaw/agents/context/scroll/history.py:110-177]`, `[tests/unit/agents/context/test_history_store.py:49-60]`, `[tests/unit/agents/context/test_history_store.py:212-223]`, `[src/qwenpaw/agents/context/scroll/manager.py:118-121]`

---

## `ScrollContextManager`

`ScrollContextManager` acts as the strategy implementation managing session bookkeeping, linking live message objects to durable sequence IDs and eviction indices. `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`

| Responsibility | Implementation detail |
|---|---|
| Write-through persistence | `on_save` persists each incoming turn to `HistoryStore`. `[src/qwenpaw/agents/context/scroll/manager.py:8-10]` |
| Compression | `compress` preserves the recent tail and active turn, updates the continuation summary, and indexes evicted middle turns. `[src/qwenpaw/agents/context/scroll/manager.py:10-14]` |
| State Mappings | `_seq_by_id`, `_seq_by_tcid`, `_model_turn_seq`, and `_leaf_by_id` maintain entity linkage. `[src/qwenpaw/agents/context/scroll/manager.py:140-159]` |
| Request Acknowledgements | `_seen_tool_result_ids`, `_seen_thinking_block_ids`, and `_folded_thinking_block_ids` track wire state stability. `[src/qwenpaw/agents/context/scroll/manager.py:128-139]` |

`_FOLD_MARK` and `_RECALL_FOLD_MARK` prevent redundant folding of tool results already transformed into stubs. `[src/qwenpaw/agents/context/scroll/manager.py:55-64]`

Sources: `[src/qwenpaw/agents/context/scroll/manager.py:2-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:55-64]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/manager.py:128-169]`

---

## `EvictionIndex` & Continuation Summary

`EvictionIndex` tracks evicted sequence ranges. It works alongside `ContinuationSummary`, which maintains an ongoing text summary of task state without substituting for exact raw history in `HistoryStore`. `[src/qwenpaw/agents/context/scroll/manager.py:45-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/manager.py:140-159]`

Sources: `[src/qwenpaw/agents/context/scroll/manager.py:8-14]`, `[src/qwenpaw/agents/context/scroll/manager.py:45-49]`, `[src/qwenpaw/agents/context/scroll/manager.py:140-159]`

---

## `MemorySpace` & Recall Tools

`MemorySpace` provides programmatic queries over `HistoryStore`. It is exposed via two mechanisms:
1. **`recall_history`**: A structured, parameterized tool supporting operations such as `expand`, `search`, `recall_tool`, and `days_between`. `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:44-45]`
2. **`recall_history_python`**: An interactive Python REPL binding `ms` (an instance of `MemorySpace`), enabling custom SQL queries and data inspection within a sandboxed environment. `[src/qwenpaw/agents/context/scroll/repl.py:35-74]`, `[src/qwenpaw/agents/context/scroll/repl.py:120-152]`

`RecallLoopGuard` prevents duplicate query repetitions within a single user turn. `[src/qwenpaw/agents/context/scroll/recall_tool.py:44-59]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:189-191]`

**Diagram: Structured recall pipeline**
```mermaid
flowchart LR
    Agent["Agent request"]
    RecallHistory["recall_history"]
    Operations["expand search recall_tool days_between"]
    Fingerprint["_request_fingerprint"]
    LoopGuard["RecallLoopGuard"]
    MemorySpace["MemorySpace"]
    HistoryStore["HistoryStore"]
    SeqRows["conversation_history seq rows"]
    Agent --> RecallHistory
    RecallHistory --> Operations
    Operations --> Fingerprint
    Operations --> LoopGuard
    Operations --> MemorySpace
    MemorySpace --> HistoryStore --> SeqRows
```
Sources: `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:44-59]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:132-191]`, `[src/qwenpaw/agents/context/scroll/repl.py:1-13]`

---

## Cross-Turn Synchronization

Scroll maintains synchronization between active session objects and durable SQLite rows. Mappings like `_seq_by_id`, `_seq_by_tcid`, and `_model_turn_seq` ensure messages and tool outputs map back to correct sequence ranges. `[src/qwenpaw/agents/context/scroll/manager.py:140-159]`

**Diagram: Live-message identity and durable-sequence synchronization**
```mermaid
flowchart LR
    LiveMsg["Live Msg id"]
    PersistedIds["_persisted_ids"]
    SeqById["_seq_by_id"]
    HistoryStore["HistoryStore.append"]
    DurableSeq["conversation_history seq"]
    ToolCallId["tool_call_id"]
    PersistedTcids["_persisted_tcids"]
    SeqByTcid["_seq_by_tcid"]
    ModelTurn["_model_turn_seq and _model_turn_nblk"]
    LeafById["_leaf_by_id"]
    EvictionIndex["EvictionIndex"]
    LiveMsg --> PersistedIds
    LiveMsg --> HistoryStore
    HistoryStore --> DurableSeq
    DurableSeq --> SeqById
    ToolCallId --> PersistedTcids
    ToolCallId --> SeqByTcid
    DurableSeq --> ModelTurn
    LiveMsg --> LeafById --> EvictionIndex
```
Sources: `[src/qwenpaw/agents/context/scroll/manager.py:122-159]`, `[src/qwenpaw/agents/context/scroll/history.py:67-86]`, `[tests/unit/agents/context/test_history_store.py:212-223]`

---

## Tool-Result Folding & Pressure Pipeline

Under context window pressure, Scroll reclaims space by batch-folding completed tool results into lightweight recall stubs using markers like `_FOLD_MARK`. Active turns and recent tool outputs are protected from early pruning. `[src/qwenpaw/agents/context/scroll/manager.py:55-64]`, `[src/qwenpaw/agents/context/scroll/manager.py:128-143]`

Sources: `[src/qwenpaw/agents/context/scroll/manager.py:55-64]`, `[src/qwenpaw/agents/context/scroll/manager.py:90-101]`, `[src/qwenpaw/agents/context/scroll/manager.py:112-117]`, `[src/qwenpaw/agents/context/scroll/manager.py:128-143]`

---

## Key Functions and Classes

| Concept | Code Entity | Role |
|---|---|---|
| Strategy Wiring | `build_scroll_components` | Wires scroll components if selected. `[src/qwenpaw/agents/context/__init__.py:138-167]` |
| Context Manager | `ScrollContextManager` | Coordinates write-through persistence and compression. `[src/qwenpaw/agents/context/scroll/manager.py:81-88]` |
| Durable Store | `HistoryStore` | Manages SQLite conversation history. `[src/qwenpaw/agents/context/scroll/history.py:1-3]` |
| Eviction Index | `EvictionIndex` | Tracks evicted message leaves. `[src/qwenpaw/agents/context/scroll/manager.py:45-49]` |
| Structured Recall | `recall_history` | Parameterized tool for expanding and searching history. `[src/qwenpaw/agents/context/recall_tool.py:1-18]` |
| Python REPL Recall | `recall_history_python` | Sandboxed Python environment for custom recall logic via `MemorySpace`. `[src/qwenpaw/agents/context/repl.py:90-115]` |

Sources: `[src/qwenpaw/agents/context/__init__.py:138-167]`, `[src/qwenpaw/agents/context/scroll/manager.py:81-88]`, `[src/qwenpaw/agents/context/scroll/history.py:1-3]`, `[src/qwenpaw/agents/context/scroll/recall_tool.py:1-18]`, `[src/qwenpaw/agents/context/scroll/repl.py:90-115]`

---

