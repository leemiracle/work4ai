<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 7 Provider System · fetched 2026-11-19 -->

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/claude-code-bedrock-headroom.md](docs/claude-code-bedrock-headroom.md)
- [headroom/ccr/mcp_server.py](headroom/ccr/mcp_server.py)
- [headroom/models/registry.py](headroom/models/registry.py)
- [headroom/providers/anthropic.py](headroom/providers/anthropic.py)
- [headroom/providers/cohere.py](headroom/providers/cohere.py)
- [headroom/providers/google.py](headroom/providers/google.py)
- [headroom/providers/litellm.py](headroom/providers/litellm.py)
- [headroom/providers/openai.py](headroom/providers/openai.py)
- [headroom/providers/openai_compatible.py](headroom/providers/openai_compatible.py)
- [headroom/providers/registry.py](headroom/providers/registry.py)
- [headroom/tokenizers/base.py](headroom/tokenizers/base.py)
- [headroom/tokenizers/estimator.py](headroom/tokenizers/estimator.py)
- [headroom/tokenizers/registry.py](headroom/tokenizers/registry.py)
- [headroom/tokenizers/tiktoken_counter.py](headroom/tokenizers/tiktoken_counter.py)
- [headroom/transforms/html_extractor.py](headroom/transforms/html_extractor.py)
- [tests/test_bedrock_region.py](tests/test_bedrock_region.py)
- [tests/test_ccr_mcp_server.py](tests/test_ccr_mcp_server.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_provider_aider.py](tests/test_provider_aider.py)
- [tests/test_provider_claude.py](tests/test_provider_claude.py)
- [tests/test_provider_cursor.py](tests/test_provider_cursor.py)
- [tests/test_provider_model_fallback.py](tests/test_provider_model_fallback.py)
- [tests/test_provider_openclaw_wrap.py](tests/test_provider_openclaw_wrap.py)
- [tests/test_provider_package_init.py](tests/test_provider_package_init.py)
- [tests/test_provider_registry.py](tests/test_provider_registry.py)
- [tests/test_provider_registry_extended.py](tests/test_provider_registry_extended.py)
- [tests/test_providers/test_anthropic.py](tests/test_providers/test_anthropic.py)
- [tests/test_providers/test_openai.py](tests/test_providers/test_openai.py)
- [tests/test_providers/test_universal.py](tests/test_providers/test_universal.py)
- [tests/test_proxy_anthropic_model_sanitization.py](tests/test_proxy_anthropic_model_sanitization.py)
- [tests/test_startup_log_noise.py](tests/test_startup_log_noise.py)
- [tests/test_strands_tokenizer.py](tests/test_strands_tokenizer.py)
- [tests/test_tokenizers.py](tests/test_tokenizers.py)
- [tests/test_tokenizers/test_tiktoken_load_timeout.py](tests/test_tokenizers/test_tiktoken_load_timeout.py)
- [tests/test_vertex_claude_compression.py](tests/test_vertex_claude_compression.py)

</details>



## Purpose and Scope

The Provider System is Headroom's abstraction layer for working with diverse LLM services. It provides three core capabilities across all supported providers:

1.  **Accurate token counting** - Uses provider-specific tokenizers (`tiktoken`, official APIs, or estimators).
2.  **Context limit detection** - Resolves model context windows from multiple configuration sources.
3.  **Cost estimation** - Calculates approximate API costs based on token usage.

This system enables Headroom's optimization engine to make informed decisions about compression ratios, context management, and cost savings.

Sources: [headroom/providers/base.py:1-30](), [headroom/providers/openai.py:1-20]()

---

## System Architecture

The Provider System sits between Headroom's core optimization logic and external LLM services. It provides a unified interface while delegating to provider-specific implementations.

### Provider Runtime Mapping

