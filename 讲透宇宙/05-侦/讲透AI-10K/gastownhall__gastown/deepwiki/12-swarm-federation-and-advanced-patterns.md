<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 12 Swarm, Federation, and Advanced Patterns · fetched 2026-11-19 -->

# Swarm, Federation, and Advanced Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/acp/forward_from_agent_test.go](internal/acp/forward_from_agent_test.go)
- [internal/acp/is_propulsion_trigger_test.go](internal/acp/is_propulsion_trigger_test.go)
- [internal/acp/keepalive_test.go](internal/acp/keepalive_test.go)
- [internal/acp/large_message_test.go](internal/acp/large_message_test.go)
- [internal/acp/parity_test.go](internal/acp/parity_test.go)
- [internal/acp/proxy.go](internal/acp/proxy.go)
- [internal/acp/proxy_test.go](internal/acp/proxy_test.go)
- [internal/agent/provider/acp.go](internal/agent/provider/acp.go)
- [internal/agent/provider/provider.go](internal/agent/provider/provider.go)
- [internal/agent/provider/provider_test.go](internal/agent/provider/provider_test.go)
- [internal/beads/beads_escalation.go](internal/beads/beads_escalation.go)
- [internal/beads/beads_escalation_test.go](internal/beads/beads_escalation_test.go)
- [internal/cmd/capacity_dispatch.go](internal/cmd/capacity_dispatch.go)
- [internal/cmd/capacity_dispatch_test.go](internal/cmd/capacity_dispatch_test.go)
- [internal/cmd/dolt_test_helpers_test.go](internal/cmd/dolt_test_helpers_test.go)
- [internal/cmd/escalate.go](internal/cmd/escalate.go)
- [internal/cmd/escalate_impl.go](internal/cmd/escalate_impl.go)
- [internal/cmd/escalate_test.go](internal/cmd/escalate_test.go)
- [internal/cmd/polecat_capacity.go](internal/cmd/polecat_capacity.go)
- [internal/cmd/polecat_capacity_test.go](internal/cmd/polecat_capacity_test.go)
- [internal/cmd/scheduler.go](internal/cmd/scheduler.go)
- [internal/cmd/scheduler_convoy.go](internal/cmd/scheduler_convoy.go)
- [internal/cmd/scheduler_epic.go](internal/cmd/scheduler_epic.go)
- [internal/cmd/scheduler_integration_test.go](internal/cmd/scheduler_integration_test.go)
- [internal/cmd/sling_schedule.go](internal/cmd/sling_schedule.go)
- [internal/cmd/wl.go](internal/cmd/wl.go)
- [internal/cmd/wl_browse.go](internal/cmd/wl_browse.go)
- [internal/cmd/wl_charsheet.go](internal/cmd/wl_charsheet.go)
- [internal/cmd/wl_claim.go](internal/cmd/wl_claim.go)
- [internal/cmd/wl_done.go](internal/cmd/wl_done.go)
- [internal/cmd/wl_post.go](internal/cmd/wl_post.go)
- [internal/cmd/wl_scorekeeper.go](internal/cmd/wl_scorekeeper.go)
- [internal/cmd/wl_show.go](internal/cmd/wl_show.go)
- [internal/cmd/wl_stamp.go](internal/cmd/wl_stamp.go)
- [internal/cmd/wl_stamps.go](internal/cmd/wl_stamps.go)
- [internal/doltserver/wl_charsheet.go](internal/doltserver/wl_charsheet.go)
- [internal/doltserver/wl_commons.go](internal/doltserver/wl_commons.go)
- [internal/mayor/cleanup_test.go](internal/mayor/cleanup_test.go)
- [internal/scheduler/capacity/dispatch.go](internal/scheduler/capacity/dispatch.go)
- [internal/scheduler/capacity/dispatch_test.go](internal/scheduler/capacity/dispatch_test.go)
- [internal/scheduler/capacity/pipeline.go](internal/scheduler/capacity/pipeline.go)
- [internal/scheduler/capacity/pipeline_test.go](internal/scheduler/capacity/pipeline_test.go)
- [internal/wasteland/spider.go](internal/wasteland/spider.go)
- [internal/wasteland/spider_integration_test.go](internal/wasteland/spider_integration_test.go)
- [internal/wasteland/spider_test.go](internal/wasteland/spider_test.go)
- [internal/wasteland/wasteland.go](internal/wasteland/wasteland.go)
- [internal/wasteland/wasteland_test.go](internal/wasteland/wasteland_test.go)
- [plugins/stuck-agent-dog/run.sh](plugins/stuck-agent-dog/run.sh)

</details>



This page covers advanced coordination mechanisms in Gas Town that enable multi-rig parallel execution (Swarm), cross-rig discovery (Wasteland Spider), and the capacity-aware dispatch system (Scheduler). These patterns allow a single Town to scale across dozens of Rigs while maintaining strict governance and resource limits.

## Capacity Scheduler and Dispatch System

