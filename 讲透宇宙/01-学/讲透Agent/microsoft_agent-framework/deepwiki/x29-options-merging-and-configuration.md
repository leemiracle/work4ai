<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Options Merging and Configuration · fetched 2026-11-13 -->

# Options Merging and Configuration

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

</details>



## Purpose and Scope

This document details the configuration merging strategy in the .NET `ChatClientAgent` implementation. It explains how `ChatClientAgentOptions`, `AgentRunOptions` (and its derivative `ChatClientAgentRunOptions`), and request-level `ChatOptions` are merged to produce the final configuration passed to the `IChatClient`.

The framework employs a multi-tiered precedence system to resolve configuration conflicts, ensuring that specific run-time requirements can override general agent defaults while maintaining architectural consistency.

Sources: [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-41](), [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:18-20]()

## Three-Level Precedence Architecture

The `ChatClientAgent` [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58]() implements a three-level precedence system. Merging occurs in configuration methods called during both `RunAsync` and `RunStreamingAsync`.

### Precedence Flow

Title: Code-Level Options Merging Flow (`ChatClientAgent`)
```mermaid
graph TB
    subgraph "AgentDefaults [ChatClientAgentOptions]"
        AgentOpts["ChatClientAgentOptions"]
        AgentChat["ChatOptions_AgentLevel"]
    end
    
    subgraph "RequestOptions [ChatClientAgentRunOptions]"
        RunOpts["ChatClientAgentRunOptions"]
        RequestChat["ChatOptions_RequestLevel"]
    end
    
    subgraph "BaseRunOptions [AgentRunOptions]"
        BaseRunOpts["AgentRunOptions"]
    end
    
    subgraph "Execution [ChatClientAgent]"
        Extract["ExtractChatOptions"]
        MergeChat["MergeChatOptionsInternal"]
        ApplyRun["ApplyAgentRunOptionsOverrides"]
    end
    
    subgraph "OutputTarget [IChatClient]"
        Final["Finalized_ChatOptions"]
    end
    
    AgentOpts --> AgentChat
    RunOpts --> RequestChat
    RunOpts --> BaseRunOpts
    
    AgentChat --> MergeChat
    RequestChat --> Extract
    Extract --> MergeChat
    MergeChat --> ApplyRun
    BaseRunOpts --> ApplyRun
    ApplyRun --> Final
```

Sources: [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58](), [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:18-19]()

## Options Classes Hierarchy

The framework defines a hierarchy of classes to control agent behavior. `ChatClientAgentOptions` [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:18-19]() configures the agent instance, while `ChatClientAgentRunOptions` provides per-run overrides.

Title: Configuration Entity Relationships (`ChatClientAgentOptions`)
```mermaid
classDiagram
    class ChatClientAgentOptions {
        +string? Id
        +string? Name
        +string? Description
        +ChatOptions? ChatOptions
        +ChatHistoryProvider? ChatHistoryProvider
        +IEnumerable~AIContextProvider~? AIContextProviders
        +bool UseProvidedChatClientAsIs
        +bool AllowConcurrentInvocation
        +ChatClientAgentOptions Clone()
    }
    
    class ChatOptions {
        +string? Instructions
        +IList~AITool~? Tools
        +float? Temperature
        +string? ConversationId
        +ChatOptions Clone()
    }
    
    class AgentRunOptions {
        +bool? AllowBackgroundResponses
        +ResponseContinuationToken? ContinuationToken
    }
    
    class ChatClientAgentRunOptions {
        +ChatOptions? ChatOptions
        +Func~IChatClient,IChatClient~? ChatClientFactory
    }
    
    ChatClientAgentOptions --> ChatOptions : contains
    AgentRunOptions <|-- ChatClientAgentRunOptions : extends
    ChatClientAgentRunOptions --> ChatOptions : contains
```

| Options Class | Purpose | Key Properties | Scope |
|---------------|---------|----------------|-------|
| `ChatClientAgentOptions` | Agent-level configuration | `Id`, `Name`, `ChatOptions`, `ChatHistoryProvider` | Agent construction |
| `ChatOptions` | AI Service parameters | `Instructions`, `Tools`, `Temperature`, `ConversationId` | Standardized AI interface |
| `AgentRunOptions` | Base per-run config | `AllowBackgroundResponses`, `ContinuationToken` | Execution lifecycle |
| `ChatClientAgentRunOptions` | Extended per-run config | `ChatOptions`, `ChatClientFactory` | Request-specific AI overrides |

Sources: [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:18-140](), [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:98-107](), [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ChatOptionsMergingTests.cs:116-143]()

