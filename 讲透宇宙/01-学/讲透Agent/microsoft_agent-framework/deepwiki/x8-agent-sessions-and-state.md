<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Agent Sessions and State · fetched 2026-11-13 -->

# Agent Sessions and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/decisions/0022-chat-history-persistence-consistency.md](docs/decisions/0022-chat-history-persistence-consistency.md)
- [dotnet/samples/02-agents/Agents/Agent_Step19_InFunctionLoopCheckpointing/Program.cs](dotnet/samples/02-agents/Agents/Agent_Step19_InFunctionLoopCheckpointing/Program.cs)
- [dotnet/samples/02-agents/Agents/Agent_Step19_InFunctionLoopCheckpointing/README.md](dotnet/samples/02-agents/Agents/Agent_Step19_InFunctionLoopCheckpointing/README.md)
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ApprovalNotRequiredFunctionBypassingChatClient.cs](dotnet/src/Microsoft.Agents.AI/ChatClient/ApprovalNotRequiredFunctionBypassingChatClient.cs)
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ApprovalResponseBindingChatClient.cs](dotnet/src/Microsoft.Agents.AI/ChatClient/ApprovalResponseBindingChatClient.cs)
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs](dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs)
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentLogMessages.cs](dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentLogMessages.cs)
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs](dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs)
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientBuilderExtensions.cs](dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientBuilderExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientExtensions.cs](dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientExtensions.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ApprovalNotRequiredFunctionBypassingChatClientTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ApprovalNotRequiredFunctionBypassingChatClientTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ApprovalResponseBindingChatClientTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ApprovalResponseBindingChatClientTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgentOptionsTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgentOptionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgentTestHelper.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgentTestHelper.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ApprovalRetryTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ApprovalRetryTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ApprovalsTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ApprovalsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_BackgroundResponsesTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_BackgroundResponsesTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ChatHistoryManagementTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ChatHistoryManagementTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ChatOptionsMergingTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ChatOptionsMergingTests.cs)
- [python/packages/core/agent_framework/_agent_hooks.py](python/packages/core/agent_framework/_agent_hooks.py)
- [python/packages/core/agent_framework/_middleware.py](python/packages/core/agent_framework/_middleware.py)
- [python/packages/core/agent_framework/_sessions.py](python/packages/core/agent_framework/_sessions.py)
- [python/packages/core/tests/core/test_agent_hooks.py](python/packages/core/tests/core/test_agent_hooks.py)
- [python/packages/core/tests/core/test_as_tool_kwargs_propagation.py](python/packages/core/tests/core/test_as_tool_kwargs_propagation.py)
- [python/packages/core/tests/core/test_middleware.py](python/packages/core/tests/core/test_middleware.py)
- [python/packages/core/tests/core/test_middleware_context_result.py](python/packages/core/tests/core/test_middleware_context_result.py)
- [python/packages/core/tests/core/test_middleware_with_agent.py](python/packages/core/tests/core/test_middleware_with_agent.py)
- [python/packages/core/tests/core/test_middleware_with_chat.py](python/packages/core/tests/core/test_middleware_with_chat.py)
- [python/packages/core/tests/core/test_sessions.py](python/packages/core/tests/core/test_sessions.py)

</details>



This leaf page explains how the Microsoft Agent Framework manages conversation state, session persistence, and metadata through `AgentSession`, `ChatClientAgentSession`, `StateBag`, and state persistence patterns across both .NET and Python implementations.

---

## Overview

In the Microsoft Agent Framework, state management is centered around the **Session** abstraction. A session encapsulates conversation history, custom application state, and configuration overrides for a specific interaction sequence between a user and an agent.

Key components include:
- **`AgentSession`**: The core Python class for managing session state, including identifiers, arbitrary user state, and cross-session origins [python/packages/core/agent_framework/_sessions.py:9-13]() and [python/packages/core/agent_framework/_sessions.py:209-245]().
- **`ChatClientAgentSession`**: The .NET equivalent specialized for chat client agents managing state and conversation IDs [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46]().
- **`StateBag` / `AdditionalProperties`**: Thread-safe and serializable dictionaries for storing arbitrary, extensible state variables within sessions [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:150-160]().
- **Session Persistence Stores**: Pluggable stores like `SessionStore` and `FileSessionStore` handle snapshotting and restoring session state for both ephemeral and durable storage [python/packages/core/agent_framework/_sessions.py:10-14]() and [python/packages/core/agent_framework/_sessions.py:433-462]().
- **Chat History Providers**: Interface implementations that persist chat messages either in-memory or to durable storage [python/packages/core/agent_framework/_sessions.py:12-13]() and [python/packages/core/agent_framework/_sessions.py:348-360]().

