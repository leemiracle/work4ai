<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 3 Providers & Executors · fetched 2026-11-19 -->

# Providers & Executors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/PROVIDER_REFERENCE.md](docs/reference/PROVIDER_REFERENCE.md)
- [open-sse/config/providerRegistry.ts](open-sse/config/providerRegistry.ts)
- [open-sse/config/providers/index.ts](open-sse/config/providers/index.ts)
- [open-sse/executors/index.ts](open-sse/executors/index.ts)
- [open-sse/mcp-server/__tests__/pricingSync.test.ts](open-sse/mcp-server/__tests__/pricingSync.test.ts)
- [open-sse/mcp-server/schemas/a2a.ts](open-sse/mcp-server/schemas/a2a.ts)
- [open-sse/utils/geminiCookies.ts](open-sse/utils/geminiCookies.ts)
- [src/app/(dashboard)/dashboard/providers/[id]/page.tsx](src/app/(dashboard)/dashboard/providers/[id]/page.tsx)
- [src/app/api/pricing/sync/route.ts](src/app/api/pricing/sync/route.ts)
- [src/app/api/providers/[id]/models/discovery/providerSets.ts](src/app/api/providers/[id]/models/discovery/providerSets.ts)
- [src/app/api/providers/[id]/models/route.ts](src/app/api/providers/[id]/models/route.ts)
- [src/app/api/settings/task-routing/route.ts](src/app/api/settings/task-routing/route.ts)
- [src/lib/providers/validation.ts](src/lib/providers/validation.ts)
- [src/lib/providers/validation/webProvidersB.ts](src/lib/providers/validation/webProvidersB.ts)
- [src/shared/constants/config.ts](src/shared/constants/config.ts)
- [src/shared/constants/providers.ts](src/shared/constants/providers.ts)
- [src/shared/constants/providers/apikey/frontier-labs.ts](src/shared/constants/providers/apikey/frontier-labs.ts)
- [src/shared/constants/providers/apikey/gateways.ts](src/shared/constants/providers/apikey/gateways.ts)
- [src/shared/constants/providers/apikey/regional.ts](src/shared/constants/providers/apikey/regional.ts)
- [src/shared/constants/providers/web-cookie.ts](src/shared/constants/providers/web-cookie.ts)
- [src/shared/providers/webSessionCredentials.ts](src/shared/providers/webSessionCredentials.ts)
- [src/shared/validation/schemas.ts](src/shared/validation/schemas.ts)
- [tests/snapshots/provider/translate-path.json](tests/snapshots/provider/translate-path.json)
- [tests/unit/devin-cloud-agent-validator-6142.test.ts](tests/unit/devin-cloud-agent-validator-6142.test.ts)
- [tests/unit/gemini-web-validation-requires-session.test.ts](tests/unit/gemini-web-validation-requires-session.test.ts)
- [tests/unit/provider-models-route.test.ts](tests/unit/provider-models-route.test.ts)
- [tests/unit/provider-node-reserved-prefix.test.ts](tests/unit/provider-node-reserved-prefix.test.ts)
- [tests/unit/providers-constants-split.test.ts](tests/unit/providers-constants-split.test.ts)
- [tests/unit/repro-6142-devin-cloud-agent-unwired.test.ts](tests/unit/repro-6142-devin-cloud-agent-unwired.test.ts)
- [tests/unit/task-routing-pattern-overrides.test.ts](tests/unit/task-routing-pattern-overrides.test.ts)
- [tests/unit/validation-web-providers-split.test.ts](tests/unit/validation-web-providers-split.test.ts)

</details>



## Purpose and scope

This page introduces how OmniRoute represents providers, supports different credential kinds, and connects provider selection to executor dispatch. It is a parent-page overview; implementation details are covered in the child pages below. [open-sse/config/providerRegistry.ts:1-11]()

Sources: [open-sse/config/providerRegistry.ts:1-11]()

## Provider Registry & Validation

The provider registry is the shared configuration source for provider entries: `open-sse/config/providerRegistry.ts` exports `REGISTRY`, and its helper functions expose registry data and lookups. Separately, `src/shared/constants/providers.ts` combines provider catalogs for categories such as API key, OAuth, web-cookie, local, search, audio, and no-auth. These structures support related but distinct concerns: registry configuration and provider classification. [open-sse/config/providerRegistry.ts:1-11]()[src/shared/constants/providers.ts:6-19]()

