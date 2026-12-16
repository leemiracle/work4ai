<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Agent Abstraction · fetched 2026-11-13 -->

# Agent Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/004-python-function-calling-loop.md](docs/specs/004-python-function-calling-loop.md)
- [dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs](dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs)
- [dotnet/src/Microsoft.Agents.AI.Abstractions/DelegatingAIAgent.cs](dotnet/src/Microsoft.Agents.AI.Abstractions/DelegatingAIAgent.cs)
- [dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/AIAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/AIAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/DelegatingAIAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/DelegatingAIAgentTests.cs)
- [python/packages/anthropic/README.md](python/packages/anthropic/README.md)
- [python/packages/anthropic/agent_framework_anthropic/__init__.py](python/packages/anthropic/agent_framework_anthropic/__init__.py)
- [python/packages/anthropic/agent_framework_anthropic/_chat_client.py](python/packages/anthropic/agent_framework_anthropic/_chat_client.py)
- [python/packages/anthropic/tests/test_anthropic_client.py](python/packages/anthropic/tests/test_anthropic_client.py)
- [python/packages/core/agent_framework/_agents.py](python/packages/core/agent_framework/_agents.py)
- [python/packages/core/agent_framework/_clients.py](python/packages/core/agent_framework/_clients.py)
- [python/packages/core/agent_framework/_compaction.py](python/packages/core/agent_framework/_compaction.py)
- [python/packages/core/agent_framework/_serialization.py](python/packages/core/agent_framework/_serialization.py)
- [python/packages/core/agent_framework/_tools.py](python/packages/core/agent_framework/_tools.py)
- [python/packages/core/agent_framework/_types.py](python/packages/core/agent_framework/_types.py)
- [python/packages/core/agent_framework/observability.py](python/packages/core/agent_framework/observability.py)
- [python/packages/core/tests/core/test_agents.py](python/packages/core/tests/core/test_agents.py)
- [python/packages/core/tests/core/test_clients.py](python/packages/core/tests/core/test_clients.py)
- [python/packages/core/tests/core/test_compaction.py](python/packages/core/tests/core/test_compaction.py)
- [python/packages/core/tests/core/test_function_invocation_logic.py](python/packages/core/tests/core/test_function_invocation_logic.py)
- [python/packages/core/tests/core/test_observability.py](python/packages/core/tests/core/test_observability.py)
- [python/packages/core/tests/core/test_serializable_mixin.py](python/packages/core/tests/core/test_serializable_mixin.py)
- [python/packages/core/tests/core/test_tools.py](python/packages/core/tests/core/test_tools.py)
- [python/packages/core/tests/core/test_types.py](python/packages/core/tests/core/test_types.py)
- [python/samples/02-agents/compaction/README.md](python/samples/02-agents/compaction/README.md)

</details>



## Purpose and Scope

This page documents the core agent abstraction foundational to the Microsoft Agent Framework. It details the base classes and protocols representing AI agents, the run lifecycle coordinating message processing and function invocation, session and state management patterns, and the agent-as-interface pattern enabling modular agent compositions.

The information covers both the .NET and Python implementations, showing parallels in design while respecting language idioms. The goal is to provide implementers and users the deep technical understanding needed to extend, compose, and operate agents consistently.

Sources: `[dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs:15-150]()`, `[python/packages/core/agent_framework/_agents.py:213-255]()`

---

## Agent Protocol and Interface Contract

### Python: `SupportsAgentRun` Protocol

In Python, the agent abstraction is defined by the structural protocol `SupportsAgentRun`. This protocol defines the minimal required interface for an agent: an ID, optional name and description, and essential methods for running the agent and creating sessions.

- `run`: The core asynchronous method to generate agent output from messages or content (`[python/packages/core/agent_framework/_agents.py:213-255]()`).
- `create_session`: Factory method to create a new conversation session, which scopes state and context (`[python/packages/core/agent_framework/_agents.py:213-255]()`).

This protocol-based pattern enables flexibility: agents need not derive from a particular base, allowing duck typing and composition.

Sources: `[python/packages/core/agent_framework/_agents.py:213-255]()`

---

### .NET: `AIAgent` Abstract Class

In .NET, the core agent abstraction is the abstract class `AIAgent`. It exposes asynchronous methods `RunAsync` and `RunStreamingAsync` for obtaining agent responses non-streaming and streaming respectively. Subclasses implement the protected core methods for actual logic.

