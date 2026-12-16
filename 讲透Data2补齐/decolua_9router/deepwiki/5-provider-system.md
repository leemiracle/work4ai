<!-- source: DeepWiki mcp.deepwiki.com · repo decolua/9router · page 5 Provider System · fetched 2026-11-22 -->

# Provider System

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



The Provider System is 9Router's comprehensive infrastructure for managing AI provider integrations, configuration schemas, specialized executors, and credential lifecycles. It supports over 140 providers across multiple authentication types—including OAuth, API keys, free tiers, and web cookies—handling everything from request building and endpoint translation to rate-limit rotation and token refresh.

This is a parent page providing a high-level architectural overview. For deep technical details, refer to the child pages:
- **5.1 Provider Configuration** — Document provider registry (149 files), configuration schema, supported providers. See [Provider Configuration](#5.1).
- **5.2 Provider Models & Pricing** — `PROVIDER_MODELS` structure, pricing tables, catalog sync, cost calculation. See [Provider Models & Pricing](#5.2).
- **5.3 Provider Executors** — `BaseExecutor` pattern, request building, URL fallbacks, default executor, and specialized executors. See [Provider Executors](#5.3).
  - **5.3.1 Kiro / CodeWhisperer Executor** — Kiro translation, conversationState, AWS EventStream, integrity gate, session replay. See [Provider Executors](#5.3).
  - **5.3.2 Antigravity & Gemini Executors** — Antigravity executor, Gemini translation, quota routing, retry hooks. See [Provider Executors](#5.3).
  - **5.3.3 Codex, GitHub Copilot & Cursor Executors** — Codex Responses API executor, Copilot routing, Cursor protobuf/checksum executor. See [Provider Executors](#5.3).
  - **5.3.4 Other Specialized Executors** — Qoder, OpenCode/OpenCode-Go, CommandCode, Kimchi, Devin CLI, Grok, Xiaomi MiMo, Zed, CodeBuddy, Minimax, Vertex. See [Provider Executors](#5.3).
- **5.4 Token Refresh & Credential Management** — OAuth token lifecycle, background refresh, deduplication, project IDs, and credential storage. See [Token Refresh & Credential Management](#5.4).
- **5.5 Account Selection Strategies** — Round-robin, fill-first, sticky limits, selection mutex, and account rotation. See [Account Selection Strategies](#5.5).
- **5.6 Provider Validation & Testing** — Connection testing, API key validation via `POST /api/providers/validate`, model ping/test routing, and endpoint probing. See [Provider Validation & Testing](#5.6).
- **5.7 Provider Quotas & Usage Limits** — Per-provider quota fetchers, auto-ping scheduling, and quota normalization/dispatch. See [Provider Quotas & Usage Limits](#5.7).

## Provider Registry & Metadata Architecture

Provider definitions and metadata are driven by the centralized master registry located in `open-sse/providers/registry/index.js`, which exports co-located transport and model configurations. The runtime maps these registry entries into category-specific UI constants and dictionaries [src/shared/constants/providers.js:43-104]().

Title: Provider Registry to Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        A["FreeProviders"] --> B["FreeTierProviders"]
        C["OAuthProviders"] --> D["ApiKeyProviders"]
        E["WebCookieProviders"] --> F["MediaProviders"]
    end

    subgraph "Code_Entity_Space"
        G["REGISTRY (open-sse/providers/registry/index.js)"] --> H["buildProviderEntry (src/shared/constants/providers.js)"]
        H --> I["AI_PROVIDERS (src/shared/constants/providers.js)"]
        I --> J["getProvidersByKind (src/shared/constants/providers.js)"]
    end

    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G

    Sources: [open-sse/providers/registry/index.js:1](), [src/shared/constants/providers.js:13-104]()
```

For detailed configuration schemas and provider definitions, see [Provider Configuration](#5.1).

Sources: [open-sse/providers/registry/index.js:1](), [src/shared/constants/providers.js:1-104]()

## Model Resolution & Pricing Infrastructure

Model routing and upstream parameter parsing are coordinated via `open-sse/config/providerModels.js` and `open-sse/services/model.js`. Model identifiers are parsed and mapped to their respective upstream equivalents using helper functions like `getProviderModels`, `getModelUpstreamId`, and `parseModel` [open-sse/config/providerModels.js:14-133](), [open-sse/services/model.js:34-55]().

Title: Model Resolution Pipeline
```mermaid
graph LR
    A["ClientModelString"] --> B["parseModel (open-sse/services/model.js)"]
    B --> C["resolveProviderAlias (open-sse/services/model.js)"]
    C --> D["getModelUpstreamId (open-sse/config/providerModels.js)"]
    D --> E["getProviderModels (open-sse/config/providerModels.js)"]

    Sources: [open-sse/config/providerModels.js:14-21](), [open-sse/services/model.js:27-55]()
```

For pricing tables, catalog synchronization routines, and cost calculations, see [Provider Models & Pricing](#5.2).

Sources: [open-sse/config/providerModels.js:1-145](), [open-sse/services/model.js:1-159]()

## Provider Executors

Outgoing requests are processed by specialized or default executors resolved via `getExecutor` in `open-sse/executors/index.js`. Executors extend `BaseExecutor` to handle provider-specific request serialization, custom headers, URL fallback routing, and stream parsing.

Title: Executor Selection Architecture
```mermaid
graph TB
    subgraph "Routing_Layer"
        A["handleChatCore"] --> B["getExecutor (open-sse/executors/index.js)"]
    end

    subgraph "Executor_Registry"
        B --> C{"hasSpecializedExecutor"}
        C -->|Yes| D["Specialized Executors (CodexExecutor, KiroExecutor, AntigravityExecutor)"]
        C -->|No| E["DefaultExecutor (open-sse/executors/default.js)"]
    end

    Sources: [open-sse/executors/index.js:81-102]()
```

For implementation details on base patterns and specialized executors, see [Provider Executors](#5.3).

Sources: [open-sse/executors/index.js:1-138]()

## Credential Management & Validation

Credential validation and persistence span OAuth token cycles, API key checks, and service-specific probing. The validation API route `POST /api/providers/validate` evaluates credentials against upstream endpoints using dedicated probe helpers [src/app/api/providers/validate/route.js:18-104]().

Title: Credential Validation Flow
```mermaid
graph LR
    A["POST /api/providers/validate (src/app/api/providers/validate/route.js)"] --> B{"Provider Type"}
    B -->|OpenAI Compatible| C["Fetch /models"]
    B -->|Web Service| D["probeWebProvider"]
    B -->|Media Service| E["probeMediaProvider"]

    Sources: [src/app/api/providers/validate/route.js:18-127]()
```

For OAuth background refresh loops and storage structures, see [Token Refresh & Credential Management](#5.4). For comprehensive connection testing workflows, see [Provider Validation & Testing](#5.6).

Sources: [src/app/api/providers/validate/route.js:1-104]()

## Quota Management & Auto-Ping Scheduling

Provider rate limits, quotas, and warm-window maintenance are managed via scheduling configurations and fetchers. For instance, `QUOTA_AUTOPING_CONFIG` defines automated background pings for providers like Claude and Codex to keep usage windows active [src/shared/constants/config.js:66-93]().

For detailed quota normalization, usage limit handling, and auto-ping schedulers, see [Provider Quotas & Usage Limits](#5.7).

Sources: [src/shared/constants/config.js:66-93]()

---

