<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 5 Team Mode · fetched 2026-11-19 -->

# Team Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/team.test.ts](src/cli/__tests__/team.test.ts)
- [src/cli/team.ts](src/cli/team.ts)
- [src/team/__tests__/api-interop.test.ts](src/team/__tests__/api-interop.test.ts)
- [src/team/__tests__/notice-ledger.test.ts](src/team/__tests__/notice-ledger.test.ts)
- [src/team/__tests__/runtime.test.ts](src/team/__tests__/runtime.test.ts)
- [src/team/__tests__/scaling.test.ts](src/team/__tests__/scaling.test.ts)
- [src/team/__tests__/shutdown-fallback.test.ts](src/team/__tests__/shutdown-fallback.test.ts)
- [src/team/__tests__/state.test.ts](src/team/__tests__/state.test.ts)
- [src/team/__tests__/tmux-session.test.ts](src/team/__tests__/tmux-session.test.ts)
- [src/team/api-interop.ts](src/team/api-interop.ts)
- [src/team/notice-ledger.ts](src/team/notice-ledger.ts)
- [src/team/runtime.ts](src/team/runtime.ts)
- [src/team/scaling.ts](src/team/scaling.ts)
- [src/team/state.ts](src/team/state.ts)
- [src/team/state/tasks.ts](src/team/state/tasks.ts)
- [src/team/state/types.ts](src/team/state/types.ts)
- [src/team/tmux-session.ts](src/team/tmux-session.ts)

</details>



## Purpose and Scope

Team Mode is the parallel multi-agent execution system in `oh-my-codex` that enables multiple agents (workers) to collaborate on a shared task list within a single tmux session. It provides a robust orchestration layer that coordinates durable workers across split panes, managing task distribution, inter-agent communication, and lifecycle transitions [src/cli/team.ts:31-35](). 

This mode is designed for durable, stateful coordination that survives beyond a single reasoning burst, supporting mixed CLI engines (Codex, Claude, Gemini) and isolated git worktrees [src/team/state.ts:82-140]().

For details on specific subsystems, see the child pages:
- [Team Architecture](#5.1)
- [Team Lifecycle](#5.2)
- [Worker Launch and Model Resolution](#5.3)
- [Team State Management](#5.4)
- [tmux Integration](#5.5)
- [Worker Communication](#5.6)

---

## Core Architecture

Team mode implements a **dual-plane architecture** that separates process management (Control Plane) from state persistence (Data Plane) [src/team/tmux-session.ts:67-102](), [src/team/state.ts:82-123]().

- **Control Plane (tmux):** Manages the lifecycle of worker processes via `tmux-session.ts`, handles low-latency notifications via `tmux send-keys`, and provides the visual interface for the human operator [src/team/tmux-session.ts:36-49]().
- **Data Plane (Filesystem):** Maintains the source of truth for task states, worker identities, and communication mailboxes within the `.omx/state/team/` directory [src/team/state.ts:1-7](), [src/team/api-interop.ts:1-61]().

For details, see [Team Architecture](#5.1).

### Team Mode System Diagram

```mermaid
graph TB
    subgraph "Control Plane (tmux-session.ts)"
        Leader["Leader Pane"]
        W1["Worker-1 Pane"]
        W2["Worker-2 Pane"]
        HUD["HUD Pane"]
    end

    subgraph "Data Plane (state.ts)"
        Config["config.json"]
        Manifest["manifest.v2.json"]
        Tasks["tasks/"]
        Mailbox["mailbox/"]
        Workers["workers/"]
    end

    subgraph "Runtime Orchestration (runtime.ts)"
        Start["startTeam()"]
        Monitor["monitorTeam()"]
        API["executeTeamApiOperation()"]
    end

    Start -->|creates| Config
    Start -->|spawns| W1
    Monitor -->|polls| Tasks
    Monitor -->|triggers| W1
    W1 -->|updates| Workers
    W1 -->|sends| Mailbox
    API -->|mutates| Tasks
```

**Sources:** [src/team/runtime.ts:5-10](), [src/team/tmux-session.ts:67-102](), [src/team/state.ts:82-123](), [src/team/api-interop.ts:99-133]()

### Team API and Interop Map

This diagram associates natural language operations with the underlying code entities in `api-interop.ts` and `state.ts`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SendMsg[""send-message""]
        ClaimTask[""claim-task""]
        UpdateStatus[""update-worker-status""]
    end

    subgraph "Code Entity Space"
        Op_SM["TEAM_API_OPERATIONS: 'send-message'"]
        Op_CT["TEAM_API_OPERATIONS: 'claim-task'"]
        Func_SM["executeTeamApiOperation()"]
        Func_CT["teamClaimTask()"]
        Data_Task["WorkerStatus"]
    end

    SendMsg --> Op_SM
    ClaimTask --> Op_CT
    Op_SM --> Func_SM
    Op_CT --> Func_CT
    UpdateStatus --> Data_Task
```

**Sources:** [src/team/api-interop.ts:99-135](), [src/team/state.ts:150-156]()

---

## Team Lifecycle

The team lifecycle follows a structured progression managed by `runtime.ts`: initialization, worker bootstrap, execution phases, worktree allocation, and graceful shutdown with gates and commit hygiene [src/team/runtime.ts:34-40](). 

For details, see [Team Lifecycle](#5.2).

**Sources:** [src/team/runtime.ts:34-40](), [src/team/__tests__/runtime.test.ts:34-54]()

---

## Worker Launch and Model Resolution

Team workers can be launched using different CLI engines (`codex`, `claude`, `gemini`) with dedicated model contracts, reasoning effort allocations, role routing, and launch arguments [src/team/tmux-session.ts:51-102](), [src/team/model-contract.ts:1-153]().

For details, see [Worker Launch and Model Resolution](#5.3).

**Sources:** [src/team/tmux-session.ts:51-102](), [src/team/model-contract.ts:1-153]()

---

## Team State Management

Team state is maintained via durable configuration files, manifests, tasks, worker registries, a claim system, notice ledgers, and atomic transactions [src/team/state.ts:82-140](), [src/team/state/tasks.ts:1-16]().

For details, see [Team State Management](#5.4).

**Sources:** [src/team/state.ts:82-140](), [src/team/state/tasks.ts:1-16]()

---

## tmux Integration

tmux integration handles pane management, session creation, pane ownership/authority proofs, worker isolation, and the tmux hook engine [src/team/tmux-session.ts:67-118]().

For details, see [tmux Integration](#5.5).

**Sources:** [src/team/tmux-session.ts:67-118]()

---

## Worker Communication

Inter-agent communication is powered by a mailbox system, dispatch queues, the CLI-first API (`omx team api`), MCP communication tools, idle nudges, and reliable message delivery [src/team/mcp-comm.ts:1-116](), [src/team/api-interop.ts:99-135]().

For details, see [Worker Communication](#5.6).

**Sources:** [src/team/mcp-comm.ts:1-116](), [src/team/api-interop.ts:99-135]()

---

