<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Provider Detection and Model Configuration · fetched 2026-11-13 -->

# Provider Detection and Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/__init__.py](litellm/__init__.py)
- [litellm/constants.py](litellm/constants.py)
- [litellm/cost_calculator.py](litellm/cost_calculator.py)
- [litellm/litellm_core_utils/get_llm_provider_logic.py](litellm/litellm_core_utils/get_llm_provider_logic.py)
- [litellm/litellm_core_utils/get_supported_openai_params.py](litellm/litellm_core_utils/get_supported_openai_params.py)
- [litellm/litellm_core_utils/litellm_logging.py](litellm/litellm_core_utils/litellm_logging.py)
- [litellm/litellm_core_utils/llm_cost_calc/utils.py](litellm/litellm_core_utils/llm_cost_calc/utils.py)
- [litellm/litellm_core_utils/routing_common_utils.py](litellm/litellm_core_utils/routing_common_utils.py)
- [litellm/llms/openai_like/providers.json](litellm/llms/openai_like/providers.json)
- [litellm/main.py](litellm/main.py)
- [litellm/model_prices_and_context_window_backup.json](litellm/model_prices_and_context_window_backup.json)
- [litellm/provider_endpoints_support_backup.json](litellm/provider_endpoints_support_backup.json)
- [litellm/proxy/_new_secret_config.yaml](litellm/proxy/_new_secret_config.yaml)
- [litellm/proxy/_types.py](litellm/proxy/_types.py)
- [litellm/proxy/auth/model_checks.py](litellm/proxy/auth/model_checks.py)
- [litellm/proxy/common_request_processing.py](litellm/proxy/common_request_processing.py)
- [litellm/proxy/litellm_pre_call_utils.py](litellm/proxy/litellm_pre_call_utils.py)
- [litellm/proxy/proxy_server.py](litellm/proxy/proxy_server.py)
- [litellm/proxy/public_endpoints/provider_create_fields.json](litellm/proxy/public_endpoints/provider_create_fields.json)
- [litellm/proxy/schema.prisma](litellm/proxy/schema.prisma)
- [litellm/proxy/utils.py](litellm/proxy/utils.py)
- [litellm/router.py](litellm/router.py)
- [litellm/router_rust/surface/indexes.py](litellm/router_rust/surface/indexes.py)
- [litellm/types/router.py](litellm/types/router.py)
- [litellm/types/utils.py](litellm/types/utils.py)
- [litellm/utils.py](litellm/utils.py)
- [model_prices_and_context_window.json](model_prices_and_context_window.json)
- [provider_endpoints_support.json](provider_endpoints_support.json)
- [pyproject.toml](pyproject.toml)
- [tests/code_coverage_tests/check_licenses.py](tests/code_coverage_tests/check_licenses.py)
- [tests/code_coverage_tests/liccheck.ini](tests/code_coverage_tests/liccheck.ini)
- [tests/code_coverage_tests/license_cache.json](tests/code_coverage_tests/license_cache.json)
- [tests/unit/litellm_core_utils/llm_cost_calc/test_llm_cost_calc_utils.py](tests/unit/litellm_core_utils/llm_cost_calc/test_llm_cost_calc_utils.py)
- [tests/unit/litellm_core_utils/test_litellm_logging.py](tests/unit/litellm_core_utils/test_litellm_logging.py)
- [tests/unit/proxy/auth/test_model_checks.py](tests/unit/proxy/auth/test_model_checks.py)
- [tests/unit/proxy/conftest.py](tests/unit/proxy/conftest.py)
- [tests/unit/proxy/proxy_server/test_routes_model_info.py](tests/unit/proxy/proxy_server/test_routes_model_info.py)
- [tests/unit/proxy/test_common_request_processing.py](tests/unit/proxy/test_common_request_processing.py)
- [tests/unit/proxy/test_litellm_pre_call_utils.py](tests/unit/proxy/test_litellm_pre_call_utils.py)
- [tests/unit/proxy/test_zero_cost_model_budget_bypass.py](tests/unit/proxy/test_zero_cost_model_budget_bypass.py)
- [tests/unit/proxy/utils/helpers/test_model_access.py](tests/unit/proxy/utils/helpers/test_model_access.py)
- [tests/unit/router_utils/test_router_utils_common_utils.py](tests/unit/router_utils/test_router_utils_common_utils.py)
- [tests/unit/test_cost_calculator.py](tests/unit/test_cost_calculator.py)
- [tests/unit/test_utils.py](tests/unit/test_utils.py)
- [uv.lock](uv.lock)

</details>



This page details how LiteLLM detects providers from model names, handles model routing prefixes, resolves provider-specific configurations, and manages the model catalog (`model_prices_and_context_window.json`). The provider detection system (`get_llm_provider`) serves as the core entry point determining which provider handler and transformation logic execute for any given request.

---

## 1. Provider Detection Flow

