<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Azure AI Foundry Integration · fetched 2026-11-19 -->

# Azure AI Foundry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotnet/global.json](dotnet/global.json)
- [dotnet/samples/04-hosting/FoundryHostedAgents/responses/Using-Samples/SessionFilesClient/SessionFilesClient.csproj](dotnet/samples/04-hosting/FoundryHostedAgents/responses/Using-Samples/SessionFilesClient/SessionFilesClient.csproj)
- [dotnet/samples/04-hosting/FoundryHostedAgents/responses/Using-Samples/SimpleAgent/SimpleAgent.csproj](dotnet/samples/04-hosting/FoundryHostedAgents/responses/Using-Samples/SimpleAgent/SimpleAgent.csproj)
- [dotnet/src/Microsoft.Agents.AI.Foundry.Hosting/HostedAgentUserAgentPolicy.cs](dotnet/src/Microsoft.Agents.AI.Foundry.Hosting/HostedAgentUserAgentPolicy.cs)
- [dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeaderValidation.cs](dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeaderValidation.cs)
- [dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeadersAgent.cs](dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeadersAgent.cs)
- [dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeadersExtensions.cs](dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeadersExtensions.cs)
- [dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeadersPolicy.cs](dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeadersPolicy.cs)
- [dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeadersScope.cs](dotnet/src/Microsoft.Agents.AI.Foundry/ClientHeadersScope.cs)
- [dotnet/src/Microsoft.Agents.AI/ChatClient/DeferredOpenTelemetryChatClient.cs](dotnet/src/Microsoft.Agents.AI/ChatClient/DeferredOpenTelemetryChatClient.cs)
- [dotnet/src/Microsoft.Agents.AI/OpenTelemetryAgent.cs](dotnet/src/Microsoft.Agents.AI/OpenTelemetryAgent.cs)
- [dotnet/src/Microsoft.Agents.AI/OpenTelemetryConsts.cs](dotnet/src/Microsoft.Agents.AI/OpenTelemetryConsts.cs)
- [dotnet/src/Shared/Http/HttpHeaderValidation.cs](dotnet/src/Shared/Http/HttpHeaderValidation.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/HostedOutboundUserAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.Hosting.UnitTests/HostedOutboundUserAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.UnitTests/ClientHeadersExtensionsTests.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.UnitTests/ClientHeadersExtensionsTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.UnitTests/FoundryAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.Foundry.UnitTests/FoundryAgentTests.cs)
- [dotnet/tests/Microsoft.Agents.AI.Foundry.UnitTests/Microsoft.Agents.AI.Foundry.UnitTests.csproj](dotnet/tests/Microsoft.Agents.AI.Foundry.UnitTests/Microsoft.Agents.AI.Foundry.UnitTests.csproj)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/OpenTelemetryAgentTests.cs](dotnet/tests/Microsoft.Agents.AI.UnitTests/OpenTelemetryAgentTests.cs)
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
This document details the integration between the Microsoft Agent Framework and **Azure AI Foundry** (formerly Azure AI Projects). Azure AI Foundry provides a managed service for deploying and running AI agents with built-in tools, versioning, and enterprise features through the **Azure AI Agent Service**, exposing capabilities via the **Foundry Agents API** and an OpenAI-compatible **Responses API**. 

This integration layer maps core abstractions such as `Agent`, `ChatClient`, `AgentSession`, and tools (`FunctionTool`, hosted tools) onto the `azure-ai-projects` SDK, enabling agent hosting, message transformation, citation enhancement, and memory integration.

Sources: [python/packages/foundry/README.md:1-10](), [python/packages/foundry/agent_framework_foundry/_chat_client.py:151-170]()

---

## Architecture Overview

The Azure AI Foundry integration bridges the Microsoft Agent Framework core abstractions with the underlying Azure AI project clients and remote endpoints.

