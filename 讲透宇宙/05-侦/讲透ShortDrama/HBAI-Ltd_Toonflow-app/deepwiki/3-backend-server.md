<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 3 Backend Server · fetched 2026-11-12 -->

# Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/app.ts
- apps/server/src/router.ts
- apps/web/src/components/settings/panels/mediaModel/addCustomProviderDialog.vue
- bun.lock
- package.json
- packages/nodeScaffold/package.json
- packages/nodeScaffold/readme.md
- packages/nodeScaffold/src/runtime.ts
- packages/providers/src/media/compshare.ts
- packages/toolScaffold/readme.md
- packages/tools/browser/src/host.ts

</details>



This page provides a high-level overview of the `apps/server` Express application package in the Toonflow monorepo. The backend server manages application lifecycle assembly, HTTP API routing, persistent JSON configuration storage, workspace file and asset services, as well as media generation and FFmpeg integrations [apps/server/src/app.ts:18-118]().

For detailed technical specifications, see the child pages:
- [App Assembly & API Routing](#3.1)
- [Configuration & Settings Storage](#3.2)
- [Workspaces & File Services](#3.3)
- [Media Generation & FFmpeg](#3.4)

## Backend Architecture Overview

The backend is structured around an Express application initialized via `createApp()` in `apps/server/src/app.ts`, exposing a modular route tree registered through `router.default()` in `apps/server/src/router.ts`. It integrates configuration management via `conf`, secure file operations for workspaces, and media processing pipelines.

```mermaid
graph TB
    subgraph "Code Entity Space: apps/server"
        AppTs["createApp() apps/server/src/app.ts"]
        Router["router.default() apps/server/src/router.ts"]
        ConfStore["conf JSON Store TOONFLOW_DATA_DIR"]
        WorkspaceFiles["Workspace File Services utils/workspace/files.ts"]
        MediaGen["Media Generation utils/media/provider.ts"]
    end

    AppTs -->|"mounts"| Router
    AppTs -->|"initializes"| ConfStore
    AppTs -->|"exposes"| WorkspaceFiles
    AppTs -->|"invokes"| MediaGen
```

Sources: [apps/server/src/app.ts:18-118](), [apps/server/src/router.ts:131-147]()

---

## Request Routing and Lifecycle Mapping

To bridge natural language concepts to concrete code entities in the server module, the request lifecycle maps incoming HTTP requests through Express middleware pipelines down to specific route handlers defined in `apps/server/src/router.ts`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ClientReq[""Client HTTP Request""]
        Middleware[""Request Middleware (CORS, i18n, Parsers)""]
        RouteDispatch[""API Route Dispatcher""]
    end

    subgraph "Code Entity Space"
        ExpressApp[""express() in apps/server/src/app.ts""]
        LangMiddleware[""languageRequest in lib/i18n.ts""]
        RouterModules[""router.default() in apps/server/src/router.ts""]
    end

    ClientReq --> ExpressApp
    ExpressApp --> LangMiddleware
    LangMiddleware --> RouterModules
```

Sources: [apps/server/src/app.ts:73-104](), [apps/server/src/router.ts:131-147]()

---

## 3.1. App Assembly & API Routing

The server application entry point builds the Express app by configuring middleware (CORS, body parsers with limits up to `100mb`, language/locale handling, and desktop integration headers) and mounting all API route modules [apps/server/src/app.ts:73-105](). Routes span domains such as agent sessions, assets, AI generation, desktop hooks, extensions, FFmpeg utilities, MCP integration, nodes, plugins, providers, settings, skills, tools, and workspaces [apps/server/src/router.ts:131-147]().

For detailed documentation on `createApp()`, middleware pipelines, response formatting, and the complete route tree, see [App Assembly & API Routing](#3.1).

Sources: [apps/server/src/app.ts:1-118](), [apps/server/src/router.ts:1-147]()

---

## 3.2. Configuration & Settings Storage

Application state and configuration are persisted using the `conf` JSON store, directed by the `TOONFLOW_DATA_DIR` environment variable [apps/server/src/app.ts:41-43](). This store handles settings, tool configurations, node configurations, extension settings, remote connections, A2A configurations, and update attempt tracking.

For details on the persistence schema, legacy key cleanup, settings save routes, and frontend integration, see [Configuration & Settings Storage](#3.2).

Sources: [apps/server/src/app.ts:40-45]()

---

## 3.3. Workspaces & File Services

Toonflow manages user projects through isolated workspace directories. The server provides robust file read/write/lock APIs, asset storage management, and static file serving capabilities [apps/server/src/app.ts:105]() alongside mention source resolution.

For details on workspace directory layouts, file locking mechanisms, asset routes, and the frontend `workspaceFiles` library, see [Workspaces & File Services](#3.3).

Sources: [apps/server/src/app.ts:83](), [apps/server/src/app.ts:105]()

---

## 3.4. Media Generation & FFmpeg

Server-side media generation coordinates requests to various AI media providers, parsing model declarations, validating schemas, and handling error reporting. It works alongside the `@toonflow/ffmpeg` package to provide audio conversion and FFmpeg execution utilities [apps/server/src/app.ts:83]().

For comprehensive details on media generation pipelines, model listing endpoints, runtime backends, and `nodeFfmpeg` helpers, see [Media Generation & FFmpeg](#3.4).

Sources: [apps/server/src/app.ts:83](), [packages/providers/src/media/compshare.ts:1-100]()

---

