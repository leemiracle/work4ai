<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Chat Client Architecture · fetched 2026-11-19 -->

# Chat Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/decisions/0022-chat-history-persistence-consistency.md](docs/decisions/0022-chat-history-persistence-consistency.md)
- [docs/specs/004-python-function-calling-loop.md](docs/specs/004-python-function-calling-loop.md)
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

This document explains the chat client architecture that forms the foundation of the Microsoft Agent Framework. Chat clients serve as the abstraction layer between the framework and Large Language Model (LLM) APIs, including OpenAI, Anthropic, Azure AI, Bedrock, and Gemini. They handle message formatting, request and response processing, streaming, and provider-specific protocol translation.

The architecture uses a middleware layering pattern, allowing cross-cutting features such as tool calling, history persistence, and telemetry to be injected into the communication pipeline without modifying core provider implementations.

Sources: 
- `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:18-37]()`  
- `[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:40-45]()`

---

## Architecture Overview

The chat client architecture follows a layered pattern where each layer adds specific functionality while maintaining a consistent interface. In .NET, this is built upon `Microsoft.Extensions.AI.IChatClient` abstractions `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:18-25]()`, while Python uses a protocol-based design centered around `BaseChatClient` `[python/packages/core/agent_framework/_agents.py:29-29]()`.

Title: Natural Language Space to Code Entity Mapping for Chat Client Architecture
```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        AgentAbstraction["Agent Abstraction"]
        ChatClientProtocol["Chat Client Protocol"]
        ProviderImplementation["Concrete Provider Implementation"]
    end
    
    subgraph "CodeEntitySpace"
        Agent["ChatClientAgent [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57]"]
        IChatClient["IChatClient [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:18]"]
        BaseChatClient["BaseChatClient [python/packages/core/agent_framework/_agents.py:29]"]
        OpenAIChatClient["OpenAIChatClient [python/packages/openai/agent_framework_openai/_chat_client.py:92]"]
        AnthropicClient["AnthropicClient [python/packages/anthropic/agent_framework_anthropic/_chat_client.py:92]"]
    end
    
    AgentAbstraction --> Agent
    ChatClientProtocol --> IChatClient
    ChatClientProtocol --> BaseChatClient
    ProviderImplementation --> OpenAIChatClient
    ProviderImplementation --> AnthropicClient
```

Sources: 
- `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-70]()`  
- `[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:90-100]()`  
- `[python/packages/core/agent_framework/_agents.py:29-29]()`

---

## Chat Client Protocol (Python) and Interface (.NET)

### Python: `SupportsChatGetResponse` Protocol

The `SupportsChatGetResponse` protocol in Python defines the essential interface that all chat clients must implement. It is generic over a type parameter for options to allow provider-specific settings.

The key method signature is:
- `get_response(messages: list[Message], *, options: OptionsT | None = None, stream: bool = False) -> ChatResponse | ResponseStream`

Any class implementing this signature functions as a chat client in the framework, supporting polymorphism via structural typing.

Sources: 
- `[python/packages/core/agent_framework/observability.py:115-116]()`  
- `[python/packages/anthropic/tests/test_anthropic_client.py:31-31]()`

### .NET: `IChatClient` Interface

In .NET, chat clients implement the standard interface `Microsoft.Extensions.AI.IChatClient`. The `ChatClientAgent` wraps any such instance to layer additional behaviors like middleware `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:18-25]`.

Key integrations:
- `ChatClientAgent` applies default decorators like `FunctionInvokingChatClient` to manage tool execution loops.
- History persistence decorators can be injected to save state after service calls.

Sources: 
- `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:18-71]()`  
- `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:82-130]()`

---

## Base Chat Client Implementation (Python)

`BaseChatClient` is the foundational Python implementation supporting the `SupportsChatGetResponse` protocol. It manages request routing, middleware execution, and error translations.

### Responsibilities
- Implements `get_response` as an asynchronous method passing requests through middleware chains.
- Exposes internal methods for subclasses to implement provider-specific API interactions.
- Manages request transformation and error handling.

Title: Code Entity Execution Flow for BaseChatClient
```mermaid
flowchart TD
    subgraph "CodeEntitySpacePipeline"
        Caller[""ChatClientAgent.run()""]
        GetResp[""BaseChatClient.get_response()""]
        Middleware[""ChatMiddlewareLayer.__call__()""]
        InnerGetResp[""BaseChatClient._inner_get_response()""]
        APIClient[""AsyncOpenAI / AsyncAnthropic SDK""]
    end
    
    Caller --> GetResp
    GetResp --> Middleware
    Middleware --> InnerGetResp
    InnerGetResp --> APIClient
```

Sources: 
- `[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:16-20]()`  
- `[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:127-142]()`

---

## Middleware and Layering Pattern

The chat client architecture uses middleware layers to inject cross-cutting concerns, such as telemetry, tool invocation, and custom message processing.

### Python Middleware Layers
- `ChatTelemetryLayer`: Adds OpenTelemetry instrumentation and token usage tracking (`[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:49-50]()`).
- `FunctionInvocationLayer`: Manages function-calling execution, multi-turn loop control, and tool approvals (`[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:26-26]()`).
- `ChatMiddlewareLayer`: Base abstraction for custom message and response modification (`[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:18-18]()`).

Title: Function Invocation and Middleware Execution Flow
```mermaid
flowchart TD
    Entry["FunctionInvocationLayer.get_response(...)"]
    Setup["Prepare middleware, options, session, budget state"]
    Enabled{"Function invocation enabled?"}
    Direct["Delegate directly to super().get_response(...)"]
    Mode{"stream?"}
    NonStream["_get_response_with_function_invocation(...)"]
    Stream["_stream_response_with_function_invocation(...)"]
    Resolve["_resolve_approval_responses(...)"]
    Model["Call super_get_response(...)"]
    Process["_process_model_function_calls(...)"]
    Execute["_execute_function_calls(...)"]
    Output["Return ChatResponse or complete ResponseStream"]

    Entry --> Setup --> Enabled
    Enabled -- no --> Direct
    Enabled -- yes --> Mode
    Mode -- no --> NonStream
    Mode -- yes --> Stream
    NonStream --> Resolve
    Stream --> Resolve
    Resolve --> Model
    Model --> Process
    Process --> Execute
    Execute --> Output
```

Sources: 
- `[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:16-31]()`  
- `[docs/specs/004-python-function-calling-loop.md:76-123]()`

---

## Configuration and Options

### `ChatClientAgentOptions` (.NET)
`ChatClientAgentOptions` configures agent execution parameters, including:
- Metadata settings (`Id`, `Name`, `Description`) `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:61-64]()`.
- `ChatOptions` specifying default tools and instructions.
- Persistence configurations and concurrency controls.

Sources: 
- `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:57-108]()`  

---

## Summary

The Chat Client Architecture provides a clean abstraction across multiple AI providers using consistent interfaces (`IChatClient` in .NET, `SupportsChatGetResponse` in Python). By combining modular middleware layers with extensible base implementations, the framework ensures robust telemetry, tool execution, and state handling across multi-agent workflows.

Sources: 
- `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:1-130]()`  
- `[python/packages/anthropic/agent_framework_anthropic/_chat_client.py:1-50]()`

---

