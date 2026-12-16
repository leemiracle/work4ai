<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 8 Ambient Mode and Safety System · fetched 2026-11-13 -->

# Ambient Mode and Safety System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AMBIENT_MODE.md](docs/AMBIENT_MODE.md)
- [docs/MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md)
- [docs/MEMORY_BUDGET.md](docs/MEMORY_BUDGET.md)
- [docs/MEMORY_INCIDENT_RUNBOOK.md](docs/MEMORY_INCIDENT_RUNBOOK.md)
- [docs/SAFETY_SYSTEM.md](docs/SAFETY_SYSTEM.md)
- [scripts/analyze_runtime_memory_log.py](scripts/analyze_runtime_memory_log.py)
- [scripts/test_analyze_runtime_memory_log.py](scripts/test_analyze_runtime_memory_log.py)

</details>



This wiki page provides a high-level overview of the proactive background agent (Ambient Mode), the safety permission governance framework, and the notification dispatch system in `jcode` [docs/AMBIENT_MODE.md:6-16](), [docs/SAFETY_SYSTEM.md:6-17](). Ambient Mode operates as an autonomous background loop performing maintenance, scouting, and proactive work, while the Safety System enforces action tiering and human-in-the-loop approvals [docs/AMBIENT_MODE.md:17-23](), [docs/SAFETY_SYSTEM.md:83-86]().

---

## System Overview

Ambient Mode is a background execution state managed by `AmbientRunnerHandle` that coordinates autonomous agent cycles using an adaptive scheduler [docs/AMBIENT_MODE.md:17-23](), [crates/jcode-app-core/src/ambient/runner.rs:38-81](). To ensure these operations remain secure, tool calls and background actions pass through the `SafetySystem`, which classifies operations into auto-allowed (Tier 1) or permission-required (Tier 2) actions [docs/SAFETY_SYSTEM.md:83-132](). 

### Natural Language to Code Entity Mapping: Ambient Runner

The following diagram bridges conceptual ambient tasks to code entities within `jcode-app-core`.

**Ambient Cycle Execution Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        GARDEN["Gardening and Memory Consolidation"]
        SCOUT["Scouting and Context Analysis"]
        WORK["Proactive Code Changes"]
    end

    subgraph "Code Entity Space"
        AR["AmbientRunnerHandle\n(crates/jcode-app-core/src/ambient/runner.rs)"]
        AS["AmbientStatus\n(crates/jcode-app-core/src/ambient/mod.rs)"]
        ACR["AmbientCycleResult\n(crates/jcode-app-core/src/ambient/mod.rs)"]
        EACT["end_ambient_cycle tool\n(crates/jcode-app-core/src/tool/ambient.rs)"]
    end

    subgraph "Scheduler and Runtime Logic"
        RC["AdaptiveScheduler\n(crates/jcode-app-core/src/ambient_scheduler.rs)"]
        SS["SafetySystem\n(crates/jcode-app-core/src/safety.rs)"]
        SIQ["SoftInterruptQueue\n(jcode-agent-runtime)"]
    end

    AR -->|manages| AS
    AS -->|triggers| RC
    RC -->|spawns| GARDEN
    RC -->|spawns| SCOUT
    RC -->|spawns| WORK
    WORK -->|intercepted by| SS
    EACT -->|finalizes| ACR
    AR -->|injects msg| SIQ
    SIQ -->|interrupts| WORK
```
Sources: [docs/AMBIENT_MODE.md:28-88](), [docs/SAFETY_SYSTEM.md:23-79](), [crates/jcode-app-core/src/ambient/runner.rs:38-63]()

---

## Ambient Runner and Scheduler

`AmbientRunnerHandle` controls the background runner loop, monitoring configuration toggles dynamically and managing states such as `Idle`, `Scheduled`, or `Paused` [crates/jcode-app-core/src/ambient/runner.rs:33-158](). It interacts with adaptive schedulers and priority queues to determine optimal wake intervals based on resource availability and active user activity [docs/AMBIENT_MODE.md:25-30](), [crates/jcode-app-core/src/ambient/runner.rs:14-15]().

For detailed information on adaptive scheduling, priority queues, status lifecycles, and live delivery mechanisms, see [Ambient Runner and Scheduler](#8.1).

Sources: [docs/AMBIENT_MODE.md:25-50](), [crates/jcode-app-core/src/ambient/runner.rs:33-177]()

---

## Safety, Permissions and Notifications

The Safety System inspects operations requested by autonomous agents and determines action tiers before execution [docs/SAFETY_SYSTEM.md:83-86](). 

### Natural Language to Code Entity Mapping: Safety System

The following diagram maps high-level safety concepts to their corresponding code components.

**Safety System Component Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Agent Action Request"]
        CHK["Tier Classification"]
        NOTIF["User Alert / Dispatch"]
    end

    subgraph "Code Entity Space"
        CL["ActionClassifier\n(crates/jcode-app-core/src/safety/classifier.rs)"]
        RQ["ReviewQueue\n(crates/jcode-app-core/src/safety/queue.rs)"]
        ND["NotificationDispatcher\n(crates/jcode-app-core/src/notifications.rs)"]
        TUI["TUI Permission Overlay\n(src/tui/overlays/permission.rs)"]
    end

    REQ -->|evaluates| CL
    CL -->|Tier 2 Requires Permission| RQ
    RQ -->|triggers| ND
    ND -->|renders alert| TUI
```
Sources: [docs/SAFETY_SYSTEM.md:23-79](), [docs/SAFETY_SYSTEM.md:153-202]()

Actions are split into two core tiers:
*   **Tier 1 (`AutoAllowed`)**: Read-only operations, local analysis, and safe memory tasks [docs/SAFETY_SYSTEM.md:87-101]().
*   **Tier 2 (`RequiresPermission`)**: Operations leaving the local sandbox, modifying shared infrastructure, or directly communicating with humans [docs/SAFETY_SYSTEM.md:102-132]().

For detailed breakdowns of permission request flows, TUI permission overlays, and notification dispatch channels (desktop, ntfy, email, webhook), see [Safety, Permissions and Notifications](#8.2).

Sources: [docs/SAFETY_SYSTEM.md:6-132](), [docs/SAFETY_SYSTEM.md:153-202]()

---

## Monitoring and Diagnostics

Ambient background operations and safety review queues expose state snapshots via `status_json` endpoints, enabling real-time inspection through debugging sockets and TUI info widgets [crates/jcode-app-core/src/ambient/runner.rs:43-51](), [crates/jcode-app-core/src/ambient/runner.rs:179-180]().

Sources: [crates/jcode-app-core/src/ambient/runner.rs:43-51](), [crates/jcode-app-core/src/ambient/runner.rs:179-180]()

---

## Child Pages

*   **[Ambient Runner and Scheduler](#8.1)** — Detailed technical breakdown of `AmbientRunnerHandle`, adaptive schedulers, priority queues, ambient status lifecycles, and live delivery.
*   **[Safety, Permissions and Notifications](#8.2)** — Detailed technical breakdown of action tiering, permission request flows, TUI permission overlays, and notification dispatch channels.

---

