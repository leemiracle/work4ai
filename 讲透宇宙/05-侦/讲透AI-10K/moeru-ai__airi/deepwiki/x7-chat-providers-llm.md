<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Chat Providers (LLM) · fetched 2026-11-19 -->

# Chat Providers (LLM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-web/src/pages/official-provider-chat.browser.test.ts](apps/stage-web/src/pages/official-provider-chat.browser.test.ts)
- [packages/core-agent/README.md](packages/core-agent/README.md)
- [packages/core-agent/src/messages/chat-completions.ts](packages/core-agent/src/messages/chat-completions.ts)
- [packages/core-agent/src/runtime/chat-completions.test.ts](packages/core-agent/src/runtime/chat-completions.test.ts)
- [packages/core-agent/src/runtime/chat-completions.ts](packages/core-agent/src/runtime/chat-completions.ts)
- [packages/core-agent/src/runtime/generation-token-limit.test.ts](packages/core-agent/src/runtime/generation-token-limit.test.ts)
- [packages/core-agent/src/runtime/generation.ts](packages/core-agent/src/runtime/generation.ts)
- [packages/core-agent/src/runtime/llm-service.test.ts](packages/core-agent/src/runtime/llm-service.test.ts)
- [packages/core-agent/src/runtime/llm-service.ts](packages/core-agent/src/runtime/llm-service.ts)
- [packages/core-agent/src/runtime/request-context.ts](packages/core-agent/src/runtime/request-context.ts)
- [packages/core-agent/src/runtime/responses.test.ts](packages/core-agent/src/runtime/responses.test.ts)
- [packages/core-agent/src/runtime/responses.ts](packages/core-agent/src/runtime/responses.ts)
- [packages/core-agent/src/types/llm.ts](packages/core-agent/src/types/llm.ts)
- [packages/provider-inference/README.md](packages/provider-inference/README.md)
- [packages/provider-inference/src/generation.ts](packages/provider-inference/src/generation.ts)
- [packages/provider-inference/src/index.ts](packages/provider-inference/src/index.ts)
- [packages/provider-inference/src/providers/cloud/openai-compatible/index.ts](packages/provider-inference/src/providers/cloud/openai-compatible/index.ts)
- [packages/provider-inference/src/providers/cloud/openai/index.ts](packages/provider-inference/src/providers/cloud/openai/index.ts)
- [packages/provider-inference/src/providers/responses.test.ts](packages/provider-inference/src/providers/responses.test.ts)
- [packages/stage-pages/src/pages/settings/providers/chat/official-provider.vue](packages/stage-pages/src/pages/settings/providers/chat/official-provider.vue)
- [packages/stage-pages/src/pages/settings/providers/speech/official-provider-speech.vue](packages/stage-pages/src/pages/settings/providers/speech/official-provider-speech.vue)
- [packages/stage-pages/src/pages/settings/providers/transcription/official-provider-transcription.vue](packages/stage-pages/src/pages/settings/providers/transcription/official-provider-transcription.vue)
- [packages/stage-ui/src/libs/providers/providers/official/index.test.ts](packages/stage-ui/src/libs/providers/providers/official/index.test.ts)
- [packages/stage-ui/src/libs/providers/providers/official/index.ts](packages/stage-ui/src/libs/providers/providers/official/index.ts)
- [packages/stage-ui/src/stores/ai/chat-llm/llm.test.ts](packages/stage-ui/src/stores/ai/chat-llm/llm.test.ts)
- [packages/stage-ui/src/stores/ai/chat-llm/llm.ts](packages/stage-ui/src/stores/ai/chat-llm/llm.ts)

</details>



## Purpose and Scope

This page documents the chat provider system for Large Language Models (LLMs) and the consciousness module that manages their configuration. Chat providers enable AIRI to generate text responses using various LLM services, abstracted through a unified API.

