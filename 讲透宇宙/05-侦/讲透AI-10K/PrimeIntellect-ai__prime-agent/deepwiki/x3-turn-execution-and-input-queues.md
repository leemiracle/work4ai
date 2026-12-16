<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · extra page Turn Execution and Input Queues · fetched 2026-11-19 -->

# Turn Execution and Input Queues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-daemon/src/agent_engine/session_engine_impl.rs](crates/pa-daemon/src/agent_engine/session_engine_impl.rs)
- [crates/pa-daemon/src/agent_engine/tests/abort.rs](crates/pa-daemon/src/agent_engine/tests/abort.rs)
- [crates/pa-daemon/src/engine.rs](crates/pa-daemon/src/engine.rs)
- [crates/pa-daemon/src/prompt_admission.rs](crates/pa-daemon/src/prompt_admission.rs)
- [crates/pa-daemon/src/queue_commands.rs](crates/pa-daemon/src/queue_commands.rs)
- [crates/pa-daemon/src/worker/agent_message_tests.rs](crates/pa-daemon/src/worker/agent_message_tests.rs)
- [crates/pa-daemon/src/worker/queue.rs](crates/pa-daemon/src/worker/queue.rs)
- [crates/pa-daemon/src/worker/recovery_verdict_tests.rs](crates/pa-daemon/src/worker/recovery_verdict_tests.rs)
- [crates/pa-daemon/src/worker/session_core.rs](crates/pa-daemon/src/worker/session_core.rs)
- [crates/pa-daemon/src/worker/tests/goal_tests.rs](crates/pa-daemon/src/worker/tests/goal_tests.rs)
- [crates/pa-daemon/src/worker/turn.rs](crates/pa-daemon/src/worker/turn.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests.rs](crates/pa-daemon/src/worker/turn_stream_tests.rs)
- [crates/pa-daemon/src/worker/turn_stream_tests/queue.rs](crates/pa-daemon/src/worker/turn_stream_tests/queue.rs)
- [crates/pa-daemon/tests/abort_kernel_e2e.rs](crates/pa-daemon/tests/abort_kernel_e2e.rs)
- [crates/pa-daemon/tests/fd_lifecycle_e2e.rs](crates/pa-daemon/tests/fd_lifecycle_e2e.rs)
- [crates/pa-daemon/tests/steer_boundary_batch_e2e.rs](crates/pa-daemon/tests/steer_boundary_batch_e2e.rs)
- [crates/pa-daemon/tests/supervisor_e2e/read_goldens.rs](crates/pa-daemon/tests/supervisor_e2e/read_goldens.rs)

</details>



This page provides a detailed technical overview of turn execution and input queue management within the Prime Agent worker process (`pa-daemon`). It explicates how queued inputs (prompts) are admitted and dispatched, the distinction between steering and follow-up lanes, abort boundaries, interleaving of concurrent inputs, and the idle parking behavior tied to worker passivation.

---

## Purpose and Scope

The worker process manages sessions where user inputs and system directives are enqueued for sequential turn execution. This process ensures that prompt deliveries are managed distinctly based on priority and streaming behavior, that concurrent or aborted turns are handled robustly, and that idle sessions are passivated gracefully without losing state.

