<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 3 Core Concepts · fetched 2026-11-22 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open-sse/config/providerModels.js](open-sse/config/providerModels.js)
- [open-sse/config/providers.js](open-sse/config/providers.js)
- [open-sse/executors/index.js](open-sse/executors/index.js)
- [open-sse/services/model.js](open-sse/services/model.js)
- [src/app/api/providers/validate/route.js](src/app/api/providers/validate/route.js)
- [src/shared/constants/config.js](src/shared/constants/config.js)
- [src/shared/constants/providers.js](src/shared/constants/providers.js)

</details>



This page introduces the main concepts behind how 9Router represents providers and models, resolves incoming model names, and selects an upstream executor. It is a high-level overview; follow the child pages for implementation details.

**Scope:** This page covers routing and fallback, provider types, model aliases and combos, format translation, account fallback, and model capabilities. For details, see the linked child pages.

Sources: [open-sse/services/model.js:24-55](), [open-sse/executors/index.js:39-102]()

---

## 3.1 Smart Router & 3-Tier Fallback

A request’s model string can identify a provider directly, use a provider alias, or name a model alias. `parseModel` distinguishes provider/model strings from model aliases; `getModelInfoCore` resolves aliases and can infer a provider from a model-name prefix when needed. The executor registry then maps provider IDs to specialized executors, with `DefaultExecutor` as the fallback when no specialized executor is registered. [open-sse/services/model.js:27-55](), [open-sse/services/model.js:94-123](), [open-sse/executors/index.js:92-102]()

The 3-tier fallback strategy is a separate routing concern. For details on its tiers and routing behavior, see [Smart Router & 3-Tier Fallback](#3.1).

Sources: [open-sse/services/model.js:27-55](), [open-sse/services/model.js:94-123](), [open-sse/executors/index.js:92-102]()

---

## 3.2 Provider Types & Authentication

The provider registry supplies provider definitions used by the application. `src/shared/constants/providers.js` builds provider objects from registry entries and groups them by category, including OAuth, API Key, Web-cookie, Free, and Free-tier providers. It also exposes authentication method identifiers for OAuth, API keys, and cookies. [src/shared/constants/providers.js:12-40](), [src/shared/constants/providers.js:43-71](), [src/shared/constants/providers.js:103-111]()

Providers can also describe service kinds and provider-specific configuration, so the same registry supports more than language-model requests. For details on authentication modes and credential handling, see [Provider Types & Authentication](#3.2).

Sources: [src/shared/constants/providers.js:5-10](), [src/shared/constants/providers.js:12-40](), [src/shared/constants/providers.js:67-85](), [src/shared/constants/providers.js:103-111]()

---

## 3.3 Model Aliases & Combos

9Router resolves provider aliases and model aliases as distinct concepts. `resolveProviderAlias` maps provider names to provider IDs, while `parseModel` parses `provider/model` strings or identifies a bare model name as a model alias. `resolveModelAliasFromMap` accepts aliases that point to a `provider/model` string or an object containing provider and model fields. [open-sse/services/model.js:13-18](), [open-sse/services/model.js:27-55](), [open-sse/services/model.js:61-87]()

The provider model catalog is exposed through `PROVIDER_MODELS`; helpers such as `getProviderModels` and `getModelUpstreamId` look up model entries and resolve upstream model IDs. Combos are covered in detail on the child page. [open-sse/config/providerModels.js:1-7](), [open-sse/config/providerModels.js:14-21](), [open-sse/config/providerModels.js:95-133]()

**Diagram: Model names mapped to resolver and catalog entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["\"bare model alias\""]
        NL2["\"provider alias / model ID\""]
    end

    subgraph "Code Entity Space"
        CE1["\"parseModel\""]
        CE2["\"resolveModelAliasFromMap\""]
        CE3["\"resolveProviderAlias\""]
        CE4["\"PROVIDER_MODELS\""]
        CE5["\"getModelUpstreamId\""]
    end

    NL1 --> CE1
    CE1 --> CE2
    NL2 --> CE1
    CE1 --> CE3
    CE3 --> CE4
    CE2 --> CE5
    CE4 --> CE5
```

Sources: [open-sse/services/model.js:13-18](), [open-sse/services/model.js:27-55](), [open-sse/services/model.js:61-87](), [open-sse/config/providerModels.js:1-7](), [open-sse/config/providerModels.js:95-133]()

For details on model aliasing and combo/fusion models, see [Model Aliases & Combos](#3.3).

Sources: [open-sse/services/model.js:61-87](), [open-sse/config/providerModels.js:14-21]()

---

## 3.4 Format Translation

Model entries can declare target formats and supported formats. `getModelTargetFormat` and `getModelSupportedFormats` use the provider model catalog to retrieve these format details, with additional family-based handling for OpenCode model IDs. This catalog metadata connects model selection to the format a provider expects. [open-sse/config/providerModels.js:57-80]()

For details on translating requests and responses between API formats, see [Format Translation](#3.4).

Sources: [open-sse/config/providerModels.js:57-80]()

---

## 3.5 Account Fallback & Rate Limiting

Provider account rotation, rate-limit handling, and model locks are related operational concerns, but are not detailed in the supplied files. The provider configuration includes quota-family metadata for models, which can help group models by quota behavior. [open-sse/config/providerModels.js:135-138]()

For details on error handling, account rotation, and model locks, see [Account Fallback & Rate Limiting](#3.5).

Sources: [open-sse/config/providerModels.js:135-138]()

---

## 3.6 Model Capabilities & Thinking Levels

Provider definitions can include `thinkingConfig`, while `THINKING_CONFIG` defines shared extended-thinking and reasoning-effort modes. Model resolution can also recognize a thinking-level suffix or infer a tier from request-body fields, then look up a tiered model variant before falling back to the base model. [src/shared/constants/providers.js:27-30](), [src/shared/constants/providers.js:50-65](), [open-sse/config/providerModels.js:95-127]()

The provider model catalog also exposes model type and metadata, including declared format information. For details on capabilities, parameter gating, vision patterns, and context windows, see [Model Capabilities & Thinking Levels](#3.6). [open-sse/config/providerModels.js:70-92]()

**Diagram: Thinking-level input mapped to model-resolution entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["\"thinking level suffix\""]
        NL2["\"reasoning effort or budget\""]
    end

    subgraph "Code Entity Space"
        CE1["\"getModelUpstreamId\""]
        CE2["\"tieredId\""]
        CE3["\"findModel\""]
        CE4["\"PROVIDER_MODELS\""]
        CE5["\"THINKING_CONFIG\""]
    end

    NL1 --> CE1
    NL2 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE5 --> CE1
```

Sources: [open-sse/config/providerModels.js:30-41](), [open-sse/config/providerModels.js:95-127](), [src/shared/constants/providers.js:50-65]()

For details on model capabilities and thinking levels, see [Model Capabilities & Thinking Levels](#3.6).

Sources: [open-sse/config/providerModels.js:83-92](), [open-sse/config/providerModels.js:95-127](), [src/shared/constants/providers.js:50-65]()

---

