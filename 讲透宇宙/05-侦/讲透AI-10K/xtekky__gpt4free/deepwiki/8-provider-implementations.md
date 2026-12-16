<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 8 Provider Implementations · fetched 2026-11-19 -->

# Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/Pollinations.py](g4f/Provider/Pollinations.py)
- [g4f/Provider/Qwen.py](g4f/Provider/Qwen.py)
- [g4f/Provider/local/Ollama.py](g4f/Provider/local/Ollama.py)
- [g4f/Provider/needs_auth/Azure.py](g4f/Provider/needs_auth/Azure.py)
- [g4f/Provider/needs_auth/GeminiPro.py](g4f/Provider/needs_auth/GeminiPro.py)
- [g4f/Provider/needs_auth/Groq.py](g4f/Provider/needs_auth/Groq.py)
- [g4f/Provider/needs_auth/Nvidia.py](g4f/Provider/needs_auth/Nvidia.py)
- [g4f/Provider/needs_auth/OpenRouter.py](g4f/Provider/needs_auth/OpenRouter.py)
- [g4f/Provider/needs_auth/OpenaiAccount.py](g4f/Provider/needs_auth/OpenaiAccount.py)

</details>



This document covers the implementation details of individual providers in the g4f system. Providers are the core components that interface with various AI service backends (OpenAI, Google, Microsoft, local models, etc.) to generate responses. Each provider implements a standard interface while handling service-specific authentication, request formatting, and response parsing.