This page examines:
- The `TurnRunner` struct as the core driver for running turns [crates/pa-daemon/src/worker/turn.rs:14-34]().
- Input prompt admission and queueing logic distinguishing steering vs. follow-up lanes [crates/pa-daemon/src/worker/queue.rs:10-22]().
- Abort boundaries and concurrency gates during turn execution [crates/pa-daemon/src/worker/turn.rs:69-70]().
- Behavior when no work is queued: idle parking, kernel release, and passivation [crates/pa-daemon/src/worker/turn.rs:114-138]().
- Interleaving and awaiting behavior for races and shutdown events.
- The prompt admission registry for managing prompt lifecycles (`WorkerAdmissions`) [crates/pa-daemon/src/prompt_admission.rs:41-44]().
- Key integration points with the session engine trait (`SessionEngine`) [crates/pa-daemon/src/engine.rs:31-31]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-34`
- `crates/pa-daemon/src/worker/queue.rs:10-22`
- `crates/pa-daemon/src/prompt_admission.rs:41-44`
- `crates/pa-daemon/src/engine.rs:31-31`

---

## 1. Core Turn Runner: Controlling Turn Execution

At the heart of turn execution is the `TurnRunner` struct [crates/pa-daemon/src/worker/turn.rs:14-34](), which owns state references and synchronization primitives to coordinate turn streaming, input admission, and session passivation.

```rust
pub(super) struct TurnRunner {
    pub(crate) core: Arc<Mutex<SessionCore>>,
    pub(super) input_pauses: crate::session_input_pause::InputPauseTable,
    pub(super) prompt_admissions: crate::prompt_admission::WorkerAdmissions,
    pub(super) work_notify: Arc<Notify>,
    pub(super) idle_notify: Arc<Notify>,
    pub(crate) events: Arc<EventPump>,
    pub(super) engine: std::sync::Arc<dyn SessionEngine>,
    pub(super) recovery: Arc<Mutex<Option<WorkerRecoveryJournal>>>,
    pub(super) active_session_id: String,
    pub(super) roster_pushes: crate::roster_activity::RosterPushQueue,
    pub(super) user_bash: std::sync::Arc<crate::user_bash::UserBash>,
    pub(super) passivation: PassivationContext,
    pub(super) herdr: std::sync::Arc<std::sync::Mutex<crate::herdr::HerdrReporter>>,
}
```

- `core`: Session state with guarded fields (`SessionCore`) controlling input queues and lifecycle flags [crates/pa-daemon/src/worker/session_core.rs:13-102]().
- `input_pauses`: Tracks input pause states preventing prompt admission [crates/pa-daemon/src/worker/turn.rs:16]().
- `prompt_admissions`: Registry for prompt lifecycle admission and cancellation [crates/pa-daemon/src/worker/turn.rs:19]().
- `work_notify` and `idle_notify`: Async notifiers signaling new work or idle state [crates/pa-daemon/src/worker/turn.rs:20-21]().
- `events`: Session event broadcast channel (`EventPump`) [crates/pa-daemon/src/worker/turn.rs:22]().
- `engine`: The dynamic session engine trait object running prompt turns (`SessionEngine`) [crates/pa-daemon/src/worker/turn.rs:23]().
- `recovery`: Worker recovery state (`WorkerRecoveryJournal`) for durability [crates/pa-daemon/src/worker/turn.rs:24]().
- `user_bash`: Integration with user-interactive bash runtime control [crates/pa-daemon/src/worker/turn.rs:28]().
- `roster_pushes`: Queue for roster activity flushes to the supervisor [crates/pa-daemon/src/worker/turn.rs:26]().
- `herdr`: Shared reporter state related to pane rendering [crates/pa-daemon/src/worker/turn.rs:33]().
- `passivation`: Context to coordinate idle passivation with the supervisor [crates/pa-daemon/src/worker/turn.rs:29-42]().

### Main Execution Loop

The pivotal execution method is `run` [crates/pa-daemon/src/worker/turn.rs:45](), an async loop repeatedly checking for queued inputs to admit and run:

- Turn execution prefers the **steering lane** (`Lane::Steering`) if non-empty; otherwise it checks the **follow-up lane** (`Lane::FollowUp`) [crates/pa-daemon/src/worker/turn.rs:62-83]().
- Queues may be suspended during compacting or manual input pauses (`core.queued_input_suspended || core.compacting`) [crates/pa-daemon/src/worker/turn.rs:59]().
- After collecting a delivery batch for a lane via `gather_delivery_batch`, the runner marks the session busy, clears abort flags (`abort_requested = false`, `retry_abort_requested = false`), and dispatches the turn asynchronously [crates/pa-daemon/src/worker/turn.rs:63-83]().
- If no work is pending, the runner notifies idle listeners via `idle_notify.notify_waiters()`, updates activity timestamps, attempts kernel release via `maybe_release_settled_child_kernel()`, and establishes idle passivation timers [crates/pa-daemon/src/worker/turn.rs:114-138]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-139`
- `crates/pa-daemon/src/worker/session_core.rs:13-102`

---

## 2. Prompt Admission and Input Handling

Prompt inputs arrive via the worker's input handlers and flow through admission control:
- Validates session state and ensures the prompt is non-empty.
- Parses streaming behavior, admission IDs (`admissionId`), and custom messages [crates/pa-daemon/src/prompt_admission.rs:171-184]().
- Resumes queued input if input was suspended and streaming behavior dictates [crates/pa-daemon/src/queue_commands.rs:124]().
- Selects which lane the prompt is admitted to based on session busy state (`Lane::Steering` vs. `Lane::FollowUp`) [crates/pa-daemon/src/worker/turn.rs:62-83]().
- Enqueues the prompt respecting priority (`QueuePriority::Human`, `QueuePriority::Pinned`, `QueuePriority::Background`) via `enqueue_priority` [crates/pa-daemon/src/worker/queue.rs:105-132]().
- Registers the prompt admission ID in `PromptAdmissionTable` to track its lifecycle [crates/pa-daemon/src/prompt_admission.rs:41-93]().
- Emits roster deltas and signals `work_notify` to awaken the runner loop [crates/pa-daemon/src/queue_commands.rs:146]().