Sources:
* [python/packages/core/agent_framework/_sessions.py:9-14,209-245,348-360,433-462]()
* [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46]()
* [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:150-160]()

---

## Session Architecture

The session architecture bridges natural language interactions with internal code entities, encapsulating stateful context, message history, and agent runtime data.

### Diagram: Natural Language to Code Entity Space: Session Lifecycles

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLUser["UserUtteranceAndIntent"]
        NLContext["ConversationDialogueContext"]
    end

    subgraph "CodeEntitySpace"
        Agent["ChatClientAgent"]
        Session["ChatClientAgentSession"]
        State["AdditionalProperties"]
        History["ChatHistoryProvider"]
        Client["IChatClient"]
    end

    NLUser --> Agent
    NLContext --> Agent
    Agent -->|"manages"| Session
    Session -->|"contains"| State
    Session -->|"references"| History
    Agent -->|"invokes"| Client
    Client -->|"persists"| History
    
    style Session stroke-width:4px
    style State stroke-width:2px
```

- The **Agent** (`ChatClientAgent`) receives user input and controls the conversation lifecycle.
- Each **Agent** manages a **Session** instance (`ChatClientAgentSession` / `AgentSession`) that holds persistent state and identifiers [python/packages/core/agent_framework/_sessions.py:209-245]() [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46]().
- **Session** holds a `StateBag` / `AdditionalProperties` dictionary that serializes arbitrary state data across agent turns [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:150-160]().
- The **Session** maintains a reference to a `HistoryProvider` / `ChatHistoryProvider` which manages persisted chat messages [python/packages/core/agent_framework/_sessions.py:348-360]().
- The **Agent** uses an underlying `IChatClient` to fetch responses, optionally calling middleware to persist history after service calls [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:118-126]().

Sources:
* [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46,118-126]()
* [python/packages/core/agent_framework/_sessions.py:209-245,348-360]()
* [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:150-160]()

---

## AgentSession and ChatClientAgentSession

The session object is the core stateholder of a conversation instance, augmented with identifiers for integration with remote AI services and local context storage.

### `AgentSession` (Python)
- Holds properties:
  - `session_id`: Unique internal identifier string for the session [python/packages/core/agent_framework/_sessions.py:209-245]().
  - `service_session_id`: Optional identifier to track the session as recognized by AI service providers [python/packages/core/agent_framework/_sessions.py:209-245]().
  - `origin_session_ids`: A list of other session IDs to track related or merged session origins [python/packages/core/agent_framework/_sessions.py:209-245]().
  - `state`: A dictionary-like container for arbitrary user-defined state keyed by strings [python/packages/core/agent_framework/_sessions.py:209-245]().
- Supports type registration and state serialization for user-defined classes to ensure persistence and rehydration fidelity [python/packages/core/agent_framework/_sessions.py:269-281]().

### `ChatClientAgentSession` (.NET)
- Specialized session implementation for chat client agents.
- Contains `ConversationId` which maps directly to the conversation identifier used by the remote AI service to continue conversations.
- Maintains an additional properties dictionary for extensible metadata.
- The session lifecycle is tightly coupled with `ChatClientAgent` run options and preservation of conversation identity [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46]().

### Session Lifecycle and Data Flow

```mermaid
sequenceDiagram
    participant NLUser as "UserInput"
    participant Agent as ChatClientAgent
    participant Session as ChatClientAgentSession
    participant History as ChatHistoryProvider
    participant Client as IChatClient

    NLUser->>Agent: SendUtterance
    Agent->>Session: AccessSessionStateAndHistory
    Session->>History: LoadMessagesAsync
    History-->>Session: ReturnsMessages
    Agent->>Client: GetResponseAsync
    Note over Client: MiddlewarePerServiceCallChatHistoryPersistingChatClient
    Client-->>Agent: ReturnsChatResponse
    Agent->>Session: UpdateConversationId
    Agent->>History: AddMessagesAsync
