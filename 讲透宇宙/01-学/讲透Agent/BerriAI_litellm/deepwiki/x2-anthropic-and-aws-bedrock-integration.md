<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Anthropic and AWS Bedrock Integration · fetched 2026-11-13 -->

# Anthropic and AWS Bedrock Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/llms/anthropic/chat/handler.py](litellm/llms/anthropic/chat/handler.py)
- [litellm/llms/anthropic/chat/transformation.py](litellm/llms/anthropic/chat/transformation.py)
- [litellm/llms/anthropic/common_utils.py](litellm/llms/anthropic/common_utils.py)
- [litellm/llms/anthropic/count_tokens/handler.py](litellm/llms/anthropic/count_tokens/handler.py)
- [litellm/llms/anthropic/count_tokens/token_counter.py](litellm/llms/anthropic/count_tokens/token_counter.py)
- [litellm/llms/anthropic/count_tokens/transformation.py](litellm/llms/anthropic/count_tokens/transformation.py)
- [litellm/llms/azure_ai/anthropic/count_tokens/handler.py](litellm/llms/azure_ai/anthropic/count_tokens/handler.py)
- [litellm/llms/azure_ai/anthropic/count_tokens/token_counter.py](litellm/llms/azure_ai/anthropic/count_tokens/token_counter.py)
- [litellm/llms/base_llm/base_utils.py](litellm/llms/base_llm/base_utils.py)
- [litellm/llms/base_llm/chat/transformation.py](litellm/llms/base_llm/chat/transformation.py)
- [litellm/llms/bedrock/base_aws_llm.py](litellm/llms/bedrock/base_aws_llm.py)
- [litellm/llms/bedrock/chat/converse_handler.py](litellm/llms/bedrock/chat/converse_handler.py)
- [litellm/llms/bedrock/chat/converse_transformation.py](litellm/llms/bedrock/chat/converse_transformation.py)
- [litellm/llms/bedrock/chat/invoke_handler.py](litellm/llms/bedrock/chat/invoke_handler.py)
- [litellm/llms/bedrock/chat/invoke_transformations/base_invoke_transformation.py](litellm/llms/bedrock/chat/invoke_transformations/base_invoke_transformation.py)
- [litellm/llms/bedrock/chat/native_output_fallback.py](litellm/llms/bedrock/chat/native_output_fallback.py)
- [litellm/llms/bedrock/common_utils.py](litellm/llms/bedrock/common_utils.py)
- [litellm/llms/bedrock/embed/embedding.py](litellm/llms/bedrock/embed/embedding.py)
- [litellm/llms/bedrock/embed/twelvelabs_marengo_3_transformation.py](litellm/llms/bedrock/embed/twelvelabs_marengo_3_transformation.py)
- [litellm/llms/bedrock/embed/twelvelabs_marengo_transformation.py](litellm/llms/bedrock/embed/twelvelabs_marengo_transformation.py)
- [litellm/llms/openai/responses/count_tokens/handler.py](litellm/llms/openai/responses/count_tokens/handler.py)
- [litellm/llms/openai/responses/count_tokens/token_counter.py](litellm/llms/openai/responses/count_tokens/token_counter.py)
- [litellm/llms/vertex_ai/vertex_ai_partner_models/anthropic/messages/transformation.py](litellm/llms/vertex_ai/vertex_ai_partner_models/anthropic/messages/transformation.py)
- [litellm/llms/vertex_ai/vertex_ai_partner_models/anthropic/output_params_utils.py](litellm/llms/vertex_ai/vertex_ai_partner_models/anthropic/output_params_utils.py)
- [litellm/llms/vertex_ai/vertex_ai_partner_models/anthropic/transformation.py](litellm/llms/vertex_ai/vertex_ai_partner_models/anthropic/transformation.py)
- [litellm/proxy/anthropic_endpoints/endpoints.py](litellm/proxy/anthropic_endpoints/endpoints.py)
- [litellm/proxy/common_utils/token_count_log.py](litellm/proxy/common_utils/token_count_log.py)
- [litellm/proxy/google_endpoints/endpoints.py](litellm/proxy/google_endpoints/endpoints.py)
- [litellm/types/llms/anthropic.py](litellm/types/llms/anthropic.py)
- [tests/integration/providers/test_anthropic_count_tokens_system_lift_wire.py](tests/integration/providers/test_anthropic_count_tokens_system_lift_wire.py)
- [tests/integration/providers/test_bedrock_batch_files_wire.py](tests/integration/providers/test_bedrock_batch_files_wire.py)
- [tests/integration/providers/test_bedrock_mantle_count_tokens_wire.py](tests/integration/providers/test_bedrock_mantle_count_tokens_wire.py)
- [tests/integration/providers/test_bedrock_native_structured_output_wire.py](tests/integration/providers/test_bedrock_native_structured_output_wire.py)
- [tests/integration/providers/test_count_tokens_error_shapes_wire.py](tests/integration/providers/test_count_tokens_error_shapes_wire.py)
- [tests/integration/providers/test_vertex_anthropic_structured_output_wire.py](tests/integration/providers/test_vertex_anthropic_structured_output_wire.py)
- [tests/unit/llms/anthropic/chat/test_anthropic_chat_handler.py](tests/unit/llms/anthropic/chat/test_anthropic_chat_handler.py)
- [tests/unit/llms/anthropic/chat/test_anthropic_chat_transformation.py](tests/unit/llms/anthropic/chat/test_anthropic_chat_transformation.py)
- [tests/unit/llms/anthropic/test_anthropic_common_utils.py](tests/unit/llms/anthropic/test_anthropic_common_utils.py)
- [tests/unit/llms/anthropic/test_anthropic_count_tokens_transformation.py](tests/unit/llms/anthropic/test_anthropic_count_tokens_transformation.py)
- [tests/unit/llms/anthropic/test_count_tokens_oauth.py](tests/unit/llms/anthropic/test_count_tokens_oauth.py)
- [tests/unit/llms/bedrock/chat/test_converse_transformation.py](tests/unit/llms/bedrock/chat/test_converse_transformation.py)
- [tests/unit/llms/bedrock/chat/test_invoke_handler.py](tests/unit/llms/bedrock/chat/test_invoke_handler.py)
- [tests/unit/llms/bedrock/chat/test_native_output_fallback.py](tests/unit/llms/bedrock/chat/test_native_output_fallback.py)
- [tests/unit/llms/bedrock/test_bedrock_common_utils.py](tests/unit/llms/bedrock/test_bedrock_common_utils.py)
- [tests/unit/llms/vertex_ai/vertex_ai_partner_models/anthropic/test_vertex_ai_partner_models_anthropic_messages_config.py](tests/unit/llms/vertex_ai/vertex_ai_partner_models/anthropic/test_vertex_ai_partner_models_anthropic_messages_config.py)
- [tests/unit/llms/vertex_ai/vertex_ai_partner_models/anthropic/test_vertex_ai_partner_models_anthropic_transformation.py](tests/unit/llms/vertex_ai/vertex_ai_partner_models/anthropic/test_vertex_ai_partner_models_anthropic_transformation.py)
- [tests/unit/proxy/anthropic_endpoints/test_endpoints.py](tests/unit/proxy/anthropic_endpoints/test_endpoints.py)
- [tests/unit/proxy/common_utils/test_token_count_log.py](tests/unit/proxy/common_utils/test_token_count_log.py)
- [tests/unit/proxy/google_endpoints/test_endpoints.py](tests/unit/proxy/google_endpoints/test_endpoints.py)
- [tests/unit/proxy/google_endpoints/test_google_api_endpoints.py](tests/unit/proxy/google_endpoints/test_google_api_endpoints.py)
- [tests/unit/proxy/pass_through_endpoints/test_llm_pass_through_endpoints.py](tests/unit/proxy/pass_through_endpoints/test_llm_pass_through_endpoints.py)
- [tests/unit/proxy/test_proxy_token_counter.py](tests/unit/proxy/test_proxy_token_counter.py)

