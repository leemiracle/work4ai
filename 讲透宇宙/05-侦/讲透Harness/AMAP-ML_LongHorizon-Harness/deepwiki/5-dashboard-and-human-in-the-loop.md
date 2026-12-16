<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · page 5 Dashboard and Human-in-the-Loop · fetched 2026-11-13 -->

# Dashboard and Human-in-the-Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



The Dashboard and Human-in-the-Loop (HITL) subsystem provides a web-based interface for live monitoring and interactive control of the LongHorizon-Harness orchestration process. It bridges the gap between autonomous agent execution and human oversight by providing real-time visualization of the Manage-Execute-Audit (MEA) loop and establishing formal "gates" where human operators can approve progress, resolve failures, or inject new instructions.

### System Interaction Overview

The dashboard functions by asynchronously observing the `log_dir` of active or completed runs [src/lh_harness/dashboard/state.py:73-77](). It exposes this state via a REST API, allowing the frontend to render the multi-role trajectories, audit reports, and task status.

The following diagram illustrates how the dashboard components interact with the core orchestration logic:

**Dashboard and Orchestration Interaction**
```mermaid
graph TD
    subgraph "Orchestration Space (Python)"
        Manager["manager.py:Manager"]
        Gate["gate.py:make_human_hook"]
        Rules["rules.py:ApprovalRules"]
    end

    subgraph "Dashboard Subsystem (Code Entities)"
        Server["server.py:ThreadingHTTPServer"]
        DState["state.py:DashboardState"]
        Handle["server.py:DashboardHandle"]
    end

    subgraph "Human Interface"
        WebUI["Browser: /api/state"]
        Operator["Human Operator"]
    end

    Manager -- "calls hook" --> Gate
    Gate -- "checks" --> Rules
    Gate -- "blocks & waits" --> DState
    DState -- "reads logs" --> Manager
    
    WebUI -- "GET /api/state" --> Handle
    Handle -- "accesses" --> DState
    WebUI -- "POST /api/approvals/{id}/resolve" --> Handle
    Handle -- "updates" --> DState
    DState -- "releases lock" --> Gate
    
    Operator -- "Approves/Rejects/Injects" --> WebUI
```
Sources: [src/lh_harness/dashboard/server.py:17-45](), [src/lh_harness/dashboard/state.py:33-55](), [src/lh_harness/dashboard/gate.py:98-115]()

---

### Dashboard HTTP Server
The dashboard is served by a `ThreadingHTTPServer` [src/lh_harness/dashboard/server.py:176-180]() that hosts both a REST API and static assets. It provides endpoints for retrieving the current task state, inspecting specific round artifacts, and resolving human-in-the-loop approvals. The server is typically initialized via `start_dashboard()` [src/lh_harness/dashboard/server.py:183-196]().

Key capabilities include:
*   **Live Monitoring**: Fetching the global state of the harness, including active runs and episode budgets.
*   **Trajectory Inspection**: Accessing the raw input/output logs for Manager, Executor, and Auditor roles.
*   **Action Injection**: Sending `carryover_instructions` to the Manager to steer the agent's next round.

For implementation details on API routes and static serving, see [Dashboard HTTP Server](#5.1).

Sources: [src/lh_harness/dashboard/server.py:183-207](), [src/lh_harness/dashboard/server.py:47-95]()

---

### State Management and Approval Records
The `DashboardState` class acts as the central synchronization point [src/lh_harness/dashboard/state.py:33-35](). It maintains a thread-safe registry of `Approval` records [src/lh_harness/dashboard/state.py:19-30](), which represent blocking requests for human intervention.

**State Entity Mapping**
```mermaid
graph LR
    subgraph "Data Entities (types.py / state.py)"
        AppReq["Approval (Dataclass)"]
        AppOpt["ApprovalOption (Dataclass)"]
        DState["DashboardState (Class)"]
    end

    subgraph "Filesystem (log_dir)"
        EventLog["events.jsonl"]
        RoundLog["round_n/manager.log"]
    end

    DState -- "holds" --> AppReq
    AppReq -- "contains" --> AppOpt
    DState -- "watches" --> EventLog
    DState -- "reads" --> RoundLog
```
Sources: [src/lh_harness/dashboard/state.py:19-55](), [src/lh_harness/types.py:105-120]()

The state system allows the UI to:
1.  List all historical and pending approvals.
2.  Switch between different run directories using `select_run()` [src/lh_harness/dashboard/state.py:80-86]().
3.  Generate a `snapshot()` of the current system status for the frontend [src/lh_harness/dashboard/state.py:88-105]().

For details on thread safety and log parsing, see [Dashboard State and Approval System](#5.2).

---

### Human Gate Logic and Rules
Human-in-the-loop triggers are managed by `gate.py` and `rules.py`. The harness uses a "Hook" pattern where the Manager calls `make_human_hook` at the end of each round [src/lh_harness/dashboard/gate.py:98-100](). This hook evaluates `ApprovalRules` to determine if the system should pause for human input.

Triggers include:
*   **Repeated Failure**: Detection of the same error occurring across multiple rounds [src/lh_harness/dashboard/rules.py:18-25]().
*   **Task Completion/Blockage**: When the Manager reports `完成` (Complete) or `阻塞` (Blocked) [src/lh_harness/dashboard/gate.py:53-65]().
*   **Max Rounds Reached**: Preventing infinite loops by gating at the budget limit.

When a gate is triggered, the execution thread enters an `asyncio.Event` wait loop until an operator resolves the `Approval` via the Dashboard UI [src/lh_harness/dashboard/gate.py:117-130]().

For details on trigger templates and instruction injection, see [Human Gate Logic and Approval Rules](#5.3).

Sources: [src/lh_harness/dashboard/gate.py:15-40](), [src/lh_harness/dashboard/rules.py:7-15]()

---

