<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Response Processing and Streaming · fetched 2026-11-19 -->

# Response Processing and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/decisions/0001-agent-run-response.md](docs/decisions/0001-agent-run-response.md)
- [docs/decisions/0006-userapproval.md](docs/decisions/0006-userapproval.md)
- [docs/decisions/0008-python-subpackages.md](docs/decisions/0008-python-subpackages.md)
- [docs/decisions/0009-support-long-running-operations.md](docs/decisions/0009-support-long-running-operations.md)
- [docs/decisions/0019-python-context-compaction-strategy.md](docs/decisions/0019-python-context-compaction-strategy.md)
- [docs/design/python-package-setup.md](docs/design/python-package-setup.md)
- [dotnet/src/Microsoft.Agents.AI.Anthropic/AnthropicClientExtensions.cs](dotnet/src/Microsoft.Agents.AI.Anthropic/AnthropicClientExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Purview/IScopedContentProcessor.cs](dotnet/src/Microsoft.Agents.AI.Purview/IScopedContentProcessor.cs)
- [python/packages/foundry/README.md](python/packages/foundry/README.md)
- [python/packages/foundry/agent_framework_foundry/_agent.py](python/packages/foundry/agent_framework_foundry/_agent.py)
- [python/packages/foundry/agent_framework_foundry/_chat_client.py](python/packages/foundry/agent_framework_foundry/_chat_client.py)
- [python/packages/foundry/agent_framework_foundry/_embedding_client.py](python/packages/foundry/agent_framework_foundry/_embedding_client.py)
- [python/packages/foundry/agent_framework_foundry/_feature_usage.py](python/packages/foundry/agent_framework_foundry/_feature_usage.py)
- [python/packages/foundry/agent_framework_foundry/_tools.py](python/packages/foundry/agent_framework_foundry/_tools.py)
- [python/packages/foundry/tests/foundry/test_foundry_agent.py](python/packages/foundry/tests/foundry/test_foundry_agent.py)
- [python/packages/foundry/tests/foundry/test_foundry_chat_client.py](python/packages/foundry/tests/foundry/test_foundry_chat_client.py)
- [python/packages/foundry/tests/foundry/test_foundry_embedding_client.py](python/packages/foundry/tests/foundry/test_foundry_embedding_client.py)
- [python/packages/foundry_hosting/agent_framework_foundry_hosting/_responses.py](python/packages/foundry_hosting/agent_framework_foundry_hosting/_responses.py)
- [python/packages/foundry_hosting/agent_framework_foundry_hosting/_workflow_responses.py](python/packages/foundry_hosting/agent_framework_foundry_hosting/_workflow_responses.py)
- [python/packages/foundry_hosting/tests/foundry_hosting/test_native_responses.py](python/packages/foundry_hosting/tests/foundry_hosting/test_native_responses.py)
- [python/packages/foundry_hosting/tests/test_responses.py](python/packages/foundry_hosting/tests/test_responses.py)
- [python/packages/foundry_hosting/tests/test_responses_int.py](python/packages/foundry_hosting/tests/test_responses_int.py)
- [python/packages/nvidia/tests/nvidia/test_nvidia_embedding_client.py](python/packages/nvidia/tests/nvidia/test_nvidia_embedding_client.py)
- [python/packages/openai/AGENTS.md](python/packages/openai/AGENTS.md)
- [python/packages/openai/README.md](python/packages/openai/README.md)
- [python/packages/openai/agent_framework_openai/_chat_client.py](python/packages/openai/agent_framework_openai/_chat_client.py)
- [python/packages/openai/agent_framework_openai/_chat_completion_client.py](python/packages/openai/agent_framework_openai/_chat_completion_client.py)
- [python/packages/openai/agent_framework_openai/_embedding_client.py](python/packages/openai/agent_framework_openai/_embedding_client.py)
- [python/packages/openai/agent_framework_openai/_shared.py](python/packages/openai/agent_framework_openai/_shared.py)
- [python/packages/openai/tests/openai/conftest.py](python/packages/openai/tests/openai/conftest.py)
- [python/packages/openai/tests/openai/test_injected_client_model.py](python/packages/openai/tests/openai/test_injected_client_model.py)
- [python/packages/openai/tests/openai/test_openai_chat_client.py](python/packages/openai/tests/openai/test_openai_chat_client.py)
- [python/packages/openai/tests/openai/test_openai_chat_completion_client.py](python/packages/openai/tests/openai/test_openai_chat_completion_client.py)
- [python/packages/openai/tests/openai/test_openai_chat_completion_client_azure.py](python/packages/openai/tests/openai/test_openai_chat_completion_client_azure.py)
- [python/packages/openai/tests/openai/test_openai_embedding_client.py](python/packages/openai/tests/openai/test_openai_embedding_client.py)
- [python/packages/openai/tests/openai/test_openai_embedding_client_azure.py](python/packages/openai/tests/openai/test_openai_embedding_client_azure.py)
- [python/packages/openai/tests/openai/test_openai_shared.py](python/packages/openai/tests/openai/test_openai_shared.py)
- [python/samples/02-agents/embeddings/foundry_embeddings.py](python/samples/02-agents/embeddings/foundry_embeddings.py)
- [python/samples/02-agents/embeddings/foundry_image_embeddings.py](python/samples/02-agents/embeddings/foundry_image_embeddings.py)
- [python/samples/02-agents/providers/foundry/README.md](python/samples/02-agents/providers/foundry/README.md)
- [python/samples/02-agents/providers/foundry/foundry_chat_client_with_toolbox.py](python/samples/02-agents/providers/foundry/foundry_chat_client_with_toolbox.py)
- [python/samples/03-workflows/declarative/function_tools/README.md](python/samples/03-workflows/declarative/function_tools/README.md)
- [python/tests/samples/agents/test_foundry_toolbox_sample.py](python/tests/samples/agents/test_foundry_toolbox_sample.py)

