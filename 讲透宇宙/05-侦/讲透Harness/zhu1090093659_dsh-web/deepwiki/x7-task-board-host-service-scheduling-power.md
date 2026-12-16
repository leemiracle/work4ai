<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · extra page Task Board Host Service, Scheduling & Power · fetched 2026-11-13 -->

# Task Board Host Service, Scheduling & Power

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/bug-fix/2026-08-28-task-board-roster-poll-boot-race.md](.agents/notes/implemented/bug-fix/2026-08-28-task-board-roster-poll-boot-race.md)
- [.agents/notes/implemented/bug-fix/2026-08-28-task-board-roster-poll-boot-race.zh.md](.agents/notes/implemented/bug-fix/2026-08-28-task-board-roster-poll-boot-race.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.md](.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.md)
- [.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.zh.md](.agents/notes/implemented/bug-fix/2026-09-12-cron-step-git-octal-and-key-fixes.zh.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.i18n.yaml](.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.i18n.yaml)
- [.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.md](.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.md)
- [.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.zh.md](.agents/notes/implemented/bug-fix/2026-09-13-task-board-host-failure-diagnostics.zh.md)
- [.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.i18n.yaml](.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.i18n.yaml)
- [.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.md](.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.md)
- [.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.zh.md](.agents/notes/implemented/feature/2026-09-13-task-board-project-partition.zh.md)
- [.agents/notes/rejected/architecture/2026-09-13-remote-web-ui-docker-assets.i18n.yaml](.agents/notes/rejected/architecture/2026-09-13-remote-web-ui-docker-assets.i18n.yaml)
- [.agents/notes/rejected/architecture/2026-09-13-remote-web-ui-docker-assets.md](.agents/notes/rejected/architecture/2026-09-13-remote-web-ui-docker-assets.md)
- [packages/dsh-git-graph/src/core/git-command.ts](packages/dsh-git-graph/src/core/git-command.ts)
- [packages/dsh-git-graph/src/core/types.ts](packages/dsh-git-graph/src/core/types.ts)
- [packages/dsh-git-graph/tests/core.spec.ts](packages/dsh-git-graph/tests/core.spec.ts)
- [packages/dsh-task-board/AGENTS.md](packages/dsh-task-board/AGENTS.md)
- [packages/dsh-task-board/src/client/host-api.ts](packages/dsh-task-board/src/client/host-api.ts)
- [packages/dsh-task-board/src/core/schedule.ts](packages/dsh-task-board/src/core/schedule.ts)
- [packages/dsh-task-board/src/host-ledger.ts](packages/dsh-task-board/src/host-ledger.ts)
- [packages/dsh-task-board/src/host-routes.ts](packages/dsh-task-board/src/host-routes.ts)
- [packages/dsh-task-board/src/host-runner.ts](packages/dsh-task-board/src/host-runner.ts)
- [packages/dsh-task-board/src/host-service.ts](packages/dsh-task-board/src/host-service.ts)
- [packages/dsh-task-board/src/index.ts](packages/dsh-task-board/src/index.ts)
- [packages/dsh-task-board/src/power-inhibitor.ts](packages/dsh-task-board/src/power-inhibitor.ts)
- [packages/dsh-task-board/tests/handover-ui.spec.tsx](packages/dsh-task-board/tests/handover-ui.spec.tsx)
- [packages/dsh-task-board/tests/host-api.spec.ts](packages/dsh-task-board/tests/host-api.spec.ts)
- [packages/dsh-task-board/tests/host-ledger.spec.ts](packages/dsh-task-board/tests/host-ledger.spec.ts)
- [packages/dsh-task-board/tests/host-routes.spec.ts](packages/dsh-task-board/tests/host-routes.spec.ts)
- [packages/dsh-task-board/tests/host-runner.spec.ts](packages/dsh-task-board/tests/host-runner.spec.ts)
- [packages/dsh-task-board/tests/host-service.spec.ts](packages/dsh-task-board/tests/host-service.spec.ts)
- [packages/dsh-task-board/tests/power-inhibitor.spec.ts](packages/dsh-task-board/tests/power-inhibitor.spec.ts)
- [packages/dsh-task-board/tests/power-native-smoke.spec.ts](packages/dsh-task-board/tests/power-native-smoke.spec.ts)
- [packages/dsh-task-board/tests/schedule-dst.spec.ts](packages/dsh-task-board/tests/schedule-dst.spec.ts)
- [packages/dsh-task-board/tests/schedule.spec.ts](packages/dsh-task-board/tests/schedule.spec.ts)

