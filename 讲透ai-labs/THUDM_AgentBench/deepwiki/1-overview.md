<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 1 Overview · fetched 2026-11-19 -->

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

