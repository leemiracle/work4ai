<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Other Provider Families · fetched 2026-11-19 -->

# Other Provider Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/litellm_core_utils/prompt_templates/file_id_utils.py](litellm/litellm_core_utils/prompt_templates/file_id_utils.py)
- [litellm/litellm_core_utils/prompt_templates/json_schema_utils.py](litellm/litellm_core_utils/prompt_templates/json_schema_utils.py)
- [litellm/litellm_core_utils/prompt_templates/prompt_cache_breakpoint_utils.py](litellm/litellm_core_utils/prompt_templates/prompt_cache_breakpoint_utils.py)
- [litellm/litellm_core_utils/prompt_templates/tool_call_json_repair.py](litellm/litellm_core_utils/prompt_templates/tool_call_json_repair.py)
- [litellm/llms/anthropic/messages/native/transformation.py](litellm/llms/anthropic/messages/native/transformation.py)
- [litellm/llms/bedrock/chat/invoke_transformations/amazon_deepseek_transformation.py](litellm/llms/bedrock/chat/invoke_transformations/amazon_deepseek_transformation.py)
- [litellm/llms/databricks/chat/transformation.py](litellm/llms/databricks/chat/transformation.py)
- [litellm/llms/databricks/common_utils.py](litellm/llms/databricks/common_utils.py)
- [litellm/llms/databricks/embed/handler.py](litellm/llms/databricks/embed/handler.py)
- [litellm/llms/deepseek/chat/transformation.py](litellm/llms/deepseek/chat/transformation.py)
- [litellm/llms/docker_model_runner/chat/transformation.py](litellm/llms/docker_model_runner/chat/transformation.py)
- [litellm/llms/fireworks_ai/chat/transformation.py](litellm/llms/fireworks_ai/chat/transformation.py)
- [litellm/llms/fireworks_ai/common_utils.py](litellm/llms/fireworks_ai/common_utils.py)
- [litellm/llms/fireworks_ai/completion/transformation.py](litellm/llms/fireworks_ai/completion/transformation.py)
- [litellm/llms/fireworks_ai/cost_calculator.py](litellm/llms/fireworks_ai/cost_calculator.py)
- [litellm/llms/fireworks_ai/responses/transformation.py](litellm/llms/fireworks_ai/responses/transformation.py)
- [litellm/llms/heroku/chat/transformation.py](litellm/llms/heroku/chat/transformation.py)
- [litellm/llms/mistral/chat/transformation.py](litellm/llms/mistral/chat/transformation.py)
- [litellm/llms/ollama/chat/transformation.py](litellm/llms/ollama/chat/transformation.py)
- [litellm/llms/ollama/common_utils.py](litellm/llms/ollama/common_utils.py)
- [litellm/llms/ollama/completion/transformation.py](litellm/llms/ollama/completion/transformation.py)
- [litellm/llms/openai/chat/o_series_transformation.py](litellm/llms/openai/chat/o_series_transformation.py)
- [litellm/llms/openai_like/embedding/handler.py](litellm/llms/openai_like/embedding/handler.py)
- [litellm/llms/sambanova/chat.py](litellm/llms/sambanova/chat.py)
- [litellm/llms/topaz/common_utils.py](litellm/llms/topaz/common_utils.py)
- [litellm/llms/topaz/image_variations/transformation.py](litellm/llms/topaz/image_variations/transformation.py)
- [litellm/llms/xai/chat/transformation.py](litellm/llms/xai/chat/transformation.py)
- [litellm/llms/xai/common_utils.py](litellm/llms/xai/common_utils.py)
- [litellm/llms/xai/cost_calculator.py](litellm/llms/xai/cost_calculator.py)
- [litellm/llms/xai/responses/transformation.py](litellm/llms/xai/responses/transformation.py)
- [litellm/types/llms/databricks.py](litellm/types/llms/databricks.py)
- [litellm/types/llms/mistral.py](litellm/types/llms/mistral.py)
- [litellm/types/llms/ollama.py](litellm/types/llms/ollama.py)
- [tests/integration/providers/test_api_base_trailing_slash_wire.py](tests/integration/providers/test_api_base_trailing_slash_wire.py)
- [tests/integration/providers/test_databricks_chat_wire.py](tests/integration/providers/test_databricks_chat_wire.py)
- [tests/integration/providers/test_fireworks_ai_router_slug_wire.py](tests/integration/providers/test_fireworks_ai_router_slug_wire.py)
- [tests/integration/providers/test_hosted_vllm_reasoning_content_wire.py](tests/integration/providers/test_hosted_vllm_reasoning_content_wire.py)
- [tests/integration/providers/test_ollama_embedding_wire.py](tests/integration/providers/test_ollama_embedding_wire.py)
- [tests/integration/sdk/test_databricks_json_schema_refs_sdk.py](tests/integration/sdk/test_databricks_json_schema_refs_sdk.py)
- [tests/integration/sdk/test_ollama_embedding_wire.py](tests/integration/sdk/test_ollama_embedding_wire.py)
- [tests/integration/translation/chat_completions/cross_model/test_response_scenarios.py](tests/integration/translation/chat_completions/cross_model/test_response_scenarios.py)
- [tests/integration/translation/messages/reasoning/test_messages_reasoning_anthropic.py](tests/integration/translation/messages/reasoning/test_messages_reasoning_anthropic.py)
- [tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_file_id_utils.py](tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_file_id_utils.py)
- [tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_json_schema_utils.py](tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_json_schema_utils.py)
- [tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_prompt_cache_breakpoint_utils.py](tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_prompt_cache_breakpoint_utils.py)
- [tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_reasoning_utils.py](tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_reasoning_utils.py)
- [tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_tool_call_json_repair.py](tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_tool_call_json_repair.py)
- [tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_tpm_media_utils.py](tests/unit/litellm_core_utils/prompt_templates/test_litellm_core_utils_prompt_templates_tpm_media_utils.py)
- [tests/unit/llms/anthropic/messages/adapters/test_handler_prompt_cache_key.py](tests/unit/llms/anthropic/messages/adapters/test_handler_prompt_cache_key.py)
- [tests/unit/llms/anthropic/messages/native/test_anthropic_messages_transformation.py](tests/unit/llms/anthropic/messages/native/test_anthropic_messages_transformation.py)
- [tests/unit/llms/databricks/chat/test_databricks_chat_transformation.py](tests/unit/llms/databricks/chat/test_databricks_chat_transformation.py)
- [tests/unit/llms/fireworks_ai/chat/test_fireworks_ai_chat_transformation.py](tests/unit/llms/fireworks_ai/chat/test_fireworks_ai_chat_transformation.py)
- [tests/unit/llms/fireworks_ai/latest_router_aliases.py](tests/unit/llms/fireworks_ai/latest_router_aliases.py)
- [tests/unit/llms/fireworks_ai/rerank/test_fireworks_ai_rerank_transformation.py](tests/unit/llms/fireworks_ai/rerank/test_fireworks_ai_rerank_transformation.py)
- [tests/unit/llms/fireworks_ai/responses/test_fireworks_ai_responses_transformation.py](tests/unit/llms/fireworks_ai/responses/test_fireworks_ai_responses_transformation.py)
- [tests/unit/llms/fireworks_ai/test_fireworks_ai_cache_pricing.py](tests/unit/llms/fireworks_ai/test_fireworks_ai_cache_pricing.py)
- [tests/unit/llms/fireworks_ai/test_fireworks_ai_common_utils.py](tests/unit/llms/fireworks_ai/test_fireworks_ai_common_utils.py)
- [tests/unit/llms/fireworks_ai/test_fireworks_ai_cost_calculator.py](tests/unit/llms/fireworks_ai/test_fireworks_ai_cost_calculator.py)
- [tests/unit/llms/mistral/test_mistral_chat_transformation.py](tests/unit/llms/mistral/test_mistral_chat_transformation.py)
- [tests/unit/llms/ollama/test_ollama_chat_transformation.py](tests/unit/llms/ollama/test_ollama_chat_transformation.py)
- [tests/unit/llms/ollama/test_ollama_embedding.py](tests/unit/llms/ollama/test_ollama_embedding.py)
- [tests/unit/llms/openai/chat/test_openai_gpt_transformation.py](tests/unit/llms/openai/chat/test_openai_gpt_transformation.py)
- [tests/unit/llms/test_file_content_block.py](tests/unit/llms/test_file_content_block.py)
- [tests/unit/test_model_prices_and_context_window.py](tests/unit/test_model_prices_and_context_window.py)

