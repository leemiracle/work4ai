<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 3 Tasks · fetched 2026-11-19 -->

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

