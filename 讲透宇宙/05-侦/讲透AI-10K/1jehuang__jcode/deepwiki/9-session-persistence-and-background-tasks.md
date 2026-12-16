<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 9 Session Persistence and Background Tasks · fetched 2026-11-19 -->

# Session Persistence and Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/tool/session_search_tests.rs](crates/jcode-app-core/src/tool/session_search_tests.rs)
- [crates/jcode-base/src/session.rs](crates/jcode-base/src/session.rs)
- [crates/jcode-base/src/session/journal.rs](crates/jcode-base/src/session/journal.rs)
- [crates/jcode-base/src/session/load_telemetry.rs](crates/jcode-base/src/session/load_telemetry.rs)
- [crates/jcode-base/src/session/persistence.rs](crates/jcode-base/src/session/persistence.rs)
- [crates/jcode-base/src/session/render.rs](crates/jcode-base/src/session/render.rs)
- [crates/jcode-base/src/session_tests/cases.rs](crates/jcode-base/src/session_tests/cases.rs)
- [crates/jcode-session-types/Cargo.toml](crates/jcode-session-types/Cargo.toml)
- [crates/jcode-session-types/src/lib.rs](crates/jcode-session-types/src/lib.rs)

</details>



This section provides an overview of how `jcode` ensures durability of agent conversations and manages background processes that outlive a single user interaction. The architecture relies on a hybrid model of structured JSON snapshots, append-only JSONL journals, and PID-based process tracking to maintain a reliable environment for autonomous tasks.

