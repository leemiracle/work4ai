<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentBench · page 8 Error Handling · fetched 2026-11-19 -->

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

