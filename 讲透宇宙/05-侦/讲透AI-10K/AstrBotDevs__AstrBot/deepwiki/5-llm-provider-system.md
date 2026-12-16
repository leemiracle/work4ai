<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 5 LLM Provider System · fetched 2026-11-19 -->

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/provider/entities.py](astrbot/core/provider/entities.py)
- [astrbot/core/provider/provider.py](astrbot/core/provider/provider.py)
- [astrbot/core/provider/sources/anthropic_source.py](astrbot/core/provider/sources/anthropic_source.py)
- [astrbot/core/provider/sources/gemini_source.py](astrbot/core/provider/sources/gemini_source.py)
- [astrbot/core/provider/sources/openai_source.py](astrbot/core/provider/sources/openai_source.py)
- [astrbot/core/provider/sources/zhipu_source.py](astrbot/core/provider/sources/zhipu_source.py)
- [astrbot/core/utils/network_utils.py](astrbot/core/utils/network_utils.py)
- [tests/test_anthropic_kimi_code_provider.py](tests/test_anthropic_kimi_code_provider.py)
- [tests/test_gemini_source.py](tests/test_gemini_source.py)
- [tests/test_openai_source.py](tests/test_openai_source.py)
- [tests/unit/test_network_utils.py](tests/unit/test_network_utils.py)

</details>



The LLM Provider System abstracts interactions with AI service providers (such as OpenAI, Anthropic, Google Gemini, and Dashscope) and manages their lifecycle, configuration, and execution. This system enables AstrBot to support multiple provider capability types—including chat completion, speech-to-text (STT), text-to-speech (TTS), embedding, and rerank—through a unified interface while supporting dynamic provider switching, credential management, and automated error recovery.

