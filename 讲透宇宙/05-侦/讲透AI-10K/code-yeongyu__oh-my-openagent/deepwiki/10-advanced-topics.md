<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 10 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [changes.md](changes.md)
- [package.json](package.json)
- [packages/omo-native/bin/lib/provider-map.json](packages/omo-native/bin/lib/provider-map.json)
- [packages/omo-native/package.json](packages/omo-native/package.json)
- [packages/omo-native/test/package-shape.test.ts](packages/omo-native/test/package-shape.test.ts)
- [packages/omo-native/test/senpi-pin.test.ts](packages/omo-native/test/senpi-pin.test.ts)
- [packages/omo-senpi/changes.md](packages/omo-senpi/changes.md)
- [packages/omo-senpi/package.json](packages/omo-senpi/package.json)
- [packages/omo-senpi/src/package-shape.test.ts](packages/omo-senpi/src/package-shape.test.ts)
- [packages/senpi-task/changes.md](packages/senpi-task/changes.md)
- [packages/senpi-task/package.json](packages/senpi-task/package.json)
- [packages/senpi-task/src/category/coverage.test.ts](packages/senpi-task/src/category/coverage.test.ts)

</details>



This page surveys advanced internals and features across the oh-my-openagent workspace. It is a parent page: each topic is introduced at a high level and linked to a child page for implementation details. The workspace includes packages for task orchestration, memory, hashline editing, adapters, and desktop automation; this page groups those systems by their role in the wider architecture.[package.json:8-42]()

Sources: [package.json:8-42]()

---

## Overview of Advanced Systems

The advanced topics span shared infrastructure and harness-specific integrations. For example, the workspace lists `senpi-task`, `memory-core`, `hashline-core`, `team-core`, `omo-codex`, `omo-senpi`, and `omo-native` as distinct packages.[package.json:20-42]() Details of their behavior and internal APIs belong in the linked child pages.

