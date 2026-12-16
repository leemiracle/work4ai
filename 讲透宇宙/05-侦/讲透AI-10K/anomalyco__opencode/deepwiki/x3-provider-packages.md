<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · extra page Provider Packages · fetched 2026-11-19 -->

# Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/protocols/google-embed-content.ts](packages/ai/src/protocols/google-embed-content.ts)
- [packages/ai/src/protocols/google-vertex-predict-embeddings.ts](packages/ai/src/protocols/google-vertex-predict-embeddings.ts)
- [packages/ai/src/protocols/index.ts](packages/ai/src/protocols/index.ts)
- [packages/ai/src/protocols/utils/bedrock-auth.ts](packages/ai/src/protocols/utils/bedrock-auth.ts)
- [packages/ai/src/providers/alibaba.ts](packages/ai/src/providers/alibaba.ts)
- [packages/ai/src/providers/amazon-bedrock-mantle.ts](packages/ai/src/providers/amazon-bedrock-mantle.ts)
- [packages/ai/src/providers/amazon-bedrock.ts](packages/ai/src/providers/amazon-bedrock.ts)
- [packages/ai/src/providers/amazon-bedrock/mantle.ts](packages/ai/src/providers/amazon-bedrock/mantle.ts)
- [packages/ai/src/providers/amazon-bedrock/mantle/chat.ts](packages/ai/src/providers/amazon-bedrock/mantle/chat.ts)
- [packages/ai/src/providers/amazon-bedrock/mantle/responses.ts](packages/ai/src/providers/amazon-bedrock/mantle/responses.ts)
- [packages/ai/src/providers/anthropic-compatible.ts](packages/ai/src/providers/anthropic-compatible.ts)
- [packages/ai/src/providers/anthropic.ts](packages/ai/src/providers/anthropic.ts)
- [packages/ai/src/providers/azure.ts](packages/ai/src/providers/azure.ts)
- [packages/ai/src/providers/baseten.ts](packages/ai/src/providers/baseten.ts)
- [packages/ai/src/providers/cerebras.ts](packages/ai/src/providers/cerebras.ts)
- [packages/ai/src/providers/cloudflare-ai-gateway.ts](packages/ai/src/providers/cloudflare-ai-gateway.ts)
- [packages/ai/src/providers/cloudflare-workers-ai.ts](packages/ai/src/providers/cloudflare-workers-ai.ts)
- [packages/ai/src/providers/cohere.ts](packages/ai/src/providers/cohere.ts)
- [packages/ai/src/providers/deepinfra.ts](packages/ai/src/providers/deepinfra.ts)
- [packages/ai/src/providers/deepseek.ts](packages/ai/src/providers/deepseek.ts)
- [packages/ai/src/providers/digitalocean.ts](packages/ai/src/providers/digitalocean.ts)
- [packages/ai/src/providers/fireworks.ts](packages/ai/src/providers/fireworks.ts)
- [packages/ai/src/providers/google-vertex-chat.ts](packages/ai/src/providers/google-vertex-chat.ts)
- [packages/ai/src/providers/google-vertex-messages.ts](packages/ai/src/providers/google-vertex-messages.ts)
- [packages/ai/src/providers/google-vertex-mistral.ts](packages/ai/src/providers/google-vertex-mistral.ts)
- [packages/ai/src/providers/google-vertex-responses.ts](packages/ai/src/providers/google-vertex-responses.ts)
- [packages/ai/src/providers/google-vertex-shared.ts](packages/ai/src/providers/google-vertex-shared.ts)
- [packages/ai/src/providers/google-vertex.ts](packages/ai/src/providers/google-vertex.ts)
- [packages/ai/src/providers/google-vertex/mistral.ts](packages/ai/src/providers/google-vertex/mistral.ts)
- [packages/ai/src/providers/groq.ts](packages/ai/src/providers/groq.ts)
- [packages/ai/src/providers/meta.ts](packages/ai/src/providers/meta.ts)
- [packages/ai/src/providers/moonshot.ts](packages/ai/src/providers/moonshot.ts)
- [packages/ai/src/providers/openai.ts](packages/ai/src/providers/openai.ts)
- [packages/ai/src/providers/opencode.ts](packages/ai/src/providers/opencode.ts)
- [packages/ai/src/providers/togetherai.ts](packages/ai/src/providers/togetherai.ts)
- [packages/ai/src/providers/typesafe-ai.ts](packages/ai/src/providers/typesafe-ai.ts)
- [packages/ai/src/route/embedding.ts](packages/ai/src/route/embedding.ts)
- [packages/ai/test/auth-options.types.ts](packages/ai/test/auth-options.types.ts)
- [packages/ai/test/embedding.test.ts](packages/ai/test/embedding.test.ts)
- [packages/ai/test/fixtures/recordings/google-embedding/embeds-an-image-and-text-into-one-vector-each.json](packages/ai/test/fixtures/recordings/google-embedding/embeds-an-image-and-text-into-one-vector-each.json)
- [packages/ai/test/fixtures/recordings/google-embedding/embeds-text-through-batchembedcontents.json](packages/ai/test/fixtures/recordings/google-embedding/embeds-text-through-batchembedcontents.json)
- [packages/ai/test/fixtures/recordings/google-embedding/maps-inputtype-to-a-task-type-for-gemini-embedding-001.json](packages/ai/test/fixtures/recordings/google-embedding/maps-inputtype-to-a-task-type-for-gemini-embedding-001.json)
- [packages/ai/test/fixtures/recordings/google-vertex-embedding/embeds-gemini-embedding-001-one-text-per-predict-request.json](packages/ai/test/fixtures/recordings/google-vertex-embedding/embeds-gemini-embedding-001-one-text-per-predict-request.json)
- [packages/ai/test/fixtures/recordings/google-vertex-embedding/embeds-text-through-predict.json](packages/ai/test/fixtures/recordings/google-vertex-embedding/embeds-text-through-predict.json)
- [packages/ai/test/lib/env.ts](packages/ai/test/lib/env.ts)
- [packages/ai/test/provider-options/google-vertex-chat.types.ts](packages/ai/test/provider-options/google-vertex-chat.types.ts)
- [packages/ai/test/provider-options/openai.types.ts](packages/ai/test/provider-options/openai.types.ts)
- [packages/ai/test/provider/bedrock-mantle.test.ts](packages/ai/test/provider/bedrock-mantle.test.ts)
- [packages/ai/test/provider/embedding.recorded.test.ts](packages/ai/test/provider/embedding.recorded.test.ts)
- [packages/ai/test/provider/google-vertex.test.ts](packages/ai/test/provider/google-vertex.test.ts)
- [packages/ai/test/provider/groq.test.ts](packages/ai/test/provider/groq.test.ts)
- [packages/ai/test/provider/meta.test.ts](packages/ai/test/provider/meta.test.ts)
- [packages/ai/test/provider/native-providers.test.ts](packages/ai/test/provider/native-providers.test.ts)