```mermaid
graph TB
    subgraph "Code Entity Space (headroom/providers/registry.py)"
        PR["ProxyProviderRuntime"]
        PAT["ProviderApiTargets"]
        BPR["build_proxy_provider_runtime()"]
    end
    
    subgraph "Natural Language Space"
        API["Upstream API Endpoints"]
        PP["Pipeline Providers"]
    end
    
    BPR --> PR
    PR -->|"api_target()"| PAT
    PAT -->|"resolves to"| API
    PR -->|"pipeline_provider()"| PP
    
    subgraph "Provider Implementations"
        OA["OpenAIProvider"]
        AP["AnthropicProvider"]
    end
    
    PP --> OA
    PP --> AP
```

Sources: [headroom/providers/registry.py:49-67](), [headroom/providers/registry.py:129-143]()

### Provider System Overview

```mermaid
graph TB
    subgraph "Headroom Core"
        Pipeline["TransformPipeline"]
        Client["HeadroomClient"]
        Proxy["ProxyProviderRuntime"]
    end
    
    subgraph "Provider Abstraction"
        Registry["registry.py<br/>build_proxy_provider_runtime()"]
        Interface["Provider Protocol<br/>name, supports_model(),<br/>get_token_counter(),<br/>get_context_limit()"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider<br/>tiktoken counting"]
        Anthropic["AnthropicProvider<br/>Official API counting"]
        LiteLLM["LiteLLMProvider<br/>100+ models"]
        Google["GoogleProvider<br/>Gemini family"]
    end
    
    subgraph "Configuration Resolution"
        EnvVar["HEADROOM_MODEL_LIMITS"]
        ConfigFile["~/.headroom/models.json"]
        LiteLLMDB["litellm.get_model_info()"]
        BuiltIn["Internal _PRICING / _CONTEXT_LIMITS"]
    end
    
    Pipeline --> Registry
    Client --> Registry
    Proxy --> Registry
    
    Registry --> Interface
    
    Interface --> OpenAI
    Interface --> Anthropic
    Interface --> LiteLLM
    Interface --> Google
    
    OpenAI -.-> EnvVar
    OpenAI -.-> ConfigFile
    OpenAI -.-> LiteLLMDB
    OpenAI -.-> BuiltIn
    
    Anthropic -.-> EnvVar
    Anthropic -.-> ConfigFile
    
    style Registry fill:#ffe1e1
    style Interface fill:#fff4e1
    style LiteLLMDB fill:#e1f5ff
```

Sources: [headroom/providers/registry.py:67-94](), [headroom/providers/openai.py:142-205](), [headroom/providers/anthropic.py:154-185](), [headroom/providers/google.py:1-40]()

---

## Provider Interface

All providers implement a common protocol defined by the `Provider` base class [headroom/providers/base.py:28-30](). This interface ensures consistent behavior across different LLM services.

### Core Provider Methods

| Method | Purpose | Returns |
| :--- | :--- | :--- |
| `name` | Provider identifier | `str` (e.g., "openai", "anthropic") |
| `supports_model(model)` | Check if provider handles this model | `bool` |
| `get_token_counter(model)` | Get token counter for model | `TokenCounter` |
| `get_context_limit(model)` | Get context window size | `int` (token count) |
| `estimate_cost(...)` | Estimate API cost | `float \| None` (USD) |

### TokenCounter Protocol

The `TokenCounter` interface provides methods for counting tokens at different granularities [headroom/tokenizers/base.py:15-43](). Subclasses like `TiktokenCounter` handle exact counting for specific model families [headroom/tokenizers/tiktoken_counter.py:1-20]().

```python
# From provider usage patterns
counter = provider.get_token_counter("gpt-4o")

# Single text string
tokens = counter.count_text("Hello, world!")

# Full conversation (includes overhead)
tokens = counter.count_messages([
    {"role": "system", "content": "You are helpful."},
    {"role": "user", "content": "Hi!"}
])
```

Sources: [headroom/providers/base.py:28-30](), [headroom/tokenizers/base.py:15-43](), [headroom/providers/openai.py:255-333]()

