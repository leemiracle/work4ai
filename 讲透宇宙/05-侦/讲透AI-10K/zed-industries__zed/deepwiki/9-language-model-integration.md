<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 9 Language Model Integration · fetched 2026-11-19 -->

# Language Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cloud_llm_client/src/cloud_llm_client.rs](crates/cloud_llm_client/src/cloud_llm_client.rs)
- [crates/feature_flags/src/flags.rs](crates/feature_flags/src/flags.rs)
- [crates/language_model/src/language_model.rs](crates/language_model/src/language_model.rs)
- [crates/language_model/src/registry.rs](crates/language_model/src/registry.rs)
- [crates/language_models/Cargo.toml](crates/language_models/Cargo.toml)
- [crates/language_models/src/language_models.rs](crates/language_models/src/language_models.rs)
- [crates/language_models/src/provider.rs](crates/language_models/src/provider.rs)
- [crates/language_models/src/provider/cloud.rs](crates/language_models/src/provider/cloud.rs)
- [crates/language_models_cloud/src/language_models_cloud.rs](crates/language_models_cloud/src/language_models_cloud.rs)

</details>



This document describes Zed's language model integration system, which provides a unified interface for interacting with multiple LLM providers including OpenAI, Anthropic, Google, Copilot, Ollama, Bedrock, xAI, Mistral, DeepSeek, OpenCode, and more. The system abstracts away provider-specific protocols behind common traits, manages authentication and API keys, handles streaming responses, event mapping, and provides facilities for managing model capabilities and configuration.

This page offers a high-level overview of the language model integration architecture. Detailed technical information on each topic is covered in the child pages outlined below.

## Overview

Zed's language model integration is layered into three core components:

- **Provider Layer:** This manages authentication, model enumeration, and configuration for each supported language model provider (e.g., OpenAI, Anthropic, Zed Cloud). Providers implement the `LanguageModelProvider` trait and expose a set of available models [crates/language_model/src/language_model.rs:91-105]().

- **Model Layer:** Each available model implements the `LanguageModel` trait, which defines how to stream completions, report capabilities (like tool support or token limits), and perform compaction [crates/language_model/src/language_model.rs:98-153]().

- **Conversion and Event Layer:** Translates between Zed's internal unified request and event formats into provider-specific API calls and maps streaming completion events back into Zed's shared format [crates/language_models_cloud/src/language_models_cloud.rs:41-49]().

Providers may be native integrations communicating directly with upstream LLM APIs or managed cloud proxies, such as Zed Cloud [crates/language_models/src/provider/cloud.rs:95-98]().

