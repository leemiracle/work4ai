<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page OpenAI and Azure OpenAI Integration · fetched 2026-11-19 -->

# OpenAI and Azure OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/caching/evicted_client_closer.py](litellm/caching/evicted_client_closer.py)
- [litellm/caching/llm_caching_handler.py](litellm/caching/llm_caching_handler.py)
- [litellm/llms/azure/azure.py](litellm/llms/azure/azure.py)
- [litellm/llms/azure/batches/handler.py](litellm/llms/azure/batches/handler.py)
- [litellm/llms/azure/chat/gpt_reasoning_transformation.py](litellm/llms/azure/chat/gpt_reasoning_transformation.py)
- [litellm/llms/azure/chat/o_series_handler.py](litellm/llms/azure/chat/o_series_handler.py)
- [litellm/llms/azure/common_utils.py](litellm/llms/azure/common_utils.py)
- [litellm/llms/azure/completion/handler.py](litellm/llms/azure/completion/handler.py)
- [litellm/llms/azure/files/handler.py](litellm/llms/azure/files/handler.py)
- [litellm/llms/azure_ai/chat/transformation.py](litellm/llms/azure_ai/chat/transformation.py)
- [litellm/llms/chatgpt/chat/transformation.py](litellm/llms/chatgpt/chat/transformation.py)
- [litellm/llms/openai/chat/gpt_reasoning_transformation.py](litellm/llms/openai/chat/gpt_reasoning_transformation.py)
- [litellm/llms/openai/common_utils.py](litellm/llms/openai/common_utils.py)
- [litellm/llms/openai/openai.py](litellm/llms/openai/openai.py)
- [litellm/llms/searchapi/__init__.py](litellm/llms/searchapi/__init__.py)
- [litellm/llms/searchapi/search/__init__.py](litellm/llms/searchapi/search/__init__.py)
- [litellm/llms/searchapi/search/transformation.py](litellm/llms/searchapi/search/transformation.py)
- [tests/e2e/llm_translation/test_messages_beta_headers_e2e.py](tests/e2e/llm_translation/test_messages_beta_headers_e2e.py)
- [tests/integration/authorization/test_responses_lifecycle_during_call_guardrail.py](tests/integration/authorization/test_responses_lifecycle_during_call_guardrail.py)
- [tests/integration/messages_endpoint/providers/anthropic/test_anthropic_safeguards_beta_wire.py](tests/integration/messages_endpoint/providers/anthropic/test_anthropic_safeguards_beta_wire.py)
- [tests/integration/providers/test_azure_ai_claude_messages_wire.py](tests/integration/providers/test_azure_ai_claude_messages_wire.py)
- [tests/integration/providers/test_responses_minted_reasoning_replay_chaos.py](tests/integration/providers/test_responses_minted_reasoning_replay_chaos.py)
- [tests/integration/providers/test_vertex_anthropic_inline_tools_beta_wire.py](tests/integration/providers/test_vertex_anthropic_inline_tools_beta_wire.py)
- [tests/unit/llms/azure/test_azure_common_utils.py](tests/unit/llms/azure/test_azure_common_utils.py)
- [tests/unit/llms/azure_ai/chat/test_azure_ai_transformation.py](tests/unit/llms/azure_ai/chat/test_azure_ai_transformation.py)
- [tests/unit/llms/azure_ai/rerank/test_azure_ai_rerank_transformation.py](tests/unit/llms/azure_ai/rerank/test_azure_ai_rerank_transformation.py)
- [tests/unit/llms/gemini/test_gemini_client_setup.py](tests/unit/llms/gemini/test_gemini_client_setup.py)
- [tests/unit/llms/openai/test_openai.py](tests/unit/llms/openai/test_openai.py)
- [tests/unit/proxy/guardrails/guardrail_hooks/unified_guardrails/test_unified_guardrail.py](tests/unit/proxy/guardrails/guardrail_hooks/unified_guardrails/test_unified_guardrail.py)
- [tests/unit/test_cerebras_llama_model_metadata.py](tests/unit/test_cerebras_llama_model_metadata.py)
- [tests/unit/types/test_utils.py](tests/unit/types/test_utils.py)

</details>



This page documents the technical implementation of OpenAI and Azure OpenAI integrations within LiteLLM. It covers dual-mode client handling, specialized model transformation configurations for GPT-4, GPT-5, and O-series models, Azure-specific authentication flows (including Microsoft Entra ID and OIDC), Azure AI Foundry endpoints, batch processing handlers, and the compatibility and normalization layer.

