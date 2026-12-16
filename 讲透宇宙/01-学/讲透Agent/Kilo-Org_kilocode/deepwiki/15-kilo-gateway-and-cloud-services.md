<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 15 Kilo Gateway and Cloud Services · fetched 2026-11-13 -->

# Kilo Gateway and Cloud Services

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
- [packages/opencode/src/kilocode/effect/cause.ts](packages/opencode/src/kilocode/effect/cause.ts)
- [packages/opencode/src/kilocode/provider/catalog-recovery.ts](packages/opencode/src/kilocode/provider/catalog-recovery.ts)
- [packages/opencode/src/kilocode/provider/provider.ts](packages/opencode/src/kilocode/provider/provider.ts)
- [packages/opencode/src/kilocode/server/httpapi/groups/kilo-gateway.ts](packages/opencode/src/kilocode/server/httpapi/groups/kilo-gateway.ts)
- [packages/opencode/src/kilocode/server/httpapi/handlers/kilo-gateway.ts](packages/opencode/src/kilocode/server/httpapi/handlers/kilo-gateway.ts)
- [packages/opencode/src/provider/model-cache.ts](packages/opencode/src/provider/model-cache.ts)
- [packages/opencode/src/provider/models.ts](packages/opencode/src/provider/models.ts)
- [packages/opencode/src/server/routes/instance/httpapi/handlers/config.ts](packages/opencode/src/server/routes/instance/httpapi/handlers/config.ts)
- [packages/opencode/src/server/routes/instance/httpapi/handlers/provider.ts](packages/opencode/src/server/routes/instance/httpapi/handlers/provider.ts)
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
- [packages/opencode/test/kilocode/server/kilo-gateway-statuses.test.ts](packages/opencode/test/kilocode/server/kilo-gateway-statuses.test.ts)
- [packages/opencode/test/kilocode/server/prompt-training-model-filter.test.ts](packages/opencode/test/kilocode/server/prompt-training-model-filter.test.ts)
- [packages/opencode/test/kilocode/server/provider-auth-failure.test.ts](packages/opencode/test/kilocode/server/provider-auth-failure.test.ts)
- [packages/opencode/test/kilocode/session-list.test.ts](packages/opencode/test/kilocode/session-list.test.ts)

</details>



## Purpose and Scope

The **Kilo Gateway and Cloud Services** tier comprises the hosted infrastructure supporting Kilo's advanced AI-driven coding capabilities. This layer includes the AI gateway that proxies requests to multiple upstream LLM providers with centralized authentication, organizational billing, and model discovery; a codebase indexing subsystem for semantic search leveraging AST parsing and vector stores; remote and cloud session synchronization enabling collaboration and session import/export; and the hosted web console for configuration and telemetry gathering.