Credential kinds include API key, OAuth, web-cookie, and no-auth. Provider validation is organized in `src/lib/providers/validation.ts`; it draws on the registry, provider classification helpers, and format- or provider-specific validators. For the registry structure, categories, capability flags, credential validation, provider test routes, and connection CRUD, see [Provider Registry & Validation](#3.1). [src/shared/constants/providers.ts:6-19]()[src/lib/providers/validation.ts:1-20]()

Sources: [open-sse/config/providerRegistry.ts:1-11](); [src/shared/constants/providers.ts:6-19](); [src/lib/providers/validation.ts:1-20]()

### Provider names mapped to code entities

**Diagram: Provider configuration and classification entry points**

```mermaid
flowchart LR
    ProviderConfig["Provider configuration"] --> RegistryBarrel["providerRegistry.ts"]
    RegistryBarrel --> RegistryExport["REGISTRY"]
    ProviderCategories["Credential kinds and categories"] --> ConstantsBarrel["providers.ts"]
    ConstantsBarrel --> ApiKeyCatalog["APIKEY_PROVIDERS"]
    ConstantsBarrel --> OAuthCatalog["OAUTH_PROVIDERS"]
    ConstantsBarrel --> WebCookieCatalog["WEB_COOKIE_PROVIDERS"]
    ConstantsBarrel --> NoAuthCatalog["NOAUTH_PROVIDERS"]
    RegistryExport --> ProviderValidation["validation.ts"]
    ApiKeyCatalog --> ProviderValidation
    OAuthCatalog --> ProviderValidation
    WebCookieCatalog --> ProviderValidation
    NoAuthCatalog --> ProviderValidation
```

Sources: [open-sse/config/providerRegistry.ts:1-11](); [src/shared/constants/providers.ts:6-19](); [src/lib/providers/validation.ts:1-20]()

## Executor Framework

The executor layer maps provider identifiers to implementations. `open-sse/executors/index.ts` declares a lazy-loaded table of built-in executors, registers their aliases, and defers module loading and instance construction until an executor is needed. The table includes identifiers such as `antigravity`, `codex`, `kiro`, `glm`, `cursor`, and `opencode-zen`. [open-sse/executors/index.ts:7-10]()[open-sse/executors/index.ts:12-40]()

This dispatch layer connects provider-specific behavior to the request path without requiring every executor to be eagerly loaded. The executor contract and details such as URL construction, headers, request transforms, and context management belong in [Executor Framework](#3.2). Provider-specific implementations are covered in [Notable Provider Executors](#3.2.1). [open-sse/executors/index.ts:12-25]()

Sources: [open-sse/executors/index.ts:7-10](); [open-sse/executors/index.ts:12-40]()

### Executor dispatch and provider identity

**Diagram: Provider IDs mapped to executor registrations**

```mermaid
flowchart LR
    RequestProvider["Provider ID"] --> ExecutorTable["lazyExecutors"]
    ExecutorTable --> CodexKey["codex"]
    ExecutorTable --> KiroKey["kiro"]
    ExecutorTable --> GlmKey["glm"]
    ExecutorTable --> CursorKey["cursor"]
    ExecutorTable --> OpencodeKey["opencode-zen"]
    CodexKey --> CodexLoader["import codex.ts"]
    KiroKey --> KiroLoader["import kiro.ts"]
    GlmKey --> GlmLoader["import glm.ts"]
    CursorKey --> CursorLoader["import cursor.ts"]
    OpencodeKey --> OpencodeLoader["import opencode.ts"]
    CodexLoader --> LoadRegistry["loadRegisteredExecutor"]
    KiroLoader --> LoadRegistry
    GlmLoader --> LoadRegistry
    CursorLoader --> LoadRegistry
    OpencodeLoader --> LoadRegistry
    LoadRegistry --> SelectedExecutor["BaseExecutor instance"]
```

Sources: [open-sse/executors/index.ts:7-10](); [open-sse/executors/index.ts:12-25](); [open-sse/executors/index.ts:31-40]()

## OAuth & Token Health

OAuth provider configuration is represented in registry entries and can include client ID or secret environment-variable names and authorization or token URLs. The provider constants also distinguish OAuth, web-cookie, API-key, and no-auth catalogs; these categories give the broader provider system a way to represent different credential approaches. [open-sse/config/providerRegistry.ts:75-87]()[src/shared/constants/providers.ts:6-19]()

OAuth flows, token refresh, credential health checks, and related API and UI details are covered in [OAuth & Token Health](#3.3). [open-sse/config/providerRegistry.ts:75-87]()

Sources: [open-sse/config/providerRegistry.ts:75-87](); [src/shared/constants/providers.ts:6-19]()

## Model Catalog, Discovery & Pricing

Provider configuration and model availability meet in the provider model route: `src/app/api/providers/[id]/models/route.ts` imports registry lookup, provider model helpers, static models, and discovery utilities. This route is the entry point for provider-specific model listing and discovery; its detailed catalog behavior is covered in [Model Catalog, Discovery & Pricing](#3.4). [src/app/api/providers/[id]/models/route.ts:17-25]()[src/app/api/providers/[id]/models/route.ts:111-118]()

Sources: [src/app/api/providers/[id]/models/route.ts:17-25](); [src/app/api/providers/[id]/models/route.ts:111-118]()

---

