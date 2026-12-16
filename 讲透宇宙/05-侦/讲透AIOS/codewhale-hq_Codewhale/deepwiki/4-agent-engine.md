<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 4 Agent Engine · fetched 2026-11-16 -->

# Agent Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tests/test_cases_13.rs](crates/tui/src/core/engine/tests/test_cases_13.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/tool_catalog/tests.rs](crates/tui/src/core/engine/tool_catalog/tests.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/todo_snapshot.rs](crates/tui/src/todo_snapshot.rs)
- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)
- [docs/zh_hans/FLEET.md](docs/zh_hans/FLEET.md)
- [docs/zh_hans/SUBAGENTS.md](docs/zh_hans/SUBAGENTS.md)
- [docs/zh_hans/TOOL_LIFECYCLE.md](docs/zh_hans/TOOL_LIFECYCLE.md)

</details>



## Purpose and Scope

The Agent Engine is the core orchestration layer of Codewhale, running as a background task to process AI interactions, manage tool execution, enforce security policies, coordinate subagents, and maintain context boundaries without blocking the Terminal UI (`[crates/tui/src/core/engine.rs:1-9]`). 

As a parent page, this document provides a high-level conceptual overview of the engine subsystems. For granular technical details, implementation specifics, and control flows, refer to the child pages:
- [Turn Loop and Engine Operations](#4.1)
- [Prompts, Context and Compaction](#4.2)
- [Approvals, Policy and Sandboxing](#4.3)
- [Subagents and Delegation](#4.4)
- [Snapshots, Undo and Receipts](#4.5)

---

## High-Level Architecture

The engine bridges natural language user intent from the TUI or headless entrypoints with concrete code entity executions across the workspace.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent[""User Prompt / Intent""]
    end

    subgraph "Code Entity Space"
        EngineStruct[""Engine Struct crates/tui/src/core/engine.rs""]
        TurnLoop[""Turn Loop crates/tui/src/core/engine/turn_loop.rs""]
        SubAgentMgr[""SubAgentManager crates/tui/src/tools/subagent/mod.rs""]
        ExecPolicy[""Exec Policy codewhale_execpolicy""]
    end

    UserIntent --> EngineStruct
    EngineStruct --> TurnLoop
    TurnLoop --> SubAgentMgr
    TurnLoop --> ExecPolicy
```
*Sources: `[crates/tui/src/core/engine.rs:1-15]`, `[crates/tui/src/core/engine/turn_loop.rs:1-10]`, `[crates/tui/src/tools/subagent/mod.rs:1-12]`*

---

## Core Subsystems Overview

### 4.1. Turn Loop and Engine Operations
The engine operates via an asynchronous event loop that processes `Op` messages and emits `Event` objects through bounded channels (`ENGINE_OP_CHANNEL_CAPACITY`) (`[crates/tui/src/core/engine.rs:91]`). The core loop handles request construction, streaming events from language models, tool planning, capacity checkpoints, and loop termination (`[crates/tui/src/core/engine/turn_loop.rs:1-8]`).

For details, see [Turn Loop and Engine Operations](#4.1).

```mermaid
graph TD
    OpInput[""Op Channel""] --> TurnEngine[""Engine::run_turn""]
    TurnEngine --> StreamHandler[""StreamOutcome""]
    StreamHandler --> EventOutput[""Event Channel""]
```
*Sources: `[crates/tui/src/core/engine.rs:80-85]`, `[crates/tui/src/core/engine/turn_loop.rs:132-167]`*

---

### 4.2. Prompts, Context and Compaction
Context management monitors token utilization and context pressure thresholds (`[crates/tui/src/core/engine.rs:106-119]`). When token pressure reaches critical levels, the engine triggers auto-compaction and compaction steps to preserve the survival contract and maintain session viability (`[crates/tui/src/core/engine/turn_loop.rs:8]` ).

For details, see [Prompts, Context and Compaction](#4.2).

*Sources: `[crates/tui/src/core/engine.rs:106-119]`, `[crates/tui/src/core/engine/turn_loop.rs:8]`*

---

### 4.3. Approvals, Policy and Sandboxing
Execution safety relies on an execution policy engine (`codewhale_execpolicy`) and approval modes (`Ask`, `Auto-Review`, `Full Access`) (`[crates/tui/src/core/engine.rs:19]`, `[crates/codewhale_config/src/lib.rs]` ). Tool calls that require higher privileges or workspace mutations pass through sandboxing layers and approval queues.

For details, see [Approvals, Policy and Sandboxing](#4.3).

*Sources: `[crates/tui/src/core/engine.rs:18-20]`, `[crates/tui/src/core/engine.rs:66-67]`*

---

### 4.4. Subagents and Delegation
Delegation is managed by the `SubAgentManager` (`[crates/tui/src/tools/subagent/mod.rs]`), which spawns background workers with filtered toolsets and role-based permissions (`FleetRole`) (`[crates/tui/src/tools/subagent/mod.rs:54-59]`). Subagents inherit workspace context, communicate via mailboxes, and report completions back to the parent turn loop.

For details, see [Subagents and Delegation](#4.4).

```mermaid
graph TD
    ParentTurn[""Parent Turn Loop""] -->|""agent tool""| SubMgr[""SubAgentManager""]
    SubMgr -->|""Spawn Worker""| ChildHost[""Child Engine Host""]
    ChildHost -->|""Completion Inbox""| ParentTurn
```
*Sources: `[crates/tui/src/tools/subagent/mod.rs:54-60]`, `[docs/SUBAGENTS.md:20-30]`*

---

### 4.5. Snapshots, Undo and Receipts
To ensure auditability and recovery, the engine captures workspace snapshots before destructive turns (`WorkspaceSnapshotRef`) (`[crates/tui/src/core/engine.rs:42]`). Post-turn operations record state snapshots, generate execution receipts, and enable turn reversion or transaction undos (`[crates/tui/src/core/engine.rs:88]`).

For details, see [Snapshots, Undo and Receipts](#4.5).

*Sources: `[crates/tui/src/core/engine.rs:42]`, `[crates/tui/src/core/engine.rs:88]`*

---