Provider detection is the initial execution phase for any LiteLLM request. The system determines which backend provider (OpenAI, Anthropic, Bedrock, Vertex AI, etc.) should process the request by inspecting model name prefixes, explicit custom provider settings, custom provider maps, model metadata catalogs, and API base URL patterns.

### High-Level Detection Architecture

The following diagram maps model string inputs in Natural Language Space to the detection logic in Code Entity Space (`get_llm_provider`):

```mermaid
graph TB
    Request["completion(model='vertex_ai/gemini-pro')"]
    GetLLMProvider["get_llm_provider()<br/>litellm/litellm_core_utils/get_llm_provider_logic.py"]
    
    CustomProvider{"custom_llm_provider set?"}
    PrefixCheck["Check model prefix:<br/>vertex_ai/, bedrock/, azure/"]
    CustomMap["litellm.custom_provider_map"]
    ModelCatalog["model_prices_and_context_window.json"]
    APIBaseCheck["api_base pattern match<br/>e.g., *.anthropic.com"]
    DefaultProvider["Default: 'openai'"]
    
    Result["Returns tuple:<br/>(model, custom_llm_provider, dynamic_api_key, api_base)"]
    
    Request --> GetLLMProvider
    GetLLMProvider --> CustomProvider
    CustomProvider -->|Yes| Result
    CustomProvider -->|No| PrefixCheck
    PrefixCheck -->|Match| Result
    PrefixCheck -->|No Match| CustomMap
    CustomMap -->|Found| Result
    CustomMap -->|Not Found| ModelCatalog
    ModelCatalog -->|Found| Result
    ModelCatalog -->|Not Found| APIBaseCheck
    APIBaseCheck -->|Match| Result
    APIBaseCheck -->|No Match| DefaultProvider
    DefaultProvider --> Result
```

Sources: [litellm/litellm_core_utils/get_llm_provider_logic.py:91-114]()

---

## 2. The `get_llm_provider` Function and Routing Logic

The core provider resolution logic is implemented inside `litellm/utils.py` and `litellm/litellm_core_utils/get_llm_provider_logic.py`. It inspects caller arguments and parses model naming conventions.

### Function Signature and Return Values

```python
def get_llm_provider(
    model: str,
    custom_llm_provider: Optional[str] = None,
    api_base: Optional[str] = None,
    api_key: Optional[str] = None,
    litellm_params: GenericLiteLLMParams | None = None,
) -> tuple[str, str, str | None, str | None]
```

| Return Element | Type | Description | Example |
|----------------|------|-------------|---------|
| `model` | `str` | Cleaned model name with prefix stripped | `"gemini-pro"` from `"vertex_ai/gemini-pro"` |
| `custom_llm_provider` | `str \| None` | Identified provider name | `"vertex_ai"`, `"bedrock"`, `"openai"` |
| `dynamic_api_key` | `str \| None` | Embedded API key parsed from model string if present | `"key123"` from `"bedrock/us-east-1:key123:claude"` |
| `api_base` | `str \| None` | Resolved api base endpoint URL | `"https://api.anthropic.com"` |

Sources: [litellm/utils.py:164](), [litellm/litellm_core_utils/get_llm_provider_logic.py:91-114]()

### Detection Priority Order

1.  **Explicit Parameter**: `custom_llm_provider` parameter explicitly passed by the caller. [litellm/litellm_core_utils/get_llm_provider_logic.py:91-93]()
2.  **Model Prefix**: Slashes in model names (e.g., `vertex_ai/gemini-pro` assigns `vertex_ai`). This is handled by routing helpers and provider route parsers. [litellm/main.py:118-120](), [litellm/main.py:127-129]()
3.  **Custom Provider Map**: Lookups against `litellm.custom_provider_map`. [litellm/litellm_core_utils/get_llm_provider_logic.py:100-102]()
4.  **Model Catalog**: Checking `model_prices_and_context_window.json` entries. [litellm/litellm_core_utils/get_llm_provider_logic.py:104-106]()
5.  **API Base URL Matching**: Evaluating `api_base` against known host patterns. [litellm/litellm_core_utils/get_llm_provider_logic.py:108-110]()
6.  **Default Fallback**: Defaults to `"openai"`. [litellm/litellm_core_utils/get_llm_provider_logic.py:112-114]()

Sources: [litellm/utils.py:164](), [litellm/litellm_core_utils/get_llm_provider_logic.py:91-114](), [litellm/main.py:118-120](), [litellm/main.py:127-129]()

---

## 3. Model Catalog and Pricing Metadata

LiteLLM relies on `model_prices_and_context_window.json` to store model metadata, context window limits, token pricing, and supported capabilities. This file is loaded at runtime and used by `litellm.utils.get_model_info` to retrieve model-specific details.

### Catalog Structure

The `model_prices_and_context_window.json` file contains a dictionary where keys are model names and values are dictionaries of metadata.

