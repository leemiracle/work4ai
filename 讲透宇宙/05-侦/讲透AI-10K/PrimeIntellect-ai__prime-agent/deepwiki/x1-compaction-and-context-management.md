<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · extra page Compaction and Context Management · fetched 2026-11-19 -->

# Compaction and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-core/src/session/manager/queries.rs](crates/pa-core/src/session/manager/queries.rs)
- [crates/pa-core/src/session_engine/branch_summarization.rs](crates/pa-core/src/session_engine/branch_summarization.rs)
- [crates/pa-core/src/session_engine/compact_session.rs](crates/pa-core/src/session_engine/compact_session.rs)
- [crates/pa-core/src/session_engine/compact_session/tests.rs](crates/pa-core/src/session_engine/compact_session/tests.rs)
- [crates/pa-core/src/session_engine/compact_session/tests/execute_compaction.rs](crates/pa-core/src/session_engine/compact_session/tests/execute_compaction.rs)
- [crates/pa-core/src/session_engine/compaction.rs](crates/pa-core/src/session_engine/compaction.rs)
- [crates/pa-core/src/session_engine/compaction_arms.rs](crates/pa-core/src/session_engine/compaction_arms.rs)
- [crates/pa-core/src/session_engine/compaction_exec.rs](crates/pa-core/src/session_engine/compaction_exec.rs)
- [crates/pa-core/src/session_engine/compaction_outcome_tests.rs](crates/pa-core/src/session_engine/compaction_outcome_tests.rs)
- [crates/pa-core/src/session_engine/compaction_threshold_tests.rs](crates/pa-core/src/session_engine/compaction_threshold_tests.rs)
- [crates/pa-core/src/session_engine/compaction_unblocked_tests.rs](crates/pa-core/src/session_engine/compaction_unblocked_tests.rs)
- [crates/pa-core/src/session_engine/messages.rs](crates/pa-core/src/session_engine/messages.rs)
- [crates/pa-core/src/session_engine/refine.rs](crates/pa-core/src/session_engine/refine.rs)
- [crates/pa-core/src/session_engine/semantic_edges.rs](crates/pa-core/src/session_engine/semantic_edges.rs)
- [crates/pa-core/src/session_engine/semantic_edges/tests.rs](crates/pa-core/src/session_engine/semantic_edges/tests.rs)
- [crates/pa-core/tests/compaction_transport.rs](crates/pa-core/tests/compaction_transport.rs)
- [crates/pa-daemon/src/agent_engine/tests/goal.rs](crates/pa-daemon/src/agent_engine/tests/goal.rs)
- [crates/pa-daemon/src/overflow_compaction.rs](crates/pa-daemon/src/overflow_compaction.rs)
- [crates/pa-daemon/tests/compaction_outcome_e2e.rs](crates/pa-daemon/tests/compaction_outcome_e2e.rs)
- [crates/pa-daemon/tests/rlm_children_delete_e2e.rs](crates/pa-daemon/tests/rlm_children_delete_e2e.rs)
- [crates/pa-types/src/ai/mod.rs](crates/pa-types/src/ai/mod.rs)
- [crates/pa-types/src/ai/thinking_levels.rs](crates/pa-types/src/ai/thinking_levels.rs)
- [scripts/check_refine_request_headers.py](scripts/check_refine_request_headers.py)

</details>



This leaf page details the context management system in Prime Agent, which handles long-running sessions exceeding Large Language Model (LLM) context windows. It covers auto-compaction trigger logic, the cut-point and split-turn algorithms, manual `/compact` execution, branch summarization, the `CompactionEntry` data structure, harness digests, semantic edges, and side questions (`/btw`).

## Overview and Scope

Prime Agent uses multiple complementary mechanisms to manage context windows, preserve vital state across summarization boundaries, and enable rapid tree navigation and temporary side threads.

| Mechanism | Trigger / Entry Point | Purpose |
|:---|:---|:---|
| **Auto-Compaction** | Context exceeds `contextWindow - reserveTokens` threshold during `agentLoop`. | Summarizes older conversation history into a compact narrative while keeping recent turns intact. |
| **Manual Compaction** | User command `/compact [instructions]`. | Forcibly triggers history summarization, accepting custom prompt instructions to focus preservation. |
| **Branch Summarization** | Tree navigation via `/tree` or branching APIs. | Summarizes abandoned branch history when switching session paths, ensuring context isn't lost. |
| **Side Questions (`/btw`)** | User invocation of `/btw` in the TUI (`startSideQuestion`). | Clones current conversation state into a transient thread to answer questions without mutating main session history. |

Sources: [crates/pa-core/src/session_engine/mod.rs:10-11](), [crates/pa-core/src/session_engine/branch_summarization.rs:1-1](), [crates/pa-core/src/session_engine/side_question.rs:1-1]()

---

## Auto-Compaction Threshold Logic and Cut-Point Algorithm

