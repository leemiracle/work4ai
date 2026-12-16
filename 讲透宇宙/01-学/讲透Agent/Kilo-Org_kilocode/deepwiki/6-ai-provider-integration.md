<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 6 AI Provider Integration · fetched 2026-11-13 -->

# AI Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kilo-gateway/src/api/constants.ts](packages/kilo-gateway/src/api/constants.ts)
- [packages/kilo-gateway/src/api/models.ts](packages/kilo-gateway/src/api/models.ts)
- [packages/kilo-gateway/src/api/profile.ts](packages/kilo-gateway/src/api/profile.ts)
- [packages/kilo-gateway/src/headers.ts](packages/kilo-gateway/src/headers.ts)
- [packages/kilo-gateway/src/index.ts](packages/kilo-gateway/src/index.ts)
- [packages/kilo-gateway/src/loader.ts](packages/kilo-gateway/src/loader.ts)
- [packages/kilo-gateway/src/provider-debug.ts](packages/kilo-gateway/src/provider-debug.ts)
- [packages/kilo-gateway/src/provider.ts](packages/kilo-gateway/src/provider.ts)
- [packages/kilo-gateway/src/responses.ts](packages/kilo-gateway/src/responses.ts)
- [packages/kilo-gateway/src/server/handlers.ts](packages/kilo-gateway/src/server/handlers.ts)
- [packages/kilo-gateway/src/server/routes.ts](packages/kilo-gateway/src/server/routes.ts)
- [packages/kilo-gateway/src/types.ts](packages/kilo-gateway/src/types.ts)
- [packages/kilo-gateway/test/api/models.test.ts](packages/kilo-gateway/test/api/models.test.ts)
- [packages/kilo-gateway/test/provider.test.ts](packages/kilo-gateway/test/provider.test.ts)
- [packages/kilo-gateway/test/responses.test.ts](packages/kilo-gateway/test/responses.test.ts)
- [packages/kilo-vscode/src/kilo-provider/catalog-retry.ts](packages/kilo-vscode/src/kilo-provider/catalog-retry.ts)
- [packages/kilo-vscode/tests/unit/catalog-retry.test.ts](packages/kilo-vscode/tests/unit/catalog-retry.test.ts)
- [packages/kilo-vscode/tests/unit/kilo-provider-catalog.test.ts](packages/kilo-vscode/tests/unit/kilo-provider-catalog.test.ts)
- [packages/opencode/src/config/config.ts](packages/opencode/src/config/config.ts)
- [packages/opencode/src/kilocode/effect/cause.ts](packages/opencode/src/kilocode/effect/cause.ts)
- [packages/opencode/src/kilocode/provider/catalog-recovery.ts](packages/opencode/src/kilocode/provider/catalog-recovery.ts)
- [packages/opencode/src/kilocode/provider/provider.ts](packages/opencode/src/kilocode/provider/provider.ts)
- [packages/opencode/src/kilocode/server/httpapi/groups/kilo-gateway.ts](packages/opencode/src/kilocode/server/httpapi/groups/kilo-gateway.ts)
- [packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/groups/kilocode.ts)
- [packages/opencode/src/kilocode/server/httpapi/handlers/kilo-gateway.ts](packages/opencode/src/kilocode/server/httpapi/handlers/kilo-gateway.ts)
- [packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts](packages/opencode/src/kilocode/server/httpapi/handlers/kilocode.ts)
- [packages/opencode/src/provider/model-cache.ts](packages/opencode/src/provider/model-cache.ts)
- [packages/opencode/src/provider/models.ts](packages/opencode/src/provider/models.ts)
- [packages/opencode/src/provider/provider.ts](packages/opencode/src/provider/provider.ts)
- [packages/opencode/src/provider/transform.ts](packages/opencode/src/provider/transform.ts)
- [packages/opencode/src/server/routes/instance/httpapi/handlers/config.ts](packages/opencode/src/server/routes/instance/httpapi/handlers/config.ts)
- [packages/opencode/src/server/routes/instance/httpapi/handlers/provider.ts](packages/opencode/src/server/routes/instance/httpapi/handlers/provider.ts)
- [packages/opencode/src/server/server.ts](packages/opencode/src/server/server.ts)
- [packages/opencode/src/session/llm.ts](packages/opencode/src/session/llm.ts)
- [packages/opencode/test/config/config.test.ts](packages/opencode/test/config/config.test.ts)
- [packages/opencode/test/kilocode/catalog-recovery.test.ts](packages/opencode/test/kilocode/catalog-recovery.test.ts)
- [packages/opencode/test/kilocode/custom-provider-variants.test.ts](packages/opencode/test/kilocode/custom-provider-variants.test.ts)
- [packages/opencode/test/kilocode/effect-cause.test.ts](packages/opencode/test/kilocode/effect-cause.test.ts)
- [packages/opencode/test/kilocode/kilo-gateway-headers.test.ts](packages/opencode/test/kilocode/kilo-gateway-headers.test.ts)
- [packages/opencode/test/kilocode/kilo-loader-auth.test.ts](packages/opencode/test/kilocode/kilo-loader-auth.test.ts)
- [packages/opencode/test/kilocode/kilo-models-401-fallback.test.ts](packages/opencode/test/kilocode/kilo-models-401-fallback.test.ts)
- [packages/opencode/test/kilocode/model-cache-effect.test.ts](packages/opencode/test/kilocode/model-cache-effect.test.ts)
- [packages/opencode/test/kilocode/model-cache-org.test.ts](packages/opencode/test/kilocode/model-cache-org.test.ts)
- [packages/opencode/test/kilocode/provider-list-failed-state.test.ts](packages/opencode/test/kilocode/provider-list-failed-state.test.ts)
- [packages/opencode/test/kilocode/provider-reasoning-options.test.ts](packages/opencode/test/kilocode/provider-reasoning-options.test.ts)
- [packages/opencode/test/kilocode/provider/gpt-5.6-summary.test.ts](packages/opencode/test/kilocode/provider/gpt-5.6-summary.test.ts)
- [packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts](packages/opencode/test/kilocode/server/httpapi-exercise-scenarios.ts)
- [packages/opencode/test/kilocode/server/httpapi-public.test.ts](packages/opencode/test/kilocode/server/httpapi-public.test.ts)
- [packages/opencode/test/kilocode/server/kilo-gateway-statuses.test.ts](packages/opencode/test/kilocode/server/kilo-gateway-statuses.test.ts)
- [packages/opencode/test/kilocode/server/prompt-training-model-filter.test.ts](packages/opencode/test/kilocode/server/prompt-training-model-filter.test.ts)
- [packages/opencode/test/kilocode/server/provider-auth-failure.test.ts](packages/opencode/test/kilocode/server/provider-auth-failure.test.ts)
- [packages/opencode/test/kilocode/session-list.test.ts](packages/opencode/test/kilocode/session-list.test.ts)
- [packages/opencode/test/provider/amazon-bedrock.test.ts](packages/opencode/test/provider/amazon-bedrock.test.ts)
- [packages/opencode/test/provider/gitlab-duo.test.ts](packages/opencode/test/provider/gitlab-duo.test.ts)
- [packages/opencode/test/provider/provider.test.ts](packages/opencode/test/provider/provider.test.ts)
- [packages/opencode/test/provider/transform.test.ts](packages/opencode/test/provider/transform.test.ts)
- [packages/opencode/test/session/llm.test.ts](packages/opencode/test/session/llm.test.ts)
- [packages/sdk/js/src/gen/sdk.gen.ts](packages/sdk/js/src/gen/sdk.gen.ts)
- [packages/sdk/js/src/gen/types.gen.ts](packages/sdk/js/src/gen/types.gen.ts)
- [packages/sdk/js/src/v2/gen/sdk.gen.ts](packages/sdk/js/src/v2/gen/sdk.gen.ts)
- [packages/sdk/js/src/v2/gen/types.gen.ts](packages/sdk/js/src/v2/gen/types.gen.ts)
- [packages/sdk/openapi.json](packages/sdk/openapi.json)
- [perf/test-suite.md](perf/test-suite.md)

