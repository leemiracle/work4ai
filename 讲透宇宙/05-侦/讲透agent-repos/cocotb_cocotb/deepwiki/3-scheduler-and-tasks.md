<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 3 Scheduler and Tasks · fetched 2026-11-19 -->

# Scheduler and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/_event_loop.py](src/cocotb/_event_loop.py)
- [src/cocotb/task.py](src/cocotb/task.py)
- [src/cocotb/triggers.py](src/cocotb/triggers.py)
- [tests/test_cases/test_cocotb/Makefile](tests/test_cases/test_cocotb/Makefile)
- [tests/test_cases/test_cocotb/test_deprecated.py](tests/test_cases/test_cocotb/test_deprecated.py)
- [tests/test_cases/test_cocotb/test_edge_triggers.py](tests/test_cases/test_cocotb/test_edge_triggers.py)
- [tests/test_cases/test_cocotb/test_scheduler.py](tests/test_cases/test_cocotb/test_scheduler.py)
- [tests/test_cases/test_cocotb/test_timing_triggers.py](tests/test_cases/test_cocotb/test_timing_triggers.py)

</details>



This page provides an overview of cocotb's scheduler and task management system. The scheduler is the central event loop that coordinates concurrent task execution, while tasks are wrapped coroutines that can suspend and resume execution based on simulation events.

