<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 3 LLM Provider Abstraction (pi-ai) · fetched 2026-11-19 -->

# LLM Provider Abstraction (pi-ai)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/README.md](packages/ai/README.md)
- [packages/ai/catalog/README.md](packages/ai/catalog/README.md)
- [packages/ai/src/auth/resolve.ts](packages/ai/src/auth/resolve.ts)
- [packages/ai/src/index.ts](packages/ai/src/index.ts)
- [packages/ai/src/models-store.ts](packages/ai/src/models-store.ts)
- [packages/ai/src/models.ts](packages/ai/src/models.ts)
- [packages/ai/src/providers/anthropic.ts](packages/ai/src/providers/anthropic.ts)
- [packages/ai/src/providers/google-vertex.ts](packages/ai/src/providers/google-vertex.ts)
- [packages/ai/src/providers/google.ts](packages/ai/src/providers/google.ts)
- [packages/ai/src/providers/radius.models.ts](packages/ai/src/providers/radius.models.ts)
- [packages/ai/src/providers/radius.ts](packages/ai/src/providers/radius.ts)
- [packages/ai/src/types.ts](packages/ai/src/types.ts)
- [packages/ai/test/fetch-option.test.ts](packages/ai/test/fetch-option.test.ts)
- [packages/ai/test/google-stop-reason-continuation.test.ts](packages/ai/test/google-stop-reason-continuation.test.ts)
- [packages/ai/test/google-vertex-api-key-resolution.test.ts](packages/ai/test/google-vertex-api-key-resolution.test.ts)
- [packages/ai/test/models-runtime.test.ts](packages/ai/test/models-runtime.test.ts)
- [packages/ai/test/providers.test.ts](packages/ai/test/providers.test.ts)
- [packages/ai/test/radius-provider.test.ts](packages/ai/test/radius-provider.test.ts)
- [packages/coding-agent/docs/custom-provider.md](packages/coding-agent/docs/custom-provider.md)
- [packages/coding-agent/docs/models.md](packages/coding-agent/docs/models.md)
- [packages/coding-agent/src/core/model-config.ts](packages/coding-agent/src/core/model-config.ts)
- [packages/coding-agent/src/core/model-registry.ts](packages/coding-agent/src/core/model-registry.ts)
- [packages/coding-agent/src/core/model-runtime.ts](packages/coding-agent/src/core/model-runtime.ts)
- [packages/coding-agent/src/core/provider-composer.ts](packages/coding-agent/src/core/provider-composer.ts)
- [packages/coding-agent/src/core/remote-catalog-provider.ts](packages/coding-agent/src/core/remote-catalog-provider.ts)
- [packages/coding-agent/test/model-registry.test.ts](packages/coding-agent/test/model-registry.test.ts)
- [packages/coding-agent/test/model-runtime-auth-options.test.ts](packages/coding-agent/test/model-runtime-auth-options.test.ts)
- [packages/coding-agent/test/model-runtime-modify-models-compat.test.ts](packages/coding-agent/test/model-runtime-modify-models-compat.test.ts)
- [packages/coding-agent/test/radius.test.ts](packages/coding-agent/test/radius.test.ts)
- [packages/coding-agent/test/remote-catalog-provider.test.ts](packages/coding-agent/test/remote-catalog-provider.test.ts)

</details>



## Purpose and Scope

`@earendil-works/pi-ai` provides a unified LLM API with provider collections, automatic authentication resolution, token and cost tracking, context persistence, and cross-provider conversation hand-offs [packages/ai/README.md:1-5](). The package exposes core provider types, factory functions, and API implementations [packages/ai/src/index.ts:1-48](). This parent page summarizes the architecture of the provider abstraction layer; detailed behavior is covered by the child pages.

Sources: [packages/ai/README.md:1-5](), [packages/ai/src/index.ts:1-48]().

## Unified Streaming API

Applications interact with LLMs by building a `Models` collection, retrieving a `Model` configuration, and invoking streaming methods like `models.stream(model, context)` or complete methods like `models.complete(model, context)` [packages/ai/README.md:108-143](), [packages/coding-agent/src/core/model-registry.ts:129-148](). The stream yields an `AssistantMessageEventStream` emitting fine-grained events covering text deltas, thinking progress, and streaming tool calls with partial JSON arguments [packages/ai/README.md:143-173](), [packages/ai/src/types.ts:31]().

Sources: [packages/ai/README.md:108-173](), [packages/ai/src/types.ts:31](), [packages/coding-agent/src/core/model-registry.ts:129-148]().