For usage in AI agents built on top of these models, see [Native Agent and Thread Management](#8.4). Language model settings integration is detailed in [Settings Store and Layering](#10.1).

Sources: [crates/language_model/src/language_model.rs:1-42](), [crates/language_model/src/registry.rs:1-50]()

---

## Provider Architecture

### Core Traits and Relationships

The integration revolves around two main traits in the codebase:

- `LanguageModelProvider`: Manages authentication, model discovery, and configuration UI for a provider [crates/language_model/src/language_model.rs:91-105]().
- `LanguageModel`: Represents a specific model supporting streaming completions, capability queries, and request handling [crates/language_model/src/language_model.rs:98-153]().

```mermaid
graph TB
    subgraph "Provider Traits"
        LMP["LanguageModelProvider<br/>\
- id() → LanguageModelProviderId<br/>\
- name() → LanguageModelProviderName<br/>\
- default_model() → Arc&lt;dyn LanguageModel&gt;<br/>\
- provided_models() → Vec&lt;Arc&lt;dyn LanguageModel&gt;&gt;<br/>\
- is_authenticated() → bool<br/>\
- authenticate() → Task"]
        LMPS["LanguageModelProviderState<br/>\
- observable_entity()"]
        
        LM["LanguageModel<br/>\
- id() → LanguageModelId<br/>\
- name() → LanguageModelName<br/>\
- max_token_count() → u64<br/>\
- supports_tools() → bool<br/>\
- supports_images() → bool<br/>\
- stream_completion() → BoxFuture"]
    end
    
    subgraph "Provider Implementations"
        Cloud["CloudLanguageModelProvider"]
        OpenAI["OpenAiLanguageModelProvider"]
        Anthropic["AnthropicLanguageModelProvider"]
        Google["GoogleLanguageModelProvider"]
        Copilot["CopilotChatLanguageModelProvider"]
        Bedrock["BedrockLanguageModelProvider"]
        Mistral["MistralLanguageModelProvider"]
        OpenCode["OpenCodeLanguageModelProvider"]
    end
    
    subgraph "Model Implementations"
        CloudModel["CloudLanguageModel"]
        OpenAIModel["OpenAiLanguageModel"]
        AnthropicModel["AnthropicModel"]
        GoogleModel["GoogleLanguageModel"]
        CopilotModel["CopilotChatLanguageModel"]
        BedrockModel["BedrockLanguageModel"]
        MistralModel["MistralLanguageModel"]
        OpenCodeModel["OpenCodeModel"]
    end
    
    LMP -.implements.- Cloud
    LMP -.implements.- OpenAI
    LMP -.implements.- Anthropic
    LMP -.implements.- Google
    LMP -.implements.- Copilot
    LMP -.implements.- Bedrock
    LMP -.implements.- Mistral
    LMP -.implements.- OpenCode
    
    LMPS -.implements.- Cloud
    LMPS -.implements.- OpenAI
    LMPS -.implements.- Anthropic
    LMPS -.implements.- Mistral
    LMPS -.implements.- OpenCode
    
    LM -.implements.- CloudModel
    LM -.implements.- OpenAIModel
    LM -.implements.- AnthropicModel
    LM -.implements.- GoogleModel
    LM -.implements.- CopilotModel
    LM -.implements.- BedrockModel
    LM -.implements.- MistralModel
    LM -.implements.- OpenCodeModel
    
    Cloud -->|creates| CloudModel
    OpenAI -->|creates| OpenAIModel
    Anthropic -->|creates| AnthropicModel
    Google -->|creates| GoogleModel
    Copilot -->|creates| CopilotModel
    Bedrock -->|creates| BedrockModel
    Mistral -->|creates| MistralModel
    OpenCode -->|creates| OpenCodeModel
```

Sources: [crates/language_model/src/language_model.rs:91-212](), [crates/language_models/src/provider/cloud.rs:95-111](), [crates/language_models/src/provider/opencode.rs:96-112]()

### State and UI Synchronization

Each provider implements `LanguageModelProviderState` exposing an observable `State` entity that tracks API keys, authentication status, and available models [crates/language_models/src/provider/cloud.rs:95-111](). UI components subscribe to this state for reactive updates:

```mermaid
graph LR
    Provider["LanguageModelProvider"]
    StateEntity["State Entity<br/>(Entity&lt;State&gt;)"]
    UI["Configuration View"]
    
    Provider -->|observable_entity()| StateEntity
    StateEntity -->|cx.observe()| UI
    
    subgraph "State Contents"
        Auth["ApiKeyState / BedrockAuth"]
        Models["Available Models / fetched_models"]
        Subscriptions["Settings Subscriptions"]
    end
    
    StateEntity -.contains.- Auth
    StateEntity -.contains.- Models
    StateEntity -.contains.- Subscriptions
```

Sources: [crates/language_models/src/provider/cloud.rs:95-111](), [crates/language_model/src/language_model.rs:20-21]()

For details, see [Provider Architecture](#9.1).

---

## Cloud Language Model Provider

The `CloudLanguageModelProvider` acts as Zed's multi-provider proxy, exposing many LLMs through a unified cloud API endpoint (`zed.dev`). It simplifies user management, authentication, and billing by centralizing requests and token management.

### Architecture

```mermaid
graph TB
    subgraph "CloudLanguageModelProvider"
        CLMP["CloudLanguageModelProvider"]
        State["State<br/>- client: Arc&lt;Client&gt;<br/>- provider: Entity&lt;CloudModelProvider&gt;"]
        
        CLMP -->|maintains| State
    end
    
    subgraph "Token Management"
        CTP["ClientTokenProvider<br/>- llm_api_token: LlmApiToken"]
        State -->|uses| CTP
    end
    
    subgraph "Network Layer"
        HC["HttpClient"]
        Client["Client"]
        
        Client --> HC
    end

    CTP -->|refresh_token| Client
    Client -->|cached_llm_token| HC
```

Sources: [crates/language_models/src/provider/cloud.rs:34-158](), [crates/cloud_llm_client/src/cloud_llm_client.rs:6-98]()

For full details, see [Cloud LLM Provider](#9.2).

---

## LLM Provider Implementations

Zed ships with native integrations for a broad set of providers:

| Provider | Description | Location |
|---|---|---|
| OpenAI | Supports GPT family, streaming, and compatible endpoints | `provider/open_ai.rs` |
| Anthropic | Claude 3.5/4 support, prompt caching | `provider/anthropic.rs` |
| Google AI | Integration with Gemini API, supports thoughtful inference | `provider/google.rs` |
| Copilot Chat | GitHub Copilot chat with auth | `provider/copilot_chat.rs` |
| Bedrock | AWS Bedrock with SSO, IAM, Named Profiles auth | `provider/bedrock.rs` |
| Mistral | Native Mistral AI model support | `provider/mistral.rs` |
| OpenCode | Multi-provider OpenCode.ai API | `provider/opencode.rs` |
| Ollama | Local model integration with discovery | `provider/ollama.rs` |
| LM Studio | Local Llama-compatible model server | `provider/lmstudio.rs` |
| DeepSeek | Semantic search and LLM combo | `provider/deepseek.rs` |
| XAI | Integration with xAI models | `provider/x_ai.rs` |
| OpenRouter | Proxy integration for multiple providers | `provider/open_router.rs` |

Sources: [crates/language_models/src/language_models.rs:17-33]()

For exhaustive details on each provider, see [LLM Provider Implementations](#9.3).

---

## Request Flow and Event Mapping

Each provider implements code to convert Zed's internal `LanguageModelRequest` structure into provider-specific API payloads. Providers also map streaming protocol events into Zed's unified `LanguageModelCompletionEvent` enum, handling text tokens, thinking metadata, and tool usage calls [crates/language_models_cloud/src/language_models_cloud.rs:41-49]().

Sources: [crates/language_model/src/language_model.rs:220-230](), [crates/language_models_cloud/src/language_models_cloud.rs:41-49]()

For full details, see [Request Flow and Event Mapping](#9.4).

---

## Authentication and API Keys

Zed manages credentials and API keys for LLM providers via several mechanisms: environment variables, keychain storage, cloud tokens via `Client`, and special AWS Bedrock authentication flows.

Sources: [crates/language_model/src/api_key.rs:20-40](), [crates/cloud_api_client/src/llm_token.rs:8-109]()

For details, see [Authentication and API Keys](#9.5).

---

## Edit Prediction (Zeta)

Zed includes an advanced inline edit prediction system known as Zeta, which predicts code completions like edits or refactorings as you type using a Fill-In-the-Middle (FIM) prompt format.

```mermaid
flowchart LR
    A["User Editing Activity"]
    B["PredictEditsBody<br/>(input events, outline, excerpt, permissions)"]
    C["Zeta Prediction Engine<br/>(Prompt formatting, context retrieval)"]
    D["LM Streaming Response<br/>PredictEditsResponse"]
    E["UI Integration<br/>Inline suggestions & Accept/Reject"]

    A --> B --> C --> D --> E
```

Sources: [crates/cloud_llm_client/src/cloud_llm_client.rs:100-119](), [crates/cloud_llm_client/src/cloud_llm_client.rs:157-161]()

For comprehensive technical details, refer to [Edit Prediction (Zeta)](#9.6).

---

# Summary

Zed's Language Model Integration system is a modular, extensible architecture connecting multiple LLM backends with a unified interface. It involves common traits, a central registry, cloud proxying, request conversion, authentication stores, and inline edit prediction features.

For detailed technical and implementation specifics, explore the child pages:

- [Provider Architecture](#9.1)
- [Cloud LLM Provider](#9.2)
- [LLM Provider Implementations](#9.3)
- [Request Flow and Event Mapping](#9.4)
- [Authentication and API Keys](#9.5)
- [Edit Prediction (Zeta)](#9.6)

---

# References

- [`crates/language_model/src/language_model.rs`](crates/language_model/src/language_model.rs)
- [`crates/language_models/src/provider/cloud.rs`](crates/language_models/src/provider/cloud.rs)
- [`crates/language_models/src/language_models.rs`](crates/language_models/src/language_models.rs)
- [`crates/language_model/src/registry.rs`](crates/language_model/src/registry.rs)
- [`crates/cloud_llm_client/src/cloud_llm_client.rs`](crates/cloud_llm_client/src/cloud_llm_client.rs)
- [`crates/cloud_api_client/src/llm_token.rs`](crates/cloud_api_client/src/llm_token.rs)

Sources:  
[crates/language_model/src/language_model.rs:1-212](),  
[crates/language_models/src/provider/cloud.rs:1-190](),  
[crates/language_models/src/language_models.rs:1-165](),  
[crates/language_model/src/registry.rs:1-185](),  
[crates/cloud_llm_client/src/cloud_llm_client.rs:1-182](),  
[crates/cloud_api_client/src/llm_token.rs:1-109]()

---

