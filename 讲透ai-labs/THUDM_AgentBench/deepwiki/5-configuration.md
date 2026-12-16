<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 5 Configuration · fetched 2026-11-19 -->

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

