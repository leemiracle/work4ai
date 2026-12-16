<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page OpenAI Integration · fetched 2026-11-13 -->

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/.editorconfig](dotnet/.editorconfig)
- [dotnet/samples/.editorconfig](dotnet/samples/.editorconfig)
- [dotnet/samples/Directory.Build.props](dotnet/samples/Directory.Build.props)
- [dotnet/src/LegacySupport/DiagnosticAttributes/NullableAttributes.cs](dotnet/src/LegacySupport/DiagnosticAttributes/NullableAttributes.cs)
- [dotnet/src/LegacySupport/TrimAttributes/DynamicallyAccessedMemberTypes.cs](dotnet/src/LegacySupport/TrimAttributes/DynamicallyAccessedMemberTypes.cs)
- [dotnet/src/Shared/Demos/SampleEnvironment.cs](dotnet/src/Shared/Demos/SampleEnvironment.cs)
- [dotnet/tests/.editorconfig](dotnet/tests/.editorconfig)
- [dotnet/tests/AgentConformance.IntegrationTests/AgentConformance.IntegrationTests.csproj](dotnet/tests/AgentConformance.IntegrationTests/AgentConformance.IntegrationTests.csproj)
- [dotnet/tests/Directory.Build.props](dotnet/tests/Directory.Build.props)
- [dotnet/tests/OpenAIChatCompletion.IntegrationTests/OpenAIChatCompletion.IntegrationTests.csproj](dotnet/tests/OpenAIChatCompletion.IntegrationTests/OpenAIChatCompletion.IntegrationTests.csproj)
- [dotnet/tests/OpenAIChatCompletion.IntegrationTests/OpenAIChatCompletionFixture.cs](dotnet/tests/OpenAIChatCompletion.IntegrationTests/OpenAIChatCompletionFixture.cs)
- [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponse.IntegrationTests.csproj](dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponse.IntegrationTests.csproj)
- [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs](dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs)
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
- [python/tests/samples/agents/test_foundry_toolbox_sample.py](python/tests/samples/agents/test_foundry_toolbox_sample.py)

</details>



## Purpose and Scope

This page documents the OpenAI provider integration in the Microsoft Agent Framework, covering support for:

- **Chat Completions API**: Stateless chat interaction for standard LLM conversations via `OpenAIChatCompletionClient` and `RawOpenAIChatCompletionClient` [python/packages/openai/agent_framework_openai/_chat_completion_client.py:22-63]().
- **Responses API**: Stateful, reasoning-capable API with background execution, continuation tokens, and extended tooling via `OpenAIChatClient` and `RawOpenAIChatClient` [python/packages/openai/agent_framework_openai/_chat_client.py:40-123]().
- **Assistants API**: Persistent, managed agents backed by service-side memory and agent threads [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]().
  
Support spans both .NET and Python implementations, maintaining parity with idiomatic designs per language.

**Related pages:**
- [Azure OpenAI Integration (3.2.2)](3.2.2)
- [Provider Integrations (3.2)](3.2)
- [Azure AI Foundry Integration (3.2.3)](3.2.3)

Sources: [python/packages/openai/agent_framework_openai/_chat_client.py:40-123](), [python/packages/openai/agent_framework_openai/_chat_completion_client.py:22-63](), [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]()

---

## OpenAI Client Architecture Overview

The integration in both languages is designed around layering client abstractions, adapting OpenAI SDK clients into the Agent Framework `IChatClient` / `BaseChatClient` abstractions, and enabling middleware for functionality such as tool invocation, telemetry, and session management.

### .NET Integration Architecture

The .NET package `Microsoft.Agents.AI.OpenAI` provides extension methods to convert native OpenAI `ResponsesClient` instances or `ChatClient` instances into Framework agents or chat clients via integration fixtures [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]().

- `ResponsesClient` (OpenAI SDK) is wrapped and converted to `IChatClient` via MEAI extensions [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]().
- `ChatClientAgent` wraps `IChatClient` to expose stateful agent interactions [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]().