Auto-compaction evaluates context size at turn boundaries via `AgentSession::auto_compaction_due` [crates/pa-core/src/session_engine/compaction_arms.rs:26-47](). When the active token count breaches the calculated threshold using `compaction::compaction_threshold` [crates/pa-core/src/session_engine/compaction.rs:160-170](), the session invokes the compaction pipeline.

### Threshold Evaluation and Cut-Point Selection
- **Trigger Check**: `AgentSession::auto_compaction_due` converts session messages and evaluates `compaction::threshold_compaction_due` against the model's `contextWindow` and `request_output_budget` [crates/pa-core/src/session_engine/compaction_arms.rs:26-47]().
- **Cut Point Resolution**: `prepare_attempt` acquires session locks, inspecting retained entries via `SessionManager::retained_entries` to locate the message boundary (`first_kept_entry`) separating historical messages from active messages [crates/pa-core/src/session_engine/compact_session.rs:149-157]().
- **Safety Filtration**: `message_from_entry` filters out `ToolResult` blocks and raw harness state elements from summarizer input [crates/pa-core/src/session_engine/compact_session.rs:65-97]().

Title: "Bridge: Natural Language Space to Code Entity Space - Auto-Compaction Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space: Session Turn Boundary"
        NL1["Turn ends or token limit approached"] --> NL2["Check if session context is overweight"]
    end

    subgraph "Code Entity Space: pa-core/src/session_engine"
        NL2 --> ACD["AgentSession::auto_compaction_due()"]
        ACD --> TCD["compaction::threshold_compaction_due()"]
        TCD --> CT["compaction::compaction_threshold()"]
        CT --> PA["compact_session::prepare_attempt()"]
        PA --> FCP["compaction::find_cut_point()"]
    end

    Sources: [crates/pa-core/src/session_engine/compaction_arms.rs:26-47](), [crates/pa-core/src/session_engine/compaction.rs:160-170](), [crates/pa-core/src/session_engine/compact_session.rs:65-157]()
```

Sources: [crates/pa-core/src/session_engine/compaction_arms.rs:26-47](), [crates/pa-core/src/session_engine/compaction.rs:160-170](), [crates/pa-core/src/session_engine/compact_session.rs:65-157]()

---

## Summarization Execution and File Tracking

The compaction execution layer (`compaction_exec.rs`) compiles conversation slices and invokes model completions via `pa-ai`.

### Summarizer Request Assembly and Delivery
- **Prompt Construction**: `build_summarization_request` combines conversation chunks, previous summaries, recent state anchors, and custom instructions into a structured prompt [crates/pa-core/src/session_engine/compaction_exec.rs:44-79]().
- **Model Call Execution**: `complete_summary_call` dispatches requests through `pa_ai::complete_simple`, returning a `SummarySlice` containing usage stats, summary text, and truncation flags [crates/pa-core/src/session_engine/compaction_exec.rs:143-161]().
- **Outcome Persistence**: The run produces a `CompactRun` struct containing the result, duration, and optional kernel state updates (`ipython_state`) [crates/pa-core/src/session_engine/compact_session.rs:108-118]().

Title: "Bridge: Natural Language Space to Code Entity Space - Summarization & LLM Facade"
```mermaid
graph TD
    subgraph "Natural Language Space: Summarizing History"
        NLS1["Format historical blocks into prompt"] --> NLS2["Stream deltas or request complete summary"]
    end

    subgraph "Code Entity Space: pa-core/src/session_engine"
        NLS2 --> BSR["compaction_exec::build_summarization_request()"]
        BSR --> CSC["compaction_exec::complete_summary_call()"]
        CSC --> SS["compaction_exec::SummarySlice"]
        SS --> CR["compact_session::CompactRun"]
    end

    subgraph "Code Entity Space: pa-ai"
        CSC --> AI["pa_ai::complete_simple()"]
    end

    Sources: [crates/pa-core/src/session_engine/compaction_exec.rs:44-79](), [crates/pa-core/src/session_engine/compaction_exec.rs:143-161](), [crates/pa-core/src/session_engine/compact_session.rs:108-118]()
