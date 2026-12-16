<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 8 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/integrations/custom_guardrail.py](litellm/integrations/custom_guardrail.py)
- [litellm/proxy/_lazy_features.py](litellm/proxy/_lazy_features.py)
- [litellm/proxy/_lazy_openapi_snapshot.json](litellm/proxy/_lazy_openapi_snapshot.json)
- [litellm/proxy/_lazy_openapi_snapshot.py](litellm/proxy/_lazy_openapi_snapshot.py)
- [litellm/proxy/common_utils/callback_utils.py](litellm/proxy/common_utils/callback_utils.py)
- [litellm/proxy/guardrails/guardrail_endpoints.py](litellm/proxy/guardrails/guardrail_endpoints.py)
- [litellm/proxy/guardrails/guardrail_helpers.py](litellm/proxy/guardrails/guardrail_helpers.py)
- [litellm/proxy/guardrails/guardrail_hooks/bedrock_guardrails.py](litellm/proxy/guardrails/guardrail_hooks/bedrock_guardrails.py)
- [litellm/proxy/guardrails/guardrail_hooks/presidio.py](litellm/proxy/guardrails/guardrail_hooks/presidio.py)
- [litellm/proxy/guardrails/guardrail_initializers.py](litellm/proxy/guardrails/guardrail_initializers.py)
- [litellm/proxy/guardrails/guardrail_registry.py](litellm/proxy/guardrails/guardrail_registry.py)
- [litellm/proxy/guardrails/init_guardrails.py](litellm/proxy/guardrails/init_guardrails.py)
- [litellm/repositories/table_repositories.py](litellm/repositories/table_repositories.py)
- [litellm/types/guardrails.py](litellm/types/guardrails.py)
- [tests/integration/configuration/test_lazy_routes_flag.py](tests/integration/configuration/test_lazy_routes_flag.py)
- [tests/unit/enterprise/proxy/management_endpoints/test_project_endpoints_prisma.py](tests/unit/enterprise/proxy/management_endpoints/test_project_endpoints_prisma.py)
- [tests/unit/proxy/auth/test_route_checks.py](tests/unit/proxy/auth/test_route_checks.py)
- [tests/unit/proxy/guardrails/test_guardrail_endpoints.py](tests/unit/proxy/guardrails/test_guardrail_endpoints.py)
- [tests/unit/proxy/guardrails/test_guardrail_helpers.py](tests/unit/proxy/guardrails/test_guardrail_helpers.py)
- [tests/unit/proxy/test__lazy_features.py](tests/unit/proxy/test__lazy_features.py)

</details>



This document covers advanced LiteLLM capabilities that extend beyond basic completion and embedding functionality. These features enable sophisticated AI workflows including tool calling, caching optimizations, access control, reasoning capabilities, provider-specific integrations, and enterprise-grade compliance. These features are designed to work seamlessly across 100+ LLM providers through a unified interface.

