<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Azure OpenAI Integration · fetched 2026-11-19 -->

# Azure OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

This page documents the Azure OpenAI Service integration in the Agent Framework. Azure OpenAI Service provides enterprise-grade access to OpenAI models hosted on Microsoft Azure infrastructure with enhanced security, compliance, and regional availability features.

**Scope clarification:**
- For standard OpenAI API integration, see [OpenAI Integration (3.2.1)](3.2.1).
- For Azure AI Foundry (Agents API v1/v2) integration, see [Azure AI Foundry Integration (3.2.3)](3.2.3).
- This page focuses on Azure-hosted OpenAI models (Chat Completions, Responses API, and Embeddings) accessed via Azure OpenAI Service endpoints.

Sources: 
- [python/packages/openai/agent_framework_openai/_shared.py:1-175]()
- [python/packages/openai/agent_framework_openai/_chat_client.py:1-208]()
- [python/packages/openai/agent_framework_openai/_chat_completion_client.py:1-136]()

## Architecture Overview

Azure OpenAI integration is layered as a specialized extension over the base OpenAI implementations, supporting configuration via explicit parameters, environment variables (`AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_API_VERSION`), and Azure `TokenCredential` instances [python/packages/openai/agent_framework_openai/_shared.py:1-175](), [python/packages/openai/tests/openai/test_openai_chat_client.py:157-182]().

- In **Python**, this involves configuring specialized clients (`OpenAIChatCompletionClient`, `OpenAIChatClient`) with Azure-specific settings and custom API versions, handling client creation via `load_openai_service_settings` [python/packages/openai/agent_framework_openai/_shared.py:133]() and `AsyncAzureOpenAI` [python/packages/openai/agent_framework_openai/_chat_client.py:88]().
- In **.NET**, extension methods bridge Azure SDKs (`OpenAI.Responses`, `Microsoft.Extensions.AI`) with the Microsoft Agent Framework abstractions.

### Diagram: Natural Language to Code Entity Mapping for Azure OpenAI Service Configuration

```mermaid
graph TB
    subgraph "Natural Language Space"
        ServiceEndpoint["Azure OpenAI Service Endpoint"]
        TokenAuth["Azure Active Directory Token Authentication"]
        ModelDeployment["Model Deployment Name"]
    end

    subgraph "Code Entity Space Python"
        LoadSettings["load_openai_service_settings"]
        AzureClient["AsyncAzureOpenAI"]
        ChatClient["OpenAIChatCompletionClient"]
        ChatClientResponses["OpenAIChatClient"]
    end

    ServiceEndpoint --> LoadSettings
    TokenAuth --> AzureClient
    ModelDeployment --> ChatClient
    LoadSettings --> AzureClient
    AzureClient --> ChatClient
    AzureClient --> ChatClientResponses
```

This diagram bridges natural language configuration concepts to their underlying Python code entities (`load_openai_service_settings`, `AsyncAzureOpenAI`, `OpenAIChatCompletionClient`, and `OpenAIChatClient`).

Sources:  
- [python/packages/openai/agent_framework_openai/_shared.py:1-175]()  
- [python/packages/openai/agent_framework_openai/_chat_client.py:88-135]()  
- [python/packages/openai/agent_framework_openai/_chat_completion_client.py:51-76]()

## Service Configuration and API Versions

Azure OpenAI integration requires explicit or auto-detected configuration of service endpoint URLs, deployment names, and API versions.

### Service Settings and Client Initialization