```

Sources: [crates/pa-core/src/session_engine/compaction_exec.rs:44-79](), [crates/pa-core/src/session_engine/compaction_exec.rs:143-161](), [crates/pa-core/src/session_engine/compact_session.rs:108-118]()

---

## CompactionEntry Format and Outcomes

Compaction entries and auxiliary failure notices are persisted directly in the JSONL session stream via `SessionManager` [crates/pa-core/src/session/manager/mod.rs:1-1]().

### Unsuccessful Compactions and Disclosure Rows
When a compaction run fails or is skipped, `create_compaction_outcome_message` generates a durable user-facing disclosure row (`compaction_outcome`) with reason tags (e.g. `threshold`, `overflow`, `requested`) and outcome states (`skipped`, `cancelled`, `failed`) [crates/pa-core/src/session_engine/messages.rs:54-96](), [crates/pa-core/src/session_engine/messages.rs:152-162](). `convert_to_llm` explicitly drops these records so they never bloat or contaminate the model's context window [crates/pa-core/src/session_engine/messages.rs:149-152]().

Sources: [crates/pa-core/src/session_engine/messages.rs:54-96](), [crates/pa-core/src/session_engine/messages.rs:149-162]()

---

## Branch Summarization

When navigating away from an active branch (e.g., via `/tree`), branch summarization preserves the abandoned path's context [crates/pa-core/src/session_engine/branch_summarization.rs:1-12]().

### Implementation Mechanics
- **Path Collection**: `collect_entries_for_branch_summary` traverses entry trees to find the common ancestor between the old leaf and the target branch point [crates/pa-core/src/session_engine/branch_summarization.rs:66-102]().
- **Entry Preparation**: `prepare_branch_entries` aggregates cumulative file operations (`FileOperations`) and structures messages under a token budget [crates/pa-core/src/session_engine/branch_summarization.rs:152-178]().

Title: "Branch Summarization Pipeline"
```mermaid
graph TD
    subgraph "crates/pa-core/src/session_engine/branch_summarization"
        CEF["collect_entries_for_branch_summary()"] --> PBE["prepare_branch_entries()"]
        PBE --> GME["get_message_from_entry()"]
        GME --> SER["serialize_conversation()"]
        SER --> CMP["complete_summary_call()"]
    end

    Sources: [crates/pa-core/src/session_engine/branch_summarization.rs:66-178]()
```

Sources: [crates/pa-core/src/session_engine/branch_summarization.rs:1-178]()

---

## Semantic Edges

Semantic edges provide a durable, append-only log of model-request events for each session, threading them onto the wire and through child spawns [crates/pa-core/src/session_engine/semantic_edges.rs:1-19]().

### Ledger Structure and Events
The `SemanticEdgeLedgerEvent` enum defines structured telemetry events including `SessionRegistered`, `RequestStarted`, `RequestFinished`, `RequestFailed`, `CompactionBegun`, `CompactionFinished`, `ChildReturned`, and `ChildCancelled` [crates/pa-core/src/session_engine/semantic_edges.rs:78-131](). 
- **Ledger Path Resolution**: `semantic_edge_ledger_path` determines the storage location inside the RLM or session artifact directories for `semantic-edges.jsonl` [crates/pa-core/src/session_engine/semantic_edges.rs:139-146]().
- **Wire Headers**: `model_request_headers` injects `X-ACP-Model-Request-ID` and `Idempotency-Key` headers into outgoing requests [crates/pa-core/src/session_engine/semantic_edges.rs:167-175]().

Title: "Semantic Edge Ledger Flow"
```mermaid
graph TD
    subgraph "crates/pa-core/src/session_engine/semantic_edges"
        SER["SemanticEdgeRecorder::open()"] --> SEPA["semantic_edge_ledger_path()"]
        SEPA --> RE["ledger::read_events()"]
        RE --> LGR["SemanticEdgeLedgerEvent"]
        LGR --> MRH["model_request_headers()"]
    end

    Sources: [crates/pa-core/src/session_engine/semantic_edges.rs:78-175]()
```

Sources: [crates/pa-core/src/session_engine/semantic_edges.rs:1-175]()

---

## Session Window Caching

The session window cache provides disposable, generation-certified snapshots of session windows to optimize performance and reduce redundant file reads [crates/pa-core/src/session/window_cache.rs:1-1]().

### Cache Structure and Operations
- **Snapshot Representation**: The `Snapshot` struct preserves metadata (`version`, `generation`, `header`, `start`, `leaf`, `thinking`, `model`) [crates/pa-core/src/session/window_cache.rs:65-96]().
- **Generation Tracking**: The `Generation` struct validates file metadata freshness (length, device, inode, modification times) [crates/pa-core/src/session/window_cache.rs:11-19]().
- **Atomic Persistence**: The `save` function writes snapshots to temporary files before atomically renaming them to `.window-cache.json` sidecar paths [crates/pa-core/src/session/window_cache.rs:139-156]().

Title: "Session Window Cache Flow"
```mermaid
graph TD
    subgraph "crates/pa-core/src/session/window_cache"
        LS["load()"] --> LM["live_snapshots() (in-memory)"]
        LM -- "Cache Hit" --> V["Validate Snapshot generation"]
        LM -- "Cache Miss" --> RFS["Read from .window-cache.json"]
        RFS --> V
        V -- "Valid" --> RT["Return Snapshot"]
        V -- "Invalid" --> RN["Remove from cache, return None"]

        SV["save()"] --> TW["Write to .window-cache-{uuid}.tmp"]
        TW --> FL["Flush file"]
        FL --> RNM["Rename to .window-cache.json"]
    end

    Sources: [crates/pa-core/src/session/window_cache.rs:11-156]()
```

Sources: [crates/pa-core/src/session/window_cache.rs:1-181]()

---