## Purpose and Scope

LiteLLM provides a unified inference interface for OpenAI and Azure OpenAI by abstracting provider-specific client initialization, parameter mapping, and response parsing. While both providers share a common OpenAPI specification foundation, LiteLLM handles divergent authentication protocols, specialized routing hosts (`.services.ai.azure.com` vs. `.openai.azure.com`), model-specific token limits, and error mapping [litellm/llms/openai/openai.py:132-173](), [litellm/llms/azure/common_utils.py:44-70]().

---

## OpenAI Integration and GPT Model Transformations

LiteLLM wraps the official `openai` Python SDK (`OpenAI` and `AsyncOpenAI`) to provide unified logging, cost calculation, and exception translation [litellm/llms/openai/openai.py:14-16](). 

### Configuration Classes and Parameter Mapping

Model behavior and payload construction are governed by specialized configuration classes defined in the OpenAI module:

*   `OpenAIConfig`: Handles standard parameter validation for GPT-3.5 and GPT-4 models, mapping parameters such as `temperature`, `top_p`, `frequency_penalty`, and `presence_penalty` [litellm/llms/openai/openai.py:132-173]().
*   `OpenAIGPT5Config`: Manages GPT-5 and reasoning model constraints, transforming legacy parameters like `max_tokens` into `max_completion_tokens` [litellm/llms/openai/openai.py:60-65]().
*   `OpenAIOSeriesConfig`: Manages o-series (o1, o3) model requirements, including system message translation and reasoning token budget allocations [litellm/llms/openai/openai.py:66-66]().

### Diagram: Natural Language to Code Entity Mapping for OpenAI Requests

```mermaid
graph TD
    UserRequest[""User OpenAI Completion Request""] --> LiteLLMCompletion[""litellm.completion() / acompletion() <br/>litellm/utils.py""]
    
    subgraph CodeEntitySpace_OpenAI_Configs
        LiteLLMCompletion --> ModelDetect[""Provider Detection <br/>litellm/utils.py""]
        ModelDetect -->|Model gpt-4*| GPTConfig[""OpenAIConfig <br/>litellm/llms/openai/openai.py""]
        ModelDetect -->|Model gpt-5*| GPT5Config[""OpenAIGPT5Config <br/>litellm/llms/openai/chat/gpt_reasoning_transformation.py""]
        ModelDetect -->|Model o1* / o3*| OSeriesConfig[""OpenAIOSeriesConfig <br/>litellm/llms/openai/chat/o_series_transformation.py""]
    end

    subgraph CodeEntitySpace_OpenAI_Clients
        GPTConfig --> OpenAIClient[""openai.OpenAI / AsyncOpenAI <br/>litellm/llms/openai/openai.py""]
        GPT5Config --> OpenAIClient
        OSeriesConfig --> OpenAIClient
    end

    OpenAIClient --> StreamWrapper[""CustomStreamWrapper <br/>litellm/utils.py""]
    StreamWrapper --> StandardResponse[""Standardized ModelResponse""]
```
**Sources:** [litellm/llms/openai/openai.py:14-173](), [litellm/llms/azure/azure.py:34-38]()

Sources: [litellm/llms/openai/openai.py:14-173]()

---

## Azure OpenAI and Azure AI Foundry Integrations

Azure OpenAI and Azure AI Foundry (`azure_ai`) extend the base OpenAI integration with enterprise authentication mechanisms, custom base URL construction, and deployment-specific path requirements [litellm/llms/azure/azure.py:48-56]().

### Core Handlers

*   `AzureChatCompletion`: Handles chat completion requests (`completion()` and `acompletion()`) using `AzureOpenAI` and `AsyncAzureOpenAI` client instances [litellm/llms/azure/azure.py:147-197]().
*   `AzureTextCompletion`: Manages legacy text completion endpoints via `AzureTextCompletion.completion()` in `litellm/llms/azure/completion/handler.py` [litellm/llms/azure/completion/handler.py:18-32]().
*   `AzureBatchesAPI`: Implements batch processing operations (`create_batch()`, `retrieve_batch()`, `cancel_batch()`, and `list_batches()`) mapped to Azure SDK batch endpoints [litellm/llms/azure/batches/handler.py:22-176]().

### Diagram: Azure Client Routing and Execution Lifecycle

