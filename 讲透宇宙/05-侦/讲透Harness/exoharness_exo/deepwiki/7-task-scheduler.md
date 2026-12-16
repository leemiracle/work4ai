<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 7 Task Scheduler · fetched 2026-11-13 -->

# Task Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/Cargo.toml](crates/executor/Cargo.toml)
- [crates/executor/src/conversation_wakeup.rs](crates/executor/src/conversation_wakeup.rs)
- [crates/executor/src/scheduler_runtime.rs](crates/executor/src/scheduler_runtime.rs)
- [crates/executor/src/scheduler_store.rs](crates/executor/src/scheduler_store.rs)
- [crates/executor/src/scheduler_types.rs](crates/executor/src/scheduler_types.rs)
- [exo/scheduler-runner/src/main.rs](exo/scheduler-runner/src/main.rs)
- [website/docs-src/concepts/task-scheduler.md](website/docs-src/concepts/task-scheduler.md)

</details>



The Task Scheduler is an executor-level subsystem responsible for managing and executing recurring work within sandboxes. It operates independently of active user interaction, allowing agents to perform background operations such as monitoring external feeds, running periodic tests, or maintaining system state [website/docs-src/concepts/task-scheduler.md:8-12]().

## System Architecture

The scheduling system consists of a storage layer (`SchedulerStore`), a set of management tools exposed to the agent (e.g., `schedule_sandbox_task`), and a dedicated background process (`exo-scheduler-runner`) [website/docs-src/concepts/task-scheduler.md:13-16]().

### The Execution Pipeline

The `exo-scheduler-runner` binary periodically triggers the `run_due_tasks` function [exo/scheduler-runner/src/main.rs:75-77](). The execution follows a strict claim/execute/report pipeline:

1.  **Claim**: The runner identifies tasks whose `next_run_at_ms` is in the past and attempts to claim them using a lease mechanism to prevent duplicate execution [crates/executor/src/scheduler_store.rs:89-94]().
2.  **Backlog Management**: The scheduler evaluates missed fires based on the task's `MissedPolicy` (`Skip`, `Once`, or `All`) to determine how many runs are owed after downtime [crates/executor/src/scheduler_types.rs:77-89]().
3.  **Sandbox Resolution**: Based on the `ScheduledTaskSandboxMode`, the scheduler ensures the appropriate sandbox environment exists (Agent, Conversation, or TaskFresh) [crates/executor/src/scheduler_runtime.rs:8-9]().
4.  **Setup & Execute**: If a `setup_command` is defined, it is executed first. If it succeeds, the primary `command` is then executed [crates/executor/src/scheduler_runtime.rs:12-15]().
5.  **Persistence**: Results (stdout, stderr, exit codes) are recorded in a `ScheduledTaskRunRecord` and stored in the `SchedulerStore` [crates/executor/src/scheduler_runtime.rs:140-152]().
6.  **Reporting**: The scheduler "wakes up" the target conversation by sending a message containing the run results and the `report_prompt` [crates/executor/src/scheduler_runtime.rs:91]().

### Code Entity Mapping: Execution Flow

The following diagram maps the conceptual execution flow to specific Rust functions and types.

"Task Execution Flow"
```mermaid
graph TD
    subgraph "exo-scheduler-runner binary"
        Main["main()"] -- "calls" --> RDT["run_due_tasks()"]
    end

    subgraph "crates/executor/src/scheduler_runtime.rs"
        RDT -- "claims via" --> Store["SchedulerStore"]
        RDT -- "iterates" --> RT["run_task()"]
        RT -- "evaluates" --> MP["plan_missed_fires()"]
        RT -- "executes" --> FO["fire_once()"]
        FO -- "wakes" --> Wakeup["send_conversation_wakeup()"]
    end

    subgraph "crates/executor/src/scheduler_types.rs"
        STR["ScheduledTaskRecord"]
        STRUN["ScheduledTaskRunRecord"]
        MPOL["MissedPolicy"]
    end

    RT -- "updates" --> STR
    FO -- "creates" --> STRUN
    MP -- "uses" --> MPOL
```
Sources: [crates/executor/src/scheduler_runtime.rs:46-60](), [crates/executor/src/scheduler_runtime.rs:104-122](), [crates/executor/src/scheduler_runtime.rs:124-185](), [exo/scheduler-runner/src/main.rs:74-97]().

