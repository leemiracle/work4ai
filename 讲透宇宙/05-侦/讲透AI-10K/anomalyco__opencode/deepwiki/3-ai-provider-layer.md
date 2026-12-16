<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 3 AI Provider Layer · fetched 2026-11-19 -->

# AI Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/README.md](packages/ai/README.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/src/effect.ts](packages/ai/src/effect.ts)
- [packages/ai/src/experimental.ts](packages/ai/src/experimental.ts)
- [packages/ai/src/image-client.ts](packages/ai/src/image-client.ts)
- [packages/ai/src/image.ts](packages/ai/src/image.ts)
- [packages/ai/src/index.ts](packages/ai/src/index.ts)
- [packages/ai/src/media-client.ts](packages/ai/src/media-client.ts)
- [packages/ai/src/media-model.ts](packages/ai/src/media-model.ts)
- [packages/ai/src/media.ts](packages/ai/src/media.ts)
- [packages/ai/src/protocols/google-images.ts](packages/ai/src/protocols/google-images.ts)
- [packages/ai/src/protocols/openai-images.ts](packages/ai/src/protocols/openai-images.ts)
- [packages/ai/src/protocols/xai-images.ts](packages/ai/src/protocols/xai-images.ts)
- [packages/ai/src/protocols/xai-video.ts](packages/ai/src/protocols/xai-video.ts)
- [packages/ai/src/protocols/zai-images.ts](packages/ai/src/protocols/zai-images.ts)
- [packages/ai/src/providers/google.ts](packages/ai/src/providers/google.ts)
- [packages/ai/src/providers/index.ts](packages/ai/src/providers/index.ts)
- [packages/ai/src/providers/xai.ts](packages/ai/src/providers/xai.ts)
- [packages/ai/src/providers/xai/videos.ts](packages/ai/src/providers/xai/videos.ts)
- [packages/ai/src/public.ts](packages/ai/src/public.ts)
- [packages/ai/src/route/media-protocol.ts](packages/ai/src/route/media-protocol.ts)
- [packages/ai/src/route/media.ts](packages/ai/src/route/media.ts)
- [packages/ai/src/speech-client.ts](packages/ai/src/speech-client.ts)
- [packages/ai/src/transcription-client.ts](packages/ai/src/transcription-client.ts)
- [packages/ai/src/utils/media-type.ts](packages/ai/src/utils/media-type.ts)
- [packages/ai/src/video-client.ts](packages/ai/src/video-client.ts)
- [packages/ai/src/video.ts](packages/ai/src/video.ts)
- [packages/ai/test/exports.test.ts](packages/ai/test/exports.test.ts)
- [packages/ai/test/image-job.test.ts](packages/ai/test/image-job.test.ts)
- [packages/ai/test/image.test.ts](packages/ai/test/image.test.ts)
- [packages/ai/test/image.types.ts](packages/ai/test/image.types.ts)
- [packages/ai/test/media.test.ts](packages/ai/test/media.test.ts)
- [packages/ai/test/promise-parity.types.ts](packages/ai/test/promise-parity.types.ts)
- [packages/ai/test/promise.test.ts](packages/ai/test/promise.test.ts)
- [packages/ai/test/provider-package.test.ts](packages/ai/test/provider-package.test.ts)
- [packages/ai/test/provider/google-images.recorded.test.ts](packages/ai/test/provider/google-images.recorded.test.ts)
- [packages/ai/test/provider/media-entrypoints.test.ts](packages/ai/test/provider/media-entrypoints.test.ts)
- [packages/ai/test/provider/meta-capabilities.test.ts](packages/ai/test/provider/meta-capabilities.test.ts)
- [packages/ai/test/provider/meta-images.recorded.test.ts](packages/ai/test/provider/meta-images.recorded.test.ts)
- [packages/ai/test/provider/openai-images.recorded.test.ts](packages/ai/test/provider/openai-images.recorded.test.ts)
- [packages/ai/test/provider/xai-images.recorded.test.ts](packages/ai/test/provider/xai-images.recorded.test.ts)
- [packages/ai/test/provider/xai-images.test.ts](packages/ai/test/provider/xai-images.test.ts)
- [packages/ai/test/provider/xai-video.recorded.test.ts](packages/ai/test/provider/xai-video.recorded.test.ts)
- [packages/ai/test/provider/zai-images.recorded.test.ts](packages/ai/test/provider/zai-images.recorded.test.ts)
- [packages/ai/test/provider/zai-images.test.ts](packages/ai/test/provider/zai-images.test.ts)
- [packages/ai/test/video.test.ts](packages/ai/test/video.test.ts)
- [packages/ai/test/video.types.ts](packages/ai/test/video.types.ts)
- [packages/core/src/aisdk-native.ts](packages/core/src/aisdk-native.ts)
- [packages/core/src/model-resolver.ts](packages/core/src/model-resolver.ts)
- [packages/core/src/provider.ts](packages/core/src/provider.ts)
- [packages/core/src/variant.ts](packages/core/src/variant.ts)
- [packages/core/test/aisdk-native.test.ts](packages/core/test/aisdk-native.test.ts)
- [packages/core/test/model-resolver.test.ts](packages/core/test/model-resolver.test.ts)
- [packages/core/test/provider.test.ts](packages/core/test/provider.test.ts)
- [packages/core/test/variant.test.ts](packages/core/test/variant.test.ts)