```mermaid
graph TD
    AzureCall[""Azure Chat Completion Request""] --> AzureChatComp[""AzureChatCompletion <br/>litellm/llms/azure/azure.py""]
    
    subgraph CodeEntitySpace_Azure_Client_Init
        AzureChatComp --> InitClient[""initialize_azure_sdk_client() <br/>litellm/llms/azure/common_utils.py""]
        InitClient --> CheckAuth[""resolve_openai_workload_identity_config() <br/>litellm/llms/openai/workload_identity.py""]
        CheckAuth -->|API Key| KeyHeader[""api-key Header Set""]
        CheckAuth -->|Entra ID| BearerToken[""Azure AD Token Provider""]
    end

    subgraph CodeEntitySpace_Azure_Execution
        KeyHeader --> SyncClient[""AzureOpenAI / AsyncAzureOpenAI <br/>openai/__init__.py""]
        BearerToken --> SyncClient
        SyncClient --> RawResponse[""with_raw_response.create() <br/>litellm/llms/azure/azure.py""]
    end

    RawResponse --> Normalizer[""convert_to_model_response_object() <br/>litellm/utils.py""]
    Normalizer --> FinalResp[""Standardized ModelResponse""]
```
**Sources:** [litellm/llms/azure/azure.py:147-197](), [litellm/llms/azure/common_utils.py:104-157]()

Sources: [litellm/llms/azure/azure.py:147-197](), [litellm/llms/azure/common_utils.py:1-211]()

---

## Authentication Mechanisms

Azure integrations support multiple authentication paths to accommodate enterprise security models:

1.  **Static API Key:** Passed directly via the `api-key` header for Azure OpenAI v1 deployments [litellm/llms/azure/completion/handler.py:22-30]().
2.  **Microsoft Entra ID (Azure AD):** Resolved using `get_azure_ad_token_from_entra_id()`, supporting client credentials (`tenant_id`, `client_id`, `client_secret`), managed identities, and pre-fetched tokens [litellm/llms/azure/common_utils.py:104-157]().
3.  **OIDC and Username/Password:** Managed through helper functions `get_azure_ad_token_from_oidc()` and `get_azure_ad_token_from_username_password()` [litellm/llms/azure/common_utils.py:160-210]().
4.  **Token Providers:** Dynamically evaluated callables supplied via `azure_ad_token_provider` [litellm/llms/azure/common_utils.py:51-62]().

Entra ID token rejections are captured by `EntraRejectionError` and translated into standard authentication error responses [litellm/llms/azure/common_utils.py:92-150]().

Sources: [litellm/llms/azure/common_utils.py:25-186]()

---

## Compatibility Layer, Normalization, and Error Handling

LiteLLM normalizes responses, headers, and errors across OpenAI and Azure endpoints to present a consistent SDK interface.

*   **Header Normalization:** Azure-specific response headers (such as rate limit metrics) are processed and structured into hidden parameter payloads via `set_provider_response_headers_in_hidden_params` [litellm/llms/litellm_core_utils/core_helpers.py:38-38]().
*   **Token Limit Handling:** Output token limit errors (`BadRequestError`) from Azure or OpenAI are intercepted by `is_output_token_limit_error()` and transformed into valid truncated completion responses via `build_output_token_limit_response()` [litellm/llms/azure/azure.py:169-177]().
*   **Exception Mapping:** Upstream API failures raise specialized wrapper exceptions (`OpenAIError`, `AzureOpenAIError`, `EntraRejectionError`) preserving status codes, request objects, and response bodies [litellm/llms/openai/common_utils.py:164-187](), [litellm/llms/azure/common_utils.py:72-90]().

Sources: [litellm/llms/openai/common_utils.py:164-187](), [litellm/llms/azure/common_utils.py:72-90](), [litellm/llms/azure/azure.py:169-177]()

---

## Client Caching and Eviction Management

To prevent resource leaks and event loop closure errors when instantiating high-frequency OpenAI and Azure HTTP clients, LiteLLM implements `LLMClientCache` [litellm/caching/llm_caching_handler.py:11-23]().

*   **Event Loop Binding:** Cache keys incorporate running event loop identifiers to prevent cross-loop client reuse [litellm/caching/llm_caching_handler.py:45-51]().
*   **Evicted Client Closer:** Evicted SDK clients and their underlying TCP connections are managed by `EvictedClientCloser` to ensure active requests complete before client teardown [litellm/caching/llm_caching_handler.py:11-44]().

Sources: [litellm/caching/llm_caching_handler.py:11-77]()

---

