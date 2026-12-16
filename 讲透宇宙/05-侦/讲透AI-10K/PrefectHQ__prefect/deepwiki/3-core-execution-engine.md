<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 3 Core Execution Engine · fetched 2026-11-19 -->

# Core Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/prefect/cli/config.py](src/prefect/cli/config.py)
- [src/prefect/cli/profile.py](src/prefect/cli/profile.py)
- [src/prefect/context.py](src/prefect/context.py)
- [src/prefect/deployments/deployments.py](src/prefect/deployments/deployments.py)
- [src/prefect/deployments/runner.py](src/prefect/deployments/runner.py)
- [src/prefect/engine.py](src/prefect/engine.py)
- [src/prefect/flow_engine.py](src/prefect/flow_engine.py)
- [src/prefect/flows.py](src/prefect/flows.py)
- [src/prefect/futures.py](src/prefect/futures.py)
- [src/prefect/results.py](src/prefect/results.py)
- [src/prefect/runner/__init__.py](src/prefect/runner/__init__.py)
- [src/prefect/runner/runner.py](src/prefect/runner/runner.py)
- [src/prefect/runner/server.py](src/prefect/runner/server.py)
- [src/prefect/states.py](src/prefect/states.py)
- [src/prefect/task_engine.py](src/prefect/task_engine.py)
- [src/prefect/tasks.py](src/prefect/tasks.py)
- [src/prefect/transactions.py](src/prefect/transactions.py)
- [tests/cli/test_config.py](tests/cli/test_config.py)
- [tests/cli/test_profile.py](tests/cli/test_profile.py)
- [tests/results/test_flow_results.py](tests/results/test_flow_results.py)
- [tests/results/test_result_store.py](tests/results/test_result_store.py)
- [tests/results/test_task_results.py](tests/results/test_task_results.py)
- [tests/runner/test_runner.py](tests/runner/test_runner.py)
- [tests/test_context.py](tests/test_context.py)
- [tests/test_flow_engine.py](tests/test_flow_engine.py)
- [tests/test_flows.py](tests/test_flows.py)
- [tests/test_futures.py](tests/test_futures.py)
- [tests/test_states.py](tests/test_states.py)
- [tests/test_task_engine.py](tests/test_task_engine.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_transactions.py](tests/test_transactions.py)

</details>



The Core Execution Engine is the heart of Prefect's workflow orchestration system, responsible for executing flows and tasks, managing their state transitions, and coordinating distributed execution. This system encompasses the fundamental abstractions and runtime components that enable Prefect to execute user-defined workflows reliably and at scale.

This is a **PARENT** page that provides a high-level overview of the execution subsystem.

## Core Components Overview

The execution engine is built around several key abstractions that work together to provide a robust workflow execution platform:

Title: Core Execution Engine Architecture
```mermaid
graph TB
    subgraph "Core Abstractions"
        Flow["Flow Class<br/>prefect.flows.Flow"]
        Task["Task Class<br/>prefect.tasks.Task"] 
        State["State Objects<br/>prefect.states.State"]
        Future["PrefectFuture<br/>prefect.futures.PrefectFuture"]
    end
    
    subgraph "Execution Runtime"
        Engine["Engine Entrypoint<br/>prefect.engine"]
        FlowEngine["Flow Engine<br/>prefect.flow_engine"]
        TaskEngine["Task Engine<br/>prefect.task_engine"]
        TaskRunner["TaskRunner Abstraction<br/>prefect.task_runners.TaskRunner"]
    end
    
    subgraph "State & Results"
        StateManagement["State Transitions<br/>prefect._internal.states"]
        ResultStore["ResultStore<br/>prefect.results.ResultStore"]
        Context["Execution Context<br/>prefect.context.FlowRunContext"]
    end
    
    Flow --> Task
    Task --> TaskRunner
    TaskRunner --> Future
    Engine --> FlowEngine
    FlowEngine --> Flow
    FlowEngine --> State
    State --> StateManagement
    Future --> ResultStore
    FlowEngine --> Context
```

Sources: [src/prefect/engine.py:1-87](), [src/prefect/flows.py:145-182](), [src/prefect/tasks.py:125-162](), [src/prefect/futures.py:37-85](), [src/prefect/context.py:112-142](), [src/prefect/task_engine.py:233-250]()

## Flows and Tasks

Flows and tasks are the primary building blocks of Prefect workflows. 

- **Flows**: Represent the top-level workflow definition. They orchestrate the execution of tasks and subflows, handle parameter validation via Pydantic, and manage the overall flow run lifecycle. Defined via the `@flow` decorator which instantiates the `Flow` class [src/prefect/flows.py:145-182]().
- **Tasks**: The fundamental units of work. They support advanced features like retries with exponential backoff, caching via `CachePolicy`, and concurrent execution via task runners. Defined via the `@task` decorator which instantiates the `Task` class [src/prefect/tasks.py:125-162]().

