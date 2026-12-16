<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 6 Execution · fetched 2026-11-19 -->

# Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/start_task.yaml](configs/start_task.yaml)

</details>



## Purpose and Scope

This document describes the execution architecture of AgentBench, focusing on how tasks are assigned, executed, and managed within the framework. The execution layer is responsible for distributing tasks to workers, managing the lifecycle of task sessions, and coordinating communication between agents and tasks. 

In the latest version (AgentBench FC), the framework integrates with [AgentRL](https://github.com/THUDM/AgentRL) for distributed task management. For details on task configuration, see [Task Configuration](#5.1).

## Overview of Execution Framework

The execution framework in AgentBench consists of three main components:

1.  **Task Controller**: Central coordinator that manages workers and assigns sessions.
2.  **Task Workers**: Processes that execute specific tasks and interface with agents.
3.  **Task Assigner**: Component that distributes tasks based on configuration and resource availability.

### System Components and Code Entities

The following diagram maps high-level execution components to their specific code implementations.

```mermaid
graph TD
    subgraph "Execution Layer (AgentRL)"
        TC["TaskController (src.server.task_controller)"]
        TW["TaskWorker (src.server.task_worker)"]
        TA["Assigner (src.assigner)"]
    end
    
    subgraph "Communication Protocol"
        TC -- "/start_sample" --> TW
        TW -- "Worker Registration" --> TC
        TA -- "Sample Requests" --> TC
    end

    subgraph "Infrastructure"
        TW -- "Docker.sock" --> Containers["Task Environments (OS/DB/etc)"]
        Redis["Redis (Container Allocation)"]
    end

    TA -- "ConfigLoader" --> YAML["configs/start_task.yaml"]
```
Sources: [src/server/task_controller.py:1-20](), [src/server/task_worker.py:1-15](), [README.md:46-63]()

## Deployment with Docker Compose

AgentBench supports a quick one-command setup for containerized tasks using Docker Compose. This starts the entire stack including the Controller, Workers, and required middleware like Redis.

```shell
docker compose -f extra/docker-compose.yml up
```

This stack includes:
*   **AgentRL Controller**: The central management node.
*   **Task Workers**: Individual workers for `alfworld`, `dbbench`, `knowledgegraph`, `os_interaction`, and `webshop`.
*   **Middleware**: Redis server for container allocation and Freebase server for KG tasks.

Sources: [README.md:46-63]()

## Component Details

### Task Controller
The `TaskController` class manages the registration of workers and the lifecycle of interaction sessions. It exposes a REST API to handle heartbeats, session creation, and interaction routing between agents and task environments.

For details, see [Task Controller](#6.1).

### Task Workers
Task Workers are the execution units. Each worker runs a specific task (e.g., `os_interaction`) and manages the underlying resources, such as Docker containers. They register themselves with the Controller and report their capacity.

For details, see [Task Workers](#6.2).

### Task Assigner
The `Assigner` class manages the high-level distribution of task samples. It reads the assignment configuration (e.g., `configs/start_task.yaml`), determines which samples need to be run, and communicates with the Controller to initiate execution.

For details, see [Task Assigner](#6.3).

## Execution Sequence

The following diagram illustrates the startup and execution sequence when running a benchmark.

```mermaid
sequenceDiagram
    participant TA as Assigner (src.assigner)
    participant TC as TaskController (src.server.task_controller)
    participant TW as TaskWorker (src.server.task_worker)
    participant Task as Task (src.tasks)

    Note over TC, TW: System Startup
    TW->>TC: Register Worker (Capacity/Address)
    
    Note over TA, Task: Execution Flow
    TA->>TC: POST /start_sample (TaskName, Index)
    TC->>TC: Select Worker (Max Flow/Capacity)
    TC->>TW: POST /start_sample
    TW->>Task: Initialize Sample
    
    loop Interaction
        Task->>TC: InteractRequest (Action)
        TC->>TA: Proxy to Agent
        TA-->>TC: AgentOutput
        TC-->>Task: InteractionResponse
    end
    
    Task-->>TW: ExecutionResult
    TW-->>TC: Finish Session
    TC-->>TA: Final Score/Logs
```
Sources: [src/server/task_controller.py:295-356](), [src/assigner.py:1-50]()

## Quick Start (Manual Execution)

While Docker Compose is recommended, components can be started manually:

1.  **Start Controller**:
    ```bash
    python -m src.server.task_controller --port 5000
    ```
2.  **Start Workers**:
    Use `configs/start_task.yaml` to define which tasks to launch.
    ```bash
    python -m src.start_task -a
    ```
3.  **Start Assigner**:
    ```bash
    python -m src.assigner
    ```

Sources: [README.md:130-151](), [configs/start_task.yaml:1-7]()

---

