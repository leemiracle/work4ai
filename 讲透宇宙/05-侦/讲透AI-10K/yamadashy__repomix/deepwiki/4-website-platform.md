<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 4 Website Platform · fetched 2026-11-19 -->

# Website Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/client/components/Home.vue](website/client/components/Home.vue)
- [website/client/components/Home/Hero.vue](website/client/components/Home/Hero.vue)
- [website/client/components/Home/SupportMessage.vue](website/client/components/Home/SupportMessage.vue)
- [website/client/components/Home/TryIt.vue](website/client/components/Home/TryIt.vue)
- [website/client/components/Home/TryItPackOptions.vue](website/client/components/Home/TryItPackOptions.vue)
- [website/client/components/Home/TryItResult.vue](website/client/components/Home/TryItResult.vue)
- [website/client/components/Home/TryItResultContent.vue](website/client/components/Home/TryItResultContent.vue)
- [website/client/components/Home/TryItResultErrorContent.vue](website/client/components/Home/TryItResultErrorContent.vue)
- [website/client/components/utils/analytics.ts](website/client/components/utils/analytics.ts)
- [website/client/components/utils/requestHandlers.ts](website/client/components/utils/requestHandlers.ts)
- [website/client/components/utils/resultViewer.ts](website/client/components/utils/resultViewer.ts)
- [website/client/composables/usePackOptions.ts](website/client/composables/usePackOptions.ts)
- [website/client/utils/urlParams.ts](website/client/utils/urlParams.ts)
- [website/server/cloudbuild.yaml](website/server/cloudbuild.yaml)
- [website/server/src/actions/packAction.ts](website/server/src/actions/packAction.ts)
- [website/server/src/domains/pack/utils/fileUtils.ts](website/server/src/domains/pack/utils/fileUtils.ts)
- [website/server/src/domains/pack/utils/validation.ts](website/server/src/domains/pack/utils/validation.ts)
- [website/server/src/index.ts](website/server/src/index.ts)
- [website/server/src/middlewares/bodyLimit.ts](website/server/src/middlewares/bodyLimit.ts)
- [website/server/src/middlewares/cloudflareGuard.ts](website/server/src/middlewares/cloudflareGuard.ts)
- [website/server/src/middlewares/rateLimit.ts](website/server/src/middlewares/rateLimit.ts)
- [website/server/src/utils/dailyRateLimit.ts](website/server/src/utils/dailyRateLimit.ts)
- [website/server/src/utils/http.ts](website/server/src/utils/http.ts)
- [website/server/src/utils/logger.ts](website/server/src/utils/logger.ts)
- [website/server/src/utils/memory.ts](website/server/src/utils/memory.ts)

</details>



The Repomix website platform provides both documentation and an interactive web interface for packing repositories directly in the browser. This platform bridges the local CLI tool and a zero-install web experience supporting remote GitHub URLs, local folder uploads, and ZIP file archives [website/client/components/Home/TryIt.vue:1-132](), [website/server/src/index.ts:1-77]().