```

Sources:
* [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46,118-126]()
* [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:95-135]()
* [python/packages/core/agent_framework/_sessions.py:209-245]()

---

## State Persistence and Serialization

The framework employs robust serialization patterns allowing session state to be persisted, transmitted across process boundaries, and rehydrated accurately.

### Serialization Mechanism
- **Python**: Uses a type registry to map strings to custom state types, providing encoders and decoders registered via `register_state_type` [python/packages/core/agent_framework/_sessions.py:269-281]().
- **Serialization Protocol**: Types implement conversion methods allowing consistent state serialization and reconstruction [python/packages/core/agent_framework/_sessions.py:433-462]().
- **StateBag / AdditionalProperties**: Acts as a flexible dictionary, serializable and thread-safe [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:150-160]().

### Session Stores & History Providers
- `SessionStore` serves as an abstract layer for state snapshot persistence [python/packages/core/agent_framework/_sessions.py:10-11]() and [python/packages/core/agent_framework/_sessions.py:433-462]().
- `FileSessionStore` implements disk-based JSON or MsgPack file persistence in Python, providing atomic writes and safe filename derivation [python/packages/core/agent_framework/_sessions.py:11]() and [python/packages/core/agent_framework/_sessions.py:433-462]().
- External history providers store conversation history in structured data stores scoped by application and session identifiers [python/packages/core/agent_framework/_sessions.py:12-13]() and [python/packages/core/agent_framework/_sessions.py:348-360]().

### Diagram: Natural Language to Code Entity Space: Persistence Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLStream["StreamingCompletedDialogue"]
    end

    subgraph "CodeEntitySpace"
        SessionObj["AgentSession"]
        Serializer["msgspecEncoder"]
        Store["FileSessionStore"]
        Disk["PersistentStorageDisk"]
    end

    NLStream --> SessionObj
    SessionObj -->|"serializesState"| Serializer
    Serializer --> Store
    Store -->|"writesSnapshot"| Disk

    style Store stroke-width:4px
    style Serializer stroke-width:2px
```

### Per-Service-Call Persistence (.NET)
- Configurable via the `RequirePerServiceCallChatHistoryPersistence` option in `ChatClientAgentOptions`.
- When enabled, conversation history is persisted immediately after every service call during tool invocation loops [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:105-111]().
- Middleware intercepts calls to the underlying `IChatClient` to insert persistence logic after receiving responses.

Sources:
* [python/packages/core/agent_framework/_sessions.py:9-14,269-281,348-360,433-462]()
* [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:105-135,150-160]()

---

## Implementation Details

### .NET Implementation (`ChatClientAgentSession` and `ChatClientAgent`)
- `ChatClientAgent` manages session lifecycle and session creation (`CreateSessionAsync`).
- Enforces strict conversation ID consistency when combining local and remote history sources with conflict handling options.
- Validates that injected providers do not clash by sharing state keys.
- The `ChatClientAgentSession` wraps `ConversationId` and has an extensible `AdditionalProperties` dictionary for custom state [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46]().

### Python Implementation (`AgentSession` and Related Types)
- `AgentSession` is an extensible container for session state, storing `session_id`, `service_session_id`, `origin_session_ids`, and a `state` dictionary supporting custom type registration [python/packages/core/agent_framework/_sessions.py:209-245]() [python/packages/core/agent_framework/_sessions.py:269-281]().
- Provides snapshot-serialization support compatible with JSON/MessagePack.
- Works with `HistoryProvider` implementations like `InMemoryHistoryProvider` or `FileHistoryProvider` for message persistence [python/packages/core/agent_framework/_sessions.py:12-13]() [python/packages/core/agent_framework/_sessions.py:348-360]().

Sources:
* [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46]()
* [python/packages/core/agent_framework/_sessions.py:9-14,209-245,269-281,348-360]()

---

## Summary

The Microsoft Agent Framework's session and state management design provides a flexible, extensible foundation for managing AI agent conversation state. Through clearly defined session objects (`AgentSession` in Python, `ChatClientAgentSession` in .NET), extensible state containers (`StateBag` / `AdditionalProperties`), and robust serialization mechanisms, the framework supports durable, resumable conversations with both local and service-managed state.

---

### Documented Symbols

| Symbol | Description | Location |
|---|---|---|
| `AgentSession` | Python session object encapsulating state and IDs | `python/packages/core/agent_framework/_sessions.py:209-245` |
| `ChatClientAgentSession` | .NET session object for chat client agents | `dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46` |
| `StateBag` / `AdditionalProperties` | Thread-safe dictionaries holding arbitrary session state | `dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:150-160` |
| `SessionStore` | Abstract base for session snapshot persistence (Python) | `python/packages/core/agent_framework/_sessions.py:433-462` |
| `FileSessionStore` | File-backed snapshot storage with atomic writes | `python/packages/core/agent_framework/_sessions.py:433-462` |
| `ChatHistoryProvider` | Interface for chat message persistence | `python/packages/core/agent_framework/_sessions.py:348-360` |
| `register_state_type` | Registers custom state type for serialization | `python/packages/core/agent_framework/_sessions.py:269-281` |

Sources:
- [python/packages/core/agent_framework/_sessions.py:9-14,209-281,348-360,433-462]()
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-46]()
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:105-135,150-160]()

---

