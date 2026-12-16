<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 7 Admin Console & Web UI · fetched 2026-11-19 -->

# Admin Console & Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [apps/admin_console/routers/tasks.py](apps/admin_console/routers/tasks.py)
- [apps/admin_console/server.py](apps/admin_console/server.py)
- [artemis/interfaces/cli/commands/init.py](artemis/interfaces/cli/commands/init.py)
- [artemis/interfaces/cli/commands/mcp.py](artemis/interfaces/cli/commands/mcp.py)
- [artemis/interfaces/cli/commands/ui.py](artemis/interfaces/cli/commands/ui.py)
- [artemis/mcp/adb_server.py](artemis/mcp/adb_server.py)
- [artemis/runtime/device_lock.py](artemis/runtime/device_lock.py)
- [mcp_server/README.md](mcp_server/README.md)
- [tests/unit/test_cli.py](tests/unit/test_cli.py)

</details>



The Artemis Admin Console and Web UI provide a centralized management and observability layer for autonomous mobile automation tasks. This subsystem consists of a high-performance FastAPI backend that manages task execution, real-time telemetry, and persistent storage, coupled with a modern Angular 19 frontend designed for deep trace inspection and live agent monitoring.

### System Overview

The interaction between the user and the agent is mediated by a multi-layered architecture that bridges real-time execution data with long-term diagnostic storage.

```mermaid
graph TD
    subgraph "Frontend (Angular 19)"
        UI["Showcase UI"]
        AS["AgentService (SSE/HTTP)"]
        UI --> AS
    end

    subgraph "Backend (FastAPI)"
        SVR["server.py (FastAPI)"]
        TQS["TaskQueueService"]
        IPC["IPCService (Unix/TCP Socket)"]
        SR["Session/Step Repositories"]
        
        SVR --> TQS
        SVR --> IPC
        SVR --> SR
    end

    subgraph "Data Layer"
        DB[("DataEngine (SQLite)")]
        FS["File System (Replays/Images)"]
        SR --> DB
    end

    subgraph "Execution Layer"
        Runner["Reactive/Graph Runner"]
        Runner -- "Events" --> IPC
        Runner -- "Logs/Steps" --> DB
    end

    AS -- "SSE Stream" --> SVR
    AS -- "REST API" --> SVR
```
**Sources:** [apps/admin_console/server.py:93-103](), [apps/showcase_ui/src/app/services/agent.service.ts:64-73](), [apps/admin_console/services/ipc_service.py:1-20]()

---

### Admin Console Backend (FastAPI)

The backend serves as the orchestration hub for the Artemis environment. It is responsible for managing the lifecycle of automation tasks, serving media assets (screenshots and replays), and providing a real-time bridge via Server-Sent Events (SSE).

*   **Task Orchestration**: The `TaskQueueService` manages the scheduling and execution of agent runs, ensuring device locks are respected and processes are supervised.
*   **State Management**: `ServerState` maintains the single source of truth for active runs, pending queue items, and IPC subscribers.
*   **Data Access**: Specialized repositories like `StepRepository` and `SessionRepository` handle complex SQL queries to reconstruct agent history and format raw LLM traces for UI consumption.

For technical details on the API endpoints and service logic, see [Admin Console Backend](#7.1).

**Sources:** [apps/admin_console/server.py:185-195](), [apps/admin_console/core/state.py:45-77](), [apps/admin_console/database/repositories/step_repository.py:25-36]()

---

### Showcase UI Frontend (Angular)

The Showcase UI is an Angular 19 application built for high-density information display. It provides developers and users with a "live" view of what the agent is seeing and thinking. The UI is served from the `apps/showcase_ui` directory and can be built using `npm install` and `npm run build` [Makefile:39-41](). The `artemis ui` CLI command handles building and serving the UI [artemis/interfaces/cli/commands/ui.py:27-28]().

*   **Real-time Streaming**: The `AgentService` consumes SSE streams from the backend to update the UI without page refreshes, handling complex transitions between "pending," "running," and "completed" states.
*   **Visual Debugging**: Components like the `AgentStreamComponent` consolidate logs, tool calls, and screenshots into a cohesive timeline, often utilizing typewriter effects and action visualizations to represent agent progress.
*   **Replay System**: Integrates with the `media_service` to provide frame-accurate playback of agent actions on the target device.

For details on the frontend components and state management, see [Showcase UI Frontend (Angular)](#7.2).

**Sources:** [apps/showcase_ui/src/app/services/agent.service.ts:75-136](), [apps/showcase_ui/src/app/services/agent.service.ts:28-42](), [Makefile:39-41](), [artemis/interfaces/cli/commands/ui.py:27-28]()

---

### Diagnostics & Readiness

To ensure reliable execution, the UI integrates a diagnostic layer that probes the host environment before tasks are launched.

| Probe Category | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Device** | `AdbDeviceProbe` | Verifies ADB connectivity and device authorization. |
| **Toolchain** | `ToolchainProbe` | Checks for required binaries like `scrcpy` and `ffmpeg`. |
| **Credentials** | `LLMCredentialsProbe` | Validates environment variables for Google, OpenAI, or Anthropic. |
| **Runtime** | `PythonRuntimeProbe` | Ensures necessary packages and Python versions are available. |

The `ReadinessEngine` aggregates these checks into a `SystemReadinessReport`, which is displayed on the UI home page to prevent execution failures due to misconfiguration. For details, see [Diagnostics & Device Readiness](#7.3).

**Sources:** [apps/admin_console/routers/system.py:1-30](), [apps/showcase_ui/src/app/core/models/session.model.ts:21-24]()

---

### Data Reconciliation & Liveness

A critical role of the Admin Console is reconciling the state between the persistent database and the actual OS processes. The `mobile_manage_task` logic demonstrates how the system verifies if a task is truly alive by checking:
1.  **Process Liveness**: Using `psutil` to check the PID recorded in the `DataEngine` DB.
2.  **Device Locks**: Verifying if the `DeviceExecutionLock` still tracks the session.
3.  **Grace Windows**: Allowing a `_STARTUP_GRACE_SECONDS` period (default 45s) for slow venv initializations.

```mermaid
sequenceDiagram
    participant UI as Showcase UI
    participant SVR as FastAPI Server
    participant DB as DataEngine (SQLite)
    participant PROC as OS Process (Runner)

    UI->>SVR: GET /sessions/{id}/status
    SVR->>DB: Query session (status, pid)
    DB-->>SVR: Return "running", PID 1234
    SVR->>SVR: _pid_alive(1234)
    alt Process Dead
        SVR->>SVR: Check DeviceExecutionLock
        SVR->>DB: Update status to "failed" (Liveness Failure)
        SVR-->>UI: Return "failed"
    else Process Alive
        SVR-->>UI: Return "running"
    end
```
**Sources:** [mcp_server/tools/task_manager.py:77-110](), [mcp_server/tools/task_manager.py:144-163](), [apps/admin_console/core/state.py:22-43]()

---