For fundamental SDK usage, see [Core SDK](#2). For proxy-specific concerns like budgets and rate limiting, see [LiteLLM Proxy Server](#3). For deployment-specific topics, see [Configuration and Deployment](#4). This page provides a high-level introduction and links to detailed child pages for each advanced feature.

---

## Overview of Advanced Capabilities

LiteLLM abstracts provider-specific implementations while exposing advanced capabilities where available. It enables multi-provider workflows, unified tooling, and enterprise governance.

| Feature                       | Supported Providers                               | Configuration / APIs                |
|-------------------------------|-------------------------------------------------|-----------------------------------|
| **Tool Calling & Function Integration** | OpenAI, Anthropic, Bedrock, Vertex AI, Azure   | `tools` parameter, MCP Gateway     |
| **Prompt Caching**             | Anthropic, Gemini, OpenAI, Bedrock               | `cache_control` directives         |
| **MCP Server Gateway**         | All MCP Servers (Proxy-only)                      | `mcp_servers` in config            |
| **Reasoning/Extended Thinking**| Claude 3.7+, OpenAI o1/o3, Gemini                | `reasoning_effort`, `thinking`     |
| **Structured Outputs**         | OpenAI, Anthropic, Gemini, others                 | `response_format` parameter        |
| **Assistants API & OpenAI Compatibility** | OpenAI, Azure OpenAI                     | `litellm.beta.assistants`          |
| **Guardrails & Content Safety**| All (Proxy-only)                                  | `guardrails` config, hooks         |
| **Agent-to-Agent Protocol (A2A)** | Agent Gateway with A2A routing                | Agent registry and endpoints       |
| **Vector Stores, RAG, and Search** | Multiple providers, integrated vector search | Unified Search API                 |
| **Container Files API**        | OpenAI, Azure, and others                         | Declarative endpoints for managed files |

Sources: [litellm/types/utils.py:180-199](), [model_prices_and_context_window.json:32-39]()

---

## Tool Calling and Function Integration

LiteLLM unifies tool invocation semantics across provider-specific APIs, allowing you to define tools once and invoke them transparently regardless of backend. This abstraction also supports advanced MCP server tool catalogs.

- **Basic Tool Calling:** The `tools` parameter enables defining callable tools with schema validation. During request processing, LiteLLM transforms these to the provider-specific format transparently.

- **Multi-Provider Support:** Tools are supported by OpenAI, Anthropic, Bedrock, Vertex AI, Azure, and other providers with custom transformation layers.

- **MCP (Model Context Protocol) Integration:** LiteLLM Proxy acts as an MCP Gateway, enabling LLMs to invoke externally hosted tools/resources over the MCP protocol, allowing dynamic and federated tool discovery and execution.

### Tool Call Flow Architecture

Title: Tool Call Flow from Natural Language Request to Provider Integration

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Request["Client Request with tools and tool_choice"]
    end

    subgraph "Code_Entity_Space"
        Detect["get_llm_provider()<br/>litellm/main.py"]
        
        subgraph "Transformation_Layer"
            OpenAITools["OpenAIGPT5Config<br/>litellm/llms/openai/chat/gpt_5_transformation.py"]
            AnthropicTools["AnthropicModelInfo<br/>litellm/router.py"]
            BedrockTools["BedrockModelInfo<br/>litellm/main.py"]
        end
        
        Execute["AsyncHTTPHandler.post()<br/>litellm/llms/custom_httpx/http_handler.py"]
        Normalize["ModelResponse<br/>litellm/types/utils.py"]
    end
    
    Request --> Detect
    Detect --> OpenAITools
    Detect --> AnthropicTools
    Detect --> BedrockTools
    
    OpenAITools --> Execute
    AnthropicTools --> Execute
    BedrockTools --> Execute
    
    Execute --> Normalize
```

Sources: [litellm/main.py:161-163](), [litellm/router.py:112-112](), [litellm/types/utils.py:85-86]()

For deep details, see [Tool Calling and Function Integration](#8.1).

---

## Prompt Caching

Prompt caching improves performance and cost by reusing previously handled prompt segments. LiteLLM supports both native provider prompt caching (Anthropic, Gemini, OpenAI, Bedrock) and a unified caching interface.

- Providers signal prompt cache hits/misses with token-level granularity.

- Configuration supports TTLs and explicit cache-control headers for fine control.

- The caching system also supports deployment readiness checks to prevent stale cache usage.

For details, see [Prompt Caching](#8.2).

Sources: [litellm/types/utils.py:20-23](), [litellm/types/utils.py:160-160](), [litellm/constants.py:67-74]()

---

## Object Permissions and Access Control

Enterprise deployments require fine-grained permissions on objects like MCP servers, vector stores, agents, and skills.

- Access controls are implemented in the proxy at the routing and request handling levels.

- Permissions enforce user, team, and role-based access to deployments and objects.

- The system supports raising permission ceilings and denying access based on entitlements.

For details, see [Object Permissions and Access Control](#8.3).

Sources: [litellm/router.py:148-148](), [litellm/types/utils.py:172-172]()

---

## Model Access Groups and Wildcards

To handle large-scale deployments, LiteLLM supports grouping models into access groups and model wildcard patterns.

- Access groups allow logical grouping of models for routing and permissions.

- Wildcard patterns like `openai/*` enable broad filtering or access control.

- The Router resolves incoming requests' `model_name` (group name) to specific deployments.

For details, see [Model Access Groups and Wildcards](#8.4).

Sources: [litellm/types/router.py:44-54](), [litellm/types/router.py:57-84]()

---

## Assistants API and OpenAI Compatibility

LiteLLM supports the OpenAI-compatible Assistants API enabling stateful conversational agents with file/batch endpoints.

- Importantly, it includes support for file management, batch processing, and search tool integration within assistants.

- The compatibility layer eases migration from the OpenAI SDK to LiteLLM's unified platform.

For details, see [Assistants API and OpenAI Compatibility](#8.5).

Sources: [litellm/types/utils.py:88-96](), [litellm/types/router.py:18-18]()

---

## Reasoning and Extended Thinking

Some LLMs support internal reasoning or multi-step thinking tokens before output generation (e.g. Gemini, Claude 3.7, OpenAI o1/o3).

- LiteLLM provides unified parameters like `reasoning_effort` and `thinking_level` or `thinking_budget`.

- Reasoning tokens are explicitly tracked in usage and pricing schemas.

- The reasoning system supports grids of reasoning effort and background context extraction from responses.

For details, see [Reasoning and Extended Thinking](#8.6).

Sources: [litellm/types/utils.py:81-81](), [litellm/types/utils.py:198-198](), [model_prices_and_context_window.json:16-16]()

---

## Guardrails and Content Safety

LiteLLM includes a comprehensive guardrails system for content safety and policy enforcement.

- Guardrails support various hooks for pre-call, during-call, and post-call safety checks (`GuardrailEventHooks`).

- Common integrations include Presidio PII masking, Bedrock, LakeraAI, Model Armor, Noma, content filters, and many others (`SupportedGuardrailIntegrations`).

- Custom guardrails can be registered and initialized dynamically using `GuardrailRegistry` and `init_guardrails_v2()`.

- A guardrail translation layer unifies content inspection and logging with fine-grained controls.

### Guardrails Initialization and Request Inspection Architecture

Title: Guardrail Lifecycle from Configuration to Execution Hooks

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ConfigInput["Guardrail Config YAML<br/>guardrails: guardrail_name: bedrock"]
    end

    subgraph "Code_Entity_Space"
        Init["init_guardrails_v2()<br/>litellm/proxy/guardrails/init_guardrails.py"]
        Registry["GuardrailRegistry<br/>litellm/proxy/guardrails/guardrail_registry.py"]
        
        subgraph "Hook_Handlers"
            Bedrock["BedrockGuardrail<br/>litellm/proxy/guardrails/guardrail_hooks/bedrock_guardrails.py"]
            Presidio["OPTIONAL_PresidioPIIMasking<br/>litellm/proxy/guardrails/guardrail_hooks/presidio.py"]
            Custom["CustomGuardrail<br/>litellm/integrations/custom_guardrail.py"]
        end
        
        Check["is_guardrail_intervention()<br/>litellm/integrations/custom_guardrail.py"]
    end
    
    ConfigInput --> Init
    Init --> Registry
    Registry --> Bedrock
    Registry --> Presidio
    Registry --> Custom
    Bedrock --> Check
    Presidio --> Check
```

Sources: [litellm/types/guardrails.py:101-167](), [litellm/proxy/guardrails/init_guardrails.py:20-52](), [litellm/integrations/custom_guardrail.py:93-126]()

For details, see [Guardrails and Content Safety](#8.7).

---

## A2A Protocol and Agent Gateway

LiteLLM supports Agent-to-Agent (A2A) protocol workflows to enable multi-agent orchestration.

- The A2A agent registry tracks registered agents with routes and permissions.

- LiteLLM can act as an A2A gateway, forwarding calls and managing protocol-level authentication via `/a2a/{agent_id}` endpoints defined in `litellm/proxy/_lazy_openapi_snapshot.json`.

- Complex reasoning and agentic loops happen here to facilitate extended AI workflows.

For details, see [A2A Protocol and Agent Gateway](#8.8).

Sources: [litellm/proxy/_lazy_openapi_snapshot.json:112-157](), [litellm/types/utils.py:67-67]()

---

## Vector Stores, RAG, and Search

LiteLLM provides a unified API and proxy support for vector store management and Retrieval Augmented Generation (RAG).

- Vector stores’ usage is tracked and logged with metrics and costs for various search providers.

- The ingestion pipeline supports RAG document ingestion across providers via lazy routes (`/v1/vector_stores`).

- Search tools integrate with the LLM request processing seamlessly.

For details, see [Vector Stores, RAG, and Search](#8.9).

Sources: [litellm/proxy/_lazy_features.py:128-145](), [litellm/types/utils.py:123-123]()

---

## MCP Server Gateway

The Model Context Protocol (MCP) server gateway is a key component of advanced LiteLLM enterprise deployments. It integrates external MCP servers that provide tools, context, and authorization services over a standardized API.

- The proxy manages MCP servers configured via the `mcp_servers` config section.

- MCP servers support OAuth2/BYOK/DCR authentication flows, tool discovery, and cost accounting.

- MCP integration enables dynamic semantic tool filtering and contextual tool calling with seamless LLM request fusion.

### MCP Server Gateway Architecture

Title: MCP Integration and Proxy Routing Flow

```mermaid
graph LR
    Proxy["LiteLLM Proxy Server<br/>litellm/proxy/proxy_server.py"]
    LazyFeature["LAZY_FEATURES<br/>litellm/proxy/_lazy_features.py"]
    MCPManager["MCPServerManager<br/>litellm/proxy/_experimental/mcp_server/mcp_server_manager.py"]
    ExternalMCP["External MCP Server"]

    Proxy --> LazyFeature
    LazyFeature --> MCPManager
    MCPManager --> ExternalMCP
```

Sources: [litellm/proxy/_lazy_features.py:162-167]()

For details, see [MCP Server Gateway](#8.10).

---

## Container Files API and Managed Files

LiteLLM provides a Container Files API for managing persistent file containers across providers (e.g. OpenAI, Azure).

- The declarative endpoint factory pattern allows configuring provider-specific transformations for file upload/download.

- The proxy enforces ownership and permission hooks on container file operations.

- Files (like training data, kernels, artifacts) are tracked as first-class objects with logging and UI support.

For details, see [Container Files API and Managed Files](#8.11).

Sources: [litellm/types/utils.py:93-93](), [litellm/litellm_core_utils/litellm_logging.py:120-121]()

---

# References to Child Pages for Details

- Tool Calling and Function Integration: [#8.1]()
- Prompt Caching: [#8.2]()
- Object Permissions and Access Control: [#8.3]()
- Model Access Groups and Wildcards: [#8.4]()
- Assistants API and OpenAI Compatibility: [#8.5]()
- Reasoning and Extended Thinking: [#8.6]()
- Guardrails and Content Safety: [#8.7]()
- A2A Protocol and Agent Gateway: [#8.8]()
- Vector Stores, RAG, and Search: [#8.9]()
- MCP Server Gateway: [#8.10]()
- Container Files API and Managed Files: [#8.11]()

---

