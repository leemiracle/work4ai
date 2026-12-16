<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 7 Extension Guide · fetched 2026-11-19 -->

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