### Diagram: Client and Service Architecture (Natural Language Space to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAgent[""Foundry Agent Service""]
        ProjectClient[""Azure AI Project Endpoint""]
    end

    subgraph "CodeEntitySpace"
        FoundryChatClient["FoundryChatClient"]
        RawFoundryChatClient["RawFoundryChatClient"]
        AIProjectClient["AIProjectClient"]
        RawFoundryAgent["RawFoundryAgent"]
        FoundryAgentPy["FoundryAgent"]
    end
    
    UserAgent -->|delegates to| ProjectClient
    FoundryChatClient -->|inherits| RawFoundryChatClient
    RawFoundryChatClient -->|instantiates| AIProjectClient
    AIProjectClient -->|calls endpoint| ProjectClient
    FoundryAgentPy -->|uses| RawFoundryAgent
    RawFoundryAgent -->|invokes API| AIProjectClient
```

Sources: [python/packages/foundry/agent_framework_foundry/_chat_client.py:151-190](), [python/packages/foundry/agent_framework_foundry/_agent.py:158-175]()

---

## Python Client Implementation

### RawFoundryChatClient and FoundryChatClient

`RawFoundryChatClient` extends `RawOpenAIChatClient` to target the Azure AI Foundry project endpoint. It initializes an `AIProjectClient` from `azure.ai.projects.aio` and obtains an OpenAI-compatible client for requests.

- **Initialization**: Resolves configuration from environment variables `FOUNDRY_MODEL` and `FOUNDRY_PROJECT_ENDPOINT`, or explicit arguments [python/packages/foundry/agent_framework_foundry/_chat_client.py:173-188]().
- **Telemetry**: Integrates `FeatureUsagePolicy` to track usage via `FeatureIndex.FOUNDRY_CHAT_CLIENT` [python/packages/foundry/agent_framework_foundry/_chat_client.py:171-171](), [python/packages/foundry/tests/foundry/test_foundry_chat_client.py:143-145]().
- **FoundryChatClient**: Builds upon `RawFoundryChatClient` by adding the `FunctionInvocationLayer` and `ChatTelemetryLayer` for full middleware support [python/packages/foundry/agent_framework_foundry/_chat_client.py:10-25]().

### Diagram: Python Client Inheritance Hierarchy

```mermaid
classDiagram
    class BaseChatClient {
    }
    class RawOpenAIChatClient {
    }
    class RawFoundryChatClient {
        +ClassVar[str] OTEL_PROVIDER_NAME
        +ClassVar[bool] SUPPORTS_RICH_FUNCTION_OUTPUT
    }
    class FoundryChatClient {
    }
    
    BaseChatClient <|-- RawOpenAIChatClient
    RawOpenAIChatClient <|-- RawFoundryChatClient
    RawFoundryChatClient <|-- FoundryChatClient
```

Sources: [python/packages/foundry/agent_framework_foundry/_chat_client.py:151-172]()

---

## FoundryAgent Integration

`FoundryAgent` connects to pre-configured PromptAgents or HostedAgents in Foundry via the Responses API. 

- **Session Continuity**: Stores and retrieves the hosted agent session identifier using `AgentSession.state[FOUNDRY_HOSTED_AGENT_SESSION_ID_KEY]` [python/packages/foundry/agent_framework_foundry/_agent.py:44-44]().
- **Tool Ownership**: Supplied `tools` serve as local Python function declarations matching remote capabilities; the remote agent retains ownership of tool execution and policy [python/packages/foundry/README.md:11-23]().

Sources: [python/packages/foundry/agent_framework_foundry/_agent.py:3-179](), [python/packages/foundry/README.md:11-23]()

---

## Responses API, Message Transformation, and Citation Enhancement

The integration leverages the OpenAI-compatible Responses API for streaming events, tool calls, and structured outputs, performing necessary transformations for citations and reasoning items.

- **File ID Resolution**: `resolve_file_ids()` maps string IDs or hosted file content objects to formats accepted by code interpreters [python/packages/foundry/agent_framework_foundry/_chat_client.py:114-138]().
- **Reasoning Replay**: Manages provider-native reasoning items via internal keys like `_FOUNDRY_REASONING_REPLAY_ITEM_KEY` to preserve reasoning state across conversational turns [python/packages/foundry/agent_framework_foundry/_chat_client.py:88-97]().
- **Citation Enhancement**: Extracts container file citations from function results and handles annotations during response streaming using utilities like `_container_file_citations_from_function_result` [python/packages/foundry_hosting/agent_framework_foundry/_responses.py:101-101]().

### Diagram: Message Transformation and Citation Flow (Natural Language Space to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RemoteResponse[""Remote AI Service Response""]
        CitationData[""Container File Citations""]
    end

    subgraph "CodeEntitySpace"
        ResolveFileIds["resolve_file_ids"]
        ContainerCitationFunc["_container_file_citations_from_function_result"]
        ItemToMessage["_item_to_message"]
        ResponsesHostServer["ResponsesHostServer"]
    end
    
    RemoteResponse -->|received by| ResponsesHostServer
    ResponsesHostServer -->|parses items via| ItemToMessage
    ItemToMessage -->|transforms data| ResolveFileIds
    CitationData -->|processed by| ContainerCitationFunc
```