### Diagram: From a prompt to the streaming API

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Prompt["User prompt"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Context["Context"]
        Models["Models collection"]
        Stream["Models.stream(model, context)"]
        Events["AssistantMessageEventStream"]
    end
    Prompt --> Context
    Context --> Stream
    Models --> Stream
    Stream --> Events
```

Sources: [packages/ai/README.md:110-143](), [packages/ai/src/types.ts:31]().

For details, see [Streaming API and Provider Implementations](#3.1).

Sources: [packages/ai/README.md:110-173](), [packages/ai/src/types.ts:31]().

## Model Registry and Credential Resolution

Providers represent concrete runtime units owning metadata, authentication methods, model catalogs, and API handlers via `createProvider()` [packages/ai/src/models.ts:144-172](). In higher-level packages such as `@earendil-works/pi-coding-agent`, `ModelRegistry` wraps runtime components to resolve credentials, support `models.json` overrides, and manage API keys dynamically [packages/coding-agent/src/core/model-registry.ts:48-118](). Credential discovery inspects environment variables, local auth stores, and OAuth login flows [packages/ai/src/providers/anthropic.ts:19-72]().

| Concern | Role in the Abstraction | Code Entities |
|---|---|---|
| Provider definition | Defines base URL, auth, models, and API binding | `Provider`, `createProvider()` [packages/ai/src/models.ts:144-172]() |
| Model management | Synchronous lookup, request-time auth resolution, and streaming | `ModelRegistry`, `ModelRuntime` [packages/coding-agent/src/core/model-registry.ts:48-148]() |
| Credential resolution | Resolves API keys, tokens, or environment overrides | `ApiKeyAuth`, `resolveProviderAuth()` [packages/ai/src/providers/anthropic.ts:19-72](), [packages/ai/src/models.ts:8-9]() |

Sources: [packages/ai/src/models.ts:8-172](), [packages/ai/src/providers/anthropic.ts:19-72](), [packages/coding-agent/src/core/model-registry.ts:48-148]().

### Diagram: Provider configuration and credential resolution

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserChoice["Select provider and model"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Provider["anthropicProvider()"]
        Create["createProvider()"]
        Auth["ApiKeyAuth"]
        Registry["ModelRegistry.getApiKeyAndHeaders()"]
    end
    UserChoice --> Provider
    Provider --> Create
    Create --> Auth
    Registry --> Auth
```

Sources: [packages/ai/src/providers/anthropic.ts:19-90](), [packages/coding-agent/src/core/model-registry.ts:89-118]().

For details, see [Model Registry and Credential Resolution](#3.2).

Sources: [packages/ai/src/providers/anthropic.ts:19-90](), [packages/coding-agent/src/core/model-registry.ts:89-118]().

## Prompt Caching, Thinking, and Cross-Provider Handoff

The library supports advanced LLM features including prompt caching lifetimes (`CacheRetention`), thinking/reasoning token budgets, and cross-provider context migration [packages/ai/README.md:1-5](), [packages/ai/src/types.ts:21-29](). Sessions can be serialized and transferred between models or providers while preserving conversation transcripts and context state.

Sources: [packages/ai/README.md:1-5](), [packages/ai/src/types.ts:21-29]().

### Diagram: Context migration and cache retention

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        History["Conversation Transcript"]
        Migration["Cross-provider handoff"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Context["Context"]
        Cache["CacheRetention"]
        Stream["Models.stream(model, context)"]
    end
    History --> Context
    Context --> Stream
    Cache --> Stream
    Stream --> Migration
```

Sources: [packages/ai/README.md:1-5](), [packages/ai/src/types.ts:21-29]().

For details, see [Prompt Caching, Thinking, and Cross-Provider Handoff](#3.3).

Sources: [packages/ai/README.md:1-5](), [packages/ai/src/types.ts:21-29]().

## Child pages

- [Streaming API and Provider Implementations](#3.1) — stream(), complete(), AssistantMessageEventStream, event types, per-provider API adapters, lazy loading, retry and overflow handling.
- [Model Registry and Credential Resolution](#3.2) — MODELS registry and catalog, generate-models, model-resolver, ModelRegistry/ModelRuntime, credential discovery via env keys and auth.json, OAuth flows.
- [Prompt Caching, Thinking, and Cross-Provider Handoff](#3.3) — Prompt caching, cache retention, thinking/reasoning levels, constrained sampling, and cross-provider context migration.

Sources: [packages/ai/README.md:1-5](), [packages/ai/src/types.ts:21-31](), [packages/coding-agent/src/core/model-registry.ts:48-148]().

---