For detailed technical coverage, refer to the child pages:
- [Session Lifecycle and Journaling](#9.1)
- [Background Tasks and Process Management](#9.2)

## Storage Layout

All persistent files are stored under the `jcode` home directory (`~/.jcode/`). Platform-aware logic handles path resolution and permission hardening to safeguard user data and credentials.

| Path | Description |
| :--- | :--- |
| `~/.jcode/sessions/` | Primary location for session JSON snapshots and `.journal.jsonl` persistence files [crates/jcode-base/src/session/storage_paths.rs:49](). |
| `~/.jcode/state/` | Durable state storage surviving system reboots [crates/jcode-storage/src/lib.rs:173-181](). |
| `~/.jcode/logs/` | Output directory for server and agent logs [crates/jcode-storage/src/lib.rs:159-161](). |
| `~/.jcode/active_pids/` | PID tracking files used to identify active sessions and detect ungraceful terminations [crates/jcode-storage/src/active_pids.rs:12-15](). |
| `~/.jcode/streaming_pids/` | Markers indicating sessions currently streaming model outputs [crates/jcode-storage/src/active_pids.rs:21-23](). |
| `~/.jcode/internal_pids/` | Markers isolating internal or swarm sessions from user-facing UI pickers [crates/jcode-storage/src/active_pids.rs:30-32](). |

Ephemeral state such as Unix sockets resolves via `runtime_dir()`, targeting `$XDG_RUNTIME_DIR` on Linux or `$TMPDIR` on macOS [crates/jcode-storage/src/lib.rs:97-114]().

Sources: [crates/jcode-storage/src/lib.rs:97-181](), [crates/jcode-storage/src/active_pids.rs:1-88](), [crates/jcode-base/src/session.rs:67-71]()

## Session Persistence Model

`jcode` balances speed and crash safety using a hybrid snapshot and journal layout managed by the `Session` struct [crates/jcode-base/src/session.rs:105-161](). 

For full details on session creation, loading, journal replay, corruption recovery, and telemetry tracking, see [Session Lifecycle and Journaling](#9.1).

### Session State Transitions

The `SessionStatus` enum tracks the operational state of a session [crates/jcode-session-types/src/lib.rs:153-167]().

Title: Session Status State Machine
```mermaid
graph TD
    Active["SessionStatus::Active"] -->|"User closes session"| Closed["SessionStatus::Closed"]
    Active -->|"Process terminates"| Crashed["SessionStatus::Crashed"]
    Active -->|"Handoff to new binary"| Reloaded["SessionStatus::Reloaded"]
```
Sources: [crates/jcode-session-types/src/lib.rs:153-167](), [crates/jcode-storage/src/active_pids.rs:1-105]()

### Persistence Flow

This diagram connects disk persistence artifacts to the code modules responsible for writing and recovering them.

Title: Session Persistence Architecture
```mermaid
graph LR
    subgraph "Code Entity Space"
        S["Session [crates/jcode-base/src/session.rs]"]
        JP["replay_journal_lines [crates/jcode-base/src/session/persistence.rs]"]
        SAL["salvage_glued_journal_entries [crates/jcode-base/src/session/persistence.rs]"]
    end

    subgraph "Natural Language Space"
        JSON[".json Snapshot"]
        JSONL[".journal.jsonl"]
    end

    S -->|"Save Full State"| JSON
    S -->|"Append Message"| JSONL
    JSONL -->|"Read by"| JP
    JP -->|"Corrupt lines handled by"| SAL
    SAL -->|"Restores state to"| S
```
Sources: [crates/jcode-base/src/session/persistence.rs:35-169](), [crates/jcode-base/src/session/storage_paths.rs:49]()

## Background Task Management

Long-running background tasks, process recovery, and active PID reconciliation are coordinated via dedicated task managers.

* **Streaming Protection:** A `StreamingGuard` combines disk streaming markers with macOS power assertions to prevent idle sleep while model output streams [crates/jcode-base/src/session.rs:16-31]().
* **Crash Detection:** `detect_crashed_sessions` scans for active PIDs whose parent processes have disappeared [crates/jcode-base/src/session/crash.rs:45-48]().
* **Process Tracking:** Background monitors read directory states to supply data for UI status indicators and CLI commands like `jcode menubar` [src/cli/commands/menubar.rs:1-7]().

For detailed mechanics on process adoption, output capture, and detached task recovery across reloads, see [Background Tasks and Process Management](#9.2).

### Session Presence and Monitoring

This diagram links process monitoring operations to their physical tracking files on disk.

Title: Session Presence and PID Reconciliation
```mermaid
graph LR
    subgraph "Code Entity Space"
        SG["StreamingGuard [crates/jcode-base/src/session.rs]"]
        RAP["register_active_pid [crates/jcode-storage/src/active_pids.rs]"]
        SC["SessionCounts [crates/jcode-storage/src/active_pids.rs]"]
        MB["run_menubar_command [src/cli/commands/menubar.rs]"]
    end

    subgraph "Natural Language Space"
        APD["~/.jcode/active_pids/"]
        SPD["~/.jcode/streaming_pids/"]
        UI["macOS Menu Bar / TUI Status"]
    end

    SG -->|"Creates marker in"| SPD
    RAP -->|"Writes PID to"| APD
    APD -->|"Scanned by"| SC
    SPD -->|"Scanned by"| SC
    SC -->|"Data source for"| MB
    MB -->|"Renders to"| UI
```
Sources: [crates/jcode-storage/src/active_pids.rs:53-162](), [src/cli/commands/menubar.rs:104-134](), [crates/jcode-base/src/session.rs:16-31]()

## History Rendering and Compaction

To maintain responsive performance over extensive transcripts, `jcode` uses windowed rendering for compacted history:

* **Visible Window:** The UI defaults to rendering the last 64 compacted messages (`DEFAULT_VISIBLE_COMPACTED_HISTORY_MESSAGES`) [crates/jcode-base/src/session/render.rs:17-17]().
* **Turn Snapping:** `compacted_history_render_window` aligns truncation boundaries to user turns to preserve conversational continuity [crates/jcode-base/src/session/render.rs:126-164]().
* **Reasoning Display:** History rendering respects `ReasoningDisplayMode`, suppressing historical reasoning blocks during re-renders if configured to `Off` or `Current` [crates/jcode-base/src/session/render.rs:31-50]().

Sources: [crates/jcode-base/src/session/render.rs:1-174](), [crates/jcode-base/src/session/load_telemetry.rs:1-80]()

---

