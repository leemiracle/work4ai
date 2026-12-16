<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 4 AI Model Integration · fetched 2026-11-13 -->

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/components/icons/ProviderIcon.tsx](src/renderer/components/icons/ProviderIcon.tsx)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/index.ts](src/shared/models/index.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/providers/index.ts](src/shared/providers/index.ts)
- [src/shared/types/provider.ts](src/shared/types/provider.ts)

</details>



## Purpose and Scope

This document describes how Chatbox integrates with AI model providers to deliver chat completions, image generation, and related capabilities. It covers the provider abstraction layer, supported providers, capability detection, request/response processing, and tool integration mechanisms.

For information about the Knowledge Base RAG system, see [Knowledge Base System](#7.1). For MCP server integration details, see [MCP Server Integration](#7.2). For session and message data structures, see [Session and Message Management](#6).

---

## Supported AI Providers

Chatbox supports a wide array of AI providers through a unified abstraction and registry system. Each provider is defined with specific capabilities, default models, and configuration requirements.

### Provider List

The system defines providers in the provider registry, which are imported into the main provider index:

| Provider ID | Provider Name | Default API Host | Key Capabilities |
|------------|---------------|-----------------|------------------|
| `chatbox-ai` | Chatbox AI | Built-in service | vision, tool_use, reasoning |
| `openai` | OpenAI | api.openai.com | vision, tool_use, reasoning |
| `claude` | Claude | api.anthropic.com | vision, tool_use, reasoning |
| `gemini` | Gemini | googleapis.com | vision, reasoning |
| `ollama` | Ollama | 127.0.0.1:11434 | Local models |
| `lm-studio` | LM Studio | 127.0.0.1:1234 | Local models |
| `deepseek` | DeepSeek | api.deepseek.com | tool_use, reasoning |
| `siliconflow` | SiliconFlow | api.siliconflow.cn | tool_use, reasoning, vision |
| `azure` | Azure OpenAI | Custom endpoint | Custom deployments |
| `xai` | xAI | api.x.ai | vision, tool_use, reasoning |
| `groq` | Groq | api.groq.com | tool_use |
| `custom` | Custom Providers | User-defined | OpenAI-compatible |

The `aiProviderNameHash` maps `ModelProviderEnum` values to human-readable names used in the UI.

Sources: [src/shared/providers/index.ts:8-30](), [src/shared/models/index.ts:7-27](), [src/shared/types/provider.ts:4-30]()

---

## Provider Implementation System

Chatbox uses a registry-based architecture to manage AI providers. This decouples the UI from specific model implementations.

### AbstractAISDKModel Architecture

The core of the integration is the `AbstractAISDKModel` (implementing `ModelInterface`), which abstracts away the differences between various AI SDKs (OpenAI, Anthropic, Google, etc.) by wrapping the Vercel AI SDK.

```mermaid
classDiagram
    class ModelInterface {
        <<interface>>
        +name: string
        +modelId: string
        +chat(messages, options) Promise~StreamTextResult~
        +chatStream(messages, options) AsyncGenerator
        +paint(params) Promise~string[]~
        +isSupportVision() boolean
        +isSupportToolUse() boolean
    }

    class AbstractAISDKModel {
        <<abstract>>
        +options: ProviderModelInfo
        +chat(messages, options)
        +chatStream(messages, options)
        #getChatModel(options)* LanguageModelV3
        #getProvider(options)* Provider
    }

    class OpenAIModel {
        #getChatModel()
    }

    class ClaudeModel {
        #getChatModel()
    }

    ModelInterface <|.. AbstractAISDKModel
    AbstractAISDKModel <|-- OpenAIModel
    AbstractAISDKModel <|-- ClaudeModel
```

**Class Hierarchy: Provider Abstraction**

The `getModel` function acts as a factory, resolving the correct implementation from the `ProviderDefinition` registered in the system via `getProviderDefinition`.

Sources: [src/shared/models/abstract-ai-sdk.ts:81-112](), [src/shared/models/types.ts:12-30](), [src/shared/providers/index.ts:128-191]()

For details, see [Provider Implementation System](#4.2).

---

## Model Configuration and Settings

### Settings Hierarchy

Model configuration is managed through a combination of global application settings and session-specific overrides. The `getProviderSettings` and `getModelConfig` functions resolve the effective configuration.

```mermaid
graph TD
    subgraph "Settings Resolution"
        Global["Global Settings (Settings)"]
        Session["Session Settings (SessionSettings)"]
        Registry["Provider Registry (ProviderDefinition)"]
    end

    Global --> Merged["Effective ProviderSettings"]
    Session --> Merged
    Registry --> Merged

    Merged --> Instantiation["getModel() -> AbstractAISDKModel"]
    
    subgraph "Code Entities"
        SettingsStore["settingsStore"]
        ChatStore["chatStore"]
        GetModel["getModel (providers/index.ts)"]
    end
    
    SettingsStore -.-> Global
    ChatStore -.-> Session
    GetModel -.-> Merged
```

**Configuration Flow: Parameter Resolution**

Key parameters like `temperature`, `maxOutputTokens`, and `apiHost` are normalized. The `AbstractAISDKModel` uses `getCallSettings` to extract these for the AI SDK.

Sources: [src/shared/providers/index.ts:64-119](), [src/shared/models/abstract-ai-sdk.ts:67-73](), [src/renderer/stores/chatStore.ts:131-158]()

For details, see [Model Configuration and Settings](#4.3).

---

## Streaming and Response Processing

Chatbox prioritizes real-time feedback through streaming. Responses are processed by the `stream-chunk-processor.ts`, which transforms AI SDK `TextStreamPart` chunks into application-level `MessageContentParts`.

### ContentParts Structure
A single message can contain multiple parts, managed in `StreamProcessorState`:
- `text`: Standard LLM output (`text-delta`).
- `reasoning`: Thinking process (`reasoning-delta`), with `startTime` and `duration` tracking.
- `tool-call`: Metadata for function execution.
- `image`: Generated or returned visual content.

The `processStreamChunk` function handles the state machine for these transitions.

Sources: [src/renderer/stores/session/stream-chunk-processor.ts:16-152](), [src/shared/models/abstract-ai-sdk.ts:165-227](), [src/shared/models/types.ts:75-76]()

For details, see [Streaming and Response Processing](#4.4).

---

## API Communication and Error Handling

Communication is handled via the AI SDKs, but `AbstractAISDKModel` adds a layer for:
1. **Retry Logic**: A `retryable5xx` middleware handles 500-series errors with exponential backoff (up to 5 attempts).
2. **Error Normalization**: Converting raw `APICallError` or `ApiError` into `ChatboxAIAPIError`.
3. **Status Tracking**: Emitting `ModelStatus` events (e.g., `retrying`) during the request lifecycle.

Sources: [src/shared/models/abstract-ai-sdk.ts:41-64](), [src/shared/models/abstract-ai-sdk.ts:133-163](), [src/shared/models/abstract-ai-sdk.ts:181-225]()

For details, see [API Communication and Error Handling](#4.5).

---

## Local Model Integration

Chatbox provides first-class support for local LLM runners like **Ollama** and **LM Studio**. These are registered as standard providers but default to local loopback addresses.

The system supports these via the same `AbstractAISDKModel` pattern, allowing local models to benefit from the same streaming and tool-use infrastructure as cloud models.

Sources: [src/shared/types/provider.ts:18-24](), [src/shared/models/index.ts:57-65]()

For details, see [Local Model Integration](#4.6).

---

## Tool Use and Function Calling

Tool use is integrated into the `chatStream` pipeline. If a model's `ProviderModelInfo` includes the `tool_use` capability, Chatbox can attach a `ToolSet` to the request.

The integration supports:
- **Native Tool Use**: Leverages the model's built-in function calling capabilities via `streamText`.
- **Execution Loop**: The `processStreamChunk` handles `tool-call` and `tool-result` parts to update the UI state as tools are invoked and return data.

Sources: [src/shared/models/abstract-ai-sdk.ts:86-88](), [src/renderer/stores/session/stream-chunk-processor.ts:76-116](), [src/shared/models/types.ts:40-48]()

For details, see [Tool Use and Function Calling](#4.7).

---

