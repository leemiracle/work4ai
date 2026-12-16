<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · extra page Preset Provider Adapters · fetched 2026-11-19 -->

# Preset Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [kirara_ai/ioc/container.py](kirara_ai/ioc/container.py)
- [kirara_ai/llm/format/embedding.py](kirara_ai/llm/format/embedding.py)
- [kirara_ai/llm/format/request.py](kirara_ai/llm/format/request.py)
- [kirara_ai/llm/format/response.py](kirara_ai/llm/format/response.py)
- [kirara_ai/memory/persistences/base.py](kirara_ai/memory/persistences/base.py)
- [kirara_ai/plugins/llm_preset_adapters/__init__.py](kirara_ai/plugins/llm_preset_adapters/__init__.py)
- [kirara_ai/plugins/llm_preset_adapters/alibabacloud_adapter.py](kirara_ai/plugins/llm_preset_adapters/alibabacloud_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py](kirara_ai/plugins/llm_preset_adapters/claude_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/deepseek_adapter.py](kirara_ai/plugins/llm_preset_adapters/deepseek_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/gemini_adapter.py](kirara_ai/plugins/llm_preset_adapters/gemini_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/minimax_adapter.py](kirara_ai/plugins/llm_preset_adapters/minimax_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/mistral_adapter.py](kirara_ai/plugins/llm_preset_adapters/mistral_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/moonshot_adapter.py](kirara_ai/plugins/llm_preset_adapters/moonshot_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/ollama_adapter.py](kirara_ai/plugins/llm_preset_adapters/ollama_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/openai_adapter.py](kirara_ai/plugins/llm_preset_adapters/openai_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/openrouter_adapter.py](kirara_ai/plugins/llm_preset_adapters/openrouter_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/setup.py](kirara_ai/plugins/llm_preset_adapters/setup.py)
- [kirara_ai/plugins/llm_preset_adapters/siliconflow_adapter.py](kirara_ai/plugins/llm_preset_adapters/siliconflow_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/tencentcloud_adapter.py](kirara_ai/plugins/llm_preset_adapters/tencentcloud_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/volcengine_adapter.py](kirara_ai/plugins/llm_preset_adapters/volcengine_adapter.py)
- [kirara_ai/plugins/llm_preset_adapters/voyage_adapter.py](kirara_ai/plugins/llm_preset_adapters/voyage_adapter.py)
- [pyproject.toml](pyproject.toml)
- [tests/llm_adapters/test_ollama_adapter.py](tests/llm_adapters/test_ollama_adapter.py)

</details>



## Purpose and Scope
The `LLMPresetAdaptersPlugin` provides concrete implementations of LLM backend adapters for major commercial and open-source model providers. It implements chat completion, embedding, and re-ranking protocols by translating unified framework-level data structures (`LLMChatRequest`, `LLMEmbeddingRequest`, `LLMReRankRequest`) into provider-specific API payloads.

Sources: `[kirara_ai/plugins/llm_preset_adapters/__init__.py:22-66]()`

---

## Plugin Registration and Architecture