For detailed information about Task objects, coroutine patterns, and concurrent execution, see [Tasks and Coroutines](#3.1). For implementation details of the event loop, trigger priming, and scheduling algorithms, see [Scheduler Internals](#3.2). For information about triggers that tasks can await, see [Triggers](#4).

## Overview

The cocotb scheduler implements a cooperative multitasking system where user-written coroutines (wrapped as `Task` objects) execute concurrently by yielding control to each other at `await` statements. The scheduler manages when tasks run, suspends tasks waiting for simulation events, and resumes tasks when those events occur.

**Key Components:**

| Component | Module | Purpose |
|-----------|--------|---------|
| `EventLoop` | `cocotb._event_loop` | Main event loop, manages task queuing and execution cycles |
| `Task` | `cocotb.task` | Wrapper around coroutines, tracks state and outcome |
| `Trigger` | `cocotb._base_triggers`, `cocotb._gpi_triggers` | Events that tasks await (timers, edges, etc.) |
| `start_soon()` | `cocotb` | Schedule a coroutine to run as a Task |
| `create_task()` | `cocotb` | Create a Task without scheduling it |

Sources: [src/cocotb/_event_loop.py:35-43](), [src/cocotb/task.py:65-78](), [src/cocotb/triggers.py:1-30]()

## Scheduler and Task Architecture

```mermaid
graph TB
    subgraph "User Code"
        TEST["@cocotb.test<br/>async def my_test(dut)"]
        CORO["async def my_coro():<br/>    await Timer(10, 'ns')<br/>    await RisingEdge(dut.clk)"]
    end
    
    subgraph "Task Creation API"
        START_SOON["cocotb.start_soon(coro)"]
        CREATE_TASK["cocotb.create_task(coro)"]
    end
    
    subgraph "cocotb._event_loop.EventLoop"
        LOOP_RUN["run()"]
        SCHEDULE["schedule(func)"]
        CALLBACK_QUEUE["_callbacks: deque[ScheduledCallback]"]
    end
    
    subgraph "cocotb.task.Task"
        TASK_OBJ["Task Object"]
        TASK_STATE["_state: _TaskState"]
        TASK_CORO["_coro: Coroutine"]
        TASK_TRIGGER["_trigger: Trigger"]
        TASK_LOCALS["_locals: SimpleNamespace"]
        TASK_ADVANCE["_advance()"]
    end
    
    subgraph "Triggers"
        TIMER["Timer"]
        EDGE["RisingEdge/FallingEdge"]
        EVENT["Event"]
        TRIGGER_PRIME["_prime()"]
    end
    
    TEST --> START_SOON
    CORO --> START_SOON
    CORO --> CREATE_TASK
    
    START_SOON --> TASK_OBJ
    CREATE_TASK --> TASK_OBJ
    
    TASK_OBJ --> CALLBACK_QUEUE
    
    LOOP_RUN --> CALLBACK_QUEUE
    CALLBACK_QUEUE --> TASK_ADVANCE
    
    TASK_ADVANCE --> TIMER
    TASK_ADVANCE --> EDGE
    TASK_ADVANCE --> EVENT
    
    TIMER --> TRIGGER_PRIME
    EDGE --> TRIGGER_PRIME
    EVENT --> TRIGGER_PRIME
    
    TASK_STATE -.tracks.-> TASK_OBJ
    TASK_CORO -.wraps.-> TASK_OBJ
```

**Diagram: Scheduler and Task System Architecture**

This diagram shows how user coroutines are wrapped in `Task` objects and managed by the `EventLoop`. The loop maintains a queue of `ScheduledCallback` objects that advance tasks.

Sources: [src/cocotb/_event_loop.py:15-71](), [src/cocotb/task.py:65-116](), [src/cocotb/triggers.py:32-57]()

## Event Loop Model

The scheduler operates as a cooperative event loop. It processes callbacks until the queue is empty, at which point it may return control to the simulator bridge.

**1. Event Loop Execution ([src/cocotb/_event_loop.py:44-64]())**

The main loop runs whenever tasks are queued, processing them sequentially:

```mermaid
sequenceDiagram
    participant L as EventLoop.run()
    participant Q as _callbacks Queue
    participant C as ScheduledCallback
    participant T as Task._advance()
    
    loop While _callbacks not empty
        L->>Q: popleft()
        Q-->>L: cb
        L->>C: cb._run()
        C->>T: task._advance()
        Note over T: Coroutine resumes
    end
    
    Note over L: run_bridge_threads()
```

**Diagram: Event Loop Execution Sequence**

The event loop pops scheduled callbacks from the queue and runs them, which in turn advances the associated Task's coroutine.

Sources: [src/cocotb/_event_loop.py:44-64](), [src/cocotb/task.py:233-250]()

## Task Lifecycle and States

Tasks progress through several states during their lifetime, tracked by the `_TaskState` enum:

```mermaid
stateDiagram-v2
    [*] --> UNSTARTED: Task created via<br/>create_task()
    
    UNSTARTED --> SCHEDULED: start_soon() or<br/>await task
    UNSTARTED --> CANCELLED: task.cancel()
    
    SCHEDULED --> RUNNING: EventLoop runs<br/>ScheduledCallback
    
    RUNNING --> PENDING: Task yields<br/>Trigger
    RUNNING --> FINISHED: Task returns value
    RUNNING --> ERRORED: Task raises Exception
    RUNNING --> CANCELLED: task.cancel()
    
    PENDING --> SCHEDULED: Trigger fires
    PENDING --> CANCELLED: task.cancel()
    
    FINISHED --> [*]
    ERRORED --> [*]
    CANCELLED --> [*]
```

**Diagram: Task State Machine**

Tasks transition between states as they are created, scheduled, executed, suspended on triggers, and completed.

Sources: [src/cocotb/task.py:53-63](), [src/cocotb/task.py:233-300]()

**Task State Summary:**

| State | Description |
|-------|-------------|
| `UNSTARTED` | Task created, but never run and not scheduled. |
| `SCHEDULED` | Task queued to run soon in the `EventLoop`. |
| `PENDING` | Task waiting for a `Trigger` to fire. |
| `RUNNING` | Task is currently executing its coroutine. |
| `FINISHED` | Task has finished with a value. |
| `ERRORED` | Task has finished with an Exception. |
| `CANCELLED` | Task was cancelled before it finished. |

Sources: [src/cocotb/task.py:53-63]()

## Creating and Managing Tasks

cocotb provides two primary methods for task creation via the top-level API:

### cocotb.start_soon()

Immediately schedules a coroutine to run as a task. This is the most common way to fork concurrent execution in a test.

```python
# Example from test_scheduler.py
async def coro():
    await Timer(1000, "ns")

task = cocotb.start_soon(coro())
# Task is now in SCHEDULED state and will run in this or the next loop cycle
```

Sources: [src/cocotb/task.py:69-70](), [tests/test_cases/test_cocotb/test_scheduler.py:60]()

### cocotb.create_task()

Creates a `Task` object without scheduling it. The task will only begin execution when it is explicitly scheduled or awaited.

```python
# Example logic
task = cocotb.create_task(my_coro())
# task._state is UNSTARTED
await task # Task is now scheduled and the current task waits for it
```

Sources: [src/cocotb/task.py:68-69]()

### Task-Local Storage

Each `Task` provides a `locals` namespace for storing task-specific data, accessible via `current_task()`.

```python
# From src/cocotb/task.py:125-135
def get_rng() -> random.Random:
    try:
        return current_task().locals.rng
    except AttributeError:
        rng = random.Random()
        current_task().locals.rng = rng
        return rng
```

Sources: [src/cocotb/task.py:118-144]()

## Task Cancellation

Tasks can be cancelled using the `cancel()` method. Cancellation propagates a `CancelledError` into the coroutine.

```python
# From tests/test_cases/test_cocotb/test_scheduler.py:60-64
task = cocotb.start_soon(coro())
await Timer(1)
task.cancel()
```

- If a task is waiting on a trigger, it is removed from the trigger's listeners and scheduled to run immediately to handle the cancellation.
- Repeated calls to `cancel()` are safe and do not crash the scheduler.

Sources: [src/cocotb/task.py:388-429](), [tests/test_cases/test_cocotb/test_scheduler.py:151-163]()

## Trigger Interaction

The scheduler's primary job is to bridge simulation time and Python execution. When a task `await`s a trigger (like `Timer` or `RisingEdge`), the task is placed in the `PENDING` state.

1. **Priming**: The trigger is "primed", which often involves registering a callback with the simulator's GPI (General Programming Interface).
2. **Firing**: When the simulation event occurs, the GPI triggers a callback.
3. **Rescheduling**: The scheduler receives the callback and moves the associated task from `PENDING` back to `SCHEDULED`.

Sources: [src/cocotb/task.py:58-59](), [src/cocotb/triggers.py:18-29](), [tests/test_cases/test_cocotb/test_scheduler.py:167-184]()

## TaskManager

The `TaskManager` class provides a mechanism for managing groups of tasks, often used to ensure background tasks are cleaned up when a primary execution block finishes.

Sources: [src/cocotb/triggers.py:30](), [tests/test_cases/test_cocotb/Makefile:30]()

---