For detailed information on specific child pages:
- [Interactive Try-It Interface](#4.1) — Detail the Vue.js client components, composable state management (`usePackRequest`, `usePackOptions`), input modes (URL, folder, file), file selection, and result display with Ace editor.
- [Server-Side API](#4.2) — Explain the Hono server implementation, pack actions, ZIP/remote repo handling, request validation, rate limiting, Turnstile/bot guards, caching, logging.
- [Cloud Deployment](#4.3) — Document Google Cloud Run deployment, Cloud Build pipeline, Docker images, bundling scripts, and resource configuration.
- [Multi-language Documentation System](#4.4) — Explain VitePress-based documentation with 14+ language support, per-locale config shards, theme customization, sponsors sections, and JSON schema publishing.

---

## Architecture Overview

The website platform is split into two primary packages under the `website/` directory:

| Component | Directory | Package Name | Runtime | Framework |
|---|---|---|---|---|
| Client | `website/client/` | `repomix-website-client` | Browser (static) | VitePress + Vue 3 |
| Server | `website/server/` | `repomix-website-server` | Node.js | Hono 4.x + `@hono/node-server` [website/server/src/index.ts:1-77] |

**Execution Strategy:** The server instantiates a `Hono` application equipped with various middleware layers for security, telemetry, and rate limiting [website/server/src/index.ts:39-67](). It supports a warmup mode to pre-generate V8 compile caches and produces structured JSON logs via `winston` optimized for Cloud Logging [website/server/src/index.ts:17-20](), [website/server/src/utils/logger.ts:1-36]().

Sources: [website/client/components/Home/TryIt.vue:1-132](), [website/server/src/index.ts:1-77](), [website/server/src/utils/logger.ts:1-36]()

---

## System Component Map

The following diagrams bridge natural language interface concepts to concrete source code entities within the website client and server packages.

### Website Component Interaction

```mermaid
graph TD
  subgraph "FrontendClient["Frontend (Vue 3 / VitePress)"]"
    TryItVue["TryIt.vue"]
    TryItResultVue["TryItResult.vue"]
    TryItUrlInputVue["TryItUrlInput.vue"]
    TryItFileUploadVue["TryItFileUpload.vue"]
    TryItFolderUploadVue["TryItFolderUpload.vue"]
    TryItPackOptionsVue["TryItPackOptions.vue"]
    
    subgraph "StateManagement["Composables"]"
      usePackRequestTs["usePackRequest.ts"]
      usePackOptionsTs["usePackOptions.ts"]
    end
  end

  subgraph "BackendServer["Backend (Hono / Node.js)"]"
    HonoApp["Hono"]
    packActionTs["packAction.ts"]
    
    subgraph "SecurityMiddlewares["Middlewares"]"
      rateLimitMiddlewareTs["rateLimit.ts"]
      cloudLoggerMiddlewareTs["cloudLogger.ts"]
      botGuardMiddlewareTs["botGuard.ts"]
      turnstileMiddlewareTs["turnstile.ts"]
      cloudflareGuardMiddlewareTs["cloudflareGuard.ts"]
      bodyLimitMiddlewareTs["bodyLimit.ts"]
    end
  end

  TryItVue --> usePackRequestTs
  TryItVue --> TryItUrlInputVue
  TryItVue --> TryItFileUploadVue
  TryItVue --> TryItFolderUploadVue
  TryItVue --> TryItResultVue
  
  TryItVue -- "submitRequest()" --> HonoApp
  
  HonoApp --> cloudflareGuardMiddlewareTs
  HonoApp --> cloudLoggerMiddlewareTs
  HonoApp --> botGuardMiddlewareTs
  HonoApp --> rateLimitMiddlewareTs
  HonoApp --> turnstileMiddlewareTs
  HonoApp --> bodyLimitMiddlewareTs
  HonoApp -- "/api/pack" --> packActionTs
```

Sources: [website/client/components/Home/TryIt.vue:1-132](), [website/client/components/Home/TryItResult.vue:1-61](), [website/client/components/Home/TryItUrlInput.vue:1-97](), [website/client/components/Home/TryItFolderUpload.vue:1-72](), [website/client/composables/usePackOptions.ts:1-72](), [website/server/src/index.ts:1-77](), [website/server/src/actions/packAction.ts:1-83](), [website/server/src/middlewares/rateLimit.ts:1-69]()

---

## Interactive Try-It Interface

The browser-based Try-It interface provides three input modes (URL, folder, ZIP file) [website/client/components/Home/TryIt.vue:1-42]() backed by composables like `usePackRequest` and `usePackOptions` [website/client/components/Home/TryIt.vue:150-182](), [website/client/composables/usePackOptions.ts:29-72](). Results are rendered via asynchronous component loading using `TryItResultContent.vue` with an embedded editor [website/client/components/Home/TryItResult.vue:11-20](). URL query parameter synchronization allows sharing customized packing configurations directly [website/client/utils/urlParams.ts:91-200]().

For details, see [Interactive Try-It Interface](#4.1).

Sources: [website/client/components/Home/TryIt.vue:1-132](), [website/client/components/Home/TryItResult.vue:1-61](), [website/client/composables/usePackOptions.ts:29-72](), [website/client/utils/urlParams.ts:91-200]()

---

## Server-Side API

The backend API is implemented using `Hono` and exposes the `/api/pack` endpoint handled by `packAction` [website/server/src/index.ts:67](), [website/server/src/actions/packAction.ts:17-83](). It applies layered security controls including `cloudflareGuardMiddleware`, `botGuardMiddleware`, `rateLimitMiddleware`, and `turnstileMiddleware`, streaming NDJSON responses using zlib compression with `Z_SYNC_FLUSH` [website/server/src/index.ts:45-67](), [website/server/src/actions/packAction.ts:113-148]().

### Backend Request Processing Pipeline

```mermaid
graph LR
    subgraph "RequestPipeline["Request Processing"]"
      IncomingReq["Hono Route /api/pack"]
      RateLimit["rateLimit.ts (rateLimitMiddleware)"]
      Validate["packAction.ts (validateRequest)"]
      Stream["packAction.ts (stream)"]
    end

    IncomingReq --> RateLimit
    RateLimit --> Validate
    Validate --> Stream
```

For details, see [Server-Side API](#4.2).

Sources: [website/server/src/index.ts:1-77](), [website/server/src/actions/packAction.ts:1-83](), [website/server/src/middlewares/rateLimit.ts:1-69]()

---

## Cloud Deployment

Deployment is orchestrated via Google Cloud Build (`cloudbuild.yaml`) targeting Google Cloud Run [website/server/cloudbuild.yaml:1-89](). The build pipeline compiles Docker containers, pushes images to Google Artifact Registry, and deploys managed instances configured with specific CPU, memory, timeout, and secret bindings [website/server/cloudbuild.yaml:3-63]().

For details, see [Cloud Deployment](#4.3).

Sources: [website/server/cloudbuild.yaml:1-89]()

---

## Multi-language Documentation System

The documentation site uses VitePress to deliver localized guides across 14+ languages. It maintains state synchronization through URL parameter encoding via `updateUrlParameters` and `parseUrlParameters` to allow sharing customized packing configurations [website/client/utils/urlParams.ts:91-200]().

For details, see [Multi-language Documentation System](#4.4).

Sources: [website/client/utils/urlParams.ts:91-200]()

---