</details>



This page explains how responses from chat clients are processed and streamed within the Microsoft Agent Framework. It details response type hierarchies, non-streaming and streaming execution flows, update aggregation, continuation tokens, and background response handling across providers such as OpenAI and Microsoft Foundry.

For foundational concepts regarding chat client architecture and message structures, refer to [Chat Client Architecture](3.1.2) and [Message Types and Content](3.1.3).

---

## Response Type Hierarchy

The framework distinguishes between two parallel hierarchies of response types operating at different abstraction layers:

- **Chat-level responses** originate from `IChatClient` (.NET) or `BaseChatClient` (Python) implementations and represent raw completions or streams of partial updates.
- **Agent-level responses** wrap chat-level responses to provide agent-specific metadata, session binding, and run context.

### Core Response Classes

| Response Class | Layer | Description |
|---|---|---|
| `ChatResponse` | Chat Client | Represents a complete response from a chat client, including a sequence of `Message` objects, completion metadata, and token usage details. [python/packages/core/agent_framework/_types.py:1000-1005]() |
| `ChatResponseUpdate` | Chat Client | Represents a partial incremental update chunk during streaming execution, containing incremental `Content` items. [python/packages/core/agent_framework/_types.py:1020-1025]() |
| `AgentResponse` | Agent | Wraps `ChatResponse` at the agent abstraction layer, appending agent identity and state bag information. [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-45]() |
| `AgentResponseUpdate` | Agent | Wraps `ChatResponseUpdate` to supply progressive updates at the agent execution level. |

### Diagram: Response Type Architecture (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL["LLMCompletionStreamOrPayload"]
    end

    subgraph "CodeEntitySpaceChatClient"
        CR["ChatResponse<br/>class ChatResponse"]
        CRU["ChatResponseUpdate<br/>class ChatResponseUpdate"]
    end

    subgraph "CodeEntitySpaceAgentLayer"
        AR["AgentResponse<br/>class AgentResponse"]
        ARU["AgentResponseUpdate<br/>class AgentResponseUpdate"]
    end

    NL -->|"Raw Completion"| CR
    NL -->|"Partial Chunks"| CRU
    CR -->|"Wraps"| AR
    CRU -->|"Wraps"| ARU
    CRU -->|"Aggregates to"| CR
    ARU -->|"Aggregates to"| AR
```

Sources:
- [python/packages/core/agent_framework/_types.py:1000-1025]()
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:39-45]()

---

## Non-Streaming Response Flow

The non-streaming execution flow processes a complete chat interaction in a single invocation. The `ChatClientAgent` merges base options with per-call runtime options and dispatches the message collection through the underlying chat client middleware pipeline.

### Diagram: Non-Streaming Execution Sequence

```mermaid
sequenceDiagram
    participant Caller as "Client Code"
    participant Agent as "ChatClientAgent"
    participant Middleware as "ChatMiddlewareLayer"
    participant Client as "BaseChatClient / IChatClient"

    Caller->>Agent: RunAsync(messages, options)
    Agent->>Client: GetResponseAsync(messages, mergedOptions)
    Client->>Middleware: Invoke(messages, options)
    Middleware-->>Client: ChatResponse (Complete)
    Client-->>Agent: ChatResponse
    Agent->>Agent: Wrap as AgentResponse (Enrich Metadata)
    Agent-->>Caller: AgentResponse