The preset adapters are bundled inside a plugin module that registers all available backends into the global LLM registry during application initialization (`on_load`). 

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Plugin Initialization"] --> B["Register OpenAI Provider"]
      A --> C["Register Claude Provider"]
      A --> D["Register Voyage Embedding/Rerank"]
    end

    subgraph "Code Entity Space"
      E["LLMPresetAdaptersPlugin.on_load"] --> F["llm_registry.register('OpenAI', OpenAIAdapter, OpenAIConfig)"]
      E --> G["llm_registry.register('Claude', ClaudeAdapter, ClaudeConfig)"]
      E --> H["llm_registry.register('Voyage', VoyageAdapter, VoyageConfig)"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources: `[kirara_ai/plugins/llm_preset_adapters/__init__.py:22-66]()`

---

## OpenAI-Compatible Base Adapters and Derivatives

The OpenAI adapter architecture serves as the foundation for multiple OpenAI-compatible APIs (including DeepSeek, Moonshot, SiliconFlow, TencentCloud, AlibabaCloud, and OpenRouter). The core implementation resides in `OpenAIAdapterChatBase`.

### Core Classes and Functions
- `OpenAIConfig`: Pydantic configuration model defining `api_key` and `api_base` parameters.
- `OpenAIAdapterChatBase`: Inherits from `LLMBackendAdapter`, `AutoDetectModelsProtocol`, and `LLMChatProtocol`. Implements synchronous `chat()` requests.
- `convert_llm_chat_message_to_openai_message`: Converts internal multi-modal parts (text, image, tool calls/results) into OpenAI message structures using `MediaManager` to resolve media references.
- `convert_tools_to_openai_format`: Maps framework `Tool` declarations into OpenAI function definitions.

Derivatives such as `DeepSeekAdapter` and `MoonshotAdapter` subclass `OpenAIAdapterChatBase` with preset `api_base` URLs.

```mermaid
graph TD
    subgraph "Natural Language Space"
      Req["User Chat Request"] --> Conv["Convert Messages & Tools"]
      Conv --> Post["HTTP POST /chat/completions"]
      Post --> Resp["Parse OpenAI Response"]
    end

    subgraph "Code Entity Space"
      ReqCs["LLMChatRequest"] --> ConvCs["convert_llm_chat_message_to_openai_message()"]
      ConvCs --> BaseCs["OpenAIAdapterChatBase.chat()"]
      BaseCs --> PostCs["requests.post()"]
      PostCs --> RespCs["LLMChatResponse"]
    end

    Req -.-> ReqCs
    Conv -.-> ConvCs
    Post -.-> BaseCs
    Resp -.-> RespCs
```

Sources: `[kirara_ai/plugins/llm_preset_adapters/openai_adapter.py:25-161]()`, `[kirara_ai/plugins/llm_preset_adapters/deepseek_adapter.py:4-10](), [kirara_ai/plugins/llm_preset_adapters/moonshot_adapter.py:6-12]()`

---

## Native and Special Protocol Adapters

Adapters for Claude, Gemini, and Ollama implement distinct wire protocols that diverge from the OpenAI specification.

### Claude Adapter (`Anthropic`)
- **Configuration:** Defined by `ClaudeConfig` with default `api_base` pointing to `https://api.anthropic.com/v1`.
- **Implementation:** `ClaudeAdapter` handles system prompts separately from chat messages, translates tool definitions via `convert_tools_to_claude_format()`, and parses `tool_use` blocks from the response content array.

Sources: `[kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:22-155]()`

### Gemini Adapter (`Google Generative AI`)
- **Configuration:** Defined by `GeminiConfig` using Google Generative Language endpoints.
- **Implementation:** `GeminiAdapter` structures requests around `generateContent` endpoints, translates parts into `inline_data` or `functionCall` blocks, and handles safety settings (`SAFETY_SETTINGS`) to prevent content blocking during agentic interactions.

Sources: `[kirara_ai/plugins/llm_preset_adapters/gemini_adapter.py:24-173]()`

### Ollama Adapter (`Local Execution`)
- **Configuration:** Defined by `OllamaConfig` targeting local endpoints (`http://localhost:11434`).
- **Implementation:** `OllamaAdapter` converts messages and tool definitions for local model inference via `/api/chat` and supports local embedding computation via `/api/embeddings`.

Sources: `[kirara_ai/plugins/llm_preset_adapters/ollama_adapter.py:25-172]()`

---

## Embedding and Rerank Support

Specialized providers like Voyage handle dense vector embeddings and cross-encoder re-ranking.

### Voyage Adapter
- **Protocols:** Implements `LLMEmbeddingProtocol` and `LLMReRankProtocol`.
- **Methods:**
  - `embed()`: Automatically dispatches between text embedding (`_text_embedding`) and multi-modal embedding (`_multi_modal_embedding`) depending on whether image contents are present in the request payload.
  - `rerank()`: Calls `/v1/rerank` to score document relevance against a query string.

Sources: `[kirara_ai/plugins/llm_preset_adapters/voyage_adapter.py:70-177]()`

---