## ScheduledTaskRecord

The `ScheduledTaskRecord` is the source of truth for a task, including its schedule grid and current state.

| Field | Description |
| :--- | :--- |
| `schedule` | A cron string or alias (e.g., `@every 10m`, `@at <time>`) [crates/executor/src/scheduler_types.rs:33](). |
| `anchor_ms` | The origin of the schedule grid to prevent drift [crates/executor/src/scheduler_types.rs:49-52](). |
| `sandbox_mode` | Determines the sandbox lifecycle (Agent, Conversation, or TaskFresh) [crates/executor/src/scheduler_types.rs:131-138](). |
| `missed` | The `MissedPolicy` determining catch-up behavior [crates/executor/src/scheduler_types.rs:77-89](). |
| `report_prompt` | Instruction to the model on how to summarize results [crates/executor/src/scheduler_types.rs:41](). |
| `lease` | Current execution lock to prevent concurrent runs [crates/executor/src/scheduler_types.rs:155-159](). |

Sources: [crates/executor/src/scheduler_types.rs:24-70](), [website/docs-src/concepts/task-scheduler.md:29-40]().

## Durability and Redelivery

To ensure reliability, the scheduler uses an "at-least-once" delivery guarantee for conversation wakeups.

### Pending Fires
Before attempting a wakeup, the scheduler writes a `ScheduledFireRecord` to disk [crates/executor/src/scheduler_store.rs:147-156](). This record includes the full prompt intended for the conversation. Once the wakeup is confirmed by the harness, the fire record is marked as delivered [crates/executor/src/scheduler_store.rs:92-94]().

### Recovery on Startup
When `exo-scheduler-runner` starts, it calls `redeliver_pending_wakes` [crates/executor/src/scheduler_runtime.rs:71-74](). This function scans for fires that were recorded but never confirmed (e.g., due to a crash) and re-attempts the wakeup [crates/executor/src/scheduler_runtime.rs:75-97]().

Sources: [crates/executor/src/scheduler_runtime.rs:71-98](), [crates/executor/src/scheduler_types.rs:168-180](), [exo/scheduler-runner/src/main.rs:68-73]().

## Conversation Wakeup

Wakeups are the mechanism by which background tasks re-engage the LLM.

### Wakeup Mechanism
The system uses a `WakeupFileLock` to serialize access to a conversation [crates/executor/src/conversation_wakeup.rs:27](). This ensures that a scheduler wakeup does not interleave with a user message in a way that corrupts the event log. The `send_conversation_wakeup` function injects a new `User` message into the conversation, triggering the standard `HarnessExecutor` turn loop [crates/executor/src/conversation_wakeup.rs:14-19]().

### Code Entity Mapping: Wakeup Logic

"Wakeup Synchronization"
```mermaid
graph TD
    subgraph "crates/executor/src/conversation_wakeup.rs"
        SCW["send_conversation_wakeup()"]
        WFL["WakeupFileLock::acquire()"]
        CSL["conversation_send_lock()"]
    end

    subgraph "crates/executor/src/scheduler_runtime.rs"
        FO["fire_once()"] -- "calls" --> SCW
    end

    subgraph "Harness Interfaces"
        HC["HarnessConversation::send()"]
    end

    SCW -- "locks" --> WFL
    WFL -- "guards" --> HC
    HC -- "uses" --> CSL
```
Sources: [crates/executor/src/conversation_wakeup.rs:14-36](), [crates/executor/src/conversation_wakeup.rs:38-67](), [crates/executor/src/conversation_wakeup.rs:102-113]().

## Scheduler Store

The `SchedulerStore` manages the persistence of tasks, runs, and pending fires in the `.exo/scheduled-tasks/` directory [crates/executor/src/scheduler_store.rs:14-21]().

*   **Tasks**: Stored as individual JSON files in the `tasks/` subdirectory [crates/executor/src/scheduler_store.rs:118-123]().
*   **Runs**: Execution history is stored per-task [crates/executor/src/scheduler_store.rs:182]().
*   **Fires**: Pending wakeups are stored in `pending-fires/` until confirmed [crates/executor/src/scheduler_store.rs:151-152]().

Sources: [crates/executor/src/scheduler_store.rs:1-179]().

---

