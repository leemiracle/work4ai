<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 7 Swarm Multi-Agent Coordination · fetched 2026-11-13 -->

# Swarm Multi-Agent Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server.rs](crates/jcode-app-core/src/server.rs)
- [crates/jcode-app-core/src/server/client_session.rs](crates/jcode-app-core/src/server/client_session.rs)
- [crates/jcode-app-core/src/server/client_session_tests.rs](crates/jcode-app-core/src/server/client_session_tests.rs)
- [crates/jcode-app-core/src/server/comm_session.rs](crates/jcode-app-core/src/server/comm_session.rs)
- [crates/jcode-app-core/src/server/comm_session_tests.rs](crates/jcode-app-core/src/server/comm_session_tests.rs)
- [crates/jcode-app-core/src/server/debug_session_admin.rs](crates/jcode-app-core/src/server/debug_session_admin.rs)
- [crates/jcode-app-core/src/server/headless.rs](crates/jcode-app-core/src/server/headless.rs)
- [crates/jcode-app-core/src/server/swarm.rs](crates/jcode-app-core/src/server/swarm.rs)
- [crates/jcode-app-core/src/tool/communicate.rs](crates/jcode-app-core/src/tool/communicate.rs)
- [crates/jcode-app-core/src/tool/communicate_tests.rs](crates/jcode-app-core/src/tool/communicate_tests.rs)
- [crates/jcode-base/src/prompt/swarm_prompt.md](crates/jcode-base/src/prompt/swarm_prompt.md)
- [crates/jcode-tui/src/tui/ui_tests/prepare.rs](crates/jcode-tui/src/tui/ui_tests/prepare.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of the `jcode` Swarm multi-agent coordination system. The Swarm architecture enables multiple autonomous agents to collaborate on complex engineering tasks by parallelizing work across sessions, managing a shared task graph, and communicating out-of-band via the server [crates/jcode-app-core/src/server.rs:56-65](). 

For deep technical details, refer to the child pages:
- [Swarm Roles and Session Spawning](#7.1) — Coordinator vs. worker roles, `comm_spawn` for sessions, and lifecycle management.
- [Inter-Agent Communication](#7.2) — Message routing, broadcast/channel/DM modes, wake semantics, and conflict detection.
- [Plan DAG and Task Scheduling](#7.3) — Task DAG model, scheduling, simulation, and TUI views.

Sources: [crates/jcode-app-core/src/server.rs:56-65](), [crates/jcode-app-core/src/server/swarm.rs:1-123]()

---

## System Architecture and Roles
The swarm architecture is built on a server-client model where the server manages global swarm state, including membership, shared context, and plan versioning [crates/jcode-app-core/src/server/swarm.rs:79-86](). The system is structured around a **Task DAG (Directed Acyclic Graph)** abstraction where agents function as fungible workers executing, decomposing, and verifying nodes [crates/jcode-app-core/src/tool/communicate.rs:56-70]().

### Coordinator and Worker Roles
- **Coordinator**: A root-level session that owns the shared swarm-level plan (`VersionedPlan`), approves updates, and coordinates high-level goals [crates/jcode-app-core/src/server/comm_session.rs:1-20]().
- **Agents (Workers)**: Sessions that execute parallel tasks, propose plan updates, and report completion [crates/jcode-app-core/src/server/swarm.rs:39-58](). Workers run headless or attached, reporting back via `report_back_to_session_id` [crates/jcode-app-core/src/server/headless.rs:37-55]().
- **Lifecycle States**: Swarm members transition through states such as `spawned`, `ready`, `running`, `blocked`, `completed`, `failed`, `stopped`, and `crashed` [crates/jcode-app-core/src/server/swarm.rs:163-172]().

For details on role assignment and session initialization, see [Swarm Roles and Session Spawning](#7.1).

### Natural Language to Code Entity Mapping: Swarm Control
The following diagram bridges conceptual swarm control terms to Rust code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserOrCoordinator"]
        TaskPlan["TaskDAGPlan"]
        SubAgent["WorkerAgentNode"]
    end

    subgraph "CodeEntitySpace"
        SrvMem["SwarmMember (crates/jcode-app-core/src/server/swarm.rs:30)"]
        VPlan["VersionedPlan (crates/jcode-app-core/src/server/comm_session.rs:8)"]
        MutRuntime["SwarmMutationRuntime (crates/jcode-app-core/src/server.rs:91)"]
    end

    User -->|"commands"| MutRuntime
    TaskPlan -->|"serialized as"| VPlan
    SubAgent -->|"represented by"| SrvMem
```
Sources: [crates/jcode-app-core/src/server.rs:91](), [crates/jcode-app-core/src/server/swarm.rs:30-42](), [crates/jcode-app-core/src/server/comm_session.rs:1-15]()

---

## Inter-Agent Communication
Agents communicate out-of-band through server-managed mechanisms rather than repository files [crates/jcode-app-core/src/tool/communicate.rs:107-120](). 
- **Routing Modes**: Supports point-to-point Direct Messages (DMs), topic channels, and swarm-wide broadcasts (`broadcast_swarm_status`) [crates/jcode-app-core/src/server/swarm.rs:79-86]().
- **Conflict Detection**: Tracks file touches across sessions to notify agents of overlapping edits and prevent concurrency issues [crates/jcode-app-core/src/server/client_session.rs:148-151]().

For details on message routing, wake semantics, and the blackboard, see [Inter-Agent Communication](#7.2).

### Natural Language to Code Entity Mapping: Communication Flow
```mermaid
graph LR
    subgraph "CommunicationIntent"
        Broadcast["TellEveryone"]
        TaskControl["WakeOrResumeWorker"]
    end

    subgraph "ServerHandlers"
        CmdBroadcast["broadcast_swarm_status (crates/jcode-app-core/src/server/swarm.rs:80)"]
    end

    subgraph "Protocol"
        SEvent["ServerEvent (crates/jcode-app-core/src/protocol.rs:102)"]
    end

    Broadcast -->|"triggers"| CmdBroadcast
    CmdBroadcast -->|"emits"| SEvent
```
Sources: [crates/jcode-app-core/src/server/swarm.rs:79-86](), [crates/jcode-app-core/src/server.rs:100-103]()

---

## Plan DAG and Task Scheduling
The swarm plan is a server-level object scoped by `swarm_id` rather than a private session todo list [crates/jcode-app-core/src/server/comm_plan.rs:1-10](). 
- **Task Scheduling**: The DAG scheduler evaluates task dependencies and automatically dispatches ready tasks to available workers [crates/jcode-app-core/src/tool/communicate.rs:56-69]().
- **Prompt Guidance**: Prompts guide workers to take scoped tasks with clear acceptance checks while avoiding redundant verification roles [crates/jcode-base/src/prompt/swarm_prompt.md:21-31]().

For details on DAG mechanics, simulation, and TUI views, see [Plan DAG and Task Scheduling](#7.3).

Sources: [crates/jcode-app-core/src/server/comm_plan.rs:1-10](), [crates/jcode-base/src/prompt/swarm_prompt.md:21-31]()

---

## Persistence and Recovery
Swarm state is designed to survive server reloads and unexpected crashes:
- **Snapshot Persistence**: Swarm state and versioned plans are snapshotted and loaded via `load_runtime_state` and `persist_swarm_state` [crates/jcode-app-core/src/server.rs:92-97]().
- **Heartbeats and Stale Sweeps**: Tasks emit periodic heartbeats; if a worker fails to heartbeat within timeout thresholds, the task is marked stale and reclaimed [crates/jcode-app-core/src/server/swarm.rs:163-170]().

Sources: [crates/jcode-app-core/src/server.rs:92-97](), [crates/jcode-app-core/src/server/swarm.rs:163-170]()

---

## Related Child Pages
- [Swarm Roles and Session Spawning](#7.1)
- [Inter-Agent Communication](#7.2)
- [Plan DAG and Task Scheduling](#7.3)

Sources: [crates/jcode-app-core/src/server.rs:56-97]()

---

