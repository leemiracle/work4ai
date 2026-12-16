<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Session and State Management · fetched 2026-11-19 -->

# Session and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs](dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs)
- [dotnet/src/Microsoft.Agents.AI.Abstractions/AgentAbstractionsJsonUtilities.cs](dotnet/src/Microsoft.Agents.AI.Abstractions/AgentAbstractionsJsonUtilities.cs)
- [dotnet/src/Microsoft.Agents.AI.Abstractions/DelegatingAIAgent.cs](dotnet/src/Microsoft.Agents.AI.Abstractions/DelegatingAIAgent.cs)
- [dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/ChatCompletionsJsonSerializerOptions.cs](dotnet/src/Microsoft.Agents.AI.Hosting.OpenAI/ChatCompletions/ChatCompletionsJsonSerializerOptions.cs)
- [dotnet/src/Microsoft.Agents.AI.Mem0/Mem0Client.cs](dotnet/src/Microsoft.Agents.AI.Mem0/Mem0Client.cs)
- [dotnet/src/Microsoft.Agents.AI.Mem0/Mem0JsonUtilities.cs](dotnet/src/Microsoft.Agents.AI.Mem0/Mem0JsonUtilities.cs)
- [dotnet/src/Microsoft.Agents.AI/AgentJsonUtilities.cs](dotnet/src/Microsoft.Agents.AI/AgentJsonUtilities.cs)
- [dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/AIAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/AIAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/AgentAbstractionsJsonUtilitiesTests.cs](dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/AgentAbstractionsJsonUtilitiesTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/DelegatingAIAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/DelegatingAIAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/TestJsonSerializerContext.cs](dotnet/tests/Microsoft.Agents.AI.Abstractions.UnitTests/TestJsonSerializerContext.cs)
- [dotnet/tests/Microsoft.Agents.AI.Mem0.UnitTests/Mem0ClientTests.cs](dotnet/tests/Microsoft.Agents.AI.Mem0.UnitTests/Mem0ClientTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/AgentJsonUtilitiesTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/AgentJsonUtilitiesTests.cs)

</details>



This document explains the session and state management architecture in the Microsoft Agent Framework (.NET implementation). It covers how `AgentSession` manages conversation state, chat history, and provider data, how `StateBag` enforces strong typing and serialization, how state keys are validated to prevent conflicts, and how ADR 0018 governs persistence consistency and per-service-call patterns.

---

## 1. Overview and State Flow

The session and state management system separates **state** (data that must be persisted across turns or service boundaries) from **behavior** (logic that operates on that state). This separation allows providers to remain stateless and thread-safe while enabling flexible persistence and serialization using standard JSON mechanisms.

### Core Components and State Flow

The following diagram bridges high-level natural language concepts to their concrete code entities within the codebase:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SessionContainer["SessionContainer"]
        StateStorage["StateStorage"]
        PersistenceKey["PersistenceKey"]
        HistoryManager["HistoryManager"]
    end
    
    subgraph "CodeEntitySpace"
        ChatClientAgentSession["ChatClientAgentSession"]
        StateBag["StateBag"]
        StateKey["StateKey"]
        ChatHistoryProvider["ChatHistoryProvider"]
    end
    
    SessionContainer --> ChatClientAgentSession
    StateStorage --> StateBag
    PersistenceKey --> StateKey
    HistoryManager --> ChatHistoryProvider
    
    ChatClientAgentSession -->|contains| StateBag
    ChatHistoryProvider -->|reads/writes| StateBag
```
*Figure 1: Bridging natural language concepts to code entities for session management.*

Sources: [dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs:138-140](), [dotnet/src/Microsoft.Agents.AI.Abstractions/AgentAbstractionsJsonUtilities.cs:38-90]()

---

## 2. AgentSession and StateBag Patterns

`AgentSession` serves as the base class for all conversational session types in the framework [dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs:138-140](). It exposes a strongly-typed dictionary container called `StateBag` that holds serialized state for providers and context extensions. Serialization options are managed centrally via `AgentAbstractionsJsonUtilities` and `AgentJsonUtilities` to support Native AOT and source generation.

### Class Structure

```mermaid
classDiagram
    class AgentSession {
        +StateBag StateBag
        +object GetService(Type serviceType, object serviceKey)
        #ValueTask~JsonElement~ SerializeCoreAsync()
        #ValueTask~AgentSession~ DeserializeCoreAsync()
    }
    
    class StateBag {
        +bool TryGetValue~T~(string key, out T value, JsonSerializerOptions options)
        +void SetValue~T~(string key, T value, JsonSerializerOptions options)
        +bool Remove(string key)
        +void Clear()
    }
    
    class ChatClientAgentSession {
        +string ConversationId
    }
    
    AgentSession *-- StateBag : contains
    ChatClientAgentSession --|> AgentSession : inherits
