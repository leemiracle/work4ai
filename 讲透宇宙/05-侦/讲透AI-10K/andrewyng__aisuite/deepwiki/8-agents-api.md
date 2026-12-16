<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 8 Agents API · fetched 2026-11-19 -->

# Agents API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/__init__.py](aisuite/__init__.py)
- [aisuite/agents/artifact_store.py](aisuite/agents/artifact_store.py)
- [aisuite/agents/artifacts.py](aisuite/agents/artifacts.py)
- [aisuite/agents/context.py](aisuite/agents/context.py)
- [aisuite/agents/policies.py](aisuite/agents/policies.py)
- [aisuite/agents/postgres_state_store.py](aisuite/agents/postgres_state_store.py)
- [aisuite/agents/runner.py](aisuite/agents/runner.py)
- [aisuite/agents/state_store.py](aisuite/agents/state_store.py)
- [aisuite/agents/tools.py](aisuite/agents/tools.py)
- [aisuite/agents/types.py](aisuite/agents/types.py)
- [examples/agents/simple_agent.py](examples/agents/simple_agent.py)
- [tests/agents/test_agent_integration_flows.py](tests/agents/test_agent_integration_flows.py)
- [tests/agents/test_trace_output.py](tests/agents/test_trace_output.py)

</details>



The `aisuite` Agents API provides a high-level framework for building autonomous, multi-turn AI agents. It extends the core chat completion capabilities with structured state management, tool execution policies, and comprehensive tracing.

The system is built around a declarative `Agent` definition and a `Runner` that manages the execution loop, including automatic tool calling and message history persistence.

### Agent Architecture Overview

The following diagram illustrates the relationship between the high-level Agent concepts and their implementation in the codebase.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent / Prompt"]
        AgentConcept["Autonomous Agent"]
        ExecutionLoop["Multi-turn Loop"]
        Persistence["Memory / Threads"]
    end

    subgraph "Code Entity Space"
        Runner["Runner.run_sync()"]
        AgentClass["Agent (dataclass)"]
        RunState["RunState"]
        StateStore["StateStore (Protocol)"]
    end

    UserIntent --> Runner
    AgentConcept --> AgentClass
    ExecutionLoop --> Runner
    Persistence --> StateStore
    
    Runner -.->|manages| RunState
    AgentClass -.->|defines| Runner
    RunState -.->|persisted via| StateStore
```
Sources: [aisuite/agents/types.py:34-45](), [aisuite/agents/runner.py:33-92](), [aisuite/agents/state_store.py:53-66]()

---

## Agent and Runner

The core of the Agents API is the separation between the agent's definition and its execution.

*   **`Agent`**: A declarative dataclass that defines the agent's identity, the underlying model (e.g., `openai:gpt-4o`), system instructions, and available tools. [aisuite/agents/types.py:34-45]()
*   **`Runner`**: The execution engine. The `Runner.run_sync()` method orchestrates the interaction between the LLM and the tools. It handles the message loop until the agent completes its task or reaches the `max_turns` limit. [aisuite/agents/runner.py:74-130]()
*   **`RunResult`**: The object returned after execution, containing the `final_output`, the full message history, and a list of `RunStep` objects for observability. [aisuite/agents/types.py:198-215]()

For details, see [Agent and Runner](#8.1).

---

## Tool Policies and State Stores

To build production-ready agents, `aisuite` provides mechanisms for safety and persistence.

### Tool Policies
Tool policies allow developers to intercept tool calls before they are executed. This is critical for security and human-in-the-loop workflows.
*   **`AllowAllToolPolicy`**: Default policy allowing all tools. [aisuite/agents/policies.py:17-19]()
*   **`DenyAllToolPolicy`**: Blocks all tool execution. [aisuite/agents/policies.py:22-27]()
*   **`RequireApprovalPolicy`**: Triggers a callback (e.g., for UI approval) before execution. [aisuite/agents/policies.py:43-61]()

### State and Artifact Stores
Agents often need to maintain state across different sessions or handle large data payloads (artifacts) that shouldn't clutter the LLM's context window.
*   **`StateStore`**: Interfaces like `InMemoryStateStore`, `FileStateStore`, and `PostgresStateStore` allow persisting `RunState` (message threads) across restarts. [aisuite/agents/state_store.py:53-123]()
*   **`ArtifactStore`**: Manages large strings or binary data. The `ArtifactStore` (e.g., `FileArtifactStore`) "dehydrates" large messages into references, saving tokens and context space. [aisuite/agents/artifact_store.py:54-147]()

For details, see [Tool Policies and State Stores](#8.2).

---

## Toolkits

The `aisuite.toolkits` module provides pre-built collections of tools that agents can use to interact with the environment. These include:
*   **`files()`**: Tools for reading, writing, and searching the local filesystem.
*   **`git()`**: Tools for repository management and version control.
*   **`shell()`**: Capability to execute shell commands (usually combined with strict `ToolPolicy` for safety).

For details, see [Toolkits](#8.3).

---

## Tracing and Observability

Every agent run is automatically instrumented. The tracing system captures every model interaction, tool call, and state change.

**Tracing Data Flow**
```mermaid
graph LR
    subgraph "Execution"
        Runner["Runner"]
        Tools["Tools"]
    end

    subgraph "Observability System"
        Sink["TraceSink"]
        Store["TraceStore"]
        Viewer["Viewer UI"]
    end

    Runner -->|Emit TraceEvent| Sink
    Tools -->|Emit TraceEvent| Sink
    Sink -->|Persist| Store
    Store -->|Query| Viewer
```
Sources: [aisuite/agents/runner.py:163-179](), [aisuite/agents/types.py:48-68]()

*   **`TraceSink`**: Forwards events to different destinations (Memory, Local File, or HTTP). [aisuite/agents/runner.py:8-11]()
*   **`RunStep`**: Granular records of what happened during a run, including timing and data payloads. [aisuite/agents/types.py:48-68]()
*   **Viewer**: A built-in UI for inspecting agent traces, useful for debugging complex multi-turn logic.

For details, see [Tracing and Observability](#8.4).

---

## Summary Table of Key Classes

| Class | Purpose | File Reference |
| :--- | :--- | :--- |
| `Agent` | Defines model, instructions, and tools. | [aisuite/agents/types.py:35]() |
| `Runner` | Orchestrates the agent execution loop. | [aisuite/agents/runner.py:33]() |
| `RunState` | Holds the current status and message history. | [aisuite/agents/types.py:147]() |
| `ToolPolicy` | Protocol for authorizing tool calls. | [aisuite/agents/types.py:142]() |
| `StateStore` | Protocol for persisting thread history. | [aisuite/agents/state_store.py:53]() |
| `ArtifactStore` | Manages large data out-of-band from LLM context. | [aisuite/agents/artifact_store.py:54]() |

Sources: [aisuite/agents/types.py](), [aisuite/agents/runner.py](), [aisuite/agents/state_store.py](), [aisuite/agents/artifact_store.py]()

---

