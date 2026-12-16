<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langgraph · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/langgraph_cli/__init__.py](libs/cli/langgraph_cli/__init__.py)
- [libs/cli/langgraph_cli/cli.py](libs/cli/langgraph_cli/cli.py)
- [libs/cli/langgraph_cli/config.py](libs/cli/langgraph_cli/config.py)
- [libs/cli/pyproject.toml](libs/cli/pyproject.toml)
- [libs/cli/tests/unit_tests/cli/test_cli.py](libs/cli/tests/unit_tests/cli/test_cli.py)
- [libs/cli/tests/unit_tests/test_config.py](libs/cli/tests/unit_tests/test_config.py)
- [libs/cli/uv.lock](libs/cli/uv.lock)
- [libs/langgraph/langgraph/func/__init__.py](libs/langgraph/langgraph/func/__init__.py)
- [libs/langgraph/langgraph/graph/state.py](libs/langgraph/langgraph/graph/state.py)
- [libs/langgraph/langgraph/pregel/__init__.py](libs/langgraph/langgraph/pregel/__init__.py)
- [libs/langgraph/langgraph/pregel/_checkpoint.py](libs/langgraph/langgraph/pregel/_checkpoint.py)
- [libs/langgraph/langgraph/pregel/_loop.py](libs/langgraph/langgraph/pregel/_loop.py)
- [libs/langgraph/langgraph/pregel/_task_status.py](libs/langgraph/langgraph/pregel/_task_status.py)
- [libs/langgraph/langgraph/pregel/main.py](libs/langgraph/langgraph/pregel/main.py)
- [libs/langgraph/langgraph/types.py](libs/langgraph/langgraph/types.py)
- [libs/langgraph/tests/__snapshots__/test_pregel.ambr](libs/langgraph/tests/__snapshots__/test_pregel.ambr)
- [libs/langgraph/tests/__snapshots__/test_pregel_async.ambr](libs/langgraph/tests/__snapshots__/test_pregel_async.ambr)
- [libs/langgraph/tests/memory_assert.py](libs/langgraph/tests/memory_assert.py)
- [libs/langgraph/tests/test_delta_channel_exit_mode.py](libs/langgraph/tests/test_delta_channel_exit_mode.py)
- [libs/langgraph/tests/test_delta_channel_fork.py](libs/langgraph/tests/test_delta_channel_fork.py)
- [libs/langgraph/tests/test_delta_channel_supersteps_bound.py](libs/langgraph/tests/test_delta_channel_supersteps_bound.py)
- [libs/langgraph/tests/test_delta_channel_to_plain.py](libs/langgraph/tests/test_delta_channel_to_plain.py)
- [libs/langgraph/tests/test_delta_channel_update_state.py](libs/langgraph/tests/test_delta_channel_update_state.py)
- [libs/langgraph/tests/test_interrupt_state.py](libs/langgraph/tests/test_interrupt_state.py)
- [libs/langgraph/tests/test_pregel.py](libs/langgraph/tests/test_pregel.py)
- [libs/langgraph/tests/test_pregel_async.py](libs/langgraph/tests/test_pregel_async.py)
- [libs/langgraph/tests/test_state.py](libs/langgraph/tests/test_state.py)
- [libs/sdk-py/langgraph_sdk/__init__.py](libs/sdk-py/langgraph_sdk/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/__init__.py](libs/sdk-py/langgraph_sdk/auth/__init__.py)
- [libs/sdk-py/langgraph_sdk/auth/exceptions.py](libs/sdk-py/langgraph_sdk/auth/exceptions.py)
- [libs/sdk-py/langgraph_sdk/auth/types.py](libs/sdk-py/langgraph_sdk/auth/types.py)
- [libs/sdk-py/langgraph_sdk/client.py](libs/sdk-py/langgraph_sdk/client.py)
- [libs/sdk-py/langgraph_sdk/schema.py](libs/sdk-py/langgraph_sdk/schema.py)
- [libs/sdk-py/pyproject.toml](libs/sdk-py/pyproject.toml)
- [libs/sdk-py/tests/test_auth.py](libs/sdk-py/tests/test_auth.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the LangGraph repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the framework.

## Core Concepts

### Pregel
The underlying execution engine for LangGraph. It is based on the Pregel graph processing model, where nodes execute in "supersteps." In each step, nodes that have received updates (triggers) execute in parallel and write updates to shared state (channels), which then trigger subsequent nodes.

*   **Implementation**: The main loop is managed by `SyncPregelLoop` and `AsyncPregelLoop` in `[libs/langgraph/tests/test_pregel.py:73-73]()`.
*   **Task Orchestration**: `PregelRunner` handles the actual execution of node logic `[libs/langgraph/tests/test_pregel.py:74-74]()`.
*   **Entry Point**: The `Pregel` class is the compiled executable form of a graph `[libs/langgraph/langgraph/pregel/__init__.py:1-1]`.

Sources: `[libs/langgraph/tests/test_pregel.py:73-74]`, `[libs/langgraph/langgraph/pregel/__init__.py:1-1]`

### Channel
A state container within a graph. Channels are not just variables; they have specific behaviors for how they handle updates (e.g., overwriting, appending, or aggregating).

| Channel Type | Code Entity | Description |
| :--- | :--- | :--- |
| **LastValue** | `LastValue` `[libs/langgraph/tests/test_pregel.py:61-61]()` | Stores only the most recent value written to it. |
| **Topic** | `Topic` `[libs/langgraph/tests/test_pregel.py:62-62]()` | A queue-like channel that accumulates values until they are consumed. |
| **BinaryOperatorAggregate** | `BinaryOperatorAggregate` `[libs/langgraph/tests/test_pregel.py:58-58]()` | Applies a reducer function (e.g., `operator.add`) to aggregate new values with existing ones. |
| **EphemeralValue** | `EphemeralValue` `[libs/langgraph/tests/test_pregel.py:60-60]()` | Values that exist only for the duration of a single step. |
| **UntrackedValue** | `UntrackedValue` `[libs/langgraph/tests/test_pregel.py:63-63]()` | Values that are not tracked in checkpoints. |
| **DeltaChannel** | `DeltaChannel` `[libs/langgraph/tests/test_pregel.py:59-59]()` | Specialized channel for accumulating incremental updates. |

Sources: `[libs/langgraph/tests/test_pregel.py:58-63]()`

### Checkpoint
A persisted snapshot of the graph's state at a specific point in time (a "thread"). Checkpoints allow for "Time Travel," error recovery, and human-in-the-loop interactions.

*   **Data Model**: Defined by the `Checkpoint` TypedDict `[libs/langgraph/tests/test_pregel.py:44-44]()`.
*   **Interface**: All savers must implement `BaseCheckpointSaver` `[libs/langgraph/tests/test_pregel.py:42-43]()`.
*   **Validation**: The system ensures valid checkpointer types using `ensure_valid_checkpointer` `[libs/langgraph/langgraph/types.py:119-129]()`.

Sources: `[libs/langgraph/tests/test_pregel.py:42-44]`, `[libs/langgraph/langgraph/types.py:119-129]()`

### Thread
A unique identifier for a specific instance of a graph execution. All checkpoints within the same `thread_id` share a history.

Sources: `[libs/langgraph/langgraph/pregel/main.py:82-82]()`

### Reducer
A function used by a `BinaryOperatorAggregate` channel to combine a new update with the current state.
*   **Signature**: `(current_state, update) -> new_state`.
*   **Usage**: Defined via `Annotated[Type, reducer_function]` in a `TypedDict` state schema `[libs/langgraph/langgraph/graph/state.py:136-138]()`.

Sources: `[libs/langgraph/langgraph/graph/state.py:136-138]()`

---

## Control Flow Primitives

### Command
A control object returned by a node to dynamically influence graph execution. It can update state, route to a specific node, or trigger an interrupt.

*   **Definition**: `Command` class/dataclass `[libs/langgraph/langgraph/types.py:91-91]()`.
*   **Usage**: Used to specify `goto` targets and `update` state keys `[libs/langgraph/tests/test_pregel.py:184-187]()`.

Sources: `[libs/langgraph/langgraph/types.py:91-91]`, `[libs/langgraph/tests/test_pregel.py:184-187]()`

### Send
A primitive used for dynamic fan-out (map-reduce patterns). It allows a node to schedule multiple instances of another node with different inputs.

*   **Definition**: `Send` class `[libs/langgraph/langgraph/types.py:90-90]()`.
*   **Implementation**: Handled by the graph builder during compilation to manage branching `[libs/langgraph/langgraph/graph/state.py:86-86]()`.

Sources: `[libs/langgraph/langgraph/types.py:90-90]`, `[libs/langgraph/langgraph/graph/state.py:86-86]()`

### Interrupt
A mechanism to pause graph execution and wait for external input.

*   **Function**: `interrupt()` used within a node to halt and return a value to the caller `[libs/langgraph/langgraph/types.py:93-93]()`.
*   **Types**: Represented by the `Interrupt` dataclass `[libs/langgraph/langgraph/types.py:85-85]()`.

Sources: `[libs/langgraph/langgraph/types.py:85-93]()`

---

## Code Mapping Diagrams

### Execution Flow: From User Call to Pregel Loop
This diagram maps high-level API calls to the internal classes handling the Pregel execution loop, specifically showing the association between user-facing `StateGraph` and internal `Pregel` entities.

```mermaid
graph TD
    User["UserCode"] -- "graph.compile()" --> Compiled["CompiledStateGraph"]
    Compiled -- "inherits from" --> Pregel["Pregel libs/langgraph/langgraph/pregel/main.py"]
    
    subgraph "PregelEngine"
        Pregel -- "instantiates" --> Loop["SyncPregelLoop / AsyncPregelLoop libs/langgraph/langgraph/pregel/_loop.py"]
        Loop -- "manages steps via" --> Runner["PregelRunner libs/langgraph/langgraph/pregel/_runner.py"]
        Runner -- "executes tasks" --> ExecTask["PregelExecutableTask libs/langgraph/langgraph/types.py"]
    end
    
    subgraph "StatePersistence"
        Loop -- "reads/writes" --> Saver["BaseCheckpointSaver libs/langgraph/checkpoint/base.py"]
        ExecTask -- "updates" --> Channels["BaseChannel libs/langgraph/channels/base.py"]
    end

    style User stroke-dasharray: 5 5
```
Sources: `[libs/langgraph/langgraph/pregel/main.py:1-207]`, `[libs/langgraph/langgraph/graph/state.py:131-210]`

### Remote Execution: SDK to API Server
This diagram shows how the `LangGraphClient` interacts with remote resources and how the CLI facilitates local development of these services.

```mermaid
graph LR
    subgraph "ClientSDK libs/sdk-py/langgraph_sdk/"
        Client["LangGraphClient client.py"]
        Client --> Runs["RunsClient _async/runs.py"]
        Client --> Threads["ThreadsClient _async/threads.py"]
        Client --> Assistants["AssistantsClient _async/assistants.py"]
    end

    subgraph "RemoteInfrastructure"
        Runs -- "HTTPRequest" --> API["LangGraph Server API"]
        API -- "runs" --> Graph["Pregel Graph Instance"]
        Graph -- "persists to" --> DB["Postgres / SQLite Saver"]
    end

    subgraph "CLITool libs/cli/langgraph_cli/"
        CLI["langgraph cli.py"] -- "up / dev" --> API
        CLI -- "configures via" --> LGJson["langgraph.json config.py"]
    end
```
Sources: `[libs/sdk-py/langgraph_sdk/client.py:16-55]`, `[libs/cli/langgraph_cli/cli.py:1-205]`, `[libs/cli/langgraph_cli/config.py:1-201]`

---

## Technical Abbreviations & Jargon

| Term | Full Name | Context |
| :--- | :--- | :--- |
| **Durability** | Execution Durability | Controls when changes are persisted (`sync`, `async`, `exit`) `[libs/langgraph/langgraph/types.py:99-105]()`. |
| **StreamMode** | Streaming Mode | Determines output format (`values`, `updates`, `messages`, etc.) `[libs/langgraph/langgraph/types.py:132-146]()`. |
| **HIL** | Human-in-the-Loop | Patterns involving `interrupt` and state snapshots for manual approval `[libs/langgraph/langgraph/types.py:85-93]()`. |
| **Managed Value** | Managed Value | Values provided by the framework like `BaseStore` or `BaseCache` `[libs/langgraph/langgraph/graph/state.py:69-72]()`. |
| **Checkpointer** | Checkpoint Saver | Interface for persisting graph state across steps `[libs/langgraph/langgraph/types.py:110-116]()`. |

Sources: `[libs/langgraph/langgraph/types.py:85-146]`, `[libs/langgraph/langgraph/graph/state.py:69-72]`

## Deployment & CLI Jargon

*   **langgraph.json**: The primary configuration file for the LangGraph CLI, defining dependencies, graphs, and environment variables `[libs/cli/langgraph_cli/cli.py:41-101]()`.
*   **Functional API**: The `@task` and `@entrypoint` decorators used to define workflows without a class-based graph builder `[libs/langgraph/tests/test_pregel.py:66-66]()`.
*   **RemoteGraph**: A proxy class that allows interacting with a graph hosted on a remote LangGraph server as if it were a local graph `[libs/langgraph/langgraph/types.py:50-51]()`.

Sources: `[libs/cli/langgraph_cli/cli.py:41-101]`, `[libs/langgraph/tests/test_pregel.py:66-66]`, `[libs/langgraph/langgraph/types.py:50-51]`