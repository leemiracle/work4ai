<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 2 Framework Architecture · fetched 2026-11-19 -->

# Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/architecture.png](assets/architecture.png)

</details>



## Purpose and Scope

This document describes the core architecture of the AgentBench framework, explaining its key components and how they interact to evaluate Large Language Models (LLMs) as agents. The framework provides a standardized way to define benchmark tasks, manage agent-task interactions, and evaluate agent performance across diverse environments.

The current version of AgentBench is integrated with **AgentRL**, an end-to-end multitask and multiturn LLM Agent RL framework, supporting function-calling style prompts and containerized deployments [README.md:13-26]().

For specific details about implementing custom tasks, see [Task Interface](#2.1). For agent implementation details, see [Agent Interface](#2.2).

## High-Level Architecture Overview

AgentBench utilizes a distributed, three-layer design consisting of the **Task Controller**, **Task Workers**, and the **Task Assigner** (Client). Communication between these components is handled via an HTTP-based protocol.

### System Topology

```mermaid
graph TD
    subgraph "Client Layer"
        Assigner["Task Assigner (src.assigner.Assigner)"]
    end

    subgraph "Control Layer (AgentRL)"
        Controller["Task Controller (src.server.task_controller)"]
    end

    subgraph "Execution Layer"
        Worker1["Task Worker 1 (src.server.task_worker)"]
        Worker2["Task Worker 2 (src.server.task_worker)"]
        TaskEnv["Task Environment (Docker Containers)"]
    end

    subgraph "Agent Layer"
        AgentSrv["Agent Server / API (OpenAI, Anthropic, etc.)"]
    end

    Assigner -- "HTTP POST /start_sample" --> Controller
    Controller -- "gRPC/HTTP" --> Worker1
    Worker1 -- "Session.action()" --> AgentSrv
    Worker1 -- "Docker API" --> TaskEnv
    Worker1 -- "Registration" --> Controller
```

Sources: [src/server/task_controller.py:174-200](), [src/server/task_worker.py:12-45](), [README.md:48-62]()

## Core Components

### 1. Task Controller (The Hub)
The `TaskController` acts as the central registry and router. It maintains a mapping of available `TaskWorkers` and manages the lifecycle of `Sessions`.
- **Worker Management**: Tracks worker capacity and health via `/sync_all` [src/server/task_controller.py:381-404]().
- **Session Routing**: Routes interaction requests from workers to agents via the `/interact` endpoint [src/server/task_controller.py:465-515]().

### 2. Task Worker (The Executor)
Each `TaskWorker` instance is responsible for a specific task (e.g., `os_interaction`). 
- **Concurrency**: Manages multiple simultaneous task samples based on its `capacity` [src/server/task_worker.py:12-45]().
- **Environment Isolation**: Often interacts with Docker containers to provide clean environments for tasks like `dbbench` or `os_interaction` [README.md:31-41]().

### 3. Task Assigner (The Client)
The `Assigner` reads the assignment configuration (e.g., `configs/assignments/default.yaml`) and uses a max-flow bipartite graph algorithm to distribute work across available controller/worker resources [src/assigner.py:15-50]().

Sources: [src/server/task_controller.py:174-622](), [src/server/task_worker.py:12-45](), [src/assigner.py:15-80]()

## Code Entity Space: Interface Mapping

The following diagram maps the logical interaction flow to specific classes and methods within the codebase.

```mermaid
sequenceDiagram
    participant A as Assigner (src.assigner)
    participant C as TaskController (src.server.task_controller)
    participant W as TaskWorker (src.server.task_worker)
    participant T as Task (src.typings.Task)
    participant S as Session (src.server.task_controller.Session)

    A->>C: POST /start_sample
    C->>W: start_sample_request
    W->>T: start_sample(index, session_proxy)
    T->>S: session.action(message)
    S->>C: POST /interact
    C-->>S: AgentOutput
    S-->>T: action_result
    T-->>W: TaskSampleExecutionResult
    W-->>C: finish_sample
    C-->>A: Result JSON
```

Sources: [src/server/task_controller.py:295-357](), [src/server/task_controller.py:465-515](), [src/typings.py:80-120]()

## Session Management and AgentRL

AgentBench leverages **AgentRL** for session persistence. A `Session` object is a proxy that tasks use to communicate with agents. It maintains the `ChatHistory` and handles the injection of system prompts or observations.

- **`Session.inject(item)`**: Manages the conversation state without triggering agent inference [src/server/task_controller.py:125-135]().
- **`Session.action(message)`**: Sends the current context to the `AgentClient` and returns the generated `AgentOutput` [src/server/task_controller.py:137-173]().

For more details, see [Session Management](#2.3).

## Data Structures and Status Codes

The framework uses standardized types to ensure compatibility between different tasks and agents.

| Class | Purpose | File Reference |
| :--- | :--- | :--- |
| `SampleStatus` | Enum for result states (SUCCESS, FAIL, ERROR, etc.) | [src/typings.py:14-30]() |
| `AgentOutput` | Container for LLM responses and metadata | [src/typings.py:45-55]() |
| `TaskSampleExecutionResult` | Final output of a single task trial | [src/typings.py:125-135]() |
| `WorkerData` | Controller-side state for a Task Worker | [src/server/task_controller.py:85-112]() |

Sources: [src/typings.py:14-135](), [src/server/task_controller.py:48-112]()

## Evaluation Pipeline

Evaluation is a two-step process:
1. **Per-Sample**: Tasks return a `TaskSampleExecutionResult` containing raw scores or success flags [src/typings.py:125-135]().
2. **Overall**: The `calculate_overall` method in the `Task` class aggregates these results into final metrics (e.g., Success Rate, Progress) [src/typings.py:115-120]().

For detailed metric definitions, see [Evaluation Metrics](#2.4).

---

