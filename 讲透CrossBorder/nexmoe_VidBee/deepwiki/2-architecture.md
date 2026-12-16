<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [package.json](package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Overview

VidBee implements a multi-application architecture organized as a pnpm monorepo. The system provides video downloading capabilities across three primary deployment targets: a native desktop application (Electron), a web platform (Fastify API + TanStack Start client), and a browser extension. All applications share a common download engine (`@vidbee/downloader-core`) that wraps `yt-dlp` and `ffmpeg` binaries.

This page provides an architectural overview of how the major components relate and communicate. For detailed information on specific subsystems, see:
- Page 2.1 (Monorepo Structure) - pnpm workspace configuration and dependency management
- Page 2.2 (Desktop Application) - Electron multi-process architecture
- Page 2.3 (Web Platform Architecture) - Fastify API server and TanStack Start client
- Page 2.4 (Browser Extension) - Extension build process and capabilities
- Page 2.5 (Shared Packages) - Shared business logic and UI components

## System Architecture Patterns

VidBee employs three distinct architectural patterns across its deployment targets:

**1. Desktop Application Architecture (Electron Multi-Process)**
- Main process: Node.js runtime handling system operations and download orchestration
- Renderer process: Chromium + React UI with IPC communication
- Preload script: Secure context bridge between processes
- Embedded binaries: `yt-dlp` and `ffmpeg` bundled in application resources

**2. Web Platform Architecture (Client-Server)**
- API Server (`apps/api`): Fastify-based HTTP server exposing oRPC endpoints and SSE event stream
- Web Client (`apps/web`): TanStack Start SSR application with type-safe RPC client
- Communication: HTTP POST to `/rpc/*` for operations, SSE connection to `/events` for real-time updates

**3. Shared Core Pattern**
- All applications depend on `@vidbee/downloader-core` workspace package
- Provides `DownloaderCore` class, `downloaderContract` (oRPC), and shared type definitions
- Ensures consistent download behavior across desktop, web, and extension targets

Sources: [package.json:1-45](), [README.md:66-117](), [apps/api/src/server.ts:1-311]()

## High-Level Component Architecture

The following diagram shows the major components and their communication patterns.

**Component Interaction Overview**

```mermaid
graph TB
    subgraph "Desktop Application (Port N/A)"
        MAIN[Main Process<br/>DownloaderCore Instance]
        RENDERER[Renderer Process<br/>React UI]
        PRELOAD[Preload Script<br/>Context Bridge]
        MAIN -->|IPC Channel| PRELOAD
        PRELOAD -->|IPC API| RENDERER
    end
    
    subgraph "Web Platform"
        API[API Server :3100<br/>Fastify + RPCHandler<br/>DownloaderCore Instance]
        WEB[Web Client :3000<br/>TanStack Start<br/>oRPC Client]
        WEB -->|"POST /rpc/*"| API
        WEB -->|"GET /events (SSE)"| API
    end
    
    subgraph "Browser Extension"
        EXT[Extension<br/>Popup UI]
        EXT -->|HTTP to API| API
    end
    
    subgraph "Shared Core (workspace packages)"
        CORE["@vidbee/downloader-core<br/>DownloaderCore class<br/>downloaderContract"]
        UI_PKG["@vidbee/ui<br/>Radix UI Components"]
        I18N_PKG["@vidbee/i18n<br/>Translations"]
    end
    
    subgraph "External Binaries"
        YTDLP[yt-dlp Binary]
        FFMPEG[ffmpeg/ffprobe Binaries]
    end
    
    MAIN -->|depends on| CORE
    MAIN -->|spawns| YTDLP
    YTDLP -->|uses| FFMPEG
    
    API -->|depends on| CORE
    API -->|spawns| YTDLP
    
    WEB -->|depends on| CORE
    WEB -->|depends on| UI_PKG
    WEB -->|depends on| I18N_PKG
    
    RENDERER -->|depends on| UI_PKG
    RENDERER -->|depends on| I18N_PKG
```

Sources: [package.json:1-45](), [apps/api/src/server.ts:1-311](), [pnpm-lock.yaml:15-570]()

## Monorepo Organization

VidBee uses pnpm workspaces to manage five applications and three shared packages under a single repository. The root `package.json` defines the workspace name `vidbee-workspace` [package.json:2]() and provides script delegation to individual applications.

**Workspace Dependency Resolution**

```mermaid
graph TB
    ROOT["vidbee-workspace<br/>(root)"]
    
    subgraph "Applications"
        DESKTOP[apps/desktop]
        API[apps/api]
        WEB[apps/web]
        DOCS[apps/docs]
        EXT[apps/extension]
    end
    
    subgraph "Shared Packages"
        CORE["packages/downloader-core<br/>(@vidbee/downloader-core)"]
        UI["packages/ui<br/>(@vidbee/ui)"]
        I18N["packages/i18n<br/>(@vidbee/i18n)"]
        DB["packages/db<br/>(@vidbee/db)"]
    end
    
    ROOT -->|manages| DESKTOP
    ROOT -->|manages| API
    ROOT -->|manages| WEB
    ROOT -->|manages| DOCS
    ROOT -->|manages| EXT
    
    DESKTOP -->|"workspace:*"| CORE
    DESKTOP -->|"workspace:*"| UI
    DESKTOP -->|"workspace:*"| I18N
    DESKTOP -->|"workspace:*"| DB
    
    API -->|"workspace:*"| CORE
    API -->|"workspace:*"| DB
    
    WEB -->|"workspace:*"| CORE
    WEB -->|"workspace:*"| UI
    WEB -->|"workspace:*"| I18N
```

The `workspace:*` protocol [pnpm-lock.yaml:15-570]() ensures that applications always use the local workspace versions of shared packages rather than published npm versions. This enables atomic updates across the monorepo when shared package APIs change.

Sources: [package.json:1-45](), [pnpm-lock.yaml:15-570]()

## Application Deployment Architectures

The following table describes each application's architecture and deployment model:

| Application | Framework Stack | Architecture Pattern | Runtime Environment | Build Artifacts |
|-------------|----------------|---------------------|---------------------|-----------------|
| **Desktop** (`apps/desktop`) | Electron + React + electron-vite | Multi-process (main/renderer/preload) | Native OS (Windows/macOS/Linux) | `.exe`, `.dmg`, `.AppImage`, `.deb`, `.rpm` |
| **API** (`apps/api`) | Fastify + oRPC + Drizzle ORM | HTTP server with SSE | Node.js / Docker | Docker image `ghcr.io/nexmoe/vidbee-api` |
| **Web** (`apps/web`) | TanStack Start + Vite | SSR client with RPC | Node.js / Docker | Docker image `ghcr.io/nexmoe/vidbee-web` |
| **Docs** (`apps/docs`) | Next.js + fumadocs | Static site generation | Static hosting | HTML/CSS/JS bundle |
| **Extension** (`apps/extension`) | WXT + React | Browser extension | Chrome/Firefox runtime | `.zip` package |

Sources: [package.json:1-45](), [README.md:66-117](), [apps/web/Dockerfile:1-28]()

## Shared Package Architecture

**Shared Business Logic and UI Components**

```mermaid
graph TB
    subgraph "Core Business Logic"
        DC["DownloaderCore Class<br/>(downloader-core.ts)"]
        CONTRACT["downloaderContract<br/>(contract.ts)<br/>oRPC API Definition"]
        YTDLP_WRAP["YtDlpWrapInstance<br/>yt-dlp-wrap-plus"]
        
        DC -->|uses| YTDLP_WRAP
        CONTRACT -->|defines API for| DC
    end
    
    subgraph "Database Layer"
        DB_SCHEMA["downloadHistoryTable<br/>subscriptionsTable<br/>(drizzle schemas)"]
        HISTORY_STORE["HistoryStore<br/>(apps/api)"]
        HISTORY_MGR["HistoryManager<br/>(apps/desktop)"]
        
        HISTORY_STORE -->|uses| DB_SCHEMA
        HISTORY_MGR -->|uses| DB_SCHEMA
    end
    
    subgraph "UI Layer"
        RADIX["Radix UI Primitives<br/>(18+ components)"]
        TAILWIND["Tailwind CSS v4<br/>Utility Classes"]
        CN["cn() utility<br/>(clsx + tailwind-merge)"]
        
        RADIX -->|styled with| TAILWIND
        RADIX -->|class merging via| CN
    end
    
    subgraph "Localization"
        I18N_CONFIG["i18next Configuration"]
        LOCALES["Locale Files<br/>(en.json, zh-CN.json)"]
        
        I18N_CONFIG -->|loads| LOCALES
    end
    
    DC -->|saves to| HISTORY_STORE
    DC -->|saves to| HISTORY_MGR
```

Sources: [packages/ui/package.json:1-48](), [pnpm-lock.yaml:479-610]()

## Desktop Application Multi-Process Architecture

The desktop application follows Electron's security model with three distinct processes:

**Electron Process Communication**

```mermaid
graph TB
    subgraph "Main Process (Node.js)"
        MAIN_ENTRY["src/main/index.ts<br/>Entry Point"]
        DC_INSTANCE["DownloaderCore Instance"]
        IPC_SERVICES["IPC Service Handlers<br/>(electron-ipc-decorator)"]
        ELECTRON_STORE["electron-store<br/>Configuration"]
        ELECTRON_LOG["electron-log<br/>Logging"]
        SQLITE["better-sqlite3<br/>Database"]
        
        MAIN_ENTRY --> DC_INSTANCE
        MAIN_ENTRY --> IPC_SERVICES
        MAIN_ENTRY --> ELECTRON_STORE
        MAIN_ENTRY --> ELECTRON_LOG
        DC_INSTANCE --> SQLITE
    end
    
    subgraph "Preload Script"
        PRELOAD["src/preload/index.ts<br/>Context Bridge"]
    end
    
    subgraph "Renderer Process (Chromium)"
        RENDERER_ENTRY["src/renderer/index.html"]
        REACT_APP["React Application<br/>React Router + Jotai"]
        UI_COMPONENTS["UI Components<br/>(@vidbee/ui)"]
        
        RENDERER_ENTRY --> REACT_APP
        REACT_APP --> UI_COMPONENTS
    end
    
    IPC_SERVICES <-->|"ipcMain/ipcRenderer"| PRELOAD
    PRELOAD <-->|"window.api (Context Bridge)"| REACT_APP
```

The preload script [apps/desktop/src/preload/index.ts]() uses Electron's `contextBridge` API to expose a secure `window.api` interface to the renderer process, preventing direct Node.js access from the untrusted renderer context.

Sources: [package.json:1-45](), [pnpm-lock.yaml:64-279]()

## Web Platform Client-Server Architecture

The web platform implements a type-safe RPC architecture using oRPC for client-server communication:

**API Server and Web Client Communication**

```mermaid
graph TB
    subgraph "Web Client (TanStack Start)"
        ROUTES["src/routes/<br/>File-based Routing"]
        ORPC_CLIENT["oRPC Client<br/>(@orpc/client)"]
        SSE_CLIENT["EventSource Connection<br/>GET /events"]
        
        ROUTES --> ORPC_CLIENT
        ROUTES --> SSE_CLIENT
    end
    
    subgraph "API Server (Fastify)"
        SERVER["src/server.ts<br/>createApiServer()"]
        RPC_HANDLER["RPCHandler<br/>POST /rpc/*"]
        SSE_HUB["SseHub<br/>GET /events"]
        IMAGE_PROXY["Image Proxy<br/>GET /images/proxy"]
        OPENAPI["OpenAPIHandler<br/>GET /docs, /openapi.json"]
        
        SERVER --> RPC_HANDLER
        SERVER --> SSE_HUB
        SERVER --> IMAGE_PROXY
        SERVER --> OPENAPI
    end
    
    subgraph "Shared Contract"
        CONTRACT_DEF["downloaderContract<br/>(packages/downloader-core)"]
    end
    
    subgraph "API Business Logic"
        RPC_ROUTER["rpcRouter<br/>(src/lib/rpc-router.ts)"]
        DC_API["downloaderCore Instance"]
        HISTORY_STORE_API["HistoryStore<br/>(src/lib/history-store.ts)"]
        SETTINGS_STORE["WebSettingsStore"]
        
        RPC_HANDLER --> RPC_ROUTER
        RPC_ROUTER --> DC_API
        RPC_ROUTER --> HISTORY_STORE_API
        RPC_ROUTER --> SETTINGS_STORE
        
        DC_API -->|emits events| SSE_HUB
    end
    
    ORPC_CLIENT -->|"HTTP POST"| RPC_HANDLER
    SSE_CLIENT -->|"HTTP GET (streaming)"| SSE_HUB
    
    ORPC_CLIENT -.->|implements| CONTRACT_DEF
    RPC_ROUTER -.->|implements| CONTRACT_DEF
```

The `downloaderContract` [packages/downloader-core/src/contract.ts]() defines the API surface using Zod schemas and oRPC, ensuring type safety between the client and server. When the API's `downloaderCore` instance emits events (e.g., `task-updated`), the `SseHub` [apps/api/src/lib/sse.ts]() broadcasts them to all connected web clients via Server-Sent Events [apps/api/src/server.ts:140-147]().

Sources: [apps/api/src/server.ts:1-311](), [apps/web/package.json:1-59]()

## Build and Deployment Pipeline

**CI/CD Workflow Architecture**

```mermaid
graph TB
    subgraph "Triggers"
        PR[Pull Request]
        TAG[Git Tag v*.*.*]
        MANUAL[Manual Dispatch]
    end
    
    subgraph "GitHub Actions Workflows"
        CI["ci.yml<br/>PR Validation"]
        BUILD["build.yml<br/>Reusable Multi-Platform Build"]
        RELEASE["release.yml<br/>Desktop Release"]
        EXT_PUBLISH["extension-publish.yml<br/>Chrome Web Store"]
    end
    
    subgraph "Build Matrix (build.yml)"
        WIN[Windows Build<br/>windows-latest]
        MAC[macOS Build<br/>macos-latest<br/>Code Signing + Notarization]
        LINUX[Linux Build<br/>ubuntu-latest]
    end
    
    subgraph "Build Outputs"
        WIN_DIST[".exe, .zip"]
        MAC_DIST[".dmg (notarized)"]
        LINUX_DIST[".AppImage, .deb, .rpm"]
        DOCKER[Docker Images<br/>ghcr.io/nexmoe/vidbee-*]
        EXT_ZIP[Extension .zip]
    end
    
    subgraph "External Binaries"
        YTDLP_BIN[yt-dlp Binary<br/>Downloaded + Bundled]
        FFMPEG_BIN[ffmpeg/ffprobe<br/>Platform-Specific]
    end
    
    PR --> CI
    CI -->|uses| BUILD
    TAG --> RELEASE
    MANUAL --> RELEASE
    RELEASE -->|uses| BUILD
    
    BUILD --> WIN
    BUILD --> MAC
    BUILD --> LINUX
    
    WIN --> WIN_DIST
    MAC --> MAC_DIST
    LINUX --> LINUX_DIST
    
    BUILD --> DOCKER
    
    WIN -->|bundles| YTDLP_BIN
    WIN -->|bundles| FFMPEG_BIN
    MAC -->|bundles universal binaries| YTDLP_BIN
    MAC -->|bundles universal binaries| FFMPEG_BIN
    LINUX -->|bundles| YTDLP_BIN
    LINUX -->|bundles| FFMPEG_BIN
    
    TAG --> EXT_PUBLISH
    EXT_PUBLISH --> EXT_ZIP
```

The build system uses a matrix strategy to build desktop applications in parallel for Windows, macOS, and Linux. macOS builds include code signing with P12 certificates and Apple notarization using `xcrun notarytool`. External binaries (`yt-dlp`, `ffmpeg`) are downloaded during the build process and bundled into platform-specific distributables.

Sources: [package.json:1-45](), [README.md:83-123]()

## Navigation to Child Pages

For detailed information about specific aspects of the project structure:

- **[Monorepo Architecture](#2.1)**: In-depth coverage of pnpm workspace configuration, dependency management, and monorepo patterns
- **[Desktop Application Structure](#2.2)**: Detailed architecture of the Electron application, process model, and component organization
- **[Documentation Site](#2.3)**: Structure and deployment of the static documentation site
- **[Browser Extension](#2.4)**: Overview of the browser extension implementation and capabilities

---