- In Python, `load_openai_service_settings` inspects ambient environment variables such as `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, and `AZURE_OPENAI_API_VERSION` to configure `AsyncAzureOpenAI` instances [python/packages/openai/agent_framework_openai/_shared.py:133](), [python/packages/openai/agent_framework_openai/_chat_client.py:88]().
- Authentication supports both direct API keys (`api-key` header) and token credentials via `AsyncTokenCredential` (`Authorization: Bearer <token>`) [python/packages/openai/tests/openai/test_openai_chat_client.py:157-182]().
- When an explicit credential or Azure endpoint is provided, OpenAI-specific organization and project metadata headers are suppressed to ensure compatibility with Azure gateway routing [python/packages/openai/agent_framework_openai/_shared.py:33]().

Sources:  
- [python/packages/openai/agent_framework_openai/_shared.py:1-175]()  
- [python/packages/openai/agent_framework_openai/_chat_client.py:88-135]()  
- [python/packages/openai/tests/openai/test_openai_chat_client.py:157-182]()

## Azure-Specific Tool Support

The framework integrates Azure-hosted tools and client-provided function tools, allowing agents to execute operations safely within enterprise governance boundaries.

### Diagram: Natural Language to Code Entity Mapping for Azure Tooling & Responses API

```mermaid
graph TB
    subgraph "Natural Language Space"
        WebSearch["Web Search Tool Support"]
        CodeInterpreter["Code Interpreter Integration"]
        FunctionCalling["Custom Function Execution"]
    end

    subgraph "Code Entity Space Python"
        OpenAIRespClient["OpenAIChatClient"]
        RawOpenAIClient["RawOpenAIChatClient"]
        FuncToolClass["FunctionTool"]
    end

    WebSearch --> OpenAIRespClient
    CodeInterpreter --> OpenAIRespClient
    FunctionCalling --> RawOpenAIClient
    FunctionCalling --> FuncToolClass
```

This diagram illustrates how capabilities like web search, code interpreter, and custom functions map to `OpenAIChatClient`, `RawOpenAIChatClient`, and `FunctionTool` implementations.

Sources:  
- [python/packages/openai/agent_framework_openai/_chat_client.py:51-122]()  
- [python/packages/openai/tests/openai/test_openai_chat_client.py:21-42]()

### Tool Invocation and Session Management

- Client-provided function tools are processed through `FunctionInvocationLayer` and normalized via `normalize_tools` [python/packages/openai/agent_framework_openai/_chat_client.py:59]().
- Multi-turn conversations track state across turns using continuation tokens or session references (`previous_response_id`) handled within `OpenAIChatClient` [python/packages/openai/tests/openai/test_openai_chat_client.py:116-144]().

Sources:  
- [python/packages/openai/agent_framework_openai/_chat_client.py:48-61]()  
- [python/packages/openai/tests/openai/test_openai_chat_client.py:116-144]()

## API and Client Extensions

Both .NET and Python packages provide extension mechanisms for client customization, telemetry integration, and multi-turn session persistence.

- **Session Continuity**: Multi-turn conversations track state using service-managed identifiers while rejecting native continuation aliases when agent-triggered compaction is active [python/packages/openai/tests/openai/test_openai_chat_client.py:116-144]().
- **Telemetry Provider Mapping**: Azure-backed clients integrate with OpenTelemetry layers like `ChatTelemetryLayer` to capture metrics and traces under designated provider namespaces [python/packages/openai/agent_framework_openai/_chat_client.py:87]().

Sources:  
- [python/packages/openai/agent_framework_openai/_chat_client.py:87]()  
- [python/packages/openai/tests/openai/test_openai_chat_client.py:116-144]()

---

## Summary Table

| Feature | Python Implementation | .NET Implementation |
|---------|-----------------------|---------------------|
| Service Endpoint Configuration | `load_openai_service_settings` / `AZURE_OPENAI_ENDPOINT` | `OpenAIClient` / Azure Service Endpoints |
| Authentication Modes | API Key (`api-key`) or `AsyncTokenCredential` | TokenCredential & API Key credentials |
| Responses API & Chat Completions | `OpenAIChatCompletionClient`, `OpenAIChatClient` | `OpenAIResponses` & `IChatClient` extensions |
| Tool Support | Decorated functions (`@tool`), `FunctionTool` | Client function tools & `OpenAIResponsesMapOptions` |
| Session Management | `AgentSession`, `InMemoryHistoryProvider` | `AgentSessionStore` / `InMemoryAgentSessionStore` |
| Telemetry Provider | `ChatTelemetryLayer`, OpenTelemetry integration | Standard .NET Activity & OpenTelemetry |

Sources:  
- [python/packages/openai/agent_framework_openai/_shared.py:1-175]()  
- [python/packages/openai/agent_framework_openai/_chat_client.py:40-135]()  
- [python/packages/openai/agent_framework_openai/_chat_completion_client.py:22-76]()  
- [python/packages/openai/tests/openai/test_openai_chat_client.py:157-182]()

---

