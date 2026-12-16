<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/generate_star_history.py](.github/scripts/generate_star_history.py)
- [.github/workflows/update-star-history.yml](.github/workflows/update-star-history.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [OAUTH.md](OAUTH.md)
- [README.md](README.md)
- [changelog/index.json](changelog/index.json)
- [changelog/v0.81.3.json](changelog/v0.81.3.json)
- [changelog/v0.81.4.json](changelog/v0.81.4.json)
- [changelog/v0.81.5.json](changelog/v0.81.5.json)
- [changelog/v0.81.6.json](changelog/v0.81.6.json)
- [changelog/v0.81.7.json](changelog/v0.81.7.json)
- [changelog/v0.82.0.json](changelog/v0.82.0.json)
- [changelog/v0.83.0.json](changelog/v0.83.0.json)
- [changelog/v0.84.0.json](changelog/v0.84.0.json)
- [crates/jcode-app-core/Cargo.toml](crates/jcode-app-core/Cargo.toml)
- [crates/jcode-base/Cargo.toml](crates/jcode-base/Cargo.toml)
- [crates/jcode-base/src/lib.rs](crates/jcode-base/src/lib.rs)
- [crates/jcode-tui/Cargo.toml](crates/jcode-tui/Cargo.toml)
- [crates/jcode-tui/src/tui/app.rs](crates/jcode-tui/src/tui/app.rs)
- [crates/jcode-tui/src/tui/app/commands_review.rs](crates/jcode-tui/src/tui/app/commands_review.rs)
- [crates/jcode-tui/src/tui/app/input.rs](crates/jcode-tui/src/tui/app/input.rs)
- [crates/jcode-tui/src/tui/app/local.rs](crates/jcode-tui/src/tui/app/local.rs)
- [crates/jcode-tui/src/tui/app/remote.rs](crates/jcode-tui/src/tui/app/remote.rs)
- [crates/jcode-tui/src/tui/app/remote/server_events.rs](crates/jcode-tui/src/tui/app/remote/server_events.rs)
- [crates/jcode-tui/src/tui/app/state_ui.rs](crates/jcode-tui/src/tui/app/state_ui.rs)
- [crates/jcode-tui/src/tui/app/tests.rs](crates/jcode-tui/src/tui/app/tests.rs)
- [crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs](crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle.rs](crates/jcode-tui/src/tui/app/tui_lifecycle.rs)
- [crates/jcode-tui/src/tui/app/tui_state.rs](crates/jcode-tui/src/tui/app/tui_state.rs)
- [crates/jcode-tui/src/tui/mod.rs](crates/jcode-tui/src/tui/mod.rs)
- [docs/images/star-history.svg](docs/images/star-history.svg)
- [scripts/bench_headless_memory.py](scripts/bench_headless_memory.py)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This wiki page defines codebase-specific terms, architectural jargon, abbreviations, and domain concepts used throughout the `jcode` workspace. It bridges high-level natural language concepts to specific Rust types, traits, modules, and file paths across crates such as `jcode-agent-runtime`, `jcode-app-core`, `jcode-tui`, and `jcode-harness-api`.

Sources: [Cargo.toml:1-93](), [src/lib.rs:1-1]()

---

## Core Architectural Jargon

### Harness
The stable, versioned external boundary and control harness for `jcode`. It exposes a programmatic interface allowing external drivers, IDE integrations, and SDKs to manage session execution.
*   **Implementation**: Defined in `crates/jcode-harness-api` and served via `crates/jcode-harness-api-server` [Cargo.toml:31-32](). Executable binary entry point is at `src/bin/harness.rs` [Cargo.toml:108-109]().

### Swarm
A multi-agent coordination architecture enabling multiple distinct session instances to cooperate asynchronously across a repository using shared plans and communication channels.
*   **Implementation**: Core state machines and DAG management reside in `crates/jcode-swarm-core` [Cargo.toml:39]() and `crates/jcode-plan` [Cargo.toml:37]().

### Ambient Mode
A background runner and adaptive scheduler that executes proactive background checks, reminders, and low-priority task maintenance without requiring active human prompt entry.
*   **Implementation**: Types and scheduling logic are structured in `crates/jcode-ambient-types` [Cargo.toml:16]() and the background runner handle.

### Canary Build
A self-development detection mechanism used during hot-reload sequences and self-dev loops to test build integrity before promoting binaries or swapping process images via `exec`.
*   **Implementation**: Managed via `crates/jcode-build-support` [Cargo.toml:25]() and the selfdev tool registry modules.

### NDJSON Envelope
The newline-delimited JSON framing format used for wire protocol serialization in communication between clients, SDKs, and the harness API server.
*   **Implementation**: Structs like `ClientFrame` and `ServerFrame` are defined in `crates/jcode-harness-api` [Cargo.toml:31]() and `crates/jcode-protocol` [Cargo.toml:40]().

### Diagram: Natural Language to Code Entities (Architecture)
This diagram maps high-level architectural terms to their concrete code locations.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Harness["Harness API"]
        NL_Swarm["Swarm Coordination"]
        NL_Ambient["Ambient Runner"]
        NL_Canary["Canary Build"]
    end

    subgraph "Code_Entity_Space"
        CE_Harness["src/bin/harness.rs"] --> CE_HarnessApi["crates/jcode-harness-api"]
        CE_Swarm["crates/jcode-swarm-core"] --> CE_Plan["crates/jcode-plan"]
        CE_Ambient["crates/jcode-ambient-types"] --> CE_Runner["AmbientRunnerHandle"]
        CE_Canary["crates/jcode-build-support"] --> CE_SelfDev["SelfdevBuildQueue"]
    end

    NL_Harness --> CE_Harness
    NL_Swarm --> CE_Swarm
    NL_Ambient --> CE_Ambient
    NL_Canary --> CE_Canary
```
Sources: [Cargo.toml:16-40](), [Cargo.toml:108-109]()

---

## Runtime and Execution Concepts

### Auto-Poke
An automated trigger mechanism that evaluates quality-gate observations or background tool completion events and injects follow-up nudges or prompts into the agent turn queue.
*   **Implementation**: Handled across task state managers and productivity reporting subsystems in `crates/jcode-productivity-core` [Cargo.toml:38]().

### Interleave
A runtime state where secondary prompt inputs, system notifications, or soft interrupts are queued and woven into the active agent message stream between turn boundaries.
*   **Implementation**: Managed in the TUI application state via `interleave_message` and queue structures [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-157]().

### KV Cache Baseline
A cryptographic signature and metric snapshot of prompt components (system instructions, tool schemas, static prefix messages) used to track prefix stability and detect cache invalidations across LLM API calls.
*   **Implementation**: Defined by `KvCacheBaseline` and `KvCacheRequestSignature` structs in the TUI app layer [crates/jcode-tui/src/tui/app.rs:204-221]().

### Gate Observation
Structured validation records produced by quality gates (such as test suites or linter checks) attached to task execution states to inform the agent's progress and trigger auto-pokes.
*   **Implementation**: Managed via task types in `crates/jcode-task-types` [Cargo.toml:74]() and runtime observation handlers.

### Diagram: Natural Language to Code Entities (Runtime State)
This diagram links runtime execution concepts to their concrete types and modules.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_AutoPoke["Auto-Poke Digest"]
        NL_Interleave["Interleave Queue"]
        NL_KvCache["KV Cache Baseline"]
        NL_GateObs["Gate Observation"]
    end

    subgraph "Code_Entity_Space"
        CE_Productivity["crates/jcode-productivity-core"]
        CE_AppLifecycle["crates/jcode-tui/src/tui/app/tui_lifecycle.rs"]
        CE_KvCache["KvCacheBaseline"]
        CE_TaskTypes["crates/jcode-task-types"]
    end

    NL_AutoPoke --> CE_Productivity
    NL_Interleave --> CE_AppLifecycle
    NL_KvCache --> CE_KvCache
    NL_GateObs --> CE_TaskTypes
```
Sources: [Cargo.toml:38](), [Cargo.toml:74](), [crates/jcode-tui/src/tui/app.rs:204-221](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-157]()

---

## Tools and Inspection Utilities

### Agentgrep
A high-performance structural code search utility integrated as a specialized tool for searching patterns and syntax across codebases.
*   **Implementation**: Integrated via external dependency crate `agentgrep` [Cargo.lock:32-42]() and invoked through tool execution registries.

### Jev
An auxiliary voice intent and speech-processing integration module supporting dictation and streaming audio capture.
*   **Implementation**: Handled in the CLI auxiliary command space and dictation UI modules [crates/jcode-tui/src/tui/app.rs:1-167]().

### Handterm
A terminal scroll and interactive management wrapper that bridges native terminal emulator scrolling and input streams with ratatui viewport rendering.
*   **Implementation**: Implemented across `handterm_native_scroll.rs` and related terminal layout helpers [crates/jcode-tui/src/tui/app.rs:79]().

Sources: [Cargo.lock:32-42](), [crates/jcode-tui/src/tui/app.rs:1-167](), [crates/jcode-tui/src/tui/app.rs:79]()

---

## UI State and Rendering Jargon

### Body Cache
A memoized cache of prepared and wrapped message blocks in the TUI rendering pipeline designed to avoid redundant line-wrapping calculations during high-frequency streaming updates.
*   **Implementation**: Managed within the TUI rendering pipeline and `PreparedMessages` modules [crates/jcode-tui/src/tui/app.rs:1-167]().

### Tail-Follow
A viewport locking mechanism in the TUI chat window that automatically tracks new streaming output at the bottom of the transcript unless the user manually scrolls upward.
*   **Implementation**: Implemented in view layout and scrolling state logic within `crates/jcode-tui` [Cargo.toml:14]().

Sources: [Cargo.toml:14](), [crates/jcode-tui/src/tui/app.rs:1-167]()

---

## Quick Reference Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent** | Core state machine managing conversation loops and tool execution. | `crates/jcode-agent-runtime` [Cargo.toml:11]() |
| **Ambient** | Background runner for proactive reminders and maintenance tasks. | `crates/jcode-ambient-types` [Cargo.toml:16]() |
| **Auto-Poke** | Automated injection of follow-up prompts based on gate observations. | `crates/jcode-productivity-core` [Cargo.toml:38]() |
| **Body Cache** | Memoized cache of wrapped message blocks for efficient rendering. | `crates/jcode-tui` [Cargo.toml:14]() |
| **Canary** | Build check mechanism used prior to hot-reloading binaries. | `crates/jcode-build-support` [Cargo.toml:25]() |
| **Harness** | Versioned external API server and client control envelope. | `crates/jcode-harness-api` [Cargo.toml:31]() |
| **Interleave** | Queue mechanism for weaving secondary inputs into an active turn. | `crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-157`() |
| **Jev** | Voice intent and dictation capture subsystem. | `crates/jcode-tui` [crates/jcode-tui/src/tui/app.rs:1-167]() |
| **KV Baseline** | Signature tracking prefix consistency for LLM prompt caching. | `App` struct [crates/jcode-tui/src/tui/app.rs:204-221]() |
| **NDJSON** | Newline-delimited JSON wire protocol framing format. | `crates/jcode-protocol` [Cargo.toml:40]() |
| **Swarm** | Multi-agent collaboration system using shared plans. | `crates/jcode-swarm-core` [Cargo.toml:39]() |
| **Tail-Follow** | Viewport autoscroll mode tracking incoming message streams. | `crates/jcode-tui` [Cargo.toml:14]() |

Sources: [Cargo.toml:11-40](), [crates/jcode-tui/src/tui/app.rs:1-167](), [crates/jcode-tui/src/tui/app.rs:204-221](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-157]()