<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwego/eino · page 4 Graph Execution System · fetched 2026-11-19 -->

# Graph Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adk/agentic_react_test.go](adk/agentic_react_test.go)
- [compose/checkpoint.go](compose/checkpoint.go)
- [compose/checkpoint_test.go](compose/checkpoint_test.go)
- [compose/graph_call_options.go](compose/graph_call_options.go)
- [compose/graph_run.go](compose/graph_run.go)

</details>



This document describes the internal execution engine that runs compiled graphs in Eino. The execution system is responsible for scheduling nodes, managing data flow through channels, coordinating parallel/sequential execution, and handling interrupts and checkpoints. 

For information about constructing and compiling graphs, see [Graph Composition System](#3). For information about interrupt system architecture across all components, see [Interrupt System Architecture](#7.3). 

For deep technical details, refer to the child pages:
- **Execution Engine and Runner**: [Execution Engine and Runner](#4.1)
- **Task Manager and Channel System**: [Task Manager and Channel System](#4.2)
- **Checkpointing and Interrupts**: [Checkpointing and Interrupts](#4.3)
- **Serialization and State Persistence**: [Serialization and State Persistence](#4.4)

## Overview

The graph execution system transforms a compiled graph structure into a running computation. It operates as a state machine that iteratively determines node readiness, submits ready nodes as tasks, executes them concurrently or sequentially, updates channels, and checks for termination conditions or interrupts [compose/graph_run.go:109-359](), [compose/graph_manager.go:189-350]().

Sources: [compose/graph_run.go:109-359](), [compose/graph_manager.go:189-350]()

## Code Entity Space Mapping

The following diagrams map the conceptual execution flow and persistence models to specific Go entities and structures in the Eino codebase.

### Execution Coordinator Mapping
This diagram shows how execution orchestration components are represented by structs and interfaces in code.

```mermaid
graph LR
    subgraph "Execution Orchestration"
        Runner["runner struct<br/>(compose/graph_run.go)"]
        TaskManager["taskManager struct<br/>(compose/graph_manager.go)"]
        ChannelManager["channelManager struct<br/>(compose/graph_manager.go)"]
    end

    subgraph "Execution Units"
        Task["task struct<br/>(compose/graph_manager.go)"]
        ChanCall["chanCall struct<br/>(compose/graph_run.go)"]
        Runnable["composableRunnable struct<br/>(compose/graph_compile.go)"]
    end

    Runner -->|"owns"| TaskManager
    Runner -->|"owns"| ChannelManager
    Runner -->|"creates"| Task
    Task -->|"executes"| ChanCall
    ChanCall -->|"wraps"| Runnable
    TaskManager -->|"manages lifecycle of"| Task
```
Sources: [compose/graph_run.go:31-84](), [compose/graph_manager.go:115-283]()

### State and Interrupt Mapping
This diagram associates persistence and interrupt entities with their code definitions.

```mermaid
graph TD
    subgraph "Persistence Entities"
        CP["checkpoint struct<br/>(compose/checkpoint.go)"]
        Store["CheckPointStore interface<br/>(compose/checkpoint.go)"]
        Serializer["Serializer interface<br/>(compose/checkpoint.go)"]
    end

    subgraph "Interrupt Entities"
        Signal["InterruptSignal struct<br/>(internal/core/interrupt.go)"]
        Ctx["InterruptCtx struct<br/>(internal/core/interrupt.go)"]
        Address["Address type<br/>(internal/core/interrupt.go)"]
    end

    CP -->|"stored in"| Store
    CP -->|"marshaled by"| Serializer
    CP -->|"contains"| Address
    Signal -->|"produces"| Ctx
    Runner["runner"] -->|"returns"| Signal
```
Sources: [compose/checkpoint.go:51-117](), [compose/graph_run.go:226-234](), [compose/graph_call_options.go:72-85]()

## Core Subsystems

The graph execution system is organized into four major subsystems, detailed in their respective child pages:

### 1. Execution Engine and Runner
The `runner` struct coordinates the execution lifecycle [compose/graph_run.go:43-84](). It exposes synchronous (`invoke`) [compose/graph_run.go:85-87]() and streaming (`transform`) [compose/graph_run.go:89-96]() entry points, wrapping graph nodes into `composableRunnable` instances and supporting Pregel and DAG execution modes.
For details, see [Execution Engine and Runner](#4.1).

### 2. Task Manager and Channel System
The `taskManager` handles task submission, synchronization, and worker goroutine lifecycles [compose/graph_manager.go:269-283](). Concurrently, the `channelManager` manages data flow via the `channel` interface, supporting pre/post-handlers and fan-in merge configurations.
For details, see [Task Manager and Channel System](#4.2).

### 3. Checkpointing and Interrupts
The checkpointing system saves and restores graph execution state via `CheckPointStore` [compose/checkpoint.go:53](). It handles node-level interrupts via `Interrupt()` and `StatefulInterrupt()` [compose/interrupt.go:110-137]() as well as external graph cancellations via `WithGraphInterrupt` [compose/graph_call_options.go:78-88]().
For details, see [Checkpointing and Interrupts](#4.3).

### 4. Serialization and State Persistence
State persistence relies on `InternalSerializer` [compose/checkpoint.go:201]() and type registration mechanisms (`schema.Register` and `schema.RegisterName`) [compose/checkpoint.go:31-36]() to serialize checkpoints and channels reliably.
For details, see [Serialization and State Persistence](#4.4).

Sources: [compose/graph_run.go:31-96](), [compose/graph_manager.go:269-283](), [compose/checkpoint.go:31-65](), [compose/interrupt.go:110-137](), [compose/graph_call_options.go:78-88]()

---

