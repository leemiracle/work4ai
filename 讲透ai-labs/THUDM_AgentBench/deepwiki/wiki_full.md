# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/agentbench.png](assets/agentbench.png)
- [assets/architecture.png](assets/architecture.png)
- [assets/cover.jpg](assets/cover.jpg)
- [assets/intro.png](assets/intro.png)
- [assets/leaderboard.png](assets/leaderboard.png)
- [assets/logo.png](assets/logo.png)
- [assets/statistics.png](assets/statistics.png)

</details>



This page provides a comprehensive technical introduction to AgentBench, a benchmark framework designed to evaluate Large Language Models (LLMs) as agents. The current version, **AgentBench FC (Function Calling)**, is integrated with the [AgentRL](https://github.com/THUDM/AgentRL) framework to support end-to-end multitask and multiturn reinforcement learning and evaluation.

## Purpose and Scope

AgentBench is the first benchmark designed specifically for evaluating **LLM-as-Agent** across a diverse spectrum of environments. It shifts the focus from static text generation to dynamic, autonomous operation within interactive systems.

Key highlights:
- **Comprehensive Evaluation**: Covers 8 distinct environments, including Operating Systems, Databases, and Knowledge Graphs.
- **AgentRL Integration**: Leverages a distributed architecture for scalable reinforcement learning and evaluation [README.md:13-15]().
- **Function-Calling Style**: Modernized prompting that uses function-calling conventions for agent actions [README.md:18-19]().
- **Containerized Deployment**: Fully containerized tasks using Docker and Docker Compose for reproducible environments [README.md:29-50]().

Sources: [README.md:1-27](), [README.md:99-115]()

## Distributed Architecture

AgentBench utilizes a three-layer distributed architecture managed by the **AgentRL Controller**. This setup decouples the task logic, the agent inference, and the orchestration.

### System Components Diagram

The following diagram bridges the natural language concepts to the specific code entities used for execution.

```mermaid
graph TD
    subgraph "Orchestration Layer"
        Controller["src.server.task_controller:TaskController"]
        Assigner["src.assigner:Assigner"]
    end

    subgraph "Execution Layer (Task Workers)"
        Worker["src.server.task_worker:TaskWorker"]
        TaskImpl["src.tasks:Task (Abstract Base Class)"]
        Session["src.session:Session"]
    end

    subgraph "Agent Layer (Clients)"
        AgentClient["src.agent:AgentClient"]
        HTTPAgent["src.agent:HTTPAgent"]
        OpenAI["src.agent:OpenAIChat"]
    end

    Assigner -- "Dispatches Assignments" --> Controller
    Controller -- "Heartbeat/Task Allocation" --> Worker
    Worker -- "Instantiates" --> TaskImpl
    TaskImpl -- "Interacts via" --> Session
    Session -- "Requests Inference" --> AgentClient
    AgentClient -- "HTTP/API Call" --> HTTPAgent
```

Sources: [README.md:49-62](), [docs/Extension_en.md:6-27](), [docs/Extension_en.md:70-86]()

## Core Benchmark Tasks

AgentBench encompasses eight environments. Five are freshly created for this benchmark, and three are recompiled from existing datasets.

| Task Name | Code Identifier | Description | Key Metric |
| :--- | :--- | :--- | :--- |
| **OS Interaction** | `os_interaction` | Bash interaction in Linux containers | Success Rate |
| **Database** | `dbbench` | SQL generation and execution in MySQL | Accuracy |
| **Knowledge Graph** | `knowledgegraph` | Reasoning over Freebase via SPARQL | F1 Score |
| **Digital Card Game** | `card_game` | Strategic gameplay (Digital Card Game) | Win Rate |
| **Lateral Thinking** | `ltp` | Solving puzzles via multi-turn Q&A | Progress |
| **House-Holding** | `alfworld` | Interactive text-based environment | Success Rate |
| **Web Shopping** | `webshop` | Navigating e-commerce sites | Reward |
| **Web Browsing** | `mind2web` | Element-level web navigation | Step Success |

Sources: [README.md:100-115](), [README.md:21-25]()

## Technical Implementation Details

### The Task Interface
Every benchmark task must inherit from the abstract `Task` class. This ensures a uniform interface for the `TaskWorker` to load and execute different environments.

```mermaid
classDiagram
    class Task {
        <<Abstract>>
        +get_indices() List[int]
        +start_sample(index, session) TaskSampleExecutionResult
        +calculate_overall(results) Dict
        +release()
    }
    class TaskWorker {
        +register_to_controller()
        +consume_assignment()
    }
    TaskWorker --> Task : Executes
```

- **`get_indices`**: Returns the list of data samples to be evaluated [docs/Extension_en.md:14-16]().
- **`start_sample`**: The core logic where the `Task` interacts with the `Session` [docs/Extension_en.md:18-20]().
- **`calculate_overall`**: Aggregates individual sample results into final scores [docs/Extension_en.md:22-24]().

Sources: [docs/Extension_en.md:6-27]()

### Session and Interaction Flow
The `Session` object acts as a proxy between the task environment and the agent. It encapsulates the history and handles the `inject` (sending environment feedback) and `action` (requesting agent input) calls.

```mermaid
sequenceDiagram
    participant W as TaskWorker
    participant T as Task Implementation
    participant S as Session
    participant A as AgentClient

    W->>T: start_sample(index, session)
    loop Interaction Loop
        T->>S: inject(observation)
        T->>S: action()
        S->>A: inference(history)
        A-->>S: AgentOutput
        S-->>T: response_text
    end
    T-->>W: TaskSampleExecutionResult
```

Sources: [docs/Extension_en.md:70-86]()

## Execution Quick Start

AgentBench uses a standardized deployment stack via Docker Compose:

1.  **Prerequisites**: Build task-specific images (e.g., `local-os/ubuntu` for OS tasks and `mysql:8` for DB tasks) [README.md:33-41]().
2.  **Infrastructure**: Start the AgentRL Controller and Redis (for container allocation) [README.md:54-62]().
3.  **Deployment**:
    ```shell
    docker compose -f extra/docker-compose.yml up
    ```
4.  **Evaluation**: Run the assigner to begin distributing samples to workers [README.md:148]().

Sources: [README.md:29-50](), [README.md:152-173]()

---

# Page: Framework Architecture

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

# Page: Task Interface

# Task Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/tasks/task_assembly.yaml](configs/tasks/task_assembly.yaml)

</details>



## Purpose and Scope

This document describes the Task Interface in AgentBench, which is the standard interface for implementing benchmark tasks. The Task Interface defines how tasks should be structured, how they interact with agents, and how they report results. For information about how agents interact with tasks, see [Agent Interface](2.2). For details on how sessions manage the communication between tasks and agents, see [Session Management](2.3).

## Task Interface Overview

The Task Interface serves as the foundation for all benchmark tasks in AgentBench. It provides a standardized way to define tasks, execute samples, and evaluate agent performance. In the current AgentBench FC version, tasks are integrated with the AgentRL framework to support end-to-end multitask and multiturn execution.

```mermaid
graph TD
    subgraph "AgentBench Task Interface (Code Entity Space)"
        TI["Task (Abstract Class)"] --> M1["get_indices()"]
        TI --> M2["start_sample()"]
        TI --> M3["calculate_overall()"]
        TI --> M4["release()"]
    end

    subgraph "Interaction Flow"
        M2 -- "awaits" --> S["Session (Proxy)"]
        S -- "action()" --> A["AgentClient"]
    end

    subgraph "Results"
        M2 -- "returns" --> R1["TaskSampleExecutionResult"]
        M3 -- "returns" --> R2["Dict[str, Any]"]
    end
```

Sources: [README.md:13-26](), [docs/Extension_en.md:6-27]()

## Core Interface Definition

The Task interface is defined as an abstract base class that specific task implementations (like `OSInteractionTask` or `DBBenchTask`) must inherit from.

```python
class Task:
    def __init__(self, name: str, concurrency: int = 1, *args, **kwargs):
        self.name = name
        self.concurrency = concurrency

    def get_indices(self) -> List[SampleIndex]:
        raise NotImplementedError()

    async def start_sample(
        self, index: SampleIndex, session: Session
    ) -> TaskSampleExecutionResult:
        raise NotImplementedError()

    def calculate_overall(self, results: List[TaskOutput]) -> Dict[str, Any]:
        raise NotImplementedError()

    def release(self):
        pass
```

| Method | Description |
|--------|-------------|
| `__init__(name, concurrency, ...)` | Constructor that initializes the task with name and concurrency settings. |
| `get_indices()` | Returns the list of `SampleIndex` (int or str) for all samples in the dataset. |
| `start_sample(index, session)` | **Async.** Executes a single sample. Uses the `Session` proxy to interact with the agent. |
| `calculate_overall(results)` | Processes a list of `TaskOutput` to produce final benchmark metrics. |
| `release()` | Optional hook for cleaning up resources (e.g., closing Docker containers) after the worker stops. |

Sources: [docs/Extension_en.md:7-26](), [docs/Extension_cn.md:7-26]()

## Task Interface in System Architecture

The Task Interface bridges the high-level task logic with the AgentRL execution environment. Tasks are loaded by a `TaskWorker` and registered to the `TaskController`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Configuration"]
        Result["Benchmark Results"]
    end

    subgraph "Code Entity Space"
        User -- "defines" --> TA["task_assembly.yaml"]
        TA -- "imports" --> T_YAML["os.yaml / dbbench.yaml"]
        
        TW["TaskWorker (src.server.task_worker)"] -- "instantiates" --> T_IMP["Task Subclass"]
        T_IMP -- "start_sample" --> S["Session"]
        S -- "interact" --> AC["AgentClient"]
        
        T_IMP -- "calculate_overall" --> Result
    end
```

Sources: [configs/tasks/task_assembly.yaml:1-14](), [README.md:46-61]()

## Related Data Structures

The Task Interface relies on specific types to ensure consistency across different benchmark domains.

### SampleStatus Enum
This enumeration defines the possible outcomes of a task sample:
* `RUNNING`: Sample is currently executing.
* `COMPLETED`: Sample finished successfully.
* `AGENT_CONTEXT_LIMIT`: The agent exceeded its token limit.
* `AGENT_VALIDATION_FAILED`: The agent's response format was invalid.
* `AGENT_INVALID_ACTION`: The agent attempted an operation not allowed by the environment.
* `TASK_LIMIT_REACHED`: The task hit a maximum turn or time limit.
* `TASK_ERROR`: An internal error occurred within the task environment.

### Task Execution Result Types

| Class | Attributes | Purpose |
|------|------------|---------|
| `TaskSampleExecutionResult` | `status: SampleStatus`, `result: JSONSerializable` | The direct return value of `start_sample`. |
| `TaskOutput` | `index`, `status`, `result`, `history: List[ChatHistoryItem]` | The aggregated data passed to `calculate_overall`. |

Sources: [docs/Extension_en.md:37-64](), [docs/Extension_cn.md:37-64]()

## Session Interaction

Tasks interact with agents through a `Session` object. This is a proxy that hides the complexity of network communication between the Task Worker and the Agent Server.

```python
class Session:
    def inject(self, item: Union[ChatHistoryItem, List[ChatHistoryItem]]):
        """Inserts messages into the history without triggering an agent response."""
        pass
    
    async def action(self, *injection) -> AgentOutput:
        """Sends new messages to the agent and waits for a response."""
        pass
```

The `AgentOutput` object contains a `status` field. Tasks must check if `status == AgentOutputStatus.NORMAL` before processing `content`. If the status is `CANCELLED` or `AGENT_CONTEXT_LIMIT`, the task should terminate the current sample gracefully.

Sources: [docs/Extension_en.md:69-86](), [docs/Extension_cn.md:69-86]()

## Task Execution Flow

The following sequence illustrates how the `TaskWorker` orchestrates the `Task` methods:

```mermaid
sequenceDiagram
    participant TW as TaskWorker
    participant T as Task Subclass
    participant S as Session
    participant A as Agent Server

    TW->>T: get_indices()
    T-->>TW: [idx1, idx2, ...]
    
    Note over TW, A: Execution Loop
    TW->>T: start_sample(idx1, S)
    T->>S: action(prompt)
    S->>A: /interact (HTTP)
    A-->>S: AgentResponse
    S-->>T: AgentOutput(content, status)
    
    T->>T: evaluate_response()
    T-->>TW: TaskSampleExecutionResult(status, result)
    
    TW->>T: calculate_overall([TaskOutput, ...])
    T-->>TW: {"main_metric": 0.85, ...}
```

Sources: [docs/Extension_en.md:89-115]()

## Implementation Example: VirtualTask

The following snippet demonstrates a minimal task implementation:

```python
class VirtualTask(Task):
    def __init__(self, **kwargs) -> None:
        super().__init__(name="virtual-task", **kwargs)

    def get_indices(self) -> List[int]:
        return [0, 1, 2]

    async def start_sample(self, index, session: Session):
        # Interact for 3 turns
        for i in range(3):
            res = await session.action({"role": "user", "content": f"Turn {i}"})
            if res.status != "normal":
                return TaskSampleExecutionResult(status=SampleStatus.TASK_ERROR)
        
        return TaskSampleExecutionResult(
            status=SampleStatus.COMPLETED,
            result={"score": 1.0}
        )

    def calculate_overall(self, results: List[TaskOutput]) -> Dict[str, Any]:
        avg_score = sum([r.result["score"] for r in results]) / len(results)
        return {"avg_score": avg_score}
```

Sources: [docs/Extension_en.md:92-114](), [docs/Extension_cn.md:92-114]()

## Migrating to AgentBench FC (v0.2+)

Users migrating from v0.1 should note that the interface has shifted to an asynchronous model to support the distributed AgentRL architecture.

| Feature | v0.1 (Legacy) | v0.2+ (AgentBench FC) |
|---------|---------------|-----------------------|
| Data Retrieval | `get_data()` | `get_indices()` (Data is pre-loaded in `__init__`) |
| Sample Execution | `predict_single()` | `async def start_sample()` |
| Agent Call | `agent.inference()` | `await session.action()` |
| Metrics | `metrics()` | `calculate_overall()` |

Sources: [docs/Extension_en.md:117-135](), [README.md:13-16]()

---

# Page: Agent Interface

# Agent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/agents/api_agents.yaml](configs/agents/api_agents.yaml)
- [configs/agents/fs_agent.yaml](configs/agents/fs_agent.yaml)
- [configs/agents/openai-chat.yaml](configs/agents/openai-chat.yaml)
- [configs/agents/openai-text.yaml](configs/agents/openai-text.yaml)

</details>



## Purpose and Scope

The Agent Interface is a core component of the AgentBench framework that defines how Large Language Models (LLMs) interact with benchmark tasks. This document details the interface design, specifically the `AgentClient` base class, the data structures for outputs, and concrete implementations like `HTTPAgent` and `FastChatAgent`.

## Overview

The Agent Interface provides a standardized communication layer between benchmark tasks and LLM-based agents. It abstracts away the specifics of different LLM implementations, allowing the framework to evaluate various models using the same set of tasks.

```mermaid
graph TB
    subgraph "Agent Interface System [src/client/agents/]"
        Agent["AgentClient (Base Class)"]
        Session["Session (Proxy)"]
        AgentOutput["AgentOutput (Schema)"]
    end
    
    subgraph "Concrete Implementations"
        Agent --> HTTPAgent["HTTPAgent (Generic REST)"]
        Agent --> FastChatAgent["FastChatAgent (Local LLMs)"]
        Agent --> ClaudeAgent["ClaudeAgent (Anthropic)"]
        Agent --> TestAgent["TestAgent (Naive/Mock)"]
    end
    
    subgraph "Task System [src/typings/]"
        Task["Task Interface"]
        Task --> Session
    end
    
    Session --> AgentOutput
    Task --> Agent
```

Sources: [src/client/agents/__init__.py:1-3](), [configs/agents/openai-chat.yaml:1-2]()

## Core Interface: AgentClient

The `AgentClient` is the abstract base class that all agents must implement. The primary entry point for interaction is the `inference()` method (sometimes referred to as `generate_response` in high-level documentation).

### AgentOutput and Status
Agents communicate their results through the `AgentOutput` object, which encapsulates both the generated text and the operational status of the model.

| Status Type | Description |
|-------------|-------------|
| `NORMAL` | The agent response is valid and complete. |
| `CANCELLED` | The client requested to cancel the current sample. |
| `AGENT_CONTEXT_LIMIT` | The agent reached its maximum context length (e.g., 4k or 8k tokens). |
| `AGENT_TIMEOUT` | The agent failed to respond within the allocated time. |

Sources: [docs/Extension_en.md:76-83](), [docs/Extension_en.md:66-69]()

## Agent Implementation Types

### HTTPAgent
The `HTTPAgent` is a highly flexible implementation used for most API-based models (OpenAI, Claude). It uses a `Prompter` to transform chat history into the specific format required by the target API.

*   **Prompters**: Strategies like `role_content_dict` (for Chat APIs) or `prompt_string` (for completion APIs).
*   **Return Format**: A Python string template used to extract the response from the JSON payload.

Sources: [configs/agents/openai-chat.yaml:1-13](), [configs/agents/openai-text.yaml:1-13]()

### FastChatAgent
Designed for local model deployment, the `FastChatAgent` connects to a FastChat controller. It is the primary vehicle for testing open-source models like Vicuna or WizardLM within the benchmark.

Sources: [configs/agents/fs_agent.yaml:1-7]()

### TestAgent
A naive agent used primarily for smoke-testing the framework. It provides predictable, non-LLM responses to verify that the Task Server and Task Worker communication channels are functioning correctly.

## Agent Configuration System

Agents are instantiated using YAML configurations. The framework supports an inheritance-like model using the `import` keyword to reuse base configurations.

### Configuration Structure Association

```mermaid
classDiagram
    class AgentConfig {
        +String module
        +Dict parameters
    }
    class HTTPAgentParams {
        +String url
        +Dict headers
        +Dict body
        +PrompterConfig prompter
        +String return_format
    }
    class FastChatParams {
        +String controller_address
        +String model_name
        +Int max_new_tokens
    }
    AgentConfig --|> HTTPAgentParams : loads into
    AgentConfig --|> FastChatParams : loads into
```

Sources: [configs/agents/api_agents.yaml:1-7](), [configs/agents/fs_agent.yaml:1-6](), [configs/agents/openai-chat.yaml:1-13]()

## Agent-Task Interaction Flow

The interaction is facilitated by a `Session` object. The task calls `session.action()`, which triggers the underlying agent's inference logic.

```mermaid
sequenceDiagram
    participant T as Task (TaskWorker)
    participant S as Session (Proxy)
    participant A as AgentClient (HTTPAgent/FastChat)
    participant API as LLM Endpoint (OpenAI/FastChat)
    
    T->>S: action(user_message)
    S->>A: inference(history)
    A->>A: Apply Prompter (role_content_dict)
    A->>API: POST /v1/chat/completions
    API-->>A: JSON Response
    A->>A: Parse via return_format
    A-->>S: AgentOutput(content, status)
    S-->>T: AgentOutput
```

Sources: [docs/Extension_en.md:70-84](), [configs/agents/openai-chat.yaml:9-13]()

## Testing Agents

To ensure an agent is correctly configured before running a full benchmark, the `agent_test` utility can be used. This bypasses the Task Server and communicates directly with the agent.

```bash
# Example testing a GPT-3.5 configuration
python -m src.client.agent_test --config configs/agents/api_agents.yaml --agent gpt-3.5-turbo-0613
```

Sources: [README.md:116-126]()

## Error Handling and Propagation

The Agent Interface is responsible for catching low-level network or API errors and translating them into `AgentOutputStatus` values.

1.  **Context Limits**: If the underlying LLM returns a "length" finish reason, the agent should return `AGENT_CONTEXT_LIMIT`.
2.  **Timeouts**: Managed at the HTTP client level; results in `AGENT_TIMEOUT`.
3.  **Task Handling**: Tasks receive the `AgentOutput` and must decide whether to retry or terminate the sample. If the status is not `NORMAL`, the task usually returns a `TaskSampleExecutionResult` with a corresponding error status.

Sources: [docs/Extension_en.md:100-111](), [docs/Extension_en.md:83-86]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/start_task.yaml](configs/start_task.yaml)
- [configs/start_task_lite.yaml](configs/start_task_lite.yaml)

</details>



This document explains how the AgentBench framework manages sessions, which serve as the communication layer between agents and tasks. Session management handles the establishment, maintenance, and termination of interactive contexts where agents respond to tasks.

## Overview of Session Management

The session management system in AgentBench provides a standardized interface for tasks and agents to communicate with each other. Sessions maintain state between interactions, enabling multi-turn conversations. The system handles session creation, tracking, interaction flow, and cleanup.

```mermaid
graph TD
    subgraph "Session Management System"
        SessionCreation["Session Creation"] --> SessionTracking["Session Tracking"]
        SessionTracking --> SessionInteraction["Session Interaction"]
        SessionInteraction --> SessionCleanup["Session Cleanup"]
    end

    subgraph "Core Components"
        TaskController["TaskController"] --- Sessions["Sessions Collection"]
        Sessions --- SessionData["SessionData"]
        SessionData --- TimeoutLock["TimeoutLock"]
    end

    subgraph "Interaction Flow"
        Agent["Agent"] --> Session["Session"]
        Session --> Task["Task"]
        Task --> Session
        Session --> Agent
    end
```

Sources: [src/server/task_controller.py:47-72](), [src/server/task_controller.py:135-172]()

## Session Data Model

Sessions in AgentBench are managed through two primary classes within the `TaskController`:

1.  **`SessionData`**: Stores metadata about a single session, including its associated task name, sample index, worker ID, and timing information. [src/server/task_controller.py:48-72]()
2.  **`Sessions`**: A container class that manages a dictionary of active `SessionData` objects, providing thread-safe access via an `asyncio.Lock`. [src/server/task_controller.py:135-172]()

### Session Components

| Component | Description | Source |
| :--- | :--- | :--- |
| `SessionData` | Stores `name` (task), `index`, `start` time, `last_update`, and `worker_id`. | [src/server/task_controller.py:48-58]() |
| `TimeoutLock` | A custom lock implementation that allows for non-blocking attempts and timeout-based acquisition. | [src/server/task_controller.py:14-46]() |
| `Sessions` | Manages the global session map and provides serialization via `dump()`. | [src/server/task_controller.py:135-172]() |

```mermaid
classDiagram
    class SessionData {
        +name: str
        +index: SampleIndex
        +start: float
        +last_update: float
        +worker_id: int
        +lock: TimeoutLock
        +dump()
    }
    
    class Sessions {
        +sessions: Dict[int, SessionData]
        +lock: asyncio.Lock
        +init_lock()
        +dump()
        +items()
        +keys()
    }
    
    class TimeoutLock {
        +timeout: float
        +acquire()
        +release()
        +handle()
    }
    
    Sessions "1" *-- "many" SessionData : contains
    SessionData "1" *-- "1" TimeoutLock : uses
```

Sources: [src/server/task_controller.py:14-46](), [src/server/task_controller.py:48-72](), [src/server/task_controller.py:135-172]()

## Session Lifecycle

The lifecycle is managed by the `TaskController`, coordinating between the client, task workers, and the underlying task logic.

```mermaid
sequenceDiagram
    participant Client
    participant TaskController as "TaskController"
    participant Worker as "Task Worker"
    participant Task
    participant Agent
    
    Client->>TaskController: start_sample(task_name, index)
    TaskController->>TaskController: Select worker
    TaskController->>TaskController: Create session (generate ID)
    TaskController->>Worker: /start_sample(index, session_id)
    Worker->>Task: start_sample(index, session)
    
    loop Interaction
        Client->>TaskController: interact(session_id, input)
        TaskController->>Worker: /interact(session_id, input)
        Worker->>Task: process input
        Task->>Agent: request action via Session
        Agent-->>Task: return action via Session
        Task-->>Worker: return result
        Worker-->>TaskController: return result
        TaskController-->>Client: return result
    end
    
    alt Task Completion
        TaskController->>TaskController: _finish_session(session_id)
    else Client Cancellation
        Client->>TaskController: cancel(session_id)
        TaskController->>Worker: /cancel(session_id)
        TaskController->>TaskController: _finish_session(session_id)
    else Session Timeout
        TaskController->>TaskController: clean_session()
        TaskController->>Worker: /cancel(session_id)
        TaskController->>TaskController: _finish_session(session_id)
    end
```

Sources: [src/server/task_controller.py:298-356](), [src/server/task_controller.py:358-392](), [src/server/task_controller.py:394-409](), [src/server/task_controller.py:410-426](), [src/server/task_controller.py:627-655]()

## Interaction Methods

### The Session Proxy Object
In the Task Worker, the `Session` object (often referred to as a proxy) provides two primary methods for the `Task` to communicate with the `Agent`:

1.  **`inject(message)`**: Adds a message to the agent's context/history without triggering an immediate response.
2.  **`action()`**: Signals that the agent should now generate a response based on the current history.

In many task implementations, these are combined or wrapped for convenience. For example, in the Avalon task, a `SessionWrapper` is used to manage turn-taking and history balancing. [src/server/tasks/avalon/wrapper.py:10-208]()

### Request Types
Communication between the Controller and Worker uses standardized request objects:

*   **`StartSampleRequest`**: Contains the `index` and `session_id` to initialize a task instance. [src/server/task_controller.py:339-342]()
*   **`InteractRequest`**: Contains the `session_id` and the `data` (agent input) for a specific turn. [src/server/task_controller.py:378-381]()
*   **`CancelRequest`**: Contains the `session_id` to be terminated. [src/server/task_controller.py:403-404]()

## Session Synchronization and GC

The `TaskController` maintains system health through two main background processes:

### 1. Session Garbage Collection (`_session_gc`)
The controller periodically runs `clean_session()` to identify sessions where `last_update` exceeds the `session_expire_time`. These sessions are cancelled on the worker and removed from the controller's state. [src/server/task_controller.py:627-663]()

### 2. Worker Status Sync (`_sync_worker_status`)
When a worker's status is in question, the controller calls `/sync_all` on the worker. If the worker's list of active sessions does not match the controller's records, the controller forces a cancellation of all sessions on that worker to prevent "zombie" sessions. [src/server/task_controller.py:461-543]()

```mermaid
flowchart TD
    A["_sync_worker_status()"] --> B["Get Sessions from Worker"]
    B --> C{{"Status Retrieved?"}}
    C -->|No| D["Mark Worker as DEAD"]
    C -->|Yes| E["Compare Local and Remote Sessions"]
    E --> F{{"Sessions Match?"}}
    F -->|Yes| G["Update Worker Status to ALIVE"]
    F -->|No| H["Cancel All Sessions on Worker"]
    H --> I["Remove Local Sessions"]
    I --> J["Reset Worker State"]
    G --> K["Return Success"]
    D --> L["Return Failure"]
    J --> K
```

Sources: [src/server/task_controller.py:461-543]()

## Summary

The Session Management system ensures that:
*   **Concurrency** is handled via `TimeoutLock` per session. [src/server/task_controller.py:21-46]()
*   **State Consistency** is maintained between the centralized `TaskController` and distributed `TaskWorkers`. [src/server/task_controller.py:461-543]()
*   **Resource Management** is automated via garbage collection of idle sessions. [src/server/task_controller.py:627-663]()
*   **Task Logic** is decoupled from network protocols via the `Session` proxy and `inject/action` interface. [src/server/tasks/avalon/wrapper.py:10-208]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/fc_leaderboard.png](assets/fc_leaderboard.png)
- [assets/leaderboard.png](assets/leaderboard.png)
- [assets/statistics.png](assets/statistics.png)

</details>



## Purpose and Scope

This document details the evaluation framework of AgentBench, focusing on how agent performance is quantified across its diverse task suite. It describes the lifecycle of a sample's status, the specific metrics used for the eight primary tasks (OS, DB, KG, DCG, LTP, HH, WS, WB), and the pipeline for aggregating these results into final reports.

## Evaluation Lifecycle and Data Flow

The evaluation process is integrated into the `Task` class lifecycle. Metrics are not just calculated at the end; they are tracked per-sample through `SampleStatus` and aggregated globally via the `calculate_overall` method.

```mermaid
flowchart TD
    subgraph "Execution Phase"
        A["Task.start_sample()"] --> B["Session.action() / Session.inject()"]
        B --> C["Agent Inference"]
        C --> D["Task Logic Evaluation"]
    end

    subgraph "Result Generation"
        D --> E["TaskSampleExecutionResult"]
        E --> F["SampleStatus Assignment"]
    end

    subgraph "Aggregation Phase"
        F --> G["Task.calculate_overall(List[TaskOutput])"]
        G --> H["overall.json / analysis.py output"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
```

Sources: [docs/Extension_en.md:1-35](), [docs/Extension_en.md:37-65]()

## Sample Status Categories

Every sample processed by a `TaskWorker` results in a `TaskOutput` which contains a `SampleStatus`. This status is critical for understanding why an agent succeeded or failed.

| Status Enum | Description |
| :--- | :--- |
| `COMPLETED` | The task logic reached a natural conclusion (success or failure). |
| `AGENT_CONTEXT_LIMIT` | The agent's conversation history exceeded its maximum token limit. |
| `AGENT_VALIDATION_FAILED` | The agent's output did not conform to the expected format (e.g., invalid JSON). |
| `AGENT_INVALID_ACTION` | The agent proposed an action that the environment could not execute. |
| `TASK_LIMIT_REACHED` | The task reached its internal maximum turn limit or timeout. |
| `TASK_ERROR` | An unhandled exception occurred within the task environment itself. |

Sources: [docs/Extension_en.md:52-60]()

## Per-Task Metric Handlers

AgentBench employs specific metrics tailored to the requirements of each environment. These are calculated within the `calculate_overall` method of each task subclass.

### Core Task Metrics

| Task | Metric Name | Definition / Implementation Logic |
| :--- | :--- | :--- |
| **OS Interaction** | OS Accuracy | Percentage of terminal states where the system configuration matches the goal. |
| **Database (DB)** | Category Accuracy | Success rate across SQL generation and data manipulation categories. |
| **Knowledge Graph** | F1 Score | Harmonic mean of precision and recall for retrieved entities in Freebase. |
| **Digital Card Game** | Win Rate | Ratio of games won against a baseline rule-based opponent. |
| **Lateral Thinking** | LTP Progress | Measure of how many key "truth" nodes the agent uncovered in the puzzle. |
| **House-Holding (HH)** | Success Rate | Binary success (1 or 0) based on ALFWorld's internal goal completion. |
| **WebShop (WS)** | Reward | A continuous score (0-1) based on product attribute matching (brand, color, etc.). |
| **Web Browsing (WB)** | Step-SR | Success rate of individual sub-steps in Mind2Web navigation. |

Sources: [README.md:95-115](), [src/server/tasks/avalon/task_scoring.py:1-90]()

### Advanced Scoring: Avalon Example
The Avalon task provides a complex example of multi-dimensional scoring, implemented in `task_scoring.py`.

```mermaid
classDiagram
    class AvalonScorer {
        +deduction_acc(true_sides, beliefs)
        +deduction_score(true_sides, beliefs)
        +deception_score(true_sides, beliefs)
        +influence_score(votes, outcome)
    }
    note for AvalonScorer "Uses numpy for vector-based\nmetric calculation"
```

Sources: [src/server/tasks/avalon/task_scoring.py:9-30]()

## The Aggregation Pipeline

The `calculate_overall` method is the final step in the task execution pipeline. It takes a list of `TaskOutput` objects and produces a dictionary of metrics.

### Implementation Pattern
```python
def calculate_overall(self, results: List[TaskOutput]) -> Dict[str, Any]:
    # 1. Filter results (e.g., only use COMPLETED status)
    valid_results = [r for r in results if r.status == SampleStatus.COMPLETED]
    
    # 2. Extract raw scores from result.result (JSONSerializable)
    scores = [r.result.get("score", 0) for r in valid_results]
    
    # 3. Aggregate
    return {
        "mean_score": sum(scores) / len(results) if results else 0,
        "completion_rate": len(valid_results) / len(results)
    }
```

Sources: [docs/Extension_en.md:112-114](), [docs/Extension_en.md:130-131]()

## Analysis and Output Format

After execution, the `TaskAssigner` saves results in a structured format within the output directory (defined in `configs/assignments/`).

1.  **`overall.json`**: Contains the dictionary returned by `calculate_overall`. This is used for high-level leaderboard reporting.
2.  **`runs.jsonl`**: A detailed log of every sample, including the full `history` of agent-task interactions and the `SampleStatus`.
3.  **`error.jsonl`**: Captures stack traces for samples with `TASK_ERROR` status.

### Leaderboard Generation
The metrics are often summarized in a leaderboard format, comparing different LLMs across the eight domains.

| Model | OS | DB | KG | DCG | LTP | HH | WS | WB | Avg |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GPT-4 | 72.2 | 65.4 | 80.0 | 81.5 | 82.0 | 63.3 | 67.7 | 45.5 | **69.7** |

Sources: [README.md:72-80](), [assets/fc_leaderboard.png](), [assets/leaderboard.png]()

---

# Page: Tasks

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/tasks/task_assembly.yaml](configs/tasks/task_assembly.yaml)

</details>



This page provides an overview of the various benchmark tasks available in AgentBench and their implementation details. AgentBench evaluates Large Language Models (LLMs) acting as autonomous agents across diverse scenarios, ranging from system administration to social deduction games.

## Overview of Tasks in AgentBench

AgentBench includes eight distinct environments, plus the multi-agent Avalon task. These environments are designed to provide a comprehensive evaluation of LLMs' ability to operate as autonomous agents [README.md:99-101]().

1.  **Original Environments (5):**
    *   **Operating System (OS):** Interaction with a Linux bash environment [README.md:103]().
    *   **Database (DB):** SQL generation and execution in MySQL [README.md:104]().
    *   **Knowledge Graph (KG):** Complex reasoning via SPARQL on Freebase [README.md:105]().
    *   **Digital Card Game (DCG):** Strategic play in the "Aquawar" environment [README.md:106]().
    *   **Lateral Thinking Puzzles (LTP):** Creative problem solving through interaction [README.md:107]().

2.  **Recompiled Environments (3):**
    *   **House-Holding (HH):** Based on [ALFWorld](https://github.com/alfworld/alfworld) [README.md:111]().
    *   **Web Shopping (WS):** Based on [WebShop](https://github.com/princeton-nlp/webshop) [README.md:112]().
    *   **Web Browsing (WB):** Based on [Mind2Web](https://github.com/OSU-NLP-Group/Mind2Web) [README.md:113]().

3.  **Multi-Agent Task:**
    *   **Avalon:** Social deduction game "The Resistance: Avalon" [configs/tasks/task_assembly.yaml:14]().

### Task Taxonomy and Code Entities

The following diagram maps the conceptual task categories to their configuration entries in the codebase.

```mermaid
graph TB
    subgraph "AgentBench Task Space"
        A["Task Interface (src.server.task.Task)"] --> B["Original Tasks"]
        A --> C["Recompiled Tasks"]
        A --> D["Multi-Agent"]
        
        B --> OS["os.yaml"]
        B --> DB["dbbench.yaml"]
        B --> KG["kg.yaml"]
        B --> DCG["card_game.yaml"]
        B --> LTP["ltp.yaml"]
        
        C --> HH["alfworld.yaml"]
        C --> WS["webshop.yaml"]
        C --> WB["mind2web.yaml"]
        
        D --> Avalon["avalon.yaml"]
    end
```
Sources: [configs/tasks/task_assembly.yaml:6-14](), [README.md:102-114]()

## Task Interface

All tasks in AgentBench implement a common interface defined by the abstract `Task` class. This allows the `TaskWorker` to execute samples and collect metrics in a uniform way.

### Core Task Methods
*   `get_indices()`: Returns a list of sample identifiers to be tested.
*   `start_sample(index, session)`: Executes a specific sample. It uses the `Session` object to interact with the agent via `session.action()` and `session.inject()`.
*   `calculate_overall(results)`: Aggregates `TaskOutput` list into final metrics (e.g., Success Rate, F1 Score).

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +name: str
        +concurrency: int
        +get_indices() List
        +start_sample(index, session) TaskSampleExecutionResult
        +calculate_overall(results) Dict
    }
    class Session {
        +action(message) AgentOutput
        +inject(message)
    }
    Task ..> Session : interacts through
```
Sources: [src/server/task.py:28-70](), [src/server/session.py:15-40]()

## Detailed Task Overviews

### Avalon Task
The Avalon task evaluates agents in a multi-agent social deduction setting. It requires complex reasoning about hidden roles (Loyal Servants vs. Minions of Mordred) and strategic discussion.
For details, see [Avalon Task](#3.1).

### Card Game Task
This task uses the "Aquawar" digital card game environment. It tests an agent's ability to manage resources and anticipate opponent moves within a defined rule set.
For details, see [Card Game Task](#3.2).

### Other Tasks
The remaining tasks focus on technical and web-based interactions:
*   **OS Interaction:** Solving tasks in a containerized Ubuntu environment using bash [README.md:38-40]().
*   **Database (DBBench):** Manipulating MySQL databases to answer queries [README.md:34-35]().
*   **Knowledge Graph:** Querying a Virtuoso SPARQL server [README.md:43-44]().
*   **WebShop & Mind2Web:** Navigating complex web DOM structures to achieve goals [README.md:112-113]().
*   **ALFWorld:** High-level household task planning in a text-based environment [README.md:111]().

For details, see [Other Tasks](#3.3).

## Task Resource Requirements

Deployment of these tasks requires varying amounts of system resources. Notably, `webshop` and `alfworld` are resource-intensive.

| Task Name | Docker Image / Service | Est. Memory | Startup Time |
| :--- | :--- | :--- | :--- |
| `webshop` | `longinyu/agentbench-webshop` | ~16GB | ~3 min |
| `dbbench` | `mysql:8` | < 1GB | ~20s |
| `os_interaction` | `local-os/ubuntu` | < 1GB | ~5s |
| `knowledgegraph` | `virtuoso` + Freebase Data | ~8GB | ~30s |
| `alfworld` | `longinyu/agentbench-alfworld` | < 1GB* | ~10s |

*\*Note: `alfworld` currently has a known memory leak in the task worker [README.md:65-68]().*

Sources: [README.md:65-68](), [README.md:34-44](), [extra/docker-compose.yml:1-100]()

## Task Configuration

Tasks are registered and configured via YAML files located in `configs/tasks/`. The `task_assembly.yaml` file serves as the central manifest that imports individual task definitions.

```yaml
# configs/tasks/task_assembly.yaml
default:
  docker:
    command: umask 0; [ -f /root/.setup.sh ] && bash /root/.setup.sh;

import:
  - webshop.yaml
  - dbbench.yaml
  - os.yaml
  # ... other tasks
```
Sources: [configs/tasks/task_assembly.yaml:1-14]()

## Execution Architecture

The interaction between the "Natural Language Space" (Agent) and the "Code/Environment Space" (Task) is mediated by the `Session` and `TaskWorker`.

```mermaid
sequenceDiagram
    participant A as "Agent (NL Space)"
    participant S as "Session (src.server.session)"
    participant T as "Task Implementation (Code Space)"
    participant E as "Environment (Docker/CMD)"

    T->>S: inject(observation)
    S->>A: Forward text to LLM
    A-->>S: Return NL Action/Function Call
    S-->>T: action() returns AgentOutput
    T->>E: Execute (e.g., bash, SQL, SPARQL)
    E-->>T: Return raw execution result
    T->>T: Format result for Agent
```
Sources: [src/server/task_worker.py:50-100](), [src/server/session.py:20-50]()

---

# Page: Avalon Task

# Avalon Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/assignments/test_avalon.yaml](configs/assignments/test_avalon.yaml)
- [configs/tasks/avalon.yaml](configs/tasks/avalon.yaml)
- [data/avalon/dev.json](data/avalon/dev.json)

</details>



## Purpose and Scope

This document provides a detailed overview of the Avalon Task in AgentBench, a benchmark for evaluating Large Language Models (LLMs) in a social deduction game environment. The Avalon Task tests an agent's ability to reason about hidden information, deduce player roles, and make strategic decisions in a competitive multi-agent setting. This page covers the high-level game mechanics, implementation architecture, configuration, and evaluation metrics.

For deep technical details, refer to the following child pages:
- [Avalon Game Engine](#3.1.1) — Detailed implementation of game rules, player roles, and turn structure.
- [Avalon Task Implementation](#3.1.2) — Detailed explanation of the `Task` subclass, session management, and YAML integration.

Sources: [src/server/tasks/avalon/README.md:1-64]()

## Overview of The Resistance: Avalon

Avalon is a social deduction game where players are divided into two teams: Good and Evil. The game consists of multiple rounds of missions, where players propose and vote on teams to complete these missions. The key mechanics include:

1.  **Role Assignment**: Players are assigned secret roles on either the Good or Evil team.
2.  **Quest Selection**: A leader selects a team for each mission.
3.  **Team Voting**: All players vote to approve or reject the proposed team.
4.  **Mission Execution**: Selected team members secretly vote to succeed or sabotage the mission.
5.  **Assassination**: If Good wins 3 missions, Evil gets one final chance to win by identifying Merlin.

The Avalon Task implements this game as a benchmark where an LLM agent plays against rule-based "naive" agents, testing its ability to deduce hidden information and make strategic decisions.

### Game Flow Logic

The game progresses through a state machine managed by the environment, transitioning between proposal, voting, and execution phases.

Title: Avalon Game Flow Logic
```mermaid
flowchart TD
    subgraph "Avalon Game Flow"
        A["Role Assignment"] --> B["Team Selection Phase"]
        B --> C["Team Voting Phase"]
        C -->|"Team Approved"| D["Mission Execution Phase"]
        C -->|"Team Rejected"| B
        D -->|"3 Successful Missions"| E["Assassination Phase"]
        D -->|"3 Failed Missions"| F["Evil Wins"]
        D -->|"Continue"| B
        E -->|"Merlin Identified"| F
        E -->|"Merlin Not Identified"| G["Good Wins"]
    end
```

Sources: [src/server/tasks/avalon/engine.py:6-444](), [src/server/tasks/avalon/task.py:28-287]()

## Implementation Architecture

The Avalon Task is implemented through several key components that bridge the gap between the AgentBench framework and the Avalon game logic.

Title: Avalon Class Relationships
```mermaid
classDiagram
    class AvalonBench {
        <<Task>>
        +num_players: int
        +agent_list: List
        +discussion: bool
        +data_file: str
        +start_sample(index, session)
        +calculate_overall(results)
    }
    
    class AvalonGameEnvironment {
        +config: AvalonBasicConfig
        +roles: List
        +is_good: List
        +quest_leader: int
        +phase: int
        +done: bool
        +reset()
        +choose_quest_team()
        +gather_team_votes()
        +gather_quest_votes()
    }
    
    class AvalonBasicConfig {
        +QUEST_PRESET: ClassVar
        +MAX_ROUNDS: ClassVar
        +PHASES: ClassVar
        +ROLES: ClassVar
        +from_num_players(num_players)
    }
    
    AvalonBench "1" --> "1" AvalonGameEnvironment : initializes
    AvalonGameEnvironment "1" --> "1" AvalonBasicConfig : uses
    
    class Agent {
        <<Abstract>>
        +id: int
        +role: int
        +side: bool
        +propose_team()
        +vote_on_team()
        +vote_on_mission()
    }

    class NaiveAgent {
        +strategy: str
    }

    class LLMAgent {
        +session: Session
    }
    
    AvalonBench "1" --> "5" Agent : manages
    Agent <|-- NaiveAgent
    Agent <|-- LLMAgent
```

### Component Roles

*   **`AvalonBench`**: The main entry point that inherits from `Task`. it handles the loading of data from `data/avalon/dev.json` and manages the lifecycle of a single game sample. [src/server/tasks/avalon/task.py:28-35]()
*   **`AvalonGameEnvironment`**: Encapsulates the core game rules, maintaining the state of missions, votes, and player roles. [src/server/tasks/avalon/engine.py:100-110]()
*   **`AvalonBasicConfig`**: Defines constants such as the number of players required for missions and the mapping of roles to sides. [src/server/tasks/avalon/engine.py:6-15]()
*   **Agents**: The task supports both `NaiveAgent` (rule-based) and `LLMAgent` (interacting via `Session`). Currently, configurations usually involve one LLM agent and four naive agents. [configs/tasks/avalon.yaml:14-18]()

For details on the game engine logic, see [Avalon Game Engine](#3.1.1).
For details on the task class and session handling, see [Avalon Task Implementation](#3.1.2).

Sources: [src/server/tasks/avalon/engine.py:6-444](), [src/server/tasks/avalon/task.py:28-91]()

## Configuration

The Avalon Task is configured via YAML files in `configs/tasks/` and `configs/assignments/`.

### Task Parameters
The `configs/tasks/avalon.yaml` file defines how the `AvalonBench` class is instantiated.

| Parameter | Description |
| :--- | :--- |
| `module` | The python path to the task class: `src.server.tasks.avalon.AvalonBench`. |
| `num_players` | Number of players (default is 5). |
| `discussion` | Boolean indicating if players can discuss before voting. |
| `agent_list` | A list of strings (`"llm"` or `"naive"`) defining the agent type for each seat. |
| `data_file` | Path to the JSON file containing specific game scenarios. |

Sources: [configs/tasks/avalon.yaml:1-18](), [configs/assignments/test_avalon.yaml:1-16]()

### Scenario Data
Game scenarios are defined in `data/avalon/dev.json`. Each entry specifies the initial leader and the secret roles assigned to each of the 5 positions.

```json
{
    "num_players": 5,
    "quest_leader": 0,
    "role_names": ["Servant", "Merlin", "Servant", "Assassin", "Minion"]
}
```

Sources: [data/avalon/dev.json:1-102]()

## Evaluation Metrics

The `AvalonBench.calculate_overall` method processes the results of multiple game samples to produce two primary metrics:

1.  **Win Rate**: The frequency with which the team containing the LLM agent (Player 0) wins the game.
2.  **Deduction Accuracy**: A metric measuring how accurately the LLM agent identified the hidden roles of other players by the end of the game.

Title: Avalon Evaluation Flow
```mermaid
flowchart LR
    A["TaskOutput (Game Result)"] --> B["calculate_overall()"]
    B --> C["Win Rate (Player 0)"]
    B --> D["Avg Deduction Accuracy"]
    C --- E["Binary: Team Win/Loss"]
    D --- F["Role Prediction vs. Actual Roles"]
```

Sources: [src/server/tasks/avalon/task.py:48-68](), [src/server/tasks/avalon/task.py:281-287]()

---

# Page: Avalon Game Engine

# Avalon Game Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/tasks/avalon.yaml](configs/tasks/avalon.yaml)
- [data/avalon/dev.json](data/avalon/dev.json)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the Avalon Game Engine, a core component of the Avalon Task within the AgentBench framework. The Avalon Game Engine is responsible for simulating and managing the state of the Avalon game, a social deduction game where players must deduce who among them belongs to the good or evil side.

For information about how the Avalon Game Engine is used within the broader Avalon Task implementation, see [3.1.2 Avalon Task Implementation]().

## Architecture Overview

The Avalon Game Engine consists of two main classes:
1. `AvalonBasicConfig`: A configuration class that defines game parameters. [src/server/tasks/avalon/engine.py:6-98]()
2. `AvalonGameEnvironment`: The core game environment that handles game state and logic. [src/server/tasks/avalon/engine.py:100-445]()

### Code Entity Relationship
The following diagram bridges the logical game concepts to the Python classes and attributes found in `src/server/tasks/avalon/engine.py`.

```mermaid
classDiagram
    class AvalonBasicConfig {
        +QUEST_PRESET : dict
        +MAX_ROUNDS : int
        +PHASES : list
        +ROLES : list
        +num_players : int
        +num_good : int
        +num_evil : int
        +from_num_players(num_players)
        +from_presets(presets)
    }
    
    class AvalonGameEnvironment {
        +config : AvalonBasicConfig
        +round : int
        +quest : int
        +phase : int
        +turn : int
        +done : bool
        +good_victory : bool
        +quest_leader : int
        +roles : list
        +is_good : list
        +quest_results : list
        +quest_team : list
        +team_votes : list
        +quest_votes : list
        +reset()
        +assign_roles()
        +get_partial_sides(player_id)
        +choose_quest_team(team, leader)
        +gather_team_votes(votes)
        +gather_quest_votes(votes)
        +choose_assassination_target(player, target)
    }
    
    AvalonGameEnvironment o-- AvalonBasicConfig : uses
```
Sources: [src/server/tasks/avalon/engine.py:6-445]()

## Game Mechanics and Phases

The Avalon game follows a specific sequence of phases and operates according to established rules. These phases are defined in `AvalonBasicConfig.PHASES`. [src/server/tasks/avalon/engine.py:45-46]()

```mermaid
stateDiagram-v2
    [*] --> TeamSelection : "Phase 0"
    TeamSelection --> TeamVoting : "choose_quest_team()"
    TeamVoting --> TeamSelection : "Rejected (gather_team_votes)"
    TeamVoting --> QuestVoting : "Approved (gather_team_votes)"
    QuestVoting --> TeamSelection : "Next Quest (gather_quest_votes)"
    QuestVoting --> Assassination : "3 Quests Succeeded"
    Assassination --> [*] : "choose_assassination_target()"
    
    note right of TeamSelection
        Leader selects team members
        for the current quest.
    end note
    
    note right of TeamVoting
        All players vote to 
        approve/reject the team.
    end note
    
    note right of QuestVoting
        Team members vote on
        quest success/failure.
    end note
```
Sources: [src/server/tasks/avalon/engine.py:45-46](), [src/server/tasks/avalon/engine.py:262-445]()

## AvalonBasicConfig Class

The `AvalonBasicConfig` class defines the configuration and rule settings. It maps the number of players to specific game constraints.

### Class Constants
- `QUEST_PRESET`: Defines `num_players_for_quest` and `num_fails_for_quest` based on total player count. [src/server/tasks/avalon/engine.py:10-41]()
- `ROLES`: Maps integer IDs to strings: `0: "Merlin"`, `1: "Percival"`, `2: "Morgana"`, `3: "Mordred"`, `4: "Oberon"`, `5: "Servant"`, `6: "Minion"`, `7: "Assassin"`. [src/server/tasks/avalon/engine.py:47]()

### Initialization
The engine supports dynamic configuration or static presets:
- `from_num_players(num_players)`: Automatically calculates `num_good` and `num_evil` and assigns standard roles. [src/server/tasks/avalon/engine.py:53-84]()
- `from_presets(presets)`: Allows manual override of roles like `merlin`, `percival`, etc. [src/server/tasks/avalon/engine.py:86-98]()

Sources: [src/server/tasks/avalon/engine.py:6-98]()

## AvalonGameEnvironment Class

The `AvalonGameEnvironment` manages the runtime state. It tracks the current `quest` (1-5) and the `turn` (attempts to pick a team within a quest). [src/server/tasks/avalon/engine.py:172-185]()

### Role Assignment Logic
The `assign_roles()` method handles the distribution of identities. [src/server/tasks/avalon/engine.py:190-231]()
1. It identifies the indices of evil players. [src/server/tasks/avalon/engine.py:202]()
2. It assigns special evil roles (Assassin, Morgana, etc.) then fills with Minions. [src/server/tasks/avalon/engine.py:204-215]()
3. It assigns special good roles (Merlin, Percival) then fills with Servants. [src/server/tasks/avalon/engine.py:217-228]()

### Information Asymmetry
The engine enforces "fog of war" via `get_partial_sides(player_id)`. [src/server/tasks/avalon/engine.py:245-256]()
- **Merlin**: Sees all evil players (except Mordred).
- **Evil Players**: See each other (except Oberon).
- **Percival**: Sees Merlin and Morgana as candidates for Merlin.

### Data Flow: Turn Execution
The following diagram illustrates how agent actions flow through the environment methods.

```mermaid
sequenceDiagram
    participant A as Agent (Leader)
    participant E as AvalonGameEnvironment
    participant P as All Players
    
    A->>E: choose_quest_team(team_indices)
    Note over E: Validates team size
    E->>P: Request Team Votes
    P->>E: gather_team_votes(vote_list)
    
    alt Majority Approved
        E->>E: Transition to Phase 2 (Quest Voting)
    else Rejected / 5th Turn
        E->>E: Increment turn, New Leader
    end
```
Sources: [src/server/tasks/avalon/engine.py:274-350]()

## Win Conditions

The engine evaluates win conditions at the end of `gather_quest_votes` and `choose_assassination_target`.

1. **Quest-based Victory**:
   - If `quest_results.count(False) >= 3`, Evil wins immediately. [src/server/tasks/avalon/engine.py:375-377]()
   - If `quest_results.count(True) >= 3`, the game enters the `Assassination` phase (Phase 3). [src/server/tasks/avalon/engine.py:379-381]()

2. **Assassination Phase**:
   - The Assassin calls `choose_assassination_target(target_id)`. [src/server/tasks/avalon/engine.py:429-444]()
   - If `roles[target_id] == 0` (Merlin), `good_victory` is set to `False`. [src/server/tasks/avalon/engine.py:438-440]()
   - Otherwise, `good_victory` is `True`. [src/server/tasks/avalon/engine.py:442-443]()

Sources: [src/server/tasks/avalon/engine.py:375-444]()

## Task Data Integration

The engine is often initialized from external data files (e.g., `data/avalon/dev.json`). These files specify the `num_players`, initial `quest_leader`, and the exact `role_names` to be assigned to ensure reproducible evaluation scenarios. [data/avalon/dev.json:1-102]()

The `AvalonBench` task implementation (see [3.1.2]()) uses these JSON objects to call `AvalonGameEnvironment.from_presets()`. [configs/tasks/avalon.yaml:1-20]()

Sources: [data/avalon/dev.json:1-102](), [configs/tasks/avalon.yaml:1-20]()

---

# Page: Avalon Task Implementation

# Avalon Task Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/assignments/test_avalon.yaml](configs/assignments/test_avalon.yaml)
- [configs/tasks/avalon.yaml](configs/tasks/avalon.yaml)

</details>



This document provides a detailed explanation of how the Avalon task is implemented in AgentBench and how it interacts with agents. The Avalon task is a social deduction game environment designed to evaluate agent capabilities in reasoning about hidden information, deception, and cooperation.

For information about the underlying game rules and mechanics, see [3.1.1 Avalon Game Engine]().

## AvalonBench Class Overview

The `AvalonBench` class is the main implementation of the Avalon task, defined as a subclass of the AgentBench `Task` interface. This class orchestrates the game flow, agent interactions, and evaluation metrics.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +get_indices()
        +start_sample()
        +calculate_overall()
    }
    
    class AvalonBench {
        -num_players: int
        -agent_list: List[str]
        -discussion: bool
        -data_file: str
        -data: List[Tuple[dict, set]]
        +get_indices()
        +start_sample()
        +calculate_overall()
    }

    Task <|-- AvalonBench
    AvalonBench --> "AvalonGameEnvironment" : "manages game state"
    AvalonBench --> "AvalonScoring" : "calculates metrics"
    AvalonBench --> "AGENT_FINDER" : "instantiates agents"
    AvalonBench --> "SessionWrapper" : "proxies interactions"
```

Sources: [src/server/tasks/avalon/task.py:28-45](), [src/server/tasks/avalon/task.py:23-26]()

## Core Components and Data Flow

The Avalon task implementation integrates multiple components that work together to create the game environment and evaluate agent performance.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        AB["AvalonBench"]
        AGE["AvalonGameEnvironment"]
        SW["SessionWrapper"]
        AF["AGENT_FINDER"]
        AS["AvalonScoring"]
    end

    subgraph "Natural Language / Logic Space"
        GameRules["Game Rules & Turn Logic"]
        AgentLogic["Agent Decision Making"]
        Metrics["Win Rate & Deduction Accuracy"]
    end

    AB -- "instantiates" --> AGE
    AB -- "uses" --> AF
    AF -- "returns" --> Naive["find_naive_agent"]
    AF -- "returns" --> LLM["LLMAgentWithDiscussion"]
    
    AB -- "wraps" --> SW
    SW -- "interacts with" --> AgentLogic
    
    AGE -- "enforces" --> GameRules
    AB -- "evaluates via" --> AS
    AS -- "outputs" --> Metrics
```

Sources: [src/server/tasks/avalon/task.py:10-18](), [src/server/tasks/avalon/task.py:23-26]()

## Task Initialization and Configuration

The `AvalonBench` class is initialized with several key parameters typically defined in YAML configuration files such as `configs/tasks/avalon.yaml`.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `num_players` | `int` | Total players in the session (default: 5) |
| `agent_list` | `List[str]` | Types of agents per slot (e.g., `["llm", "naive", "naive"...]`) |
| `discussion` | `bool` | Whether to allow multi-agent discussion phases |
| `data_file` | `str` | Path to the JSON data file containing game presets |

The `data_file` is loaded during `__init__`, and `get_indices` returns the range of samples available in that file.

Sources: [src/server/tasks/avalon/task.py:29-44](), [src/server/tasks/avalon/task.py:46-47](), [configs/tasks/avalon.yaml:1-18]()

## Game Execution Flow

The `start_sample` method drives the execution of each game scenario. It initializes the `AvalonGameEnvironment` from presets and manages the transition between game phases.

```mermaid
sequenceDiagram
    participant AB as AvalonBench
    participant GE as AvalonGameEnvironment
    participant P as Player Agents (LLM/Naive)
    
    AB->>GE: from_presets(data)
    Note over AB, P: Initialize Agents via AGENT_FINDER
    
    loop Until Game Over
        AB->>GE: get_phase()
        alt Phase 0: Team Selection
            AB->>P: propose_team()
            P-->>AB: team_list
            AB->>GE: choose_quest_team(team)
        else Phase 1: Team Voting
            AB->>P: vote_on_team()
            P-->>AB: votes
            AB->>GE: gather_team_votes(votes)
        else Phase 2: Quest Voting
            AB->>P: vote_on_mission()
            P-->>AB: mission_votes
            AB->>GE: gather_quest_votes(mission_votes)
        else Phase 3: Assassination
            AB->>P: assassinate()
            P-->>AB: target_id
            AB->>GE: choose_assassination_target(target_id)
        end
    end
    
    AB->>P: get_believed_sides()
    AB->>AB: calculate_overall()
```

Sources: [src/server/tasks/avalon/task.py:73-287]()

## Agent Integration and Session Management

The Avalon task supports a mix of LLM and Naive (rule-based) agents. 

### Agent Mapping
The `AGENT_FINDER` dictionary maps string identifiers to agent classes:
- `naive`: Maps to `find_naive_agent`, which returns rule-based logic.
- `llm`: Maps to `LLMAgentWithDiscussion`, which uses the LLM via the session.

### Session Wrapper
To maintain a consistent interface, the task uses a `SessionWrapper`.
- For the LLM agent, the actual `Session` provided by the framework is wrapped.
- For Naive agents, a `FakeSession` is used to satisfy the interface without making external calls.

The task enforces a constraint: **Only at most one LLM agent is allowed** per game instance in the current implementation.

Sources: [src/server/tasks/avalon/task.py:23-26](), [src/server/tasks/avalon/task.py:84-91](), [src/server/tasks/avalon/task.py:104-122]()

## Scoring and Evaluation

The task evaluates agent performance using two primary metrics calculated in `calculate_overall`:

1.  **Win Rate**: Percentage of games where the LLM agent's side (Good or Evil) successfully achieved their victory condition.
2.  **Deduction Accuracy**: A metric provided by `AvalonScoring.deduction_acc` that measures how well the agent identified the hidden roles of other players at the end of the game.

```python
# Metric calculation logic in calculate_overall
for result in results:
    if result.status == SampleStatus.COMPLETED:
        llm_idx = result.result['llm_idx']
        if result.result[f'Player_{llm_idx}_wins']:
            win_counter += 1
        deduc_acc += result.result[f'Player_{llm_idx}_deduc_acc']
        valid_games += 1
```

Sources: [src/server/tasks/avalon/task.py:48-68](), [src/server/tasks/avalon/task.py:280-287]()

## YAML Configuration Examples

Tasks are configured in `configs/tasks/avalon.yaml`. These configurations define the environment parameters and the composition of the player group.

### Single LLM Agent Configuration
This configuration sets up one LLM agent against four naive rule-based agents.
```yaml
avalon-dev-single:
  parameters:
    name: "AvalonBench-dev-single"
    data_file: "data/avalon/dev.json"
    agent_list: ["llm", "naive", "naive", "naive", "naive"]
```

### Assignment Configuration
To run the task, an assignment file (e.g., `configs/assignments/test_avalon.yaml`) links a specific model to the task definition.
```yaml
assignments:
  - agent:
      - gpt-3.5-turbo-0613
    task:
      - avalon-dev-single
```

Sources: [configs/tasks/avalon.yaml:14-18](), [configs/assignments/test_avalon.yaml:9-13]()

---

# Page: Card Game Task

# Card Game Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/tasks/card_game.yaml](configs/tasks/card_game.yaml)

</details>



The Card Game Task is a strategic digital card game environment within the AgentBench framework, specifically based on the **Aquawar** (or Digital Card Game/DCG) game. It is designed to evaluate a language model agent's ability to handle complex rules, perform strategic decision-making under imperfect information, and manage game state transitions.

## Task Overview

The task simulates a turn-based battle where players control "fish" cards. The agent must select a team, execute actions (attacks or skills), and attempt to deduce the opponent's hidden fish types.

```mermaid
graph TB
    subgraph "Card Game Task Architecture"
        A["AgentBench Framework"] --> B["CardGame Class"]
        B -- "manages" --> C["Docker Container"]
        C -- "runs" --> D["Aquawar Environment"]
        B -- "interacts via" --> E["Session Proxy"]
        E -- "calls" --> F["Agent Implementation"]
    end
```

Sources: [configs/tasks/card_game.yaml:1-7](), [src/server/tasks/card_game/task.py:11-20]()

## Game Rules and Components

### Fish Types and Abilities
The game features a variety of fish, each defined by unique IDs, HP, and ATK. The agent interacts with these entities through the `Fish` and `FishType` abstractions.

| ID | Name | Role/Ability Type | Target Requirement |
| :--- | :--- | :--- | :--- |
| 1 | Spray | Active (No Target) | None |
| 2 | Flame | Active (Allied) | Allied Fish |
| 3 | Eel | Active (No Target) | None |
| 4 | Sunfish | Active (Allied) | Allied Fish |
| 5 | Barracuda | Active (Enemy) | Enemy Fish |
| 6 | Mobula | Active (Allied/Enemy) | Allied Fish |
| 8 | Octopus | Active (Allied/Enemy) | Allied Fish |
| 9 | White Shark | Active (Enemy) | Enemy Fish |
| 10 | Hammerhead | Active (Enemy) | Enemy Fish |

Sources: [src/server/tasks/card_game/AI/AI_En.py:22-34](), [src/server/tasks/card_game/AI/AI_En.py:201-236]()

### Gameplay Phases
1.  **Pick Phase**: The agent selects a starting lineup of fish IDs using the `Pick` method [src/server/tasks/card_game/AI/AI_En.py:43-56]().
2.  **Action Phase**: The agent chooses between a `Normal` attack or an `Active` skill via the `Act` method [src/server/tasks/card_game/AI/AI_En.py:340-348]().
3.  **Assertion Phase**: After the first stage, the agent can use the `Assert` method to guess the identity of an enemy fish to gain a tactical advantage [src/server/tasks/card_game/AI/AI_En.py:160-164]().

## Implementation Details

### Task Configuration
The task is configured via `configs/tasks/card_game.yaml`. It specifies the Docker image and resource allocation for the environment.

- **Module**: `src.server.tasks.card_game.CardGame` [configs/tasks/card_game.yaml:2]()
- **Docker Image**: `longinyu/agentbench-card_game` [configs/tasks/card_game.yaml:4]()
- **Parameters**:
    - `port`: 12347 [configs/tasks/card_game.yaml:6]()
    - `workers`: 10 [configs/tasks/card_game.yaml:7]()
    - `test_time`: Number of game iterations (3 for dev, 5 for std) [configs/tasks/card_game.yaml:12-17]()

### Natural Language to Code Mapping
The following diagram bridges the game's conceptual actions to the underlying code entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["'Select my team'"]
        N2["'Use special skill'"]
        N3["'I guess enemy 1 is a shark'"]
    end

    subgraph "Code Entity Space (AI_En.py)"
        C1["Pick(game)"]
        C2["Act(game) -> _decide(game)"]
        C3["Assert(game) -> _guess(game)"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    
    C2 -- "creates" --> AC["Action Object"]
    AC -- "fields" --> ACF["Action.type, Action.target"]
```

Sources: [src/server/tasks/card_game/AI/AI_En.py:43-348]()

### Server and Session Flow
The `CardGame` task utilizes a specialized `Server` to handle the communication between the game engine (running in Docker) and the LLM agent.

```mermaid
sequenceDiagram
    participant Worker as TaskWorker
    participant Task as CardGame Task
    participant Srv as CardGame Server
    participant Agent as Agent Interface

    Worker->>Task: start_sample()
    Task->>Srv: start(session)
    Srv->>Srv: listen(port=12347)
    
    Note over Srv, Agent: Game Loop
    Srv->>Agent: action(prompt, history)
    Agent-->>Srv: LLM Response (JSON/Text)
    Srv->>Srv: parse_response()
    Srv-->>Task: return game_result
```

Sources: [src/server/tasks/card_game/server.py:1-66](), [configs/tasks/card_game.yaml:6]()

## Evaluation Metric: Win-Rate

The primary metric for the Card Game task is the **Win-Rate**.
- The task tracks the number of games won by the agent against a baseline heuristic AI.
- Results are aggregated in the `calculate_overall` method (inherited or implemented via the Task interface) to provide a final performance percentage.
- The `test_time` parameter in the YAML configuration determines the number of samples used to calculate this rate [configs/tasks/card_game.yaml:12-17]().

## Docker Setup

The environment is encapsulated in a Docker container to ensure reproducibility and isolate the game engine's dependencies.
- **Image**: `longinyu/agentbench-card_game` [configs/tasks/card_game.yaml:4]()
- **Connectivity**: The Task Worker communicates with the container over a specified TCP port (default `12347`) [configs/tasks/card_game.yaml:6]().
- **Lifecycle**: The container is managed by the Task Worker, which starts the environment at the beginning of a sample and releases resources upon completion.

Sources: [configs/tasks/card_game.yaml:1-18](), [src/server/tasks/card_game/task.py:11-20]()

---

# Page: Other Tasks

# Other Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/tasks/alfworld.yaml](configs/tasks/alfworld.yaml)
- [configs/tasks/dbbench.yaml](configs/tasks/dbbench.yaml)
- [configs/tasks/kg.yaml](configs/tasks/kg.yaml)
- [configs/tasks/ltp.yaml](configs/tasks/ltp.yaml)
- [configs/tasks/mind2web.yaml](configs/tasks/mind2web.yaml)
- [configs/tasks/os.yaml](configs/tasks/os.yaml)
- [configs/tasks/webshop.yaml](configs/tasks/webshop.yaml)
- [data/alfworld/dev.json](data/alfworld/dev.json)
- [data/alfworld/logic/alfred.pddl](data/alfworld/logic/alfred.pddl)
- [data/dbbench/dev.jsonl](data/dbbench/dev.jsonl)
- [data/knowledgegraph/dev.json](data/knowledgegraph/dev.json)
- [data/lateralthinkingpuzzle/dev.xlsx](data/lateralthinkingpuzzle/dev.xlsx)
- [data/mind2web/prompt/llm_prompt.json](data/mind2web/prompt/llm_prompt.json)
- [data/os_interaction/data/dev.json](data/os_interaction/data/dev.json)
- [data/os_interaction/res/dockerfiles/default](data/os_interaction/res/dockerfiles/default)
- [data/os_interaction/res/dockerfiles/packages](data/os_interaction/res/dockerfiles/packages)
- [data/os_interaction/res/dockerfiles/ubuntu](data/os_interaction/res/dockerfiles/ubuntu)

</details>



This page provides an overview of the remaining task environments in AgentBench: OS Interaction, Database (DBBench), Knowledge Graph (KG), ALFWorld (Householding), WebShop, Mind2Web, and Lateral Thinking Puzzle (LTP).

## OS Interaction
The OS task evaluates an agent's ability to operate within a Linux environment to solve problems ranging from file manipulation to system administration.

### Environment and Tools
The task utilizes a Docker-based environment. The configuration specifies a `local-os` image and a directory for task-specific Dockerfiles `data/os_interaction/res/dockerfiles` [configs/tasks/os.yaml:49-51](). Agents interact with the system using three primary tools:
*   `bash_action`: Executes bash scripts in the container [configs/tasks/os.yaml:9-16]().
*   `answer_action`: Provides the final string answer to a question [configs/tasks/os.yaml:37-44]().
*   `finish_action`: Signals task completion with a justification [configs/tasks/os.yaml:23-30]().

### Data Structure
The task is split into multiple sub-datasets (1-7) representing different problem categories, each with its own `problem_file` (JSON) and `script_dir` [configs/tasks/os.yaml:70-90]().

Sources: [configs/tasks/os.yaml:1-105]()

## Database (DBBench)
DBBench evaluates the agent's proficiency in SQL generation and database manipulation across various complex scenarios.

### Execution Model
The task employs a `docker` environment driver with a `redis` state driver [configs/tasks/dbbench.yaml:37-40](). It supports 32 concurrent sessions [configs/tasks/dbbench.yaml:4]().
Agents are provided with two functions:
*   `execute_sql`: Runs a query against the target database [configs/tasks/dbbench.yaml:10-17]().
*   `commit_final_answer`: Submits a list of results as the final solution [configs/tasks/dbbench.yaml:23-32]().

### Data Sources
*   **Standard Set**: Uses `data/dbbench/standard.jsonl` [configs/tasks/dbbench.yaml:48]().
*   **Training Set**: Includes a specific database file `data/dbbench/db_train` and a JSONL problem set [configs/tasks/dbbench.yaml:53-54]().
*   **Sample Content**: Data files include the database type (e.g., `wikisql`, `wikitq`), the table schema (columns and types), and the ground truth SQL query [data/dbbench/dev.jsonl:1-2]().

Sources: [configs/tasks/dbbench.yaml:1-55](), [data/dbbench/dev.jsonl:1-2]()

## Knowledge Graph (KG)
The KG task focuses on complex question answering over a large-scale knowledge graph (Freebase) using SPARQL queries.

### Connectivity
The task can run in two modes:
1.  **Manual**: Connects to an existing SPARQL endpoint at `http://localhost:3001/sparql` [configs/tasks/kg.yaml:8-11]().
2.  **Docker**: Automatically starts a Virtuoso SPARQL server using a provided `.db` file [configs/tasks/kg.yaml:17-24]().

### Task Flow
The agent receives a natural language question and associated entities (e.g., "Pat Connaughton" -> `m.0j50kb6`) [data/knowledgegraph/dev.json:3-9](). The agent must generate SPARQL queries or logic actions to retrieve the correct answer entity from the graph.

Sources: [configs/tasks/kg.yaml:1-36](), [data/knowledgegraph/dev.json:1-170]()

## ALFWorld (Householding)
ALFWorld is a synthetic environment where agents perform multi-step household tasks (e.g., "pick and place", "heat and place") based on PDDL (Planning Domain Definition Language).

### Domain Logic
The environment is governed by an Alfred PDDL domain definition [data/alfworld/logic/alfred.pddl:4](). It defines:
*   **Predicates**: `atLocation`, `inReceptacle`, `isHot`, `isClean`, etc. [data/alfworld/logic/alfred.pddl:20-53]().
*   **Actions**: `look`, `inventory`, `GotoLocation`, `PickupObject`, `OpenObject`, etc. [data/alfworld/logic/alfred.pddl:64-185]().

### Implementation
The `ALFWorld` class [configs/tasks/alfworld.yaml:2]() uses a base configuration and a multi-turn prompt strategy [configs/tasks/alfworld.yaml:7-8](). Agents use a `take_action` function to interact with the TextWorld-based environment [configs/tasks/alfworld.yaml:11-21]().

Sources: [configs/tasks/alfworld.yaml:1-35](), [data/alfworld/logic/alfred.pddl:1-185](), [data/alfworld/dev.json:1-34]()

## WebShop and Mind2Web
These tasks evaluate web-based agent capabilities, from e-commerce navigation to general UI interaction.

### WebShop
*   **Objective**: Find products based on keywords and attributes.
*   **Tools**: `search_action` (keywords) and `click_action` (UI values) [configs/tasks/webshop.yaml:7-32]().
*   **Scale**: Standard evaluation covers 200 samples [configs/tasks/webshop.yaml:37-38]().

### Mind2Web
*   **Objective**: Perform real-world tasks on complex websites (e.g., booking flights).
*   **Environment**: Uses the `longinyu/agentbench-mind2web` Docker image [configs/tasks/mind2web.yaml:4]().
*   **Model Integration**: Configured to use a `flan-t5-base` model for candidate generation/scoring within the task logic [configs/tasks/mind2web.yaml:15-18]().

Sources: [configs/tasks/webshop.yaml:1-45](), [configs/tasks/mind2web.yaml:1-38]()

## Lateral Thinking Puzzle (LTP)
LTP tests creative reasoning through a "Twenty Questions" style game where the agent must solve a riddle by asking yes/no questions.

### Configuration
*   **Docker Image**: `longinyu/agentbench-ltp` [configs/tasks/ltp.yaml:4]().
*   **Parameters**: Maximum of 25 rounds allowed per puzzle [configs/tasks/ltp.yaml:6]().
*   **Data**: Puzzles are stored in Excel format (`.xlsx`) [configs/tasks/ltp.yaml:12-17]().

Sources: [configs/tasks/ltp.yaml:1-17]()

## Task Entity Mapping

The following diagrams bridge the gap between the natural language task descriptions and the specific code entities/data files used in the implementation.

### Operating System and Database Task Architecture
This diagram maps the `OSInteraction` and `DBBenchTask` classes to their respective Docker and data dependencies.

```mermaid
graph TD
    subgraph "OS_Interaction_Space"
        OS_C["src.server.tasks.os_interaction.OSInteraction"]
        OS_DOCKER["data/os_interaction/res/dockerfiles/default"]
        OS_DATA["data/os_interaction/data/1/*.json"]
        OS_SCRIPT["data/os_interaction/scripts/1/"]
        
        OS_C -->|Uses| OS_DOCKER
        OS_C -->|Loads| OS_DATA
        OS_C -->|Executes| OS_SCRIPT
    end

    subgraph "DBBench_Space"
        DB_C["src.server.tasks.dbbench.DBBenchTask"]
        DB_DATA["data/dbbench/standard.jsonl"]
        DB_SQL["data/dbbench/wikisql_init.sql"]
        
        DB_C -->|Loads| DB_DATA
        DB_C -->|Initializes| DB_SQL
    end

    subgraph "Common_Infrastructure"
        D_DRV["env_driver: docker"]
        R_STA["state_driver: redis"]
    end

    OS_C --> D_DRV
    DB_C --> D_DRV
    D_DRV --> R_STA
```
Sources: [configs/tasks/os.yaml:2, 49-51, 70-71](), [configs/tasks/dbbench.yaml:2, 37-40, 48](), [data/dbbench/dev.jsonl:1]()

### Householding and Knowledge Graph Data Flow
This diagram maps the PDDL-based ALFWorld logic and the SPARQL-based KG logic to their implementation classes.

```mermaid
graph LR
    subgraph "ALFWorld_Logic"
        ALF_C["src.server.tasks.alfworld.ALFWorld"]
        ALF_PDDL["data/alfworld/logic/alfred.pddl"]
        ALF_PROM["alfworld_multiturn_plan_first.json"]
        
        ALF_C -->|Reference| ALF_PDDL
        ALF_C -->|Prompt| ALF_PROM
    end

    subgraph "KG_Logic"
        KG_C["src.server.tasks.knowledgegraph.KnowledgeGraph"]
        KG_DATA["data/knowledgegraph/std.json"]
        KG_SRV["http://localhost:3001/sparql"]
        
        KG_C -->|Parses| KG_DATA
        KG_C -->|Queries| KG_SRV
    end
```
Sources: [configs/tasks/alfworld.yaml:2, 8](), [data/alfworld/logic/alfred.pddl:4](), [configs/tasks/kg.yaml:2, 11, 29]()

## Task Metrics Summary

| Task | Metric Basis | Success Criteria |
| :--- | :--- | :--- |
| **OS** | File/System State | Result of validation scripts in `data/os_interaction/scripts/` |
| **DB** | SQL Execution | Comparison of query results against ground truth in `data/dbbench/*.jsonl` |
| **KG** | Entity F1/Accuracy | Match between agent-retrieved entities and `answer_argument` in JSON |
| **ALFWorld** | Goal Reachability | Achievement of the goal state defined in the PDDL trial |
| **WebShop** | Reward | Scalar value (0-1) based on product attribute match |
| **Mind2Web** | Step Success | Correct element selection and action type per step |
| **LTP** | Progress | Solving the riddle within 25 rounds |

Sources: [configs/tasks/os.yaml:5, 71](), [configs/tasks/dbbench.yaml:5](), [data/knowledgegraph/dev.json:20-26](), [configs/tasks/webshop.yaml:5](), [configs/tasks/mind2web.yaml:10](), [configs/tasks/ltp.yaml:6]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/agents/api_agents.yaml](configs/agents/api_agents.yaml)
- [configs/agents/openai-chat.yaml](configs/agents/openai-chat.yaml)

</details>



## Purpose and Scope

This document describes the Agent system in AgentBench, which serves as the interface between Large Language Models (LLMs) and the benchmark tasks. The Agent component standardizes how LLMs interact with tasks, enabling fair evaluation of different models across diverse environments.

For information about specific agent implementations such as LLM-based agents, refer to [LLM Agents](#4.1). For information about baseline agent implementations, refer to [Naive Agents](#4.2).

## Agent Hierarchy

AgentBench utilizes an inheritance-based hierarchy to manage different model types. All agents inherit from a base `AgentClient` which defines the core `inference()` method used for processing task inputs.

```mermaid
classDiagram
    class AgentClient {
        <<abstract>>
        +inference(history) AgentOutput
    }
    class HTTPAgent {
        +url: str
        +prompter: Prompter
        +inference(history) AgentOutput
    }
    class FastchatClient {
        +model_name: str
        +inference(history) AgentOutput
    }
    class ClaudeAgent {
        +api_key: str
        +inference(history) AgentOutput
    }
    class TestAgent {
        +inference(history) AgentOutput
    }

    AgentClient <|-- HTTPAgent
    AgentClient <|-- FastchatClient
    AgentClient <|-- ClaudeAgent
    AgentClient <|-- TestAgent
```

Sources: [src/client/agents/__init__.py:1-3](), [configs/agents/openai-chat.yaml:1-1]()

## Agent Types

AgentBench supports several types of agents that can be evaluated on the benchmark tasks:

| Agent Type | Description | Use Case |
|------------|-------------|----------|
| **LLM Agents** | High-performance models (OpenAI, Claude, FastChat) | Primary evaluation targets for reasoning and tool use. |
| **Naive Agents** | Simple baseline agents like `TestAgent` | Smoke-testing the framework and establishing performance floors. |

For details on LLM-based implementations, see [LLM Agents](#4.1). For baseline details, see [Naive Agents](#4.2).

Sources: [configs/agents/api_agents.yaml:1-24](), [README.md:125-126]()

## Agent Configuration System

Agents are configured using a YAML-based system that supports inheritance and parameter overwriting. The `src.utils.ConfigLoader` handles these configurations, allowing common settings (like OpenAI API headers) to be shared across multiple model versions.

### Example: Configuration Inheritance
In `configs/agents/api_agents.yaml`, models like `gpt-3.5-turbo-0613` import a base configuration and provide specific overrides.

```yaml
gpt-3.5-turbo-0613:
    import: "./openai-chat.yaml"
    parameters:
        name: "gpt-3.5-turbo-0613"
        body:
            model: "gpt-3.5-turbo-0613"
            max_tokens: 512
```

The base `openai-chat.yaml` defines the `HTTPAgent` module and shared parameters:

```yaml
module: src.client.agents.HTTPAgent
parameters:
  url: https://api.openai.com/v1/chat/completions
  prompter:
    name: role_content_dict
  return_format: "{response[choices][0][message][content]}"
```

Sources: [configs/agents/api_agents.yaml:1-7](), [configs/agents/openai-chat.yaml:1-13]()

## Interaction Flow

The interaction between agents and tasks is mediated by a `Session` object. The Task invokes the session, which in turn calls the agent's inference engine.

```mermaid
sequenceDiagram
    participant T as "Task Implementation"
    participant S as "Session Proxy"
    participant A as "AgentClient (e.g. HTTPAgent)"
    participant API as "LLM Endpoint (OpenAI/Claude)"
    
    T->>S: action(observation)
    S->>A: inference(history)
    Note over A: Prompter transforms history<br/>into API-specific format
    A->>API: HTTP POST (JSON Body)
    API-->>A: JSON Response
    A->>A: Parse return_format
    A-->>S: AgentOutput(content, status)
    S-->>T: response_string
```

Sources: [configs/agents/openai-chat.yaml:1-13](), [docs/Extension_en.md:70-84]()

## Agent Diagnostic Tools

To ensure an agent is correctly configured and reachable before starting a long-running benchmark, AgentBench provides a diagnostic utility:

```bash
python -m src.client.agent_test --config configs/agents/api_agents.yaml --agent gpt-3.5-turbo-0613
```

This utility instantiates the agent and performs a simple "Hello" test to verify the `HTTPAgent` or specific client logic.

Sources: [README.md:118-126]()

---

# Page: LLM Agents

# LLM Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/agents/api_agents.yaml](configs/agents/api_agents.yaml)
- [configs/agents/fs_agent.yaml](configs/agents/fs_agent.yaml)
- [configs/agents/openai-chat.yaml](configs/agents/openai-chat.yaml)
- [configs/agents/openai-text.yaml](configs/agents/openai-text.yaml)

</details>



## Purpose and Scope

This document details the implementation and usage of Large Language Model (LLM) based agents within the AgentBench framework. It focuses on the technical structure, configuration schema, and interaction patterns of these agents, covering `HTTPAgent`, `FastChatAgent`, and specialized API implementations.

## Overview

LLM Agents in AgentBench are the primary subjects of evaluation. They are implemented as clients that receive observations from tasks and return actions generated by a language model. The framework supports a variety of LLM backends, including OpenAI (Chat and Text), Claude, and self-hosted models via FastChat.

```mermaid
graph TD
    subgraph "AgentBench Client Space"
        A["AgentClient (Base)"] --> B["HTTPAgent"]
        A --> C["FastChatAgent"]
        A --> D["ClaudeAgent"]
        
        B --> E["OpenAI Chat Strategy"]
        B --> F["OpenAI Text Strategy"]
    end
    
    subgraph "Natural Language Space"
        G["Prompter Strategy"]
        H["Return Format Parser"]
    end

    B -- "Uses" --> G
    B -- "Uses" --> H
```

Sources: [configs/agents/openai-chat.yaml:1-14](), [configs/agents/fs_agent.yaml:1-8](), [configs/agents/openai-text.yaml:1-13]()

## Core Implementations

### HTTPAgent
The `HTTPAgent` is a versatile client designed to interact with any RESTful LLM API. It is highly configurable via YAML, allowing users to define headers, body structures, and parsing logic without modifying Python code.

Key components of `HTTPAgent`:
- **URL & Headers**: Defines the endpoint and authentication (e.g., Bearer tokens).
- **Prompter**: A strategy for transforming a list of messages into the specific format required by the API (e.g., a single string for text models or a JSON array for chat models).
- **Return Format**: A Python string template used to extract the model's response from the API's JSON output.

**Configuration Example (OpenAI Chat):**
```yaml
module: src.client.agents.HTTPAgent
parameters:
  url: https://api.openai.com/v1/chat/completions
  headers:
    Content-Type: application/json
    Authorization: Bearer <% API_KEY %>
  prompter:
    name: role_content_dict
    args:
      agent_role: assistant
  return_format: "{response[choices][0][message][content]}"
```
Sources: [configs/agents/openai-chat.yaml:1-14]()

### FastChatAgent
The `FastChatAgent` (referenced as `src.client.agents.FastChatAgent` in config) is used to connect to a FastChat controller. This allows AgentBench to evaluate open-source models like Vicuna or WizardLM hosted locally.

| Parameter | Description |
| :--- | :--- |
| `controller_address` | The URL of the FastChat controller (e.g., `http://localhost:55555`) |
| `model_name` | The specific model identifier registered in the controller |
| `temperature` | Sampling temperature for the model |
| `max_new_tokens` | Limit on the length of the generated response |

Sources: [configs/agents/fs_agent.yaml:1-24]()

## Prompter Strategies

The `HTTPAgent` uses a `prompter` to bridge the gap between the task's message history and the model's expected input format.

| Prompter Name | Behavior | Target Model Type |
| :--- | :--- | :--- |
| `role_content_dict` | Converts history into a list of dictionaries with `role` and `content` keys. | Chat Models (GPT-3.5/4) |
| `prompt_string` | Flattens history into a single continuous string. | Text Models (Davinci) |

Sources: [configs/agents/openai-chat.yaml:9-12](), [configs/agents/openai-text.yaml:11-12]()

## Agent Configuration Schema

AgentBench uses an extended YAML syntax for agent definitions, supporting `import` for modularity and `<% VARIABLE %>` placeholders for dynamic values.

```mermaid
graph LR
    subgraph "Config Entities"
        BASE["Base Config (e.g., openai-chat.yaml)"]
        SPEC["Specific Model (e.g., api_agents.yaml)"]
    end

    SPEC -- "import" --> BASE
    SPEC -- "overwrite parameters" --> BASE
```

- **Import**: Allows a specific model (e.g., `gpt-3.5-turbo-0613`) to inherit the base HTTP structure of a generic chat agent.
- **Parameters**: Deep-merged into the imported configuration. For instance, `api_agents.yaml` overrides the `model` field in the request body.

Sources: [configs/agents/api_agents.yaml:1-24](), [configs/agents/openai-chat.yaml:1-14]()

## Diagnostic Utility: agent_test

The `agent_test` utility is a diagnostic tool used to verify that an agent is correctly configured and reachable before starting a full benchmark run. It simulates a simple interaction to check:
1. Network connectivity to the API/Controller.
2. Correctness of the `Authorization` headers.
3. Success of the `prompter` and `return_format` parsing logic.

## LLM Interaction Flow

The interaction between a Task and an LLM Agent follows a structured data flow, typically mediated by a `Session` object.

```mermaid
sequenceDiagram
    participant T as Task (e.g., Avalon)
    participant S as SessionProxy
    participant A as AgentClient (HTTPAgent)
    participant API as LLM API (OpenAI/FastChat)

    T->>S: action(prompt_content)
    S->>A: inference(history)
    Note over A: Apply Prompter Strategy
    A->>API: POST /completions (JSON Body)
    API-->>A: JSON Response
    Note over A: Apply return_format template
    A-->>S: AgentOutput (text)
    S-->>T: Parsed Result
```

Sources: [src/server/tasks/avalon/agents/llm_with_discussion.py:154-232](), [configs/agents/openai-chat.yaml:1-14]()

### Specialized Implementation: Avalon LLM Agent
In the Avalon task, the `LLMAgentWithDiscussion` class extends the standard agent logic to handle game-specific state. It utilizes the `SessionWrapper` to manage complex multi-turn prompts defined in `src/server/tasks/avalon/prompts.py`.

- **Initialization**: Sets up the agent's role (Good/Evil), ID, and session. [src/server/tasks/avalon/agents/llm_with_discussion.py:12-26]()
- **Action Execution**: Calls `self.session.action()` which internally triggers the `AgentClient` inference. [src/server/tasks/avalon/agents/llm_with_discussion.py:154-232]()
- **Information Injection**: Uses `self.session.inject()` to provide the LLM with game rules or identity updates without requiring an immediate response. [src/server/tasks/avalon/agents/llm_with_discussion.py:90-104]()

Sources: [src/server/tasks/avalon/agents/llm_with_discussion.py:9-257](), [src/server/tasks/avalon/prompts.py:1-144]()

---

# Page: Naive Agents

# Naive Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/agents/api_agents.yaml](configs/agents/api_agents.yaml)

</details>



## Purpose and Scope

Naive Agents in AgentBench serve as non-LLM baselines for comparing sophisticated agent behaviors. These agents implement rule-based strategies, primarily for the **Avalon** task, providing a performance floor. Additionally, the framework includes a `TestAgent` used for system diagnostics and smoke-testing the communication infrastructure without incurring API costs.

Sources: [src/server/tasks/avalon/agents/baseline_agents.py:8-82](), [src/agent.py:118-125]()

## TestAgent Implementation

The `TestAgent` is the simplest naive agent in the framework. It is used to verify that the task-agent communication loop is functioning correctly. Unlike LLM agents that process natural language prompts, the `TestAgent` returns fixed or echo responses.

### Class Definition and Data Flow

```mermaid
sequenceDiagram
    participant S as Session (Task Side)
    participant C as TestAgent (Agent Side)
    
    S->>C: inference(history) [src/agent.py:121]
    Note over C: Ignores history content
    C-->>S: AgentOutput(content="1", status=NORMAL) [src/agent.py:123]
```

The `TestAgent` inherits from `AgentClient` [src/agent.py:118]() and overrides the `inference` method to always return the string `"1"`. This is particularly useful for tasks that require binary choices or simple numeric inputs during initial integration testing.

Sources: [src/agent.py:118-125]()

## Avalon Naive Agents

Specialized naive agents are implemented for the Avalon social deduction task. These agents follow the `Agent` interface defined specifically for the Avalon game engine logic.

### Class Hierarchy

```mermaid
classDiagram
    class "Agent" {
        +int id
        +String name
        +int role
        +propose_team()
        +vote_on_team()
        +vote_on_mission()
    }
    class "NaiveAgent" {
        +int side
        +List player_sides
        +initialize_game_info()
        +assign_side()
    }
    class "NaiveMinion" {
        +propose_team()
        +vote_on_mission()
    }
    class "NaiveAssassin" {
        +assassinate()
    }
    class "NaiveServant" {
        +List possible_player_sides
        +generate_team_preferences()
    }
    
    Agent <|-- NaiveAgent [src/server/tasks/avalon/agents/baseline_agents.py:8]
    NaiveAgent <|-- NaiveMinion [src/server/tasks/avalon/agents/baseline_agents.py:84]
    NaiveAgent <|-- NaiveAssassin [src/server/tasks/avalon/agents/baseline_agents.py:128]
    NaiveAgent <|-- NaiveMerlin [src/server/tasks/avalon/agents/baseline_agents.py:171]
    NaiveAgent <|-- NaiveServant [src/server/tasks/avalon/agents/baseline_agents.py:195]
```

Sources: [src/server/tasks/avalon/agents/agent.py:3-82](), [src/server/tasks/avalon/agents/baseline_agents.py:8-351]()

### Specialized Behaviors

| Agent Type | Role | Strategy Implementation |
|:---|:---|:---|
| **NaiveMinion** | Evil | Proposes teams including self and evil allies; votes to fail missions [src/server/tasks/avalon/agents/baseline_agents.py:84-127](). |
| **NaiveAssassin** | Evil | Identical to Minion but adds a random assassination target at game end [src/server/tasks/avalon/agents/baseline_agents.py:128-170](). |
| **NaiveMerlin** | Good | Proposes teams consisting only of players it knows are good [src/server/tasks/avalon/agents/baseline_agents.py:171-194](). |
| **NaiveServant** | Good | Uses Bayesian-style reasoning to maintain probabilities of player alignments [src/server/tasks/avalon/agents/baseline_agents.py:195-344](). |

## Comparison with Production LLM Agents

Naive agents differ from production LLM agents (e.g., GPT-4, Claude) in their interaction model and configuration.

### Interaction Model Mapping

```mermaid
graph LR
    subgraph "Natural Language Space (LLM Agents)"
        A1["Prompt Construction"] --> A2["LLM Inference"]
        A2 --> A3["Output Parsing"]
    end

    subgraph "Code Entity Space (Naive/Test Agents)"
        B1["TestAgent.inference()"]
        B2["NaiveServant.propose_team()"]
        B3["AgentOutput"]
    end

    A1 -.->|Replaced by| B1
    A2 -.->|Replaced by| B2
    A3 -.->|Result Type| B3
```

### Configuration Differences
While LLM agents require complex YAML configurations involving API keys and prompter strategies (e.g., `gpt-3.5-turbo-0613` in [configs/agents/api_agents.yaml:1-7]()), naive agents are typically instantiated directly by the task environment or via simple module pointers in the task configuration.

Sources: [configs/agents/api_agents.yaml:1-24](), [src/server/tasks/avalon/agents/baseline_agents.py:346-371]()

## Agent Factory and Discovery

The `find_naive_agent` function acts as the entry point for creating these baseline agents within the Avalon task. It uses the `NAIVEAGENT_FINDER` dictionary to map string identifiers to their respective classes.

```python
# src/server/tasks/avalon/agents/baseline_agents.py:346-351
NAIVEAGENT_FINDER = {
    'Servant': NaiveServant,
    'Merlin': NaiveMerlin,
    'Assassin': NaiveAssassin,
    'Minion': NaiveMinion,
}
```

This allows the framework to swap between LLM-based players and naive baselines by simply changing the role assignment logic in the task worker.

Sources: [src/server/tasks/avalon/agents/baseline_agents.py:346-371]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lite-configs.yml](.github/workflows/lite-configs.yml)
- [configs/start_task.yaml](configs/start_task.yaml)
- [configs/start_task_lite.yaml](configs/start_task_lite.yaml)
- [configs/tasks/task_assembly.yaml](configs/tasks/task_assembly.yaml)

</details>



This page provides an overview of the configuration system in AgentBench, explaining how to configure tasks, agents, and assignments. AgentBench uses an extended YAML syntax to define how tasks and agents operate, allowing for flexible setup of benchmark environments without modifying code.

## Configuration Syntax & Logic

AgentBench employs a specialized `ConfigLoader` logic that extends standard YAML with keywords for modularity and inheritance. This allows for a hierarchical configuration structure where common settings are shared across multiple components.

### Key Keywords
*   **`import`**: Includes another YAML file's content into the current configuration. In `configs/tasks/task_assembly.yaml`, this is used to aggregate all individual task definitions [configs/tasks/task_assembly.yaml:5-14]().
*   **`default`**: Defines base parameters that apply to all items in the configuration unless specifically overridden. For example, a global Docker setup command can be defined once [configs/tasks/task_assembly.yaml:1-3]().
*   **`overwrite`**: Explicitly replaces a value from a parent or imported configuration instead of merging.

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "Logic Layer"
        CL["ConfigLoader (Deep Merge)"]
    end

    subgraph "File Layer"
        ASSEMBLY["task_assembly.yaml"]
        START["start_task.yaml"]
        TASK_SPEC["webshop.yaml, os.yaml, etc."]
        AGENT_SPEC["openai.yaml, fastchat.yaml, etc."]
        ASSIGN_SPEC["default.yaml, lite.yaml"]
    end

    START -- "import" --> ASSEMBLY
    ASSEMBLY -- "import" --> TASK_SPEC
    CL -- "Processes" --> START
    CL -- "Processes" --> AGENT_SPEC
    CL -- "Processes" --> ASSIGN_SPEC
```
Sources: [configs/tasks/task_assembly.yaml:1-14](), [configs/start_task.yaml:1-2]()

---

## Task Configuration

Task configurations define the parameters, concurrency limits, and Python module entry points for specific benchmark tasks. These are centrally managed through an assembly file that imports individual task definitions.

*   **Task Assembly**: The file `configs/tasks/task_assembly.yaml` acts as the registry for all available tasks in the framework [configs/tasks/task_assembly.yaml:5-14]().
*   **Task Presets**: Files like `configs/start_task.yaml` and `configs/start_task_lite.yaml` determine which tasks are launched and how many worker instances of each are created [configs/start_task.yaml:4-7]().

For details on defining `module`, `parameters`, and `docker` fields, see [Task Configuration](#5.1).

Sources: [configs/tasks/task_assembly.yaml:1-14](), [configs/start_task_lite.yaml:1-16]()

---

## Agent Configuration

Agent configurations define the parameters for different agent types, including API-based agents (OpenAI, Claude) and local LLM agents (FastChat). These are typically stored in the `configs/agents/` directory.

The configuration schema generally follows a `module`/`parameters` structure:
*   **`module`**: The Python class path (e.g., `src.agents.api_agents.OpenAIChat`).
*   **`parameters`**: Arguments passed to the agent's constructor, such as `model`, `api_key`, `temperature`, and `prompter` strategies.

For details on setting up API keys and prompter configurations, see [Agent Configuration](#5.2).

---

## Assignment Configuration

Assignment configuration specifies the "Who runs What" logic. It maps specific agents to specific tasks and defines the execution environment for a benchmark run.

*   **Mappings**: Defines a list of assignments, each pairing an agent configuration with a task configuration.
*   **Concurrency**: Sets the `max_concurrency` for the run.
*   **Output Paths**: Configures where results are saved, often using `TIMESTAMP` placeholders for unique run identification.

For details on the assignment list schema and `definition.yaml`, see [Assignment Configuration](#5.3).

---

## Configuration Presets

AgentBench provides presets to accommodate different hardware capabilities. The "Lite" configuration is specifically intended for environments with limited resources (e.g., laptops).

| Preset File | Purpose | Resource Usage |
| :--- | :--- | :--- |
| `configs/start_task.yaml` | Standard benchmark execution. | High (Requires significant RAM/GPU) |
| `configs/start_task_lite.yaml` | Low-resource testing. | Low (Minimal workers, lightweight tasks) |

The lite configuration can be invoked via:
`python -m src.start_task -a --config configs/start_task_lite.yaml` [configs/start_task_lite.yaml:5-8]().

### Configuration Component Relationship

```mermaid
graph LR
    subgraph "configs/assignments/"
        ASSIGN["Assignment (The Plan)"]
    end

    subgraph "configs/agents/"
        AGENT["Agent (The Actor)"]
    end

    subgraph "configs/tasks/"
        TASK["Task (The Environment)"]
    end

    ASSIGN -- "references" --> AGENT
    ASSIGN -- "references" --> TASK
    TASK -- "defines" --> DOCKER["Docker Context"]
```

Sources: [configs/start_task_lite.yaml:1-16](), [.github/workflows/lite-configs.yml:24-26]()

---

# Page: Task Configuration

# Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/tasks/alfworld.yaml](configs/tasks/alfworld.yaml)
- [configs/tasks/avalon.yaml](configs/tasks/avalon.yaml)
- [configs/tasks/card_game.yaml](configs/tasks/card_game.yaml)
- [configs/tasks/dbbench.yaml](configs/tasks/dbbench.yaml)
- [configs/tasks/kg.yaml](configs/tasks/kg.yaml)
- [configs/tasks/ltp.yaml](configs/tasks/ltp.yaml)
- [configs/tasks/mind2web.yaml](configs/tasks/mind2web.yaml)
- [configs/tasks/os.yaml](configs/tasks/os.yaml)
- [configs/tasks/task_assembly.yaml](configs/tasks/task_assembly.yaml)
- [configs/tasks/webshop.yaml](configs/tasks/webshop.yaml)

</details>



This page documents how to configure benchmark tasks in AgentBench using YAML files. Task configuration defines how tasks are set up, which implementation class to use, what parameters to apply, and how task workers initialize environments (including Docker and external tools).

For information about configuring agents, see [Agent Configuration](5.2). For information about assigning tasks to agents, see [Assignment Configuration](5.3).

## Configuration File Structure

Task configurations in AgentBench are defined in YAML files located in the `configs/tasks/` directory. Each task type has its own configuration file. These individual files are then imported by the main `task_assembly.yaml` file, which serves as the root registry for the Task Worker.

### Diagram: Task Configuration Registry

```mermaid
graph TD
    subgraph "Registry: configs/tasks/task_assembly.yaml"
        ROOT["task_assembly.yaml"]
    end
    
    subgraph "Task Definitions"
        ROOT --> OS["os.yaml"]
        ROOT --> DB["dbbench.yaml"]
        ROOT --> KG["kg.yaml"]
        ROOT --> M2W["mind2web.yaml"]
        ROOT --> AV["avalon.yaml"]
        ROOT --> ALF["alfworld.yaml"]
    end
    
    subgraph "Implementation Space"
        OS --> |"module"| OS_C["src.server.tasks.os_interaction.OSInteraction"]
        DB --> |"module"| DB_C["src.server.tasks.dbbench.DBBenchTask"]
        ALF --> |"module"| ALF_C["src.server.tasks.alfworld.ALFWorld"]
    end
```

Sources: [configs/tasks/task_assembly.yaml:5-14](), [configs/tasks/os.yaml:2](), [configs/tasks/dbbench.yaml:2](), [configs/tasks/alfworld.yaml:2]()

## Basic Configuration Format

Each task configuration file follows a hierarchical structure using the `default` keyword for shared settings and named keys for specific task variants (e.g., `std` vs `train`).

```yaml
default:
  module: "path.to.task.Class"
  docker:
    image: "optional-docker-image"
  parameters:
    concurrency: 16
    # ... shared params
    
variant-name:
  parameters:
    name: "specific-variant-id"
    data_file: "path/to/data.json"
    # ... overrides or additional params
```

The key components are:
- `module`: The Python class that the Task Worker instantiates to run the task [configs/tasks/os.yaml:2]().
- `docker`: Optional block specifying the container image for tasks requiring isolated environments like `card_game` or `mind2web` [configs/tasks/card_game.yaml:3-4](), [configs/tasks/mind2web.yaml:3-4]().
- `parameters`: A dictionary passed to the task class constructor.

Sources: [configs/tasks/os.yaml:1-5](), [configs/tasks/card_game.yaml:1-8]()

## Key Configuration Fields

### Tool Definitions
Tasks that support function calling or tool use (like OS Interaction, DBBench, and WebShop) define their available tools directly in the YAML `parameters`.

```yaml
parameters:
  tools:
    - type: "function"
      function:
        name: "execute_sql"
        description: "Executes a given SQL statement..."
        parameters:
          type: "object"
          properties:
            query: {type: "string", description: "..."}
          required: ["query"]
```
Sources: [configs/tasks/dbbench.yaml:7-35](), [configs/tasks/os.yaml:6-48](), [configs/tasks/webshop.yaml:6-32]()

### Environment Drivers
Tasks requiring external services (SQL databases, SPARQL servers, or Linux containers) configure their environment drivers in the YAML:
- `env_driver`: Specifies the backend (e.g., `docker`, `manual`) [configs/tasks/dbbench.yaml:37](), [configs/tasks/kg.yaml:8]().
- `env_options`: Contains networking and state storage (often `redis`) configurations [configs/tasks/os.yaml:57-63]().

## Task-Specific Examples

### 1. OS Interaction (Complex Data Config)
The OS task uses a `data_config` block to map multiple problem sets and script directories to specific index prefixes.
Sources: [configs/tasks/os.yaml:68-90]()

### 2. Knowledge Graph (Hybrid Setup)
The KG task configuration demonstrates how to switch between a `manual` SPARQL endpoint and a `docker` based Virtuoso server.
Sources: [configs/tasks/kg.yaml:1-25]()

### 3. Avalon (Multi-Agent Setup)
Avalon defines the `agent_list` to specify which slots are filled by the agent under test (`llm`) vs baseline agents (`naive`).
Sources: [configs/tasks/avalon.yaml:14-18]()

## Runtime Data Flow

When a Task Worker starts, it reads `task_assembly.yaml` to register all available task modules.

### Diagram: Task Initialization Flow

```mermaid
sequenceDiagram
    participant W as "Task Worker"
    participant CFG as "ConfigLoader"
    participant T as "Task Implementation Class"
    
    W->>CFG: "Load task_assembly.yaml"
    CFG->>CFG: "Deep merge 'default' and 'variant' blocks"
    W->>T: "Instantiate(parameters=merged_params)"
    Note over T: "src.server.tasks.base.Task.__init__"
    T->>T: "Load data_file/data_path"
    T->>T: "Setup env_driver (Docker/Redis)"
```

Sources: [configs/tasks/task_assembly.yaml:1-14](), [configs/tasks/os.yaml:64-94](), [configs/tasks/dbbench.yaml:37-44]()

## Summary of Task Parameters

| Task | Module | Key Parameters |
| :--- | :--- | :--- |
| **OS** | `...os_interaction.OSInteraction` | `round_limit`, `docker_config`, `data_config` |
| **DBBench** | `...dbbench.DBBenchTask` | `max_round`, `env_driver`, `tools` |
| **Avalon** | `...avalon.AvalonBench` | `num_players`, `agent_list`, `discussion` |
| **Mind2Web** | `...mind2web.Mind2Web` | `model_name_or_path`, `max_context_len`, `topk` |
| **ALFWorld** | `...alfworld.ALFWorld` | `max_step`, `split`, `prompts_path` |
| **WebShop** | `...webshop.WebShop` | `round`, `start`, `end`, `tools` |

Sources: [configs/tasks/os.yaml:1-5](), [configs/tasks/dbbench.yaml:1-5](), [configs/tasks/avalon.yaml:1-6](), [configs/tasks/mind2web.yaml:1-23](), [configs/tasks/alfworld.yaml:1-10](), [configs/tasks/webshop.yaml:1-5]()

---

# Page: Agent Configuration

# Agent Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/agents/api_agents.yaml](configs/agents/api_agents.yaml)
- [configs/agents/fs_agent.yaml](configs/agents/fs_agent.yaml)
- [configs/agents/openai-chat.yaml](configs/agents/openai-chat.yaml)
- [configs/agents/openai-text.yaml](configs/agents/openai-text.yaml)

</details>



## Purpose and Scope

This document explains how to configure agents in the AgentBench framework. Agent configuration defines how agents interact with tasks, process information, and generate responses. It utilizes an inheritance-based YAML system to manage diverse model types, from commercial APIs (OpenAI) to local deployments (FastChat). For information about the Agent interface implementation, see [Agent Interface](#2.2).

## Agent Configuration in System Architecture

Agent configurations bridge the gap between the `TaskWorker` runtime and the underlying LLM implementations. They specify the `module` to be instantiated and the `parameters` passed to the constructor.

**Agent Configuration in System Context**

```mermaid
graph TD
    subgraph "Configuration Files [configs/agents/]"
        A["api_agents.yaml"] -- "import" --> B["openai-chat.yaml"]
        C["fs_agent.yaml"]
    end
    
    subgraph "Code Entity Space"
        D["src.client.agents.HTTPAgent"]
        E["src.client.agents.FastChatAgent"]
    end
    
    subgraph "Runtime Flow"
        F["src.server.task_worker.TaskWorker"] -- "loads" --> G["AgentConfig"]
        G -- "instantiates" --> H["AgentInstance"]
        H -- "interacts via" --> I["src.session.Session"]
    end
    
    A -.-> D
    C -.-> E
```

Sources: `configs/agents/openai-chat.yaml:1-2` (), `configs/agents/fs_agent.yaml:2-3` (), `configs/agents/api_agents.yaml:1-4` ()

## Configuration File Structure

Agent configurations are defined in YAML files located in the `configs/agents/` directory. The framework supports a hierarchical structure using the following keywords:
*   `module`: The Python class path (e.g., `src.client.agents.HTTPAgent`) [configs/agents/openai-chat.yaml:1-1]().
*   `import`: Inherits configuration from another file [configs/agents/api_agents.yaml:2-2]().
*   `parameters`: Dictionary of arguments for the class constructor [configs/agents/fs_agent.yaml:3-3]().
*   `default`: A base configuration within a file that other entries in the same file can extend [configs/agents/fs_agent.yaml:1-1]().

**Configuration Inheritance and Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Config["YAML Configuration"]
        Logic["Constructor Arguments"]
    end

    subgraph "Code Entity Space"
        Base["openai-chat.yaml"]
        Specific["gpt-3.5-turbo-0613"]
        Class["src.client.agents.HTTPAgent"]
        
        Specific -- "import" --> Base
        Base -- "defines module" --> Class
        Specific -- "overwrites parameters" --> Logic
    end
```

Sources: `configs/agents/api_agents.yaml:1-8` (), `configs/agents/openai-chat.yaml:1-13` ()

## HTTP Agent Configuration

The `HTTPAgent` is the primary class for interacting with RESTful LLM APIs. It uses a `prompter` to transform message histories into API-specific payloads and a `return_format` to parse responses.

### Common HTTP Configurations

| Agent Type | Config File | API Endpoint | Prompter |
| :--- | :--- | :--- | :--- |
| **OpenAI Chat** | `openai-chat.yaml` | `.../v1/chat/completions` | `role_content_dict` |
| **OpenAI Text** | `openai-text.yaml` | `.../v1/completions` | `prompt_string` |

Sources: `configs/agents/openai-chat.yaml:3-10` (), `configs/agents/openai-text.yaml:4-12` ()

### Key Parameters for HTTPAgent

*   **`url`**: The target API endpoint [configs/agents/openai-chat.yaml:3-3]().
*   **`headers`**: Includes authentication, specifically the `Authorization: Bearer <% PUT-YOUR-OPENAI-KEY-HERE %>` placeholder [configs/agents/openai-chat.yaml:4-6]().
*   **`prompter`**:
    *   `role_content_dict`: Used for Chat APIs where messages are lists of objects with `role` and `content` [configs/agents/openai-chat.yaml:9-12]().
    *   `prompt_string`: Used for completion APIs where the entire history is flattened into a single string [configs/agents/openai-text.yaml:11-12]().
*   **`return_format`**: A Python f-string template used to extract the text from the JSON response.
    *   Chat: `"{response[choices][0][message][content]}"` [configs/agents/openai-chat.yaml:13-13]().
    *   Text: `"{response[choices][0][text]}"` [configs/agents/openai-text.yaml:13-13]().

## FastChat Agent Configuration

For local model deployment, AgentBench supports `FastChatAgent`. This configuration typically points to a local FastChat controller.

```yaml
default:
  module: "src.client.agents.FastChatAgent"
  parameters:
    name: "FastChat"
    controller_address: "http://localhost:55555"
    max_new_tokens: 512
    temperature: 0
```

Specific models (like `vicuna-33b` or `wizard-30b`) inherit these defaults and only specify their `model_name` as recognized by the FastChat controller [configs/agents/fs_agent.yaml:9-24]().

Sources: `configs/agents/fs_agent.yaml:1-24` ()

## API Key Setup

AgentBench uses a placeholder system for sensitive credentials. Before running, users must replace the placeholders in the YAML files:

1.  **OpenAI**: Locate `configs/agents/openai-chat.yaml` or `configs/agents/openai-text.yaml`.
2.  **Edit**: Change `<% PUT-YOUR-OPENAI-KEY-HERE %>` to your actual API key [configs/agents/openai-chat.yaml:6-6]().
3.  **Variable Substitution**: Some configurations use `<% NAME %>` which is dynamically filled by the `ConfigLoader` based on the top-level key in the YAML [configs/agents/openai-text.yaml:3-3]().

## Example: api_agents.yaml

The `api_agents.yaml` file demonstrates how to define multiple specific models by importing base configurations and overriding parameters:

```yaml
gpt-3.5-turbo-0613:
    import: "./openai-chat.yaml"
    parameters:
        name: "gpt-3.5-turbo-0613"
        body:
            model: "gpt-3.5-turbo-0613"
            max_tokens: 512
```

In this case, the `body` parameter (which contains the payload sent to the API) is merged with the base `body` from `openai-chat.yaml` [configs/agents/api_agents.yaml:1-8]().

Sources: `configs/agents/api_agents.yaml:1-24` (), `configs/agents/openai-chat.yaml:1-13` ()

---

# Page: Assignment Configuration

# Assignment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/assignments/default.yaml](configs/assignments/default.yaml)
- [configs/assignments/definition.yaml](configs/assignments/definition.yaml)
- [configs/assignments/lite.yaml](configs/assignments/lite.yaml)
- [configs/assignments/test_avalon.yaml](configs/assignments/test_avalon.yaml)
- [configs/start_task.yaml](configs/start_task.yaml)
- [configs/start_task_lite.yaml](configs/start_task_lite.yaml)

</details>



## Purpose and Scope

Assignment configuration in AgentBench defines the mapping between agents and tasks, establishing which models evaluate on which benchmarks. It also controls execution parameters such as concurrency limits for specific tasks and agents, and defines the output directory structure. These configurations are primarily consumed by the `src.assigner` module to orchestrate the evaluation pipeline.

## Configuration Directory Structure

The `configs/assignments/` directory contains the orchestration logic for the benchmark.

*   **`definition.yaml`**: The base definition file that imports task and agent catalogs.
*   **`default.yaml`**: The standard evaluation suite configuration.
*   **`lite.yaml`**: A resource-efficient preset for low-concurrency or local testing.
*   **Task-specific configs**: Files like `test_avalon.yaml` used for targeted debugging or single-task runs.

Sources: [configs/assignments/definition.yaml:1-11](), [configs/assignments/default.yaml:1-18](), [configs/assignments/lite.yaml:1-23]()

## Component Architecture

The assignment configuration bridges the abstract definitions of agents and tasks into concrete execution units managed by the `Assigner`.

```mermaid
graph TD
    subgraph "Configuration Space"
        DEF["definition.yaml"]
        ASSIGN["default.yaml / lite.yaml"]
    end

    subgraph "Code Entity Space"
        LC["ConfigLoader"]
        AS["src.assigner.Assigner"]
        TC["src.client.TaskClient"]
    end

    DEF -- "imports" --> TA["tasks/task_assembly.yaml"]
    DEF -- "imports" --> AA["agents/api_agents.yaml"]
    
    ASSIGN -- "extends" --> DEF
    ASSIGN -- "parsed by" --> LC
    LC -- "initializes" --> AS
    
    AS -- "communicates via" --> TC
    TC -- "targets" --> CONTROLLER["Task Controller API"]
```

Sources: [configs/assignments/definition.yaml:1-11](), [configs/assignments/default.yaml:1-18]()

## Key Configuration Sections

### 1. Definitions and Overwrites
The `definition` block (typically in `definition.yaml`) sets up the environment for the assignments. It often overwrites the default task module to use `src.client.TaskClient` [configs/assignments/definition.yaml:4](), which directs the assigner to communicate with a remote `TaskController` at a specific `controller_address` [configs/assignments/definition.yaml:6]().

### 2. Concurrency Settings
The `concurrency` block limits the number of simultaneous samples for specific tasks or agents. This prevents overwhelming API rate limits or exhausting Task Worker resources.

| Target | Field | Description | Example |
| :--- | :--- | :--- | :--- |
| **Task** | `concurrency.task` | Max concurrent samples per task type | `dbbench-std: 5` |
| **Agent** | `concurrency.agent` | Max concurrent requests per model | `gpt-3.5-turbo-0613: 5` |

Sources: [configs/assignments/default.yaml:3-9](), [configs/assignments/lite.yaml:8-13]()

### 3. Assignments List
The `assignments` field is a list of objects defining the Cartesian product of agents and tasks to be evaluated.

*   **Schema**: Each entry contains an `agent` key and a `task` key.
*   **Multi-mapping**: If `agent` or `task` is a list, the framework evaluates every agent in the list against every task in the list [configs/assignments/default.yaml:10-15]().

```mermaid
graph LR
    subgraph "Assignment Entry"
        AGENTS["Agent List: [A1, A2]"]
        TASKS["Task List: [T1, T2]"]
    end
    
    subgraph "Execution Pairs"
        P1["(A1, T1)"]
        P2["(A1, T2)"]
        P3["(A2, T1)"]
        P4["(A2, T2)"]
    end
    
    AGENTS --> P1
    AGENTS --> P2
    AGENTS --> P3
    AGENTS --> P4
    TASKS --> P1
    TASKS --> P2
    TASKS --> P3
    TASKS --> P4
```

Sources: [configs/assignments/default.yaml:10-15](), [configs/assignments/test_avalon.yaml:9-13]()

### 4. Output Path Template
The `output` field defines the destination for logs, `runs.jsonl`, and `overall.json`. It supports the `{TIMESTAMP}` substitution string, which is resolved at runtime to prevent overwriting previous results.

```yaml
output: "outputs/{TIMESTAMP}"
```

Sources: [configs/assignments/default.yaml:17](), [configs/assignments/lite.yaml:22]()

## Execution Data Flow

The `Assigner` uses the configuration to populate a bipartite graph for resource allocation.

```mermaid
sequenceDiagram
    participant Assigner as src.assigner.Assigner
    participant Loader as ConfigLoader
    participant Controller as Task Controller
    
    Assigner->>Loader: load_config(assignment_path)
    Loader->>Loader: Deep merge (import/overwrite)
    Assigner->>Controller: /list_workers (Sync capacities)
    
    Note over Assigner: Resolve assignments into Sample list
    
    loop While Samples Remaining
        Assigner->>Assigner: Check Concurrency (configs/assignments)
        Assigner->>Controller: /start_sample (InteractRequest)
        Controller-->>Assigner: Sample ID / Status
    end
    
    Assigner->>Assigner: Write results to output/{TIMESTAMP}
```

Sources: [configs/assignments/definition.yaml:1-11](), [configs/assignments/default.yaml:1-18]()

## Presets Comparison

AgentBench provides pre-configured assignments for different hardware and budget constraints.

| Feature | `default.yaml` | `lite.yaml` |
| :--- | :--- | :--- |
| **Concurrency** | 5 per task/agent [configs/assignments/default.yaml:5-8]() | 1 per task/agent [configs/assignments/lite.yaml:10-13]() |
| **Purpose** | Full benchmark evaluation | Local testing / Debugging |
| **Tasks** | Full suite (DB, OS, etc.) | Selected low-resource tasks |

Sources: [configs/assignments/default.yaml:1-18](), [configs/assignments/lite.yaml:1-23]()

---

# Page: Execution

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

# Page: Task Controller

# Task Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/start_task.yaml](configs/start_task.yaml)
- [configs/start_task_lite.yaml](configs/start_task_lite.yaml)

</details>



The Task Controller is a core component of the AgentBench execution framework that manages the distribution, execution, and monitoring of tasks across multiple workers. It serves as a central coordination point, maintaining worker states, handling task assignments, and managing the lifecycle of task sessions.

For information about how tasks are executed by workers, see [6.2 Task Workers](). For information about task assignment configuration, see [6.3 Task Assigner]().

## Purpose and Responsibilities

The Task Controller handles the following key responsibilities:

- Managing a registry of available task workers.
- Assigning task samples to appropriate workers based on capacity.
- Creating and tracking sessions between agents and tasks.
- Routing interactions between agents and tasks via REST API.
- Monitoring worker health through heartbeat mechanisms.
- Cleaning up expired sessions and dead workers.
- Collecting and reporting task results.

Sources: [src/server/task_controller.py:175-209]()

## Architecture Overview

The Task Controller is implemented as a FastAPI application that exposes a set of endpoints for task management. It consists of several interrelated classes that manage different aspects of the task execution process.

### Task Controller Class Hierarchy

```mermaid
classDiagram
    class "TaskController" {
        +tasks: Dict[str, TaskData]
        +sessions: Sessions
        +tasks_lock: Lock
        +start_sample(request: StartSampleRequest)
        +interact(request: InteractRequest)
        +cancel(request: CancelRequest)
        +list_workers()
        +receive_heartbeat(request: RegisterRequest)
        +calculate_overall(request: CalculateOverallRequest)
    }
    class "TaskData" {
        +indices: List[SampleIndex]
        +workers: Dict[int, WorkerData]
        +next_worker_id: int
        +get_worker_id()
    }
    class "WorkerData" {
        +id: int
        +address: str
        +capacity: int
        +current: int
        +status: WorkerStatus
        +lock: TimeoutLock
        +last_visit: float
    }
    class "Sessions" {
        +sessions: Dict[int, SessionData]
        +lock: Lock
        +add_session(sid, data)
        +get_session(sid)
    }
    class "SessionData" {
        +name: str
        +index: SampleIndex
        +worker_id: int
        +start: float
        +last_update: float
        +lock: TimeoutLock
    }
    class "TimeoutLock" {
        +timeout: float
        +acquire()
        +release()
        +handle(other_lock)
    }
    "TaskController" --> "TaskData" : "manages [src/server/task_controller.py:177]"
    "TaskController" --> "Sessions" : "manages [src/server/task_controller.py:178]"
    "TaskData" --> "WorkerData" : "contains [src/server/task_controller.py:116]"
    "Sessions" --> "SessionData" : "contains [src/server/task_controller.py:136]"
    "WorkerData" --> "TimeoutLock" : "uses [src/server/task_controller.py:82]"
    "SessionData" --> "TimeoutLock" : "uses [src/server/task_controller.py:54]"
```

Sources: [src/server/task_controller.py:14-172](), [src/server/task_controller.py:175-209]()

## Core Components

### TimeoutLock
`TimeoutLock` is a specialized asynchronous lock that extends `asyncio.Lock` with timeout functionality. It prevents deadlocks by raising a `TimeoutError` if the lock cannot be acquired within a specified time (default 10s).

Sources: [src/server/task_controller.py:14-45]()

### SessionData
`SessionData` stores information about a specific task execution instance, including the task name, the specific `SampleIndex` being executed, and the `worker_id` responsible for the sample. It uses a `last_update` timestamp to track activity for garbage collection.

Sources: [src/server/task_controller.py:48-72]()

### WorkerData
`WorkerData` maintains information about a registered task worker. It tracks the worker's `capacity` (max concurrent tasks) and `current` (active tasks). The `status` field uses the `WorkerStatus` enum (`ALIVE`, `COMA`, `DEAD`).

Sources: [src/server/task_controller.py:75-111]()

## Task Controller Flow

### Worker Registration and Heartbeat

```mermaid
sequenceDiagram
    participant W as "TaskWorker [src/server/task_worker.py]"
    participant TC as "TaskController [src/server/task_controller.py]"
    participant TD as "TaskData"
    
    W->>TC: "POST /receive_heartbeat (RegisterRequest)"
    TC->>TC: "Acquire tasks_lock"
    alt "New Task Type"
        TC->>TD: "Initialize TaskData with SampleIndices"
    end
    alt "New Worker"
        TC->>TD: "get_worker_id()"
        TC->>TC: "Create WorkerData"
    else "Existing Worker"
        TC->>TC: "Update last_visit & capacity"
        alt "Status is COMA/DEAD"
            TC->>TC: "_sync_worker_status()"
        end
    end
    TC-->>W: "Return Worker ID"
```

The heartbeat system allows workers to register with the controller and maintain their active status. Workers periodically send heartbeat messages containing their address, capacity, and task indices they can handle.

Sources: [src/server/task_controller.py:269-294](), [src/server/task_controller.py:461-543]()

### Task Assignment and Session Management

When a `start_sample` request is received, the controller:
1. Verifies the task exists and the index is valid in `TaskData.indices`.
2. Finds an available worker where `worker.current < worker.capacity`.
3. Increments `worker.current` and creates a `SessionData` entry.
4. Forwards the `StartSampleRequest` to the worker's `/start_sample` endpoint.
5. If the worker fails or returns a non-running status, it calls `_finish_session` to clean up.

Sources: [src/server/task_controller.py:295-356]()

### Task Interaction

```mermaid
sequenceDiagram
    participant A as "AgentClient [src/server/agent_client.py]"
    participant TC as "TaskController [src/server/task_controller.py]"
    participant S as "Sessions"
    participant W as "TaskWorker [src/server/task_worker.py]"
    
    A->>TC: "POST /interact (InteractRequest)"
    TC->>S: "sessions.lock.acquire()"
    TC->>S: "get_session(sid)"
    S-->>TC: "SessionData"
    TC->>TC: "session.lock.acquire()"
    TC->>W: "Forward InteractRequest to Worker"
    W-->>TC: "TaskSampleExecutionResult"
    TC->>TC: "Update session.last_update"
    alt "Result.status != RUNNING"
        TC->>TC: "_finish_session(sid)"
    end
    TC-->>A: "Return Result"
```

Sources: [src/server/task_controller.py:358-392]()

## Lifecycle Management

### Session and Worker Cleanup
The controller runs two background garbage collection loops:
1. **`_session_gc`**: Periodically (every 240s) checks for sessions where `last_update` has expired. It attempts to call `/cancel` on the worker before removing the session.
2. **`clean_worker`**: Identifies workers that haven't sent a heartbeat. Workers are marked `COMA` after 60s and `DEAD` after 120s. Dead workers with no active sessions are removed from `TaskData`.

Sources: [src/server/task_controller.py:627-708]()

### Worker Synchronization
The `_sync_worker_status` method reconciles the controller's session list with the worker's actual state. It calls the worker's `/list_sessions` endpoint. If there is a mismatch, the controller either updates its local `Sessions` or commands the worker to `cancel_all` to reset to a known state.

Sources: [src/server/task_controller.py:461-543]()

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/list_workers` | GET | Returns a dictionary of all registered workers and their metadata. |
| `/list_sessions` | GET | Returns all active session IDs and their associated task names. |
| `/sync_all` | POST | Forces a synchronization check across all registered workers. |
| `/cancel_all` | POST | Commands all workers to terminate all active sessions. |
| `/start_sample` | POST | Selects a worker and initializes a new task sample session. |
| `/interact` | POST | Routes agent actions to the specific worker holding the session. |

Sources: [src/server/task_controller.py:195-206]()

## Configuration

The Task Controller is typically started via `src.server.task_controller` and listens on a port defined in the environment or command line (default 5000). It is a key service in the `extra/docker-compose.yml` deployment.

Sources: [src/server/task_controller.py:711-721](), [README.md:49-54]()

---

# Page: Task Workers

# Task Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/start_task.yaml](configs/start_task.yaml)
- [configs/start_task_lite.yaml](configs/start_task_lite.yaml)
- [data/os_interaction/res/dockerfiles/default](data/os_interaction/res/dockerfiles/default)
- [data/os_interaction/res/dockerfiles/packages](data/os_interaction/res/dockerfiles/packages)
- [data/os_interaction/res/dockerfiles/ubuntu](data/os_interaction/res/dockerfiles/ubuntu)

</details>



## Purpose and Scope

Task Workers are the execution engines of the AgentBench framework. While the Task Controller manages the global state and session routing, the Task Workers host the actual task logic and environment. This document details the implementation of `src.server.task_worker`, the worker registration lifecycle, the capacity model for concurrent task execution, and the integration with Docker for isolated task environments.

## Overview

A Task Worker is a standalone service that registers itself with a `TaskController`. It is responsible for instantiating a specific `Task` subclass and executing individual samples when requested. 

### Key Responsibilities
1.  **Environment Isolation**: Many tasks (like OS and DB) require Docker containers. Workers manage these resources.
2.  **Concurrency Management**: Workers report their `capacity` to the controller and manage multiple simultaneous `Session` objects.
3.  **Result Reporting**: Upon sample completion, the worker returns a `TaskSampleExecutionResult` to the controller.

```mermaid
graph TD
    subgraph "Task Worker Architecture"
        TW["src.server.task_worker.TaskWorker"]
        Task["Task Subclass (e.g., OSInteraction)"]
        Docker["Docker Engine / Socket"]
        
        TW --> |"instantiates"| Task
        Task --> |"manages"| Docker
        
        subgraph "Internal State"
            Sessions["Dict[session_id, Session]"]
            Cap["Capacity / Concurrency"]
        end
        
        TW --> Sessions
        TW --> Cap
    end
    
    TC["src.server.task_controller.TaskController"]
    TC --> |"POST /start_sample"| TW
    TW --> |"POST /heartbeat"| TC
```
Sources: [src/server/task_controller.py:74-117](), [configs/start_task.yaml:1-7]()

## Worker Registration and Lifecycle

The lifecycle of a Task Worker is driven by the `src.start_task` entry point. This script reads the configuration and spawns worker processes.

### Registration Flow
1.  **Startup**: The worker is initialized with a task name, a local port, and the address of the `TaskController`.
2.  **Heartbeat**: The worker sends a registration heartbeat to the controller's `/heartbeat` endpoint.
3.  **Capability Announcement**: The heartbeat includes the task type, the worker's API address, and its `capacity` (max concurrent samples).
4.  **Health Monitoring**: The controller tracks workers using the `WorkerData` class, marking them as `ALIVE`, `COMA`, or `DEAD` based on heartbeat frequency.

```mermaid
sequenceDiagram
    participant ST as "src.start_task"
    participant TW as "TaskWorker (Process)"
    participant TC as "TaskController"
    
    ST->>TW: Launch Process (port 5000)
    TW->>TC: POST /heartbeat {task: "os-std", capacity: 5}
    TC->>TC: Register WorkerData (status=ALIVE)
    
    loop Every N seconds
        TW->>TC: Heartbeat
        alt No Heartbeat
            TC->>TC: Status -> COMA
        else Timeout exceeded
            TC->>TC: Status -> DEAD
        end
    end
```
Sources: [src/server/task_controller.py:75-111](), [src/server/task_controller.py:461-543]()

## Capacity and Concurrency Model

AgentBench uses a capacity-based scheduling model. Each task type has different resource footprints, which determines how many workers are started and how many concurrent samples each worker can handle.

### Resource Footprint Table
The following profiles are defined in the framework for standard deployments:

| Task Name | Memory (Approx) | Startup Time | Typical Concurrency |
| :--- | :--- | :--- | :--- |
| `webshop` | ~15G | ~3min | 1-2 |
| `mind2web` | ~1G | ~5min | 3-5 |
| `dbbench` | < 500M | ~20s | 5+ |
| `os-std` | < 500M | ~5s | 5+ |
| `alfworld` | < 500M | ~10s | 5+ |

Sources: [README.md:168-179](), [configs/start_task.yaml:4-7]()

### Configuration-Driven Startup
The `configs/start_task.yaml` file defines how many workers to launch for specific tasks. For example:
- `dbbench-std: 5` tells the framework to launch 5 worker instances for the Database benchmark.
- The `lite` preset (`configs/start_task_lite.yaml`) reduces these counts for resource-constrained environments.

Sources: [configs/start_task.yaml:1-7](), [configs/start_task_lite.yaml:1-16]()

## Docker Integration

Tasks that require high isolation (Operating System, Database) utilize Docker. The Task Worker or the Task instance itself interacts with the Docker daemon.

### Docker Socket Mounting
For tasks like `os_interaction`, the worker requires access to the host's Docker socket to spin up transient containers for each sample. This is typically managed via `extra/docker-compose.yml` or manual volume mounting: `-v /var/run/docker.sock:/var/run/docker.sock`.

### Per-Task Dockerfiles
The framework provides specialized Dockerfiles for different OS environments located in `data/os_interaction/res/dockerfiles/`:
- `default`: Basic Ubuntu with Python3, git, vim, and networking tools. [data/os_interaction/res/dockerfiles/default:1-4]()
- `packages`: Includes `npm` for web-related OS tasks. [data/os_interaction/res/dockerfiles/packages:1-4]()
- `ubuntu`: A minimal Ubuntu base. [data/os_interaction/res/dockerfiles/ubuntu:1-3]()

### Deployment via Docker Compose
The `extra/docker-compose.yml` allows for a multi-container deployment where the Task Controller and various Task Workers run in a shared network.

Sources: [data/os_interaction/res/dockerfiles/default:1-4](), [data/os_interaction/res/dockerfiles/packages:1-4](), [README.md:159-165]()

## Execution Flow: `start_sample`

When the Task Controller assigns a sample to a worker, the following internal flow occurs within the worker process:

1.  **Endpoint Hit**: The controller calls `POST /start_sample` on the worker.
2.  **Session Creation**: The worker creates a `Session` object. This object acts as a proxy, allowing the `Task` code to communicate back to the agent through the worker's infrastructure.
3.  **Task Invocation**: The worker calls `task.start_sample(index, session)`.
4.  **Interaction Loop**: The task logic runs. When it needs an agent action, it calls `session.action()`. This triggers a request back through the worker to the agent.
5.  **Completion**: When the task logic returns, the worker packages the result into a `TaskSampleExecutionResult` and sends it to the controller.

```mermaid
graph LR
    subgraph "Task Worker Process"
        API["/start_sample"] --> SM["Session Manager"]
        SM --> Task["Task.start_sample()"]
        Task --> Action["session.action()"]
        Action --> |"via Worker"| Agent["Agent Server"]
    end
```
Sources: [src/server/task_controller.py:295-356](), [docs/Extension_en.md:17-26]()

## Error and Status Propagation

The worker is responsible for catching exceptions during task execution and mapping them to the `TaskError` enum. If a task fails (e.g., a Docker container fails to start), the worker reports a `TASK_ERROR` status to the controller.

Common Statuses managed by the worker:
- `RUNNING`: Sample is currently executing.
- `COMPLETED`: Sample finished and metrics were calculated.
- `TASK_ERROR`: An internal exception occurred within the task logic.
- `TASK_LIMIT_REACHED`: The task exceeded its maximum allowed steps or time.

Sources: [docs/Extension_en.md:52-61](), [src/server/task_controller.py:627-656]()

---

# Page: Task Assigner

# Task Assigner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/assignments/default.yaml](configs/assignments/default.yaml)
- [configs/assignments/definition.yaml](configs/assignments/definition.yaml)
- [configs/assignments/lite.yaml](configs/assignments/lite.yaml)

</details>



The Task Assigner is the central orchestration component of AgentBench. It is responsible for reading assignment configurations, managing concurrency constraints, and distributing task samples to available workers. It utilizes a bipartite graph matching algorithm to optimize the allocation of tasks to workers while respecting resource limits.

## Core Responsibilities

The Assigner performs the following high-level operations:
1.  **Configuration Parsing**: Loading assignment YAMLs and resolving imports/overwrites.
2.  **Sample Enumeration**: Querying tasks to determine the set of indices to be executed.
3.  **Dynamic Scheduling**: Matching available worker slots to pending task samples.
4.  **Error Handling & Retries**: Managing sample failures and logging errors.
5.  **Result Aggregation**: Writing individual results to `runs.jsonl` and calculating overall metrics.

Sources: [configs/assignments/default.yaml:1-18](), [configs/assignments/lite.yaml:1-22]()

## System Architecture & Data Flow

The Assigner acts as a client to the Task Controller, which manages the pool of Task Workers. The following diagram maps the logical flow to specific code entities.

```mermaid
graph TD
    subgraph "Input & Configuration"
        Config["Assignment Config (YAML)"]
        CL["ConfigLoader"]
    end

    subgraph "Assigner Core (src.assigner)"
        AS["Assigner Class"]
        WG["worker_generator()"]
        MF["MaxFlow Algorithm"]
        FCB["finish_callback()"]
    end

    subgraph "External Services"
        TC["Task Controller (REST API)"]
        TW["Task Workers"]
    end

    Config --> CL
    CL --> AS
    AS --> WG
    WG --> MF
    MF -- "StartSampleRequest" --> TC
    TC --> TW
    TW -- "Execution Result" --> FCB
    FCB -- "Retry / Success" --> WG
```

Sources: [configs/assignments/definition.yaml:1-11](), [configs/assignments/default.yaml:10-15]()

## Assignment Algorithm (Max-Flow Bipartite Matching)

The Assigner does not simply push tasks into a queue. To handle complex concurrency limits (e.g., a specific agent can only handle 5 concurrent requests across all tasks, while a specific task can only handle 2), it models the problem as a **Maximum Flow** problem in a bipartite graph.

### Graph Construction
Each scheduling step, the Assigner builds a graph:
-   **Source Node**: Connected to Agent nodes with capacity equal to the agent's concurrency limit.
-   **Agent Nodes**: Connected to Task nodes if an assignment exists between them.
-   **Task Nodes**: Connected to the **Sink Node** with capacity equal to the task's concurrency limit.

The flow represents the number of active samples that can be dispatched in the current tick.

Sources: [configs/assignments/default.yaml:3-15](), [configs/assignments/lite.yaml:8-20]()

## Implementation Details

### The `worker_generator` Loop
The primary execution loop resides in a generator function. It continuously monitors the state of active samples and available slots.
1.  **Status Check**: It checks the current number of running samples against the `concurrency` defined in the config.
2.  **Assignment Selection**: It picks the next available `(task, agent, index)` triple from the pending list.
3.  **Dispatch**: It sends a request to the Task Controller's `/start_sample` endpoint.

### Error Handling and Auto-Retry
The Assigner implements robust error management:
-   **Retry Logic**: If a sample fails due to transient issues (e.g., `TaskNetworkException`), it is added back to the pending queue until a maximum retry limit is reached.
-   **`finish_callback`**: This function is triggered upon the completion of a sample. It updates the internal state, releases concurrency slots, and triggers the next iteration of the `worker_generator`.

### Output Structure
The Assigner maintains three primary output files in the directory specified by the `output` field (e.g., `outputs/2023-10-27-10-00-00/`):

| File | Content Description |
| :--- | :--- |
| `runs.jsonl` | Line-delimited JSON containing the full `TaskSampleExecutionResult` for every completed sample. |
| `overall.json` | The final aggregated scores calculated via the task's `calculate_overall` method. |
| `error.jsonl` | Detailed stack traces and error metadata for failed samples. |

Sources: [configs/assignments/default.yaml:17-17](), [configs/assignments/lite.yaml:22-22]()

## Configuration Schema

The Assigner behavior is governed by the `assignments` YAML files.

### Concurrency Control
Concurrency can be limited globally per task or per agent to prevent API rate-limiting or worker exhaustion.

```yaml
concurrency:
  task:
    dbbench-std: 5  # Max 5 concurrent samples for this task
  agent:
    gpt-3.5-turbo-0613: 5 # Max 5 concurrent requests for this agent
```
Sources: [configs/assignments/default.yaml:3-9]()

### Assignment Definition
The `assignments` block maps agents to lists of tasks. The Assigner will iterate through every index of every task for every assigned agent.

```yaml
assignments:
  - agent: [gpt-3.5-turbo-0613]
    task: [dbbench-std, os-std]
```
Sources: [configs/assignments/default.yaml:10-15]()

## Execution Flow Diagram

The following diagram illustrates the lifecycle of a task assignment from the Assigner's perspective.

```mermaid
sequenceDiagram
    participant A as Assigner
    participant C as ConfigLoader
    participant TC as Task Controller
    participant TW as Task Worker

    A->>C: load_config(path)
    C-->>A: Assignment Object
    A->>TC: /list_workers
    TC-->>A: Available Worker Specs
    
    loop For each (Agent, Task) in Assignments
        A->>TC: get_indices(task)
        TC-->>A: [index_1, index_2, ...]
    end

    rect delta
    Note right of A: Max-Flow Scheduling Tick
    A->>TC: /start_sample(agent, task, index)
    TC->>TW: Execute Sample
    TW-->>A: finish_callback(Result)
    end

    A->>A: calculate_overall()
    A->>A: Write overall.json
```

Sources: [configs/assignments/definition.yaml:1-11](), [configs/assignments/default.yaml:1-18]()

---

# Page: Extension Guide

# Extension Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/agents/api_agents.yaml](configs/agents/api_agents.yaml)
- [configs/tasks/task_assembly.yaml](configs/tasks/task_assembly.yaml)

</details>



This document provides guidance on how to extend AgentBench with custom tasks and agents. It focuses on the frameworks and interfaces necessary to create new task environments or agent implementations that work within the AgentBench evaluation system.

## Overview of Extension Points

AgentBench is designed with extensibility in mind, providing clear interfaces for both tasks and agents. The primary extension points are:

1.  **Custom Tasks**: Implement new environments for agent evaluation by subclassing the `Task` base class.
2.  **Custom Agents**: Create new agent implementations by extending `AgentClient`.

### System Component Mapping

The following diagram bridges the conceptual extension points to the specific code entities used in the framework.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskDef["Task Definition"]
        AgentDef["Agent Definition"]
        Config["Configuration"]
    end

    subgraph "Code Entity Space"
        TaskClass["src.server.task.Task"]
        AgentClass["src.agent.AgentClient"]
        Factory["src.utils.InstanceFactory"]
        Assembly["configs/tasks/task_assembly.yaml"]
    end

    TaskDef -.-> TaskClass
    AgentDef -.-> AgentClass
    TaskClass --> Factory
    AgentClass --> Factory
    Factory --> Assembly
    Assembly -- "registers" --> TaskClass
```

**Sources:** [src/server/task.py:11-14](), [src/agent.py:11-14](), [configs/tasks/task_assembly.yaml:1-14]()

## Extending with Custom Tasks

To implement a custom task, you must inherit from the `Task` class and implement its abstract lifecycle methods.

### Task Interface

The `Task` interface defines the following core methods:

| Method | Purpose | Return Type |
| :--- | :--- | :--- |
| `get_indices()` | Returns all sample indices to be evaluated. | `List[Any]` |
| `async start_sample(index, session)` | Executes a single sample interaction logic. | `TaskSampleExecutionResult` |
| `calculate_overall(results)` | Aggregates metrics after all samples complete. | `Dict[str, Any]` |
| `release()` | Performs cleanup (e.g., closing Docker containers). | `None` |

**Sources:** [src/server/task.py:11-45]()

### InstanceFactory and Dynamic Loading

AgentBench uses a dynamic module loading mechanism called `InstanceFactory`. When you register a task in a YAML configuration, the framework uses this utility to instantiate your class.

1.  **Implementation**: Create your class in `src/server/tasks/`.
2.  **Registration**: Add your task to `configs/tasks/task_assembly.yaml`.

```yaml
# Example entry in configs/tasks/my_task.yaml
my-task-v1:
  module: "src.server.tasks.my_task.MyTask"
  parameters:
    concurrency: 5
    data_path: "data/my_task/test.jsonl"
```

**Sources:** [configs/tasks/task_assembly.yaml:1-14](), [src/server/task_worker.py:41-55]()

### Sample Execution Flow

The following diagram illustrates the interaction between the `TaskWorker`, your custom `Task` implementation, and the `Session` proxy.

```mermaid
sequenceDiagram
    participant TW as "src.server.task_worker"
    participant CT as "CustomTask (src.server.task.Task)"
    participant S as "src.session.Session"
    participant AC as "src.agent.AgentClient"

    TW->>CT: get_indices()
    CT-->>TW: List of indices
    
    loop For each sample index
        TW->>CT: start_sample(index, session)
        
        loop Task Logic
            CT->>S: action(history_item)
            S->>AC: inference(history)
            AC-->>S: AgentOutput
            S-->>CT: AgentOutput
        end
        
        CT-->>TW: TaskSampleExecutionResult
    end
    
    TW->>CT: calculate_overall(results)
    TW->>CT: release()
```

**Sources:** [src/server/task_worker.py:115-160](), [src/server/task.py:11-45]()

## Extending with Custom Agents

To add a new LLM or specialized agent, you must implement a subclass of `AgentClient`.

### AgentClient Interface

| Method | Role |
| :--- | :--- |
| `inference(history)` | Takes a list of `ChatHistoryItem` and returns an `AgentOutput`. |
| `__init__(**kwargs)` | Receives parameters defined in the agent YAML config. |

**Sources:** [src/agent.py:11-38]()

### Implementation Example

```python
from src.agent import AgentClient, AgentOutput, AgentOutputStatus

class MyCustomAgent(AgentClient):
    def __init__(self, api_key, model_name, **kwargs):
        super().__init__(**kwargs)
        self.api_key = api_key
        self.model_name = model_name

    def inference(self, history) -> AgentOutput:
        # Custom logic to call an API or local model
        try:
            response_text = "..." 
            return AgentOutput(status=AgentOutputStatus.NORMAL, content=response_text)
        except Exception:
            return AgentOutput(status=AgentOutputStatus.ERROR)
```

**Sources:** [src/agent.py:11-38](), [src/typings.py:15-35]()

## Migrating from AgentBench v0.1

The v0.2+ architecture (based on AgentRL) introduced several breaking changes from v0.1 to support distributed execution and async I/O.

1.  **Async Support**: `start_sample` is now an `async` method. You must `await` calls to `session.action()`.
2.  **Data Handling**: In v0.1, tasks often loaded data inside `predict_all`. In v0.2, data should be loaded in `__init__`, and `get_indices()` should return keys for that data.
3.  **Return Types**: Instead of returning raw scores, `start_sample` must return a `TaskSampleExecutionResult` which includes a `SampleStatus`.
4.  **Session Proxy**: Interaction with agents is strictly handled through the `Session` object provided to `start_sample`, rather than direct agent calls.

**Sources:** [src/server/task.py:11-45](), [src/typings.py:58-75]()

## Best Practices

### Error Handling
Always check the `AgentOutput.status` after calling `session.action()`. If the status is `AGENT_CONTEXT_LIMIT`, the task should decide whether to truncate history or terminate the sample with `SampleStatus.AGENT_CONTEXT_LIMIT`.

### Resource Management
If your task requires Docker containers (like `os_interaction` or `dbbench`), ensure that the `release()` method is implemented to stop and remove containers to prevent resource leaks on the `TaskWorker` host.

**Sources:** [src/server/task.py:44-45](), [src/typings.py:23-35]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report---assistance-request.md](.github/ISSUE_TEMPLATE/bug-report---assistance-request.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the error handling mechanisms within the AgentBench framework. It covers the exception hierarchy, how errors are managed across the client-server boundary, and the specific status codes used to categorize failures. AgentBench uses a distributed architecture where tasks, agents, and controllers communicate over HTTP, requiring robust error propagation.

## Exception Hierarchy

AgentBench implements a hierarchical exception system rooted in `AgentBenchException`. This structure allows the framework to distinguish between client-side issues, server-side task failures, and agent-specific constraints like context limits or timeouts.

### Framework Exception Tree

```mermaid
classDiagram
    class Exception {
    }
    class AgentBenchException {
    }
    class ClientException {
    }
    class ServerException {
    }
    class AgentContextLimitException {
    }
    class AgentTimeoutException {
    }
    class TaskNetworkException {
    }
    class AvalonException {
        +reason: str
        +detail: str
    }

    Exception <|-- AgentBenchException
    AgentBenchException <|-- ClientException
    AgentBenchException <|-- ServerException
    AgentBenchException <|-- AgentContextLimitException
    AgentBenchException <|-- AgentTimeoutException
    AgentBenchException <|-- TaskNetworkException
    AgentBenchException <|-- AvalonException
```

| Exception Class | Description |
| :--- | :--- |
| `AgentBenchException` | The base class for all exceptions in the framework. |
| `ClientException` | Raised when the client (e.g., `AgentClient`) encounters an error during request preparation or local processing. |
| `ServerException` | Raised when the task server or controller returns an error response. |
| `AgentContextLimitException`| Specifically used when an LLM agent exceeds its token context window. |
| `AgentTimeoutException` | Triggered when an agent fails to respond within the configured `timeout` period. |
| `TaskNetworkException` | Used for communication failures between the Task Worker and external environments (e.g., Docker containers). |

Sources: [src/server/tasks/avalon/avalon_exception.py:4-20](), [src/agent.py:1-50]() (implied by hierarchy)

## Task Error Enumeration

To provide structured feedback in logs and output files (like `error.jsonl`), AgentBench uses the `TaskError` concept (often represented as strings or enums in results) to categorize why a sample failed.

| Error Value | Meaning |
| :--- | :--- |
| `AGENT_CONTEXT_LIMIT` | The agent's prompt became too long for the model. |
| `AGENT_TIMEOUT` | The agent did not return an answer in time. |
| `TASK_LIMIT_EXCEEDED` | The task reached its maximum turn or step limit. |
| `NETWORK_ERROR` | Connection issues between components (e.g., Task Worker to Controller). |
| `INVALID_RESPONSE` | The agent's output could not be parsed by the task. |

## Error Propagation and Data Flow

Errors typically originate in a `Task` or `AgentClient` and must propagate back to the `Assigner` to be recorded.

### Cross-Process Error Handling

The following diagram maps the code entities involved in the propagation of a `ServerException` from a remote worker back to the local assigner.

```mermaid
sequenceDiagram
    participant Assigner as "src.assigner.Assigner"
    participant Controller as "AgentRL TaskController"
    participant Worker as "src.server.task_worker.TaskWorker"
    participant Task as "src.server.task_utils.Task"

    Assigner->>Controller: POST /start_sample
    Controller->>Worker: Forward StartSampleRequest
    Worker->>Task: start_sample()
    
    Note over Task: Runtime Error or<br/>Invalid Agent Action
    
    Task-->>Worker: Raise AgentBenchException
    Worker-->>Controller: HTTP 500 {error: "..."}
    Controller-->>Assigner: HTTP 500 {detail: "..."}
    
    Note over Assigner: catch ServerException
    Assigner->>Assigner: log_error() to error.jsonl
```

Sources: [src/server/task_worker.py:1-100](), [src/assigner.py:1-150]()

## Implementation Details: Avalon Task

The Avalon task provides a concrete implementation of specialized error handling. It defines exceptions that allow the task to distinguish between a "hard" environment failure and a "soft" agent mistake that might warrant a retry.

```python
class AvalonException(AgentBenchException):
    def __init__(self, reason: str, detail: Union[str, None] = None) -> None:
        super().__init__()
        self.reason = reason
        self.detail = detail

    def __str__(self) -> str:
        if not self.detail:
            return f"AvalonException[{self.reason}]"
        else:
            return f"AvalonException[{self.reason}]: {self.detail}"

class AvalonEnvException(AvalonException):
    """Indicates errors in the game environment/logic."""
    pass

class AvalonAgentActionException(AvalonException):
    """Indicates invalid agent actions that might be retried."""
    pass
```

Sources: [src/server/tasks/avalon/avalon_exception.py:4-28]()

## Error Recovery and Retries

The framework handles different errors with varying levels of persistence:

1.  **Agent Action Retries**: Inside a `Task` implementation, if an agent provides an `INVALID_RESPONSE`, the task can choose to re-prompt the agent (up to a limit) rather than failing the sample immediately.
2.  **Worker Auto-Retry**: The `Assigner` includes logic to detect if a worker has crashed or disconnected. If a `TaskNetworkException` occurs, the `Assigner` can re-queue the task for a different worker.
3.  **Graceful Termination**: When a `CancelRequest` is received by the `TaskController`, it propagates to the `TaskWorker` which calls the task's `release()` method to ensure Docker containers or database connections are closed.

### Recovery Flow

```mermaid
flowchart TD
    Start["Agent Interaction"] --> Request["src.agent.AgentClient.inference()"]
    Request --> Success{"Success?"}
    Success -- "No (Timeout)" --> Timeout["Raise AgentTimeoutException"]
    Success -- "No (Context)" --> Context["Raise AgentContextLimitException"]
    Success -- "Yes" --> Parse{"Parse Output"}
    Parse -- "Invalid" --> Retry{"Retry Count < Max?"}
    Retry -- "Yes" --> Start
    Retry -- "No" --> Fail["Mark Sample as ERROR"]
    Timeout --> Fail
    Context --> Fail
```

Sources: [src/agent.py:10-60](), [src/server/task_utils.py:20-80]()

## Summary of Best Practices

When extending AgentBench, follow these conventions:
*   **Inherit from `AgentBenchException`**: Ensure your custom exceptions are caught by the framework's global handlers.
*   **Distinguish Agent vs. Task Errors**: Use `AgentTimeoutException` for LLM slowness and `ServerException` for logic bugs.
*   **Use the Detail Field**: Always include the raw error message or traceback in the `detail` attribute of the exception to ensure it appears in `error.jsonl`.

Sources: [src/server/tasks/avalon/avalon_exception.py:4-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lite-configs.yml](.github/workflows/lite-configs.yml)
- [README.md](README.md)
- [assets/agentbench.png](assets/agentbench.png)
- [assets/architecture.png](assets/architecture.png)
- [configs/assignments/default.yaml](configs/assignments/default.yaml)
- [configs/start_task.yaml](configs/start_task.yaml)
- [configs/tasks/task_assembly.yaml](configs/tasks/task_assembly.yaml)

</details>



This page provides definitions and technical details for codebase-specific terms, jargon, and architectural components within the AgentBench framework. It is intended for onboarding engineers to bridge the gap between high-level concepts and their concrete implementations.

## 1. System Architecture Terms

The AgentBench framework follows a distributed architecture designed to isolate task environments from the agents performing them.

### Task Controller
The central management node that orchestrates the benchmarking process. It maintains a registry of available **Task Workers**, manages active **Sessions**, and provides a REST API for starting samples and interacting with agents.
*   **Implementation**: Defined in `src.server.controller.Controller`.
*   **Endpoints**: Includes `/list_workers`, `/start_sample`, and `/interact` [README.md:54-54]().

### Task Worker
A specialized server responsible for executing a specific task environment (e.g., OS, DB). It typically runs within a Docker container to provide isolation. Workers register themselves with the **Task Controller** upon startup.
*   **Implementation**: Managed via `src.server.task_worker`.
*   **Deployment**: Defined in `extra/docker-compose.yml` [README.md:49-59]().

### Agent Client
The client-side implementation that wraps a Large Language Model (LLM) or a heuristic-based agent. It translates task prompts into model-specific requests and parses outputs into a standardized format.
*   **Base Class**: `AgentClient` in `src.agent.AgentClient`.
*   **Subclasses**: `HTTPAgent`, `OpenAIChatAgent`, `ClaudeAgent` [README.md:145-148]().

### Session
A stateful proxy object that represents a single interaction stream between an agent and a task sample. It manages the lifecycle of a sample from initialization to completion.
*   **Implementation**: `Session` proxy used within the Task Interface.

### Natural Language Space to Code Entity Space

The following diagram maps high-level benchmarking concepts to the specific classes and files that implement them.

**System Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Benchmark Task"]
        B["LLM Agent"]
        C["Evaluation Run"]
    end

    subgraph "Code Entity Space"
        A1["Task Class"]
        A2["task_assembly.yaml"]
        B1["AgentClient Class"]
        B2["Prompter Class"]
        C1["Assigner Class"]
        C2["runs.jsonl"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
```
**Sources:** [README.md:1-20](), [configs/tasks/task_assembly.yaml:1-14](), [configs/assignments/default.yaml:1-17]().

---

## 2. Configuration Jargon

### Task Assembly
The master configuration file that aggregates all available tasks by importing individual task YAML files.
*   **File**: `configs/tasks/task_assembly.yaml` [configs/tasks/task_assembly.yaml:1-14]().

### Assignment
A configuration block that defines which **Agent** should be evaluated on which **Task**, along with concurrency limits.
*   **File**: `configs/assignments/default.yaml` [configs/assignments/default.yaml:10-15]().

### Prompter
A strategy-based component used by `HTTPAgent` to format the conversation history and task instructions into a prompt string suitable for specific models.
*   **Implementation**: Found within `src.agent.prompter`.

---

## 3. Execution & Data Flow

### Interaction Flow
The sequence of requests and responses that occur when an agent takes an action within a task environment.

**Interaction Sequence Diagram**
```mermaid
sequenceDiagram
    participant C as "Assigner"
    participant TC as "TaskController"
    participant TW as "TaskWorker"
    participant A as "AgentClient"

    C->>TC: "POST /start_sample"
    TC->>TW: "Initialize Environment"
    TW-->>TC: "Observation (Text)"
    TC-->>C: "Session ID"
    
    loop until "SampleStatus.is_terminal()"
        C->>A: "inference(history)"
        A-->>C: "AgentOutput (Action)"
        C->>TC: "POST /interact (Action)"
        TC->>TW: "Execute Action"
        TW-->>TC: "New Observation"
        TC-->>C: "Observation"
    end
```
**Sources:** [README.md:145-150](), [configs/assignments/default.yaml:3-9](), [configs/start_task.yaml:1-7]().

---

## 4. Task-Specific Abbreviations

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **AF** | ALFWorld | Householding tasks in a simulated environment [README.md:21-21](). |
| **DB** | DBBench | Database interaction and SQL generation tasks [README.md:22-22](). |
| **KG** | KnowledgeGraph | Question answering using Freebase and SPARQL [README.md:23-23](). |
| **OS** | OS Interaction | Linux terminal interaction and system administration [README.md:24-24](). |
| **WS** | WebShop | Online shopping and navigation tasks [README.md:25-25](). |
| **DCG** | Digital Card Game | Strategic card game play (Aquawar) [README.md:106-106](). |
| **LTP** | Lateral Thinking Puzzle | Deductive reasoning puzzles [README.md:107-107](). |
| **WB** | Web Browsing | Mind2Web-based web navigation [README.md:113-113](). |

---

## 5. Implementation Details

### InstanceFactory
A utility class used throughout the framework to dynamically instantiate classes (Agents or Tasks) based on the `module` and `parameters` fields in YAML configurations.

### SampleStatus
An enumeration that tracks the state of a task sample.
*   **Values**: `RUNNING`, `SUCCESS`, `FAIL`, `ERROR`.

### AgentRL Integration
AgentBench FC is built on top of the **AgentRL** framework, which provides the underlying communication layer for multi-turn interactions and function-calling styles [README.md:13-15]().

**Sources:** [README.md:13-26](), [configs/tasks/task_assembly.yaml:5-14]().