Title: .NET AIAgent Class Hierarchy
```mermaid
classDiagram
    class AIAgent {
        <<abstract>>
        +string Id
        +string? Name
        +string? Description
        +Task<AgentResponse> RunAsync(IEnumerable<Message> messages, AgentSession session, ChatOptions options)
        +IAsyncEnumerable<AgentResponseUpdate> RunStreamingAsync(IEnumerable<Message> messages, AgentSession session, ChatOptions options)
    }

    class ChatClientAgent {
        -IChatClient _chatClient
        +Task<AgentResponse> RunCoreAsync(IEnumerable<Message> messages, AgentSession session, ChatOptions options)
        +IAsyncEnumerable<AgentResponseUpdate> RunCoreStreamingAsync(IEnumerable<Message> messages, AgentSession session, ChatOptions options)
    }

    AIAgent <|-- ChatClientAgent
```
Sources: `[dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs:15-150]()`, `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-40]()`

- `RunAsync` and `RunStreamingAsync`: public entry points wrapping the core run logic (`[dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs:15-150]()`).
- `RunCoreAsync` and `RunCoreStreamingAsync`: protected abstract methods subclasses override (`[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-40]()`).
- `ChatClientAgent`: concrete agent using an `IChatClient` for chat functionality delegation (`[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-40]()`).

Sources: `[dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs:15-150]()`, `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-40]()`

---

## Agent Class Hierarchy and Composition (Python)

The Python agent implementation is designed as a layered class hierarchy to provide extensibility, middleware integration, telemetry, and function invocation support.

| Class        | Purpose                            | Key Features                                                                                                    | Location                                      |
|--------------|----------------------------------|----------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| `BaseAgent`  | Core agent logic                  | Implements serialization, manages context providers, and exposes `as_tool()` to wrap the agent as a function tool. | `[python/packages/core/agent_framework/_agents.py:328-353]()` |
| `RawAgent`   | Chat client delegating agent      | Wraps a chat client instance, manages tool normalization and options merging, orchestrates run lifecycle.         | `[python/packages/core/agent_framework/_agents.py:567-603]()` |
| `Agent`      | Fully-layered agent               | A type alias combining `RawAgent` with telemetry, function invocation, and chat middleware layers.                | `[python/packages/core/agent_framework/_agents.py:1143-1173]()` |

Sources: `[python/packages/core/agent_framework/_agents.py:117-155]()`, `[python/packages/core/agent_framework/_agents.py:328-353]()`, `[python/packages/core/agent_framework/_agents.py:567-603]()`, `[python/packages/core/agent_framework/_agents.py:1143-1173]()`

---

## Agent Run Lifecycle

The run lifecycle orchestrates multiple components and hooks to process input messages and produce AI-driven responses. Notable steps in the lifecycle include option merging, context enrichment via providers, running chat clients, handling function/tool invocation, and applying post-processing.

Title: Agent Run Flow Sequence bridging Natural Language Space to Code Entity Space
```mermaid
sequenceDiagram
    participant User as "HumanUser (Natural Language Space)"
    participant Agent as "RawAgent / ChatClientAgent (agent_framework._agents)"
    participant ContextProviders as "AIContextProvider (BaseContextProvider)"
    participant ChatClient as "BaseChatClient / IChatClient (_clients)"
    participant Middleware as "FunctionInvocationLayer (_tools.py)"

    User->>Agent: "run(messages, session, options)"
    Note right of Agent: "Merge options and prepare run context"
    Agent->>ContextProviders: "before_run(agent, session, context)"
    ContextProviders-->>Agent: "enriched context/state"
    Agent->>ChatClient: "get_response(messages, options)"
    ChatClient->>Middleware: "FunctionInvocationLayer.get_response()"
    Middleware-->Middleware: "_execute_function_calls() & tool loops"
    Middleware-->>ChatClient: "completed ChatResponse or stream"
    ChatClient-->>Agent: "ChatResponse or ResponseStream"
    Agent->>ContextProviders: "after_run(agent, session, context)"
    Agent-->>User: "AgentResponse or ResponseStream"
```
Sources: `[python/packages/core/agent_framework/_agents.py:899-1057]()`, `[python/packages/core/agent_framework/observability.py:93-112]()`, `[python/packages/core/agent_framework/_tools.py:206-210]()`, `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:181-220]()`

- The lifecycle begins with input messages plus optional session and run options (`[python/packages/core/agent_framework/_agents.py:899-1057]()`).
- Options are merged carefully including tools and metadata (`[python/packages/core/agent_framework/_agents.py:899-1057]()`).
- Context providers augment the session and context before invoking the chat client (`[python/packages/core/agent_framework/_agents.py:899-1057]()`).
- The chat client issues requests to models or remote services, routed through function invocation middleware (`[python/packages/core/agent_framework/_tools.py:206-210]()`).
- Middleware intercepts function calls embedded in chat messages, executes them, and injects results (`[python/packages/core/agent_framework/_tools.py:206-210]()`).
- The response or streamed updates are returned to the caller (`[python/packages/core/agent_framework/_types.py:64-65]()`).