```
*Figure 2: `AgentSession` and `StateBag` class hierarchy.*

Sources: [dotnet/src/Microsoft.Agents.AI.Abstractions/AIAgent.cs:138-140](), [dotnet/src/Microsoft.Agents.AI.Abstractions/AgentAbstractionsJsonUtilities.cs:78-90]()

---

## 3. ChatClientAgentSession and ConversationId Behavior

`ChatClientAgentSession` extends `AgentSession` to support both client-side chat history (managed via `StateBag` and `InMemoryChatHistoryProvider`) and server-side chat history (managed via an external `IChatClient` service using a `ConversationId`). When delegated through `DelegatingAIAgent`, session lifecycle methods like `CreateSessionCoreAsync`, `SerializeSessionCoreAsync`, and `DeserializeSessionCoreAsync` pass through seamlessly [dotnet/src/Microsoft.Agents.AI.Abstractions/DelegatingAIAgent.cs:77-86]().

Sources: [dotnet/src/Microsoft.Agents.AI.Abstractions/DelegatingAIAgent.cs:77-86](), [dotnet/src/Microsoft.Agents.AI.Abstractions/AgentAbstractionsJsonUtilities.cs:78-87]()

---

## 4. State Key Validation and Conflict Detection

To prevent state corruption and key collisions when multiple context providers and history stores read and write to the same `StateBag`, `ChatClientAgent` performs validation during initialization.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentInitialization["AgentInitialization"]
        KeyCollection["CollectProviderKeys"]
        CollisionCheck["CheckForDuplicateKeys"]
        ErrorHandling["ThrowConflictException"]
    end
    
    subgraph "CodeEntitySpace"
        ChatClientAgentCtor["ChatClientAgentConstructor"]
        ValidateAndCollectStateKeys["ValidateAndCollectStateKeys"]
        ThrowInvalidOp["ThrowInvalidOperationException"]
    end
    
    AgentInitialization --> ChatClientAgentCtor
    KeyCollection --> ValidateAndCollectStateKeys
    CollisionCheck --> ValidateAndCollectStateKeys
    ErrorHandling --> ThrowInvalidOp
    
    ChatClientAgentCtor --> ValidateAndCollectStateKeys
    ValidateAndCollectStateKeys --> ThrowInvalidOp
```
*Figure 3: State key validation process during agent initialization.*

Sources: [dotnet/src/Microsoft.Agents.AI.Abstractions/AgentAbstractionsJsonUtilities.cs:78-90](), [dotnet/src/Microsoft.Agents.AI/AgentJsonUtilities.cs:31-116]()

---

## 5. State Management in Workflows

Workflows introduce advanced state management patterns through session structures and isolated executor scopes. Executors that manage state across turns rely on atomic read/update primitives integrated into the workflow execution context to ensure transactional safety across agent step executions.

Sources: [dotnet/src/Microsoft.Agents.AI.Abstractions/DelegatingAIAgent.cs:77-102]()

---

## 6. Serialization and Persistence (ADR 0018)

Session serialization separates state from behavior. Only the `StateBag`, `ConversationId`, and workflow checkpoint state are serialized using `JsonSerializer` options configured via `AgentJsonUtilities` and source-generated contexts [dotnet/src/Microsoft.Agents.AI/AgentJsonUtilities.cs:31-116]().

### Per-Service-Call Persistence (ADR 0018)

ADR 0018 addresses consistency discrepancies between framework-managed history and service-managed history during tool-calling loops:
- **Per-Run Persistence**: State and history are persisted once at the end of the full agent run.
- **Per-Service-Call Persistence**: State is persisted after each individual service call in a loop via specialized history-persisting chat clients. This prevents loss of intermediate tool execution results if a process crashes mid-turn.

Sources: [dotnet/src/Microsoft.Agents.AI/AgentJsonUtilities.cs:31-116](), [dotnet/src/Microsoft.Agents.AI.Abstractions/AgentAbstractionsJsonUtilities.cs:38-90]()

---

