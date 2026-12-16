<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page A2A Protocol Overview · fetched 2026-11-19 -->

# A2A Protocol Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/packages/a2a/AGENTS.md](python/packages/a2a/AGENTS.md)
- [python/packages/a2a/README.md](python/packages/a2a/README.md)
- [python/packages/a2a/agent_framework_a2a/__init__.py](python/packages/a2a/agent_framework_a2a/__init__.py)
- [python/packages/a2a/agent_framework_a2a/_a2a_executor.py](python/packages/a2a/agent_framework_a2a/_a2a_executor.py)
- [python/packages/a2a/agent_framework_a2a/_agent.py](python/packages/a2a/agent_framework_a2a/_agent.py)
- [python/packages/a2a/agent_framework_a2a/_utils.py](python/packages/a2a/agent_framework_a2a/_utils.py)
- [python/packages/a2a/tests/test_a2a_agent.py](python/packages/a2a/tests/test_a2a_agent.py)
- [python/packages/a2a/tests/test_a2a_executor.py](python/packages/a2a/tests/test_a2a_executor.py)
- [python/packages/a2a/tests/test_utils.py](python/packages/a2a/tests/test_utils.py)
- [python/packages/core/agent_framework/a2a/__init__.py](python/packages/core/agent_framework/a2a/__init__.py)
- [python/packages/core/agent_framework/a2a/__init__.pyi](python/packages/core/agent_framework/a2a/__init__.pyi)
- [python/samples/04-hosting/a2a/agent_definitions.py](python/samples/04-hosting/a2a/agent_definitions.py)

</details>



## Purpose and Scope

This document specifies the Agent-to-Agent (A2A) protocol used in the Microsoft Agent Framework to enable communication between AI agents. It focuses on:

- The A2A protocol specification and message formats.
- How agents maintain conversation context.
- Task management, including long-running and asynchronous tasks.
- Streaming response patterns and event handling.
- Protocol negotiation and transport selection.

This page bridges the high-level protocol concepts with the concrete implementation in the Microsoft Agent Framework .NET and Python packages.

For in-depth implementation and hosting of A2A agents, see page **3.5.2** (A2A Implementation).

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:13-30]()  
- [python/packages/a2a/README.md:9-35]()

---

## Protocol Overview

The A2A protocol enables AI agents to communicate using a standardized message format and task lifecycle over HTTP transports. Key features of the protocol include:

- **Synchronous messaging**: Immediate send-and-receive of chat messages [python/packages/a2a/agent_framework_a2a/_agent.py:20-21]().
- **Asynchronous tasks**: Agents can spawn background tasks that complete later [python/packages/a2a/agent_framework_a2a/_agent.py:22-26]().
- **Conversation context**: Messages share a `context_id` to group interactions [python/packages/a2a/agent_framework_a2a/_agent.py:60-66]().
- **Task referencing**: Tasks can be referenced via a `task_id` to continue or refine actions.
- **Streaming**: Responses can be streamed over Server-Sent Events or JSON-RPC [python/packages/a2a/agent_framework_a2a/_agent.py:21-22]().
- **Protocol negotiation**: Transport selection is negotiated via an `AgentCard` [python/packages/a2a/agent_framework_a2a/_agent.py:14]().

The framework exposes this as an abstraction where `A2AAgent` (both in .NET and Python) acts as a client to remote A2A agents by wrapping protocol details and exposing an agent interface [python/packages/a2a/agent_framework_a2a/_agent.py:13-30]().

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:13-30]()  
- [python/packages/a2a/AGENTS.md:7-10]()  

---

## A2A Message Structure

The protocol message is centered around an `A2AMessage` that includes unique identifiers and roles, with embedded content parts.

Title: A2A Message Architecture bridging Natural Language to Code Entities
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserIntent["UserRequest"]
    AgentReply["AgentResponse"]
  end
  subgraph "CodeEntitySpace"
    A2AMsg["A2AMessage"]
    A2APart["A2APart"]
    A2ARole["A2ARole"]
    TextPart["TextPart"]
    FilePart["FilePart"]
    DataPart["DataPart"]
  end

  UserIntent -->|Encapsulated in| A2AMsg
  A2AMsg -->|Has Role| A2ARole
  A2AMsg -->|Contains| A2APart
  A2APart --> TextPart
  A2APart --> FilePart
  A2APart --> DataPart
  AgentReply -->|Returned as| A2AMsg
```

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:27-31]()  
- [python/packages/a2a/tests/test_a2a_agent.py:56-61]()

| Field       | Type                     | Description                                  |
|-------------|--------------------------|----------------------------------------------|
| `message_id` | string                   | Unique identifier for the message             |
| `role`      | `A2ARole`                | Role of the sender (User, Agent, System)     |
| `parts`     | `List[A2APart]`          | List of content parts (text, file, data)     |
| `context_id`| optional string          | Conversation grouping identifier              |
| `task_id`   | optional string          | Associated task identifier                     |

Each `Part` can represent different content types, such as text snippets, embedded files, or encoded data.

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:27-30]()  
- [python/packages/a2a/tests/test_a2a_agent.py:56-72]()

---

## Context Continuity with `context_id`

`context_id` is a core feature that allows conversational continuity across multiple messages.

- When starting a conversation, the client sends a message with no `context_id` or a new ID.
- The remote agent returns a `context_id` to associate all follow-up messages.
- The client stores this `context_id` in the session state and sends it on subsequent messages.

### Context Persistence in the Framework

- **Python**: An `A2AServiceSessionId` dictionary keyed in `AgentSession.service_session_id` stores `context_id`, `task_id`, and `task_state` for durable tracking [python/packages/a2a/agent_framework_a2a/_agent.py:60-66,141-148]().

Title: Context Continuity Sequence Flow bridging Natural Language to Code Entities
```mermaid
sequenceDiagram
  participant Client as "A2AAgent"
  participant Session as "A2AServiceSessionId"
  participant Remote as "RemoteA2AAgent"

  Client->>Remote: SendMessage(context_id=None)
  Remote-->>Client: Message(context_id="ctx_12345")
  Client->>Session: Store context_id="ctx_12345"

  Note over Client,Session: Future conversation turns
  Client->>Session: Retrieve context_id
  Session-->>Client: "ctx_12345"
  Client->>Remote: SendMessage(context_id="ctx_12345")