Sources: [python/packages/foundry/agent_framework_foundry/_chat_client.py:114-138](), [python/packages/foundry_hosting/agent_framework_foundry/_responses.py:101-106]()

---

## Hosted Tools and Toolbox Integration

Foundry projects bundle hosted tools into versioned toolboxes or expose them directly via specialized parameter classes.

### Supported Hosted Tool Parameters

| Python Class / Parameter | Description | Azure SDK Mapping |
| :--- | :--- | :--- |
| `CodeInterpreterTool` | Containerized Python execution | `AutoCodeInterpreterToolParam` [python/packages/foundry/agent_framework_foundry/_chat_client.py:29-41]() |
| `ProjectsFileSearchTool` | RAG search over project files | `ProjectsFileSearchTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:54-54]() |
| `WebSearchTool` | Bing-powered web grounding | `WebSearchTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:51-51]() |
| `ImageGenTool` | DALL-E image generation | `ImageGenTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:44-44]() |
| `FoundryMCPTool` | Model Context Protocol integration | `FoundryMCPTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:55-55]() |

Sources: [python/packages/foundry/agent_framework_foundry/_chat_client.py:26-58](), [python/packages/foundry/README.md:110-140]()

---

## Memory and Session Integration

Foundry integration integrates closely with session state stores and memory providers to persist state and history across execution runs.

- **State Persistence**: Uses session state bags and store providers like `FoundryAgentSessionStore` and `CheckpointStoreProvider` to maintain isolation and conflict detection [python/packages/foundry_hosting/agent_framework_foundry/_state_store.py:114-118]().
- **Memory Search Tools**: Incorporates memory search configurations (`MemorySearchPreviewTool`) to enable context retrieval directly from project memory endpoints [python/packages/foundry/agent_framework_foundry/_chat_client.py:47-47]().

Sources: [python/packages/foundry/agent_framework_foundry/_chat_client.py:47-47](), [python/packages/foundry_hosting/agent_framework_foundry/_state_store.py:113-118]()

---

## .NET Implementation

The .NET integration is delivered through the `Microsoft.Agents.AI.Foundry` package [dotnet/tests/Microsoft.Agents.AI.Foundry.UnitTests/Microsoft.Agents.AI.Foundry.UnitTests.csproj:19-19]().

- **FoundryAgent (.NET)**: Connects to pre-configured agents using `AIProjectClient` from the `Azure.AI.Projects` namespace [dotnet/tests/Microsoft.Agents.AI.Foundry.UnitTests/Microsoft.Agents.AI.Foundry.UnitTests.csproj:11-11]().
- **Session Management**: Uses policies such as `HostedSessionIdCapturePolicy` and scopes like `HostedSessionIdCaptureScope` to capture and persist session identifiers across service calls.

Sources: [dotnet/src/Microsoft.Agents.AI.Foundry/FoundryAgent.cs:1-132](), [dotnet/src/Microsoft.Agents.AI.Foundry/HostedSessionIdCapturePolicy.cs]()

---

