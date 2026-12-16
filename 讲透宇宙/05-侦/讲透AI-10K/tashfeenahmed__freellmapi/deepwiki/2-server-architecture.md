<!-- source: DeepWiki mcp.deepwiki.com · repo tashfeenahmed/freellmapi · page 2 Server Architecture · fetched 2026-11-19 -->

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [server/src/__tests__/lib/proxy-restore.test.ts](server/src/__tests__/lib/proxy-restore.test.ts)
- [server/src/__tests__/lib/proxy.test.ts](server/src/__tests__/lib/proxy.test.ts)
- [server/src/__tests__/lib/url-guard.test.ts](server/src/__tests__/lib/url-guard.test.ts)
- [server/src/__tests__/routes/keys-ssrf-guard.test.ts](server/src/__tests__/routes/keys-ssrf-guard.test.ts)
- [server/src/__tests__/routes/settings-proxy.test.ts](server/src/__tests__/routes/settings-proxy.test.ts)
- [server/src/app.ts](server/src/app.ts)
- [server/src/index.ts](server/src/index.ts)
- [server/src/lib/proxy.ts](server/src/lib/proxy.ts)
- [server/src/lib/url-guard.ts](server/src/lib/url-guard.ts)

</details>



The FreeLLMAPI server is built on the **Express** framework [server/src/app.ts:1-4](). It functions as a multi-provider proxy aggregating LLM services into a single OpenAI-compatible `/v1` endpoint. This page provides a high-level overview of the server's startup lifecycle, middleware stack, route mounting, and core subsystems. For deep technical details, refer to the child pages:
- [Authentication & Security](#2.1)
- [Database Layer & Migrations](#2.2)
- [Background Services](#2.3)
- [Prompt Compression Pipeline](#2.4)

Sources: [server/src/app.ts:1-4]()

## Startup Lifecycle

The server entry point is defined in `server/src/index.ts`. The boot sequence executes in a strict order to guarantee security and data consistency prior to network binding.

1.  **Safety & Logging**: Loads configuration using `loadConfig()`, installs log redaction via `installLogRedaction()` [server/src/index.ts:24-27](), and attaches a process safety net via `installProcessSafetyNet()` [server/src/index.ts:36]().
2.  **Database & Config**: Restores database backups via `restoreDbBackupIfNeeded()` [server/src/index.ts:40-44](), initializes SQLite via `initDb()` [server/src/index.ts:45](), applies declarative configuration via `applyDeclarativeConfigFromEnv()` [server/src/index.ts:46](), and loads proxy settings via `restoreProxySettings()` [server/src/index.ts:73-74]().
3.  **App Initialization & Service Scheduling**: Creates the Express application via `createApp()` [server/src/index.ts:76](), and binds the network listener [server/src/index.ts:123](), subsequently starting background tasks via `NodeScheduler` for health checks, catalog sync, and maintenance [server/src/index.ts:82-88]().

### Diagram: System Initialization Flow (`index.ts`)

```mermaid
graph TD
    subgraph "Startup Sequence (index.ts)"
        A["installLogRedaction()"] --> B["loadConfig()"]
        B --> C["installProcessSafetyNet()"]
        C --> D["restoreDbBackupIfNeeded()"]
        D --> E["initDb()"]
        E --> F["applyDeclarativeConfigFromEnv()"]
        F --> G["loadCacheFromDb()"]
        G --> H["cleanupExpiredCooldowns()"]
        H --> I["userCount() === 0 ? generateSetupCode()"]
        I --> J["restoreProxySettings()"]
    end

    subgraph "Server Binding & Services"
        J --> K["createApp(config)"]
        K --> L["app.listen()"]
        L --> M["startHealthChecker(scheduler)"]
        L --> N["startCatalogSync(scheduler)"]
        L --> O["startDbBackupPump(db, scheduler)"]
        L --> P["startBackupScheduler(scheduler)"]
        L --> Q["startCustomModelSync(db, scheduler)"]
        L --> R["startWakeDetect()"]
    end
```

Sources: [server/src/index.ts:24-109]()

## Middleware Stack & Route Mounting

The Express application defined in `server/src/app.ts` implements a multi-tier middleware architecture, separating public inference endpoints from administrative routes.

### Global Middleware Stack
-   **Security Headers**: Uses `helmet` configured with a Content Security Policy that permits an inline script hash (`INLINE_BOOTSTRAP_SHA`) [server/src/app.ts:58](), [server/src/app.ts:127-144](). It also dynamically applies `upgrade-insecure-requests`, `Cross-Origin-Opener-Policy`, and `Origin-Agent-Cluster` headers based on whether the request originates from a secure or trustworthy context [server/src/app.ts:119-126]().
-   **Context & Parsing**: Injects request metadata via `clientContextMiddleware` [server/src/app.ts:42]() and parses JSON payloads with a configurable body limit (`REQUEST_BODY_LIMIT_MB`) [server/src/app.ts:46]().
-   **Rate Limiting**: Applies strict rate limiters via `createProxyRateLimiter` and `createAdminRateLimiter` [server/src/app.ts:36]().
-   **Trust Proxy**: Configures Express to trust `X-Forwarded-*` headers based on the `TRUST_PROXY` setting, which is crucial for correct client IP resolution in reverse proxy setups [server/src/app.ts:99-104]().

### Route Groups

| Path Pattern | Handler Module | Description |
| :--- | :--- | :--- |
| `/api/auth` | `authRouter` [server/src/app.ts:27]() | Dashboard authentication, setup, and login |
| `/api/*` | `keysRouter`, `modelsRouter`, `settingsRouter` [server/src/app.ts:7-24]() | Administrative UI endpoints protected by `requireAuth` [server/src/app.ts:35]() |
| `/v1/*` | `proxyRouter`, `anthropicRouter`, `geminiRouter`, `ollamaRouter` [server/src/app.ts:12-32]() | OpenAI-compatible and alternative inference proxy surfaces |
| `/mcp` | `mcpRouter` [server/src/app.ts:29]() | Model Context Protocol streamable HTTP server |

Sources: [server/src/app.ts:7-42](), [server/src/app.ts:58](), [server/src/app.ts:99-104](), [server/src/app.ts:119-144]()

## Major Subsystems (Parent Overview)

The server delegates heavy lifting and specialized domains to dedicated subsystems, each detailed in its respective child page:

-   **Authentication & Security**: Dashboard sessions, setup codes, AES-256-GCM provider key encryption, and brute-force throttling. Includes an SSRF guard (`assertProviderUrlAllowed`) to prevent custom provider URLs from targeting internal network resources or cloud metadata services [server/src/lib/url-guard.ts:1-37](). For details, see [Authentication & Security](#2.1).
-   **Database Layer & Migrations**: SQLite schema management, WAL mode execution, versioned migration runner in `server/src/db/migrate/defaults.ts`, request aggregates, and settings storage. For details, see [Database Layer & Migrations](#2.2).
-   **Background Services**: Recurring tasks managed through `NodeScheduler` [server/src/lib/scheduler.js](), health checking [server/src/services/health.js](), catalog synchronization, and backup pumps. For details, see [Background Services](#2.3).
-   **Prompt Compression Pipeline**: Optional context optimization engines (dedup, lite, toolfilter, relevance) and token budget controls. For details, see [Prompt Compression Pipeline](#2.4).

### Diagram: Code Entity Routing and Service Mapping (`app.ts` & Services)

```mermaid
graph LR
    subgraph "Request Ingress (app.ts)"
        RC["Client Request"] --> PR["proxyRouter"]
        RC --> AR["anthropicRouter"]
        RC --> GR["geminiRouter"]
        RC --> OR["ollamaRouter"]
        RC --> AP["Admin /api/*"]
    end

    subgraph "Routing & Services"
        PR --> RE["Routing Engine"]
        AR --> RE
        GR --> RE
        OR --> RE
        AP --> AUTH["Authentication & Security"]
        AP --> DB_OPS["Database Operations"]
        SCH["NodeScheduler"] --> HC["startHealthChecker"]
        SCH --> CS["startCatalogSync"]
        SCH --> BP["startDbBackupPump"]
        SCH --> CMS["startCustomModelSync"]
    end

    subgraph "Database Store"
        RE --> DB["initDb() / SQLite"]
        AUTH --> DB
        DB_OPS --> DB
        HC --> DB
        CS --> DB
        BP --> DB
        CMS --> DB
    end

    subgraph "Security & Proxy"
        RE --> SSRF["assertProviderUrlAllowed()"]
        RE --> PROXY["proxyFetch()"]
        AUTH --> ENCRYPT["AES-256-GCM Encryption"]
    end
```

Sources: [server/src/app.ts:7-34](), [server/src/services/health.js](), [server/src/lib/scheduler.js](), [server/src/lib/url-guard.ts:1-37](), [server/src/lib/proxy.ts:1-1065]()

---