</details>



## Purpose and Scope

This document details LiteLLM's integration with Anthropic Claude models across two primary provider routes: the direct Anthropic API (`anthropic/`) and AWS Bedrock (`bedrock/`). While both routes target the Claude model family, they utilize distinct authentication layers, endpoint specifications (`/v1/messages` versus Bedrock's `/converse` and Invoke APIs), and transformation pipelines. This page covers request/response mapping, parameter translation, credential handling via `BaseAWSLLM`, tool sanitization, prompt caching, and extended reasoning/thinking configurations.

Sources: [litellm/llms/anthropic/chat/transformation.py:1-40](), [litellm/llms/bedrock/chat/converse_transformation.py:1-50](), [litellm/llms/bedrock/common_utils.py:75-86]()

## System Architecture and Data Flow

LiteLLM routes Claude requests by mapping OpenAI-compatible payload structures into provider-specific schemas. The architecture separates direct HTTP calls to Anthropic from AWS-signed requests targeting Bedrock runtime endpoints.

```mermaid
graph TD
    UserCode["User Application Code"] -- "litellm.completion(model='anthropic/claude-3-7-sonnet')" --> LiteLLMCore["litellm.main.completion()"]
    UserCode -- "litellm.completion(model='bedrock/us.anthropic.claude-3-7-sonnet-v1:0')" --> LiteLLMCore

    subgraph AnthropicPath ["Direct Anthropic Namespace"]
        LiteLLMCore --> AnthropicConfigNode["litellm.llms.anthropic.chat.transformation.AnthropicConfig"]
        AnthropicConfigNode --> AnthropicHandlerNode["litellm.llms.anthropic.chat.handler.AnthropicChatCompletion"]
        AnthropicConfigNode -- "_transform_messages()" --> AnthropicTransform["litellm/llms/anthropic/chat/transformation.py"]
        AnthropicHandlerNode --> AnthropicAPI["Anthropic /v1/messages API"]
    end

    subgraph BedrockPath ["AWS Bedrock Namespace"]
        LiteLLMCore --> BedrockConfigNode["litellm.llms.bedrock.chat.converse_transformation.AmazonConverseConfig"]
        BedrockConfigNode --> BedrockHandlerNode["litellm.llms.bedrock.chat.converse_handler.BedrockConverseLLM"]
        BedrockConfigNode -- "_transform_messages()" --> BedrockTransform["litellm/llms/bedrock/chat/converse_transformation.py"]
        BedrockHandlerNode --> BedrockAPI["AWS Bedrock /converse API"]
    end
```
Sources: [litellm/llms/anthropic/chat/transformation.py:465-470](), [litellm/llms/bedrock/chat/converse_transformation.py:104-131](), [litellm/llms/bedrock/chat/converse_handler.py:105-112]()