The chat providers form the intelligence layer of AIRI’s AI character system and integrate with over 40 LLM services. The `useConsciousnessStore` module (`packages/stage-ui/src/stores/modules/consciousness.ts:11-199`) manages user and system state for the active chat LLM provider and model selections. The runtime-neutral `@proj-airi/provider-inference` package defines provider capabilities, configuration schemas, and factory functions implementing service-specific details for providers including OpenAI, Anthropic, OpenRouter, Ollama, and the official AIRI provider (`packages/stage-ui/src/libs/providers/providers/official/index.ts:58-115`). Furthermore, `@proj-airi/core-agent` coordinates LLM streaming, transient retries, protocol adaptation (`chat-completions` and `responses`), and tool-calling execution loops (`packages/core-agent/src/runtime/llm-service.ts:75-161`).

This page covers:
- The Consciousness state management module and model selection (`useConsciousnessStore`).
- Runtime-neutral provider definitions and protocol implementations for LLM chat providers (`providerOfficialChat`).
- Provider configuration UI integration and analytics instrumentation.
- LLM streaming request handling, protocol adaptation, transient retries, and tool compatibility error recovery.

Sources: [packages/stage-ui/src/stores/modules/consciousness.ts:11-166](), [packages/stage-ui/src/libs/providers/providers/official/index.ts:58-115](), [packages/core-agent/src/runtime/llm-service.ts:75-161]()

---

## Consciousness Module Architecture

### State Management

The `useConsciousnessStore` Pinia store (`packages/stage-ui/src/stores/modules/consciousness.ts:11-199`) manages the current chat provider, model, and related settings. It persists state using atomic manual reset wrappers to separate durable localStorage from live state sync between renderer windows.

**Key State Properties:**
- `activeProvider`: Selected chat provider ID (`packages/stage-ui/src/stores/modules/consciousness.ts:21`).
- `activeModel`: Selected model ID from the provider's catalog (`packages/stage-ui/src/stores/modules/consciousness.ts:22`).
- `activeCustomModelName`: User-entered model name for custom providers without model listing (`packages/stage-ui/src/stores/modules/consciousness.ts:23`).
- `temperature` / `topP`: Saved sampling parameters (`packages/stage-ui/src/stores/modules/consciousness.ts:58-68`).

A synchronous watcher clears the active model and custom model name immediately after `activeProvider` changes to prevent stale model selections (`packages/stage-ui/src/stores/modules/consciousness.ts:107-113`).

Sources: [packages/stage-ui/src/stores/modules/consciousness.ts:11-162]()

### Consciousness Module Data Flow

Diagrammatic representation of consciousness store selection flow from settings panel to model instantiation:

Title: "Consciousness Store Flow"
```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    UI_SettingsPanel["UserUISettingsPanel"]
  end

  subgraph "CodeEntitySpace"
    ConsciousnessStore["useConsciousnessStore()"]
    ProvidersStore["useProviderStore()"]
    SettingsStore["useConsciousnessSettingsStore()"]
    ProviderInstance["getChatProviderInstance()"]
  end

  UI_SettingsPanel -->|"selects activeProvider"| ConsciousnessStore
  ConsciousnessStore -->|"loads models via"| ProvidersStore
  ConsciousnessStore -->|"creates provider instance via"| ProvidersStore
  ProvidersStore -->|"injects settings from"| SettingsStore
  ProvidersStore -->|"returns configured LLM instance"| ProviderInstance
```
Sources: [packages/stage-ui/src/stores/modules/consciousness.ts:11-144](), [packages/stage-ui/src/stores/providers/provider.ts:84-120]()

---

## Provider Implementation and Configuration

### Runtime-Neutral Provider Definitions and Protocols

AIRI supports multiple LLM chat protocols and providers through `@proj-airi/provider-inference`. Providers are runtime-neutral factory definitions that produce an LLM generation function.

- **Official AIRI Provider (`providerOfficialChat`)**: Defined in `packages/stage-ui/src/libs/providers/providers/official/index.ts`, it wraps the backend-authenticated AIRI generation service supporting switching between `'chat-completions'` and `'responses'` protocols with authenticated request headers (`packages/stage-ui/src/libs/providers/providers/official/index.ts:58-101`).
- **Other Providers**: Include Anthropic, OpenRouter, and Ollama, each exposed through universal configuration schemas.

