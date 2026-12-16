<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 5 Session Persistence and Viewer · fetched 2026-11-19 -->

# Session Persistence and Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/opencodereview/shared_llmruntime_test.go](cmd/opencodereview/shared_llmruntime_test.go)
- [internal/llmloop/runner_test.go](internal/llmloop/runner_test.go)
- [internal/session/history.go](internal/session/history.go)
- [internal/session/history_test.go](internal/session/history_test.go)
- [internal/session/persist.go](internal/session/persist.go)
- [internal/session/persist_test.go](internal/session/persist_test.go)
- [internal/viewer/store.go](internal/viewer/store.go)

</details>



The **Session Persistence and Viewer** subsystem manages the full lifecycle of code review session data, covering both the real-time recording of LLM interactions during runs and the subsequent browsing and auditing of session history through a local web interface [internal/session/history.go:4-7](), [internal/viewer/store.go:4-7](). Each code review produces a structured log that captures the review's progress, including reasoning steps, tool invocations, and token usage.

---

## Overview of Session Management

Open Code Review (OCR) organizes review data hierarchically to track progress across individual files and subtasks during the review process [internal/session/history.go:4-7](). This structure, combined with robust write-ahead persistence, enables reliable data capture even if the review process is interrupted.

Review data corresponds to three key levels defined in the `internal/session/history.go` package:
1. `SessionHistory` — Represents the entire code review run, tracking global metadata like `RepoDir`, `GitBranch`, `Model`, and `ReviewMode` [internal/session/history.go:41-56]().
2. `FileSession` — Captures activities and record collections related to a single file subtask in the review [internal/session/history.go:84-89]().
3. `TaskRecord` — Records a single LLM request-response cycle, including request messages, LLM responses (`ResponseRecord`), and tool call results (`ToolResultRecord`) [internal/session/history.go:92-101]().

The session writes out these records incrementally as JSONL logs via a thread-safe `jsonlWriter`, ensuring consistent, append-only persistence that accurately reflects session progress [internal/session/persist.go:26-42]().

Persistence Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        RL["ReviewSession"]
        RF["FileReviewSubtask"]
        LI["LLMInteraction"]
    end

    subgraph "Code Entity Space (internal/session)"
        SH["SessionHistory"]
        FS["FileSession"]
        TR["TaskRecord"]
        JW["jsonlWriter"]
    end

    RL -->|"represented by"| SH
    RF -->|"represented by"| FS
    LI -->|"represented by"| TR

    SH -->|"contains"| FS
    FS -->|"contains"| TR
    TR -->|"persisted via"| JW
    JW -->|"writes"| JSONL["session.jsonl files"]
```
Sources: [internal/session/history.go:41-101](), [internal/session/persist.go:26-42]()

For details, see [Session History and JSONL Persistence](#5.1).

Sources: [internal/session/history.go:4-101](), [internal/session/persist.go:26-42]()

---

## Web Viewer (`ocr viewer`)

The `ocr viewer` command launches a local HTTP server that displays the recorded session data through a read-only web interface [internal/viewer/store.go:4-7](). It illuminates the LLM's reasoning, tool calls, and suggestions by scanning session JSONL logs under the user's home directory.

Key operations provided by the viewer layer include:
- Discovering repositories using `DiscoverRepos` [internal/viewer/store.go:44-85]()
- Listing session summaries via `ListSessions` [internal/viewer/store.go:113-149]()
- Reconstructing full session state from JSONL logs via `peekSession` [internal/viewer/store.go:153-217]()

Viewer Architecture Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        R["RepositoryExplorer"]
        S["SessionViewer"]
    end

    subgraph "Code Entity Space (internal/viewer)"
        SR["SessionsRoot"]
        DS["DiscoverRepos"]
        LS["ListSessions"]
        PS["peekSession"]
        SS["StartServer"]
    end

    R -->|"invokes"| DS
    S -->|"invokes"| LS
    DS -->|"scans"| SR
    LS -->|"reads"| SR
    SS -->|"serves via"| PS
```
Sources: [internal/viewer/store.go:28-85](), [internal/viewer/store.go:113-217]()

For details, see [Web Viewer (ocr viewer)](#5.2).

Sources: [internal/viewer/store.go:4-149]()

---

## Summary Table: Persistence vs. Viewer

| Aspect | Persistence Layer (`internal/session`) | Viewer Layer (`internal/viewer`) |
|---|---|---|
| **Goal** | Real-time recording of LLM review steps and tool calls | Retrospective browsing and auditing of review data |
| **Thread Safety** | Uses `sync.Mutex` for concurrent access protection [internal/session/history.go:42]() | Handles concurrent HTTP requests via standard HTTP multiplexers [internal/viewer/store.go:28-35]() |
| **Data Format** | Write-ahead JSON Lines (`.jsonl` files, append-only) | Reconstructed in-memory structs rendered by templates [internal/viewer/store.go:153-217]() |
| **Primary Code Symbol** | `jsonlWriter` for JSONL persistence [internal/session/persist.go:26-42]() | `StartServer()` serving HTTP with host guards |
| **Security** | POSIX file permissions for data protection (`0600` files, `0700` dirs) [internal/session/persist.go:112-117]() | Host-header allowlist validation to mitigate DNS rebinding |

Sources: [internal/session/history.go:42](), [internal/session/persist.go:26-117](), [internal/viewer/store.go:28-217]()

---

## Child Pages
- [Session History and JSONL Persistence](#5.1) — Detailed design of `SessionHistory`, `FileSession`, and `TaskRecord`; write-ahead persistent streaming to JSONL files, repo path encoding, resume logic, and concurrency guarantees.
- [Web Viewer (ocr viewer)](#5.2) — In-depth description of the local HTTP viewer: repository and session discovery, session loading, HTML templates and script assets, security via host-header allowlist, and session export/reconstruction.

---

