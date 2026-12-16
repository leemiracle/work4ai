<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 4 LLM Integration · fetched 2026-11-16 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-kernel/src/metering.rs](crates/openfang-kernel/src/metering.rs)
- [crates/openfang-runtime/src/drivers/mod.rs](crates/openfang-runtime/src/drivers/mod.rs)
- [crates/openfang-runtime/src/model_catalog.rs](crates/openfang-runtime/src/model_catalog.rs)
- [crates/openfang-types/src/model_catalog.rs](crates/openfang-types/src/model_catalog.rs)

</details>



OpenFang provides a unified abstraction layer for interacting with Large Language Models across 39 cloud and local providers, supporting 130+ models through a provider-agnostic driver architecture. The system automatically detects available credentials, resolves model aliases, and routes requests to the appropriate provider implementation.

This page provides an overview of the LLM integration architecture. For detailed information on specific components, see:
- [Model Catalog and Provider Detection](#4.1) — Detailed catalog structure, authentication detection, and pricing lookups.
- [Driver Architecture](#4.2) — The `LlmDriver` trait, `create_driver` factory, and instantiation logic.
- [OpenAI-Compatible Driver](#4.3) — Implementation details for the 30+ OpenAI-compatible providers.
- [Specialized Drivers](#4.4) — Provider-specific implementations (Anthropic, Gemini, CLI-based drivers).
- [Error Handling and Classification](#4.5) — Error categorization and retry logic across providers.

---

## Architecture Overview

The LLM integration subsystem consists of three primary components:

1.  **ModelCatalog** — A registry of 130+ models with metadata (pricing, context windows, capabilities) defined in `crates/openfang-runtime/src/model_catalog.rs` [crates/openfang-runtime/src/model_catalog.rs:19-24]().
2.  **Driver Factory** — The `create_driver` function in `crates/openfang-runtime/src/drivers/mod.rs` [crates/openfang-runtime/src/drivers/mod.rs:223-225]() routes requests to appropriate provider implementations.
3.  **Driver Implementations** — Provider-specific adapters implementing the `LlmDriver` trait [crates/openfang-runtime/src/drivers/mod.rs:17-17]().

**High-Level LLM Integration Flow**

```mermaid
graph TB
    AgentManifest["AgentManifest<br/>(default_model)"]
    ModelCatalog["ModelCatalog<br/>130+ models<br/>39 providers"]
    CreateDriver["create_driver()<br/>DriverConfig"]
    
    subgraph "Driver Implementations"
        AnthropicDriver["AnthropicDriver"]
        GeminiDriver["GeminiDriver"]
        OpenAIDriver["OpenAIDriver<br/>(30+ providers)"]
        ClaudeCodeDriver["ClaudeCodeDriver<br/>(CLI subprocess)"]
        CopilotDriver["CopilotDriver<br/>(token exchange)"]
    end
    
    LlmDriver["Arc<dyn LlmDriver>"]
    AgentLoop["agent_loop<br/>stream(messages, tools)"]
    
    AgentManifest --> ModelCatalog
    ModelCatalog -->|"find_model()<br/>resolve_alias()"| CreateDriver
    CreateDriver -->|"provider=anthropic"| AnthropicDriver
    CreateDriver -->|"provider=gemini"| GeminiDriver
    CreateDriver -->|"provider=openai<br/>groq, together, etc."| OpenAIDriver
    CreateDriver -->|"provider=claude-code"| ClaudeCodeDriver
    CreateDriver -->|"provider=github-copilot"| CopilotDriver
    
    AnthropicDriver --> LlmDriver
    GeminiDriver --> LlmDriver
    OpenAIDriver --> LlmDriver
    ClaudeCodeDriver --> LlmDriver
    CopilotDriver --> LlmDriver
    
    LlmDriver --> AgentLoop
```

**Sources:** [crates/openfang-runtime/src/drivers/mod.rs:223-428](), [crates/openfang-runtime/src/model_catalog.rs:19-51]()

---

## Model Catalog System

The `ModelCatalog` struct [crates/openfang-runtime/src/model_catalog.rs:20-24]() maintains a comprehensive registry of available models with associated metadata. It provides alias resolution, provider authentication detection, and dynamic model discovery for local providers.

**ModelCatalog Core Responsibilities**

```mermaid
graph TB
    subgraph "ModelCatalog Data Structures"
        Models["models: Vec<ModelCatalogEntry>"]
        Aliases["aliases: HashMap<String, String>"]
        Providers["providers: Vec<ProviderInfo>"]
    end
    
    subgraph "Key Operations"
        FindModel["find_model(id_or_alias)"]
        ResolveAlias["resolve_alias(alias)"]
        DetectAuth["detect_auth()<br/>check env vars"]
        PricingLookup["pricing(model_id)"]
        AvailableModels["available_models()<br/>filter by auth_status"]
    end
    
    Models --> FindModel
    Aliases --> ResolveAlias
    Providers --> DetectAuth
    
    FindModel -->|"ModelCatalogEntry"| PricingLookup
    DetectAuth -->|"update AuthStatus"| AvailableModels
```

### Model Entry Structure

Each `ModelCatalogEntry` [crates/openfang-types/src/model_catalog.rs:128-154]() contains:

| Field | Type | Description |
|-------|------|-------------|
| `id` | String | Canonical identifier (e.g., `"claude-3-5-sonnet-20241022"`) |
| `display_name` | String | Human-readable name (e.g., `"Claude 3.5 Sonnet"`) |
| `provider` | String | Provider ID (e.g., `"anthropic"`) |
| `tier` | ModelTier | Capability tier (Frontier/Smart/Balanced/Fast/Local/Custom) |
| `context_window` | u64 | Maximum context tokens |
| `max_output_tokens` | u64 | Maximum output tokens |
| `input_cost_per_m` | f64 | USD per million input tokens |
| `output_cost_per_m` | f64 | USD per million output tokens |
| `supports_tools` | bool | Function calling support |
| `supports_vision` | bool | Image input support |
| `supports_streaming` | bool | Streaming response support |
| `aliases` | Vec\<String\> | Shorthand aliases (e.g., `["sonnet", "claude-sonnet"]`) |

**Sources:** [crates/openfang-types/src/model_catalog.rs:128-154]()

### Model Tiers

The `ModelTier` enum [crates/openfang-types/src/model_catalog.rs:74-88]() categorizes models by capability and cost:

```rust
pub enum ModelTier {
    Frontier,   // Claude Opus, GPT-4o
    Smart,      // Claude Sonnet, Gemini 2.0 Flash
    Balanced,   // GPT-4o-mini, Groq Llama
    Fast,       // Claude Haiku
    Local,      // Ollama, vLLM, LM Studio
    Custom,     // User-defined runtime additions
}
```

**Sources:** [crates/openfang-types/src/model_catalog.rs:74-88]()

---

## Provider Detection and Authentication

The catalog performs automatic provider detection by scanning environment variables for API keys. This happens during `ModelCatalog::detect_auth()` [crates/openfang-runtime/src/model_catalog.rs:57-117](), which checks for the presence of credential environment variables defined in `ProviderDefaults` [crates/openfang-runtime/src/drivers/mod.rs:31-36]().

### Special Authentication Cases

**CLI-Based Providers**
For `claude-code` and `qwen-code`, the system probes for CLI installation rather than API keys using `claude_code_available()` [crates/openfang-runtime/src/model_catalog.rs:62]() and `qwen_code_available()` [crates/openfang-runtime/src/model_catalog.rs:70]().

**GitHub Copilot**
The `CopilotDriver` check looks for persisted OAuth tokens in the `.openfang` directory [crates/openfang-runtime/src/model_catalog.rs:79-91]().

**Sources:** [crates/openfang-runtime/src/model_catalog.rs:57-117](), [crates/openfang-runtime/src/drivers/mod.rs:31-190]()

---

## Driver Architecture

The `create_driver` function [crates/openfang-runtime/src/drivers/mod.rs:223-225]() implements a factory pattern that routes to provider-specific implementations based on the `DriverConfig.provider` field.

**Driver Instantiation Logic**

```mermaid
graph TB
    DriverConfig["DriverConfig<br/>{provider, api_key, base_url}"]
    CreateDriver["create_driver(config)"]
    
    subgraph "Provider Routing"
        CheckAnthropic{"provider == 'anthropic'?"}
        CheckGemini{"provider == 'gemini'?"}
        CheckClaudeCode{"provider == 'claude-code'?"}
        CheckCopilot{"provider == 'github-copilot'?"}
        ProviderDefaults["provider_defaults(provider)"]
        CustomProvider["Custom OpenAI-compatible<br/>(base_url required)"]
    end
    
    DriverConfig --> CreateDriver
    CreateDriver --> CheckAnthropic
    CheckAnthropic -->|"yes"| AnthropicDriver["AnthropicDriver::new(api_key, base_url)"]
    CheckAnthropic -->|"no"| CheckGemini
    CheckGemini -->|"yes"| GeminiDriver["GeminiDriver::new(api_key, base_url)"]
    CheckGemini -->|"no"| CheckClaudeCode
    CheckClaudeCode -->|"yes"| ClaudeCodeDriver["ClaudeCodeDriver::new(cli_path, skip_permissions)"]
    CheckClaudeCode -->|"no"| CheckCopilot
    CheckCopilot -->|"yes"| CopilotDriver["CopilotDriver::new(github_token, base_url)"]
    CheckCopilot -->|"no"| ProviderDefaults
    ProviderDefaults -->|"known provider"| OpenAIDriver["OpenAIDriver::new(api_key, base_url)"]
    ProviderDefaults -->|"unknown"| CustomProvider
    CustomProvider --> OpenAIDriver
```

**Sources:** [crates/openfang-runtime/src/drivers/mod.rs:223-428]()

---

## Supported Providers

OpenFang supports 39 providers across cloud APIs, local inference engines, and CLI-based tools. Base URLs are centralized in `crates/openfang-types/src/model_catalog.rs` [crates/openfang-types/src/model_catalog.rs:11-69]().

### Major Providers

| Provider ID | API Key Env | Base URL | Driver Type |
|-------------|-------------|----------|-------------|
| `anthropic` | `ANTHROPIC_API_KEY` | `ANTHROPIC_BASE_URL` | AnthropicDriver |
| `openai` | `OPENAI_API_KEY` | `OPENAI_BASE_URL` | OpenAIDriver |
| `gemini` | `GEMINI_API_KEY` | `GEMINI_BASE_URL` | GeminiDriver |
| `deepseek` | `DEEPSEEK_API_KEY` | `DEEPSEEK_BASE_URL` | OpenAIDriver |
| `groq` | `GROQ_API_KEY` | `GROQ_BASE_URL` | OpenAIDriver |
| `openrouter` | `OPENROUTER_API_KEY` | `OPENROUTER_BASE_URL` | OpenAIDriver |
| `github-copilot` | `COPILOT_CLIENT_ID` | `GITHUB_COPILOT_BASE_URL` | CopilotDriver |

**Sources:** [crates/openfang-types/src/model_catalog.rs:11-69](), [crates/openfang-runtime/src/drivers/mod.rs:39-190]()

### Local Inference Engines

| Provider | Default URL | Key Required |
|----------|-------------|--------------|
| `ollama` | `OLLAMA_BASE_URL` | No |
| `vllm` | `VLLM_BASE_URL` | No |
| `lmstudio` | `LMSTUDIO_BASE_URL` | No |

**Sources:** [crates/openfang-runtime/src/drivers/mod.rs:81-95](), [crates/openfang-types/src/model_catalog.rs:20-22]()

---

## Cost Tracking and Metering

The `MeteringEngine` [crates/openfang-kernel/src/metering.rs:9-12]() uses the metadata from the `ModelCatalog` to calculate real-time usage costs for every LLM call. It enforces hourly, daily, and monthly quotas [crates/openfang-kernel/src/metering.rs:27-62]() and tracks usage across all models [crates/openfang-kernel/src/metering.rs:141-143]().

**Sources:** [crates/openfang-kernel/src/metering.rs:9-62]()

---

