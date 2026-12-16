<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 3 LLM Provider System · fetched 2026-11-16 -->

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/llm_providers/provider_factory.py](src/services/llm_providers/provider_factory.py)
- [src/services/llm_service.py](src/services/llm_service.py)
- [src/services/message_format_service.py](src/services/message_format_service.py)
- [src/services/models/llm_models.py](src/services/models/llm_models.py)
- [src/services/models/provider_types.py](src/services/models/provider_types.py)

</details>



The **LLM Provider System** is a modular abstraction layer that allows BinAssist to interface with a wide variety of Large Language Model (LLM) backends. By decoupling the core analysis logic from specific API implementations, BinAssist supports local models (Ollama, LM Studio), commercial platforms (OpenAI, Anthropic, Gemini), and specialized subscription-based access via OAuth.

The system is built on three pillars: a **Factory Pattern** for dynamic instantiation, an **Adapter Pattern** for message format translation, and a robust **Retry Mechanism** for handling rate limits and network instability.

### Core Architecture Overview

The architecture bridges the gap between the generic internal representation of chat interactions and the heterogeneous requirements of external providers.

#### Provider Logic Flow
This diagram illustrates how a request from a BinAssist controller (like the Query Tab) flows through the abstraction layer to a concrete implementation.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["LLMService"] -- "get_active_provider()" --> B["LLMProviderFactory"]
        B -- "instantiates" --> C["BaseLLMProvider"]
        C -- "specializes" --> D["OpenAIPlatformApiProvider"]
        C -- "specializes" --> E["OllamaProvider"]
        C -- "specializes" --> F["GeminiOAuthProvider"]
        
        G["MessageFormatService"] -- "to_native_format()" --> H["MessageFormatAdapter"]
    end

    subgraph "Natural Language Space"
        I["User Query / Macro"] --> A
        D -- "HTTPS / JSON" --> J["OpenAI API"]
        E -- "Localhost" --> K["Ollama Server"]
        F -- "OAuth / Proxy" --> L["Google Code Assist"]
    end

    A -- "Uses" --> G
```
**Sources:** [src/services/llm_service.py:40-58](), [src/services/llm_providers/provider_factory.py:29-39](), [src/services/message_format_service.py:33-55]()

### Provider Abstraction & Factory

The `LLMProviderFactory` [src/services/llm_providers/provider_factory.py:29-34]() is the central registry for all supported LLM backends. It maps `ProviderType` [src/services/models/provider_types.py:17-45]() enums to specific factory implementations that know how to initialize a provider with its required configuration (URLs, keys, timeouts).

Every provider inherits from `BaseLLMProvider` [src/services/llm_providers/base_provider.py:39-43](), which provides:
*   **Standardized Interface:** Methods for `chat_completion`, `chat_completion_stream`, and `generate_embeddings`.
*   **Rate Limit Handling:** An automated retry mechanism `_with_rate_limit_retry` [src/services/llm_providers/base_provider.py:125-144]() that uses exponential backoff and jitter.
*   **OAuth Persistence:** Logic to update refreshed credentials back to the database [src/services/llm_providers/base_provider.py:88-119]().

For details on the registry and base class capabilities, see [Provider Abstraction & Factory](#3.1).

### Message Format Adaptation

Because different LLMs use different JSON structures for chat history and tool calls (e.g., Anthropic's content blocks vs. OpenAI's tool_calls array), BinAssist uses the `MessageFormatService` [src/services/message_format_service.py:1-6]().

The `MessageFormatAdapter` [src/services/message_format_service.py:33-55]() interface allows each provider to:
1.  **Serialize:** Convert internal `ChatMessage` [src/services/models/llm_models.py:51-59]() objects to native API formats.
2.  **Deserialize:** Parse native responses back into normalized `ChatResponse` objects.
3.  **Display:** Extract simplified text for the UI logs.

| Adapter Class | Target Format | Key Characteristic |
| :--- | :--- | :--- |
| `OpenAIMessageAdapter` | OpenAI / Compatible | Uses `tool_calls` array and `role: assistant` |
| `AnthropicMessageAdapter` | Claude API | Uses `content` arrays with `type: tool_use` |
| `GeminiMessageAdapter` | Native Gemini | Uses `contents` and `parts` structure |

**Sources:** [src/services/message_format_service.py:57-183](), [src/services/message_format_service.py:185-200]()

### Supported Providers & OAuth

BinAssist supports a wide range of deployment scenarios, from completely offline air-gapped environments to cloud-scale reasoning.

*   **Platform APIs:** Direct access via API keys for OpenAI, Anthropic, Gemini, and X.ai.
*   **Local Backends:** Integration with Ollama and LM Studio for privacy-conscious analysis.
*   **Subscription Proxies:** Specialized providers like `OpenAIOAuthProvider` [src/services/llm_providers/openai_oauth_provider.py:24-45]() and `GeminiOAuthProvider` [src/services/llm_providers/gemini_oauth_provider.py:99-106]() allow users to leverage their ChatGPT Pro or Google Code Assist subscriptions. These implement complex PKCE OAuth flows to manage session tokens.

For a list of all supported models and configuration parameters, see [Supported Providers & Configuration](#3.2).
For details on the authentication handshake and token refresh logic, see [OAuth Authentication Flows](#3.3).

### LLM Capabilities Mapping
The system tracks what each provider is capable of via the `ProviderType` helper methods.

```mermaid
graph LR
    subgraph "Capabilities"
        Embed["Supports Embeddings"]
        Tools["Supports Tool Calls"]
        Stream["Supports Streaming"]
    end

    subgraph "Provider Implementations"
        OP["OPENAI_PLATFORM"]
        AP["ANTHROPIC_PLATFORM"]
        OL["OLLAMA"]
        GO["GEMINI_OAUTH"]
    end

    OP --> Embed & Tools & Stream
    AP --> Tools & Stream
    OL --> Embed & Stream
    GO --> Tools & Stream
```
**Sources:** [src/services/models/provider_types.py:140-180]()

---