Sources:
- `crates/pa-daemon/src/prompt_admission.rs:41-184`
- `crates/pa-daemon/src/worker/queue.rs:105-132`
- `crates/pa-daemon/src/queue_commands.rs:124-146`

---

## 3. Abort Boundaries and Retry Policies

Before every turn execution, the runner clears `abort_requested` and `retry_abort_requested` flags [crates/pa-daemon/src/worker/turn.rs:69-70](). These flags control whether the current in-flight turn should be aborted prematurely as demanded by user cancellation or system retry logic.

Abort logic is embedded in the turn runner and `SessionEngine` so that:
- If an abort is requested mid-turn via `abort_in_flight_turn()`, the engine's fetches are cancelled immediately without waiting for the next streamed event [crates/pa-daemon/src/engine.rs:114](), [crates/pa-daemon/src/agent_engine/tests/abort.rs:98]().
- Completed or aborted turns settle cleanly with structural outcomes like `DoneAborted` or `TurnSettle` variants [crates/pa-daemon/src/worker/queue.rs:79-90](), [crates/pa-daemon/src/agent_engine/tests/abort.rs:146]().
- Retry aborts handle backoff state correctly [crates/pa-daemon/src/worker/turn.rs:70]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:69-82`
- `crates/pa-daemon/src/engine.rs:114`
- `crates/pa-daemon/src/worker/queue.rs:79-90`
- `crates/pa-daemon/src/agent_engine/tests/abort.rs:87-157`

---

## 4. Interleaving, Lanes, and Concurrency

The worker's queuing model handles concurrent prompt inputs by:
- Using distinct `Lane` enums (`Lane::Steering` and `Lane::FollowUp`) to separate immediate user steering commands from bulk queued prompts or agent messages [crates/pa-daemon/src/worker/queue.rs:10-22]().
- Delivering grouped batches through `gather_delivery_batch` according to `steering_mode` ("all" vs. "one-at-a-time") [crates/pa-daemon/src/worker/turn.rs:62-83](), [crates/pa-daemon/src/worker/session_core.rs:75-79]().
- Preventing admission of new items when `queued_input_suspended` or `compacting` is active [crates/pa-daemon/src/worker/turn.rs:59]().
- Managing queue mutations (`mutate_queued_message`) which validate expectations, update queues, and automatically resume worker input processing [crates/pa-daemon/src/queue_commands.rs:25-149]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:45-88`
- `crates/pa-daemon/src/worker/queue.rs:10-22`
- `crates/pa-daemon/src/queue_commands.rs:25-149`

---

## 5. Idle Park Behavior and Passivation

When the runner finds no queued work, it enters a parking state [crates/pa-daemon/src/worker/turn.rs:114-138]() where:
- The session is marked idle (`core.busy = false`) and `idle_notify.notify_waiters()` wakes any waiting tasks [crates/pa-daemon/src/worker/turn.rs:60, 114]().
- The last activity timestamp (`last_activity_ms`) is updated to current time [crates/pa-daemon/src/worker/turn.rs:119]().
- If the session is a parent-owned child, the worker releases its kernel to free resources via `maybe_release_settled_child_kernel()` [crates/pa-daemon/src/worker/turn.rs:123]().
- The worker evaluates whole-worker idle passivation gates via `can_passivate_worker()` and `idle_passivation_window()` before requesting a graceful worker stop [crates/pa-daemon/src/worker/turn.rs:130-137](), [crates/pa-daemon/src/agent_engine/session_engine_impl.rs:30-42]().

Sources:
- `crates/pa-daemon/src/worker/turn.rs:114-139`
- `crates/pa-daemon/src/agent_engine/session_engine_impl.rs:30-62`

---

## 6. Data Flow Summary Diagram