```mermaid
graph TB
    subgraph DotNetEntities["Code Entity Space (.NET)"]
        ResponsesClient["OpenAI.Responses.ResponsesClient"]
        OpenAIResponseFixture["OpenAIResponseFixture"]
        ChatClientAgent["ChatClientAgent"]
        IChatClient["IChatClient"]
    end

    ResponsesClient -->|Wrapped by| OpenAIResponseFixture
    OpenAIResponseFixture -->|Creates| ChatClientAgent
    ResponsesClient -->|Converts to MEAI| IChatClient
    ChatClientAgent -->|Uses| IChatClient
```

Sources: [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88](), [dotnet/tests/OpenAIChatCompletion.IntegrationTests/OpenAIChatCompletionFixture.cs:43-57]()

### Python Integration Architecture

Python implements OpenAI clients using a protocol-based, layered approach atop `BaseChatClient` [python/packages/openai/agent_framework_openai/_chat_client.py:40-40]():

- **RawOpenAIChatClient**: Minimal API wrapper around OpenAI SDK clients exposing core functionality without middleware [python/packages/openai/agent_framework_openai/_chat_client.py:40-123]().
- **OpenAIChatClient**: Adds framework middleware for function invocation, chat middleware, and telemetry [python/packages/openai/agent_framework_openai/_chat_client.py:48-87]().
- **OpenAIChatCompletionClient**: Specializes for the stateless Chat Completions API [python/packages/openai/agent_framework_openai/_chat_completion_client.py:22-50]().

```mermaid
graph TB
    subgraph ClientHierarchy["Client Type Hierarchy (Python)"]
        ChatClient["OpenAIChatClient"]
        ChatCompletionClient["OpenAIChatCompletionClient"]
        RawOpenAI["RawOpenAIChatClient"]
    end

    subgraph CoreLayers["Core Layers (Applied to All)"]
        ChatMiddleware["ChatMiddlewareLayer"]
        FunctionInvocation["FunctionInvocationLayer"]
        Telemetry["ChatTelemetryLayer"]
        BaseClient["BaseChatClient"]
    end

    ChatClient --> ChatMiddleware
    ChatCompletionClient --> ChatMiddleware

    ChatMiddleware --> FunctionInvocation
    FunctionInvocation --> Telemetry
    Telemetry --> BaseClient
    RawOpenAI --> BaseClient
```

Sources: [python/packages/openai/agent_framework_openai/_chat_client.py:40-87](), [python/packages/openai/agent_framework_openai/_chat_completion_client.py:22-50]()

---

## Chat Completions API

The Chat Completions API is stateless, suitable for simple request-response chat interactions without inherent conversation tracking or management.

### Python Implementation: `OpenAIChatCompletionClient`

- Converts framework `Message` objects into OpenAI's native chat completion message structures [python/packages/openai/agent_framework_openai/_chat_completion_client.py:22-45]().
- Supports web search tool integration via `WebSearchOptions` but **does not** support code interpreter, MCP, or file search tools [python/packages/openai/tests/openai/test_openai_chat_completion_client.py:115-121]().
- Uses sanitized author names to remove spaces and unsafe characters, truncated at 64 characters to comply with OpenAI validation (`_sanitize_author_name`) [python/packages/openai/agent_framework_openai/_chat_completion_client.py:147-152]().
- Allows configuring base URL via parameter or environment variable `OPENAI_BASE_URL` [python/packages/openai/agent_framework_openai/_shared.py:130-175]().

Sources: [python/packages/openai/agent_framework_openai/_chat_completion_client.py:22-152](), [python/packages/openai/tests/openai/test_openai_chat_completion_client.py:115-121]()

---

## Responses API

The Responses API adds statefulness, conversation tracking, and advanced features like reasoning models, background operations, and extended tooling.

### .NET Implementation

- Converts a `ResponsesClient` into a Framework `ChatClientAgent` via `OpenAIResponseFixture` [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]().
- Supports configuring reasoning content inclusion and stored output via `CreateResponseOptions` [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:73-88]().

Sources: [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]()

### Python Implementation: `OpenAIChatClient`

- Wraps OpenAI's Responses API using the SDK's `AsyncOpenAI` client [python/packages/openai/agent_framework_openai/_chat_client.py:88-123]().
- Supports background execution returning continuation tokens [python/packages/openai/tests/openai/test_openai_chat_client.py:108-143]().
- Supports reasoning model options with configurable effort and summary levels [python/packages/openai/agent_framework_openai/_chat_client.py:70-82]().
- Manages advanced tools such as code interpreters, file search, web search, image generation, and MCP [python/packages/openai/agent_framework_openai/_chat_client.py:114-121]().