```

Sources:
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:118-130]()
- [python/packages/core/agent_framework/_clients.py:100-110]()

---

## Streaming Response Flow and Update Aggregation

Streaming yields partial content updates as soon as they become available from the AI service. The framework supports streaming via asynchronous iterable sequences (`IAsyncEnumerable<ChatResponseUpdate>` in .NET and `AsyncIterable[ChatResponseUpdate]` in Python).

### Provider Streaming Handling
- **OpenAI & Foundry Integration:** The underlying client processes events via `ResponseStream` [python/packages/openai/tests/openai/test_openai_chat_client.py:26-26](), mapping raw `ResponseStreamEvent` types [python/packages/openai/agent_framework_openai/_chat_client.py:102-104]() such as `ResponseTextDeltaEvent` and `ResponseReasoningTextDeltaEvent` into `ChatResponseUpdate` instances.
- **Anthropic & Other Providers:** Incremental content blocks (text blocks, tool use blocks, code execution outputs) are translated asynchronously into `ChatResponseUpdate` items.

### Update Aggregation Mechanics
The framework coalesces stream chunks into final response objects through:
- Stitches partial text segments into complete text content.
- Sums token counts across chunk metrics (`UsageDetails`).
- Reconstructs fragmented function call arguments into executable tool payloads.

### Diagram: Streaming Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawStream["OpenAI/Foundry Response Stream Event Stream"]
    end

    subgraph "CodeEntitySpaceStreaming"
        RS["ResponseStream<br/>class ResponseStream"]
        SE["ResponseStreamEvent<br/>class ResponseStreamEvent"]
        CRU["ChatResponseUpdate<br/>class ChatResponseUpdate"]
    end

    subgraph "AggregationPipeline"
        TextAcc["Text Concatenation"]
        UsageAcc["UsageDetails Summation"]
        ToolAcc["Function Call Reassembly"]
        FinalCR["ChatResponse<br/>class ChatResponse"]
    end

    RawStream -->|"Stream Chunks"| RS
    RS -->|"Yields"| SE
    SE -->|"Transforms to"| CRU
    CRU --> TextAcc
    CRU --> UsageAcc
    CRU --> ToolAcc
    TextAcc --> FinalCR
    UsageAcc --> FinalCR
    ToolAcc --> FinalCR
```

Sources:
- [python/packages/core/agent_framework/_types.py:85-90]()
- [python/packages/openai/tests/openai/test_openai_chat_client.py:26-67]()
- [python/packages/openai/agent_framework_openai/_chat_client.py:102-104]()

---

## Continuation Tokens and Service-Managed Continuity

Continuation tokens enable asynchronous response resumption and background execution tracking. For example, the OpenAI and Microsoft Foundry Responses APIs issue a unique `response_id` that allows clients to resume or retrieve active streams.

### Continuation Class Structure

| Property / Class | Type | Description |
|---|---|---|
| `OpenAIContinuationToken` | Class | Specialized continuation token tracking state for OpenAI-backed client runs. [python/packages/openai/agent_framework_openai/_chat_client.py:184-189]() |
| `response_id` | `str` | Identifier issued by the backend service to track state and enable response resumption. [python/packages/openai/agent_framework_openai/_chat_client.py:187-188]() |

The framework prevents conflicts between explicit client-managed pagination options and native service-managed continuation aliases (such as `previous_response_id` or `conversation`) during compaction strategies [python/packages/openai/tests/openai/test_openai_chat_client.py:116-144]().

Sources:
- [python/packages/openai/agent_framework_openai/_chat_client.py:184-189]()
- [python/packages/openai/tests/openai/test_openai_chat_client.py:116-144]()
- [python/packages/core/agent_framework/_types.py:1050-1055]()

---

## Background Response Handling and Persistence

Long-running interactions and multi-step tool loops rely on background response management and persistence layers to survive interruptions.

- **Per-Service-Call Persistence:** Components such as `PerServiceCallChatHistoryPersistingChatClient` (.NET) and equivalent Python middleware save chat history incrementally after every individual service call.
- **Message Injection:** The `MessageInjectingChatClient` wrapper permits runtime re-injection of system or tool output messages back into the active loop for evaluation.
- **Foundry Hosted Server Execution:** Background tracking and session persistence in hosted deployments are managed by session store providers (`AgentSessionStoreProvider`) and checkpoint storage mechanisms (`ResponseCheckpointEvent`) to ensure reliable stream recovery [python/packages/foundry_hosting/agent_framework_foundry_hosting/_responses.py:112-115]() [python/packages/foundry_hosting/agent_framework_foundry_hosting/_state_store.py:117-121]().

Sources:
- [dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:93-130]()
- [dotnet/src/Microsoft.Agents.AI/ChatClient/MessageInjectingChatClient.cs:1-10]()
- [python/packages/foundry_hosting/agent_framework_foundry_hosting/_responses.py:112-115]()
- [python/packages/foundry_hosting/agent_framework_foundry_hosting/_state_store.py:117-121]()
- [python/packages/core/agent_framework/_sessions.py:42-45]()

---