</details>



This page documents the internal architecture and implementation details of the Task Board's host side components focused on ledger management, execution scheduling with cron support, HTTP API routes, and power management to prevent idle system sleep during active tasks. Targeted at developers working on the `dsh-task-board` plugin host runtime, it covers the core classes `HostTaskLedger`, `TaskBoardHostService`, scheduler and DST handling, host routes, as well as the native power inhibitor integration.

---

## 1. Overview and Purpose

The Task Board plugin for DeepSeek Harness (DSH) implements a host-authoritative ledger of tasks, a cron-style scheduling system for automated runs, and session-based task execution. This host service controls task lifecycle, execution sessions, schedule ticks, and power management on the host machine platform.

Key responsibilities include:  
- Maintaining a durable and consistent **ledger** of tasks, executions, and scheduling metadata on disk.  
- Scheduling due tasks based on cron expressions, with correct timezone and Daylight Saving Time (DST) awareness.  
- Launching and reconciling execution sessions via a gateway API to underlying runtime agents.  
- Exposing the REST API endpoints for the client UI and other consumers.  
- Managing platform-specific power inhibitors to prevent idle sleep while active tasks or schedules exist.

The components interact to provide a robust continuous task automation orchestrated by the host, decoupled from UI lifecycles.

---

## 2. Host Ledger: `HostTaskLedger`

### Role

`HostTaskLedger` is the core persistency engine holding the full state of tasks, their executions, and scheduler metadata. It provides transactional, idempotent methods for applying task-related actions, managing revisions, and maintaining an in-memory runtime view.

### Data Model

- **LedgerDocument**: The on-disk format with fields:
  - `schemaVersion`: Current ledger schema version.
  - `revision`: Monotonically increasing change revision number.
  - `tasks`: An array of `TaskRecord` objects representing each task.
  - `scheduler`: Snapshot metadata supporting task scheduling.
  - `recentRequests`: Cache of recent processed requests with their fingerprints for deduplication.

- **TaskRecord**: Core task data including task ID, title, prompt, executions, status, schedule, etc.

- **ExecutionRecord**: Represents a single execution attempt of a task, with start/end timestamps, sessionId, result, and error states.

- **PersistedScheduler**: Holds schedule-related state including timezone and ledger identifier.

### Important Interfaces / Types

- `LedgerState`: Current live ledger state exported by `HostTaskLedger` with revision, tasks, and scheduler info.  
- `OpenedRun`: Represents a running task + execution pair triggered by the host scheduler.  
- `OpenExecutionReference`: Lightweight snapshot referencing a running execution.  
- `DueScheduleReference`: Reference to the next run moment for a scheduled task.

### Key Features

- **Durable atomic file writes**: Ledger documents are serialized and saved atomically to disk using temporary files and renames to avoid corruption.  
- **Request deduplication**: Recent requests are cached by requestId and fingerprint to avoid reprocessing duplicates.  
- **Process liveness checks**: Robust handling of execution session owner processes, using platform-specific probing (`processState(pid)`, `/proc` reads, `ps` command, etc.) to detect zombie or dead processes locking the ledger.  
- **Legacy schema and migration support**: Includes schema versioning and conditional upgrades on load.  
- **Deep copy cloning** of tasks for safe state exposure.  
- **Filtering open executions** to track active runs.  

### Process State and Alive Detection