## Property-Specific Merging Rules

The configuration resolution applies different rules based on property type. Request-level options (Level 2) are merged into agent-level options (Level 1).

| Property | Merging Rule | Conflict Winner | Logic Reference |
|----------|--------------|-----------------|-------|
| `Temperature`, `MaxOutputTokens`, `ModelId` | `??=` (null-coalescing) | Request | [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58]() |
| `Instructions` | String concatenation with `\n` | Both (Agent first) | [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58]() |
| `AdditionalProperties` | `TryAdd` merge | Request | [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58]() |
| `StopSequences` | List concatenation | Both (Request first) | [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58]() |
| `Tools` | List concatenation | Both (Request first) | [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58]() |

### ApplyAgentRunOptionsOverrides

Highest-precedence overrides (Level 3) from `AgentRunOptions` are applied subsequently. This includes specific handling for `AllowBackgroundResponses` and `ContinuationToken`. Unlike the standard `ChatOptions` merge, `AdditionalProperties` here use direct assignment or specific replacement logic, ensuring they always overwrite values from lower levels.

Sources: [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58]()

## Middleware Configuration and Persistence

A critical configuration aspect is the persistence and message injection settings in `ChatClientAgentOptions` [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:108-111]().

### Per-Service-Call Persistence Consistency

The framework provides two persistence timings:
*   **End-of-Run (Default)**: History is persisted once the entire agent run (including all tool loops) completes.
*   **Per-Service-Call**: Enabled via `RequirePerServiceCallChatHistoryPersistence = true` [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:108-111](). A `PerServiceCallChatHistoryPersistingChatClient` decorator is inserted into the pipeline [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientExtensions.cs:119-125](). It saves messages after *each* LLM interaction within the tool-calling loop, matching service-side behavior like OpenAI Responses.

### Message Injection

When `EnableMessageInjection` is set to `true`, a `MessageInjectingChatClient` is added to the pipeline [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientExtensions.cs:114-117](). This allows tool code to use `AIAgent.CurrentRunContext` to resolve the client and call `EnqueueMessagesAsync` to inject new user prompts during the function execution loop.

Title: Middleware Pipeline Construction (`ChatClientExtensions`)
```mermaid
graph LR
    subgraph "AgentContainer [ChatClientAgent]"
        Agent["ChatClientAgent.RunAsync"]
    end
    
    subgraph "PipelineRegistration [ChatClientExtensions]"
        Builder["ChatClientBuilder.AsBuilder"]
        FICC["FunctionInvokingChatClient"]
        MIC["MessageInjectingChatClient"]
        PSCP["PerServiceCallChatHistoryPersistingChatClient"]
        Leaf["Leaf IChatClient"]
    end
    
    Agent --> Builder
    Builder --> FICC
    FICC --> MIC
    MIC --> PSCP
    PSCP --> Leaf
```

Sources: [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientExtensions.cs:51-126](), [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:108-140](), [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58]()

## Options Cloning and Immutability

To ensure thread safety and prevent unintended side effects, `ChatClientAgent` performs defensive cloning:
1.  **Construction**: The `ChatClientAgentOptions` object is cloned immediately using `options?.Clone()` [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:18-19]().
2.  **Runtime**: The `ChatOptions` provided in `ChatClientAgentRunOptions` are cloned before merging.

This prevents external mutations of options objects from affecting active agent instances or concurrent runs [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgentOptionsTests.cs:116-165]().

Sources: [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-58](), [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgentOptionsTests.cs:116-165]()

## Provider Conflict Handling

The framework monitors for conflicts between framework-managed history and service-managed history (e.g., OpenAI's `ConversationId`). Configuration flags in `ChatClientAgentOptions` determine behavior when a service returns a `ConversationId` while a `ChatHistoryProvider` is also active:

*   `ClearOnChatHistoryProviderConflict`: Defaults to `true` [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:87-87]().
*   `WarnOnChatHistoryProviderConflict`: Defaults to `true` [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:96-96]().
*   `ThrowOnChatHistoryProviderConflict`: Defaults to `true` [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:105-105]().

If `ThrowOnChatHistoryProviderConflict` is enabled and a conflict occurs (e.g., different IDs provided in session and request), an `InvalidOperationException` is thrown [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ChatHistoryManagementTests.cs:54-66]().

Sources: [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:78-105](), [dotnet/tests/Microsoft.Agents.AI.UnitTests/ChatClient/ChatClientAgent_ChatHistoryManagementTests.cs:29-66]()

---