</details>



## Purpose and scope

This page gives a high-level view of how the backend discovers providers and models, resolves provider credentials, and prepares and streams model requests. It links to the detailed child pages: [Supported Providers and Models](#6.1), [Authentication](#6.2), [Provider Plugins](#6.3), and [Request Transformation and Streaming](#6.4). [packages/opencode/src/provider/provider.ts:13-29](), [packages/opencode/src/provider/models.ts:20-24](), [packages/opencode/src/session/llm.ts:53-78]()

Sources: [packages/opencode/src/provider/provider.ts:13-29](), [packages/opencode/src/provider/models.ts:20-24](), [packages/opencode/src/session/llm.ts:53-78]()

---

## Overview

Provider integration connects session generation to model implementations. The `Provider` service resolves a model and provider, combines that with `Auth` and `Config`, and prepares a request for the LLM streaming layer. The model catalog is exposed through `ModelsDev`, which combines upstream catalog data with Kilo-specific provider handling. [packages/opencode/src/provider/provider.ts:3-15](), [packages/opencode/src/provider/models.ts:39-53](), [packages/opencode/src/session/llm.ts:147-164]()

The integration has four related concerns: catalog and model selection, authentication, provider-specific setup, and request transformation. Their responsibilities and boundaries are covered in the child pages linked above. [packages/opencode/src/provider/models.ts:39-53](), [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/provider/transform.ts:44-103]()

Sources: [packages/opencode/src/provider/provider.ts:3-15](), [packages/opencode/src/provider/models.ts:39-53](), [packages/opencode/src/provider/transform.ts:44-103](), [packages/opencode/src/session/llm.ts:147-164]()

---

## Provider integration at a glance

| Concern | Code entity | Role |
|---|---|---|
| Catalog and model metadata | `ModelsDev.Service` | Combines core catalog data with Kilo-specific provider and model handling. |
| Provider setup | `Provider.Service` | Resolves provider implementations and model languages; includes bundled SDK factories and Kilo custom loaders. |
| Credentials | `Auth.Service` | Supplies provider authentication information to request preparation. |
| Request execution | `LLM.run` | Gets model, provider, config, and auth data, prepares the request, and streams model output. |
| Request compatibility | `ProviderTransform` | Provides provider-aware option and message transformation. |

[packages/opencode/src/provider/models.ts:20-24](), [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/session/llm.ts:136-164](), [packages/opencode/src/provider/transform.ts:44-103]()

Sources: [packages/opencode/src/provider/models.ts:20-24](), [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/session/llm.ts:136-164](), [packages/opencode/src/provider/transform.ts:44-103]()

---

## Request lifecycle: natural language to code entities

This diagram associates the user-facing task of generating a response with the code entities that select and invoke a provider. `LLM.run` obtains provider and authentication data and prepares the request; provider resolution and transformation are handled by the corresponding services. [packages/opencode/src/session/llm.ts:136-164](), [packages/opencode/src/provider/provider.ts:10-15](), [packages/opencode/src/provider/transform.ts:104-110]()

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Prompt["User prompt and agent context"]
        Response["Streamed model response"]
    end
    subgraph "CodeEntitySpace"
        Run["LLM.run"]
        Prep["LLMRequestPrep.prepare"]
        GetLanguage["Provider.getLanguage"]
        GetProvider["Provider.getProvider"]
        AuthGet["Auth.get"]
        Transform["ProviderTransform"]
    end
    subgraph "ProviderSpace"
        SDK["BUNDLED_PROVIDERS"]
        API["Provider model API"]
    end
    Prompt --> Run
    Run --> GetProvider
    Run --> AuthGet
    Run --> GetLanguage
    Run --> Prep
    Prep --> Transform
    GetLanguage --> SDK
    Transform --> API
    API --> Response
```

Sources: [packages/opencode/src/session/llm.ts:136-164](), [packages/opencode/src/provider/provider.ts:10-15](), [packages/opencode/src/provider/provider.ts:129-155](), [packages/opencode/src/provider/transform.ts:104-110]()

---

## Model catalog and provider setup

`ModelsDev.Service` starts from the core models catalog, applies provider overlays, and handles the Kilo provider using configuration, authentication, and `ModelCache`. The provider implementation also includes bundled AI SDK factories, while Kilo-specific loaders and provider settings are grouped in the Kilo provider module. For model sources, discovery, and caching details, see [Supported Providers and Models](#6.1). [packages/opencode/src/provider/models.ts:39-53](), [packages/opencode/src/provider/models.ts:81-106](), [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/provider/provider.ts:129-155]()

Sources: [packages/opencode/src/provider/models.ts:39-53](), [packages/opencode/src/provider/models.ts:81-106](), [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/provider/provider.ts:129-155]()

---

## Authentication and request execution

During `LLM.run`, the backend retrieves the selected model’s language implementation, provider configuration, and authentication information before calling `LLMRequestPrep.prepare`. The API also exposes credential set and remove operations through `/auth/{providerID}`. For credential storage, supported authentication types, and OAuth flows, see [Authentication](#6.2). [packages/opencode/src/session/llm.ts:147-164](), [packages/sdk/openapi.json:9-21](), [packages/sdk/openapi.json:53-70](), [packages/sdk/openapi.json:71-83]()

Sources: [packages/opencode/src/session/llm.ts:147-164](), [packages/sdk/openapi.json:9-21](), [packages/sdk/openapi.json:53-70](), [packages/sdk/openapi.json:71-83]()

---

## Provider-specific integration and transformation

The provider layer supports bundled SDK factories for multiple provider packages and has Kilo-specific extension points. `ProviderTransform` maps SDK package names to option namespaces and normalizes messages for provider compatibility. The session LLM layer uses the transform during request preparation and streaming. For built-in provider plugins, see [Provider Plugins](#6.3); for transformation behavior and protocol-specific details, see [Request Transformation and Streaming](#6.4). [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/provider/provider.ts:135-155](), [packages/opencode/src/provider/transform.ts:44-103](), [packages/opencode/src/session/llm.ts:15-16]()

Sources: [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/provider/provider.ts:135-155](), [packages/opencode/src/provider/transform.ts:44-103](), [packages/opencode/src/session/llm.ts:15-16]()

---

## Provider flow: natural-language needs to code entities

The following map links common provider-integration concepts to searchable symbols and paths in the repository. [packages/opencode/src/provider/models.ts:20-24](), [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/provider/transform.ts:44-103](), [packages/opencode/src/session/llm.ts:136-164]()

```mermaid
flowchart LR
    Catalog["Find models"] --> ModelsDev["ModelsDev.Service"]
    Credentials["Authenticate provider"] --> AuthService["Auth.Service"]
    Setup["Instantiate provider"] --> ProviderService["Provider.Service"]
    Bundled["Use bundled SDK"] --> BundledProviders["BUNDLED_PROVIDERS"]
    Adapt["Adapt request"] --> ProviderTransform["ProviderTransform"]
    Generate["Stream completion"] --> LLMRun["LLM.run"]
    ModelsDev --> ProviderService
    AuthService --> LLMRun
    ProviderService --> LLMRun
    BundledProviders --> ProviderService
    ProviderTransform --> LLMRun
```

Sources: [packages/opencode/src/provider/models.ts:20-24](), [packages/opencode/src/provider/provider.ts:34-54](), [packages/opencode/src/provider/provider.ts:135-155](), [packages/opencode/src/provider/transform.ts:44-103](), [packages/opencode/src/session/llm.ts:136-164]()

---