</details>



## Purpose and Scope

This page documents the architecture, implementation, and resolution mechanisms of provider packages within OpenCode. Provider definitions reside in `packages/ai/src/providers` and are bridged to the Effect-based core runtime via `packages/core/src/aisdk-native.ts`, `packages/core/src/provider.ts`, and `packages/core/src/model-resolver.ts` [packages/core/src/aisdk-native.ts:24-80](). These modules translate standard Vercel AI SDK specifiers and custom cloud configurations into strongly typed, provider-native wire routes, request bodies, and authentication headers [packages/core/src/aisdk-native.ts:35-56]().

---

## 1. Provider Package Resolution & AISDK Native Rewriting

OpenCode supports loading models configured via standard Vercel AI SDK package specifiers (such as `@ai-sdk/openai` or `@ai-sdk/google-vertex`) and transparently rewriting them to optimized native `@opencode/ai/providers/*` routes [packages/core/src/aisdk-native.ts:59-80]().

The `AISDKNative.rewrite` function evaluates requested catalog models against internal maps of canonical packages and host-specific provider definitions [packages/core/src/aisdk-native.ts:24-57](). If a mapping exists, headers, settings, and request bodies are translated into native configuration overlays [packages/core/src/aisdk-native.ts:35-56]().

```mermaid
graph TD
    A["User Model Configuration"] --> B["AISDKNative.rewrite(target, input)"]
    B --> C{"Check HOSTS / PACKAGES map"}
    C -->|AI SDK Specifier| D["Map to @opencode/ai/providers/*"]
    C -->|Native Route| E["Preserve Native Specifier"]
    D --> F["Provider.packageName(specifier)"]
    E --> F
    F --> G["Provider.builtins Map lookup"]
    G --> H["Dynamic importModule / resolveModule"]

    classDef default font-family:monospace;
```
*Diagram 1: Provider-Package Resolution and Rewriting Flow*

Sources: [packages/core/src/aisdk-native.ts:24-140](), [packages/core/src/provider.ts:27-110]()

---

## 2. Key Provider Families & Implementations

Provider packages in `packages/ai/src/providers` export standardized configuration facades (`configure`, `model`, `routes`) that target specific upstream wire protocols [packages/ai/src/providers/index.ts:1-44]().

### Google Vertex Family