Sources: [python/packages/openai/agent_framework_openai/_chat_client.py:40-123](), [python/packages/openai/tests/openai/test_openai_chat_client.py:108-143]()

---

## Assistants API (Persistent Agents)

The Assistants API enables managed, persistent agents backed by service-side memory and agent threads.

- Managed through client abstractions and corresponding integration test fixtures [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]().
- Agents maintain metadata, instructions, and associated vector stores [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]().

Sources: [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88]()

---

## Tool Integration

The OpenAI integration supports built-in OpenAI-hosted tools exposed through typed parameters:

| Tool | Description | Python Parameter Type |
|-------|-------------|----------------------|
| Code Interpreter | Python code execution sandbox | `CodeInterpreter` [python/packages/openai/agent_framework_openai/_chat_client.py:114-114]() |
| File Search | Search uploaded files using vector embeddings | `FileSearchToolParam` [python/packages/openai/agent_framework_openai/_chat_client.py:102-102]() |
| Web Search | Real-time web search capability | `WebSearchToolParam` [python/packages/openai/agent_framework_openai/_chat_client.py:122-122]() |
| Image Generation | Generate images from prompts using DALL-E | `ImageGeneration` [python/packages/openai/agent_framework_openai/_chat_client.py:116-116]() |
| MCP (Model Context Protocol) | Tool support using MCP extensions in Responses API | `Mcp` [python/packages/openai/agent_framework_openai/_chat_client.py:117-117]() |

Sources: [python/packages/openai/agent_framework_openai/_chat_client.py:102-122]()

---

## Session and History Management

- Ephemeral chat history and session persistence providers [python/packages/openai/tests/openai/test_openai_chat_client.py:43-48]().
- Managed session stores and file-based function approval storage [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:27-60]().

Sources: [python/packages/openai/tests/openai/test_openai_chat_client.py:43-48](), [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:27-60]()

---

# Summary Mermaid Diagrams Bridging Natural Language System Names and Code Entities

### Diagram 1: OpenAI Chat Completions API Mapping (Python)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language API Concepts"]
        ChatCompletionAPI["Chat Completions API"]
        Stateless["Stateless interaction"]
        WebSearchTool["WebSearchOptions support"]
        AuthorSanitization["Author name sanitization validation"]
    end

    subgraph CodeEntities["Code Entity Space (Python)"]
        OAIChatCompletionClient["OpenAIChatCompletionClient"]
        RawOAIChatCompletionClient["RawOpenAIChatCompletionClient"]
    end

    ChatCompletionAPI --> OAIChatCompletionClient
    Stateless --> RawOAIChatCompletionClient
    WebSearchTool --> OAIChatCompletionClient
    AuthorSanitization --> OAIChatCompletionClient
    OAIChatCompletionClient --> RawOAIChatCompletionClient
```

Sources: [python/packages/openai/agent_framework_openai/_chat_completion_client.py:22-152]()

### Diagram 2: OpenAI Responses API Mapping (Python and .NET)

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language System Names"]
        ResponsesAPI["OpenAI Responses API"]
        ReasoningModels["ReasoningOptions"]
        BackgroundMode["Background operations"]
        HostedTools["Hosted Tools"]
    end

    subgraph PythonEntities["Code Entity Space (Python)"]
        RawOpenAI["RawOpenAIChatClient"]
        OpenAIChatClient["OpenAIChatClient"]
    end

    subgraph DotNetEntities["Code Entity Space (.NET)"]
        ResponsesClient["ResponsesClient"]
        Fixture["OpenAIResponseFixture"]
        ChatClientAgent["ChatClientAgent"]
    end

    ResponsesAPI --> RawOpenAI
    ReasoningModels --> OpenAIChatClient
    BackgroundMode --> RawOpenAI
    HostedTools --> OpenAIChatClient

    ResponsesClient --> Fixture
    Fixture --> ChatClientAgent
```

Sources: [dotnet/tests/OpenAIResponse.IntegrationTests/OpenAIResponseFixture.cs:17-88](), [python/packages/openai/agent_framework_openai/_chat_client.py:40-123]()

---