The Capacity Scheduler is the central nervous system for deferred work execution. Unlike direct `gt sling`, which spawns polecats immediately, the scheduler queues work into "Sling Context" beads and dispatches them based on available town-wide capacity [internal/cmd/sling_schedule.go:67-69]().

### Implementation and Data Flow

The scheduler operates via a `DispatchCycle` that executes periodically (via the daemon heartbeat or `gt scheduler run`) [internal/cmd/capacity_dispatch.go:76-78](). It manages the transition of work from an enqueued state to an active polecat session.

1.  **Enqueuing**: `gt sling --schedule` (or automatic scheduling when `max_polecats > 0`) creates a `SlingContext` bead in the target rig's `.beads` directory [internal/cmd/sling_schedule.go:100-104](). This bead contains metadata for execution including formula, args, and merge strategy [internal/cmd/sling_schedule.go:153-190]().
2.  **Capacity Check**: The scheduler calls `polecatCapacitySnapshotForTown` to determine current town-wide load, accounting for active sessions, recovery-blocked polecats, and pending reservations [internal/cmd/polecat_capacity.go:143-154]().
3.  **Planning**: The `DispatchCycle` selects pending beads based on priority and rig availability [internal/cmd/capacity_dispatch.go:151-165]().
4.  **Validation**: A cross-rig prefix guard ensures a bead's ID prefix matches the target rig's registered prefix [internal/cmd/capacity_dispatch.go:166-168]().
5.  **Execution**: `dispatchSingleBead` is called for each selected context. It performs the actual `gt sling` operation [internal/cmd/capacity_dispatch.go:169-183]().
6.  **Circuit Breaking**: If a bead fails to dispatch 3 consecutive times, it is marked as circuit-broken to prevent infinite retry loops [internal/cmd/capacity_dispatch.go:72-74]().

### Scheduler Logic Diagram

This diagram bridges the CLI commands to the underlying `capacity` package entities and the `polecatCapacitySnapshot` system.

```mermaid
graph TD
    subgraph "CLI Space"
        ["gt sling --schedule"] -- "internal/cmd/sling_schedule.go" --> CMD_SCHED["scheduleBead()"]
        ["gt scheduler run"] -- "internal/cmd/capacity_dispatch.go" --> CMD_RUN["dispatchScheduledWork()"]
        ["gt scheduler status"] -- "internal/cmd/scheduler.go" --> CMD_STAT["runSchedulerStatus()"]
    end

    subgraph "Code Entity Space (internal/scheduler/capacity)"
        CTX_BEAD["SlingContextFields struct"]
        CYCLE["DispatchCycle struct"]
        STATE["capacity.State (LoadState)"]
        SNAP["polecatCapacitySnapshot struct"]
    end

    subgraph "Execution"
        POLECAT["Polecat Process (dispatchSingleBead)"]
        TMUX["tmux.NewTmux()"]
    end

    CMD_SCHED -- "CreateSlingContext()" --> CTX_BEAD
    CMD_RUN -- "Execute()" --> POLECAT
    CMD_STAT -- "polecatCapacitySnapshotForTown()" --> SNAP
    SNAP -- "listPolecatDirectoryNames()" --> TMUX
    CYCLE -- "QueryPending()" --> CTX_BEAD
    STATE -- "capacity.LoadState()" --> CMD_RUN
```

**Sources**: [internal/cmd/sling_schedule.go:67-196](), [internal/cmd/capacity_dispatch.go:1-199](), [internal/cmd/scheduler.go:27-115](), [internal/cmd/polecat_capacity.go:24-33]()

---

## Swarm: Parallel Multi-Rig Execution

Swarm patterns allow tasks to be broadcast across multiple rigs. This is primarily achieved through the scheduler dispatching to any rig with available capacity [internal/cmd/capacity_dispatch.go:147-150]().

### Rig Capacity and Admission
To prevent over-subscription, agents must acquire admission before spawning. The `acquirePolecatAdmission` function checks town-wide capacity and writes a reservation file to `.runtime/polecat-admission/` [internal/cmd/polecat_capacity.go:90-129]().

| Capacity Metric | Description |
| :--- | :--- |
| **Working** | Active polecats currently executing a bead [internal/cmd/polecat_capacity.go:26]() |
| **RecoveryBlocked** | Polecats in `recovery-needed` or `stuck` states [internal/cmd/polecat_capacity.go:27]() |
| **Reservations** | Capacity held for polecats about to start [internal/cmd/polecat_capacity.go:30]() |
| **Free** | Remaining slots based on `scheduler.max_polecats` [internal/cmd/polecat_capacity.go:31]() |