The Google Vertex provider family (`google-vertex.ts`, `google-vertex-messages.ts`, `google-vertex-responses.ts`) supports multiple API surfaces including native Gemini generation (`google-vertex-gemini`), Anthropic Messages via Vertex (`google-vertex-messages`), and OpenAI compatibility layers (`google-vertex-responses`) [packages/core/src/aisdk-native.ts:107-110](), [packages/ai/src/providers/index.ts:22-28]().

*   **Credential Loading**: `GoogleVertexShared.loadADCClient` discovers Application Default Credentials via `CLOUDSDK_CONFIG`, `GOOGLE_APPLICATION_CREDENTIALS`, or standard environment files while honoring project quota overrides [packages/ai/test/provider/google-vertex.test.ts:17-66]().
*   **Express Mode & API Keys**: When an API key is provided, Express Mode endpoints are selected, rejecting tuned endpoint models that require OAuth [packages/ai/src/providers/google-vertex.ts:142-161]().
*   **Service Tiers & Labels**: Metadata such as billing labels and service tiers (`flex`, standard) are automatically injected into request headers (`x-vertex-ai-llm-shared-request-type`) and request bodies [packages/ai/src/providers/google-vertex.ts:54-88](), [packages/ai/test/provider/google-vertex.test.ts:132-150]().
*   **Gemini Protocol**: The `Gemini` protocol handles specific request and response schemas for Google's Gemini models, including managing `thinkingConfig` options and adapting system instructions and tool calls [packages/ai/src/providers/google-vertex.ts:27-71]().

Sources: [packages/ai/src/providers/google-vertex.ts:1-179](), [packages/ai/test/provider/google-vertex.test.ts:17-170](), [packages/ai/src/providers/google-vertex-messages.ts:37-65](), [packages/ai/src/providers/google-vertex-responses.ts:28-36]()

### Anthropic-Compatible & Anthropic

*   **Anthropic (`anthropic.ts`)**: Wraps `AnthropicCompatible.configure` with `DEFAULT_BASE_URL` and manages `ANTHROPIC_API_KEY` environment fallback and `x-api-key` header injection [packages/ai/src/providers/anthropic.ts:31-47](). It prevents combining `apiKey` with `authToken` [packages/ai/src/providers/anthropic.ts:54-58]().
*   **Anthropic-Compatible (`anthropic-compatible.ts`)**: Routes requests to any Anthropic-compatible endpoint using the `AnthropicMessages` protocol. It requires a `baseURL` and handles authentication via `x-api-key` or bearer tokens [packages/ai/src/providers/anthropic-compatible.ts:13-48]().

Sources: [packages/ai/src/providers/anthropic.ts:1-66](), [packages/ai/src/providers/anthropic-compatible.ts:1-78]()

### Bedrock Mantle

Amazon Bedrock Mantle (`amazon-bedrock-mantle.ts`) routes requests to native Bedrock Converse APIs or model-specific chat/responses endpoints depending on model capabilities and architecture [packages/core/src/aisdk-native.ts:129-132](). 

*   **Endpoint Routing**: Models containing `gpt-oss` route to chat/responses compatibilities, while standard models map to responses or converse routes [packages/ai/src/providers/amazon-bedrock-mantle.ts:51-84]().
*   **Authentication**: Supports static credentials, shared config profiles, and AWS default credential chains via `BedrockAuth.resolveAuth` [packages/ai/src/providers/amazon-bedrock-mantle.ts:96-102](). It distinguishes between bearer tokens (`AWS_BEARER_TOKEN_BEDROCK`) and SigV4 signing [packages/ai/src/providers/amazon-bedrock-mantle.ts:118-124]().

Sources: [packages/ai/src/providers/amazon-bedrock-mantle.ts:1-152](), [packages/ai/test/provider/bedrock-mantle.test.ts:21-51]()

### Azure OpenAI & Foundry

The Azure provider (`azure.ts`) targets Azure OpenAI deployments and Claude models hosted on Azure AI Foundry [packages/ai/src/providers/azure.ts:25-87]().

*   **URL Construction**: Supports customer resource names (`resourceName`) or direct `baseURL` configurations [packages/ai/src/providers/azure.ts:27-36](). It handles deployment-based URLs and appends `api-version` parameters [packages/ai/src/providers/azure.ts:121-130]().
*   **Multi-Protocol Support**: Routes through `OpenAIResponses.route`, `OpenAIChat.route`, and `AnthropicMessages.route` (for Foundry Claude endpoints using `x-api-key`) [packages/ai/src/providers/azure.ts:51-87]().

Sources: [packages/ai/src/providers/azure.ts:1-192]()