`processState(pid)` and `processIsAlive(pid)` perform nuanced platform checks:  
- On Linux, reading `/proc/<pid>/stat` for single-letter process states including zombie ('Z') detection.  
- On POSIX, fallback to spawning `ps -o stat=` as a subprocess.  
- Windows returns undefined state but uses `process.kill(pid, 0)` as a liveness probe.  
- Dead processes ('Z','X') are treated as non-alive to avoid stale PID locks blocking startup.

This avoids indefinite startup deadlock if a crashed host left stale child process PID locks.

---

## 3. Host Execution Runner: `HostExecutionRunner`

### Role

Handles launching sessions to execute task prompts via a Gateway interface, managing the lifecycle of an execution session, and dispatching command lines into sessions.

### Interfaces

- Accepts a `TypertGateway` for invoking remote APIs.  
- Works with `SessionCommandDispatcher` to run commands within a session.  
- Uses `TaskBoardWorkspaceRegistry` to validate workspace contexts before launch.  

### Features

- Controls the session creation/rename/prompt flow to start execution agents with correct runtime context.  
- Supports session reuse optimizations to avoid redundant session creation.  
- Wraps error scenarios like `SessionLaunchError` to recover and reconcile failed launches.

---

## 4. Task Board Host Service: `TaskBoardHostService`

### Overview

The main orchestrator coordinating the ledger, runner, and system power inhibitor. It manages polling, schedule ticking, session launching, and power management.

### Key Properties and Methods

- `ledger: HostTaskLedger` : The task ledger instance.  
- `runner: HostExecutionRunner` : The execution session launcher.  
- `power: PowerInhibitor` : The active power inhibitor to prevent idle sleep.  
- `start()` / `dispose()` : Start and dispose of scheduled polling and ticking intervals.  
- `apply(requestId, action, initiator)` : Apply task board actions atomically to the ledger, launching execution as needed.  
- Scheduling and session polling happen on set intervals (`SESSION_POLL_MS=5s`, `SCHEDULE_TICK_MS=30s`), augmented by manual triggers.  
- `setConfiguration(active: boolean, preventIdleSleep: boolean)` toggles active state and idle sleep prevention dynamically.

### Scheduling Logic (Ticking)

- The schedule tick evaluates which cron-scheduled tasks are due, launches one due run per tick to avoid overlap.  
- Honors task archived/disabled state and legacy schedule flags to skip inappropriate tasks.  
- Rolls schedule "next run" times forward using `nextRunAtMs` respecting local host timezone and DST.  
- Skips ticks on recovery with stale data to avoid duplicate runs.

### Session Polling & Reconciliation

- Polls the `HostExecutionRunner` for the status of running sessions.  
- Updates `power` inhibitor reasons with running session counts and armed schedules.  
- Tracks session idle IDs for session reuse optimization.

### Power Inhibitor Integration

- Calls `power.updateReasons()` with current running sessions and armed schedules count and session state.  
- Updates power inhibitor `enabled` state based on plugin active state and configuration for preventing idle sleep.  
- Reacts to power inhibitor phase changes with event emissions to subscribers.

---

## 5. Cron Schedule and DST Handling

### Validation and Parsing

- Cron expressions are validated by `isValidCron(expr: string): boolean` supporting 5-part cron syntax (minute, hour, day, month, weekday).  
- `parseCron(expr: string)` parses each field into sets of valid values, supporting ranges, lists, steps, and wildcards.  
- Supports normalization of weekday 7 → 0 (Sunday).  
- Rejects malformed or out-of-range expressions.

### Next Run Calculation (`nextRunAtMs`)

- Computes the next scheduled run time in host local timezone (Unix ms epoch) strictly after a given timestamp, honoring all cron fields correctly.  
- Supports crossing minute, hour, day, month, and weekday boundaries correctly.  
- Implements OR semantics between day-of-month and weekday restrictions per standard cron.  
- Returns undefined if no valid next run time found (e.g. impossible dates like Feb 30).  
- Correctly finds leap-day occurrences.

### DST Implications