| Topic | Role in the wider system | Details |
|---|---|---|
| Concurrency and Parallelism | Controls how work can run concurrently. | [Concurrency and Parallelism](#10.1) |
| Session Continuity | Covers session lifecycle and preserving work across interruptions. | [Session Continuity](#10.2) |
| Hashline Edit System | Provides a dedicated package for hashline edit functionality. | [Hashline Edit System](#10.3) |
| Ralph Loop and Todo Enforcement | Covers loop-driven work and completion enforcement. | [Ralph Loop and Todo Enforcement](#10.4) |
| Model Error Recovery | Covers fallback behavior when model execution encounters errors. | [Model Error Recovery](#10.5) |
| Tmux Subagent Integration | Covers tmux-based subagent operation and monitoring. | [Tmux Subagent Integration](#10.6) |
| Team Mode | Covers multi-agent coordination and team lifecycle. | [Team Mode](#10.7) |
| LazyCodex (omo-codex) Light Edition | Covers the Codex CLI adapter and its plugin build. | [LazyCodex (omo-codex) Light Edition](#10.8) |
| Senpi (omo-senpi) Adapter | Covers the Senpi harness adapter and extension composition. | [Senpi (omo-senpi) Adapter](#10.9) |
| Senpi Task Engine | Covers the task state machine and task execution machinery. | [Senpi Task Engine](#10.10) |
| Memory System (omo-senpi) | Covers persistent memory features in the Senpi adapter. | [Memory System (omo-senpi)](#10.11) |

Sources: [package.json:20-42](), [packages/omo-senpi/package.json:1-23](), [packages/senpi-task/package.json:1-6]()

---

## System Component Interdependency Map

The workspace manifest shows the main package-level boundaries: shared packages coexist with harness adapters and task, memory, and desktop packages. This map is an orientation aid, not a call graph; consult child pages for runtime interactions.[package.json:8-42]()

### Package-Level Map

```mermaid
graph TB
    subgraph "Shared_Packages"
        "model-core"
        "omo-config-core"
        "team-core"
        "memory-core"
        "hashline-core"
        "tmux-core"
    end

    subgraph "Task_and_Execution"
        "senpi-task"
        "boulder-state"
        "isolation-core"
    end

    subgraph "Harness_Adapters"
        "omo-opencode"
        "omo-codex"
        "omo-senpi"
        "omo-native"
    end

    subgraph "Desktop_Automation"
        "senpi-desktop-protocol"
        "senpi-desktop-engine"
        "senpi-desktop-service"
        "senpi-desktop-tool"
    end

    "senpi-task" --> "model-core"
    "senpi-task" --> "omo-config-core"
    "senpi-task" --> "team-core"
    "senpi-task" --> "isolation-core"
    "omo-senpi" --> "senpi-task"
    "omo-senpi" --> "memory-core"
    "omo-senpi" --> "omo-config-core"
    "omo-senpi" --> "senpi-desktop-tool"
    "senpi-desktop-tool" --> "senpi-desktop-service"
    "senpi-desktop-service" --> "senpi-desktop-engine"
    "senpi-desktop-engine" --> "senpi-desktop-protocol"
```

Sources: [package.json:8-42](), [packages/senpi-task/package.json:66-73](), [packages/omo-senpi/package.json:52-73]()

---

## Concurrency and Parallelism

Concurrency and parallel execution are a dedicated advanced topic in the task engine. The `senpi-task` package is described as a task state machine and persistent record store, and the child page covers `ConcurrencyManager`, queue-per-key design, residency and admission control, workpool behavior, and limits.[packages/senpi-task/package.json:1-6]()

For details, see [Concurrency and Parallelism](#10.1).

Sources: [packages/senpi-task/package.json:1-6](), [package.json:20-25]()

---

## Session Continuity

Session continuity concerns preserving and reconciling work as sessions change or resume. The task package exposes task and runner entry points, including RPC spawning and model admission; detailed session lifecycle and compaction behavior are covered in the child page.[packages/senpi-task/package.json:36-50]()

For details, see [Session Continuity](#10.2).

Sources: [packages/senpi-task/package.json:36-50]()

---

## Hashline Edit System

`hashline-core` is a standalone workspace package, separating hashline functionality from the harness adapters. The child page explains line identity, content hashes, mismatch prevention, and integration testing.[package.json:20-22]()

For details, see [Hashline Edit System](#10.3).

Sources: [package.json:20-22]()

---

## Ralph Loop and Todo Enforcement

The workspace includes `boulder-state`, a package boundary associated with the Ralph Loop and todo-enforcement topic. The child page covers `/ulw-loop`, checkpoints, quality gates, spawn guards, and backoff strategy.[package.json:23-26]()

For details, see [Ralph Loop and Todo Enforcement](#10.4).

Sources: [package.json:23-26]()

---

## Model Error Recovery

Model recovery is treated as a distinct advanced topic. The `senpi-task` package exposes an RPC model-admission entry point, while model-resolution and fallback behavior are detailed in the child page.[packages/senpi-task/package.json:44-50]()

For details, see [Model Error Recovery](#10.5).

Sources: [packages/senpi-task/package.json:44-50]()

---

## Tmux Subagent Integration

`tmux-core` is included as a workspace package for tmux-related functionality. The child page focuses on `TmuxSessionManager`, pane planning, spawn decisions, and visual monitoring of background agents.[package.json:20-24]()

For details, see [Tmux Subagent Integration](#10.6).

Sources: [package.json:20-24]()

---

## Team Mode

Team functionality has a shared package boundary in `team-core`; it is also a dependency of `senpi-task` and the Senpi adapter. The child page covers team lifecycle, lead and member roles, messaging, isolation, tmux layout, and shutdown.[package.json:22-24](), [packages/senpi-task/package.json:66-73](), [packages/omo-senpi/package.json:66-73]()

For details, see [Team Mode](#10.7).

Sources: [package.json:22-24](), [packages/senpi-task/package.json:66-73](), [packages/omo-senpi/package.json:66-73]()

---

## LazyCodex (omo-codex) Light Edition

`omo-codex` is a workspace package for the Codex-oriented adapter. The root manifest also includes Codex plugin build and installation scripts, making this adapter a distinct build and distribution path.[package.json:32-34](), [package.json:114-123]()

For details, see [LazyCodex (omo-codex) Light Edition](#10.8).

Sources: [package.json:32-34](), [package.json:114-123]()

---

## Senpi (omo-senpi) Adapter

`omo-senpi` is a private workspace adapter package with an optional, exact-pinned Senpi peer dependency. Its manifest lists shared dependencies including `senpi-task`, `team-core`, `memory-core`, and the desktop tool packages; the root manifest provides separate Senpi plugin build scripts.[packages/omo-senpi/package.json:1-6](), [packages/omo-senpi/package.json:52-88](), [package.json:120-123]()

For details, see [Senpi (omo-senpi) Adapter](#10.9).

Sources: [packages/omo-senpi/package.json:1-6](), [packages/omo-senpi/package.json:52-88](), [package.json:120-123]()

---

## Senpi Task Engine

The `senpi-task` package describes itself as a Senpi-coupled task state machine and persistent record store. Its exports include task-related modules such as DAG support, RPC spawning, RPC model admission, and task renderers; its dependency list includes model, config, isolation, and team packages.[packages/senpi-task/package.json:1-6](), [packages/senpi-task/package.json:36-59](), [packages/senpi-task/package.json:66-73]()

For details, see [Senpi Task Engine](#10.10).

Sources: [packages/senpi-task/package.json:1-6](), [packages/senpi-task/package.json:36-73]()

---

## Memory System (omo-senpi)

`memory-core` is a workspace package and a dependency of `omo-senpi`. The adapter manifest also defines lazy runtime import aliases for memory commands, recall storage, memory sync, and memory-related runtime components. The child page covers the memory system; its linked children cover memory synchronization and worker/locking internals.[package.json:25-28](), [packages/omo-senpi/package.json:7-23](), [packages/omo-senpi/package.json:52-73]()

For details, see [Memory System (omo-senpi)](#10.11), [Memory Sync and Encryption](#10.11.1), and [Memory Workers and Locking](#10.11.2).

Sources: [package.json:25-28](), [packages/omo-senpi/package.json:7-23](), [packages/omo-senpi/package.json:52-73]()

---

## Advanced Code Entity Mapping

The following map bridges system concepts to workspace identifiers. Package names are used directly so that readers can locate the corresponding package boundaries in the monorepo.[package.json:20-42]()

### Concepts to Workspace Packages

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Parallel_Task_Execution"
        "Persistent_Task_State"
        "Safe_Hashline_Edits"
        "Multi_Agent_Teams"
        "Persistent_Memory"
        "Codex_Harness"
        "Senpi_Harness"
        "Native_Standalone"
    end

    subgraph "Code_Entity_Space"
        "senpi-task"
        "boulder-state"
        "hashline-core"
        "team-core"
        "memory-core"
        "omo-codex"
        "omo-senpi"
        "omo-native"
    end

    "Parallel_Task_Execution" --> "senpi-task"
    "Persistent_Task_State" --> "boulder-state"
    "Safe_Hashline_Edits" --> "hashline-core"
    "Multi_Agent_Teams" --> "team-core"
    "Persistent_Memory" --> "memory-core"
    "Codex_Harness" --> "omo-codex"
    "Senpi_Harness" --> "omo-senpi"
    "Native_Standalone" --> "omo-native"
```

Sources: [package.json:20-42]()

The adapter-to-task-engine relationship can also be read from the declared package dependencies: `omo-senpi` depends on `senpi-task`, which in turn depends on shared task, model, configuration, and team packages.[packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:66-73]()

### Senpi Adapter to Task Engine Entities

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Senpi_Extension_Adapter"
        "Task_Lifecycle"
        "Model_Admission"
        "DAG_Orchestration"
        "Team_Coordination"
        "Desktop_Computer_Use"
    end

    subgraph "Code_Entity_Space"
        "packages/omo-senpi"
        "packages/senpi-task"
        "rpc-model-admission"
        "dag"
        "team-core"
        "senpi-desktop-tool"
        "senpi-desktop-service"
        "senpi-desktop-engine"
        "senpi-desktop-protocol"
    end

    "Senpi_Extension_Adapter" --> "packages/omo-senpi"
    "Task_Lifecycle" --> "packages/senpi-task"
    "Model_Admission" --> "rpc-model-admission"
    "DAG_Orchestration" --> "dag"
    "Team_Coordination" --> "team-core"
    "Desktop_Computer_Use" --> "senpi-desktop-tool"
    "senpi-desktop-tool" --> "senpi-desktop-service"
    "senpi-desktop-service" --> "senpi-desktop-engine"
    "senpi-desktop-engine" --> "senpi-desktop-protocol"
```

Sources: [packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:36-50](), [packages/senpi-task/package.json:66-73](), [package.json:35-40]()

---

## Child Pages

- [Concurrency and Parallelism](#10.1) — `ConcurrencyManager`, queue-per-key architecture, residency/admission control, workpool, and concurrency limits.
- [Session Continuity](#10.2) — Session lifecycle, compaction hooks, context preservation, task resume, and reconciliation.
- [Hashline Edit System](#10.3) — `LINE#ID` content hashing, mismatch prevention, `hashline-core`, and integration tests.
- [Ralph Loop and Todo Enforcement](#10.4) — `/ulw-loop`, Boulder mechanism, goal CLI, checkpoints, quality gate, spawn guard, and backoff strategy.
- [Model Error Recovery](#10.5) — `tryFallbackRetry`, runtime-fallback hooks, fallback iteration, RPC model admission, and error-triggered switching.
- [Tmux Subagent Integration](#10.6) — `TmuxSessionManager`, pane grid planning, spawn-action decisions, and background-agent monitoring.
- [Team Mode](#10.7) — Team lifecycle, lead/member roles, mailbox messaging, worktree isolation, tmux layout, and shutdown handshake.
- [LazyCodex (omo-codex) Light Edition](#10.8) — Codex CLI plugin architecture, aggregate build, auto-update, config migration, and marketplace sync.
- [Senpi (omo-senpi) Adapter](#10.9) — Senpi/Pi adapter components, `ExtensionAPI` composition, installer, build pipeline, telemetry, and config watch.
- [Senpi Task Engine](#10.10) — Task lifecycle, runners, renderers, steering, and DAG scheduler/journal internals.
- [Memory System (omo-senpi)](#10.11) — Persistent memory system, facts, reflection, soul, recall, workers, and commands.
  - [Memory Sync and Encryption](#10.11.1) — Memory sync and encryption internals.
  - [Memory Workers and Locking](#10.11.2) — Worker lifecycle, reconciliation, health, locking, and journal sweeps.

Sources: [package.json:20-42](), [packages/senpi-task/package.json:1-73](), [packages/omo-senpi/package.json:1-73]()

---