</details>



## Purpose and Scope
This section surveys LiteLLM's integration layer for additional provider families—including Databricks, Fireworks AI, xAI (Grok), Ollama, Mistral, and custom OpenAI-like endpoints. It details how LiteLLM normalizes requests from the unified OpenAI-compatible schema into provider-specific payloads, handles custom parameters (such as sampling controls or reasoning effort), and maps responses back into standard `ModelResponse` or `ModelResponseStream` objects.

Sources:
- `litellm/llms/databricks/chat/transformation.py` [litellm/llms/databricks/chat/transformation.py:1-175]()
- `litellm/llms/fireworks_ai/chat/transformation.py` [litellm/llms/fireworks_ai/chat/transformation.py:1-194]()
- `litellm/llms/xai/chat/transformation.py` [litellm/llms/xai/chat/transformation.py:1-190]()
- `litellm/llms/mistral/chat/transformation.py` [litellm/llms/mistral/chat/transformation.py:1-148]()

---

## Shared Transformation Patterns and Base Classes
Most non-tier-1 providers in LiteLLM inherit from standard configuration mixins, primarily `OpenAIGPTConfig`, `OpenAILikeChatConfig`, or `BaseConfig`. These base classes handle parameter filtering, header validation, and URL resolution, while provider-specific subclasses override message parsing, tool translation, and streaming execution.

