<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · extra page Google Vertex AI and Gemini Integration · fetched 2026-11-19 -->

# Google Vertex AI and Gemini Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/google_genai/adapters/handler.py](litellm/google_genai/adapters/handler.py)
- [litellm/google_genai/adapters/transformation.py](litellm/google_genai/adapters/transformation.py)
- [litellm/google_genai/main.py](litellm/google_genai/main.py)
- [litellm/llms/base_llm/google_genai/transformation.py](litellm/llms/base_llm/google_genai/transformation.py)
- [litellm/llms/base_llm/realtime/transcription_protocol.py](litellm/llms/base_llm/realtime/transcription_protocol.py)
- [litellm/llms/base_llm/realtime/transformation.py](litellm/llms/base_llm/realtime/transformation.py)
- [litellm/llms/elevenlabs/audio_transcription/transformation.py](litellm/llms/elevenlabs/audio_transcription/transformation.py)
- [litellm/llms/gemini/chat/transformation.py](litellm/llms/gemini/chat/transformation.py)
- [litellm/llms/gemini/common_utils.py](litellm/llms/gemini/common_utils.py)
- [litellm/llms/gemini/google_genai/transformation.py](litellm/llms/gemini/google_genai/transformation.py)
- [litellm/llms/gemini/realtime/transformation.py](litellm/llms/gemini/realtime/transformation.py)
- [litellm/llms/meta/realtime/transformation.py](litellm/llms/meta/realtime/transformation.py)
- [litellm/llms/mistral/audio_transcription/transformation.py](litellm/llms/mistral/audio_transcription/transformation.py)
- [litellm/llms/scaleway/audio_transcription/transformation.py](litellm/llms/scaleway/audio_transcription/transformation.py)
- [litellm/llms/vertex_ai/audio_transcription/gemini_transcribe_transformation.py](litellm/llms/vertex_ai/audio_transcription/gemini_transcribe_transformation.py)
- [litellm/llms/vertex_ai/audio_transcription/realtime_backend.py](litellm/llms/vertex_ai/audio_transcription/realtime_backend.py)
- [litellm/llms/vertex_ai/audio_transcription/realtime_transformation.py](litellm/llms/vertex_ai/audio_transcription/realtime_transformation.py)
- [litellm/llms/vertex_ai/audio_transcription/transformation.py](litellm/llms/vertex_ai/audio_transcription/transformation.py)
- [litellm/llms/vertex_ai/common_utils.py](litellm/llms/vertex_ai/common_utils.py)
- [litellm/llms/vertex_ai/context_caching/transformation.py](litellm/llms/vertex_ai/context_caching/transformation.py)
- [litellm/llms/vertex_ai/context_caching/vertex_ai_context_caching.py](litellm/llms/vertex_ai/context_caching/vertex_ai_context_caching.py)
- [litellm/llms/vertex_ai/count_tokens/context.py](litellm/llms/vertex_ai/count_tokens/context.py)
- [litellm/llms/vertex_ai/gemini/transformation.py](litellm/llms/vertex_ai/gemini/transformation.py)
- [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py](litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py)
- [litellm/llms/vertex_ai/google_genai/transformation.py](litellm/llms/vertex_ai/google_genai/transformation.py)
- [litellm/llms/vertex_ai/realtime/transformation.py](litellm/llms/vertex_ai/realtime/transformation.py)
- [litellm/llms/vertex_ai/vertex_ai_partner_models/main.py](litellm/llms/vertex_ai/vertex_ai_partner_models/main.py)
- [litellm/llms/vertex_ai/vertex_llm_base.py](litellm/llms/vertex_ai/vertex_llm_base.py)
- [litellm/proxy/response_polling/__init__.py](litellm/proxy/response_polling/__init__.py)
- [litellm/proxy/response_polling/background_streaming.py](litellm/proxy/response_polling/background_streaming.py)
- [litellm/proxy/response_polling/polling_handler.py](litellm/proxy/response_polling/polling_handler.py)
- [litellm/types/google_genai/adapters.py](litellm/types/google_genai/adapters.py)
- [litellm/types/google_genai/main.py](litellm/types/google_genai/main.py)
- [litellm/types/llms/gemini.py](litellm/types/llms/gemini.py)
- [litellm/types/llms/meta.py](litellm/types/llms/meta.py)
- [litellm/types/llms/vertex_ai.py](litellm/types/llms/vertex_ai.py)
- [litellm/types/llms/vertex_ai_gemini_transcription.py](litellm/types/llms/vertex_ai_gemini_transcription.py)
- [litellm/types/llms/vertex_ai_speech_to_text.py](litellm/types/llms/vertex_ai_speech_to_text.py)
- [tests/integration/providers/test_gemini_anyof_null_branches_wire.py](tests/integration/providers/test_gemini_anyof_null_branches_wire.py)
- [tests/integration/providers/test_openai_count_tokens_tools_wire.py](tests/integration/providers/test_openai_count_tokens_tools_wire.py)
- [tests/integration/providers/test_vertex_gemini_count_tokens_wire.py](tests/integration/providers/test_vertex_gemini_count_tokens_wire.py)
- [tests/integration/providers/test_vertex_partner_count_tokens_wire.py](tests/integration/providers/test_vertex_partner_count_tokens_wire.py)
- [tests/unit/google_genai/test_google_genai_adapter.py](tests/unit/google_genai/test_google_genai_adapter.py)
- [tests/unit/google_genai/test_google_genai_handler.py](tests/unit/google_genai/test_google_genai_handler.py)
- [tests/unit/llms/gemini/google_genai/test_google_genai_transformation.py](tests/unit/llms/gemini/google_genai/test_google_genai_transformation.py)
- [tests/unit/llms/gemini/realtime/test_gemini_realtime_transformation.py](tests/unit/llms/gemini/realtime/test_gemini_realtime_transformation.py)
- [tests/unit/llms/gemini/test_gemini_common_utils.py](tests/unit/llms/gemini/test_gemini_common_utils.py)
- [tests/unit/llms/gemini/test_gemini_tts.py](tests/unit/llms/gemini/test_gemini_tts.py)
- [tests/unit/llms/vertex_ai/context_caching/test_vertex_ai_context_caching.py](tests/unit/llms/vertex_ai/context_caching/test_vertex_ai_context_caching.py)
- [tests/unit/llms/vertex_ai/count_tokens/test_context.py](tests/unit/llms/vertex_ai/count_tokens/test_context.py)
- [tests/unit/llms/vertex_ai/gemini/test_vertex_and_google_ai_studio_gemini.py](tests/unit/llms/vertex_ai/gemini/test_vertex_and_google_ai_studio_gemini.py)
- [tests/unit/llms/vertex_ai/realtime/test_vertex_ai_realtime_transformation.py](tests/unit/llms/vertex_ai/realtime/test_vertex_ai_realtime_transformation.py)
- [tests/unit/llms/vertex_ai/test_vertex.py](tests/unit/llms/vertex_ai/test_vertex.py)
- [tests/unit/llms/vertex_ai/test_vertex_ai_common_utils.py](tests/unit/llms/vertex_ai/test_vertex_ai_common_utils.py)
- [tests/unit/proxy/proxy_server/test_routes_utils.py](tests/unit/proxy/proxy_server/test_routes_utils.py)
- [tests/unit/proxy/response_polling/test_response_polling_handler.py](tests/unit/proxy/response_polling/test_response_polling_handler.py)
- [tests/unit/router_strategy/test_savings_baseline.py](tests/unit/router_strategy/test_savings_baseline.py)
- [tests/unit/test_utils_get_model_info.py](tests/unit/test_utils_get_model_info.py)