## Anthropic Integration (`anthropic/`)

The direct Anthropic adapter transforms incoming payloads into the `/v1/messages` JSON structure. Configuration and request building are managed by `AnthropicConfig` [litellm/llms/anthropic/chat/transformation.py:85]() and handled by `AnthropicChatCompletion` via [litellm/llms/anthropic/chat/handler.py]() routines.

### Key Implementation Details

1.  **Tool Name Sanitization**: Anthropic enforces strict tool naming rules matching `^[a-zA-Z0-9_-]{1,128}$`. Any invalid character (such as `/` or `.`) is sanitized using per-request forward and reverse maps to ensure round-trip integrity without collisions [litellm/llms/anthropic/chat/transformation.py:171-190]().
2.  **Usage & Caching**: Usage tracking extracts `cache_creation_input_tokens` and `cache_read_input_tokens`, mapping them into standard `prompt_tokens_details` wrappers [litellm/types/utils.py:127-130]().
3.  **Thinking and Reasoning**: Extended thinking parameters are mapped to Anthropic's `thinking` block configuration, translating OpenAI `reasoning_effort` tiers into explicit token budgets [litellm/types/llms/anthropic.py:103]().

### Parameter Mapping Table

| OpenAI Parameter | Anthropic Parameter | Transformation Logic |
| :--- | :--- | :--- |
| `max_tokens` | `max_tokens` | Defaults to `DEFAULT_ANTHROPIC_CHAT_MAX_TOKENS` (4096) if omitted [litellm/constants.py:22]() |
| `stop` | `stop_sequences` | Mapped directly into the request payload [litellm/llms/anthropic/chat/transformation.py:1-40]() |
| `temperature` | `temperature` | Forwarded as a floating-point value [litellm/llms/anthropic/chat/transformation.py:1-40]() |
| `tools` | `tools` | Tool definitions sanitized via `sanitize_input_schema_for_anthropic` [litellm/litellm_core_utils/prompt_templates/common_utils.py:45]() |
| `reasoning_effort` | `thinking` | Converted to `AnthropicThinkingParam` objects containing budget allocations [litellm/types/llms/anthropic.py:103]() |