Title: "Turn Execution Data Flow"
```mermaid
flowchart TD
    PromptInput["PromptInput"]
    WorkerInputHandler["Worker::handle_prompt"]
    PromptAdmissionRegistry["PromptAdmissionTable"]
    SessionCore["SessionCore"]
    TurnRunner["TurnRunner::run"]
    SteeringQueue["steering VecDeque"]
    FollowupQueue["follow_up VecDeque"]
    SessionEngine["AgentSessionEngine"]
    EventPump["EventPump"]
    IdlePassivation["PassivationContext"]
    KernelRelease["release_settled_child_kernel"]
    SupervisorDaemon["SupervisorLink"]
    
    PromptInput --> WorkerInputHandler
    WorkerInputHandler -->|register admission| PromptAdmissionRegistry
    WorkerInputHandler -->|lock and enqueue| SessionCore
    SessionCore --> SteeringQueue
    SessionCore --> FollowupQueue
    SessionCore --> TurnRunner
    TurnRunner -->|batch dequeue| SteeringQueue
    TurnRunner -->|batch dequeue| FollowupQueue
    TurnRunner --> SessionEngine
    SessionEngine --> EventPump
    TurnRunner --> EventPump
    TurnRunner --> KernelRelease
    TurnRunner --> IdlePassivation
    IdlePassivation --> SupervisorDaemon
    KernelRelease --> SupervisorDaemon
```

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-139`
- `crates/pa-daemon/src/prompt_admission.rs:41-93`

---

## 7. Code Entities and Natural Language Mapping

Title: "Code Entity to Natural Language Mapping for Turn Execution"
```mermaid
graph LR
    NL_PromptAdmission["Prompt Admission (register/clear)"]
    NL_TurnExecution["Turn Execution (run / cancel / settle)"]
    NL_LaneQueues["Input Queues (steering vs follow-up)"]
    NL_AbortBoundary["Abort Boundaries (cancellation flags)"]
    NL_IdlePark["Idle Park / Passivation"]

    CE_TurnRunner["TurnRunner (crates/pa-daemon/src/worker/turn.rs)"]
    CE_SessionCore["SessionCore (crates/pa-daemon/src/worker/session_core.rs)"]
    CE_SessionEngine["AgentSessionEngine (crates/pa-daemon/src/agent_engine/session_engine_impl.rs)"]
    CE_PromptAdmissions["PromptAdmissionTable (crates/pa-daemon/src/prompt_admission.rs)"]
    CE_EventPump["EventPump (crates/pa-daemon/src/worker/turn.rs)"]

    NL_PromptAdmission --> CE_PromptAdmissions
    NL_TurnExecution --> CE_TurnRunner
    NL_TurnExecution --> CE_SessionEngine
    NL_LaneQueues --> CE_SessionCore
    NL_AbortBoundary --> CE_TurnRunner
    NL_IdlePark --> CE_TurnRunner

    CE_TurnRunner --> CE_SessionCore
    CE_TurnRunner --> CE_EventPump
    CE_SessionEngine --> CE_EventPump
```

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-34`
- `crates/pa-daemon/src/worker/session_core.rs:13-102`
- `crates/pa-daemon/src/agent_engine/session_engine_impl.rs:13-62`
- `crates/pa-daemon/src/prompt_admission.rs:41-93`

---

## 8. Summary of Key Functions and Traits

| Code Entity | Role | Relevant Functions |
|-------------|------|--------------------|
| `TurnRunner` [`crates/pa-daemon/src/worker/turn.rs:14-34`]() | Main loop that admits and runs queued prompts per turn, managing concurrency and passivation. | `run()`, `run_turn()`, `maybe_release_settled_child_kernel()` |
| `PromptAdmissionTable` [`crates/pa-daemon/src/prompt_admission.rs:41-44`]() | Registry for tracking and canceling prompt admissions keyed by session and admission ID. | `register()`, `rekey()`, `cancel_all_waiting()` |
| `SessionCore` [`crates/pa-daemon/src/worker/session_core.rs:13-102`]() | Protected session state containing queue lanes (`steering`, `follow_up`), lifecycle flags, and admit counters. | `has_ongoing_work()`, queue insert/dequeue |
| `SessionEngine` trait [`crates/pa-daemon/src/engine.rs:31-31`]() | Defines interface for running prompt turns, side questions, compactions, and releasing kernels. | `run_prompt()`, `release_settled_child_kernel()`, `can_passivate_worker()` |
| `EventPump` [`crates/pa-daemon/src/worker/turn.rs:22`]() | Broadcasts session events downstream after each turn or lifecycle event. | `subscribe()`, broadcast methods |

Sources:
- `crates/pa-daemon/src/worker/turn.rs:14-34`
- `crates/pa-daemon/src/prompt_admission.rs:41-93`
- `crates/pa-daemon/src/worker/session_core.rs:13-102`
- `crates/pa-daemon/src/engine.rs:31-31`

---