For agent execution and tool calling built on top of this provider system, see [Agent System and Tool Execution](#6). For configuration details of provider settings, see [Provider Settings Configuration](#2.2.3).

---

## Architecture Overview

The provider system implements a modular architecture composed of an abstraction layer (`AbstractProvider` [astrbot/core/provider/provider.py:27-28]()), an implementation layer containing specific provider adapters [astrbot/core/provider/sources/openai_source.py:47-51](), and a management layer managed by `ProviderManager` [astrbot/core/provider/manager.py:33-75](). 

### Provider Architecture Class Mapping

```mermaid
graph TB
    subgraph ManagementLayer["Management Layer"]
        PM["ProviderManager astrbot/core/provider/manager.py"]
        ACM["AstrBotConfigManager astrbot/core/config/astrbot_config_mgr.py"]
        Registry["provider_cls_map astrbot/core/provider/register.py"]
    end
    
    subgraph AbstractionLayer["Abstraction Layer"]
        AP["AbstractProvider astrbot/core/provider/provider.py"]
        P["Provider astrbot/core/provider/provider.py"]
        STT["STTProvider astrbot/core/provider/provider.py"]
        TTS["TTSProvider astrbot/core/provider/provider.py"]
        EMB["EmbeddingProvider astrbot/core/provider/provider.py"]
        RRK["RerankProvider astrbot/core/provider/provider.py"]
    end
    
    subgraph ImplementationLayer["Implementation Layer"]
        OPENAI["ProviderOpenAIOfficial astrbot/core/provider/sources/openai_source.py"]
        GEMINI["ProviderGoogleGenAI astrbot/core/provider/sources/gemini_source.py"]
        ANTHROPIC["ProviderAnthropic astrbot/core/provider/sources/anthropic_source.py"]
    end
    
    subgraph DataEntities["Data Entities"]
        PR["ProviderRequest astrbot/core/provider/entities.py"]
        LR["LLMResponse astrbot/core/provider/entities.py"]
        TU["TokenUsage astrbot/core/provider/entities.py"]
        TCR["ToolCallsResult astrbot/core/provider/entities.py"]
    end
    
    ACM --> PM
    PM --> Registry
    Registry --> AP
    
    AP --> P
    AP --> STT
    AP --> TTS
    AP --> EMB
    AP --> RRK
    
    P --> OPENAI
    P --> GEMINI
    P --> ANTHROPIC
    
    OPENAI --> PR
    OPENAI --> LR
    LR --> TU
    LR --> TCR
```

For detailed information on the base class design, see [Provider Architecture and Abstraction](#5.1).

Sources: [astrbot/core/provider/manager.py:33-75](), [astrbot/core/provider/provider.py:27-64](), [astrbot/core/provider/entities.py:38-55](), [astrbot/core/provider/sources/openai_source.py:47-51](), [astrbot/core/provider/sources/gemini_source.py:42-46](), [astrbot/core/provider/sources/anthropic_source.py:33-37]()

---

## Provider Type Hierarchy and Capabilities

The system defines specialized provider capability types grouped under `ProviderType` [astrbot/core/provider/entities.py:29-35](), where each class extends `AbstractProvider` [astrbot/core/provider/provider.py:27-28]() with specific method signatures.

### Provider Class Structure

```mermaid
classDiagram
    class AbstractProvider {
        +provider_config: dict
        +model_name: str
        +set_model(model_name)
        +get_model() str
        +meta() ProviderMeta
        +test() None
    }
    
    class Provider {
        +provider_settings: dict
        +get_current_key() str
        +get_keys() list
        +set_key(key)
        +get_models() list
        +text_chat(...) LLMResponse
        +text_chat_stream(...) AsyncGenerator
    }
    
    class STTProvider {
        +get_text(audio_url) str
    }
    
    class TTSProvider {
        +get_audio(text) str
    }
    
    class EmbeddingProvider {
        +get_embedding(text) list
    }

    class RerankProvider {
        +rerank(query, documents) RerankResult
    }
    
    AbstractProvider <|-- Provider
    AbstractProvider <|-- STTProvider
    AbstractProvider <|-- TTSProvider
    AbstractProvider <|-- EmbeddingProvider
    AbstractProvider <|-- RerankProvider
    
    Provider <|-- ProviderOpenAIOfficial
    Provider <|-- ProviderGoogleGenAI
    Provider <|-- ProviderAnthropic
```

| Provider Capability Type | Purpose | Key Methods | Implementation Reference |
|-------------------------|---------|-------------|--------------------------|
| `Provider` | Chat completion with LLMs | `text_chat()`, `text_chat_stream()` | `ProviderOpenAIOfficial` [astrbot/core/provider/sources/openai_source.py:51-52]() |
| `STTProvider` | Speech-to-text transcription | `get_text(audio_url)` | `STTProvider` [astrbot/core/provider/provider.py:20-20]() |
| `TTSProvider` | Text-to-speech synthesis | `get_audio(text)` | `TTSProvider` [astrbot/core/provider/provider.py:21-21]() |
| `EmbeddingProvider` | Vector embeddings | `get_embedding(text)` | `EmbeddingProvider` [astrbot/core/provider/provider.py:22-22]() |
| `RerankProvider` | Cross-encoder reranking | `rerank(query, documents)` | `RerankProvider` [astrbot/core/provider/provider.py:23-23]() |

For details on specific adapters and service integrations, see [Provider Implementations](#5.2).

Sources: [astrbot/core/provider/provider.py:27-206](), [astrbot/core/provider/entities.py:29-35](), [astrbot/core/provider/sources/openai_source.py:51-52]()

---

## Provider Request and Execution Lifecycle

The lifecycle of an inference request bridges callers/agents to specific client libraries through standardized request formatting and retry decorators.

### Provider Request and Execution Lifecycle

```mermaid
sequenceDiagram
    participant User as "Caller / Agent"
    participant Prov as "Provider.text_chat() astrbot/core/provider/provider.py"
    participant Req as "ProviderRequest astrbot/core/provider/entities.py"
    participant Retry as "retry_provider_request astrbot/core/provider/sources/request_retry.py"
    participant API as "AsyncOpenAI / AsyncAnthropic / Client"

    User->>Prov: "text_chat(prompt, contexts)"
    Prov->>Req: "assemble_context() / _prepare_chat_payload()"
    Prov->>Retry: "retry_provider_request(...)"
    Retry->>API: "client.chat.completions.create(...)"
    API-->>Retry: "ChatCompletion response"
    Retry-->>Prov: "Raw API response"
    Prov-->>User: "LLMResponse astrbot/core/provider/entities.py"
```

Sources: [astrbot/core/provider/provider.py:96-173](), [astrbot/core/provider/entities.py:91-117](), [astrbot/core/provider/sources/request_retry.py]()

---

## Sub-Topics and Child Pages Overview

- **Provider Architecture and Abstraction:** For details on the base class design, see [Provider Architecture and Abstraction](#5.1).
- **Provider Implementations:** For details on OpenAI, Anthropic, Gemini, Dashscope, MiraRouter and other adapters, see [Provider Implementations](#5.2).
- **Provider Configuration: Sources vs Instances:** For complete configuration rules and schema design, see [Provider Configuration: Sources vs Instances](#5.3).
- **Provider Manager and Lifecycle:** For details on initialization sequences and teardown lifecycle, see [Provider Manager and Lifecycle](#5.4).
- **Request and Response Data Structures:** For specifications on data structures and message format conversions, see [Request and Response Data Structures](#5.5).
- **Context Management and Compression:** For conversation context handling, truncation, and LLM-based compression, see [Context Management and Compression](#5.6).
- **Streaming Response Handling:** For SSE streaming, chunk processing, and platform-specific streaming modes, see [Streaming Response Handling](#5.7).
- **Error Handling and Retry Logic:** For rate limiting, API key rotation, context length errors, and fallback strategies, see [Error Handling and Retry Logic](#5.8).

Sources: [astrbot/core/provider/provider.py](), [astrbot/core/provider/manager.py]()

---