### Cloudflare AI Gateway & Workers AI

*   **Cloudflare AI Gateway (`cloudflare-ai-gateway.ts`)**: Retains upstream model prefixes (e.g., `openai/gpt-5.4`, `anthropic/claude-sonnet`) while proxying through Cloudflare AI Gateway endpoints [packages/core/src/aisdk-native.ts:96-101](). It supports both OpenAI and Anthropic protocols, dynamically adjusting the `baseURL` and authentication based on the model ID prefix [packages/ai/src/providers/cloudflare-ai-gateway.ts:113-143](). It translates gateway options (`cacheTtl`, `cacheKey`, `metadata`) into `cf-aig-*` headers [packages/ai/src/providers/cloudflare-ai-gateway.ts:84-91]().
*   **Cloudflare Workers AI (`cloudflare-workers-ai.ts`)**: Provides direct access to Cloudflare Workers AI models. It derives the base URL from an `accountId` or `baseURL` and supports OpenAI Chat protocol, image generation, and experimental extraction and decision models via the `/ai/run` endpoint [packages/ai/src/providers/cloudflare-workers-ai.ts:1-105]().

Sources: [packages/ai/src/providers/cloudflare-ai-gateway.ts:1-150]()

### OpenAI & OpenAI-Compatible

The OpenAI provider (`openai.ts`) wraps lower-level Responses and Chat model factories with API-key sugar, environment fallback (`OPENAI_API_KEY`), organization/project headers, and default option normalization [packages/ai/src/providers/openai.ts:33-152](). It exposes image generation, speech, transcription, embedding, and decision model routes [packages/ai/src/providers/openai.ts:119-150]().

Sources: [packages/ai/src/providers/openai.ts:1-170]()

---

## 3. Bridging Natural Language Space to Code Entity Space

The following diagrams illustrate how natural language specifications and user intents are resolved into strongly typed provider route configurations and executed within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["'Use Claude on Bedrock with high thinking'"]
        NL2["'Run Gemini on Google Vertex with flexible tier'"]
    end

    subgraph "CodeEntitySpace"
        NL1 --> MR1["ModelResolver.fromCatalogModel"]
        NL2 --> MR1
        MR1 --> AN["AISDKNative.rewrite"]
        AN -->|Bedrock Model| BM["AmazonBedrockMantle.configure"]
        AN -->|Vertex Model| GV["GoogleVertex.configure"]
        BM --> CR1["Route.make & compileRequest"]
        GV --> CR2["Route.make & compileRequest"]
    end

    classDef default font-family:monospace;
```
*Diagram 2: Bridging Natural Language Requests to Provider Configuration Routes*

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL3["'Query Azure OpenAI with deployment URL'"]
        NL4["'Route via Cloudflare AI Gateway with cache TTL'"]
    end

    subgraph "CodeEntitySpace"
        NL3 --> AZ["Azure.configure"]
        NL4 --> CF["CloudflareAIGateway.configure"]
        AZ --> R1["OpenAIResponses.route.with"]
        CF --> R2["OpenAIChat.route.with"]
        R1 --> TR["LLMClient.generate"]
        R2 --> TR
    end

    classDef default font-family:monospace;
```
*Diagram 3: Bridging Cloud Gateway and Azure Requests to Route Execution*

Sources: [packages/core/src/aisdk-native.ts:24-148](), [packages/ai/src/providers/amazon-bedrock-mantle.ts:117-152](), [packages/ai/src/providers/google-vertex.ts:163-175](), [packages/ai/src/providers/azure.ts:132-192](), [packages/ai/src/providers/cloudflare-ai-gateway.ts:93-150]()

---

## 4. Variant Spells and Model Overlays

To support runtime capability adjustments (such as reasoning effort levels, token budgets, or thinking toggles), `packages/core/src/variant.ts` defines protocol-specific spells [packages/core/src/variant.ts:14-25]().

The `Variant.resolve` function inspects a model's package and applies appropriate request-local overlays without altering committed model snapshots [packages/core/src/model-resolver.ts:136-161](), [packages/core/src/variant.ts:16-25]():
*   **Effort Spells**: Maps levels (`low`, `medium`, `high`, `xhigh`, `max`) to provider settings such as `reasoningEffort` or `thinking` budgets [packages/core/src/variant.ts:77-105]().
*   **Toggle Spells**: Configures chat template flags (e.g., `enable_thinking`, `chat_template_kwargs`) for local models and Vertex MaaS deployments [packages/core/src/variant.ts:84-91]().

Sources: [packages/core/src/model-resolver.ts:136-161](), [packages/core/src/variant.ts:14-160]()

---