Sources: [packages/stage-ui/src/libs/providers/providers/official/index.ts:58-101]()

### Sampling Parameters and Opt-in Logic

Sampling parameters like temperature and nucleus sampling (`top_p`) control randomness in output generation:
- These parameters are saved and persisted by the consciousness store but **only included in outgoing API requests when explicitly enabled** (`packages/stage-ui/src/stores/modules/consciousness.ts:58-73`).
- The store preserves zero values explicitly as valid sampling values when enabled (`packages/stage-ui/src/stores/modules/consciousness.test.ts:45-87`).

Sources: [packages/stage-ui/src/stores/modules/consciousness.ts:58-73](), [packages/stage-ui/src/stores/modules/consciousness.test.ts:45-87]()

### Model Catalog and Generation Request Flow

Diagrammatic representation of generation request routing from UI catalog selections to upstream LLM endpoints:

Title: "Model Catalog and Generation Request Flow"
```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    UI_ModelSelection["UserModelSelectionUI"]
  end

  subgraph "CodeEntitySpace"
    ProviderOfficialChat["providerOfficialChat"]
    CreateProvider["createProvider()"]
    GenerationFn["generation()"]
  end

  subgraph "ExternalAPI"
    UpstreamLLMEndpoint["ExternalLLMEndpoint"]
  end

  UI_ModelSelection -->|"selects provider and model"| ProviderOfficialChat
  ProviderOfficialChat -->|"calls"| CreateProvider
  CreateProvider -->|"returns"| GenerationFn
  GenerationFn -->|"executes generation request"| UpstreamLLMEndpoint
```
Sources: [packages/stage-ui/src/libs/providers/providers/official/index.ts:58-101]()

---

## LLM Service Orchestration and Protocol Adapters

Chat generation requests from stage UI or bots are managed via `@proj-airi/core-agent` and wrapped in stores like `useLLM` (`packages/stage-ui/src/stores/ai/chat-llm/llm.ts:28-116`). The underlying service orchestration handles protocol dispatch, transient error retries, and automatic error recovery for tool-calling and content-array serialization incompatibilities.

### Runtime Orchestration (`streamFrom`)

The core execution function `streamFrom` (`packages/core-agent/src/runtime/llm-service.ts:75-161`) handles:
- **Step Resolution**: Inspects runtime steps via `resolveStep` to dynamically update models, headers, and system prompts before tool continuations (`packages/core-agent/src/runtime/llm-service.ts:82-93`).
- **Transient Error Retries**: Automatically retries requests failing with HTTP 408, 429, or 5xx status codes before any stream event reaches the consumer (`packages/core-agent/src/runtime/llm-service.ts:27-47`). Delays follow `Retry-After` headers or fall back to exponential backoff (3s, 6s, 12s) up to three attempts.
- **Protocol Dispatch**: Selects between the Chat Completions adapter (`streamChatCompletions`) and the Responses API adapter (`streamResponses`) based on the resolved `GenerationRequest` configuration (`packages/core-agent/src/runtime/llm-service.ts:145-147`).

Sources: [packages/core-agent/src/runtime/llm-service.ts:27-147](), [packages/stage-ui/src/stores/ai/chat-llm/llm.ts:28-93]()

### Protocol Adapters

1. **Chat Completions Adapter (`streamChatCompletions`)**: Defined in `packages/core-agent/src/runtime/chat-completions.ts`, it integrates with `@xsai/stream-text` to process standard chat protocols. It handles dynamic tool registration, content-array flattening when models reject sequences (`packages/core-agent/src/runtime/chat-completions.ts:85-94`), and step-based continuation scopes (`packages/core-agent/src/runtime/chat-completions.ts:58-63`).
2. **Responses API Adapter (`streamResponses`)**: Defined in `packages/core-agent/src/runtime/responses.ts`, it interfaces with `@xsai-ext/responses` using `store: false`. It replays native `ItemParam` lists, handles tool executions for up to 10 steps, parses citations, and extracts reasoning records without transmitting raw vendor state across protocol switches (`packages/core-agent/src/runtime/responses.ts:78-92`).