```

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:60-148]()  

---

## Task Management

The protocol supports background tasks representing asynchronous or long-running operations.

### Task States and Categories

A task can have multiple states defined by the `TaskState` enum [python/packages/a2a/agent_framework_a2a/_agent.py:23-27]():

| State                                 | Category         | Description                              |
|-------------------------------------|------------------|------------------------------------------|
| `TASK_STATE_SUBMITTED`              | In-Progress      | Task is accepted but not yet started.   |
| `TASK_STATE_WORKING`                | In-Progress      | Task is actively being worked on.       |
| `TASK_STATE_INPUT_REQUIRED`        | In-Progress      | Task is paused, awaiting external input.|
| `TASK_STATE_COMPLETED`              | Terminal         | Task finished successfully; results ready.|
| `TASK_STATE_FAILED` / `CANCELED` / `REJECTED` | Terminal | Task was aborted or stopped without completion.|

For ongoing tasks (in-progress states), the client receives continuation state to resume or poll the task status later [python/packages/a2a/agent_framework_a2a/_agent.py:60-66]().

### Continuation State

The `A2AServiceSessionId` stores the `task_id` and `context_id` to allow callers to resume or query the progress of a task via client methods [python/packages/a2a/agent_framework_a2a/_agent.py:60-66]().

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:23-66]()  

---

## Streaming and Event Processing

To support interactive and real-time scenarios, the A2A protocol streams responses as they become available.

### Streaming Pipeline in Python

The A2A Python agent handles streaming responses as asynchronous iterators yielding `StreamResponse` objects [python/packages/a2a/agent_framework_a2a/_agent.py:21](). These may carry various event types:

- **A2AMessage**: Regular message content [python/packages/a2a/agent_framework_a2a/_agent.py:28]().
- **TaskStatusUpdateEvent**: Indicates task progress or state changes [python/packages/a2a/agent_framework_a2a/_agent.py:26]().
- **TaskArtifactUpdateEvent**: Delivers intermediate task results or data artifacts [python/packages/a2a/agent_framework_a2a/_agent.py:24]().

Title: A2A Streaming Event Processing Pipeline
```mermaid
graph LR
  subgraph "StreamSource"
    RawStream["A2AStream"]
  end
  subgraph "CodeEntitySpace"
    StreamHandler["A2AAgent._run_stream"]
    MapMessage["MapA2AMessage"]
    MapTaskEvent["MapTaskEvent"]
  end
  RawStream --> StreamHandler
  StreamHandler --> MapMessage
  StreamHandler --> MapTaskEvent
  MapMessage --> OutStream["ResponseStream"]
  MapTaskEvent --> OutStream
```

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:21-28]()  
- [python/packages/a2a/tests/test_a2a_agent.py:98-114]()  

---

## Protocol Negotiation and Transport

The A2A protocol supports multiple transport bindings (e.g., HTTP+JSON, JSON-RPC). The client negotiates the best binding using the `AgentCard`.

- **Python**: Uses `ClientFactory` to select transport protocol from `AgentCard`, defaulting via `minimal_agent_card()` to HTTP+JSON and falling back to JSON-RPC [python/packages/a2a/agent_framework_a2a/_agent.py:14]().

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:13-14]()  

---

## Summary Diagram: Mapping Protocol Concepts to Code Entities

Title: Protocol Concepts to Code Entities Mapping
```mermaid
graph TB
  subgraph "ProtocolSpace"
    ContextId["ContextId"]
    TaskId["TaskId"]
    Message["A2AMessage"]
    Parts["A2APart"]
    Stream["StreamResponse"]
  end

  subgraph "PythonCodeEntitySpace"
    PyAgentSession["A2AServiceSessionId"]
    PyClient["ClientFactory"]
    PyAgentClass["A2AAgent"]
    PyExecutor["A2AExecutor"]
  end

  ContextId --> PyAgentSession
  TaskId --> PyAgentSession
  Message --> PyAgentClass
  Message --> PyExecutor
  Stream --> PyAgentClass
  PyClient --> PyAgentClass
```

Sources:  
- [python/packages/a2a/agent_framework_a2a/_agent.py:13-148]()  
- [python/packages/a2a/agent_framework_a2a/_a2a_executor.py:47-58]()

---

# References

- Python A2A Agent & Session: `agent_framework_a2a._agent.A2AServiceSessionId` and `A2AAgent` [python/packages/a2a/agent_framework_a2a/_agent.py:13-148]()
- Python A2A Executor: `agent_framework_a2a._a2a_executor.A2AExecutor` [python/packages/a2a/agent_framework_a2a/_a2a_executor.py:47-124]()
- Unit tests demonstrating message flows and client behaviors [python/packages/a2a/tests/test_a2a_agent.py:98-124]()

Sources:
- [python/packages/a2a/agent_framework_a2a/_agent.py:13-148]()
- [python/packages/a2a/agent_framework_a2a/_a2a_executor.py:47-124]()

---