- Runs scheduled with cron are evaluated in the host's local timezone, which implicitly handles DST transitions.  
- The host's timezone is discovered via `Intl.DateTimeFormat().resolvedOptions().timeZone`.  
- By storing `nextRunAt` as ms epochs, the scheduler rolls over timing accurately across DST switches.

---

## 6. Host API Routes

### `makeTaskBoardRoutes`

This function sets up HTTP routes exposed by the host webserver plugin to serve Task Board API endpoints:  

- `/api/task-board/state` (GET): Returns the current full ledger snapshot, including tasks, scheduler, and power status.  
- `/api/task-board/action` (POST): Accepts task board action envelopes (create, update, delete, import, schedule adjustments) and applies them atomically.  
- `/api/task-board/parse` (POST): Parses pasted text into task drafts via optional LLM service if installed.  
- `/api/task-board/events` (SSE): Streams task board event updates for UI synchronization.

### Route Security and Access Control

- Enforces request origin guard for same-origin and loopback socket checks.  
- Supports optional trusted authenticated proxy hosts with a signed proxy token header, preventing unauthorized remote manipulation.  
- Limits JSON body sizes and request methods strictly.  
- Provides detailed error responses via standardized JSON objects.

---

## 7. Power Inhibitor (`PowerInhibitor`)

### Purpose

The power inhibitor prevents the host system from entering idle sleep mode while there are active task executions, armed schedules, or uncertain session state. This ensures tasks keep running uninterrupted.

### Platform Support

- **macOS**: Spawns `/usr/bin/caffeinate` helper with flags to inhibit idle sleep and display sleeping (optional) referencing own PID.  
- **Windows**: Spawns PowerShell script using Win32 APIs with `SetThreadExecutionState` flags to inhibit system idle sleep.  
- **Linux**: Uses a static systemd idle inhibitor helper process, connected via stdin to prevent sleep.

Platforms unsupported for power inhibitor simply report "unsupported" phase and do not spawn any helper.

### Lifecycle and State Machine

- Enabled/disabled state toggles spawning or terminating the helper process.  
- Tracks multiple "reasons" to inhibit (number of running sessions, armed schedules, session state known).  
- Aggregates reasons into spawning a single power inhibitor instance or terminating it once reasons drop to zero.  
- Emits events signalling phase changes: `idle`, `acquiring`, `active`, `error`, `unsupported`.  
- Implements progressive retry/backoff on helper process failures, avoiding continuous crash loops.  
- Safely disposes helper on host shutdown or configuration changes.

---

## 8. Dataflow and Integration

The following diagram maps the main components and their interactions:

```mermaid
flowchart TB
  subgraph Host Environment
    HW["Host Machine / OS"]
    PowerInhibitor["PowerInhibitor\n(platform-specific)"]
  end

  subgraph TaskBoard Host Runtime
    Ledger["HostTaskLedger\n(persistent task/execution state)"]
    Runner["HostExecutionRunner\n(session launch & command dispatch)"]
    Service["TaskBoardHostService\n(scheduling, polling, power management)"]
    Routes["Host HTTP Routes\n(/api/task-board/* REST API)"]
  end

  subgraph External Services
    Gateway["TypertGateway\n(remote session RPC)"]
    WorkspaceRegistry["Workspace Registry\n(workspace validation)"]
    Commands["SessionCommandDispatcher\n(command execution interface)"]
  end

  ClientUI["Client UI\n(plotting & user triggers)"]

  HW --> PowerInhibitor
  PowerInhibitor -.-> Service

  Ledger <--> Service
  Runner <--> Service
  Service --> Routes
  Routes --> ClientUI

  Gateway --> Runner
  WorkspaceRegistry --> Runner
  Commands --> Runner
```

- `TaskBoardHostService` orchestrates the ledger state, polls running executions, fires schedule ticks to run due tasks, and updates the power inhibitor accordingly.  
- `HostTaskLedger` safely persists tasks, schedules, executions, and exposed snapshots for API usage.  
- `HostExecutionRunner` handles launching and commanding execution sessions via the `TypertGateway` RPC API, incorporating workspace and permission validations.  
- `Host HTTP Routes` expose RESTful endpoints protecting access through loopback and origin checks, facilitating client UI synchronization and commands.  
- `PowerInhibitor` interacts with host OS facilities to prevent idle sleep while tasks run or schedules are armed.