### Architectural Bridge: Provider Configuration Hierarchy
The following diagram maps high-level provider integrations to their concrete implementation classes and modules within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["OpenAI-Compatible / Custom API"]
        A2["xAI Grok API"]
        A3["Fireworks AI API"]
        A4["Databricks Model Serving"]
        A5["Ollama Local Runtime"]
        A6["Mistral AI API"]
    end

    subgraph "CodeEntitySpace"
        B1["OpenAILikeChatConfig\nlitellm/llms/openai_like/chat/transformation.py"]
        B2["XAIChatConfig\nlitellm/llms/xai/chat/transformation.py"]
        B3["FireworksAIConfig\nlitellm/llms/fireworks_ai/chat/transformation.py"]
        B4["DatabricksConfig\nlitellm/llms/databricks/chat/transformation.py"]
        B5["OllamaChatConfig\nlitellm/llms/ollama/chat/transformation.py"]
        B6["MistralConfig\nlitellm/llms/mistral/chat/transformation.py"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B6

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```

Sources:
- `litellm/llms/databricks/chat/transformation.py` [litellm/llms/databricks/chat/transformation.py:73-74]()
- `litellm/llms/fireworks_ai/chat/transformation.py` [litellm/llms/fireworks_ai/chat/transformation.py:166-168]()
- `litellm/llms/xai/chat/transformation.py` [litellm/llms/xai/chat/transformation.py:70-73]()
- `litellm/llms/ollama/chat/transformation.py` [litellm/llms/ollama/chat/transformation.py:82-86]()
- `litellm/llms/mistral/chat/transformation.py` [litellm/llms/mistral/chat/transformation.py:120-124]()

---

## Provider-Specific Implementation Details

### Databricks Integration
Databricks Model Serving adopts the Anthropic Messages API specification for some models while offering OpenAI-compatible endpoints for others. `DatabricksConfig` inherits from `DatabricksBase`, `OpenAILikeChatConfig`, and `AnthropicConfig` [litellm/llms/databricks/chat/transformation.py:73-74].

Key handlers include:
- `_sanitize_empty_content()`: Strips empty text blocks that Databricks Model Serving rejects [litellm/llms/databricks/chat/transformation.py:82-88]().
- `_collapse_single_text_block()`: Normalizes single text block messages into standard content structures [litellm/llms/databricks/chat/transformation.py:115-121]().

Sources:
- `litellm/llms/databricks/chat/transformation.py` [litellm/llms/databricks/chat/transformation.py:1-175]()

### Fireworks AI Integration
`FireworksAIConfig` extends `OpenAIGPTConfig` to handle Fireworks-specific parameters, reasoning effort mappings, and hidden metadata extraction [litellm/llms/fireworks_ai/chat/transformation.py:166-168](). `FireworksAIResponsesAPIConfig` extends `OpenAIResponsesAPIConfig` for Responses API compatibility [litellm/llms/fireworks_ai/responses/transformation.py:69-72]().

Key utilities:
- `_extract_fireworks_hidden_params()`: Collects performance metrics (`perf_metrics`), prompt token IDs (`prompt_token_ids`), and per-choice raw outputs into `_hidden_params` [litellm/llms/fireworks_ai/chat/transformation.py:84-100]().
- `effort_from_chat_template_kwargs()`: Maps parameters like `enable_thinking` or `reasoning_budget` to Fireworks reasoning levels [litellm/llms/fireworks_ai/chat/transformation.py:126-137]().

Sources:
- `litellm/llms/fireworks_ai/chat/transformation.py` [litellm/llms/fireworks_ai/chat/transformation.py:1-194]()
- `litellm/llms/fireworks_ai/responses/transformation.py` [litellm/llms/fireworks_ai/responses/transformation.py:69-141]()

### xAI (Grok) Integration
xAI is supported via `XAIChatConfig` and `XAIResponsesAPIConfig`, which inherit from OpenAI configuration classes [litellm/llms/xai/chat/transformation.py:70](), [litellm/llms/xai/responses/transformation.py:51](). 

Notable behaviors:
- **OAuth Authentication**: `XAIChatConfig.validate_environment()` checks for xAI OAuth tokens via `XAIOAuthAuthenticator` if API keys are missing [litellm/llms/xai/chat/transformation.py:89-118]().
- **Parameter Blacklisting**: Drops unsupported parameters such as `stop` or `frequency_penalty` based on model capabilities [litellm/llms/xai/chat/transformation.py:153-186]().
- **Tool Transformations**: `XAIResponsesAPIConfig._transform_web_search_tool()` and `_transform_x_search_tool()` map built-in tools like `web_search` and `x_search` [litellm/llms/xai/responses/transformation.py:67-139]().

Sources:
- `litellm/llms/xai/chat/transformation.py` [litellm/llms/xai/chat/transformation.py:1-190]()
- `litellm/llms/xai/responses/transformation.py` [litellm/llms/xai/responses/transformation.py:1-180]()

### Ollama Integration
Ollama interacts via native `/api/chat` and `/api/generate` endpoints managed by `OllamaChatConfig` and `OllamaConfig` [litellm/llms/ollama/chat/transformation.py:82](), [litellm/llms/ollama/completion/transformation.py:113]().

Features include:
- **Sampling Parameters**: Supports Mirostat (`mirostat`, `mirostat_eta`, `mirostat_tau`), context window size (`num_ctx`), GQA groups (`num_gqa`), and repeat penalties [litellm/llms/ollama/chat/transformation.py:85-133]().
- **Reasoning Extraction**: `_OllamaGenerateReasoning.from_response()` parses reasoning tokens arriving either in top-level `thinking` fields or inline `<think>` tags [litellm/llms/ollama/completion/transformation.py:58-87]().

Sources:
- `litellm/llms/ollama/chat/transformation.py` [litellm/llms/ollama/chat/transformation.py:1-133]()
- `litellm/llms/ollama/completion/transformation.py` [litellm/llms/ollama/completion/transformation.py:1-146]()

### Mistral AI Integration
Mistral is supported via `MistralConfig` inheriting from `OpenAIGPTConfig` [litellm/llms/mistral/chat/transformation.py:120]().

Key capabilities:
- `_accepted_reasoning_effort()`: Validates and maps reasoning effort parameters against declared model capabilities [litellm/llms/mistral/chat/transformation.py:64-78]().
- **Routing and Cache Control**: Supports request routing (`MistralRequestRouting`) and cache key configuration (`MistralCacheKeyParams`) [litellm/llms/mistral/chat/transformation.py:82-84]().

Sources:
- `litellm/llms/mistral/chat/transformation.py` [litellm/llms/mistral/chat/transformation.py:1-148]()

---

## Cost Calculation and Special Feature Handling
Certain provider families implement custom cost calculation logic due to server-side billing structures (such as xAI ticks or native search tool charges).

### Architectural Bridge: Cost and Feature Resolution
The following diagram bridges natural language concepts (e.g., provider cost calculation, hidden parameter extraction) to their specific implementation functions in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["xAI Cost & Tool Billing"]
        A2["Fireworks AI Hidden Metrics"]
        A3["Ollama Reasoning Extraction"]
    end

    subgraph "CodeEntitySpace"
        B1["cost_per_token()\nlitellm/llms/xai/cost_calculator.py"]
        B2["_extract_fireworks_hidden_params()\nlitellm/llms/fireworks_ai/chat/transformation.py"]
        B3["_OllamaGenerateReasoning\nlitellm/llms/ollama/completion/transformation.py"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```

Sources:
- `litellm/llms/xai/cost_calculator.py` [litellm/llms/xai/cost_calculator.py:65-80]()
- `litellm/llms/fireworks_ai/chat/transformation.py` [litellm/llms/fireworks_ai/chat/transformation.py:84-100]()
- `litellm/llms/ollama/completion/transformation.py` [litellm/llms/ollama/completion/transformation.py:58-87]()

---

## Summary Table of Provider Configs

| Provider Family | Config Class | Base Inheritance | Key Specializations |
| :--- | :--- | :--- | :--- |
| **Databricks** | `DatabricksConfig` | `DatabricksBase`, `OpenAILikeChatConfig`, `AnthropicConfig` | Empty content sanitization, parallel tool call handling [litellm/llms/databricks/chat/transformation.py:73-88]() |
| **Fireworks AI** | `FireworksAIConfig` | `FireworksAIMixin`, `OpenAIGPTConfig` | Hidden metric extraction (`perf_metrics`), native `json_schema`, session affinity [litellm/llms/fireworks_ai/chat/transformation.py:84-100](), [litellm/llms/fireworks_ai/chat/transformation.py:166-168]() |
| **xAI** | `XAIChatConfig` | `OpenAIGPTConfig` | OAuth support via `XAIOAuthAuthenticator`, parameter blacklisting, tool transformations [litellm/llms/xai/chat/transformation.py:70-118](), [litellm/llms/xai/responses/transformation.py:62-139]() |
| **Ollama** | `OllamaConfig` | `BaseConfig` | Mirostat parameters, context windows, `/api/generate` reasoning, image conversion [litellm/llms/ollama/chat/transformation.py:82-133](), [litellm/llms/ollama/completion/transformation.py:58-87]() |
| **Mistral** | `MistralConfig` | `OpenAIGPTConfig` | Reasoning effort mapping (`_accepted_reasoning_effort`), request routing parameters [litellm/llms/mistral/chat/transformation.py:64-84](), [litellm/llms/mistral/chat/transformation.py:120-120]() |

Sources:
- `litellm/llms/databricks/chat/transformation.py` [litellm/llms/databricks/chat/transformation.py:73-88]()
- `litellm/llms/fireworks_ai/chat/transformation.py` [litellm/llms/fireworks_ai/chat/transformation.py:84-100](), [litellm/llms/fireworks_ai/chat/transformation.py:166-168]()
- `litellm/llms/xai/chat/transformation.py` [litellm/llms/xai/chat/transformation.py:70-118]()
- `litellm/llms/xai/responses/transformation.py` [litellm/llms/xai/responses/transformation.py:62-139]()
- `litellm/llms/ollama/chat/transformation.py` [litellm/llms/ollama/chat/transformation.py:82-133]()
- `litellm/llms/ollama/completion/transformation.py` [litellm/llms/ollama/completion/transformation.py:58-87]()
- `litellm/llms/mistral/chat/transformation.py` [litellm/llms/mistral/chat/transformation.py:64-84](), [litellm/llms/mistral/chat/transformation.py:120-120]()

---