Sources: `[python/packages/core/agent_framework/_agents.py:899-1057]()`, `[python/packages/core/agent_framework/observability.py:93-112]()`, `[python/packages/core/agent_framework/_tools.py:206-210]()`, `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:181-220]()`

---

## Session and State Management

Agents maintain conversation and context state via `AgentSession` objects, which orchestrate state dictionaries, chat history, and other providers to persist and isolate conversational data across interactions.

Title: Session State Architecture
```mermaid
graph TD
    subgraph CodeEntitySpace
        AS["AgentSession (_sessions.py)"]
        SB["MutableMapping state"]
        CP["ContextProvider state integration"]
        HP["HistoryProvider manages history"]
        SSID["ServiceSessionId identifiers"]
    end

    AS --> SB
    SB --> CP
    SB --> HP
    AS --> SSID
```
Sources: `[python/packages/core/agent_framework/_sessions.py:226-304]()`, `[python/packages/core/agent_framework/_agents.py:367-443]()`

- **AgentSession** encapsulates:
  - A stable `session_id` string for conversation continuity (`[python/packages/core/agent_framework/_sessions.py:226-304]()`).
  - A mutable state dictionary used by context providers for memory, tool approvals, etc (`[python/packages/core/agent_framework/_sessions.py:226-304]()`).
  - History management through `HistoryProvider` abstractions for in-memory or external persistence (`[python/packages/core/agent_framework/_sessions.py:226-304]()`).
  - Optional service session IDs for linking to external systems (`[python/packages/core/agent_framework/_sessions.py:40-50]()`).

Sources: `[python/packages/core/agent_framework/_sessions.py:226-304]()`, `[python/packages/core/agent_framework/_agents.py:367-443]()`

---

## Agent-as-Interface Pattern

A key architectural pattern in the framework is expressing agents as callable tools, enabling:
- Hierarchical agent compositions.
- Modular and reusable AI capabilities.
- Orchestration of multi-agent workflows where agents invoke other agents as tools.

Title: Natural Language to Code Entity Mapping for Agent-as-Interface
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        User["HumanUser"]
        Coordinator["CoordinatorAgent"]
        Worker["WorkerAgent"]
    end

    subgraph CodeEntitySpace
        AgentRun["RawAgent.run()"]
        FunctionToolObj["FunctionTool"]
        AgentAsTool["BaseAgent.as_tool()"]
    end

    User -->|Interacts| Coordinator
    Coordinator -->|Invokes| FunctionToolObj
    FunctionToolObj -->|Calls| AgentRun
    Worker -.->|ProvidedTo| AgentAsTool
    AgentAsTool --> FunctionToolObj
```
Sources: `[python/packages/core/agent_framework/_agents.py:158-192]()`, `[python/packages/core/agent_framework/_agents.py:470-562]()`, `[python/packages/core/agent_framework/_tools.py:206-210]()`

- The agent name is sanitized by replacing invalid characters with underscores (`[python/packages/core/agent_framework/_agents.py:62]()`).
- The `run()` method of the agent is wrapped into a `FunctionTool` instance (`[python/packages/core/agent_framework/_agents.py:470-562]()`).
- This tool exposes the agent logic as a structured function-callable entity.

Sources: `[python/packages/core/agent_framework/_agents.py:158-192]()`, `[python/packages/core/agent_framework/_agents.py:470-562]()`, `[python/packages/core/agent_framework/_tools.py:206-210]()`

---

## Key Functions and Classes Overview

| Entity                 | File Path                                              | Role                                                                                               |
|------------------------|-------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| `Agent`                | `[python/packages/core/agent_framework/_agents.py]()` | Primary high-level Python agent class combining telemetry, function invocation, and middleware.  |
| `AIAgent`              | `[dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs]()` | Abstract .NET agent base defining basic run methods for agents.                                   |
| `ChatClientAgent`      | `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs]()` | .NET agent implementation delegating to `IChatClient`.                                           |
| `AgentSession`         | `[python/packages/core/agent_framework/_sessions.py]()` | Container for session-scoped mutable state and conversation history management.                    |
| `Content`              | `[python/packages/core/agent_framework/_types.py]()`  | Unified content model representing text, data, function calls, annotations, media, and errors.    |

Sources: `[python/packages/core/agent_framework/_agents.py:1-100]()`, `[dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs:1-50]()`

---