</details>



## Purpose and Scope

This document details LiteLLM's integration with Google's Vertex AI Gemini models and Google AI Studio Gemini models. It covers the transformation logic that converts OpenAI-format requests to Gemini's native API format, handles model-specific features like thinking/reasoning, tool calling, and response schemas, manages both streaming and non-streaming responses, and implements context caching.

For information about other provider integrations, see [Provider Integrations](#2.4). For routing and load balancing across multiple providers, see [Router and Load Balancing](#2.3). For AWS Bedrock integration, see [Anthropic and AWS Bedrock Integration](#2.4.3).

Sources: [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py:1-10](), [litellm/llms/vertex_ai/common_utils.py:1-20]()

## System Architecture

### Provider Detection and Routing

LiteLLM uses a centralized provider detection system to route requests to the appropriate handler. For Vertex AI and Google AI Studio Gemini models, the system examines the model string via `get_vertex_ai_model_route` in `litellm/llms/vertex_ai/common_utils.py` to determine whether to use the Gemini configuration/handler or partner model handlers (`VertexAIPartnerModels`). Additionally, proxy endpoints under `litellm/proxy/google_endpoints/endpoints.py` directly host Google GenAI compatible routes like `:generateContent` and `:streamGenerateContent`.

Title: Vertex AI Routing and Code Entity Map
```mermaid
graph TB
    Request["completion(model=\"vertex_ai/gemini-2.0-flash\", messages=...)"]
    ProxyReq["POST /v1beta/models/{model}:generateContent<br/>litellm/proxy/google_endpoints/endpoints.py"]
    GetProvider["get_llm_provider()<br/>litellm/utils.py"]
    VertexRoute["get_vertex_ai_model_route()<br/>litellm/llms/vertex_ai/common_utils.py"]
    
    GeminiHandler["VertexGeminiConfig<br/>litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py"]
    PartnerHandler["VertexAIPartnerModels<br/>litellm/llms/vertex_ai/vertex_ai_partner_models/main.py"]
    GoogleAIStudioHandler["GoogleAIStudioGeminiConfig<br/>litellm/llms/gemini/chat/transformation.py"]
    
    Request --> GetProvider
    ProxyReq --> GetProvider
    GetProvider -->|"provider='vertex_ai'"| VertexRoute
    GetProvider -->|"provider='gemini'"| GoogleAIStudioHandler
    
    VertexRoute -->|"VertexAIModelRoute.GEMINI"| GeminiHandler
    VertexRoute -->|"VertexAIModelRoute.PARTNER_MODELS"| PartnerHandler
```

Sources: [litellm/llms/vertex_ai/common_utils.py:1-25](), [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py:162-175](), [litellm/proxy/google_endpoints/endpoints.py:17-30]()

### Core Classes and Responsibilities

| Class | File | Responsibility |
|-------|------|---------------|
| `VertexGeminiConfig` | `litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py` | Configuration, parameter mapping, request transformation for Vertex Gemini [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py:162-175]() |
| `GoogleAIStudioGeminiConfig` | `litellm/llms/gemini/chat/transformation.py` | Configuration and message transformations for Google AI Studio Gemini [litellm/llms/gemini/chat/transformation.py:27-113]() |
| `VertexBase` | `litellm/llms/vertex_ai/vertex_llm_base.py` | Authentication, credential loading, URL generation, and region handling [litellm/llms/vertex_ai/vertex_llm_base.py:105-136]() |
| `VertexAIError` | `litellm/llms/vertex_ai/common_utils.py` | Exception handling for Vertex AI errors [litellm/llms/vertex_ai/common_utils.py:148-156]() |
| `gemini_convert_messages_with_history` | `litellm/llms/vertex_ai/gemini/transformation.py` | Message format conversion [litellm/llms/vertex_ai/gemini/transformation.py:153-153]() |
| `ContextCachingEndpoints` | `litellm/llms/vertex_ai/context_caching/vertex_ai_context_caching.py` | Context caching management and API operations [litellm/llms/vertex_ai/context_caching/vertex_ai_context_caching.py:150-157]() |

Sources: [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py:162-175](), [litellm/llms/gemini/chat/transformation.py:27-113](), [litellm/llms/vertex_ai/vertex_llm_base.py:105-136](), [litellm/llms/vertex_ai/common_utils.py:148-156](), [litellm/llms/vertex_ai/gemini/transformation.py:153-153](), [litellm/llms/vertex_ai/context_caching/vertex_ai_context_caching.py:150-157]()

## Request Transformation Pipeline

The transformation from OpenAI format to Gemini format happens in multiple stages, handled within `VertexGeminiConfig`, `GoogleAIStudioGeminiConfig._transform_messages`, and the `transformation.py` module.

Title: Request Transformation Code Flow and Entity Mapping
```mermaid
graph TB
    OpenAIRequest["OpenAI Format Request<br/>{model, messages, tools, ...}"]
    
    ConfigMap["VertexGeminiConfig.map_openai_params()<br/>litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py"]
    AIStudioTransform["GoogleAIStudioGeminiConfig._transform_messages()<br/>litellm/llms/gemini/chat/transformation.py"]
    
    MessageTransform["gemini_convert_messages_with_history()<br/>litellm/llms/vertex_ai/gemini/transformation.py"]
    
    ToolTransform["_map_function()<br/>litellm/llms/vertex_ai/gemini/transformation.py"]
    
    RequestBody["RequestBody (Gemini Format)<br/>litellm/types/llms/vertex_ai.py"]
    
    OpenAIRequest --> ConfigMap
    OpenAIRequest --> AIStudioTransform
    ConfigMap --> MessageTransform
    AIStudioTransform --> MessageTransform
    MessageTransform --> ToolTransform
    ToolTransform --> RequestBody
```

Sources: [litellm/llms/vertex_ai/gemini/transformation.py:151-155](), [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py:162-175](), [litellm/llms/gemini/chat/transformation.py:116-148]()

### Parameter Mapping

The configuration classes translate OpenAI parameters to Gemini equivalents:

| OpenAI Parameter | Gemini Parameter | Notes |
|-----------------|------------------|-------|
| `max_tokens` / `max_completion_tokens` | `max_output_tokens` | Maximum output length [litellm/types/llms/vertex_ai.py:250]() |
| `stop` | `stop_sequences` | Stop sequences (max 5) [litellm/types/llms/vertex_ai.py:251]() |
| `temperature` | `temperature` | Sampling temperature [litellm/types/llms/vertex_ai.py:246]() |
| `top_p` | `top_p` | Nucleus sampling [litellm/types/llms/vertex_ai.py:247]() |
| `n` | `candidate_count` | Number of responses [litellm/types/llms/vertex_ai.py:249]() |
| `response_format` | `response_mime_type` + `response_schema` | JSON schema support [litellm/types/llms/vertex_ai.py:243-245]() |
| `reasoning_effort` / `thinking` | `thinkingConfig` | Thinking budget/level (Gemini 2.0+) [litellm/types/llms/vertex_ai.py:216-220]() |
| `tools` | `tools` | Function declarations [litellm/types/llms/vertex_ai.py:69]() |
| `tool_choice` | `toolConfig.functionCallingConfig` | Tool selection mode [litellm/types/llms/vertex_ai.py:177-180]() |

Sources: [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py:162-175](), [litellm/types/llms/vertex_ai.py:246-251](), [litellm/types/llms/vertex_ai.py:216-220](), [litellm/types/llms/vertex_ai.py:69](), [litellm/types/llms/vertex_ai.py:177-180]()

## Message Transformation

### Converting Messages to Gemini Format

LiteLLM converts OpenAI's message format to Gemini's `ContentType` structure. The transformation handles system messages, multi-turn conversations, media resolution, and file conversions using `gemini_convert_messages_with_history` [litellm/llms/vertex_ai/gemini/transformation.py:153]() and Google AI Studio's base64 inline media converters [litellm/llms/gemini/chat/transformation.py:116-148]().

Title: Message Structure Conversion
```mermaid
graph LR
    subgraph "OpenAI Space"
        OAIMsg["messages: [<br/>{role: 'system', content: '...'},<br/>{role: 'user', content: '...'}<br/>]"]
    end
    
    subgraph "Transformation Logic"
        SysMsg["Extract System Messages<br/>SystemInstructions<br/>litellm/types/llms/vertex_ai.py"]
        UserMsg["User Messages<br/>ContentType(role='user')<br/>litellm/types/llms/vertex_ai.py"]
        AssistantMsg["Assistant Messages<br/>ContentType(role='model')<br/>litellm/types/llms/vertex_ai.py"]
    end
    
    subgraph "Gemini Space"
        GeminiReq["RequestBody:<br/>systemInstruction: {parts: [...]}<br/>contents: [...]"]
    end
    
    OAIMsg --> SysMsg
    OAIMsg --> UserMsg
    OAIMsg --> AssistantMsg
    
    SysMsg --> GeminiReq
    UserMsg --> GeminiReq
    AssistantMsg --> GeminiReq
```

Sources: [litellm/llms/vertex_ai/gemini/transformation.py:153](), [litellm/types/llms/vertex_ai.py:133-135](), [litellm/llms/gemini/chat/transformation.py:116-148]()

### System Message Handling

Gemini models handle system messages distinctly:
1. **System Instructions**: System messages are extracted into the `systemInstruction` field rather than the standard `contents` array [litellm/types/llms/vertex_ai.py:133-135]().
2. **Merging**: Multiple system messages are concatenated into a single system instruction list of `PartType` [litellm/types/llms/vertex_ai.py:133-135]().
3. **Cache Control**: System instructions support ephemeral prompt caching via `cache_control` blocks.

Sources: [litellm/types/llms/vertex_ai.py:133-135]()

### Content Types Support

Gemini supports multiple content types through the `PartType` and `HttpxPartType` structures defined in `litellm/types/llms/vertex_ai.py`:

| Content Type | OpenAI Format | Gemini Format |
|-------------|---------------|---------------|
| Text | `{type: "text", text: "..."}` | `{text: "..."}` [litellm/types/llms/vertex_ai.py:61-62]() |
| Images | `{type: "image_url", image_url: {...}}` | `{inline_data: {mime_type: "...", data: "..."}}` [litellm/types/llms/vertex_ai.py:63]() |
| Files (GCS) | `{type: "file", file: {...}}` | `{file_data: {mime_type: "...", file_uri: "..."}}` [litellm/types/llms/vertex_ai.py:64]() |
| Function Calls | `tool_calls: [{function: {...}}]` | `{function_call: {name: "...", args: {...}}}` [litellm/types/llms/vertex_ai.py:65]() |
| Function Results | `{type: "tool", content: "...", tool_call_id: "..."}` | `{function_response: {name: "...", response: {...}}}` [litellm/types/llms/vertex_ai.py:66]() |

Sources: [litellm/types/llms/vertex_ai.py:61-71]()

## Tool Calling and Function Integration

### Function Declaration Transformation

LiteLLM transforms OpenAI-style tools into Gemini's `FunctionDeclaration` format, stripping strictness and additional properties when required by older model versions [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py:103-103]().

Title: Tool Schema Transformation
```mermaid
graph TB
    subgraph "OpenAI Tool Schema"
        OAITool["tools: [{type: 'function', function: {...}}]"]
    end
    
    subgraph "Transformation"
        MapFunc["remove_additional_properties()<br/>remove_strict_from_schema()<br/>litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py"]
        BuildSchema["build_vertex_schema()<br/>litellm/llms/vertex_ai/common_utils.py"]
    end
    
    subgraph "Gemini Tool Schema"
        GeminiTool["tools: [Tools({function_declarations: [...]})]"]
    end
    
    OAITool --> MapFunc
    MapFunc --> BuildSchema
    BuildSchema --> GeminiTool
```

Sources: [litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py:103-103](), [litellm/llms/vertex_ai/common_utils.py:106-107](), [litellm/types/llms/vertex_ai.py:162-167]()

### Special Tool Types

Gemini supports several special built-in tool types:
- **Google Search**: Grounded web search using retrieval configuration [litellm/types/llms/vertex_ai.py:169-175]().
- **Code Execution**: Execute Python code in a sandbox using `executableCode` [litellm/types/llms/vertex_ai.py:81-84]().

Sources: [litellm/types/llms/vertex_ai.py:81-84](), [litellm/types/llms/vertex_ai.py:169-175]()

## Reasoning and Thinking Support

### Thinking Configuration

Gemini models support extended thinking for complex reasoning tasks. LiteLLM maps the `reasoning_effort` and `thinking` parameters to Gemini's `thinkingConfig` via `GeminiThinkingConfig` [litellm/types/llms/vertex_ai.py:216-220]() using constants defined in `litellm/constants.py` and referenced in `litellm/llms/vertex_ai/gemini/vertex_and_google_ai_studio_gemini.py`.

**Gemini 2.5/2.x Models (thinkingBudget):**
- `"minimal"`: `DEFAULT_REASONING_EFFORT_MINIMAL_THINKING_BUDGET` [litellm/constants.py:27-31]()
- `"low"`: `DEFAULT_REASONING_EFFORT_LOW_THINKING_BUDGET` [litellm/constants.py:24]()
- `"medium"`: `DEFAULT_REASONING_EFFORT_MEDIUM_THINKING_BUDGET` [litellm/constants.py:25]()
- `"high"`: `DEFAULT_REASONING_EFFORT_HIGH_THINKING_BUDGET` [litellm/constants.py:24]()

**Gemini 3+ Models (thinkingLevel):**
For newer Gemini models, LiteLLM supports `thinkingLevel` mapped to `minimal`, `low`, `medium`, or `high` [litellm/types/llms/vertex_ai.py:219]().

Sources: [litellm/constants.py:21-31](), [litellm/types/llms/vertex_ai.py:216-220]()

## Context Caching

LiteLLM supports Gemini's context caching through `ContextCachingEndpoints` in `litellm/llms/vertex_ai/context_caching/vertex_ai_context_caching.py`.
- **TTL Support**: Caching requests can be configured with an ephemeral `ttl` (Time To Live) in seconds.
- **Transformation**: `transform_openai_messages_to_gemini_context_caching` handles the conversion of messages for context caching [litellm/llms/vertex_ai/context_caching/transformation.py:28-28]().
- **Target Resolution**: `_cache_target` resolves the correct project, location, and model configuration for cache items [litellm/llms/vertex_ai/context_caching/vertex_ai_context_caching.py:102-114]().

Sources: [litellm/llms/vertex_ai/context_caching/vertex_ai_context_caching.py:102-157](), [litellm/llms/vertex_ai/context_caching/transformation.py:25-29]()

## Response Format and Schema Support

Gemini supports structured outputs through response schemas:
1. **OpenAPI format**: `parameters` field within `FunctionDeclaration` uses OpenAPI schema with uppercase types (e.g., `STRING`, `OBJECT`) for compatibility with Vertex models [litellm/types/llms/vertex_ai.py:137-140]().
2. **JSON Schema format**: `response_schema` and `response_mime_type` can be specified in generation configs for structured outputs.

Sources: [litellm/types/llms/vertex_ai.py:137-140]()

## Authentication

Vertex AI authentication is managed by the `VertexBase` class in `litellm/llms/vertex_ai/vertex_llm_base.py`:
- **Service Account Key**: Loaded from file paths or direct JSON strings.
- **Asynchronous Token Refresh**: Includes single-flight asynchronous token refreshing protected by locks (`_async_refresh_locks`) to prevent thundering herd issues under high concurrency [litellm/llms/vertex_ai/vertex_llm_base.py:105-136]().

Sources: [litellm/llms/vertex_ai/vertex_llm_base.py:105-136]()

---

