<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 9 Glossary · fetched 2026-11-19 -->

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