| Field Name | Type | Description |
|------------|------|-------------|
| `litellm_provider` | string | Associated provider slug used during detection |
| `mode` | string | Operating mode (`chat`, `embedding`, `image_generation`, `rerank`) |
| `input_cost_per_token` | float | Input token cost in USD |
| `output_cost_per_token` | float | Output token cost in USD |
| `max_tokens` | integer | LEGACY parameter. Set to `max_output_tokens` or `max_input_tokens` if specified by provider. |
| `max_input_tokens` | integer | Maximum supported input context tokens |
| `max_output_tokens` | integer | Maximum supported output tokens |
| `supports_function_calling` | boolean | Indicates tool/function calling support |
| `supports_vision` | boolean | Indicates multimodal image input support |
| `deprecation_date` | string | Date when the model becomes deprecated in `YYYY-MM-DD` format |

Sources: [model_prices_and_context_window.json:1-41]()

### Typed Configuration Models

Provider-specific metadata structures are typed and validated using Pydantic and TypedDict definitions such as `ProviderSpecificModelInfo` in `litellm/types/utils.py`. This `ProviderSpecificModelInfo` is part of the larger `ModelInfo` TypedDict.

```mermaid
graph TD
    CatalogFile["model_prices_and_context_window.json"]
    CatalogFile --> GetModelInfo["get_model_info()<br/>litellm/utils.py"]
    GetModelInfo --> ModelInfoTypedDict["ModelInfo (TypedDict)<br/>litellm/types/utils.py"]
    ModelInfoTypedDict --> ProviderSpecificModelInfo["ProviderSpecificModelInfo (TypedDict)<br/>litellm/types/utils.py"]
    ProviderSpecificModelInfo --> RouterChecks["Router deployment checks<br/>litellm/router.py"]
```

Sources: [litellm/types/utils.py:186-203](), [model_prices_and_context_window.json:1-41](), [litellm/utils.py:165]()

---

## 4. Parameter Mapping and Allowed OpenAI Params

When interacting with non-OpenAI providers, LiteLLM transforms standard OpenAI request parameters into provider-native payloads via parameter extraction and helper utilities.

### Handling Allowed OpenAI Parameters

LiteLLM ensures that unset or `None`-valued parameters are not forwarded as explicit `None` keywords to provider SDKs, preventing unexpected keyword argument errors during calls. This is primarily handled via parameter filtering utilities in `litellm/utils.py`.

```mermaid
sequenceDiagram
    participant Client as "completion()"
    participant Util as "get_non_default_completion_params()<br/>litellm/utils.py"
    participant PreProcess as "pre_process_non_default_params()<br/>litellm/utils.py"
    participant Provider as "Provider SDK"
    
    Client->>Util: Pass request params
    Util->>PreProcess: Filter non-default parameters
    PreProcess->>PreProcess: Drop keys with None values or unrequested parameters
    PreProcess-->>Util: Sanitized optional_params dict
    Util-->>Provider: Forward valid provider kwargs
```

Sources: [litellm/utils.py:166-175]()

---

## 5. Provider-Specific Configuration Classes

Provider translation logic is managed by specialized configuration classes inheriting from `BaseConfig`. These classes handle request formatting, parameter renaming, and response parsing.

```mermaid
graph TD
    BaseConfig["BaseConfig<br/>litellm/llms/base_llm.py"]
    
    subgraph "Provider-Specific Handlers"
        OpenAIGPT5Config["OpenAIGPT5Config<br/>litellm/llms/openai/chat/gpt_reasoning_transformation.py"]
        BedrockMantleChatConfig["bedrock_mantle_chat_config<br/>litellm/llms/bedrock_mantle/chat/claude_transformation.py"]
        VertexAIModelRoute["VertexAIModelRoute<br/>litellm/llms/vertex_ai/common_utils.py"]
        BedrockModelInfo["BedrockModelInfo<br/>litellm/llms/bedrock/common_utils.py"]
        CohereModelInfo["CohereModelInfo<br/>litellm/llms/cohere/common_utils.py"]
    end
    
    BaseConfig --> OpenAIGPT5Config
    BaseConfig --> BedrockMantleChatConfig
    BaseConfig --> VertexAIModelRoute
    BaseConfig --> BedrockModelInfo
    BaseConfig --> CohereModelInfo
```

Sources: [litellm/main.py:111](), [litellm/main.py:121](), [litellm/main.py:124](), [litellm/main.py:127](), [litellm/main.py:159]()

---

## 6. Response Normalization and Finish Reasons

LiteLLM normalizes responses from disparate providers into a unified `ModelResponse` schema and standardizes streaming chunks via stream wrappers. This is achieved through response handling helpers and object converters.

Provider-specific termination states are mapped to standard OpenAI finish reasons (e.g., Anthropic's `end_turn` maps to `stop`, Gemini's safety triggers map to `content_filter`) via internal exception mapping and helper transformations. The `litellm.types.utils.map_finish_reason` function is responsible for this normalization.

Sources: [litellm/types/utils.py:77](), [litellm/litellm_core_utils/litellm_logging.py:1-100]()

---