Sources: [packages/core-agent/src/runtime/chat-completions.ts:18-124](), [packages/core-agent/src/runtime/responses.ts:78-145]()

### Error Recovery and Compatibility Degradation

The frontend `useLLM` store wraps `streamFrom` to catch and auto-mitigate known provider restrictions:
- **Tool-Related Errors**: When a model rejects tool calling (e.g. `llama3 does not support tools`), `isToolRelatedError` detects the failure and automatically caches `toolsCompatibility` to `false` for that model key (`packages/stage-ui/src/stores/ai/chat-llm/llm.ts:72-75`).
- **Content-Array Incompatibilities**: When strict gateways reject content part arrays with HTTP 400 (`expected a string`), `isContentArrayRelatedError` flags `contentArrayCompatibility` to `false` and performs an inline retry with flattened string content (`packages/stage-ui/src/stores/ai/chat-llm/llm.ts:82-90`).

Sources: [packages/stage-ui/src/stores/ai/chat-llm/llm.test.ts:73-125](), [packages/stage-ui/src/stores/ai/chat-llm/llm.ts:68-93]()

### Chat Execution and Protocol Flow

Diagrammatic representation of chat execution orchestration from `useLLM()` down to protocol adapters and SDK drivers:

Title: "Chat Execution and Protocol Flow"
```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    UI_ChatStream["UserChatStreamRequest"]
  end

  subgraph "CodeEntitySpace"
    LLMStore["useLLM()"]
    CoreStreamFrom["streamFrom()"]
    ChatCompletions["streamChatCompletions()"]
    ResponsesAdapter["streamResponses()"]
  end

  subgraph "UpstreamProviders"
    XsaiStreamText["@xsai/stream-text"]
    XsaiResponses["@xsai-ext/responses"]
  end

  UI_ChatStream -->|"invokes stream()"| LLMStore
  LLMStore -->|"calls coreStreamFrom()"| CoreStreamFrom
  CoreStreamFrom -->|"dispatches protocol"| ChatCompletions
  CoreStreamFrom -->|"dispatches protocol"| ResponsesAdapter
  ChatCompletions -->|"calls"| XsaiStreamText
  ResponsesAdapter -->|"calls"| XsaiResponses
```
Sources: [packages/stage-ui/src/stores/ai/chat-llm/llm.ts:32-93](), [packages/core-agent/src/runtime/llm-service.ts:75-147]()

---

## Summary

- The **Consciousness module** (`useConsciousnessStore`) manages state and configuration for chat LLM providers and models (`packages/stage-ui/src/stores/modules/consciousness.ts:11-166`).
- The **Provider inference system** encapsulates runtime-neutral provider definitions and generation protocols (`packages/stage-ui/src/libs/providers/providers/official/index.ts:58-115`).
- Sampling parameters are opt-in to avoid accidental overrides (`packages/stage-ui/src/stores/modules/consciousness.test.ts:29-34`).
- **Core Agent services** (`streamFrom`) orchestrate retries, tool rounds, and multi-protocol streaming (`packages/core-agent/src/runtime/llm-service.ts:75-161`).
- Frontend stores (`useLLM`) provide automatic fallback degradation for incompatible tools and content arrays (`packages/stage-ui/src/stores/ai/chat-llm/llm.ts:68-93`).

Sources: [packages/stage-ui/src/stores/modules/consciousness.ts:11-166](), [packages/stage-ui/src/libs/providers/providers/official/index.ts:58-115](), [packages/core-agent/src/runtime/llm-service.ts:75-161](), [packages/stage-ui/src/stores/ai/chat-llm/llm.ts:68-93]()

# End of 3.2.2 Chat Providers (LLM)

---