---

## Provider Implementations

### OpenAI Provider
Uses `tiktoken` for exact token counting. It maps models to specific encodings, such as `o200k_base` for GPT-4o and `cl100k_base` for GPT-4 [headroom/providers/openai.py:56-70](). It supports reasoning models like `o1` and `o3` with context windows up to 200k tokens [headroom/providers/openai.py:90-96]().

### Anthropic Provider
Prefers Anthropic's official Token Count API when a client is provided [headroom/providers/anthropic.py:2-5](). If no client is provided, it falls back to a `tiktoken` approximation [headroom/providers/anthropic.py:14-16](). It handles Claude 3, 3.5, and 4 series models, including future models like `claude-fable-5` with 1M token windows [headroom/providers/anthropic.py:83-117]().

### Google Provider
Supports the Gemini family of models. It includes legacy context limits for Gemini 1.0 (32k) while supporting newer 1.5 and future 2.0/3.0 models with up to 2M tokens [headroom/providers/google.py:1-50](), [tests/test_provider_model_fallback.py:51-58]().

### OpenAI-Compatible Provider
The `OpenAICompatibleProvider` enables support for services like Groq, Together, Ollama, and vLLM [tests/test_providers/test_universal.py:14-23](). It defaults to a 128k context window unless a specific model like DeepSeek V3 (1M) is detected [tests/test_providers/test_universal.py:84-96]().

Sources: [headroom/providers/openai.py:56-113](), [headroom/providers/anthropic.py:83-117](), [headroom/providers/google.py:1-40](), [headroom/providers/openai_compatible.py:1-50]()

---

## Configuration & Customization

Headroom resolves model limits and pricing through a priority hierarchy. This allows users to override defaults without changing code.

### Configuration Resolution Logic

```mermaid
graph TD
    Start["Request Context Limit / Pricing"]
    
    subgraph "Resolution Hierarchy"
        L1["1. Constructor Arguments<br/>Provider(context_limits={...})"]
        L2["2. HEADROOM_MODEL_LIMITS<br/>Env var (JSON or File)"]
        L3["3. ~/.headroom/models.json<br/>User config file"]
        L4["4. LiteLLM Metadata<br/>litellm.get_model_info()"]
        L5["5. Built-in Defaults<br/>_CONTEXT_LIMITS / _PRICING"]
    end
    
    Result["Resolved Value"]
    
    Start --> L1
    L1 -->|Not Provided| L2
    L2 -->|Not Set| L3
    L3 -->|Not Found| L4
    L4 -->|Not Available| L5
    
    L1 -->|Found| Result
    L2 -->|Found| Result
    L3 -->|Found| Result
    L4 -->|Found| Result
    L5 --> Result
```

Sources: [headroom/providers/openai.py:142-205](), [headroom/providers/anthropic.py:154-185]()

### Custom Model Configuration
Users can define custom models via the `HEADROOM_MODEL_LIMITS` environment variable (as a JSON string or file path) or in the `~/.headroom/models.json` config file [headroom/providers/openai.py:142-152](). Headroom also checks for a legacy `models.json` in the workspace root for backward compatibility [headroom/providers/openai.py:180-185]().

Sources: [headroom/providers/openai.py:142-205](), [headroom/providers/anthropic.py:154-185]()

---

## Child Pages

For deeper technical details on specific provider components, see the following child pages:

*   **[Provider Abstraction & Detection](#7.1)** — Detail the `Provider` interface, automatic detection from model strings, and the configuration hierarchy.
*   **[LiteLLM Integration](#7.2)** — Explain how Headroom leverages LiteLLM for 100+ model support and up-to-date metadata.
*   **[Custom Model Configuration](#7.3)** — Document environment variables and JSON config files for registering custom/local models.

Sources: [headroom/providers/openai.py:142-152](), [headroom/providers/litellm.py:1-20]()

---

