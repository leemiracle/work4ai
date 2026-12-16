<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 4 AI Reasoning System · fetched 2026-11-25 -->

# AI Reasoning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/helpers/audioManager.js](src/helpers/audioManager.js)
- [src/hooks/useAudioRecording.js](src/hooks/useAudioRecording.js)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/models/ModelRegistry.ts](src/models/ModelRegistry.ts)
- [src/services/ReasoningService.ts](src/services/ReasoningService.ts)

</details>



## Purpose and Scope

The AI Reasoning System enables advanced post-processing of transcriptions by leveraging large language models (LLMs). Its primary functions include **Transcription Cleanup**—improving grammar, formatting, and clarity of raw transcribed text—and **Agent Interactions**, which encompass executing voice commands, tool calls, and interactive dialogue.

It is designed as a multi-provider system that routes requests dynamically among local inference engines (`llama.cpp`), popular cloud LLM providers (OpenAI, Anthropic, Gemini, Groq), enterprise AI platforms, and the OpenWhispr Cloud service. The system manages API keys securely with auto-refresh and caching, supports retries and timeouts, and normalizes streamed AI outputs for integration into transcription workflows and the agent UI.

This page gives a high-level overview of the AI Reasoning System’s architecture, key components, routing strategies, API key management, thinking suppression, streaming capabilities, and integration with other core subsystems. Detailed implementation and usage can be found in the child pages referenced at the end.

---

## System Architecture

### Core Components and Flow

At the heart of the AI Reasoning System lies the singleton class `ReasoningService` which extends the shared base class `BaseReasoningService`. This service encapsulates all logic for routing requests to different AI providers, managing API keys, and handling streaming conversational responses.

- The **Renderer process** (frontend React/UI and audio pipeline) interacts with `ReasoningService` for post-processing transcriptions and handling agent commands.
- `ReasoningService` maintains a secure in-memory API key cache (`SecureCache`) and coordinates with the Main process for key retrieval.
- Providers implement standardized inference APIs and are registered centrally in `PROVIDER_REGISTRY`.
- Local inferences are delegated to `llama-server` processes managed by `LlamaServerManager`.
- Enterprise platform integrations run in the main process for security and SDK dependency reasons.

```mermaid
graph TB
  subgraph Renderer Process (UI and Audio)
    AudioMgr["AudioManager"]
    AgentUI["Agent Chat UI"]
  end
  
  subgraph "ReasoningService (singleton)"
    Router["processText() & Provider Router"]
    ApiKeyCache["SecureCache (apiKeyCache)"]
    ProviderContext["Shared ProviderContext (prompts, dictionary)"]
  end
  
  subgraph Provider Registry
    OpenAIProv["OpenAI Provider"]
    AnthropicProv["Anthropic Provider"]
    GeminiProv["Gemini Provider"]
    GroqProv["Groq Provider"]
    LocalProv["Local Inference (llama) Provider"]
  end
  
  subgraph Main Process (Security & Inference Helpers)
    TokenStore["tokenStore.js (OS Keyring)"]
    LlamaMgr["LlamaServerManager (llama-server)"]
    EnterpriseHelper["Enterprise AI Providers"]
  end

  AudioMgr -->|request reasoning| Router
  AgentUI --> Router
  Router --> ProviderContext
  ProviderContext --> ApiKeyCache
  Router --> OpenAIProv
  Router --> AnthropicProv
  Router --> GeminiProv
  Router --> GroqProv
  Router --> LocalProv
  ApiKeyCache --> TokenStore
  LocalProv --> LlamaMgr
  Router --> EnterpriseHelper
```

**Sources:** [src/services/ReasoningService.ts:2-60](), [src/helpers/audioManager.js:1-120](), [src/services/ai/inferenceProviders.ts:1-57](), [src/models/ModelRegistry.ts:141-215]()

### Key Classes and Responsibilities