Sources: [litellm/llms/anthropic/chat/transformation.py:171-190](), [litellm/types/llms/anthropic.py:53-65]()

## AWS Bedrock Integration (`bedrock/`)

AWS Bedrock supports Claude models through two major integration layers: the modern **Converse API** (`AmazonConverseConfig`) [litellm/llms/bedrock/chat/converse_transformation.py:1-50]() and the Invoke API handler managed via `BedrockConverseLLM` [litellm/llms/bedrock/chat/converse_handler.py:105]().

### Authentication, Credentials, and IAM Signing

The underlying base class `BaseAWSLLM` handles AWS Signature Version 4 signing and session management [litellm/llms/bedrock/base_aws_llm.py:157-168]().

```mermaid
graph TD
    ReqParams["Request Parameters /litellm_params"] --> MergeAuth["litellm.llms.bedrock.common_utils.merge_bedrock_aws_request_params"]
    MergeAuth --> BaseAWS["litellm.llms.bedrock.base_aws_llm.BaseAWSLLM"]
    BaseAWS -- "AssumeRole Configuration" --> AssumeRole["litellm.llms.bedrock.base_aws_llm._assume_role_params"]
    BaseAWS -- "Web Identity Policy OIDC" --> IdentityPolicy["litellm.llms.bedrock.base_aws_llm.WebIdentitySessionPolicy"]
    BaseAWS -- "SigV4 Signing" --> Botocore["run_aws_signing"]
```
Sources: [litellm/llms/bedrock/base_aws_llm.py:94-111](), [litellm/llms/bedrock/base_aws_llm.py:157-168](), [litellm/llms/bedrock/common_utils.py:138-160]()

*   **Static Credentials**: `aws_access_key_id`, `aws_secret_access_key`, and `aws_region_name` [litellm/llms/bedrock/common_utils.py:151-155]().
*   **AssumeRole**: `aws_role_name`, `aws_session_name`, and optional external IDs managed via `_assume_role_params` [litellm/llms/bedrock/base_aws_llm.py:94-111]().
*   **Web Identity**: OIDC support via token federation using strict session policies [litellm/llms/bedrock/base_aws_llm.py:36-40]().

Sources: [litellm/llms/bedrock/base_aws_llm.py:81-168](), [litellm/llms/bedrock/common_utils.py:138-160]()

## Common Features and Comparison

### Reasoning and Thinking Blocks
Both Anthropic and Bedrock integrations parse reasoning structures.
*   **Anthropic**: Utilizes `thinking` configuration params directly in payload construction [litellm/types/llms/anthropic.py:103]().
*   **Bedrock**: Extracts reasoning elements (`reasoningText` and `redactedContent`) from Converse responses via shared helper utilities [litellm/llms/bedrock/chat/converse_transformation.py:58-61]().

### Prompt Caching and TTL Management
*   **Anthropic**: Uses `cache_control` blocks with ephemeral types [litellm/types/llms/anthropic.py:59]().
*   **Bedrock**: Bedrock Converse and Invoke adapters sanitize cache headers and TTL configurations [litellm/llms/bedrock/chat/converse_transformation.py:27-31]().

### Tool Handling and Sanitization
*   **Anthropic**: Applies `sanitize_input_schema_for_anthropic` to validate parameters against schema rules [litellm/litellm_core_utils/prompt_templates/common_utils.py:45]().
*   **Bedrock**: Implements tool name validators like `make_valid_bedrock_tool_name` to conform with Bedrock runtime expectations [litellm/litellm_core_utils/prompt_templates/factory.py:45]().

Sources: [litellm/llms/anthropic/chat/transformation.py:45-47](), [litellm/llms/bedrock/chat/converse_transformation.py:27-51](), [litellm/litellm_core_utils/prompt_templates/common_utils.py:40-47]()

---