</details>



The AI Provider Layer provides a schema-first, Effect-based model and provider abstraction for OpenCode. It normalizes protocol differences across dozens of upstream LLM services while supporting native features such as tool streaming, reasoning effort, prompt caching, and multimodal assets [packages/ai/README.md:1-53]().

For a comprehensive breakdown, see the child pages:
- [packages/ai Library](#3.1)
- [Provider Plugins & Authentication](#3.2)
- [Model Catalog & Resolution](#3.3)

---

## Architecture & Big Picture

The provider layer bridges user intent and configuration (`opencode.json`, model metadata, and authentication credentials) to executable wire protocols and LLM endpoints.

### Natural Language to Code Entity Mapping: Model Resolution & Provider Routing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Config[/"User Configuration & Model Selection"/]
        CatalogData[/"models.dev Catalog Snapshot"/]
        AuthCredentials[/"API Keys & OAuth Tokens"/]
    end

    subgraph "CodeEntitySpace"
        ModelResolverService["ModelResolver.Service\n(packages/core/src/model-resolver.ts)"]
        ProviderModule["Provider\n(packages/core/src/provider.ts)"]
        AISDKNativeModule["AISDKNative\n(packages/core/src/aisdk-native.ts)"]
        VariantModule["Variant\n(packages/core/src/variant.ts)"]
        RouteClient["Route\n(packages/ai/src/route/client.ts)"]
    end

    Config -.-> ModelResolverService
    CatalogData -.-> ProviderModule
    AuthCredentials -.-> ModelResolverService

    ModelResolverService --> VariantModule
    ModelResolverService --> AISDKNativeModule
    AISDKNativeModule --> ProviderModule
    ProviderModule --> RouteClient
```

Sources: [packages/ai/test/exports.test.ts:50](), [packages/ai/README.md:1-24](), [packages/core/src/model-resolver.ts:148-159]()

---

## 3.1. packages/ai Library

The `packages/ai` library is a standalone Effect and promise-based LLM client [packages/ai/README.md:6-47](). It supplies schema-first APIs for text, images, video, speech, and transcription [packages/ai/README.md:1-4](). It manages route execution, HTTP/WebSocket transports, error normalization, and testing utilities [packages/ai/README.md:6-23](). The `ai.make()` function provides a Promise-based interface [packages/ai/src/index.ts:95-96](), while `@opencode/ai/effect` offers an Effect-based API [packages/ai/src/effect.ts:8-25](). It also includes utilities for tool execution loops (`ai.loop`) [packages/ai/src/index.ts:138-148]() and structured output generation [packages/ai/src/index.ts:114-124]().

For details, see [packages/ai Library](#3.1).

### Wire Protocols & Provider Packages

Requests are lowered into provider-native payloads via runnable `Route` definitions [packages/ai/test/exports.test.ts:130-134](). The `packages/ai/src/providers` directory contains various provider implementations [packages/ai/test/exports.test.ts:20-43](). These include Amazon Bedrock, Anthropic, Google Vertex, OpenAI, Mistral, Cohere, xAI, OpenRouter, Cloudflare AI Gateway, and others [packages/ai/test/exports.test.ts:20-43](). The library also defines specific wire protocols like `OpenAIChat`, `OpenAIResponses`, `AnthropicMessages`, and `Gemini` [packages/ai/test/exports.test.ts:44-52]().

For details, see [packages/ai Library](#3.1).

---

## 3.2. Provider Plugins & Authentication

Core provider integrations in `core/src/plugin/provider/*` implement connection lifecycles, OAuth/PKCE authorization flows, and API key management for services such as OpenAI/ChatGPT Codex, GitHub Copilot, Azure OpenAI, Google Vertex, xAI, OpenCode Zen, LLM Gateways, and local Ollama instances [packages/core/src/provider.ts:30-107]().

For details, see [Provider Plugins & Authentication](#3.2).

---

## 3.3. Model Catalog & Resolution

Model discovery relies on `models.dev` snapshots and the core `Catalog` service [packages/core/src/model-resolver.ts:148-157](). The `ModelResolver` service resolves model variants, provider policies, and runtime parameters before delegating execution to `packages/ai` routes [packages/core/src/model-resolver.ts:119-157]().

For details, see [Model Catalog & Resolution](#3.3).

---

### Natural Language to Code Entity Mapping: Request Execution & Transport

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PromptInput[/"User Prompt & Chat History"/]
        ModelChoice[/"Selected Model & Effort Variant"/]
    end

    subgraph "CodeEntitySpace"
        LLMModule["LLM.generate / LLM.stream\n(packages/ai/src/llm.ts)"]
        ImageModule["Image.generate\n(packages/ai/src/image.ts)"]
        SpeechModule["Speech.generate / Speech.stream\n(packages/ai/src/speech.ts)"]
        TranscriptionModule["Transcription.transcribe\n(packages/ai/src/transcription.ts)"]
        DecisionModule["Decision.generate\n(packages/ai/src/decision.ts)"]

        AIClientService["AIClient.Service\n(packages/ai/src/ai-client.ts)"]
        RequestExecutorService["RequestExecutor.Service\n(packages/ai/src/route/executor.ts)"]
        ProtocolModule["Protocol.make\n(packages/ai/src/route/protocol.ts)"]
        RouteModule["Route.make\n(packages/ai/src/route/route.ts)"]
        WebSocketTransportModule["WebSocketTransport.makeDirect\n(packages/ai/src/route/websocket.ts)"]
    end

    PromptInput --> LLMModule
    ModelChoice --> LLMModule
    ModelChoice --> ImageModule
    ModelChoice --> SpeechModule
    ModelChoice --> TranscriptionModule
    ModelChoice --> DecisionModule

    LLMModule --> AIClientService
    ImageModule --> AIClientService
    SpeechModule --> AIClientService
    TranscriptionModule --> AIClientService
    DecisionModule --> AIClientService

    AIClientService --> RequestExecutorService
    RequestExecutorService --> ProtocolModule
    ProtocolModule --> RouteModule
    RouteModule --> WebSocketTransportModule
```

Sources: [packages/ai/src/index.ts:1-268](), [packages/ai/test/exports.test.ts:77-97](), [packages/ai/test/exports.test.ts:121-125]()

---