---

## 9. Summary of Key Classes and Functions

| Name                    | Location                      | Purpose                                                                         |
|-------------------------|-------------------------------|---------------------------------------------------------------------------------|
| `HostTaskLedger`        | `src/host-ledger.ts`          | Persistent on-disk ledger of tasks, executions, and schedule metadata.          |
| `HostExecutionRunner`   | `src/host-runner.ts`          | Launches and manages task execution sessions via gateway and commands.          |
| `TaskBoardHostService`  | `src/host-service.ts`         | Orchestrates ledger, runner, schedule ticking, session polling, and power state.|
| `makeTaskBoardRoutes`   | `src/host-routes.ts`          | Defines HTTP API routes for client UI and external access with security guards. |
| `PowerInhibitor`        | `src/power-inhibitor.ts`      | Platform-native idle sleep prevention helper process management.                 |
| `isValidCron`, `nextRunAtMs` | `src/core/schedule.ts`    | Validate and compute next schedule times supporting cron syntax and DST.        |
| `processState`, `processIsAlive` | `src/host-ledger.ts`    | Cross-platform subprocess state and liveness checking.                           |
| `promptText`            | `src/host-runner.ts`          | Compose execution prompt text wrapped with provenance and warnings.              |

---

## 10. Chronological Dataflow Example During a Schedule Tick

```mermaid
sequenceDiagram
    participant Service as TaskBoardHostService
    participant Ledger as HostTaskLedger
    participant Runner as HostExecutionRunner
    participant Power as PowerInhibitor

    Service->>Ledger: Query tasks with enabled schedules and nextRunAt <= now
    Ledger-->>Service: Return due scheduled tasks
    alt Due tasks found
        Service->>Ledger: Create execution record for due task
        Ledger-->>Service: Return execution info (OpenedRun)
        Service->>Runner: Launch new execution session for task
        Runner-->>Service: Return sessionId or error
        Service->>Ledger: Attach sessionId and mark execution started
        Service->>Power: Update reasons for running sessions and armed schedules
    else No due tasks
        Service->>Power: Update reasons only with armed schedules count
    end
```

During schedule ticks, only one due run is launched per tick to avoid concurrency conflicts, and schedule nextRunAt fields are rolled forward appropriately.

---

## 11. Power Inhibitor Lifecycle Statechart

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> acquiring: wake-up + prevent idle sleep
    acquiring --> active: helper ready
    active --> idle: all reasons cleared, helper stopped
    active --> error: helper crashes or errors
    error --> acquiring: retry with backoff timer
    idle --> unsupported: unsupported platform detected
```

This illustrates the transitions of the `PowerInhibitor` as it manages the platform-dependent helper process for power state control.

---

## Sources

- `packages/dsh-task-board/src/host-ledger.ts:1-176,180-903`  
- `packages/dsh-task-board/src/host-runner.ts:1-155`  
- `packages/dsh-task-board/src/host-service.ts:1-171,172-282`  
- `packages/dsh-task-board/src/host-routes.ts:1-160,161-258`  
- `packages/dsh-task-board/src/power-inhibitor.ts:1-239`  
- `packages/dsh-task-board/src/core/schedule.ts:1-227`  
- `packages/dsh-task-board/src/index.ts:1-142`  
- `packages/dsh-task-board/tests/host-ledger.spec.ts:1-152`  
- `packages/dsh-task-board/tests/host-service.spec.ts:1-154`  
- `packages/dsh-task-board/tests/host-runner.spec.ts:1-159`  
- `packages/dsh-task-board/tests/schedule.spec.ts:1-153`  
- `packages/dsh-task-board/tests/power-inhibitor.spec.ts:1-164`

---