### Stuck Agent Detection (stuck-agent-dog)
The `stuck-agent-dog` plugin provides a safety net for swarm execution. it inspects tmux sessions and heartbeats to detect crashed or zombie agents [plugins/stuck-agent-dog/run.sh:1-5]().
*   **Mass Death Check**: If 3 or more agents are down, it triggers a `CRITICAL` escalation instead of attempting restarts [plugins/stuck-agent-dog/run.sh:171-177]().
*   **Zombie Recovery**: It kills tmux sessions where the process is dead but the session remains, then notifies the Witness via `gt mail` to restart the worker [plugins/stuck-agent-dog/run.sh:196-206]().

**Sources**: [internal/cmd/polecat_capacity.go:24-129](), [plugins/stuck-agent-dog/run.sh:1-206]()

---

## The Wasteland Spider: Cross-Rig Discovery

The Wasteland Spider implements a fraud detection and reputation system for federated rigs. It operates by running anomaly-detection SQL queries against the shared `wl_commons` database [internal/doltserver/wl_commons.go:20-21]().

### Detection Patterns (internal/wasteland/spider.go)
The Spider identifies suspicious behaviors in the federation:
*   **Collusion**: Detects rig pairs that disproportionately "stamp" (vouch for) each other [internal/wasteland/spider.go:31-34]().
*   **Rubber Stamping**: Identifies rigs that provide identical valence scores across many completions [internal/wasteland/spider.go:36-38]().
*   **Confidence Inflation**: Flags rigs that consistently assign maximum confidence scores [internal/wasteland/spider.go:40-42]().

### Spider Data Flow

```mermaid
graph LR
    subgraph "Dolt DB (wl_commons)"
        STAMPS[("stamps table")]
        COMPS[("completions table")]
    end

    subgraph "internal/wasteland/spider.go"
        CQ["collusionQuery()"]
        RSQ["rubberStampQuery()"]
        CIQ["confidenceInflationQuery()"]
    end

    subgraph "Output"
        FS["FraudSignal struct"]
    end

    STAMPS --> CQ
    STAMPS --> RSQ
    STAMPS --> CIQ
    CQ --> FS
    RSQ --> FS
    CIQ --> FS
```

**Sources**: [internal/doltserver/wl_commons.go:20-52](), [internal/wasteland/spider.go:31-47]()

---

## Escalation Flows

Escalation allows agents to signal that a task requires human intervention or higher-level coordination.

### The Escalation Bead
When `gt escalate` is called, it creates a specialized "Escalation Bead" [internal/cmd/escalate_impl.go:89-90](). These beads store metadata like severity, source, and fingerprint for duplicate suppression [internal/beads/beads_escalation.go:15-31]().

### Routing and Actions
Escalations are routed based on `escalation.json` configuration [internal/cmd/escalate_impl.go:56-60]().
*   **Severities**: `critical`, `high`, `medium`, `low` [internal/cmd/escalate_impl.go:45-48]().
*   **Mail Targets**: Actions prefixed with `mail:` trigger the internal `gt mail` system [internal/cmd/escalate_impl.go:133-135]().
*   **Cross-Rig Refusal**: The scheduler automatically fires a `medium` severity escalation if a cross-prefix dispatch is refused [internal/cmd/capacity_dispatch.go:64-70]().

**Sources**: [internal/cmd/escalate_impl.go:24-192](), [internal/beads/beads_escalation.go:1-166](), [internal/cmd/capacity_dispatch.go:23-70]()

---

## Federation and Reputation (HOP)

Federation is managed through the "Wasteland" system, where rigs claim work via the **Human-Optional Protocol (HOP)**.

### The Shared Wanted Board
The `wl_commons` database serves as the shared registry [internal/doltserver/wl_commons.go:20-21]().
*   **Wanted Items**: Tasks posted for the federation to claim [internal/doltserver/wl_commons.go:122-138]().
*   **Stamps**: Reputation primitives recording quality and reliability scores [internal/doltserver/wl_commons.go:102-110]().

### Federation Discovery Diagram

This diagram maps the federation concepts to the `doltserver` and `wasteland` code entities.

```mermaid
graph TD
    subgraph "Wasteland Federation (wl_commons DB)"
        WANT["WantedItem struct"]
        STAMP["StampRecord struct"]
        DB["doltserver.WLCommons"]
    end

    subgraph "Local Rig CLI"
        CLAIM["gt wl claim"] -- "internal/cmd/wl_claim.go" --> CLAIM_FN["ClaimWanted()"]
        DONE["gt wl done"] -- "internal/cmd/wl_done.go" --> DONE_FN["SubmitCompletion()"]
    end

    subgraph "Validator CLI"
        V_STAMP["gt wl stamp"] -- "internal/cmd/wl_stamp.go" --> STAMP_FN["InsertStamp()"]
    end

    CLAIM_FN -- "SQL UPDATE" --> WANT
    DONE_FN -- "SQL INSERT" --> WANT
    STAMP_FN -- "SQL INSERT" --> STAMP
    DB -- "EnsureDB()" --> WANT
```

**Sources**: [internal/doltserver/wl_commons.go:20-138](), [internal/cmd/wl_stamp.go:1-46]()

---