| Component           | Symbol/Location                     | Responsibility                                             |
|---------------------|-----------------------------------|------------------------------------------------------------|
| Reasoning Core      | `ReasoningService` [ts:4-170]()   | Main AI routing service orchestrating multi-provider logic |
| Base API Utilities  | `BaseReasoningService` [ts:1-50]()| Core prompt/template logic and token management             |
| API Key Cache       | `SecureCache<string>` [ts:105-119]() | In-memory time-limited secure key cache                     |
| Provider Registry   | `PROVIDER_REGISTRY` [inferenceProviders.ts]() | Registered AI providers with inference implementations       |
| Local Inference     | `LlamaServerManager` [llamaServerManager.ts]() | Local llama.cpp process lifecycle and API                   |
| Enterprise Helpers  | `enterpriseAiProviders.js`()       | Enterprise-specific provider wrappers and IAM handling     |

---

## Provider Routing and Detection

### Route Determination

The system routes reasoning requests into two primary reasoning paths:

- **Agent mode:** Triggered when a configured agent name is detected in transcribed text, enabling agent commands, external tool execution, and interactive chat.
- **Cleanup mode:** Activated for standard post-transcription cleanup tasks like grammar correction and formatting when no agent invocation occurs, and cleanup is enabled.
- **Skip:** If neither applies, reasoning post-processing is skipped.

This decision is performed by `resolveReasoningRoute`, which analyzes the transcription text and user settings during finalization.

```mermaid
graph TD
  A["Received Text + Settings"]
  B["detectAgentName(text, agentName)"]
  C{"Agent Invoked?"}
  D["Route 'agent': Use agent model + system prompt"]
  E{"Cleanup Enabled?"}
  F["Route 'cleanup': Use cleanup model"]
  G["Route 'skip': No reasoning"]

  A --> B --> C
  C -- Yes --> D
  C -- No --> E
  E -- Yes --> F
  E -- No --> G
```

**Sources:** [src/helpers/audioManager.js:60-100](), [src/config/agentDetection.js:1-22]()

### Provider Categories and Dispatch Modes

The system supports a variety of reasoning providers, categorized as follows:

| Provider Type        | Examples                                 | Dispatch Mode      | Notes                                                    |
|----------------------|------------------------------------------|--------------------|----------------------------------------------------------|
| Cloud (BYOK)         | OpenAI, Anthropic, Gemini, Groq, Tinfoil| `"providers"`      | Uses user’s API keys (Bring Your Own Key)                 |
| Local Inference      | `llama.cpp` via llama-server              | `"local"`          | Runs inference on-device with GGUF models                 |
| LAN/Self-Hosted      | Custom LAN endpoints                      | `"self-hosted"`    | Uses configured local network endpoints                   |
| OpenWhispr Cloud     | OpenWhispr proprietary AI                 | `"openwhispr"`    | Default integrated cloud AI service                        |
| Enterprise Platforms | AWS Bedrock, Azure OpenAI, Google Vertex | `"enterprise"`     | Managed enterprise endpoints with IAM and key control     |

Routing is handled internally by `resolveLlmDispatchMode`, ensuring request parameters adapt to the underlying provider and network location.

**Sources:** [src/services/ReasoningService.ts:80-95](), [src/models/ModelRegistry.ts:230-237]()

---

## Secure and Cached API Key Management

To protect API keys while enabling high-frequency LLM requests, OpenWhispr employs a layered key lifecycle:

- **In-memory cache:** The `ReasoningService` holds API keys securely within a `SecureCache` instance with automatic TTL-based cleanup to avoid stale keys lingering too long.
- **Main process IPC:** On cache misses, the renderer `ReasoningService` fetches keys from the main process via asynchronous IPC calls such as `window.electronAPI.getOpenAIKey()`.
- **OS keyring persistence:** The main process persists encrypted keys securely using OS-native keyrings accessed via the `@napi-rs/keyring` library.

This architecture balances performance, security, and user convenience for API credential management.

**Sources:** [src/services/ReasoningService.ts:170-207](), [src/utils/SecureCache.ts:1-40]()

---

## Thinking Suppression and Streaming Output

### Thinking Suppression

Advanced LLMs occasionally output internal markers or "thinking" tokens (like `[thinking]` blocks) meant for internal use which are undesirable in final output. OpenWhispr implements a **thinking suppression** mechanism that adapts request parameters depending on provider/model capabilities:

- For OpenAI models, key parameters like `max_completion_tokens` are set.
- Some providers receive `reasoning_effort: "none"` flags to bypass delayed responses.
- The suppression logic also filters and strips tags from streamed text responses to keep output clean.

### Streaming Architecture

To provide responsive UI feedback, the system streams partial reasoning outputs as tokens become available. It supports multiple stream chunk types:

- `content`: Plain chat text streamed incrementally.
- `tool_calls`: Tool invocation requests embedded in the reasoning.
- `tool_result`: Outputs of tool calls, including display text and metadata.
- `done`: Signal to indicate stream completion or early termination.

This architecture enables real-time interactive agent chats and incremental cleanup feedback in the transcription overlay.

**Sources:** [src/services/ReasoningService.ts:120-165](), [src/helpers/stripThinking.js:1-18](), [src/hooks/useAudioRecording.js:30-120]()

---

## Model Registry and Configuration

The AI Reasoning System relies on a comprehensive **Model Registry** (`modelRegistryData.json`) that lists all supported models, providers, and related metadata including:

- Transcription models and providers
- Cloud AI providers and their models
- Enterprise providers with custom access policies
- Local inference providers and GGUF models

This registry is accessed via the singleton `ModelRegistry` class, which serves as the authoritative source for UI selectors, config resolution, and routing decisions.

```mermaid
graph LR
  Registry["ModelRegistry.ts"]
  DataJson["modelRegistryData.json"]
  TransProviders["transcriptionProviders"]
  CloudProviders["cloudProviders"]
  EnterpriseProviders["enterpriseProviders"]
  LocalProviders["localProviders"]

  Registry --> DataJson
  DataJson -->|defines| TransProviders
  DataJson -->|defines| CloudProviders
  DataJson -->|defines| EnterpriseProviders
  DataJson -->|defines| LocalProviders
```

**Sources:** [src/models/ModelRegistry.ts:1-240]()

---

## Agent Commands and Custom Dictionary

### Agent Name Detection and Command Routing

OpenWhispr listens for **agent name invocations** in the transcription stream, defined in user settings. When detected, it triggers specialized reasoning with agent-specific system prompts that tailor AI responses to agent commands — including tool calls, note management, and other interactive functions.

### Custom Dictionary and AutoLearn

To enhance accuracy and personalization, the reasoning system supports a **custom dictionary** containing user-specific terms and phrases. This dictionary is integrated into system prompts during reasoning to preserve terminology.

The app also features an **AutoLearn** capability that monitors user edits to transcriptions and learns correction pairs to automatically update the dictionary over time, improving recognition accuracy for personal vocabulary.

---

## Child Pages

For more in-depth coverage of AI Reasoning System internals, see:

- [ReasoningService and Provider Routing](#4.1) — Provider routing, API key handling, retries, timeouts, endpoint negotiation, and thinking suppression in streaming.
- [Local LLM Inference with llama.cpp](#4.2) — Management of `llama-server` processes, GGUF model support, Vulkan acceleration, and the OpenAI-compatible local API.
- [Model Registry and Configuration](#4.3) — Details on `modelRegistryData.json`, the singleton `ModelRegistry`, and shared constants.
- [Agent Commands and Custom Dictionary](#4.4) — Agent name detection, custom dictionary integration, dictionary echo filtering, and AutoLearn corrections.
- [Agent Overlay, Tools and Prompts](#4.5) — Agent UI overlay, tool command processing, PromptStudio configuration, and voice/text command flow.
- [Vector Search and Semantic Indexing](#4.6) — Qdrant vector database, local embeddings pipelines, ONNX worker processes, and hybrid semantic search strategies.

---

**Sources:**

- `src/services/ReasoningService.ts:1-179`  
- `src/helpers/audioManager.js:1-178`  
- `src/models/ModelRegistry.ts:1-240`  
- `src/hooks/useAudioRecording.js:30-120`  
- `src/services/ai/inferenceProviders.ts:1-57`

---