For details on defining and configuring these entities, see [Flows and Tasks](#3.1).

Sources: [src/prefect/flows.py:145-439](), [src/prefect/tasks.py:30-162]()

## Execution Engine and State Management

The execution engine (found in `engine.py`, `flow_engine.py`, and `task_engine.py`) is responsible for the actual "running" of code. It manages:

- **State Transitions**: Moving runs through states like `Pending`, `Running`, `Completed`, or `Failed` using logic in `prefect.states` and internal state utilities [src/prefect/task_engine.py:92-102]().
- **Signal Handling**: Using `handle_engine_signals` to react to `Abort`, `Pause`, or `TerminationSignal` from the orchestrator to ensure graceful exits [src/prefect/engine.py:62-131]().
- **Result Handling**: Interfacing with the `ResultStore` to persist outputs, handle serialization, and manage caching policies [src/prefect/results.py:79-160]().
- **Transactions**: Managing atomic units of work, isolation levels, and rollback/commit logic via the `Transaction` abstraction [src/prefect/task_engine.py:104-110]().

For details on the internal mechanics of the execution loop and state machine, see [Execution Engine and State Management](#3.2).

Sources: [src/prefect/engine.py:62-131](), [src/prefect/task_engine.py:92-110](), [src/prefect/states.py:78-184](), [src/prefect/results.py:79-160]()

## Task Runners

Task runners provide the strategy for executing tasks. While the flow logic determines *what* to run, the task runner determines *how* and *where* it runs.

- **ThreadPoolTaskRunner**: The default runner that executes tasks concurrently in separate threads within the same process [src/prefect/flows.py:163-164]().
- **ProcessPoolTaskRunner**: Executes tasks in separate processes for true parallelism and CPU-bound isolation.
- **Distributed Runners**: Integrations like Dask and Ray allow for scaling across multiple machines.

For details on the different task runner implementations and their concurrency models, see [Task Runners](#3.3).

Sources: [src/prefect/flows.py:163-164](), [src/prefect/futures.py:192-220]()

## Logging System

Prefect provides a context-aware logging system that automatically associates logs with the correct flow or task run.

- **Contextual Logging**: Functions like `get_run_logger()` retrieve a logger that is pre-configured with the current run's metadata from the `FlowRunContext` or `TaskRunContext` [src/prefect/logging/loggers.py:65-73]().
- **Print Redirection**: Optionally redirects standard `print` statements to the Prefect logger [src/prefect/task_engine.py:78-78]().

For details on logging configuration and usage, see [Logging System](#3.4).

Sources: [src/prefect/logging/loggers.py:65-73](), [src/prefect/task_engine.py:78-78]()

## Bundles and Assets

The execution engine also integrates with systems for packaging code and tracking data lineage:

- **Bundles**: The `prefect.bundles` system allows packaging flow code and its dependencies into distributable archives (e.g., zip files). This ensures consistent execution environments. The `BundleLauncher` [src/prefect/flows.py:111-111]() and `execute_bundle_in_subprocess` [src/prefect/runner/runner.py:87-87]() are key components in this process.
- **Assets**: The `prefect.assets` system, using the `@materialize` decorator, provides a way to track data lineage. It allows users to define and manage data assets produced or consumed by flows and tasks, ensuring visibility into data transformations. `AssetContext` [src/prefect/context.py:136-142]() is used to manage asset-related metadata during execution.

For detailed information on packaging flows and tracking data, see [Bundles and Assets](#3.5).

Sources: [src/prefect/flows.py:111-111](), [src/prefect/runner/runner.py:87-87](), [src/prefect/context.py:136-142]()

## Execution Entry Point

The `prefect.engine` module serves as the primary entry point when a flow run is started in a new process by a worker or runner, typically via `python -m prefect.engine`.

Title: Flow Execution Startup Sequence
```mermaid
sequenceDiagram
    participant OS as Operating System
    participant E as prefect.engine
    participant FE as prefect.flow_engine
    participant C as PrefectClient
    
    OS->>E: python -m prefect.engine [flow_run_id]
    E->>C: load_flow_run(flow_run_id) [src/prefect/engine.py:161]
    C-->>E: FlowRun Object
    E->>FE: load_flow(flow_run) [src/prefect/engine.py:165]
    FE-->>E: Flow Object
    rect "Signal Handling Context"
        E->>E: handle_engine_signals() [src/prefect/engine.py:152]
        E->>FE: run_flow(flow, flow_run) [src/prefect/engine.py:178]
        FE->>FE: Execute User Callable
    end
```

Sources: [src/prefect/engine.py:134-182](), [src/prefect/flow_engine.py:103-103]()

---