This page delivers a high-level overview of these interconnected services and their integration with the core `opencode` backend CLI and APIs. For detailed technical documentation, see the linked child pages:
- [Gateway Architecture and API](#15.1) — Document the kilo-gateway package: routes and handlers, model listing API, provider abstraction, headers/organization routing, profile and usage endpoints, FIM/autocomplete/edit endpoints, and the opencode-side gateway handlers.
- [Codebase Indexing and Semantic Search](#15.2) — Document the kilo-indexing package: tree-sitter parsing and WASM resolution, embedding profiles, vector stores, the indexing manager, and how semantic-search integrates with the tool registry.
- [Remote and Cloud Sessions](#15.3) — Document packages/opencode/src/kilo-sessions: remote sender, WebSocket transport, remote protocol and commands, ingest queue, the remote CLI command, session import/export, and cloud contracts.
- [Console, Web UI, and Telemetry](#15.4) — Document the kilo-console web app (config routes for models/agents/tools, omni search, styles), the kilo-web-ui component library, the console CLI command, and the kilo-telemetry PostHog integration.

---

## 1. AI Gateway and Provider Integration

The AI Gateway enables Kilo to provide a unified access point for hundreds of upstream AI providers (OpenRouter, Anthropic, OpenAI, and more). It handles user authentication (primarily OAuth-based), multi-tenancy via organizations, usage tracking, and caching of models. The gateway also manages specialized endpoints like FIM (fill-in-the-middle) autocomplete, direct code edit suggestions, and notifications for the downstream clients.

- The core routes and handlers are implemented in the `kilo-gateway` package under `src/server/routes.ts`. This includes fetches for profiles, organizations, usage balances, notifications, as well as setting active organizations and managing cloud sessions [packages/kilo-gateway/src/server/routes.ts:1-243]().
- The provider factory `createKilo()` creates an LLM provider instance that wraps the OpenRouter SDK while attaching Kilo-specific headers and authentication tokens dynamically on each request [packages/kilo-gateway/src/provider.ts:37-106]().
- The gateway headers such as organization ID, task ID, feature flags, editor names, and machine IDs are constructed via `buildKiloHeaders()` to augment tracking and contextualization of API calls [packages/kilo-gateway/src/headers.ts:76-112]().

### AI Gateway Request Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Layer"]
        UserPrompt["User's Code or Chat Prompt"]
        SessionLoop["Session Processing / Agent Loop"]
        UserPrompt --> SessionLoop
        SessionLoop -- "Select AI Provider and Model" --> KiloProviderFactory["createKilo() [packages/kilo-gateway/src/provider.ts:37-106]()"]
    end

    subgraph CodeEntitySpace ["Gateway Code Entities"]
        KiloProviderFactory --> FetchWrapper["wrappedFetch() [packages/kilo-gateway/src/provider.ts:55-69]()"]
        FetchWrapper --> RequestTransform["transformRequestBody() [packages/kilo-gateway/src/provider.ts:57]()"]
        RequestTransform --> HeaderBuilder["buildKiloHeaders() [packages/kilo-gateway/src/headers.ts:76-112]()"]
        HeaderBuilder --> UpstreamEndpoints["Upstream LLM Provider API"]
    end
```

Sources:  
- [packages/kilo-gateway/src/server/routes.ts:1-243]()  
- [packages/kilo-gateway/src/provider.ts:37-106]()  
- [packages/kilo-gateway/src/headers.ts:76-112]()

---

## 2. Codebase Indexing and Semantic Search

Kilo leverages the `kilo-indexing` package to semantically parse and embed codebases for efficient retrieval during AI agent operations.

Key features include:  
- **Tree-sitter WASM Parsing**: Enables syntactic extraction of code entities across many languages for deep semantic understanding.  
- **Embedding Profiles**: Tailors vector embeddings configurations for better semantic relevance.  
- **Vector Stores**: Supports multiple backends like LanceDB and Qdrant for scalable similarity search.  
- **Indexing Manager**: Orchestrates continuous incremental indexing on file changes and integrates semantic search as a first-class tool accessible by agents during sessions.

This tightly integrates semantic search with the tool registry, enriching AI interactions with precise code references. For details, see [Codebase Indexing and Semantic Search](#15.2).

Sources:  
- [packages/kilo-gateway/src/index.ts:1-231]()

---

## 3. Remote and Cloud Sessions

The `kilo-sessions` subsystem under `packages/opencode/src/kilo-sessions` enables syncing and managing coding sessions remotely in the cloud. This supports real-time collaboration, controlled session import/export, and remote command dispatch.

- **RemoteSender** manages sending of session updates and prompts from client UIs to cloud backends.  
- The **IngestQueue** buffers and controls flow to handle backpressure and retries.  
- Communication uses WebSocket connections with remote cloud endpoints for reliable data transfer.

This subsystem enables live session streaming, import/export of session states, and coordinated multi-user workflows. For details, see [Remote and Cloud Sessions](#15.3).

### Remote Sessions Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Client Side / User Interaction"]
        CloudWebClient["Cloud Web Client or Dashboard"]
        EventOrPrompt["Session Event or Prompt"]
        CloudWebClient --> EventOrPrompt
        EventOrPrompt --> RemoteSender["RemoteSender [packages/opencode/src/kilo-sessions/remote-sender.ts:1-30]()"]
    end

    subgraph CodeEntitySpace ["Cloud Session Management Code"]
        RemoteSender --> Queue["IngestQueue [packages/opencode/src/kilo-sessions/ingest-queue.ts:83-192]()"]
        Queue --> WebSocketTransport["RemoteWS Connection [packages/opencode/src/kilo-sessions/remote-ws.ts]()"]
        WebSocketTransport --> CloudBackend["Kilo Cloud Ingest Endpoint"]
    end
```

Sources:  
- [packages/opencode/src/kilo-sessions/kilo-sessions.ts:28-30]()  
- [packages/opencode/src/kilo-sessions/remote-sender.ts:1-30]()  
- [packages/opencode/src/kilo-sessions/ingest-queue.ts:83-192]()

---

## 4. Console, Web UI, and Telemetry

Kilo offers a hosted administration console and UI component library for managing models, agents, tools, and telemetry, facilitating configuration and observability.

- The **kilo-console** web application provides configuration routes for models, agents, tools, and omni search with modern UI components.  
- The **kilo-web-ui** package supplies reusable SolidJS UI elements shared across tools.  
- Telemetry integration with PostHog in **kilo-telemetry** collects usage data, user identification, and clean shutdown signals for product improvement and diagnostics.

This suite provides the front-facing operational tooling for developers and org admins to monitor usage, configure AI capabilities, and examine telemetry insights. For details, see [Console, Web UI, and Telemetry](#15.4).

Sources:  
- [packages/kilo-gateway/src/server/routes.ts:1-243]()

---

## Summary Diagram: Kilo Gateway and Cloud Services Overview

```mermaid
graph LR
  NL["Natural Language / User Interaction"]
  CE["Code Entity Space / Codebase and Backend"]

  NL -->|prompt| Gateway["Kilo Gateway [packages/kilo-gateway/src/server/routes.ts:1-243]()"]
  Gateway -->|routes/handlers| ProfileBalance["Profile, Balance, Organizations"]
  Gateway -->|provider wrapper| KiloProvider["createKilo() [packages/kilo-gateway/src/provider.ts:37-106]()"]
  KiloProvider --> Upstream["Upstream LLM Providers"]

  CE -->|embedding/indexing| Indexing["Kilo Indexing [packages/kilo-indexing]()"]
  CE -->|session sync| CloudSessions["Remote & Cloud Sessions [packages/opencode/src/kilo-sessions]()"]

  NL -->|UI & telemetry| Console["Console & Web UI [packages/kilo-console]()"]

  subgraph NaturalLanguageSpace
    NL
  end
  subgraph CodeEntitySpace
    CE
  end
```

Sources:  
- [packages/kilo-gateway/src/server/routes.ts:1-243]()  
- [packages/kilo-gateway/src/provider.ts:37-106]()  

---

## References and Further Reading

- [Gateway Architecture and API](#15.1)  
- [Codebase Indexing and Semantic Search](#15.2)  
- [Remote and Cloud Sessions](#15.3)  
- [Console, Web UI, and Telemetry](#15.4)

---