For information about the provider selection mechanism and failover logic, see [Provider Selection & AnyProvider](#7.2). For authentication management, see [Authentication & Session Management](#9).

## Provider Architecture

The g4f provider system is built on a multi-tier class hierarchy that provides increasing levels of abstraction and functionality.

```mermaid
graph TB
    BaseProvider["BaseProvider"]
    AbstractProvider["AbstractProvider"]
    AsyncProvider["AsyncProvider"]
    AsyncGeneratorProvider["AsyncGeneratorProvider"]
    ProviderModelMixin["ProviderModelMixin"]
    RaiseErrorMixin["RaiseErrorMixin"]
    
    BaseProvider --> AbstractProvider
    AbstractProvider --> AsyncProvider
    AbstractProvider --> AsyncGeneratorProvider
    AsyncGeneratorProvider --> ProviderModelMixin
    AsyncGeneratorProvider --> RaiseErrorMixin
    
    OpenaiTemplate["OpenaiTemplate"]
    ProviderModelMixin --> OpenaiTemplate
    RaiseErrorMixin --> OpenaiTemplate
    
    ConcreteProviders["Azure, Groq, Nvidia, GeminiPro, OpenRouter, Ollama"]
    OpenaiTemplate --> ConcreteProviders
    
    SpecializedProviders["OpenaiAccount, Copilot, Pollinations, Qwen"]
    AsyncGeneratorProvider --> SpecializedProviders
```

**Sources:** [g4f/providers/types.py:3-6](), [g4f/providers/base_provider.py:5-15](), [g4f/providers/base_provider.py:105-108](), [g4f/Provider/template/OpenaiTemplate.py:18-34]()

The hierarchy consists of:
1. **`BaseProvider`**: Minimal interface defining `working`, `needs_auth`, and metadata attributes [g4f/providers/types.py:3-6]().
2. **`AsyncProvider`**: Implements asynchronous execution via `create_async()` [g4f/providers/base_provider.py:5-15]().
3. **`AsyncGeneratorProvider`**: The primary base for streaming providers, implementing synchronous completion handling [g4f/providers/base_provider.py:105-108]().
4. **`ProviderModelMixin`**: Adds standardized model discovery and listing capabilities [g4f/Provider/template/OpenaiTemplate.py:18-18]().

---

## Provider Implementation Patterns

### OpenaiTemplate System
The `OpenaiTemplate` class is a reusable base for any provider that follows the OpenAI API specification (`v1/chat/completions`). It handles SSE streaming, API key validation, and model discovery automatically [g4f/Provider/template/OpenaiTemplate.py:18-180](). Providers like `Groq`, `Nvidia`, `GeminiPro`, and `OpenRouter` inherit from `OpenaiTemplate` [g4f/Provider/needs_auth/Groq.py:6-6](), [g4f/Provider/needs_auth/Nvidia.py:6-6](), [g4f/Provider/needs_auth/GeminiPro.py:6-6](), [g4f/Provider/needs_auth/OpenRouter.py:6-6]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        Template["OpenaiTemplate"]
        BaseURL["base_url"]
        AuthMethod["test_api_key()"]
        DiscoveryMethod["get_models()"]
        GeneratorMethod["create_async_generator()"]
    end

    subgraph "Natural Language Space"
        Service["AI Service Provider"]
        Endpoint["API Endpoint"]
        Key["API Key"]
        Models["Available Models"]
    end

    Service --- Template
    Endpoint --- BaseURL
    Key --- AuthMethod
    Models --- DiscoveryMethod
    GeneratorMethod --- Endpoint
```

**Sources:** [g4f/Provider/template/OpenaiTemplate.py:18-180]()

### Complex & Direct Implementations
Advanced providers bypass `OpenaiTemplate` to implement complex authentication flows, OSS multi-part signatures, webhooks, or browser automation. For instance, `Qwen` handles custom signature calculations via `get_oss_headers()` [g4f/Provider/Qwen.py:58-117](), `OpenaiAccount` handles session parsing from HAR captures and proofs-of-work [g4f/Provider/needs_auth/OpenaiAccount.py:55-76](), and `Pollinations` supports dynamic endpoints and multimodal content generation [g4f/Provider/Pollinations.py:39-61]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        QwenCls["Qwen"]
        QwenAuth["cached_auth / QwenAuth"]
        OssHeaders["get_oss_headers()"]
        AccountCls["OpenaiAccount"]
        HarLoader["_read_har() / _read_cdp()"]
        PollinationsCls["Pollinations"]
    end

    subgraph "Natural Language Space"
        QwenBackend["Qwen Web Interface & OSS Uploads"]
        OpenaiChatBackend["ChatGPT HAR Session / CDP Automation"]
        PollinationsBackend["Pollinations AI Multi-modal Router"]
    end

    QwenCls --- QwenBackend
    QwenAuth --- QwenBackend
    OssHeaders --- QwenBackend
    AccountCls --- OpenaiChatBackend
    HarLoader --- OpenaiChatBackend
    PollinationsCls --- PollinationsBackend
```

**Sources:** [g4f/Provider/Qwen.py:22-117](), [g4f/Provider/needs_auth/OpenaiAccount.py:55-164](), [g4f/Provider/Pollinations.py:39-61]()

---

## Detailed Provider Guides

For specific implementation details, refer to the following child pages:

- **[OpenaiTemplate System](#8.1)** — The reusable OpenAI-compatible API template base class [g4f/Provider/template/OpenaiTemplate.py:18-180]().
- **[OpenAI-Compatible Providers](#8.2)** — Providers using `OpenaiTemplate`: `Azure`, `GeminiPro`, `OpenRouter`, `Groq`, `Nvidia`, `Cerebras`, `Anthropic`, `Together`, `xAI` and extra providers [g4f/Provider/needs_auth/Azure.py:15-15](), [g4f/Provider/needs_auth/Groq.py:6-6](), [g4f/Provider/needs_auth/Nvidia.py:6-6]().
- **[Google Gemini Provider](#8.3)** — Gemini provider implementation with cookie rotation and token management, plus `GeminiCLI` and `Antigravity`.
- **[Microsoft Copilot Provider](#8.4)** — Copilot WebSocket-based provider with session management, plus GitHub Copilot providers.
- **[OpenAI ChatGPT Provider](#8.5)** — `OpenaiAccount` provider with HAR file auth, proof-of-work, and Arkose handling [g4f/Provider/needs_auth/OpenaiAccount.py:55-76]().
- **[Pollinations AI Provider](#8.6)** — `Pollinations` provider for text, audio, and image generation [g4f/Provider/Pollinations.py:39-47]().
- **[Yupp, Qwen, and LMArena Providers](#8.7)** — Providers with account rotation, OAuth2 flows, and complex authentication (`Qwen`, `QwenCode`, `Arena`) [g4f/Provider/Qwen.py:223-226]().
- **[Free & Public Providers](#8.8)** — Providers that don't require authentication: `DDG`, `DeepInfra`, `Cloudflare`, `Yqcloud`, `TeachAnything`, `Perplexity`, etc.
- **[Account Management & Rotation](#8.9)** — Account rotation systems, shared token managers, error tracking, cooldowns, and rate limit handling.
- **[Provider Helpers & Utilities](#8.10)** — Common utilities: proof-of-work, token generation, request helpers, typing and error definitions.
- **[Creating Custom Providers](#8.11)** — Guide for implementing new provider integrations, Custom/APIRoute providers and the `create_provider` tool.
- **[Local Inference Providers](#8.12)** — `Ollama` [g4f/Provider/local/Ollama.py:18-18](), `g4f.locals` and other local model providers.
- **[HuggingFace Providers](#8.13)** — HuggingFace Space and Inference API providers.
- **[Search & Audio Providers](#8.14)** — Google AI Mode, Google Search, DDGS, BraveSearch search providers and audio/media providers (`EdgeTTS`, `gTTS`, `MarkItDown`).

**Sources:** [g4f/Provider/template/OpenaiTemplate.py:18-180](), [g4f/Provider/needs_auth/Azure.py:15-34](), [g4f/Provider/local/Ollama.py:18-28](), [g4f/Provider/Pollinations.py:39-61](), [g4f/Provider/Qwen.py:223-226]()

---

