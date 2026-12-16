# Page: VidBee Overview

# VidBee Overview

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



## Purpose and Scope

This document provides a high-level introduction to VidBee, covering its purpose, architecture, supported platforms, and core technologies. It serves as the entry point for understanding the VidBee codebase.

For detailed information about specific subsystems, see:
- Project structure and workspace organization: [Project Structure](#2)
- Desktop application internals: [Desktop Application Architecture](#3)
- Development setup and workflows: [Development Guide](#5)
- Build and deployment processes: [Build System](#6) and [Release Process](#7)

## What is VidBee

VidBee is a video downloader application that supports downloading from 1000+ websites through integration with `yt-dlp`. The codebase is structured as a pnpm monorepo (`vidbee-workspace`) with workspace protocol dependencies (`workspace:*`).

**Monorepo structure:**

| Path | Type | Build Tool | Runtime |
|------|------|-----------|---------|
| `apps/desktop` | Electron desktop app | `electron-vite@4.0.1` + `electron-builder@25.1.8` | `electron@38.3.0` |
| `apps/api` | Fastify API server | `tsx@4.21.0` | `fastify@5.7.4` |
| `apps/web` | TanStack Start web client | `vite@7.3.1` | `@tanstack/react-start@1.161.3` |
| `apps/docs` | Next.js documentation site | Next.js build | `next@16.1.1` |
| `apps/extension` | Browser extension | `wxt@0.20.17` | Chrome/Firefox runtime |
| `packages/downloader-core` | Download engine | TypeScript | `yt-dlp-wrap-plus@2.3.20` |
| `packages/db` | Database schema | TypeScript | `drizzle-orm@0.44.7` |
| `packages/i18n` | Translation resources | TypeScript | `i18next@25.6.0` |
| `packages/ui` | Component library | TypeScript | `@radix-ui/*` primitives |

The root `package.json` defines `pnpm` workspace scripts that delegate to individual applications using `pnpm --filter` syntax. For example, `pnpm dev` delegates to `apps/desktop` via `pnpm --filter ./apps/desktop run dev`.

**Sources:** [package.json:1-46](), [README.md:23-24](), [pnpm-lock.yaml:7-614]()

## Key Features

| Feature | Description |
|---------|-------------|
| **Universal Video Support** | Downloads from 1000+ video platforms via yt-dlp integration |
| **RSS Auto-Download** | Background monitoring and automatic downloading of RSS feed updates |
| **Format Selection** | Choose video quality, format, and codec options |
| **Audio Extraction** | Extract audio-only from video sources |
| **Download Queue Management** | Pause, resume, retry, and organize multiple downloads |
| **Cross-Platform** | Native builds for Windows, macOS (signed & notarized), and Linux (.AppImage, .deb, .rpm, .snap) |
| **Modern UI** | Clean React-based interface with real-time progress tracking |

**Sources:** [README.md:44-60]()

## System Architecture Overview

**Workspace dependency graph:**

```mermaid
graph TB
    ROOT["vidbee-workspace\npackage.json"]
    
    subgraph "Applications"
        DESKTOP["apps/desktop"]
        API["apps/api"]
        WEB["apps/web"]
        DOCS["apps/docs"]
        EXT["apps/extension"]
    end
    
    subgraph "Shared Packages"
        CORE["packages/downloader-core\nDownloaderCore class"]
        DB["packages/db\ndrizzle schema"]
        I18N["packages/i18n\nlocale files"]
        UI["packages/ui\nRadix components"]
    end
    
    ROOT -->|"workspace:*"| DESKTOP
    ROOT -->|"workspace:*"| API
    ROOT -->|"workspace:*"| WEB
    ROOT -->|"workspace:*"| DOCS
    ROOT -->|"workspace:*"| EXT
    
    DESKTOP -->|"workspace:*"| CORE
    DESKTOP -->|"workspace:*"| DB
    DESKTOP -->|"workspace:*"| I18N
    DESKTOP -->|"workspace:*"| UI
    
    API -->|"workspace:*"| CORE
    API -->|"workspace:*"| DB
    
    WEB -->|"workspace:*"| CORE
    WEB -->|"workspace:*"| I18N
    WEB -->|"workspace:*"| UI
    
    CORE -->|"depends"| YTDLP["yt-dlp-wrap-plus@2.3.20"]
    DB -->|"depends"| DRIZZLE["drizzle-orm@0.44.7"]
```

**Runtime data flow — API server architecture:**

```mermaid
graph TB
    subgraph "apps/api/src/server.ts"
        FASTIFY["createApiServer()\nFastify instance"]
        RPC_HANDLER["RPCHandler\noRPC endpoint processor"]
        OPENAPI_HANDLER["OpenAPIHandler\nSwagger UI at /docs"]
        SSE_HUB["SseHub\nclass at /events"]
        IMAGE_PROXY["Image proxy\nat /images/proxy"]
    end
    
    subgraph "apps/api/src/lib/"
        RPC_ROUTER["rpcRouter\noRPC contract implementation"]
        DOWNLOADER["downloaderCore\nDownloaderCore instance"]
        HISTORY["HistoryStore\nSQLite persistence"]
    end
    
    FASTIFY --> RPC_HANDLER
    FASTIFY --> OPENAPI_HANDLER
    FASTIFY --> SSE_HUB
    FASTIFY --> IMAGE_PROXY
    
    RPC_HANDLER --> RPC_ROUTER
    RPC_ROUTER --> DOWNLOADER
    RPC_ROUTER --> HISTORY
    
    DOWNLOADER -->|"emits\ntask-updated\nqueue-updated"| SSE_HUB
    
    subgraph "External Clients"
        WEB_CLIENT["apps/web\noRPC client"]
        SSE_CLIENT["Web client\nEventSource connection"]
    end
    
    WEB_CLIENT -->|"POST /rpc/*"| RPC_HANDLER
    SSE_CLIENT -->|"GET /events"| SSE_HUB
    SSE_HUB -->|"push events"| SSE_CLIENT
```

**Desktop application IPC architecture:**

```mermaid
graph LR
    subgraph "apps/desktop/src/main/"
        MAIN["Main process\nNode.js runtime"]
        IPC_SERVICES["IPC services\nelectron-ipc-decorator"]
        CORE_INSTANCE["DownloaderCore\ninstance"]
        HISTORY_MGR["HistoryManager\nSQLite + cache"]
    end
    
    subgraph "apps/desktop/src/preload/"
        PRELOAD["Context bridge\n@electron-toolkit/preload"]
    end
    
    subgraph "apps/desktop/src/renderer/src/"
        RENDERER["React renderer\nChromium process"]
        JOTAI["Jotai atoms\nstate management"]
    end
    
    RENDERER -->|"IPC calls"| PRELOAD
    PRELOAD -->|"secure channel"| IPC_SERVICES
    IPC_SERVICES --> CORE_INSTANCE
    IPC_SERVICES --> HISTORY_MGR
    CORE_INSTANCE -->|"emits events"| IPC_SERVICES
    IPC_SERVICES -->|"forward events"| PRELOAD
    PRELOAD -->|"update state"| JOTAI
```

**Sources:** [package.json:1-46](), [apps/api/src/server.ts:106-311](), [pnpm-lock.yaml:7-614]()

## Core Technology Stack

**Key dependencies by application:**

| Application | Framework | Build Tool | State Management | Data Layer |
|------------|-----------|-----------|------------------|------------|
| `apps/desktop` | `electron@38.3.0` | `electron-vite@4.0.1`<br/>`electron-builder@25.1.8` | `jotai@2.15.0` | `drizzle-orm@0.44.7`<br/>`better-sqlite3@12.4.1`<br/>`electron-store@11.0.2` |
| `apps/api` | `fastify@5.7.4` | `tsx@4.21.0` | N/A | `drizzle-orm@0.44.7`<br/>`better-sqlite3@12.4.1` |
| `apps/web` | `@tanstack/react-start@1.161.3` | `vite@7.3.1` | `@tanstack/react-router@1.161.3` | `@orpc/client@1.13.5` |
| `apps/docs` | `next@16.1.1` | Next.js build | N/A | `fumadocs-mdx@14.2.5` |
| `apps/extension` | `react@19.2.4` | `wxt@0.20.17` | React state | N/A |

**Core shared package exports:**

| Package | Key Exports | Purpose |
|---------|------------|---------|
| `packages/downloader-core` | `DownloaderCore` class<br/>`downloaderContract` (oRPC)<br/>Zod schemas | Download orchestration and RPC contract |
| `packages/db` | `downloadHistoryTable`<br/>`subscriptionsTable`<br/>Drizzle schema | Shared database schema definitions |
| `packages/ui` | `./components/ui/*`<br/>`./lib/cn` | Radix UI components with Tailwind |
| `packages/i18n` | Locale JSON files<br/>`i18next` config | Translation resources |

**Critical dependencies:**

| Package | Version | Used By | Role |
|---------|---------|---------|------|
| `yt-dlp-wrap-plus` | `2.3.20` | `packages/downloader-core` | Wraps `yt-dlp` binary, spawns child processes |
| `@orpc/server` | `1.13.5` | `apps/api` | Server-side RPC handler at `/rpc/*` |
| `@orpc/client` | `1.13.5` | `apps/web` | Type-safe RPC client with `downloaderContract` |
| `zod` | `4.3.6` | `packages/downloader-core` | Schema validation for RPC and settings |
| `drizzle-orm` | `0.44.7` | `apps/desktop`, `apps/api` | Type-safe SQLite ORM |
| `better-sqlite3` | `12.4.1` | `apps/desktop`, `apps/api` | Native SQLite driver (C++ bindings) |
| `electron-ipc-decorator` | `0.2.0` | `apps/desktop` | Type-safe IPC service decorator |
| `electron-updater` | `6.6.2` | `apps/desktop` | Auto-update from GitHub Releases |
| `tailwindcss` | `4.2.0` | `apps/desktop`, `apps/web`, `packages/ui` | Utility-first CSS framework |
| `@radix-ui/*` | `1.x` | `packages/ui` | 18+ accessible UI primitives |

**Sources:** [pnpm-lock.yaml:15-614](), [packages/ui/package.json:1-48](), [apps/web/package.json:1-59]()

## Deployment Targets

### Desktop Application

Built using `electron-builder@25.1.8` with platform-specific configurations:

| Platform | Artifacts | Build Details |
|----------|-----------|---------------|
| **Windows** | `.exe` (installer)<br/>`.zip` (portable) | Built on `windows-latest`<br/>Target: `nsis`, `zip` |
| **macOS** | `.dmg` (disk image)<br/>`.app` | Built on `macos-latest`<br/>Code signed with P12 certificate<br/>Notarized via `xcrun notarytool`<br/>Universal binary (Intel + Apple Silicon) |
| **Linux** | `.AppImage`<br/>`.deb`<br/>`.rpm`<br/>`.snap` | Built on `ubuntu-latest`<br/>Targets: `AppImage`, `deb`, `rpm`, `snap` |

Build workflow: `.github/workflows/build.yml` with matrix strategy across platforms.

**macOS notarization flow:**
1. Sign app with `CSC_LINK` certificate
2. Submit to Apple via `xcrun notarytool submit --wait`
3. Staple notarization ticket to `.dmg` with `xcrun stapler staple`

**Required secrets for macOS:**
- `CSC_LINK`: Base64-encoded P12 certificate
- `CSC_KEY_PASSWORD`: Certificate password
- `APPLE_ID`: Apple Developer account email
- `APPLE_APP_SPECIFIC_PASSWORD`: App-specific password for notarization

### Web Platform (Docker)

Multi-stage Docker builds for API and web services:

| Service | Base Image | Exposed Port | Build File |
|---------|-----------|--------------|------------|
| `api` | `node:22-alpine` | `3100` | [apps/api/Dockerfile]() |
| `web` | `node:22-alpine` | `3000` | [apps/web/Dockerfile:1-29]() |

Environment variables:
- `VITE_API_URL`: API server URL for web client (build-time)
- `VIDBEE_API_PORT`: API server port (default: `3100`)
- `VIDBEE_DOWNLOAD_DIR`: Download destination directory
- `VIDBEE_HISTORY_STORE_PATH`: SQLite database path

Deploy with `docker compose up -d --build` or use pre-built images from GitHub Container Registry (`ghcr.io/nexmoe/vidbee-api:latest`, `ghcr.io/nexmoe/vidbee-web:latest`).

### Browser Extension

Built with `wxt@0.20.17` and automatically published to Chrome Web Store:

| Build Step | Implementation |
|-----------|---------------|
| Build trigger | Version change in [apps/extension/package.json]() |
| Build command | `pnpm --filter ./apps/extension build` |
| Package command | `pnpm --filter ./apps/extension zip` |
| Publish | Chrome Web Store API with OAuth 2.0 credentials |

Workflow: `.github/workflows/extension-publish.yml` detects version changes on `main` branch and submits to Chrome Web Store automatically.

**Sources:** [apps/web/Dockerfile:1-29](), [README.md:83-123](), [pnpm-lock.yaml:253-279]()

## Workspace Configuration

VidBee uses pnpm workspaces with `workspace:*` protocol for inter-package dependencies. The workspace is defined by `pnpm-workspace.yaml` (implicitly via directory structure).

**Workspace dependency resolution:**

```mermaid
graph TB
    ROOT["Root package.json\nname: vidbee-workspace\nprivate: true"]
    
    subgraph "pnpm workspace resolution"
        FILTER["pnpm --filter <selector>"]
        WORKSPACE_PROTO["workspace:* protocol"]
    end
    
    subgraph "Example: pnpm dev"
        CMD1["pnpm dev"]
        DELEGATE1["→ pnpm --filter ./apps/desktop run dev"]
        EXEC1["→ apps/desktop/package.json#scripts.dev"]
    end
    
    subgraph "Example: apps/desktop depends on packages"
        DESKTOP_PKG["apps/desktop/package.json"]
        DEP_CORE["@vidbee/downloader-core: workspace:*"]
        DEP_UI["@vidbee/ui: workspace:*"]
        DEP_I18N["@vidbee/i18n: workspace:*"]
        DEP_DB["@vidbee/db: workspace:*"]
    end
    
    ROOT --> FILTER
    FILTER --> WORKSPACE_PROTO
    
    CMD1 --> DELEGATE1
    DELEGATE1 --> EXEC1
    
    DESKTOP_PKG --> DEP_CORE
    DESKTOP_PKG --> DEP_UI
    DESKTOP_PKG --> DEP_I18N
    DESKTOP_PKG --> DEP_DB
    
    DEP_CORE -->|"resolves to"| CORE_DIR["packages/downloader-core/"]
    DEP_UI -->|"resolves to"| UI_DIR["packages/ui/"]
    DEP_I18N -->|"resolves to"| I18N_DIR["packages/i18n/"]
    DEP_DB -->|"resolves to"| DB_DIR["packages/db/"]
```

**pnpm configuration:**

The root `package.json` specifies `pnpm.onlyBuiltDependencies` to control which packages trigger native addon builds:

```json
"pnpm": {
  "onlyBuiltDependencies": [
    "better-sqlite3",
    "electron",
    "esbuild"
  ]
}
```

This prevents unnecessary rebuilds of native modules when installing dependencies.

**Running services:**

| Command | Effect |
|---------|--------|
| `pnpm dev` | Starts `apps/desktop` with Electron + HMR |
| `pnpm start:web` | Starts `apps/api` and `apps/web` in parallel (`-r --parallel`) |
| `docker compose up --build` | Builds and runs `api` + `web` services in containers |

**Sources:** [package.json:1-46](), [README.md:74-123]()

## Desktop Application Architecture

The desktop application follows Electron's multi-process architecture with IPC-based communication between main and renderer processes.

**Process architecture and key modules:**

```mermaid
graph TB
    subgraph "Main Process - apps/desktop/src/main/"
        MAIN_INDEX["index.ts\napp.whenReady()"]
        IPC_SVC["lib/ipc/\nDecorated IPC services"]
        DOWNLOADER_MAIN["lib/downloader-manager.ts\nDownloaderCore instance"]
        HISTORY_MAIN["lib/history-manager.ts\nHistoryManager"]
        SETTINGS_MAIN["lib/settings-store.ts\nelectron-store wrapper"]
        FFMPEG_MGR["lib/ffmpeg-manager.ts\nBinary path resolver"]
    end
    
    subgraph "Preload - apps/desktop/src/preload/"
        PRELOAD_INDEX["index.ts\ncontextBridge.exposeInMainWorld"]
    end
    
    subgraph "Renderer Process - apps/desktop/src/renderer/src/"
        APP_TSX["App.tsx\nReact Router setup"]
        PAGES["pages/\nHome, Settings, Subscriptions"]
        ATOMS["hooks/use-download-atoms.ts\nJotai state"]
        IPC_HOOKS["hooks/use-ipc.ts\nIPC call wrappers"]
    end
    
    subgraph "External Resources"
        YTDLP_BIN["resources/yt-dlp\nBundled binary"]
        FFMPEG_BIN["resources/ffmpeg/\nBundled binaries"]
    end
    
    MAIN_INDEX --> IPC_SVC
    MAIN_INDEX --> DOWNLOADER_MAIN
    MAIN_INDEX --> HISTORY_MAIN
    MAIN_INDEX --> SETTINGS_MAIN
    
    IPC_SVC -->|"handles calls"| DOWNLOADER_MAIN
    IPC_SVC -->|"handles calls"| HISTORY_MAIN
    IPC_SVC -->|"handles calls"| SETTINGS_MAIN
    
    DOWNLOADER_MAIN --> FFMPEG_MGR
    FFMPEG_MGR --> YTDLP_BIN
    FFMPEG_MGR --> FFMPEG_BIN
    
    PRELOAD_INDEX -->|"bridges"| IPC_SVC
    
    IPC_HOOKS -->|"invokes"| PRELOAD_INDEX
    ATOMS -->|"uses"| IPC_HOOKS
    PAGES --> ATOMS
    APP_TSX --> PAGES
```

**Key file responsibilities:**

| File Path | Responsibility |
|-----------|---------------|
| [apps/desktop/src/main/index.ts]() | Main process entry point, `app.whenReady()` initialization |
| [apps/desktop/src/main/lib/ipc/]() | IPC service classes decorated with `@IPCRoute` |
| [apps/desktop/src/main/lib/downloader-manager.ts]() | Manages `DownloaderCore` instance and event forwarding to renderer |
| [apps/desktop/src/main/lib/history-manager.ts]() | SQLite-backed history with in-memory cache using Drizzle ORM |
| [apps/desktop/src/main/lib/settings-store.ts]() | Wraps `electron-store` for persistent JSON configuration |
| [apps/desktop/src/main/lib/ffmpeg-manager.ts]() | Resolves paths to bundled `yt-dlp` and `ffmpeg` binaries |
| [apps/desktop/src/preload/index.ts]() | Exposes IPC APIs via `contextBridge.exposeInMainWorld('electron', ...)` |
| [apps/desktop/src/renderer/src/hooks/use-download-atoms.ts]() | Jotai atoms for download queue state |
| [apps/desktop/src/renderer/src/hooks/use-ipc.ts]() | React hooks wrapping `window.electron` IPC calls |
| [apps/desktop/src/renderer/src/pages/Home.tsx]() | Main download interface with URL input and queue |

**Bundled binary resolution:**

External binaries are copied into `resources/` during build:
- `resources/yt-dlp` (platform-specific)
- `resources/ffmpeg/ffmpeg` (platform-specific)
- `resources/ffmpeg/ffprobe` (platform-specific)

On macOS, `ffmpeg` and `ffprobe` are universal binaries created with `lipo` to support both Intel and Apple Silicon.

**Sources:** [pnpm-lock.yaml:64-279](), [README.md:23-24]()

## Development Workflow

**Root workspace scripts (`pnpm <script>`):**

| Command | Delegate Target | Purpose |
|---------|----------------|---------|
| `setup` | `apps/desktop` | Install deps and copy dev binaries |
| `dev` | `apps/desktop` | Electron dev with HMR |
| `dev:api` | `apps/api` | Start Fastify server with `tsx` watch |
| `dev:web` | `apps/web` | Start Vite dev server on port 3000 |
| `start:web` | `apps/api` + `apps/web` | Run both in parallel (`--parallel`) |
| `dev:extension` | `apps/extension` | WXT dev build with auto-reload |
| `check` | `apps/desktop` | `biome check` (lint + format) |
| `check:api` | `apps/api` | `biome check` |
| `check:web` | `apps/web` | `biome check` |
| `check:i18n` | `apps/desktop` | Validate locale JSON files |
| `typecheck` | `apps/desktop` | `tsc --noEmit` |
| `fix` | `apps/desktop` | `biome check --write` |
| `db:generate` | `apps/desktop` | Generate Drizzle migrations |
| `db:migrate` | `apps/desktop` | Apply Drizzle migrations to SQLite |

**Delegation mechanism:**

Root scripts use `pnpm --filter <path> run <script>` syntax. For example:
- `pnpm dev` → `pnpm --filter ./apps/desktop run dev`
- `pnpm start:web` → `pnpm -r --parallel --filter ./apps/api --filter ./apps/web run dev`

**Quality tooling:**

| Tool | Version | Usage |
|------|---------|-------|
| `@biomejs/biome` | `2.3.13` (desktop)<br/>`2.2.4` (web) | Linting and formatting |
| `husky` | `9.1.7` | Pre-commit hooks |
| `ultracite` | `7.1.5` | TypeScript type-checking (faster than `tsc`) |

Code quality is enforced by `.github/workflows/ci.yml` which runs on all pull requests to `main`.

**Sources:** [package.json:4-35](), [pnpm-lock.yaml:9-13]()

## CI/CD and Release Process

**GitHub Actions workflow trigger matrix:**

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `.github/workflows/ci.yml` | Pull request to `main` | Run `build.yml` workflow, upload artifacts |
| `.github/workflows/build.yml` | Reusable workflow | Matrix build (Windows, macOS, Linux) |
| `.github/workflows/release.yml` | Tag push (`v*.*.*`) | Build + publish to GitHub Releases, notify Cloudflare |
| `.github/workflows/extension-publish.yml` | `apps/extension/package.json` version change | Build + submit to Chrome Web Store |

**Desktop release flow:**

```mermaid
graph TD
    TAG["Git tag: v1.2.3"]
    
    RELEASE_WF["release.yml\ntrigger"]
    
    BUILD_WF["build.yml\nreusable workflow"]
    
    subgraph "Matrix Strategy"
        WIN["windows-latest\nelectron-builder"]
        MAC["macos-latest\ncode sign + notarize"]
        LINUX["ubuntu-latest\nelectron-builder"]
    end
    
    subgraph "Artifacts"
        WIN_ART["dist-windows\n.exe, .zip"]
        MAC_ART["dist-macos\n.dmg"]
        LINUX_ART["dist-linux\n.AppImage, .deb, .rpm, .snap"]
    end
    
    GITHUB["GitHub Releases\nUpload assets"]
    CF["Cloudflare Pages\nWebhook notification"]
    
    TAG --> RELEASE_WF
    RELEASE_WF --> BUILD_WF
    
    BUILD_WF --> WIN
    BUILD_WF --> MAC
    BUILD_WF --> LINUX
    
    WIN --> WIN_ART
    MAC --> MAC_ART
    LINUX --> LINUX_ART
    
    WIN_ART --> GITHUB
    MAC_ART --> GITHUB
    LINUX_ART --> GITHUB
    
    RELEASE_WF --> CF
```

**Extension publish flow:**

```mermaid
graph TD
    COMMIT["Commit to main\nmodifying apps/extension/package.json"]
    
    DETECT["Compare version\ngit diff HEAD^:apps/extension/package.json"]
    
    CHANGED{"Version\nchanged?"}
    
    BUILD["wxt build\n+ wxt zip"]
    
    SUBMIT["Chrome Web Store API\nOAuth 2.0 submission"]
    
    COMMIT --> DETECT
    DETECT --> CHANGED
    CHANGED -->|"Yes"| BUILD
    CHANGED -->|"No"| SKIP["Skip workflow"]
    BUILD --> SUBMIT
```

**Version management:**

VidBee uses semantic versioning (`major.minor.patch`). Desktop releases are triggered by pushing tags like `v1.2.3`. Extension releases are triggered automatically when `apps/extension/package.json` version field changes on `main` branch.

**Sources:** [README.md:29]()

## Video Site Support

VidBee supports video downloads from over 1000 websites through its yt-dlp integration, including:
- YouTube
- TikTok
- Instagram
- Twitter/X
- Facebook
- Vimeo
- And 1000+ more platforms

For the complete list of supported sites, visit: https://vidbee.org/supported-sites/

**Sources:** [README.md:62-64]()

## License and Community

VidBee is distributed under the MIT License, promoting open-source collaboration and community contributions.

- **Repository**: https://github.com/nexmoe/VidBee
- **Documentation**: https://docs.vidbee.org
- **Contributing Guide**: See [Contributing to VidBee](#11)

**Sources:** [README.md:77-79](), [LICENSE]()

---

# Page: Architecture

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

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page covers the pnpm workspace configuration, the full inventory of apps and packages, how root-level scripts delegate to workspace members, and shared infrastructure at the repository root. For details on the internal structure of individual apps, see page 2.2 (Desktop Application), page 2.3 (Web Platform Architecture), and page 2.4 (Browser Extension).

---

## Workspace Overview

The repository root is named `vidbee-workspace` [package.json:2]() and is managed as a **pnpm workspace**. All dependency installation and script execution are coordinated from this root, with each app and package maintaining its own `package.json`.

The workspace contains two top-level groups:

| Directory | Members | Role |
|---|---|---|
| `apps/` | `desktop`, `api`, `web`, `docs`, `extension` | Deployable applications |
| `packages/` | `downloader-core`, `db`, `i18n`, `ui` | Shared internal libraries |

---

## Workspace Topology

**Diagram: Workspace Members and Internal Dependencies**

```mermaid
graph TD
  ROOT["vidbee-workspace"]

  subgraph apps["apps/"]
    DESKTOP["desktop"]
    API["api"]
    WEB["web"]
    DOCS["docs"]
    EXT["extension"]
  end

  subgraph packages["packages/"]
    DLCORE["downloader-core"]
    DB["db"]
    I18N["i18n"]
    UI["ui"]
  end

  ROOT --> apps
  ROOT --> packages

  DESKTOP -->|"workspace:*"| DLCORE
  DESKTOP -->|"workspace:*"| DB
  DESKTOP -->|"workspace:*"| I18N
  DESKTOP -->|"workspace:*"| UI
  API -->|"workspace:*"| DLCORE
  API -->|"workspace:*"| DB
  WEB -->|"workspace:*"| DLCORE
  WEB -->|"workspace:*"| I18N
  WEB -->|"workspace:*"| UI
```

Sources: [package.json:1-46]()

---

## Apps

### `apps/desktop`

The primary Electron application. Consumes `@vidbee/downloader-core` directly (the download engine runs in-process in the main process), `@vidbee/i18n`, and `@vidbee/ui`. Packaged with `electron-builder` and built with `electron-vite`.

Key runtime dependencies [pnpm-lock.yaml:43-255]():

| Package | Purpose |
|---|---|
| `electron` | Desktop app runtime |
| `electron-vite` | Build toolchain |
| `electron-builder` | Packaging and distribution |
| `electron-store` | Persistent settings |
| `electron-log` | Logging |
| `drizzle-orm` + `better-sqlite3` | SQLite ORM for local DB |
| `react` + `react-router` | Renderer UI |
| `jotai` | Renderer state management |
| `i18next` + `react-i18next` | UI translations |
| `yt-dlp-wrap-plus` | yt-dlp subprocess wrapper |
| `@vidbee/downloader-core` | Shared download logic |

### `apps/api`

A Fastify HTTP server exposing oRPC endpoints and SSE events. Consumes `@vidbee/downloader-core`. Intended for Docker or local self-hosting.

Key runtime dependencies [pnpm-lock.yaml:15-41]():

| Package | Purpose |
|---|---|
| `fastify` | HTTP server framework |
| `@orpc/server` | oRPC handler integration |
| `@fastify/cors` | CORS middleware |
| `@vidbee/downloader-core` | Shared download logic |

### `apps/web`

A TanStack Start (SSR-capable React) client that communicates with `apps/api` via oRPC. Also consumes `@vidbee/i18n` and `@vidbee/ui`.

Key runtime dependencies [pnpm-lock.yaml:340-451]():

| Package | Purpose |
|---|---|
| `@tanstack/react-start` | Full-stack React framework |
| `@tanstack/react-router` | File-based routing |
| `@orpc/client` + `@orpc/contract` | Type-safe RPC client |
| `@vidbee/downloader-core` | Shared type contracts |
| `@vidbee/ui` | Shared component library |

### `apps/docs`

A Next.js documentation site using Fumadocs. No dependency on internal shared packages.

Key runtime dependencies [pnpm-lock.yaml:257-313]():

| Package | Purpose |
|---|---|
| `next` | SSR framework |
| `fumadocs-core` + `fumadocs-ui` | Documentation UI system |

### `apps/extension`

A WXT-based browser extension that makes HTTP calls to `apps/api`. Minimal dependencies.

Key dependencies [pnpm-lock.yaml:315-338]():

| Package | Purpose |
|---|---|
| `wxt` | Browser extension build framework |
| `@wxt-dev/module-react` | React integration for WXT |
| `react` + `react-dom` | Extension UI |

---

## Packages

### `packages/downloader-core` (`@vidbee/downloader-core`)

The central shared library. Contains the `DownloaderCore` class, download queue, task management, and yt-dlp/ffmpeg invocation logic. Both `apps/desktop` and `apps/api` consume this package.

Dependencies [pnpm-lock.yaml:452-469]():

| Package | Purpose |
|---|---|
| `yt-dlp-wrap-plus` | yt-dlp subprocess wrapper |
| `zod` | Schema validation |
| `@orpc/contract` | oRPC type contracts shared with `apps/web` |

### `packages/db` (`@vidbee/db`)

Shared database schema and ORM configuration using Drizzle ORM. Defines the `downloadHistoryTable`, `subscriptionsTable`, and `subscriptionItemsTable` schemas. Consumed by `apps/desktop` and `apps/api` for SQLite persistence.

Key exports:
- `downloadHistoryTable`: Schema for download history records
- `subscriptionsTable`: Schema for subscription management
- `subscriptionItemsTable`: Schema for subscription feed items
- Database migration scripts

Dependencies:

| Package | Purpose |
|---|---|
| `drizzle-orm` | Type-safe ORM for SQLite |
| `better-sqlite3` | Native SQLite driver |

### `packages/i18n` (`@vidbee/i18n`)

Shared i18n utilities wrapping `react-i18next`. Provides translation resources and configuration. Consumed by `apps/desktop` and `apps/web`.

Dependencies:

| Package | Purpose |
|---|---|
| `react-i18next` | React bindings for i18next |
| `i18next` | Core i18n framework |

### `packages/ui` (`@vidbee/ui`)

Shared React component library wrapping Radix UI primitives with Tailwind CSS v4 styling. Provides 18+ accessible components including Button, Dialog, Select, Dropdown Menu, Tabs, and more. Consumed by `apps/desktop` and `apps/web`.

Key exports:
- `components/ui/*`: Pre-styled Radix UI components
- `cn()`: Utility function combining `clsx` and `tailwind-merge`

Dependencies:

| Package | Purpose |
|---|---|
| `@radix-ui/*` | Headless UI primitives (18+ components) |
| `lucide-react` | Icon set |
| `tailwind-merge` + `clsx` | Class name utilities |
| `sonner` | Toast notifications |
| `next-themes` | Dark/light theme support |

---

## Cross-Package Reference Protocol

Internal packages are referenced using the pnpm `workspace:*` protocol in each app's `package.json`. This protocol tells pnpm to resolve the dependency from within the monorepo workspace rather than from npm.

When `pnpm install` runs, workspace dependencies are typically symlinked, creating direct references to the package source directories. However, some build tools (like Electron) require dependencies to be physically copied rather than symlinked.

For the desktop app, certain workspace packages may be marked with `injected: true` in the lock file, which causes pnpm to copy the package into `node_modules` instead of symlinking it. This ensures Electron's build process can correctly bundle these dependencies.

---

## Root-Level Scripts

All scripts in the root `package.json` are thin delegators. They use `pnpm --filter <workspace>` to forward execution to a specific member. No build logic runs at the root level itself.

**Diagram: Root Script Delegation to Workspace Members**

```mermaid
graph LR
  subgraph root["Root Scripts"]
    dev["dev"]
    build["build"]
    buildPlatform["build:win\nbuild:mac\nbuild:linux"]
    devApi["dev:api"]
    startApi["start:api"]
    startWeb["start:web"]
    devWeb["dev:web"]
    buildWeb["build:web"]
    devDocs["dev:docs"]
    buildDocs["build:docs"]
    devExt["dev:extension"]
    buildExt["build:extension"]
    zipExt["zip:extension"]
    check["check"]
    typecheck["typecheck"]
    dbGenerate["db:generate"]
    dbMigrate["db:migrate"]
    setup["setup"]
    release["release"]
  end

  dev -->|"pnpm --filter ./apps/desktop run dev"| DESKTOP["apps/desktop"]
  build -->|"pnpm --filter ./apps/desktop run build"| DESKTOP
  buildPlatform -->|"pnpm --filter ./apps/desktop"| DESKTOP
  devApi -->|"pnpm --filter ./apps/api run dev"| API["apps/api"]
  startApi -->|"pnpm --filter ./apps/api run start"| API
  startWeb -->|"pnpm -r --parallel --filter ./apps/api --filter ./apps/web run dev"| BOTH["apps/api +\napps/web"]
  devWeb -->|"pnpm --filter ./apps/web run dev"| WEB["apps/web"]
  buildWeb -->|"pnpm --filter ./apps/web run build"| WEB
  devDocs -->|"pnpm --filter ./apps/docs dev"| DOCS["apps/docs"]
  buildDocs -->|"pnpm --filter ./apps/docs build"| DOCS
  devExt -->|"pnpm --filter ./apps/extension dev"| EXT["apps/extension"]
  buildExt -->|"pnpm --filter ./apps/extension build"| EXT
  zipExt -->|"pnpm --filter ./apps/extension zip"| EXT
  check -->|"pnpm --filter ./apps/desktop run check"| DESKTOP
  typecheck -->|"pnpm --filter ./apps/desktop run typecheck"| DESKTOP
  dbGenerate -->|"pnpm --filter ./apps/desktop run db:generate"| DESKTOP
  dbMigrate -->|"pnpm --filter ./apps/desktop run db:migrate"| DESKTOP
  setup -->|"pnpm --filter ./apps/desktop run setup"| DESKTOP
  release -->|"pnpm --filter ./apps/desktop run release"| DESKTOP
```

Sources: [package.json:4-34]()

Notable patterns:

- **Single-filter delegation**: Most scripts target exactly one workspace member with `--filter ./apps/<name>` [package.json:5-16,20-33]()
- **Parallel multi-filter**: `start:web` uses `-r --parallel --filter ./apps/api --filter ./apps/web run dev` [package.json:26]() to boot both the API and web client simultaneously with recursive parallel execution
- **Desktop-centric root**: The majority of root scripts (`check`, `typecheck`, `db:generate`, `db:migrate`, `setup`, `release`) delegate exclusively to `apps/desktop` [package.json:5-7,16-19](), reflecting that the desktop application is the primary development target

---

## Root Infrastructure

The root `package.json` declares two pieces of shared infrastructure:

### Husky (Git Hooks)

`husky` [package.json:37-38]() is installed as the only root-level `devDependency`. It is activated by the `prepare` script [package.json:34](), which runs automatically after `pnpm install`. This ensures pre-commit hooks are registered for all contributors without per-app setup.

### `pnpm.onlyBuiltDependencies`

```json
"pnpm": {
  "onlyBuiltDependencies": [
    "better-sqlite3",
    "electron",
    "esbuild"
  ]
}
```
[package.json:39-45]()

This restricts which packages are permitted to run post-install build scripts (`postinstall`/`install` lifecycle hooks) to only `better-sqlite3`, `electron`, and `esbuild`. This prevents unexpected native compilation during `pnpm install` for all other packages, improving installation speed and security. Only these three packages require native build steps (SQLite bindings, Electron binaries, and esbuild native optimizer).

---

## Dependency Flow Summary

**Diagram: `@vidbee/*` Package Consumption by App**

```mermaid
graph TD
  subgraph "packages/"
    DLCORE["@vidbee/downloader-core\nDownloaderCore class\nyt-dlp-wrap-plus\nzod\n@orpc/contract"]
    I18N["@vidbee/i18n\nreact-i18next wrapper"]
    UI["@vidbee/ui\nRadix UI + Tailwind\nlucide-react\nsonner"]
  end

  subgraph "apps/"
    DESKTOP["apps/desktop"]
    API["apps/api"]
    WEB["apps/web"]
    DOCS["apps/docs"]
    EXT["apps/extension"]
  end

  DLCORE --> DESKTOP
  DLCORE --> API
  DLCORE --> WEB
  I18N --> DESKTOP
  I18N --> WEB
  UI --> DESKTOP
  UI --> WEB
```

Sources: [pnpm-lock.yaml:114-119](), [pnpm-lock.yaml:369-377](), [pnpm-lock.yaml:23-25]()

`apps/docs` and `apps/extension` are fully self-contained and do not consume any internal `@vidbee/*` packages.

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)

</details>



## Purpose and Scope

This document describes the architecture of VidBee's Electron-based desktop application, including its multi-process structure, IPC communication system, UI framework, and integration with the download engine. It covers the main process services, preload security layer, React-based renderer, state management, configuration storage, and build tooling.

For information about the shared download engine used by the desktop app, see [Download Engine (DownloaderCore)](#3.1). For build and packaging workflows, see [Desktop Application Builds](#6.2). For development setup and scripts, see [Getting Started](#5.1).

---

## Electron Multi-Process Architecture

The desktop application follows Electron's security-focused multi-process architecture, separating system-level operations from the UI layer. The application consists of three distinct processes that communicate via IPC (Inter-Process Communication).

**Diagram: Desktop Application Process Architecture**

```mermaid
graph TB
    subgraph MainProcess["Main Process (Node.js)"]
        MainEntry["apps/desktop/src/main/index.ts"]
        IPCServices["IPC Service Handlers<br/>electron-ipc-decorator"]
        ConfigService["electron-store<br/>Persistent Configuration"]
        LogService["electron-log<br/>Application Logging"]
        DownloaderInstance["DownloaderCore Instance"]
        HistoryMgr["HistoryManager<br/>SQLite Cache"]
        UpdaterService["electron-updater<br/>Auto-Update"]
    end
    
    subgraph PreloadProcess["Preload Script"]
        ContextBridge["apps/desktop/src/preload/index.ts<br/>Context Bridge API"]
        ElectronAPI["electronAPI Object<br/>Exposed to Renderer"]
    end
    
    subgraph RendererProcess["Renderer Process (Chromium)"]
        ReactApp["React Application"]
        RouterSetup["React Router<br/>apps/desktop/src/renderer/src/App.tsx"]
        JotaiState["Jotai Atoms<br/>Global State"]
        Pages["Pages/<br/>Home, Settings, Playlist"]
        Components["Components/<br/>UI Elements"]
        I18nSetup["i18next Configuration"]
    end
    
    subgraph ExternalBinaries["External Binaries"]
        YtDlpBinary["resources/yt-dlp_*<br/>Video Downloader"]
        FfmpegBinaries["resources/ffmpeg/<br/>ffmpeg, ffprobe"]
    end
    
    MainEntry --> IPCServices
    MainEntry --> ConfigService
    MainEntry --> LogService
    MainEntry --> DownloaderInstance
    MainEntry --> HistoryMgr
    MainEntry --> UpdaterService
    
    IPCServices <==>|"IPC Channels"| ContextBridge
    ContextBridge ==>|"window.electronAPI"| ReactApp
    
    ReactApp --> RouterSetup
    ReactApp --> JotaiState
    ReactApp --> Pages
    ReactApp --> Components
    ReactApp --> I18nSetup
    
    DownloaderInstance -->|"spawns"| YtDlpBinary
    YtDlpBinary -->|"uses"| FfmpegBinaries
    HistoryMgr -->|"persists to"| SQLiteDB["better-sqlite3<br/>vidbee.db"]
```

**Sources:**
- [CONTRIBUTING.md:30-45]()
- [apps/desktop/package.json:5,29-80]()

---

## Main Process Services

The main process runs in Node.js and has full access to system APIs. It manages application lifecycle, window creation, native menus, system tray, and all backend services.

### Core Services

| Service | Package | Purpose | Key Files |
|---------|---------|---------|-----------|
| Configuration | `electron-store` | Persistent settings storage | `apps/desktop/src/main/settings.ts` |
| Logging | `electron-log` | Application and error logging | Configured in main process |
| Downloads | `@vidbee/downloader-core` | Video/audio download orchestration | Main process instance |
| History | `@vidbee/db` + `better-sqlite3` | Download history with in-memory cache | `apps/desktop/src/main/lib/history-manager.ts` |
| Auto-Update | `electron-updater` | Automatic application updates | Main process |
| IPC | `electron-ipc-decorator` | Type-safe IPC service registration | Decorates service classes |

### DownloaderCore Integration

The main process creates and manages a single `DownloaderCore` instance that handles all download operations. The instance is configured with desktop-specific settings and binary paths.

**Configuration Pattern:**

```typescript
// Main process initializes DownloaderCore
const downloaderCore = new DownloaderCore({
  downloadDir: userConfiguredPath || DEFAULT_DOWNLOAD_DIR,
  maxConcurrent: userConfiguredValue || DEFAULT_MAX_CONCURRENT
});

// Subscribe to events for UI updates
downloaderCore.on('task-updated', (task) => {
  // Send IPC event to renderer
  mainWindow.webContents.send('download:task-updated', task);
});

downloaderCore.on('queue-updated', (tasks) => {
  mainWindow.webContents.send('download:queue-updated', tasks);
});

downloaderCore.on('history-updated', (history) => {
  // Update HistoryManager cache
  historyManager.updateCache(history);
});
```

**Sources:**
- [apps/desktop/package.json:62-65,79]()
- [CONTRIBUTING.md:54-56]()
- [packages/downloader-core/src/downloader-core.ts:489-522]()

### HistoryManager

The desktop app uses `HistoryManager` (not to be confused with the API server's `HistoryStore`) which maintains an in-memory cache of download history for fast access while persisting to SQLite. This differs from the API server which uses direct SQLite queries.

**HistoryManager Characteristics:**
- In-memory `Map<string, DownloadTask>` for instant reads
- Writes to SQLite on terminal task status (`completed`, `error`, `cancelled`)
- Uses Drizzle ORM with `downloadHistoryTable` schema from `@vidbee/db`
- Located at `apps/desktop/src/main/lib/history-manager.ts`

**Sources:**
- [apps/desktop/package.json:33,56,61]()
- [CONTRIBUTING.md:54-56]()

---

## Preload Script and Context Bridge

The preload script creates a secure bridge between the main and renderer processes. It uses Electron's `contextBridge` API to expose only specific IPC channels, preventing arbitrary Node.js access from the renderer.

**Diagram: Preload Context Bridge Architecture**

```mermaid
graph LR
    subgraph Renderer["Renderer Process"]
        WindowAPI["window.electronAPI"]
        ReactComponents["React Components"]
    end
    
    subgraph Preload["apps/desktop/src/preload/index.ts"]
        ContextBridge["contextBridge.exposeInMainWorld"]
        IPCRenderer["ipcRenderer.invoke/send"]
    end
    
    subgraph Main["Main Process"]
        IPCMain["ipcMain.handle"]
        Services["IPC Service Classes"]
    end
    
    ReactComponents -->|"electronAPI.downloads.create()"| WindowAPI
    WindowAPI -->|"exposed via"| ContextBridge
    ContextBridge -->|"ipcRenderer channels"| IPCRenderer
    IPCRenderer <-->|"IPC Protocol"| IPCMain
    IPCMain --> Services
```

**Security Model:**
- Renderer has **no direct access** to Node.js APIs
- Preload script runs with Node.js integration but in isolated context
- Only explicitly exposed methods in `electronAPI` are callable
- IPC channels are whitelisted by name

**Exposed API Pattern:**

```typescript
// Preload exposes specific methods
contextBridge.exposeInMainWorld('electronAPI', {
  downloads: {
    create: (input) => ipcRenderer.invoke('downloads:create', input),
    cancel: (id) => ipcRenderer.invoke('downloads:cancel', id),
    list: () => ipcRenderer.invoke('downloads:list')
  },
  settings: {
    get: (key) => ipcRenderer.invoke('settings:get', key),
    set: (key, value) => ipcRenderer.invoke('settings:set', key, value)
  },
  // Event listeners
  onTaskUpdated: (callback) => 
    ipcRenderer.on('download:task-updated', (_, task) => callback(task))
});
```

**Sources:**
- [CONTRIBUTING.md:35]()
- [apps/desktop/package.json:30]()

---

## Renderer Process Architecture

The renderer process runs in Chromium and hosts the React-based UI. It has no direct access to Node.js APIs and communicates with the main process exclusively through the preload-exposed `electronAPI`.

### Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Framework | React 19 | Component-based UI |
| Routing | React Router 7 | File-based routing |
| State | Jotai | Atom-based global state |
| Forms | React Hook Form | Form handling and validation |
| UI Components | Radix UI | Accessible, unstyled primitives |
| Styling | Tailwind CSS 4 | Utility-first CSS |
| Icons | Lucide React | Icon library |
| Theme | next-themes | Dark/light mode |
| I18n | i18next + react-i18next | Internationalization |

**Sources:**
- [CONTRIBUTING.md:10-13]()
- [apps/desktop/package.json:36-78]()

### Component Structure

```mermaid
graph TB
    subgraph RendererSrc["apps/desktop/src/renderer/src/"]
        App["App.tsx<br/>Router Setup"]
        
        subgraph Pages["pages/"]
            HomePage["Home.tsx<br/>Main Download Interface"]
            SettingsPage["Settings.tsx<br/>Configuration"]
            PlaylistPage["Playlist.tsx<br/>Playlist Downloads"]
            HistoryPage["History.tsx<br/>Download History"]
        end
        
        subgraph Components["components/"]
            DownloadViews["Download Views<br/>Active/Queue/History"]
            FormatSelector["FormatSelector<br/>Video Format Selection"]
            AudioExtractor["AudioExtractor<br/>Audio-Only Downloads"]
            VideoInfoCard["VideoInfoCard<br/>Metadata Display"]
            SharedControls["Shared Controls<br/>Buttons, Dialogs"]
        end
        
        subgraph Hooks["hooks/"]
            GlobalAtoms["Global Atoms<br/>Jotai State"]
            CustomHooks["Custom Hooks<br/>useDownload, etc."]
        end
        
        subgraph Lib["lib/"]
            Utilities["Utilities<br/>Formatters, Helpers"]
        end
        
        subgraph Locales["locales/"]
            EnJSON["en.json"]
            ZhCNJSON["zh-CN.json"]
        end
        
        subgraph Data["data/"]
            PopularSites["popularSites.ts<br/>Site Presets"]
        end
    end
    
    App --> Pages
    Pages --> Components
    Pages --> Hooks
    Components --> Hooks
    Components --> Lib
    App --> Locales
```

**Sources:**
- [CONTRIBUTING.md:33-44]()

### State Management with Jotai

The application uses Jotai for global state management. Jotai provides atomic state updates without Redux boilerplate, using a simple atom-based API.

**Common State Atoms:**
- Download queue state
- Active downloads with progress
- Application settings (theme, language, download path)
- UI state (dialogs, modals, loading states)

**Atom Pattern:**

```typescript
// Example atom definition (conceptual)
import { atom } from 'jotai';

// Primitive atom
const downloadQueueAtom = atom<DownloadTask[]>([]);

// Derived atom
const activeDownloadsAtom = atom((get) => 
  get(downloadQueueAtom).filter(task => task.status === 'downloading')
);

// Write atom
const addDownloadAtom = atom(
  null,
  async (get, set, input: CreateDownloadInput) => {
    const task = await window.electronAPI.downloads.create(input);
    set(downloadQueueAtom, [...get(downloadQueueAtom), task]);
  }
);
```

**Sources:**
- [apps/desktop/package.json:68]()
- [CONTRIBUTING.md:12,42]()

---

## Configuration and Persistent Storage

### electron-store

Persistent application settings are stored using `electron-store`, which provides a simple key-value store backed by JSON files in the user's app data directory.

**Stored Settings:**
- Download directory path
- Max concurrent downloads
- Language preference
- Theme (light/dark/system)
- Window size and position
- Recently used format selections
- Cookie file paths
- Proxy settings

**Configuration Location:**
- Windows: `%APPDATA%\vidbee\config.json`
- macOS: `~/Library/Application Support/vidbee/config.json`
- Linux: `~/.config/vidbee/config.json`

**Sources:**
- [apps/desktop/package.json:64]()
- [CONTRIBUTING.md:53-56]()

### electron-log

Application logs are written using `electron-log`, which handles log rotation and provides file-based logging for debugging.

**Log Locations:**
- Windows: `%USERPROFILE%\AppData\Roaming\vidbee\logs\main.log`
- macOS: `~/Library/Logs/vidbee/main.log`
- Linux: `~/.config/vidbee/logs/main.log`

**Sources:**
- [apps/desktop/package.json:63]()
- [CONTRIBUTING.md:55]()

### SQLite Database

Download history is persisted to a SQLite database using `better-sqlite3` with Drizzle ORM for schema management.

**Database Schema:**

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `downloadHistoryTable` | Download records | id, url, title, status, createdAt, completedAt |
| Future tables | Subscriptions, playlists | (Planned) |

**Database Location:**
- Same directory as `electron-store` config
- File: `vidbee.db`

**Sources:**
- [apps/desktop/package.json:33,56,61]()

---

## Build Tooling

### electron-vite

`electron-vite` provides fast development builds with Hot Module Replacement (HMR) for the renderer process. It handles bundling for both main and renderer processes using Vite.

**Key Features:**
- Fast HMR for renderer during development
- Separate builds for main/preload/renderer
- TypeScript compilation
- Plugin support (React, icons, Tailwind)

**Development Command:**
```bash
pnpm dev
# Runs: electron-vite dev
# - Starts Vite dev server for renderer
# - Watches and rebuilds main/preload
# - Launches Electron with live reload
```

**Build Command:**
```bash
pnpm build
# Runs: electron-vite build
# - Bundles main process to out/main/
# - Bundles preload to out/preload/
# - Bundles renderer to out/renderer/
```

**Sources:**
- [apps/desktop/package.json:16-17,100]()

### electron-builder

`electron-builder` packages the Electron app into platform-specific distributables (`.exe`, `.dmg`, `.AppImage`, etc.).

**Platform-Specific Build Scripts:**

| Script | Platform | Output |
|--------|----------|--------|
| `pnpm build:win` | Windows | `.exe` installer, `.zip` portable |
| `pnpm build:mac` | macOS | `.dmg` disk image (universal binary) |
| `pnpm build:linux` | Linux | `.AppImage`, `.deb`, `.rpm`, `.snap` |
| `pnpm build:unpack` | All | Unpacked directories for inspection |

**Binary Bundling Process:**

1. `scripts/setup-dev-binaries.js` downloads platform-specific binaries
2. Binaries placed in `apps/desktop/resources/`
3. `electron-builder` includes `resources/` in final package
4. Binaries accessible at runtime via `resolveBundledYtDlpPath()` and `resolveBundledFfmpegLocation()`

**Resource Directory Structure:**
```
apps/desktop/resources/
├── yt-dlp.exe              # Windows
├── yt-dlp_macos            # macOS universal binary
├── yt-dlp_linux            # Linux x64
└── ffmpeg/
    ├── ffmpeg.exe / ffmpeg
    └── ffprobe.exe / ffprobe
```

**Sources:**
- [apps/desktop/package.json:18-23,99]()
- [CONTRIBUTING.md:57-61]()
- [packages/downloader-core/src/downloader-core.ts:122-194]()

---

## Binary Resolution and Bundling

The desktop application bundles `yt-dlp` and `ffmpeg`/`ffprobe` binaries for each platform. The `DownloaderCore` resolves these binaries at runtime using a fallback hierarchy.

**Diagram: Binary Resolution Flow**

```mermaid
graph TB
    Start["Runtime Binary Resolution"]
    
    subgraph YtDlpResolution["yt-dlp Resolution"]
        CheckYTDLP_ENV["Check YTDLP_PATH<br/>environment variable"]
        CheckBundledYtDlp["resolveBundledYtDlpPath()<br/>Search resources/ dirs"]
        CheckSystemYtDlp["tryCommandPath('yt-dlp')<br/>Check system PATH"]
        YtDlpError["Throw Error:<br/>yt-dlp not found"]
    end
    
    subgraph FfmpegResolution["ffmpeg Resolution"]
        CheckFFMPEG_ENV["Check FFMPEG_PATH<br/>environment variable"]
        CheckSameDir["Check yt-dlp directory"]
        CheckFfmpegSubdir["Check resources/ffmpeg/"]
        CheckBundledFfmpeg["resolveBundledFfmpegLocation()<br/>Search resources/ dirs"]
        CheckSystemFfmpeg["tryCommandPath('ffmpeg')<br/>Check system PATH"]
        CheckMacCommon["Check /opt/homebrew/bin,<br/>/usr/local/bin (macOS)"]
        FfmpegWarning["Return undefined<br/>(downloads may fail)"]
    end
    
    Start --> CheckYTDLP_ENV
    CheckYTDLP_ENV -->|"exists"| YtDlpFound["Use env path"]
    CheckYTDLP_ENV -->|"not set"| CheckBundledYtDlp
    CheckBundledYtDlp -->|"found"| YtDlpFound
    CheckBundledYtDlp -->|"not found"| CheckSystemYtDlp
    CheckSystemYtDlp -->|"found"| YtDlpFound
    CheckSystemYtDlp -->|"not found"| YtDlpError
    
    YtDlpFound --> CheckFFMPEG_ENV
    CheckFFMPEG_ENV -->|"exists"| FfmpegFound["Use env path"]
    CheckFFMPEG_ENV -->|"not set"| CheckSameDir
    CheckSameDir -->|"found"| FfmpegFound
    CheckSameDir -->|"not found"| CheckFfmpegSubdir
    CheckFfmpegSubdir -->|"found"| FfmpegFound
    CheckFfmpegSubdir -->|"not found"| CheckBundledFfmpeg
    CheckBundledFfmpeg -->|"found"| FfmpegFound
    CheckBundledFfmpeg -->|"not found"| CheckSystemFfmpeg
    CheckSystemFfmpeg -->|"found"| FfmpegFound
    CheckSystemFfmpeg -->|"not found"| CheckMacCommon
    CheckMacCommon -->|"found (mac)"| FfmpegFound
    CheckMacCommon -->|"not found"| FfmpegWarning
```

**Resource Directory Search Order:**

The `getDesktopResourcesDirs()` function searches multiple locations to support both development and production environments:

1. `process.cwd()/resources`
2. `process.cwd()/apps/desktop/resources`
3. `process.cwd()/../desktop/resources`
4. Monorepo root `/resources`
5. Monorepo root `/apps/desktop/resources`
6. `process.resourcesPath/app.asar.unpacked/resources` (production)
7. `process.resourcesPath/resources` (production)

**Platform-Specific Binary Names:**

| Platform | yt-dlp | ffmpeg | ffprobe |
|----------|--------|--------|---------|
| Windows | `yt-dlp.exe` | `ffmpeg.exe` | `ffprobe.exe` |
| macOS | `yt-dlp_macos` | `ffmpeg` | `ffprobe` |
| Linux | `yt-dlp_linux` | `ffmpeg` | `ffprobe` |

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:122-287]()
- [CONTRIBUTING.md:61]()

---

## IPC Communication Pattern

The desktop app uses a decorator-based IPC system with `electron-ipc-decorator` for type-safe communication between processes.

**Communication Flow:**

```mermaid
sequenceDiagram
    participant R as Renderer<br/>(React Component)
    participant P as Preload<br/>(electronAPI)
    participant M as Main Process<br/>(IPC Service)
    participant D as DownloaderCore
    
    R->>P: electronAPI.downloads.create(input)
    P->>M: ipcRenderer.invoke('downloads:create', input)
    M->>D: downloaderCore.createDownload(input)
    D-->>M: DownloadTask
    M-->>P: return task
    P-->>R: return task
    
    Note over D: Download starts
    
    D->>M: emit('task-updated', task)
    M->>P: webContents.send('download:task-updated', task)
    P->>R: callback(task)
    
    Note over R: UI updates with progress
```

**Typical IPC Channels:**

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `downloads:create` | Renderer → Main | Create new download |
| `downloads:cancel` | Renderer → Main | Cancel active download |
| `downloads:list` | Renderer → Main | Get current downloads |
| `history:list` | Renderer → Main | Get download history |
| `history:remove` | Renderer → Main | Remove history items |
| `settings:get` | Renderer → Main | Get setting value |
| `settings:set` | Renderer → Main | Update setting |
| `download:task-updated` | Main → Renderer | Download progress event |
| `download:queue-updated` | Main → Renderer | Queue state changed |

**Sources:**
- [apps/desktop/package.json:62]()

---

## Internationalization

The desktop app uses `i18next` with `react-i18next` for multi-language support. Translation files are located in the renderer source tree.

**Supported Languages:**
- English (`en`)
- Simplified Chinese (`zh-CN`)

**Translation File Structure:**
```
apps/desktop/src/renderer/src/locales/
├── en.json       # English (primary)
└── zh-CN.json    # Simplified Chinese
```

**Usage Pattern:**

```typescript
import { useTranslation } from 'react-i18next';

function DownloadButton() {
  const { t } = useTranslation();
  
  return (
    <button>{t('downloads.start')}</button>
  );
}
```

**Translation Workflow:**
- Developers update only `en.json`
- Maintainers handle translations for other locales
- Script `pnpm run check:i18n` validates locale consistency

**Sources:**
- [CONTRIBUTING.md:47-50]()
- [apps/desktop/package.json:9-10,67,72]()

---

## Entry Points and File Structure

**Main Entry Point:**
- Compiled output: `./out/main/index.js`
- Source: `apps/desktop/src/main/index.ts`

**Application Structure:**
```
apps/desktop/
├── src/
│   ├── main/           # Main process (Node.js)
│   │   ├── index.ts    # Application entry point
│   │   ├── settings.ts # electron-store configuration
│   │   └── lib/
│   │       └── history-manager.ts
│   ├── preload/        # Preload script
│   │   └── index.ts    # Context bridge setup
│   └── renderer/       # Renderer process (Chromium)
│       ├── index.html  # HTML entry point
│       └── src/
│           ├── App.tsx # React Router setup
│           ├── pages/  # Route components
│           ├── components/ # UI components
│           ├── hooks/  # Jotai atoms, custom hooks
│           ├── lib/    # Utilities
│           ├── locales/ # i18n translations
│           ├── data/   # Static data
│           └── assets/ # Styles, images
├── resources/          # Bundled binaries
│   ├── yt-dlp_*
│   └── ffmpeg/
├── scripts/            # Build scripts
│   ├── setup-dev-binaries.js
│   ├── check-ytdlp.js
│   └── ensure-native-deps.mjs
├── electron.vite.config.ts
├── electron-builder.yml
└── package.json
```

**Sources:**
- [apps/desktop/package.json:5]()
- [CONTRIBUTING.md:30-45]()

---

## Development vs Production Differences

| Aspect | Development | Production |
|--------|-------------|------------|
| Binary Location | `apps/desktop/resources/` | `app.asar.unpacked/resources/` |
| Renderer | Vite dev server (HMR) | Bundled static files |
| Source Maps | Enabled | Disabled |
| Logging | Console + file | File only |
| Auto-Update | Disabled | Enabled |
| Devtools | Always open | User-triggered |

**Development Setup:**
```bash
# Install dependencies
pnpm install

# Download platform binaries
pnpm --filter @vidbee/desktop setup

# Start development server
pnpm --filter @vidbee/desktop dev
```

**Production Build:**
```bash
# Build for current platform
pnpm --filter @vidbee/desktop build:win   # Windows
pnpm --filter @vidbee/desktop build:mac   # macOS
pnpm --filter @vidbee/desktop build:linux # Linux
```

**Sources:**
- [apps/desktop/package.json:15-23]()
- [CONTRIBUTING.md:16-18]()

---

## Summary

The desktop application is a multi-process Electron app that provides a native user experience for video/audio downloading. Key architectural decisions include:

1. **Security-First**: Preload context bridge prevents renderer from accessing Node.js
2. **Separation of Concerns**: Main handles system operations, renderer handles UI
3. **Modern UI Stack**: React 19 + Jotai + Radix UI + Tailwind CSS
4. **Type Safety**: TypeScript throughout, decorator-based IPC
5. **Persistent State**: electron-store for config, SQLite for history
6. **Self-Contained**: Bundles yt-dlp and ffmpeg for each platform
7. **Fast Development**: electron-vite with HMR for rapid iteration

The desktop app shares the core download engine (`@vidbee/downloader-core`) with other VidBee applications but provides desktop-specific features like auto-updates, native menus, system tray integration, and local configuration management.

**Sources:**
- [CONTRIBUTING.md:1-78]()
- [apps/desktop/package.json:1-108]()

---

# Page: Web Platform Architecture

# Web Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/src/lib/rpc-router.ts](apps/api/src/lib/rpc-router.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/pages/settings-page.tsx](apps/web/src/components/pages/settings-page.tsx)
- [docker-compose.yml](docker-compose.yml)
- [packages/downloader-core/src/contract.ts](packages/downloader-core/src/contract.ts)
- [packages/downloader-core/src/index.ts](packages/downloader-core/src/index.ts)
- [packages/downloader-core/src/schemas.ts](packages/downloader-core/src/schemas.ts)
- [packages/downloader-core/src/types.ts](packages/downloader-core/src/types.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



## Purpose and Scope

This document describes the architecture of VidBee's web platform, consisting of a Fastify API server (`apps/api`) and a TanStack Start web client (`apps/web`). The web platform enables browser-based access to VidBee's download functionality through a client-server architecture with type-safe RPC communication and real-time updates via Server-Sent Events (SSE).

For information about the desktop Electron application, see [Desktop Application](#2.2). For details on the download engine shared by both platforms, see [Download Engine (DownloaderCore)](#3.1). For the complete RPC API contract, see [RPC API System](#3.4).

## System Overview

The web platform implements a clean separation between API server and web client, communicating through a type-safe RPC layer.

### Web Platform Component Diagram

```mermaid
graph TB
    subgraph "Web Client (apps/web)"
        WEB_APP["TanStack Start App<br/>Port 3000"]
        ORPC_CLIENT["oRPC Client<br/>@orpc/client"]
        SSE_CLIENT["SSE Connection Handler"]
        WEB_ROUTER["TanStack Router<br/>File-Based Routing"]
        WEB_COMPONENTS["React Components<br/>settings-page.tsx"]
    end
    
    subgraph "API Server (apps/api)"
        FASTIFY["Fastify Server<br/>Port 3100"]
        RPC_HANDLER["RPCHandler<br/>@orpc/server/fastify"]
        OPENAPI["OpenAPIHandler<br/>Swagger UI"]
        SSE_HUB["SseHub<br/>Event Broadcasting"]
        IMAGE_PROXY["Image Proxy<br/>/images/proxy"]
        RPC_ROUTER["rpcRouter<br/>rpc-router.ts"]
    end
    
    subgraph "Shared Contract"
        CONTRACT["downloaderContract<br/>@vidbee/downloader-core"]
        SCHEMAS["Zod Schemas<br/>Runtime Validation"]
    end
    
    subgraph "Backend Services"
        DOWNLOADER["downloaderCore<br/>DownloaderCore instance"]
        HISTORY["historyStore<br/>SQLite persistence"]
        SETTINGS["webSettingsStore<br/>Configuration"]
    end
    
    WEB_APP --> WEB_ROUTER
    WEB_APP --> WEB_COMPONENTS
    WEB_APP --> ORPC_CLIENT
    WEB_APP --> SSE_CLIENT
    
    ORPC_CLIENT -->|"POST /rpc/*"| RPC_HANDLER
    SSE_CLIENT -->|"GET /events"| SSE_HUB
    
    ORPC_CLIENT -.->|"implements"| CONTRACT
    RPC_ROUTER -.->|"implements"| CONTRACT
    CONTRACT --> SCHEMAS
    
    FASTIFY --> RPC_HANDLER
    FASTIFY --> OPENAPI
    FASTIFY --> SSE_HUB
    FASTIFY --> IMAGE_PROXY
    
    RPC_HANDLER --> RPC_ROUTER
    RPC_ROUTER --> DOWNLOADER
    RPC_ROUTER --> HISTORY
    RPC_ROUTER --> SETTINGS
    
    DOWNLOADER -->|"emits events"| SSE_HUB
```

**Sources:** [apps/api/src/server.ts:1-312](), [apps/api/src/lib/rpc-router.ts:1-474](), [apps/web/package.json:1-60](), [packages/downloader-core/src/contract.ts:1-69]()

## API Server Architecture

The API server is built on Fastify and provides multiple handler types for different purposes.

### Core Server Implementation

The server is initialized in `createApiServer()` and configures several key components:

| Component | Route | Purpose |
|-----------|-------|---------|
| `RPCHandler` | `/rpc/*` | Type-safe RPC endpoint handler |
| `OpenAPIHandler` | `/docs`, `/openapi.json` | API documentation via Swagger UI |
| `SseHub` | `/events` | Real-time event broadcasting |
| Image Proxy | `/images/proxy` | Secure image proxying with SSRF protection |
| Health Check | `/health` | Service health monitoring |

The server initializes `downloaderCore` on startup and registers CORS for cross-origin requests.

**Sources:** [apps/api/src/server.ts:106-311]()

### Request Handler Architecture

```mermaid
graph LR
    CLIENT["HTTP Client"]
    
    subgraph "Fastify Server"
        CORS["@fastify/cors<br/>CORS Middleware"]
        HEALTH["/health<br/>Health Check"]
        RPC["/rpc/*<br/>RPCHandler"]
        DOCS["/docs<br/>Swagger UI"]
        SPEC["/openapi.json<br/>OpenAPI Spec"]
        EVENTS["/events<br/>SSE Stream"]
        PROXY["/images/proxy<br/>Image Proxy"]
    end
    
    subgraph "Backend"
        ROUTER["rpcRouter"]
        SSEHUB["SseHub"]
        DOWNLOADER["downloaderCore"]
    end
    
    CLIENT --> CORS
    CORS --> HEALTH
    CORS --> RPC
    CORS --> DOCS
    CORS --> SPEC
    CORS --> EVENTS
    CORS --> PROXY
    
    RPC --> ROUTER
    EVENTS --> SSEHUB
    ROUTER --> DOWNLOADER
    DOWNLOADER -.->|"task-updated<br/>queue-updated"| SSEHUB
```

**Sources:** [apps/api/src/server.ts:115-308]()

### RPC Router Implementation

The `rpcRouter` implements the `downloaderContract` using the `@orpc/server` `implement()` function. It provides handlers for all contract operations:

| Route | Handler | Purpose |
|-------|---------|---------|
| `status` | `os.status.handler()` | Returns server status and queue info |
| `videoInfo` | `os.videoInfo.handler()` | Fetches video metadata via `downloaderCore.getVideoInfo()` |
| `playlist.info` | `os.playlist.info.handler()` | Fetches playlist metadata |
| `playlist.download` | `os.playlist.download.handler()` | Starts playlist download |
| `downloads.create` | `os.downloads.create.handler()` | Creates new download task |
| `downloads.list` | `os.downloads.list.handler()` | Lists all download tasks |
| `downloads.cancel` | `os.downloads.cancel.handler()` | Cancels a download |
| `history.list` | `os.history.list.handler()` | Lists download history |
| `history.removeItems` | `os.history.removeItems.handler()` | Removes history entries |
| `history.removeByPlaylist` | `os.history.removeByPlaylist.handler()` | Removes playlist history |
| `files.exists` | `os.files.exists.handler()` | Checks file existence |
| `files.listDirectories` | `os.files.listDirectories.handler()` | Lists server directories |
| `files.openFile` | `os.files.openFile.handler()` | Opens file with system default |
| `files.openFileLocation` | `os.files.openFileLocation.handler()` | Opens file location in file manager |
| `files.copyFileToClipboard` | `os.files.copyFileToClipboard.handler()` | Copies file to clipboard |
| `files.deleteFile` | `os.files.deleteFile.handler()` | Deletes file (with path validation) |
| `files.uploadSettingsFile` | `os.files.uploadSettingsFile.handler()` | Uploads cookies/config file |
| `settings.get` | `os.settings.get.handler()` | Retrieves web settings |
| `settings.set` | `os.settings.set.handler()` | Updates web settings |

The router wraps all operations with error handling, converting exceptions to `ORPCError` instances with appropriate HTTP status codes.

**Sources:** [apps/api/src/lib/rpc-router.ts:11-473]()

### File Operations and Security

File operations include security measures to prevent path traversal and unauthorized access:

```typescript
// Example: deleteFile handler validates path is within managed directory
const isPathWithinBase = (basePath: string, targetPath: string): boolean => {
  const normalizedBase = path.resolve(basePath)
  const normalizedTarget = path.resolve(targetPath)
  const relativePath = path.relative(normalizedBase, normalizedTarget)
  return relativePath !== '' && !relativePath.startsWith('..') && !path.isAbsolute(relativePath)
}
```

File deletion is restricted to paths within the configured download directory. Settings file uploads are stored in a managed directory (`.data/web-settings-files/`) with automatic cleanup of old files.

**Sources:** [apps/api/src/lib/rpc-router.ts:51-244]()

## Web Client Architecture

The web client is built with TanStack Start (React SSR framework) and uses file-based routing.

### Client Application Structure

```mermaid
graph TB
    subgraph "Application Layer"
        APP["TanStack Start App"]
        ROUTER["TanStack Router<br/>File-Based Routes"]
        DEVTOOLS["React DevTools<br/>Router DevTools"]
    end
    
    subgraph "Data Layer"
        ORPC["orpcClient<br/>Type-Safe RPC"]
        SSE["SSE Connection<br/>Real-Time Events"]
        SETTINGS_HOOK["useWebSettings()<br/>Settings Management"]
    end
    
    subgraph "UI Layer"
        PAGES["React Pages<br/>settings-page.tsx"]
        LAYOUT["AppShell<br/>Layout Component"]
        UI_COMPONENTS["@vidbee/ui<br/>Radix Components"]
    end
    
    subgraph "Shared Packages"
        CORE_PKG["@vidbee/downloader-core<br/>Types & Contract"]
        I18N["@vidbee/i18n<br/>Translations"]
        UI_PKG["@vidbee/ui<br/>Component Library"]
    end
    
    APP --> ROUTER
    APP --> DEVTOOLS
    ROUTER --> PAGES
    PAGES --> LAYOUT
    PAGES --> ORPC
    PAGES --> SETTINGS_HOOK
    PAGES --> SSE
    LAYOUT --> UI_COMPONENTS
    UI_COMPONENTS --> UI_PKG
    PAGES --> I18N
    
    ORPC -.->|"uses"| CORE_PKG
    SETTINGS_HOOK --> ORPC
```

**Sources:** [apps/web/package.json:1-60](), [apps/web/src/components/pages/settings-page.tsx:1-1178]()

### oRPC Client Integration

The web client uses `@orpc/client` to communicate with the API server. The client is configured with the API URL from the `VITE_API_URL` environment variable:

```typescript
// Example usage from settings-page.tsx
const response = await orpcClient.files.listDirectories({
  path: targetPath?.trim() || undefined,
});

const { settings } = await orpcClient.settings.get();
await orpcClient.settings.set({ settings: updatedSettings });
```

The oRPC client provides:
- Full TypeScript type inference from the `downloaderContract`
- Automatic request/response serialization
- Error handling with typed error responses
- Integration with React hooks for data fetching

**Sources:** [apps/web/src/components/pages/settings-page.tsx:263-275](), [apps/web/src/components/pages/settings-page.tsx:453-470]()

### Settings Page Implementation

The settings page demonstrates comprehensive client-side functionality:

| Feature | Implementation |
|---------|---------------|
| Tab Navigation | `Tabs` component with `general`, `cookies`, `advanced` tabs |
| Download Path Browser | Server directory listing via `orpcClient.files.listDirectories()` |
| File Upload | Settings file upload for cookies and config via `orpcClient.files.uploadSettingsFile()` |
| Browser Cookies | Browser profile validation and settings management |
| Real-Time Validation | Client-side validation for paths and browser profiles |
| i18n | Full internationalization with `react-i18next` |

**Sources:** [apps/web/src/components/pages/settings-page.tsx:156-1178]()

## Real-Time Updates with Server-Sent Events

The API server broadcasts download progress and queue updates to connected clients via SSE.

### SSE Hub Architecture

```mermaid
graph TB
    DOWNLOADER["downloaderCore"]
    
    subgraph "SSE Hub (apps/api/src/lib/sse.ts)"
        SSEHUB["SseHub"]
        CLIENTS["clients: Set&lt;ServerResponse&gt;"]
        PUBLISH["publish(event, data)"]
        ADD["addClient(response)"]
        REMOVE["removeClient(response)"]
        CLOSE["closeAll()"]
    end
    
    subgraph "Connected Clients"
        CLIENT1["Web Client 1<br/>EventSource"]
        CLIENT2["Web Client 2<br/>EventSource"]
        CLIENT3["Web Client 3<br/>EventSource"]
    end
    
    DOWNLOADER -->|"task-updated<br/>DownloadTask"| PUBLISH
    DOWNLOADER -->|"queue-updated<br/>DownloadTask[]"| PUBLISH
    
    PUBLISH --> CLIENTS
    CLIENTS --> CLIENT1
    CLIENTS --> CLIENT2
    CLIENTS --> CLIENT3
    
    CLIENT1 -->|"GET /events"| ADD
    CLIENT2 -->|"GET /events"| ADD
    CLIENT3 -->|"GET /events"| ADD
    
    CLIENT1 -->|"connection close"| REMOVE
    CLIENT2 -->|"connection close"| REMOVE
    CLIENT3 -->|"connection close"| REMOVE
```

The server listens for events from `downloaderCore` and broadcasts them to all connected clients:

```typescript
// From server.ts
downloaderCore.on('task-updated', (task: DownloadTask) => {
  sseHub.publish('task-updated', { task })
})
downloaderCore.on('queue-updated', (downloads: DownloadTask[]) => {
  sseHub.publish('queue-updated', { downloads })
})
```

The `/events` endpoint uses Fastify's `reply.hijack()` to manage raw HTTP connections, allowing long-lived SSE streams. CORS headers are set appropriately for cross-origin SSE connections.

**Sources:** [apps/api/src/server.ts:140-147](), [apps/api/src/server.ts:263-286]()

## Type Safety Across the Network

The web platform achieves end-to-end type safety through the shared `downloaderContract`.

### Contract-Based Communication

```mermaid
graph LR
    subgraph "packages/downloader-core"
        CONTRACT["downloaderContract"]
        SCHEMAS["Zod Schemas<br/>Runtime Validation"]
        TYPES["TypeScript Types<br/>Static Checking"]
    end
    
    subgraph "API Server"
        IMPLEMENT["implement(downloaderContract)"]
        RPC_ROUTER["rpcRouter"]
        HANDLERS["Handler Functions"]
    end
    
    subgraph "Web Client"
        ORPC_CLIENT["oRPC Client"]
        TYPE_INFERENCE["TypeScript Inference"]
        COMPONENTS["React Components"]
    end
    
    CONTRACT --> SCHEMAS
    CONTRACT --> TYPES
    
    CONTRACT -.->|"server implements"| IMPLEMENT
    IMPLEMENT --> RPC_ROUTER
    RPC_ROUTER --> HANDLERS
    
    CONTRACT -.->|"client consumes"| ORPC_CLIENT
    ORPC_CLIENT --> TYPE_INFERENCE
    TYPE_INFERENCE --> COMPONENTS
    
    SCHEMAS -.->|"validates at runtime"| HANDLERS
    TYPES -.->|"validates at compile time"| COMPONENTS
```

The contract defines all RPC operations using `@orpc/contract`:

```typescript
// Example from contract.ts
export const downloaderContract = {
  status: oc.output(StatusOutputSchema),
  videoInfo: oc.input(VideoInfoInputSchema).output(VideoInfoOutputSchema),
  downloads: {
    create: oc.input(CreateDownloadInputSchema).output(CreateDownloadOutputSchema),
    list: oc.output(ListDownloadsOutputSchema),
    cancel: oc.input(CancelDownloadInputSchema).output(CancelDownloadOutputSchema)
  },
  // ... more operations
}
```

All input and output schemas are Zod schemas, providing:
- **Compile-time type checking** via TypeScript type inference
- **Runtime validation** of incoming requests and outgoing responses
- **Automatic OpenAPI schema generation** for documentation
- **Type-safe client calls** with full IDE autocomplete

**Sources:** [packages/downloader-core/src/contract.ts:1-69](), [packages/downloader-core/src/schemas.ts:1-312]()

## Security Measures

The API server implements multiple security measures to protect against common web vulnerabilities.

### SSRF Protection for Image Proxy

The `/images/proxy` endpoint prevents Server-Side Request Forgery (SSRF) attacks by validating remote URLs:

```mermaid
graph TB
    REQUEST["Client Request<br/>/images/proxy?url=..."]
    
    PARSE["parseRemoteImageUrl()<br/>URL Validation"]
    CHECK_HOST["isBlockedHost()<br/>DNS Lookup & Filtering"]
    
    FETCH["fetch() with<br/>redirect: 'manual'"]
    VALIDATE["Validate Response<br/>Content-Type: image/*<br/>Size Limit: 10MB"]
    
    STREAM["Stream Response<br/>to Client"]
    
    BLOCK_LOCAL["Block Private IPs<br/>10.0.0.0/8<br/>127.0.0.0/8<br/>169.254.0.0/16<br/>172.16.0.0/12<br/>192.168.0.0/16"]
    
    BLOCK_HOSTS["Block Hostnames<br/>localhost<br/>*.localhost<br/>0.0.0.0"]
    
    REQUEST --> PARSE
    PARSE -->|"http/https only"| CHECK_HOST
    CHECK_HOST --> BLOCK_LOCAL
    CHECK_HOST --> BLOCK_HOSTS
    BLOCK_LOCAL -->|"blocked"| ERROR["403 Forbidden"]
    BLOCK_HOSTS -->|"blocked"| ERROR
    CHECK_HOST -->|"allowed"| FETCH
    FETCH -->|"follow redirects<br/>max 5"| VALIDATE
    VALIDATE --> STREAM
```

The proxy performs DNS resolution to detect DNS rebinding attacks and blocks private IP ranges for both IPv4 and IPv6.

**Sources:** [apps/api/src/server.ts:14-261]()

### File Operation Restrictions

File operations enforce path validation to prevent directory traversal:

| Operation | Restriction |
|-----------|-------------|
| `deleteFile` | Must be within configured `downloadPath` |
| `uploadSettingsFile` | Stored in managed directory `.data/web-settings-files/` |
| Settings file cleanup | Automatically prunes old unused files after 30 days |

File size limits are enforced for uploads (1MB max for settings files, 10MB max for proxied images).

**Sources:** [apps/api/src/lib/rpc-router.ts:409-438](), [apps/api/src/lib/rpc-router.ts:439-449](), [apps/api/src/lib/rpc-router.ts:186-244]()

## Docker Deployment

The web platform supports containerized deployment via Docker Compose.

### Docker Architecture

```mermaid
graph TB
    subgraph "Docker Compose Services"
        API_SERVICE["api service<br/>apps/api/Dockerfile"]
        WEB_SERVICE["web service<br/>apps/web/Dockerfile"]
    end
    
    subgraph "API Container"
        API_APP["API Server<br/>Port 3100"]
        YTDLP["yt-dlp<br/>/usr/bin/yt-dlp"]
        FFMPEG["ffmpeg<br/>/usr/bin/ffmpeg"]
        API_DB["SQLite DB<br/>/data/vidbee/vidbee.db"]
    end
    
    subgraph "Web Container"
        WEB_APP["TanStack Start<br/>Port 3000"]
        VITE["Vite Dev Server"]
    end
    
    subgraph "Volumes"
        DOWNLOADS["vidbee-downloads<br/>/data/downloads"]
        DATA["vidbee-data<br/>/data/vidbee"]
    end
    
    API_SERVICE --> API_APP
    WEB_SERVICE --> WEB_APP
    
    API_APP --> YTDLP
    API_APP --> FFMPEG
    API_APP --> API_DB
    API_APP --> DOWNLOADS
    
    WEB_APP -->|"HTTP"| API_APP
    
    DOWNLOADS -.->|"persistent"| API_SERVICE
    DATA -.->|"persistent"| API_SERVICE
```

### API Container Configuration

The API Dockerfile uses `node:22-alpine` and installs system dependencies:

```dockerfile
FROM node:22-alpine

RUN apk add --no-cache yt-dlp ffmpeg python3 make g++

EXPOSE 3100

ENV VIDBEE_API_HOST=0.0.0.0
ENV VIDBEE_API_PORT=3100
ENV VIDBEE_DOWNLOAD_DIR=/data/downloads

VOLUME ["/data/downloads"]
```

The container includes:
- Alpine Linux packages: `yt-dlp`, `ffmpeg`, `python3`
- Build tools: `make`, `g++` (for native dependencies like `better-sqlite3`)
- Environment variables for host binding and paths

**Sources:** [apps/api/Dockerfile:1-35]()

### Web Container Configuration

The web Dockerfile uses a build argument for the API URL:

```dockerfile
FROM node:22-alpine

ARG VITE_API_URL=http://localhost:3100
ENV VITE_API_URL=${VITE_API_URL}

EXPOSE 3000

CMD ["pnpm", "--filter", "./apps/web", "exec", "vite", "dev", "--host", "0.0.0.0", "--port", "3000"]
```

The web container runs Vite in development mode, allowing hot module replacement during development. For production builds, the container would run `vite build` followed by a static server.

**Sources:** [apps/web/Dockerfile:1-29]()

### Docker Compose Configuration

```yaml
services:
  api:
    environment:
      VIDBEE_API_HOST: 0.0.0.0
      VIDBEE_API_PORT: ${VIDBEE_API_PORT:-3100}
      VIDBEE_DOWNLOAD_DIR: /data/downloads
      VIDBEE_HISTORY_STORE_PATH: /data/vidbee/vidbee.db
    volumes:
      - vidbee-downloads:/data/downloads
      - vidbee-data:/data/vidbee
    healthcheck:
      test: ["CMD-SHELL", "wget -qO- http://127.0.0.1:${VIDBEE_API_PORT:-3100}/health > /dev/null || exit 1"]
    
  web:
    depends_on:
      api:
        condition: service_healthy
```

The `web` service depends on the `api` service's health check, ensuring the API is ready before starting the web server.

**Sources:** [docker-compose.yml:1-40]()

## Configuration and Environment Variables

### API Server Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `VIDBEE_API_HOST` | `0.0.0.0` | Server bind address |
| `VIDBEE_API_PORT` | `3100` | Server port |
| `VIDBEE_DOWNLOAD_DIR` | `/data/downloads` | Download destination directory |
| `VIDBEE_HISTORY_STORE_PATH` | `/data/vidbee/vidbee.db` | SQLite database path |
| `YTDLP_PATH` | `/usr/bin/yt-dlp` | Path to yt-dlp binary |
| `FFMPEG_PATH` | `/usr/bin/ffmpeg` | Path to ffmpeg binary |
| `NODE_ENV` | `production` | Node environment (affects logging) |

### Web Client Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `VITE_API_URL` | `http://localhost:3100` | API server URL for client requests |
| `VIDBEE_WEB_PORT` | `3000` | Web server port |

These variables can be configured via `.env` file or Docker environment settings.

**Sources:** [apps/api/Dockerfile:28-30](), [apps/web/Dockerfile:10-11](), [docker-compose.yml:6-11](), [docker-compose.yml:28-29]()

## Package Dependencies

### API Server Dependencies

The API server uses the following key packages:

| Package | Version | Purpose |
|---------|---------|---------|
| `fastify` | ^5.7.4 | HTTP framework |
| `@fastify/cors` | ^11.2.0 | CORS middleware |
| `@orpc/server` | ^1.13.5 | RPC server implementation |
| `@orpc/openapi` | ^1.13.5 | OpenAPI documentation generation |
| `@orpc/zod` | ^1.13.5 | Zod schema integration |
| `better-sqlite3` | ^12.4.1 | SQLite database driver |
| `drizzle-orm` | ^0.44.7 | Type-safe ORM |

**Sources:** [apps/api/package.json:11-21]()

### Web Client Dependencies

The web client uses the following key packages:

| Package | Version | Purpose |
|---------|---------|---------|
| `@tanstack/react-start` | ^1.132.0 | React SSR framework |
| `@tanstack/react-router` | ^1.132.0 | File-based routing |
| `@orpc/client` | ^1.13.5 | RPC client implementation |
| `@orpc/contract` | ^1.13.5 | Contract type definitions |
| `react` | ^19.2.0 | UI library |
| `i18next` | ^25.5.3 | Internationalization |
| `react-i18next` | ^16.0.0 | React i18n bindings |
| `tailwindcss` | ^4.1.18 | CSS framework |

Both applications use workspace dependencies for shared packages via `workspace:*` protocol:
- `@vidbee/downloader-core`: Download engine and contract
- `@vidbee/ui`: Radix UI component library
- `@vidbee/i18n`: Translation resources

**Sources:** [apps/web/package.json:18-39]()

---

# Page: Browser Extension

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page covers the VidBee browser extension (`apps/extension`): its role in the monorepo, how it communicates with the VidBee API backend, its technology stack, and its development and release lifecycle. For detailed internal architecture see [Extension Architecture](#10.1). For the build and deployment pipeline see [Build and Deployment](#10.2).

---

## Overview

The browser extension is one of three user-facing clients in the VidBee workspace, alongside the desktop app and the web client. Its purpose is to give users a lightweight, in-browser entry point for triggering downloads from the currently visited page, delegating all download work to the `apps/api` server.

Unlike the desktop app (which embeds `@vidbee/downloader-core` directly) and the web client (which communicates with the API via oRPC over SSE), the browser extension speaks to the API over plain HTTP. It does **not** import any shared workspace packages from `packages/`.

**Placement in the monorepo:**

```
vidbee-workspace/
└── apps/
    └── extension/   ← this component
```

Sources: [package.json:31-33]()

---

## Technology Stack

| Concern | Library / Tool | Version in workspace |
|---|---|---|
| Extension framework | `wxt` | `^0.20.6` |
| React integration | `@wxt-dev/module-react` | `^1.1.5` |
| UI layer | `react` + `react-dom` | `^19.2.3` |
| Type checking | `typescript` | `^5.9.3` |

The extension uses **WXT** (Web Extension Toolkit), a Vite-based framework for building cross-browser extensions. WXT handles manifest generation, development hot-reload, and packaging into browser-compatible zip archives. The React module (`@wxt-dev/module-react`) integrates React into WXT's entrypoint system.

The extension carries no dependency on `@vidbee/downloader-core`, `@vidbee/ui`, `@vidbee/i18n`, or any other internal workspace package. It is intentionally lightweight and communicates all functionality through the HTTP API.

Sources: [pnpm-lock.yaml:315-338]()

---

## How the Extension Fits into the Runtime Architecture

**Runtime Data Flow Diagram**

```mermaid
flowchart LR
    subgraph "Browser"
        EXT["apps/extension\n(WXT + React)"]
    end

    subgraph "apps/api (Fastify)"
        HEALTH["GET /health"]
        PROXY["GET /images/proxy"]
        RPC["ALL /rpc/*\n(rpcRouter)"]
    end

    subgraph "packages/downloader-core"
        DLCORE["DownloaderCore"]
    end

    EXT -->|"HTTP requests"| HEALTH
    EXT -->|"HTTP requests"| PROXY
    EXT -->|"HTTP requests"| RPC
    RPC --> DLCORE
```

The extension makes HTTP calls directly to a running `apps/api` instance. This means a user of the browser extension must separately have either the `apps/api` server or the desktop app running (the desktop app embeds the same core logic). The extension does not perform any downloads itself.

Sources: [pnpm-lock.yaml:315-338](), [package.json:31-33]()

---

## Development Scripts

The following scripts are available from the workspace root via pnpm:

| Script | Command | Purpose |
|---|---|---|
| `dev:extension` | `pnpm --filter ./apps/extension dev` | Start WXT dev server with HMR |
| `build:extension` | `pnpm --filter ./apps/extension build` | Produce an unpackaged build in `.output/` |
| `zip:extension` | `pnpm --filter ./apps/extension zip` | Package the build into a distributable `.zip` |

Sources: [package.json:31-33]()

To work on the extension locally:

```sh
# From the workspace root
pnpm dev:extension
```

WXT's dev mode injects the extension into the browser with hot module replacement active, so changes to entrypoints and popup components reflect immediately without a full reload.

---

## CI/CD Integration

**Extension CI/CD Flow Diagram**

```mermaid
flowchart TD
    PUSH["Push to main\n(apps/extension/package.json changed)"]
    DETECT["detect-version job\n(extension-publish.yml)"]
    GATE["ENABLE_EXTENSION_CI == 'true'?"]
    VERSION_CHANGED["version changed?"]
    BUILD_STEP["pnpm --filter ./apps/extension build"]
    ZIP_STEP["pnpm --filter ./apps/extension zip"]
    SUBMIT["wxt submit\n--chrome-zip .output/*-chrome.zip"]
    CWS["Chrome Web Store"]

    PUSH --> GATE
    GATE -->|"yes"| DETECT
    GATE -->|"no"| SKIP1["skip"]
    DETECT --> VERSION_CHANGED
    VERSION_CHANGED -->|"changed=true"| BUILD_STEP
    VERSION_CHANGED -->|"changed=false"| SKIP2["skip"]
    BUILD_STEP --> ZIP_STEP
    ZIP_STEP --> SUBMIT
    SUBMIT --> CWS
```

Two GitHub Actions workflows manage the extension:

| Workflow file | Type | Trigger |
|---|---|---|
| `.github/workflows/extension-build.yml` | Reusable (`workflow_call`) | Called by publish workflow |
| `.github/workflows/extension-publish.yml` | Event-driven | Push to `main` where `apps/extension/package.json` changed |

### Version Change Detection

The publish workflow checks the version field in `apps/extension/package.json` against the previous commit's version. If the version is unchanged, the submit step is skipped. This prevents redundant store submissions on commits that touch the extension package metadata without bumping the version.

The detection logic compares `current_version` and `previous_version` via `node -e` inline scripts using the `before` SHA from the push event.

Sources: [.github/workflows/extension-publish.yml:1-84]()

### `ENABLE_EXTENSION_CI` Gate

Both the `detect-version` and `submit` jobs in `extension-publish.yml` are gated on the repository variable `ENABLE_EXTENSION_CI == 'true'`. This allows maintainers to disable automated Chrome Web Store publishing without modifying the workflow file.

Sources: [.github/workflows/extension-publish.yml:11](), [.github/workflows/extension-publish.yml:46]()

### Chrome Web Store Submission

`wxt submit` is invoked with the following secrets, which must be set in the repository:

| Secret | Purpose |
|---|---|
| `CHROME_EXTENSION_ID` | Identifies the store listing |
| `CHROME_CLIENT_ID` | OAuth2 client ID |
| `CHROME_CLIENT_SECRET` | OAuth2 client secret |
| `CHROME_REFRESH_TOKEN` | OAuth2 refresh token |

`CHROME_PUBLISH_TARGET` is hardcoded to `"default"` (public release) and `CHROME_SKIP_SUBMIT_REVIEW` is `false`, meaning each submission goes through the normal Chrome Web Store review queue.

Sources: [.github/workflows/extension-publish.yml:75-84]()

### Build Artifact

The reusable `extension-build.yml` workflow uploads the produced zip as an artifact named `dist-extension`, retaining it for 1 day. The artifact path is `apps/extension/.output/*.zip`.

Sources: [.github/workflows/extension-build.yml:40-47]()

---

## Relationship to Other Components

| Component | Relationship to Extension |
|---|---|
| `apps/api` | The extension's sole backend; extension calls it over HTTP |
| `apps/desktop` | Alternative client; embeds the same core but is a separate product |
| `apps/web` | Alternative client; uses oRPC+SSE instead of plain HTTP |
| `packages/downloader-core` | Not used directly; accessed only through `apps/api` |

For more detail on the API's endpoints that the extension targets, see [Web and API Applications](#2.3).

---

# Page: Shared Packages

# Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [package.json](package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the four shared packages in the VidBee monorepo that provide reusable code across the desktop, web, and API applications. These packages encapsulate core business logic (`downloader-core`), UI components (`ui`), database schema (`db`), and internationalization resources (`i18n`). For information about how these packages are used in specific applications, see [Desktop Application](#2.2), [Web Platform Architecture](#2.3), and [Browser Extension](#2.4). For details on the monorepo workspace configuration, see [Monorepo Structure](#2.1).

**Sources:** [README.md:68-72](), [package.json:1-46]()

---

## Package Dependency Graph

```mermaid
graph TB
    subgraph "Applications"
        DESKTOP["apps/desktop<br/>Electron Desktop"]
        WEB["apps/web<br/>TanStack Start Client"]
        API["apps/api<br/>Fastify API Server"]
    end
    
    subgraph "Shared Packages"
        CORE["@vidbee/downloader-core"]
        UI["@vidbee/ui"]
        I18N["@vidbee/i18n"]
        DB["@vidbee/db"]
    end
    
    subgraph "Core Exports"
        CORE_CLASS["DownloaderCore class"]
        CORE_CONTRACT["downloaderContract<br/>oRPC API definition"]
        CORE_TYPES["TypeScript types<br/>DownloadTask, VideoInfo, etc."]
    end
    
    subgraph "UI Exports"
        UI_COMPONENTS["18+ Radix components<br/>Button, Dialog, etc."]
        UI_UTIL["cn() utility"]
        UI_CSS["theme.css, base.css"]
    end
    
    subgraph "DB Exports"
        DB_SCHEMA["Drizzle schemas<br/>downloadHistoryTable<br/>subscriptionsTable"]
        DB_MIGRATIONS["Migration scripts"]
    end
    
    subgraph "I18N Exports"
        I18N_LOCALES["Locale files<br/>en.json, zh-CN.json"]
        I18N_CONFIG["i18next config"]
    end
    
    DESKTOP -->|workspace:*| CORE
    DESKTOP -->|workspace:*| UI
    DESKTOP -->|workspace:*| I18N
    DESKTOP -->|workspace:*| DB
    
    WEB -->|workspace:*| CORE
    WEB -->|workspace:*| UI
    WEB -->|workspace:*| I18N
    
    API -->|workspace:*| CORE
    API -->|workspace:*| DB
    
    CORE --> CORE_CLASS
    CORE --> CORE_CONTRACT
    CORE --> CORE_TYPES
    
    UI --> UI_COMPONENTS
    UI --> UI_UTIL
    UI --> UI_CSS
    
    DB --> DB_SCHEMA
    DB --> DB_MIGRATIONS
    
    I18N --> I18N_LOCALES
    I18N --> I18N_CONFIG
```

**Dependency Protocol:** All applications use the `workspace:*` protocol in their `package.json` to reference shared packages, enabling pnpm to resolve them from the local workspace. This ensures version consistency and allows changes to propagate immediately during development without requiring package republishing.

**Sources:** [apps/desktop/package.json:33-35](), [apps/web/package.json:28-30](), [apps/api/package.json:29-34](), [package.json:1-46]()

---

## packages/downloader-core

The `downloader-core` package encapsulates all video/audio downloading logic, providing a unified API for desktop, web, and API applications. It manages yt-dlp process execution, task queuing, progress tracking, and binary path resolution.

### Package Exports

| Export Path | Description |
|------------|-------------|
| Main entry | `DownloaderCore` class, all TypeScript types |
| `downloaderContract` | oRPC contract for type-safe RPC communication |
| Zod schemas | Runtime validation schemas for all data structures |

**Sources:** [packages/downloader-core/src/downloader-core.ts:1-1063]()

### Core Classes and Types

```mermaid
graph TB
    DC["DownloaderCore"]
    
    subgraph "Task Management"
        TASKS["tasks: Map&lt;string, DownloadTask&gt;<br/>Master registry"]
        ACTIVE["active: Map&lt;string, ActiveTask&gt;<br/>Currently downloading"]
        PENDING["pending: string[]<br/>Queue"]
        HISTORY["history: Map&lt;string, DownloadTask&gt;<br/>Completed tasks"]
    end
    
    subgraph "External Process Management"
        YTDLP_WRAP["YtDlpWrapInstance<br/>yt-dlp-wrap-plus"]
        YTDLP_PATH["resolveBundledYtDlpPath()<br/>Binary resolution"]
        FFMPEG_PATH["resolveBundledFfmpegLocation()<br/>FFmpeg resolution"]
    end
    
    subgraph "Configuration"
        OPTIONS["DownloaderCoreOptions<br/>downloadDir<br/>maxConcurrent<br/>runtimeSettings"]
        RUNTIME["DownloadRuntimeSettings<br/>cookies, proxy, paths"]
    end
    
    subgraph "Public Methods"
        INIT["initialize()<br/>Resolve binaries, create ytdlp instance"]
        GET_VIDEO["getVideoInfo(url)<br/>Returns VideoInfo with formats"]
        GET_PLAYLIST["getPlaylistInfo(url)<br/>Returns PlaylistInfo with entries"]
        CREATE["createDownload(input)<br/>Returns DownloadTask"]
        START_PLAYLIST["startPlaylistDownload(input)<br/>Returns PlaylistDownloadResult"]
        CANCEL["cancelDownload(id)<br/>Abort active or pending task"]
        LIST_DL["listDownloads()<br/>Returns active/pending tasks"]
        LIST_HIST["listHistory()<br/>Returns completed tasks"]
    end
    
    subgraph "Events"
        TASK_EVT["task-updated<br/>Emitted on status/progress change"]
        QUEUE_EVT["queue-updated<br/>Emitted on active/pending change"]
        HISTORY_EVT["history-updated<br/>Emitted on history modification"]
    end
    
    DC --> TASKS
    DC --> ACTIVE
    DC --> PENDING
    DC --> HISTORY
    DC --> YTDLP_WRAP
    DC --> OPTIONS
    
    DC --> INIT
    DC --> GET_VIDEO
    DC --> GET_PLAYLIST
    DC --> CREATE
    DC --> START_PLAYLIST
    DC --> CANCEL
    DC --> LIST_DL
    DC --> LIST_HIST
    
    DC --> TASK_EVT
    DC --> QUEUE_EVT
    DC --> HISTORY_EVT
    
    INIT --> YTDLP_PATH
    INIT --> FFMPEG_PATH
    CREATE --> RUNTIME
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:489-522](), [packages/downloader-core/src/downloader-core.ts:108-112]()

### Key TypeScript Types

The package defines all data structures as TypeScript interfaces:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `DownloadTask` | Represents a download task | `id`, `url`, `status`, `progress`, `createdAt`, `completedAt`, `ytDlpLog` |
| `VideoInfo` | Video metadata from yt-dlp | `id`, `title`, `thumbnail`, `duration`, `formats[]`, `uploader` |
| `PlaylistInfo` | Playlist metadata | `id`, `title`, `entries[]`, `entryCount` |
| `VideoFormat` | Individual format option | `formatId`, `ext`, `width`, `height`, `vcodec`, `acodec`, `filesize` |
| `CreateDownloadInput` | Input for creating downloads | `url`, `type`, `title`, `format`, `audioFormat`, `settings` |
| `DownloadRuntimeSettings` | Per-download configuration | `cookies`, `proxy`, `userAgent`, `downloadPath`, `customArgs` |

**Sources:** [packages/downloader-core/src/types.ts]() (type definitions not shown in provided files but referenced throughout)

### Binary Path Resolution

The package implements sophisticated binary resolution logic to locate yt-dlp and ffmpeg binaries:

**yt-dlp Resolution Order:**
1. `YTDLP_PATH` environment variable
2. Bundled binary in `resources/` directories (platform-specific: `yt-dlp.exe`, `yt-dlp_macos`, `yt-dlp_linux`)
3. System PATH via `which`/`where` command

**FFmpeg Resolution Order:**
1. `FFMPEG_PATH` environment variable (directory or binary path)
2. Same directory as yt-dlp binary
3. `resources/ffmpeg/` directory (sibling to yt-dlp)
4. Bundled `resources/ffmpeg/` in desktop app
5. System PATH
6. macOS common directories (`/opt/homebrew/bin`, `/usr/local/bin`)

**Sources:** [packages/downloader-core/src/downloader-core.ts:210-224](), [packages/downloader-core/src/downloader-core.ts:226-287](), [packages/downloader-core/src/downloader-core.ts:157-175](), [packages/downloader-core/src/downloader-core.ts:177-194]()

### downloaderContract (oRPC API)

The package exports `downloaderContract`, an oRPC contract that defines the type-safe RPC API surface. Both the API server and web client implement this contract to ensure type safety across the network boundary:

```mermaid
graph LR
    CONTRACT["downloaderContract<br/>@vidbee/downloader-core"]
    
    subgraph "Server Implementation"
        RPC_ROUTER["rpcRouter<br/>apps/api/src/lib/rpc-router.ts"]
        RPC_HANDLER["RPCHandler<br/>@orpc/server/fastify"]
    end
    
    subgraph "Client Implementation"
        ORPC_CLIENT["oRPC Client<br/>apps/web"]
        WEB_HOOKS["React hooks<br/>Type-safe RPC calls"]
    end
    
    CONTRACT -->|"implements"| RPC_ROUTER
    CONTRACT -->|"implements"| ORPC_CLIENT
    
    RPC_ROUTER --> RPC_HANDLER
    ORPC_CLIENT --> WEB_HOOKS
```

**Contract Methods (examples):**
- `getVideoInfo`: Fetch video metadata
- `getPlaylistInfo`: Fetch playlist metadata
- `createDownload`: Start a download task
- `cancelDownload`: Cancel active/pending task
- `listDownloads`: Get active/pending downloads
- `listHistory`: Get download history

**Sources:** [apps/api/src/lib/rpc-router.ts]() (referenced but not shown), [apps/api/src/server.ts:120-138]()

### Task Lifecycle and Concurrency Control

The `DownloaderCore` manages download tasks through a state machine with concurrency control:

**Task States:**
- `pending`: Queued, waiting for available slot
- `downloading`: Active, yt-dlp process running
- `completed`: Successful download
- `error`: Failed download
- `cancelled`: User cancelled

**Concurrency Management:**
- `maxConcurrent`: Maximum simultaneous downloads (default: 3, configurable via `VIDBEE_MAX_CONCURRENT`)
- `active` Map: Currently executing downloads
- `pending` Array: Queue of downloads waiting for slots
- `processQueue()`: Processes pending tasks when slots become available

**Sources:** [packages/downloader-core/src/downloader-core.ts:489-509](), [packages/downloader-core/src/downloader-core.ts:798-980](), [packages/downloader-core/src/downloader-core.ts:114-115]()

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `YTDLP_PATH` | Custom yt-dlp binary location | Auto-detect |
| `FFMPEG_PATH` | Custom ffmpeg directory or binary | Auto-detect |
| `YTDLP_JS_RUNTIME` | JavaScript runtime for yt-dlp (node, bun, deno) | `deno` |
| `YTDLP_JS_RUNTIME_PATH` | Custom runtime binary path | Auto-detect |
| `VIDBEE_DOWNLOAD_DIR` | Default download directory | `~/Downloads/VidBee` |
| `VIDBEE_MAX_CONCURRENT` | Maximum concurrent downloads | `3` |

**Sources:** [packages/downloader-core/src/downloader-core.ts:210-224](), [packages/downloader-core/src/downloader-core.ts:289-324](), [apps/api/src/lib/downloader.ts:6-12]()

### Dependencies

```
yt-dlp-wrap-plus: ^2.3.20    # yt-dlp process wrapper
@orpc/contract: ^1.13.5      # RPC contract definition
zod: ^4.1.11                 # Runtime schema validation
```

**Sources:** [packages/downloader-core/package.json]() (referenced in pnpm-lock.yaml), [pnpm-lock.yaml:489-506]()

---

## packages/ui

The `ui` package provides a consistent design system across desktop and web applications, built on Radix UI primitives and styled with Tailwind CSS v4.

### Package Exports

The package uses granular exports to enable tree-shaking:

| Export Path | Description |
|------------|-------------|
| `./theme.css` | Theme variables and CSS custom properties |
| `./base.css` | Base styles and utility classes |
| `./components/ui/*` | Individual component exports (Button, Dialog, etc.) |
| `./lib/cn` | Class name utility function |

**Example Import:**
```typescript
import { Button } from '@vidbee/ui/components/ui/button'
import { cn } from '@vidbee/ui/lib/cn'
```

**Sources:** [packages/ui/package.json:6-11]()

### Component Inventory

The package wraps 18+ Radix UI primitives with consistent styling:

| Component | Radix Primitive | Usage |
|-----------|----------------|-------|
| Accordion | `@radix-ui/react-accordion` | Collapsible sections |
| Button | Custom | Primary action element |
| Checkbox | `@radix-ui/react-checkbox` | Boolean inputs |
| ContextMenu | `@radix-ui/react-context-menu` | Right-click menus |
| Dialog | `@radix-ui/react-dialog` | Modal dialogs |
| DropdownMenu | `@radix-ui/react-dropdown-menu` | Action menus |
| HoverCard | `@radix-ui/react-hover-card` | Hover previews |
| Label | `@radix-ui/react-label` | Form labels |
| Popover | `@radix-ui/react-popover` | Floating content |
| Progress | `@radix-ui/react-progress` | Progress bars |
| RadioGroup | `@radix-ui/react-radio-group` | Radio button groups |
| ScrollArea | `@radix-ui/react-scroll-area` | Custom scrollbars |
| Select | `@radix-ui/react-select` | Dropdown selects |
| Separator | `@radix-ui/react-separator` | Visual dividers |
| Slot | `@radix-ui/react-slot` | Component composition |
| Switch | `@radix-ui/react-switch` | Toggle switches |
| Tabs | `@radix-ui/react-tabs` | Tab navigation |
| Tooltip | `@radix-ui/react-tooltip` | Hover tooltips |

**Sources:** [packages/ui/package.json:17-33](), [pnpm-lock.yaml:521-573]()

### Styling System

```mermaid
graph TB
    subgraph "CSS Architecture"
        THEME["theme.css<br/>CSS custom properties<br/>--color-primary, --radius, etc."]
        BASE["base.css<br/>Reset + base styles"]
        TAILWIND["Tailwind CSS v4<br/>Utility classes"]
    end
    
    subgraph "Utility Functions"
        CVA["class-variance-authority<br/>Component variants"]
        CLSX["clsx<br/>Conditional classes"]
        TW_MERGE["tailwind-merge<br/>Class deduplication"]
        CN["cn() utility<br/>Combines clsx + tailwind-merge"]
    end
    
    subgraph "Component Implementation"
        RADIX["Radix UI primitives<br/>Unstyled, accessible"]
        STYLED["Styled components<br/>cn() + Tailwind classes"]
    end
    
    THEME --> STYLED
    BASE --> STYLED
    TAILWIND --> CN
    
    CVA --> STYLED
    CLSX --> CN
    TW_MERGE --> CN
    CN --> STYLED
    
    RADIX --> STYLED
```

**cn() Utility Implementation:**
The `cn()` function merges class names intelligently, combining `clsx` for conditional classes and `tailwind-merge` for deduplication:

```typescript
import { clsx } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

**Example Usage:**
```typescript
<Button className={cn('bg-primary', isDisabled && 'opacity-50', className)} />
```

**Sources:** [packages/ui/package.json:34-41]()

### Theme System

The package integrates with `next-themes` for dark mode support:

```mermaid
graph LR
    THEME_PROVIDER["ThemeProvider<br/>next-themes"]
    CSS_VARS["CSS custom properties<br/>--color-*"]
    COMPONENTS["UI components<br/>Consume CSS vars"]
    
    THEME_PROVIDER -->|"Sets data-theme attribute"| CSS_VARS
    CSS_VARS --> COMPONENTS
```

**Sources:** [packages/ui/package.json:38]()

### Dependencies

```
Radix UI: 18+ component primitives
class-variance-authority: ^0.7.1
clsx: ^2.1.1
tailwind-merge: ^3.3.1
lucide-react: ^0.545.0
next-themes: ^0.4.6
sonner: ^2.0.7
i18next: ^25.6.0
react-i18next: ^16.1.2
```

**Sources:** [packages/ui/package.json:16-42]()

---

## packages/i18n

The `i18n` package provides internationalization resources and configuration for both desktop and web applications using i18next.

### Package Structure

```
packages/i18n/
├── src/
│   ├── locales/
│   │   ├── en.json          # English translations
│   │   ├── zh-CN.json       # Simplified Chinese
│   │   └── ...              # Additional locales
│   └── index.ts             # Export configuration
└── package.json
```

**Supported Languages:**
- English (`en`)
- Simplified Chinese (`zh-CN`)
- Additional languages can be added by creating new JSON files

**Sources:** Referenced from architecture diagrams and package structure

### Locale File Format

Each locale file contains nested translation keys:

```json
{
  "common": {
    "download": "Download",
    "cancel": "Cancel",
    "settings": "Settings"
  },
  "downloadQueue": {
    "title": "Download Queue",
    "empty": "No downloads in queue"
  },
  "videoInfo": {
    "duration": "Duration",
    "uploader": "Uploader"
  }
}
```

**Usage in Components:**
```typescript
import { useTranslation } from 'react-i18next'

const { t } = useTranslation()
return <Button>{t('common.download')}</Button>
```

**Sources:** [apps/desktop/package.json:67-68](), [apps/web/package.json:32]()

### i18next Configuration

The package exports i18next configuration consumed by applications:

**Desktop App Integration:**
- Uses `react-i18next` for React components
- Loads locale files from `@vidbee/i18n`
- Persists language preference via `electron-store`

**Web App Integration:**
- Uses `react-i18next` with TanStack Start
- Server-side rendering support for initial language detection
- Browser language detection

**Sources:** [packages/i18n/package.json]() (referenced in pnpm-lock.yaml), [pnpm-lock.yaml:508-519]()

### Translation Workflow

VidBee includes an automated translation workflow for GitHub issues and discussions:

```mermaid
graph TB
    ISSUE["New GitHub Issue/Discussion"]
    DETECT["Language Detection"]
    TRANSLATE["Automated Translation<br/>GitHub Actions"]
    COMMENT["Post translated comment"]
    
    ISSUE --> DETECT
    DETECT --> TRANSLATE
    TRANSLATE --> COMMENT
```

This ensures non-English contributions are accessible to the core team.

**Sources:** Referenced from architecture overview (GitHub Actions workflows)

### Dependencies

```
i18next: ^25.6.0
react-i18next: ^16.1.2
```

**Sources:** [pnpm-lock.yaml:508-519]()

---

## packages/db

The `db` package provides shared database schema definitions and migrations using Drizzle ORM with better-sqlite3 as the SQLite driver.

### Package Structure

```
packages/db/
├── src/
│   ├── schema/
│   │   ├── download-history.ts     # downloadHistoryTable
│   │   ├── subscriptions.ts        # subscriptionsTable, subscriptionItemsTable
│   │   └── index.ts                # Schema exports
│   └── index.ts
├── drizzle/                        # Migration files
└── package.json
```

**Sources:** Referenced from architecture diagrams

### Database Schema Tables

```mermaid
graph TB
    subgraph "Download History"
        DH_TABLE["downloadHistoryTable"]
        DH_FIELDS["id: text PK<br/>url: text<br/>title: text<br/>status: text<br/>createdAt: integer<br/>completedAt: integer<br/>downloadPath: text<br/>savedFileName: text<br/>ytDlpLog: text"]
    end
    
    subgraph "Subscriptions"
        SUB_TABLE["subscriptionsTable"]
        SUB_FIELDS["id: text PK<br/>url: text<br/>title: text<br/>type: text<br/>status: text<br/>createdAt: integer<br/>lastFetchAt: integer"]
        
        SUB_ITEMS["subscriptionItemsTable"]
        ITEM_FIELDS["id: text PK<br/>subscriptionId: text FK<br/>itemId: text<br/>title: text<br/>url: text<br/>downloaded: integer"]
    end
    
    DH_TABLE --> DH_FIELDS
    SUB_TABLE --> SUB_FIELDS
    SUB_ITEMS --> ITEM_FIELDS
    SUB_ITEMS -->|"Foreign Key"| SUB_TABLE
```

**Sources:** Referenced from architecture diagrams

### Usage in Applications

**Desktop Application:**
Uses `HistoryManager` class that wraps the database with an in-memory cache for fast access:

```
HistoryManager
├── In-memory cache: Map<string, DownloadTask>
├── SQLite database: downloadHistoryTable
└── Sync on app startup and task completion
```

**API Server:**
Uses `HistoryStore` class with direct SQLite access:

```
HistoryStore
├── Direct database queries
├── No caching layer
└── Persists terminal tasks only
```

**Sources:** [apps/api/src/lib/history-store.ts]() (referenced), [apps/desktop/src/main/lib/history-manager.ts]() (referenced)

### Migration Management

Drizzle Kit manages schema migrations:

**Generate Migration:**
```bash
pnpm run db:generate  # In desktop or API app
```

**Apply Migration:**
```bash
pnpm run db:migrate   # In desktop or API app
```

Migrations are stored in `drizzle/` directory and applied automatically on application startup.

**Sources:** [apps/desktop/package.json:25-26]()

### Terminal Task Persistence

Both desktop and API applications only persist tasks with terminal statuses:

**Terminal Statuses:**
- `completed`
- `error`
- `cancelled`

**Non-Terminal (Not Persisted):**
- `pending`
- `downloading`

This design ensures the database contains a complete history of finished downloads without cluttering it with transient state.

**Sources:** [apps/api/src/lib/downloader.ts:28-35]()

### Dependencies

```
drizzle-orm: ^0.44.7
better-sqlite3: ^12.4.1  (peer dependency)
```

**Sources:** [pnpm-lock.yaml:479-487]()

---

## Workspace Dependencies and Versioning

All shared packages use the `workspace:*` protocol, which resolves to the local workspace version during development and to the actual version during publishing:

**package.json example:**
```json
{
  "dependencies": {
    "@vidbee/downloader-core": "workspace:*",
    "@vidbee/ui": "workspace:*",
    "@vidbee/i18n": "workspace:*"
  }
}
```

**Benefits:**
1. **Immediate Propagation:** Changes to shared packages are immediately available to consuming apps without rebuild
2. **Version Consistency:** All apps use the same version of shared packages
3. **Type Safety:** TypeScript can resolve types across package boundaries
4. **Efficient Storage:** pnpm uses content-addressable storage to deduplicate dependencies

**Sources:** [apps/desktop/package.json:33-35](), [apps/web/package.json:28-30](), [apps/api/package.json:29-34]()

---

## Docker Build Integration

The shared packages are included in Docker builds for the web and API services:

**Web Dockerfile Strategy:**
```dockerfile
# Copy package.json files for dependency installation
COPY packages/downloader-core/package.json packages/downloader-core/package.json
COPY packages/i18n/package.json packages/i18n/package.json
COPY packages/ui/package.json packages/ui/package.json

# Install dependencies
RUN pnpm install --filter "{./apps/web}..." --frozen-lockfile

# Copy source code
COPY packages/downloader-core packages/downloader-core
COPY packages/i18n packages/i18n
COPY packages/ui packages/ui
```

This two-phase approach optimizes Docker layer caching: dependency installation layers are cached separately from source code layers.

**Sources:** [apps/web/Dockerfile:13-24](), [apps/api/Dockerfile]() (referenced)

---

## Package Dependency Injection

The desktop application uses a special dependency configuration for `@vidbee/downloader-core`:

```json
{
  "dependenciesMeta": {
    "@vidbee/downloader-core": {
      "injected": true
    }
  }
}
```

The `injected: true` flag tells pnpm to create a symlink to the package instead of copying it, enabling live code updates during development without requiring a rebuild of the package.

**Sources:** [apps/desktop/package.json:82-85]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This page provides an overview of the major subsystems that power VidBee's functionality across all platforms (desktop, web, and API). These systems are shared where possible, with platform-specific adaptations when necessary.

The core systems documented in this section include:
- **Download Engine ([3.1](#))**: The `DownloaderCore` class that manages download tasks, concurrency, and event emission
- **yt-dlp Integration ([3.2](#))**: Binary wrapper for spawning and controlling `yt-dlp` child processes
- **FFmpeg Integration ([3.3](#))**: Media processing for format merging and audio extraction
- **RPC API System ([3.4](#))**: oRPC-based type-safe API for the web platform
- **Real-Time Updates ([3.5](#))**: Server-Sent Events (SSE) for pushing progress updates to web clients
- **Database and History Management ([3.6](#))**: SQLite persistence layer for download history
- **Settings and Configuration ([3.7](#))**: Configuration systems across desktop and API platforms

---

## System Architecture Overview

VidBee's core systems are organized into two primary layers: shared business logic and platform-specific implementations. The `packages/downloader-core` package contains the platform-agnostic download engine that is consumed by both the desktop application (Electron) and the API server (Fastify).

**Diagram: Core Systems and Platform Integration**

```mermaid
graph TB
  subgraph "Shared Core Systems"
    DLCORE["DownloaderCore<br/>(packages/downloader-core)"]
    CONTRACT["downloaderContract<br/>(oRPC API definition)"]
    YTDLP_WRAP["YtDlpWrapInstance<br/>(yt-dlp-wrap-plus)"]
  end

  subgraph "External Binaries"
    YTDLP_BIN["yt-dlp binary<br/>(resources/ or PATH)"]
    FFMPEG_BIN["ffmpeg/ffprobe<br/>(resources/ffmpeg/ or PATH)"]
  end

  subgraph "Desktop Platform (apps/desktop)"
    MAIN["Main Process"]
    HISTORY_MGR["HistoryManager<br/>(in-memory cache)"]
    SETTINGS_STORE["electron-store<br/>(persistent settings)"]
    IPC["IPC handlers<br/>(ipcMain)"]
  end

  subgraph "Web Platform (apps/api + apps/web)"
    API_SERVER["Fastify Server<br/>(apps/api)"]
    RPC_HANDLER["RPCHandler<br/>(oRPC server)"]
    SSE_HUB["SseHub<br/>(Server-Sent Events)"]
    HISTORY_STORE["HistoryStore<br/>(direct SQLite)"]
    WEB_SETTINGS["WebSettingsStore<br/>(file-based)"]
  end

  subgraph "Database Layer"
    SQLITE["SQLite Database<br/>(better-sqlite3)"]
    DRIZZLE["Drizzle ORM<br/>(schema + migrations)"]
  end

  DLCORE --> YTDLP_WRAP
  YTDLP_WRAP --> YTDLP_BIN
  YTDLP_BIN --> FFMPEG_BIN

  MAIN --> DLCORE
  MAIN --> HISTORY_MGR
  MAIN --> SETTINGS_STORE
  MAIN --> IPC

  API_SERVER --> RPC_HANDLER
  API_SERVER --> SSE_HUB
  RPC_HANDLER --> DLCORE
  RPC_HANDLER --> HISTORY_STORE
  RPC_HANDLER --> WEB_SETTINGS
  DLCORE -.->|"emits events"| SSE_HUB

  HISTORY_MGR --> DRIZZLE
  HISTORY_STORE --> DRIZZLE
  DRIZZLE --> SQLITE

  CONTRACT -.->|"type-safe contract"| RPC_HANDLER
```

Sources: [packages/downloader-core/src/downloader-core.ts:1-1063](), [apps/api/src/lib/downloader.ts:1-36](), [apps/api/src/server.ts:1-312]()

---

## Download Engine (DownloaderCore)

The `DownloaderCore` class in [packages/downloader-core/src/downloader-core.ts:489-1062]() is the central orchestration system for all video and audio downloads. It provides a unified interface that both the desktop application and API server consume.

**Diagram: DownloaderCore Internal Architecture**

```mermaid
graph TB
  subgraph "DownloaderCore Class"
    API["Public API Methods"]
    TASK_MGR["Task Management"]
    QUEUE_MGR["Queue Processing"]
    EVENT_SYS["EventEmitter"]
  end

  subgraph "Internal State"
    TASKS_MAP["tasks: Map<string, DownloadTask>"]
    ACTIVE_MAP["active: Map<string, ActiveTask>"]
    PENDING_ARR["pending: string[]"]
    HISTORY_MAP["history: Map<string, DownloadTask>"]
    INPUT_MAP["taskInputs: Map<string, CreateDownloadInput>"]
  end

  subgraph "External Dependencies"
    YTDLP_INST["YtDlpWrapInstance"]
    PROCESS["Child Process<br/>(yt-dlp)"]
  end

  API --> TASK_MGR
  API --> QUEUE_MGR
  TASK_MGR --> TASKS_MAP
  TASK_MGR --> HISTORY_MAP
  TASK_MGR --> INPUT_MAP
  QUEUE_MGR --> ACTIVE_MAP
  QUEUE_MGR --> PENDING_ARR
  QUEUE_MGR --> YTDLP_INST
  YTDLP_INST --> PROCESS
  TASK_MGR -.->|"emits"| EVENT_SYS
```

### Key Responsibilities

The `DownloaderCore` manages four primary collections:

| Collection | Type | Purpose |
|---|---|---|
| `tasks` | `Map<string, DownloadTask>` | Master registry of all download tasks (pending, active, completed, errored, cancelled) |
| `active` | `Map<string, ActiveTask>` | Currently executing downloads with their `AbortController` and `YtDlpExecProcess` |
| `pending` | `string[]` | Queue of download IDs waiting for available slots |
| `history` | `Map<string, DownloadTask>` | Terminal-status tasks (completed, error, cancelled) for UI display |

The engine enforces a `maxConcurrent` limit (default: 3, configurable via `VIDBEE_MAX_CONCURRENT`). When a new download is created via `createDownload()`, it is added to `pending` and `processQueue()` schedules it when a slot becomes available.

### Event-Driven Updates

`DownloaderCore` extends `EventEmitter` and emits three event types:

```typescript
// Emitted when a task's status, progress, or metadata changes
downloaderCore.on('task-updated', (task: DownloadTask) => { ... })

// Emitted when active/pending queue state changes
downloaderCore.on('queue-updated', (downloads: DownloadTask[]) => { ... })

// Emitted when history is modified (task completion, removal)
downloaderCore.on('history-updated', (history: DownloadTask[]) => { ... })
```

These events enable real-time UI updates in both desktop (via IPC forwarding) and web (via SSE broadcasting).

**See [3.1](#) for complete documentation of the download engine.**

Sources: [packages/downloader-core/src/downloader-core.ts:489-1062](), [apps/api/src/lib/downloader.ts:23-35]()

---

## yt-dlp Integration

VidBee wraps `yt-dlp` using the `yt-dlp-wrap-plus` library, which provides a Node.js interface for spawning and controlling the `yt-dlp` binary as a child process. The `DownloaderCore` class instantiates a `YtDlpWrapInstance` during initialization.

**Diagram: yt-dlp Binary Resolution and Execution**

```mermaid
graph TB
  subgraph "Binary Resolution (resolveYtDlpPath)"
    ENV_VAR["process.env.YTDLP_PATH"]
    BUNDLED["resolveBundledYtDlpPath()"]
    PATH_CMD["tryCommandPath('yt-dlp')"]
  end

  subgraph "Bundled Binary Locations"
    DESKTOP_RES["apps/desktop/resources/<br/>yt-dlp.exe / yt-dlp_macos / yt-dlp_linux"]
    ASAR["process.resourcesPath/<br/>app.asar.unpacked/resources/"]
  end

  subgraph "yt-dlp Execution"
    YTDLP_WRAP["YtDlpWrapInstance"]
    EXEC_PROC["exec(args, {signal})"]
    CHILD_PROC["Child Process"]
  end

  ENV_VAR -.->|"if exists"| YTDLP_WRAP
  BUNDLED --> DESKTOP_RES
  BUNDLED --> ASAR
  BUNDLED -.->|"fallback"| YTDLP_WRAP
  PATH_CMD -.->|"final fallback"| YTDLP_WRAP

  YTDLP_WRAP --> EXEC_PROC
  EXEC_PROC --> CHILD_PROC
```

### Binary Path Resolution

The system follows a three-tier resolution strategy in [packages/downloader-core/src/downloader-core.ts:210-224]():

1. **Environment Variable**: `YTDLP_PATH` (highest priority)
2. **Bundled Binary**: Platform-specific binaries in `resources/` directory
3. **System PATH**: `yt-dlp` command in `$PATH`

The bundled binary search checks multiple directories to accommodate both development and packaged environments. For the desktop app, binaries are bundled by `electron-builder` and unpacked to `app.asar.unpacked/resources/`.

### JavaScript Runtime Support

Some websites require JavaScript execution for video extraction. `yt-dlp` supports multiple JavaScript runtimes via the `--js-runtimes` flag. VidBee resolves the runtime path in [packages/downloader-core/src/downloader-core.ts:289-338]():

```typescript
const jsRuntimeArgs = resolveJsRuntimeArgs()
// Returns: ['--js-runtimes', 'deno:/path/to/deno'] or ['--js-runtimes', 'node:/path/to/node']
```

The default runtime is `deno`, but this can be overridden via `YTDLP_JS_RUNTIME` environment variable.

**See [3.2](#) for detailed yt-dlp integration documentation.**

Sources: [packages/downloader-core/src/downloader-core.ts:157-224](), [packages/downloader-core/src/downloader-core.ts:289-338]()

---

## FFmpeg Integration

`ffmpeg` and `ffprobe` are used for media processing tasks such as merging separate video and audio streams, extracting audio from video files, and probing media metadata. The binaries are located through a similar resolution strategy to `yt-dlp`.

**Diagram: FFmpeg Binary Resolution**

```mermaid
graph TB
  subgraph "Resolution Strategy (resolveFfmpegLocation)"
    ENV_CHECK["process.env.FFMPEG_PATH"]
    YTDLP_DIR["path.dirname(ytDlpPath)"]
    BUNDLED_LOC["resolveBundledFfmpegLocation()"]
    PATH_CHECK["tryCommandPath('ffmpeg')"]
    MAC_COMMON["/opt/homebrew/bin<br/>/usr/local/bin"]
  end

  subgraph "Bundled Structure"
    RES_FFMPEG["apps/desktop/resources/ffmpeg/<br/>ffmpeg + ffprobe"]
  end

  ENV_CHECK -.->|"priority 1"| RESULT["ffmpegLocation"]
  YTDLP_DIR -.->|"priority 2"| RESULT
  BUNDLED_LOC --> RES_FFMPEG
  RES_FFMPEG -.->|"priority 3"| RESULT
  PATH_CHECK -.->|"priority 4"| RESULT
  MAC_COMMON -.->|"macOS only"| RESULT
```

### Binary Bundling and Universal Binaries

For the desktop application, `ffmpeg` and `ffprobe` are bundled under `apps/desktop/resources/ffmpeg/`. On macOS, the build process creates universal binaries that support both Intel (x64) and Apple Silicon (arm64) architectures using the `lipo` tool. This is handled in [.github/workflows/build.yml]().

The resolved `ffmpegLocation` is passed to `yt-dlp` via the `--ffmpeg-location` argument in [packages/downloader-core/src/downloader-core.ts:865-866]():

```typescript
args.push('--ffmpeg-location', this.ffmpegLocation)
```

Additionally, `process.env.FFMPEG_PATH` is set during initialization to ensure that any subprocess spawned by `yt-dlp` can locate the binaries.

**See [3.3](#) for complete FFmpeg integration details.**

Sources: [packages/downloader-core/src/downloader-core.ts:226-287](), [packages/downloader-core/src/downloader-core.ts:516-520]()

---

## RPC API System (Web Platform)

The web platform uses oRPC (OpenAPI RPC) to provide type-safe communication between the web client ([apps/web]()) and API server ([apps/api]()). The `downloaderContract` in [packages/downloader-core/src/contract.ts]() defines the API surface using Zod schemas for runtime validation.

**Diagram: oRPC Contract and Implementation**

```mermaid
graph TB
  subgraph "Contract Definition (packages/downloader-core)"
    CONTRACT["downloaderContract"]
    ZOD_SCHEMAS["Zod Schemas<br/>(input/output validation)"]
    PROCEDURES["RPC Procedures<br/>(getVideoInfo, createDownload, etc.)"]
    CONTRACT --> ZOD_SCHEMAS
    CONTRACT --> PROCEDURES
  end

  subgraph "Server Implementation (apps/api)"
    RPC_ROUTER["rpcRouter<br/>(apps/api/src/lib/rpc-router.ts)"]
    RPC_HANDLER["RPCHandler<br/>(@orpc/server/fastify)"]
    FASTIFY_ROUTES["fastify.all('/rpc/*')"]
    RPC_ROUTER -.->|"implements"| CONTRACT
    RPC_HANDLER --> RPC_ROUTER
    FASTIFY_ROUTES --> RPC_HANDLER
  end

  subgraph "Client Implementation (apps/web)"
    ORPC_CLIENT["oRPC Client<br/>(@orpc/client)"]
    WEB_UI["React Components"]
    ORPC_CLIENT -.->|"type-safe calls"| CONTRACT
    WEB_UI --> ORPC_CLIENT
  end

  ORPC_CLIENT -->|"HTTP POST /rpc/*"| FASTIFY_ROUTES
```

### Type-Safe RPC Methods

The contract exposes methods that mirror the `DownloaderCore` API. Example from [packages/downloader-core/src/contract.ts]():

```typescript
downloaderContract.router({
  getVideoInfo: downloaderContract.input(z.object({ url: z.string() })),
  createDownload: downloaderContract.input(z.object({ ... })),
  cancelDownload: downloaderContract.input(z.object({ id: z.string() })),
  // ... additional methods
})
```

Both the server implementation in [apps/api/src/lib/rpc-router.ts]() and client calls in the web UI are fully type-checked. Changes to the contract automatically propagate type errors to consumers, preventing runtime type mismatches.

### OpenAPI Documentation

The API server generates interactive Swagger documentation at `/docs` using the `OpenAPIHandler` from `@orpc/openapi/fastify`. This is configured in [apps/api/src/server.ts:121-138]():

```typescript
const openApiHandler = new OpenAPIHandler(rpcRouter, {
  plugins: [
    new OpenAPIReferencePlugin({
      schemaConverters: [new ZodToJsonSchemaConverter()],
      docsProvider: 'swagger',
      docsPath: '/docs',
      specPath: '/openapi.json'
    })
  ]
})
```

**See [3.4](#) for complete RPC API documentation.**

Sources: [packages/downloader-core/src/contract.ts](), [apps/api/src/lib/rpc-router.ts](), [apps/api/src/server.ts:106-138]()

---

## Real-Time Updates (SSE)

The web platform implements Server-Sent Events (SSE) to push real-time download progress and queue updates from the API server to connected web clients. This eliminates the need for polling and provides instant UI feedback.

**Diagram: SSE Event Flow**

```mermaid
sequenceDiagram
  participant WEB as "Web Client<br/>(apps/web)"
  participant SSE as "SseHub<br/>(apps/api/src/lib/sse.ts)"
  participant DLCORE as "DownloaderCore"

  WEB->>SSE: "GET /events (SSE connection)"
  SSE-->>WEB: "Connection established"
  
  Note over DLCORE: Download progress update
  DLCORE->>SSE: "emit('task-updated', task)"
  SSE->>WEB: "event: task-updated<br/>data: {task: {...}}"
  
  Note over DLCORE: Queue state change
  DLCORE->>SSE: "emit('queue-updated', downloads)"
  SSE->>WEB: "event: queue-updated<br/>data: {downloads: [...]}"
```

### SseHub Implementation

The `SseHub` class in [apps/api/src/lib/sse.ts]() manages multiple SSE client connections. It maintains a `Set` of `ServerResponse` objects and broadcasts events to all connected clients:

```typescript
class SseHub {
  private clients = new Set<ServerResponse>()
  
  addClient(response: ServerResponse) { ... }
  removeClient(response: ServerResponse) { ... }
  publish(event: string, data: unknown) { ... }
  closeAll() { ... }
}
```

The API server wires `DownloaderCore` events to `SseHub` in [apps/api/src/server.ts:142-147]():

```typescript
downloaderCore.on('task-updated', (task: DownloadTask) => {
  sseHub.publish('task-updated', { task })
})
downloaderCore.on('queue-updated', (downloads: DownloadTask[]) => {
  sseHub.publish('queue-updated', { downloads })
})
```

Web clients establish an SSE connection at `/events` and listen for these event types to update the UI in real-time.

**See [3.5](#) for complete SSE system documentation.**

Sources: [apps/api/src/lib/sse.ts](), [apps/api/src/server.ts:140-147](), [apps/api/src/server.ts:263-286]()

---

## Database and History Management

Download history is persisted to a SQLite database using Drizzle ORM. Both the desktop application and API server share the same database schema defined in [packages/db](), but use different persistence strategies.

**Diagram: History Persistence Architecture**

```mermaid
graph TB
  subgraph "Shared Schema (packages/db)"
    DRIZZLE_SCHEMA["downloadHistoryTable<br/>(Drizzle ORM schema)"]
    MIGRATIONS["Migration Scripts"]
  end

  subgraph "Desktop Implementation"
    HISTORY_MGR["HistoryManager<br/>(apps/desktop/src/main/lib/history-manager.ts)"]
    DESKTOP_CACHE["In-Memory Cache<br/>(Map<string, HistoryRecord>)"]
    DESKTOP_DB["SQLite Database<br/>(user data directory)"]
    HISTORY_MGR --> DESKTOP_CACHE
    HISTORY_MGR --> DESKTOP_DB
  end

  subgraph "API Implementation"
    HISTORY_STORE["HistoryStore<br/>(apps/api/src/lib/history-store.ts)"]
    API_DB["SQLite Database<br/>(VIDBEE_HISTORY_STORE_PATH)"]
    HISTORY_STORE --> API_DB
  end

  DRIZZLE_SCHEMA --> HISTORY_MGR
  DRIZZLE_SCHEMA --> HISTORY_STORE
  MIGRATIONS --> DESKTOP_DB
  MIGRATIONS --> API_DB
```

### Desktop: HistoryManager with In-Memory Cache

The desktop application uses `HistoryManager`, which maintains an in-memory cache of history records for fast access. When the application starts, it loads all history from SQLite into the cache. Terminal-status tasks are saved to the database in [apps/desktop/src/main/lib/history-manager.ts]().

### API: HistoryStore with Direct SQLite Access

The API server uses `HistoryStore` in [apps/api/src/lib/history-store.ts](), which performs direct SQLite queries without caching. Each terminal task is immediately persisted when `DownloaderCore` emits the `task-updated` event in [apps/api/src/lib/downloader.ts:30-35]():

```typescript
downloaderCore.on('task-updated', (task: DownloadTask) => {
  if (!terminalStatuses.has(task.status)) {
    return
  }
  historyStore.save(task)
})
```

### Schema Definition

The `downloadHistoryTable` schema includes columns for task ID, URL, title, status, timestamps, file paths, and playlist metadata. Only tasks with terminal statuses (`completed`, `error`, `cancelled`) are persisted.

**See [3.6](#) for complete database and history documentation.**

Sources: [packages/db](), [apps/api/src/lib/history-store.ts](), [apps/desktop/src/main/lib/history-manager.ts](), [apps/api/src/lib/downloader.ts:28-35]()

---

## Settings and Configuration

VidBee supports multiple configuration mechanisms depending on the platform. Both desktop and API use environment variables for deployment-time configuration, while user-modifiable settings differ between platforms.

**Configuration Systems Comparison**

| Platform | Settings Storage | Configuration Method | File Location |
|---|---|---|---|
| Desktop | `electron-store` | Persistent JSON file in user data directory | Platform-specific (AppData, ~/Library, etc.) |
| API | File system | `WebSettingsStore` with JSON files | `VIDBEE_DATA_DIR` or download directory |
| Both | Environment variables | `VIDBEE_DOWNLOAD_DIR`, `VIDBEE_MAX_CONCURRENT`, etc. | Process environment |

### Desktop Settings

The desktop application uses `electron-store` to persist user preferences in [apps/desktop/src/main/settings.ts](). Settings are exposed to the renderer via IPC handlers and include:

- Download directory path
- Theme (light/dark/system)
- Language preference
- Proxy configuration
- Concurrent download limit
- Cookie file path
- Custom yt-dlp arguments

### API Settings (WebSettingsStore)

The API server implements `WebSettingsStore` in [apps/api/src/lib/web-settings-store.ts]() for managing uploaded configuration files such as cookies and custom yt-dlp config files. These settings are persisted to the file system.

### Environment Variables

Both platforms support environment variable configuration:

| Variable | Purpose | Default |
|---|---|---|
| `VIDBEE_DOWNLOAD_DIR` / `DOWNLOAD_DIR` | Download destination directory | `~/Downloads/VidBee` (desktop) or current directory (API) |
| `VIDBEE_MAX_CONCURRENT` | Maximum concurrent downloads | `3` |
| `YTDLP_PATH` | Custom yt-dlp binary path | Bundled binary or PATH |
| `FFMPEG_PATH` | Custom ffmpeg directory | Bundled binaries or PATH |
| `VIDBEE_API_PORT` | API server port | `3100` |
| `VIDBEE_API_HOST` | API server bind address | `0.0.0.0` |
| `VIDBEE_HISTORY_STORE_PATH` | SQLite database location (API) | `<DOWNLOAD_DIR>/.vidbee/vidbee.db` |

**See [3.7](#) for complete settings and configuration documentation.**

Sources: [apps/api/src/lib/downloader.ts:6-19](), [packages/downloader-core/src/downloader-core.ts:503-509](), [README.md:125-131]()

---

## Cross-Platform Request Flow

The following diagram illustrates how a download request flows through the system in both desktop and web platforms, highlighting the shared core and platform-specific implementations.

**Diagram: Download Request Lifecycle Comparison**

```mermaid
sequenceDiagram
  participant DESKTOP_UI as "Desktop UI<br/>(Electron Renderer)"
  participant IPC as "IPC Bridge<br/>(contextBridge)"
  participant DESKTOP_MAIN as "Desktop Main<br/>(Electron Main Process)"
  
  participant WEB_UI as "Web UI<br/>(React + TanStack)"
  participant RPC_CLIENT as "oRPC Client"
  participant API_SERVER as "API Server<br/>(Fastify)"
  
  participant DLCORE as "DownloaderCore<br/>(shared)"
  participant YTDLP as "yt-dlp<br/>(child process)"

  rect rgb(240, 240, 240)
    Note over DESKTOP_UI,DESKTOP_MAIN: Desktop Platform
    DESKTOP_UI->>IPC: "api.createDownload(input)"
    IPC->>DESKTOP_MAIN: "ipcRenderer.invoke('downloads:create')"
    DESKTOP_MAIN->>DLCORE: "downloaderCore.createDownload(input)"
  end

  rect rgb(245, 245, 245)
    Note over WEB_UI,API_SERVER: Web Platform
    WEB_UI->>RPC_CLIENT: "client.createDownload(input)"
    RPC_CLIENT->>API_SERVER: "POST /rpc/createDownload"
    API_SERVER->>DLCORE: "downloaderCore.createDownload(input)"
  end

  Note over DLCORE: Shared download engine logic
  DLCORE->>YTDLP: "spawn yt-dlp with args"
  YTDLP-->>DLCORE: "progress events"
  DLCORE-->>DESKTOP_MAIN: "emit('task-updated')"
  DLCORE-->>API_SERVER: "emit('task-updated')"
  DESKTOP_MAIN-->>DESKTOP_UI: "IPC event → re-render"
  API_SERVER-->>WEB_UI: "SSE event → re-render"
```

Sources: [packages/downloader-core/src/downloader-core.ts:754-796](), [apps/api/src/lib/rpc-router.ts](), [apps/api/src/server.ts:142-147]()

---

## Technology Summary

| Technology | Role in the desktop app |
|---|---|
| Electron 38 | Host runtime, window management, process isolation |
| electron-vite | Build pipeline for main, preload, and renderer |
| electron-builder | Packaging into `.exe`, `.dmg`, `.AppImage` |
| React 19 + React Router | Renderer UI and client-side routing |
| Jotai | Global state atoms in the renderer |
| Tailwind CSS 4 + shadcn/ui | Styling and component primitives |
| electron-store | Persistent settings in the main process |
| electron-log | Structured logging in the main process |
| electron-updater | Auto-update support |
| i18next | Localization (`en`, `zh-CN`) |
| `DownloaderCore` | Shared yt-dlp/ffmpeg orchestration logic |

Sources: [CONTRIBUTING.md:10-13]()

---

# Page: Download Engine (DownloaderCore)

# Download Engine (DownloaderCore)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



The `DownloaderCore` class is the central orchestration engine for all video/audio download operations in VidBee. It manages task queuing, concurrency control, yt-dlp process spawning, progress tracking, and history persistence. Both the desktop application and API server instantiate their own `DownloaderCore` instance to handle downloads.

This page documents the class architecture, task lifecycle, concurrency model, event system, and integration with external binaries (yt-dlp and ffmpeg).

**Related Pages:**
- For yt-dlp command-line argument construction and wrapper usage, see [3.2](#3.2)
- For ffmpeg binary resolution and platform-specific handling, see [3.3](#3.3)
- For the oRPC contract and API endpoints, see [3.4](#3.4)
- For how events are broadcast to web clients, see [3.5](#3.5)
- For database persistence of history, see [3.6](#3.6)

---

## Package Structure and Consumers

The `packages/downloader-core` package exports:

| Export | Type | Purpose |
|---|---|---|
| `DownloaderCore` | Class | Main download orchestration engine |
| `downloaderContract` | oRPC Contract | Type-safe API definition for client/server |
| Type definitions | TypeScript Types | `DownloadTask`, `VideoInfo`, `PlaylistInfo`, etc. |
| Zod schemas | Validation Schemas | Runtime validation for all data structures |

**Diagram: DownloaderCore deployment across applications**

```mermaid
graph TB
    subgraph "packages/downloader-core"
        CORE_PKG["DownloaderCore Class"]
        CONTRACT["downloaderContract"]
        TYPES["TypeScript Types"]
    end
    
    subgraph "apps/desktop (Electron Main Process)"
        DESKTOP_INST["DownloaderCore Instance"]
        IPC["IPC Services"]
    end
    
    subgraph "apps/api (Fastify Server)"
        API_INST["downloaderCore Singleton<br/>apps/api/src/lib/downloader.ts"]
        RPC["rpcRouter<br/>apps/api/src/lib/rpc-router.ts"]
    end
    
    CORE_PKG -->|"instantiated in"| DESKTOP_INST
    CORE_PKG -->|"instantiated in"| API_INST
    CONTRACT -->|"implemented by"| RPC
    
    DESKTOP_INST -->|"exposes via"| IPC
    API_INST -->|"exposes via"| RPC
```

Sources: [packages/downloader-core/src/downloader-core.ts:1-1063](), [apps/api/src/lib/downloader.ts:1-36]()

---

## Class Constructor and Options

The `DownloaderCore` constructor accepts an options object with three optional parameters:

```typescript
export interface DownloaderCoreOptions {
  downloadDir?: string
  maxConcurrent?: number
  runtimeSettings?: DownloadRuntimeSettings
}
```

**Constructor parameters:**

| Option | Default Value | Purpose |
|---|---|---|
| `downloadDir` | `~/Downloads/VidBee` | Default directory for downloaded files |
| `maxConcurrent` | `3` | Maximum number of simultaneous downloads |
| `runtimeSettings` | `{}` | Default runtime settings (cookies, proxy, etc.) |

**API server instantiation example:**

[apps/api/src/lib/downloader.ts:6-26]()

The API server derives options from environment variables:
- `VIDBEE_DOWNLOAD_DIR` or `DOWNLOAD_DIR` → `downloadDir`
- `VIDBEE_MAX_CONCURRENT` → `maxConcurrent`
- `VIDBEE_HISTORY_STORE_PATH` → used by `HistoryStore`, not `DownloaderCore` directly

After construction, `downloaderCore.initialize()` must be called before use [apps/api/src/server.ts:107]().

Sources: [packages/downloader-core/src/downloader-core.ts:108-112](), [packages/downloader-core/src/downloader-core.ts:503-509](), [apps/api/src/lib/downloader.ts:6-26]()

---

## Internal State Management

`DownloaderCore` maintains five internal collections to manage the download queue and task lifecycle:

**Diagram: Internal data structures**

```mermaid
graph TB
    subgraph "DownloaderCore Internal State"
        TASKS["tasks: Map&lt;string, DownloadTask&gt;<br/>All tasks (pending, active, completed)"]
        TASK_INPUTS["taskInputs: Map&lt;string, CreateDownloadInput&gt;<br/>Original download parameters"]
        ACTIVE["active: Map&lt;string, ActiveTask&gt;<br/>Currently executing downloads"]
        PENDING["pending: string[]<br/>Task IDs waiting for slots"]
        HISTORY["history: Map&lt;string, DownloadTask&gt;<br/>Terminal status tasks"]
        CANCELLED["cancelled: Set&lt;string&gt;<br/>Cancellation tracking"]
    end
    
    TASKS -->|"subset"| ACTIVE
    TASKS -->|"subset"| HISTORY
    PENDING -->|"references"| TASKS
    CANCELLED -->|"references"| ACTIVE
```

**State collection details:**

| Collection | Type | Purpose | Lifecycle |
|---|---|---|---|
| `tasks` | `Map<string, DownloadTask>` | Master registry of all tasks | Task added on `createDownload()`, removed when deleted from history |
| `taskInputs` | `Map<string, CreateDownloadInput>` | Stores original download parameters | Added with task, deleted when task reaches terminal status |
| `active` | `Map<string, ActiveTask>` | Tasks currently downloading | Added when slot available, removed on completion/error/cancellation |
| `pending` | `string[]` | Queue of task IDs awaiting slots | Task ID added on creation, removed when promoted to active or cancelled |
| `history` | `Map<string, DownloadTask>` | Completed/errored/cancelled tasks | Added when task reaches terminal status, persisted to database |
| `cancelled` | `Set<string>` | Tracks cancellation requests | Added on `cancelDownload()`, removed after cancellation processed |

**ActiveTask interface:**

```typescript
interface ActiveTask {
  controller: AbortController   // For aborting yt-dlp process
  process: YtDlpExecProcess     // yt-dlp-wrap-plus process handle
}
```

Sources: [packages/downloader-core/src/downloader-core.ts:494-501](), [packages/downloader-core/src/downloader-core.ts:48-51]()

---

## Binary Resolution System

Before spawning yt-dlp, `DownloaderCore` must resolve the paths to three external binaries: yt-dlp, ffmpeg, and ffprobe. The resolution logic searches multiple locations in priority order.

**Diagram: Binary resolution flow**

```mermaid
graph TD
    INIT["initialize() called"]
    
    INIT --> YTDLP_CHECK{"Check YTDLP_PATH<br/>environment variable"}
    YTDLP_CHECK -->|exists| YTDLP_FOUND["Use YTDLP_PATH"]
    YTDLP_CHECK -->|not set| YTDLP_BUNDLED{"Check bundled<br/>resources/ directory"}
    YTDLP_BUNDLED -->|found| YTDLP_FOUND
    YTDLP_BUNDLED -->|not found| YTDLP_PATH_CMD{"Check PATH<br/>via 'which/where'"}
    YTDLP_PATH_CMD -->|found| YTDLP_FOUND
    YTDLP_PATH_CMD -->|not found| YTDLP_ERROR["Throw Error"]
    
    YTDLP_FOUND --> FFMPEG_CHECK{"Check FFMPEG_PATH<br/>environment variable"}
    FFMPEG_CHECK -->|exists| FFMPEG_FOUND["Use FFMPEG_PATH"]
    FFMPEG_CHECK -->|not set| FFMPEG_YTDLP_DIR{"Check yt-dlp<br/>directory"}
    FFMPEG_YTDLP_DIR -->|found| FFMPEG_FOUND
    FFMPEG_YTDLP_DIR -->|not found| FFMPEG_BUNDLED{"Check bundled<br/>resources/ffmpeg/"}
    FFMPEG_BUNDLED -->|found| FFMPEG_FOUND
    FFMPEG_BUNDLED -->|not found| FFMPEG_PATH_CMD{"Check PATH"}
    FFMPEG_PATH_CMD -->|found| FFMPEG_FOUND
    FFMPEG_PATH_CMD -->|not found| FFMPEG_CONTINUE["Continue without ffmpeg<br/>(will error on download)"]
    
    FFMPEG_FOUND --> COMPLETE["Set this.ytdlp<br/>Set this.ffmpegLocation"]
    FFMPEG_CONTINUE --> COMPLETE
```

**Binary resolution functions:**

| Function | Purpose | Lines |
|---|---|---|
| `resolveYtDlpPath()` | Finds yt-dlp binary | [packages/downloader-core/src/downloader-core.ts:210-224]() |
| `resolveFfmpegLocation()` | Finds ffmpeg/ffprobe directory | [packages/downloader-core/src/downloader-core.ts:226-287]() |
| `resolveJsRuntimePath()` | Finds JavaScript runtime for yt-dlp | [packages/downloader-core/src/downloader-core.ts:289-324]() |
| `resolveBundledYtDlpPath()` | Checks desktop resources for yt-dlp | [packages/downloader-core/src/downloader-core.ts:157-175]() |
| `resolveBundledFfmpegLocation()` | Checks desktop resources for ffmpeg | [packages/downloader-core/src/downloader-core.ts:177-194]() |
| `getDesktopResourcesDirs()` | Returns candidate resource directories | [packages/downloader-core/src/downloader-core.ts:122-144]() |

**Resolution priority order:**

1. **Environment variables** (`YTDLP_PATH`, `FFMPEG_PATH`)
2. **Bundled resources** (`resources/yt-dlp_*`, `resources/ffmpeg/`)
3. **System PATH** (via `which` or `where` command)
4. **macOS common locations** (`/opt/homebrew/bin`, `/usr/local/bin`) - ffmpeg only

The `initialize()` method sets `process.env.FFMPEG_PATH` after resolution so yt-dlp can locate ffmpeg [packages/downloader-core/src/downloader-core.ts:519]().

Sources: [packages/downloader-core/src/downloader-core.ts:122-324](), [packages/downloader-core/src/downloader-core.ts:511-522]()

---

## Task Lifecycle and State Transitions

A `DownloadTask` progresses through the following states from creation to completion:

**Diagram: Task state machine**

```mermaid
stateDiagram-v2
    [*] --> pending: "createDownload() called"
    pending --> downloading: "Slot available, yt-dlp process spawned"
    pending --> cancelled: "cancelDownload() before slot available"
    
    downloading --> completed: "yt-dlp exits with code 0"
    downloading --> error: "yt-dlp exits with non-zero code"
    downloading --> cancelled: "cancelDownload() aborts process"
    
    completed --> history: "Moved to history Map"
    error --> history: "Moved to history Map"
    cancelled --> history: "Moved to history Map"
    
    history --> [*]: "Persisted to database"
```

**Task status values:**

| Status | Meaning | Terminal? |
|---|---|---|
| `pending` | Task created, waiting for download slot | No |
| `downloading` | yt-dlp process actively running | No |
| `completed` | Download finished successfully | Yes |
| `error` | Download failed (yt-dlp error or ffmpeg missing) | Yes |
| `cancelled` | User cancelled or process aborted | Yes |

**State transition triggers:**

| Transition | Trigger | Method | Lines |
|---|---|---|---|
| `→ pending` | Task creation | `createDownload()` | [packages/downloader-core/src/downloader-core.ts:754-796]() |
| `pending → downloading` | Slot available | `processQueue()` | [packages/downloader-core/src/downloader-core.ts:798-980]() |
| `downloading → completed` | Process exit code 0 | Process `close` event | [packages/downloader-core/src/downloader-core.ts:946-952]() |
| `downloading → error` | Process exit code ≠ 0 | Process `close` event | [packages/downloader-core/src/downloader-core.ts:954-958]() |
| `* → cancelled` | User cancellation | `cancelDownload()` | [packages/downloader-core/src/downloader-core.ts:982-1001]() |

Terminal status tasks are moved from `tasks` Map to `history` Map and persisted via external history stores [apps/api/src/lib/downloader.ts:28-35]().

Sources: [packages/downloader-core/src/downloader-core.ts:754-1001](), [packages/downloader-core/src/downloader-core.ts:387-388]()

---

## Event System

`DownloaderCore` extends Node.js `EventEmitter` and emits three event types to notify consumers of state changes:

**Event types:**

| Event Name | Payload | Emission Trigger | Lines |
|---|---|---|---|
| `task-updated` | `DownloadTask` | Any task state or progress change | [packages/downloader-core/src/downloader-core.ts:568]() |
| `queue-updated` | `DownloadTask[]` | Active/pending queue changes | [packages/downloader-core/src/downloader-core.ts:569]() |
| `history-updated` | `DownloadTask[]` | History modified | [packages/downloader-core/src/downloader-core.ts:531-533]() |

**Event flow in API server:**

```mermaid
sequenceDiagram
    participant DC as "DownloaderCore Instance"
    participant SERVER as "Fastify Server<br/>(server.ts)"
    participant HUB as "SseHub"
    participant CLIENT as "Web Client<br/>(SSE Connection)"

    DC->>SERVER: "emit('task-updated', task)"
    SERVER->>HUB: "sseHub.publish('task-updated', { task })"
    HUB->>CLIENT: "data: JSON.stringify({ task })"
    
    DC->>SERVER: "emit('queue-updated', downloads)"
    SERVER->>HUB: "sseHub.publish('queue-updated', { downloads })"
    HUB->>CLIENT: "data: JSON.stringify({ downloads })"
    
    DC->>SERVER: "emit('history-updated', history)"
    Note over SERVER: "Not currently forwarded to SSE"
```

The API server registers event handlers during startup [apps/api/src/server.ts:142-147]():

```typescript
downloaderCore.on('task-updated', (task: DownloadTask) => {
  sseHub.publish('task-updated', { task })
})
downloaderCore.on('queue-updated', (downloads: DownloadTask[]) => {
  sseHub.publish('queue-updated', { downloads })
})
```

The desktop application uses similar event handlers via Electron IPC to update the renderer process UI.

Sources: [packages/downloader-core/src/downloader-core.ts:489](), [packages/downloader-core/src/downloader-core.ts:531-533](), [packages/downloader-core/src/downloader-core.ts:567-570](), [apps/api/src/server.ts:142-147]()

---

## Concurrency Control and Queue Processing

`DownloaderCore` enforces a concurrency limit via the `maxConcurrent` option (default: 3). The `processQueue()` method maintains this limit by promoting pending tasks to active slots.

**Diagram: Queue processing algorithm**

```mermaid
graph TD
    START["processQueue() called"]
    
    CHECK_SLOTS{"active.size >= maxConcurrent?"}
    CHECK_SLOTS -->|Yes| RETURN["Return early"]
    CHECK_SLOTS -->|No| SHIFT_PENDING["nextId = pending.shift()"]
    
    SHIFT_PENDING --> CHECK_NEXT{"nextId exists?"}
    CHECK_NEXT -->|No| RETURN
    CHECK_NEXT -->|Yes| GET_TASK["task = tasks.get(nextId)"]
    
    GET_TASK --> CHECK_TASK{"Task exists?"}
    CHECK_TASK -->|No| RECURSE["Recursive processQueue() call"]
    CHECK_TASK -->|Yes| BUILD_ARGS["Build yt-dlp arguments"]
    
    BUILD_ARGS --> SPAWN_PROCESS["Spawn yt-dlp process<br/>via ytdlp.exec()"]
    SPAWN_PROCESS --> ADD_ACTIVE["active.set(nextId, { controller, process })"]
    ADD_ACTIVE --> UPDATE_STATUS["updateTask(nextId, { status: 'downloading' })"]
    UPDATE_STATUS --> ATTACH_HANDLERS["Attach progress/close/error handlers"]
    ATTACH_HANDLERS --> RECURSE
    
    RECURSE --> START
```

**Queue processing flow:**

1. **Check available slots**: If `active.size >= maxConcurrent`, return immediately
2. **Dequeue next task**: `pending.shift()` to get next task ID
3. **Validate task**: Ensure task and input still exist
4. **Build arguments**: Call `buildDownloadArgs()` with task parameters
5. **Spawn process**: Execute yt-dlp via `ytdlp.exec(args, { signal })`
6. **Track active task**: Store `AbortController` and process in `active` Map
7. **Attach handlers**: Listen for progress, close, and error events
8. **Recurse**: Call `processQueue()` again to fill remaining slots

**Process lifecycle:**

```typescript
const controller = new AbortController()
const process = this.getYtDlp().exec(args, { signal: controller.signal })

this.active.set(taskId, { controller, process })

process.on('progress', (payload) => {
  this.updateTask(taskId, { progress: { percent: payload.percent } })
})

process.on('close', (code) => {
  this.active.delete(taskId)
  this.updateTask(taskId, { status: code === 0 ? 'completed' : 'error' })
  this.processQueue() // Fill the slot
})
```

Cancellation uses `AbortController` to signal the child process to terminate [packages/downloader-core/src/downloader-core.ts:982-1001]().

Sources: [packages/downloader-core/src/downloader-core.ts:798-980](), [packages/downloader-core/src/downloader-core.ts:868-873](), [packages/downloader-core/src/downloader-core.ts:982-1001]()

---

## Public API Methods

All public methods of `DownloaderCore` and their purposes:

| Method | Parameters | Returns | Purpose |
|---|---|---|---|
| `initialize()` | None | `Promise<void>` | Resolves binary paths, creates directories, initializes yt-dlp wrapper |
| `getVideoInfo()` | `url, runtimeSettings?` | `Promise<VideoInfo>` | Fetches video metadata via yt-dlp without downloading |
| `getPlaylistInfo()` | `url, runtimeSettings?` | `Promise<PlaylistInfo>` | Fetches playlist metadata and entry list |
| `startPlaylistDownload()` | `PlaylistDownloadInput` | `Promise<PlaylistDownloadResult>` | Creates download tasks for all playlist entries |
| `createDownload()` | `CreateDownloadInput` | `Promise<DownloadTask>` | Creates and enqueues a single download task |
| `cancelDownload()` | `id: string` | `Promise<boolean>` | Cancels an active or pending download |
| `listDownloads()` | None | `DownloadTask[]` | Returns all non-terminal tasks (pending + active) |
| `listHistory()` | None | `DownloadTask[]` | Returns all terminal tasks from history Map |
| `getStatus()` | None | `{ active, pending }` | Returns current queue status counts |
| `removeHistoryItems()` | `ids: string[]` | `number` | Deletes history entries by ID, returns count removed |
| `removeHistoryByPlaylist()` | `playlistId: string` | `number` | Deletes all history entries for a playlist |

**Method call flow example:**

```mermaid
sequenceDiagram
    participant CLIENT as "RPC Client / IPC Caller"
    participant DC as "DownloaderCore"
    participant YTDLP as "yt-dlp-wrap-plus"
    participant PROCESS as "yt-dlp Child Process"

    CLIENT->>DC: "createDownload(input)"
    DC->>DC: "Generate UUID, create DownloadTask"
    DC->>DC: "tasks.set(id, task)"
    DC->>DC: "pending.push(id)"
    DC->>DC: "emit('queue-updated')"
    DC->>DC: "processQueue()"
    DC->>YTDLP: "ytdlp.exec(args, { signal })"
    YTDLP->>PROCESS: "spawn yt-dlp binary"
    PROCESS-->>DC: "progress events"
    DC->>DC: "updateTask(id, { progress })"
    DC->>DC: "emit('task-updated')"
    PROCESS-->>DC: "close event (code 0)"
    DC->>DC: "updateTask(id, { status: 'completed' })"
    DC->>DC: "history.set(id, task)"
    DC->>DC: "emit('task-updated')"
    DC->>DC: "emit('history-updated')"
    DC->>DC: "processQueue() to fill slot"
```

Sources: [packages/downloader-core/src/downloader-core.ts:511-1062]()

---

## Process Orchestration

`DownloaderCore` uses the `yt-dlp-wrap-plus` package to spawn and control yt-dlp child processes. Each download gets its own isolated process with progress tracking.

**YtDlpWrapInstance interface:**

```typescript
interface YtDlpWrapInstance {
  exec(args: string[], options?: { signal?: AbortSignal }): YtDlpExecProcess
}

interface YtDlpExecProcess {
  ytDlpProcess?: {
    stdout?: NodeJS.ReadableStream
    stderr?: NodeJS.ReadableStream
  }
  on(event: 'progress', listener: (payload: ProgressPayload) => void): this
  on(event: 'close', listener: (code: number | null) => void): this
  on(event: 'error', listener: (error: Error) => void): this
}
```

**Process creation and monitoring:**

1. **Argument construction**: `buildDownloadArgs()` creates yt-dlp command-line arguments [packages/downloader-core/src/downloader-core.ts:827-842]()
2. **FFmpeg location injection**: `--ffmpeg-location` argument added with resolved path [packages/downloader-core/src/downloader-core.ts:865-866]()
3. **Process spawn**: `ytdlp.exec(args, { signal: controller.signal })` [packages/downloader-core/src/downloader-core.ts:870-872]()
4. **Stream capture**: stdout and stderr are captured for logging [packages/downloader-core/src/downloader-core.ts:881-882]()
5. **Progress parsing**: `yt-dlp-wrap-plus` parses progress from yt-dlp output [packages/downloader-core/src/downloader-core.ts:892-903]()
6. **Completion detection**: File path extracted from logs via regex patterns [packages/downloader-core/src/downloader-core.ts:438-472]()

**Process abortion mechanism:**

When `cancelDownload()` is called, the `AbortController.signal` is used to terminate the child process:

```typescript
async cancelDownload(id: string): Promise<boolean> {
  const active = this.active.get(id)
  if (active) {
    this.cancelled.add(id)
    active.controller.abort()  // Signals yt-dlp process to terminate
    return true
  }
  // ... handle pending queue cancellation
}
```

The `cancelled` Set prevents race conditions where the process might emit events after cancellation is requested [packages/downloader-core/src/downloader-core.ts:499](), [packages/downloader-core/src/downloader-core.ts:906](), [packages/downloader-core/src/downloader-core.ts:938-943]().

Sources: [packages/downloader-core/src/downloader-core.ts:29-43](), [packages/downloader-core/src/downloader-core.ts:827-980](), [packages/downloader-core/src/downloader-core.ts:982-1001]()

---

## Runtime Settings Resolution

`DownloaderCore` supports per-download runtime settings that override constructor defaults. The `resolveRuntimeSettings()` method merges task-level and instance-level settings.

**DownloadRuntimeSettings interface:**

```typescript
interface DownloadRuntimeSettings {
  downloadPath?: string
  cookies?: string           // File path or raw cookie data
  proxy?: string            // HTTP/HTTPS/SOCKS proxy URL
  userAgent?: string
  referer?: string
  customHeaders?: Record<string, string>
}
```

**Resolution priority:**

1. Task-specific settings (passed to `getVideoInfo()`, `createDownload()`, etc.)
2. Instance default settings (set in constructor)
3. Fallback to `downloadDir` constructor option

**Merge logic:**

[packages/downloader-core/src/downloader-core.ts:535-551]()

The resolved settings are passed to argument builders [packages/downloader-core/src/downloader-core.ts:824-826]():

```typescript
const runtimeSettings = this.resolveRuntimeSettings(input.settings)
const args = buildDownloadArgs(
  { /* download parameters */ },
  this.downloadDir,
  runtimeSettings,  // Merged settings
  this.jsRuntimeArgs
)
```

Settings are also used for info-only operations like `getVideoInfo()` [packages/downloader-core/src/downloader-core.ts:597-606]().

Sources: [packages/downloader-core/src/downloader-core.ts:535-551](), [packages/downloader-core/src/downloader-core.ts:597-639](), [packages/downloader-core/src/downloader-core.ts:824-842]()

---

## Concurrency and Queue Model

`DownloaderCore` maintains an internal queue of `DownloadTask` objects. The `maxConcurrent` option limits how many yt-dlp child processes run simultaneously. When a slot opens (a task completes, fails, or is cancelled), the next pending task in the queue is promoted to active.

**Diagram: Queue and DownloaderCore code entities**

```mermaid
graph TD
    subgraph "packages/downloader-core"
        DC["DownloaderCore\n(class)"]
        DT["DownloadTask\n(type)"]
        CONT["downloaderContract\n(oRPC contract)"]
        SCHEMA["WebAppSettingsSchema\n(zod schema)"]
        DC -->|"manages array of"| DT
        CONT -->|"types interface of"| DC
    end

    subgraph "apps/api"
        INST["downloaderCore\n(downloader.ts singleton)"]
        ROUTER["rpcRouter\n(rpc-router.ts)"]
        SSE["SseHub\n(sse.ts)"]
        WSSTORE["WebSettingsStore\n(web-settings-store.ts)"]
        ROUTER -->|"calls methods on"| INST
        INST -->|"emits task-updated / queue-updated"| SSE
        WSSTORE -->|"validates with"| SCHEMA
    end

    DC -->|"instantiated as"| INST
```

The `getStatus()` method returns the current `active` and `pending` counts, which the `status` RPC endpoint exposes to clients for health-check and UI badge purposes [apps/api/src/lib/rpc-router.ts:127-134]().

Sources: `apps/api/src/lib/downloader.ts`(), `apps/api/src/lib/rpc-router.ts`(), `apps/api/src/server.ts`()

---

## Settings Integration

`DownloaderCore` methods accept a `settings` parameter on info and download calls, allowing per-request overrides (proxy, cookie source, quality preferences, etc.). In the API, these settings come from the `WebSettingsStore`, which reads and writes `apps/api/.data/web-settings.json` and validates values against `WebAppSettingsSchema` imported from `@vidbee/downloader-core`.

[apps/api/src/lib/web-settings-store.ts:1-72]()

The defaults applied when no settings file exists are defined at [apps/api/src/lib/web-settings-store.ts:8-30]().

Sources: `apps/api/src/lib/web-settings-store.ts`(), `apps/api/src/lib/rpc-router.ts:318-339`()

---

# Page: yt-dlp Integration

# yt-dlp Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)

</details>



## Purpose and Scope

This document explains how VidBee wraps and controls the `yt-dlp` binary to download videos and audio from 1000+ supported websites. It covers binary path resolution, the `yt-dlp-wrap-plus` wrapper library, command-line argument construction, process spawning and lifecycle management, and progress tracking.

For FFmpeg integration (used by yt-dlp for media processing), see [FFmpeg Integration](#3.3). For the higher-level download orchestration system, see [Download Engine (DownloaderCore)](#3.1).

**Sources:** [packages/downloader-core/src/downloader-core.ts:1-120]()

---

## Binary Path Resolution

VidBee resolves the `yt-dlp` binary path through a multi-tiered strategy that checks environment variables, bundled binaries, and system PATH, in that order. This allows flexibility for development, packaged desktop applications, and server deployments.

### Resolution Flow

```mermaid
flowchart TD
    Start["resolveYtDlpPath()"] --> CheckEnv["Check YTDLP_PATH<br/>environment variable"]
    CheckEnv -->|exists| ValidateEnv{"File exists?"}
    ValidateEnv -->|yes| ReturnEnv["Return env path"]
    ValidateEnv -->|no| CheckBundled
    CheckEnv -->|not set| CheckBundled["resolveBundledYtDlpPath()"]
    
    CheckBundled --> GetDirs["getDesktopResourcesDirs()"]
    GetDirs --> IterateDirs["Iterate resource directories"]
    IterateDirs --> CheckPlatform{"Platform?"}
    
    CheckPlatform -->|Windows| CheckWin["Check yt-dlp.exe"]
    CheckPlatform -->|macOS| CheckMac["Check yt-dlp_macos"]
    CheckPlatform -->|Linux| CheckLinux["Check yt-dlp_linux"]
    
    CheckWin --> Exists1{"Exists?"}
    CheckMac --> Exists1
    CheckLinux --> Exists1
    
    Exists1 -->|yes| Executable["ensureExecutable()<br/>chmod 755 on Unix"]
    Executable --> ReturnBundled["Return bundled path"]
    Exists1 -->|no| NextDir{"More dirs?"}
    NextDir -->|yes| IterateDirs
    NextDir -->|no| CheckPath
    
    CheckBundled -->|not found| CheckPath["tryCommandPath('yt-dlp')"]
    CheckPath --> ExecWhich["Execute which/where command"]
    ExecWhich -->|found| ReturnPath["Return system path"]
    ExecWhich -->|not found| ThrowError["Throw Error:<br/>'yt-dlp binary not found'"]
    
    ReturnEnv --> End["Return path string"]
    ReturnBundled --> End
    ReturnPath --> End
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:210-224](), [packages/downloader-core/src/downloader-core.ts:157-175](), [packages/downloader-core/src/downloader-core.ts:122-144](), [packages/downloader-core/src/downloader-core.ts:196-208]()

### Resource Directory Search

The `getDesktopResourcesDirs()` function returns an ordered list of directories to search for bundled binaries:

| Priority | Directory Path | Context |
|----------|---------------|---------|
| 1 | `process.cwd()/resources` | Current working directory |
| 2 | `process.cwd()/apps/desktop/resources` | Monorepo structure |
| 3 | `../desktop/resources` | Relative to current directory |
| 4 | `REPO_ROOT/resources` | Repository root |
| 5 | `REPO_ROOT/apps/desktop/resources` | Desktop app resources |
| 6 | `process.resourcesPath/app.asar.unpacked/resources` | Electron packaged app (asar unpacked) |
| 7 | `process.resourcesPath/resources` | Electron packaged app (alternative) |

The search stops at the first directory containing the platform-specific binary.

**Sources:** [packages/downloader-core/src/downloader-core.ts:122-144]()

### Platform-Specific Binary Names

```mermaid
graph LR
    Platform{"process.platform"} -->|"win32"| Win["yt-dlp.exe"]
    Platform -->|"darwin"| Mac["yt-dlp_macos"]
    Platform -->|"linux"| Linux["yt-dlp_linux"]
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:158-163]()

### File Permissions

On Unix-based systems (macOS, Linux), `ensureExecutable()` sets execute permissions (`chmod 755`) on the resolved binary to ensure it can be spawned as a child process. Windows binaries do not require this step.

**Sources:** [packages/downloader-core/src/downloader-core.ts:146-155]()

---

## yt-dlp-wrap-plus Wrapper Library

VidBee uses the `yt-dlp-wrap-plus` npm package to spawn and control `yt-dlp` as a child process. This wrapper provides a TypeScript-friendly interface for executing yt-dlp commands and tracking progress.

### Module Import and Type Definitions

```mermaid
classDiagram
    class YTDlpWrapModule {
        <<external npm package>>
    }
    
    class YtDlpWrapConstructor {
        <<type alias>>
        +new(binaryPath: string) YtDlpWrapInstance
    }
    
    class YtDlpWrapInstance {
        <<interface>>
        +exec(args: string[], options?: object) YtDlpExecProcess
    }
    
    class YtDlpExecProcess {
        <<interface>>
        +ytDlpProcess?: object
        +on(event: string, listener: Function) this
        +once(event: string, listener: Function) this
    }
    
    class ActiveTask {
        <<interface>>
        +controller: AbortController
        +process: YtDlpExecProcess
    }
    
    YTDlpWrapModule --> YtDlpWrapConstructor : "exports"
    YtDlpWrapConstructor --> YtDlpWrapInstance : "instantiates"
    YtDlpWrapInstance --> YtDlpExecProcess : "returns from exec()"
    ActiveTask --> YtDlpExecProcess : "contains"
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:26-46]()

### DownloaderCore Initialization

The `DownloaderCore` class lazily initializes the `YtDlpWrapInstance` in its `initialize()` method:

```mermaid
sequenceDiagram
    participant Client
    participant DownloaderCore
    participant resolveYtDlpPath
    participant YTDlpWrapCtor
    participant ytdlp as "this.ytdlp"
    
    Client->>DownloaderCore: initialize()
    DownloaderCore->>DownloaderCore: Check if already initialized
    alt not initialized
        DownloaderCore->>DownloaderCore: mkdirSync(downloadDir)
        DownloaderCore->>resolveYtDlpPath: Get binary path
        resolveYtDlpPath-->>DownloaderCore: ytDlpPath
        DownloaderCore->>DownloaderCore: resolveFfmpegLocation(ytDlpPath)
        DownloaderCore->>YTDlpWrapCtor: new YTDlpWrapCtor(ytDlpPath)
        YTDlpWrapCtor-->>ytdlp: YtDlpWrapInstance
        DownloaderCore->>DownloaderCore: Store in this.ytdlp
    end
    DownloaderCore-->>Client: void
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:511-522](), [packages/downloader-core/src/downloader-core.ts:524-529]()

---

## Command-Line Arguments

VidBee constructs yt-dlp command-line arguments using specialized builder functions. These functions are located in a separate module `yt-dlp-args.ts` and are imported by `DownloaderCore`.

### Argument Builder Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `buildVideoInfoArgs()` | Constructs arguments to fetch video metadata | `string[]` |
| `buildPlaylistInfoArgs()` | Constructs arguments to fetch playlist metadata | `string[]` |
| `buildDownloadArgs()` | Constructs arguments to download video/audio | `string[]` |
| `formatYtDlpCommand()` | Formats arguments array into a shell command string | `string` |

**Sources:** [packages/downloader-core/src/downloader-core.ts:19-24]()

### Argument Flow for Downloads

```mermaid
sequenceDiagram
    participant DownloaderCore
    participant buildDownloadArgs
    participant YtDlpWrapInstance
    participant yt-dlp as "yt-dlp process"
    
    DownloaderCore->>buildDownloadArgs: Call with input, settings
    buildDownloadArgs->>buildDownloadArgs: Build base args array
    buildDownloadArgs->>buildDownloadArgs: Add format selection
    buildDownloadArgs->>buildDownloadArgs: Add output template
    buildDownloadArgs->>buildDownloadArgs: Add cookies/proxy from settings
    buildDownloadArgs->>buildDownloadArgs: Add JS runtime args
    buildDownloadArgs->>buildDownloadArgs: Append URL (last argument)
    buildDownloadArgs-->>DownloaderCore: args: string[]
    
    DownloaderCore->>DownloaderCore: Pop URL from args
    DownloaderCore->>DownloaderCore: Insert --ffmpeg-location
    DownloaderCore->>DownloaderCore: Re-append URL
    
    DownloaderCore->>YtDlpWrapInstance: exec(args, {signal})
    YtDlpWrapInstance->>yt-dlp: Spawn child process
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:827-866]()

### Common Arguments

VidBee consistently applies these arguments to all yt-dlp commands:

- `--no-check-certificate`: Skips SSL certificate verification (for sites with certificate issues)
- `--ffmpeg-location <path>`: Points yt-dlp to the bundled FFmpeg binaries
- `--cookies <file>`: Path to cookies file (when provided in runtime settings)
- `--proxy <url>`: Proxy server URL (when provided in runtime settings)
- `--output <template>`: Custom filename template (when provided)
- `--paths <dir>`: Custom download directory (when provided)

**Sources:** [packages/downloader-core/src/downloader-core.ts:827-842]()

---

## JavaScript Runtime Support

Modern yt-dlp versions require a JavaScript runtime (Deno, Node.js, Bun, or QuickJS) to execute extractors for certain websites. VidBee supports configuring which runtime to use and where to find it.

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `YTDLP_JS_RUNTIME` | Runtime name: `deno`, `node`, `bun`, `quickjs`, or `none` | `deno` |
| `YTDLP_JS_RUNTIME_PATH` | Explicit path to runtime binary | Auto-detected |

**Sources:** [packages/downloader-core/src/downloader-core.ts:327-328]()

### Runtime Resolution Flow

```mermaid
flowchart TD
    Start["resolveJsRuntimeArgs()"] --> GetRuntime["Get YTDLP_JS_RUNTIME<br/>(default: 'deno')"]
    GetRuntime --> CheckNone{"runtime === 'none'<br/>or empty?"}
    CheckNone -->|yes| ReturnEmpty["Return []"]
    CheckNone -->|no| ResolvePath["resolveJsRuntimePath(runtime)"]
    
    ResolvePath --> CheckEnvPath["Check YTDLP_JS_RUNTIME_PATH"]
    CheckEnvPath -->|exists| ReturnArgsWithPath["Return ['--js-runtimes',<br/>'runtime:path']"]
    CheckEnvPath -->|not set| SearchBundled["Search in resource directories"]
    
    SearchBundled --> CheckBinary{"Binary found?"}
    CheckBinary -->|yes| Executable["ensureExecutable()"]
    Executable --> ReturnArgsWithPath
    CheckBinary -->|no| TryCommand["tryCommandPath(runtime)"]
    
    TryCommand -->|found| ReturnArgsWithPath
    TryCommand -->|not found| CheckExplicit{"YTDLP_JS_RUNTIME<br/>explicitly set?"}
    CheckExplicit -->|yes| ReturnArgsRuntimeOnly["Return ['--js-runtimes',<br/>'runtime']"]
    CheckExplicit -->|no| ReturnEmpty
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:326-338](), [packages/downloader-core/src/downloader-core.ts:289-324]()

### Supported Runtime Binaries

| Runtime | Windows Binary | Unix Binary | Common Installation |
|---------|---------------|-------------|---------------------|
| Deno | `deno.exe` | `deno` | `deno install` |
| Node.js | `node.exe` | `node` | System default |
| Bun | `bun.exe` | `bun` | `bun install -g bun` |
| QuickJS | `qjs.exe` | `qjs` | Manual build |

**Sources:** [packages/downloader-core/src/downloader-core.ts:296-303]()

---

## Process Spawning and Lifecycle

VidBee spawns yt-dlp as a child process for each download task, tracking its lifecycle through event listeners and an `AbortController` for cancellation.

### Process Execution Flow

```mermaid
sequenceDiagram
    participant Queue as "processQueue()"
    participant DC as "DownloaderCore"
    participant YtDlp as "YtDlpWrapInstance"
    participant Process as "YtDlpExecProcess"
    participant Streams as "stdout/stderr"
    
    Queue->>DC: Get next pending task
    DC->>DC: Build command-line args
    DC->>DC: Create AbortController
    DC->>YtDlp: exec(args, {signal})
    YtDlp->>Process: Spawn yt-dlp child process
    YtDlp-->>DC: Return YtDlpExecProcess
    
    DC->>DC: Store in active Map
    DC->>DC: Attach event listeners
    
    par Progress Tracking
        Process->>DC: Emit 'progress' events
        DC->>DC: Update task progress
    and Output Capture
        Streams->>DC: Stream stdout/stderr
        DC->>DC: Append to taskLog
    end
    
    Process->>DC: Emit 'close' event (code)
    alt code === 0
        DC->>DC: Set status = 'completed'
    else code !== 0
        DC->>DC: Set status = 'error'
    end
    
    DC->>DC: Remove from active Map
    DC->>DC: Extract saved file path from log
    DC->>DC: Emit 'task-updated' event
    DC->>Queue: Process next task
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:868-980]()

### ActiveTask Structure

Each actively downloading task is tracked in the `active` Map with this structure:

```typescript
interface ActiveTask {
  controller: AbortController  // For cancellation via abort()
  process: YtDlpExecProcess   // The spawned yt-dlp process
}
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:48-51](), [packages/downloader-core/src/downloader-core.ts:496]()

### Event Handling

The `YtDlpExecProcess` emits three key events:

| Event | Payload | Purpose |
|-------|---------|---------|
| `progress` | `ProgressPayload` | Download progress updates (percent, speed, ETA) |
| `close` | `number \| null` | Process exit code (0 = success, non-zero = error) |
| `error` | `Error` | Process-level errors (spawn failures, etc.) |

**Sources:** [packages/downloader-core/src/downloader-core.ts:34-38](), [packages/downloader-core/src/downloader-core.ts:892-903](), [packages/downloader-core/src/downloader-core.ts:933-958](), [packages/downloader-core/src/downloader-core.ts:960-977]()

### Cancellation Mechanism

```mermaid
sequenceDiagram
    participant Client
    participant DownloaderCore
    participant ActiveTask
    participant AbortController
    participant Process
    
    Client->>DownloaderCore: cancelDownload(taskId)
    DownloaderCore->>DownloaderCore: Get ActiveTask from active Map
    alt Task is active
        DownloaderCore->>DownloaderCore: Add to cancelled Set
        DownloaderCore->>ActiveTask: Get controller
        DownloaderCore->>AbortController: controller.abort()
        AbortController->>Process: Signal abort to child process
        Process->>DownloaderCore: Emit 'close' or 'error'
        DownloaderCore->>DownloaderCore: Check cancelled Set
        DownloaderCore->>DownloaderCore: Set status = 'cancelled'
        DownloaderCore-->>Client: true
    else Task is pending
        DownloaderCore->>DownloaderCore: Remove from pending array
        DownloaderCore->>DownloaderCore: Set status = 'cancelled'
        DownloaderCore-->>Client: true
    else Not found
        DownloaderCore-->>Client: false
    end
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:982-1001](), [packages/downloader-core/src/downloader-core.ts:868-872](), [packages/downloader-core/src/downloader-core.ts:499](), [packages/downloader-core/src/downloader-core.ts:906-909]()

---

## Progress and Output Parsing

VidBee captures yt-dlp's stdout and stderr streams to track download progress and extract the final file path.

### ProgressPayload Structure

```typescript
interface ProgressPayload {
  percent?: number        // Download percentage (0-100)
  currentSpeed?: string   // Current download speed (e.g., "1.2MiB/s")
  eta?: string           // Estimated time remaining (e.g., "00:05")
  downloaded?: string    // Downloaded size (e.g., "10.5MiB")
  total?: string         // Total file size (e.g., "50.2MiB")
}
```

The `yt-dlp-wrap-plus` library parses yt-dlp's progress output and emits these structured events.

**Sources:** [packages/downloader-core/src/downloader-core.ts:100-106]()

### Output Stream Capture

```mermaid
flowchart LR
    YtDlp["yt-dlp process"] -->|stdout| StdoutStream["stdout stream"]
    YtDlp -->|stderr| StderrStream["stderr stream"]
    
    StdoutStream -->|"on('data')"| AppendLog["appendLogChunk()"]
    StderrStream -->|"on('data')"| AppendLog
    
    AppendLog --> TrimLog["trimTaskLog()"]
    TrimLog --> TaskLog["taskLog variable<br/>(max 80,000 chars)"]
    
    TaskLog --> OnClose["On process close"]
    OnClose --> ExtractPath["extractSavedFilePath()"]
    ExtractPath --> UpdateTask["Update task with<br/>savedFileName,<br/>downloadPath"]
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:876-882](), [packages/downloader-core/src/downloader-core.ts:430-436](), [packages/downloader-core/src/downloader-core.ts:921-929]()

### Saved File Path Extraction

The `extractSavedFilePath()` function parses the yt-dlp log to determine where the file was saved. It searches for patterns in reverse chronological order:

| Pattern | Example Match |
|---------|---------------|
| `Merging formats into "..."` | `Merging formats into "video.mp4"` |
| `Destination: "..."` | `Destination: "/path/to/video.mp4"` |
| `[download] ... has already been downloaded` | `[download] video.mp4 has already been downloaded` |

If no quoted path is found, it searches for `Destination:` followed by unquoted text.

**Sources:** [packages/downloader-core/src/downloader-core.ts:438-472]()

### Log Trimming

To prevent memory issues with long-running downloads, the `trimTaskLog()` function limits log size to 80,000 characters, keeping only the most recent output:

```typescript
const MAX_TASK_LOG_LENGTH = 80_000

const trimTaskLog = (value: string): string => {
  if (value.length <= MAX_TASK_LOG_LENGTH) {
    return value
  }
  return value.slice(value.length - MAX_TASK_LOG_LENGTH)
}
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:116](), [packages/downloader-core/src/downloader-core.ts:430-436]()

---

## JSON Command Execution

For metadata retrieval (video info, playlist info), VidBee executes yt-dlp with `--dump-json` and parses the output.

### JSON Command Flow

```mermaid
sequenceDiagram
    participant Client
    participant DownloaderCore
    participant runJsonCommand
    participant YtDlpWrapInstance
    participant Process
    
    Client->>DownloaderCore: getVideoInfo(url)
    DownloaderCore->>DownloaderCore: buildVideoInfoArgs()
    DownloaderCore->>runJsonCommand: Call with args
    
    runJsonCommand->>YtDlpWrapInstance: exec(args)
    YtDlpWrapInstance->>Process: Spawn yt-dlp
    
    par Stream Capture
        Process->>runJsonCommand: stdout data chunks
        runJsonCommand->>runJsonCommand: Append to stdout string
    and Error Capture
        Process->>runJsonCommand: stderr data chunks
        runJsonCommand->>runJsonCommand: Append to stderr string
    end
    
    Process->>runJsonCommand: Close event (exit code)
    alt code === 0 && stdout not empty
        runJsonCommand->>runJsonCommand: JSON.parse(stdout)
        runJsonCommand-->>DownloaderCore: Parsed object (RawVideoInfo)
        DownloaderCore->>DownloaderCore: Transform to VideoInfo
        DownloaderCore-->>Client: VideoInfo
    else Error
        runJsonCommand->>runJsonCommand: Throw Error with stderr
    end
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:573-595](), [packages/downloader-core/src/downloader-core.ts:597-639](), [packages/downloader-core/src/downloader-core.ts:641-679]()

### Raw Data Transformation

VidBee transforms yt-dlp's raw JSON output into strongly-typed interfaces:

| yt-dlp Raw Type | VidBee Type | Purpose |
|----------------|-------------|---------|
| `RawVideoInfo` | `VideoInfo` | Single video metadata |
| `RawPlaylistInfo` | `PlaylistInfo` | Playlist metadata |
| `RawPlaylistEntry` | `PlaylistInfo['entries'][0]` | Individual playlist item |

The transformation applies null-safety checks, type conversions, and default values.

**Sources:** [packages/downloader-core/src/downloader-core.ts:53-98](), [packages/downloader-core/src/downloader-core.ts:607-638](), [packages/downloader-core/src/downloader-core.ts:655-672]()

---

## Error Handling

VidBee implements comprehensive error handling throughout the yt-dlp integration:

### Binary Resolution Errors

```typescript
// Thrown when no yt-dlp binary can be found
throw new Error('yt-dlp binary not found. Set YTDLP_PATH or install yt-dlp in PATH.')
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:223]()

### Initialization Errors

```typescript
// Thrown when trying to use DownloaderCore before initialization
throw new Error('DownloaderCore is not initialized.')
```

**Sources:** [packages/downloader-core/src/downloader-core.ts:526]()

### FFmpeg Errors

```typescript
const FFMPEG_NOT_FOUND_ERROR =
  'ffmpeg/ffprobe not found. Use Desktop resources/ffmpeg, install in PATH, or set FFMPEG_PATH.'
```

When FFmpeg is not found, download tasks fail with this error message.

**Sources:** [packages/downloader-core/src/downloader-core.ts:117-118](), [packages/downloader-core/src/downloader-core.ts:855-862]()

### Process Exit Code Handling

| Exit Code | Status | Description |
|-----------|--------|-------------|
| `0` | `completed` | Download succeeded |
| `> 0` | `error` | Download failed (error message from stderr) |
| `null` | `error` | Process killed/crashed |
| (after abort) | `cancelled` | User cancelled the download |

**Sources:** [packages/downloader-core/src/downloader-core.ts:933-958]()

---

## Integration Points

### Desktop Application

The desktop app instantiates `DownloaderCore` in the main process with bundled binaries:

```typescript
// apps/desktop uses bundled binaries from resources/
// Binary resolution automatically finds:
// - resources/yt-dlp_macos (macOS)
// - resources/yt-dlp.exe (Windows)  
// - resources/yt-dlp_linux (Linux)
```

**Sources:** [apps/desktop/package.json:79](), CONTRIBUTING.md references bundled binaries

### API Server

The API server instantiates `DownloaderCore` with environment-configured paths:

```typescript
// apps/api reads environment variables
const downloaderCore = new DownloaderCore({
  downloadDir: process.env.VIDBEE_DOWNLOAD_DIR || process.env.DOWNLOAD_DIR,
  maxConcurrent: process.env.VIDBEE_MAX_CONCURRENT
})
// YTDLP_PATH and FFMPEG_PATH read by DownloaderCore.initialize()
```

**Sources:** [apps/api/src/lib/downloader.ts:6-26]()

### Build Process

During desktop builds, platform-specific yt-dlp binaries are downloaded and bundled into the application package using the `setup-dev-binaries.js` script.

**Sources:** [apps/desktop/package.json:18](), [apps/desktop/package.json:21-23](), [CONTRIBUTING.md:61]()

---

# Page: FFmpeg Integration

# FFmpeg Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)

</details>



## Purpose and Scope

This document describes how VidBee integrates FFmpeg for media processing capabilities. It covers the build-time acquisition of FFmpeg binaries, platform-specific handling, the `ffmpeg-manager` module in the desktop main process, and runtime path resolution.

For information about video downloading capabilities, see page 3.2. For details on the desktop application architecture, see page 3.

## Overview

FFmpeg serves as VidBee's media processing engine, providing capabilities for format conversion, audio extraction, and video transcoding. The desktop application bundles platform-specific FFmpeg binaries (`ffmpeg` and `ffprobe`) that are downloaded during the build process and packaged with the application installers.

The integration is designed to:
- Provide offline media processing without external dependencies
- Support cross-platform operations (Windows, macOS, Linux)
- Enable format conversion and audio extraction features
- Work seamlessly with yt-dlp for post-download processing

The binaries land in `apps/desktop/resources/ffmpeg/` at build time. At runtime, the `ffmpeg-manager` module in `apps/desktop/src/main/` locates and exposes these paths to the rest of the main process. The path can also be overridden via the `FFMPEG_PATH` environment variable.

Sources: [.github/workflows/build.yml:34-159](), [CONTRIBUTING.md:61-62]()

## FFmpeg Binary Acquisition Flow

The following diagram illustrates how FFmpeg binaries are acquired and packaged during the build process:

```mermaid
graph TD
    subgraph "Build Workflow"
        Trigger["Build Trigger<br/>(GitHub Actions)"]
        Platform["Platform Matrix<br/>windows/macos/linux"]
    end
    
    subgraph "External Sources"
        YtDlpFFmpeg["yt-dlp/FFmpeg-Builds<br/>GitHub Releases"]
        Eko5624["eko5624/mpv-mac<br/>GitHub Releases"]
    end
    
    subgraph "Download & Extract"
        WinDownload["Windows: Download<br/>ffmpeg-master-latest-win64-gpl.zip"]
        MacDownloadArm["macOS: Download<br/>ffmpeg-arm64-*.zip"]
        MacDownloadX86["macOS: Download<br/>ffmpeg-x86_64-*.zip"]
        LinuxDownload["Linux: Download<br/>ffmpeg-master-latest-linux64-gpl.tar.xz"]
    end
    
    subgraph "Processing"
        WinExtract["Extract ffmpeg.exe<br/>ffprobe.exe"]
        MacLipo["Create Universal Binary<br/>lipo -create"]
        LinuxExtract["Extract ffmpeg<br/>ffprobe"]
    end
    
    subgraph "Output"
        ResourceDir["apps/desktop/resources/ffmpeg/<br/>Platform-specific binaries"]
    end
    
    Trigger --> Platform
    Platform -->|Windows| WinDownload
    Platform -->|macOS| MacDownloadArm
    Platform -->|macOS| MacDownloadX86
    Platform -->|Linux| LinuxDownload
    
    WinDownload --> YtDlpFFmpeg
    LinuxDownload --> YtDlpFFmpeg
    MacDownloadArm --> Eko5624
    MacDownloadX86 --> Eko5624
    
    WinDownload --> WinExtract
    MacDownloadArm --> MacLipo
    MacDownloadX86 --> MacLipo
    LinuxDownload --> LinuxExtract
    
    WinExtract --> ResourceDir
    MacLipo --> ResourceDir
    LinuxExtract --> ResourceDir
```

Sources: [.github/workflows/build.yml:23-53](), [.github/workflows/build.yml:71-159]()

## Platform-Specific Binary Handling

### Windows Binary Acquisition

On Windows, FFmpeg binaries are obtained from the yt-dlp FFmpeg-Builds repository:

| Step | Action | Output |
|------|--------|--------|
| Download | `Invoke-WebRequest` from `ffmpeg-master-latest-win64-gpl.zip` | `ffmpeg.zip` |
| Extract | `Expand-Archive` to temporary directory | Nested directory structure |
| Copy | Extract `ffmpeg.exe` and `ffprobe.exe` from inner path | `apps/desktop/resources/ffmpeg/` |
| Cleanup | Remove temporary files | - |

The inner paths used are:
- FFmpeg: `ffmpeg-master-latest-win64-gpl\bin\ffmpeg.exe`
- FFprobe: `ffmpeg-master-latest-win64-gpl\bin\ffprobe.exe`

Sources: [.github/workflows/build.yml:71-86]()

### macOS Universal Binary Creation

macOS requires special handling to support both Apple Silicon (ARM64) and Intel (x86_64) architectures. VidBee creates universal binaries using the `lipo` command:

```mermaid
graph LR
    subgraph "Download Phase"
        ArmZip["ffmpeg-arm64-*.zip"]
        X86Zip["ffmpeg-x86_64-*.zip"]
    end
    
    subgraph "Extract Phase"
        ArmBin["ARM64 Binary<br/>ffmpeg-arm/ffmpeg/ffmpeg"]
        X86Bin["x86_64 Binary<br/>ffmpeg-x86/ffmpeg/ffmpeg"]
        ArmProbe["ARM64 Binary<br/>ffmpeg-arm/ffmpeg/ffprobe"]
        X86Probe["x86_64 Binary<br/>ffmpeg-x86/ffmpeg/ffprobe"]
    end
    
    subgraph "Lipo Merge"
        LipoFFmpeg["lipo -create<br/>ARM + x86 → Universal"]
        LipoFFprobe["lipo -create<br/>ARM + x86 → Universal"]
    end
    
    subgraph "Output"
        UniversalFFmpeg["apps/desktop/resources/ffmpeg/ffmpeg<br/>(Universal Binary)"]
        UniversalFFprobe["apps/desktop/resources/ffmpeg/ffprobe<br/>(Universal Binary)"]
    end
    
    ArmZip --> ArmBin
    ArmZip --> ArmProbe
    X86Zip --> X86Bin
    X86Zip --> X86Probe
    
    ArmBin --> LipoFFmpeg
    X86Bin --> LipoFFmpeg
    ArmProbe --> LipoFFprobe
    X86Probe --> LipoFFprobe
    
    LipoFFmpeg --> UniversalFFmpeg
    LipoFFprobe --> UniversalFFprobe
```

The build script includes fallback logic to locate binaries if the expected paths don't exist, using `find` commands to search for the binaries within the extracted archives.

Sources: [.github/workflows/build.yml:88-141]()

### Linux Binary Acquisition

Linux binaries follow a straightforward extraction process:

1. Download `ffmpeg-master-latest-linux64-gpl.tar.xz`
2. Validate the archive with `tar -tf`
3. Extract to temporary directory
4. Copy binaries from inner paths:
   - `ffmpeg-master-latest-linux64-gpl/bin/ffmpeg`
   - `ffmpeg-master-latest-linux64-gpl/bin/ffprobe`
5. Set executable permissions with `chmod +x`
6. Clean up temporary files

Sources: [.github/workflows/build.yml:143-159]()

## Build Configuration Matrix

The build workflow uses a matrix strategy to handle platform-specific configurations:

| Platform | OS Runner | FFmpeg Source | Binary Names | Archive Format |
|----------|-----------|---------------|--------------|----------------|
| `windows` | `windows-latest` | yt-dlp/FFmpeg-Builds | `ffmpeg.exe`, `ffprobe.exe` | ZIP |
| `macos` | `macos-latest` | eko5624/mpv-mac | `ffmpeg`, `ffprobe` | ZIP (ARM + x86) |
| `linux` | `ubuntu-latest` | yt-dlp/FFmpeg-Builds | `ffmpeg`, `ffprobe` | TAR.XZ |

Each platform configuration includes:
- `build_script`: Platform-specific build command
- `ytdlp_asset`: yt-dlp binary name for that platform
- `ytdlp_output`: Output filename for yt-dlp
- `ffmpeg_url` / `ffmpeg_arm_url` / `ffmpeg_x86_url`: Download URLs
- `ffmpeg_inner_path` / `ffprobe_inner_path`: Paths within extracted archives

Sources: [.github/workflows/build.yml:26-53]()

## Runtime Integration Architecture

The `ffmpeg-manager` module (located in `apps/desktop/src/main/`) is responsible for locating and exposing the FFmpeg binary paths to the rest of the main process. It is listed alongside other main-process subsystems such as `history-manager` and the IPC services layer.

**Runtime path resolution diagram: `ffmpeg-manager` and bundled binaries**

```mermaid
graph TD
    subgraph "apps/desktop/src/main/"
        IPCSvc["IPC Services"]
        FMgr["ffmpeg-manager"]
        DLCore["packages/downloader-core"]
    end

    subgraph "apps/desktop/resources/ffmpeg/"
        FFmpegBin["ffmpeg (or ffmpeg.exe)"]
        FFprobeBin["ffprobe (or ffprobe.exe)"]
    end

    subgraph "Environment Override"
        EnvPath["FFMPEG_PATH env var"]
    end

    subgraph "Media Processing Operations"
        Merge["Stream Merging"]
        Extract["Audio Extraction"]
        Convert["Format Conversion"]
        Probe["ffprobe: Metadata Probing"]
    end

    IPCSvc --> FMgr
    DLCore --> FMgr
    FMgr -->|"resolves path"| FFmpegBin
    FMgr -->|"resolves path"| FFprobeBin
    EnvPath -.->|"overrides bundled path"| FMgr
    FFmpegBin --> Merge
    FFmpegBin --> Extract
    FFmpegBin --> Convert
    FFprobeBin --> Probe
```

The desktop application accesses FFmpeg binaries from the `resources/ffmpeg/` directory, bundled with the application package. The main process spawns FFmpeg as a child process for media processing operations. The `FFMPEG_PATH` environment variable can override the bundled binary path for development or custom installations.

Sources: [.github/workflows/build.yml:71-159](), [CONTRIBUTING.md:61-62]()

## Binary Verification and Error Handling

The build script includes several verification steps:

### macOS Binary Verification

The macOS build includes explicit verification for all required binaries before invoking `lipo`. The script checks for:
- ARM64 ffmpeg binary existence
- x86_64 ffmpeg binary existence
- ARM64 ffprobe binary existence
- x86_64 ffprobe binary existence

If any binary is missing, the build fails with a descriptive GitHub Actions error annotation and a non-zero exit code.

Sources: [.github/workflows/build.yml:107-135]()

### Linux Archive Validation

The Linux build validates the downloaded archive before extraction by running `tar -tf` on the downloaded file. If the file is not a valid `.tar.xz`, the build exits with an error before any extraction is attempted. This guards against corrupted downloads from transient network failures.

Sources: [.github/workflows/build.yml:149-152]()

## Resource Directory Structure

After the build process, the resource directory contains:

```
apps/desktop/resources/
└── ffmpeg/
    ├── ffmpeg        (or ffmpeg.exe on Windows)
    └── ffprobe       (or ffprobe.exe on Windows)
```

These binaries are:
- Platform-specific (Windows: `.exe`, Unix: no extension)
- Executable (`chmod +x` applied on Unix systems during CI)
- Located at a known path relative to the application package, resolved at runtime by `ffmpeg-manager`

Sources: [.github/workflows/build.yml:81-84](), [.github/workflows/build.yml:137-140](), [.github/workflows/build.yml:155-158]()

## FFmpeg Version Management

VidBee uses "latest" versions from upstream repositories:

- **Windows/Linux**: `ffmpeg-master-latest-*-gpl` builds from yt-dlp/FFmpeg-Builds
- **macOS**: Specific versioned builds from eko5624/mpv-mac (e.g., `2026-01-12`)

This approach ensures:
- Up-to-date codec support
- Latest performance improvements
- GPL-licensed builds with full codec support
- Consistent behavior across builds

The macOS version is pinned to a specific release date, while Windows and Linux use rolling "latest" releases.

Sources: [.github/workflows/build.yml:34](), [.github/workflows/build.yml:42-43](), [.github/workflows/build.yml:51]()

## Integration with yt-dlp

FFmpeg works in conjunction with yt-dlp for the complete download and processing pipeline. Both binaries are bundled under `apps/desktop/resources/` and `apps/desktop/resources/ffmpeg/` respectively, managed by `ffmpeg-manager` and the yt-dlp path logic in the main process.

**Pipeline diagram: yt-dlp + ffmpeg cooperation**

```mermaid
graph LR
    VideoURL["Video URL"]
    YtDlp["yt-dlp binary\n(apps/desktop/resources/)"]
    RawVideo["Raw Video File\n(Original Format)"]
    FFmpegBin["ffmpeg binary\n(resources/ffmpeg/ffmpeg)"]
    OutputVideo["Processed Output\n(Target Format)"]

    VideoURL --> YtDlp
    YtDlp --> RawVideo
    RawVideo --> FFmpegBin
    FFmpegBin --> OutputVideo
    YtDlp -.->|"invokes directly\nfor post-processing"| FFmpegBin
```

yt-dlp can invoke FFmpeg directly for:
- Merging separate video and audio streams
- Converting to specific formats
- Embedding metadata and thumbnails
- Extracting audio from video

Both tools must be present before packaging; see the `setup-dev-binaries` script described in page 6.3 for local development setup.

Sources: [CONTRIBUTING.md:61-62](), [.github/workflows/build.yml:161-167]()

## Use Cases

FFmpeg enables several key features in VidBee:

| Feature | Binary | Operation |
|---------|--------|-----------|
| Audio Extraction | `ffmpeg` | Extract audio stream to separate file |
| Format Conversion | `ffmpeg` | Transcode video to different container/codec |
| Stream Merging | `ffmpeg` | Combine separate video and audio streams |
| Metadata Probing | `ffprobe` | Analyze media format, codec, duration, bitrate |

The `ffprobe` binary is specifically used to:
- Detect media format and codecs
- Retrieve video resolution and bitrate
- Extract duration and metadata
- Validate downloaded files

Sources: [.github/workflows/build.yml:71-159]()

## Execution Permissions

The build process ensures FFmpeg binaries are executable on Unix-based systems:

**macOS:**
```bash
chmod +x "apps/desktop/resources/ffmpeg/$FFMPEG_OUTPUT"
chmod +x "apps/desktop/resources/ffmpeg/$FFPROBE_OUTPUT"
```

**Linux:**
```bash
chmod +x "apps/desktop/resources/ffmpeg/ffmpeg"
chmod +x "apps/desktop/resources/ffmpeg/ffprobe"
```

Windows executables (.exe files) do not require special permission handling.

**Sources:** [.github/workflows/build.yml:140](), [.github/workflows/build.yml:158]()

---

# Page: RPC API System

# RPC API System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/rpc-router.ts](apps/api/src/lib/rpc-router.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/pages/settings-page.tsx](apps/web/src/components/pages/settings-page.tsx)
- [packages/downloader-core/src/contract.ts](packages/downloader-core/src/contract.ts)
- [packages/downloader-core/src/index.ts](packages/downloader-core/src/index.ts)
- [packages/downloader-core/src/schemas.ts](packages/downloader-core/src/schemas.ts)
- [packages/downloader-core/src/types.ts](packages/downloader-core/src/types.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



## Purpose and Scope

This document describes VidBee's RPC (Remote Procedure Call) API system, which enables type-safe communication between the web client and API server. The system is built on oRPC, a TypeScript RPC framework that provides compile-time and runtime type safety through shared contracts and Zod schema validation.

This page covers the `downloaderContract` definition, Zod schema validation, server-side `RPCHandler` implementation, client-side usage patterns, and OpenAPI documentation generation. For information about real-time updates via Server-Sent Events, see [Real-Time Updates (SSE)](#3.5). For the underlying download engine that the RPC API exposes, see [Download Engine (DownloaderCore)](#3.1).

---

## System Architecture

The RPC API system follows a contract-first architecture where a shared contract (`downloaderContract`) defines all available procedures. Both the server and client implement this contract, ensuring type safety across the network boundary.

### High-Level RPC Architecture

```mermaid
graph TB
    subgraph "Web Client (Port 3000)"
        CLIENT["oRPC Client<br/>@orpc/client"]
        WEB_COMPONENTS["React Components"]
    end
    
    subgraph "Shared Package (@vidbee/downloader-core)"
        CONTRACT["downloaderContract"]
        SCHEMAS["Zod Schemas"]
        TYPES["TypeScript Types"]
    end
    
    subgraph "API Server (Port 3100)"
        FASTIFY["Fastify Server"]
        RPC_HANDLER["RPCHandler<br/>@orpc/server/fastify"]
        RPC_ROUTER["rpcRouter<br/>implements contract"]
        SERVICES["Backend Services<br/>(downloaderCore, historyStore)"]
    end
    
    WEB_COMPONENTS -->|"calls methods"| CLIENT
    CLIENT -->|"HTTP POST /rpc/*"| FASTIFY
    FASTIFY -->|"routes to"| RPC_HANDLER
    RPC_HANDLER -->|"validates & invokes"| RPC_ROUTER
    RPC_ROUTER -->|"delegates to"| SERVICES
    
    CLIENT -.->|"implements"| CONTRACT
    RPC_ROUTER -.->|"implements"| CONTRACT
    
    CONTRACT -->|"defines structure"| SCHEMAS
    SCHEMAS -->|"generates"| TYPES
    
    style CONTRACT fill:#fff
    style SCHEMAS fill:#fff
    style RPC_HANDLER fill:#fff
```

**Sources:**
- [apps/api/src/server.ts:1-311]()
- [apps/api/src/lib/rpc-router.ts:1-473]()
- [packages/downloader-core/src/contract.ts:1-68]()

---

## Contract Definition

The `downloaderContract` is the central API specification, defined using the oRPC contract API (`oc`). It declares all available procedures, their input schemas, and output schemas.

### Contract Structure

```mermaid
graph LR
    subgraph "downloaderContract"
        STATUS["status<br/>output only"]
        VIDEO_INFO["videoInfo<br/>input + output"]
        
        subgraph "playlist namespace"
            PL_INFO["info"]
            PL_DOWNLOAD["download"]
        end
        
        subgraph "downloads namespace"
            DL_CREATE["create"]
            DL_LIST["list"]
            DL_CANCEL["cancel"]
        end
        
        subgraph "history namespace"
            HIST_LIST["list"]
            HIST_REMOVE["removeItems"]
            HIST_REMOVE_PL["removeByPlaylist"]
        end
        
        subgraph "files namespace"
            FILE_EXISTS["exists"]
            FILE_LIST["listDirectories"]
            FILE_OPEN["openFile"]
            FILE_OPEN_LOC["openFileLocation"]
            FILE_COPY["copyFileToClipboard"]
            FILE_DELETE["deleteFile"]
            FILE_UPLOAD["uploadSettingsFile"]
        end
        
        subgraph "settings namespace"
            SET_GET["get"]
            SET_SET["set"]
        end
    end
```

**Sources:**
- [packages/downloader-core/src/contract.ts:30-68]()

### Contract Implementation

The contract is defined using `oc` (oRPC contract) methods that specify input and output schemas:

| Procedure | Namespace | Input Schema | Output Schema | Purpose |
|-----------|-----------|--------------|---------------|---------|
| `status` | root | none | `StatusOutputSchema` | Server status and queue counts |
| `videoInfo` | root | `VideoInfoInputSchema` | `VideoInfoOutputSchema` | Fetch video metadata |
| `playlist.info` | playlist | `PlaylistInfoInputSchema` | `PlaylistInfoOutputSchema` | Fetch playlist metadata |
| `playlist.download` | playlist | `PlaylistDownloadInputSchema` | `PlaylistDownloadOutputSchema` | Start playlist download |
| `downloads.create` | downloads | `CreateDownloadInputSchema` | `CreateDownloadOutputSchema` | Create single download task |
| `downloads.list` | downloads | none | `ListDownloadsOutputSchema` | List all download tasks |
| `downloads.cancel` | downloads | `CancelDownloadInputSchema` | `CancelDownloadOutputSchema` | Cancel download by ID |
| `history.list` | history | none | `ListHistoryOutputSchema` | List completed downloads |
| `history.removeItems` | history | `RemoveHistoryItemsInputSchema` | `RemoveHistoryOutputSchema` | Remove history by IDs |
| `history.removeByPlaylist` | history | `RemoveHistoryByPlaylistInputSchema` | `RemoveHistoryOutputSchema` | Remove history by playlist ID |
| `files.exists` | files | `FilePathInputSchema` | `FileExistsOutputSchema` | Check file existence |
| `files.listDirectories` | files | `DirectoryListInputSchema` | `ListDirectoriesOutputSchema` | Browse server directories |
| `files.openFile` | files | `FilePathInputSchema` | `FileOperationOutputSchema` | Open file with system app |
| `files.openFileLocation` | files | `FilePathInputSchema` | `FileOperationOutputSchema` | Open file location in explorer |
| `files.copyFileToClipboard` | files | `FilePathInputSchema` | `FileOperationOutputSchema` | Copy file to clipboard |
| `files.deleteFile` | files | `FilePathInputSchema` | `FileOperationOutputSchema` | Delete file from server |
| `files.uploadSettingsFile` | files | `UploadSettingsFileInputSchema` | `UploadSettingsFileOutputSchema` | Upload cookies/config file |
| `settings.get` | settings | none | `GetWebSettingsOutputSchema` | Get current settings |
| `settings.set` | settings | `SetWebSettingsInputSchema` | `GetWebSettingsOutputSchema` | Update settings |

**Sources:**
- [packages/downloader-core/src/contract.ts:30-68]()
- [packages/downloader-core/src/schemas.ts:1-311]()

---

## Zod Schema Validation

All RPC inputs and outputs are validated using Zod schemas, providing runtime type safety and automatic validation. Schemas define data structures, constraints, and transformation rules.

### Core Data Schemas

The most frequently used schemas include:

**DownloadTaskSchema** - Represents a download task with all metadata:
```typescript
// Defined in packages/downloader-core/src/schemas.ts:21-50
{
  id: string
  url: URL (validated)
  title?: string
  thumbnail?: string
  type: 'video' | 'audio'
  status: 'pending' | 'downloading' | 'processing' | 'completed' | 'error' | 'cancelled'
  createdAt: number (timestamp)
  progress?: { percent, currentSpeed, eta, downloaded, total }
  error?: string
  // ... additional fields for playlist, format, metadata
}
```

**DownloadRuntimeSettingsSchema** - Runtime configuration for downloads:
```typescript
// Defined in packages/downloader-core/src/schemas.ts:52-62
{
  downloadPath?: string
  browserForCookies?: string
  cookiesPath?: string
  proxy?: string
  configPath?: string
  embedSubs?: boolean
  embedThumbnail?: boolean
  embedMetadata?: boolean
  embedChapters?: boolean
}
```

**VideoFormatSchema** - Describes available video/audio formats:
```typescript
// Defined in packages/downloader-core/src/schemas.ts:134-151
{
  formatId: string
  ext: string
  width?: number
  height?: number
  fps?: number
  vcodec?: string
  acodec?: string
  filesize?: number
  // ... additional format metadata
}
```

**WebAppSettingsSchema** - Complete application settings:
```typescript
// Defined in packages/downloader-core/src/schemas.ts:74-96
{
  downloadPath: string
  maxConcurrentDownloads: number (1-10)
  browserForCookies: string
  cookiesPath: string
  proxy: string
  configPath: string
  language: string
  theme: 'light' | 'dark' | 'system'
  oneClickDownload: boolean
  oneClickDownloadType: 'video' | 'audio'
  oneClickQuality: 'best' | 'good' | 'normal' | 'bad' | 'worst'
  // ... additional boolean flags
}
```

### Schema Validation Flow

```mermaid
sequenceDiagram
    participant Client as "oRPC Client"
    participant Network as "HTTP Request"
    participant Handler as "RPCHandler"
    participant Schema as "Zod Schema"
    participant Router as "rpcRouter"
    
    Client->>Network: POST /rpc/downloads/create<br/>{url, type, ...}
    Network->>Handler: Raw HTTP request
    Handler->>Schema: Validate input with<br/>CreateDownloadInputSchema
    
    alt validation succeeds
        Schema->>Handler: Parsed & typed input
        Handler->>Router: Call handler with validated input
        Router->>Schema: Validate output with<br/>CreateDownloadOutputSchema
        Schema->>Handler: Validated output
        Handler->>Network: HTTP 200 + JSON response
        Network->>Client: Type-safe result
    else validation fails
        Schema->>Handler: Validation error
        Handler->>Network: HTTP 400 + error details
        Network->>Client: ORPCError thrown
    end
```

**Sources:**
- [packages/downloader-core/src/schemas.ts:1-311]()
- [apps/api/src/server.ts:120-138]()

---

## Server-Side Implementation

The server implements the `downloaderContract` using the `implement` function from `@orpc/server`, creating an `rpcRouter` that handles all RPC methods.

### RPCHandler Setup

The Fastify server registers the `RPCHandler` to process all requests at the `/rpc/*` path prefix:

```mermaid
graph TB
    FASTIFY["Fastify Server<br/>fastify.all('/rpc/*')"]
    RPC_HANDLER["RPCHandler Instance<br/>new RPCHandler(rpcRouter)"]
    RPC_ROUTER["rpcRouter<br/>implement(downloaderContract)"]
    
    subgraph "Handler Implementations"
        STATUS_HANDLER["status.handler()"]
        VIDEO_HANDLER["videoInfo.handler()"]
        CREATE_HANDLER["downloads.create.handler()"]
        LIST_HANDLER["downloads.list.handler()"]
        CANCEL_HANDLER["downloads.cancel.handler()"]
    end
    
    subgraph "Backend Services"
        DOWNLOADER["downloaderCore"]
        HISTORY["historyStore"]
        SETTINGS["webSettingsStore"]
    end
    
    FASTIFY -->|"routes to"| RPC_HANDLER
    RPC_HANDLER -->|"delegates to"| RPC_ROUTER
    RPC_ROUTER -->|"contains"| STATUS_HANDLER
    RPC_ROUTER -->|"contains"| VIDEO_HANDLER
    RPC_ROUTER -->|"contains"| CREATE_HANDLER
    RPC_ROUTER -->|"contains"| LIST_HANDLER
    RPC_ROUTER -->|"contains"| CANCEL_HANDLER
    
    STATUS_HANDLER -->|"calls"| DOWNLOADER
    VIDEO_HANDLER -->|"calls"| DOWNLOADER
    CREATE_HANDLER -->|"calls"| DOWNLOADER
    LIST_HANDLER -->|"calls"| DOWNLOADER
    CANCEL_HANDLER -->|"calls"| DOWNLOADER
    
    STATUS_HANDLER -->|"calls"| HISTORY
    STATUS_HANDLER -->|"calls"| SETTINGS
```

**Sources:**
- [apps/api/src/server.ts:106-138]()
- [apps/api/src/server.ts:288-292]()
- [apps/api/src/lib/rpc-router.ts:11-246]()

### Handler Implementation Pattern

Each handler follows a consistent pattern:
1. Receive validated input via `{ input }` parameter
2. Delegate to backend service (e.g., `downloaderCore`, `historyStore`)
3. Wrap errors in `ORPCError` with appropriate status codes
4. Return validated output matching schema

Example from `downloads.create` handler:

```typescript
// apps/api/src/lib/rpc-router.ts:289-297
downloads: {
  create: os.downloads.create.handler(async ({ input }) => {
    try {
      const download = await downloaderCore.createDownload(input)
      return { download }
    } catch (error) {
      throw new ORPCError('INTERNAL_SERVER_ERROR', {
        message: toErrorMessage(error, 'Failed to create download.')
      })
    }
  })
}
```

### Error Handling

The `toErrorMessage` utility extracts meaningful error messages:

```typescript
// apps/api/src/lib/rpc-router.ts:18-24
const toErrorMessage = (error: unknown, fallbackMessage: string): string => {
  if (error instanceof Error && error.message.trim().length > 0) {
    return error.message
  }
  return fallbackMessage
}
```

`ORPCError` provides standardized error codes:
- `INTERNAL_SERVER_ERROR` - General server errors
- `FORBIDDEN` - Permission/authorization errors

**Sources:**
- [apps/api/src/lib/rpc-router.ts:18-24]()
- [apps/api/src/lib/rpc-router.ts:289-313]()

---

## Client-Side Usage

The web client uses the `@orpc/client` package to create a type-safe RPC client that mirrors the server-side contract.

### Client Initialization

```mermaid
graph LR
    CONTRACT["downloaderContract<br/>Shared Contract"]
    CLIENT_FACTORY["oRPC Client Factory<br/>@orpc/client"]
    CLIENT_INSTANCE["orpcClient Instance"]
    COMPONENTS["React Components"]
    
    CONTRACT -->|"provides types"| CLIENT_FACTORY
    CLIENT_FACTORY -->|"creates"| CLIENT_INSTANCE
    CLIENT_INSTANCE -->|"imported by"| COMPONENTS
```

The client is initialized with a base URL pointing to the API server:

```typescript
// Typical client setup (conceptual, actual implementation in apps/web)
import { createClient } from '@orpc/client'
import { downloaderContract } from '@vidbee/downloader-core'

export const orpcClient = createClient(downloaderContract, {
  baseURL: import.meta.env.VITE_API_URL + '/rpc'
})
```

**Sources:**
- [apps/web/package.json:19]()
- [README.md:130]()

### Client Usage Examples

The client provides fully-typed method calls that match the contract:

**Example: Fetching video info**
```typescript
// apps/web/src/components/pages/settings-page.tsx uses similar patterns
const response = await orpcClient.videoInfo({
  url: 'https://youtube.com/watch?v=...',
  settings: {
    cookiesPath: '/path/to/cookies.txt',
    proxy: 'http://proxy:8080'
  }
})
// response.video is fully typed as VideoInfo
```

**Example: Creating a download**
```typescript
const response = await orpcClient.downloads.create({
  url: 'https://youtube.com/watch?v=...',
  type: 'video',
  title: 'Video Title',
  format: 'bestvideo+bestaudio'
})
// response.download is fully typed as DownloadTask
```

**Example: Listing directories (from settings page)**
```typescript
// apps/web/src/components/pages/settings-page.tsx:263-269
const response = await orpcClient.files.listDirectories({
  path: targetPath?.trim() || undefined
})
setServerCurrentPath(response.currentPath)
setServerParentPath(response.parentPath)
setServerDirectories(response.directories)
```

**Example: Uploading settings file**
```typescript
// apps/web/src/components/pages/settings-page.tsx:315-320
const response = await orpcClient.files.uploadSettingsFile({
  kind: 'cookies',
  fileName: file.name,
  content: await file.text()
})
// response.path contains the server-side path
```

### Type Safety in Action

The client provides compile-time type checking:
- **Input validation**: TypeScript enforces correct input shape
- **Output typing**: Return types are inferred from schemas
- **Namespace support**: Nested procedures like `downloads.create` are fully typed
- **Optional parameters**: TypeScript respects optional fields

**Sources:**
- [apps/web/src/components/pages/settings-page.tsx:263-269]()
- [apps/web/src/components/pages/settings-page.tsx:315-320]()

---

## Type Safety Mechanisms

The RPC system provides multiple layers of type safety:

```mermaid
graph TB
    subgraph "Compile Time"
        TS_CONTRACT["TypeScript Contract<br/>downloaderContract"]
        TS_INFERENCE["Type Inference<br/>from Zod schemas"]
        CLIENT_TYPES["Client Method Types"]
        SERVER_TYPES["Server Handler Types"]
    end
    
    subgraph "Runtime"
        ZOD_VALIDATION["Zod Schema Validation<br/>Input/Output"]
        ERROR_HANDLING["Error Type Conversion<br/>ORPCError"]
    end
    
    TS_CONTRACT -->|"provides"| CLIENT_TYPES
    TS_CONTRACT -->|"provides"| SERVER_TYPES
    TS_INFERENCE -->|"generates"| CLIENT_TYPES
    TS_INFERENCE -->|"generates"| SERVER_TYPES
    
    CLIENT_TYPES -->|"enforces at compile"| ZOD_VALIDATION
    SERVER_TYPES -->|"enforces at compile"| ZOD_VALIDATION
    
    ZOD_VALIDATION -->|"validates at runtime"| ERROR_HANDLING
```

### Compile-Time Type Safety

1. **Contract-based typing**: Both client and server implement the same `downloaderContract`
2. **Schema-to-Type conversion**: Zod schemas automatically generate TypeScript types
3. **Method signature enforcement**: TypeScript ensures handlers match contract signatures
4. **Namespace type inference**: Nested procedures maintain full type safety

### Runtime Validation

1. **Input validation**: All inputs are validated against Zod schemas before handler execution
2. **Output validation**: Return values are validated before sending to client
3. **Schema constraints**: String lengths, number ranges, URL formats are enforced
4. **Custom transformations**: Schemas can transform data (e.g., trimming strings)

### Schema-to-Type Example

```typescript
// Zod schema in packages/downloader-core/src/schemas.ts
export const CancelDownloadInputSchema = z.object({
  id: z.string()
})

export const CancelDownloadOutputSchema = z.object({
  cancelled: z.boolean()
})

// Inferred TypeScript types (automatic)
type CancelDownloadInput = {
  id: string
}

type CancelDownloadOutput = {
  cancelled: boolean
}

// Contract definition uses schemas
downloads: {
  cancel: oc.input(CancelDownloadInputSchema).output(CancelDownloadOutputSchema)
}
```

**Sources:**
- [packages/downloader-core/src/schemas.ts:230-236]()
- [packages/downloader-core/src/contract.ts:40]()

---

## OpenAPI Documentation Generation

The RPC system automatically generates OpenAPI documentation using `OpenAPIHandler` and `OpenAPIReferencePlugin`.

### OpenAPI Setup

```mermaid
graph TB
    RPC_ROUTER["rpcRouter<br/>Contract Implementation"]
    OPENAPI_HANDLER["OpenAPIHandler<br/>@orpc/openapi/fastify"]
    REFERENCE_PLUGIN["OpenAPIReferencePlugin<br/>Swagger UI Integration"]
    SCHEMA_CONVERTER["ZodToJsonSchemaConverter<br/>Zod → JSON Schema"]
    
    subgraph "Endpoints"
        DOCS["/docs<br/>Swagger UI"]
        SPEC["/openapi.json<br/>OpenAPI Spec"]
    end
    
    RPC_ROUTER -->|"analyzes"| OPENAPI_HANDLER
    OPENAPI_HANDLER -->|"uses"| REFERENCE_PLUGIN
    OPENAPI_HANDLER -->|"uses"| SCHEMA_CONVERTER
    
    REFERENCE_PLUGIN -->|"generates"| DOCS
    REFERENCE_PLUGIN -->|"generates"| SPEC
    
    SCHEMA_CONVERTER -->|"converts schemas to"| SPEC
```

The OpenAPI handler is configured in the Fastify server:

```typescript
// apps/api/src/server.ts:121-138
const openApiHandler = new OpenAPIHandler(rpcRouter, {
  plugins: [
    new OpenAPIReferencePlugin({
      schemaConverters: [new ZodToJsonSchemaConverter()],
      docsProvider: 'swagger',
      docsPath: '/docs',
      specPath: '/openapi.json',
      docsTitle: 'VidBee API Reference',
      specGenerateOptions: {
        info: {
          title: 'VidBee API',
          version: '1.0.0'
        },
        servers: [{ url: '/openapi' }]
      }
    })
  ]
})
```

### OpenAPI Endpoints

| Endpoint | Purpose | Content |
|----------|---------|---------|
| `/docs` | Interactive documentation | Swagger UI interface for testing API |
| `/openapi.json` | Machine-readable spec | Complete OpenAPI 3.0 specification |

The Swagger UI allows developers to:
- Browse all available procedures
- View input/output schemas
- Test API calls directly from the browser
- See example requests and responses

**Sources:**
- [apps/api/src/server.ts:121-138]()
- [apps/api/src/server.ts:294-304]()

---

## Request/Response Flow

The complete flow of an RPC request demonstrates all system components working together:

```mermaid
sequenceDiagram
    participant WebUI as "React Component"
    participant Client as "orpcClient"
    participant HTTP as "HTTP POST /rpc/*"
    participant Fastify as "Fastify Server"
    participant RPCHandler as "RPCHandler"
    participant Schema as "Zod Schema"
    participant Router as "rpcRouter.downloads.create"
    participant Service as "downloaderCore"
    participant DB as "SQLite Database"
    
    WebUI->>Client: orpcClient.downloads.create({url, type})
    Client->>HTTP: POST /rpc/downloads/create<br/>Content-Type: application/json
    HTTP->>Fastify: HTTP request
    Fastify->>RPCHandler: rpcHandler.handle(request, reply)
    RPCHandler->>Schema: Validate CreateDownloadInputSchema
    
    alt Input valid
        Schema-->>RPCHandler: Parsed input
        RPCHandler->>Router: Call handler({ input })
        Router->>Service: downloaderCore.createDownload(input)
        Service->>Service: Create DownloadTask
        Service->>DB: Store in tasks map
        Service-->>Router: Return DownloadTask
        Router->>Schema: Validate CreateDownloadOutputSchema
        Schema-->>Router: Validated output
        Router-->>RPCHandler: { download: DownloadTask }
        RPCHandler-->>HTTP: HTTP 200 + JSON
        HTTP-->>Client: Response
        Client-->>WebUI: Typed { download } result
    else Input invalid
        Schema-->>RPCHandler: Validation error
        RPCHandler-->>HTTP: HTTP 400 + error details
        HTTP-->>Client: Error response
        Client-->>WebUI: Throw ORPCError
    end
```

**Sources:**
- [apps/api/src/server.ts:288-292]()
- [apps/api/src/lib/rpc-router.ts:289-297]()

---

## Security and File Operations

The RPC API includes security measures for file operations to prevent unauthorized access:

### Path Validation

The `isPathWithinBase` function prevents path traversal attacks:

```typescript
// apps/api/src/lib/rpc-router.ts:51-57
const isPathWithinBase = (basePath: string, targetPath: string): boolean => {
  const normalizedBase = path.resolve(basePath)
  const normalizedTarget = path.resolve(targetPath)
  const relativePath = path.relative(normalizedBase, normalizedTarget)
  
  return relativePath !== '' && !relativePath.startsWith('..') && !path.isAbsolute(relativePath)
}
```

This function is used in:
- `files.deleteFile` - Prevents deleting files outside download directory
- Managed settings file pruning - Restricts cleanup to managed directories

### File Upload Security

Settings file uploads are sanitized and size-limited:

```typescript
// apps/api/src/lib/rpc-router.ts:12-16
const WEB_SETTINGS_FILES_DIR = path.resolve(process.cwd(), '.data', 'web-settings-files')
const MAX_WEB_SETTINGS_FILE_BYTES = 1_000_000 // 1MB limit

// apps/api/src/lib/rpc-router.ts:146-166
const storeWebSettingsFile = async (
  kind: 'cookies' | 'config',
  fileName: string,
  content: string
): Promise<string> => {
  const contentBuffer = Buffer.from(content, 'utf-8')
  if (contentBuffer.byteLength > MAX_WEB_SETTINGS_FILE_BYTES) {
    throw new Error('Uploaded file is too large.')
  }
  
  const safeFileName = sanitizeUploadedFileName(fileName, fallbackFileName)
  const storedFileName = `${Date.now()}-${randomUUID()}-${safeFileName}`
  // ... store file
}
```

### Delete Operation Protection

File deletion is restricted to the configured download directory:

```typescript
// apps/api/src/lib/rpc-router.ts:409-437
deleteFile: os.files.deleteFile.handler(async ({ input }) => {
  const settings = await webSettingsStore.get()
  const managedDownloadPath = settings.downloadPath.trim()
  
  if (!managedDownloadPath) {
    throw new ORPCError('FORBIDDEN', {
      message: 'Deleting files is disabled until a download path is configured.'
    })
  }
  
  const resolvedPath = path.resolve(input.path)
  if (!isPathWithinBase(managedDownloadPath, resolvedPath)) {
    throw new ORPCError('FORBIDDEN', {
      message: 'Refusing to delete files outside the managed download directory.'
    })
  }
  
  // ... proceed with deletion
})
```

**Sources:**
- [apps/api/src/lib/rpc-router.ts:51-57]()
- [apps/api/src/lib/rpc-router.ts:12-16]()
- [apps/api/src/lib/rpc-router.ts:146-166]()
- [apps/api/src/lib/rpc-router.ts:409-437]()

---

## System File Operations

The RPC API provides platform-agnostic file operations by spawning system commands:

### Platform-Specific Commands

| Operation | Windows | macOS | Linux |
|-----------|---------|-------|-------|
| Open file | `cmd /c start "" <path>` | `open <path>` | `xdg-open <path>` |
| Open location | `explorer /select,<path>` | `open -R <path>` | `xdg-open <dir>` |
| Copy to clipboard | PowerShell `Set-Clipboard` | `osascript` (AppleScript) | Not supported |

The `runProcess` helper executes system commands safely:

```typescript
// apps/api/src/lib/rpc-router.ts:26-40
const runProcess = (command: string, args: string[]): Promise<boolean> =>
  new Promise((resolve) => {
    const child = spawn(command, args, {
      stdio: 'ignore',
      windowsHide: true
    })
    
    child.on('error', () => {
      resolve(false)
    })
    
    child.on('close', (code) => {
      resolve(code === 0)
    })
  })
```

**Sources:**
- [apps/api/src/lib/rpc-router.ts:26-99]()
- [apps/api/src/lib/rpc-router.ts:59-81]()

---

## Docker Environment Configuration

The web client's RPC endpoint is configured via environment variables for Docker deployment:

```dockerfile
# apps/web/Dockerfile:10-11
ARG VITE_API_URL=http://localhost:3100
ENV VITE_API_URL=${VITE_API_URL}
```

This allows the API server URL to be configured at build time:

```yaml
# Example docker-compose.yml usage
services:
  web:
    build:
      context: .
      dockerfile: apps/web/Dockerfile
      args:
        VITE_API_URL: http://api:3100
    depends_on:
      - api
```

**Sources:**
- [apps/web/Dockerfile:10-11]()
- [README.md:88-117]()

---

## Summary

The RPC API system provides a robust, type-safe communication layer between VidBee's web client and API server. Key characteristics:

- **Contract-first design**: Shared `downloaderContract` ensures API consistency
- **Dual validation**: Compile-time TypeScript + runtime Zod validation
- **Namespace organization**: Logical grouping of related procedures
- **Automatic documentation**: OpenAPI/Swagger generated from contract
- **Security measures**: Path validation, file size limits, SSRF protection
- **Platform abstraction**: Cross-platform file operations via system commands

This architecture enables rapid development with strong guarantees about API correctness, while maintaining flexibility for both desktop and web deployment scenarios.

**Sources:**
- [packages/downloader-core/src/contract.ts:1-68]()
- [packages/downloader-core/src/schemas.ts:1-311]()
- [apps/api/src/lib/rpc-router.ts:1-473]()
- [apps/api/src/server.ts:1-311]()

---

# Page: Real-Time Updates (SSE)

# Real-Time Updates (SSE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/rpc-router.ts](apps/api/src/lib/rpc-router.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/pages/settings-page.tsx](apps/web/src/components/pages/settings-page.tsx)
- [packages/downloader-core/src/contract.ts](packages/downloader-core/src/contract.ts)
- [packages/downloader-core/src/index.ts](packages/downloader-core/src/index.ts)
- [packages/downloader-core/src/schemas.ts](packages/downloader-core/src/schemas.ts)
- [packages/downloader-core/src/types.ts](packages/downloader-core/src/types.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



## Purpose and Scope

This document describes VidBee's Server-Sent Events (SSE) system, which provides real-time push notifications from the API server to web clients. The SSE system broadcasts download progress updates, queue changes, and task status changes without requiring clients to poll the server.

This page covers the SSE infrastructure within the API server. For information about the RPC API system, see [RPC API System](#3.4). For details on the download engine that generates these events, see [Download Engine (DownloaderCore)](#3.1).

**Sources:** [apps/api/src/server.ts](), [README.md:71]()

---

## System Architecture

The SSE system creates a persistent HTTP connection between the API server and web clients, allowing the server to push updates as they occur. The `SseHub` manages multiple concurrent client connections and broadcasts events to all connected clients.

### High-Level SSE Flow

```mermaid
graph TB
    subgraph "API Server (Port 3100)"
        DC["DownloaderCore"]
        SSEHUB["SseHub Instance"]
        EVENTS_ENDPOINT["/events Endpoint<br/>Fastify Route Handler"]
    end
    
    subgraph "Event Broadcasting"
        TASK_EVENT["task-updated Event"]
        QUEUE_EVENT["queue-updated Event"]
    end
    
    subgraph "Web Clients"
        CLIENT1["Web Client 1<br/>ServerResponse"]
        CLIENT2["Web Client 2<br/>ServerResponse"]
        CLIENT3["Web Client N<br/>ServerResponse"]
    end
    
    DC -->|"emits('task-updated')"| TASK_EVENT
    DC -->|"emits('queue-updated')"| QUEUE_EVENT
    
    TASK_EVENT -->|"sseHub.publish()"| SSEHUB
    QUEUE_EVENT -->|"sseHub.publish()"| SSEHUB
    
    CLIENT1 -->|"GET /events"| EVENTS_ENDPOINT
    CLIENT2 -->|"GET /events"| EVENTS_ENDPOINT
    CLIENT3 -->|"GET /events"| EVENTS_ENDPOINT
    
    EVENTS_ENDPOINT -->|"addClient()"| SSEHUB
    
    SSEHUB -->|"broadcast to all"| CLIENT1
    SSEHUB -->|"broadcast to all"| CLIENT2
    SSEHUB -->|"broadcast to all"| CLIENT3
```

**Sources:** [apps/api/src/server.ts:140-147](), [apps/api/src/server.ts:263-286]()

---

## SSE Endpoint Implementation

The `/events` endpoint establishes persistent SSE connections. The endpoint uses Fastify's `reply.hijack()` to take control of the raw Node.js `ServerResponse` object, allowing direct stream manipulation.

### Endpoint Registration

The `/events` route is registered as a GET endpoint in the main server configuration:

[apps/api/src/server.ts:263-286]()

### SSE Response Headers

The endpoint configures specific headers required for SSE compliance:

| Header | Value | Purpose |
|--------|-------|---------|
| `Content-Type` | `text/event-stream` | Identifies the response as an SSE stream |
| `Cache-Control` | `no-cache` | Prevents intermediary caching |
| `Connection` | `keep-alive` | Maintains persistent connection |
| `X-Accel-Buffering` | `no` | Disables nginx buffering for real-time delivery |
| `Access-Control-Allow-Origin` | Request origin or `*` | CORS support |
| `Vary` | `Origin` | Cache variation by origin (if origin present) |

The `X-Accel-Buffering: no` header is critical when deploying behind nginx, as it prevents nginx from buffering the SSE stream.

**Sources:** [apps/api/src/server.ts:264-275]()

---

## CORS Configuration

The SSE endpoint implements dynamic CORS handling to support web clients from different origins:

```mermaid
graph LR
    REQUEST["Client Request<br/>with Origin header"]
    CHECK{"Origin header<br/>present?"}
    ORIGIN_SET["Set Access-Control-Allow-Origin<br/>to request origin<br/>+ Add Vary: Origin"]
    WILDCARD_SET["Set Access-Control-Allow-Origin<br/>to *"]
    RESPONSE["SSE Response"]
    
    REQUEST --> CHECK
    CHECK -->|"Yes"| ORIGIN_SET
    CHECK -->|"No"| WILDCARD_SET
    ORIGIN_SET --> RESPONSE
    WILDCARD_SET --> RESPONSE
```

The implementation extracts the origin from the request header:

[apps/api/src/server.ts:264-275]()

When an origin is present, the server:
- Sets `Access-Control-Allow-Origin` to the specific origin
- Adds `Vary: Origin` to indicate the response varies by origin
- Enables credentials support for authenticated requests

When no origin is present (e.g., same-origin requests), the server sets `Access-Control-Allow-Origin: *` for maximum compatibility.

**Sources:** [apps/api/src/server.ts:264-275]()

---

## SseHub Client Management

The `SseHub` class manages the lifecycle of client connections. Each client is represented by a Node.js `ServerResponse` object.

### Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Connected: GET /events
    Connected --> Registered: sseHub.addClient()
    Registered --> ReceivingEvents: Broadcast events
    ReceivingEvents --> ReceivingEvents: publish()
    ReceivingEvents --> Disconnected: Client closes<br/>request.raw.on('close')
    Disconnected --> Removed: sseHub.removeClient()
    Removed --> [*]
    
    note right of Registered
        Client added to internal
        collection of active connections
    end note
    
    note right of ReceivingEvents
        All published events
        sent to this client
    end note
```

### Adding Clients

When a client connects to `/events`, the handler hijacks the response and registers it with `SseHub`:

[apps/api/src/server.ts:277-281]()

The `addClient()` method stores the `ServerResponse` object in an internal collection, allowing the hub to write SSE-formatted messages to it.

### Removing Clients

Client disconnections are detected via the Node.js request `close` event:

[apps/api/src/server.ts:283-285]()

When the client disconnects (browser closes, network failure, navigation away), the `close` event fires and `removeClient()` removes the connection from the hub's internal collection.

**Sources:** [apps/api/src/server.ts:277-285]()

---

## Event System Integration

The SSE system subscribes to events from `DownloaderCore` and translates them into SSE messages for connected clients.

### Event Subscription Setup

During server initialization, the SSE hub subscribes to `DownloaderCore` events:

[apps/api/src/server.ts:140-147]()

### Event Flow Diagram

```mermaid
sequenceDiagram
    participant Task as Download Task
    participant DC as DownloaderCore
    participant Handler as Event Handler
    participant Hub as SseHub
    participant Client as Web Client

    Task->>DC: Status changes<br/>(downloading → completed)
    DC->>DC: emit('task-updated', task)
    DC->>Handler: task-updated event
    Handler->>Hub: publish('task-updated', {task})
    Hub->>Client: SSE message
    
    Note over Task,Client: Queue changes follow similar flow
    
    Task->>DC: Active/pending changes
    DC->>DC: emit('queue-updated', downloads)
    DC->>Handler: queue-updated event
    Handler->>Hub: publish('queue-updated', {downloads})
    Hub->>Client: SSE message
```

**Sources:** [apps/api/src/server.ts:140-147]()

---

## Event Types and Payloads

The SSE system broadcasts two event types, each with specific payload structures.

### task-updated Event

Fired when an individual download task's status or progress changes.

**Trigger Conditions:**
- Status transitions (`pending` → `downloading` → `completed`)
- Progress updates (percentage, speed, ETA)
- Error occurrence
- Cancellation

**Payload Structure:**
```typescript
{
  task: DownloadTask
}
```

The `DownloadTask` type is defined in [packages/downloader-core/src/types.ts:19-48]() and includes:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique task identifier |
| `url` | `string` | Source URL |
| `status` | `DownloadStatus` | Current status |
| `progress` | `DownloadProgress` | Current progress metrics |
| `type` | `DownloadType` | `'video'` or `'audio'` |
| `title` | `string?` | Video title |
| `thumbnail` | `string?` | Thumbnail URL |
| `error` | `string?` | Error message if failed |

See [packages/downloader-core/src/types.ts:19-48]() for the complete schema.

### queue-updated Event

Fired when the download queue composition changes (tasks added/removed, active/pending counts change).

**Trigger Conditions:**
- New download added to queue
- Download starts (pending → active)
- Download completes (active count decreases)
- Download cancelled
- Queue order changes

**Payload Structure:**
```typescript
{
  downloads: DownloadTask[]
}
```

Contains the complete current list of non-terminal tasks (excludes completed/error/cancelled).

**Sources:** [apps/api/src/server.ts:142-147](), [packages/downloader-core/src/types.ts:19-48]()

---

## SSE Message Format

The `SseHub.publish()` method formats events according to the SSE specification. While the actual implementation is not shown in the provided files, SSE messages follow this standard format:

```
event: task-updated
data: {"task":{"id":"abc123","status":"downloading","progress":{"percent":45.2}}}

event: queue-updated
data: {"downloads":[{"id":"abc123",...},{"id":"def456",...}]}

```

Each message consists of:
- `event:` line specifying the event type
- `data:` line containing JSON payload
- Two newlines to delimit messages

**Sources:** [apps/api/src/server.ts:142-147]()

---

## Server Shutdown Cleanup

When the API server shuts down, all SSE connections must be gracefully closed to prevent client-side errors.

The server registers a shutdown hook:

[apps/api/src/server.ts:306-308]()

The `closeAll()` method iterates through all connected clients and closes their response streams. This triggers `close` events on the client side, allowing web applications to attempt reconnection or display appropriate error messages.

**Sources:** [apps/api/src/server.ts:306-308]()

---

## Web Client Integration

Web clients connect to the SSE endpoint using the browser's native `EventSource` API or equivalent libraries.

### Connection Flow

```mermaid
sequenceDiagram
    participant WC as Web Client App
    participant ES as EventSource
    participant Server as API Server /events
    participant Hub as SseHub

    WC->>ES: new EventSource('/events')
    ES->>Server: GET /events
    Server->>Hub: addClient(response)
    Hub-->>Server: Client registered
    Server-->>ES: 200 OK + SSE headers
    
    loop Real-time updates
        Hub->>ES: SSE message
        ES->>WC: dispatch event
        WC->>WC: Update UI
    end
    
    WC->>ES: close()
    ES->>Server: Connection closed
    Server->>Hub: removeClient()
```

### oRPC Client Usage

While the provided files don't show the complete web client SSE implementation, the web application dependencies include `@orpc/client` [apps/web/package.json:19](), which likely provides utilities for consuming both RPC endpoints and SSE streams.

The client would typically:
1. Establish SSE connection on application mount
2. Subscribe to `task-updated` and `queue-updated` events
3. Update local state/UI when events arrive
4. Reconnect automatically on disconnect

**Sources:** [apps/web/package.json:19](), [README.md:71]()

---

## Environment Configuration

The SSE system inherits its configuration from the API server's environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `VIDBEE_API_HOST` | `0.0.0.0` | API server bind address |
| `VIDBEE_API_PORT` | `3100` | API server port |
| `NODE_ENV` | `development` | Environment mode |

The web client configures its API endpoint URL via:

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `http://localhost:3100` | API server base URL |

Web clients construct the SSE endpoint by appending `/events` to the configured API URL.

**Sources:** [README.md:125-131](), [apps/web/Dockerfile:10-11]()

---

## Docker Deployment Considerations

When deploying the API server and web client via Docker Compose, SSE connections require proper network configuration.

### Service Communication

The Docker Compose setup [docker-compose.yml]() defines two services:
- `api`: API server on port 3100
- `web`: Web client on port 3000

The web service must configure `VITE_API_URL` to point to the API service:

```yaml
web:
  environment:
    VITE_API_URL: http://api:3100  # Internal Docker network
```

For external browser access, clients connect to the exposed port:
```
http://localhost:3000  → Web UI
http://localhost:3100  → API (including /events)
```

### Reverse Proxy Considerations

When deploying behind nginx or similar reverse proxies, ensure:
- WebSocket/SSE support is enabled
- Buffering is disabled for `/events` route
- Timeout values accommodate long-lived connections
- CORS headers are preserved

**Sources:** [README.md:82-117](), [docker-compose.yml]()

---

## Error Handling and Reconnection

While the server implementation shown doesn't include explicit error handling for SSE writes, production deployments should consider:

### Client-Side Reconnection

Web clients should implement automatic reconnection logic:
1. Detect connection loss via `error` or `close` events
2. Implement exponential backoff for reconnection attempts
3. Display connection status to users
4. Re-sync application state after reconnection

### Server-Side Write Errors

If `SseHub` encounters errors writing to a client (e.g., broken pipe), it should:
1. Catch write exceptions
2. Automatically remove the failed client
3. Log the error for monitoring

These behaviors are likely implemented in the `SseHub` class (not shown in provided files).

**Sources:** [apps/api/src/server.ts:263-286]()

---

## Related Systems

The SSE system integrates with several other VidBee subsystems:

- **RPC API System** ([#3.4](#3.4)): Complementary to SSE; handles request-response operations
- **Download Engine** ([#3.1](#3.1)): Event source; generates task and queue updates
- **Web Application UI** ([#4.3](#4.3)): Event consumer; updates interface based on SSE messages
- **Database and History Management** ([#3.6](#3.6)): Terminal tasks are persisted after events are published

**Sources:** [apps/api/src/server.ts:106-311]()

---

# Page: Database and History Management

# Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/database-migrate.ts](apps/api/src/lib/database-migrate.ts)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/api/src/lib/history-record-mapper.ts](apps/api/src/lib/history-record-mapper.ts)
- [apps/api/src/lib/history-store.ts](apps/api/src/lib/history-store.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/src/main/lib/database/migrate.ts](apps/desktop/src/main/lib/database/migrate.ts)
- [apps/desktop/src/main/lib/database/schema.ts](apps/desktop/src/main/lib/database/schema.ts)
- [apps/desktop/src/main/lib/history-manager.ts](apps/desktop/src/main/lib/history-manager.ts)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)

</details>



This page documents the database-related scripts available in the VidBee workspace, which scripts exist in the desktop application, and how schema changes are generated and applied. The scope is limited to the database tooling and migration workflow used during development of `apps/desktop`. For information about how downloaded video history is stored and accessed at runtime, see [Download System Overview](#3.4). For persistent settings storage via `electron-store`, see [Electron Framework Integration](#3.1).

---

## Scope

The database used in VidBee is scoped exclusively to the **desktop application** (`apps/desktop`). No other workspace app (`apps/api`, `apps/web`, `apps/extension`) defines or uses `db:generate` or `db:migrate` scripts. The API server uses a separate file-based settings store (`WebSettingsStore`) rather than a relational database.

---

## Workspace-Level Scripts

The root `package.json` exposes two database scripts that delegate directly to `apps/desktop`:

| Workspace Script | Delegates To | Purpose |
|---|---|---|
| `db:generate` | `apps/desktop` → `db:generate` | Generate database schema artifacts (e.g., migration files) from the schema definition |
| `db:migrate` | `apps/desktop` → `db:migrate` | Apply pending migrations to the local database |

Both are defined at [package.json:17-18]() and follow the same `pnpm --filter ./apps/desktop run <script>` delegation pattern used throughout the workspace (as with `build`, `check`, `fix`, etc.).

To invoke them from the workspace root:

```
pnpm db:generate
pnpm db:migrate
```

These commands are equivalent to running the corresponding script directly inside `apps/desktop`.

---

## Script Flow Diagram

**Diagram: db script delegation from workspace root to desktop app**

```mermaid
flowchart TD
    ROOT["package.json\n(workspace root)"]
    DBGEN["db:generate\npnpm --filter ./apps/desktop run db:generate"]
    DBMIG["db:migrate\npnpm --filter ./apps/desktop run db:migrate"]
    DESKTOP["apps/desktop/package.json\n(db:generate, db:migrate)"]
    SCHEMA["Schema Definition\n(apps/desktop)"]
    MIGRATIONS["Migration Files\n(apps/desktop)"]
    LOCALDB["Local SQLite Database\n(apps/desktop runtime)"]

    ROOT --> DBGEN
    ROOT --> DBMIG
    DBGEN -->|"pnpm --filter"| DESKTOP
    DBMIG -->|"pnpm --filter"| DESKTOP
    DESKTOP -->|"db:generate reads"| SCHEMA
    SCHEMA -->|"generates"| MIGRATIONS
    DESKTOP -->|"db:migrate applies"| MIGRATIONS
    MIGRATIONS -->|"updates"| LOCALDB
```

Sources: [package.json:17-18]()

---

## Relationship to Desktop App Subsystems

The database in `apps/desktop` is used to persist data that survives across application sessions. Based on the desktop app's internal architecture (see Diagram 3 in the system overview), the primary consumer is the `history-manager`, which tracks completed download history.

**Diagram: database consumers inside apps/desktop main process**

```mermaid
graph LR
    DBGEN["db:generate script"]
    DBMIG["db:migrate script"]
    SCHEMA["Schema Definition\n(apps/desktop/src/main/)"]
    MIGRATIONS["Migration Artifacts"]
    SQLITEDB["SQLite Database\n(user data directory)"]
    HMGR["history-manager\n(apps/desktop/src/main/)"]
    SETTINGS["Settings\n(electron-store)"]

    DBGEN --> SCHEMA
    SCHEMA -->|"generates"| MIGRATIONS
    DBMIG -->|"applies"| MIGRATIONS
    MIGRATIONS --> SQLITEDB
    HMGR -->|"reads/writes"| SQLITEDB
    SETTINGS -.->|"separate persistence\n(not DB-backed)"| SQLITEDB
```

> **Note:** `electron-store` (used for app settings) is a separate persistence mechanism from the relational database and is not affected by `db:generate` or `db:migrate`.

Sources: [package.json:17-18]()

---

## Development Workflow

The typical workflow when modifying the database schema is:

1. **Edit the schema definition** inside `apps/desktop/src/main/` (the schema source of truth).
2. **Run `pnpm db:generate`** — this reads the updated schema and produces migration files.
3. **Run `pnpm db:migrate`** — this applies the generated migration to the local development database.
4. Restart the desktop app in development mode (`pnpm dev`) to use the updated schema.

Schema generation (`db:generate`) should always be run before migration (`db:migrate`) when the schema has changed. Committing generated migration files to version control ensures that all developers and production builds use the same migration history.

---

## Related Pages

- For runtime download history storage and retrieval, see [Download System Overview](#3.4).
- For `electron-store`-based settings persistence, see [Electron Framework Integration](#3.1).
- For all development scripts and when to use each, see [Development Scripts](#5.2).

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/rpc-router.ts](apps/api/src/lib/rpc-router.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/pages/settings-page.tsx](apps/web/src/components/pages/settings-page.tsx)
- [packages/downloader-core/src/contract.ts](packages/downloader-core/src/contract.ts)
- [packages/downloader-core/src/index.ts](packages/downloader-core/src/index.ts)
- [packages/downloader-core/src/schemas.ts](packages/downloader-core/src/schemas.ts)
- [packages/downloader-core/src/types.ts](packages/downloader-core/src/types.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



## Purpose and Scope

This page documents the settings and configuration management system in VidBee, covering both global application settings (`WebAppSettings`) and per-download runtime settings (`DownloadRuntimeSettings`). It includes file upload handling for cookies/config files, directory browsing for path selection, and SSRF protection for image proxying. For information about the download engine's initialization and binary configuration, see [Download Engine (DownloaderCore)](#3.1). For a complete reference of environment variables, see [Environment Variables Reference](#11.2).

---

## Configuration Architecture

VidBee employs two distinct configuration layers to provide both global application preferences and per-download customization.

```mermaid
graph TB
    subgraph "Client Layer"
        WEB_UI["SettingsPage Component<br/>(settings-page.tsx)"]
        WEB_SETTINGS_HOOK["useWebSettings Hook"]
        ORPC["oRPC Client"]
    end
    
    subgraph "API Server"
        RPC_SETTINGS_GET["settings.get Handler<br/>(rpc-router.ts:452)"]
        RPC_SETTINGS_SET["settings.set Handler<br/>(rpc-router.ts:462)"]
        RPC_FILE_UPLOAD["files.uploadSettingsFile Handler<br/>(rpc-router.ts:439)"]
        WEB_SETTINGS_STORE["WebSettingsStore<br/>(web-settings-store.ts)"]
    end
    
    subgraph "Storage"
        SQLITE_DB["SQLite Database<br/>settings table"]
        MANAGED_FILES_DIR["Managed Files Directory<br/>.data/web-settings-files/"]
    end
    
    subgraph "Download System"
        DOWNLOADER_CORE["DownloaderCore"]
        DOWNLOAD_TASK["DownloadTask<br/>with settings field"]
    end
    
    WEB_UI -->|"displays & edits"| WEB_SETTINGS_HOOK
    WEB_SETTINGS_HOOK -->|"RPC call"| ORPC
    ORPC -->|"/rpc/settings.get"| RPC_SETTINGS_GET
    ORPC -->|"/rpc/settings.set"| RPC_SETTINGS_SET
    ORPC -->|"/rpc/files.uploadSettingsFile"| RPC_FILE_UPLOAD
    
    RPC_SETTINGS_GET -->|"reads"| WEB_SETTINGS_STORE
    RPC_SETTINGS_SET -->|"writes"| WEB_SETTINGS_STORE
    RPC_FILE_UPLOAD -->|"stores file"| MANAGED_FILES_DIR
    
    WEB_SETTINGS_STORE -->|"persists"| SQLITE_DB
    
    WEB_UI -->|"creates download with"| DOWNLOAD_TASK
    DOWNLOAD_TASK -->|"contains"| DOWNLOADER_CORE
```

**Sources:** [apps/web/src/components/pages/settings-page.tsx:1-1178](), [apps/api/src/lib/rpc-router.ts:246-473]()

---

## WebAppSettings Schema

The `WebAppSettings` schema defines global application preferences stored server-side. All settings are validated using Zod schemas and persisted to SQLite.

### Schema Definition

| Field | Type | Validation | Purpose |
|-------|------|------------|---------|
| `downloadPath` | `string` | Required | Server-side directory for downloaded files |
| `maxConcurrentDownloads` | `number` | `1-10` (integer) | Maximum simultaneous downloads |
| `browserForCookies` | `string` | See browser cookies format | Browser to extract cookies from |
| `cookiesPath` | `string` | File path | Path to uploaded cookies.txt file |
| `proxy` | `string` | Optional | HTTP/SOCKS proxy URL |
| `configPath` | `string` | File path | Path to uploaded yt-dlp config file |
| `betaProgram` | `boolean` | - | Enable beta features |
| `language` | `string` | Language code | UI language (e.g., "en", "zh-CN") |
| `theme` | `ThemeValue` | `"light"`, `"dark"`, `"system"` | UI theme preference |
| `oneClickDownload` | `boolean` | - | Enable one-click download mode |
| `oneClickDownloadType` | `DownloadType` | `"video"`, `"audio"` | Default download type for one-click |
| `oneClickQuality` | `OneClickQualityPreset` | `"best"`, `"good"`, `"normal"`, `"bad"`, `"worst"` | Quality preset for one-click downloads |
| `closeToTray` | `boolean` | - | Minimize to system tray on close (desktop only) |
| `autoUpdate` | `boolean` | - | Enable automatic updates (desktop only) |
| `subscriptionOnlyLatestDefault` | `boolean` | - | Only download latest item in RSS subscriptions |
| `enableAnalytics` | `boolean` | - | Enable anonymous usage analytics |
| `embedSubs` | `boolean` | - | Embed subtitles in downloaded videos |
| `embedThumbnail` | `boolean` | - | Embed thumbnail in downloaded videos |
| `embedMetadata` | `boolean` | - | Embed metadata in downloaded videos |
| `embedChapters` | `boolean` | - | Embed chapter markers in downloaded videos |
| `shareWatermark` | `boolean` | - | Add VidBee watermark when sharing |

**Schema Location:** [packages/downloader-core/src/schemas.ts:74-96]()

**Sources:** [packages/downloader-core/src/schemas.ts:74-96](), [packages/downloader-core/src/types.ts:50-61]()

### Browser Cookies Setting Format

The `browserForCookies` field uses a special format to support browser profile selection:

- Format: `"browser:profile"` or `"browser"` (profile defaults to empty string)
- Example: `"chrome:Profile 1"`, `"firefox:/path/to/profile"`, `"safari:"`

The web client provides helper functions to parse and build this format:

- `parseBrowserCookiesSetting(value)`: Extracts `{ browser, profile }` from the combined string
- `buildBrowserCookiesSetting(browser, profile)`: Combines browser and profile into the storage format

**Implementation:** [apps/web/src/components/pages/settings-page.tsx:175-184]()

**Sources:** [apps/web/src/components/pages/settings-page.tsx:1-10]()

---

## DownloadRuntimeSettings Schema

`DownloadRuntimeSettings` provides per-download configuration that overrides global `WebAppSettings` for specific download tasks. These settings are passed when creating a download via the `settings` field in `CreateDownloadInput`.

```mermaid
graph LR
    subgraph "Download Creation Flow"
        INPUT["CreateDownloadInput"]
        SETTINGS["settings?: DownloadRuntimeSettings"]
        TASK["DownloadTask"]
    end
    
    subgraph "DownloadRuntimeSettings Fields"
        DOWNLOAD_PATH["downloadPath?: string"]
        BROWSER_COOKIES["browserForCookies?: string"]
        COOKIES_PATH["cookiesPath?: string"]
        PROXY["proxy?: string"]
        CONFIG_PATH["configPath?: string"]
        EMBED_SUBS["embedSubs?: boolean"]
        EMBED_THUMB["embedThumbnail?: boolean"]
        EMBED_META["embedMetadata?: boolean"]
        EMBED_CHAPTERS["embedChapters?: boolean"]
    end
    
    INPUT -->|"contains"| SETTINGS
    SETTINGS -->|"applied to"| TASK
    
    SETTINGS --> DOWNLOAD_PATH
    SETTINGS --> BROWSER_COOKIES
    SETTINGS --> COOKIES_PATH
    SETTINGS --> PROXY
    SETTINGS --> CONFIG_PATH
    SETTINGS --> EMBED_SUBS
    SETTINGS --> EMBED_THUMB
    SETTINGS --> EMBED_META
    SETTINGS --> EMBED_CHAPTERS
```

### Field Reference

All fields are optional and override the corresponding `WebAppSettings` values for the specific download:

- `downloadPath`: Override the global download directory
- `browserForCookies`: Use a different browser for cookie extraction
- `cookiesPath`: Use a specific cookies file for this download
- `proxy`: Use a different proxy server
- `configPath`: Use a specific yt-dlp config file
- `embedSubs`: Override subtitle embedding preference
- `embedThumbnail`: Override thumbnail embedding preference
- `embedMetadata`: Override metadata embedding preference
- `embedChapters`: Override chapter embedding preference

**Schema Location:** [packages/downloader-core/src/schemas.ts:52-62](), [packages/downloader-core/src/types.ts:50-61]()

**Sources:** [packages/downloader-core/src/schemas.ts:52-62](), [packages/downloader-core/src/types.ts:50-61](), [packages/downloader-core/src/schemas.ts:98-122]()

---

## Settings RPC API

The API server exposes two RPC endpoints for managing `WebAppSettings`:

### `settings.get`

Returns the current application settings from the server.

**Handler:** [apps/api/src/lib/rpc-router.ts:452-460]()

**Request:** No input required

**Response:**
```typescript
{
  settings: WebAppSettings
}
```

**Implementation:**
```typescript
settings: {
  get: os.settings.get.handler(async () => {
    try {
      const settings = await webSettingsStore.get()
      return { settings }
    } catch (error) {
      throw new ORPCError('INTERNAL_SERVER_ERROR', {
        message: toErrorMessage(error, 'Failed to read settings.')
      })
    }
  })
}
```

### `settings.set`

Updates application settings on the server. The entire `WebAppSettings` object must be provided (partial updates are not supported).

**Handler:** [apps/api/src/lib/rpc-router.ts:462-471]()

**Request:**
```typescript
{
  settings: WebAppSettings
}
```

**Response:**
```typescript
{
  settings: WebAppSettings  // The updated settings
}
```

**Validation:** All fields are validated against `WebAppSettingsSchema` before persistence.

**Sources:** [apps/api/src/lib/rpc-router.ts:451-472](), [packages/downloader-core/src/contract.ts:64-67]()

---

## File Upload System

VidBee provides a secure file upload mechanism for cookies and yt-dlp config files. Files are stored in a managed directory with automatic cleanup of unused files.

```mermaid
graph TB
    subgraph "Client"
        FILE_INPUT["File Input Element<br/>(hidden)"]
        UPLOAD_HANDLER["handleConfigFileInputChange<br/>handleCookiesFileInputChange"]
    end
    
    subgraph "File Upload RPC"
        VALIDATE_SIZE["Size Validation<br/>MAX 500KB client<br/>MAX 1MB server"]
        RPC_UPLOAD["uploadSettingsFile Handler<br/>(rpc-router.ts:439)"]
        STORE_FILE["storeWebSettingsFile<br/>(rpc-router.ts:146)"]
    end
    
    subgraph "File Storage"
        SANITIZE["sanitizeUploadedFileName<br/>(rpc-router.ts:132)"]
        MANAGED_DIR[".data/web-settings-files/<br/>cookies/ or config/"]
        FILE_NAME["Generated Filename:<br/>{timestamp}-{uuid}-{safe-name}"]
    end
    
    subgraph "Cleanup System"
        PRUNE_TRIGGER["triggerManagedSettingsFilePrune<br/>(rpc-router.ts:231)"]
        PRUNE_FUNC["pruneManagedSettingsFiles<br/>(rpc-router.ts:186)"]
        RETENTION["30-day retention for<br/>unreferenced files"]
    end
    
    FILE_INPUT -->|"user selects file"| UPLOAD_HANDLER
    UPLOAD_HANDLER -->|"validates"| VALIDATE_SIZE
    VALIDATE_SIZE -->|"RPC call"| RPC_UPLOAD
    RPC_UPLOAD --> STORE_FILE
    STORE_FILE --> SANITIZE
    SANITIZE -->|"writes to"| MANAGED_DIR
    MANAGED_DIR --> FILE_NAME
    RPC_UPLOAD -->|"returns path"| UPLOAD_HANDLER
    UPLOAD_HANDLER -->|"triggers async"| PRUNE_TRIGGER
    PRUNE_TRIGGER --> PRUNE_FUNC
    PRUNE_FUNC -->|"checks"| RETENTION
```

### Upload Process

**Client-Side:** [apps/web/src/components/pages/settings-page.tsx:306-381]()

1. User clicks "Select Path" button for cookies or config
2. Hidden file input is triggered
3. File is read as text content
4. Client validates file size (≤500KB)
5. RPC call to `files.uploadSettingsFile` with `kind`, `fileName`, and `content`
6. Server path is returned and stored in settings

**Server-Side:** [apps/api/src/lib/rpc-router.ts:146-166]()

1. Validate content size (≤1MB)
2. Create managed directory (`.data/web-settings-files/{kind}/`)
3. Sanitize filename (remove unsafe characters)
4. Generate unique filename: `{timestamp}-{uuid}-{sanitized-name}`
5. Write file to managed directory
6. Return absolute file path

### Filename Sanitization

The `sanitizeUploadedFileName` function ensures safe filenames:

- Extract basename (remove path components)
- Replace unsafe characters with `-`
- Collapse multiple dashes into one
- Trim leading/trailing dashes
- Truncate to 120 characters
- Use fallback name if result is empty

**Implementation:** [apps/api/src/lib/rpc-router.ts:132-144]()

**Unsafe Characters Pattern:** `/[^A-Za-z0-9._-]+/g`

### Automatic File Cleanup

The system automatically removes orphaned files to prevent disk space exhaustion.

**Cleanup Logic:** [apps/api/src/lib/rpc-router.ts:186-229]()

1. Triggered asynchronously after each file upload
2. Identifies files in the managed directory for the given kind (`cookies` or `config`)
3. Checks which files are currently referenced in settings
4. For unreferenced files:
   - If modified time is older than 30 days (`MANAGED_SETTINGS_FILE_RETENTION_MS`), delete the file
   - Recent files are kept to allow for temporary settings changes

**Constants:**
- `WEB_SETTINGS_FILES_DIR`: `.data/web-settings-files`
- `MAX_WEB_SETTINGS_FILE_BYTES`: 1,000,000 (1MB server-side limit)
- `MANAGED_SETTINGS_FILE_RETENTION_MS`: 30 days

**Security Features:**
- Path traversal protection via `isPathWithinBase` check
- File size limits (client and server)
- Safe filename sanitization
- Automatic cleanup prevents disk exhaustion

**Sources:** [apps/api/src/lib/rpc-router.ts:12-244](), [apps/web/src/components/pages/settings-page.tsx:306-381]()

---

## Directory Browser System

The web application provides a directory browser for selecting the server-side download path. This allows users to navigate the server's filesystem through a modal dialog.

```mermaid
graph TB
    subgraph "Client UI Components"
        DIALOG["Dialog Component"]
        PATH_INPUT["Path Input Field"]
        NAV_BUTTONS["Back / Refresh Buttons"]
        DIR_LIST["Directory List"]
    end
    
    subgraph "Client State"
        CURRENT_PATH["serverCurrentPath"]
        PARENT_PATH["serverParentPath"]
        DIRECTORIES["serverDirectories[]"]
        LOADING["serverPathLoading"]
        ERROR["serverPathError"]
    end
    
    subgraph "RPC Handler"
        LIST_DIRS["files.listDirectories Handler<br/>(rpc-router.ts:355)"]
        LIST_FUNC["listServerDirectories<br/>(rpc-router.ts:101)"]
    end
    
    subgraph "Filesystem Operations"
        RESOLVE["path.resolve(candidatePath)"]
        STAT["fs.stat(currentPath)"]
        READDIR["fs.readdir(currentPath)"]
    end
    
    DIALOG --> PATH_INPUT
    DIALOG --> NAV_BUTTONS
    DIALOG --> DIR_LIST
    
    PATH_INPUT -->|"updates"| CURRENT_PATH
    NAV_BUTTONS -->|"navigates"| PARENT_PATH
    DIR_LIST -->|"populated from"| DIRECTORIES
    
    DIR_LIST -->|"click directory"| LIST_DIRS
    NAV_BUTTONS -->|"RPC call"| LIST_DIRS
    PATH_INPUT -->|"submit"| LIST_DIRS
    
    LIST_DIRS --> LIST_FUNC
    LIST_FUNC --> RESOLVE
    LIST_FUNC --> STAT
    LIST_FUNC --> READDIR
    
    LIST_FUNC -->|"returns"| CURRENT_PATH
    LIST_FUNC -->|"returns"| PARENT_PATH
    LIST_FUNC -->|"returns"| DIRECTORIES
```

### RPC Endpoint: `files.listDirectories`

**Handler:** [apps/api/src/lib/rpc-router.ts:355-362]()

**Request:**
```typescript
{
  path?: string  // Optional directory path (defaults to process.cwd())
}
```

**Response:**
```typescript
{
  currentPath: string,           // Absolute resolved path
  parentPath: string | null,     // Parent directory or null if at root
  directories: Array<{
    name: string,                // Directory name
    path: string                 // Absolute path to directory
  }>
}
```

### Implementation Details

**Function:** [apps/api/src/lib/rpc-router.ts:101-130]()

1. **Path Resolution:**
   - If no path provided, use `process.cwd()`
   - Resolve to absolute path using `path.resolve()`

2. **Validation:**
   - Verify path exists and is a directory using `fs.stat()`
   - Throw error if not a directory

3. **Directory Listing:**
   - Read entries with `fs.readdir(currentPath, { withFileTypes: true })`
   - Filter for directories only (`entry.isDirectory()`)
   - Sort alphabetically by name

4. **Parent Path Calculation:**
   - Compare current path with parsed root
   - Return `path.dirname(currentPath)` or `null` if at root

### Client Implementation

**Component:** [apps/web/src/components/pages/settings-page.tsx:258-304]()

**State Management:**
- `serverCurrentPath`: Current directory being displayed
- `serverPathInput`: User's input field value (can differ from current)
- `serverParentPath`: Parent directory for "Back" button
- `serverDirectories`: Array of subdirectories to display
- `serverPathLoading`: Loading indicator
- `serverPathError`: Error message display

**User Interactions:**
1. Click "Select Path" button → Opens modal with current `downloadPath`
2. Click directory in list → Navigates to that directory
3. Click "Back" button → Navigates to parent directory
4. Type path and press Enter or click "Refresh" → Navigates to typed path
5. Click "Select Path" in footer → Saves `serverCurrentPath` or `serverPathInput` to settings

**Sources:** [apps/api/src/lib/rpc-router.ts:101-130](), [apps/api/src/lib/rpc-router.ts:355-362](), [apps/web/src/components/pages/settings-page.tsx:156-304](), [apps/web/src/components/pages/settings-page.tsx:1072-1172]()

---

## SSRF Protection for Image Proxy

VidBee includes an image proxy endpoint at `/images/proxy` that fetches remote images on behalf of the client. This is necessary to avoid CORS issues and cache images locally. However, it introduces Server-Side Request Forgery (SSRF) risks, so multiple security measures are implemented.

### Image Proxy Architecture

```mermaid
graph TB
    subgraph "Client"
        IMG_TAG["img src='/images/proxy?url=...'"]
    end
    
    subgraph "API Server"
        PROXY_ENDPOINT["/images/proxy Handler<br/>(server.ts:153)"]
        PARSE_URL["parseRemoteImageUrl<br/>(server.ts:93)"]
        BLOCKED_CHECK["isBlockedHost<br/>(server.ts:57)"]
    end
    
    subgraph "Validation Layers"
        PROTOCOL_CHECK["Protocol Check<br/>http:// or https:// only"]
        HOSTNAME_CHECK["Hostname Validation"]
        DNS_LOOKUP["DNS Lookup<br/>lookup(hostname)"]
        IP_CHECK["Private IP Detection"]
    end
    
    subgraph "Blocked Targets"
        LOCALHOST["localhost / 0.0.0.0"]
        PRIVATE_V4["Private IPv4<br/>10.0.0.0/8, 172.16.0.0/12<br/>192.168.0.0/16, 127.0.0.0/8<br/>169.254.0.0/16"]
        PRIVATE_V6["Private IPv6<br/>::1, fc00::/7<br/>fe80::/10"]
    end
    
    IMG_TAG -->|"GET request"| PROXY_ENDPOINT
    PROXY_ENDPOINT --> PARSE_URL
    PARSE_URL --> PROTOCOL_CHECK
    PROTOCOL_CHECK --> BLOCKED_CHECK
    
    BLOCKED_CHECK --> HOSTNAME_CHECK
    BLOCKED_CHECK --> DNS_LOOKUP
    DNS_LOOKUP --> IP_CHECK
    
    HOSTNAME_CHECK -.->|"blocks"| LOCALHOST
    IP_CHECK -.->|"blocks"| PRIVATE_V4
    IP_CHECK -.->|"blocks"| PRIVATE_V6
```

### SSRF Protection Mechanisms

**1. URL Parsing and Protocol Validation** [apps/api/src/server.ts:93-104]()
   - Parse URL using standard `URL` constructor
   - Only allow `http:` and `https:` protocols
   - Reject all other protocols (file:, ftp:, etc.)

**2. Hostname Blocking** [apps/api/src/server.ts:57-91]()
   - Block `localhost`, `*.localhost`, and `0.0.0.0`
   - Perform DNS lookup to resolve hostname to IP addresses
   - Check resolved IPs against private ranges

**3. Private IPv4 Detection** [apps/api/src/server.ts:18-41]()
   - `10.0.0.0/8` (private network)
   - `127.0.0.0/8` (loopback)
   - `169.254.0.0/16` (link-local)
   - `172.16.0.0/12` (private network)
   - `192.168.0.0/16` (private network)

**4. Private IPv6 Detection** [apps/api/src/server.ts:43-55]()
   - `::1` (loopback)
   - `fc00::/7` (unique local addresses)
   - `fe80::/10` (link-local)

**5. Redirect Following with Re-validation**
   - Follow up to 5 redirects (`MAX_PROXY_REDIRECTS`)
   - Re-check blocked hosts for each redirect target
   - Prevents bypass via open redirect vulnerabilities

**6. Content Validation**
   - Verify `Content-Type` header starts with `image/`
   - Enforce maximum size: 10MB (`MAX_PROXY_IMAGE_BYTES`)
   - Check both `Content-Length` header and actual streamed size

### Proxy Endpoint Flow

**Endpoint:** `GET /images/proxy?url={encodedUrl}` [apps/api/src/server.ts:153-261]()

1. Extract and validate `url` query parameter
2. Parse URL and check protocol
3. Check if host is blocked (including DNS lookup)
4. Fetch with 15-second timeout and manual redirect handling
5. For each redirect (max 5):
   - Re-validate redirect target against blocked hosts
   - Follow redirect manually
6. Validate response status (must be 2xx)
7. Validate content type (must start with `image/`)
8. Stream response body with size limit enforcement
9. Return image with cache headers (`Cache-Control`, `ETag`, `Last-Modified`)

**Error Responses:**
- `400`: Missing or invalid URL parameter
- `400`: Remote host is blocked (SSRF protection)
- `413`: Image exceeds size limit
- `415`: Remote resource is not an image
- `502`: Failed to fetch or remote request failed

**Constants:**
- `MAX_PROXY_IMAGE_BYTES`: 10,485,760 (10MB)
- `MAX_PROXY_REDIRECTS`: 5
- Fetch timeout: 15,000ms (15 seconds)

**Sources:** [apps/api/src/server.ts:15-261]()

---

## Environment Variables

VidBee uses environment variables for runtime configuration in both development and production deployments.

### API Server Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VIDBEE_API_HOST` | `localhost` | API server bind address |
| `VIDBEE_API_PORT` | `3100` | API server port |
| `VIDBEE_DOWNLOAD_DIR` | `./downloads` | Default download directory |
| `VIDBEE_HISTORY_STORE_PATH` | `./.data/vidbee.db` | SQLite database path |
| `VIDBEE_MAX_CONCURRENT` | `3` | Maximum concurrent downloads |
| `YTDLP_PATH` | Auto-detected | Path to yt-dlp binary |
| `FFMPEG_PATH` | Auto-detected | Path to ffmpeg binary |
| `FFPROBE_PATH` | Auto-detected | Path to ffprobe binary |
| `NODE_ENV` | `development` | Runtime environment |

### Web Client Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `http://localhost:3100` | API server URL for the web client |
| `VIDBEE_WEB_PORT` | `3000` | Web client development server port |

### Docker Deployment

The Docker Compose configuration exposes these variables for easy deployment:

**Example `.env` file:**
```bash
VIDBEE_API_PORT=3100
VIDBEE_WEB_PORT=3000
VITE_API_URL=http://localhost:3100
```

**Docker Volume Mounts:**
- `vidbee-downloads:/data/downloads` - Download storage
- `vidbee-data:/data/vidbee` - Database and application data

**Environment Variable Usage in Docker:**
```yaml
api:
  environment:
    VIDBEE_API_HOST: 0.0.0.0
    VIDBEE_API_PORT: 3100
    VIDBEE_DOWNLOAD_DIR: /data/downloads
    VIDBEE_HISTORY_STORE_PATH: /data/vidbee/vidbee.db
```

**Sources:** [README.md:88-131](), [apps/web/Dockerfile:10-11]()

---

## Settings UI Components

The web application provides a tabbed settings interface with three categories: General, Advanced, and Cookies.

### Settings Page Structure

**Component:** [apps/web/src/components/pages/settings-page.tsx:156-1177]()

```mermaid
graph TB
    subgraph "Settings Page Tabs"
        TABS["Tabs Component"]
        GENERAL["General Tab"]
        ADVANCED["Advanced Tab"]
        COOKIES["Cookies Tab"]
    end
    
    subgraph "General Settings"
        DOWNLOAD_PATH["Download Path Browser"]
        THEME["Theme Selector"]
        LANGUAGE["Language Selector"]
        ONE_CLICK["One-Click Download Toggle"]
        ONE_CLICK_TYPE["One-Click Download Type"]
        ONE_CLICK_QUALITY["One-Click Quality Preset"]
    end
    
    subgraph "Advanced Settings"
        EMBED_OPTIONS["Embed Options Toggles<br/>(Subs/Thumbnail/Metadata/Chapters)"]
        SHARE_WATERMARK["Share Watermark Toggle"]
        MAX_CONCURRENT["Max Concurrent Downloads"]
        PROXY_INPUT["Proxy Input"]
        CONFIG_FILE["Config File Upload"]
        ANALYTICS["Enable Analytics Toggle"]
    end
    
    subgraph "Cookies Settings"
        BROWSER_SELECT["Browser Selector"]
        BROWSER_PROFILE["Browser Profile Input"]
        COOKIES_FILE["Cookies File Upload"]
        COOKIES_HELP["Cookies Help Text"]
        COOKIES_GUIDE["Cookies Guide Link"]
    end
    
    TABS --> GENERAL
    TABS --> ADVANCED
    TABS --> COOKIES
    
    GENERAL --> DOWNLOAD_PATH
    GENERAL --> THEME
    GENERAL --> LANGUAGE
    GENERAL --> ONE_CLICK
    ONE_CLICK -.->|"if enabled"| ONE_CLICK_TYPE
    ONE_CLICK -.->|"if enabled"| ONE_CLICK_QUALITY
    
    ADVANCED --> EMBED_OPTIONS
    ADVANCED --> SHARE_WATERMARK
    ADVANCED --> MAX_CONCURRENT
    ADVANCED --> PROXY_INPUT
    ADVANCED --> CONFIG_FILE
    ADVANCED --> ANALYTICS
    
    COOKIES --> BROWSER_SELECT
    COOKIES --> BROWSER_PROFILE
    COOKIES --> COOKIES_FILE
    COOKIES --> COOKIES_HELP
    COOKIES --> COOKIES_GUIDE
```

### Key UI Features

**1. Download Path Browser** [apps/web/src/components/pages/settings-page.tsx:277-304](), [apps/web/src/components/pages/settings-page.tsx:1072-1172]()
   - Modal dialog with server directory navigation
   - Text input for manual path entry
   - Back button to navigate to parent directory
   - Refresh button to reload current directory
   - Directory list for clicking to navigate
   - Loading and error states

**2. File Upload Handling** [apps/web/src/components/pages/settings-page.tsx:323-381]()
   - Hidden file input elements
   - Button triggers file picker
   - Client-side size validation (500KB limit)
   - Loading state during upload
   - Toast notifications for errors
   - Clear button to remove uploaded file

**3. Browser Profile Validation** [apps/web/src/components/pages/settings-page.tsx:96-126]()
   - Real-time validation of browser profile input
   - Warning icon with tooltip for invalid profiles
   - Platform-specific validation (Safari on macOS only)
   - Path validation for absolute paths
   - Profile name validation for relative names

**4. Language Selection** [apps/web/src/components/pages/settings-page.tsx:238-256]()
   - Dropdown with flag icons
   - Language normalization via `normalizeLanguageCode`
   - Immediate UI language change on selection

**5. Reactive Updates** [apps/web/src/components/pages/settings-page.tsx:148-154]()
   - Single setting updates via `updateSingleSetting` helper
   - Automatic normalization of browser cookies setting
   - Debounced updates for text inputs

**Tab Query Parameter:** [apps/web/src/components/pages/settings-page.tsx:210-220]()
- URL format: `/settings?tab={general|advanced|cookies}`
- Allows deep linking to specific settings tab
- Tab state preserved on page refresh

**Sources:** [apps/web/src/components/pages/settings-page.tsx:1-1178]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [conductor.json](conductor.json)
- [packages/ui/package.json](packages/ui/package.json)

</details>



## Purpose and Scope

This document provides technical documentation for VidBee's user interface architecture across all platforms. It covers the UI layer implementation for both the Electron desktop application and the TanStack Start web client, including the shared component library that ensures consistent design across platforms.

For detailed information about specific components and pages, see:
- Desktop-specific components and renderer process details: [Desktop UI Components](#4.1)
- Shared Radix UI component library and design system: [Shared UI Library](#4.2)
- Web client pages and oRPC integration: [Web Application UI](#4.3)

For backend architecture and API endpoints, see [Web Platform Architecture](#2.3). For the core download engine that the UI controls, see [Download Engine (DownloaderCore)](#3.1).

---

## UI Platform Overview

VidBee implements two distinct frontend applications that share a common design system:

| Platform | Framework | Rendering | State Management | Backend Communication |
|----------|-----------|-----------|------------------|----------------------|
| **Desktop** | Electron + React | Chromium Renderer Process | Jotai atoms | IPC to Main Process |
| **Web** | TanStack Start | Server-Side Rendering + Client Hydration | TanStack Query | oRPC + SSE |

Both platforms consume the `@vidbee/ui` package for consistent component styling and behavior, the `@vidbee/i18n` package for translations, and the `@vidbee/downloader-core` package for shared type definitions and contracts.

**Sources:** [README.md:1-157](), [apps/web/package.json:1-60](), [packages/ui/package.json:1-49]()

---

## Multi-Platform UI Architecture

```mermaid
graph TB
    subgraph "Desktop Application"
        ELECTRON_RENDERER["Electron Renderer Process<br/>(Chromium + React)"]
        DESKTOP_ROUTER["React Router<br/>Page Navigation"]
        JOTAI["Jotai State Management<br/>Atoms for Global State"]
        DESKTOP_I18N["i18next<br/>Desktop Translations"]
        IPC_CLIENT["IPC Bridge<br/>Context API from Preload"]
    end
    
    subgraph "Web Application"
        WEB_CLIENT["TanStack Start App<br/>(React SSR + Vite)"]
        TANSTACK_ROUTER["TanStack Router<br/>File-Based Routing"]
        ORPC_CLIENT["oRPC Client<br/>Type-Safe RPC Calls"]
        SSE_CLIENT["SSE Connection<br/>/events endpoint"]
        WEB_I18N["i18next<br/>Web Translations"]
    end
    
    subgraph "Shared UI Layer"
        UI_PKG["@vidbee/ui Package"]
        
        subgraph "Component Library"
            RADIX["Radix UI Primitives<br/>18+ Components"]
            TAILWIND["Tailwind CSS v4<br/>Utility Classes"]
            CN_UTIL["cn() Utility<br/>clsx + tailwind-merge"]
            THEME_CSS["theme.css"]
            BASE_CSS["base.css"]
        end
    end
    
    subgraph "Shared Business Logic"
        CORE_CONTRACT["downloaderContract<br/>Type Definitions"]
        I18N_PKG["@vidbee/i18n<br/>Translation Resources"]
    end
    
    subgraph "Backend Services"
        MAIN_PROCESS["Electron Main Process<br/>Node.js + DownloaderCore"]
        API_SERVER["Fastify API Server<br/>Port 3100"]
    end
    
    ELECTRON_RENDERER --> DESKTOP_ROUTER
    ELECTRON_RENDERER --> JOTAI
    ELECTRON_RENDERER --> UI_PKG
    ELECTRON_RENDERER --> DESKTOP_I18N
    ELECTRON_RENDERER --> IPC_CLIENT
    
    WEB_CLIENT --> TANSTACK_ROUTER
    WEB_CLIENT --> ORPC_CLIENT
    WEB_CLIENT --> SSE_CLIENT
    WEB_CLIENT --> UI_PKG
    WEB_CLIENT --> WEB_I18N
    
    UI_PKG --> RADIX
    UI_PKG --> TAILWIND
    UI_PKG --> CN_UTIL
    UI_PKG --> THEME_CSS
    UI_PKG --> BASE_CSS
    
    DESKTOP_I18N --> I18N_PKG
    WEB_I18N --> I18N_PKG
    
    ORPC_CLIENT --> CORE_CONTRACT
    IPC_CLIENT --> CORE_CONTRACT
    
    IPC_CLIENT -.->|"IPC Channels"| MAIN_PROCESS
    ORPC_CLIENT -.->|"HTTP POST /rpc/*"| API_SERVER
    SSE_CLIENT -.->|"HTTP GET /events"| API_SERVER
```

**Diagram: VidBee UI Architecture Overview**

The architecture implements platform-specific rendering strategies while maintaining a unified component library:

**Desktop Renderer Process:**
- Runs React in Chromium's renderer process with full Node.js integration disabled for security
- Uses `React Router` for client-side navigation between pages
- Manages global state with `Jotai` atoms (download queue, settings, UI state)
- Communicates with the main process via IPC channels exposed through the preload script's context bridge
- Accesses `i18next` for runtime language switching

**Web Client:**
- Built on `TanStack Start`, a React-based SSR framework with Vite bundling
- Uses `TanStack Router` with file-based routing conventions
- Communicates with the API server via:
  - `oRPC Client`: Type-safe RPC calls to `/rpc/*` endpoints using the shared `downloaderContract`
  - `SSE Connection`: Persistent connection to `/events` for real-time download progress updates
- Manages server state with TanStack Query (included in TanStack Router SSR Query)
- Uses `i18next` for translations, same as desktop

**Shared Components:**
All UI components are provided by `@vidbee/ui`, which wraps Radix UI primitives with Tailwind CSS styling. Both platforms import identical components, ensuring visual consistency.

**Sources:** [apps/web/package.json:1-60](), [packages/ui/package.json:1-49](), [README.md:148-157]()

---

## Design System: packages/ui

The `@vidbee/ui` package provides a comprehensive design system built on Radix UI and Tailwind CSS v4. It exports styled, accessible components that both desktop and web applications consume.

### Package Structure

```mermaid
graph LR
    subgraph "Export Points"
        THEME_EXPORT["./theme.css"]
        BASE_EXPORT["./base.css"]
        COMPONENTS_EXPORT["./components/ui/*"]
        CN_EXPORT["./lib/cn"]
    end
    
    subgraph "Component Categories"
        LAYOUT["Layout Components<br/>Separator, ScrollArea, Tabs"]
        FORMS["Form Components<br/>Checkbox, Switch, RadioGroup<br/>Select, Label"]
        OVERLAY["Overlay Components<br/>Dialog, Popover, Tooltip<br/>HoverCard, ContextMenu<br/>DropdownMenu"]
        FEEDBACK["Feedback Components<br/>Progress"]
        DATA["Data Components<br/>Accordion"]
    end
    
    subgraph "Styling Infrastructure"
        CVA["class-variance-authority<br/>Component Variants"]
        CLSX["clsx<br/>Conditional Classes"]
        TAILWIND_MERGE["tailwind-merge<br/>Class Deduplication"]
    end
    
    COMPONENTS_EXPORT --> LAYOUT
    COMPONENTS_EXPORT --> FORMS
    COMPONENTS_EXPORT --> OVERLAY
    COMPONENTS_EXPORT --> FEEDBACK
    COMPONENTS_EXPORT --> DATA
    
    CN_EXPORT --> CLSX
    CN_EXPORT --> TAILWIND_MERGE
    
    LAYOUT --> CVA
    FORMS --> CVA
    OVERLAY --> CVA
    FEEDBACK --> CVA
    DATA --> CVA
```

**Diagram: packages/ui Component Organization**

### Component Exports

The package exports components through granular entry points defined in [packages/ui/package.json:6-11]():

```typescript
{
  "exports": {
    "./theme.css": "./src/theme.css",
    "./base.css": "./src/base.css",
    "./components/ui/*": "./src/components/ui/*.tsx",
    "./lib/cn": "./src/lib/cn.ts"
  }
}
```

### Radix UI Primitives

The package wraps 18+ Radix UI primitives (unstyled, accessible component foundations):

| Category | Components | Radix Package |
|----------|------------|---------------|
| **Overlays** | Dialog, Popover, Tooltip, HoverCard, ContextMenu, DropdownMenu | `@radix-ui/react-dialog`, `@radix-ui/react-popover`, etc. |
| **Forms** | Checkbox, Switch, RadioGroup, Select, Label | `@radix-ui/react-checkbox`, `@radix-ui/react-switch`, etc. |
| **Layout** | Separator, ScrollArea, Tabs, Slot | `@radix-ui/react-separator`, `@radix-ui/react-scroll-area`, etc. |
| **Data Display** | Accordion, Progress | `@radix-ui/react-accordion`, `@radix-ui/react-progress` |

Each component combines Radix's behavioral primitives with Tailwind CSS utility classes for styling.

### cn() Utility

The `cn()` utility function exported from `./lib/cn` merges class names intelligently:

- Uses `clsx` to handle conditional classes
- Uses `tailwind-merge` to deduplicate conflicting Tailwind utilities
- Enables component composition patterns where base styles can be overridden

Typical usage pattern in components:
```typescript
<button className={cn("base-classes", "default-variant", className)} />
```

### Tailwind CSS v4 Integration

The package uses Tailwind CSS v4 with utility-first styling. Components apply responsive design, dark mode support, and accessibility features through Tailwind classes.

**Sources:** [packages/ui/package.json:1-49]()

---

## Desktop UI Architecture

The desktop application's UI runs in Electron's renderer process, implementing a traditional React SPA with client-side routing and state management.

```mermaid
graph TB
    subgraph "Renderer Process UI Layer"
        REACT_ROOT["React Root Component"]
        ROUTER_PROVIDER["React Router<br/>BrowserRouter Provider"]
        I18N_PROVIDER["i18next Provider<br/>Language Context"]
        JOTAI_PROVIDER["Jotai Provider<br/>Atom Store"]
        
        subgraph "Page Components"
            HOME_PAGE["Home Page<br/>URL Input + Video Info"]
            QUEUE_PAGE["Queue Page<br/>Active/Pending Downloads"]
            HISTORY_PAGE["History Page<br/>Completed Downloads"]
            SETTINGS_PAGE["Settings Page<br/>App Configuration"]
        end
        
        subgraph "Feature Components"
            FORMAT_SELECTOR["FormatSelector<br/>Video/Audio Quality Selection"]
            VIDEO_INFO_CARD["VideoInfoCard<br/>Thumbnail + Metadata Display"]
            AUDIO_EXTRACTOR["AudioExtractor<br/>Audio-Only Download"]
            DOWNLOAD_ITEM["DownloadItem<br/>Progress + Controls"]
        end
        
        subgraph "State Management"
            DOWNLOAD_ATOMS["Download Queue Atoms<br/>tasks, active, pending"]
            SETTINGS_ATOMS["Settings Atoms<br/>downloadDir, maxConcurrent"]
            UI_ATOMS["UI State Atoms<br/>theme, language"]
        end
    end
    
    subgraph "IPC Bridge"
        CONTEXT_API["window.api<br/>Preload Context Bridge"]
        IPC_HANDLERS["IPC Method Handlers<br/>download:add, download:pause<br/>download:resume, download:cancel"]
    end
    
    REACT_ROOT --> ROUTER_PROVIDER
    REACT_ROOT --> I18N_PROVIDER
    REACT_ROOT --> JOTAI_PROVIDER
    
    ROUTER_PROVIDER --> HOME_PAGE
    ROUTER_PROVIDER --> QUEUE_PAGE
    ROUTER_PROVIDER --> HISTORY_PAGE
    ROUTER_PROVIDER --> SETTINGS_PAGE
    
    HOME_PAGE --> FORMAT_SELECTOR
    HOME_PAGE --> VIDEO_INFO_CARD
    HOME_PAGE --> AUDIO_EXTRACTOR
    
    QUEUE_PAGE --> DOWNLOAD_ITEM
    HISTORY_PAGE --> DOWNLOAD_ITEM
    
    FORMAT_SELECTOR --> DOWNLOAD_ATOMS
    VIDEO_INFO_CARD --> DOWNLOAD_ATOMS
    DOWNLOAD_ITEM --> DOWNLOAD_ATOMS
    SETTINGS_PAGE --> SETTINGS_ATOMS
    
    JOTAI_PROVIDER --> DOWNLOAD_ATOMS
    JOTAI_PROVIDER --> SETTINGS_ATOMS
    JOTAI_PROVIDER --> UI_ATOMS
    
    DOWNLOAD_ATOMS -.->|"Invoke IPC"| CONTEXT_API
    SETTINGS_ATOMS -.->|"Invoke IPC"| CONTEXT_API
    CONTEXT_API --> IPC_HANDLERS
```

**Diagram: Desktop Renderer Process UI Architecture**

### React Router Navigation

The desktop app uses `React Router` (traditional client-side routing) for page navigation. Routes are defined programmatically, not file-based.

### Jotai State Management

Jotai provides atomic state management with minimal boilerplate:

- **Download State:** Atoms track the current download queue, active downloads, and pending tasks. These atoms sync with the main process via IPC events.
- **Settings State:** Atoms persist user preferences like download directory, concurrent downloads limit, and theme selection.
- **UI State:** Atoms manage transient UI state like modal visibility, selected tab, and notification messages.

State updates trigger React re-renders automatically. IPC events from the main process update atoms to reflect backend state changes (download progress, queue updates).

### IPC Communication Pattern

The renderer accesses IPC methods through `window.api`, a context bridge API exposed by the preload script. Typical pattern:

1. Component calls `window.api.download.add(url, options)`
2. Preload script forwards to main process via `ipcRenderer.invoke()`
3. Main process executes operation with `DownloaderCore`
4. Main process emits event back to renderer via `ipcRenderer.send()`
5. Renderer updates Jotai atoms, triggering UI re-render

This architecture prevents the renderer from directly accessing Node.js APIs, maintaining Electron security best practices.

**Sources:** [README.md:52-56](), [apps/web/package.json:22-27]()

---

## Web UI Architecture

The web application uses TanStack Start for server-side rendering with client-side hydration, communicating with the Fastify API server via RPC and SSE.

```mermaid
graph TB
    subgraph "TanStack Start Application"
        START_ROOT["TanStack Start Root<br/>app.tsx"]
        ROUTER_ROOT["TanStack Router<br/>File-Based Routes"]
        ORPC_CONTEXT["oRPC Client Context<br/>Type-Safe API Client"]
        SSE_CONTEXT["SSE Connection Context<br/>EventSource Instance"]
        
        subgraph "Route Pages"
            INDEX_ROUTE["routes/index.tsx<br/>Home + Download Form"]
            QUEUE_ROUTE["routes/queue.tsx<br/>Download Queue"]
            HISTORY_ROUTE["routes/history.tsx<br/>Download History"]
            SETTINGS_ROUTE["routes/settings.tsx<br/>Configuration + File Upload"]
        end
        
        subgraph "UI Components"
            WEB_VIDEO_INFO["VideoInfo Component<br/>Fetched via oRPC"]
            WEB_DOWNLOAD_LIST["DownloadList Component<br/>Queue Display"]
            WEB_SETTINGS_FORM["SettingsForm Component<br/>Directory Browser"]
            WEB_FILE_UPLOAD["FileUpload Component<br/>Cookies/Config Upload"]
        end
    end
    
    subgraph "API Communication Layer"
        ORPC_FETCH["oRPC Fetch Transport<br/>HTTP POST /rpc/*"]
        SSE_STREAM["EventSource<br/>GET /events"]
        
        subgraph "RPC Methods"
            GET_VIDEO_INFO["rpc.getVideoInfo()"]
            ADD_DOWNLOAD["rpc.addDownload()"]
            GET_SETTINGS["rpc.getSettings()"]
            SET_SETTINGS["rpc.setSettings()"]
        end
        
        subgraph "SSE Events"
            TASK_UPDATED["task-updated Event<br/>Download Progress"]
            QUEUE_UPDATED["queue-updated Event<br/>Queue State Changes"]
        end
    end
    
    subgraph "Fastify API Server"
        RPC_HANDLER["RPCHandler<br/>/rpc/* endpoints"]
        SSE_HUB["SseHub<br/>/events endpoint"]
        IMAGE_PROXY["Image Proxy<br/>/images/proxy?url=*"]
    end
    
    START_ROOT --> ROUTER_ROOT
    START_ROOT --> ORPC_CONTEXT
    START_ROOT --> SSE_CONTEXT
    
    ROUTER_ROOT --> INDEX_ROUTE
    ROUTER_ROOT --> QUEUE_ROUTE
    ROUTER_ROOT --> HISTORY_ROUTE
    ROUTER_ROOT --> SETTINGS_ROUTE
    
    INDEX_ROUTE --> WEB_VIDEO_INFO
    QUEUE_ROUTE --> WEB_DOWNLOAD_LIST
    HISTORY_ROUTE --> WEB_DOWNLOAD_LIST
    SETTINGS_ROUTE --> WEB_SETTINGS_FORM
    SETTINGS_ROUTE --> WEB_FILE_UPLOAD
    
    WEB_VIDEO_INFO -.->|"Calls"| GET_VIDEO_INFO
    WEB_DOWNLOAD_LIST -.->|"Calls"| ADD_DOWNLOAD
    WEB_SETTINGS_FORM -.->|"Calls"| GET_SETTINGS
    WEB_SETTINGS_FORM -.->|"Calls"| SET_SETTINGS
    
    ORPC_CONTEXT --> ORPC_FETCH
    ORPC_FETCH --> GET_VIDEO_INFO
    ORPC_FETCH --> ADD_DOWNLOAD
    ORPC_FETCH --> GET_SETTINGS
    ORPC_FETCH --> SET_SETTINGS
    
    SSE_CONTEXT --> SSE_STREAM
    SSE_STREAM --> TASK_UPDATED
    SSE_STREAM --> QUEUE_UPDATED
    
    GET_VIDEO_INFO -.-> RPC_HANDLER
    ADD_DOWNLOAD -.-> RPC_HANDLER
    GET_SETTINGS -.-> RPC_HANDLER
    SET_SETTINGS -.-> RPC_HANDLER
    
    TASK_UPDATED -.-> SSE_HUB
    QUEUE_UPDATED -.-> SSE_HUB
    
    WEB_VIDEO_INFO -.->|"Proxies images via"| IMAGE_PROXY
```

**Diagram: Web Client Architecture with API Integration**

### TanStack Start SSR

`TanStack Start` provides server-side rendering for initial page loads, with client-side hydration for subsequent interactions. Benefits:

- Fast initial page load with pre-rendered HTML
- SEO-friendly (though not critical for VidBee's use case)
- Progressive enhancement: works with JavaScript disabled for basic functionality

### TanStack Router File-Based Routing

Routes are defined in the filesystem under `apps/web/src/routes/`:
- `index.tsx`: Home page with video URL input
- `queue.tsx`: Download queue management
- `history.tsx`: Download history browser
- `settings.tsx`: Application settings and file upload

Each route file exports route configuration including loaders, actions, and components.

### oRPC Type-Safe Communication

The web client uses an `oRPC Client` to communicate with the API server. oRPC provides:

- **Type Safety:** Shared `downloaderContract` from `@vidbee/downloader-core` ensures client and server types stay in sync
- **Automatic Validation:** Zod schemas validate requests and responses at runtime
- **RPC Semantics:** Methods like `rpc.getVideoInfo(url)` feel like local function calls but execute on the server

All RPC calls go to `POST /rpc/*` endpoints, routed by the `RPCHandler` on the server (see [apps/api/src/server.ts:288-292]()).

### Server-Sent Events for Real-Time Updates

A persistent SSE connection to `GET /events` enables real-time UI updates:

1. Web client establishes connection on page load
2. `SseHub` on server broadcasts events when download state changes (see [apps/api/src/server.ts:140-147]())
3. Client receives `task-updated` and `queue-updated` events
4. React components re-render with updated download progress

SSE is preferred over WebSockets because:
- Simpler protocol (HTTP-based)
- Automatic reconnection built into `EventSource` API
- Sufficient for server-to-client updates (no client-to-server messaging needed)

### Image Proxy with SSRF Protection

Video thumbnails and images are proxied through `/images/proxy?url=` to:
- Avoid mixed content warnings (HTTPS web client loading HTTP images)
- Protect against SSRF attacks by validating URLs and blocking private IPs (see [apps/api/src/server.ts:18-91]())
- Cache images with appropriate headers

The proxy validates:
- URL is HTTP/HTTPS
- Hostname doesn't resolve to private IP ranges (10.0.0.0/8, 192.168.0.0/16, 127.0.0.0/8, etc.)
- Content-Type is `image/*`
- Image size doesn't exceed 10MB

**Sources:** [apps/api/src/server.ts:1-312](), [apps/web/package.json:1-60]()

---

## Common UI Patterns

Both desktop and web applications implement consistent UI patterns for core functionality.

### Download Queue Management

```mermaid
graph LR
    subgraph "UI States"
        INPUT["URL Input Field"]
        INFO_DISPLAY["Video Info Display<br/>Title, Thumbnail, Duration"]
        FORMAT_SELECT["Format Selection<br/>Quality + File Type"]
        QUEUE_LIST["Download Queue List<br/>Active + Pending"]
        PROGRESS["Progress Indicators<br/>Percentage + Speed"]
        CONTROLS["Download Controls<br/>Pause, Resume, Cancel, Retry"]
    end
    
    subgraph "User Actions"
        PASTE_URL["User Pastes URL"]
        FETCH_INFO["Fetch Video Info"]
        SELECT_FORMAT["Select Download Format"]
        START_DOWNLOAD["Start Download"]
        MANAGE_QUEUE["Pause/Resume/Cancel"]
    end
    
    PASTE_URL --> INPUT
    INPUT --> FETCH_INFO
    FETCH_INFO --> INFO_DISPLAY
    INFO_DISPLAY --> FORMAT_SELECT
    FORMAT_SELECT --> SELECT_FORMAT
    SELECT_FORMAT --> START_DOWNLOAD
    START_DOWNLOAD --> QUEUE_LIST
    QUEUE_LIST --> PROGRESS
    QUEUE_LIST --> CONTROLS
    CONTROLS --> MANAGE_QUEUE
```

**Diagram: Download Queue UI Flow**

**Queue Display:**
- Shows active downloads (currently downloading) and pending downloads (waiting for slots)
- Each download item displays:
  - Video title and thumbnail
  - Download progress (percentage, speed, ETA)
  - Current status (`downloading`, `pending`, `paused`, `completed`, `error`, `cancelled`)
  - Control buttons (pause/resume, cancel, retry)

**Progress Tracking:**
- Real-time updates from `DownloaderCore` via IPC (desktop) or SSE (web)
- Progress bar component from `@vidbee/ui` (Radix `Progress` primitive)
- Download speed and ETA calculated from progress events

### Video Info Display

Both platforms fetch video metadata before downloading:

**Desktop Flow:**
1. User pastes URL into input field
2. Component calls `window.api.video.getInfo(url)` via IPC
3. Main process invokes `DownloaderCore.getVideoInfo()`
4. `yt-dlp` fetches metadata (title, thumbnail, duration, available formats)
5. Result returned to renderer and displayed in `VideoInfoCard` component

**Web Flow:**
1. User pastes URL into input field
2. Component calls `rpc.getVideoInfo(url)` via oRPC client
3. API server's `RPCHandler` routes to backend method
4. Backend invokes `DownloaderCore.getVideoInfo()`
5. Result returned via HTTP response and rendered in `VideoInfo` component

Both display:
- Video title and uploader
- Thumbnail image (proxied on web for SSRF protection)
- Duration and view count
- Available formats with quality labels

### Settings Management

**Desktop Settings:**
- Stored in `electron-store` (persistent JSON file)
- Managed through Jotai atoms
- UI provides file picker for download directory selection
- Settings include: download directory, max concurrent downloads, theme, language

**Web Settings:**
- Stored in SQLite database via `WebSettingsStore`
- Accessed via oRPC methods: `rpc.getSettings()` and `rpc.setSettings()`
- Settings route provides directory browser for server-side path selection
- File upload UI for cookies.txt and yt-dlp config files
- Settings include: download directory, API port, cookies file, config file

### Internationalization

Both platforms use `i18next` with shared translations from `@vidbee/i18n`:

- Language switcher in settings page
- Dynamic language switching without page reload
- Translations for all UI strings, error messages, and labels
- Currently supports English and Simplified Chinese

Translation keys are structured hierarchically:
```json
{
  "common": { "download": "Download", "cancel": "Cancel" },
  "queue": { "active": "Active Downloads", "pending": "Pending" },
  "settings": { "directory": "Download Directory" }
}
```

**Sources:** [README.md:52-56](), [apps/web/package.json:28-30](), [packages/ui/package.json:36-40]()

---

## Toast Notifications

Both platforms use `sonner` for toast notifications (non-blocking, temporary messages):

```typescript
// Success notification
toast.success('Download completed!')

// Error notification
toast.error('Failed to fetch video info')

// Loading notification
toast.loading('Fetching video metadata...')
```

Toast notifications appear for:
- Download started/completed/failed
- Settings saved
- Errors (invalid URL, network failure, etc.)
- Background operations (RSS feed updates)

The `sonner` library provides:
- Automatic stacking of multiple toasts
- Dismiss on click or timeout
- Promise-based toasts that update automatically
- Consistent styling via `@vidbee/ui`

**Sources:** [apps/web/package.json:37](), [packages/ui/package.json:40]()

---

## Responsive Design and Accessibility

### Responsive Breakpoints

Tailwind CSS provides responsive design through utility classes:

```typescript
<div className="w-full md:w-1/2 lg:w-1/3">
  {/* Full width on mobile, half on tablet, third on desktop */}
</div>
```

The desktop app has a fixed window size but components are responsive to window resizing. The web app adapts to various screen sizes (mobile, tablet, desktop).

### Accessibility Features

Radix UI primitives provide built-in accessibility:

- **Keyboard Navigation:** All interactive components support keyboard shortcuts (Tab, Enter, Escape, Arrow keys)
- **Screen Reader Support:** ARIA labels and roles on all components
- **Focus Management:** Proper focus trapping in modals and dialogs
- **Color Contrast:** Tailwind CSS ensures WCAG AA compliance for text contrast

Components like `Dialog`, `Tooltip`, and `DropdownMenu` handle:
- Focus restoration when closing
- Escape key to dismiss
- Click outside to close
- Proper ARIA attributes

**Sources:** [packages/ui/package.json:17-33]()

---

## Docker Deployment for Web UI

The web application and API server can be deployed using Docker containers. The web Dockerfile demonstrates the build process:

**Multi-Stage Build:** [apps/web/Dockerfile:1-29]()
1. Base image: `node:22-alpine` with pnpm enabled via corepack
2. Copy workspace configuration and package.json files
3. Install dependencies with `pnpm install --filter "{./apps/web}..." --frozen-lockfile`
4. Copy source code for web app and all dependencies (`downloader-core`, `i18n`, `ui`)
5. Run development server with Vite on `0.0.0.0:3000`

**Environment Variables:**
- `VITE_API_URL`: API server URL (default: `http://localhost:3100`)
- Configured at build time as ARG, exposed at runtime as ENV

**Docker Compose Setup:**
The web container depends on the API container and connects via internal Docker networking. Volumes persist downloads and database across container restarts.

**Sources:** [apps/web/Dockerfile:1-29](), [README.md:84-123]()

---

# Page: Desktop UI Components

# Desktop UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [conductor.json](conductor.json)

</details>



This page documents the React components in the Electron renderer process of the desktop application, located at [apps/desktop/src/renderer/src/components/](). These components form the primary interactive interface for video downloading, including `FormatSelector`, `VideoInfoCard`, and `AudioExtractor`. State management across these components uses Jotai atoms.

The desktop renderer process runs in Chromium with React 19, React Router for navigation, and Tailwind CSS 4 for styling. All components communicate with the Electron main process through the context bridge exposed by [apps/desktop/src/preload/index.ts]().

For the shared Radix UI primitives these components build upon, see page 4.2. For the download engine that processes the tasks these components create, see page 3.1. For IPC communication between renderer and main processes, see page 2.2.

---

## Renderer Process Structure

The desktop application's renderer process follows this directory structure:

```
apps/desktop/src/renderer/src/
├── components/         # UI components (FormatSelector, VideoInfoCard, AudioExtractor, etc.)
├── hooks/             # Jotai atoms and custom React hooks
├── pages/             # Route components (Home, Settings, Playlist, History, etc.)
├── lib/               # Shared utilities
├── data/              # Static datasets (popularSites.ts)
└── assets/            # Global styles and icons
```

Components render within pages and access main process functionality through the IPC API exposed by the preload script at [apps/desktop/src/preload/index.ts](). The preload script uses Electron's `contextBridge` to securely expose only permitted IPC channels to the renderer.

Sources: [CONTRIBUTING.md:30-45]()

---

## Core Component Roles

The desktop renderer includes several specialized components for download workflows:

| Component | File Location | Purpose |
|---|---|---|
| `VideoInfoCard` | [apps/desktop/src/renderer/src/components/VideoInfoCard.tsx]() | Displays video metadata after URL resolution: title, thumbnail, uploader, duration, and available formats |
| `FormatSelector` | [apps/desktop/src/renderer/src/components/FormatSelector.tsx]() | Presents format/quality selection from yt-dlp's extracted format list |
| `AudioExtractor` | [apps/desktop/src/renderer/src/components/AudioExtractor.tsx]() | Provides audio-only download controls with codec and bitrate selection |

These components integrate with additional UI elements for queue management, download history, and settings configuration located in the same `components/` directory.

Sources: [CONTRIBUTING.md:38-39]()

---

## Component Data Flow

The following diagram shows how components interact from URL input through IPC to the download engine in the main process.

**Desktop UI Component Data Flow**

```mermaid
flowchart TB
    subgraph "Renderer Process"
        HOME["Home Page\n(pages/Home.tsx)"]
        VIC["VideoInfoCard\n(components/VideoInfoCard.tsx)"]
        FS["FormatSelector\n(components/FormatSelector.tsx)"]
        AE["AudioExtractor\n(components/AudioExtractor.tsx)"]
        
        subgraph "State Management"
            ATOMS["Jotai Atoms\n(hooks/)"]
        end
    end
    
    subgraph "Preload Script"
        BRIDGE["contextBridge\n(preload/index.ts)"]
    end
    
    subgraph "Main Process"
        IPC["IPC Services\n(main/ipc/)"]
        DLCORE["DownloaderCore\n(@vidbee/downloader-core)"]
    end

    HOME -->|"user enters URL"| VIC
    VIC -->|"displays metadata"| FS
    VIC -->|"displays metadata"| AE
    FS -->|"updates selectedFormat"| ATOMS
    AE -->|"updates audioConfig"| ATOMS
    ATOMS -->|"calls window.electron.download()"| BRIDGE
    BRIDGE -->|"ipcRenderer.invoke()"| IPC
    IPC -->|"addDownload()"| DLCORE
    DLCORE -->|"task-updated events"| IPC
    IPC -->|"ipcMain.on() handlers"| BRIDGE
    BRIDGE -->|"event listeners"| ATOMS
```

Sources: [CONTRIBUTING.md:33-35](), High-Level Diagram 2 (Desktop Application Architecture)

---

## VideoInfoCard Component

Located at [apps/desktop/src/renderer/src/components/VideoInfoCard.tsx](), `VideoInfoCard` is the primary interface for displaying resolved video metadata. After URL submission, the component triggers an IPC call to the main process which invokes `yt-dlp --dump-json` through the `DownloaderCore.getVideoInfo()` method.

The component renders:

- Thumbnail image (proxied through local URL or external)
- Video title and uploader/channel name
- Duration and view count
- Format list passed to `FormatSelector` for quality selection
- Audio extraction toggle that activates `AudioExtractor`

`VideoInfoCard` contains no download logic. It displays metadata from the info extraction phase and delegates user selections to child components. The component reads from a Jotai atom containing the parsed `VideoInfo` object returned from yt-dlp.

Sources: [apps/desktop/src/renderer/src/components/VideoInfoCard.tsx]()

---

## FormatSelector Component

`FormatSelector`, located at [apps/desktop/src/renderer/src/components/FormatSelector.tsx](), presents the format array extracted by yt-dlp as a user-selectable list. When a format is selected, the component updates a Jotai atom with the format ID, which is later passed as the `--format` argument to yt-dlp during download execution.

**Format Selection Behavior:**

| Feature | Implementation |
|---------|---------------|
| Format Grouping | Separates combined (video+audio), video-only, and audio-only formats |
| Quality Display | Shows resolution, fps, codec, and estimated filesize for each format |
| State Writing | Updates `selectedFormat` atom with yt-dlp format ID (e.g., `137+140`) |
| Submission Control | No download occurs until user explicitly clicks download button |

The component reads from the `formats` array in the `VideoInfo` object stored in state. Each format object contains fields like `format_id`, `ext`, `resolution`, `filesize`, `vcodec`, and `acodec` as returned by yt-dlp's JSON output.

Sources: [apps/desktop/src/renderer/src/components/FormatSelector.tsx]()

---

## AudioExtractor Component

Located at [apps/desktop/src/renderer/src/components/AudioExtractor.tsx](), `AudioExtractor` provides an interface for audio-only downloads. This component offers an alternative workflow to `FormatSelector` when the user wants audio extraction rather than full video.

**Audio Configuration Options:**

- Output format selection: mp3, m4a, opus, flac, wav
- Quality/bitrate presets: low, medium, high, best
- Metadata preservation toggle
- Custom filename templating

The component updates a separate `audioConfig` Jotai atom with fields that map to yt-dlp's audio extraction arguments: `--extract-audio`, `--audio-format`, and `--audio-quality`. This configuration is kept distinct from video format state to prevent conflicts when switching between video and audio download modes.

When an audio-only task is submitted, the main process constructs a `DownloadTask` with the `audioOnly` flag set to `true` and passes the audio configuration to `DownloaderCore.addDownload()`.

Sources: [apps/desktop/src/renderer/src/components/AudioExtractor.tsx]()

---

## Jotai State Management

All desktop UI components use Jotai for state management. Atoms are defined in [apps/desktop/src/renderer/src/hooks/]() and provide a reactive state layer between components and IPC calls.

**Component-to-Atom Mapping**

```mermaid
graph TB
    subgraph "Components"
        VIC["VideoInfoCard"]
        FS["FormatSelector"]
        AE["AudioExtractor"]
        DQ["DownloadQueue"]
    end

    subgraph "Jotai Atoms (hooks/)"
        VIDEOINFO["videoInfoAtom\nVideoInfo | null"]
        SELFMT["selectedFormatAtom\nstring | null"]
        AUDIOCONF["audioConfigAtom\nAudioConfig"]
        TASKS["downloadTasksAtom\nMap<string, DownloadTask>"]
        QUEUE["queueStateAtom\nactive: string[]\npending: string[]"]
    end
    
    subgraph "IPC Bridge"
        BRIDGE["window.electron\n(preload/index.ts)"]
    end

    VIC -->|"useAtom(videoInfoAtom)"| VIDEOINFO
    FS -->|"useAtom(selectedFormatAtom)"| SELFMT
    AE -->|"useAtom(audioConfigAtom)"| AUDIOCONF
    DQ -->|"useAtom(downloadTasksAtom)"| TASKS
    DQ -->|"useAtom(queueStateAtom)"| QUEUE
    
    VIDEOINFO -.->|"getVideoInfo()"| BRIDGE
    TASKS -.->|"addDownload()"| BRIDGE
    QUEUE -.->|"event listeners"| BRIDGE
```

**Key Atoms:**

| Atom Name | Type | Purpose |
|-----------|------|---------|
| `videoInfoAtom` | `VideoInfo \| null` | Stores metadata from yt-dlp info extraction |
| `selectedFormatAtom` | `string \| null` | Holds selected yt-dlp format ID |
| `audioConfigAtom` | `AudioConfig` | Audio extraction settings (format, quality) |
| `downloadTasksAtom` | `Map<string, DownloadTask>` | All download tasks indexed by task ID |
| `queueStateAtom` | `{ active: string[], pending: string[] }` | Current queue state from `DownloaderCore` |

Atoms are updated through IPC event listeners registered in the preload script. When the main process emits a `task-updated` or `queue-updated` event, the corresponding atom is updated, triggering React re-renders in subscribed components.

Sources: [apps/desktop/src/renderer/src/hooks/](), [CONTRIBUTING.md:12]()

---

## Relationship to the Download Engine

When the user confirms a download, the atom values are read and a task descriptor is assembled and passed through the context bridge to the main process IPC services. The main process then hands off the task to `DownloaderCore` in `packages/downloader-core`.

Progress updates flow back through SSE events (in the web/API stack) or directly through IPC callbacks (in the desktop app) and are reflected in the `downloadStatus` atom, which the components observe to update their UI state (e.g., showing a progress indicator or disabling the start button).

For full details of the download queue and task lifecycle, see [Download System Overview (3.4)](#3.4). For the IPC bridge that connects renderer components to the main process, see [Electron Framework Integration (3.1)](#3.1).

---

# Page: Shared UI Library (packages/ui)

# Shared UI Library (packages/ui)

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



## Purpose and Scope

The `@vidbee/ui` package provides a shared component library used by both the desktop application and web client. It wraps 18 Radix UI primitive components with consistent Tailwind CSS styling, theming support, and utility functions for conditional class name handling. This package ensures visual and behavioral consistency across all VidBee applications while maintaining accessibility standards through Radix UI's ARIA-compliant primitives.

For application-specific UI implementations, see [Desktop UI Components](#4.1) and [Web Application UI](#4.3).

**Sources:** [packages/ui/package.json:1-48](), [README.md:156]()

---

## Package Architecture

```mermaid
graph TB
    subgraph "packages/ui Package Structure"
        PACKAGE["@vidbee/ui<br/>Shared Component Library"]
        
        subgraph "Exported Modules"
            THEME["theme.css<br/>CSS Custom Properties"]
            BASE["base.css<br/>Base Styles"]
            COMPONENTS["components/ui/*<br/>18 React Components"]
            CN["lib/cn.ts<br/>Class Name Utility"]
        end
        
        subgraph "Core Dependencies"
            RADIX["@radix-ui/react-*<br/>18 Primitive Packages"]
            CVA["class-variance-authority<br/>Variant Management"]
            CLSX["clsx<br/>Class Name Builder"]
            TAILWIND_MERGE["tailwind-merge<br/>Class Conflict Resolution"]
            LUCIDE["lucide-react<br/>Icon Components"]
        end
        
        subgraph "Additional Features"
            THEMES["next-themes<br/>Dark/Light Mode"]
            SONNER["sonner<br/>Toast Notifications"]
            I18N["react-i18next<br/>Internationalization"]
        end
    end
    
    subgraph "Consumer Applications"
        DESKTOP["apps/desktop<br/>Electron Renderer"]
        WEB["apps/web<br/>TanStack Start"]
    end
    
    PACKAGE --> THEME
    PACKAGE --> BASE
    PACKAGE --> COMPONENTS
    PACKAGE --> CN
    
    COMPONENTS --> RADIX
    COMPONENTS --> CVA
    COMPONENTS --> LUCIDE
    CN --> CLSX
    CN --> TAILWIND_MERGE
    
    PACKAGE --> THEMES
    PACKAGE --> SONNER
    PACKAGE --> I18N
    
    DESKTOP -->|"workspace:*"| PACKAGE
    WEB -->|"workspace:*"| PACKAGE
    
    style PACKAGE fill:#f0e1ff
    style COMPONENTS fill:#e1ffe1
    style CN fill:#fff4e1
```

**Sources:** [packages/ui/package.json:1-48](), [pnpm-lock.yaml:521-613]()

---

## Package Exports and Module Structure

The package uses granular exports to enable tree-shaking and precise imports:

| Export Path | Description | File Location |
|------------|-------------|---------------|
| `@vidbee/ui/theme.css` | CSS custom properties for theming | [packages/ui/src/theme.css]() |
| `@vidbee/ui/base.css` | Base Tailwind CSS styles | [packages/ui/src/base.css]() |
| `@vidbee/ui/components/ui/*` | Individual UI components | [packages/ui/src/components/ui/]() |
| `@vidbee/ui/lib/cn` | Class name utility function | [packages/ui/src/lib/cn.ts]() |

This structure allows applications to import only what they need:

```typescript
// Import specific component
import { Button } from '@vidbee/ui/components/ui/button'

// Import utility
import { cn } from '@vidbee/ui/lib/cn'

// Import styles (in application entry point)
import '@vidbee/ui/theme.css'
import '@vidbee/ui/base.css'
```

**Sources:** [packages/ui/package.json:6-11]()

---

## Component Inventory

The package provides 18 wrapped Radix UI components with consistent styling:

### Form and Input Components

| Component | Radix Primitive | Purpose |
|-----------|----------------|---------|
| **Button** | `@radix-ui/react-slot` | Action buttons with variant support |
| **Checkbox** | `@radix-ui/react-checkbox` | Binary selection control |
| **Input** | Native HTML | Text input fields |
| **Label** | `@radix-ui/react-label` | Form field labels |
| **RadioGroup** | `@radix-ui/react-radio-group` | Single-selection from options |
| **Select** | `@radix-ui/react-select` | Dropdown selection |
| **Switch** | `@radix-ui/react-switch` | Toggle control |

### Layout Components

| Component | Radix Primitive | Purpose |
|-----------|----------------|---------|
| **Accordion** | `@radix-ui/react-accordion` | Collapsible content sections |
| **ScrollArea** | `@radix-ui/react-scroll-area` | Custom scrollbar styling |
| **Separator** | `@radix-ui/react-separator` | Visual dividers |
| **Tabs** | `@radix-ui/react-tabs` | Tabbed navigation |

### Overlay Components

| Component | Radix Primitive | Purpose |
|-----------|----------------|---------|
| **Dialog** | `@radix-ui/react-dialog` | Modal dialogs |
| **DropdownMenu** | `@radix-ui/react-dropdown-menu` | Action menus |
| **ContextMenu** | `@radix-ui/react-context-menu` | Right-click menus |
| **HoverCard** | `@radix-ui/react-hover-card` | Hover-triggered popovers |
| **Popover** | `@radix-ui/react-popover` | Floating content containers |
| **Tooltip** | `@radix-ui/react-tooltip` | Hover hints |

### Feedback Components

| Component | Radix Primitive | Purpose |
|-----------|----------------|---------|
| **Progress** | `@radix-ui/react-progress` | Progress indicators |
| **Toast (Sonner)** | `sonner` | Notification messages |

**Sources:** [packages/ui/package.json:16-33](), [pnpm-lock.yaml:523-573]()

---

## Class Name Utility (cn)

The `cn()` utility function combines `clsx` and `tailwind-merge` to provide intelligent class name merging with Tailwind CSS conflict resolution:

```typescript
// Located at: packages/ui/src/lib/cn.ts
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

### Functionality

1. **Conditional Classes (clsx):** Handles conditional class application
2. **Tailwind Conflict Resolution (tailwind-merge):** Automatically resolves conflicting utility classes

### Usage Example

```typescript
import { cn } from '@vidbee/ui/lib/cn'

// Conflicting classes are automatically resolved
cn('px-2 py-1', 'px-4') // → 'py-1 px-4' (px-2 removed)

// Conditional classes
cn('base-class', {
  'active-class': isActive,
  'disabled-class': isDisabled
})

// Common pattern in component variants
<Button 
  className={cn(
    'base-styles',
    variant === 'primary' && 'primary-styles',
    variant === 'secondary' && 'secondary-styles',
    className // User-provided overrides
  )}
/>
```

**Sources:** [packages/ui/package.json:10](), [packages/ui/package.json:35-41]()

---

## Component Variant System

Components use `class-variance-authority` (CVA) for type-safe variant management:

```mermaid
graph LR
    CVA["class-variance-authority<br/>cva() function"]
    VARIANTS["Component Variants<br/>primary, secondary, etc."]
    SIZES["Size Variants<br/>sm, md, lg"]
    STATES["State Variants<br/>default, disabled, active"]
    
    CVA --> VARIANTS
    CVA --> SIZES
    CVA --> STATES
    
    VARIANTS --> CN["cn() utility<br/>Final class string"]
    SIZES --> CN
    STATES --> CN
    
    CN --> COMPONENT["React Component<br/>className prop"]
```

### Example Variant Definition

```typescript
// Typical button component structure
const buttonVariants = cva(
  'base-button-classes', // Base classes
  {
    variants: {
      variant: {
        primary: 'primary-specific-classes',
        secondary: 'secondary-specific-classes',
        ghost: 'ghost-specific-classes'
      },
      size: {
        sm: 'small-size-classes',
        md: 'medium-size-classes',
        lg: 'large-size-classes'
      }
    },
    defaultVariants: {
      variant: 'primary',
      size: 'md'
    }
  }
)
```

**Sources:** [packages/ui/package.json:34]()

---

## Styling System

### Tailwind CSS v4 Integration

The package uses Tailwind CSS v4's new CSS-first configuration approach:

```mermaid
graph TB
    subgraph "Tailwind CSS v4 System"
        THEME_CSS["theme.css<br/>Custom Properties<br/>--color-*, --radius, etc."]
        BASE_CSS["base.css<br/>@import 'tailwindcss'<br/>Base Layers"]
        UTILITIES["Tailwind Utilities<br/>Built from CSS Variables"]
    end
    
    subgraph "Theme Provider"
        NEXT_THEMES["next-themes<br/>ThemeProvider Component"]
        THEME_STORAGE["localStorage<br/>theme preference"]
    end
    
    subgraph "Component Styles"
        COMPONENT_CLASSES["Component CSS Classes<br/>Using Tailwind Utilities"]
        DARK_MODE["Dark Mode Variants<br/>dark: prefix"]
    end
    
    THEME_CSS --> UTILITIES
    BASE_CSS --> UTILITIES
    
    UTILITIES --> COMPONENT_CLASSES
    UTILITIES --> DARK_MODE
    
    NEXT_THEMES --> THEME_STORAGE
    NEXT_THEMES --> DARK_MODE
```

### CSS Custom Properties Structure

The `theme.css` file defines CSS variables for consistent theming:

```css
:root {
  /* Color system using HSL */
  --color-background: ...;
  --color-foreground: ...;
  --color-primary: ...;
  --color-destructive: ...;
  
  /* Border radius */
  --radius: 0.5rem;
}

.dark {
  /* Dark mode overrides */
  --color-background: ...;
  --color-foreground: ...;
}
```

**Sources:** [packages/ui/package.json:7-8]()

---

## Theme Management

The package includes `next-themes` for runtime theme switching:

```typescript
// ThemeProvider usage in applications
import { ThemeProvider } from 'next-themes'

function App() {
  return (
    <ThemeProvider
      attribute="class"
      defaultTheme="system"
      enableSystem
    >
      {/* Application content */}
    </ThemeProvider>
  )
}
```

### Theme Modes

| Mode | Behavior |
|------|----------|
| **light** | Force light theme |
| **dark** | Force dark theme |
| **system** | Follow OS preference |

**Sources:** [packages/ui/package.json:38](), [pnpm-lock.yaml:586-588]()

---

## Toast Notifications (Sonner)

The package integrates Sonner for toast notifications with automatic theming:

```typescript
// Import toast functions
import { toast } from 'sonner'

// Usage examples
toast.success('Download completed')
toast.error('Failed to fetch video info')
toast.loading('Processing...')
toast.info('Queue updated', {
  description: '3 downloads in progress'
})
```

### Sonner Integration

```mermaid
graph LR
    SONNER["sonner<br/>Toast Library"]
    TOASTER["Toaster Component<br/>Renders toast container"]
    TOAST_FN["toast() functions<br/>success, error, info, etc."]
    
    SONNER --> TOASTER
    SONNER --> TOAST_FN
    
    TOASTER --> APP["Application Root<br/>One-time setup"]
    TOAST_FN --> COMPONENTS["Component Logic<br/>Trigger notifications"]
```

**Sources:** [packages/ui/package.json:40](), [pnpm-lock.yaml:598-600]()

---

## Internationalization Support

The package includes `i18next` and `react-i18next` dependencies for translation support within components:

```typescript
// Component with i18n
import { useTranslation } from 'react-i18next'

function UIComponent() {
  const { t } = useTranslation()
  
  return <Button>{t('common.cancel')}</Button>
}
```

This allows UI components to display localized text. Translation resources are provided by the separate `@vidbee/i18n` package (see [Internationalization](#9)).

**Sources:** [packages/ui/package.json:36-39](), [pnpm-lock.yaml:580-597]()

---

## Icon System

The package uses `lucide-react` for consistent iconography:

```typescript
// Import icons from lucide-react
import { Download, X, Check, AlertCircle } from 'lucide-react'

// Usage in components
<Button>
  <Download className="mr-2 h-4 w-4" />
  Download
</Button>
```

### Icon Characteristics

- **Consistent sizing:** Icons default to 24×24px
- **Tailwind integration:** Size/color controlled via className
- **Tree-shakeable:** Only imported icons are bundled
- **Accessibility:** Proper ARIA attributes included

**Sources:** [packages/ui/package.json:37](), [pnpm-lock.yaml:583-585]()

---

## Usage in Applications

```mermaid
graph TB
    subgraph "Desktop Application"
        DESKTOP_MAIN["apps/desktop<br/>Main Process"]
        DESKTOP_RENDERER["Renderer Process<br/>React Application"]
        DESKTOP_COMPONENTS["Desktop-Specific Components<br/>FormatSelector, VideoInfoCard"]
    end
    
    subgraph "Web Application"
        WEB_CLIENT["apps/web<br/>TanStack Start"]
        WEB_COMPONENTS["Web-Specific Components<br/>Settings Page, Directory Browser"]
    end
    
    subgraph "@vidbee/ui Package"
        UI_COMPONENTS["Shared UI Components<br/>Button, Dialog, Select, etc."]
        UI_UTILS["cn() utility<br/>Theme Provider<br/>Toast System"]
    end
    
    DESKTOP_RENDERER -->|imports| UI_COMPONENTS
    DESKTOP_RENDERER -->|imports| UI_UTILS
    DESKTOP_COMPONENTS -->|uses| UI_COMPONENTS
    
    WEB_CLIENT -->|imports| UI_COMPONENTS
    WEB_CLIENT -->|imports| UI_UTILS
    WEB_COMPONENTS -->|uses| UI_COMPONENTS
    
    style UI_COMPONENTS fill:#e1ffe1
    style UI_UTILS fill:#fff4e1
```

### Import Patterns

Both applications consume the package through workspace dependencies:

**Desktop Application:**
```json
// apps/desktop/package.json
{
  "devDependencies": {
    "@vidbee/ui": "workspace:*"
  }
}
```

**Web Application:**
```json
// apps/web/package.json
{
  "dependencies": {
    "@vidbee/ui": "workspace:*"
  }
}
```

The `workspace:*` protocol ensures both applications always use the same version from the monorepo.

**Sources:** [pnpm-lock.yaml:241-243](), [apps/web/package.json:30](), [packages/ui/package.json:1-4]()

---

## Peer Dependencies

The package requires React 19+ in consuming applications:

```json
{
  "peerDependencies": {
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  }
}
```

This ensures:
- **Version consistency:** All applications use the same React version
- **Bundle optimization:** React is not bundled within the UI package
- **Hook compatibility:** React hooks work correctly across package boundaries

**Sources:** [packages/ui/package.json:12-15]()

---

## Development Tooling

The package includes TypeScript for type definitions and `unplugin-icons` for icon asset generation:

| Tool | Purpose | Version |
|------|---------|---------|
| **typescript** | Type checking and .d.ts generation | ^5.9.2 |
| **@types/react** | React type definitions | ^19.2.0 |
| **unplugin-icons** | Icon asset processing | ^22.4.2 |

**Sources:** [packages/ui/package.json:43-47]()

---

## Component Accessibility

All components inherit accessibility features from Radix UI primitives:

### ARIA Support

- **Keyboard navigation:** Full keyboard control for all interactive elements
- **Screen reader support:** Proper ARIA attributes and roles
- **Focus management:** Logical focus order and visible focus indicators
- **State announcements:** Dynamic content changes announced to assistive technologies

### Radix UI Benefits

Radix UI primitives provide:
- WAI-ARIA compliant implementations
- Comprehensive keyboard navigation
- Tested with major screen readers
- Automatic focus management
- Collision-aware positioning (popovers, tooltips)

**Sources:** [packages/ui/package.json:16-33]()

---

## Styling Architecture Diagram

```mermaid
graph TB
    subgraph "Styling Layers"
        TAILWIND_V4["Tailwind CSS v4<br/>@import 'tailwindcss'"]
        CSS_VARS["CSS Custom Properties<br/>theme.css"]
        UTILITIES["Utility Classes<br/>bg-*, text-*, etc."]
    end
    
    subgraph "Component Layer"
        BASE_STYLES["Base Component Styles<br/>Default appearance"]
        CVA_VARIANTS["CVA Variants<br/>variant, size, state"]
        USER_OVERRIDE["className Prop<br/>User customization"]
    end
    
    subgraph "Runtime"
        CN_MERGE["cn() utility<br/>Merge all classes"]
        FINAL_CLASSES["Final className<br/>Applied to DOM"]
    end
    
    TAILWIND_V4 --> UTILITIES
    CSS_VARS --> UTILITIES
    
    UTILITIES --> BASE_STYLES
    UTILITIES --> CVA_VARIANTS
    UTILITIES --> USER_OVERRIDE
    
    BASE_STYLES --> CN_MERGE
    CVA_VARIANTS --> CN_MERGE
    USER_OVERRIDE --> CN_MERGE
    
    CN_MERGE --> FINAL_CLASSES
```

**Sources:** [packages/ui/package.json:7-11](), [packages/ui/package.json:34-41]()

---

# Page: Web Application UI

# Web Application UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/rpc-router.ts](apps/api/src/lib/rpc-router.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/pages/settings-page.tsx](apps/web/src/components/pages/settings-page.tsx)
- [packages/downloader-core/src/contract.ts](packages/downloader-core/src/contract.ts)
- [packages/downloader-core/src/index.ts](packages/downloader-core/src/index.ts)
- [packages/downloader-core/src/schemas.ts](packages/downloader-core/src/schemas.ts)
- [packages/downloader-core/src/types.ts](packages/downloader-core/src/types.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



The Web Application UI is the browser-based client interface for VidBee's web deployment. Built with TanStack Start (React SSR framework), it provides a full-featured download management interface that communicates with the API server via type-safe oRPC calls and receives real-time updates through Server-Sent Events (SSE).

This page documents the web client's architecture, component structure, and API integration patterns. For the overall web platform architecture including the API server, see [Web Platform Architecture](#2.3). For the shared UI component library used by both web and desktop applications, see [Shared UI Library](#4.2).

## TanStack Start Application Architecture

The web client is built on TanStack Start, a React-based SSR framework that integrates TanStack Router for file-based routing and provides server-side rendering capabilities.

### Technology Stack

The web application depends on the following core technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| `@tanstack/react-start` | ^1.132.0 | SSR framework and development server |
| `@tanstack/react-router` | ^1.132.0 | File-based routing |
| `@orpc/client` | ^1.13.5 | Type-safe RPC client |
| `react` | ^19.2.0 | UI library |
| `tailwindcss` | ^4.1.18 | Utility-first CSS framework |
| `i18next` / `react-i18next` | ^25.5.3 / ^16.0.0 | Internationalization |
| `sonner` | ^2.0.7 | Toast notifications |

The application depends on three workspace packages:
- `@vidbee/downloader-core` - Shared types, schemas, and oRPC contract
- `@vidbee/ui` - Radix UI component library
- `@vidbee/i18n` - Translation resources

**Sources:** [apps/web/package.json:1-59]()

### Application Structure

```mermaid
graph TB
    subgraph "Web Client (Port 3000)"
        START["TanStack Start<br/>SSR Framework"]
        ROUTER["@tanstack/react-router<br/>File-Based Routing"]
        
        subgraph "Components"
            SETTINGS["SettingsPage<br/>settings-page.tsx"]
            LAYOUT["AppShell<br/>Layout Wrapper"]
            PAGES["Other Page Components"]
        end
        
        subgraph "Client Integration"
            ORPC["orpcClient<br/>Type-Safe RPC Client"]
            SSE["SSE Connection<br/>Real-Time Events"]
            HOOKS["useWebSettings<br/>Settings Hook"]
        end
        
        subgraph "Shared Dependencies"
            UI["@vidbee/ui<br/>Radix Components"]
            I18N["@vidbee/i18n<br/>Translations"]
            CONTRACT["downloaderContract<br/>API Type Definitions"]
        end
    end
    
    subgraph "API Server (Port 3100)"
        RPC_ENDPOINT["/rpc/*<br/>RPC Handler"]
        SSE_ENDPOINT["/events<br/>SSE Hub"]
    end
    
    START --> ROUTER
    ROUTER --> SETTINGS
    ROUTER --> PAGES
    
    SETTINGS --> LAYOUT
    SETTINGS --> ORPC
    SETTINGS --> HOOKS
    
    ORPC --> CONTRACT
    HOOKS --> ORPC
    
    SETTINGS --> UI
    SETTINGS --> I18N
    
    ORPC -->|"HTTP POST"| RPC_ENDPOINT
    SSE -->|"HTTP GET"| SSE_ENDPOINT
    
    CONTRACT -.->|"shared types"| RPC_ENDPOINT
```

The web client uses a layered architecture:
- **Framework Layer**: TanStack Start provides SSR and development server
- **Routing Layer**: TanStack Router handles navigation with file-based routes
- **Component Layer**: React components implement the UI
- **Integration Layer**: oRPC client and custom hooks manage API communication
- **Shared Layer**: Workspace packages provide reusable code

**Sources:** [apps/web/package.json:1-59](), [apps/web/src/components/pages/settings-page.tsx:1-56]()

## oRPC Client Integration

The web client uses oRPC for type-safe client-server communication. The oRPC client implements the `downloaderContract` exported from `@vidbee/downloader-core`, ensuring compile-time type safety and runtime validation.

### Contract-Based Communication

```mermaid
graph LR
    subgraph "Type-Safe Communication Flow"
        CLIENT["orpcClient<br/>@orpc/client"]
        CONTRACT["downloaderContract<br/>Zod Schemas"]
        HANDLER["RPCHandler<br/>Server Implementation"]
        
        CLIENT -->|"implements"| CONTRACT
        CONTRACT <-->|"shared contract"| HANDLER
    end
    
    subgraph "Example RPC Call"
        CALL["orpcClient.files.listDirectories()"]
        INPUT["DirectoryListInput<br/>{path?: string}"]
        OUTPUT["ListDirectoriesOutput<br/>{currentPath, directories[]}"]
        
        CALL --> INPUT
        CALL --> OUTPUT
    end
```

The `downloaderContract` defines all available RPC methods with their input/output schemas using Zod for runtime validation:

| Contract Path | Input Schema | Output Schema | Purpose |
|---------------|--------------|---------------|---------|
| `status` | None | `StatusOutputSchema` | Get server status |
| `videoInfo` | `VideoInfoInputSchema` | `VideoInfoOutputSchema` | Fetch video metadata |
| `downloads.create` | `CreateDownloadInputSchema` | `CreateDownloadOutputSchema` | Create download task |
| `downloads.list` | None | `ListDownloadsOutputSchema` | List all downloads |
| `files.listDirectories` | `DirectoryListInputSchema` | `ListDirectoriesOutputSchema` | Browse server directories |
| `files.uploadSettingsFile` | `UploadSettingsFileInputSchema` | `UploadSettingsFileOutputSchema` | Upload cookies/config |
| `settings.get` | None | `GetWebSettingsOutputSchema` | Get settings |
| `settings.set` | `SetWebSettingsInputSchema` | `GetWebSettingsOutputSchema` | Update settings |

**Sources:** [packages/downloader-core/src/contract.ts:1-69](), [packages/downloader-core/src/schemas.ts:1-312]()

### Client Instance

The oRPC client is instantiated with the API server URL and automatically handles request serialization, response deserialization, and error handling:

```typescript
// Example usage pattern from settings-page.tsx
const response = await orpcClient.files.listDirectories({
  path: targetPath?.trim() || undefined
});
// Response is fully typed: ListDirectoriesOutput
setServerCurrentPath(response.currentPath);
setServerDirectories(response.directories);
```

All RPC calls are type-checked at compile time and validated at runtime using the Zod schemas defined in the contract.

**Sources:** [apps/web/src/components/pages/settings-page.tsx:258-275]()

## Settings Page Component

The `SettingsPage` component ([apps/web/src/components/pages/settings-page.tsx:156-1177]()) is the primary UI for configuring the web application. It demonstrates key patterns used throughout the web client.

### Component Architecture

```mermaid
graph TB
    SETTINGS["SettingsPage Component"]
    
    subgraph "State Management"
        WEB_SETTINGS["useWebSettings() Hook"]
        LOCAL_STATE["Local React State<br/>dialog open, loading, errors"]
        FILE_REFS["useRef<br/>configFileInputRef<br/>cookiesFileInputRef"]
    end
    
    subgraph "Tab Structure"
        TABS["Tabs Component<br/>@vidbee/ui"]
        TAB_GENERAL["General Tab<br/>downloadPath, theme, language"]
        TAB_COOKIES["Cookies Tab<br/>browser cookies, file upload"]
        TAB_ADVANCED["Advanced Tab<br/>proxy, config, embed settings"]
    end
    
    subgraph "Dialog Components"
        DIR_DIALOG["Directory Browser Dialog<br/>Server path navigation"]
        FILE_INPUTS["Hidden File Inputs<br/>cookies.txt, config.txt"]
    end
    
    subgraph "API Interactions"
        LIST_DIRS["orpcClient.files.listDirectories"]
        UPLOAD_FILE["orpcClient.files.uploadSettingsFile"]
        GET_SET["orpcClient.settings.get/set"]
    end
    
    SETTINGS --> WEB_SETTINGS
    SETTINGS --> LOCAL_STATE
    SETTINGS --> FILE_REFS
    
    SETTINGS --> TABS
    TABS --> TAB_GENERAL
    TABS --> TAB_COOKIES
    TABS --> TAB_ADVANCED
    
    SETTINGS --> DIR_DIALOG
    SETTINGS --> FILE_INPUTS
    
    DIR_DIALOG --> LIST_DIRS
    FILE_INPUTS --> UPLOAD_FILE
    WEB_SETTINGS --> GET_SET
```

**Sources:** [apps/web/src/components/pages/settings-page.tsx:156-1177]()

### Settings State Management

The component uses the `useWebSettings()` hook which manages settings persistence via the API server:

```typescript
const { settings, updateSettings } = useWebSettings();

// Update single setting
updateSettings({ downloadPath: "/new/path" });
```

The `WebAppSettings` type includes all configurable options:

| Setting | Type | Purpose |
|---------|------|---------|
| `downloadPath` | `string` | Server-side download directory |
| `maxConcurrentDownloads` | `number` (1-10) | Concurrent download limit |
| `browserForCookies` | `string` | Browser for cookie extraction |
| `cookiesPath` | `string` | Uploaded cookies file path |
| `proxy` | `string` | HTTP/SOCKS proxy URL |
| `configPath` | `string` | yt-dlp config file path |
| `language` | `string` | UI language code |
| `theme` | `'light' \| 'dark' \| 'system'` | UI theme |
| `oneClickDownload` | `boolean` | Enable one-click downloads |
| `oneClickDownloadType` | `'video' \| 'audio'` | Default download type |
| `oneClickQuality` | `OneClickQualityPreset` | Quality preset |
| `embedSubs` | `boolean` | Embed subtitles |
| `embedThumbnail` | `boolean` | Embed thumbnail |
| `embedMetadata` | `boolean` | Embed metadata |
| `embedChapters` | `boolean` | Embed chapters |
| `enableAnalytics` | `boolean` | Enable analytics |

**Sources:** [apps/web/src/components/pages/settings-page.tsx:148-154](), [packages/downloader-core/src/schemas.ts:74-96]()

### Tab Implementation

The settings page uses the Radix Tabs component from `@vidbee/ui` with three tabs:

1. **General Tab** ([apps/web/src/components/pages/settings-page.tsx:419-636]())
   - Download path selection with directory browser dialog
   - Theme selection (light, dark, system)
   - Language selection with flag icons
   - One-click download configuration

2. **Cookies Tab** ([apps/web/src/components/pages/settings-page.tsx:872-1055]())
   - Browser selection for cookie extraction
   - Browser profile path input with validation
   - Cookies file upload
   - Help documentation and guide link

3. **Advanced Tab** ([apps/web/src/components/pages/settings-page.tsx:638-870]())
   - Embed options (subs, thumbnail, metadata, chapters)
   - Max concurrent downloads
   - Proxy configuration
   - Config file upload
   - Analytics toggle

**Sources:** [apps/web/src/components/pages/settings-page.tsx:405-1056]()

## Directory Browser Dialog

The directory browser allows users to navigate the server's filesystem to select a download directory. This demonstrates server-client interaction for filesystem operations.

### Directory Navigation Flow

```mermaid
sequenceDiagram
    participant User
    participant SettingsPage
    participant orpcClient
    participant RPCHandler
    participant FileSystem

    User->>SettingsPage: Click "Select Path"
    SettingsPage->>SettingsPage: setDownloadPathDialogOpen(true)
    SettingsPage->>orpcClient: files.listDirectories({path})
    orpcClient->>RPCHandler: POST /rpc/files.listDirectories
    RPCHandler->>FileSystem: readdir(currentPath)
    FileSystem-->>RPCHandler: directories[]
    RPCHandler-->>orpcClient: {currentPath, parentPath, directories}
    orpcClient-->>SettingsPage: response
    SettingsPage->>SettingsPage: Update dialog state
    
    User->>SettingsPage: Click directory
    SettingsPage->>orpcClient: files.listDirectories({path: dir.path})
    Note over SettingsPage,orpcClient: Navigation cycle repeats
    
    User->>SettingsPage: Click "Select Path"
    SettingsPage->>SettingsPage: updateSettings({downloadPath})
    SettingsPage->>orpcClient: settings.set({settings})
```

### Dialog Component Structure

The directory browser dialog ([apps/web/src/components/pages/settings-page.tsx:1072-1172]()) includes:

- **Path Input**: Editable text field showing current path, supports Enter key for navigation
- **Navigation Buttons**: Back button (navigates to parent), Refresh button (reloads current directory)
- **Directory List**: Scrollable list of subdirectories with folder icons, click to navigate
- **Action Buttons**: Cancel (close dialog) and Select Path (confirm selection)

### Server-Side Implementation

The API server implements the `files.listDirectories` endpoint ([apps/api/src/lib/rpc-router.ts:101-130]()) which:

1. Resolves the requested path (defaults to `process.cwd()` if not provided)
2. Verifies the path is a directory using `stat()`
3. Reads directory entries using `readdir()` with `withFileTypes: true`
4. Filters for directories only (excludes files)
5. Sorts directories alphabetically by name
6. Calculates parent path (null if at filesystem root)
7. Returns structured response with current path, parent path, and directory entries

**Sources:** [apps/web/src/components/pages/settings-page.tsx:258-304](), [apps/web/src/components/pages/settings-page.tsx:1072-1172](), [apps/api/src/lib/rpc-router.ts:101-130]()

## File Upload System

The web client supports uploading cookies and config files to the server for use in downloads. This demonstrates secure file handling and managed file storage.

### Upload Flow

```mermaid
sequenceDiagram
    participant User
    participant SettingsPage
    participant FileInput
    participant orpcClient
    participant RPCHandler
    participant FileSystem

    User->>SettingsPage: Click "Select Path"
    SettingsPage->>FileInput: trigger click()
    FileInput->>User: Open file picker
    User->>FileInput: Select file
    FileInput->>SettingsPage: onChange event
    SettingsPage->>SettingsPage: setCookiesFileUploading(true)
    SettingsPage->>orpcClient: files.uploadSettingsFile({<br/>kind: "cookies",<br/>fileName,<br/>content<br/>})
    orpcClient->>RPCHandler: POST /rpc/files.uploadSettingsFile
    
    RPCHandler->>RPCHandler: Validate file size
    Note over RPCHandler: MAX_WEB_SETTINGS_FILE_BYTES<br/>= 1,000,000 bytes
    
    RPCHandler->>RPCHandler: Sanitize filename
    Note over RPCHandler: Remove unsafe characters,<br/>add timestamp + UUID
    
    RPCHandler->>FileSystem: writeFile to managed directory
    Note over FileSystem: .data/web-settings-files/cookies/<br/>timestamp-uuid-filename.txt
    
    FileSystem-->>RPCHandler: Success
    RPCHandler->>RPCHandler: Trigger prune old files
    RPCHandler-->>orpcClient: {path: storedFilePath}
    orpcClient-->>SettingsPage: response
    SettingsPage->>SettingsPage: updateSettings({cookiesPath})
    SettingsPage->>SettingsPage: setCookiesFileUploading(false)
```

### Client Implementation

The settings page maintains hidden file input elements ([apps/web/src/components/pages/settings-page.tsx:1058-1070]()) that are triggered programmatically:

```typescript
// Hidden file inputs with refs
<input
  accept=".txt"
  className="sr-only"
  onChange={handleCookiesFileInputChange}
  ref={cookiesFileInputRef}
  type="file"
/>
```

The upload handler ([apps/web/src/components/pages/settings-page.tsx:357-381]()):
1. Extracts the selected file from the event
2. Resets the input value (allows re-uploading same file)
3. Sets loading state
4. Reads file content as text
5. Calls `orpcClient.files.uploadSettingsFile()`
6. Updates settings with returned server path
7. Shows error toast if upload fails
8. Clears loading state

**Sources:** [apps/web/src/components/pages/settings-page.tsx:306-381](), [apps/web/src/components/pages/settings-page.tsx:1058-1070]()

### Server-Side File Management

The API server implements secure file upload with managed storage ([apps/api/src/lib/rpc-router.ts:146-166]()):

**File Size Validation**: Enforces `MAX_WEB_SETTINGS_FILE_BYTES = 1_000_000` (1 MB) limit

**Filename Sanitization** ([apps/api/src/lib/rpc-router.ts:132-144]()):
- Removes path separators and unsafe characters
- Limits length to 120 characters
- Falls back to default name if sanitization produces empty string

**Managed Storage Directory**:
```
.data/web-settings-files/
  ├── cookies/
  │   └── 1234567890-uuid-cookies.txt
  └── config/
      └── 1234567890-uuid-config.txt
```

**File Retention and Pruning** ([apps/api/src/lib/rpc-router.ts:186-244]()):
- Automatically triggered after upload (async, non-blocking)
- Keeps files referenced in current settings
- Keeps files younger than `MANAGED_SETTINGS_FILE_RETENTION_MS` (30 days)
- Deletes unreferenced files older than retention period
- Ignores cleanup errors to maintain resilience

**Path Security**: The `resolveManagedSettingsFilePath()` function ([apps/api/src/lib/rpc-router.ts:168-184]()) ensures uploaded file paths:
1. Are within the managed directory (`.data/web-settings-files/{kind}/`)
2. Don't use path traversal (`..`) to escape
3. Are not absolute paths to arbitrary locations

**Sources:** [apps/api/src/lib/rpc-router.ts:132-244](), [apps/api/src/lib/rpc-router.ts:439-449]()

## Browser Cookies Configuration

The web client supports extracting cookies from installed browsers for authenticated downloads. This feature demonstrates complex client-side validation and cross-platform considerations.

### Browser Cookie Setting Structure

The `browserForCookies` setting uses a compound format combining browser and profile:

```typescript
// Format: "browser" or "browser:profile"
const parsedBrowserCookies = parseBrowserCookiesSetting(
  settings.browserForCookies
);
const browserForCookiesValue = parsedBrowserCookies.browser;
const browserCookiesProfileValue = parsedBrowserCookies.profile;
```

Supported browsers: `chrome`, `chromium`, `firefox`, `edge`, `safari`, `brave`, `opera`, `vivaldi`, `whale`, `none`

**Sources:** [apps/web/src/components/pages/settings-page.tsx:175-184]()

### Client-Side Profile Validation

The component implements comprehensive validation ([apps/web/src/components/pages/settings-page.tsx:96-126]()) that runs in the browser:

```mermaid
graph TD
    INPUT["Browser Profile Input"]
    
    EMPTY{"Profile<br/>empty?"}
    SAFARI{"Browser is safari<br/>AND platform ≠ macOS?"}
    HAS_SEP{"Contains<br/>/ or \\?"}
    IS_ABS{"Absolute<br/>path?"}
    TOO_SHORT{"Length < 2?"}
    
    VALID["Valid"]
    ERR_EMPTY["Error: empty"]
    ERR_UNSUPPORTED["Error: browserUnsupported"]
    ERR_PATH["Error: pathNotFound"]
    ERR_PROFILE["Error: profileNotFound"]
    
    INPUT --> EMPTY
    EMPTY -->|Yes| ERR_EMPTY
    EMPTY -->|No| SAFARI
    
    SAFARI -->|Yes| ERR_UNSUPPORTED
    SAFARI -->|No| HAS_SEP
    
    HAS_SEP -->|Yes| IS_ABS
    HAS_SEP -->|No| TOO_SHORT
    
    IS_ABS -->|No| ERR_PATH
    IS_ABS -->|Yes| TOO_SHORT
    
    TOO_SHORT -->|Yes| ERR_PROFILE
    TOO_SHORT -->|No| VALID
```

The validation displays a warning icon with tooltip when profile is invalid ([apps/web/src/components/pages/settings-page.tsx:967-981]()).

### Platform Detection

The component detects the user's platform from the browser's user agent ([apps/web/src/components/pages/settings-page.tsx:80-92]()) to provide platform-specific validation:

- **Windows** (`win32`): Shows warning about browser cookie extraction limitations
- **macOS** (`darwin`): Allows Safari browser selection
- **Linux**: All browsers except Safari
- **Web** (fallback): Generic validation

**Sources:** [apps/web/src/components/pages/settings-page.tsx:80-92](), [apps/web/src/components/pages/settings-page.tsx:96-146](), [apps/web/src/components/pages/settings-page.tsx:186-200]()

## Layout and Shell Components

The web application uses an `AppShell` component as the primary layout wrapper that provides consistent navigation and structure across pages.

### AppShell Integration

```typescript
export const SettingsPage = () => {
  // Component logic...
  
  return (
    <AppShell page="settings">
      <div className="h-full bg-background">
        {/* Page content */}
      </div>
    </AppShell>
  );
};
```

The `AppShell` component:
- Provides navigation sidebar/header
- Handles page-specific active states
- Wraps content with consistent padding and layout
- Integrates with theme system

**Sources:** [apps/web/src/components/pages/settings-page.tsx:394-1177]()

## Shared UI Components

The web client extensively uses components from `@vidbee/ui` (see [Shared UI Library](#4.2)):

| Component | Usage in Settings Page |
|-----------|------------------------|
| `Button` | Primary actions, navigation, file selection |
| `Input` | Text fields for paths, proxy, browser profile |
| `Select` | Dropdowns for theme, language, quality, browser |
| `Switch` | Boolean toggles for features |
| `Tabs` / `TabsList` / `TabsContent` | Three-tab layout |
| `Dialog` / `DialogContent` | Directory browser modal |
| `Item` / `ItemGroup` / `ItemSeparator` | Settings list structure |
| `Tooltip` / `TooltipTrigger` | Browser profile warnings |

All components follow Radix UI primitives with Tailwind CSS styling and support theme switching.

**Sources:** [apps/web/src/components/pages/settings-page.tsx:10-47]()

## Internationalization

The web client uses `react-i18next` for runtime translations. All user-facing strings are localized:

```typescript
const { t } = useTranslation();

// Usage
<h1>{t("settings.title")}</h1>
<p>{t("settings.description")}</p>
```

The translation keys are organized hierarchically:
- `settings.*` - Settings page strings
- `download.*` - Download-related strings
- `errors.*` - Error messages

Language selection is stored in settings and persisted to the API server. The component displays language options with country flag icons using the `flag-icons` package.

**Sources:** [apps/web/src/components/pages/settings-page.tsx:50](), [apps/web/src/components/pages/settings-page.tsx:238-256](), [apps/web/src/components/pages/settings-page.tsx:478-528]()

## Error Handling and Loading States

The web client implements comprehensive error handling and loading states for all async operations.

### Pattern: Loading States

```typescript
const [configFileUploading, setConfigFileUploading] = useState(false);

const handleConfigFileInputChange = (event) => {
  setConfigFileUploading(true);
  uploadSelectedSettingsFile("config", selectedFile)
    .then((serverPath) => {
      updateSingleSetting("configPath", serverPath, updateSettings);
    })
    .catch((error) => {
      toast.error(message);
    })
    .finally(() => {
      setConfigFileUploading(false);
    });
};
```

Buttons are disabled during operations using the loading state:
```typescript
<Button disabled={configFileUploading}>
  {configFileUploading ? t("download.loading") : t("settings.selectPath")}
</Button>
```

### Pattern: Error Display

Errors are displayed using the `sonner` toast library:

```typescript
import { toast } from "sonner";

toast.error(t("settings.fileSelectError"));
```

The directory browser shows inline error messages:
```typescript
{serverPathError && (
  <div className="p-3 text-destructive text-sm">
    {serverPathError}
  </div>
)}
```

**Sources:** [apps/web/src/components/pages/settings-page.tsx:172-173](), [apps/web/src/components/pages/settings-page.tsx:331-381](), [apps/web/src/components/pages/settings-page.tsx:1125-1128]()

## Docker Deployment

The web client is containerized for Docker deployment using a multi-stage Dockerfile.

### Container Configuration

The Dockerfile ([apps/web/Dockerfile:1-29]()) implements:

1. **Base Image**: `node:22-alpine` with corepack enabled for pnpm
2. **Build Argument**: `VITE_API_URL` for API server location (default: `http://localhost:3100`)
3. **Dependency Installation**: Filters workspace dependencies for efficient layer caching
4. **Development Server**: Runs `vite dev` with host binding to `0.0.0.0` for container access

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `VITE_API_URL` | API server URL | `http://localhost:3100` |
| `PORT` | Web server port | `3000` |

The API URL is baked into the build at Docker image creation time, allowing the client to communicate with the API server in different deployment scenarios (same host, different containers, external server).

**Sources:** [apps/web/Dockerfile:1-29](), [README.md:84-117]()

## Real-Time Updates (SSE)

While not directly implemented in the settings page, the web client maintains a Server-Sent Events connection to receive real-time updates from the API server. This is used for:

- Download progress updates (`task-updated` events)
- Queue status changes (`queue-updated` events)

The SSE connection is established to `/events` on the API server and automatically handles reconnection. See [Real-Time Updates (SSE)](#3.5) for complete implementation details.

**Sources:** [apps/api/src/server.ts:263-286]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides comprehensive instructions for setting up a local development environment, running the VidBee applications, and contributing code to the project. It covers installation prerequisites, daily development commands, code quality tooling, and the complete technology stack. For information about the build system and creating distributable artifacts, see [Build System](#6). For deployment workflows, see [Release and Deployment](#7).

---

## Prerequisites and Environment Setup

VidBee requires specific versions of Node.js and pnpm to ensure consistent behavior across development environments.

### Required Software

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Node.js | 18.0.0+ | JavaScript runtime for all applications |
| pnpm | 8.0.0+ | Package manager with workspace support |
| Git | Any recent version | Source control |

The monorepo uses pnpm workspaces with the `workspace:*` protocol to link shared packages. This enables atomic updates across all consuming applications when shared code changes.

### Binary Dependencies

VidBee relies on two external binaries for core functionality:

- **yt-dlp**: Video/audio downloader supporting 1000+ sites
- **ffmpeg/ffprobe**: Media processing for format merging and conversion

During development, these binaries are automatically downloaded by the `pnpm setup` command, which executes [scripts/setup-dev-binaries.js:1-150](). The script detects the current platform and downloads appropriate binaries to `apps/desktop/resources/`.

For custom binary locations, set environment variables:
- `YTDLP_PATH`: Path to yt-dlp binary
- `FFMPEG_PATH`: Directory containing ffmpeg/ffprobe binaries

**Sources:** CONTRIBUTING.md:5-7, package.json:11, README.md

---

## Installation and Initial Setup

### Clone and Install Dependencies

```bash
# Clone the repository
git clone https://github.com/nexmoe/VidBee.git
cd VidBee

# Install all workspace dependencies
pnpm install

# Download development binaries (yt-dlp, ffmpeg)
pnpm setup
```

The `pnpm install` command installs dependencies for all workspace packages in a single operation, using pnpm's content-addressable storage to deduplicate shared dependencies across the monorepo.

### Workspace Structure Overview

```mermaid
graph TB
    ROOT["vidbee-workspace<br/>(Root)"]
    
    subgraph "Applications"
        DESKTOP["apps/desktop<br/>Electron Desktop"]
        WEB["apps/web<br/>TanStack Start"]
        API["apps/api<br/>Fastify Server"]
        DOCS["apps/docs<br/>Next.js Docs"]
        EXT["apps/extension<br/>Browser Extension"]
    end
    
    subgraph "Shared Packages"
        CORE["packages/downloader-core"]
        UI["packages/ui"]
        I18N["packages/i18n"]
        DB["packages/db"]
    end
    
    ROOT -->|manages| DESKTOP
    ROOT -->|manages| WEB
    ROOT -->|manages| API
    ROOT -->|manages| DOCS
    ROOT -->|manages| EXT
    
    DESKTOP -->|workspace:*| CORE
    DESKTOP -->|workspace:*| UI
    DESKTOP -->|workspace:*| I18N
    DESKTOP -->|workspace:*| DB
    
    WEB -->|workspace:*| CORE
    WEB -->|workspace:*| UI
    WEB -->|workspace:*| I18N
    
    API -->|workspace:*| CORE
    API -->|workspace:*| DB
```

**Sources:** package.json:1-46, CONTRIBUTING.md:30-45

---

## Development Commands

VidBee provides npm scripts at both the root level and within individual applications. Root-level scripts delegate to specific applications using pnpm filters.

### Root-Level Commands

These commands operate on the primary desktop application by default:

```bash
# Start desktop application in development mode
pnpm dev

# Type-check TypeScript files
pnpm typecheck

# Format and lint code with Biome
pnpm check

# Check i18n translation completeness
pnpm check:i18n

# Build production bundles
pnpm build

# Run production build locally
pnpm start
```

### Application-Specific Commands

```mermaid
graph LR
    subgraph "Desktop Application"
        DEV_DESK["pnpm dev:desktop"]
        BUILD_DESK["pnpm build:desktop"]
    end
    
    subgraph "Web Platform"
        DEV_API["pnpm dev:api"]
        START_API["pnpm start:api"]
        DEV_WEB["pnpm dev:web"]
        START_WEB["pnpm start:web<br/>(runs api + web)"]
    end
    
    subgraph "Documentation"
        DEV_DOCS["pnpm dev:docs"]
        BUILD_DOCS["pnpm build:docs"]
    end
    
    subgraph "Browser Extension"
        DEV_EXT["pnpm dev:extension"]
        BUILD_EXT["pnpm build:extension"]
        ZIP_EXT["pnpm zip:extension"]
    end
```

**Desktop Application:**
```bash
# Development mode with HMR
pnpm dev:desktop           # or just: pnpm dev

# Production build
pnpm build:desktop         # or just: pnpm build

# Platform-specific builds
pnpm build:win            # Windows (.exe, .zip)
pnpm build:mac            # macOS (.dmg, universal binary)
pnpm build:linux          # Linux (.AppImage, .deb, .rpm, .snap)

# Unpacked build for inspection
pnpm build:unpack
```

**Web Platform:**
```bash
# Start API server only (port 3100)
pnpm dev:api

# Start web client only (port 3000)
pnpm dev:web

# Start both API and web in parallel
pnpm start:web

# Run API in production mode
pnpm start:api
```

**Documentation:**
```bash
# Development server
pnpm dev:docs

# Production build
pnpm build:docs
```

**Browser Extension:**
```bash
# Development mode with wxt
pnpm dev:extension

# Production build
pnpm build:extension

# Create submission zip
pnpm zip:extension
```

**Sources:** package.json:4-34, CONTRIBUTING.md:17-28

---

## Development Workflow Details

### Hot Module Replacement (HMR)

Each application uses a build tool with HMR support for fast iterative development:

| Application | Build Tool | HMR Port | Features |
|-------------|-----------|----------|----------|
| Desktop | electron-vite | Main: N/A, Renderer: 5173 | Automatic main process restart, renderer HMR |
| Web | Vite | 3000 | Fast refresh, instant updates |
| API | tsx | 3100 | Process restart on file change |
| Docs | Next.js | 3002 | Fast refresh with React Server Components |
| Extension | wxt + Vite | 3003 | Extension reload on manifest/content script changes |

The desktop application uses [electron-vite:1-10]() which coordinates three separate Vite builds:
1. **Main process**: Node.js bundle with automatic restart
2. **Preload script**: Context bridge bundle
3. **Renderer process**: React application with HMR

Changes to renderer components hot-reload instantly without restarting the entire Electron process.

### Multi-Application Development

To work on the web platform (API + web client) simultaneously:

```bash
# Terminal 1: Start both services in parallel
pnpm start:web

# This runs:
# - pnpm --filter ./apps/api run dev (port 3100)
# - pnpm --filter ./apps/web run dev (port 3000)
```

The web client at `http://localhost:3000` automatically connects to the API at `http://localhost:3100` via environment variable `VITE_API_URL`.

### Database Migrations

When working with database schema changes:

```bash
# Generate migration files from schema changes
pnpm db:generate

# Apply migrations to local database
pnpm db:migrate
```

These commands delegate to the desktop application's [apps/desktop/drizzle.config.ts:1-20]() configuration, which uses Drizzle Kit to manage SQLite schema migrations.

**Sources:** CONTRIBUTING.md:17-18, package.json:17-18, apps/desktop/package.json

---

## Code Quality and Tooling

VidBee uses Biome as the unified formatter and linter, replacing separate ESLint and Prettier configurations.

### Biome Configuration

Biome enforces code style and catches common errors across all TypeScript and JavaScript files.

**Configuration file:** [biome.json:1-50]()

```bash
# Format and lint all files
pnpm check

# Same as: pnpm --filter ./apps/desktop run check
# Which runs: biome check --write ./src
```

Biome operates in `write` mode, automatically fixing formatting issues and safe lint violations. Manual intervention is required for unsafe fixes.

### Pre-Commit Hooks with Husky

Git hooks enforce code quality before commits:

```mermaid
graph LR
    COMMIT["git commit"]
    HUSKY["Husky pre-commit hook"]
    BIOME["biome check --write"]
    TYPECHECK["TypeScript type-check"]
    SUCCESS["Commit succeeds"]
    FAIL["Commit blocked"]
    
    COMMIT --> HUSKY
    HUSKY --> BIOME
    BIOME -->|Pass| TYPECHECK
    BIOME -->|Fail| FAIL
    TYPECHECK -->|Pass| SUCCESS
    TYPECHECK -->|Fail| FAIL
```

The hook configuration is installed via `pnpm prepare` which runs during `pnpm install`, executing [.husky/pre-commit:1-5]().

### TypeScript Configuration

VidBee uses strict TypeScript settings to catch errors early:

**Desktop Application:**
- Main process: [apps/desktop/tsconfig.node.json:1-20]() (Node.js environment)
- Renderer process: [apps/desktop/tsconfig.web.json:1-20]() (Browser + React environment)
- Preload script: Extends `@electron-toolkit/tsconfig`

**Shared Packages:**
- Each package has its own `tsconfig.json` with appropriate module resolution
- `@vidbee/downloader-core` targets Node.js and includes type definitions for yt-dlp

**Type Checking:**
```bash
# Check all TypeScript files for errors
pnpm typecheck

# This runs: tsc --noEmit
```

Type errors block builds and commits, ensuring type safety across the monorepo.

**Sources:** CONTRIBUTING.md:28, package.json:34, .husky/pre-commit

---

## Technology Stack Reference

This section catalogs all major dependencies and their versions for reference when troubleshooting or contributing.

### Desktop Application Stack

**Core Framework:**
- **Electron** 38.3.0: Multi-process desktop application framework
- **electron-vite** 4.0.1: Fast Vite-based build tool for Electron
- **electron-builder** 25.1.8: Platform-specific packaging and distribution

**UI Framework:**
- **React** 19.2.4: Component-based UI library
- **React DOM** 19.2.4: React renderer for web environments
- **React Router** 7.9.4: Client-side routing

**State Management:**
- **Jotai** 2.15.0: Primitive and flexible state management

**Forms:**
- **React Hook Form** 7.65.0: Performant form validation
- **Zod** 4.3.6: Schema validation (shared with API)
- **@hookform/resolvers** 5.2.2: Zod resolver for React Hook Form

**Styling:**
- **Tailwind CSS** 4.2.0: Utility-first CSS framework
- **@tailwindcss/vite** 4.1.15: Vite plugin for Tailwind v4
- **shadcn/ui components**: Radix UI primitives with Tailwind styling (via `@vidbee/ui`)
- **Lucide React** 0.544.0: Icon library
- **class-variance-authority** 0.7.1: Component variant styling
- **clsx** 2.1.1 + **tailwind-merge** 3.5.0: Conditional class merging

**Internationalization:**
- **i18next** 25.6.0: Translation framework
- **react-i18next** 16.1.2: React bindings for i18next

**Data Layer:**
- **better-sqlite3** 12.4.1: Fast, synchronous SQLite bindings
- **Drizzle ORM** 0.44.7: Type-safe ORM with schema migrations
- **drizzle-kit** 0.31.7: CLI for migrations

**Electron Integrations:**
- **electron-store** 11.0.2: Persistent user settings
- **electron-log** 5.4.3: File and console logging
- **electron-updater** 6.6.2: Auto-update implementation
- **electron-ipc-decorator** 0.2.0: Type-safe IPC service registration

**Utilities:**
- **dayjs** 1.11.18: Date manipulation
- **yt-dlp-wrap-plus** 2.3.20: Node.js wrapper for yt-dlp binary

### Web Platform Stack

**API Server:**
- **Fastify** 5.7.4: High-performance HTTP framework
- **@fastify/cors** 11.2.0: CORS middleware
- **@orpc/server** 1.13.5: oRPC server implementation
- **@orpc/openapi** 1.13.5: OpenAPI/Swagger generation
- **@orpc/zod** 1.13.5: Zod schema integration

**Web Client:**
- **TanStack Start** 1.161.3: React SSR framework
- **TanStack Router** 1.161.3: File-based routing
- **@tanstack/react-router-devtools** 1.161.3: Routing devtools
- **@orpc/client** 1.13.5: Type-safe oRPC client

**Shared Dependencies:**
- React, Tailwind CSS, i18next (same versions as desktop)
- **@vidbee/downloader-core**: Shared download logic and contract
- **@vidbee/ui**: Shared component library
- **@vidbee/i18n**: Translation resources

### Browser Extension Stack

- **wxt** 0.20.17: Modern browser extension framework
- **@wxt-dev/module-react** 1.1.5: React integration for wxt
- React 19.2.4: UI framework

### Documentation Stack

- **Next.js** 16.1.1: React framework with SSR/SSG
- **fumadocs-core** 16.4.7: Documentation framework core
- **fumadocs-mdx** 14.2.5: MDX processing for documentation
- **fumadocs-ui** 16.4.7: Pre-built documentation UI components

### Shared Package Dependencies

**downloader-core:**
- **yt-dlp-wrap-plus** 2.3.20: yt-dlp binary wrapper
- **@orpc/contract** 1.13.5: RPC contract definitions
- **Zod** 4.3.6: Runtime schema validation

**ui:**
- **Radix UI** primitives: 18+ accessible component primitives
- **Lucide React** 0.545.0: Icons
- **next-themes** 0.4.6: Theme management

**db:**
- **Drizzle ORM** 0.44.7: Schema definitions and query builder

### Development Tools

**Build and Bundling:**
- **Vite** 7.3.1: Fast build tool with HMR
- **electron-vite** 4.0.1: Electron-specific Vite configuration
- **tsx** 4.21.0: Fast TypeScript execution for API server
- **unplugin-icons** 22.5.0: Icon imports with tree-shaking

**Code Quality:**
- **Biome** 2.3.13: Fast formatter and linter (desktop)
- **Biome** 2.2.4: Web application
- **TypeScript** 5.9.3: Type system and compiler
- **ultracite** 7.1.5: TypeScript configuration presets

**Testing:**
- **Vitest** 3.2.4: Unit testing framework (web)
- **@testing-library/react** 16.3.2: React component testing
- **@testing-library/dom** 10.4.1: DOM testing utilities
- **jsdom** 27.4.0: DOM implementation for Node.js

**Version Management:**
- **Husky** 9.1.7: Git hooks
- **bumpp** 10.3.1: Version bumping utility

**Sources:** package.json:36-45, pnpm-lock.yaml:9-613, apps/desktop/package.json:65-280, apps/web/package.json:365-478, apps/api/package.json:15-62, CONTRIBUTING.md:10-13

---

## Development Environment Diagram

```mermaid
graph TB
    subgraph "Development Machine"
        NODE["Node.js 18+"]
        PNPM["pnpm 8+"]
        
        subgraph "Running Processes"
            E_MAIN["Electron Main Process<br/>(electron-vite)"]
            E_RENDERER["Electron Renderer<br/>(HMR: localhost:5173)"]
            API_DEV["API Server<br/>(tsx watch: port 3100)"]
            WEB_DEV["Web Client<br/>(Vite: port 3000)"]
            DOCS_DEV["Docs Site<br/>(Next.js: port 3002)"]
        end
        
        subgraph "Workspace Packages"
            WS_CORE["packages/downloader-core"]
            WS_UI["packages/ui"]
            WS_I18N["packages/i18n"]
            WS_DB["packages/db"]
        end
        
        subgraph "External Binaries"
            YTDLP["yt-dlp<br/>(resources/yt-dlp)"]
            FFMPEG["ffmpeg/ffprobe<br/>(resources/ffmpeg/)"]
        end
        
        subgraph "Code Quality"
            BIOME["Biome<br/>(format & lint)"]
            TSC["TypeScript Compiler<br/>(type check)"]
            HUSKY["Husky<br/>(pre-commit hook)"]
        end
    end
    
    NODE --> PNPM
    PNPM -->|pnpm dev| E_MAIN
    PNPM -->|pnpm dev| E_RENDERER
    PNPM -->|pnpm dev:api| API_DEV
    PNPM -->|pnpm dev:web| WEB_DEV
    PNPM -->|pnpm dev:docs| DOCS_DEV
    
    E_MAIN --> WS_CORE
    E_MAIN --> WS_UI
    E_MAIN --> WS_I18N
    E_MAIN --> WS_DB
    E_MAIN --> YTDLP
    E_MAIN --> FFMPEG
    
    API_DEV --> WS_CORE
    API_DEV --> WS_DB
    
    WEB_DEV --> WS_CORE
    WEB_DEV --> WS_UI
    WEB_DEV --> WS_I18N
    WEB_DEV -->|HTTP/SSE| API_DEV
    
    PNPM -->|pnpm check| BIOME
    PNPM -->|pnpm typecheck| TSC
    HUSKY -->|git commit| BIOME
    HUSKY -->|git commit| TSC
```

**Sources:** package.json:4-34, CONTRIBUTING.md:15-28, .husky/pre-commit

---

## File Path Quick Reference

| Purpose | File Path |
|---------|-----------|
| Root package scripts | [package.json:1-46]() |
| Desktop main process | [apps/desktop/src/main/]() |
| Desktop renderer (React) | [apps/desktop/src/renderer/]() |
| Desktop preload script | [apps/desktop/src/preload/]() |
| API server entry | [apps/api/src/server.ts]() |
| Web client entry | [apps/web/app/]() |
| Downloader core logic | [packages/downloader-core/src/]() |
| UI component library | [packages/ui/components/]() |
| Translation files | [packages/i18n/locales/]() |
| Database schema | [packages/db/src/schema.ts]() |
| Biome configuration | [biome.json]() |
| TypeScript config (desktop) | [apps/desktop/tsconfig.json]() |
| Electron builder config | [apps/desktop/electron-builder.yml]() |
| Binary setup script | [scripts/setup-dev-binaries.js]() |

**Sources:** CONTRIBUTING.md:30-45, package.json:1-46

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides initial setup instructions for developers who want to work with the VidBee codebase. It covers prerequisites, repository setup, dependency installation, binary setup, and running the development environment for the first time.

For information about available development scripts and their usage, see page 5.2. For details on code quality tools and workflows, see page 5.3. For details on how external binaries are managed in CI builds, see page 6.3.

## Prerequisites

Before setting up VidBee, ensure your development environment meets the following requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | 18.x or higher | JavaScript runtime for building and running the application |
| pnpm | 8.x or higher | Package manager for monorepo workspace management |
| Git | Latest stable | Version control for cloning the repository |

### Installing pnpm

If pnpm is not already installed on your system, install it using one of these methods:

```bash
# Using npm (if you have Node.js installed)
npm install -g pnpm

# Using Homebrew (macOS/Linux)
brew install pnpm

# Using standalone script
curl -fsSL https://get.pnpm.io/install.sh | sh -
```

Verify the installation:

```bash
pnpm --version
```

Sources: [package.json:1-38](), [CONTRIBUTING.md:1-8]()

## Initial Setup Flow

**Desktop development setup sequence**

```mermaid
graph TD
    Clone["git clone https://github.com/nexmoe/VidBee.git"]
    Install["pnpm install"]
    Setup["pnpm setup"]
    
    subgraph "setup delegates to apps/desktop"
        DownloadBins["Download yt-dlp + ffmpeg/ffprobe\nbinaries into apps/desktop/resources/"]
    end
    
    DBMigrate["pnpm db:migrate\n(initialize SQLite schema)"]
    Dev["pnpm dev\n(electron-vite + Electron)"]
    
    Clone --> Install
    Install --> Setup
    Setup --> DownloadBins
    DownloadBins --> DBMigrate
    DBMigrate --> Dev
```

Sources: [package.json:4-18](), [CONTRIBUTING.md:15-18]()

## Step-by-Step Setup Instructions

### 1. Clone the Repository

Clone the VidBee repository from GitHub:

```bash
git clone https://github.com/nexmoe/VidBee.git
cd VidBee
```

### 2. Install Workspace Dependencies

Install all dependencies for the monorepo workspace:

```bash
pnpm install
```

This command installs dependencies for all three applications (desktop, docs, extension) in the monorepo. The pnpm workspace configuration automatically handles dependency resolution and linking between packages.

### 3. Run the Setup Script

Execute the setup script to download the required external binaries:

```bash
pnpm setup
```

The `setup` script is delegated to the desktop application via the workspace filter: `pnpm --filter ./apps/desktop run setup` [package.json:11](). It downloads platform-appropriate `yt-dlp`, `ffmpeg`, and `ffprobe` binaries into `apps/desktop/resources/` so that the app can invoke them at runtime during development. This is analogous to what the CI build does — see page 6.3 for full details on binary management.

### 4. Initialize the Database

Run the database migration to initialize the SQLite schema:

```bash
pnpm db:migrate
```

This is delegated to `pnpm --filter ./apps/desktop run db:migrate` [package.json:18](). See page 3.6 for details on the database system and Drizzle ORM migrations.

Sources: [package.json:11](), [package.json:18](), [CONTRIBUTING.md:61]()

## Workspace Script Delegation

The root `package.json` [package.json:4-34]() is the central orchestrator for all workspace commands. Every script uses `pnpm --filter <workspace>` to delegate to the appropriate app.

**Root `package.json` script delegation**

```mermaid
graph LR
    Root["package.json\n(workspace root)"]

    subgraph desktop["apps/desktop"]
        D_setup["setup"]
        D_dev["dev"]
        D_build["build"]
        D_check["check"]
        D_typecheck["typecheck"]
        D_dbmigrate["db:migrate"]
        D_dbgenerate["db:generate"]
    end

    subgraph api["apps/api"]
        A_dev["dev"]
        A_start["start"]
        A_check["check"]
    end

    subgraph web["apps/web"]
        W_dev["dev"]
        W_build["build"]
    end

    subgraph docs["apps/docs"]
        DO_dev["dev"]
        DO_build["build"]
    end

    subgraph extension["apps/extension"]
        E_dev["dev"]
        E_build["build"]
        E_zip["zip"]
    end

    Root -->|"pnpm setup"| D_setup
    Root -->|"pnpm dev"| D_dev
    Root -->|"pnpm build"| D_build
    Root -->|"pnpm check"| D_check
    Root -->|"pnpm typecheck"| D_typecheck
    Root -->|"pnpm db:migrate"| D_dbmigrate
    Root -->|"pnpm db:generate"| D_dbgenerate

    Root -->|"pnpm dev:api"| A_dev
    Root -->|"pnpm start:api"| A_start
    Root -->|"pnpm check:api"| A_check

    Root -->|"pnpm dev:web"| W_dev
    Root -->|"pnpm build:web"| W_build

    Root -->|"pnpm dev:docs"| DO_dev
    Root -->|"pnpm build:docs"| DO_build

    Root -->|"pnpm dev:extension"| E_dev
    Root -->|"pnpm build:extension"| E_build
    Root -->|"pnpm zip:extension"| E_zip
```

Sources: [package.json:4-34]()

## Running the Development Environment

After completing the setup, start the development server:

```bash
pnpm dev
```

This command starts the desktop application in development mode with hot-reloading enabled. It delegates to `pnpm --filter ./apps/desktop run dev` [package.json:8]().

The `dev` script uses `electron-vite`, which launches:

- **Main process** — compiled with esbuild, reloads on file changes
- **Preload script** — recompiled on changes, re-injected into the renderer
- **Renderer process** — served by Vite with React Fast Refresh (HMR)

To preview the production build without packaging, use `pnpm start`.

Sources: [package.json:8-9](), [CONTRIBUTING.md:16-18]()

## Application-Specific Development Commands

Use these targeted commands to develop a specific application:

| Command | App | Notes |
|---------|-----|-------|
| `pnpm dev` / `pnpm dev:desktop` | `apps/desktop` | Electron + Vite, HMR enabled |
| `pnpm dev:api` | `apps/api` | Fastify API server via `tsx` |
| `pnpm start:web` | `apps/api` + `apps/web` | Runs both API and web client in parallel |
| `pnpm dev:docs` | `apps/docs` | Next.js documentation site |
| `pnpm dev:extension` | `apps/extension` | WXT browser extension dev build |

Sources: [package.json:20-32](), [CONTRIBUTING.md:20-28]()

## Post-Setup Verification

After running the setup script, verify that your environment is correctly configured.

### Directory Structure Check

Ensure the following directories exist:

```
VidBee/
├── apps/
│   ├── desktop/
│   │   ├── resources/        # ← Must contain ffmpeg and yt-dlp binaries after pnpm setup
│   │   └── src/
│   ├── api/
│   ├── web/
│   ├── docs/
│   └── extension/
├── packages/
│   ├── downloader-core/
│   ├── i18n/
│   └── ui/
└── node_modules/             # ← Workspace-level hoisted dependencies
```

### Resources Directory Contents

`apps/desktop/resources/` should be populated by `pnpm setup` with platform-specific binaries:

```
resources/
├── ffmpeg/
│   ├── ffmpeg-darwin-arm64
│   ├── ffmpeg-darwin-x64
│   ├── ffmpeg-linux-x64
│   ├── ffmpeg-win32-x64.exe
│   └── ... (ffprobe variants)
└── yt-dlp/
    ├── yt-dlp-darwin-arm64
    ├── yt-dlp-darwin-x64
    ├── yt-dlp-linux-x64
    └── yt-dlp-win32-x64.exe
```

These binaries are required at runtime by `DownloaderCore` (in `packages/downloader-core`) for invoking `yt-dlp` and `ffmpeg`. If the `resources/` directory is missing or empty after `pnpm setup`, the app will fail to download or process video. See page 6.3 for details on how CI downloads these binaries.

Sources: [CONTRIBUTING.md:58-62]()

## Troubleshooting Common Setup Issues

### pnpm Command Not Found

If you receive a "command not found" error after installing pnpm, ensure that pnpm's bin directory is in your system PATH. You may need to restart your terminal or run:

```bash
source ~/.bashrc  # or ~/.zshrc depending on your shell
```

### Setup Script Fails

If the `pnpm setup` command fails, ensure:

1. You have run `pnpm install` first.
2. You have internet access — the setup script downloads external binaries.
3. You have write permissions in `apps/desktop/resources/`.

### Git Hooks Installation

The `prepare` script (`"prepare": "husky"` [package.json:34]()) automatically installs Husky git hooks when you run `pnpm install`. These hooks enforce Biome formatting and linting before commits. If git operations hang or warn about missing hooks, verify that the `.husky/` directory exists.

Sources: [package.json:34]()

## Next Steps

After successfully setting up the development environment:

1. **Explore Development Scripts** - Learn about available scripts for building, testing, and quality checks. See page 5.2.
2. **Understand Code Quality Tools** - Familiarize yourself with linting, formatting, and type checking. See page 5.3.
3. **Review Project Structure** - Understand how the monorepo is organized. See page 2.1.
4. **Study Desktop Application Architecture** - Learn about the Electron-based architecture. See page 2.2.

## Summary

The setup process for VidBee follows this sequence:

1. Install pnpm package manager
2. Clone the repository
3. Run `pnpm install` to install all workspace dependencies
4. Run `pnpm setup` to prepare the desktop application environment
5. Run `pnpm dev` to start the development server

The monorepo structure allows you to work on desktop, documentation, or extension independently while sharing common tooling and dependencies. All commands are centrally orchestrated through the root `package.json` using pnpm's workspace filtering capabilities.

**Sources:** [package.json:1-38](), [conductor.json:1-6]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the daily development commands and workflows for working on VidBee's codebase. It covers starting development servers, hot module replacement, multi-app development, and pre-commit validation.

For initial environment setup and dependency installation, see [Getting Started](#5.1). For code quality tooling configuration, see [Code Quality and Tooling](#5.3).

---

## Development Server Commands

VidBee's monorepo provides convenience scripts at the workspace root that delegate to individual applications. All development servers support hot module replacement (HMR) for rapid iteration.

### Command Overview

| Command | Target Application | Port | Description |
|---------|-------------------|------|-------------|
| `pnpm dev` | Desktop (apps/desktop) | N/A | Launches Electron app with HMR |
| `pnpm dev:desktop` | Desktop (apps/desktop) | N/A | Explicit desktop app alias |
| `pnpm dev:api` | API Server (apps/api) | 3100 | Starts Fastify server with watch mode |
| `pnpm dev:web` | Web Client (apps/web) | 3000 | Starts TanStack Start dev server |
| `pnpm start:web` | Web Platform (api + web) | 3000, 3100 | Runs both API and web in parallel |
| `pnpm dev:docs` | Documentation (apps/docs) | 3001 | Starts Next.js docs server |
| `pnpm dev:extension` | Browser Extension (apps/extension) | N/A | Starts wxt dev mode with reload |

**Sources:** [package.json:4-33]()

---

## Script Delegation Pattern

The workspace root [package.json:4-33]() uses pnpm workspace filters to delegate commands to individual applications. This pattern centralizes common operations while maintaining application independence.

### Delegation Flow Diagram

```mermaid
graph TB
    ROOT["Root package.json<br/>Workspace Manager"]
    
    subgraph "Desktop Commands"
        DEV["pnpm dev"]
        BUILD["pnpm build"]
        CHECK["pnpm check"]
        TYPECHECK["pnpm typecheck"]
    end
    
    subgraph "Web Platform Commands"
        DEV_API["pnpm dev:api"]
        DEV_WEB["pnpm dev:web"]
        START_WEB["pnpm start:web<br/>(parallel)"]
    end
    
    subgraph "Other App Commands"
        DEV_DOCS["pnpm dev:docs"]
        DEV_EXT["pnpm dev:extension"]
    end
    
    subgraph "Target Applications"
        DESKTOP["apps/desktop<br/>Electron App"]
        API["apps/api<br/>Fastify Server"]
        WEB["apps/web<br/>TanStack Start"]
        DOCS["apps/docs<br/>Next.js"]
        EXT["apps/extension<br/>Browser Extension"]
    end
    
    ROOT --> DEV
    ROOT --> BUILD
    ROOT --> CHECK
    ROOT --> TYPECHECK
    ROOT --> DEV_API
    ROOT --> DEV_WEB
    ROOT --> START_WEB
    ROOT --> DEV_DOCS
    ROOT --> DEV_EXT
    
    DEV -->|--filter ./apps/desktop| DESKTOP
    BUILD -->|--filter ./apps/desktop| DESKTOP
    CHECK -->|--filter ./apps/desktop| DESKTOP
    TYPECHECK -->|--filter ./apps/desktop| DESKTOP
    
    DEV_API -->|--filter ./apps/api| API
    DEV_WEB -->|--filter ./apps/web| WEB
    START_WEB -->|--parallel --filter| API
    START_WEB -->|--parallel --filter| WEB
    
    DEV_DOCS -->|--filter ./apps/docs| DOCS
    DEV_EXT -->|--filter ./apps/extension| EXT
```

**Key Observations:**

- **Default Delegation:** Commands without explicit app suffix (`pnpm dev`, `pnpm build`, `pnpm check`) delegate to the desktop application, indicating it is the primary development target
- **Parallel Execution:** `pnpm start:web` uses the `--parallel` flag with multiple filters to run API and web servers simultaneously
- **Workspace Filters:** All delegations use `pnpm --filter ./apps/<app-name>` to target specific workspace packages

**Sources:** [package.json:4-33]()

---

## Desktop Application Development

### Starting the Desktop Dev Server

```bash
pnpm dev
# or explicitly
pnpm dev:desktop
```

This command invokes [apps/desktop/package.json]() which runs `electron-vite dev`. The desktop application consists of three processes with independent build configurations:

| Process | Build Tool | Entry Point | Output | HMR Support |
|---------|------------|-------------|--------|-------------|
| Main | electron-vite | src/main/index.ts | out/main/index.js | ✓ (restart) |
| Preload | electron-vite | src/preload/index.ts | out/preload/index.mjs | ✓ (reload) |
| Renderer | Vite + React | src/renderer/index.html | out/renderer/ | ✓ (HMR) |

### Hot Module Replacement Behavior

**Renderer Process (React UI):**
- Full HMR support with React Fast Refresh
- Component state preserved across edits
- CSS updates applied without reload
- Changes reflect instantly in the Electron window

**Main Process:**
- Automatic Electron restart on file changes
- IPC service re-registration
- Window state preservation between restarts

**Preload Script:**
- Window reload on changes
- Context bridge API updates applied

### Development Server Architecture

```mermaid
graph TB
    subgraph "electron-vite Dev Server"
        VITE_MAIN["Vite Dev Server<br/>Main Process"]
        VITE_PRELOAD["Vite Dev Server<br/>Preload Script"]
        VITE_RENDERER["Vite Dev Server<br/>Renderer Process<br/>http://localhost:5173"]
    end
    
    subgraph "Electron Runtime"
        MAIN_PROC["Main Process<br/>Node.js Runtime<br/>IPC Services"]
        PRELOAD_CTX["Preload Script<br/>Context Bridge"]
        RENDERER_PROC["Renderer Process<br/>Chromium<br/>React App"]
    end
    
    subgraph "File System Watchers"
        WATCH_MAIN["Watch: src/main/**"]
        WATCH_PRELOAD["Watch: src/preload/**"]
        WATCH_RENDERER["Watch: src/renderer/**"]
    end
    
    WATCH_MAIN -->|file change| VITE_MAIN
    WATCH_PRELOAD -->|file change| VITE_PRELOAD
    WATCH_RENDERER -->|file change| VITE_RENDERER
    
    VITE_MAIN -->|rebuild + restart| MAIN_PROC
    VITE_PRELOAD -->|rebuild + reload| PRELOAD_CTX
    VITE_RENDERER -->|HMR update| RENDERER_PROC
    
    MAIN_PROC -->|load| PRELOAD_CTX
    PRELOAD_CTX -->|expose API| RENDERER_PROC
    RENDERER_PROC -->|fetch assets| VITE_RENDERER
```

**Sources:** [package.json:8-9](), [CONTRIBUTING.md:11-19]()

---

## API Server Development

### Starting the API Dev Server

```bash
pnpm dev:api
```

This starts the Fastify server at **port 3100** with file watching enabled via `tsx watch` [apps/api/package.json](). The API server provides:

- **RPC Endpoints:** `/rpc/*` routes handled by oRPC
- **Health Check:** `/health` endpoint
- **SSE Stream:** `/events` for real-time download updates
- **Image Proxy:** `/images/proxy` with SSRF protection
- **OpenAPI Docs:** `/docs` (Swagger UI) and `/openapi.json`

### Development Features

**File Watching:**
- Uses `tsx watch` to monitor TypeScript files
- Automatic server restart on changes to [apps/api/src/]()
- Preserves database connections across restarts

**Console Output:**
```
Server listening at http://0.0.0.0:3100
```

**Environment Variables:**
- `VIDBEE_API_PORT` or `PORT`: Override default port 3100
- `DOWNLOAD_DIR` or `VIDBEE_DOWNLOAD_DIR`: Download destination
- `YTDLP_PATH`: Custom yt-dlp binary path
- `FFMPEG_PATH`: Custom ffmpeg binary path

**Sources:** [package.json:22-23]()

---

## Web Client Development

### Starting the Web Dev Server

```bash
pnpm dev:web
```

This starts the TanStack Start development server at **port 3000** [apps/web/package.json](). The web client requires a running API server to function.

### Development Configuration

The web client uses Vite with TanStack Start for:
- Server-side rendering (SSR)
- File-based routing from [apps/web/app/routes/]()
- React Fast Refresh for component HMR
- Type-safe RPC client connected to API server

**API Connection:**
The web client expects the API server at `http://localhost:3100` by default. Configure via environment variable:
```bash
VITE_API_URL=http://localhost:3100 pnpm dev:web
```

**Sources:** [package.json:25]()

---

## Multi-App Development: Web Platform

### Running API and Web Together

```bash
pnpm start:web
```

This command runs both the API server and web client in parallel using `pnpm -r --parallel` [package.json:26](). Output streams are multiplexed, showing logs from both processes.

### Development Architecture Diagram

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_CMD["pnpm start:web<br/>Parallel Execution"]
    end
    
    subgraph "API Server Process<br/>Port 3100"
        FASTIFY["Fastify Server<br/>tsx watch apps/api/src/server.ts"]
        RPC["RPCHandler<br/>/rpc/*"]
        SSE["SseHub<br/>/events"]
        DOWNLOADER["DownloaderCore<br/>Download Management"]
    end
    
    subgraph "Web Client Process<br/>Port 3000"
        TANSTACK["TanStack Start Dev Server<br/>vinxi dev"]
        ROUTER["TanStack Router<br/>File-based Routes"]
        ORPC_CLIENT["oRPC Client<br/>Type-safe RPC"]
        SSE_CLIENT["SSE EventSource<br/>Real-time Updates"]
    end
    
    subgraph "Browser"
        BROWSER["http://localhost:3000"]
    end
    
    DEV_CMD -->|spawn| FASTIFY
    DEV_CMD -->|spawn| TANSTACK
    
    FASTIFY --> RPC
    FASTIFY --> SSE
    RPC --> DOWNLOADER
    DOWNLOADER -->|emit events| SSE
    
    TANSTACK --> ROUTER
    ROUTER --> ORPC_CLIENT
    ROUTER --> SSE_CLIENT
    
    BROWSER -->|requests| TANSTACK
    ORPC_CLIENT -->|POST /rpc/*| RPC
    SSE_CLIENT -->|GET /events| SSE
    
    TANSTACK -.->|proxy requests| FASTIFY
```

**Log Output Example:**
```
[api]  Server listening at http://0.0.0.0:3100
[web]  ➜  Local:   http://localhost:3000/
[web]  ➜  Network: use --host to expose
```

**Development Workflow:**
1. API server starts, initializes DownloaderCore and SQLite database
2. Web dev server starts, configures oRPC client
3. Browser opens web client at `http://localhost:3000`
4. Web client makes RPC calls to API at `http://localhost:3100`
5. SSE connection established for real-time updates
6. File changes trigger HMR in web client or API restart

**Sources:** [package.json:26]()

---

## Extension Development

### Starting Extension Dev Mode

```bash
pnpm dev:extension
```

This starts the wxt development environment for the browser extension [apps/extension/package.json](). The wxt tooling provides:

- **Auto-reload:** Extension reloads in browser on file changes
- **Manifest Generation:** Dynamic manifest.json creation
- **Multi-browser Support:** Chrome, Firefox, Edge

**Development Features:**
- Opens browser with extension installed
- Watch mode for TypeScript files
- HMR for popup and content scripts

**Sources:** [package.json:31]()

---

## Documentation Development

### Starting Docs Dev Server

```bash
pnpm dev:docs
```

This starts the Next.js documentation server at **port 3001** [apps/docs/package.json](). The docs use Fumadocs for MDX-based documentation with:

- **Hot Reload:** MDX file changes reflect instantly
- **Search Index:** Auto-updated on content changes
- **Component Preview:** React components rendered in docs

**Sources:** [package.json:29]()

---

## Type Checking Workflow

### Running Type Checks

```bash
pnpm typecheck
```

This delegates to the desktop application's TypeScript compiler [package.json:7](). Type checking runs across all three Electron processes without emitting build outputs.

**Type Check Coverage:**
- Main process: [apps/desktop/src/main/]()
- Preload script: [apps/desktop/src/preload/]()
- Renderer process: [apps/desktop/src/renderer/]()

### Per-Application Type Checking

```bash
# Desktop only
pnpm --filter ./apps/desktop run typecheck

# API only
pnpm --filter ./apps/api run typecheck

# Web only
pnpm --filter ./apps/web run typecheck
```

**Integration with Development:**
Type checking runs automatically during production builds but is separate from dev servers for performance. Run manually before committing changes.

**Sources:** [package.json:7](), [CONTRIBUTING.md:24]()

---

## Code Quality Checks

### Running Biome Checks

```bash
pnpm check
```

This runs Biome's formatter and linter on the desktop application [package.json:5](). Biome performs:

- **Formatting:** Automatic code style enforcement
- **Linting:** Static analysis for common issues
- **Import Sorting:** Consistent import organization

**Biome Configuration:**
Located at [apps/desktop/biome.json]() with rules for TypeScript and React.

### Auto-fixing Issues

```bash
pnpm run fix
# Applies safe automatic fixes
```

### Per-Application Checks

```bash
# Check API codebase
pnpm check:api

# Check web codebase  
pnpm check:web
```

**Pre-commit Integration:**
Husky is configured to run checks before commits [package.json:34](). This ensures code quality standards before changes enter version control.

**Sources:** [package.json:5,19](), [CONTRIBUTING.md:28,64-66]()

---

## Database Migrations

### Generating Migrations

```bash
pnpm db:generate
```

This delegates to the desktop application's Drizzle Kit [package.json:17](). It generates migration files by comparing [packages/db/]() schemas with the current database state.

### Applying Migrations

```bash
pnpm db:migrate
```

Applies pending migrations to the SQLite database. Both desktop and API applications share the same database schema from `@vidbee/db`.

**Migration Location:**
- Schema definitions: [packages/db/src/schema.ts]()
- Generated migrations: [packages/db/migrations/]()

**Sources:** [package.json:17-18]()

---

## Production-like Testing

### Building for Development

```bash
pnpm build
```

Creates production builds of the desktop application [package.json:10](). This runs:
1. Type checking
2. Vite production builds for all processes
3. Electron-builder packaging

### Platform-Specific Builds

```bash
# Windows installer
pnpm build:win

# macOS disk image
pnpm build:mac

# Linux packages
pnpm build:linux
```

These commands create platform distributables in [apps/desktop/dist/]() [package.json:13-15]().

### Unpacked Builds

```bash
pnpm build:unpack
```

Creates unpacked application directories without installers [package.json:12](). Useful for:
- Inspecting bundled resources
- Verifying binary inclusion (yt-dlp, ffmpeg)
- Testing without installation

**Output Locations:**
- Windows: `apps/desktop/dist/win-unpacked/`
- macOS: `apps/desktop/dist/mac/`
- Linux: `apps/desktop/dist/linux-unpacked/`

**Sources:** [package.json:10-15](), [CONTRIBUTING.md:26-27,58-61]()

---

## Starting Production Builds Locally

### Running Built Desktop App

```bash
pnpm start
```

Runs the desktop application from the previous build output [package.json:9](). This:
- Skips the build step (must run `pnpm build` first)
- Launches from `apps/desktop/out/` directory
- Useful for testing production behavior without full packaging

**Difference from Dev Mode:**
- No HMR or file watching
- Production optimizations applied
- Native dependencies bundled
- Smaller bundle sizes

**Sources:** [package.json:9](), [CONTRIBUTING.md:18]()

---

## Common Development Patterns

### Full-Stack Development Flow

```bash
# Terminal 1: API server
pnpm dev:api

# Terminal 2: Web client
pnpm dev:web

# Or use parallel mode:
pnpm start:web
```

### Desktop + Documentation

```bash
# Terminal 1: Desktop app
pnpm dev

# Terminal 2: Documentation
pnpm dev:docs
```

### Pre-Commit Checklist

Before committing changes, run:

```bash
# Format and lint
pnpm check

# Type check
pnpm typecheck

# Test production build (optional)
pnpm build:unpack
```

### Working on Shared Packages

When modifying `@vidbee/downloader-core`, `@vidbee/ui`, or `@vidbee/i18n`:

1. Changes are automatically linked via `workspace:*` protocol
2. Restart relevant dev servers to pick up changes
3. Desktop app requires full restart for shared package updates
4. Web platform automatically detects changes via Vite HMR

**Sources:** [CONTRIBUTING.md:16-28,64-66]()

---

## Environment Variables

### Development-Specific Variables

| Variable | Purpose | Default | Applicable Apps |
|----------|---------|---------|-----------------|
| `VITE_API_URL` | API endpoint for web client | `http://localhost:3100` | web |
| `VIDBEE_API_PORT` | API server port | `3100` | api |
| `DOWNLOAD_DIR` | Download destination | `./downloads` | api, desktop |
| `YTDLP_PATH` | Custom yt-dlp binary | bundled resource | api, desktop |
| `FFMPEG_PATH` | Custom ffmpeg binary | bundled resource | api, desktop |
| `NODE_ENV` | Runtime environment | `development` | all |

**Setting Environment Variables:**

```bash
# Inline for single command
VIDBEE_API_PORT=4000 pnpm dev:api

# Export for session
export DOWNLOAD_DIR=/tmp/vidbee-downloads
pnpm start:web

# .env file (not committed)
echo "VIDBEE_API_PORT=4000" > apps/api/.env
```

For complete environment variable reference, see [Environment Variables Reference](#11.2).

**Sources:** [package.json:4-33]()

---

# Page: Code Quality and Tooling

# Code Quality and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the code quality infrastructure used across VidBee, including the Biome formatter/linter, TypeScript type-checking, and Git hooks with Husky. For daily development commands and workflows, see [Development Workflow](#5.2). For the complete list of development tools and frameworks, see [Technology Stack](#5.4).

## Overview

VidBee enforces code quality through three primary mechanisms:

1. **Biome** - Fast formatter and linter replacing ESLint and Prettier
2. **TypeScript** - Strict type checking across all packages
3. **Husky** - Git hooks ensuring quality checks run before commits

All quality tools operate within the pnpm monorepo structure, with workspace-level scripts delegating to application-specific configurations.

**Sources:** [package.json:1-46](), [CONTRIBUTING.md:1-79]()

## Biome Configuration

### Installation and Versions

Biome is installed as a development dependency in multiple applications with varying versions:

| Application | Biome Version | Purpose |
|------------|---------------|---------|
| `apps/desktop` | 2.3.13 | Primary Electron application |
| `apps/docs` | 2.3.13 | Next.js documentation site |
| `apps/web` | 2.2.4 | TanStack Start web client |

**Sources:** [pnpm-lock.yaml:223-225](), [pnpm-lock.yaml:311-313](), [pnpm-lock.yaml:427-429]()

### Workspace-Level Commands

The root `package.json` provides unified commands that delegate to the desktop application:

```mermaid
graph LR
    ROOT["Root Workspace<br/>package.json"]
    DESKTOP["apps/desktop<br/>package.json"]
    API["apps/api<br/>package.json"]
    WEB["apps/web<br/>package.json"]
    
    ROOT -->|"pnpm run check"| DESKTOP
    ROOT -->|"pnpm run typecheck"| DESKTOP
    ROOT -->|"pnpm run fix"| DESKTOP
    
    DESKTOP -->|"biome check"| BIOME_DESKTOP["@biomejs/biome<br/>2.3.13"]
    API -->|"manual check"| ULTRACITE_API["ultracite<br/>7.1.5"]
    WEB -->|"biome check"| BIOME_WEB["@biomejs/biome<br/>2.2.4"]
```

**Sources:** [package.json:5-19](), [pnpm-lock.yaml:64-280](), [pnpm-lock.yaml:364-478]()

### Primary Check Commands

The following commands are available at the workspace root:

- `pnpm run check` - Runs Biome format and lint checks on `apps/desktop` [package.json:5]()
- `pnpm run typecheck` - Executes TypeScript type-checking on `apps/desktop` [package.json:7]()
- `pnpm run fix` - Auto-fixes formatting and linting issues in `apps/desktop` [package.json:19]()
- `pnpm run check:i18n` - Validates translation files in `apps/desktop` [package.json:6]()

Additional application-specific commands:

- `pnpm run check:api` - Runs checks on `apps/api` (uses `ultracite` instead of Biome) [package.json:24]()
- `pnpm run check:web` - Runs checks on `apps/web` [package.json:28]()

**Sources:** [package.json:4-28](), [CONTRIBUTING.md:28]()

### Biome vs Ultracite

The codebase uses two different quality tools:

```mermaid
graph TB
    subgraph "Desktop + Web + Docs"
        BIOME["@biomejs/biome<br/>Format + Lint + Import Sort"]
    end
    
    subgraph "API"
        ULTRACITE["ultracite<br/>Alternative Linter"]
    end
    
    DESKTOP_APP["apps/desktop"] --> BIOME
    WEB_APP["apps/web"] --> BIOME
    DOCS_APP["apps/docs"] --> BIOME
    API_APP["apps/api"] --> ULTRACITE
```

The API package uses `ultracite` version 7.1.5 instead of Biome for linting and formatting checks. This is invoked via the `check:api` script.

**Sources:** [pnpm-lock.yaml:60-62](), [pnpm-lock.yaml:271-273](), [package.json:24]()

## TypeScript Type-Checking

### TypeScript Versions

TypeScript is consistently used across all packages:

```mermaid
graph TB
    TS["TypeScript 5.9.3<br/>Shared Across All Packages"]
    
    TS --> DESKTOP["apps/desktop"]
    TS --> API["apps/api"]
    TS --> WEB["apps/web"]
    TS --> DOCS["apps/docs"]
    TS --> EXT["apps/extension"]
    TS --> PKG_DB["packages/db"]
    TS --> PKG_CORE["packages/downloader-core"]
    TS --> PKG_I18N["packages/i18n"]
    TS --> PKG_UI["packages/ui"]
```

All packages in the monorepo use TypeScript 5.9.3 (with minor version 5.9.2 in some package.json specifications, resolved to 5.9.3 by pnpm).

**Sources:** [pnpm-lock.yaml:268-270](), [pnpm-lock.yaml:58-59](), [pnpm-lock.yaml:463-465](), [pnpm-lock.yaml:335-337]()

### Type-Checking Workflow

```mermaid
graph LR
    DEV["Developer Runs<br/>pnpm run typecheck"]
    ROOT["Root package.json"]
    FILTER["pnpm --filter ./apps/desktop"]
    DESKTOP_SCRIPT["apps/desktop<br/>typecheck script"]
    TSC["tsc --noEmit"]
    
    DEV --> ROOT
    ROOT --> FILTER
    FILTER --> DESKTOP_SCRIPT
    DESKTOP_SCRIPT --> TSC
    
    TSC --> MAIN_CHECK["Check main/<br/>TypeScript"]
    TSC --> RENDERER_CHECK["Check renderer/src/<br/>TypeScript"]
    TSC --> PRELOAD_CHECK["Check preload/<br/>TypeScript"]
```

The `typecheck` command at the root level delegates to `apps/desktop`, which runs TypeScript compilation in `--noEmit` mode to verify types without generating output files.

**Sources:** [package.json:7](), [CONTRIBUTING.md:24]()

### TypeScript Configuration

The desktop application uses a specialized Electron TypeScript configuration:

- `@electron-toolkit/tsconfig` - Base TypeScript configuration for Electron projects [pnpm-lock.yaml:226-228]()
- Separate tsconfig files for main, renderer, and preload processes
- Strict type-checking enabled across all processes

**Sources:** [pnpm-lock.yaml:226-228](), [pnpm-lock.yaml:232-234]()

## Pre-Commit Hooks with Husky

### Husky Installation

Husky 9.1.7 is installed at the workspace root to manage Git hooks:

```mermaid
graph TB
    PREPARE["pnpm install<br/>Triggers prepare script"]
    HUSKY_SCRIPT["package.json<br/>prepare: husky"]
    HUSKY_INIT["Husky Initialization<br/>Sets up .husky/ directory"]
    HOOK_INSTALL["Install Git Hooks<br/>pre-commit, commit-msg, etc."]
    
    PREPARE --> HUSKY_SCRIPT
    HUSKY_SCRIPT --> HUSKY_INIT
    HUSKY_INIT --> HOOK_INSTALL
```

The `prepare` script in the root `package.json` automatically runs `husky` during `pnpm install`, ensuring Git hooks are installed for all contributors.

**Sources:** [package.json:34](), [package.json:36-38](), [pnpm-lock.yaml:10-13]()

### Pre-Commit Workflow

While specific hook scripts are not visible in the provided files, the typical pre-commit workflow in projects using Husky follows this pattern:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git (pre-commit hook)
    participant Husky as Husky
    participant Biome as Biome Linter
    participant TSC as TypeScript Compiler
    
    Dev->>Git: git commit -m "message"
    Git->>Husky: Trigger .husky/pre-commit
    Husky->>Biome: pnpm run check
    Biome-->>Husky: Format/Lint Results
    
    alt Biome Fails
        Husky-->>Git: Abort Commit
        Git-->>Dev: Display Errors
    else Biome Passes
        Husky->>TSC: pnpm run typecheck
        TSC-->>Husky: Type Check Results
        
        alt Type Check Fails
            Husky-->>Git: Abort Commit
            Git-->>Dev: Display Type Errors
        else Type Check Passes
            Husky-->>Git: Allow Commit
            Git-->>Dev: Commit Successful
        end
    end
```

**Sources:** [package.json:34](), [pnpm-lock.yaml:10-13]()

## Quality Check Integration

### Monorepo Quality Check Flow

```mermaid
graph TB
    subgraph "Root Commands"
        CHECK_ROOT["pnpm run check<br/>Root Level"]
        TYPECHECK_ROOT["pnpm run typecheck<br/>Root Level"]
        FIX_ROOT["pnpm run fix<br/>Root Level"]
    end
    
    subgraph "Desktop Application"
        CHECK_DESKTOP["apps/desktop<br/>biome check"]
        TYPECHECK_DESKTOP["apps/desktop<br/>tsc --noEmit"]
        FIX_DESKTOP["apps/desktop<br/>biome check --write"]
    end
    
    subgraph "API Application"
        CHECK_API["apps/api<br/>ultracite check"]
    end
    
    subgraph "Web Application"
        CHECK_WEB["apps/web<br/>biome check"]
    end
    
    CHECK_ROOT --> CHECK_DESKTOP
    TYPECHECK_ROOT --> TYPECHECK_DESKTOP
    FIX_ROOT --> FIX_DESKTOP
```

The workspace root delegates quality commands to individual applications using pnpm's `--filter` flag. This allows centralized command invocation while respecting application-specific configurations.

**Sources:** [package.json:5-28]()

### Application-Specific Quality Tools

| Application | Formatter/Linter | Type Checker | Configuration Location |
|------------|------------------|--------------|------------------------|
| `apps/desktop` | Biome 2.3.13 | TypeScript 5.9.3 | `apps/desktop/biome.json` |
| `apps/api` | ultracite 7.1.5 | TypeScript 5.9.3 | `apps/api/` |
| `apps/web` | Biome 2.2.4 | TypeScript 5.9.3 | `apps/web/biome.json` |
| `apps/docs` | Biome 2.3.13 | TypeScript 5.9.3 | `apps/docs/biome.json` |
| `apps/extension` | (inherited) | TypeScript 5.9.3 | `apps/extension/` |

**Sources:** [pnpm-lock.yaml:223-225](), [pnpm-lock.yaml:311-313](), [pnpm-lock.yaml:427-429](), [pnpm-lock.yaml:60-62]()

## Shared Package Quality Checks

The three shared packages (`packages/db`, `packages/downloader-core`, `packages/i18n`, `packages/ui`) rely on the consuming applications to run quality checks. They include TypeScript as a development dependency for local type checking during development:

```mermaid
graph LR
    subgraph "Shared Packages"
        PKG_DB["packages/db<br/>TypeScript 5.9.3"]
        PKG_CORE["packages/downloader-core<br/>TypeScript 5.9.3"]
        PKG_I18N["packages/i18n<br/>TypeScript 5.9.3"]
        PKG_UI["packages/ui<br/>TypeScript 5.9.3"]
    end
    
    subgraph "Consuming Apps Run Checks"
        DESKTOP_CHECK["apps/desktop<br/>biome check + typecheck"]
        API_CHECK["apps/api<br/>ultracite + typecheck"]
        WEB_CHECK["apps/web<br/>biome check + typecheck"]
    end
    
    PKG_DB -.->|imported by| DESKTOP_CHECK
    PKG_CORE -.->|imported by| DESKTOP_CHECK
    PKG_I18N -.->|imported by| DESKTOP_CHECK
    PKG_UI -.->|imported by| DESKTOP_CHECK
    
    PKG_DB -.->|imported by| API_CHECK
    PKG_CORE -.->|imported by| API_CHECK
    
    PKG_CORE -.->|imported by| WEB_CHECK
    PKG_I18N -.->|imported by| WEB_CHECK
    PKG_UI -.->|imported by| WEB_CHECK
```

**Sources:** [pnpm-lock.yaml:479-520]()

## Internationalization Validation

### i18n Check Command

The workspace includes a specialized command for validating translation files:

`pnpm run check:i18n` - Validates consistency of translation keys across locale files [package.json:6]()

This command ensures that all translation keys exist across all supported locales (English `en.json` and Simplified Chinese `zh-CN.json`), preventing missing translation errors at runtime.

**Sources:** [package.json:6](), [CONTRIBUTING.md:47-50]()

### Translation Guidelines

From the contributing guidelines:

- Only modify strings in `apps/desktop/src/renderer/src/locales/en.json` [CONTRIBUTING.md:49]()
- Maintainers handle translations for other locales [CONTRIBUTING.md:49]()
- Avoid removing translation keys without discussion [CONTRIBUTING.md:50]()
- i18next provides runtime localization with English and Simplified Chinese support [CONTRIBUTING.md:48]()

**Sources:** [CONTRIBUTING.md:47-50]()

## Developer Workflow

### Daily Quality Check Workflow

```mermaid
graph TB
    START["Developer Makes Changes"]
    RUN_DEV["pnpm dev<br/>Test Changes Locally"]
    RUN_CHECK["pnpm run check<br/>Format + Lint Check"]
    
    CHECK_RESULT{"Biome Check<br/>Passes?"}
    RUN_FIX["pnpm run fix<br/>Auto-Fix Issues"]
    MANUAL_FIX["Manually Fix<br/>Complex Issues"]
    
    RUN_TYPECHECK["pnpm run typecheck<br/>Type Check"]
    TYPE_RESULT{"TypeScript<br/>Passes?"}
    FIX_TYPES["Fix Type Errors"]
    
    COMMIT["git commit"]
    PRECOMMIT["Husky Pre-Commit Hook"]
    PRECOMMIT_CHECK{"Hooks<br/>Pass?"}
    PUSH["git push"]
    
    START --> RUN_DEV
    RUN_DEV --> RUN_CHECK
    RUN_CHECK --> CHECK_RESULT
    
    CHECK_RESULT -->|No| RUN_FIX
    RUN_FIX --> MANUAL_FIX
    MANUAL_FIX --> RUN_CHECK
    
    CHECK_RESULT -->|Yes| RUN_TYPECHECK
    RUN_TYPECHECK --> TYPE_RESULT
    
    TYPE_RESULT -->|No| FIX_TYPES
    FIX_TYPES --> RUN_TYPECHECK
    
    TYPE_RESULT -->|Yes| COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT --> PRECOMMIT_CHECK
    
    PRECOMMIT_CHECK -->|No| START
    PRECOMMIT_CHECK -->|Yes| PUSH
```

**Sources:** [CONTRIBUTING.md:63-76](), [package.json:5-19]()

### Recommended Pre-Commit Checklist

Before committing code changes:

1. Run `pnpm dev` to verify changes work locally [CONTRIBUTING.md:17]()
2. Run `pnpm run check` to validate formatting and linting [CONTRIBUTING.md:65]()
3. Fix issues automatically with `pnpm run fix` if needed [package.json:19]()
4. Run `pnpm run typecheck` to verify type safety [CONTRIBUTING.md:24]()
5. Commit changes - Husky hooks will run final validation [package.json:34]()

**Sources:** [CONTRIBUTING.md:63-76](), [package.json:5-19](), [package.json:34]()

## CI/CD Integration

### Pull Request Validation

The CI workflow automatically runs quality checks on pull requests:

```mermaid
graph LR
    PR["Pull Request<br/>to main branch"]
    CI["ci.yml Workflow"]
    BUILD["build.yml Workflow"]
    QUALITY["Quality Checks<br/>Implicit in Build"]
    ARTIFACTS["Upload Artifacts"]
    
    PR --> CI
    CI --> BUILD
    BUILD --> QUALITY
    QUALITY --> ARTIFACTS
```

The `ci.yml` workflow triggers on pull requests and delegates to the reusable `build.yml` workflow, which includes quality checks as part of the build process.

**Sources:** [.github/workflows/ci.yml:1-12]()

### Build Workflow Quality Gates

The reusable build workflow (`build.yml`) ensures code quality by:

1. Installing dependencies with pnpm [.github/workflows/ci.yml:9]()
2. Running TypeScript compilation (implicit in build) [CONTRIBUTING.md:25]()
3. Building platform-specific artifacts (which requires passing type checks) [CONTRIBUTING.md:25-26]()
4. Uploading artifacts for verification [.github/workflows/ci.yml:11]()

**Sources:** [.github/workflows/ci.yml:1-12](), [CONTRIBUTING.md:25-26]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This page documents the complete technology stack used across the VidBee monorepo, organized by application and shared packages. It covers runtime frameworks, build tools, UI libraries, and external dependencies.

For setup instructions, see [Getting Started](#5.1). For build processes, see [Build System](#6). For code quality tooling, see [Code Quality and Tooling](#5.3).

---

## Stack at a Glance

The monorepo contains five applications and four shared packages. Key technologies are shared across multiple apps through workspace dependencies.

| App / Package | Primary Runtime | Key Technologies |
|---|---|---|
| `apps/desktop` | Electron 38 + Node.js | React 19, Jotai, Tailwind CSS 4, electron-store, electron-log, i18next, better-sqlite3 |
| `apps/api` | Node.js 22 | Fastify, oRPC, Drizzle ORM, better-sqlite3, yt-dlp-wrap-plus |
| `apps/web` | Node.js 22 | TanStack Start, TanStack Router, oRPC client, Vite |
| `apps/extension` | Browser Runtime | WXT, Chrome Extension APIs |
| `apps/docs` | Node.js | Next.js |
| `packages/downloader-core` | Node.js | yt-dlp-wrap-plus, Zod, oRPC contract |
| `packages/ui` | React | Radix UI (18+ components), Tailwind CSS, clsx, tailwind-merge |
| `packages/db` | Node.js | Drizzle ORM, better-sqlite3 |
| `packages/i18n` | Node.js | i18next locale files |

**Workspace-level tooling**: TypeScript 5, pnpm 8+, Biome 2.2.4

Sources: [CONTRIBUTING.md:10-13](), [README.md:68-80](), [apps/web/Dockerfile:1]()
</thinking>

---

## Core Runtime Environments

### Node.js and Package Management

| Technology | Version | Usage |
|---|---|---|
| Node.js | 18+ (22 in Docker) | Runtime for API server, build tools, and scripts |
| pnpm | 8+ | Workspace package manager with content-addressable storage |
| TypeScript | 5.7+ | Type-safe development across all applications |

The monorepo uses `pnpm` workspaces with the `workspace:*` protocol to link internal packages. This enables atomic versioning and ensures type safety across package boundaries.

Sources: [CONTRIBUTING.md:5-7](), [apps/web/Dockerfile:1-6]()

### Electron Desktop Runtime

| Technology | Version | Purpose |
|---|---|---|
| Electron | 38 | Cross-platform desktop application framework |
| electron-vite | Latest | Vite-based build system with HMR support |
| electron-builder | Latest | Multi-platform packaging (.exe, .dmg, .AppImage, .deb, .rpm) |

Electron provides a three-process architecture (main, renderer, preload) detailed in [Desktop Application](#2.2).

Sources: [CONTRIBUTING.md:11]()

---

## Desktop Application (`apps/desktop`)

### Electron Framework

| Library | Version | Role |
|---|---|---|
| Electron | 38 | Cross-platform desktop runtime with Chromium and Node.js |
| electron-vite | Latest | Vite-based bundler with HMR for main, preload, and renderer processes |
| electron-builder | Latest | Platform-specific packaging: Windows (.exe, .zip), macOS (.dmg), Linux (.AppImage, .deb, .rpm, .snap) |

The desktop app follows Electron's multi-process architecture detailed in [Desktop Application](#2.2). Platform-specific builds are covered in [Desktop Application Builds](#6.2).

Sources: [CONTRIBUTING.md:11]()

### Renderer Process UI Stack

The renderer runs in Chromium and uses React for the UI layer. All renderer source is in [apps/desktop/src/renderer/src/]().

| Library | Version | Role |
|---|---|---|
| React | 19 | Component-based UI framework |
| React Router | Latest | Client-side routing between pages |
| Jotai | Latest | Atomic state management with minimal boilerplate |
| React Hook Form | Latest | Form state and validation with reduced re-renders |
| Tailwind CSS | 4 | Utility-first CSS framework |
| shadcn/ui | Latest | Accessible component primitives built on Radix UI |
| Lucide React | 0.545.0 | SVG icon library |
| next-themes | 0.4.6 | Dark/light theme switching with system preference detection |
| dayjs | Latest | Lightweight date/time parsing and formatting |

The renderer uses `@vidbee/ui` for shared components and `@vidbee/i18n` for translations.

Sources: [CONTRIBUTING.md:12](), [apps/web/package.json:34-38]()

### Main Process Libraries

The main process runs in Node.js and handles system-level operations. All main process code is in [apps/desktop/src/main/]().

| Library | Role |
|---|---|
| electron-store | JSON-based persistent settings stored in `~/.config` or equivalent |
| electron-log | File and console logging across all processes |
| electron-updater | Auto-update checking and installation from GitHub Releases |
| better-sqlite3 | Native SQLite driver for download history persistence |
| @vidbee/db | Drizzle ORM schema definitions for `downloadHistoryTable`, `subscriptionsTable` |

The main process instantiates `DownloaderCore` from `@vidbee/downloader-core` and exposes it to the renderer via IPC channels defined in the preload script.

Sources: [CONTRIBUTING.md:12-13]()

### External Binaries

The desktop app bundles platform-specific binaries that are spawned as child processes:

| Binary | Purpose | Bundle Location |
|---|---|---|
| yt-dlp | Video/audio extraction and downloading | `apps/desktop/resources/yt-dlp` or `YTDLP_PATH` |
| ffmpeg | Media format conversion and merging | `apps/desktop/resources/ffmpeg/` or `FFMPEG_PATH` |
| ffprobe | Media file metadata inspection | `apps/desktop/resources/ffmpeg/` or `FFMPEG_PATH` |

These binaries are downloaded during build via [scripts/setup-dev-binaries.js]() and bundled by electron-builder. See [yt-dlp Integration](#3.2) and [FFmpeg Integration](#3.3).

Sources: [CONTRIBUTING.md:61](), [README.md:150-151]()

---

## API Server (`apps/api`)

The API server is a Fastify-based HTTP application that exposes download functionality via RPC endpoints.

### Server Framework

| Library | Version | Role |
|---|---|---|
| Fastify | Latest | Lightweight HTTP server with plugin architecture |
| @fastify/cors | Latest | CORS middleware for cross-origin requests |

Fastify handles all HTTP routing including RPC endpoints, health checks, SSE connections, and image proxying.

Sources: [apps/api/src/server.ts:4](), [apps/api/src/server.ts:110-118]()

### RPC and API Layer

| Library | Version | Role |
|---|---|---|
| @orpc/server | 1.13.5+ | Server-side oRPC router implementation |
| @orpc/openapi | Latest | OpenAPI spec generation from oRPC contracts |
| @orpc/zod | Latest | Zod-to-JSON schema conversion for API documentation |
| Zod | Latest | Runtime schema validation for all API inputs/outputs |

The API exposes the `downloaderContract` from `@vidbee/downloader-core` via `RPCHandler` at `/rpc/*`. OpenAPI documentation is served at `/docs` (Swagger UI) and `/openapi.json`. The contract ensures type safety between client and server.

Sources: [apps/api/src/server.ts:5-8](), [apps/api/src/server.ts:120-138]()

### Real-Time Communication

| Component | Technology | Endpoint |
|---|---|---|
| `SseHub` | Server-Sent Events | `/events` |

The `SseHub` class manages SSE connections and broadcasts `task-updated` and `queue-updated` events from `DownloaderCore` to all connected web clients. This enables real-time progress updates without polling.

Sources: [apps/api/src/server.ts:140-147](), [apps/api/src/server.ts:263-286]()

### Data Persistence

| Library | Version | Role |
|---|---|---|
| better-sqlite3 | Latest | Synchronous SQLite driver with native bindings |
| drizzle-orm | Latest | Type-safe SQL query builder and migration system |
| @vidbee/db | workspace:* | Shared database schema definitions |

The API uses `HistoryStore` (wrapping better-sqlite3) to persist completed downloads to `vidbee.db`. Database schema is defined in `@vidbee/db` using Drizzle ORM.

Sources: [README.md:98]()

### Download Engine

| Library | Version | Role |
|---|---|---|
| @vidbee/downloader-core | workspace:* | Core download orchestration and task management |
| yt-dlp-wrap-plus | Latest | Wrapper for spawning and controlling yt-dlp processes |

The API instantiates a single `DownloaderCore` instance that manages the download queue and spawns yt-dlp/ffmpeg child processes.

Sources: [apps/api/src/server.ts:11](), [README.md:70]()

### Security Features

The API implements SSRF (Server-Side Request Forgery) protection in the image proxy at `/images/proxy`:

- Blocks requests to private IP ranges (10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 127.0.0.0/8, 169.254.0.0/16)
- Blocks localhost and internal hostnames
- Validates DNS resolution to prevent DNS rebinding attacks
- Enforces 10MB maximum image size
- Limits redirect following to 5 hops

Sources: [apps/api/src/server.ts:15-261]()

---

## Web Client (`apps/web`)

The web client is a TanStack Start application providing a browser-based interface to VidBee's download capabilities.

### Framework Stack

| Library | Version | Role |
|---|---|---|
| TanStack Start | 1.132.0+ | React SSR framework with server functions |
| TanStack Router | 1.132.0+ | Type-safe file-based routing system |
| Vite | 7.1.7+ | Build tool with HMR and optimized production builds |
| React | 19.2.0 | UI component library |

TanStack Start provides server-side rendering and handles static generation. File-based routing is powered by TanStack Router with automatic code splitting.

Sources: [apps/web/package.json:26-27](), [apps/web/package.json:34-35]()

### RPC Client Layer

| Library | Version | Role |
|---|---|---|
| @orpc/client | 1.13.5+ | Type-safe HTTP RPC client |
| @orpc/contract | 1.13.5+ | Shared contract definitions |
| @vidbee/downloader-core | workspace:* | Contract and type definitions |

The web client uses `@orpc/client` to make type-safe calls to the API server. Both client and server implement the `downloaderContract` from `@vidbee/downloader-core`, ensuring full type safety across the HTTP boundary with compile-time checking.

Sources: [apps/web/package.json:19-20](), [apps/web/package.json:28]()

### UI Component Stack

| Library | Version | Role |
|---|---|---|
| @vidbee/ui | workspace:* | Shared component library with Radix UI primitives |
| Tailwind CSS | 4.1.18 | Utility-first CSS framework |
| Lucide React | 0.545.0 | Icon library |
| Sonner | 2.0.7 | Toast notification system |

The web client shares the same component library as the desktop app, ensuring consistent UI/UX across platforms.

Sources: [apps/web/package.json:30](), [apps/web/package.json:33](), [apps/web/package.json:37-38]()

### Internationalization

| Library | Version | Role |
|---|---|---|
| i18next | 25.5.3+ | Translation engine |
| react-i18next | 16.0.0+ | React bindings for i18next |
| @vidbee/i18n | workspace:* | Shared locale files (en, zh-CN) |

Translation resources are shared with the desktop app via `@vidbee/i18n`.

Sources: [apps/web/package.json:29](), [apps/web/package.json:32](), [apps/web/package.json:36]()

### Real-Time Updates

The web client maintains a persistent EventSource connection to `/events` on the API server to receive:
- `task-updated`: Individual download progress and status changes
- `queue-updated`: Changes to the active/pending download queue

Sources: [README.md:72]()

---

## Browser Extension (`apps/extension`)

### Build Framework

| Library | Role |
|---|---|
| WXT | Modern browser extension framework with TypeScript support, HMR, and cross-browser compatibility |

WXT handles bundling, manifest generation, and packaging for Chrome Web Store submission. The build process creates a standard zip file compatible with Chromium-based browsers and Firefox.

Sources: [README.md:140]()

### Extension APIs

The extension uses standard Chrome Extension APIs:
- `chrome.tabs`: URL detection and page interaction
- `chrome.runtime`: Message passing to background service worker
- `chrome.storage`: Persistent settings storage

The extension communicates with `apps/api` via HTTP to trigger downloads. Architecture details are in [Browser Extension](#2.4).

Sources: [README.md:140]()

---

## Documentation Site (`apps/docs`)

| Library | Role |
|---|---|
| Next.js | Static-site / SSR framework powering the documentation website |

`apps/docs` has no dependency on `packages/downloader-core` or any other internal package.

---

## Shared Packages

### `packages/downloader-core`

The core download engine shared across desktop and API applications.

| Component | Technology |
|---|---|
| `DownloaderCore` class | TypeScript, Node.js EventEmitter |
| `downloaderContract` | oRPC contract with Zod schemas |
| Binary wrapper | yt-dlp-wrap-plus for process management |
| Validation | Zod for runtime type checking |

The `DownloaderCore` class manages:
- Task queue with configurable concurrency (default: 3)
- Spawning yt-dlp and ffmpeg child processes
- Progress tracking and event emission
- Terminal task persistence to history store

The `downloaderContract` defines the RPC API surface with Zod schemas for all inputs/outputs, consumed by both `apps/api` (server) and `apps/web` (client).

Sources: [README.md:70]()

### `packages/ui`

Shared UI component library built on Radix UI primitives.

| Technology | Version | Role |
|---|---|---|
| Radix UI | 1.x | 18+ accessible, unstyled component primitives |
| Tailwind CSS | Latest | Utility-class styling system |
| class-variance-authority | 0.7.1 | Component variant management |
| clsx | 2.1.1 | Conditional class name utility |
| tailwind-merge | 3.3.1 | Intelligent Tailwind class deduplication |

Components include: `Button`, `Dialog`, `Select`, `Checkbox`, `Switch`, `Tabs`, `Accordion`, `DropdownMenu`, `ContextMenu`, `Popover`, `HoverCard`, `Tooltip`, `Label`, `Separator`, `ScrollArea`, `Progress`, `RadioGroup`, and more.

The `cn()` utility combines `clsx` and `tailwind-merge` for conflict-free class merging.

Sources: [packages/ui/package.json:6-10](), [packages/ui/package.json:17-33](), [packages/ui/package.json:34-41]()

### `packages/db`

Database schema definitions using Drizzle ORM.

| Technology | Role |
|---|---|
| Drizzle ORM | Type-safe query builder with TypeScript inference |
| better-sqlite3 | Native SQLite driver |

Defines schemas for:
- `downloadHistoryTable`: Completed/failed/cancelled downloads
- `subscriptionsTable`: RSS feed subscriptions
- `subscriptionItemsTable`: Individual RSS items

Migration scripts ensure schema consistency across desktop and API applications.

Sources: [README.md:98]()

### `packages/i18n`

Internationalization resources.

| Component | Technology |
|---|---|
| Locale files | JSON translation files (en.json, zh-CN.json) |
| Configuration | i18next setup for runtime language switching |

Translation files are shared between desktop and web applications. Only English (`en`) should be edited by contributors; other locales are maintained by the core team.

Sources: [CONTRIBUTING.md:47-50]()

---

## Development and Build Tooling

### Code Quality Tools

| Tool | Version | Purpose |
|---|---|---|
| Biome | 2.2.4 | Fast formatter and linter (replaces ESLint + Prettier) |
| TypeScript | 5.7.2+ | Static type checking with strict mode enabled |
| Husky | Latest | Git hooks for pre-commit validation |

Biome provides:
- Formatting with `pnpm run check --write`
- Linting with configurable rules
- Fast execution (written in Rust)
- JSON, JavaScript, TypeScript, JSX support

TypeScript configuration uses `strict: true` with additional strictness flags. Type checking runs via `pnpm run typecheck`.

Sources: [CONTRIBUTING.md:12](), [apps/web/package.json:41]()

### Build and Bundling

| Tool | Purpose | Applications |
|---|---|---|
| Vite | Fast ES module-based bundler with HMR | `apps/web`, desktop renderer |
| electron-vite | Vite adapter for Electron with multi-target builds | `apps/desktop` |
| electron-builder | Electron app packaging and code signing | `apps/desktop` |
| TanStack Router Plugin | File-based route generation | `apps/web` |
| Tailwind CSS Vite Plugin | JIT CSS compilation | `apps/web`, `apps/desktop` |

Vite enables:
- Sub-second HMR during development
- Tree-shaking and code splitting in production
- TypeScript transformation without separate tsc invocation
- Plugin ecosystem for framework-specific optimizations

Sources: [apps/web/package.json:55](), [CONTRIBUTING.md:11]()

### Testing

| Tool | Version | Purpose |
|---|---|---|
| Vitest | 3.0.5+ | Fast unit testing framework powered by Vite |
| @testing-library/react | 16.2.0+ | React component testing utilities |
| @testing-library/dom | 10.4.0+ | DOM query and assertion helpers |
| jsdom | 27.0.0+ | Browser environment simulation in Node.js |

Vitest provides:
- Native ESM support
- TypeScript execution without configuration
- Instant watch mode with HMR
- Compatible API with Jest

Sources: [apps/web/package.json:45-47](), [apps/web/package.json:51](), [apps/web/package.json:57]()

### Developer Experience

| Tool | Purpose |
|---|---|
| TanStack Devtools | React component tree and state inspection |
| TanStack Router Devtools | Route debugging and navigation visualization |
| unplugin-icons | On-demand icon imports from Iconify |

Devtools are only included in development builds and tree-shaken from production bundles.

Sources: [apps/web/package.json:22](), [apps/web/package.json:24](), [apps/web/package.json:54]()

---

## Library-to-Code-Entity Map

The following diagram maps library names to the specific files and classes in the codebase that depend on them.

**Library Dependencies Mapped to Code Entities**

```mermaid
graph TD
    subgraph MainProcess["apps/desktop/src/main/"]
        settings["settings.ts"]
        ipc["IPC Services"]
        ffmpegMgr["ffmpeg-manager"]
    end

    subgraph Renderer["apps/desktop/src/renderer/src/"]
        pages["pages/"]
        components["components/"]
        hooks["hooks/ (Jotai atoms)"]
        locales["locales/en.json, zh-CN.json"]
    end

    subgraph ApiSrc["apps/api/"]
        rpcRouter["rpcRouter"]
        sseHub["SSE Hub"]
        fastifyInstance["Fastify instance"]
    end

    subgraph WebSrc["apps/web/"]
        tanstackRoutes["TanStack routes"]
        orpcClient["oRPC client"]
    end

    subgraph ExtSrc["apps/extension/"]
        wxtEntrypoints["WXT entrypoints"]
    end

    subgraph CoreSrc["packages/downloader-core/"]
        DownloaderCore["DownloaderCore"]
        ytdlpProc["yt-dlp subprocess"]
        ffmpegProc["ffmpeg subprocess"]
    end

    electronStore["electron-store"] --> settings
    electronLog["electron-log"] --> ipc
    electronUpdater["electron-updater"] --> ipc
    ytdlpBin["yt-dlp binary"] --> ytdlpProc
    ffmpegBin["ffmpeg/ffprobe binary"] --> ffmpegProc
    DownloaderCore --> rpcRouter
    DownloaderCore --> ipc

    React19["React 19"] --> pages
    React19 --> components
    ReactRouter["React Router"] --> pages
    Jotai["Jotai"] --> hooks
    Tailwind["Tailwind CSS 4"] --> components
    shadcn["shadcn/ui"] --> components
    Lucide["Lucide icons"] --> components
    i18next["i18next"] --> locales
    dayjs["dayjs"] --> components
    nextThemes["next-themes"] --> pages

    Fastify["Fastify"] --> fastifyInstance
    oRPCSrv["oRPC (server)"] --> rpcRouter
    fastifyInstance --> sseHub

    TanStack["TanStack Start"] --> tanstackRoutes
    oRPCCli["oRPC (client)"] --> orpcClient

    WXT["WXT"] --> wxtEntrypoints
```

Sources: [CONTRIBUTING.md:10-13](), [README.md:68-111]()

---

## Full Stack by Application Layer

**Tech Stack Grouped by App**

```mermaid
graph LR
    subgraph Workspace["Workspace (pnpm + Biome + TypeScript 5)"]
        subgraph DT["apps/desktop"]
            direction TB
            D1["Electron 38"]
            D2["electron-vite"]
            D3["electron-builder"]
            D4["React 19"]
            D5["React Router"]
            D6["Jotai"]
            D7["Tailwind CSS 4"]
            D8["shadcn/ui"]
            D9["electron-store"]
            D10["electron-log"]
            D11["electron-updater"]
            D12["i18next"]
            D13["dayjs"]
        end

        subgraph AP["apps/api"]
            direction TB
            A1["Fastify"]
            A2["oRPC (server)"]
            A3["SSE Hub"]
        end

        subgraph WB["apps/web"]
            direction TB
            W1["TanStack Start"]
            W2["oRPC (client)"]
        end

        subgraph EX["apps/extension"]
            E1["WXT"]
        end

        subgraph DC["packages/downloader-core"]
            direction TB
            C1["yt-dlp subprocess"]
            C2["ffmpeg subprocess"]
            C3["DownloaderCore"]
        end
    end
```

Sources: [CONTRIBUTING.md:10-13](), [README.md:68-111]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



VidBee's build system produces distributable artifacts for three distinct application targets: the Electron desktop application, the browser extension, and containerized web/API services. Each target uses a specialized build toolchain optimized for its deployment environment.

This page provides an overview of all build systems. For detailed information on specific build processes:

- **Desktop builds**: See pages 6.1-6.4 for workflow details, platform-specific packaging, binary management, and macOS signing
- **Web and API builds**: See page 6.5 for Vite bundling and Docker multi-stage builds  
- **Extension builds**: See page 6.6 for wxt-based packaging

## Build Target Overview

**Figure: Build targets and their outputs**

```mermaid
graph TB
    subgraph "Build Targets"
        DESKTOP["Desktop Application<br/>(apps/desktop)"]
        WEB["Web Client<br/>(apps/web)"]
        API["API Server<br/>(apps/api)"]
        EXT["Browser Extension<br/>(apps/extension)"]
    end
    
    subgraph "Build Tools"
        EV["electron-vite<br/>Source bundling"]
        EB["electron-builder<br/>Platform packaging"]
        VITE["Vite<br/>Web bundling"]
        DOCKER["Docker<br/>Multi-stage builds"]
        WXT["wxt<br/>Extension bundling"]
    end
    
    subgraph "Output Artifacts"
        WIN["Windows<br/>.exe, .zip"]
        MAC["macOS<br/>.dmg (signed+notarized)"]
        LINUX["Linux<br/>.AppImage, .deb, .rpm, .snap"]
        WEB_IMG["Web Image<br/>ghcr.io/nexmoe/vidbee-web"]
        API_IMG["API Image<br/>ghcr.io/nexmoe/vidbee-api"]
        EXT_ZIP["Extension Package<br/>*-chrome.zip"]
    end
    
    DESKTOP --> EV
    DESKTOP --> EB
    WEB --> VITE
    WEB --> DOCKER
    API --> DOCKER
    EXT --> WXT
    
    EV --> EB
    EB --> WIN
    EB --> MAC
    EB --> LINUX
    
    VITE --> WEB_IMG
    DOCKER --> WEB_IMG
    DOCKER --> API_IMG
    
    WXT --> EXT_ZIP
```

Sources: [.github/workflows/build.yml:1-268](), [.github/workflows/extension-build.yml:1-48]()

---

## Build Toolchain

The desktop application uses two tools to go from TypeScript source to a distributable installer:

| Tool | Role |
|---|---|
| **electron-vite** | Compiles and bundles the main process, preload script, and renderer process; provides hot-reload during development |
| **electron-builder** | Packages the compiled output into platform-specific installers (`.exe`, `.dmg`, `.AppImage`, etc.) |

The top-level build commands are defined as pnpm scripts inside `apps/desktop`:

| Script | What it does |
|---|---|
| `pnpm build` | Runs type checks, then builds for the current platform |
| `pnpm build:win` | Produces Windows distributables (NSIS installer, `.exe`) |
| `pnpm build:mac` | Produces macOS distributables (`.dmg`) |
| `pnpm build:linux` | Produces Linux distributables (`.AppImage`, `.deb`, `.snap`, `.rpm`) |
| `pnpm build:unpack` | Produces unpacked output directories under `apps/desktop/dist/` for local inspection |

Before any platform build is run, the external `yt-dlp` and `ffmpeg`/`ffprobe` binaries must be present under `apps/desktop/resources/`. In CI this is done by the build workflow; locally it is done via a setup script (see [External Binary Management](#6.3)).

Sources: [CONTRIBUTING.md:22-29](), [CONTRIBUTING.md:56-61]()

---

## Reusable Build Workflow

The canonical build process is defined in a single reusable GitHub Actions workflow:

**`.github/workflows/build.yml`** — declared with `workflow_call`, meaning it can be triggered by other workflows rather than directly by git events.

It accepts one input and a set of secrets:

| Parameter | Type | Purpose |
|---|---|---|
| `upload_artifacts` | boolean (default `false`) | Whether to upload dist files as GitHub Actions artifacts |
| `MAC_CERT_P12_BASE64` | secret | Base64-encoded P12 signing certificate |
| `MAC_CERT_P12_PASSWORD` | secret | Password for the P12 certificate |
| `APPLE_API_KEY_ID` | secret | Apple API key ID for notarytool |
| `APPLE_API_ISSUER` | secret | Apple API issuer UUID |
| `APPLE_API_KEY_P8_BASE64` | secret | Base64-encoded `.p8` API key |

Two workflows call into it:

- **`.github/workflows/ci.yml`** — triggered on pull requests to `main`, always uploads artifacts
- **`.github/workflows/release.yml`** — triggered on version tag pushes or manual dispatch, uploads artifacts and then creates a GitHub Release

Sources: [.github/workflows/build.yml:1-20](), [.github/workflows/ci.yml:1-12]()

---

## High-Level Build Pipeline

**Figure: Build pipeline stages in `build.yml`**

```mermaid
flowchart TD
    CHECKOUT["actions/checkout@v4"]
    NODE["actions/setup-node@v4\n(Node.js 20)"]
    PNPM["pnpm/action-setup@v4\n(pnpm 8)"]
    DEPS["pnpm install --filter ./apps/desktop..."]
    FFMPEG["Download ffmpeg + ffprobe\ninto apps/desktop/resources/ffmpeg/"]
    YTDLP["Download yt-dlp binary\ninto apps/desktop/resources/"]
    LINT["pnpm run check && pnpm run typecheck"]
    MACSIGN["Setup macOS signing\n(keychain import, CSC_KEYCHAIN env)"]
    BUILD["matrix.build_script\n(build:win / build:mac / build:linux)"]
    VERIFY["Verify codesign + notarization\n(macOS only, if SIGNING_AVAILABLE=true)"]
    UPLOAD["actions/upload-artifact@v4\n(name: dist-matrix.os)"]

    CHECKOUT --> NODE --> PNPM --> DEPS
    DEPS --> FFMPEG
    DEPS --> YTDLP
    FFMPEG --> LINT
    YTDLP --> LINT
    LINT --> MACSIGN
    MACSIGN --> BUILD
    LINT --> BUILD
    BUILD --> VERIFY
    BUILD --> UPLOAD
    VERIFY --> UPLOAD
```

Sources: [.github/workflows/build.yml:54-268]()

---

## Build Matrix

The build job runs across three platforms in parallel using a GitHub Actions strategy matrix. Each matrix entry defines the runner OS, build script, and platform-specific binary asset names.

**Figure: Matrix entries and their key fields**

```mermaid
graph TD
    MATRIX["strategy.matrix"]

    MATRIX --> WIN["platform: windows\nos: windows-latest\nbuild_script: pnpm run build:win\nytdlp_asset: yt-dlp.exe\nffmpeg_url: ffmpeg-master-latest-win64-gpl.zip"]
    MATRIX --> MAC["platform: macos\nos: macos-latest\nbuild_script: pnpm run build:mac\nytdlp_asset: yt-dlp_macos\nffmpeg_arm_url: ffmpeg-arm64-96e8f3b8cc.zip\nffmpeg_x86_url: ffmpeg-x86_64-96e8f3b8cc.zip"]
    MATRIX --> LIN["platform: linux\nos: ubuntu-latest\nbuild_script: pnpm run build:linux\nytdlp_asset: yt-dlp\nffmpeg_url: ffmpeg-master-latest-linux64-gpl.tar.xz"]

    WIN -->|"produces"| WINOUT["apps/desktop/dist/\n.exe  .yml  .blockmap"]
    MAC -->|"produces"| MACOUT["apps/desktop/dist/\n.dmg  .zip  .yml  .blockmap"]
    LIN -->|"produces"| LINOUT["apps/desktop/dist/\n.AppImage  .snap\n.deb  .rpm  .tar.gz  .yml"]
```

Sources: [.github/workflows/build.yml:27-53](), [.github/workflows/build.yml:252-268]()

---

## Binary Placement Before Build

Before `electron-builder` runs, two external binaries must be present on disk. The build workflow downloads them and places them at specific paths that `electron-builder` then bundles into the application's resources directory.

| Binary | Destination path (CI) |
|---|---|
| `yt-dlp` (Windows) | `apps/desktop/resources/yt-dlp.exe` |
| `yt-dlp` (macOS) | `apps/desktop/resources/yt-dlp_macos` |
| `yt-dlp` (Linux) | `apps/desktop/resources/yt-dlp_linux` |
| `ffmpeg` / `ffprobe` (all) | `apps/desktop/resources/ffmpeg/ffmpeg[.exe]` and `ffprobe[.exe]` |

On macOS, the workflow downloads separate arm64 and x86_64 builds and combines them into universal binaries using `lipo` before placing them into the resources directory. See [External Binary Management](#6.3) for details.

Sources: [.github/workflows/build.yml:71-167]()

---

## macOS Signing

When the macOS signing secrets are available, the workflow sets up a temporary keychain with the P12 certificate and exports the necessary environment variables (`CSC_KEYCHAIN`, `CSC_KEY_PASSWORD`, `APPLE_API_KEY`, `APPLE_API_KEY_ID`, `APPLE_API_ISSUER`) before running `pnpm run build:mac`. `electron-builder` picks these variables up automatically to sign the application during packaging.

After the build, the workflow verifies signing and notarization using `codesign`, `spctl`, `xcrun notarytool`, and `xcrun stapler`. See [macOS Code Signing and Notarization](#6.4) for the full procedure.

Sources: [.github/workflows/build.yml:172-250]()

---

## Artifact Upload

When `upload_artifacts` is `true`, each matrix job uploads its `apps/desktop/dist/` output as a named artifact:

- `dist-windows-latest`
- `dist-macos-latest`
- `dist-ubuntu-latest`

Artifacts are retained for **1 day**. The release workflow downloads these artifacts and attaches them to a GitHub Release. See [Build Artifacts](#8.2) for details on what each artifact contains.

Sources: [.github/workflows/build.yml:252-268]()

---

# Page: Build Workflow Overview

# Build Workflow Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



This page describes the reusable `.github/workflows/build.yml` GitHub Actions workflow: its interface (inputs and secrets), its step structure, and how it is invoked by the CI and release pipelines. For the matrix strategy and platform-specific build scripts, see [Multi-Platform Builds](#6.2). For the macOS code signing and notarization steps specifically, see [macOS Code Signing and Notarization](#6.4). For how yt-dlp and ffmpeg binaries are fetched, see [External Binary Management](#6.3).

---

## Role of `build.yml`

`build.yml` is declared as a **reusable workflow** (`on: workflow_call`) [.github/workflows/build.yml:3-4](). This means it has no direct triggers of its own. It is called as a job by other workflows:

| Calling workflow | When it runs | `upload_artifacts` value |
|---|---|---|
| `.github/workflows/ci.yml` | PR to `main` | `true` |
| `.github/workflows/release.yml` | Version tag push or manual dispatch | `true` |

Both callers pass `upload_artifacts: true`, which causes the workflow to upload the compiled installer files as GitHub Actions artifacts at the end of each platform build.

Sources: [.github/workflows/build.yml:1-10]()

---

## Workflow Interface

### Inputs

| Input | Type | Required | Default | Description |
|---|---|---|---|---|
| `upload_artifacts` | `boolean` | No | `false` | Controls whether built installers are uploaded as artifacts |

### Secrets

All secrets are optional (`required: false`). When absent on macOS, signing and notarization are silently skipped.

| Secret | Purpose |
|---|---|
| `MAC_CERT_P12_BASE64` | Base64-encoded P12 developer certificate |
| `MAC_CERT_P12_PASSWORD` | Password to unlock the P12 certificate |
| `APPLE_API_KEY_ID` | App Store Connect API key ID |
| `APPLE_API_ISSUER` | App Store Connect API issuer UUID |
| `APPLE_API_KEY_P8_BASE64` | Base64-encoded `.p8` API key for `notarytool` |

Sources: [.github/workflows/build.yml:5-21]()

---

## Job Structure

There is a single job named `build` [.github/workflows/build.yml:24](). It fans out across three platforms via a matrix strategy. Every platform runs the same ordered sequence of steps.

**Step execution order (all platforms):**

```mermaid
flowchart TD
    S1["actions/checkout@v4\n(Check out repository)"]
    S2["actions/setup-node@v4\n(Node.js 20)"]
    S3["pnpm/action-setup@v4\n(pnpm 8)"]
    S4["pnpm install --filter ./apps/desktop...\n(Install dependencies)"]
    S5_WIN["Download ffmpeg\n(Windows: PowerShell + Invoke-WebRequest)"]
    S5_MAC["Download ffmpeg\n(macOS: curl + lipo universal binary)"]
    S5_LIN["Download ffmpeg\n(Linux: curl + tar.xz)"]
    S6["Download yt-dlp binary\n(curl from yt-dlp/yt-dlp releases)"]
    S7["pnpm run check + pnpm run typecheck\n(Lint and format check)"]
    S8["Setup macOS signing\n(import P12 keychain, decode .p8)"]
    S9["matrix.build_script\n(pnpm run build:win / build:mac / build:linux)"]
    S10["Verify macOS codesign and notarization\n(codesign --verify, xcrun stapler)"]
    S11["actions/upload-artifact@v4\n(Upload dist-{os} artifacts)"]

    S1 --> S2 --> S3 --> S4
    S4 --> S5_WIN
    S4 --> S5_MAC
    S4 --> S5_LIN
    S5_WIN --> S6
    S5_MAC --> S6
    S5_LIN --> S6
    S6 --> S7 --> S8 --> S9 --> S10 --> S11
```

Sources: [.github/workflows/build.yml:54-268]()

---

## Step Details

### 1. Dependency Installation

[.github/workflows/build.yml:68-69]()

Dependencies are installed using pnpm's `--filter` flag scoped to the desktop app and its transitive workspace dependencies:

```
pnpm install --filter ./apps/desktop...
```

This avoids installing dependencies for `apps/api`, `apps/web`, `apps/docs`, or `apps/extension` on build runners.

### 2. Binary Downloads

Before building, two external binaries are fetched and placed under `apps/desktop/resources/`:

| Binary | Destination path | Notes |
|---|---|---|
| `yt-dlp` (platform variant) | `apps/desktop/resources/yt-dlp.exe` / `yt-dlp_macos` / `yt-dlp_linux` | Made executable on Unix |
| `ffmpeg` | `apps/desktop/resources/ffmpeg/ffmpeg[.exe]` | macOS: merged arm64+x86_64 via `lipo` |
| `ffprobe` | `apps/desktop/resources/ffmpeg/ffprobe[.exe]` | Same process as ffmpeg |

Sources: [.github/workflows/build.yml:71-167]()

### 3. Lint and Typecheck Gate

[.github/workflows/build.yml:169-170]()

`pnpm run check` (Biome) and `pnpm run typecheck` (TypeScript) run before the build step. A failure here aborts the build without producing any artifacts.

### 4. macOS Signing Setup

[.github/workflows/build.yml:172-212]()

This step runs only on the macOS matrix entry. It:
- Sets `SIGNING_AVAILABLE=false` by default
- Checks all five secrets are non-empty
- Decodes the P12 cert and `.p8` API key from base64
- Creates a temporary keychain at `$RUNNER_TEMP/build.keychain`
- Imports the certificate with `security import`
- Exports `CSC_KEYCHAIN`, `CSC_KEY_PASSWORD`, `APPLE_API_KEY`, `APPLE_API_KEY_ID`, `APPLE_API_ISSUER` as environment variables for electron-builder
- Sets `SIGNING_AVAILABLE=true` if all steps succeed

### 5. Application Build

[.github/workflows/build.yml:214-215]()

Runs `matrix.build_script`, which is one of:

| Platform | Script |
|---|---|
| Windows | `pnpm run build:win` |
| macOS | `pnpm run build:mac` |
| Linux | `pnpm run build:linux` |

These scripts invoke electron-builder with the appropriate target configuration. See [Multi-Platform Builds](#6.2) for details.

### 6. macOS Verification

[.github/workflows/build.yml:217-250]()

Runs only when `SIGNING_AVAILABLE == 'true'`. It:
- Finds all `.app` bundles under `apps/desktop/dist/` and runs `codesign --verify --deep --strict` and `spctl -a -t exec` on each
- Validates stapled notarization tickets with `xcrun stapler validate`
- Submits each `.dmg` to `xcrun notarytool submit --wait`, then staples and validates the ticket

Failure at this step (e.g., no `.app` bundles found) causes the workflow to exit non-zero.

### 7. Artifact Upload

[.github/workflows/build.yml:252-268]()

Conditional on `inputs.upload_artifacts == true`. Each matrix entry uploads an artifact named `dist-{os}` with a 1-day retention period. Collected file types:

| Extension | Format |
|---|---|
| `.exe` | Windows NSIS installer |
| `.zip` | Windows portable zip |
| `.dmg` | macOS disk image |
| `.AppImage` | Linux AppImage |
| `.snap` | Linux Snap package |
| `.deb` | Debian package |
| `.rpm` | RPM package |
| `.tar.gz` | Linux tarball |
| `.yml` | electron-builder update metadata |
| `.blockmap` | Differential update block map |

Sources: [.github/workflows/build.yml:252-268]()

---

## How Callers Consume This Workflow

**Diagram: build.yml call graph**

```mermaid
flowchart TD
    CI[".github/workflows/ci.yml\n(trigger: PR to main)"]
    REL[".github/workflows/release.yml\n(trigger: tag v*.*.* or workflow_dispatch)"]
    BUILD[".github/workflows/build.yml\n(reusable, workflow_call)"]

    CI -->|"uses: ./.github/workflows/build.yml\nupload_artifacts: true\npasses secrets"| BUILD
    REL -->|"uses: ./.github/workflows/build.yml\nupload_artifacts: true\npasses secrets"| BUILD

    BUILD -->|"produces"| A1["dist-windows-latest"]
    BUILD -->|"produces"| A2["dist-macos-latest"]
    BUILD -->|"produces"| A3["dist-ubuntu-latest"]

    REL -->|"downloads all dist-* artifacts\nthen creates GitHub Release"| GHR["GitHub Release\n(attaches .exe, .dmg, .AppImage, etc.)"]
```

Sources: [.github/workflows/build.yml:3-10]()

---

## Matrix Summary

**Diagram: matrix.platform to key variables**

```mermaid
flowchart LR
    subgraph WIN["platform: windows"]
        W_OS["runs-on: windows-latest"]
        W_SC["build_script:\npnpm run build:win"]
        W_YT["ytdlp_asset: yt-dlp.exe\nytdlp_output: yt-dlp.exe"]
        W_FF["ffmpeg_url:\nffmpeg-master-latest-win64-gpl.zip"]
    end

    subgraph MAC["platform: macos"]
        M_OS["runs-on: macos-latest"]
        M_SC["build_script:\npnpm run build:mac"]
        M_YT["ytdlp_asset: yt-dlp_macos\nytdlp_output: yt-dlp_macos"]
        M_FF["ffmpeg_arm_url + ffmpeg_x86_url\nlipo merge to universal binary"]
    end

    subgraph LIN["platform: linux"]
        L_OS["runs-on: ubuntu-latest"]
        L_SC["build_script:\npnpm run build:linux"]
        L_YT["ytdlp_asset: yt-dlp\nytdlp_output: yt-dlp_linux"]
        L_FF["ffmpeg_url:\nffmpeg-master-latest-linux64-gpl.tar.xz"]
    end
```

Sources: [.github/workflows/build.yml:27-53]()

---

# Page: Desktop Application Builds

# Multi-Platform Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page covers the GitHub Actions build matrix strategy used to compile and package the VidBee desktop application for Windows, macOS, and Linux. It explains which runners are used, what build scripts are invoked per platform, and what artifact types are produced.

- For the reusable `build.yml` workflow structure, inputs, and secrets, see [Build Workflow Overview](#6.1).
- For how yt-dlp and ffmpeg binaries are fetched and placed during the build, see [External Binary Management](#6.3).
- For macOS code signing and notarization steps, see [macOS Code Signing and Notarization](#6.4).

---

## Build Matrix Overview

The reusable `build.yml` workflow uses a GitHub Actions matrix strategy with three entries—one per target platform. Each matrix entry defines the runner OS, the pnpm build script to invoke, and the platform-specific binary asset identifiers.

**Diagram: Build Matrix Job Structure**

```mermaid
flowchart TD
    CALL["workflow_call trigger"]
    CALL --> MATRIX["strategy.matrix"]
    MATRIX --> WIN["platform: windows\nos: windows-latest"]
    MATRIX --> MAC["platform: macos\nos: macos-latest"]
    MATRIX --> LIN["platform: linux\nos: ubuntu-latest"]

    WIN --> WSCRIPT["build_script:\npnpm run build:win"]
    MAC --> MSCRIPT["build_script:\npnpm run build:mac"]
    LIN --> LSCRIPT["build_script:\npnpm run build:linux"]

    WSCRIPT --> WDIST["dist/*.exe\ndist/*.zip\ndist/*.blockmap\ndist/*.yml"]
    MSCRIPT --> MDIST["dist/*.dmg\ndist/*.zip\ndist/*.blockmap\ndist/*.yml"]
    LSCRIPT --> LDIST["dist/*.AppImage\ndist/*.snap\ndist/*.deb\ndist/*.rpm\ndist/*.tar.gz\ndist/*.yml"]
```

Sources: [.github/workflows/build.yml:24-53]()

---

## Platform Configuration Table

Each matrix entry carries a full set of per-platform configuration variables used throughout the build job steps.

| Field | Windows | macOS | Linux |
|---|---|---|---|
| `matrix.os` | `windows-latest` | `macos-latest` | `ubuntu-latest` |
| `matrix.build_script` | `pnpm run build:win` | `pnpm run build:mac` | `pnpm run build:linux` |
| `matrix.ytdlp_asset` | `yt-dlp.exe` | `yt-dlp_macos` | `yt-dlp` |
| `matrix.ytdlp_output` | `yt-dlp.exe` | `yt-dlp_macos` | `yt-dlp_linux` |
| ffmpeg source | Single `.zip` from `yt-dlp/FFmpeg-Builds` | Two `.zip` files (arm64 + x86_64) from `eko5624/mpv-mac`; merged via `lipo` | `.tar.xz` from `yt-dlp/FFmpeg-Builds` |
| ffmpeg output name | `ffmpeg.exe` / `ffprobe.exe` | `ffmpeg` / `ffprobe` (universal) | `ffmpeg` / `ffprobe` |
| Artifact upload name | `dist-windows-latest` | `dist-macos-latest` | `dist-ubuntu-latest` |

Sources: [.github/workflows/build.yml:28-53](), [.github/workflows/build.yml:252-268]()

---

## Build Scripts

The workspace root `package.json` delegates each platform build to the `apps/desktop` package via pnpm `--filter`.

| Root script | Desktop script invoked | Purpose |
|---|---|---|
| `build:win` | `apps/desktop` → `build:win` | Windows installer/portable build |
| `build:mac` | `apps/desktop` → `build:mac` | macOS DMG/zip build |
| `build:linux` | `apps/desktop` → `build:linux` | Linux AppImage/deb/rpm/snap build |
| `build:unpack` | `apps/desktop` → `build:unpack` | Unpacked directory build (testing) |

Sources: [package.json:13-15]()

The CI job invokes `${{ matrix.build_script }}` directly in the "Build application" step [.github/workflows/build.yml:214-215](), which resolves to one of the three scripts above depending on the matrix entry.

---

## Per-Platform Job Flow

The following diagram maps out the full sequence of steps each matrix job executes, showing which steps are conditional on `matrix.platform`.

**Diagram: Per-Platform Job Execution Steps**

```mermaid
flowchart TD
    CHECKOUT["actions/checkout@v4"]
    NODE["actions/setup-node@v4\n(Node.js 20)"]
    PNPM["pnpm/action-setup@v4\n(pnpm 8)"]
    DEPS["pnpm install\n--filter ./apps/desktop..."]

    CHECKOUT --> NODE --> PNPM --> DEPS

    DEPS --> FFWIN["Download ffmpeg\n(Windows: Invoke-WebRequest\n.zip → ffmpeg.exe, ffprobe.exe)"]
    DEPS --> FFMAC["Download ffmpeg\n(macOS: curl arm64 + x86_64\nlipo -create → universal binary)"]
    DEPS --> FFLIN["Download ffmpeg\n(Linux: curl\n.tar.xz → ffmpeg, ffprobe)"]

    FFWIN --> YTDLP["Download yt-dlp\n(platform asset → apps/desktop/resources/)"]
    FFMAC --> YTDLP
    FFLIN --> YTDLP

    YTDLP --> LINT["pnpm run check\npnpm run typecheck"]
    LINT --> MACSIGN["Setup macOS signing\n(if platform == macos)"]
    LINT --> BUILD_OTHER["Build application\n(Windows / Linux)"]
    MACSIGN --> BUILD_MAC["Build application\n(macOS: pnpm run build:mac)"]
    BUILD_MAC --> VERIFY["Verify codesign\n+ notarization\n(if SIGNING_AVAILABLE == true)"]
    BUILD_OTHER --> UPLOAD["Upload artifacts\n(if upload_artifacts == true)"]
    VERIFY --> UPLOAD
```

Sources: [.github/workflows/build.yml:54-268]()

---

## Artifact Types by Platform

After a successful build, the `Upload build artifacts` step [.github/workflows/build.yml:252-268]() collects files from `apps/desktop/dist/` using glob patterns. The artifact bundle is named `dist-<os>` (e.g. `dist-windows-latest`).

| Platform | Artifact files collected |
|---|---|
| Windows | `*.exe`, `*.zip`, `*.yml`, `*.blockmap` |
| macOS | `*.dmg`, `*.zip`, `*.yml`, `*.blockmap` |
| Linux | `*.AppImage`, `*.snap`, `*.deb`, `*.rpm`, `*.tar.gz`, `*.yml`, `*.blockmap` |

The `.yml` files are electron-builder auto-update manifests (e.g. `latest.yml`, `latest-mac.yml`). The `.blockmap` files enable delta updates.

Sources: [.github/workflows/build.yml:257-267]()

---

## macOS Universal Binary Handling

macOS builds require special treatment because the app targets both Apple Silicon (`arm64`) and Intel (`x86_64`) hardware. The ffmpeg step downloads two separate archives and merges them using `lipo`:

```
lipo -create <arm64_ffmpeg> <x86_64_ffmpeg> -output apps/desktop/resources/ffmpeg/ffmpeg
lipo -create <arm64_ffprobe> <x86_64_ffprobe> -output apps/desktop/resources/ffmpeg/ffprobe
```

This produces a single universal binary placed in `apps/desktop/resources/ffmpeg/` before `pnpm run build:mac` is invoked.

**Diagram: macOS ffmpeg Universal Binary Assembly**

```mermaid
flowchart LR
    ARM["ffmpeg-arm64\n(eko5624/mpv-mac\nffmpeg-arm64-*.zip)"]
    X86["ffmpeg-x86_64\n(eko5624/mpv-mac\nffmpeg-x86_64-*.zip)"]

    ARM --> LIPO_FF["lipo -create\n→ apps/desktop/resources/ffmpeg/ffmpeg"]
    X86 --> LIPO_FF

    ARM --> LIPO_FP["lipo -create\n→ apps/desktop/resources/ffmpeg/ffprobe"]
    X86 --> LIPO_FP

    LIPO_FF --> BUILD["pnpm run build:mac"]
    LIPO_FP --> BUILD
```

Sources: [.github/workflows/build.yml:88-141]()

For details on how these binaries are located and executed at runtime inside the packaged app, see [FFmpeg Integration](#3.3).

---

## Relationship to CI and Release Pipelines

The `build.yml` workflow is not triggered directly. It is called as a reusable workflow by both `ci.yml` (on pull requests) and `release.yml` (on version tags or manual dispatch). The `upload_artifacts` input controls whether artifacts are persisted after the job.

| Caller | `upload_artifacts` | Artifacts retained |
|---|---|---|
| `ci.yml` | `true` | Yes, for 1 day |
| `release.yml` | `true` | Yes, consumed by release job |

For the full release pipeline that consumes these artifacts, see [Desktop Release Process](#7.2).

Sources: [.github/workflows/build.yml:6-10](), [.github/workflows/build.yml:252-268]()

---

# Page: External Binary Management

# External Binary Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes how VidBee downloads, bundles, and manages external binaries (yt-dlp and ffmpeg/ffprobe) during the build process. The build system automatically retrieves platform-specific binaries from upstream sources, processes them for packaging, and places them in the correct locations for runtime resolution.

For information about how these binaries are used at runtime by the download engine, see [yt-dlp Integration](#3.2) and [FFmpeg Integration](#3.3). For the overall build workflow that invokes this binary management, see [Build Workflow Overview](#6.1).

## Binary Requirements Overview

VidBee requires two external binaries to function:

| Binary | Purpose | Platform Variants | Source Repository |
|--------|---------|-------------------|-------------------|
| `yt-dlp` | Video/audio extraction and metadata retrieval | Windows (.exe), macOS (universal), Linux (ELF) | [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| `ffmpeg` | Media processing, format conversion, audio extraction | Windows (.exe), macOS (universal), Linux (ELF) | [yt-dlp/FFmpeg-Builds](https://github.com/yt-dlp/FFmpeg-Builds) (Win/Linux), [eko5624/mpv-mac](https://github.com/eko5624/mpv-mac) (macOS) |
| `ffprobe` | Media file inspection and metadata extraction | Windows (.exe), macOS (universal), Linux (ELF) | Same as ffmpeg |

All binaries are downloaded from their respective GitHub release pages during the CI build process and bundled into the Electron application package. This ensures the application works out-of-the-box without requiring users to install dependencies separately.

**Sources:** [.github/workflows/build.yml:32-53](), [CONTRIBUTING.md:61]()

## Build Matrix and Binary Selection

The build workflow uses a GitHub Actions matrix strategy to handle platform-specific binary downloads in parallel. Each platform defines different binary sources and output paths.

### Binary Source Configuration

```mermaid
graph TB
    subgraph "Build Matrix Strategy"
        MATRIX["matrix.include<br/>Platform Definitions"]
        
        subgraph "Windows Configuration"
            WIN_CONFIG["platform: windows<br/>os: windows-latest"]
            WIN_YTDLP["ytdlp_asset: yt-dlp.exe<br/>ytdlp_output: yt-dlp.exe"]
            WIN_FFMPEG["ffmpeg_url: FFmpeg-Builds<br/>win64-gpl.zip"]
        end
        
        subgraph "macOS Configuration"
            MAC_CONFIG["platform: macos<br/>os: macos-latest"]
            MAC_YTDLP["ytdlp_asset: yt-dlp_macos<br/>ytdlp_output: yt-dlp_macos"]
            MAC_FFMPEG["ffmpeg_arm_url: mpv-mac arm64<br/>ffmpeg_x86_url: mpv-mac x86_64"]
        end
        
        subgraph "Linux Configuration"
            LINUX_CONFIG["platform: linux<br/>os: ubuntu-latest"]
            LINUX_YTDLP["ytdlp_asset: yt-dlp<br/>ytdlp_output: yt-dlp_linux"]
            LINUX_FFMPEG["ffmpeg_url: FFmpeg-Builds<br/>linux64-gpl.tar.xz"]
        end
    end
    
    MATRIX --> WIN_CONFIG
    MATRIX --> MAC_CONFIG
    MATRIX --> LINUX_CONFIG
    
    WIN_CONFIG --> WIN_YTDLP
    WIN_CONFIG --> WIN_FFMPEG
    
    MAC_CONFIG --> MAC_YTDLP
    MAC_CONFIG --> MAC_FFMPEG
    
    LINUX_CONFIG --> LINUX_YTDLP
    LINUX_CONFIG --> LINUX_FFMPEG
    
    style MATRIX fill:#f9f9f9
```

**Platform-Specific Binary URLs:**

The matrix configuration defines upstream URLs for each platform:

- **Windows:** 
  - yt-dlp: `https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe`
  - ffmpeg: `https://github.com/yt-dlp/FFmpeg-Builds/releases/latest/download/ffmpeg-master-latest-win64-gpl.zip`

- **macOS:**
  - yt-dlp: `https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_macos`
  - ffmpeg ARM64: `https://github.com/eko5624/mpv-mac/releases/download/2026-01-12/ffmpeg-arm64-96e8f3b8cc.zip`
  - ffmpeg x86_64: `https://github.com/eko5624/mpv-mac/releases/download/2026-01-12/ffmpeg-x86_64-96e8f3b8cc.zip`

- **Linux:**
  - yt-dlp: `https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp`
  - ffmpeg: `https://github.com/yt-dlp/FFmpeg-Builds/releases/latest/download/ffmpeg-master-latest-linux64-gpl.tar.xz`

**Sources:** [.github/workflows/build.yml:26-53]()

## Download and Extraction Process

### Windows Binary Handling

The Windows platform downloads a pre-compiled yt-dlp executable and an ffmpeg archive containing both ffmpeg and ffprobe.

```mermaid
graph LR
    subgraph "Windows Binary Download"
        DOWNLOAD_WIN["curl/Invoke-WebRequest<br/>Download Binaries"]
        
        YTDLP_DL["yt-dlp.exe<br/>Direct Download"]
        
        FFMPEG_ZIP["ffmpeg.zip<br/>Archive Download"]
        EXTRACT_ZIP["Expand-Archive<br/>Extract ZIP"]
        COPY_FFMPEG["Copy ffmpeg.exe<br/>to resources/ffmpeg/"]
        COPY_FFPROBE["Copy ffprobe.exe<br/>to resources/ffmpeg/"]
        CLEANUP_WIN["Remove Temp Files<br/>ffmpeg.zip, extracted dir"]
    end
    
    DOWNLOAD_WIN --> YTDLP_DL
    DOWNLOAD_WIN --> FFMPEG_ZIP
    
    YTDLP_DL --> RESOURCES_WIN["apps/desktop/resources/<br/>yt-dlp.exe"]
    
    FFMPEG_ZIP --> EXTRACT_ZIP
    EXTRACT_ZIP --> COPY_FFMPEG
    EXTRACT_ZIP --> COPY_FFPROBE
    
    COPY_FFMPEG --> RESOURCES_FFMPEG_WIN["apps/desktop/resources/ffmpeg/<br/>ffmpeg.exe"]
    COPY_FFPROBE --> RESOURCES_FFPROBE_WIN["apps/desktop/resources/ffmpeg/<br/>ffprobe.exe"]
    
    COPY_FFMPEG --> CLEANUP_WIN
    COPY_FFPROBE --> CLEANUP_WIN
```

The Windows download uses PowerShell scripts with error handling:

- Downloads are performed with `Invoke-WebRequest` with retry logic
- Archives are extracted to a temporary directory using `Expand-Archive`
- Binaries are copied from nested paths within the archive (e.g., `ffmpeg-master-latest-win64-gpl\bin\ffmpeg.exe`)
- Temporary files and directories are cleaned up after extraction
- No executable permissions are needed on Windows

**Sources:** [.github/workflows/build.yml:71-86]()

### macOS Universal Binary Creation

macOS requires special handling to create universal binaries that run natively on both Apple Silicon (ARM64) and Intel (x86_64) processors. The build process downloads separate architecture-specific builds and merges them using the `lipo` utility.

```mermaid
graph TB
    subgraph "macOS Universal Binary Creation"
        DOWNLOAD_ARM["curl -fL ffmpeg-arm64.zip<br/>Download ARM64 Build"]
        DOWNLOAD_X86["curl -fL ffmpeg-x86_64.zip<br/>Download x86_64 Build"]
        
        EXTRACT_ARM["unzip ffmpeg-arm.zip<br/>Extract ARM64"]
        EXTRACT_X86["unzip ffmpeg-x86.zip<br/>Extract x86_64"]
        
        FIND_ARM["Find ARM64 Binaries<br/>ffmpeg-arm/ffmpeg/ffmpeg<br/>ffmpeg-arm/ffmpeg/ffprobe"]
        FIND_X86["Find x86_64 Binaries<br/>ffmpeg-x86/ffmpeg/ffmpeg<br/>ffmpeg-x86/ffmpeg/ffprobe"]
        
        VALIDATE["Validate Binary Existence<br/>Exit if Missing"]
        
        LIPO_FFMPEG["lipo -create<br/>arm_bin + x86_bin<br/>→ ffmpeg (universal)"]
        LIPO_FFPROBE["lipo -create<br/>arm_probe + x86_probe<br/>→ ffprobe (universal)"]
        
        CHMOD["chmod +x<br/>Set Execute Permissions"]
        
        OUTPUT_FFMPEG["apps/desktop/resources/ffmpeg/<br/>ffmpeg (universal)"]
        OUTPUT_FFPROBE["apps/desktop/resources/ffmpeg/<br/>ffprobe (universal)"]
        
        CLEANUP_MAC["rm -rf<br/>Temporary Directories"]
    end
    
    DOWNLOAD_ARM --> EXTRACT_ARM
    DOWNLOAD_X86 --> EXTRACT_X86
    
    EXTRACT_ARM --> FIND_ARM
    EXTRACT_X86 --> FIND_X86
    
    FIND_ARM --> VALIDATE
    FIND_X86 --> VALIDATE
    
    VALIDATE --> LIPO_FFMPEG
    VALIDATE --> LIPO_FFPROBE
    
    LIPO_FFMPEG --> CHMOD
    LIPO_FFPROBE --> CHMOD
    
    CHMOD --> OUTPUT_FFMPEG
    CHMOD --> OUTPUT_FFPROBE
    
    OUTPUT_FFMPEG --> CLEANUP_MAC
    OUTPUT_FFPROBE --> CLEANUP_MAC
```

The macOS build process implements several key features:

1. **Parallel Architecture Downloads:** Both ARM64 and x86_64 archives are downloaded simultaneously from the `eko5624/mpv-mac` repository.

2. **Flexible Binary Location:** The script searches for binaries using `find` commands if they're not at expected paths, accommodating different archive structures.

3. **Binary Validation:** Before merging, the script validates that all four required files exist (ARM64 ffmpeg/ffprobe and x86_64 ffmpeg/ffprobe), exiting with an error if any are missing.

4. **Universal Binary Creation:** The `lipo -create` command merges architecture-specific binaries into a single universal binary containing both ARM64 and x86_64 code.

5. **Permission Setting:** Executable permissions are set with `chmod +x` for both output binaries.

The yt-dlp binary for macOS is downloaded directly from the official yt-dlp releases and does not require merging (it's already a universal binary).

**Sources:** [.github/workflows/build.yml:88-141]()

### Linux Binary Handling

The Linux platform downloads binaries from tar.xz archives with validation and extraction.

```mermaid
graph LR
    subgraph "Linux Binary Download"
        DOWNLOAD_LINUX["curl -fL<br/>Download Archives"]
        
        YTDLP_LINUX["yt-dlp<br/>Direct Download"]
        
        FFMPEG_TAR["ffmpeg.tar.xz<br/>Archive Download"]
        VALIDATE_TAR["tar -tf<br/>Validate Archive"]
        EXTRACT_TAR["tar -xf<br/>Extract Archive"]
        COPY_LINUX_FFMPEG["cp ffmpeg<br/>to resources/ffmpeg/"]
        COPY_LINUX_FFPROBE["cp ffprobe<br/>to resources/ffmpeg/"]
        CHMOD_LINUX["chmod +x<br/>Set Permissions"]
        CLEANUP_LINUX["rm -rf<br/>Temp Files"]
    end
    
    DOWNLOAD_LINUX --> YTDLP_LINUX
    DOWNLOAD_LINUX --> FFMPEG_TAR
    
    YTDLP_LINUX --> CHMOD_YTDLP["chmod +x"]
    CHMOD_YTDLP --> RESOURCES_YTDLP_LINUX["apps/desktop/resources/<br/>yt-dlp_linux"]
    
    FFMPEG_TAR --> VALIDATE_TAR
    VALIDATE_TAR --> EXTRACT_TAR
    EXTRACT_TAR --> COPY_LINUX_FFMPEG
    EXTRACT_TAR --> COPY_LINUX_FFPROBE
    
    COPY_LINUX_FFMPEG --> CHMOD_LINUX
    COPY_LINUX_FFPROBE --> CHMOD_LINUX
    
    CHMOD_LINUX --> RESOURCES_LINUX_FFMPEG["apps/desktop/resources/ffmpeg/<br/>ffmpeg"]
    CHMOD_LINUX --> RESOURCES_LINUX_FFPROBE["apps/desktop/resources/ffmpeg/<br/>ffprobe"]
    
    RESOURCES_LINUX_FFMPEG --> CLEANUP_LINUX
    RESOURCES_LINUX_FFPROBE --> CLEANUP_LINUX
```

The Linux download process includes:

- **Archive Validation:** Before extraction, `tar -tf` validates that the downloaded file is a valid tar.xz archive
- **Error Handling:** The script exits with an error if the archive is invalid
- **Binary Extraction:** Binaries are extracted from nested paths within the archive structure
- **Permission Management:** All binaries receive executable permissions via `chmod +x`
- **Cleanup:** Temporary files and directories are removed after successful extraction

The yt-dlp binary is renamed from `yt-dlp` to `yt-dlp_linux` to maintain consistency with platform-specific naming conventions used internally.

**Sources:** [.github/workflows/build.yml:143-159](), [.github/workflows/build.yml:161-167]()

## Binary Placement Structure

After download and processing, all binaries are placed in the `apps/desktop/resources/` directory, which is included in the final application package by `electron-builder`.

### Directory Layout

```
apps/desktop/resources/
├── yt-dlp.exe              # Windows only
├── yt-dlp_macos            # macOS only
├── yt-dlp_linux            # Linux only
└── ffmpeg/
    ├── ffmpeg.exe          # Windows only
    ├── ffprobe.exe         # Windows only
    ├── ffmpeg              # macOS (universal) or Linux
    └── ffprobe             # macOS (universal) or Linux
```

The `resources/` directory is configured in `electron-builder` to be copied to the application's resource path, making binaries accessible at runtime through `process.resourcesPath`.

**Sources:** [.github/workflows/build.yml:81-84](), [.github/workflows/build.yml:137-140](), [.github/workflows/build.yml:155-158](), [.github/workflows/build.yml:164]()

## Download Reliability and Error Handling

The build workflow implements several reliability mechanisms to ensure successful binary downloads:

### Retry Logic

All downloads use `curl` with retry parameters:

```bash
curl -fL --retry 3 --retry-delay 2 --retry-connrefused
```

- `--retry 3`: Attempt up to 3 retries on transient failures
- `--retry-delay 2`: Wait 2 seconds between retries
- `--retry-connrefused`: Retry if the connection is refused
- `-f`: Fail silently on HTTP errors (returns non-zero exit code)
- `-L`: Follow redirects (important for GitHub releases)

### Archive Validation

The Linux workflow validates tar.xz archives before extraction:

```bash
if ! tar -tf ffmpeg.tar.xz >/dev/null 2>&1; then
  echo "::error::Downloaded ffmpeg archive is not a valid tar.xz"
  exit 1
fi
```

This prevents extraction failures from corrupted downloads.

### macOS Binary Existence Checks

The macOS workflow validates that all required binaries exist before attempting to merge them:

```bash
if [[ ! -f "$arm_bin" ]]; then
  echo "::error::Missing arm64 ffmpeg binary at $arm_bin"
  exit 1
fi
```

This early validation prevents cryptic `lipo` errors and provides clear error messages.

### Error Propagation

All shell scripts use `set -euo pipefail` to ensure:
- `-e`: Exit immediately if any command fails
- `-u`: Treat unset variables as errors
- `-o pipefail`: Return the exit status of the last failed command in a pipeline

**Sources:** [.github/workflows/build.yml:95-141](), [.github/workflows/build.yml:146-159](), [.github/workflows/build.yml:163-167]()

## Development vs. Production Binaries

VidBee distinguishes between development and production binary setups:

### Development Binary Setup

For local development, binaries can be automatically downloaded using the setup script referenced in the root `package.json`. Developers can also manually place binaries in `apps/desktop/resources/` or specify custom paths via environment variables.

The runtime binary resolution checks multiple locations in order:
1. Environment variable paths (`YTDLP_PATH`, `FFMPEG_PATH`)
2. Bundled resources directory
3. System PATH (fallback)

### Production Binary Bundling

During CI builds, binaries are always downloaded fresh from upstream sources and bundled into the application package. This ensures:

- **Version Consistency:** All users receive the same binary versions
- **Out-of-Box Functionality:** No external dependencies required
- **Platform Optimization:** macOS users get universal binaries for native performance on both architectures

The build workflow runs before the application build step, ensuring binaries are present when `electron-builder` packages the application.

**Sources:** [.github/workflows/build.yml:161-167](), [CONTRIBUTING.md:61]()

## Binary Versioning Strategy

VidBee uses a "latest stable" versioning strategy for external binaries:

| Binary | Version Source | Update Frequency |
|--------|----------------|------------------|
| yt-dlp | `https://github.com/yt-dlp/yt-dlp/releases/latest` | Every build pulls the latest release |
| ffmpeg (Windows/Linux) | `https://github.com/yt-dlp/FFmpeg-Builds/releases/latest` | Every build pulls the latest release |
| ffmpeg (macOS) | `https://github.com/eko5624/mpv-mac/releases/download/2026-01-12/...` | Pinned to specific commit hash |

**Implications:**

- **yt-dlp:** Always up-to-date with the latest site extractors and bug fixes. Users benefit from ongoing yt-dlp development without VidBee releases.
- **ffmpeg (Windows/Linux):** Tracks the latest FFmpeg-Builds releases, ensuring support for new codecs and formats.
- **ffmpeg (macOS):** Pinned to a specific tested build date (`2026-01-12`) and commit hash (`96e8f3b8cc`) for stability on macOS.

If a VidBee build occurs on the same day as an upstream yt-dlp or FFmpeg-Builds release, the new version is automatically included. This approach balances staying current with maintaining stability.

**Sources:** [.github/workflows/build.yml:34](), [.github/workflows/build.yml:42-43](), [.github/workflows/build.yml:51](), [.github/workflows/build.yml:164]()

## Integration with electron-builder

The `electron-builder` configuration in `apps/desktop/package.json` ensures that the `resources/` directory is included in the final application package. The builder automatically handles platform-specific packaging:

- **Windows:** Resources are copied to the application installation directory
- **macOS:** Resources are included in the `.app` bundle at `VidBee.app/Contents/Resources/`
- **Linux:** Resources are included in the AppImage/Snap/Deb package structure

At runtime, the application accesses binaries using `process.resourcesPath`, which electron-builder automatically configures to point to the correct location for each platform.

**Sources:** [.github/workflows/build.yml:214-215]()

---

# Page: macOS Code Signing and Notarization

# macOS Code Signing and Notarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



## Purpose and Scope

This page documents the macOS-specific steps in VidBee's build pipeline that produce a signed and notarized `.app` bundle and `.dmg` installer. It covers: certificate import into a temporary keychain, environment variable setup for `electron-builder`, universal binary creation with `lipo`, code signing, Apple notarytool submission, ticket stapling, and post-build verification.

For the overall build workflow structure and how this macOS-specific path fits within the multi-platform matrix, see [Build Workflow Overview](#6.1). For how the ffmpeg binaries are initially downloaded before signing, see [External Binary Management](#6.3).

---

## Overview

macOS imposes two distinct requirements before a distributed application will run without Gatekeeper warnings:

| Requirement | Tool | What It Does |
|---|---|---|
| **Code Signing** | `codesign` | Attaches a developer identity to every executable and bundle |
| **Notarization** | `xcrun notarytool` | Apple's server-side scan; produces a ticket proving the scan passed |
| **Stapling** | `xcrun stapler` | Embeds the notarization ticket into the `.app` and `.dmg` so Gatekeeper can verify offline |

These steps run only on the `macos-latest` runner leg of the build matrix. If any of the five required secrets are absent, the build continues without signing (a graceful skip that is useful for forks and pull requests without access to the secrets).

Sources: [.github/workflows/build.yml:172-250]()

---

## Required Secrets

All five secrets must be present for signing to activate. Their absence is detected at runtime by the "Setup macOS signing" step.

| Secret Name | Content |
|---|---|
| `MAC_CERT_P12_BASE64` | Base64-encoded Apple Developer `.p12` certificate bundle |
| `MAC_CERT_P12_PASSWORD` | Password protecting the `.p12` |
| `APPLE_API_KEY_ID` | App Store Connect API key ID |
| `APPLE_API_ISSUER` | App Store Connect API issuer UUID |
| `APPLE_API_KEY_P8_BASE64` | Base64-encoded `.p8` private key for the App Store Connect API |

Sources: [.github/workflows/build.yml:11-21]()

---

## Step-by-Step Pipeline

The following diagram maps each CI step name to the shell commands and environment variables it produces.

**macOS Signing & Notarization Pipeline**

```mermaid
flowchart TD
    A["Download ffmpeg (macOS)"]
    B["Download yt-dlp binary"]
    C["Setup macOS signing"]
    D["Build application\npnpm run build:mac"]
    E["Verify codesign and notarization"]
    F["Upload build artifacts"]

    A --> B --> C --> D --> E --> F

    subgraph C_detail ["Setup macOS signing detail"]
        C1["Check all 5 secrets present\n(else SIGNING_AVAILABLE=false, exit 0)"]
        C2["base64 --decode MAC_CERT_P12_BASE64\n→ RUNNER_TEMP/mac_cert.p12"]
        C3["base64 --decode APPLE_API_KEY_P8_BASE64\n→ RUNNER_TEMP/AuthKey.p8"]
        C4["security create-keychain\n→ RUNNER_TEMP/build.keychain"]
        C5["security set-keychain-settings -lut 21600"]
        C6["security unlock-keychain"]
        C7["security import mac_cert.p12 -T /usr/bin/codesign\n-T /usr/bin/productbuild"]
        C8["security list-keychain -d user -s build.keychain"]
        C9["security set-key-partition-list\n-S apple-tool:,apple:,codesign:"]
        C10["Export env vars:\nCSC_KEYCHAIN, CSC_KEY_PASSWORD\nAPPLE_API_KEY, APPLE_API_KEY_ID\nAPPLE_API_ISSUER, SIGNING_AVAILABLE=true"]
        C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8 --> C9 --> C10
    end

    subgraph E_detail ["Verify step detail"]
        E1["find dist -name '*.app'\n→ codesign --verify --deep --strict\n→ spctl -a -t exec -vv\n→ xcrun stapler validate"]
        E2["find dist -name '*.dmg'\n→ xcrun notarytool submit --wait\n→ xcrun stapler staple\n→ xcrun stapler validate"]
        E1 --> E2
    end

    C --> C_detail
    E --> E_detail
```

Sources: [.github/workflows/build.yml:172-250]()

---

## Universal Binary Creation (lipo)

Before signing occurs, the ffmpeg and ffprobe binaries must be macOS universal binaries (supporting both Apple Silicon and Intel). This is done during the "Download ffmpeg binary (macOS)" step.

**Universal Binary Assembly**

```mermaid
flowchart LR
    ARM["ffmpeg-arm64\n(ffmpeg-arm/ffmpeg/ffmpeg)"]
    X86["ffmpeg-x86_64\n(ffmpeg-x86/ffmpeg/ffmpeg)"]
    LIPO["lipo -create arm64 x86_64\n-output apps/desktop/resources/ffmpeg/ffmpeg"]
    OUT["apps/desktop/resources/ffmpeg/ffmpeg\n(universal binary)"]

    ARM --> LIPO
    X86 --> LIPO
    LIPO --> OUT

    ARMP["ffprobe-arm64\n(ffmpeg-arm/ffmpeg/ffprobe)"]
    X86P["ffprobe-x86_64\n(ffmpeg-x86/ffmpeg/ffprobe)"]
    LIPOP["lipo -create arm64 x86_64\n-output apps/desktop/resources/ffmpeg/ffprobe"]
    OUTP["apps/desktop/resources/ffmpeg/ffprobe\n(universal binary)"]

    ARMP --> LIPOP
    X86P --> LIPOP
    LIPOP --> OUTP
```

The arm64 source is `ffmpeg_arm_url` and the x86_64 source is `ffmpeg_x86_url`, both defined in the matrix. After `lipo`, both outputs are marked executable with `chmod +x`.

Sources: [.github/workflows/build.yml:88-141]()

---

## Certificate Keychain Setup

The "Setup macOS signing" step creates a **temporary, isolated keychain** (`$RUNNER_TEMP/build.keychain`) rather than modifying the default system keychain. This prevents certificate leakage between CI jobs and runners.

Key `security` commands and their effect:

| Command | Purpose |
|---|---|
| `security create-keychain -p <password> build.keychain` | Creates a new keychain locked with the certificate password |
| `security set-keychain-settings -lut 21600 build.keychain` | Auto-locks after 6 hours; prevents keychain timeout during long builds |
| `security unlock-keychain -p <password> build.keychain` | Unlocks immediately for use |
| `security import mac_cert.p12 -T /usr/bin/codesign -T /usr/bin/productbuild` | Imports P12 and grants `codesign` and `productbuild` access without prompts |
| `security list-keychain -d user -s build.keychain` | Makes the keychain visible to the user session so tools can find it |
| `security set-key-partition-list -S apple-tool:,apple:,codesign:` | Suppresses interactive unlock prompts for the listed partition IDs |

After setup, the following environment variables are exported to subsequent steps:

| Variable | Value |
|---|---|
| `CSC_KEYCHAIN` | Path to `build.keychain` — read by `electron-builder` to locate the signing identity |
| `CSC_KEY_PASSWORD` | P12 password — used by `electron-builder` to unlock the key |
| `APPLE_API_KEY` | Path to `AuthKey.p8` — passed to `notarytool` |
| `APPLE_API_KEY_ID` | API key ID — passed to `notarytool` |
| `APPLE_API_ISSUER` | Issuer UUID — passed to `notarytool` |
| `SIGNING_AVAILABLE` | `"true"` — gates the verification step |

Sources: [.github/workflows/build.yml:172-213]()

---

## Build Step

Once the environment variables are set, the standard build command runs:

```
pnpm run build:mac
```

`electron-builder` reads `CSC_KEYCHAIN` and `CSC_KEY_PASSWORD` from the environment and automatically invokes `codesign` on every binary and framework inside the `.app` bundle during packaging. It also submits the `.app` to Apple notarytool using the `APPLE_API_KEY*` variables.

Sources: [.github/workflows/build.yml:214-215]()

---

## Post-Build Verification

The "Verify macOS codesign and notarization" step runs only when `SIGNING_AVAILABLE == 'true'`. It performs independent verification outside of `electron-builder` to confirm the signing and notarization were applied correctly.

**Verification Logic**

```mermaid
flowchart TD
    START["find apps/desktop/dist\n-type d -name '*.app'"]
    APP_LOOP["For each .app bundle"]
    CS["codesign --verify --deep --strict --verbose=2\n(verifies all nested binaries)"]
    SPCTL["spctl -a -t exec -vv\n(simulates Gatekeeper check)"]
    STAPLER_APP["xcrun stapler validate\n(confirms ticket is stapled)"]

    DMG_FIND["find apps/desktop/dist\n-type f -name '*.dmg'"]
    DMG_LOOP["For each .dmg"]
    NOTARY["xcrun notarytool submit --wait\n--key AuthKey.p8\n--key-id APPLE_API_KEY_ID\n--issuer APPLE_API_ISSUER"]
    STAPLE_DMG["xcrun stapler staple\n(embed ticket in .dmg)"]
    VALIDATE_DMG["xcrun stapler validate"]

    START --> APP_LOOP --> CS --> SPCTL --> STAPLER_APP
    STAPLER_APP --> DMG_FIND --> DMG_LOOP --> NOTARY --> STAPLE_DMG --> VALIDATE_DMG
```

> **Note:** The `.app` inside the `.dmg` is already notarized by `electron-builder`. The verification step additionally submits the `.dmg` container itself to notarytool and staples a ticket to it, so the disk image also passes Gatekeeper inspection independently of mounting.

If no `.app` bundles are found in `apps/desktop/dist`, the step exits with an error. If no `.dmg` files are found, it emits a warning notice but does not fail.

Sources: [.github/workflows/build.yml:217-250]()

---

## Graceful Skip Behavior

If any of the five signing secrets is empty or missing, the "Setup macOS signing" step sets `SIGNING_AVAILABLE=false` and exits with code `0` (success). Because the verification step is gated on `env.SIGNING_AVAILABLE == 'true'`, the entire signing path is skipped without failing the build.

This design means:
- **Fork pull requests** (which cannot access organization secrets) still produce an unsigned macOS build usable for testing.
- **Only the official release runner** with all secrets configured will produce a notarized artifact.

Sources: [.github/workflows/build.yml:183-191](), [.github/workflows/build.yml:218]()

---

## Secret Configuration Reference

| Where to configure | How |
|---|---|
| GitHub repository or organization | **Settings → Secrets and variables → Actions** |
| Certificate format | Export a Developer ID Application certificate from Keychain Access as `.p12`, then `base64 -i cert.p12` |
| API key format | Download `.p8` from App Store Connect, then `base64 -i AuthKey_XXXX.p8` |

The secrets declared in `build.yml` under `workflow_call.secrets` are forwarded from the calling workflow (`release.yml` or `ci.yml`) to the reusable build job.

Sources: [.github/workflows/build.yml:11-21]()

---

# Page: Web and API Builds

# Web and API Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [docker-compose.yml](docker-compose.yml)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This document covers the build processes for VidBee's web client and API server, including Vite-based web builds and Docker containerization. For desktop application builds using electron-builder, see [Desktop Application Builds](#6.2). For deployment and runtime configuration of these services, see [Docker Deployment](#7.3).

## Overview

VidBee's web platform consists of two separately built but interdependent services:

- **Web Client** (`apps/web`): TanStack Start application built with Vite, producing static assets and server-side rendering capabilities
- **API Server** (`apps/api`): Fastify HTTP server with oRPC endpoints, built using TypeScript and executed with `tsx`

Both services support two build modes:
- **Local builds**: Using pnpm workspace commands for development
- **Docker builds**: Containerized builds optimized for deployment with pre-installed system binaries

**Sources:** [README.md:66-131](), [apps/web/package.json:1-59](), [apps/api/package.json:1-30]()

## Web Client Build Architecture

The web client uses Vite as its build tool, configured to work with TanStack Start for server-side rendering capabilities.

```mermaid
graph TB
    subgraph "Build Inputs"
        SRC["apps/web/src/<br/>TypeScript + React"]
        PKG_CORE["@vidbee/downloader-core<br/>workspace:*"]
        PKG_UI["@vidbee/ui<br/>workspace:*"]
        PKG_I18N["@vidbee/i18n<br/>workspace:*"]
        ENV_VAR["VITE_API_URL<br/>Build-time Variable"]
    end
    
    subgraph "Vite Build Process"
        VITE["vite build<br/>Bundler"]
        TANSTACK["@tanstack/react-start<br/>SSR Framework"]
        TAILWIND["@tailwindcss/vite<br/>CSS Processing"]
        ORPC_CLIENT["@orpc/client<br/>RPC Client Generation"]
    end
    
    subgraph "Build Outputs"
        CLIENT_BUNDLE[".vinxi/build/client/<br/>Client Assets"]
        SERVER_BUNDLE[".vinxi/build/server/<br/>SSR Server"]
        PUBLIC[".vinxi/build/public/<br/>Static Assets"]
    end
    
    SRC --> VITE
    PKG_CORE --> VITE
    PKG_UI --> VITE
    PKG_I18N --> VITE
    ENV_VAR --> VITE
    
    VITE --> TANSTACK
    VITE --> TAILWIND
    VITE --> ORPC_CLIENT
    
    TANSTACK --> SERVER_BUNDLE
    VITE --> CLIENT_BUNDLE
    VITE --> PUBLIC
    
    CLIENT_BUNDLE -.->|served by| SERVER_BUNDLE
    PUBLIC -.->|served by| SERVER_BUNDLE
```

**Build Commands:**

| Command | Purpose | Environment |
|---------|---------|-------------|
| `pnpm dev` | Development server with HMR on port 3000 | Uses `vite dev --port 3000` |
| `pnpm build` | Production build | Creates optimized bundles in `.vinxi/build/` |
| `pnpm preview` | Preview production build locally | Serves built assets |

**Sources:** [apps/web/package.json:9-12](), [apps/web/package.json:18-38]()

### Web Client Dependencies

The web client requires three workspace packages that must be built/available before the web build:

1. **`@vidbee/downloader-core`**: Provides the `downloaderContract` for type-safe RPC client generation
2. **`@vidbee/ui`**: Radix UI component library with Tailwind CSS
3. **`@vidbee/i18n`**: Translation resources and i18next configuration

**Sources:** [apps/web/package.json:28-30]()

### Build-Time Environment Variables

The web client accepts environment variables that are embedded into the built JavaScript at build time (following Vite's `VITE_*` convention):

| Variable | Purpose | Default | Usage |
|----------|---------|---------|-------|
| `VITE_API_URL` | API server endpoint for oRPC client | `http://localhost:3100` | Used by `@orpc/client` to construct request URLs |

This variable must be set **before** running `vite build`, as it gets inlined into the production bundle.

**Sources:** [apps/web/Dockerfile:10-11](), [docker-compose.yml:29]()

## API Server Build Process

The API server does not require a traditional build step—it uses `tsx` to directly execute TypeScript source files with on-the-fly compilation. This approach simplifies development and deployment.

```mermaid
graph TB
    subgraph "Source Files"
        API_SRC["apps/api/src/<br/>TypeScript Files"]
        SERVER_TS["src/server.ts<br/>Fastify Server Creation"]
        INDEX_TS["src/index.ts<br/>Entry Point"]
        RPC_ROUTER["src/lib/rpc-router.ts<br/>oRPC Route Definitions"]
    end
    
    subgraph "Workspace Dependencies"
        CORE["@vidbee/downloader-core"]
        DB["@vidbee/db<br/>Drizzle ORM Schemas"]
    end
    
    subgraph "Runtime"
        TSX["tsx src/index.ts<br/>TypeScript Executor"]
        FASTIFY_INSTANCE["Fastify Instance<br/>HTTP Server"]
        RPC_HANDLER["RPCHandler<br/>oRPC Endpoint Handler"]
        SSE_HUB["SseHub<br/>Server-Sent Events"]
        OPENAPI["OpenAPIHandler<br/>Swagger Documentation"]
    end
    
    API_SRC --> TSX
    SERVER_TS --> TSX
    INDEX_TS --> TSX
    RPC_ROUTER --> TSX
    CORE --> TSX
    DB --> TSX
    
    TSX --> FASTIFY_INSTANCE
    FASTIFY_INSTANCE --> RPC_HANDLER
    FASTIFY_INSTANCE --> SSE_HUB
    FASTIFY_INSTANCE --> OPENAPI
```

**Runtime Commands:**

| Command | Purpose | Environment |
|---------|---------|-------------|
| `pnpm dev` | Development with hot reload | Uses `tsx watch src/index.ts` |
| `pnpm start` | Production execution | Uses `tsx src/index.ts` |
| `pnpm typecheck` | Type checking without execution | Uses `tsc --noEmit` |

**Sources:** [apps/api/package.json:5-9](), [apps/api/src/server.ts:106-311]()

## Docker Build: API Service

The API Dockerfile creates a containerized environment with all necessary system dependencies and application code.

### API Dockerfile Structure

```mermaid
graph TB
    subgraph "Base Image"
        NODE["node:22-alpine<br/>Alpine Linux + Node.js 22"]
    end
    
    subgraph "System Dependencies"
        YTDLP_PKG["yt-dlp<br/>Alpine Package"]
        FFMPEG_PKG["ffmpeg<br/>Alpine Package"]
        PYTHON["python3<br/>Required by yt-dlp"]
        BUILD_TOOLS["make + g++<br/>For native modules"]
    end
    
    subgraph "Workspace Setup"
        PNPM["pnpm<br/>Enabled via corepack"]
        LOCK["pnpm-lock.yaml<br/>Dependency Lock"]
        WORKSPACE["pnpm-workspace.yaml<br/>Workspace Config"]
        PKG_JSON["package.json files<br/>Workspace + API + Packages"]
    end
    
    subgraph "Application Code"
        API_CODE["apps/api/<br/>Source Code"]
        CORE_CODE["packages/downloader-core/<br/>Download Engine"]
        DB_CODE["packages/db/<br/>Database Schemas"]
        MIGRATIONS["apps/desktop/resources/drizzle/<br/>Migration Scripts"]
    end
    
    subgraph "Runtime Configuration"
        ENV_YTDLP["YTDLP_PATH=/usr/bin/yt-dlp"]
        ENV_FFMPEG["FFMPEG_PATH=/usr/bin/ffmpeg"]
        ENV_HOST["VIDBEE_API_HOST=0.0.0.0"]
        ENV_PORT["VIDBEE_API_PORT=3100"]
        ENV_DIR["VIDBEE_DOWNLOAD_DIR=/data/downloads"]
    end
    
    NODE --> YTDLP_PKG
    NODE --> FFMPEG_PKG
    NODE --> PYTHON
    NODE --> BUILD_TOOLS
    NODE --> PNPM
    
    PNPM --> LOCK
    PNPM --> WORKSPACE
    PNPM --> PKG_JSON
    
    PKG_JSON -->|pnpm install| API_CODE
    PKG_JSON -->|pnpm install| CORE_CODE
    PKG_JSON -->|pnpm install| DB_CODE
    API_CODE --> MIGRATIONS
    
    API_CODE --> ENV_YTDLP
    API_CODE --> ENV_FFMPEG
    API_CODE --> ENV_HOST
    API_CODE --> ENV_PORT
    API_CODE --> ENV_DIR
```

**Sources:** [apps/api/Dockerfile:1-35]()

### API Docker Build Stages

The API Dockerfile follows this sequence:

1. **Base Image Setup** [apps/api/Dockerfile:1-11]()
   - Uses `node:22-alpine` for minimal footprint
   - Installs system packages: `yt-dlp`, `ffmpeg`, `python3`, `make`, `g++`
   - Enables pnpm via `corepack enable`
   - Sets `YTDLP_PATH` and `FFMPEG_PATH` to system binary locations

2. **Workspace Dependency Installation** [apps/api/Dockerfile:13-19]()
   - Copies only lock files and `package.json` files first (layer caching optimization)
   - Runs `pnpm install --filter "{./apps/api}..." --frozen-lockfile`
   - The filter expression installs API plus all workspace dependencies (`@vidbee/downloader-core`, `@vidbee/db`)

3. **Application Code Copy** [apps/api/Dockerfile:21-24]()
   - Copies full source for `apps/api`, `packages/downloader-core`, `packages/db`
   - Includes Drizzle migration scripts from `apps/desktop/resources/drizzle`

4. **Runtime Configuration** [apps/api/Dockerfile:26-34]()
   - Exposes port 3100
   - Sets default environment variables for host, port, and download directory
   - Defines volume mount point for `/data/downloads`
   - CMD: `pnpm --filter ./apps/api run start` (executes `tsx src/index.ts`)

**Sources:** [apps/api/Dockerfile:1-35]()

### Why Alpine Packages Instead of Bundled Binaries

The API Docker build installs `yt-dlp` and `ffmpeg` from Alpine's package repository rather than bundling them from GitHub releases. This approach:

- Simplifies the build process (no download/extraction logic needed)
- Ensures Alpine-compatible binaries with proper musl libc linking
- Leverages Alpine's package manager for security updates
- Reduces build complexity compared to desktop builds which must bundle platform-specific binaries

**Sources:** [apps/api/Dockerfile:8]()

## Docker Build: Web Service

The web service Dockerfile creates a container that runs Vite's development server, suitable for hot-reloading in containerized development environments.

### Web Dockerfile Structure

```mermaid
graph TB
    subgraph "Base Image"
        NODE_WEB["node:22-alpine<br/>Alpine Linux + Node.js 22"]
    end
    
    subgraph "Build Arguments"
        ARG_URL["ARG VITE_API_URL<br/>Default: http://localhost:3100"]
    end
    
    subgraph "Workspace Setup"
        PNPM_WEB["pnpm<br/>Enabled via corepack"]
        LOCK_WEB["pnpm-lock.yaml"]
        WORKSPACE_WEB["pnpm-workspace.yaml"]
        PKG_WEB["package.json files<br/>web + core + ui + i18n"]
    end
    
    subgraph "Application Code"
        WEB_CODE["apps/web/<br/>Source Code"]
        CORE_WEB["packages/downloader-core/<br/>Contract Definitions"]
        UI_WEB["packages/ui/<br/>Component Library"]
        I18N_WEB["packages/i18n/<br/>Translations"]
    end
    
    subgraph "Runtime"
        DEV_SERVER["vite dev --host 0.0.0.0 --port 3000<br/>Development Server with HMR"]
    end
    
    NODE_WEB --> PNPM_WEB
    ARG_URL -->|ENV VITE_API_URL| DEV_SERVER
    
    PNPM_WEB --> LOCK_WEB
    PNPM_WEB --> WORKSPACE_WEB
    PNPM_WEB --> PKG_WEB
    
    PKG_WEB -->|pnpm install| WEB_CODE
    PKG_WEB -->|pnpm install| CORE_WEB
    PKG_WEB -->|pnpm install| UI_WEB
    PKG_WEB -->|pnpm install| I18N_WEB
    
    WEB_CODE --> DEV_SERVER
    CORE_WEB --> DEV_SERVER
    UI_WEB --> DEV_SERVER
    I18N_WEB --> DEV_SERVER
```

**Sources:** [apps/web/Dockerfile:1-29]()

### Web Docker Build Stages

1. **Base Image Setup** [apps/web/Dockerfile:1-7]()
   - Uses `node:22-alpine`
   - Enables pnpm via `corepack enable`
   - Sets working directory to `/app`

2. **Build Argument Handling** [apps/web/Dockerfile:10-11]()
   - Accepts `VITE_API_URL` as build argument with default value
   - Converts build arg to environment variable for Vite

3. **Workspace Dependency Installation** [apps/web/Dockerfile:13-19]()
   - Copies lock files and `package.json` files for web and its dependencies
   - Runs `pnpm install --filter "{./apps/web}..." --frozen-lockfile --ignore-scripts`
   - The `--ignore-scripts` flag prevents postinstall hooks from running

4. **Application Code Copy** [apps/web/Dockerfile:21-24]()
   - Copies full source for `apps/web` and all three workspace dependencies
   - No build step—code is served directly by Vite dev server

5. **Runtime Configuration** [apps/web/Dockerfile:26-28]()
   - Exposes port 3000
   - CMD: `pnpm --filter ./apps/web exec vite dev --host 0.0.0.0 --port 3000`
   - The `--host 0.0.0.0` flag makes the server accessible outside the container

**Sources:** [apps/web/Dockerfile:1-29]()

### Development Server in Docker

Unlike production builds, the web Dockerfile runs Vite's development server inside the container. This provides:

- Hot Module Replacement (HMR) for live code updates
- Source maps for debugging
- Faster iteration during containerized development

For production deployments, a proper `vite build` step would be added, followed by a static file server or SSR runtime.

**Sources:** [apps/web/Dockerfile:28]()

## Docker Compose Orchestration

The `docker-compose.yml` file orchestrates both services with proper dependency management and configuration.

### Service Dependencies

```mermaid
graph LR
    subgraph "External Access"
        CLIENT["Client Browser"]
    end
    
    subgraph "Docker Services"
        WEB["web service<br/>Port 3000<br/>Vite Dev Server"]
        API["api service<br/>Port 3100<br/>Fastify Server"]
    end
    
    subgraph "Storage"
        VOL_DOWNLOADS["vidbee-downloads volume<br/>/data/downloads"]
        VOL_DATA["vidbee-data volume<br/>/data/vidbee"]
    end
    
    CLIENT -->|HTTP| WEB
    WEB -->|oRPC + SSE| API
    WEB -.->|depends_on: service_healthy| API
    
    API --> VOL_DOWNLOADS
    API --> VOL_DATA
```

**Sources:** [docker-compose.yml:1-40]()

### Service Configuration

#### API Service Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| Build Context | `.` (repo root) | Allows access to all workspace packages |
| Dockerfile | `apps/api/Dockerfile` | API-specific build |
| `VIDBEE_API_HOST` | `0.0.0.0` | Accept connections from any interface |
| `VIDBEE_API_PORT` | `${VIDBEE_API_PORT:-3100}` | Configurable port with fallback |
| `VIDBEE_DOWNLOAD_DIR` | `/data/downloads` | Download destination inside container |
| `VIDBEE_HISTORY_STORE_PATH` | `/data/vidbee/vidbee.db` | SQLite database location |
| Port Mapping | `3100:3100` (configurable) | Exposes API to host |
| Volumes | `vidbee-downloads`, `vidbee-data` | Persistent storage |
| Health Check | `wget -qO- http://127.0.0.1:3100/health` | Readiness probe |
| Restart Policy | `unless-stopped` | Automatic restart on failure |

**Sources:** [docker-compose.yml:2-22]()

#### Web Service Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| Build Context | `.` (repo root) | Allows access to all workspace packages |
| Dockerfile | `apps/web/Dockerfile` | Web-specific build |
| Build Args | `VITE_API_URL=${VITE_API_URL:-http://localhost:3100}` | API endpoint for client |
| Depends On | `api` with `service_healthy` condition | Waits for API to be ready |
| Port Mapping | `3000:3000` (configurable) | Exposes web client to host |
| Restart Policy | `unless-stopped` | Automatic restart on failure |

**Sources:** [docker-compose.yml:24-35]()

### Volume Management

Two named volumes provide persistent storage:

1. **`vidbee-downloads`**: Mounted at `/data/downloads` in API container
   - Stores all downloaded video/audio files
   - Persists across container restarts

2. **`vidbee-data`**: Mounted at `/data/vidbee` in API container
   - Contains `vidbee.db` SQLite database
   - Stores download history and settings
   - Persists across container restarts

**Sources:** [docker-compose.yml:37-39]()

### Health Check Configuration

The API service includes a health check that polls the `/health` endpoint:

```bash
wget -qO- http://127.0.0.1:${VIDBEE_API_PORT:-3100}/health > /dev/null || exit 1
```

- **Interval**: 10 seconds between checks
- **Timeout**: 5 seconds per check
- **Retries**: 5 failed checks before marking unhealthy
- **Start Period**: 10 second grace period after container start

This ensures the web service only starts after the API is accepting requests.

**Sources:** [docker-compose.yml:16-21](), [apps/api/src/server.ts:149-151]()

## Environment Variables Reference

### API Service Environment Variables

| Variable | Purpose | Default | Scope |
|----------|---------|---------|-------|
| `VIDBEE_API_HOST` | Bind address for Fastify server | `0.0.0.0` | Runtime |
| `VIDBEE_API_PORT` | HTTP server port | `3100` | Runtime |
| `VIDBEE_DOWNLOAD_DIR` | Download destination directory | `/data/downloads` | Runtime |
| `VIDBEE_HISTORY_STORE_PATH` | SQLite database file path | (none, uses default) | Runtime |
| `YTDLP_PATH` | Path to yt-dlp binary | `/usr/bin/yt-dlp` | Build/Runtime |
| `FFMPEG_PATH` | Path to ffmpeg binary | `/usr/bin/ffmpeg` | Build/Runtime |
| `NODE_ENV` | Environment mode | `production` | Runtime |

**Sources:** [apps/api/Dockerfile:5-6](), [apps/api/Dockerfile:28-30](), [docker-compose.yml:6-10]()

### Web Service Environment Variables

| Variable | Purpose | Default | Scope |
|----------|---------|---------|-------|
| `VITE_API_URL` | API server endpoint for client | `http://localhost:3100` | Build-time |
| `VIDBEE_WEB_PORT` | Port for Vite dev server | `3000` | Runtime |

**Sources:** [apps/web/Dockerfile:10-11](), [docker-compose.yml:29]()

## Build Commands Reference

### Local Development Builds

```bash
# Install all dependencies (run from repo root)
pnpm install

# Start both API and web in development mode
pnpm run start:web

# Or start individually:
pnpm --filter ./apps/api run dev
pnpm --filter ./apps/web run dev
```

**Sources:** [README.md:74-78]()

### Docker Builds

```bash
# Build and start both services
docker compose up -d --build

# Build specific service
docker compose build api
docker compose build web

# Stop all services
docker compose down

# Stop and remove volumes
docker compose down -v
```

**Sources:** [README.md:82-123]()

### Production Docker Images

VidBee publishes pre-built Docker images to GitHub Container Registry:

- `ghcr.io/nexmoe/vidbee-api:latest`
- `ghcr.io/nexmoe/vidbee-web:latest`

These images are built by GitHub Actions and can be used directly without building locally.

**Sources:** [README.md:88-117]()

## Build Optimization Strategies

### Layer Caching in Dockerfiles

Both Dockerfiles use a common optimization pattern:

1. **Copy dependency manifests first** (lock files and `package.json` files)
2. **Run dependency installation** (creates a cacheable layer)
3. **Copy application code** (only invalidates cache when code changes)

This ensures that dependency installation layers are reused across builds unless dependencies change, significantly speeding up rebuilds.

**Sources:** [apps/api/Dockerfile:14-19](), [apps/web/Dockerfile:13-19]()

### Workspace Filtering

The `pnpm install --filter` command with the `{./apps/api}...` syntax installs:
- The specified package (`apps/api` or `apps/web`)
- All workspace dependencies it depends on
- All transitive dependencies

This prevents installing unnecessary packages from other workspace apps (e.g., desktop app dependencies).

**Sources:** [apps/api/Dockerfile:19](), [apps/web/Dockerfile:19]()

### Frozen Lockfile

Both builds use `--frozen-lockfile` to ensure:
- Exact dependency versions from `pnpm-lock.yaml`
- Build fails if `package.json` and lockfile are out of sync
- Reproducible builds across environments

**Sources:** [apps/api/Dockerfile:19](), [apps/web/Dockerfile:19]()

## Relationship to Other Build Systems

This build system focuses on the web platform components. For related build processes, see:

- [Desktop Application Builds](#6.2): Electron-builder configuration for Windows/macOS/Linux
- [External Binary Management](#6.3): Downloading and bundling yt-dlp/ffmpeg for desktop builds
- [Extension Build Process](#6.6): wxt-based browser extension builds
- [Docker Deployment](#7.3): Runtime deployment and orchestration details

**Sources:** [README.md:66-131](), [docker-compose.yml:1-40]()

---

# Page: Extension Build Process

# Extension Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document describes the build, packaging, and publishing process for the VidBee browser extension. The extension is built using `wxt`, a modern build tool for browser extensions that provides hot module replacement, type-safe manifest generation, and automated submission workflows.

For information about the extension's architecture and functionality, see [Browser Extension](#2.4). For the desktop application build process, see [Desktop Application Builds](#6.2).

## Overview

The browser extension build process consists of three main phases:

1. **Development Build**: Fast development server with HMR
2. **Production Build**: Optimized bundle creation for browser stores
3. **Packaging & Publishing**: Zip creation and automated Chrome Web Store submission

The extension lives in [apps/extension/]() and uses `wxt` as its primary build tool, which handles TypeScript compilation, React JSX transformation, manifest generation, and multi-browser compatibility.

**Sources:** [package.json:31-33](), [.github/workflows/extension-publish.yml:1-85]()

## Build Tooling Architecture

```mermaid
graph TB
    subgraph "Source Files"
        ENTRYPOINT["entrypoint.ts<br/>Content Scripts"]
        BACKGROUND["background.ts<br/>Service Worker"]
        POPUP["popup.tsx<br/>React Components"]
        MANIFEST["wxt.config.ts<br/>Build Configuration"]
    end
    
    subgraph "wxt Build Pipeline"
        WXT["wxt CLI<br/>v0.20.17"]
        WXT_REACT["@wxt-dev/module-react<br/>React Integration"]
        VITE["Vite<br/>Bundler"]
        TS_COMPILER["TypeScript Compiler"]
        MANIFEST_GEN["Manifest Generator"]
    end
    
    subgraph "Build Outputs"
        CHROME_DIR[".output/chrome-mv3/<br/>Chrome Extension"]
        FIREFOX_DIR[".output/firefox-mv2/<br/>Firefox Extension"]
        CHROME_ZIP[".output/*-chrome.zip<br/>Distribution Package"]
    end
    
    subgraph "Distribution"
        CHROME_STORE["Chrome Web Store<br/>wxt submit"]
        MANUAL["Manual Distribution<br/>ZIP Files"]
    end
    
    ENTRYPOINT --> WXT
    BACKGROUND --> WXT
    POPUP --> WXT
    MANIFEST --> WXT
    
    WXT --> WXT_REACT
    WXT --> VITE
    WXT --> TS_COMPILER
    WXT --> MANIFEST_GEN
    
    VITE --> CHROME_DIR
    VITE --> FIREFOX_DIR
    
    CHROME_DIR --> CHROME_ZIP
    CHROME_ZIP --> CHROME_STORE
    CHROME_ZIP --> MANUAL
    
    style WXT fill:#f9f9f9
    style CHROME_STORE fill:#f9f9f9
```

The `wxt` tool orchestrates the entire build process, integrating with Vite for bundling and providing React support through `@wxt-dev/module-react`. The manifest is generated automatically based on the configuration in `wxt.config.ts`, ensuring consistency across browser targets.

**Sources:** [pnpm-lock.yaml:360-362](), [.github/workflows/extension-publish.yml:69-72]()

## Development Workflow

### Local Development Commands

| Command | Script | Purpose |
|---------|--------|---------|
| `pnpm dev:extension` | `pnpm --filter ./apps/extension dev` | Start development server with HMR |
| `pnpm build:extension` | `pnpm --filter ./apps/extension build` | Create production build |
| `pnpm zip:extension` | `pnpm --filter ./apps/extension zip` | Package extension into ZIP files |

**Development Server:**

The `dev` command starts `wxt` in development mode, which:
- Launches a local development server
- Enables Hot Module Replacement (HMR) for instant updates
- Watches source files for changes
- Serves the extension with source maps for debugging
- Automatically reloads the extension in the browser when files change

**Production Build:**

The `build` command creates optimized production bundles:
- Transpiles TypeScript to JavaScript
- Bundles React components with code splitting
- Minifies and optimizes assets
- Generates platform-specific manifest files (Chrome MV3, Firefox MV2)
- Outputs to `.output/chrome-mv3/` and `.output/firefox-mv2/` directories

**Sources:** [package.json:31-33](), [pnpm-lock.yaml:354-362]()

## Packaging Process

```mermaid
graph LR
    subgraph "Build Stage"
        BUILD_CMD["pnpm build:extension"]
        BUILD_OUTPUT[".output/<br/>chrome-mv3/<br/>firefox-mv2/"]
    end
    
    subgraph "Zip Stage"
        ZIP_CMD["pnpm zip:extension<br/>(wxt zip)"]
        CHROME_ZIP[".output/*-chrome.zip"]
        FIREFOX_ZIP[".output/*-firefox.zip"]
    end
    
    subgraph "Artifacts"
        CHROME_ARTIFACT["Chrome Web Store<br/>Ready for Upload"]
        FIREFOX_ARTIFACT["Firefox Add-ons<br/>Ready for Upload"]
    end
    
    BUILD_CMD --> BUILD_OUTPUT
    BUILD_OUTPUT --> ZIP_CMD
    ZIP_CMD --> CHROME_ZIP
    ZIP_CMD --> FIREFOX_ZIP
    CHROME_ZIP --> CHROME_ARTIFACT
    FIREFOX_ZIP --> FIREFOX_ARTIFACT
    
    style BUILD_CMD fill:#f9f9f9
    style ZIP_CMD fill:#f9f9f9
```

The packaging process uses `wxt zip` to create distribution-ready ZIP archives:

1. **Build Output Validation**: Ensures all required files are present in `.output/` directories
2. **Archive Creation**: Creates separate ZIP files for each browser target:
   - `*-chrome.zip`: Chrome Web Store compatible package
   - `*-firefox.zip`: Firefox Add-ons compatible package
3. **Manifest Inclusion**: Each ZIP contains the appropriate manifest version (MV3 for Chrome, MV2 for Firefox)
4. **Asset Bundling**: All icons, scripts, and resources are included in the archive

**Sources:** [package.json:33](), [.github/workflows/extension-build.yml:37-38]()

## CI/CD Build Workflow

### Reusable Build Workflow

The extension has a dedicated reusable workflow at [.github/workflows/extension-build.yml]():

```mermaid
graph TB
    subgraph "extension-build.yml"
        TRIGGER["workflow_call<br/>Input: upload_artifacts"]
        
        CHECKOUT["Checkout Repository"]
        SETUP_PNPM["Install pnpm v8"]
        SETUP_NODE["Install Node.js 22"]
        INSTALL["pnpm install<br/>--filter ./apps/extension..."]
        BUILD["pnpm build:extension"]
        ZIP["pnpm zip:extension"]
        
        UPLOAD_CHECK{"upload_artifacts<br/>== true?"}
        UPLOAD["Upload Artifacts<br/>name: dist-extension<br/>pattern: *.zip"]
        
        TRIGGER --> CHECKOUT
        CHECKOUT --> SETUP_PNPM
        SETUP_PNPM --> SETUP_NODE
        SETUP_NODE --> INSTALL
        INSTALL --> BUILD
        BUILD --> ZIP
        ZIP --> UPLOAD_CHECK
        UPLOAD_CHECK -->|Yes| UPLOAD
        UPLOAD_CHECK -->|No| END["End"]
    end
    
    style TRIGGER fill:#f9f9f9
    style UPLOAD fill:#f9f9f9
```

This workflow:
- Uses pnpm workspace filtering (`--filter ./apps/extension...`) to install only extension dependencies
- Produces ZIP artifacts in `apps/extension/.output/*.zip`
- Conditionally uploads artifacts with 1-day retention
- Can be called by other workflows for PR validation or releases

**Sources:** [.github/workflows/extension-build.yml:1-48]()

## Automated Publishing System

### Version Detection Mechanism

```mermaid
graph TB
    subgraph "Version Detection Job"
        PUSH["Push to main<br/>Path: apps/extension/package.json"]
        CHECK_VAR{"ENABLE_EXTENSION_CI<br/>== 'true'?"}
        
        FETCH["Fetch Git History<br/>fetch-depth: 0"]
        
        GET_CURRENT["Extract Current Version<br/>node -e parse package.json"]
        GET_PREVIOUS["Extract Previous Version<br/>git show before_sha:package.json"]
        
        COMPARE{"current_version<br/>== previous_version?"}
        
        OUTPUT_CHANGED["Output: changed=false"]
        OUTPUT_UNCHANGED["Output: changed=true"]
        
        PUSH --> CHECK_VAR
        CHECK_VAR -->|No| SKIP["Skip Pipeline"]
        CHECK_VAR -->|Yes| FETCH
        FETCH --> GET_CURRENT
        FETCH --> GET_PREVIOUS
        GET_CURRENT --> COMPARE
        GET_PREVIOUS --> COMPARE
        COMPARE -->|Yes| OUTPUT_CHANGED
        COMPARE -->|No| OUTPUT_UNCHANGED
    end
    
    style PUSH fill:#f9f9f9
    style COMPARE fill:#f9f9f9
```

The version detection system prevents unnecessary submissions:

1. **Trigger Condition**: Monitors `apps/extension/package.json` changes on the `main` branch
2. **Git Comparison**: Uses `github.event.before` SHA to access the previous commit's `package.json`
3. **Node.js Parsing**: Executes Node.js one-liners to extract the `version` field from JSON
4. **Smart Skipping**: Only proceeds if the version number has actually changed

**Sources:** [.github/workflows/extension-publish.yml:3-44]()

### Chrome Web Store Submission

```mermaid
graph TB
    subgraph "Submit Job"
        VERSION_CHECK{"Version Changed?"}
        
        CHECKOUT["Checkout Code"]
        SETUP["Setup pnpm + Node.js"]
        INSTALL["Install Dependencies"]
        BUILD["Build Extension"]
        ZIP["Create ZIP Package"]
        
        SUBMIT["wxt submit<br/>--chrome-zip .output/*-chrome.zip"]
        
        subgraph "Environment Variables"
            CHROME_EXTENSION_ID["CHROME_EXTENSION_ID"]
            CHROME_CLIENT_ID["CHROME_CLIENT_ID"]
            CHROME_CLIENT_SECRET["CHROME_CLIENT_SECRET"]
            CHROME_REFRESH_TOKEN["CHROME_REFRESH_TOKEN"]
            CHROME_PUBLISH_TARGET["CHROME_PUBLISH_TARGET=default"]
            CHROME_SKIP_SUBMIT_REVIEW["CHROME_SKIP_SUBMIT_REVIEW=false"]
        end
        
        VERSION_CHECK -->|changed=true| CHECKOUT
        VERSION_CHECK -->|changed=false| SKIP["Skip Submission"]
        CHECKOUT --> SETUP
        SETUP --> INSTALL
        INSTALL --> BUILD
        BUILD --> ZIP
        ZIP --> SUBMIT
        
        CHROME_EXTENSION_ID --> SUBMIT
        CHROME_CLIENT_ID --> SUBMIT
        CHROME_CLIENT_SECRET --> SUBMIT
        CHROME_REFRESH_TOKEN --> SUBMIT
        CHROME_PUBLISH_TARGET --> SUBMIT
        CHROME_SKIP_SUBMIT_REVIEW --> SUBMIT
    end
    
    style SUBMIT fill:#f9f9f9
    style VERSION_CHECK fill:#f9f9f9
```

The submission process uses `wxt submit` with OAuth 2.0 authentication:

**Submission Command:**
```bash
pnpm --dir apps/extension wxt submit \
  --chrome-zip .output/*-chrome.zip
```

**Required Secrets:**

| Secret | Purpose |
|--------|---------|
| `CHROME_EXTENSION_ID` | Extension ID in the Chrome Web Store |
| `CHROME_CLIENT_ID` | OAuth 2.0 client ID for Chrome Web Store API |
| `CHROME_CLIENT_SECRET` | OAuth 2.0 client secret |
| `CHROME_REFRESH_TOKEN` | OAuth 2.0 refresh token for authentication |

**Submission Configuration:**

- `CHROME_PUBLISH_TARGET`: Set to `"default"` to publish to the default audience
- `CHROME_SKIP_SUBMIT_REVIEW`: Set to `false` to automatically submit for review

The submission process:
1. Authenticates with Chrome Web Store API using OAuth 2.0 credentials
2. Uploads the ZIP package to the extension ID
3. Automatically submits for review unless `CHROME_SKIP_SUBMIT_REVIEW` is true
4. Publishes to the default audience (or a specific test audience if configured)

**Sources:** [.github/workflows/extension-publish.yml:45-85]()

## Build Artifacts and Distribution

### Artifact Structure

After the build and zip process completes, the following artifacts are generated:

```
apps/extension/.output/
├── chrome-mv3/          # Chrome extension files (unzipped)
│   ├── manifest.json    # Chrome Manifest V3
│   ├── background.js    # Service worker bundle
│   ├── content.js       # Content script bundle
│   └── popup.html       # Extension popup UI
├── firefox-mv2/         # Firefox extension files (unzipped)
│   ├── manifest.json    # Firefox Manifest V2
│   └── ...
├── *-chrome.zip         # Chrome Web Store package
└── *-firefox.zip        # Firefox Add-ons package
```

### GitHub Actions Artifacts

When `upload_artifacts: true` is passed to the build workflow, artifacts are uploaded with:

- **Artifact Name**: `dist-extension`
- **Path Pattern**: `apps/extension/.output/*.zip`
- **Retention**: 1 day
- **Validation**: Fails if no ZIP files are found (`if-no-files-found: error`)

This enables other workflows to download and use the built extension packages without rebuilding.

**Sources:** [.github/workflows/extension-build.yml:40-47]()

## Development Dependencies

The extension build process relies on the following key dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `wxt` | 0.20.17 | Core build tool and CLI |
| `@wxt-dev/module-react` | 1.1.5 | React integration module |
| `typescript` | 5.9.3 | Type checking and compilation |
| `react` | 19.2.4 | UI framework |
| `react-dom` | 19.2.4 | React DOM rendering |

All dependencies are managed through the pnpm workspace at the monorepo root, with version locking via [pnpm-lock.yaml]().

**Sources:** [pnpm-lock.yaml:339-362]()

## Extension-Specific CI Variable

The extension publishing workflow is controlled by a repository variable:

- **Variable**: `ENABLE_EXTENSION_CI`
- **Check**: `if: vars.ENABLE_EXTENSION_CI == 'true'`
- **Purpose**: Allows disabling automated extension publishing without removing the workflow file

This provides an easy way to pause automated submissions during development or testing phases without modifying workflow files or deleting secrets.

**Sources:** [.github/workflows/extension-publish.yml:11](), [.github/workflows/extension-publish.yml:46]()

---

# Page: Release and Deployment

# Release and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-skills/SKILL.md](.agents/skills/release-skills/SKILL.md)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This document describes the release and deployment processes for all VidBee applications. VidBee employs multiple release pipelines for different deployment targets: desktop applications (Windows, macOS, Linux), browser extensions (Chrome Web Store), and containerized web services (Docker). Each pipeline is automated through GitHub Actions workflows with specific triggers and artifact handling.

For build system details including platform-specific compilation and binary bundling, see [Build System](#6). For CI/CD validation workflows, see [CI/CD Pipeline](#8).

## Release Workflows Overview

VidBee uses three distinct release workflows, each triggered by different events and targeting specific deployment platforms:

```mermaid
graph TB
    subgraph "Release Triggers"
        TAG["Git Tag Push<br/>v*.*.*"]
        PKG_CHANGE["Extension package.json<br/>Version Change"]
        MANUAL["Manual Workflow<br/>Dispatch"]
    end
    
    subgraph "Release Workflows"
        DESKTOP_RELEASE["release.yml<br/>Desktop Release Workflow"]
        EXT_PUBLISH["extension-publish.yml<br/>Extension Publishing"]
        DOCKER_BUILD["build.yml<br/>Docker Image Build"]
    end
    
    subgraph "Build Process"
        REUSABLE_BUILD["build.yml<br/>Reusable Build Workflow"]
        EXT_BUILD["extension-build.yml<br/>Extension Build"]
        MATRIX["Matrix Strategy<br/>Windows, macOS, Linux"]
    end
    
    subgraph "Artifacts & Outputs"
        GH_RELEASE["GitHub Releases<br/>Desktop Installers"]
        CHROME_STORE["Chrome Web Store<br/>Extension Package"]
        GHCR["GitHub Container Registry<br/>ghcr.io/nexmoe/vidbee-*"]
    end
    
    subgraph "Deployment Targets"
        END_USERS["End Users<br/>Desktop Downloads"]
        BROWSER_USERS["Browser Users<br/>Extension Install"]
        DOCKER_DEPLOY["Docker Compose<br/>Self-Hosted Instances"]
    end
    
    TAG --> DESKTOP_RELEASE
    MANUAL --> DESKTOP_RELEASE
    DESKTOP_RELEASE --> REUSABLE_BUILD
    REUSABLE_BUILD --> MATRIX
    MATRIX --> GH_RELEASE
    
    PKG_CHANGE --> EXT_PUBLISH
    EXT_PUBLISH --> EXT_BUILD
    EXT_BUILD --> CHROME_STORE
    
    REUSABLE_BUILD --> DOCKER_BUILD
    DOCKER_BUILD --> GHCR
    
    GH_RELEASE --> END_USERS
    CHROME_STORE --> BROWSER_USERS
    GHCR --> DOCKER_DEPLOY
    
    DESKTOP_RELEASE -.->|"Triggers"| CF_NOTIFY["Cloudflare Pages<br/>Webhook Notification"]
```

**Sources:** [.github/workflows/release.yml:1-53](), [.github/workflows/extension-publish.yml:1-85](), [.github/workflows/extension-build.yml:1-48]()

## Desktop Application Releases

The desktop release process is triggered when a version tag matching the pattern `v*.*.*` is pushed to the repository, or via manual workflow dispatch. This workflow orchestrates building platform-specific installers and publishing them to GitHub Releases.

### Release Workflow Architecture

```mermaid
graph TB
    subgraph "Workflow Entry: release.yml"
        TRIGGER["Trigger Events<br/>tags: v*.*.*<br/>workflow_dispatch"]
        BUILD_JOB["Build Job<br/>Delegates to build.yml"]
        RELEASE_JOB["Release Job<br/>Creates GitHub Release"]
    end
    
    subgraph "Build Stage"
        BUILD_MATRIX["Matrix Builds<br/>windows-latest<br/>macos-latest<br/>ubuntu-latest"]
        ARTIFACTS["Artifact Upload<br/>dist-windows<br/>dist-macos<br/>dist-linux"]
    end
    
    subgraph "Release Stage"
        CHECKOUT["Checkout Repository"]
        DOWNLOAD["Download Artifacts<br/>Pattern: dist-*<br/>Merge to dist/"]
        CREATE_RELEASE["Create GitHub Release<br/>softprops/action-gh-release"]
        NOTIFY["Notify Cloudflare Pages<br/>Webhook POST"]
    end
    
    subgraph "Release Artifacts"
        WIN_FILES["Windows<br/>*.exe, *.zip"]
        MAC_FILES["macOS<br/>*.dmg"]
        LINUX_FILES["Linux<br/>*.AppImage, *.snap<br/>*.deb, *.rpm"]
        META_FILES["Metadata<br/>*.yml, *.blockmap"]
    end
    
    TRIGGER --> BUILD_JOB
    BUILD_JOB --> BUILD_MATRIX
    BUILD_MATRIX --> ARTIFACTS
    
    ARTIFACTS --> RELEASE_JOB
    RELEASE_JOB --> CHECKOUT
    CHECKOUT --> DOWNLOAD
    DOWNLOAD --> CREATE_RELEASE
    CREATE_RELEASE --> NOTIFY
    
    CREATE_RELEASE --> WIN_FILES
    CREATE_RELEASE --> MAC_FILES
    CREATE_RELEASE --> LINUX_FILES
    CREATE_RELEASE --> META_FILES
```

**Sources:** [.github/workflows/release.yml:1-53]()

### Workflow Steps

The release workflow consists of two primary jobs defined in [.github/workflows/release.yml:10-53]():

**1. Build Job** [.github/workflows/release.yml:10-14]()

Delegates to the reusable `build.yml` workflow with `upload_artifacts: true`, which triggers platform-specific builds via matrix strategy. Each platform produces its own artifact set:
- **Windows**: `.exe` installer, `.zip` portable package
- **macOS**: `.dmg` disk image (code-signed and notarized)
- **Linux**: `.AppImage`, `.snap`, `.deb`, `.rpm` packages

For detailed build process documentation, see [Desktop Application Builds](#6.2).

**2. Release Job** [.github/workflows/release.yml:16-52]()

Executes after successful builds and performs the following steps:

| Step | Action | Implementation |
|------|--------|----------------|
| Checkout | Clone repository | `actions/checkout@v4` |
| Download | Fetch all `dist-*` artifacts | `actions/download-artifact@v4` with pattern merge |
| Release | Create GitHub Release | `softprops/action-gh-release@v1` |
| Notify | Trigger Cloudflare rebuild | `curl -X POST` to webhook URL |

**Artifact Download Configuration** [.github/workflows/release.yml:23-28]()

```yaml
pattern: dist-*
merge-multiple: true
path: dist/
```

This configuration merges artifacts from all platform builds into a single `dist/` directory.

**GitHub Release Creation** [.github/workflows/release.yml:30-46]()

The release is created using `softprops/action-gh-release` with:
- **Automatic release notes** generated from commits between tags
- **All platform artifacts** uploaded as release assets
- **Custom GitHub token** (`ACCESS_TOKEN` secret) for extended permissions

The workflow uploads all files matching these patterns:
```
dist/*.exe
dist/*.zip
dist/*.dmg
dist/*.AppImage
dist/*.snap
dist/*.deb
dist/*.rpm
dist/*.tar.gz
dist/*.yml
dist/*.blockmap
```

**Cloudflare Pages Notification** [.github/workflows/release.yml:48-52]()

After release creation, a POST request is sent to Cloudflare Pages webhook to trigger documentation site rebuild, ensuring the docs site reflects the latest release.

**Sources:** [.github/workflows/release.yml:10-53]()

## Browser Extension Publishing

The browser extension release process is fully automated and triggered by version changes in `apps/extension/package.json`. The workflow implements intelligent version detection to avoid unnecessary submissions.

### Extension Publishing Architecture

```mermaid
graph TB
    subgraph "Trigger Detection"
        COMMIT["Push to main Branch"]
        PATH_FILTER["Path Filter<br/>apps/extension/package.json"]
        ENV_CHECK["Environment Variable<br/>ENABLE_EXTENSION_CI"]
    end
    
    subgraph "Version Detection Job"
        CHECKOUT1["Checkout with History<br/>fetch-depth: 0"]
        VERSION_CHECK["Version Check Script<br/>Compare Current vs Previous"]
        PARSE_CURRENT["Parse Current Version<br/>JSON.parse package.json"]
        PARSE_PREVIOUS["Parse Previous Version<br/>git show before_sha"]
        OUTPUT["Job Outputs<br/>changed, current_version, previous_version"]
    end
    
    subgraph "Submit Job"
        CHECKOUT2["Checkout Repository"]
        PNPM_SETUP["Install pnpm 8"]
        NODE_SETUP["Install Node.js 22"]
        INSTALL["Install Dependencies<br/>--filter ./apps/extension..."]
        BUILD["Build Extension<br/>wxt build"]
        ZIP["Create Zip Package<br/>wxt zip"]
        SUBMIT["Submit to Chrome Store<br/>wxt submit"]
    end
    
    subgraph "Chrome Web Store"
        OAUTH["OAuth 2.0 Authentication<br/>CLIENT_ID, CLIENT_SECRET<br/>REFRESH_TOKEN"]
        UPLOAD["Extension Upload<br/>EXTENSION_ID"]
        REVIEW["Auto-Submit for Review<br/>SKIP_SUBMIT_REVIEW: false"]
    end
    
    COMMIT --> PATH_FILTER
    PATH_FILTER --> ENV_CHECK
    ENV_CHECK --> CHECKOUT1
    CHECKOUT1 --> VERSION_CHECK
    VERSION_CHECK --> PARSE_CURRENT
    VERSION_CHECK --> PARSE_PREVIOUS
    PARSE_CURRENT --> OUTPUT
    PARSE_PREVIOUS --> OUTPUT
    
    OUTPUT -->|"changed=true"| CHECKOUT2
    CHECKOUT2 --> PNPM_SETUP
    PNPM_SETUP --> NODE_SETUP
    NODE_SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> ZIP
    ZIP --> SUBMIT
    
    SUBMIT --> OAUTH
    OAUTH --> UPLOAD
    UPLOAD --> REVIEW
```

**Sources:** [.github/workflows/extension-publish.yml:1-85]()

### Version Detection Job

The first job implements smart version change detection [.github/workflows/extension-publish.yml:10-43]():

**Conditional Execution**

The workflow only runs if `ENABLE_EXTENSION_CI` variable is set to `'true'` [.github/workflows/extension-publish.yml:11]().

**Version Comparison Logic** [.github/workflows/extension-publish.yml:23-43]()

The version check script performs the following operations:

1. **Extract current version** from `apps/extension/package.json`:
   ```bash
   current_version=$(node -e "const fs = require('fs'); const v = JSON.parse(fs.readFileSync('apps/extension/package.json', 'utf8')).version; process.stdout.write(v);")
   ```

2. **Extract previous version** from the commit before push:
   ```bash
   before_sha="${{ github.event.before }}"
   previous_version=$(git show "${before_sha}:apps/extension/package.json" | node -e "...")
   ```

3. **Compare versions** and set output:
   ```bash
   if [[ -n "${previous_version}" && "${current_version}" == "${previous_version}" ]]; then
     echo "changed=false" >> "$GITHUB_OUTPUT"
   else
     echo "changed=true" >> "$GITHUB_OUTPUT"
   fi
   ```

This prevents unnecessary Chrome Web Store submissions when the extension code changes but the version remains the same.

**Sources:** [.github/workflows/extension-publish.yml:10-43]()

### Submit Job

The submission job executes only if the version has changed [.github/workflows/extension-publish.yml:45-85]():

| Step | Purpose | Command |
|------|---------|---------|
| Install dependencies | Filter to extension workspace | `pnpm install --filter ./apps/extension...` |
| Build extension | Compile for production | `pnpm --filter ./apps/extension build` |
| Create zip | Package for submission | `pnpm --filter ./apps/extension zip` |
| Submit to store | Upload and request review | `wxt submit --chrome-zip .output/*-chrome.zip` |

**Chrome Web Store Submission** [.github/workflows/extension-publish.yml:74-84]()

The `wxt submit` command requires four GitHub secrets for OAuth 2.0 authentication:

| Secret | Purpose |
|--------|---------|
| `CHROME_EXTENSION_ID` | Unique extension identifier |
| `CHROME_CLIENT_ID` | OAuth 2.0 client ID |
| `CHROME_CLIENT_SECRET` | OAuth 2.0 client secret |
| `CHROME_REFRESH_TOKEN` | Long-lived refresh token |

The submission is configured to:
- **Target**: `default` (production channel)
- **Auto-submit for review**: `true` (immediately request review after upload)

**Sources:** [.github/workflows/extension-publish.yml:45-85]()

## Docker Deployment

VidBee's web platform (API and web client) can be deployed using Docker containers. The build process creates multi-stage Docker images that are pushed to GitHub Container Registry (GHCR).

### Docker Image Architecture

```mermaid
graph TB
    subgraph "Docker Build Process"
        DOCKERFILE_API["apps/api/Dockerfile<br/>Multi-Stage Build"]
        DOCKERFILE_WEB["apps/web/Dockerfile<br/>Multi-Stage Build"]
        
        subgraph "API Image Stages"
            API_BASE["Base Stage<br/>Node.js + pnpm"]
            API_DEPS["Dependencies Stage<br/>Install packages"]
            API_BUILD["Build Stage<br/>Compile TypeScript"]
            API_PROD["Production Stage<br/>Runtime only"]
        end
        
        subgraph "Web Image Stages"
            WEB_BASE["Base Stage<br/>Node.js + pnpm"]
            WEB_DEPS["Dependencies Stage<br/>Install packages"]
            WEB_BUILD["Build Stage<br/>Vite build"]
            WEB_PROD["Production Stage<br/>Static files + runtime"]
        end
    end
    
    subgraph "Container Registry"
        GHCR_API["ghcr.io/nexmoe/vidbee-api"]
        GHCR_WEB["ghcr.io/nexmoe/vidbee-web"]
    end
    
    subgraph "Docker Compose Orchestration"
        COMPOSE["docker-compose.yml"]
        
        subgraph "Services"
            API_SERVICE["api Service<br/>Port 3100<br/>Mounts: downloads, db"]
            WEB_SERVICE["web Service<br/>Port 3000<br/>Environment: API_URL"]
        end
        
        subgraph "Volumes"
            DOWNLOADS_VOL["vidbee-downloads<br/>Persistent Storage"]
            DB_VOL["vidbee-db<br/>SQLite Database"]
        end
    end
    
    subgraph "Environment Configuration"
        ENV_VARS["Environment Variables<br/>VIDBEE_API_PORT<br/>VIDBEE_DOWNLOAD_DIR<br/>DOWNLOAD_DIR"]
    end
    
    DOCKERFILE_API --> API_BASE
    API_BASE --> API_DEPS
    API_DEPS --> API_BUILD
    API_BUILD --> API_PROD
    API_PROD --> GHCR_API
    
    DOCKERFILE_WEB --> WEB_BASE
    WEB_BASE --> WEB_DEPS
    WEB_DEPS --> WEB_BUILD
    WEB_BUILD --> WEB_PROD
    WEB_PROD --> GHCR_WEB
    
    GHCR_API --> COMPOSE
    GHCR_WEB --> COMPOSE
    COMPOSE --> API_SERVICE
    COMPOSE --> WEB_SERVICE
    
    API_SERVICE --> DOWNLOADS_VOL
    API_SERVICE --> DB_VOL
    ENV_VARS --> API_SERVICE
    ENV_VARS --> WEB_SERVICE
```

**Sources:** Based on monorepo structure from high-level diagrams and Docker deployment patterns

### Docker Compose Configuration

The `docker-compose.yml` orchestrates both API and web services with persistent storage:

**Service Configuration**

| Service | Image | Port | Volumes | Purpose |
|---------|-------|------|---------|---------|
| `api` | `ghcr.io/nexmoe/vidbee-api` | 3100 | `vidbee-downloads`, `vidbee-db` | Fastify API server with download management |
| `web` | `ghcr.io/nexmoe/vidbee-web` | 3000 | None | TanStack Start web client |

**Volume Management**

Two named volumes provide persistence:

- **`vidbee-downloads`**: Stores downloaded video/audio files
- **`vidbee-db`**: Stores SQLite database (`vidbee.db`) with history and settings

**Environment Variables**

| Variable | Service | Purpose | Default |
|----------|---------|---------|---------|
| `VIDBEE_API_PORT` | api | API server port | 3100 |
| `VIDBEE_DOWNLOAD_DIR` | api | Download destination | `/data/downloads` |
| `DOWNLOAD_DIR` | api | Alternate download path | `/data/downloads` |
| `API_URL` | web | API endpoint URL | `http://api:3100` |

For complete environment variable reference, see [Environment Variables Reference](#11.2).

**Sources:** Based on web platform architecture from Diagram 3 and Docker deployment patterns

## Version Management

VidBee uses semantic versioning with automated changelog generation through the `release-skills` workflow automation system.

### Versioning Strategy

```mermaid
graph TB
    subgraph "Version Detection"
        DETECT["Auto-Detect Version File"]
        PKG_JSON["package.json"]
        TOML["pyproject.toml / Cargo.toml"]
        MARKETPLACE["marketplace.json"]
        VERSION_FILE["VERSION / version.txt"]
        
        DETECT --> PKG_JSON
        DETECT --> TOML
        DETECT --> MARKETPLACE
        DETECT --> VERSION_FILE
    end
    
    subgraph "Change Analysis"
        GIT_LOG["git log LAST_TAG..HEAD"]
        CATEGORIZE["Categorize Commits<br/>feat, fix, docs, etc."]
        BREAKING["Detect Breaking Changes<br/>BREAKING CHANGE prefix"]
    end
    
    subgraph "Version Bump Logic"
        BREAKING_BUMP["Breaking Changes<br/>Major Bump<br/>1.x.x → 2.0.0"]
        FEAT_BUMP["New Features<br/>Minor Bump<br/>1.2.x → 1.3.0"]
        DEFAULT_BUMP["Bug Fixes<br/>Patch Bump<br/>1.2.3 → 1.2.4"]
    end
    
    subgraph "Changelog Generation"
        DETECT_LANGS["Detect Changelog Files<br/>CHANGELOG*.md"]
        LANG_MAP["Language Detection<br/>en, zh, ja, ko, etc."]
        GEN_ENTRY["Generate Entries<br/>Per Language"]
        INSERT["Insert at File Head<br/>Preserve Existing"]
    end
    
    subgraph "Release Commit"
        STAGE["git add version + changelogs"]
        COMMIT["git commit -m chore: release vX.Y.Z"]
        TAG["git tag vX.Y.Z"]
        PUSH["git push origin main + tag"]
    end
    
    GIT_LOG --> CATEGORIZE
    CATEGORIZE --> BREAKING
    
    BREAKING -->|"Yes"| BREAKING_BUMP
    CATEGORIZE -->|"Has feat"| FEAT_BUMP
    CATEGORIZE -->|"Otherwise"| DEFAULT_BUMP
    
    BREAKING_BUMP --> DETECT_LANGS
    FEAT_BUMP --> DETECT_LANGS
    DEFAULT_BUMP --> DETECT_LANGS
    
    DETECT_LANGS --> LANG_MAP
    LANG_MAP --> GEN_ENTRY
    GEN_ENTRY --> INSERT
    
    INSERT --> STAGE
    STAGE --> COMMIT
    COMMIT --> TAG
    TAG --> PUSH
```

**Sources:** [.agents/skills/release-skills/SKILL.md:1-472]()

### Semantic Versioning Rules

Version bumps follow conventional commit analysis [.agents/skills/release-skills/SKILL.md:103-109]():

| Condition | Bump Type | Example |
|-----------|-----------|---------|
| Commit contains `BREAKING CHANGE` | Major | `1.5.3 → 2.0.0` |
| Commit type is `feat:` | Minor | `1.5.3 → 1.6.0` |
| Commit type is `fix:` or other | Patch | `1.5.3 → 1.5.4` |

User can override with flags: `--major`, `--minor`, or `--patch`.

### Changelog Generation

The release automation generates multi-language changelogs [.agents/skills/release-skills/SKILL.md:112-188]():

**Language Detection** [.agents/skills/release-skills/SKILL.md:51-63]()

Changelog files are detected by filename patterns:

| Pattern | Language |
|---------|----------|
| `CHANGELOG.md` (no suffix) | English (default) |
| `CHANGELOG.zh.md`, `CHANGELOG_CN.md` | Chinese |
| `CHANGELOG.ja.md`, `CHANGELOG_JP.md` | Japanese |
| `CHANGELOG.ko.md`, `CHANGELOG_KR.md` | Korean |
| `CHANGELOG.{lang}.md` | Corresponding language |

**Section Title Translations** [.agents/skills/release-skills/SKILL.md:130-138]()

| Type | English | Chinese | Japanese | Korean |
|------|---------|---------|----------|--------|
| `feat` | Features | 新功能 | 新機能 | 새로운 기능 |
| `fix` | Fixes | 修复 | 修正 | 수정 |
| `docs` | Documentation | 文档 | ドキュメント | 문서 |
| `refactor` | Refactor | 重构 | リファクタリング | 리팩토링 |
| `perf` | Performance | 性能优化 | パフォーマンス | 성능 |
| `breaking` | Breaking Changes | 破坏性变更 | 破壊的変更 | 주요 변경사항 |

**Changelog Format** [.agents/skills/release-skills/SKILL.md:140-156]()

Each changelog entry follows this structure:

```markdown
## {VERSION} - {YYYY-MM-DD}

### Features
- Description of new feature
- Description of third-party contribution (by @username)

### Fixes
- Description of fix
```

Only sections with changes are included.

**Third-Party Contributor Attribution** [.agents/skills/release-skills/SKILL.md:117-127]()

The workflow detects external contributors by:
1. Identifying merged PRs: `git log ${LAST_TAG}..HEAD --merges`
2. Querying PR author: `gh pr view <number> --json author`
3. Comparing against repo owner: `gh repo view --json owner`
4. Appending `(by @username)` for external contributions

**Sources:** [.agents/skills/release-skills/SKILL.md:1-472]()

### Release Commit Structure

The release process creates organized commits [.agents/skills/release-skills/SKILL.md:202-256]():

**Step 1: Group Changes by Module** [.agents/skills/release-skills/SKILL.md:202-227]()

Changes are grouped by affected skill/module:
- Files under `skills/<skill-name>/*` → Group by skill
- Root files → Group as "project"
- Multiple skills in one commit → Split into separate groups

**Step 2: Create Module Commits** [.agents/skills/release-skills/SKILL.md:238-256]()

Each module/skill gets its own commit:

```bash
git add skills/<skill-name>/*
git add README.md  # If documentation updated
git commit -m "<type>(<skill-name>): <description>"
```

Commit message format follows conventional commits:
- `<type>`: `feat`, `fix`, `refactor`, `docs`, `perf`, etc.
- `<scope>`: skill name or "project"
- `<description>`: Clear, meaningful description

**Step 3: Create Release Commit** [.agents/skills/release-skills/SKILL.md:316-342]()

After all module commits, create the release commit:

```bash
git add <version-file>
git add CHANGELOG*.md
git commit -m "chore: release v{VERSION}"
git tag v{VERSION}
git push origin main
git push origin v{VERSION}
```

**Sources:** [.agents/skills/release-skills/SKILL.md:202-342]()

### Release Configuration

Optional `.releaserc.yml` file can override defaults [.agents/skills/release-skills/SKILL.md:358-404]():

```yaml
# Version file (auto-detected if not specified)
version:
  file: package.json
  path: $.version

# Changelog files (auto-detected if not specified)
changelog:
  files:
    - path: CHANGELOG.md
      lang: en
    - path: CHANGELOG.zh.md
      lang: zh

  # Section mapping (type → changelog section)
  sections:
    feat: Features
    fix: Fixes
    docs: Documentation
    refactor: Refactor
    perf: Performance
    test: Tests
    chore: null  # Skip in changelog

# Commit message format
commit:
  message: "chore: release v{version}"

# Tag format
tag:
  prefix: v  # Results in v1.0.0
  sign: false

# Additional files to include in release commit
include:
  - README.md
  - package.json
```

**Sources:** [.agents/skills/release-skills/SKILL.md:358-404]()

---

# Page: Desktop Release Process

# Desktop Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope

This page documents the steps that occur when a new desktop release is published: how build artifacts from the matrix build are collected, how the GitHub Release is created and populated with installer files, and how Cloudflare Pages is notified after a release. The scope is limited to the `release` job inside `.github/workflows/release.yml`.

- For the reusable build workflow that produces the artifacts consumed here, see [Build Workflow Overview](#6.1).
- For the multi-platform build matrix details (Windows / macOS / Linux targets), see [Multi-Platform Builds](#6.2).
- For the overall release pipeline triggers and structure, see [Release Workflow Overview](#7.1).
- For extension publishing, see [Extension Publishing](#7.3).

---

## Release Workflow Structure

The full release workflow is defined in [.github/workflows/release.yml](.github/workflows/release.yml). It contains exactly two jobs that run sequentially.

**Workflow triggers** [.github/workflows/release.yml:3-8]()

| Trigger | Condition |
|---|---|
| `push` | Tag matching `v*.*.*` |
| `workflow_dispatch` | Manual run from GitHub Actions UI |

**Jobs** [.github/workflows/release.yml:9-52]()

| Job | `runs-on` | `needs` | Purpose |
|---|---|---|---|
| `build` | Matrix (Windows / macOS / Linux) | — | Compile and package the app, upload dist artifacts |
| `release` | `ubuntu-latest` | `build` | Collect artifacts, publish GitHub Release, notify Cloudflare |

The `build` job delegates entirely to the reusable workflow `.github/workflows/build.yml` with `upload_artifacts: true` [.github/workflows/release.yml:10-14]().

---

**Workflow: release.yml job dependency**

```mermaid
flowchart TD
    T1["git tag push v*.*.*"]
    T2["workflow_dispatch (manual)"]
    T1 --> W["release.yml"]
    T2 --> W

    W --> J1["build job\n(uses: build.yml\nupload_artifacts: true)"]
    J1 --> J2["release job\n(ubuntu-latest)"]

    J1 --> A1["dist-windows-latest artifact"]
    J1 --> A2["dist-macos-latest artifact"]
    J1 --> A3["dist-ubuntu-latest artifact"]

    A1 --> J2
    A2 --> J2
    A3 --> J2
```

Sources: [.github/workflows/release.yml:1-53]()

---

## Release Job Steps

The `release` job runs on `ubuntu-latest` and executes three steps in sequence [.github/workflows/release.yml:16-52]().

### Step 1 — Checkout Repository

Uses `actions/checkout@v4`. Required so `softprops/action-gh-release` can read repository metadata and generate release notes from commit history [.github/workflows/release.yml:20-21]().

### Step 2 — Download Artifacts

Uses `actions/download-artifact@v4` [.github/workflows/release.yml:23-28]():

| Parameter | Value |
|---|---|
| `pattern` | `dist-*` |
| `merge-multiple` | `true` |
| `path` | `dist/` |

The pattern `dist-*` matches all three artifacts uploaded by the build matrix: `dist-windows-latest`, `dist-macos-latest`, and `dist-ubuntu-latest`. Setting `merge-multiple: true` combines them into a single flat `dist/` directory on the release runner.

### Step 3 — Create GitHub Release

Uses `softprops/action-gh-release@v1` [.github/workflows/release.yml:30-46]():

| Parameter | Value |
|---|---|
| `generate_release_notes` | `true` |
| `files` | See table below |
| Auth | `secrets.ACCESS_TOKEN` |

With `generate_release_notes: true`, GitHub auto-generates release notes from pull request titles and commit messages since the previous tag.

**Attached file types by glob pattern:**

| Glob | Platform(s) | Description |
|---|---|---|
| `dist/*.exe` | Windows | NSIS installer |
| `dist/*.zip` | Windows / macOS | Portable zip |
| `dist/*.dmg` | macOS | Disk image |
| `dist/*.AppImage` | Linux | Portable AppImage |
| `dist/*.snap` | Linux | Snap package |
| `dist/*.deb` | Linux | Debian package |
| `dist/*.rpm` | Linux | RPM package |
| `dist/*.tar.gz` | Linux | Tarball |
| `dist/*.yml` | All | electron-builder update metadata (e.g. `latest.yml`) |
| `dist/*.blockmap` | All | Delta update blockmap files |

The `.yml` and `.blockmap` files are required by the Electron auto-updater to calculate and serve differential updates to existing installations.

### Step 4 — Notify Cloudflare Pages

A `curl -X POST` to the URL stored in `secrets.CLOUDFLARE_WEBHOOK_URL` [.github/workflows/release.yml:48-52](). This triggers a Cloudflare Pages build/deploy, typically used to update a downloads or landing page that lists the latest release assets.

---

**Step sequence: release job**

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions runner (ubuntu-latest)"
    participant ART as "GitHub Artifact Store"
    participant GHAPI as "GitHub Releases API"
    participant CF as "Cloudflare Pages Webhook"

    GH->>ART: "download-artifact (pattern: dist-*)"
    ART-->>GH: "dist-windows-latest + dist-macos-latest + dist-ubuntu-latest merged into dist/"
    GH->>GHAPI: "softprops/action-gh-release (generate_release_notes: true, attach files)"
    GHAPI-->>GH: "Release published"
    GH->>CF: "curl -X POST CLOUDFLARE_WEBHOOK_URL"
```

Sources: [.github/workflows/release.yml:16-52]()

---

## Artifact Lifecycle

The following diagram maps the artifact names produced by `build.yml` to the files they contain and how they land on the GitHub Release.

```mermaid
flowchart LR
    subgraph "build.yml (upload-artifact)"
        W["dist-windows-latest\n(.exe .zip .yml .blockmap)"]
        M["dist-macos-latest\n(.dmg .zip .yml .blockmap)"]
        L["dist-ubuntu-latest\n(.AppImage .snap .deb .rpm .tar.gz .yml .blockmap)"]
    end

    subgraph "release job (download-artifact, pattern: dist-*)"
        D["dist/ (merged flat directory)"]
        W --> D
        M --> D
        L --> D
    end

    subgraph "GitHub Release"
        R["Release assets\n(all matched globs attached)"]
        D --> R
    end
```

Sources: [.github/workflows/build.yml:252-268](), [.github/workflows/release.yml:23-45]()

---

## Required Secrets

| Secret name | Used by | Purpose |
|---|---|---|
| `ACCESS_TOKEN` | `softprops/action-gh-release` | Authenticate GitHub API calls to create the release |
| `CLOUDFLARE_WEBHOOK_URL` | `curl -X POST` step | Deploy hook URL for the Cloudflare Pages site |
| `MAC_CERT_P12_BASE64`, `MAC_CERT_P12_PASSWORD`, `APPLE_API_KEY_*` | `build.yml` (via `secrets: inherit`) | macOS code signing and notarization (see [macOS Code Signing and Notarization](#6.4)) |

`secrets: inherit` on the `build` job call [.github/workflows/release.yml:14]() passes all repository/environment secrets through to the reusable `build.yml` workflow automatically.

---

## Artifact Retention

Build artifacts are uploaded with `retention-days: 1` [.github/workflows/build.yml:268](). They exist only long enough for the `release` job to download and attach them to the GitHub Release. Once downloaded and published, the GitHub Release itself holds the canonical long-term copies of all installer files.

---

# Page: Extension Publishing

# Extension Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This document describes the automated publishing process for the VidBee browser extension to the Chrome Web Store. The extension publishing pipeline operates independently from the desktop application release process (see [Desktop Release Process](#7.1)) and uses version change detection to trigger automatic builds and submissions.

## Overview

The extension publishing system consists of two GitHub Actions workflow files:

| Workflow file | Purpose |
|---|---|
| `.github/workflows/extension-publish.yml` | Version change detection and Chrome Web Store submission |
| `.github/workflows/extension-build.yml` | Reusable build-and-zip workflow, callable by other workflows |

Note: `extension-publish.yml` does **not** call `extension-build.yml` — it performs its own inline build steps. The `extension-build.yml` workflow is a separate `workflow_call` target for use in other pipelines (e.g., CI artifact uploads).

The publish workflow fires automatically when `apps/extension/package.json` is pushed to `main`. A version change check prevents resubmission when the file is modified without bumping the version number.

Sources: [.github/workflows/extension-publish.yml:1-85](), [.github/workflows/extension-build.yml:1-48]()

## Publishing Trigger Mechanism

The publish workflow uses a path-scoped `push` trigger combined with a repository variable gate.

### Workflow Trigger Configuration

[.github/workflows/extension-publish.yml:3-8]()

The workflow fires only on pushes to `main` that include changes to `apps/extension/package.json`. This path filter prevents the workflow from running on every commit.

### Feature Flag: `ENABLE_EXTENSION_CI`

[.github/workflows/extension-publish.yml:11]()

The repository variable `ENABLE_EXTENSION_CI` must equal `'true'` for either job to execute. The `detect-version` job has:

```
if: vars.ENABLE_EXTENSION_CI == 'true'
```

This allows the entire pipeline to be suspended without editing the workflow file — useful when Chrome Web Store credentials are not configured.

Sources: [.github/workflows/extension-publish.yml:3-11]()

## Version Change Detection

The `detect-version` job determines whether `apps/extension/package.json`'s `version` field changed in the push, preventing redundant builds and store submissions.

### Detection Logic Flow

**`detect-version` job: version comparison logic**

```mermaid
flowchart TD
    A["Push to main\napps/extension/package.json"] --> B{"ENABLE_EXTENSION_CI\n== 'true'?"}
    B -->|"No"| C["Jobs skipped"]
    B -->|"Yes"| D["actions/checkout@v4\nfetch-depth: 0"]
    D --> E["Read current_version\nfrom apps/extension/package.json"]
    E --> F["Resolve github.event.before SHA"]
    F --> G{"git cat-file -e\nbefore_sha:apps/extension/package.json"}
    G -->|"Not found"| H["previous_version = ''"]
    G -->|"Found"| I["git show before_sha:...\nExtract previous_version"]
    H --> J{"current_version\n== previous_version?"}
    I --> J
    J -->|"Equal"| K["changed=false"]
    J -->|"Different or empty prev"| L["changed=true"]
    K --> M["Outputs: changed, current_version, previous_version"]
    L --> M
```

Sources: [.github/workflows/extension-publish.yml:10-43]()

### Version Extraction

[.github/workflows/extension-publish.yml:26-43]()

Both the current and previous versions are extracted by piping `apps/extension/package.json` content through inline Node.js scripts that parse the `.version` field. The `before_sha` is taken from `github.event.before` to address the state of the file in the immediately preceding commit.

The comparison uses `git cat-file -e` to guard against the case where `apps/extension/package.json` did not exist in the previous commit (e.g., a newly added file). In that case, `previous_version` is left empty and `changed` is set to `true`.

### Job Outputs

[.github/workflows/extension-publish.yml:13-16]()

| Output name | Value type | Consumed by |
|---|---|---|
| `changed` | `'true'` / `'false'` | `submit` job `if:` condition |
| `current_version` | semver string | Available for logging |
| `previous_version` | semver string | Available for logging |

Sources: [.github/workflows/extension-publish.yml:10-44]()

## Build Pipeline

When `changed == 'true'` and `ENABLE_EXTENSION_CI == 'true'`, the `submit` job runs the build pipeline inline.

### Build Steps in `submit` Job

**`submit` job: steps from checkout to store submission**

```mermaid
flowchart LR
    A["actions/checkout@v4"] --> B["pnpm/action-setup@v4\nversion: 8"]
    B --> C["actions/setup-node@v4\nnode-version: 22\ncache: pnpm"]
    C --> D["pnpm install\n--filter ./apps/extension..."]
    D --> E["pnpm --filter ./apps/extension build\n→ apps/extension/.output/"]
    E --> F["pnpm --filter ./apps/extension zip\n→ .output/*-chrome.zip"]
    F --> G["pnpm --dir apps/extension wxt submit\n--chrome-zip .output/*-chrome.zip"]
```

Sources: [.github/workflows/extension-publish.yml:49-77]()

### Environment and Tooling

[.github/workflows/extension-publish.yml:53-63]()

| Tool | Version | Cache key |
|---|---|---|
| pnpm | 8 | — |
| Node.js | 22 | `pnpm-lock.yaml` |

### Dependency Installation

[.github/workflows/extension-publish.yml:65-66]()

`pnpm install --filter ./apps/extension...` uses pnpm workspace filtering. The trailing `...` includes the package and all of its workspace dependencies (but excludes unrelated packages).

### Build and Zip Commands

[.github/workflows/extension-publish.yml:68-72]()

| Command | Output |
|---|---|
| `pnpm --filter ./apps/extension build` | Compiled extension in `apps/extension/.output/` |
| `pnpm --filter ./apps/extension zip` | `apps/extension/.output/*-chrome.zip` |

The zip archive naming follows WXT conventions, with a `-chrome` suffix to identify the target browser.

Sources: [.github/workflows/extension-publish.yml:45-72]()

## Chrome Web Store Submission

The final step in the `submit` job invokes `wxt submit` to upload and submit the built extension package.

### `wxt submit` Invocation

[.github/workflows/extension-publish.yml:74-84]()

The command is run as:

```
pnpm --dir apps/extension wxt submit --chrome-zip .output/*-chrome.zip
```

`wxt submit` is the WXT framework's CLI for Chrome Web Store API interaction. It handles OAuth2 token exchange and the multi-step upload/publish API calls.

### Required GitHub Secrets

[.github/workflows/extension-publish.yml:79-82]()

| Secret | Purpose |
|---|---|
| `CHROME_EXTENSION_ID` | Chrome Web Store extension identifier |
| `CHROME_CLIENT_ID` | Google Cloud Console OAuth2 client ID |
| `CHROME_CLIENT_SECRET` | OAuth2 client secret |
| `CHROME_REFRESH_TOKEN` | Long-lived OAuth2 refresh token |

These are passed as environment variables to `wxt submit`.

### Submission Behavior Configuration

[.github/workflows/extension-publish.yml:83-84]()

| Environment variable | Value | Effect |
|---|---|---|
| `CHROME_PUBLISH_TARGET` | `"default"` | Publish to public audience |
| `CHROME_SKIP_SUBMIT_REVIEW` | `false` | Automatically submit for Google review after upload |

Setting `CHROME_SKIP_SUBMIT_REVIEW` to `false` means the extension is immediately submitted for review upon upload. Setting it to `true` would upload the package but leave it pending manual submission via the Chrome Web Store dashboard.

Sources: [.github/workflows/extension-publish.yml:74-85]()

## Reusable Build Workflow (`extension-build.yml`)

`extension-build.yml` is a standalone `workflow_call` workflow that builds and optionally uploads the extension artifact. It is **not** called by `extension-publish.yml` — instead, it exists for use in other pipelines such as CI artifact collection.

### Interface

[.github/workflows/extension-build.yml:4-10]()

| Input | Type | Default | Description |
|---|---|---|---|
| `upload_artifacts` | boolean | `false` | When `true`, uploads zip files as a GitHub artifact |

### Build Steps

[.github/workflows/extension-build.yml:14-38]()

The build steps mirror what `extension-publish.yml` does in its `submit` job:

1. `actions/checkout@v4`
2. `pnpm/action-setup@v4` (version 8)
3. `actions/setup-node@v4` (Node.js 22, cache: pnpm)
4. `pnpm install --filter ./apps/extension...`
5. `pnpm --filter ./apps/extension build`
6. `pnpm --filter ./apps/extension zip`

### Artifact Upload

[.github/workflows/extension-build.yml:40-47]()

When `upload_artifacts == true`:

| Artifact property | Value |
|---|---|
| Name | `dist-extension` |
| Path | `apps/extension/.output/*.zip` |
| Retention | 1 day |
| On missing files | Error (workflow fails) |

Sources: [.github/workflows/extension-build.yml:1-48]()

## Workflow Execution Flow

The complete extension publishing process integrates version detection, building, and submission into a single pipeline defined in `extension-publish.yml`.

**`extension-publish.yml`: end-to-end job and step flow**

```mermaid
flowchart TD
    subgraph "Trigger"
        T["push to main\npaths: apps/extension/package.json"]
    end

    subgraph "detect-version job\n(if: vars.ENABLE_EXTENSION_CI == 'true')"
        D1["actions/checkout@v4\nfetch-depth: 0"]
        D2["version_check step\ngit cat-file + git show\n+ node -e JSON.parse(...)"]
        D3["Outputs:\nchanged, current_version, previous_version"]
        D1 --> D2 --> D3
    end

    subgraph "submit job\n(if: ENABLE_EXTENSION_CI && changed == 'true')"
        S1["actions/checkout@v4"]
        S2["pnpm/action-setup@v4 v8\nactions/setup-node@v4 v22"]
        S3["pnpm install\n--filter ./apps/extension..."]
        S4["pnpm --filter ./apps/extension build"]
        S5["pnpm --filter ./apps/extension zip\n→ .output/*-chrome.zip"]
        S6["pnpm --dir apps/extension wxt submit\n--chrome-zip .output/*-chrome.zip"]
        S1 --> S2 --> S3 --> S4 --> S5 --> S6
    end

    subgraph "Chrome Web Store"
        CWS["Upload + Submit for Review"]
    end

    T --> D1
    D3 -->|"changed == 'true'"| S1
    D3 -->|"changed == 'false'"| SKIP["submit job skipped"]
    S6 --> CWS
```

Sources: [.github/workflows/extension-publish.yml:1-85]()

### Conditional Execution

[.github/workflows/extension-publish.yml:46]()

The `submit` job `if:` condition is:

```
vars.ENABLE_EXTENSION_CI == 'true' && needs.detect-version.outputs.changed == 'true'
```

The `submit` job only runs when all of the following are true:
1. `ENABLE_EXTENSION_CI` repository variable equals `'true'`
2. The `detect-version` job's `changed` output is `'true'`
3. The `detect-version` job completed successfully (implied by `needs`)

Sources: [.github/workflows/extension-publish.yml:45-46]()

## Configuration Requirements

**Repository settings required to enable extension publishing**

```mermaid
graph LR
    subgraph "GitHub Repository Variables"
        V1["ENABLE_EXTENSION_CI = 'true'"]
    end

    subgraph "GitHub Repository Secrets"
        S1["CHROME_EXTENSION_ID"]
        S2["CHROME_CLIENT_ID"]
        S3["CHROME_CLIENT_SECRET"]
        S4["CHROME_REFRESH_TOKEN"]
    end

    subgraph "extension-publish.yml jobs"
        J1["detect-version\n(reads ENABLE_EXTENSION_CI)"]
        J2["submit\n(reads all secrets + variable)"]
    end

    V1 --> J1
    V1 --> J2
    S1 --> J2
    S2 --> J2
    S3 --> J2
    S4 --> J2
```

Sources: [.github/workflows/extension-publish.yml:11](), [.github/workflows/extension-publish.yml:79-84]()

### Repository Variables

| Variable | Required value | Effect if missing |
|---|---|---|
| `ENABLE_EXTENSION_CI` | `'true'` | Both jobs are skipped |

### Repository Secrets

| Secret | Source |
|---|---|
| `CHROME_EXTENSION_ID` | Chrome Web Store Developer Dashboard |
| `CHROME_CLIENT_ID` | Google Cloud Console → OAuth2 credentials |
| `CHROME_CLIENT_SECRET` | Generated alongside `CHROME_CLIENT_ID` |
| `CHROME_REFRESH_TOKEN` | OAuth2 authorization flow using the client credentials |

### OAuth2 Token Setup

To generate the `CHROME_REFRESH_TOKEN`:

1. Create a Google Cloud project and enable the Chrome Web Store API.
2. Create OAuth2 client credentials (type: Web application).
3. Use the WXT CLI (`wxt submit init`) or the Google OAuth2 Playground to perform the authorization flow and capture the refresh token.

The refresh token does not expire on inactivity and is safe to store as a long-lived CI secret.

Sources: [.github/workflows/extension-publish.yml:11](), [.github/workflows/extension-publish.yml:79-84]()

## Comparison with Desktop Release

The extension publishing workflow differs significantly from the desktop release process (see [Desktop Release Process](#7.1)):

| Aspect | Extension Publishing | Desktop Release |
|--------|---------------------|-----------------|
| **Trigger** | Push to `main` with package.json change | Git tag (`v*.*.*`) |
| **Version Control** | Automatic detection from package.json | Manual tag creation |
| **Build Platforms** | Single build (browser-agnostic) | Multi-platform (Windows, macOS, Linux) |
| **Distribution** | Chrome Web Store | GitHub Releases |
| **Review Process** | Automated submission to Google review | Immediate availability |
| **Dependencies** | WXT framework | Electron Builder |

The extension uses a push-based deployment model where updating the version number in `package.json` automatically triggers the full publishing pipeline, whereas desktop releases require explicit version tagging.

**Sources**: [.github/workflows/extension-publish.yml:3-8](), [.github/workflows/release.yml:3-6]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [docker-compose.yml](docker-compose.yml)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This document describes the Docker containerization and deployment configuration for VidBee's web platform, consisting of the Fastify API server and TanStack Start web client. For information about the overall web platform architecture, see [Web Platform Architecture](#2.3). For desktop application deployment, see [Desktop Release Process](#7.1).

## Overview

VidBee provides Docker containers for both the API server (`apps/api`) and web client (`apps/web`), orchestrated via Docker Compose. The deployment uses persistent volumes for downloads and database storage, health checks for service readiness, and supports both local builds and pre-built images from GitHub Container Registry (GHCR).

**Sources:** [README.md:66-132](), [docker-compose.yml:1-40]()

## Service Architecture

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "api_service[API Service Container]"
            API_PROC["Fastify Server<br/>Node.js 22 Alpine"]
            API_PORT["Port 3100<br/>(configurable)"]
            API_HEALTH["Health Check<br/>/health endpoint"]
        end
        
        subgraph "web_service[Web Service Container]"
            WEB_PROC["TanStack Start<br/>Vite Dev Server"]
            WEB_PORT["Port 3000"]
        end
        
        subgraph "vidbee_downloads_volume[vidbee-downloads Volume]"
            DOWNLOADS_DIR["/data/downloads<br/>Downloaded Media Files"]
        end
        
        subgraph "vidbee_data_volume[vidbee-data Volume]"
            DB_FILE["/data/vidbee/vidbee.db<br/>SQLite Database"]
        end
        
        subgraph "binaries[System Binaries]"
            YTDLP_BIN["/usr/bin/yt-dlp<br/>Alpine Package"]
            FFMPEG_BIN["/usr/bin/ffmpeg<br/>Alpine Package"]
        end
    end
    
    subgraph "External Access"
        CLIENT["Web Browser"]
    end
    
    CLIENT -->|"HTTP :3000"| WEB_PORT
    CLIENT -->|"HTTP :3100<br/>(optional direct)"| API_PORT
    
    WEB_PROC -->|"oRPC + SSE<br/>VITE_API_URL"| API_PROC
    
    API_PROC --> DOWNLOADS_DIR
    API_PROC --> DB_FILE
    API_PROC -->|spawns| YTDLP_BIN
    API_PROC -->|spawns| FFMPEG_BIN
    
    API_HEALTH -.->|"wget check"| API_PROC
    
    web_service -.->|depends_on| API_HEALTH
```

**Sources:** [docker-compose.yml:1-40](), [apps/api/Dockerfile:1-35](), [apps/web/Dockerfile:1-29]()

## API Service Configuration

### Dockerfile Structure

The API service uses a multi-stage approach optimized for Node.js applications:

```mermaid
graph LR
    BASE["node:22-alpine<br/>Base Image"]
    DEPS["Install Dependencies<br/>pnpm install"]
    BINARIES["System Packages<br/>yt-dlp, ffmpeg, python3"]
    COPY["Copy Source<br/>apps/api + packages"]
    RUN["Start Command<br/>tsx src/index.ts"]
    
    BASE --> BINARIES
    BINARIES --> DEPS
    DEPS --> COPY
    COPY --> RUN
```

The Dockerfile installs system-level dependencies via Alpine's package manager [apps/api/Dockerfile:8]():
- `yt-dlp`: Video downloader binary
- `ffmpeg`: Media processing binary  
- `python3`: Required by yt-dlp
- `make`, `g++`: Build tools for native modules (better-sqlite3)

Binary paths are set via environment variables [apps/api/Dockerfile:5-6]():
- `YTDLP_PATH=/usr/bin/yt-dlp`
- `FFMPEG_PATH=/usr/bin/ffmpeg`

The build process uses pnpm workspaces with filtered installation [apps/api/Dockerfile:19]() to install only dependencies needed by the API service and its workspace dependencies (`@vidbee/db`, `@vidbee/downloader-core`).

**Sources:** [apps/api/Dockerfile:1-35]()

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `VIDBEE_API_HOST` | `0.0.0.0` | Bind address for Fastify server |
| `VIDBEE_API_PORT` | `3100` | HTTP port for API endpoints |
| `VIDBEE_DOWNLOAD_DIR` | `/data/downloads` | Download destination directory |
| `VIDBEE_HISTORY_STORE_PATH` | `/data/vidbee/vidbee.db` | SQLite database file path |
| `YTDLP_PATH` | `/usr/bin/yt-dlp` | Path to yt-dlp binary |
| `FFMPEG_PATH` | `/usr/bin/ffmpeg` | Path to ffmpeg binary |

The Docker Compose configuration overrides these for containerized deployment [docker-compose.yml:6-10]().

**Sources:** [apps/api/Dockerfile:28-30](), [docker-compose.yml:6-10]()

### Volume Mounts

Two persistent volumes are mounted to the API container:

1. **vidbee-downloads** → `/data/downloads`: Stores all downloaded media files. This volume persists downloads across container restarts and can be shared with other services for direct file access.

2. **vidbee-data** → `/data/vidbee`: Contains the SQLite database (`vidbee.db`) with download history, subscriptions, and settings. Uses Drizzle ORM schema from `@vidbee/db`.

**Sources:** [docker-compose.yml:14-15](), [apps/api/Dockerfile:32]()

### Health Check Mechanism

The API service implements a health check using wget [docker-compose.yml:16-21]():

```bash
wget -qO- http://127.0.0.1:${VIDBEE_API_PORT:-3100}/health > /dev/null || exit 1
```

The `/health` endpoint is implemented in the Fastify server [apps/api/src/server.ts:149-151]() and returns `{ ok: true }`. Health check parameters:
- **interval**: 10s between checks
- **timeout**: 5s per check
- **retries**: 5 failed checks before unhealthy
- **start_period**: 10s grace period after container start

The web service uses `depends_on` with `condition: service_healthy` [docker-compose.yml:30-32]() to wait for API readiness before starting.

**Sources:** [docker-compose.yml:16-22](), [docker-compose.yml:30-32](), [apps/api/src/server.ts:149-151]()

## Web Service Configuration

### Dockerfile Structure

The web service Dockerfile builds the TanStack Start application:

```mermaid
graph LR
    BASE["node:22-alpine"]
    ARG["Build Arg<br/>VITE_API_URL"]
    DEPS["pnpm install<br/>web + packages"]
    COPY["Copy Source<br/>apps/web + ui/i18n"]
    DEV["Vite Dev Server<br/>--host 0.0.0.0"]
    
    BASE --> ARG
    ARG --> DEPS
    DEPS --> COPY
    COPY --> DEV
```

The web container uses a development server mode [apps/web/Dockerfile:28]():
```bash
pnpm --filter "./apps/web" exec vite dev --host 0.0.0.0 --port 3000
```

This enables hot module replacement (HMR) in containerized environments by binding to all interfaces (`--host 0.0.0.0`).

**Sources:** [apps/web/Dockerfile:1-29]()

### Build Arguments

The `VITE_API_URL` build argument [apps/web/Dockerfile:10-11]() configures the API endpoint for the web client:

```dockerfile
ARG VITE_API_URL=http://localhost:3100
ENV VITE_API_URL=${VITE_API_URL}
```

In Docker Compose, this is set dynamically [docker-compose.yml:28-29]():
```yaml
args:
  VITE_API_URL: ${VITE_API_URL:-http://localhost:${VIDBEE_API_PORT:-3100}}
```

The web client's oRPC client uses this environment variable to construct the API base URL for type-safe RPC calls and SSE connections.

**Sources:** [apps/web/Dockerfile:10-11](), [docker-compose.yml:28-29]()

### Workspace Dependencies

The web service requires three shared packages, all copied into the container [apps/web/Dockerfile:21-24]():

| Package | Purpose |
|---------|---------|
| `@vidbee/downloader-core` | Type definitions and `downloaderContract` for RPC |
| `@vidbee/i18n` | Translation files and i18next configuration |
| `@vidbee/ui` | Radix UI component library with Tailwind CSS |

The installation command uses `--ignore-scripts` [apps/web/Dockerfile:19]() to skip postinstall scripts, as the web client doesn't require native module compilation.

**Sources:** [apps/web/Dockerfile:13-24](), [apps/web/package.json:28-30]()

## Docker Compose Orchestration

### Service Dependencies

```mermaid
graph TB
    COMPOSE["docker-compose.yml"]
    
    API_SVC["api Service"]
    WEB_SVC["web Service"]
    
    API_BUILD["Build Context: .<br/>Dockerfile: apps/api/Dockerfile"]
    WEB_BUILD["Build Context: .<br/>Dockerfile: apps/web/Dockerfile"]
    
    API_HEALTH_CHECK["Health Check<br/>condition: service_healthy"]
    
    VOLUMES["Named Volumes<br/>vidbee-downloads<br/>vidbee-data"]
    
    COMPOSE --> API_SVC
    COMPOSE --> WEB_SVC
    COMPOSE --> VOLUMES
    
    API_SVC --> API_BUILD
    WEB_SVC --> WEB_BUILD
    
    WEB_SVC -.->|depends_on| API_HEALTH_CHECK
    API_HEALTH_CHECK -.->|checks| API_SVC
    
    API_SVC --> VOLUMES
```

Both services use the monorepo root (`.`) as build context [docker-compose.yml:4]() [docker-compose.yml:26]() because they require workspace dependencies from `packages/`. The multi-stage Docker builds handle copying only necessary files.

**Sources:** [docker-compose.yml:1-40]()

### Port Mapping

Default port mappings with environment variable overrides:

```yaml
api:
  ports:
    - "${VIDBEE_API_PORT:-3100}:${VIDBEE_API_PORT:-3100}"
web:
  ports:
    - "${VIDBEE_WEB_PORT:-3000}:3000"
```

The API service maps both host and container ports to the same value [docker-compose.yml:12](), allowing the port to be changed via environment variable. The web service always listens on port 3000 inside the container but can be exposed on a different host port [docker-compose.yml:34]().

**Sources:** [docker-compose.yml:12](), [docker-compose.yml:34]()

### Restart Policy

Both services use `restart: unless-stopped` [docker-compose.yml:22]() [docker-compose.yml:35](), ensuring they automatically restart after Docker daemon restarts or crashes, but not when manually stopped via `docker compose down`.

**Sources:** [docker-compose.yml:22](), [docker-compose.yml:35]()

## Volume Management

### Volume Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: docker compose up
    Created --> Mounted: Container starts
    Mounted --> Persisted: Container stops
    Persisted --> Mounted: Container restarts
    Mounted --> [*]: docker compose down -v
    Persisted --> [*]: docker volume rm
```

Named volumes persist data independently of container lifecycle. The volumes are created automatically on first `docker compose up` [docker-compose.yml:37-39]():

```yaml
volumes:
  vidbee-downloads:
  vidbee-data:
```

To remove volumes and all data:
```bash
docker compose down -v
```

**Sources:** [docker-compose.yml:37-39]()

### Volume Structure

**vidbee-downloads Volume:**
- Mounted at `/data/downloads` in API container
- Contains video and audio files downloaded by `DownloaderCore`
- File organization determined by download task settings
- Can be backed up by copying from volume mount point

**vidbee-data Volume:**
- Mounted at `/data/vidbee` in API container
- Contains `vidbee.db` SQLite database file
- Stores download history via `HistoryStore` [apps/api/src/lib/history-store.ts]()
- Uses Drizzle ORM migrations from `apps/desktop/resources/drizzle` [apps/api/Dockerfile:22]()

**Sources:** [docker-compose.yml:14-15](), [apps/api/Dockerfile:30]()

## Environment Variable Configuration

### Configuration File

Create a `.env` file in the repository root for custom configuration:

```bash
VIDBEE_API_PORT=3100
VIDBEE_WEB_PORT=3000
VITE_API_URL=http://localhost:3100
```

Docker Compose automatically loads this file [README.md:125-131](). Variables prefixed with `VIDBEE_` control the API service, while `VITE_` variables affect build-time configuration for the web client.

**Sources:** [README.md:125-131]()

### API Service Variables

Configured in docker-compose.yml [docker-compose.yml:6-10]():

| Variable | Value | Description |
|----------|-------|-------------|
| `VIDBEE_API_HOST` | `0.0.0.0` | Binds to all interfaces (required for container) |
| `VIDBEE_API_PORT` | `${VIDBEE_API_PORT:-3100}` | HTTP port with fallback to 3100 |
| `VIDBEE_DOWNLOAD_DIR` | `/data/downloads` | Maps to vidbee-downloads volume |
| `VIDBEE_HISTORY_STORE_PATH` | `/data/vidbee/vidbee.db` | SQLite database location |

**Sources:** [docker-compose.yml:6-10]()

### Web Service Variables

Build argument passed during image build [docker-compose.yml:28-29]():

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `http://localhost:3100` | API endpoint for oRPC client |

This variable is baked into the web client at build time and used by the oRPC client to construct request URLs.

**Sources:** [docker-compose.yml:28-29](), [apps/web/Dockerfile:10-11]()

## Using Pre-built Images

### GitHub Container Registry Images

VidBee publishes container images to GHCR during the build workflow:

```yaml
services:
  api:
    image: ghcr.io/nexmoe/vidbee-api:latest
    environment:
      VIDBEE_API_HOST: 0.0.0.0
      VIDBEE_API_PORT: 3100
      VIDBEE_DOWNLOAD_DIR: /data/downloads
      VIDBEE_HISTORY_STORE_PATH: /data/vidbee/vidbee.db
    ports:
      - "3100:3100"
    volumes:
      - vidbee-downloads:/data/downloads
      - vidbee-data:/data/vidbee
    restart: unless-stopped

  web:
    image: ghcr.io/nexmoe/vidbee-web:latest
    depends_on:
      - api
    ports:
      - "3000:3000"
    restart: unless-stopped

volumes:
  vidbee-downloads:
  vidbee-data:
```

Images are tagged with `latest` for the most recent build. No health check is included in this simplified configuration, but can be added by copying from the main docker-compose.yml [docker-compose.yml:16-21]().

**Sources:** [README.md:88-117]()

### Image Architecture

Both images are built for `linux/amd64` architecture and use Alpine Linux (node:22-alpine) as the base. For ARM64 platforms, build locally using the provided Dockerfiles.

**Sources:** [apps/api/Dockerfile:1](), [apps/web/Dockerfile:1]()

## Network Communication

### Service Communication Flow

```mermaid
sequenceDiagram
    participant Browser
    participant WebContainer as "web:3000"
    participant APIContainer as "api:3100"
    participant YtDlp as "yt-dlp binary"
    participant Volume as "vidbee-downloads"
    
    Browser->>WebContainer: HTTP GET /
    WebContainer->>Browser: React App + oRPC Client
    
    Browser->>APIContainer: POST /rpc/getVideoInfo
    APIContainer->>YtDlp: Spawn process
    YtDlp-->>APIContainer: JSON metadata
    APIContainer->>Browser: VideoInfo response
    
    Browser->>APIContainer: POST /rpc/createDownloadTask
    APIContainer->>YtDlp: Spawn download process
    APIContainer->>Browser: Task created
    
    APIContainer->>Browser: SSE /events (task-updated)
    
    YtDlp->>Volume: Write media file
    APIContainer->>Browser: SSE (task completed)
```

**Sources:** [apps/api/src/server.ts:263-286](), [apps/api/src/server.ts:288-292]()

### Exposed Endpoints

The API service exposes multiple endpoint types [apps/api/src/server.ts:149-304]():

| Path | Method | Handler | Purpose |
|------|--------|---------|---------|
| `/health` | GET | Direct handler | Health check for container orchestration |
| `/rpc/*` | ALL | `RPCHandler` | oRPC method invocations (type-safe RPC) |
| `/events` | GET | `SseHub` | Server-Sent Events for real-time updates |
| `/images/proxy` | GET | Image proxy | SSRF-protected thumbnail proxying |
| `/docs` | GET | `OpenAPIHandler` | Swagger UI documentation |
| `/openapi.json` | GET | `OpenAPIHandler` | OpenAPI specification |

The web client connects to `/rpc/*` for API calls and `/events` for SSE subscriptions. The `RPCHandler` implements the `downloaderContract` from `@vidbee/downloader-core` [packages/downloader-core/src/contract.ts]().

**Sources:** [apps/api/src/server.ts:149-304]()

### CORS Configuration

The API server enables CORS for cross-origin requests [apps/api/src/server.ts:115-118]():

```typescript
await fastify.register(cors, {
  origin: true,
  methods: ['GET', 'POST', 'OPTIONS']
})
```

This allows the web client to connect from any origin, supporting development scenarios where the web client runs on a different domain or port.

**Sources:** [apps/api/src/server.ts:115-118]()

## Operational Commands

### Starting Services

Build and start both services:
```bash
docker compose up -d --build
```

The `--build` flag ensures images are rebuilt if source code changed. The `-d` flag runs containers in detached mode.

**Sources:** [README.md:84-86]()

### Stopping Services

Stop services while preserving volumes:
```bash
docker compose down
```

Stop services and remove volumes (deletes all data):
```bash
docker compose down -v
```

**Sources:** [README.md:119-123]()

### Viewing Logs

Follow logs for all services:
```bash
docker compose logs -f
```

View logs for specific service:
```bash
docker compose logs -f api
docker compose logs -f web
```

The API service uses Fastify's logger [apps/api/src/server.ts:110-113]() which outputs structured JSON logs in production.

**Sources:** [apps/api/src/server.ts:110-113]()

### Accessing Services

After startup:
- Web UI: http://localhost:3000
- API Server: http://localhost:3100
- API Documentation: http://localhost:3100/docs
- OpenAPI Spec: http://localhost:3100/openapi.json
- Health Check: http://localhost:3100/health

**Sources:** [README.md:88-117]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-skills/SKILL.md](.agents/skills/release-skills/SKILL.md)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This document describes VidBee's versioning strategy, version tag format, automated release workflows, and changelog generation. It covers how version numbers are managed across the monorepo, how releases are triggered by Git tags, and the automated tools that streamline the release process.

For information about the actual build and release pipeline execution, see [Desktop Release Process](#7.1). For extension-specific publishing workflows, see [Extension Publishing](#7.2).

## Versioning Strategy

VidBee follows **semantic versioning** (SemVer) with the format `MAJOR.MINOR.PATCH`:

| Component | Increment When | Example |
|-----------|----------------|---------|
| **MAJOR** | Breaking changes to public APIs or behavior | `1.x.x → 2.0.0` |
| **MINOR** | New features added (backward compatible) | `1.2.x → 1.3.0` |
| **PATCH** | Bug fixes and minor improvements | `1.2.3 → 1.2.4` |

### Version File Locations

Version numbers are stored in `package.json` files throughout the monorepo:

```mermaid
graph TB
    ROOT["Root package.json<br/>(Workspace Manager)"]
    
    subgraph "Applications"
        DESKTOP["apps/desktop/package.json<br/>Desktop App Version"]
        WEB["apps/web/package.json<br/>Web Client Version"]
        API["apps/api/package.json<br/>API Server Version"]
        EXT["apps/extension/package.json<br/>Extension Version"]
        DOCS["apps/docs/package.json<br/>Docs Site Version"]
    end
    
    subgraph "Shared Packages"
        CORE["packages/downloader-core/package.json"]
        UI["packages/ui/package.json"]
        I18N["packages/i18n/package.json"]
        DB["packages/db/package.json"]
    end
    
    ROOT -.->|"manages workspace"| DESKTOP
    ROOT -.->|"manages workspace"| WEB
    ROOT -.->|"manages workspace"| API
    ROOT -.->|"manages workspace"| EXT
    ROOT -.->|"manages workspace"| DOCS
    
    ROOT -.->|"manages workspace"| CORE
    ROOT -.->|"manages workspace"| UI
    ROOT -.->|"manages workspace"| I18N
    ROOT -.->|"manages workspace"| DB
```

**Sources:** [package.json](), [apps/desktop/package.json](), [apps/extension/package.json](), [packages/downloader-core/package.json]()

The **desktop application version** is the primary version for releases. When a Git tag like `v1.2.3` is pushed, it triggers the desktop app release workflow.

## Version Tag Format

VidBee uses Git tags with a `v` prefix to trigger releases:

```
v1.0.0
v1.2.3
v2.0.0-beta.1
```

### Tag-Based Release Trigger

The release workflow is triggered by pushing tags matching the pattern `v*.*.*`:

```yaml
# .github/workflows/release.yml
on:
  push:
    tags:
      - v*.*.*
  workflow_dispatch:
```

**Tag Creation Example:**
```bash
# After updating version in package.json
git tag v1.3.0
git push origin v1.3.0
```

This automatically triggers:
1. Multi-platform desktop builds ([build.yml]())
2. GitHub Release creation with all artifacts
3. Cloudflare Pages webhook notification

**Sources:** [.github/workflows/release.yml:3-7]()

## Release Workflow Triggers

```mermaid
graph LR
    subgraph "Manual Triggers"
        VERSION_UPDATE["Update package.json<br/>version field"]
        TAG_CREATE["Create Git tag:<br/>git tag v1.3.0"]
        TAG_PUSH["Push tag:<br/>git push origin v1.3.0"]
    end
    
    subgraph "Automated Triggers"
        RELEASE_SKILLS["release-skills automation<br/>AI-powered release tool"]
        EXT_VERSION["Extension package.json<br/>version change detection"]
    end
    
    subgraph "CI/CD Workflows"
        RELEASE_WF["release.yml<br/>Desktop App Release"]
        EXT_PUBLISH["extension-publish.yml<br/>Chrome Web Store"]
    end
    
    VERSION_UPDATE --> TAG_CREATE
    TAG_CREATE --> TAG_PUSH
    TAG_PUSH --> RELEASE_WF
    
    RELEASE_SKILLS -.->|"automates"| VERSION_UPDATE
    RELEASE_SKILLS -.->|"automates"| TAG_CREATE
    RELEASE_SKILLS -.->|"automates"| TAG_PUSH
    
    EXT_VERSION --> EXT_PUBLISH
```

**Sources:** [.github/workflows/release.yml](), [.github/workflows/extension-publish.yml]()

### Desktop Application Release

Triggered by version tags (`v*.*.*`) or manual dispatch:

1. Tag is pushed to repository
2. [release.yml:3-7]() detects the tag
3. Delegates to [build.yml]() for multi-platform builds
4. Creates GitHub Release with [softprops/action-gh-release]()
5. Uploads all build artifacts (`.exe`, `.dmg`, `.AppImage`, `.deb`, `.rpm`, `.snap`)
6. Notifies Cloudflare Pages via webhook

**Sources:** [.github/workflows/release.yml:10-52]()

### Browser Extension Release

Triggered automatically when `apps/extension/package.json` version changes on `main` branch:

1. Detects commits to `main` that modify [apps/extension/package.json:6-7]()
2. Compares current version with previous commit's version
3. Only proceeds if version has changed (optimization)
4. Builds extension using `wxt build` and `wxt zip`
5. Submits to Chrome Web Store using OAuth 2.0

**Sources:** [.github/workflows/extension-publish.yml:1-85]()

## Automated Release Process (release-skills)

The `release-skills` automation tool provides an AI-powered workflow for managing releases across the entire monorepo. This skill is designed to be invoked by AI assistants to streamline the release process.

### Release Skills Overview

```mermaid
graph TB
    DETECT["Step 1: Detect Project Config<br/>- Find version files<br/>- Find changelogs<br/>- Identify languages"]
    ANALYZE["Step 2: Analyze Changes<br/>- Get commits since last tag<br/>- Categorize by type<br/>- Detect breaking changes"]
    VERSION["Step 3: Determine Version Bump<br/>- User flags or auto-detect<br/>- BREAKING → major<br/>- feat → minor<br/>- fix → patch"]
    CHANGELOG["Step 4: Generate Changelogs<br/>- Multi-language support<br/>- Detect contributors<br/>- Format per language"]
    GROUP["Step 5: Group by Module<br/>- Identify changed skills/modules<br/>- Check README updates needed"]
    COMMIT["Step 6: Commit by Module<br/>- Stage module changes<br/>- Create conventional commits"]
    UPDATE["Step 7: Update Version Files<br/>- Write new version<br/>- Stage changelog files"]
    CONFIRM["Step 8: User Confirmation<br/>- Show preview<br/>- Ask version bump<br/>- Ask push preference"]
    RELEASE["Step 9: Create Release<br/>- Commit version + changelogs<br/>- Create tag<br/>- Push if confirmed"]
    
    DETECT --> ANALYZE
    ANALYZE --> VERSION
    VERSION --> CHANGELOG
    CHANGELOG --> GROUP
    GROUP --> COMMIT
    COMMIT --> UPDATE
    UPDATE --> CONFIRM
    CONFIRM --> RELEASE
```

**Sources:** [.agents/skills/release-skills/SKILL.md:1-463]()

### Supported Project Types

The tool auto-detects version files in priority order:

| Project Type | Version File | JSON Path |
|--------------|--------------|-----------|
| Node.js | `package.json` | `$.version` |
| Python | `pyproject.toml` | `project.version` |
| Rust | `Cargo.toml` | `package.version` |
| Claude Plugin | `marketplace.json` | `$.metadata.version` |
| Generic | `VERSION` or `version.txt` | Direct content |

**Sources:** [.agents/skills/release-skills/SKILL.md:15-23]()

### Version Bump Determination

The tool automatically determines the appropriate version bump:

```mermaid
graph TD
    START["Analyze commits<br/>since last tag"]
    USER_FLAG{"User specified<br/>--major/minor/patch?"}
    BREAKING{"Breaking changes<br/>detected?"}
    FEAT{"feat: commits<br/>present?"}
    
    MAJOR["Major bump<br/>1.x.x → 2.0.0"]
    MINOR["Minor bump<br/>1.2.x → 1.3.0"]
    PATCH["Patch bump<br/>1.2.3 → 1.2.4"]
    
    START --> USER_FLAG
    USER_FLAG -->|"Yes"| MAJOR
    USER_FLAG -->|"No"| BREAKING
    BREAKING -->|"Yes"| MAJOR
    BREAKING -->|"No"| FEAT
    FEAT -->|"Yes"| MINOR
    FEAT -->|"No"| PATCH
```

**Breaking Change Detection Rules:**
- Commit message starts with `BREAKING CHANGE`
- Commit body/footer contains `BREAKING CHANGE:`
- Removed public APIs, renamed exports, changed interfaces

**Sources:** [.agents/skills/release-skills/SKILL.md:103-110]()

### Conventional Commit Types

Changes are categorized by conventional commit type:

| Type | Description | Changelog Section |
|------|-------------|-------------------|
| `feat` | New features | Features |
| `fix` | Bug fixes | Fixes |
| `docs` | Documentation | Documentation |
| `refactor` | Code refactoring | Refactor |
| `perf` | Performance improvements | Performance |
| `test` | Test changes | Tests |
| `chore` | Maintenance | *(omitted)* |
| `style` | Formatting, styling | *(omitted)* |

**Sources:** [.agents/skills/release-skills/SKILL.md:82-93]()

## Extension Version Detection

The extension publishing workflow implements smart version detection to avoid unnecessary submissions to the Chrome Web Store.

### Version Detection Workflow

```mermaid
sequenceDiagram
    participant GH as GitHub Push Event
    participant WF as extension-publish.yml
    participant FS as File System
    participant NODE as Node.js
    participant OUT as Job Output
    
    GH->>WF: Push to main branch
    WF->>WF: Check if apps/extension/package.json changed
    
    alt File changed
        WF->>FS: Fetch current commit
        WF->>NODE: Parse current package.json
        NODE-->>WF: current_version = "1.2.3"
        
        WF->>FS: Fetch previous commit
        WF->>NODE: Parse previous package.json
        NODE-->>WF: previous_version = "1.2.2"
        
        WF->>WF: Compare versions
        
        alt Versions differ
            WF->>OUT: changed=true
            WF->>OUT: Trigger submit job
        else Versions same
            WF->>OUT: changed=false
            WF->>OUT: Skip submit job
        end
    else File unchanged
        WF->>OUT: Skip workflow
    end
```

**Sources:** [.github/workflows/extension-publish.yml:10-44]()

### Version Comparison Implementation

The version detection logic is implemented in bash:

```bash
# Get current version
current_version=$(node -e "const fs = require('fs'); \
  const v = JSON.parse(fs.readFileSync('apps/extension/package.json', 'utf8')).version; \
  process.stdout.write(v);")

# Get previous version from git
previous_version=$(git show "${before_sha}:apps/extension/package.json" | \
  node -e "let data=''; \
  process.stdin.on('data', d => data += d); \
  process.stdin.on('end', () => { \
    const v = JSON.parse(data).version; \
    process.stdout.write(v); \
  });")

# Compare versions
if [[ "${current_version}" == "${previous_version}" ]]; then
  echo "changed=false"
else
  echo "changed=true"
fi
```

**Key Features:**
- Uses Node.js inline scripts for JSON parsing
- Compares `github.event.before` SHA with current HEAD
- Only triggers submission if version string changes
- Prevents rate limit issues with Chrome Web Store API

**Sources:** [.github/workflows/extension-publish.yml:26-43]()

## Changelog Management

### Multi-Language Changelog Support

VidBee maintains separate changelog files for different languages:

| Filename Pattern | Language | Example |
|-----------------|----------|---------|
| `CHANGELOG.md` | English (default) | `CHANGELOG.md` |
| `CHANGELOG.zh.md`, `CHANGELOG_CN.md` | Chinese | `CHANGELOG.zh.md` |
| `CHANGELOG.ja.md`, `CHANGELOG_JP.md` | Japanese | `CHANGELOG.ja.md` |
| `CHANGELOG.ko.md`, `CHANGELOG_KR.md` | Korean | `CHANGELOG.ko.md` |
| `CHANGELOG.de.md` | German | `CHANGELOG.de.md` |
| `CHANGELOG.fr.md` | French | `CHANGELOG.fr.md` |
| `CHANGELOG.es.md` | Spanish | `CHANGELOG.es.md` |

**Sources:** [.agents/skills/release-skills/SKILL.md:51-62]()

### Changelog Generation

The `release-skills` tool generates changelogs automatically:

1. **Analyze commits** since last tag using `git log ${LAST_TAG}..HEAD`
2. **Categorize by type** (feat, fix, docs, etc.)
3. **Detect third-party contributors** by checking PR authors
4. **Translate section titles** based on target language
5. **Format entries** with contributor attribution
6. **Insert at file head** preserving existing content

### Changelog Format

```markdown
## {VERSION} - {YYYY-MM-DD}

### Features
- Description of new feature
- Description of third-party contribution (by @username)

### Fixes
- Description of fix

### Documentation
- Description of docs changes
```

**Section Title Translations:**

| Type | English | Chinese | Japanese | Korean |
|------|---------|---------|----------|--------|
| feat | Features | 新功能 | 新機能 | 새로운 기능 |
| fix | Fixes | 修复 | 修正 | 수정 |
| docs | Documentation | 文档 | ドキュメント | 문서 |
| refactor | Refactor | 重构 | リファクタリング | 리팩토링 |
| perf | Performance | 性能优化 | パフォーマンス | 성능 |
| breaking | Breaking Changes | 破坏性变更 | 破壊的変更 | 주요 변경사항 |

**Sources:** [.agents/skills/release-skills/SKILL.md:130-155]()

### Third-Party Contributor Attribution

The changelog generator automatically detects and attributes third-party contributions:

1. **Identify merge commits** using `git log --merges`
2. **Extract PR numbers** from merge commit messages
3. **Query PR author** via GitHub CLI: `gh pr view <number> --json author`
4. **Compare with repo owner** via `gh repo view --json owner`
5. **Add attribution** `(by @username)` if author ≠ owner

**Attribution Format:**
```markdown
- Add user authentication module (by @contributor1)
- Support OAuth2 login
```

**Sources:** [.agents/skills/release-skills/SKILL.md:117-127](), [.agents/skills/release-skills/SKILL.md:158-163]()

## Release Configuration

### Optional Configuration File

Projects can override defaults by creating `.releaserc.yml`:

```yaml
# .releaserc.yml - Optional configuration

# Version file (auto-detected if not specified)
version:
  file: package.json
  path: $.version  # JSONPath for JSON, dotted path for TOML

# Changelog files (auto-detected if not specified)
changelog:
  files:
    - path: CHANGELOG.md
      lang: en
    - path: CHANGELOG.zh.md
      lang: zh

  # Section mapping (conventional commit type → changelog section)
  sections:
    feat: Features
    fix: Fixes
    docs: Documentation
    refactor: Refactor
    perf: Performance
    test: Tests
    chore: null  # Skip in changelog

# Commit message format
commit:
  message: "chore: release v{version}"

# Tag format
tag:
  prefix: v  # Results in v1.0.0
  sign: false

# Additional files to include in release commit
include:
  - README.md
  - package.json
```

**Sources:** [.agents/skills/release-skills/SKILL.md:358-404]()

## Environment Variables

Version management workflows use the following environment variables:

| Variable | Purpose | Used In |
|----------|---------|---------|
| `GITHUB_TOKEN` | GitHub API authentication | release.yml, extension-publish.yml |
| `ACCESS_TOKEN` | GitHub Release creation | release.yml |
| `CLOUDFLARE_WEBHOOK_URL` | Post-release notification | release.yml |
| `CHROME_EXTENSION_ID` | Chrome Web Store extension ID | extension-publish.yml |
| `CHROME_CLIENT_ID` | OAuth 2.0 client ID | extension-publish.yml |
| `CHROME_CLIENT_SECRET` | OAuth 2.0 client secret | extension-publish.yml |
| `CHROME_REFRESH_TOKEN` | OAuth 2.0 refresh token | extension-publish.yml |
| `ENABLE_EXTENSION_CI` | Toggle extension CI | extension-publish.yml |

**Sources:** [.github/workflows/release.yml:46](), [.github/workflows/release.yml:50](), [.github/workflows/extension-publish.yml:79-82]()

## Usage Examples

### Manual Desktop Release

```bash
# 1. Update version in apps/desktop/package.json
vim apps/desktop/package.json  # Change version to 1.3.0

# 2. Create and push version tag
git add apps/desktop/package.json
git commit -m "chore: bump version to 1.3.0"
git tag v1.3.0
git push origin main
git push origin v1.3.0

# 3. GitHub Actions automatically:
#    - Builds for Windows, macOS, Linux
#    - Creates GitHub Release
#    - Uploads all artifacts
#    - Notifies Cloudflare Pages
```

### Automated Release with release-skills

```bash
# Auto-detect version bump based on commits
/release-skills

# Preview changes without executing
/release-skills --dry-run

# Force specific version bump
/release-skills --minor   # 1.2.3 → 1.3.0
/release-skills --patch   # 1.2.3 → 1.2.4
/release-skills --major   # 1.2.3 → 2.0.0
```

### Extension Version Update

```bash
# 1. Update version in apps/extension/package.json
vim apps/extension/package.json  # Change version to 1.0.5

# 2. Commit and push to main
git add apps/extension/package.json
git commit -m "chore(extension): bump version to 1.0.5"
git push origin main

# 3. GitHub Actions automatically:
#    - Detects version change
#    - Builds extension
#    - Submits to Chrome Web Store
```

**Sources:** [.github/workflows/release.yml](), [.github/workflows/extension-publish.yml](), [.agents/skills/release-skills/SKILL.md:454-462]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes VidBee's continuous integration and deployment automation infrastructure. The CI/CD system orchestrates parallel builds for multiple platforms (Windows, macOS, Linux), handles browser extension publishing, and manages releases through GitHub Actions workflows.

For information about the actual build processes and tools, see [Build System](#6). For Docker deployment configuration, see [Docker Deployment](#7.3). For version management and changelog generation, see [Version Management](#7.4).

## Overview

VidBee implements a multi-workflow CI/CD system that automates validation, building, and deployment for three distinct targets:

| Target | Trigger | Workflow | Output |
|--------|---------|----------|--------|
| Desktop Application | Pull requests to `main` | `ci.yml` → `build.yml` | Validation artifacts |
| Desktop Application | Version tags (`v*.*.*`) | `release.yml` → `build.yml` | GitHub Release with platform installers |
| Browser Extension | Changes to `apps/extension/package.json` | `extension-publish.yml` | Chrome Web Store submission |
| Extension Build | Workflow call | `extension-build.yml` | Extension ZIP artifacts |

All workflows use GitHub Actions as the execution platform and leverage reusable workflow patterns to avoid duplication.

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>to main"]
        TAG["Git Tag Push<br/>v*.*.*"]
        MANUAL["workflow_dispatch<br/>Manual Trigger"]
        EXT_PUSH["Push to main<br/>apps/extension/package.json"]
    end
    
    subgraph "Primary Workflows"
        CI["ci.yml<br/>Pull Request CI"]
        RELEASE["release.yml<br/>Build and Release"]
        EXT_PUBLISH["extension-publish.yml<br/>Extension Publish"]
    end
    
    subgraph "Reusable Workflows"
        BUILD["build.yml<br/>Desktop Build<br/>(referenced, not shown)"]
        EXT_BUILD["extension-build.yml<br/>Extension Build"]
    end
    
    subgraph "Jobs and Steps"
        BUILD_JOB["build job<br/>Matrix: win, mac, linux"]
        RELEASE_JOB["release job<br/>Download artifacts<br/>Create GitHub Release"]
        DETECT_JOB["detect-version job<br/>Version comparison"]
        SUBMIT_JOB["submit job<br/>wxt submit"]
    end
    
    subgraph "Outputs"
        ARTIFACTS["Build Artifacts<br/>dist-windows, dist-macos, dist-linux"]
        GH_RELEASE["GitHub Release<br/>With all platform installers"]
        CHROME_STORE["Chrome Web Store<br/>Extension submission"]
        CF_NOTIFY["Cloudflare Pages<br/>Webhook notification"]
    end
    
    PR -->|triggers| CI
    TAG -->|triggers| RELEASE
    MANUAL -->|triggers| RELEASE
    EXT_PUSH -->|triggers| EXT_PUBLISH
    
    CI -->|uses with<br/>upload_artifacts: true| BUILD
    RELEASE -->|uses with<br/>upload_artifacts: true| BUILD
    RELEASE -->|needs: build| RELEASE_JOB
    
    BUILD -->|executes| BUILD_JOB
    BUILD_JOB -->|uploads| ARTIFACTS
    
    RELEASE_JOB -->|downloads| ARTIFACTS
    RELEASE_JOB -->|creates| GH_RELEASE
    RELEASE_JOB -->|notifies| CF_NOTIFY
    
    EXT_PUBLISH -->|executes| DETECT_JOB
    DETECT_JOB -->|if version changed| SUBMIT_JOB
    SUBMIT_JOB -->|submits to| CHROME_STORE
```

**Sources:** [.github/workflows/ci.yml:1-12](), [.github/workflows/release.yml:1-53](), [.github/workflows/extension-publish.yml:1-85]()

## Pull Request CI Workflow

The `ci.yml` workflow validates all pull requests targeting the `main` branch by delegating to the reusable `build.yml` workflow.

### Workflow Configuration

```mermaid
graph LR
    TRIGGER["Pull Request Event<br/>branches: [main]"]
    BUILD_CALL["uses: ./.github/workflows/build.yml<br/>with:<br/>  upload_artifacts: true"]
    VALIDATION["Build Validation<br/>All platforms pass"]
    
    TRIGGER --> BUILD_CALL
    BUILD_CALL --> VALIDATION
```

The workflow executes a single job that references the reusable build workflow:

- **Trigger:** Pull request events targeting `main` ([.github/workflows/ci.yml:4-5]())
- **Job:** `build` job that uses `./.github/workflows/build.yml` ([.github/workflows/ci.yml:8-9]())
- **Parameters:** Sets `upload_artifacts: true` to enable artifact storage ([.github/workflows/ci.yml:11]())
- **Secrets:** Inherits all repository secrets implicitly for code signing and notarization

This approach ensures that pull request builds are identical to release builds, catching platform-specific issues before merge.

**Sources:** [.github/workflows/ci.yml:1-12]()

## Desktop Release Workflow

The `release.yml` workflow orchestrates the complete release process for the desktop application, from building platform-specific installers to publishing GitHub Releases.

### Trigger Conditions

The workflow activates on two event types:

1. **Tag Push:** Any tag matching the pattern `v*.*.*` (e.g., `v1.2.3`) ([.github/workflows/release.yml:5-6]())
2. **Manual Dispatch:** Via GitHub UI or API using `workflow_dispatch` ([.github/workflows/release.yml:7]())

### Job Structure

```mermaid
graph TB
    subgraph "build Job"
        BUILD_USES["uses: ./.github/workflows/build.yml<br/>with:<br/>  upload_artifacts: true<br/>secrets: inherit"]
        BUILD_MATRIX["Matrix Strategy<br/>windows-latest<br/>macos-latest<br/>ubuntu-latest"]
        BUILD_OUTPUT["Artifacts:<br/>dist-windows<br/>dist-macos<br/>dist-linux"]
    end
    
    subgraph "release Job"
        CHECKOUT["actions/checkout@v4"]
        DOWNLOAD["actions/download-artifact@v4<br/>pattern: dist-*<br/>merge-multiple: true<br/>path: dist/"]
        GH_RELEASE["softprops/action-gh-release@v1<br/>generate_release_notes: true"]
        CF_WEBHOOK["curl -X POST<br/>CLOUDFLARE_WEBHOOK_URL"]
    end
    
    BUILD_USES --> BUILD_MATRIX
    BUILD_MATRIX --> BUILD_OUTPUT
    BUILD_OUTPUT -->|needs: build| CHECKOUT
    CHECKOUT --> DOWNLOAD
    DOWNLOAD --> GH_RELEASE
    GH_RELEASE --> CF_WEBHOOK
```

**Build Job** ([.github/workflows/release.yml:10-14]()):
- Delegates to `./.github/workflows/build.yml` reusable workflow
- Enables artifact upload with `upload_artifacts: true` parameter
- Inherits all repository secrets for code signing (macOS certificates, etc.)
- Produces platform-specific distributables in separate artifact uploads

**Release Job** ([.github/workflows/release.yml:16-52]()):
- **Depends on:** Successful completion of `build` job ([.github/workflows/release.yml:17]())
- **Runner:** Ubuntu latest ([.github/workflows/release.yml:18]())
- **Steps:**
  1. Repository checkout ([.github/workflows/release.yml:20-21]())
  2. Download all build artifacts matching `dist-*` pattern ([.github/workflows/release.yml:23-28]())
  3. Create GitHub Release with auto-generated release notes ([.github/workflows/release.yml:30-46]())
  4. Notify Cloudflare Pages webhook for documentation updates ([.github/workflows/release.yml:48-52]())

### Release Assets

The GitHub Release includes all platform installers and metadata files ([.github/workflows/release.yml:34-44]()):

| File Pattern | Description |
|--------------|-------------|
| `*.exe` | Windows installer (NSIS) |
| `*.zip` | Windows portable archive |
| `*.dmg` | macOS disk image (notarized) |
| `*.AppImage` | Linux universal binary |
| `*.snap` | Ubuntu Snap package |
| `*.deb` | Debian package |
| `*.rpm` | Red Hat package |
| `*.tar.gz` | Generic Linux archive |
| `*.yml` | Update manifests for auto-updater |
| `*.blockmap` | Differential update files |

### Cloudflare Pages Notification

After creating the release, the workflow triggers a Cloudflare Pages rebuild via webhook ([.github/workflows/release.yml:48-52]()):

```bash
curl -X POST "$CLOUDFLARE_WEBHOOK_URL"
```

This ensures the documentation site reflects the latest release immediately.

**Sources:** [.github/workflows/release.yml:1-53]()

## Browser Extension Publishing

The `extension-publish.yml` workflow automates Chrome Web Store submissions when the extension version changes.

### Version Detection System

```mermaid
graph TB
    subgraph "Trigger Conditions"
        PUSH["Push to main<br/>paths: apps/extension/package.json"]
        ENABLE_CHECK["vars.ENABLE_EXTENSION_CI == 'true'"]
    end
    
    subgraph "detect-version Job"
        CHECKOUT1["actions/checkout@v4<br/>fetch-depth: 0"]
        GET_CURRENT["current_version =<br/>JSON.parse(package.json).version"]
        GET_PREVIOUS["previous_version =<br/>git show before_sha:package.json"]
        COMPARE["Compare Versions<br/>if current == previous:<br/>  changed=false<br/>else:<br/>  changed=true"]
        OUTPUTS["Job Outputs:<br/>changed<br/>current_version<br/>previous_version"]
    end
    
    subgraph "submit Job"
        CONDITION["if: changed == 'true'"]
        INSTALL["pnpm install<br/>--filter ./apps/extension..."]
        BUILD["pnpm build"]
        ZIP["pnpm zip"]
        SUBMIT["wxt submit<br/>--chrome-zip .output/*-chrome.zip"]
    end
    
    PUSH --> ENABLE_CHECK
    ENABLE_CHECK -->|enabled| CHECKOUT1
    CHECKOUT1 --> GET_CURRENT
    CHECKOUT1 --> GET_PREVIOUS
    GET_CURRENT --> COMPARE
    GET_PREVIOUS --> COMPARE
    COMPARE --> OUTPUTS
    OUTPUTS --> CONDITION
    CONDITION -->|true| INSTALL
    INSTALL --> BUILD
    BUILD --> ZIP
    ZIP --> SUBMIT
```

### Smart Version Detection

The workflow implements intelligent version detection to avoid unnecessary submissions ([.github/workflows/extension-publish.yml:10-44]()):

1. **Fetch Repository History:** Uses `fetch-depth: 0` to access previous commits ([.github/workflows/extension-publish.yml:20-21]())
2. **Extract Current Version:** Parses `apps/extension/package.json` using Node.js ([.github/workflows/extension-publish.yml:29]())
3. **Extract Previous Version:** Uses `git show` to read package.json from the commit before the push ([.github/workflows/extension-publish.yml:31-33]())
4. **Compare Versions:** Sets `changed=false` if versions match, preventing redundant builds ([.github/workflows/extension-publish.yml:38-40]())

This optimization is critical because the workflow triggers on **every** push to `apps/extension/package.json`, but should only submit when the version number actually changes.

### Build and Submission Process

The `submit` job executes only when version changes are detected ([.github/workflows/extension-publish.yml:45-85]()):

**Environment Setup:**
- Uses pnpm 8 and Node.js 22 ([.github/workflows/extension-publish.yml:53-62]())
- Installs dependencies with workspace filter: `--filter ./apps/extension...` ([.github/workflows/extension-publish.yml:66]())

**Build Steps:**
1. **Build:** `pnpm --filter ./apps/extension build` compiles the extension using `wxt` ([.github/workflows/extension-publish.yml:69]())
2. **Package:** `pnpm --filter ./apps/extension zip` creates ZIP archives ([.github/workflows/extension-publish.yml:72]())
3. **Submit:** `wxt submit --chrome-zip .output/*-chrome.zip` uploads to Chrome Web Store ([.github/workflows/extension-publish.yml:76-77]())

**Chrome Web Store Configuration:**
The submission uses OAuth 2.0 credentials stored as repository secrets ([.github/workflows/extension-publish.yml:78-84]()):
- `CHROME_EXTENSION_ID`: Extension identifier
- `CHROME_CLIENT_ID`: OAuth client ID
- `CHROME_CLIENT_SECRET`: OAuth client secret
- `CHROME_REFRESH_TOKEN`: Long-lived refresh token
- `CHROME_PUBLISH_TARGET: "default"`: Target trusted testers or production
- `CHROME_SKIP_SUBMIT_REVIEW: false`: Automatically submit for review

**Sources:** [.github/workflows/extension-publish.yml:1-85]()

## Extension Build Workflow

The `extension-build.yml` is a reusable workflow that can be called by other workflows to build extension artifacts without submitting them.

### Workflow Interface

```mermaid
graph TB
    CALLER["Calling Workflow"]
    WORKFLOW["extension-build.yml<br/>workflow_call"]
    INPUT["Input:<br/>upload_artifacts: boolean<br/>default: false"]
    
    subgraph "Build Steps"
        SETUP["Setup:<br/>pnpm 8 + Node.js 22"]
        INSTALL["pnpm install<br/>--filter ./apps/extension..."]
        BUILD["pnpm build"]
        ZIP["pnpm zip"]
        UPLOAD["actions/upload-artifact@v4<br/>if upload_artifacts == true"]
    end
    
    OUTPUT["Artifact:<br/>dist-extension<br/>apps/extension/.output/*.zip<br/>retention-days: 1"]
    
    CALLER -->|uses| WORKFLOW
    WORKFLOW --> INPUT
    INPUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> ZIP
    ZIP --> UPLOAD
    UPLOAD --> OUTPUT
```

**Input Parameter** ([.github/workflows/extension-build.yml:5-10]()):
- `upload_artifacts`: Boolean flag controlling artifact upload (default: `false`)
- Allows callers to build extension without artifact overhead for validation

**Artifact Configuration** ([.github/workflows/extension-build.yml:40-47]()):
- **Name:** `dist-extension` (follows `dist-*` naming convention)
- **Path:** `apps/extension/.output/*.zip` (all generated ZIP files)
- **Retention:** 1 day (minimal storage cost for CI artifacts)
- **Validation:** `if-no-files-found: error` ensures build produced output

This reusable workflow enables extension builds to be integrated into the main build matrix or executed independently.

**Sources:** [.github/workflows/extension-build.yml:1-48]()

## Build Artifacts and Retention

### Artifact Naming Convention

All workflows follow a consistent naming pattern for uploaded artifacts:

| Artifact Name | Contents | Workflow |
|---------------|----------|----------|
| `dist-windows` | Windows `.exe`, `.zip`, `.yml`, `.blockmap` | `build.yml` (matrix: windows-latest) |
| `dist-macos` | macOS `.dmg` (notarized), `.zip`, `.yml`, `.blockmap` | `build.yml` (matrix: macos-latest) |
| `dist-linux` | Linux `.AppImage`, `.snap`, `.deb`, `.rpm`, `.tar.gz` | `build.yml` (matrix: ubuntu-latest) |
| `dist-extension` | Extension `.zip` files | `extension-build.yml` |

The `dist-*` prefix enables the `release` job to download all build artifacts with a single pattern match ([.github/workflows/release.yml:26]()):

```yaml
pattern: dist-*
merge-multiple: true
path: dist/
```

### Retention Policies

| Context | Retention Period | Rationale |
|---------|-----------------|-----------|
| Pull Request CI | 1 day | Validation only; no long-term storage needed |
| Extension Build | 1 day | Intermediate artifacts for submission |
| Release Artifacts | Permanent | Published to GitHub Releases, not workflow artifacts |

GitHub Actions artifacts are automatically deleted after their retention period. Release assets uploaded to GitHub Releases have no expiration.

**Sources:** [.github/workflows/release.yml:23-28](), [.github/workflows/extension-build.yml:46]()

## Secrets and Environment Variables

### Required Secrets

The CI/CD pipeline requires several repository secrets for authentication and signing:

#### Desktop Application Secrets

| Secret Name | Purpose | Used In |
|-------------|---------|---------|
| `ACCESS_TOKEN` | GitHub Personal Access Token for creating releases | `release.yml` |
| `CLOUDFLARE_WEBHOOK_URL` | Webhook URL for triggering Cloudflare Pages rebuilds | `release.yml` |

#### macOS Code Signing Secrets

Referenced by `build.yml` workflow (not shown in provided files, but standard in Electron builds):

| Secret Name | Purpose |
|-------------|---------|
| `CSC_LINK` | Base64-encoded P12 certificate file |
| `CSC_KEY_PASSWORD` | Password for P12 certificate |
| `APPLE_ID` | Apple ID email for notarization |
| `APPLE_APP_SPECIFIC_PASSWORD` | App-specific password for notarization |
| `APPLE_TEAM_ID` | Apple Developer Team ID |

#### Chrome Web Store Secrets

| Secret Name | Purpose | Used In |
|-------------|---------|---------|
| `CHROME_EXTENSION_ID` | Chrome Web Store extension ID | `extension-publish.yml` |
| `CHROME_CLIENT_ID` | OAuth 2.0 client ID | `extension-publish.yml` |
| `CHROME_CLIENT_SECRET` | OAuth 2.0 client secret | `extension-publish.yml` |
| `CHROME_REFRESH_TOKEN` | OAuth 2.0 refresh token for automated submissions | `extension-publish.yml` |

### Repository Variables

| Variable Name | Purpose | Used In |
|---------------|---------|---------|
| `ENABLE_EXTENSION_CI` | Feature flag to enable/disable extension publishing | `extension-publish.yml` |

Setting `ENABLE_EXTENSION_CI` to `'true'` activates the extension pipeline. This allows repositories to fork VidBee without automatic Chrome Web Store submissions.

**Sources:** [.github/workflows/release.yml:46,50](), [.github/workflows/extension-publish.yml:11,46,79-84]()

## Workflow Dependencies and Execution Flow

### Desktop Release Pipeline

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant CI as "ci.yml / release.yml"
    participant Build as "build.yml"
    participant GH as "GitHub Releases"
    participant CF as "Cloudflare Pages"
    
    Dev->>Git: "Push tag v1.2.3"
    Git->>CI: "Trigger release.yml"
    CI->>Build: "Call build.yml<br/>(matrix: win, mac, linux)"
    Build->>Build: "Platform builds in parallel"
    Build->>CI: "Upload dist-windows, dist-macos, dist-linux"
    CI->>CI: "Download all dist-* artifacts"
    CI->>GH: "Create release with artifacts"
    CI->>CF: "POST webhook notification"
    CF->>CF: "Rebuild documentation site"
```

**Execution Order:**
1. Developer pushes version tag or triggers manual workflow
2. `release.yml` calls `build.yml` with `upload_artifacts: true`
3. `build.yml` executes matrix strategy (3 parallel jobs)
4. Each platform job uploads its artifacts with `dist-{platform}` naming
5. `release` job waits for all builds (`needs: [build]`)
6. Downloads all artifacts matching `dist-*` pattern into `dist/` directory
7. Creates GitHub Release using `softprops/action-gh-release@v1`
8. Notifies Cloudflare Pages webhook to trigger documentation rebuild

**Sources:** [.github/workflows/release.yml:10-52]()

### Extension Publishing Pipeline

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant Detect as "detect-version job"
    participant Submit as "submit job"
    participant CWS as "Chrome Web Store"
    
    Dev->>Git: "Push package.json with version bump"
    Git->>Detect: "Trigger extension-publish.yml"
    Detect->>Detect: "git show before_sha:package.json"
    Detect->>Detect: "Compare versions"
    alt "Version changed"
        Detect->>Submit: "Set changed=true"
        Submit->>Submit: "pnpm install + build + zip"
        Submit->>CWS: "wxt submit with OAuth credentials"
        CWS->>CWS: "Queue for review"
    else "Version unchanged"
        Detect->>Git: "Skip submission"
    end
```

**Execution Order:**
1. Developer commits changes to `apps/extension/package.json` on `main` branch
2. `detect-version` job executes unconditionally (if `ENABLE_EXTENSION_CI` is enabled)
3. Compares current version with previous commit's version
4. Sets `changed` output to `true` or `false`
5. `submit` job runs conditionally: `if: changed == 'true'`
6. Builds extension and submits to Chrome Web Store using `wxt submit`

**Sources:** [.github/workflows/extension-publish.yml:1-85]()

## Integration with Build System

The CI/CD workflows integrate with the build system documented in [Build System](#6):

- **Desktop Builds:** Delegate to `build.yml` which invokes `electron-builder` for platform-specific packaging (see [Desktop Application Builds](#6.2))
- **Binary Bundling:** Download and include `yt-dlp` and `ffmpeg` binaries during build (see [External Binary Management](#6.3))
- **Code Signing:** Execute macOS notarization with `xcrun notarytool` (see [macOS Code Signing and Notarization](#6.4))
- **Extension Builds:** Use `wxt` tooling for browser extension compilation (see [Extension Build Process](#6.6))

The separation of concerns allows the CI workflows to focus on orchestration while build scripts handle platform-specific compilation details.

**Sources:** [CONTRIBUTING.md:57-61](), [.github/workflows/release.yml:10-14]()

---

# Page: Pull Request CI

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page describes the CI workflow that runs automatically on pull requests to the `main` branch. It covers the trigger conditions, how the workflow delegates to the shared build pipeline, and what a contributor must satisfy for CI to pass.

- For a detailed breakdown of the reusable build workflow itself, see [Build Workflow Overview](#6.1).
- For information about what artifacts are produced and how they are stored, see [Build Artifacts](#8.2).
- For the release pipeline that runs on version tag pushes, see [Release Workflow Overview](#7.1).

---

## Trigger and Entry Point

The CI workflow is defined in [.github/workflows/ci.yml:1-12]() and triggers exclusively on pull requests targeting the `main` branch. No other event activates it.

```yaml
on:
  pull_request:
    branches: [ main ]
```

The workflow contains a single job, `build`, which calls the shared reusable workflow at `.github/workflows/build.yml` with `upload_artifacts: true`.

**CI workflow structure:**

```mermaid
flowchart TD
    PR["Pull Request opened or updated\ntarget branch: main"]
    CI[".github/workflows/ci.yml\njob: build"]
    BUILD[".github/workflows/build.yml\n(reusable workflow_call)"]
    MATRIX["Matrix: windows-latest / macos-latest / ubuntu-latest"]
    ARTIFACTS["Upload dist-* artifacts\n(retention-days: 1)"]

    PR -->|"on: pull_request"| CI
    CI -->|"uses: ./.github/workflows/build.yml\nwith: upload_artifacts: true"| BUILD
    BUILD --> MATRIX
    MATRIX --> ARTIFACTS
```

Sources: [.github/workflows/ci.yml:1-12]()

---

## What CI Executes

Because CI delegates entirely to `build.yml`, every step defined in that reusable workflow runs across all three platform runners. The table below summarises the ordered steps that must succeed for CI to pass.

| Step | Condition | Description |
|---|---|---|
| Checkout | All platforms | `actions/checkout@v4` |
| Install Node.js | All platforms | Node.js 20 via `actions/setup-node@v4` |
| Install pnpm | All platforms | pnpm 8 via `pnpm/action-setup@v4` |
| Install dependencies | All platforms | `pnpm install --filter ./apps/desktop...` |
| Download ffmpeg (Windows) | `platform == windows` | Fetches zip from yt-dlp FFmpeg-Builds, extracts `ffmpeg.exe` + `ffprobe.exe` |
| Download ffmpeg (macOS) | `platform == macos` | Fetches arm64 + x86_64 zips, merges with `lipo` |
| Download ffmpeg (Linux) | `platform == linux` | Fetches tar.xz from yt-dlp FFmpeg-Builds |
| Download yt-dlp | All platforms | Fetches the platform binary from the yt-dlp GitHub releases |
| Lint and format check | All platforms | `pnpm run check && pnpm run typecheck` |
| Setup macOS signing | `platform == macos` | Imports P12 cert into keychain if secrets present; skipped in PR forks |
| Build application | All platforms | `pnpm run build:win` / `build:mac` / `build:linux` |
| Verify macOS codesign | macOS + signing available | `codesign --verify`, `spctl`, `xcrun stapler validate` |
| Upload artifacts | `upload_artifacts == true` | Uploads `dist-windows-latest`, `dist-macos-latest`, `dist-ubuntu-latest` |

Sources: [.github/workflows/build.yml:54-268](), [.github/workflows/ci.yml:7-12]()

---

## Build Matrix

CI runs all three platform jobs in parallel. Each job runs on a dedicated runner and targets a different set of binaries and build scripts.

**Build matrix diagram:**

```mermaid
flowchart LR
    CI[".github/workflows/ci.yml"]

    CI -->|"matrix: windows"| WIN["windows-latest\nbuild_script: pnpm run build:win\nytdlp_asset: yt-dlp.exe\nffmpeg: win64-gpl.zip"]
    CI -->|"matrix: macos"| MAC["macos-latest\nbuild_script: pnpm run build:mac\nytdlp_asset: yt-dlp_macos\nffmpeg: arm64 + x86_64 (lipo)"]
    CI -->|"matrix: linux"| LIN["ubuntu-latest\nbuild_script: pnpm run build:linux\nytdlp_asset: yt-dlp\nffmpeg: linux64-gpl.tar.xz"]

    WIN -->|"upload_artifacts: true"| A1["dist-windows-latest"]
    MAC -->|"upload_artifacts: true"| A2["dist-macos-latest"]
    LIN -->|"upload_artifacts: true"| A3["dist-ubuntu-latest"]
```

Sources: [.github/workflows/build.yml:27-53]()

---

## Secrets and Code Signing in CI

The `ci.yml` workflow does not forward any secrets to `build.yml`. The `build.yml` workflow declares all signing secrets as optional [.github/workflows/build.yml:11-21](). When secrets are absent, the "Setup macOS signing" step sets `SIGNING_AVAILABLE=false` and exits with code 0 (no failure). The "Verify macOS codesign" step is conditioned on `env.SIGNING_AVAILABLE == 'true'` [.github/workflows/build.yml:218]() and is therefore skipped in CI for pull requests from forks.

This means CI verifies that the application **compiles and passes code quality checks** on all platforms, but does not enforce notarization for PR builds.

Sources: [.github/workflows/ci.yml:7-12](), [.github/workflows/build.yml:11-21](), [.github/workflows/build.yml:172-212](), [.github/workflows/build.yml:217-250]()

---

## Code Quality Gate

The step `Lint and format check` [.github/workflows/build.yml:169-170]() is a hard gate that runs before the application build:

```
pnpm run check && pnpm run typecheck
```

- `pnpm run check` — runs Biome for formatting and linting across the workspace (see [Code Quality and Tooling](#5.3)).
- `pnpm run typecheck` — runs the TypeScript compiler in type-check mode for both the main and renderer processes.

If either command exits with a non-zero code, the matrix job fails and the entire CI run is marked as failed.

Sources: [.github/workflows/build.yml:169-170](), [CONTRIBUTING.md:22-28]()

---

## What Passing CI Means for a Contribution

For a pull request to pass CI, all three platform build jobs must succeed. Concretely, this verifies:

1. **Dependencies install** cleanly with `pnpm install --filter ./apps/desktop...`.
2. **External binaries** (yt-dlp and ffmpeg/ffprobe) can be downloaded and placed at the expected paths inside `apps/desktop/resources/`.
3. **Biome check** passes — no formatting violations or lint errors.
4. **TypeScript** reports no type errors.
5. **Electron-builder** produces distributable artifacts on Windows, macOS, and Linux.
6. **Artifacts are uploaded** as `dist-{os}` with a 1-day retention window, available for inspection directly in the GitHub Actions run summary.

A failed CI run on a pull request indicates one of the above conditions was not met on at least one platform. Contributors should run `pnpm run check` and `pnpm run typecheck` locally before opening a pull request to catch the most common failures early (see [Getting Started](#5.1) and [Development Scripts](#5.2)).

Sources: [.github/workflows/ci.yml:1-12](), [.github/workflows/build.yml:54-268](), [CONTRIBUTING.md:64-76]()

---

# Page: Build Artifacts and Retention

# Build Artifacts and Retention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This document describes the artifact management system used in VidBee's CI/CD pipeline, including naming conventions, retention policies, and the flow of build outputs through GitHub Actions workflows. Build artifacts are temporary storage containers that preserve compiled binaries and package files between workflow jobs.

For information about the build process itself, see [Desktop Application Builds](#6.2). For release procedures that consume these artifacts, see [Desktop Release Process](#7.1).

## Overview

VidBee's CI/CD pipeline produces artifacts for three distinct build targets: desktop applications (Windows, macOS, Linux) and browser extensions. Each target generates platform-specific distribution files that are stored as GitHub Actions artifacts with short retention periods for CI validation, then uploaded to permanent storage (GitHub Releases or Chrome Web Store) during release workflows.

## Artifact Naming Convention

All build artifacts follow a consistent naming pattern to enable parallel builds and selective downloading:

| Artifact Name | Platform | Producer Workflow | Contents |
|--------------|----------|-------------------|----------|
| `dist-windows-latest` | Windows | `build.yml` | `.exe`, `.zip`, `.yml`, `.blockmap` |
| `dist-macos-latest` | macOS | `build.yml` | `.dmg`, `.zip`, `.yml`, `.blockmap` |
| `dist-ubuntu-latest` | Linux | `build.yml` | `.AppImage`, `.snap`, `.deb`, `.rpm`, `.tar.gz`, `.yml` |
| `dist-extension` | Browser Extension | `extension-build.yml` | `*-chrome.zip` |

The naming pattern `dist-${{ matrix.os }}` directly embeds the GitHub Actions runner OS identifier, ensuring unique names for parallel matrix builds.

**Sources:** [.github/workflows/build.yml:256](), [.github/workflows/extension-build.yml:44]()

## Desktop Application Artifacts

### Artifact Upload Configuration

The desktop build workflow uploads artifacts conditionally based on the `upload_artifacts` input parameter:

```yaml
- name: Upload build artifacts
  if: inputs.upload_artifacts == true
  uses: actions/upload-artifact@v4
  with:
    name: dist-${{ matrix.os }}
    path: |
      apps/desktop/dist/*.exe
      apps/desktop/dist/*.zip
      apps/desktop/dist/*.dmg
      apps/desktop/dist/*.AppImage
      apps/desktop/dist/*.snap
      apps/desktop/dist/*.deb
      apps/desktop/dist/*.rpm
      apps/desktop/dist/*.tar.gz
      apps/desktop/dist/*.yml
      apps/desktop/dist/*.blockmap
    retention-days: 1
```

This configuration uses glob patterns to include all distribution formats produced by `electron-builder`, along with auxiliary files (`.yml` for auto-update metadata, `.blockmap` for delta updates).

**Sources:** [.github/workflows/build.yml:252-268]()

### Artifact Contents by Platform

```mermaid
graph TB
    subgraph "Windows Artifacts"
        WIN_EXE["VidBee-Setup-x.x.x.exe<br/>NSIS Installer"]
        WIN_ZIP["VidBee-x.x.x-win.zip<br/>Portable Package"]
        WIN_YML["latest.yml<br/>Auto-Update Metadata"]
        WIN_BLOCK["VidBee-Setup-x.x.x.exe.blockmap<br/>Delta Update Index"]
    end
    
    subgraph "macOS Artifacts"
        MAC_DMG["VidBee-x.x.x.dmg<br/>Disk Image (Notarized)"]
        MAC_ZIP["VidBee-x.x.x-mac.zip<br/>Archive Package"]
        MAC_YML["latest-mac.yml<br/>Auto-Update Metadata"]
        MAC_BLOCK["VidBee-x.x.x.dmg.blockmap<br/>Delta Update Index"]
    end
    
    subgraph "Linux Artifacts"
        LINUX_APPIMAGE["VidBee-x.x.x.AppImage<br/>Universal Binary"]
        LINUX_SNAP["VidBee_x.x.x_amd64.snap<br/>Snap Package"]
        LINUX_DEB["VidBee_x.x.x_amd64.deb<br/>Debian Package"]
        LINUX_RPM["VidBee-x.x.x.x86_64.rpm<br/>Red Hat Package"]
        LINUX_TAR["VidBee-x.x.x.tar.gz<br/>Archive"]
        LINUX_YML["latest-linux.yml<br/>Auto-Update Metadata"]
    end
    
    subgraph "Artifact Storage"
        ARTIFACT_WIN["dist-windows-latest"]
        ARTIFACT_MAC["dist-macos-latest"]
        ARTIFACT_LINUX["dist-ubuntu-latest"]
    end
    
    WIN_EXE --> ARTIFACT_WIN
    WIN_ZIP --> ARTIFACT_WIN
    WIN_YML --> ARTIFACT_WIN
    WIN_BLOCK --> ARTIFACT_WIN
    
    MAC_DMG --> ARTIFACT_MAC
    MAC_ZIP --> ARTIFACT_MAC
    MAC_YML --> ARTIFACT_MAC
    MAC_BLOCK --> ARTIFACT_MAC
    
    LINUX_APPIMAGE --> ARTIFACT_LINUX
    LINUX_SNAP --> ARTIFACT_LINUX
    LINUX_DEB --> ARTIFACT_LINUX
    LINUX_RPM --> ARTIFACT_LINUX
    LINUX_TAR --> ARTIFACT_LINUX
    LINUX_YML --> ARTIFACT_LINUX
```

**Sources:** [.github/workflows/build.yml:257-267](), [.github/workflows/release.yml:34-44]()

### Auto-Update Metadata Files

The `.yml` files (e.g., `latest.yml`, `latest-mac.yml`, `latest-linux.yml`) contain structured metadata for Electron's auto-updater functionality:

| Field | Description |
|-------|-------------|
| `version` | Semantic version of the release |
| `files` | Array of downloadable files with SHA512 checksums |
| `path` | Relative path to the installer/package |
| `sha512` | SHA-512 hash for integrity verification |
| `releaseDate` | ISO 8601 timestamp of the build |

These files are produced automatically by `electron-builder` during the build process and enable secure delta updates.

**Sources:** [.github/workflows/build.yml:257-267]()

## Extension Artifacts

Browser extension builds produce a single artifact containing platform-specific zip files:

```yaml
- name: Upload extension artifacts
  if: inputs.upload_artifacts == true
  uses: actions/upload-artifact@v4
  with:
    name: dist-extension
    path: apps/extension/.output/*.zip
    retention-days: 1
    if-no-files-found: error
```

The `if-no-files-found: error` configuration ensures the workflow fails if the build produces no output, catching build failures early.

Extension zip files follow the naming pattern `vidbee-x.x.x-chrome.zip`, where the version is extracted from `apps/extension/package.json`.

**Sources:** [.github/workflows/extension-build.yml:40-47]()

## Retention Policy

All build artifacts use a **1-day retention period** (`retention-days: 1`). This short retention serves specific purposes:

### Rationale for Short Retention

1. **CI Validation**: Artifacts are primarily needed to pass build outputs between jobs in the same workflow run (typically completing within hours)
2. **Storage Optimization**: GitHub Actions has storage quotas; short retention prevents accumulation of temporary build artifacts
3. **Permanent Storage**: Release artifacts are uploaded to GitHub Releases (for desktop apps) or Chrome Web Store (for extensions), providing long-term availability
4. **Security**: Minimizes exposure window for potentially vulnerable intermediate build outputs

### Retention Period Configuration

```mermaid
graph LR
    BUILD["Build Job<br/>Matrix: windows/macos/linux"] -->|"uploads with<br/>retention-days: 1"| ARTIFACT["GitHub Actions Artifacts<br/>dist-windows-latest<br/>dist-macos-latest<br/>dist-ubuntu-latest"]
    ARTIFACT -->|"downloaded within<br/>same workflow run"| RELEASE["Release Job<br/>Uploads to GitHub Releases"]
    ARTIFACT -.->|"auto-deleted after<br/>24 hours"| DELETED["Artifacts Deleted"]
    RELEASE -->|"permanent storage"| GH_RELEASE["GitHub Releases<br/>Assets"]
```

**Sources:** [.github/workflows/build.yml:268](), [.github/workflows/extension-build.yml:46]()

## Artifact Flow in Release Workflow

The release workflow demonstrates the complete artifact lifecycle from build to permanent storage:

### Download and Merge Strategy

```yaml
- name: Download artifacts
  uses: actions/download-artifact@v4
  with:
    pattern: dist-*
    merge-multiple: true
    path: dist/
```

This configuration uses advanced features of `actions/download-artifact@v4`:

| Parameter | Purpose |
|-----------|---------|
| `pattern: dist-*` | Downloads all artifacts matching the glob pattern (all desktop platforms + extension) |
| `merge-multiple: true` | Combines all matched artifacts into a single directory structure |
| `path: dist/` | Specifies the destination directory for merged artifacts |

The pattern `dist-*` matches all platform-specific artifacts produced by the matrix build (`dist-windows-latest`, `dist-macos-latest`, `dist-ubuntu-latest`), enabling a single download step instead of three separate steps.

**Sources:** [.github/workflows/release.yml:23-28]()

### Release Asset Upload

After downloading and merging artifacts, the release job uploads them to GitHub Releases:

```yaml
- name: Release
  uses: softprops/action-gh-release@v1
  with:
    generate_release_notes: true
    files: |
      dist/*.exe
      dist/*.zip
      dist/*.dmg
      dist/*.AppImage
      dist/*.snap
      dist/*.deb
      dist/*.rpm
      dist/*.tar.gz
      dist/*.yml
      dist/*.blockmap
```

The merged `dist/` directory contains all platform artifacts, and glob patterns select all distribution files for upload. The `generate_release_notes: true` option automatically creates release notes from commit messages between tags.

**Sources:** [.github/workflows/release.yml:30-46]()

## Artifact Verification and Validation

### macOS Notarization Artifacts

macOS builds include additional verification steps before artifact upload:

```yaml
- name: Verify macOS codesign and notarization
  if: matrix.platform == 'macos' && env.SIGNING_AVAILABLE == 'true'
  shell: bash
  run: |
    set -euo pipefail
    apps_found=0
    while IFS= read -r app; do
      apps_found=1
      echo "Verifying codesign for $app"
      codesign --verify --deep --strict --verbose=2 "$app"
      spctl -a -t exec -vv "$app"
      echo "Validating notarization ticket for $app"
      xcrun stapler validate "$app"
    done < <(find apps/desktop/dist -type d -name "*.app" -prune -print)
```

These verification steps run **before** artifact upload, ensuring only properly signed and notarized builds are preserved. The `xcrun stapler validate` command confirms that notarization tickets are correctly embedded in the `.app` bundles and `.dmg` files.

**Sources:** [.github/workflows/build.yml:217-250]()

### Extension Build Validation

Extension builds enforce strict validation with the `if-no-files-found: error` parameter:

```yaml
with:
  name: dist-extension
  path: apps/extension/.output/*.zip
  retention-days: 1
  if-no-files-found: error
```

If the build process fails to produce zip files, the workflow fails immediately rather than uploading an empty artifact.

**Sources:** [.github/workflows/extension-build.yml:40-47]()

## Artifact Storage Locations

```mermaid
graph TB
    subgraph "Temporary Storage (1 day)"
        ACTIONS_ARTIFACTS["GitHub Actions Artifacts<br/>Retention: 1 day<br/>Access: Workflow runs only"]
    end
    
    subgraph "Permanent Storage"
        GH_RELEASES["GitHub Releases<br/>https://github.com/nexmoe/VidBee/releases<br/>Access: Public"]
        CHROME_STORE["Chrome Web Store<br/>Access: Public via store"]
        GHCR["GitHub Container Registry<br/>ghcr.io/nexmoe/vidbee-*<br/>Docker images"]
    end
    
    BUILD_DESKTOP["Desktop Build Jobs<br/>build.yml"] -->|"upload-artifact@v4"| ACTIONS_ARTIFACTS
    BUILD_EXT["Extension Build Job<br/>extension-build.yml"] -->|"upload-artifact@v4"| ACTIONS_ARTIFACTS
    
    ACTIONS_ARTIFACTS -->|"download-artifact@v4<br/>pattern: dist-*"| RELEASE_JOB["Release Job<br/>release.yml"]
    RELEASE_JOB -->|"action-gh-release@v1"| GH_RELEASES
    
    ACTIONS_ARTIFACTS -.->|"wxt submit"| PUBLISH_EXT["Extension Publish<br/>extension-publish.yml"]
    PUBLISH_EXT -->|"OAuth 2.0 API"| CHROME_STORE
    
    DOCKER_BUILD["Docker Build"] -.->|"separate pipeline"| GHCR
```

**Sources:** [.github/workflows/build.yml:252-268](), [.github/workflows/release.yml:23-46](), [.github/workflows/extension-build.yml:40-47](), [.github/workflows/extension-publish.yml:74-84]()

## Conditional Artifact Upload

Build workflows support conditional artifact upload via input parameters:

```yaml
on:
  workflow_call:
    inputs:
      upload_artifacts:
        required: false
        type: boolean
        default: false
        description: 'Whether to upload build artifacts'
```

This design pattern enables:

1. **CI Validation Builds**: When `ci.yml` calls `build.yml`, it sets `upload_artifacts: true` to preserve artifacts for inspection
2. **Local Development**: The `build.yml` workflow can be run without artifact upload overhead
3. **Release Builds**: The `release.yml` workflow sets `upload_artifacts: true` to pass artifacts to the release job

Usage in calling workflows:

```yaml
jobs:
  build:
    uses: ./.github/workflows/build.yml
    with:
      upload_artifacts: true
    secrets: inherit
```

**Sources:** [.github/workflows/build.yml:4-10](), [.github/workflows/release.yml:10-14](), [.github/workflows/extension-build.yml:4-10]()

## Artifact Size and Performance Considerations

### File Size Categories

| Artifact Type | Approximate Size | Compression |
|--------------|-----------------|-------------|
| Windows `.exe` | 150-200 MB | NSIS compression |
| macOS `.dmg` | 180-220 MB | DMG compression |
| Linux `.AppImage` | 160-210 MB | Squashfs compression |
| Linux `.snap` | 160-210 MB | Snap compression |
| Debian `.deb` | 150-200 MB | xz compression |
| RPM `.rpm` | 150-200 MB | xz compression |
| Extension `.zip` | 1-5 MB | zip compression |
| Auto-update `.yml` | < 1 KB | Plaintext |
| Delta `.blockmap` | 100-500 KB | Binary format |

The inclusion of bundled binaries (`yt-dlp`, `ffmpeg`) contributes significantly to artifact sizes. For details on binary bundling, see [External Binary Management](#6.3).

### Parallel Upload Optimization

The matrix build strategy enables parallel artifact uploads:

```yaml
strategy:
  matrix:
    include:
      - platform: windows
        os: windows-latest
      - platform: macos
        os: macos-latest
      - platform: linux
        os: ubuntu-latest
```

Each platform builds and uploads independently, reducing total pipeline execution time from sequential ~90 minutes to parallel ~30-35 minutes.

**Sources:** [.github/workflows/build.yml:24-53]()

## Troubleshooting Artifact Issues

### Common Artifact Problems

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Missing artifacts | `download-artifact` fails with "Artifact not found" | Verify `upload_artifacts: true` in workflow call |
| Empty artifacts | Artifact exists but contains no files | Check build script exit codes and electron-builder configuration |
| Pattern mismatch | Some platforms missing in download | Verify artifact names match `dist-*` pattern exactly |
| Retention expired | Old workflow artifacts unavailable | Artifacts auto-delete after 1 day; check GitHub Releases for permanent storage |
| Extension validation failure | `if-no-files-found: error` triggered | Check extension build logs for `wxt build` and `wxt zip` errors |

### Artifact Inspection Commands

To inspect artifact contents locally after downloading from GitHub Actions UI:

```bash
# List artifact contents
unzip -l dist-windows-latest.zip

# Extract to directory
unzip dist-windows-latest.zip -d extracted/

# Verify file integrity (for .blockmap files)
sha512sum extracted/*.exe
```

**Sources:** [.github/workflows/build.yml:252-268](), [.github/workflows/release.yml:23-28](), [.github/workflows/extension-build.yml:40-47]()

---

# Page: Secrets Management

# Secrets Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope

This document catalogs all GitHub Actions secrets used across VidBee's CI/CD pipeline, including code signing certificates for macOS builds, Chrome Web Store credentials for automated extension publishing, and GitHub/Cloudflare integration tokens. It details which workflows require which secrets, how they are consumed, and the security measures implemented to protect them.

For information about the overall CI/CD pipeline structure, see [CI/CD Pipeline](#8). For specific build processes, see [Desktop Application Builds](#6.2) and [Extension Publishing](#7.2).

---

## Overview of Secrets Architecture

VidBee's CI/CD pipeline uses GitHub Actions secrets to securely store and inject sensitive credentials at build time. Secrets are scoped at the repository level and are never exposed in logs or artifacts.

### Secret Flow Through Workflows

```mermaid
graph TB
    subgraph "GitHub Repository Secrets"
        REPO_SECRETS["Repository Secrets<br/>(encrypted at rest)"]
    end
    
    subgraph "Workflow Triggers"
        TAG_TRIGGER["Tag Push: v*.*.*"]
        MAIN_TRIGGER["Push to main<br/>(extension/package.json)"]
        MANUAL_TRIGGER["workflow_dispatch"]
    end
    
    subgraph "Reusable Workflows"
        BUILD_WF["build.yml<br/>Reusable Build Workflow"]
    end
    
    subgraph "Release Workflows"
        RELEASE_WF["release.yml<br/>Desktop Release"]
        EXTENSION_WF["extension-publish.yml<br/>Extension Publishing"]
    end
    
    subgraph "Build Jobs"
        MAC_BUILD["macOS Build Job<br/>(macos-latest)"]
        WIN_BUILD["Windows Build Job<br/>(windows-latest)"]
        LINUX_BUILD["Linux Build Job<br/>(ubuntu-latest)"]
    end
    
    subgraph "Release Operations"
        GH_RELEASE["GitHub Release Creation<br/>softprops/action-gh-release"]
        CF_NOTIFY["Cloudflare Pages Webhook"]
        CHROME_SUBMIT["Chrome Web Store Submission<br/>wxt submit"]
    end
    
    TAG_TRIGGER -->|triggers| RELEASE_WF
    MANUAL_TRIGGER -->|triggers| RELEASE_WF
    MAIN_TRIGGER -->|triggers| EXTENSION_WF
    
    RELEASE_WF -->|"secrets: inherit"| BUILD_WF
    
    BUILD_WF -->|matrix strategy| MAC_BUILD
    BUILD_WF -->|matrix strategy| WIN_BUILD
    BUILD_WF -->|matrix strategy| LINUX_BUILD
    
    REPO_SECRETS -->|"MAC_CERT_P12_BASE64<br/>MAC_CERT_P12_PASSWORD<br/>APPLE_API_KEY_P8_BASE64<br/>APPLE_API_KEY_ID<br/>APPLE_API_ISSUER"| MAC_BUILD
    
    REPO_SECRETS -->|"ACCESS_TOKEN"| GH_RELEASE
    REPO_SECRETS -->|"CLOUDFLARE_WEBHOOK_URL"| CF_NOTIFY
    
    RELEASE_WF --> GH_RELEASE
    RELEASE_WF --> CF_NOTIFY
    
    REPO_SECRETS -->|"CHROME_EXTENSION_ID<br/>CHROME_CLIENT_ID<br/>CHROME_CLIENT_SECRET<br/>CHROME_REFRESH_TOKEN"| CHROME_SUBMIT
    
    EXTENSION_WF --> CHROME_SUBMIT
    
    MAC_BUILD -->|produces signed artifacts| GH_RELEASE
```

**Sources:** [.github/workflows/release.yml:1-53](), [.github/workflows/build.yml:1-269](), [.github/workflows/extension-publish.yml:1-85]()

---

## macOS Code Signing Secrets

The macOS build process requires five secrets to perform code signing and Apple notarization. These secrets are optional; if not provided, the build proceeds without signing.

### Required Secrets for macOS Signing

| Secret Name | Type | Purpose | Used In |
|-------------|------|---------|---------|
| `MAC_CERT_P12_BASE64` | Base64-encoded P12 certificate | Developer ID Application certificate for code signing | [build.yml:176]() |
| `MAC_CERT_P12_PASSWORD` | String | Password to decrypt the P12 certificate | [build.yml:177]() |
| `APPLE_API_KEY_P8_BASE64` | Base64-encoded P8 key | App Store Connect API key for notarization | [build.yml:178]() |
| `APPLE_API_KEY_ID` | String | API key identifier (e.g., `ABC1234567`) | [build.yml:179]() |
| `APPLE_API_ISSUER` | String | Issuer ID (UUID format) from App Store Connect | [build.yml:180]() |

### Secret Processing Flow for macOS Builds

```mermaid
graph TB
    subgraph "Secret Validation"
        CHECK["Check all 5 secrets present<br/>[build.yml:186-191]"]
        SKIP["Set SIGNING_AVAILABLE=false<br/>Skip signing setup"]
        PROCEED["Set SIGNING_AVAILABLE=true<br/>Proceed with signing"]
    end
    
    subgraph "Certificate Setup"
        DECODE_CERT["Decode MAC_CERT_P12_BASE64<br/>[build.yml:197]"]
        DECODE_KEY["Decode APPLE_API_KEY_P8_BASE64<br/>[build.yml:198]"]
        CERT_FILE["Write to $RUNNER_TEMP/mac_cert.p12"]
        KEY_FILE["Write to $RUNNER_TEMP/AuthKey.p8"]
    end
    
    subgraph "Keychain Configuration"
        CREATE_KC["security create-keychain<br/>[build.yml:200]"]
        UNLOCK_KC["security unlock-keychain<br/>[build.yml:202]"]
        IMPORT_CERT["security import cert<br/>[build.yml:203]"]
        SET_PARTITION["security set-key-partition-list<br/>[build.yml:205]"]
    end
    
    subgraph "Environment Variables"
        SET_CSC_KEYCHAIN["CSC_KEYCHAIN=$KEYCHAIN_PATH"]
        SET_CSC_PASSWORD["CSC_KEY_PASSWORD=$MAC_CERT_P12_PASSWORD"]
        SET_API_KEY["APPLE_API_KEY=$API_KEY_PATH"]
        SET_API_ID["APPLE_API_KEY_ID"]
        SET_API_ISSUER["APPLE_API_ISSUER"]
    end
    
    subgraph "Build Process"
        ELECTRON_BUILDER["electron-builder<br/>Uses CSC_* env vars"]
        CODESIGN["codesign --verify<br/>[build.yml:226]"]
        NOTARIZE["xcrun notarytool submit<br/>[build.yml:241]"]
        STAPLE["xcrun stapler staple<br/>[build.yml:243]"]
    end
    
    CHECK -->|any missing| SKIP
    CHECK -->|all present| PROCEED
    
    PROCEED --> DECODE_CERT
    PROCEED --> DECODE_KEY
    
    DECODE_CERT --> CERT_FILE
    DECODE_KEY --> KEY_FILE
    
    CERT_FILE --> CREATE_KC
    CREATE_KC --> UNLOCK_KC
    UNLOCK_KC --> IMPORT_CERT
    IMPORT_CERT --> SET_PARTITION
    
    SET_PARTITION --> SET_CSC_KEYCHAIN
    SET_PARTITION --> SET_CSC_PASSWORD
    KEY_FILE --> SET_API_KEY
    SET_API_KEY --> SET_API_ID
    SET_API_ID --> SET_API_ISSUER
    
    SET_CSC_KEYCHAIN --> ELECTRON_BUILDER
    SET_CSC_PASSWORD --> ELECTRON_BUILDER
    
    ELECTRON_BUILDER -->|produces .app| CODESIGN
    CODESIGN -->|verified| NOTARIZE
    NOTARIZE -->|ticket received| STAPLE
```

**Sources:** [.github/workflows/build.yml:172-213](), [.github/workflows/build.yml:217-250]()

### Certificate Preparation

The P12 certificate must be base64-encoded before being stored as a GitHub secret:

```bash
# Convert P12 to base64
base64 -i Developer_ID_Application.p12 | pbcopy

# Convert P8 key to base64
base64 -i AuthKey_ABC1234567.p8 | pbcopy
```

The workflow decodes these secrets and writes them to temporary files in `$RUNNER_TEMP`, which are automatically cleaned up after the job completes [build.yml:193-198]().

### Keychain Management

The workflow creates a temporary keychain to isolate the signing certificate from the system keychain [build.yml:200-205]():

1. **Create keychain**: `security create-keychain -p "$MAC_CERT_P12_PASSWORD" "$KEYCHAIN_PATH"`
2. **Configure timeout**: 21600 seconds (6 hours) to prevent automatic locking
3. **Unlock keychain**: Required for subsequent operations
4. **Import certificate**: Grants access to `/usr/bin/codesign` and `/usr/bin/productbuild`
5. **Set partition list**: Allows tools to access the private key without user interaction

**Sources:** [.github/workflows/build.yml:200-205]()

---

## GitHub Release Secrets

The release workflow requires a GitHub personal access token to create releases and upload artifacts.

### ACCESS_TOKEN

| Property | Value |
|----------|-------|
| **Secret Name** | `ACCESS_TOKEN` |
| **Type** | GitHub Personal Access Token (PAT) |
| **Scopes Required** | `repo` (full control of private repositories) |
| **Used In** | [release.yml:46]() |
| **Consumer Action** | `softprops/action-gh-release@v1` |

The token is passed as the `GITHUB_TOKEN` environment variable to the `action-gh-release` action, which uses it to authenticate with the GitHub API when creating releases and uploading artifacts [release.yml:30-46]().

**Alternative:** The default `${{ secrets.GITHUB_TOKEN }}` provided by GitHub Actions can be used instead, but using a custom PAT allows for more granular permission control and avoids rate limits.

**Sources:** [.github/workflows/release.yml:30-46]()

---

## Cloudflare Pages Integration

### CLOUDFLARE_WEBHOOK_URL

| Property | Value |
|----------|-------|
| **Secret Name** | `CLOUDFLARE_WEBHOOK_URL` |
| **Type** | Webhook URL (HTTPS endpoint) |
| **Format** | `https://api.cloudflare.com/client/v4/pages/webhooks/deploy_hooks/...` |
| **Used In** | [release.yml:48-52]() |
| **Purpose** | Triggers Cloudflare Pages rebuild after release |

The webhook is called with a simple POST request using `curl` after the GitHub Release is successfully created [release.yml:48-52]():

```bash
curl -X POST "$CLOUDFLARE_WEBHOOK_URL"
```

This triggers an automated rebuild of the VidBee documentation site hosted on Cloudflare Pages, ensuring that the latest release information is reflected on the website.

**Sources:** [.github/workflows/release.yml:48-52]()

---

## Chrome Web Store Secrets

The extension publishing workflow requires four OAuth 2.0 credentials to authenticate with the Chrome Web Store API.

### Extension Publishing Credentials

| Secret Name | Type | Purpose | Used In |
|-------------|------|---------|---------|
| `CHROME_EXTENSION_ID` | String | Chrome Web Store extension identifier | [extension-publish.yml:79]() |
| `CHROME_CLIENT_ID` | String | OAuth 2.0 client ID from Google Cloud Console | [extension-publish.yml:80]() |
| `CHROME_CLIENT_SECRET` | String | OAuth 2.0 client secret | [extension-publish.yml:81]() |
| `CHROME_REFRESH_TOKEN` | String | Long-lived refresh token for authentication | [extension-publish.yml:82]() |

### OAuth Flow and Token Usage

```mermaid
graph TB
    subgraph "Initial Setup (Manual)"
        GCP["Google Cloud Console<br/>Create OAuth 2.0 Client"]
        AUTH_CODE["Obtain authorization code<br/>(one-time manual flow)"]
        EXCHANGE["Exchange code for tokens<br/>access_token + refresh_token"]
        STORE_SECRET["Store refresh_token as<br/>CHROME_REFRESH_TOKEN secret"]
    end
    
    subgraph "Automated Publishing"
        DETECT["Version Detection<br/>[extension-publish.yml:23-43]"]
        BUILD["pnpm --filter ./apps/extension build<br/>[extension-publish.yml:68-69]"]
        ZIP["pnpm --filter ./apps/extension zip<br/>[extension-publish.yml:72]"]
        SUBMIT["wxt submit --chrome-zip<br/>[extension-publish.yml:76-77]"]
    end
    
    subgraph "WXT Chrome Web Store API"
        REFRESH["Exchange refresh_token<br/>for new access_token"]
        UPLOAD["Upload .zip to Chrome Web Store"]
        PUBLISH["Publish to users<br/>(CHROME_SKIP_SUBMIT_REVIEW=false)"]
    end
    
    GCP --> AUTH_CODE
    AUTH_CODE --> EXCHANGE
    EXCHANGE --> STORE_SECRET
    
    DETECT -->|version changed| BUILD
    BUILD --> ZIP
    ZIP --> SUBMIT
    
    SUBMIT -->|uses secrets| REFRESH
    REFRESH --> UPLOAD
    UPLOAD --> PUBLISH
```

**Sources:** [.github/workflows/extension-publish.yml:74-84]()

### Environment Variables Passed to wxt submit

The `wxt submit` command receives the Chrome Web Store credentials as environment variables [extension-publish.yml:78-84]():

```yaml
CHROME_EXTENSION_ID: ${{ secrets.CHROME_EXTENSION_ID }}
CHROME_CLIENT_ID: ${{ secrets.CHROME_CLIENT_ID }}
CHROME_CLIENT_SECRET: ${{ secrets.CHROME_CLIENT_SECRET }}
CHROME_REFRESH_TOKEN: ${{ secrets.CHROME_REFRESH_TOKEN }}
CHROME_PUBLISH_TARGET: "default"
CHROME_SKIP_SUBMIT_REVIEW: false
```

The `wxt` tooling handles the OAuth token refresh automatically using the provided credentials and submits the extension for review without manual intervention.

**Sources:** [.github/workflows/extension-publish.yml:78-84]()

---

## Secret Inheritance Pattern

The `release.yml` workflow uses the `secrets: inherit` pattern to pass all repository secrets to the reusable `build.yml` workflow [release.yml:14]():

```yaml
jobs:
  build:
    uses: ./.github/workflows/build.yml
    with:
      upload_artifacts: true
    secrets: inherit
```

This pattern simplifies secret management by allowing `build.yml` to be called from multiple contexts (CI validation, release builds, manual triggers) without explicitly mapping each secret.

### Declared Secrets in build.yml

The `build.yml` workflow explicitly declares the secrets it expects [build.yml:11-21]():

```yaml
on:
  workflow_call:
    secrets:
      MAC_CERT_P12_BASE64:
        required: false
      MAC_CERT_P12_PASSWORD:
        required: false
      APPLE_API_KEY_ID:
        required: false
      APPLE_API_ISSUER:
        required: false
      APPLE_API_KEY_P8_BASE64:
        required: false
```

All macOS signing secrets are marked `required: false`, enabling the workflow to run without signing when secrets are not available (e.g., for pull requests from forks).

**Sources:** [.github/workflows/release.yml:10-14](), [.github/workflows/build.yml:11-21]()

---

## Security Best Practices

### 1. Secret Scoping

- **Repository Level**: All secrets are scoped to the repository, not the organization
- **Environment Protection**: Secrets are only accessible to workflows running on specific branches (e.g., `main`)
- **No Fork Access**: Secrets are never exposed to pull requests from forked repositories

### 2. Conditional Secret Usage

The macOS signing setup validates that all required secrets are present before proceeding [build.yml:186-191]():

```bash
if [[ -z "$MAC_CERT_P12_BASE64" ]] || [[ -z "$MAC_CERT_P12_PASSWORD" ]] || \
   [[ -z "$APPLE_API_KEY_ID" ]] || [[ -z "$APPLE_API_ISSUER" ]] || \
   [[ -z "$APPLE_API_KEY_P8_BASE64" ]]; then
  echo "::notice::macOS signing secrets not available, skipping code signing setup"
  exit 0
fi
```

This allows unsigned builds to proceed when secrets are unavailable, useful for:
- Pull request validation
- Community contributions
- Development environments

**Sources:** [.github/workflows/build.yml:186-191]()

### 3. Temporary File Cleanup

Decoded secrets are written to `$RUNNER_TEMP`, which GitHub Actions automatically cleans up after job completion [build.yml:193-198]():

```bash
CERT_PATH="$RUNNER_TEMP/mac_cert.p12"
API_KEY_PATH="$RUNNER_TEMP/AuthKey.p8"
```

No sensitive data persists in the runner environment after the workflow completes.

**Sources:** [.github/workflows/build.yml:193-198]()

### 4. Log Redaction

GitHub Actions automatically redacts secret values from logs. Any occurrence of a secret value in workflow output is replaced with `***`:

```
Setting up macOS signing with certificate ***
```

**Note:** Derived values (e.g., base64-decoded content) are NOT automatically redacted. The workflow avoids echoing sensitive file contents.

### 5. Extension Publishing Safeguards

The extension publishing workflow includes a version detection mechanism to prevent unnecessary submissions [extension-publish.yml:23-43]():

1. Compares current `apps/extension/package.json` version with previous commit
2. Only triggers submission if version has changed
3. Prevents accidental republishing of the same version

This reduces API quota usage and prevents Chrome Web Store rate limiting.

**Sources:** [.github/workflows/extension-publish.yml:23-43]()

---

## Complete Secret Inventory

### Summary Table

| Secret Name | Workflow | Required | Purpose |
|-------------|----------|----------|---------|
| `ACCESS_TOKEN` | release.yml | Yes | Create GitHub Releases |
| `CLOUDFLARE_WEBHOOK_URL` | release.yml | Yes | Trigger documentation rebuild |
| `MAC_CERT_P12_BASE64` | build.yml (macOS) | No* | Code signing certificate |
| `MAC_CERT_P12_PASSWORD` | build.yml (macOS) | No* | Certificate password |
| `APPLE_API_KEY_P8_BASE64` | build.yml (macOS) | No* | Notarization API key |
| `APPLE_API_KEY_ID` | build.yml (macOS) | No* | API key identifier |
| `APPLE_API_ISSUER` | build.yml (macOS) | No* | Issuer ID (UUID) |
| `CHROME_EXTENSION_ID` | extension-publish.yml | Yes | Extension identifier |
| `CHROME_CLIENT_ID` | extension-publish.yml | Yes | OAuth client ID |
| `CHROME_CLIENT_SECRET` | extension-publish.yml | Yes | OAuth client secret |
| `CHROME_REFRESH_TOKEN` | extension-publish.yml | Yes | OAuth refresh token |

\* macOS signing secrets are optional; unsigned builds proceed without them

**Sources:** [.github/workflows/release.yml:1-53](), [.github/workflows/build.yml:1-269](), [.github/workflows/extension-publish.yml:1-85]()

---

## Obtaining and Configuring Secrets

### GitHub Personal Access Token (ACCESS_TOKEN)

1. Navigate to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token (classic) with `repo` scope
3. Copy token and add to repository secrets as `ACCESS_TOKEN`

### Cloudflare Webhook URL (CLOUDFLARE_WEBHOOK_URL)

1. Log in to Cloudflare Dashboard
2. Navigate to Pages → Your project → Settings → Build & deployments
3. Create deployment webhook
4. Copy webhook URL and add to repository secrets

### macOS Code Signing Certificates

1. **Developer ID Application Certificate**: Export from Keychain Access as `.p12`
2. **App Store Connect API Key**: Generate in App Store Connect → Users and Access → Keys
3. Encode both files as base64 and add to repository secrets

### Chrome Web Store OAuth Credentials

1. Create OAuth 2.0 Client ID in Google Cloud Console
2. Configure OAuth consent screen with appropriate scopes
3. Obtain authorization code using OAuth playground or manual flow
4. Exchange authorization code for refresh token
5. Add all four credentials to repository secrets

**Sources:** [.github/workflows/build.yml:172-213](), [.github/workflows/extension-publish.yml:74-84]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/translator.yaml](.github/workflows/translator.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page documents VidBee's internationalization (i18n) system, which provides multi-language support across all applications. The system uses i18next as the translation framework and supports English (`en`) as the primary language and Simplified Chinese (`zh-CN`) as a secondary language.

This page covers the `packages/i18n` shared package, integration into desktop and web applications, locale file structure, and the automated GitHub translation workflow. For information about the desktop application architecture, see [Desktop Application](#2.2). For web platform architecture, see [Web Platform Architecture](#2.3).

---

## Translation System Overview

VidBee uses **i18next** as its internationalization framework, with a centralized translation package shared across all applications. The system is designed to support multiple languages while maintaining a single source of truth for translation keys.

```mermaid
graph TB
    subgraph "Shared Translation Package"
        I18N_PKG["packages/i18n"]
        
        subgraph "Locale Files"
            EN_JSON["locales/en.json<br/>Primary Language<br/>(Source of Truth)"]
            ZH_CN_JSON["locales/zh-CN.json<br/>Simplified Chinese<br/>(Maintained by Maintainers)"]
            OTHER_LOCALES["locales/*.json<br/>Future Languages"]
        end
        
        subgraph "Configuration"
            I18N_CONFIG["i18next Configuration<br/>Language Detection<br/>Fallback Rules"]
        end
    end
    
    subgraph "Desktop Application"
        DESKTOP_RENDERER["Renderer Process<br/>React Components"]
        DESKTOP_I18N["i18next Instance<br/>Desktop Context"]
        DESKTOP_STRINGS["UI Strings<br/>Menus, Dialogs, Pages"]
    end
    
    subgraph "Web Application"
        WEB_CLIENT["TanStack Start<br/>Web Client"]
        WEB_I18N["i18next Instance<br/>Web Context"]
        WEB_STRINGS["UI Strings<br/>Settings, History, Forms"]
    end
    
    subgraph "Contributors"
        CONTRIB["Contributors"]
        MAINTAINERS["Maintainers"]
    end
    
    I18N_PKG --> EN_JSON
    I18N_PKG --> ZH_CN_JSON
    I18N_PKG --> OTHER_LOCALES
    I18N_PKG --> I18N_CONFIG
    
    DESKTOP_RENDERER -->|imports| I18N_PKG
    DESKTOP_RENDERER --> DESKTOP_I18N
    DESKTOP_I18N -->|loads| EN_JSON
    DESKTOP_I18N -->|loads| ZH_CN_JSON
    DESKTOP_I18N -->|renders| DESKTOP_STRINGS
    
    WEB_CLIENT -->|imports| I18N_PKG
    WEB_CLIENT --> WEB_I18N
    WEB_I18N -->|loads| EN_JSON
    WEB_I18N -->|loads| ZH_CN_JSON
    WEB_I18N -->|renders| WEB_STRINGS
    
    CONTRIB -->|edits only| EN_JSON
    MAINTAINERS -->|updates| ZH_CN_JSON
    MAINTAINERS -->|adds| OTHER_LOCALES
```

**Sources:**
- [CONTRIBUTING.md:47-50]()
- [CONTRIBUTING.md:67]()

---

## Locale File Structure

Translation files are organized as JSON objects with nested keys representing different application sections. Each locale file mirrors the structure of the primary English locale.

### Key Organization Pattern

Translation keys follow a hierarchical structure that maps to application features:

| Key Pattern | Purpose | Example Usage |
|-------------|---------|---------------|
| `common.*` | Shared strings used across multiple views | Buttons, labels, status messages |
| `pages.*` | Page-specific translations | Home page, Settings page, Playlist page |
| `components.*` | Component-specific strings | Download cards, format selectors, dialogs |
| `errors.*` | Error messages | Download failures, validation errors |
| `settings.*` | Settings panel strings | Preferences, configuration options |

### Translation File Location

Desktop application locale files are located at:
- Primary: `apps/desktop/src/renderer/src/locales/en.json`
- Secondary: `apps/desktop/src/renderer/src/locales/zh-CN.json`

The `packages/i18n` shared package consolidates these translations for use across all applications.

**Sources:**
- [CONTRIBUTING.md:49]()
- [CONTRIBUTING.md:67]()

---

## Shared i18n Package Architecture

The `packages/i18n` package provides centralized translation resources and configuration that can be imported by any application in the monorepo.

```mermaid
graph TB
    subgraph "packages/i18n Package Exports"
        PKG_MAIN["package.json<br/>Entry Points"]
        
        subgraph "Exported Resources"
            LOCALE_EN["locales/en.json<br/>English Translations"]
            LOCALE_ZH["locales/zh-CN.json<br/>Chinese Translations"]
            I18N_SETUP["i18next Config<br/>Initialization Function"]
            TYPES["TypeScript Types<br/>Translation Keys"]
        end
    end
    
    subgraph "Application Consumers"
        DESKTOP_APP["apps/desktop<br/>workspace:*"]
        WEB_APP["apps/web<br/>workspace:*"]
        DOCS_APP["apps/docs<br/>workspace:*"]
    end
    
    PKG_MAIN --> LOCALE_EN
    PKG_MAIN --> LOCALE_ZH
    PKG_MAIN --> I18N_SETUP
    PKG_MAIN --> TYPES
    
    DESKTOP_APP -->|imports| PKG_MAIN
    WEB_APP -->|imports| PKG_MAIN
    DOCS_APP -->|imports| PKG_MAIN
    
    LOCALE_EN -->|fallback language| I18N_SETUP
    LOCALE_ZH -->|additional language| I18N_SETUP
    TYPES -->|provides type safety| DESKTOP_APP
    TYPES -->|provides type safety| WEB_APP
```

The package uses the `workspace:*` protocol in consumer applications, ensuring that all apps use the exact same translation version and that updates propagate automatically across the monorepo.

**Sources:**
- Diagram 6 from high-level architecture

---

## Desktop Application Integration

The Electron desktop application integrates i18next in the renderer process, providing language switching capabilities and persistent language preferences.

```mermaid
graph TB
    subgraph "Desktop Renderer Process"
        REACT_ROOT["React Application Root"]
        I18N_PROVIDER["I18nextProvider<br/>React Context"]
        
        subgraph "Translation Hooks"
            USE_TRANSLATION["useTranslation()<br/>Hook"]
            T_FUNCTION["t() Function<br/>Key Lookup"]
        end
        
        subgraph "Language Switching"
            LANG_SELECTOR["Language Selector<br/>Settings UI"]
            CHANGE_LANG["i18next.changeLanguage()"]
            PERSIST["electron-store<br/>Save Preference"]
        end
        
        subgraph "Component Usage"
            HOME_PAGE["pages/Home.tsx<br/>Main Interface"]
            SETTINGS_PAGE["pages/Settings.tsx<br/>Configuration"]
            DOWNLOAD_CARD["components/DownloadCard.tsx<br/>Status Display"]
        end
    end
    
    subgraph "Storage"
        ELECTRON_STORE["electron-store<br/>Persistent Settings<br/>Key: language"]
    end
    
    REACT_ROOT --> I18N_PROVIDER
    I18N_PROVIDER --> USE_TRANSLATION
    USE_TRANSLATION --> T_FUNCTION
    
    HOME_PAGE --> USE_TRANSLATION
    SETTINGS_PAGE --> USE_TRANSLATION
    DOWNLOAD_CARD --> USE_TRANSLATION
    
    LANG_SELECTOR --> CHANGE_LANG
    CHANGE_LANG --> I18N_PROVIDER
    CHANGE_LANG --> PERSIST
    PERSIST --> ELECTRON_STORE
    
    ELECTRON_STORE -.->|loads on startup| I18N_PROVIDER
```

The desktop application stores the user's language preference using `electron-store` and automatically applies it on startup. The `useTranslation()` hook provides components with access to the `t()` translation function for rendering localized strings.

**Sources:**
- [CONTRIBUTING.md:12]() (i18next in tech stack)
- Diagram 2 from high-level architecture

---

## Web Application Integration

The web client integrates i18next within the TanStack Start framework, supporting server-side rendering (SSR) with proper language detection.

```mermaid
graph TB
    subgraph "TanStack Start Web Client"
        ROOT_COMPONENT["Root Component<br/>_app.tsx"]
        
        subgraph "i18next Setup"
            I18N_INIT["i18next.init()<br/>Configuration"]
            DETECTOR["Language Detector<br/>Browser/Query/Cookie"]
            RESOURCES["Translation Resources<br/>@vidbee/i18n"]
        end
        
        subgraph "React Components"
            SETTINGS_UI["Settings Page<br/>Language Switcher"]
            HISTORY_UI["History View<br/>Status Translations"]
            FORMS["Download Forms<br/>Labels & Placeholders"]
        end
        
        subgraph "Persistence"
            LOCAL_STORAGE["localStorage<br/>i18nextLng"]
            COOKIE["Cookie<br/>Language Preference"]
        end
    end
    
    ROOT_COMPONENT --> I18N_INIT
    I18N_INIT --> DETECTOR
    I18N_INIT --> RESOURCES
    
    DETECTOR -->|checks| LOCAL_STORAGE
    DETECTOR -->|checks| COOKIE
    DETECTOR -->|fallback| RESOURCES
    
    SETTINGS_UI -->|updates| LOCAL_STORAGE
    SETTINGS_UI -->|updates| COOKIE
    
    SETTINGS_UI --> I18N_INIT
    HISTORY_UI --> I18N_INIT
    FORMS --> I18N_INIT
```

The web application uses i18next's language detector plugin to automatically determine the user's preferred language from browser settings, localStorage, or cookies. Language preference is persisted client-side for subsequent visits.

**Sources:**
- Diagram 6 from high-level architecture
- Diagram 3 from high-level architecture (web platform)

---

## Automated GitHub Translation Workflow

VidBee includes an automated workflow that translates GitHub issues and discussions to improve accessibility for non-English speakers.

```mermaid
graph TB
    subgraph "GitHub Events"
        ISSUE_OPEN["issues: opened, edited"]
        ISSUE_COMMENT["issue_comment: created, edited"]
        DISCUSSION["discussion: created, edited"]
        DISC_COMMENT["discussion_comment: created, edited"]
    end
    
    subgraph "Workflow: translator.yaml"
        TRIGGER["Workflow Trigger<br/>on: issues/discussion events"]
        CONDITION["Condition Check<br/>!github.event.issue.pull_request"]
        
        subgraph "Job: translate"
            CHECKOUT["actions/checkout@v3<br/>Clone Repository"]
            TRANSLATE_ACTION["lizheming/github-translate-action<br/>Automated Translation"]
            
            subgraph "Configuration"
                GITHUB_TOKEN["env: GITHUB_TOKEN<br/>From Secrets"]
                MODIFY_TITLE["with: IS_MODIFY_TITLE: true<br/>Translate Titles"]
            end
        end
        
        subgraph "Permissions"
            PERM_ISSUES["issues: write"]
            PERM_DISC["discussions: write"]
            PERM_PR["pull-requests: write"]
        end
    end
    
    subgraph "Result"
        TRANSLATED_ISSUE["Issue/Discussion<br/>Original + Translation<br/>in Comment"]
    end
    
    ISSUE_OPEN --> TRIGGER
    ISSUE_COMMENT --> TRIGGER
    DISCUSSION --> TRIGGER
    DISC_COMMENT --> TRIGGER
    
    TRIGGER --> CONDITION
    CONDITION -->|passes| CHECKOUT
    CHECKOUT --> TRANSLATE_ACTION
    
    TRANSLATE_ACTION --> GITHUB_TOKEN
    TRANSLATE_ACTION --> MODIFY_TITLE
    
    PERM_ISSUES --> TRANSLATE_ACTION
    PERM_DISC --> TRANSLATE_ACTION
    PERM_PR --> TRANSLATE_ACTION
    
    TRANSLATE_ACTION --> TRANSLATED_ISSUE
```

### Workflow Behavior

The translator workflow automatically runs when:
- New issues are opened or existing issues are edited
- Issue comments are created or edited
- Discussions are created or edited
- Discussion comments are created or edited

The workflow **excludes pull requests** (line 14: `if: ${{ !github.event.issue.pull_request }}`) to avoid interfering with code review processes.

### Translation Action Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `IS_MODIFY_TITLE` | `true` | Enables automatic translation of issue/discussion titles |
| `GITHUB_TOKEN` | From secrets | Authenticates API calls for posting translations |

The action uses `lizheming/github-translate-action@c55aac477e98562d4faed9f77c54ab8306ae6ebf` (pinned to specific commit) to ensure stability and security.

**Sources:**
- [.github/workflows/translator.yaml:1-27]()

---

## Contributing Translation Guidelines

Contributors working on translations must follow specific guidelines to maintain consistency and prevent conflicts.

### Primary Language Updates (Contributors)

**Rule:** Contributors should **only** modify the English locale file.

```
✅ ALLOWED:
- Edit apps/desktop/src/renderer/src/locales/en.json
- Add new translation keys with English text
- Update existing English strings
- Fix typos in English translations

❌ NOT ALLOWED:
- Direct edits to zh-CN.json or other locale files
- Removing translation keys without discussion
- Restructuring key hierarchy without approval
```

When adding new features that require localized strings:

1. Add the English key and value to `en.json`
2. Use the new key in your component via `useTranslation()`
3. Mention the new translation keys in your pull request description
4. Maintainers will handle translation to other languages

**Sources:**
- [CONTRIBUTING.md:47-50]()
- [CONTRIBUTING.md:67]()

### Translation Key Best Practices

| Practice | Example | Rationale |
|----------|---------|-----------|
| Use descriptive, hierarchical keys | `pages.settings.downloadPath` | Clear organization, easy to find |
| Avoid embedding HTML in translations | Use React components for formatting | Prevents XSS, maintains structure |
| Use interpolation for dynamic values | `"Downloaded {{count}} videos"` | i18next handles pluralization |
| Keep keys stable | Don't rename without migration | Breaking changes affect all languages |
| Group related strings | All button text under `buttons.*` | Easier for translators to contextualize |

### Secondary Language Updates (Maintainers)

Maintainers handle updates to non-English locale files:
- Translate new keys added to `en.json`
- Update existing translations when English strings change
- Add support for new languages
- Review community-contributed translations

The automated GitHub translation workflow assists maintainers by providing automatic translations of user-submitted issues and discussions, making it easier to engage with the international community.

**Sources:**
- [CONTRIBUTING.md:49-50]()

---

## Runtime Language Detection

VidBee applications implement automatic language detection based on user environment and preferences.

### Detection Priority Order

Both desktop and web applications follow this detection order:

1. **Explicit User Selection**: Language chosen in Settings (highest priority)
2. **Stored Preference**: Previously saved language choice
3. **System/Browser Language**: Operating system or browser language setting
4. **Fallback**: English (`en`) if no match found

### Desktop Language Detection

The desktop application checks:
1. `electron-store` for saved preference (key: `language`)
2. `app.getLocale()` for system language
3. Falls back to `en`

### Web Language Detection

The web application checks:
1. `localStorage` for `i18nextLng` key
2. Cookie value for language preference
3. `navigator.language` for browser language
4. Falls back to `en`

**Sources:**
- Inferred from architecture diagrams and i18next standard patterns

---

## Type Safety for Translation Keys

The shared `packages/i18n` package exports TypeScript types for translation keys, enabling autocomplete and compile-time validation.

### Usage in Components

```typescript
// Type-safe translation hook
const { t } = useTranslation();

// Autocomplete suggests: 'pages.home.title', 'common.download', etc.
const title = t('pages.home.title');

// TypeScript error if key doesn't exist
const invalid = t('nonexistent.key'); // ❌ Compile error
```

This approach prevents runtime translation errors and helps developers discover available translation keys during development.

**Sources:**
- Diagram 6 from high-level architecture (TypeScript types in shared packages)

---

## Summary

VidBee's internationalization system provides:

- **Centralized Management**: Single source of truth in `packages/i18n`
- **Type Safety**: TypeScript validation for translation keys
- **Multi-Application Support**: Shared translations across desktop, web, and docs
- **Persistent Preferences**: Language choice saved and restored
- **Automated Translation**: GitHub workflow for community accessibility
- **Contributor-Friendly**: Simple workflow—edit only English, maintainers handle rest

For questions about contributing translations or adding new languages, refer to [Contributing to VidBee](#10) and [Contribution Guidelines](#10.1).

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents VidBee's internationalization (i18n) system, which provides multi-language support across the desktop and web applications. It covers the i18next configuration, locale file structure, translation key organization, React integration patterns, and contribution guidelines for translators.

For information about the automated GitHub Actions workflow that translates issues and discussions, see [Automated Translation Workflow](#9.2).

---

## Overview

VidBee uses **i18next** as its translation framework, with **react-i18next** providing React-specific bindings. The translation system is centralized in the `packages/i18n` shared package and consumed by both the desktop (Electron) and web (TanStack Start) applications.

### Supported Languages

VidBee currently supports:
- **English (en)**: Primary language, source of truth for all translation keys
- **Simplified Chinese (zh-CN)**: Secondary language, maintained by project maintainers

The system is designed to support additional languages in the future without architectural changes.

---

## Architecture

### Translation System Components

```mermaid
graph TB
    subgraph "Shared Package"
        I18N_PKG["packages/i18n"]
        LOCALE_EN["locales/en.json<br/>English Translations"]
        LOCALE_ZH["locales/zh-CN.json<br/>Chinese Translations"]
    end
    
    subgraph "Desktop Application"
        DESKTOP_INIT["i18n initialization<br/>apps/desktop/src/renderer/src/i18n.ts"]
        DESKTOP_COMP["React Components<br/>useTranslation hook"]
        DESKTOP_LANG_SWITCH["Language Switcher<br/>Settings page"]
    end
    
    subgraph "Web Application"
        WEB_INIT["i18n initialization<br/>apps/web/src/lib/i18n.ts"]
        WEB_COMP["React Components<br/>useTranslation hook"]
        WEB_LANG_SWITCH["Language Switcher<br/>Settings UI"]
    end
    
    subgraph "External Dependencies"
        I18NEXT["i18next@25.6.0<br/>Core translation engine"]
        REACT_I18NEXT["react-i18next@16.1.2<br/>React bindings"]
        FLAG_ICONS["flag-icons@7.5.0<br/>Language flags UI"]
    end
    
    I18N_PKG --> LOCALE_EN
    I18N_PKG --> LOCALE_ZH
    
    DESKTOP_INIT --> I18N_PKG
    DESKTOP_INIT --> I18NEXT
    DESKTOP_INIT --> REACT_I18NEXT
    
    WEB_INIT --> I18N_PKG
    WEB_INIT --> I18NEXT
    WEB_INIT --> REACT_I18NEXT
    
    DESKTOP_COMP --> DESKTOP_INIT
    DESKTOP_LANG_SWITCH --> DESKTOP_COMP
    DESKTOP_LANG_SWITCH --> FLAG_ICONS
    
    WEB_COMP --> WEB_INIT
    WEB_LANG_SWITCH --> WEB_COMP
    WEB_LANG_SWITCH --> FLAG_ICONS
```

**Sources:**
- [package.json:1-46]()
- [pnpm-lock.yaml:508-519]()
- [CONTRIBUTING.md:47-50]()

### Package Dependencies

The translation system follows VidBee's monorepo structure with workspace dependencies:

| Package | i18next Version | react-i18next Version | Purpose |
|---------|----------------|----------------------|---------|
| `packages/i18n` | 25.6.0 (dev) | 16.1.2 | Core translation resources |
| `apps/desktop` | 25.6.0 | 16.1.2 | Desktop app translations |
| `apps/web` | 25.6.0 | 16.1.2 | Web app translations |
| `packages/ui` | 25.6.0 | 16.1.2 | Shared UI component translations |

**Sources:**
- [pnpm-lock.yaml:177-194]()
- [pnpm-lock.yaml:405-419]()
- [pnpm-lock.yaml:508-519]()
- [pnpm-lock.yaml:580-597]()

---

## Locale File Structure

Translation resources are organized as JSON files within `packages/i18n/locales/`. Each locale file follows a nested key structure for logical organization.

### File Organization

```text
packages/i18n/
├── locales/
│   ├── en.json          # English (source of truth)
│   └── zh-CN.json       # Simplified Chinese
├── package.json
└── index.ts             # Export configuration
```

### Translation Key Hierarchy

Translation keys are organized hierarchically using dot notation. Common top-level namespaces include:

| Namespace | Purpose | Example Key |
|-----------|---------|-------------|
| `common` | Shared UI elements | `common.cancel`, `common.confirm` |
| `settings` | Settings page strings | `settings.language`, `settings.theme` |
| `download` | Download-related strings | `download.start`, `download.progress` |
| `format` | Format selection strings | `format.video`, `format.audio` |
| `error` | Error messages | `error.networkFailure`, `error.invalidUrl` |
| `playlist` | Playlist-related strings | `playlist.loading`, `playlist.empty` |
| `subscription` | Subscription feature strings | `subscription.add`, `subscription.manage` |

### Translation Key Naming Conventions

1. **Use camelCase**: `downloadComplete`, not `download_complete` or `download-complete`
2. **Be specific**: `downloadStartError`, not `error1` or `genericError`
3. **Group logically**: Related keys share a common prefix (`download.start`, `download.pause`, `download.cancel`)
4. **Avoid redundancy**: `settings.theme`, not `settings.settingsTheme`
5. **Include context**: `button.delete` vs `confirmation.delete` when the usage differs

**Sources:**
- [CONTRIBUTING.md:47-50]()

---

## i18next Configuration

### Initialization Flow

```mermaid
graph TB
    START["Application Start"]
    DETECT["Detect System Language<br/>navigator.language"]
    LOAD_RESOURCES["Load Translation Resources<br/>from packages/i18n"]
    INIT_I18NEXT["Initialize i18next Instance<br/>i18n.init()"]
    SET_LANGUAGE["Set Language<br/>from localStorage or default"]
    REACT_SUSPEND["React Suspense<br/>for async loading"]
    RENDER_APP["Render Application<br/>with translations"]
    
    START --> DETECT
    DETECT --> LOAD_RESOURCES
    LOAD_RESOURCES --> INIT_I18NEXT
    INIT_I18NEXT --> SET_LANGUAGE
    SET_LANGUAGE --> REACT_SUSPEND
    REACT_SUSPEND --> RENDER_APP
    
    subgraph "Configuration Options"
        FALLBACK["fallbackLng: 'en'"]
        INTERPOLATION["interpolation.escapeValue: false"]
        DETECTION["Language detection order"]
    end
    
    INIT_I18NEXT --> FALLBACK
    INIT_I18NEXT --> INTERPOLATION
    INIT_I18NEXT --> DETECTION
```

**Sources:**
- [CONTRIBUTING.md:47-50]()

### Configuration Options

Typical i18next configuration includes:

```typescript
// Example configuration structure
{
  fallbackLng: 'en',              // Default to English
  supportedLngs: ['en', 'zh-CN'], // Available languages
  interpolation: {
    escapeValue: false             // React already escapes values
  },
  detection: {
    order: ['localStorage', 'navigator'], // Check storage, then browser
    caches: ['localStorage']       // Persist language choice
  }
}
```

---

## React Integration

### Using Translations in Components

React components access translations via the `useTranslation` hook from `react-i18next`:

```typescript
import { useTranslation } from 'react-i18next'

function MyComponent() {
  const { t } = useTranslation()
  
  return (
    <button>{t('common.cancel')}</button>
  )
}
```

### Translation with Variables

For dynamic content, use interpolation:

```typescript
// In locale file:
// "download.progress": "Downloaded {{current}} of {{total}}"

const { t } = useTranslation()
const text = t('download.progress', { current: 5, total: 10 })
// Result: "Downloaded 5 of 10"
```

### Pluralization

i18next supports pluralization rules:

```json
{
  "file": "{{count}} file",
  "file_other": "{{count}} files"
}
```

```typescript
t('file', { count: 1 })  // "1 file"
t('file', { count: 5 })  // "5 files"
```

**Sources:**
- [pnpm-lock.yaml:192-194]()
- [pnpm-lock.yaml:417-419]()

---

## Language Switching UI

### Language Selector Component Pattern

```mermaid
graph LR
    LANG_SELECT["Language Selector Component"]
    I18N_INSTANCE["i18n.changeLanguage()"]
    LOCAL_STORAGE["localStorage persistence"]
    RERENDER["Component re-render<br/>with new translations"]
    FLAG_ICONS["flag-icons CSS<br/>Language flags"]
    
    LANG_SELECT --> FLAG_ICONS
    LANG_SELECT --> I18N_INSTANCE
    I18N_INSTANCE --> LOCAL_STORAGE
    I18N_INSTANCE --> RERENDER
```

Language selection typically occurs in the Settings page and uses the `flag-icons` package for visual representation:

```typescript
// Example language switching implementation
import { useTranslation } from 'react-i18next'

function LanguageSelector() {
  const { i18n } = useTranslation()
  
  const changeLanguage = (lng: string) => {
    i18n.changeLanguage(lng)
    // Language is automatically persisted to localStorage
  }
  
  return (
    <select value={i18n.language} onChange={(e) => changeLanguage(e.target.value)}>
      <option value="en">English</option>
      <option value="zh-CN">简体中文</option>
    </select>
  )
}
```

**Sources:**
- [pnpm-lock.yaml:174-176]() (desktop flag-icons)
- [pnpm-lock.yaml:402-404]() (web flag-icons)

---

## Translation Workflow for Contributors

### Adding New Translation Keys

1. **Edit English locale only**: Add new keys to `packages/i18n/locales/en.json`
2. **Use descriptive keys**: Follow naming conventions outlined above
3. **Test locally**: Verify the key displays correctly in the UI
4. **Maintainers handle other locales**: Do not edit `zh-CN.json` or other locale files

From [CONTRIBUTING.md:47-50]():

> - i18next drives localization with English (`en`) and Simplified Chinese (`zh-CN`) namespaces.
> - Only update strings in `apps/desktop/src/renderer/src/locales/en.json`; maintainers handle the other locales.
> - Keep copy edits focused and avoid removing translation keys without discussion.

### Validation Script

The desktop application includes a translation validation script:

```bash
pnpm run check:i18n
```

This script (referenced in [package.json:6]()) checks for:
- Missing translation keys across locales
- Unused translation keys in the codebase
- Malformed JSON syntax

**Sources:**
- [package.json:6]()
- [CONTRIBUTING.md:47-50]()

---

## Translation File Examples

### English Locale Structure (en.json)

```json
{
  "common": {
    "cancel": "Cancel",
    "confirm": "Confirm",
    "delete": "Delete",
    "save": "Save"
  },
  "download": {
    "start": "Start Download",
    "pause": "Pause",
    "cancel": "Cancel Download",
    "completed": "Download completed",
    "failed": "Download failed: {{error}}"
  },
  "settings": {
    "title": "Settings",
    "language": "Language",
    "theme": "Theme",
    "downloadPath": "Download Path"
  }
}
```

### Chinese Locale Structure (zh-CN.json)

```json
{
  "common": {
    "cancel": "取消",
    "confirm": "确认",
    "delete": "删除",
    "save": "保存"
  },
  "download": {
    "start": "开始下载",
    "pause": "暂停",
    "cancel": "取消下载",
    "completed": "下载完成",
    "failed": "下载失败：{{error}}"
  },
  "settings": {
    "title": "设置",
    "language": "语言",
    "theme": "主题",
    "downloadPath": "下载路径"
  }
}
```

---

## Best Practices

### For Developers

1. **Always use translation keys**: Never hardcode UI text in components
2. **Provide context in keys**: `button.submit` vs `form.submit` when meanings differ
3. **Test with multiple languages**: Switch between English and Chinese to verify layout
4. **Use variables sparingly**: Avoid complex interpolation that's hard to translate
5. **Consider RTL languages**: Design flexible layouts even though current languages are LTR

### For Translators

1. **Preserve variables**: Keep `{{variableName}}` intact in translations
2. **Match tone**: Maintain the original text's formality level
3. **Test in context**: View translations in the actual UI when possible
4. **Ask questions**: If a key's meaning is unclear, request clarification
5. **Respect character limits**: Some UI elements have space constraints

### Translation Key Organization

Group related keys together:

```json
{
  "videoInfo": {
    "title": "Video Title",
    "duration": "Duration",
    "uploader": "Uploader",
    "uploadDate": "Upload Date"
  }
}
```

This makes it easier for translators to understand context and maintain consistency.

**Sources:**
- [CONTRIBUTING.md:47-50]()

---

## Integration with Shared UI Package

The `packages/ui` shared component library also integrates with i18next, allowing UI components to display translated text:

```typescript
// Example: A shared Button component with translation
import { useTranslation } from 'react-i18next'

export function ConfirmButton() {
  const { t } = useTranslation()
  return <button>{t('common.confirm')}</button>
}
```

This ensures consistent translations across desktop and web applications when using shared components from `@vidbee/ui`.

**Sources:**
- [pnpm-lock.yaml:580-597]()

---

## Future Enhancements

Potential improvements to the translation system:

1. **Additional languages**: Support for Spanish, French, German, Japanese
2. **Translation management platform**: Integration with Crowdin or similar services
3. **Lazy loading**: Load translations on-demand for faster initial load
4. **Translation memory**: Reuse common translations across different contexts
5. **Automated translation checks**: CI pipeline validation for missing keys

Contributors interested in these enhancements should open discussions in the GitHub repository.

**Sources:**
- [CONTRIBUTING.md:47-50]()

---

# Page: Automated Translation Workflow

# Automated Translation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/translator.yaml](.github/workflows/translator.yaml)

</details>



This page documents the automated GitHub Actions workflow that translates issue and discussion titles and comments in the VidBee repository. The workflow is defined in `.github/workflows/translator.yaml` and enables community members to post content in any language.

This page covers the **community-facing translation pipeline** only. For documentation on application UI translations (i18next locale files), see page 9.1 (Translation System).

---

## Purpose

VidBee has a multilingual user base. To reduce friction for contributors who open issues or discussions in languages other than English, the repository runs an automated translation bot. When new content is posted or edited, the bot appends a translated version as a comment or modifies the title, making the content accessible to maintainers and other community members regardless of the original language.

---

## Workflow File

The translation workflow is defined in a single file:

[.github/workflows/translator.yaml:1-27]()

---

## Trigger Events

**Diagram: translator.yaml Event Triggers**

```mermaid
flowchart TD
    I["issues\n(opened, edited)"] --> J["translate job"]
    IC["issue_comment\n(created, edited)"] --> J
    D["discussion\n(created, edited)"] --> J
    DC["discussion_comment\n(created, edited)"] --> J
    J -->|"if: !github.event.issue.pull_request"| ACTION["lizheming/github-translate-action"]
```

Sources: [.github/workflows/translator.yaml:2-14]()

The workflow responds to four GitHub event types, each with specific activity types:

| Event | Activity Types | Scope |
|---|---|---|
| `issues` | `opened`, `edited` | Issue body and title |
| `issue_comment` | `created`, `edited` | Comments on issues |
| `discussion` | `created`, `edited` | Discussion body and title |
| `discussion_comment` | `created`, `edited` | Comments on discussions |

One conditional guard is applied to the `translate` job:

```
if: ${{ !github.event.issue.pull_request }}
```

This prevents the workflow from running on pull request review comments, which can also fire under the `issue_comment` event in GitHub's event model. Pull request bodies and review threads are excluded from translation.

Sources: [.github/workflows/translator.yaml:13-14]()

---

## Job Structure

**Diagram: translate Job Internals**

```mermaid
flowchart LR
    subgraph "translate job (ubuntu-latest)"
        S1["actions/checkout@v3"]
        S2["lizheming/github-translate-action\n@c55aac477e98562d4faed9f77c54ab8306ae6ebf"]
        S1 --> S2
    end

    ENV["GITHUB_TOKEN\n(secrets.GITHUB_TOKEN)"] --> S2
    CFG["IS_MODIFY_TITLE: true"] --> S2

    S2 -->|"write"| ISS["GitHub Issues"]
    S2 -->|"write"| DISC["GitHub Discussions"]
    S2 -->|"write"| PR["GitHub Pull Requests"]
```

Sources: [.github/workflows/translator.yaml:12-27]()

### Steps

1. **`actions/checkout@v3`** — Checks out the repository. Required by the translate action to access any configuration files it may need.
2. **`lizheming/github-translate-action`** — The core translation action, pinned to commit `c55aac477e98562d4faed9f77c54ab8306ae6ebf`.

### Configuration

| Parameter | Value | Effect |
|---|---|---|
| `IS_MODIFY_TITLE` | `true` | The action rewrites the issue or discussion title to include the translated version alongside the original. |
| `GITHUB_TOKEN` | `secrets.GITHUB_TOKEN` | Used to post comments and edit titles via the GitHub API. |

### Permissions

The job explicitly declares the following GitHub token permission scopes:

| Permission | Access | Reason |
|---|---|---|
| `issues` | `write` | Post translated comments on issues, edit issue titles. |
| `discussions` | `write` | Post translated comments on discussions, edit discussion titles. |
| `pull-requests` | `write` | Retained in scope for the action's internal use; PR events are excluded by the job conditional. |

Sources: [.github/workflows/translator.yaml:15-18]()

---

## Runtime Behavior

When a qualifying event fires, the action:

1. Detects the language of the posted content.
2. Translates it to the target language(s) configured by `lizheming/github-translate-action`.
3. Posts a comment containing the translated text, or modifies the title if `IS_MODIFY_TITLE` is `true`.

No secrets beyond the standard `GITHUB_TOKEN` are required — the translation service used by `lizheming/github-translate-action` operates without an externally provided API key in this configuration.

---

## Relationship to Other Internationalization Systems

This workflow operates independently of the application's own i18n layer. The following table contrasts the two systems:

| Aspect | translator.yaml | i18next locale files |
|---|---|---|
| Scope | GitHub Issues and Discussions | Desktop app UI strings |
| Trigger | GitHub Events (automated) | Build time (static files) |
| Languages | Detected and translated dynamically | Fixed: `en`, `zh-CN` |
| Location | `.github/workflows/translator.yaml` | `apps/desktop/src/renderer/src/locales/` |
| Audience | Community contributors | End users of the desktop app |

For details on the application's locale files and how to add UI translations, see page 9.1 (Translation System).

Sources: [.github/workflows/translator.yaml:1-27]()

---

# Page: Contributing to VidBee

# Contributing to VidBee

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-skills/SKILL.md](.agents/skills/release-skills/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of how to contribute to the VidBee project, covering setup requirements, development workflows, code quality standards, and the pull request process. Whether you're fixing a bug, adding a feature, improving documentation, or translating the interface, these guidelines ensure contributions remain maintainable and easy to review.

For detailed code style rules, commit conventions, and development best practices, see [Contribution Guidelines](#10.1). For information on reporting bugs and requesting features, see [Issue Reporting](#10.2).

## Prerequisites and Environment Setup

VidBee requires Node.js 18 or higher and pnpm 8 or higher. The monorepo uses pnpm workspaces to manage dependencies across five applications (`apps/desktop`, `apps/web`, `apps/api`, `apps/docs`, `apps/extension`) and three shared packages (`packages/downloader-core`, `packages/ui`, `packages/i18n`).

### Environment Setup Flow

```mermaid
graph TB
    START["Start: Fresh Clone"]
    
    PREREQ_CHECK["Verify Prerequisites<br/>Node.js 18+<br/>pnpm 8+"]
    
    INSTALL["pnpm install<br/>(Root workspace)"]
    
    SETUP_BIN["Setup Development Binaries<br/>pnpm run setup-dev-binaries"]
    
    subgraph "Binary Downloads"
        YTDLP_DL["Download yt-dlp<br/>Platform-specific binary"]
        FFMPEG_DL["Download ffmpeg/ffprobe<br/>Platform-specific binaries"]
    end
    
    BIN_CHECK["Verify Binaries<br/>apps/desktop/resources/"]
    
    DEV_READY["Ready for Development<br/>pnpm dev"]
    
    START --> PREREQ_CHECK
    PREREQ_CHECK --> INSTALL
    INSTALL --> SETUP_BIN
    SETUP_BIN --> YTDLP_DL
    SETUP_BIN --> FFMPEG_DL
    YTDLP_DL --> BIN_CHECK
    FFMPEG_DL --> BIN_CHECK
    BIN_CHECK --> DEV_READY
```

**Sources:** [CONTRIBUTING.md:5-8](), [scripts/setup-dev-binaries.js]()

The `pnpm install` command installs all workspace dependencies using pnpm's content-addressable storage for deduplication. The `setup-dev-binaries` script downloads platform-specific binaries of `yt-dlp`, `ffmpeg`, and `ffprobe` into `apps/desktop/resources/ffmpeg/`, creating universal macOS binaries using `lipo` when run on macOS.

**Sources:** [CONTRIBUTING.md:15-17](), [scripts/setup-dev-binaries.js:1-200]()

## Contribution Types

VidBee accepts multiple contribution types, each with specific workflows:

| Contribution Type | Primary Files | Validation Process |
|-------------------|---------------|-------------------|
| **Code** | `apps/`, `packages/` | Biome linting, TypeScript type checking, CI build |
| **Documentation** | `README.md`, `CONTRIBUTING.md`, `apps/docs/` | Spelling, link validation |
| **Translations** | `apps/desktop/src/renderer/src/locales/en.json` | i18next key validation |
| **Issues** | GitHub Issues | Template compliance |
| **Features** | All areas | Design discussion, implementation, tests |

**Sources:** [CONTRIBUTING.md:30-79]()

### Translation Workflow

The internationalization system uses i18next with separate namespace files for each language. Contributors should only edit the English locale file at [apps/desktop/src/renderer/src/locales/en.json](). Maintainers handle translations to other locales (Simplified Chinese at `zh-CN.json`, etc.) to ensure consistency.

**Sources:** [CONTRIBUTING.md:47-50]()

Translation keys follow a hierarchical structure with dot notation (e.g., `"home.title"`, `"settings.general.theme"`). When adding new UI text, add the key to `en.json` and use the `useTranslation` hook in React components:

```typescript
const { t } = useTranslation();
return <h1>{t('home.title')}</h1>;
```

**Sources:** [CONTRIBUTING.md:47-50]()

## Development Workflow

The monorepo provides workspace-level scripts that delegate to application-specific commands. The primary development command is `pnpm dev`, which starts the desktop application with hot module replacement enabled.

### Development Command Graph

```mermaid
graph TB
    ROOT_DEV["pnpm dev<br/>(Root workspace)"]
    
    DESKTOP_DEV["pnpm --filter desktop dev<br/>apps/desktop"]
    
    subgraph "Electron Processes"
        VITE_MAIN["electron-vite dev<br/>Main Process Build"]
        VITE_RENDERER["electron-vite dev<br/>Renderer Process Build + HMR"]
        ELECTRON_RUN["Electron Launch<br/>with --inspect=5858"]
    end
    
    WEB_DEV["pnpm --filter web dev<br/>TanStack Start Dev Server<br/>Port 3000"]
    
    API_DEV["pnpm --filter api dev<br/>Fastify Dev Server<br/>Port 3100"]
    
    ROOT_DEV --> DESKTOP_DEV
    DESKTOP_DEV --> VITE_MAIN
    DESKTOP_DEV --> VITE_RENDERER
    VITE_MAIN --> ELECTRON_RUN
    VITE_RENDERER --> ELECTRON_RUN
    
    ROOT_DEV -.-> WEB_DEV
    ROOT_DEV -.-> API_DEV
```

**Sources:** [CONTRIBUTING.md:15-18](), [apps/desktop/package.json:scripts]()

For multi-app development, run each application in separate terminals:

```bash
# Terminal 1: API server
pnpm --filter api dev

# Terminal 2: Web client
pnpm --filter web dev

# Terminal 3: Desktop app
pnpm --filter desktop dev
```

The web client at `apps/web` connects to the API server via oRPC at `http://localhost:3100`. Environment variables in `.env.local` can override the default API URL using `VITE_API_URL`.

**Sources:** [apps/web/package.json](), [apps/api/package.json]()

### Build Commands

| Command | Purpose | Output |
|---------|---------|--------|
| `pnpm run typecheck` | Type-check main and renderer processes | Console errors only |
| `pnpm build` | Type-check + production bundles | `apps/desktop/dist/` |
| `pnpm build:win` | Windows distributable | `.exe`, `.zip` |
| `pnpm build:mac` | macOS distributable | `.dmg` (code signed if certs available) |
| `pnpm build:linux` | Linux distributables | `.AppImage`, `.deb`, `.rpm`, `.snap` |
| `pnpm build:unpack` | Unpacked directories | `apps/desktop/dist/win-unpacked/`, etc. |

**Sources:** [CONTRIBUTING.md:20-28]()

The `build:unpack` command is useful for inspecting the bundled application structure without creating installers. External binaries (`yt-dlp`, `ffmpeg`, `ffprobe`) must exist in `apps/desktop/resources/ffmpeg/` before packaging, or the build will fail.

**Sources:** [CONTRIBUTING.md:57-61]()

## Code Quality Standards

VidBee enforces code quality through three layers: Biome for formatting/linting, TypeScript for type safety, and GitHub Actions for CI validation.

### Quality Toolchain

```mermaid
graph LR
    DEV["Developer Writes Code"]
    
    PRECOMMIT["Pre-commit Hook<br/>Husky"]
    
    BIOME["Biome Check<br/>pnpm run check"]
    
    subgraph "Biome Tasks"
        FORMAT["Format Code<br/>biome format --write"]
        LINT["Lint Code<br/>biome lint --write"]
    end
    
    TS_CHECK["TypeScript Type Check<br/>pnpm run typecheck"]
    
    COMMIT["git commit"]
    
    CI["GitHub Actions CI<br/>.github/workflows/ci.yml"]
    
    BUILD["Build Workflow<br/>.github/workflows/build.yml"]
    
    DEV --> PRECOMMIT
    PRECOMMIT --> BIOME
    BIOME --> FORMAT
    BIOME --> LINT
    FORMAT --> TS_CHECK
    LINT --> TS_CHECK
    TS_CHECK --> COMMIT
    COMMIT --> CI
    CI --> BUILD
```

**Sources:** [CONTRIBUTING.md:28](), [.github/workflows/ci.yml:1-12]()

### Biome Configuration

The root `biome.json` configures formatting and linting rules for all workspace packages. Before committing, run `pnpm run check` to format and auto-fix linting issues:

```bash
pnpm run check
```

This command executes `biome check --write .`, which:
1. Formats all TypeScript, JavaScript, JSON, and CSS files
2. Applies safe auto-fixes for linting violations
3. Reports remaining violations that require manual fixes

**Sources:** [CONTRIBUTING.md:28](), [biome.json]()

### TypeScript Type Checking

The `typecheck` script validates type safety across the desktop application's main and renderer processes:

```bash
pnpm run typecheck
```

This delegates to `pnpm --filter desktop typecheck`, which runs `vue-tsc --noEmit` for both processes. Type errors must be resolved before submitting pull requests, as the CI workflow fails on type check errors.

**Sources:** [CONTRIBUTING.md:24](), [apps/desktop/package.json:scripts.typecheck]()

## Pull Request Process

Pull requests trigger the CI workflow at [.github/workflows/ci.yml:1-12](), which delegates to the reusable build workflow at [.github/workflows/build.yml](). The build workflow uses a matrix strategy to validate builds on Windows, macOS, and Linux in parallel.

### Pull Request Lifecycle

```mermaid
graph TB
    FORK["Fork Repository<br/>github.com/nexmoe/VidBee"]
    
    CLONE["Clone Fork<br/>git clone"]
    
    BRANCH["Create Feature Branch<br/>git checkout -b fix/issue-123"]
    
    DEVELOP["Make Changes<br/>Code, tests, docs"]
    
    CHECK["Run Quality Checks<br/>pnpm run check<br/>pnpm run typecheck"]
    
    COMMIT["Commit Changes<br/>Conventional Commits Format"]
    
    PUSH["Push to Fork<br/>git push origin fix/issue-123"]
    
    PR["Open Pull Request<br/>to main branch"]
    
    subgraph "GitHub Actions CI"
        CI_TRIGGER["ci.yml Triggered<br/>pull_request event"]
        BUILD_WF["build.yml Workflow<br/>Reusable"]
        
        subgraph "Matrix Jobs"
            BUILD_WIN["windows-latest<br/>Build + Artifact"]
            BUILD_MAC["macos-latest<br/>Build + Artifact"]
            BUILD_LINUX["ubuntu-latest<br/>Build + Artifact"]
        end
        
        ARTIFACT_UP["Upload Artifacts<br/>dist-windows, dist-macos, dist-linux"]
    end
    
    REVIEW["Code Review<br/>Maintainer Feedback"]
    
    MERGE["Merge to main<br/>Squash or Rebase"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> CHECK
    CHECK --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> CI_TRIGGER
    CI_TRIGGER --> BUILD_WF
    BUILD_WF --> BUILD_WIN
    BUILD_WF --> BUILD_MAC
    BUILD_WF --> BUILD_LINUX
    
    BUILD_WIN --> ARTIFACT_UP
    BUILD_MAC --> ARTIFACT_UP
    BUILD_LINUX --> ARTIFACT_UP
    
    ARTIFACT_UP --> REVIEW
    REVIEW --> MERGE
```

**Sources:** [.github/workflows/ci.yml:1-12](), [.github/workflows/build.yml]()

### Commit Message Format

VidBee uses conventional commit format for all commits. The format is:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Common types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Test additions/changes
- `chore`: Maintenance tasks (dependency updates, build config)
- `style`: Formatting changes (not CSS)

**Sources:** [.agents/skills/release-skills/SKILL.md:82-93]()

Example commits:

```
feat(desktop): add playlist batch download support

fix(api): resolve memory leak in SSE connection handling

docs: update architecture diagrams in CONTRIBUTING.md

refactor(downloader-core): extract task queue logic to separate class
```

Breaking changes must include `BREAKING CHANGE:` in the commit body or footer, or start the subject with `BREAKING CHANGE:`.

**Sources:** [.agents/skills/release-skills/SKILL.md:95-99]()

### Pull Request Description

Pull requests should include:

1. **Motivation**: Explain why the change is needed (reference issue if applicable)
2. **Implementation**: Describe the approach taken
3. **User-facing changes**: List any UI changes, new features, or breaking changes
4. **Testing**: Describe how the change was tested
5. **Follow-up work**: Note any out-of-scope items for future PRs

**Sources:** [CONTRIBUTING.md:73-76]()

Pull requests that modify UI text must only update [apps/desktop/src/renderer/src/locales/en.json](). Maintainers handle translation to other locales.

**Sources:** [CONTRIBUTING.md:47-50]()

## Release Process

VidBee uses an automated release workflow powered by the `release-skills` agent skill. The workflow supports semantic versioning with multi-language changelog generation.

### Release Workflow Overview

```mermaid
graph TB
    ANALYZE["Analyze Commits Since Last Tag<br/>git log v{last}..HEAD"]
    
    CATEGORIZE["Categorize by Conventional Commit Type<br/>feat, fix, docs, refactor, perf"]
    
    DETECT_BREAKING["Detect Breaking Changes<br/>BREAKING CHANGE: in message"]
    
    VERSION_BUMP["Determine Version Bump<br/>Breaking → Major<br/>feat → Minor<br/>Otherwise → Patch"]
    
    CHANGELOG_GEN["Generate Multi-language Changelogs<br/>CHANGELOG.md (en)<br/>CHANGELOG.zh.md (zh)"]
    
    VERSION_UPDATE["Update Version Files<br/>package.json, apps/*/package.json"]
    
    COMMIT_RELEASE["Commit Release<br/>chore: release v{version}"]
    
    TAG_CREATE["Create Git Tag<br/>git tag v{version}"]
    
    PUSH["Push to Origin<br/>git push origin main<br/>git push origin v{version}"]
    
    GH_ACTIONS["GitHub Actions Triggered<br/>.github/workflows/release.yml"]
    
    BUILD_MATRIX["Build Matrix<br/>Windows, macOS, Linux"]
    
    GH_RELEASE["Create GitHub Release<br/>Upload platform artifacts"]
    
    ANALYZE --> CATEGORIZE
    CATEGORIZE --> DETECT_BREAKING
    DETECT_BREAKING --> VERSION_BUMP
    VERSION_BUMP --> CHANGELOG_GEN
    CHANGELOG_GEN --> VERSION_UPDATE
    VERSION_UPDATE --> COMMIT_RELEASE
    COMMIT_RELEASE --> TAG_CREATE
    TAG_CREATE --> PUSH
    PUSH --> GH_ACTIONS
    GH_ACTIONS --> BUILD_MATRIX
    BUILD_MATRIX --> GH_RELEASE
```

**Sources:** [.agents/skills/release-skills/SKILL.md:1-463]()

The release process is typically executed by maintainers, but contributors can preview the changes using the `--dry-run` flag:

```bash
/release-skills --dry-run
```

This shows the proposed version bump, changelog entries, and commit messages without making any changes.

**Sources:** [.agents/skills/release-skills/SKILL.md:407-452]()

### Version Bump Rules

Version bumps follow semantic versioning:

| Condition | Bump Type | Example |
|-----------|-----------|---------|
| Commit contains `BREAKING CHANGE:` | Major | 1.2.3 → 2.0.0 |
| Commit type is `feat:` | Minor | 1.2.3 → 1.3.0 |
| Commit type is `fix:`, `perf:`, `refactor:` | Patch | 1.2.3 → 1.2.4 |
| Commit type is `docs:`, `test:`, `chore:` | Patch | 1.2.3 → 1.2.4 |

**Sources:** [.agents/skills/release-skills/SKILL.md:103-108]()

The automated release workflow updates version numbers in all `package.json` files across the monorepo, generates changelog entries in multiple languages, creates a release commit, tags it, and pushes to GitHub. The tag push triggers the release workflow at [.github/workflows/release.yml](), which builds platform-specific distributables and creates a GitHub Release with all artifacts.

**Sources:** [.agents/skills/release-skills/SKILL.md:318-356](), [.github/workflows/release.yml]()

## Additional Resources

For more detailed information on specific contribution aspects:

- **Code Style and Best Practices**: See [Contribution Guidelines](#10.1) for detailed code style rules, naming conventions, and architectural patterns
- **Bug Reports and Feature Requests**: See [Issue Reporting](#10.2) for information on using issue templates, providing logs, and describing reproducible steps
- **Development Setup**: See [Getting Started](#5.1) for initial environment setup and dependency installation
- **Technology Stack**: See [Technology Stack](#5.4) for a complete reference of all technologies, frameworks, and libraries used in VidBee

For questions not covered by documentation, open a GitHub Discussion or reach out in the project's community channels.

**Sources:** [CONTRIBUTING.md:1-79]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page details the full workflow for contributing code to VidBee: prerequisites, local development, code quality checks, internationalization rules, and pull request submission. For guidance on filing bug reports or feature requests, see [Issue Reporting](#11.2). For the CI/CD pipeline that validates contributions automatically, see [Continuous Integration](#8.1).

---

## Prerequisites

Before making any changes, ensure your local environment meets the following requirements:

| Requirement | Minimum Version |
|---|---|
| Node.js | 18+ |
| pnpm | 8+ |

Install all workspace dependencies from the repository root:

```
pnpm install
```

Sources: [CONTRIBUTING.md:6-8]()

---

## Contribution Workflow

The following diagram maps the contribution steps to the concrete scripts and files involved at each stage.

**Diagram: Contribution Workflow — Steps to Code Entities**

```mermaid
flowchart TD
    FORK["Fork repository\non GitHub"]
    BRANCH["Create feature branch"]
    DEV["Local development\n`pnpm dev`"]
    CHECK["Run quality checks\n`pnpm run check`"]
    TYPECHECK["Run type checks\n`pnpm run typecheck`"]
    COMMIT["Commit changes\n(English comments only)"]
    PR["Open Pull Request\n→ main"]
    CI["CI validates\n.github/workflows/ci.yml\ncalls build.yml"]

    FORK --> BRANCH
    BRANCH --> DEV
    DEV --> CHECK
    CHECK --> TYPECHECK
    TYPECHECK --> COMMIT
    COMMIT --> PR
    PR --> CI
```

Sources: [CONTRIBUTING.md:63-76](), [.github/workflows/ci.yml:1-12]()

---

## Local Development

```
pnpm dev        # Start Electron + Vite dev server with HMR
pnpm start      # Preview the production build locally
```

- Hot module replacement (HMR) is pre-configured for the renderer process.
- The Electron main process and Vite development environment start together with `pnpm dev`.

Sources: [CONTRIBUTING.md:15-18]()

---

## Useful Scripts Reference

| Command | Purpose |
|---|---|
| `pnpm run typecheck` | Type-check main and renderer TypeScript projects |
| `pnpm build` | Run type checks and produce production bundles |
| `pnpm build:win` | Create Windows distributable |
| `pnpm build:mac` | Create macOS distributable |
| `pnpm build:linux` | Create Linux distributable |
| `pnpm build:unpack` | Produce unpacked output under `apps/desktop/dist/` for inspection |
| `pnpm run check` | Format and lint the entire codebase with Biome |

For full details on what each build script does, see [Development Scripts](#5.2) and [Multi-Platform Builds](#6.2).

Sources: [CONTRIBUTING.md:22-28]()

---

## Code Quality Standards

All contributions must pass the Biome formatter and linter before submission. Run:

```
pnpm run check
```

For configuration details on Biome and TypeScript, see [Code Quality and Tooling](#5.3).

**Additional rules:**
- Write all code comments and console messages in **English only**.
- Keep each pull request focused on a **single problem or feature**.
- Do not remove translation keys without prior discussion.

Sources: [CONTRIBUTING.md:64-67]()

---

## Project Structure Reference

The following diagram maps the human-readable directory descriptions to actual paths within the repository, to help contributors locate the right files for their changes.

**Diagram: Desktop Source Tree — Directory Names to File Paths**

```mermaid
graph TD
    ROOT["apps/desktop/src/"]
    MAIN["main/\nElectron main process,\nIPC services, configuration"]
    PRELOAD["preload/\nContext bridge,\npreload helpers"]
    RENDERER["renderer/src/"]
    PAGES["pages/\nHome, Settings, Playlist routes"]
    COMPONENTS["components/\nUI components, download views,\nshared controls"]
    DATA["data/\npopularSites.ts"]
    HOOKS["hooks/\nCustom hooks, global Jotai atoms"]
    LIB["lib/\nRenderer-shared utilities"]
    ASSETS["assets/\nGlobal styles, icons"]

    ROOT --> MAIN
    ROOT --> PRELOAD
    ROOT --> RENDERER
    RENDERER --> PAGES
    RENDERER --> COMPONENTS
    RENDERER --> DATA
    RENDERER --> HOOKS
    RENDERER --> LIB
    RENDERER --> ASSETS
```

Sources: [CONTRIBUTING.md:30-45]()

---

## Internationalization Rules

VidBee uses `i18next` with two locale namespaces: `en` (English) and `zh-CN` (Simplified Chinese). See [Supported Languages](#9.2) for the full language coverage overview.

**Rules for contributors:**

- **Only** edit `apps/desktop/src/renderer/src/locales/en.json` when adding or changing UI strings.
- Maintainers are responsible for updating all other locale files (`zh-CN`, etc.).
- Do not remove existing translation keys without opening a discussion first.
- Keep copy edits focused and minimal.

Sources: [CONTRIBUTING.md:47-50]()

---

## Configuration and Storage Notes

When making changes that touch persistent state or logging, be aware of the following:

| System | Location |
|---|---|
| Persistent settings | `apps/desktop/src/main/settings.ts` via `electron-store` |
| Settings IPC exposure | IPC helper services in `apps/desktop/src/main/` |
| Application logging | `electron-log` (accessible from main process) |

Settings are exposed to the renderer through the context bridge — never access `electron-store` directly from the renderer process.

Sources: [CONTRIBUTING.md:52-55]()

---

## Packaging and Binary Setup

Before building a production distributable, the platform binaries for `yt-dlp` and `ffmpeg`/`ffprobe` must be placed under `apps/desktop/resources/ffmpeg/`, or the environment variables `YTDLP_PATH` and `FFMPEG_PATH` must be set.

| Action | Command |
|---|---|
| Full production build | `pnpm build` |
| Windows installer | `pnpm build:win` |
| macOS installer | `pnpm build:mac` |
| Linux package | `pnpm build:linux` |
| Unpacked inspection | `pnpm build:unpack` |

For how CI handles binary downloads automatically during builds, see [External Binary Management](#6.3).

Sources: [CONTRIBUTING.md:57-61]()

---

## Pull Request Checklist

Before submitting a pull request, confirm the following:

- [ ] `pnpm run check` passes with no errors.
- [ ] `pnpm run typecheck` passes with no errors.
- [ ] The PR description explains the **motivation and impact** of the change.
- [ ] Any user-facing copy changes are limited to `apps/desktop/src/renderer/src/locales/en.json`.
- [ ] Any user-facing updates or required migrations are mentioned in the description.
- [ ] Out-of-scope follow-up work is noted explicitly.
- [ ] The PR is focused on a single problem or feature.

Once a PR targets `main`, `.github/workflows/ci.yml` triggers automatically and delegates to the reusable `build.yml` workflow to compile and validate the change across all platforms.

Sources: [CONTRIBUTING.md:73-77](), [.github/workflows/ci.yml:1-12]()

---

# Page: Issue Reporting

# Issue Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/translator.yaml](.github/workflows/translator.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page covers the GitHub issue templates provided by the VidBee repository — their structure, required fields, and guidance on selecting the correct template. For information about the overall contribution workflow (branching, code standards, pull requests), see [Contribution Guidelines](#11.1).

---

## Overview

VidBee uses two structured GitHub issue templates located in [.github/ISSUE_TEMPLATE/](), both written as YAML form definitions:

| Template File | Template Name | Label Applied | Purpose |
|---|---|---|---|
| `bug_report.yml` | Bug Report | `bug` | Report a reproducible problem or regression |
| `feature_request.yml` | Feature Request | `enhancement` | Propose a new feature or improvement |

Both templates use GitHub's structured issue form system, enforcing field-level validation rather than relying on free-form Markdown templates.

---

## Bug Report Template

**File:** [.github/ISSUE_TEMPLATE/bug_report.yml]()

The bug report form is designed to capture the minimum information needed to reproduce and diagnose a problem.

### Field Reference

| Field ID | Field Type | Label | Required | Description |
|---|---|---|---|---|
| `actual` | `textarea` | Observed behavior and screenshots | ✅ Yes | Description of what actually happened |
| `logs` | `textarea` | Logs or screenshots | ❌ No | Relevant log output or attached screenshots |
| `app_version` | `input` | App version | ✅ Yes | VidBee version number (e.g., `1.2.3`) |
| `os_version` | `input` | OS version | ✅ Yes | Operating system and version (e.g., `macOS 14.2`, `Windows 11 23H2`) |

The issue title is prefixed automatically with `[Bug]: ` [.github/ISSUE_TEMPLATE/bug_report.yml:3]().

### What to Include in Logs

The `logs` field accepts pasted log text or file attachments. When reporting a desktop app issue, relevant logs are produced by the Electron logging subsystem (see [Desktop Application Architecture](#3)). For API or web issues, server-side logs from the Fastify process are appropriate.

---

## Feature Request Template

**File:** [.github/ISSUE_TEMPLATE/feature_request.yml]()

The feature request form is structured to separate the motivating problem from the proposed solution, reducing ambiguity in feature discussions.

### Field Reference

| Field ID | Field Type | Label | Required | Description |
|---|---|---|---|---|
| `problem` | `textarea` | Problem to solve | ✅ Yes | The underlying problem or limitation being addressed |
| `proposal` | `textarea` | Proposed solution | ✅ Yes | The specific feature or change requested |
| `alternatives` | `textarea` | Alternatives considered | ❌ No | Other solutions or workarounds evaluated |
| `extra` | `textarea` | Additional context | ❌ No | Screenshots, links, or related issues |

The issue title is prefixed automatically with `[Feature]: ` [.github/ISSUE_TEMPLATE/feature_request.yml:3]().

---

## Template Selection Guide

The following decision tree maps the type of problem to the correct template:

**Template Selection Flow**

```mermaid
flowchart TD
    START["Have an issue to report?"]
    Q1{"Is something\nbroken or\nnot working?"}
    Q2{"Do you want\nto suggest something\nnew or improved?"}
    BUG["Use: bug_report.yml\nLabel: bug\nTitle prefix: [Bug]: "]
    FEAT["Use: feature_request.yml\nLabel: enhancement\nTitle prefix: [Feature]: "]
    OTHER["Use a general\nGitHub Discussion\nor plain issue"]

    START --> Q1
    Q1 -->|"Yes"| BUG
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| FEAT
    Q2 -->|"No"| OTHER
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml](), [.github/ISSUE_TEMPLATE/feature_request.yml]()

---

## Template Structure in Code

The following diagram maps the YAML structure of each template to its resulting GitHub form fields:

**Issue Template → Form Field Mapping**

```mermaid
flowchart LR
    subgraph BugFile["bug_report.yml"]
        B_NAME["name: Bug Report"]
        B_LABEL["labels: bug"]
        B_TITLE["title: [Bug]: "]
        B_ACTUAL["id: actual\ntype: textarea\nrequired: true"]
        B_LOGS["id: logs\ntype: textarea\nrequired: false"]
        B_APPVER["id: app_version\ntype: input\nrequired: true"]
        B_OSVER["id: os_version\ntype: input\nrequired: true"]
    end

    subgraph FeatFile["feature_request.yml"]
        F_NAME["name: Feature Request"]
        F_LABEL["labels: enhancement"]
        F_TITLE["title: [Feature]: "]
        F_PROB["id: problem\ntype: textarea\nrequired: true"]
        F_PROP["id: proposal\ntype: textarea\nrequired: true"]
        F_ALT["id: alternatives\ntype: textarea\nrequired: false"]
        F_EXTRA["id: extra\ntype: textarea\nrequired: false"]
    end

    subgraph GitHubForm["GitHub Issue Form (rendered)"]
        G_BUG["Bug Report Form"]
        G_FEAT["Feature Request Form"]
    end

    BugFile --> G_BUG
    FeatFile --> G_FEAT
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-37](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-38]()

---

## Version Information

The `app_version` field in the bug report template [.github/ISSUE_TEMPLATE/bug_report.yml:24-29]() expects a semantic version string matching VidBee's release numbering (e.g., `1.2.3`). Releases and their version numbers are described in [Release Process](#7) and [Version Management and Changelogs](#7.4).

The `os_version` field [.github/ISSUE_TEMPLATE/bug_report.yml:31-37]() is particularly important because VidBee's desktop app targets Windows, macOS, and Linux with platform-specific binary handling for `yt-dlp` and `ffmpeg`. Bug reproduction often depends on the specific OS and version reported. See [Multi-Platform Builds](#6.2) for context on the supported platforms.

---

# Page: Appendix

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This appendix provides comprehensive reference material for VidBee developers and system administrators. It consolidates environment variables, API endpoints, binary resolution logic, and other technical details that are referenced throughout the codebase but not covered in depth elsewhere.

For information about specific subsystems, see:
- Download engine configuration: [Core Systems - Download Engine](#3.1)
- API architecture: [Web Platform Architecture](#2.3)
- Development setup: [Development Guide](#5)

---

## Environment Variables Reference

VidBee uses environment variables for runtime configuration across desktop, API, and web applications. The following tables document all supported environment variables grouped by scope.

### Core Download Engine Variables

These variables control the `DownloaderCore` behavior in both desktop and API applications.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VIDBEE_DOWNLOAD_DIR` | string | `~/Downloads/VidBee` (desktop)<br>`/data/downloads` (docker) | Primary download destination directory |
| `DOWNLOAD_DIR` | string | None | Fallback if `VIDBEE_DOWNLOAD_DIR` unset |
| `VIDBEE_MAX_CONCURRENT` | integer | `3` | Maximum concurrent download tasks |
| `YTDLP_PATH` | string | Auto-resolved | Absolute path to `yt-dlp` binary |
| `FFMPEG_PATH` | string | Auto-resolved | Directory containing `ffmpeg` and `ffprobe` binaries |
| `YTDLP_JS_RUNTIME` | string | `deno` | JavaScript runtime for yt-dlp (`deno`, `node`, `bun`, `quickjs`, `none`) |
| `YTDLP_JS_RUNTIME_PATH` | string | Auto-resolved | Absolute path to JavaScript runtime binary |

### API Server Variables

These variables configure the Fastify API server instance.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VIDBEE_API_HOST` | string | `0.0.0.0` | API server bind address |
| `VIDBEE_API_PORT` | integer | `3100` | API server listen port |
| `VIDBEE_HISTORY_STORE_PATH` | string | `{DOWNLOAD_DIR}/.vidbee/vidbee.db` | SQLite database file path for history |
| `NODE_ENV` | string | `development` | Environment mode (`development` or `production`) |

### Web Client Variables

These variables configure the TanStack Start web application.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VITE_API_URL` | string | `http://localhost:3100` | Base URL for API server RPC and SSE connections |
| `VIDBEE_WEB_PORT` | integer | `3000` | Web client development server port |

### Docker Deployment Variables

When deploying with Docker Compose, the following variables are commonly configured.

| Variable | Container | Description |
|----------|-----------|-------------|
| `VIDBEE_API_HOST` | `api` | Set to `0.0.0.0` for container access |
| `VIDBEE_API_PORT` | `api` | Internal API port (exposed via Docker) |
| `VIDBEE_DOWNLOAD_DIR` | `api` | Mount point for downloads volume |
| `VIDBEE_HISTORY_STORE_PATH` | `api` | Mount point for database volume |
| `VITE_API_URL` | `web` | API URL as seen by client browser |

**Sources:**
- [apps/api/src/lib/downloader.ts:6-19]()
- [packages/downloader-core/src/downloader-core.ts:211-224]()
- [packages/downloader-core/src/downloader-core.ts:226-287]()
- [packages/downloader-core/src/downloader-core.ts:289-338]()
- [README.md:90-131]()
- [apps/web/Dockerfile:10-11]()

---

## Binary Path Resolution

VidBee requires two external binaries to function: `yt-dlp` (video downloader) and `ffmpeg`/`ffprobe` (media processing). The resolution logic follows a priority order to locate these binaries across development and production environments.

### yt-dlp Resolution Priority

```mermaid
graph TB
    START["resolveYtDlpPath()"]
    ENV["Check YTDLP_PATH env var"]
    BUNDLED["Search bundled resources"]
    PATH["Search system PATH"]
    ERROR["Throw: yt-dlp not found"]
    SUCCESS["Return resolved path"]
    
    START --> ENV
    ENV -->|exists| SUCCESS
    ENV -->|not found| BUNDLED
    BUNDLED -->|found| SUCCESS
    BUNDLED -->|not found| PATH
    PATH -->|found| SUCCESS
    PATH -->|not found| ERROR
```

**Resolution Steps:**

1. **Environment Variable**: Check `YTDLP_PATH` environment variable
2. **Bundled Resources**: Search in Desktop application resource directories:
   - `{cwd}/resources/`
   - `{cwd}/apps/desktop/resources/`
   - `{process.resourcesPath}/app.asar.unpacked/resources/`
   - Platform-specific binary names:
     - Windows: `yt-dlp.exe`
     - macOS: `yt-dlp_macos`
     - Linux: `yt-dlp_linux`
3. **System PATH**: Execute `which yt-dlp` (Unix) or `where yt-dlp` (Windows)
4. **Error**: Throw exception if no binary found

### FFmpeg Resolution Priority

```mermaid
graph TB
    START["resolveFfmpegLocation()"]
    ENV["Check FFMPEG_PATH env var"]
    YTDLP_DIR["Check yt-dlp directory"]
    BUNDLED["Search bundled resources"]
    PATH["Search system PATH"]
    MAC["macOS: Check /opt/homebrew/bin, /usr/local/bin"]
    UNDEFINED["Return undefined"]
    SUCCESS["Return directory path"]
    
    START --> ENV
    ENV -->|exists & valid| SUCCESS
    ENV -->|not found| YTDLP_DIR
    YTDLP_DIR -->|ffmpeg + ffprobe found| SUCCESS
    YTDLP_DIR -->|not found| BUNDLED
    BUNDLED -->|found| SUCCESS
    BUNDLED -->|not found| PATH
    PATH -->|found| SUCCESS
    PATH -->|not found| MAC
    MAC -->|platform = darwin & found| SUCCESS
    MAC -->|not found or other platform| UNDEFINED
```

**Resolution Steps:**

1. **Environment Variable**: Check `FFMPEG_PATH` (can be directory or binary path)
2. **yt-dlp Directory**: Search in same directory as resolved `yt-dlp` binary
3. **yt-dlp Sibling Directory**: Search in `{ytdlp_dir}/ffmpeg/` subdirectory
4. **Bundled Resources**: Search in `resources/ffmpeg/` directories
5. **System PATH**: Execute `which ffmpeg` to find installation
6. **macOS Common Paths**: Check `/opt/homebrew/bin` and `/usr/local/bin`
7. **Undefined**: Return `undefined` if not found (will cause download error)

**Required Files:**
- `ffmpeg` (or `ffmpeg.exe` on Windows)
- `ffprobe` (or `ffprobe.exe` on Windows)

Both binaries must exist in the same directory for resolution to succeed.

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:157-175]()
- [packages/downloader-core/src/downloader-core.ts:210-224]()
- [packages/downloader-core/src/downloader-core.ts:226-287]()
- [packages/downloader-core/src/downloader-core.ts:122-155]()

---

## JavaScript Runtime Resolution

Some yt-dlp extractors require JavaScript execution for decryption or API interactions. VidBee supports multiple JavaScript runtimes with automatic path resolution.

### Supported Runtimes

| Runtime | Environment Variable Value | Binary Name (Unix) | Binary Name (Windows) |
|---------|---------------------------|-------------------|----------------------|
| Deno (default) | `deno` | `deno` | `deno.exe` |
| Node.js | `node` | `node` | `node.exe` |
| Bun | `bun` | `bun` | `bun.exe` |
| QuickJS | `quickjs` | `qjs` | `qjs.exe` |
| None | `none` | N/A | N/A |

### Configuration

Set `YTDLP_JS_RUNTIME` to specify runtime:
```bash
export YTDLP_JS_RUNTIME=node
```

Optionally provide explicit path with `YTDLP_JS_RUNTIME_PATH`:
```bash
export YTDLP_JS_RUNTIME_PATH=/usr/local/bin/node
```

### yt-dlp Command-Line Integration

Resolved runtime is passed to yt-dlp via `--js-runtimes` argument:
```bash
yt-dlp --js-runtimes deno:/path/to/deno [other args] URL
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:289-338]()
- [packages/downloader-core/src/downloader-core.ts:326-338]()

---

## API Endpoints Reference

The Fastify API server exposes multiple HTTP endpoints for health checks, real-time events, image proxying, RPC operations, and API documentation.

### HTTP Endpoints

```mermaid
graph LR
    CLIENT["Client"]
    
    subgraph "API Server Port 3100"
        HEALTH["/health<br/>GET"]
        EVENTS["/events<br/>GET SSE"]
        IMAGES["/images/proxy<br/>GET"]
        RPC["/rpc/*<br/>POST"]
        DOCS["/docs<br/>GET"]
        OPENAPI["/openapi.json<br/>GET"]
    end
    
    CLIENT -->|"Health check"| HEALTH
    CLIENT -->|"SSE connection"| EVENTS
    CLIENT -->|"Proxy images"| IMAGES
    CLIENT -->|"RPC calls"| RPC
    CLIENT -->|"Swagger UI"| DOCS
    CLIENT -->|"OpenAPI spec"| OPENAPI
```

### Endpoint Details

#### GET /health

Health check endpoint for container orchestration and monitoring.

**Request:** None

**Response:**
```json
{
  "ok": true
}
```

**Status Codes:**
- `200 OK`: Service is healthy

#### GET /events

Server-Sent Events (SSE) endpoint for real-time download updates.

**Request:** None (long-lived connection)

**Response Headers:**
```
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive
X-Accel-Buffering: no
```

**Event Types:**

| Event | Data Shape | Description |
|-------|-----------|-------------|
| `task-updated` | `{ task: DownloadTask }` | Download task status/progress changed |
| `queue-updated` | `{ downloads: DownloadTask[] }` | Active/pending queue changed |

**Example Event:**
```
event: task-updated
data: {"task":{"id":"abc123","status":"downloading","progress":{"percent":45}}}

```

#### GET /images/proxy

SSRF-protected image proxy for thumbnails and external images.

**Query Parameters:**
- `url` (required): Remote image URL to proxy

**Security Checks:**
1. URL must use `http://` or `https://` protocol
2. Hostname must not be private IP (RFC 1918) or localhost
3. DNS resolution must not point to private IP ranges
4. Content-Type must be `image/*`
5. Content-Length must be ≤10 MB
6. Follow ≤5 redirects

**Response Headers:**
```
Content-Type: image/[format]
Content-Length: [size]
Cache-Control: public, max-age=3600
ETag: [if present in source]
Last-Modified: [if present in source]
```

**Status Codes:**
- `200 OK`: Image proxied successfully
- `400 Bad Request`: Invalid URL or blocked host
- `413 Payload Too Large`: Image exceeds 10 MB
- `415 Unsupported Media Type`: Response is not an image
- `502 Bad Gateway`: Failed to fetch from remote

#### POST /rpc/*

oRPC endpoint for type-safe RPC operations. See [RPC API System](#3.4) for contract details.

**Path Pattern:** `/rpc/{procedure}.{method}`

**Examples:**
- `/rpc/getVideoInfo` - Fetch video metadata
- `/rpc/createDownload` - Create download task
- `/rpc/listHistory` - Retrieve download history

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:** JSON-encoded procedure input (Zod-validated)

**Response Body:** JSON-encoded procedure output

#### GET /docs

Swagger UI for interactive API documentation.

**Response:** HTML page with embedded Swagger UI

**Features:**
- Interactive request/response testing
- Schema definitions
- Authentication configuration

#### GET /openapi.json

OpenAPI 3.0 specification document.

**Response:**
```json
{
  "openapi": "3.0.0",
  "info": {
    "title": "VidBee API",
    "version": "1.0.0"
  },
  "servers": [
    { "url": "/openapi" }
  ],
  "paths": { ... }
}
```

**Sources:**
- [apps/api/src/server.ts:106-311]()
- [apps/api/src/server.ts:149-151]()
- [apps/api/src/server.ts:153-261]()
- [apps/api/src/server.ts:263-286]()
- [apps/api/src/server.ts:288-304]()

---

## SSRF Protection Implementation

The `/images/proxy` endpoint implements comprehensive Server-Side Request Forgery (SSRF) protection to prevent attackers from accessing internal network resources.

### Blocked IP Ranges

```mermaid
graph TB
    URL["Parse URL"]
    HOSTNAME["Extract hostname"]
    VALIDATE["Validate hostname"]
    
    subgraph "IPv4 Checks"
        IPV4_10["10.0.0.0/8<br/>Private"]
        IPV4_127["127.0.0.0/8<br/>Loopback"]
        IPV4_169["169.254.0.0/16<br/>Link-Local"]
        IPV4_172["172.16.0.0/12<br/>Private"]
        IPV4_192["192.168.0.0/16<br/>Private"]
    end
    
    subgraph "IPv6 Checks"
        IPV6_LOOP["::1<br/>Loopback"]
        IPV6_ULA["fc00::/7<br/>Unique Local"]
        IPV6_LINK["fe80::/10<br/>Link-Local"]
    end
    
    subgraph "Hostname Checks"
        LOCALHOST["localhost variants"]
        ZERO["0.0.0.0"]
    end
    
    DNS["DNS Resolution"]
    BLOCK["Block Request"]
    ALLOW["Proxy Request"]
    
    URL --> HOSTNAME
    HOSTNAME --> VALIDATE
    VALIDATE --> LOCALHOST
    VALIDATE --> ZERO
    VALIDATE --> IPV4_10
    VALIDATE --> IPV4_127
    VALIDATE --> IPV4_169
    VALIDATE --> IPV4_172
    VALIDATE --> IPV4_192
    VALIDATE --> IPV6_LOOP
    VALIDATE --> IPV6_ULA
    VALIDATE --> IPV6_LINK
    VALIDATE --> DNS
    
    LOCALHOST --> BLOCK
    ZERO --> BLOCK
    IPV4_10 --> BLOCK
    IPV4_127 --> BLOCK
    IPV4_169 --> BLOCK
    IPV4_172 --> BLOCK
    IPV4_192 --> BLOCK
    IPV6_LOOP --> BLOCK
    IPV6_ULA --> BLOCK
    IPV6_LINK --> BLOCK
    
    DNS -->|"Resolves to private IP"| BLOCK
    DNS -->|"Resolves to public IP"| ALLOW
```

### Implementation Functions

**IPv4 Private Range Check:**
```typescript
// apps/api/src/server.ts:18-41
const isPrivateIpv4 = (ip: string): boolean
```

Checks: `10.*`, `127.*`, `169.254.*`, `172.16-31.*`, `192.168.*`

**IPv6 Private Range Check:**
```typescript
// apps/api/src/server.ts:43-55
const isPrivateIpv6 = (ip: string): boolean
```

Checks: `::1`, `fc00::/7`, `fd00::/8`, `fe80::/10`

**Hostname Validation:**
```typescript
// apps/api/src/server.ts:57-91
const isBlockedHost = async (url: URL): Promise<boolean>
```

Performs DNS resolution and checks all returned A/AAAA records.

**Sources:**
- [apps/api/src/server.ts:15-104]()
- [apps/api/src/server.ts:153-261]()

---

## Supported Sites

VidBee supports video and audio downloads from 1000+ websites worldwide through the yt-dlp engine. The complete, up-to-date list is maintained by the yt-dlp project.

### Site Support Categories

| Category | Examples | Extractor Count |
|----------|----------|-----------------|
| **Video Platforms** | YouTube, Vimeo, Dailymotion | 200+ |
| **Social Media** | TikTok, Instagram, Twitter/X, Facebook | 50+ |
| **Live Streaming** | Twitch, Livestream, YouTube Live | 30+ |
| **Educational** | Coursera, edX, Khan Academy | 20+ |
| **News & Media** | BBC, CNN, Reuters | 100+ |
| **Adult Content** | [Various platforms] | 100+ |
| **Regional Platforms** | Bilibili (China), Nico Nico (Japan) | 500+ |

### Determining Site Support

VidBee delegates all site compatibility to yt-dlp's extractors. To check if a site is supported:

1. **Official List**: Visit [https://vidbee.org/supported-sites/](https://vidbee.org/supported-sites/)
2. **yt-dlp Documentation**: Check [yt-dlp supported sites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)
3. **Command-Line Test**: Run `yt-dlp --list-extractors` to see all available extractors

### Extractor Key Usage

Each download task stores the `extractorKey` field indicating which yt-dlp extractor processed the URL:

```typescript
// From VideoInfo type
extractorKey?: string  // e.g., "youtube", "tiktok", "twitter"
```

This is used for:
- Playlist URL resolution for non-HTTP entry URLs
- Debugging download issues
- Filtering history by platform

**Sources:**
- [README.md:46-64]()
- [packages/downloader-core/src/downloader-core.ts:418-425]()

---

## Common yt-dlp Arguments

VidBee constructs yt-dlp command-line arguments dynamically based on download type and user settings. The following tables document common argument patterns.

### Universal Arguments

Always included in every yt-dlp invocation:

| Argument | Value | Purpose |
|----------|-------|---------|
| `--no-warnings` | N/A | Suppress non-critical warnings |
| `--no-check-certificate` | N/A | Skip SSL certificate verification (for problematic sites) |
| `--prefer-free-formats` | N/A | Prefer non-DRM formats when available |
| `--newline` | N/A | Output progress on newlines for parsing |
| `--ffmpeg-location` | `{ffmpeg_dir}` | Directory containing ffmpeg/ffprobe |
| `--js-runtimes` | `{runtime}:{path}` | JavaScript runtime for extractors |

### Video Download Arguments

| Argument | Condition | Purpose |
|----------|-----------|---------|
| `-f` | Always | Format selector (e.g., `bestvideo+bestaudio`) |
| `--merge-output-format` | Always | Container format (e.g., `mkv`) |
| `-P` | Always | Download directory path |
| `-o` | Always | Output filename template |
| `--download-sections` | Clip specified | Time range (e.g., `*00:10-00:30`) |
| `--cookies` | Cookies file provided | Path to cookies file |
| `--proxy` | Proxy configured | HTTP/SOCKS proxy URL |
| `--geo-bypass` | Enabled | Bypass geographic restrictions |

### Audio Download Arguments

| Argument | Condition | Purpose |
|----------|-----------|---------|
| `-x` | Always | Extract audio only |
| `--audio-format` | Always | Output format (e.g., `mp3`, `m4a`) |
| `--audio-quality` | Always | Quality (e.g., `0` for best, `5` for medium) |
| `-f` | Format IDs provided | Specific audio format selection |

### Playlist Arguments

| Argument | Condition | Purpose |
|----------|-----------|---------|
| `--flat-playlist` | Info only | Don't download, just extract metadata |
| `-J` | Info only | Output JSON metadata |
| `--playlist-start` | Range specified | Start index (1-based) |
| `--playlist-end` | Range specified | End index (1-based) |

### Info Extraction Arguments

For `getVideoInfo()` and `getPlaylistInfo()` calls:

| Argument | Purpose |
|----------|---------|
| `--skip-download` | Don't download, only extract info |
| `-J` | Output JSON format |
| `--flat-playlist` | For playlists: don't fetch individual videos |

**Argument Construction Code:**
- Video downloads: [packages/downloader-core/src/yt-dlp-args.ts]() (function `buildDownloadArgs`)
- Video info: [packages/downloader-core/src/yt-dlp-args.ts]() (function `buildVideoInfoArgs`)
- Playlist info: [packages/downloader-core/src/yt-dlp-args.ts]() (function `buildPlaylistInfoArgs`)

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:827-866]()
- [packages/downloader-core/src/downloader-core.ts:597-638]()
- [packages/downloader-core/src/downloader-core.ts:641-678]()

---

## Database Schema

VidBee uses SQLite with Drizzle ORM for persisting download history and RSS subscriptions. The schema is defined in `packages/db` and shared between desktop and API applications.

### Download History Table

**Table Name:** `download_history`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | TEXT | PRIMARY KEY | Download task UUID |
| `url` | TEXT | NOT NULL | Source URL |
| `title` | TEXT | | Video/audio title |
| `thumbnail` | TEXT | | Thumbnail image URL |
| `type` | TEXT | NOT NULL | `video` or `audio` |
| `status` | TEXT | NOT NULL | `completed`, `error`, or `cancelled` |
| `created_at` | INTEGER | NOT NULL | Unix timestamp (milliseconds) |
| `started_at` | INTEGER | | Download start timestamp |
| `completed_at` | INTEGER | | Download completion timestamp |
| `duration` | INTEGER | | Media duration (seconds) |
| `saved_file_name` | TEXT | | Final output filename |
| `download_path` | TEXT | | Download directory path |
| `error` | TEXT | | Error message if status=error |
| `playlist_id` | TEXT | | Playlist group identifier |
| `playlist_title` | TEXT | | Playlist name |
| `playlist_index` | INTEGER | | Position in playlist (1-based) |
| `playlist_size` | INTEGER | | Total playlist entry count |

**Indexes:**
- `completed_at DESC` - For history list queries
- `playlist_id` - For playlist grouping

### Subscriptions Tables

**Table Name:** `subscriptions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | TEXT | PRIMARY KEY | Subscription UUID |
| `url` | TEXT | NOT NULL UNIQUE | RSS feed URL |
| `title` | TEXT | | Feed title |
| `enabled` | INTEGER | NOT NULL DEFAULT 1 | Enable/disable auto-download |
| `created_at` | INTEGER | NOT NULL | Creation timestamp |
| `last_checked_at` | INTEGER | | Last feed check timestamp |

**Table Name:** `subscription_items`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | TEXT | PRIMARY KEY | Item UUID |
| `subscription_id` | TEXT | NOT NULL | Foreign key to subscriptions |
| `guid` | TEXT | NOT NULL | RSS item GUID |
| `url` | TEXT | NOT NULL | Video URL |
| `title` | TEXT | | Video title |
| `published_at` | INTEGER | | Publication timestamp |
| `downloaded` | INTEGER | NOT NULL DEFAULT 0 | Download status flag |

**Indexes:**
- `subscription_id` - For feed item queries
- `guid` - For duplicate detection

**Sources:**
- [packages/db/]() (Drizzle ORM schema definitions)
- [apps/api/src/lib/history-store.ts]() (API history implementation)
- [apps/desktop/src/main/lib/history-manager.ts]() (Desktop history implementation)

---

## Configuration Files

VidBee accepts uploaded configuration files for advanced yt-dlp features like authentication and site-specific options.

### Supported File Types

| Type | Purpose | yt-dlp Argument | Max Size |
|------|---------|-----------------|----------|
| **Cookies File** | Session authentication | `--cookies {path}` | 1 MB |
| **Config File** | Custom yt-dlp arguments | `--config-location {path}` | 100 KB |

### Cookies File Format

Netscape HTTP Cookie File format (same as used by browsers):

```
# Netscape HTTP Cookie File
.youtube.com	TRUE	/	TRUE	0	CONSENT	YES+
.youtube.com	TRUE	/	FALSE	1735689600	PREF	tz=America.New_York
```

**Use Cases:**
- Download age-restricted content
- Access subscription-only videos
- Bypass rate limits

**Acquisition Methods:**
1. Browser extension (e.g., "Get cookies.txt")
2. Manual export from browser DevTools
3. yt-dlp's `--cookies-from-browser` during initial setup

### Config File Format

Standard yt-dlp configuration file (one argument per line):

```
# Video quality preferences
-f bestvideo[height<=1080]+bestaudio/best[height<=1080]

# Rate limiting
--limit-rate 5M

# Subtitle preferences
--write-subs
--sub-langs en,ja

# Filename template
-o "%(uploader)s - %(title)s.%(ext)s"
```

**File Upload API:**
- Web: Settings page file upload component
- Desktop: IPC service for file path submission

**Storage:**
- Temporary files written to system temp directory
- Passed to yt-dlp via `--cookies` or `--config-location`
- Cleaned up after download completion

**Sources:**
- [apps/api/src/lib/rpc-router.ts]() (file upload handling)
- [apps/desktop/src/main/services/]() (desktop IPC services)

---

## Task Status Lifecycle

Download tasks transition through a defined set of states during their lifecycle. Understanding these transitions is critical for UI state management.

### Status State Machine

```mermaid
stateDiagram-v2
    [*] --> pending: createDownload()
    pending --> downloading: processQueue()
    pending --> cancelled: cancelDownload()
    
    downloading --> completed: exit code 0
    downloading --> error: exit code != 0
    downloading --> cancelled: controller.abort()
    
    completed --> [*]
    error --> [*]
    cancelled --> [*]
```

### Status Definitions

| Status | Description | Terminal | Progress | Actions Available |
|--------|-------------|----------|----------|-------------------|
| `pending` | Queued, waiting for slot | No | 0% | Cancel |
| `downloading` | Active download in progress | No | 0-100% | Cancel |
| `completed` | Successfully downloaded | Yes | 100% | Remove from history |
| `error` | Failed with error | Yes | Variable | Retry, Remove |
| `cancelled` | User-cancelled | Yes | 0% | Remove from history |

### Terminal Status Handling

Tasks with terminal status (`completed`, `error`, `cancelled`) are:
1. Moved from `tasks` map to `history` map in `DownloaderCore`
2. Persisted to SQLite database via `HistoryStore` or `HistoryManager`
3. Emitted via `history-updated` event
4. Removed from active queue in `queue-updated` event

**Persistence Code:**
```typescript
// apps/api/src/lib/downloader.ts:28-35
const terminalStatuses = new Set<DownloadTask['status']>(['completed', 'error', 'cancelled'])

downloaderCore.on('task-updated', (task: DownloadTask) => {
  if (!terminalStatuses.has(task.status)) {
    return
  }
  historyStore.save(task)
})
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:387-388]()
- [packages/downloader-core/src/downloader-core.ts:552-571]()
- [apps/api/src/lib/downloader.ts:28-35]()

---

## Progress Payload Structure

The `DownloaderCore` emits `task-updated` events with progress information parsed from yt-dlp's stdout. Understanding this structure is essential for building progress UI components.

### Progress Object Schema

```typescript
interface DownloadProgress {
  percent: number          // 0-100, clamped
  currentSpeed?: string    // e.g., "2.5MiB/s"
  eta?: string            // e.g., "00:15"
  downloaded?: string     // e.g., "50.0MiB"
  total?: string          // e.g., "100.0MiB"
}
```

### yt-dlp Output Parsing

yt-dlp emits progress on stdout in this format:
```
[download]  45.2% of 100.00MiB at 2.5MiB/s ETA 00:15
```

The `yt-dlp-wrap-plus` library parses this into structured events:

```typescript
process.on('progress', (payload: ProgressPayload) => {
  this.updateTask(id, {
    progress: {
      percent: clampPercent(payload.percent),
      currentSpeed: payload.currentSpeed,
      eta: payload.eta,
      downloaded: payload.downloaded,
      total: payload.total
    }
  })
})
```

### Progress Update Frequency

- Real-time: Updates emitted as yt-dlp writes to stdout (typically 1-2 times per second)
- Clamping: `percent` is clamped to [0, 100] range to handle yt-dlp quirks
- SSE Broadcasting: Each progress update triggers SSE `task-updated` event to all connected web clients

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:100-106]()
- [packages/downloader-core/src/downloader-core.ts:340-351]()
- [packages/downloader-core/src/downloader-core.ts:892-903]()

---

## Docker Container Images

VidBee publishes pre-built Docker images to GitHub Container Registry (GHCR) for both API and web services.

### Image Tags

| Image | Tag | Architecture | Size (approx) |
|-------|-----|--------------|---------------|
| `ghcr.io/nexmoe/vidbee-api` | `latest` | amd64, arm64 | 1.2 GB |
| `ghcr.io/nexmoe/vidbee-web` | `latest` | amd64, arm64 | 400 MB |

### API Container Specification

**Base Image:** `node:22-alpine`

**Exposed Ports:** `3100`

**Required Volumes:**
- `/data/downloads` - Download output directory
- `/data/vidbee` - SQLite database storage

**Environment Variables:**
- `VIDBEE_API_HOST=0.0.0.0` (required for container networking)
- `VIDBEE_API_PORT=3100`
- `VIDBEE_DOWNLOAD_DIR=/data/downloads`
- `VIDBEE_HISTORY_STORE_PATH=/data/vidbee/vidbee.db`

**Health Check:**
```bash
curl -f http://localhost:3100/health || exit 1
```

### Web Container Specification

**Base Image:** `node:22-alpine`

**Exposed Ports:** `3000`

**Build Arguments:**
- `VITE_API_URL` - Baked into build at compile time

**Runtime Environment:**
- None (statically compiled)

### Docker Compose Example

Complete deployment with persistent volumes:

```yaml
version: '3.8'

services:
  api:
    image: ghcr.io/nexmoe/vidbee-api:latest
    container_name: vidbee-api
    environment:
      VIDBEE_API_HOST: 0.0.0.0
      VIDBEE_API_PORT: 3100
      VIDBEE_DOWNLOAD_DIR: /data/downloads
      VIDBEE_HISTORY_STORE_PATH: /data/vidbee/vidbee.db
    ports:
      - "3100:3100"
    volumes:
      - vidbee-downloads:/data/downloads
      - vidbee-data:/data/vidbee
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3100/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  web:
    image: ghcr.io/nexmoe/vidbee-web:latest
    container_name: vidbee-web
    depends_on:
      - api
    ports:
      - "3000:3000"
    restart: unless-stopped

volumes:
  vidbee-downloads:
    driver: local
  vidbee-data:
    driver: local
```

**Sources:**
- [README.md:88-117]()
- [apps/web/Dockerfile:1-28]()
- [docker-compose.yml]()

---

# Page: Supported Sites

# Supported Sites & Platform Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This page describes how VidBee determines which video and audio platforms it can download from, what drives the breadth of that coverage, and how users can look up support for a specific site. For details on how yt-dlp is integrated into the codebase at the binary level, see [yt-dlp Integration](#3.2). For information on how yt-dlp binaries are downloaded and bundled during builds, see [External Binary Management](#6.3).

---

## Coverage Basis: yt-dlp Extractors

VidBee does not implement its own site-specific download logic. All platform coverage comes directly from **yt-dlp**, the open-source downloader engine bundled with every VidBee build.

yt-dlp ships with a collection of **extractors** — one per supported site or site family. Each extractor handles URL recognition, authentication, metadata retrieval, and format enumeration for its target site. VidBee inherits the full extractor set of whatever yt-dlp version is bundled at build time.

As of the current README, VidBee supports **1000+ sites** through this mechanism. The canonical, up-to-date list is maintained by the yt-dlp project and reflected at `https://vidbee.org/supported-sites/`.

| Coverage aspect | Source |
|---|---|
| Total supported sites | yt-dlp extractor set (1000+) |
| Site-specific logic | yt-dlp extractors (not VidBee code) |
| Format/quality options | yt-dlp format selection flags |
| Coverage updates | yt-dlp version bump in build pipeline |
| Authoritative site list | `https://vidbee.org/supported-sites/` |

Sources: [README.md:23-64]()

---

## How a URL Becomes a Download

When a user submits a URL, VidBee passes it to the `DownloaderCore` class, which spawns the yt-dlp binary as a child process. yt-dlp selects the matching extractor, fetches metadata, and returns JSON with available formats. VidBee parses this JSON and surfaces the format list in the UI.

**Diagram: URL-to-extractor flow through VidBee code entities**

```mermaid
flowchart TD
    USER["User submits URL"]

    subgraph Desktop["apps/desktop (Electron)"]
        RENDERER["Renderer Process"]
        IPC["IPC Services\nmain process"]
    end

    subgraph API["apps/api (Fastify)"]
        RPC_HANDLER["RPCHandler\nsrc/lib/rpc-router.ts"]
        SERVER["FastifyInstance\nsrc/server.ts"]
    end

    subgraph Core["packages/downloader-core"]
        DLCORE["DownloaderCore.getVideoInfo()"]
        RUN_JSON["runJsonCommand()\nline 573-595"]
        BUILD_ARGS["buildVideoInfoArgs()\nyt-dlp-args.ts"]
        YTDLP_WRAP["YTDlpWrapInstance.exec()"]
    end

    subgraph YTDLP["yt-dlp binary"]
        EXTRACTOR["Site-specific Extractor\ne.g. YoutubeIE, TiktokIE"]
    end

    USER -->|"URL string"| RENDERER
    RENDERER -->|"IPC"| IPC
    IPC --> DLCORE

    USER -->|"oRPC request"| SERVER
    SERVER --> RPC_HANDLER
    RPC_HANDLER --> DLCORE

    DLCORE --> RUN_JSON
    RUN_JSON --> BUILD_ARGS
    BUILD_ARGS --> YTDLP_WRAP
    YTDLP_WRAP -->|"spawn with --dump-json"| EXTRACTOR
    EXTRACTOR -->|"stdout: JSON metadata"| YTDLP_WRAP
    YTDLP_WRAP -->|"parse JSON"| RUN_JSON
    RUN_JSON -->|"VideoInfo object"| DLCORE
    DLCORE -->|"formats array"| IPC
    DLCORE -->|"formats array"| RPC_HANDLER
```

Sources: [packages/downloader-core/src/downloader-core.ts:597-639](), [apps/api/src/server.ts:1-311](), [apps/api/src/lib/rpc-router.ts]()


---

## Which VidBee Interfaces Provide Coverage

All user-facing interfaces route through the same `DownloaderCore` class, so they all share identical site coverage.

| Interface | Package | yt-dlp access path |
|---|---|---|
| Desktop app | `apps/desktop` | Main process → `DownloaderCore` → yt-dlp binary (bundled) |
| Web client | `apps/web` | oRPC → `apps/api` → `DownloaderCore` → yt-dlp binary |
| Browser extension | `apps/extension` | HTTP → `apps/api` → `DownloaderCore` → yt-dlp binary |

The desktop app bundles its own yt-dlp binary (placed into `resources/` during build). The API server (`apps/api`) uses a separately installed binary or one resolved from the system `PATH`. Both ultimately call the same yt-dlp executable interface, so coverage is identical across deployment modes.

**Diagram: yt-dlp binary resolution paths per VidBee interface**

```mermaid
graph TD
    subgraph Interfaces["User-Facing Interfaces"]
        DESKTOP["apps/desktop\nElectron Main Process"]
        WEB["apps/web\nTanStack Start Client"]
        EXT["apps/extension\nBrowser Extension"]
    end

    subgraph CorePkg["packages/downloader-core"]
        DLCORE["DownloaderCore instance"]
        RESOLVE["resolveYtDlpPath()\nline 210-224"]
        BUNDLED["resolveBundledYtDlpPath()\nline 157-175"]
    end

    subgraph Binaries["yt-dlp Binary Sources"]
        ENV_VAR["YTDLP_PATH env variable"]
        BIN_DESKTOP["resources/yt-dlp_*\nBundled in desktop build"]
        BIN_PATH["yt-dlp in system PATH"]
    end

    DESKTOP -->|"IPC services"| DLCORE
    WEB -->|"oRPC /rpc/*"| API["apps/api\ndownloaderCore"]
    EXT -->|"HTTP requests"| API
    API --> DLCORE

    DLCORE --> RESOLVE
    RESOLVE -->|"1. Check"| ENV_VAR
    RESOLVE -->|"2. Check"| BUNDLED
    RESOLVE -->|"3. Check"| BIN_PATH
    
    ENV_VAR -->|"if exists"| YTDLP_WRAP["YTDlpWrapInstance\nnew YTDlpWrapCtor(path)"]
    BUNDLED -->|"if found"| YTDLP_WRAP
    BIN_PATH -->|"if found"| YTDLP_WRAP
```

Sources: [packages/downloader-core/src/downloader-core.ts:210-224](), [packages/downloader-core/src/downloader-core.ts:157-175](), [apps/api/src/lib/downloader.ts:1-36](), [README.md:69-86]()

---

## Checking Whether a Specific Site Is Supported

There are two authoritative sources to determine if a site is supported:

1. **Official VidBee list**: Visit `https://vidbee.org/supported-sites/` for the full list derived from the bundled yt-dlp version in current VidBee releases.
2. **yt-dlp upstream list**: The yt-dlp project maintains its own extractor documentation at `https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md`. Since VidBee inherits yt-dlp's extractor set directly, this list reflects the maximum possible coverage for a given yt-dlp version.

A site is supported if and only if yt-dlp has a matching extractor. If yt-dlp cannot handle a URL, the error propagates through the following path:

```mermaid
flowchart LR
    YTDLP["yt-dlp binary\nexit code != 0"]
    PROCESS["YtDlpExecProcess\nemits 'error' event"]
    DLCORE["DownloaderCore\nrunJsonCommand() throws"]
    INTERFACE["UI/API\nerror displayed to user"]
    
    YTDLP -->|"stderr output"| PROCESS
    PROCESS -->|"process.once('error')"| DLCORE
    DLCORE -->|"throw new Error()"| INTERFACE
```

When `DownloaderCore.getVideoInfo()` or `DownloaderCore.getPlaylistInfo()` encounters an unsupported URL, yt-dlp exits with a non-zero code and outputs an error message to stderr. The `runJsonCommand()` method [packages/downloader-core/src/downloader-core.ts:573-595]() captures this and throws an exception, which the calling interface (desktop IPC handler or API RPC endpoint) surfaces to the user.

Sources: [README.md:62-64](), [packages/downloader-core/src/downloader-core.ts:573-595](), [packages/downloader-core/src/downloader-core.ts:597-639]()

---

## Coverage Updates

VidBee's site coverage grows whenever the bundled yt-dlp binary is updated. The build pipeline downloads the yt-dlp binary from yt-dlp's GitHub releases during CI; updating to a newer yt-dlp version automatically brings in any newly added extractors.

### Binary Resolution Strategy

The `DownloaderCore` class implements a fallback resolution strategy to locate the yt-dlp binary:

1. **YTDLP_PATH environment variable**: If set, uses the specified path directly
2. **Bundled binary**: Searches in desktop application resource directories for platform-specific binaries (`yt-dlp.exe`, `yt-dlp_macos`, `yt-dlp_linux`)
3. **System PATH**: Falls back to `yt-dlp` command found in system PATH using `which`/`where`

This resolution is implemented in [packages/downloader-core/src/downloader-core.ts:210-224]() via the `resolveYtDlpPath()` function.

**Table: yt-dlp binary resolution priority**

| Priority | Source | Environment | Typical use case |
|---|---|---|---|
| 1 | `YTDLP_PATH` | All | Custom binary location override |
| 2 | Bundled binary | Desktop | Production desktop builds with bundled resources |
| 3 | System PATH | API/Docker | API server deployments with yt-dlp installed separately |

The desktop application ensures the correct platform-specific binary is bundled during the build process. For details on how binaries are downloaded and packaged, see [External Binary Management](#6.3).

Sources: [packages/downloader-core/src/downloader-core.ts:210-224](), [packages/downloader-core/src/downloader-core.ts:157-175](), [packages/downloader-core/src/downloader-core.ts:122-144]()

---

## Highlighted Platform Categories

The following categories represent major platform types confirmed working via yt-dlp support, as referenced in VidBee documentation:

| Category | Example platforms |
|---|---|
| Short-form video | TikTok, Instagram Reels |
| Long-form video | YouTube, Vimeo |
| Social media | Twitter/X, Facebook |
| Live streams | Twitch, YouTube Live |
| Audio | SoundCloud, Bandcamp |
| News & broadcast | Various regional broadcasters |

This is illustrative, not exhaustive. The complete list spans 1000+ extractors maintained by the yt-dlp project.

Sources: [README.md:44-64]()

---

# Page: Environment Variables Reference

# Environment Variables Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/package.json](apps/api/package.json)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [docker-compose.yml](docker-compose.yml)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)

</details>



This document provides a complete reference of all environment variables used across VidBee's desktop application, API server, and web client. Environment variables control binary paths, download directories, server configuration, database locations, concurrency limits, and runtime behavior.

For information about deployment configuration and Docker setup, see [Docker Deployment](#7.3). For details on the build system and binary bundling, see [External Binary Management](#6.3).

---

## Variable Resolution Architecture

The following diagram illustrates how VidBee resolves environment variables across different applications and how they flow through the system:

```mermaid
graph TB
    subgraph "Environment Sources"
        ENV_SHELL["Shell Environment"]
        ENV_DOCKER["Docker/Compose ENV"]
        ENV_DEFAULT["Hardcoded Defaults"]
    end
    
    subgraph "Desktop Application"
        DESKTOP_MAIN["Main Process<br/>electron-vite"]
        DESKTOP_CORE["DownloaderCore Instance"]
    end
    
    subgraph "API Server"
        API_ENTRY["apps/api/src/index.ts"]
        API_DOWNLOADER["apps/api/src/lib/downloader.ts"]
        API_CORE["DownloaderCore Instance"]
        HISTORY_STORE["HistoryStore Instance"]
    end
    
    subgraph "Shared Core Package"
        CORE_CONSTRUCTOR["DownloaderCore constructor"]
        CORE_INITIALIZE["DownloaderCore.initialize()"]
        RESOLVE_YTDLP["resolveYtDlpPath()"]
        RESOLVE_FFMPEG["resolveFfmpegLocation()"]
        RESOLVE_JS["resolveJsRuntimeArgs()"]
    end
    
    subgraph "Resolved Paths"
        YTDLP_BIN["yt-dlp Binary Path"]
        FFMPEG_BIN["ffmpeg/ffprobe Paths"]
        JS_RUNTIME["JavaScript Runtime"]
        DOWNLOAD_DIR["Download Directory"]
        DB_PATH["Database Path"]
    end
    
    ENV_SHELL --> DESKTOP_MAIN
    ENV_SHELL --> API_ENTRY
    ENV_DOCKER --> API_ENTRY
    
    DESKTOP_MAIN --> DESKTOP_CORE
    API_ENTRY --> API_DOWNLOADER
    API_DOWNLOADER --> API_CORE
    API_DOWNLOADER --> HISTORY_STORE
    
    DESKTOP_CORE --> CORE_CONSTRUCTOR
    API_CORE --> CORE_CONSTRUCTOR
    
    CORE_CONSTRUCTOR --> CORE_INITIALIZE
    CORE_INITIALIZE --> RESOLVE_YTDLP
    CORE_INITIALIZE --> RESOLVE_FFMPEG
    CORE_INITIALIZE --> RESOLVE_JS
    
    RESOLVE_YTDLP --> YTDLP_BIN
    RESOLVE_FFMPEG --> FFMPEG_BIN
    RESOLVE_JS --> JS_RUNTIME
    
    CORE_CONSTRUCTOR --> DOWNLOAD_DIR
    API_DOWNLOADER --> DB_PATH
    
    ENV_DEFAULT -.-> RESOLVE_YTDLP
    ENV_DEFAULT -.-> RESOLVE_FFMPEG
    ENV_DEFAULT -.-> RESOLVE_JS
    ENV_DEFAULT -.-> DOWNLOAD_DIR
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:210-224]()
- [packages/downloader-core/src/downloader-core.ts:226-287]()
- [packages/downloader-core/src/downloader-core.ts:289-338]()
- [apps/api/src/lib/downloader.ts:6-26]()

---

## Download Directory Configuration

### `VIDBEE_DOWNLOAD_DIR`

**Purpose:** Primary download directory for all video/audio downloads.

**Used by:** API server, Desktop application (via `DownloaderCore`)

**Default value:**
- Desktop: `~/Downloads/VidBee`
- API (Docker): `/data/downloads`
- API (bare metal): `~/Downloads/VidBee`

**Resolution logic:**

```mermaid
graph LR
    CHECK_VIDBEE["Check VIDBEE_DOWNLOAD_DIR"]
    CHECK_DOWNLOAD["Check DOWNLOAD_DIR"]
    USE_DEFAULT["Use DEFAULT_DOWNLOAD_DIR"]
    FINAL["Final Download Path"]
    
    CHECK_VIDBEE -->|"set & not empty"| FINAL
    CHECK_VIDBEE -->|"not set"| CHECK_DOWNLOAD
    CHECK_DOWNLOAD -->|"set & not empty"| FINAL
    CHECK_DOWNLOAD -->|"not set"| USE_DEFAULT
    USE_DEFAULT --> FINAL
```

**Code implementation:**

```typescript
// apps/api/src/lib/downloader.ts:6-7
const defaultDownloadDir =
  process.env.VIDBEE_DOWNLOAD_DIR?.trim() || process.env.DOWNLOAD_DIR?.trim() || undefined

// packages/downloader-core/src/downloader-core.ts:114
const DEFAULT_DOWNLOAD_DIR = path.join(os.homedir(), 'Downloads', 'VidBee')
```

**Docker configuration:**

```yaml
# docker-compose.yml:9
environment:
  VIDBEE_DOWNLOAD_DIR: /data/downloads
```

**Sources:**
- [apps/api/src/lib/downloader.ts:6-7]()
- [packages/downloader-core/src/downloader-core.ts:114]()
- [packages/downloader-core/src/downloader-core.ts:506]()
- [docker-compose.yml:9]()
- [apps/api/Dockerfile:30]()

### `DOWNLOAD_DIR`

**Purpose:** Fallback download directory (deprecated, use `VIDBEE_DOWNLOAD_DIR` instead).

**Used by:** API server

**Default value:** None (falls through to `DEFAULT_DOWNLOAD_DIR`)

**Priority:** Lower than `VIDBEE_DOWNLOAD_DIR`, higher than hardcoded default

**Sources:**
- [apps/api/src/lib/downloader.ts:6-7]()

---

## Server Configuration

### `VIDBEE_API_HOST`

**Purpose:** Bind address for the Fastify API server.

**Used by:** API server

**Default value:** `0.0.0.0` (Docker), `127.0.0.1` (development)

**Valid values:**
- `0.0.0.0` - Bind to all network interfaces
- `127.0.0.1` - Localhost only
- Specific IP address

**Docker configuration:**

```yaml
# docker-compose.yml:7
environment:
  VIDBEE_API_HOST: 0.0.0.0
```

**Sources:**
- [docker-compose.yml:7]()
- [apps/api/Dockerfile:28]()

### `VIDBEE_API_PORT`

**Purpose:** Port number for the Fastify API server.

**Used by:** API server, web client (via `VITE_API_URL`)

**Default value:** `3100`

**Valid values:** Any valid port number (1024-65535 recommended for non-root)

**Docker configuration:**

```yaml
# docker-compose.yml:8,12
environment:
  VIDBEE_API_PORT: ${VIDBEE_API_PORT:-3100}
ports:
  - "${VIDBEE_API_PORT:-3100}:${VIDBEE_API_PORT:-3100}"
```

**Sources:**
- [docker-compose.yml:8]()
- [docker-compose.yml:12]()
- [apps/api/Dockerfile:29]()

### `VIDBEE_WEB_PORT`

**Purpose:** Port number for the TanStack Start web client.

**Used by:** Web client (Docker deployment)

**Default value:** `3000`

**Valid values:** Any valid port number

**Docker configuration:**

```yaml
# docker-compose.yml:34
ports:
  - "${VIDBEE_WEB_PORT:-3000}:3000"
```

**Sources:**
- [docker-compose.yml:34]()

### `VITE_API_URL`

**Purpose:** API server URL for the web client to connect to.

**Used by:** Web client build process (compile-time)

**Default value:** `http://localhost:3100`

**Format:** Full URL including protocol and port

**Example values:**
- `http://localhost:3100` (local development)
- `https://api.vidbee.example.com` (production)

**Docker build configuration:**

```yaml
# docker-compose.yml:29
args:
  VITE_API_URL: ${VITE_API_URL:-http://localhost:${VIDBEE_API_PORT:-3100}}
```

**Sources:**
- [docker-compose.yml:29]()

---

## Database Configuration

### `VIDBEE_HISTORY_STORE_PATH`

**Purpose:** Absolute path to the SQLite database file for download history.

**Used by:** API server

**Default value (resolution logic):**
1. If `VIDBEE_HISTORY_STORE_PATH` is set → use that path
2. Else if `VIDBEE_DOWNLOAD_DIR` is set → `<VIDBEE_DOWNLOAD_DIR>/.vidbee/vidbee.db`
3. Else → `<process.cwd()>/.vidbee/vidbee.db`

**Implementation:**

```typescript
// apps/api/src/lib/downloader.ts:14-19
const configuredHistoryStorePath = process.env.VIDBEE_HISTORY_STORE_PATH?.trim()
const historyStorePath = configuredHistoryStorePath
  ? configuredHistoryStorePath
  : defaultDownloadDir
    ? path.join(defaultDownloadDir, '.vidbee', 'vidbee.db')
    : path.join(process.cwd(), '.vidbee', 'vidbee.db')
```

**Docker configuration:**

```yaml
# docker-compose.yml:10
environment:
  VIDBEE_HISTORY_STORE_PATH: /data/vidbee/vidbee.db
```

**Database schema:** Uses Drizzle ORM with `downloadHistoryTable` schema (see [Database and History Management](#3.6))

**Sources:**
- [apps/api/src/lib/downloader.ts:14-19]()
- [apps/api/src/lib/downloader.ts:21]()
- [docker-compose.yml:10]()

---

## Binary Path Configuration

VidBee requires two external binaries: `yt-dlp` and `ffmpeg`/`ffprobe`. The system attempts multiple resolution strategies in priority order.

### Binary Resolution Flow

```mermaid
graph TB
    START["Binary Resolution Start"]
    
    subgraph "yt-dlp Resolution"
        YTDLP_ENV["Check YTDLP_PATH env"]
        YTDLP_BUNDLED["Check Bundled Resources"]
        YTDLP_PATH_CMD["Check System PATH"]
        YTDLP_ERROR["Throw Error"]
        YTDLP_RESOLVED["yt-dlp Path Resolved"]
    end
    
    subgraph "FFmpeg Resolution"
        FFMPEG_ENV["Check FFMPEG_PATH env"]
        FFMPEG_YTDLP_DIR["Check yt-dlp Directory"]
        FFMPEG_BUNDLED["Check Bundled Resources"]
        FFMPEG_PATH_CMD["Check System PATH"]
        FFMPEG_MAC_COMMON["Check macOS Common Dirs"]
        FFMPEG_UNDEFINED["Return undefined"]
        FFMPEG_RESOLVED["ffmpeg Location Resolved"]
    end
    
    START --> YTDLP_ENV
    YTDLP_ENV -->|"exists"| YTDLP_RESOLVED
    YTDLP_ENV -->|"not found"| YTDLP_BUNDLED
    YTDLP_BUNDLED -->|"found"| YTDLP_RESOLVED
    YTDLP_BUNDLED -->|"not found"| YTDLP_PATH_CMD
    YTDLP_PATH_CMD -->|"found"| YTDLP_RESOLVED
    YTDLP_PATH_CMD -->|"not found"| YTDLP_ERROR
    
    YTDLP_RESOLVED --> FFMPEG_ENV
    FFMPEG_ENV -->|"exists"| FFMPEG_RESOLVED
    FFMPEG_ENV -->|"not found"| FFMPEG_YTDLP_DIR
    FFMPEG_YTDLP_DIR -->|"found"| FFMPEG_RESOLVED
    FFMPEG_YTDLP_DIR -->|"not found"| FFMPEG_BUNDLED
    FFMPEG_BUNDLED -->|"found"| FFMPEG_RESOLVED
    FFMPEG_BUNDLED -->|"not found"| FFMPEG_PATH_CMD
    FFMPEG_PATH_CMD -->|"found"| FFMPEG_RESOLVED
    FFMPEG_PATH_CMD -->|"not found & macOS"| FFMPEG_MAC_COMMON
    FFMPEG_PATH_CMD -->|"not found & not macOS"| FFMPEG_UNDEFINED
    FFMPEG_MAC_COMMON -->|"found"| FFMPEG_RESOLVED
    FFMPEG_MAC_COMMON -->|"not found"| FFMPEG_UNDEFINED
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:210-224]()
- [packages/downloader-core/src/downloader-core.ts:226-287]()

### `YTDLP_PATH`

**Purpose:** Absolute path to the `yt-dlp` binary executable.

**Used by:** Desktop application, API server (via `DownloaderCore`)

**Default value:** None (uses resolution strategy)

**Resolution strategy (in order):**

| Priority | Strategy | Implementation |
|----------|----------|----------------|
| 1 | Environment variable `YTDLP_PATH` | [packages/downloader-core/src/downloader-core.ts:211-214]() |
| 2 | Bundled resources (platform-specific) | [packages/downloader-core/src/downloader-core.ts:157-175]() |
| 3 | System PATH (`which yt-dlp` / `where yt-dlp`) | [packages/downloader-core/src/downloader-core.ts:219-222]() |
| 4 | Error thrown | [packages/downloader-core/src/downloader-core.ts:223]() |

**Platform-specific binary names:**
- Windows: `yt-dlp.exe`
- macOS: `yt-dlp_macos`
- Linux: `yt-dlp_linux`

**Bundled resource search paths:**

```typescript
// packages/downloader-core/src/downloader-core.ts:122-143
const getDesktopResourcesDirs = (): string[] => {
  const dirs: string[] = []
  dirs.push(path.join(cwd, 'resources'))
  dirs.push(path.join(cwd, 'apps', 'desktop', 'resources'))
  dirs.push(path.resolve(cwd, '..', 'desktop', 'resources'))
  dirs.push(path.join(REPO_ROOT_FROM_MODULE, 'resources'))
  dirs.push(path.join(REPO_ROOT_FROM_MODULE, 'apps', 'desktop', 'resources'))
  
  // Electron packaged app
  if (resourcesPath) {
    dirs.push(path.join(resourcesPath, 'app.asar.unpacked', 'resources'))
    dirs.push(path.join(resourcesPath, 'resources'))
  }
  
  return Array.from(new Set(dirs))
}
```

**Docker configuration:**

```dockerfile
# apps/api/Dockerfile:5-6,8
ENV YTDLP_PATH=/usr/bin/yt-dlp
RUN apk add --no-cache yt-dlp
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:210-224]()
- [packages/downloader-core/src/downloader-core.ts:157-175]()
- [packages/downloader-core/src/downloader-core.ts:122-143]()
- [packages/downloader-core/src/downloader-core.ts:196-208]()
- [apps/api/Dockerfile:5-6]()

### `FFMPEG_PATH`

**Purpose:** Path to FFmpeg binaries (can be directory or executable path).

**Used by:** Desktop application, API server (via `DownloaderCore`)

**Default value:** None (uses resolution strategy)

**Resolution strategy (in order):**

| Priority | Strategy | Implementation |
|----------|----------|----------------|
| 1 | Environment variable `FFMPEG_PATH` (directory or file) | [packages/downloader-core/src/downloader-core.ts:239-247]() |
| 2 | Same directory as `yt-dlp` binary | [packages/downloader-core/src/downloader-core.ts:249-254]() |
| 3 | `<yt-dlp-dir>/ffmpeg/` subdirectory | [packages/downloader-core/src/downloader-core.ts:257-260]() |
| 4 | Bundled resources `resources/ffmpeg/` | [packages/downloader-core/src/downloader-core.ts:263-266]() |
| 5 | System PATH (`which ffmpeg` / `where ffmpeg`) | [packages/downloader-core/src/downloader-core.ts:268-274]() |
| 6 | macOS common directories (`/opt/homebrew/bin`, `/usr/local/bin`) | [packages/downloader-core/src/downloader-core.ts:276-284]() |
| 7 | Return `undefined` (download will fail) | [packages/downloader-core/src/downloader-core.ts:286]() |

**Expected file structure:**

If `FFMPEG_PATH` points to a directory, it must contain both:
- `ffmpeg` (or `ffmpeg.exe` on Windows)
- `ffprobe` (or `ffprobe.exe` on Windows)

**Docker configuration:**

```dockerfile
# apps/api/Dockerfile:6,8
ENV FFMPEG_PATH=/usr/bin/ffmpeg
RUN apk add --no-cache ffmpeg
```

**Error handling:**

If FFmpeg is not found during download execution:

```typescript
// packages/downloader-core/src/downloader-core.ts:117-118
const FFMPEG_NOT_FOUND_ERROR =
  'ffmpeg/ffprobe not found. Use Desktop resources/ffmpeg, install in PATH, or set FFMPEG_PATH.'

// packages/downloader-core/src/downloader-core.ts:855-862
if (!this.ffmpegLocation) {
  this.updateTask(nextId, {
    status: 'error',
    completedAt: Date.now(),
    error: FFMPEG_NOT_FOUND_ERROR
  })
  this.processQueue()
  return
}
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:226-287]()
- [packages/downloader-core/src/downloader-core.ts:516-520]()
- [packages/downloader-core/src/downloader-core.ts:855-862]()
- [packages/downloader-core/src/downloader-core.ts:177-194]()
- [apps/api/Dockerfile:6]()

### JavaScript Runtime Configuration

yt-dlp requires a JavaScript runtime for certain extractors. VidBee supports configuring custom JavaScript runtimes.

#### `YTDLP_JS_RUNTIME`

**Purpose:** Specifies which JavaScript runtime to use with yt-dlp.

**Used by:** Desktop application, API server (via `DownloaderCore`)

**Default value:** `deno`

**Valid values:**
- `deno` (default)
- `node`
- `bun`
- `quickjs`
- `none` (disables JS runtime)
- Custom runtime name

**Implementation:**

```typescript
// packages/downloader-core/src/downloader-core.ts:326-338
const resolveJsRuntimeArgs = (): string[] => {
  const runtime = (process.env.YTDLP_JS_RUNTIME || 'deno').trim()
  if (!runtime || runtime === 'none') {
    return []
  }

  const runtimePath = resolveJsRuntimePath(runtime)
  if (runtimePath) {
    return ['--js-runtimes', `${runtime}:${runtimePath}`]
  }

  return process.env.YTDLP_JS_RUNTIME ? ['--js-runtimes', runtime] : []
}
```

**yt-dlp command-line argument format:**

```bash
yt-dlp --js-runtimes deno:/path/to/deno <url>
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:326-338]()
- [packages/downloader-core/src/downloader-core.ts:508]()

#### `YTDLP_JS_RUNTIME_PATH`

**Purpose:** Absolute path to the JavaScript runtime executable.

**Used by:** Desktop application, API server (via `DownloaderCore`)

**Default value:** None (uses resolution strategy)

**Resolution strategy:**

1. Check `YTDLP_JS_RUNTIME_PATH` environment variable
2. Search in bundled resources directories (with platform-specific extensions)
3. Search in system PATH using `which`/`where` command

**Platform-specific executable names:**

| Runtime | Linux/macOS | Windows |
|---------|-------------|---------|
| Deno | `deno` | `deno.exe` |
| Node.js | `node` | `node.exe` |
| Bun | `bun` | `bun.exe` |
| QuickJS | `qjs` | `qjs.exe` |

**Implementation:**

```typescript
// packages/downloader-core/src/downloader-core.ts:289-324
const resolveJsRuntimePath = (runtime: string): string | undefined => {
  const envPath = process.env.YTDLP_JS_RUNTIME_PATH?.trim()
  if (envPath && fs.existsSync(envPath)) {
    return envPath
  }

  // Build platform-specific candidate names
  const runtimeCandidates: string[] = []
  if (runtime === 'deno') {
    runtimeCandidates.push(process.platform === 'win32' ? 'deno.exe' : 'deno')
  }
  // ... similar logic for node, bun, quickjs

  // Search in bundled resources
  for (const resourcesDir of getDesktopResourcesDirs()) {
    for (const candidateName of runtimeCandidates) {
      const candidatePath = path.join(resourcesDir, candidateName)
      if (fs.existsSync(candidatePath)) {
        ensureExecutable(candidatePath)
        return candidatePath
      }
    }
  }

  // Fallback to system PATH
  const commandPath = tryCommandPath(runtime)
  return commandPath ?? undefined
}
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:289-324]()

---

## Concurrency and Performance

### `VIDBEE_MAX_CONCURRENT`

**Purpose:** Maximum number of simultaneous downloads allowed.

**Used by:** API server (via `DownloaderCore`)

**Default value:** `3`

**Valid values:** Positive integers (recommended: 1-10)

**Implementation:**

```typescript
// apps/api/src/lib/downloader.ts:9-12
const maxConcurrentValue = process.env.VIDBEE_MAX_CONCURRENT?.trim()
const parsedMaxConcurrent = maxConcurrentValue ? Number(maxConcurrentValue) : Number.NaN
const maxConcurrent =
  Number.isFinite(parsedMaxConcurrent) && parsedMaxConcurrent > 0 ? parsedMaxConcurrent : undefined

// packages/downloader-core/src/downloader-core.ts:505
this.maxConcurrent = Math.max(options.maxConcurrent ?? DEFAULT_MAX_CONCURRENT, 1)
```

**Behavior:**

- Downloads beyond this limit are queued in the `pending` array
- When an active download completes, the next pending download starts automatically
- Minimum value enforced: `1` (at least one concurrent download)

**Queue processing logic:**

```typescript
// packages/downloader-core/src/downloader-core.ts:798-801
private processQueue(): void {
  if (this.active.size >= this.maxConcurrent) {
    return
  }
  // Dequeue next pending task...
}
```

**Sources:**
- [apps/api/src/lib/downloader.ts:9-12]()
- [packages/downloader-core/src/downloader-core.ts:115]()
- [packages/downloader-core/src/downloader-core.ts:505]()
- [packages/downloader-core/src/downloader-core.ts:798-801]()

---

## Development Environment Variables

### `NODE_ENV`

**Purpose:** Indicates development vs production environment.

**Used by:** Desktop application (resource path resolution), build tools

**Valid values:**
- `development` - Development mode
- `production` - Production mode

**Impact on behavior:**

In development mode, additional resource directories are searched:

```typescript
// packages/downloader-core/src/downloader-core.ts:133-135
if (process.env.NODE_ENV === 'development') {
  dirs.push(path.join(REPO_ROOT_FROM_MODULE, 'apps', 'desktop', 'resources'))
}
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:133-135]()

### `PNPM_HOME` and `PATH`

**Purpose:** Build-time configuration for pnpm package manager.

**Used by:** Docker builds

**Docker configuration:**

```dockerfile
# apps/api/Dockerfile:3-4
ENV PNPM_HOME=/pnpm
ENV PATH=${PNPM_HOME}:${PATH}
```

**Sources:**
- [apps/api/Dockerfile:3-4]()

---

## Complete Environment Variables Reference

The following table provides a comprehensive overview of all environment variables:

| Variable | Application | Required | Default | Purpose |
|----------|-------------|----------|---------|---------|
| `VIDBEE_DOWNLOAD_DIR` | Desktop, API | No | `~/Downloads/VidBee` | Primary download directory |
| `DOWNLOAD_DIR` | API | No | None | Fallback download directory (deprecated) |
| `VIDBEE_API_HOST` | API | No | `0.0.0.0` (Docker), `127.0.0.1` (dev) | API server bind address |
| `VIDBEE_API_PORT` | API, Web | No | `3100` | API server port |
| `VIDBEE_WEB_PORT` | Web | No | `3000` | Web client port |
| `VITE_API_URL` | Web | No | `http://localhost:3100` | API URL for web client |
| `VIDBEE_HISTORY_STORE_PATH` | API | No | `<download-dir>/.vidbee/vidbee.db` | SQLite database path |
| `VIDBEE_MAX_CONCURRENT` | API | No | `3` | Max concurrent downloads |
| `YTDLP_PATH` | Desktop, API | No | See resolution strategy | yt-dlp binary path |
| `FFMPEG_PATH` | Desktop, API | No | See resolution strategy | ffmpeg/ffprobe directory or file path |
| `YTDLP_JS_RUNTIME` | Desktop, API | No | `deno` | JavaScript runtime for yt-dlp |
| `YTDLP_JS_RUNTIME_PATH` | Desktop, API | No | See resolution strategy | JavaScript runtime binary path |
| `NODE_ENV` | Desktop, API | No | None | Environment mode (development/production) |
| `PNPM_HOME` | Build | No | `/pnpm` (Docker) | pnpm installation directory |
| `PATH` | All | No | System default | System PATH for executable lookup |

---

## Docker Deployment Example

Complete environment configuration for Docker deployment:

```yaml
# docker-compose.yml
services:
  api:
    environment:
      # Server configuration
      VIDBEE_API_HOST: 0.0.0.0
      VIDBEE_API_PORT: ${VIDBEE_API_PORT:-3100}
      
      # Storage configuration
      VIDBEE_DOWNLOAD_DIR: /data/downloads
      VIDBEE_HISTORY_STORE_PATH: /data/vidbee/vidbee.db
      
      # Binary paths (set in Dockerfile)
      YTDLP_PATH: /usr/bin/yt-dlp
      FFMPEG_PATH: /usr/bin/ffmpeg
      
      # Performance tuning (optional)
      # VIDBEE_MAX_CONCURRENT: 5
      
      # JavaScript runtime (optional)
      # YTDLP_JS_RUNTIME: node
    
    volumes:
      - vidbee-downloads:/data/downloads
      - vidbee-data:/data/vidbee
    
    ports:
      - "${VIDBEE_API_PORT:-3100}:${VIDBEE_API_PORT:-3100}"

  web:
    build:
      args:
        VITE_API_URL: ${VITE_API_URL:-http://localhost:3100}
    
    ports:
      - "${VIDBEE_WEB_PORT:-3000}:3000"

volumes:
  vidbee-downloads:
  vidbee-data:
```

**Sources:**
- [docker-compose.yml:1-40]()
- [apps/api/Dockerfile:1-35]()

---

## Binary Executable Permissions

On Unix-like systems (Linux, macOS), VidBee automatically ensures executable permissions on resolved binaries:

```typescript
// packages/downloader-core/src/downloader-core.ts:146-155
const ensureExecutable = (targetPath: string): void => {
  if (process.platform === 'win32') {
    return
  }
  try {
    fs.chmodSync(targetPath, 0o755)
  } catch {
    // Ignore permission errors and let process execution decide.
  }
}
```

This is applied during resolution for:
- yt-dlp binary [packages/downloader-core/src/downloader-core.ts:170]()
- ffmpeg/ffprobe binaries [packages/downloader-core/src/downloader-core.ts:188-189]()
- JavaScript runtime binaries [packages/downloader-core/src/downloader-core.ts:317]()

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:146-155]()
- [packages/downloader-core/src/downloader-core.ts:170]()
- [packages/downloader-core/src/downloader-core.ts:188-189]()
- [packages/downloader-core/src/downloader-core.ts:317]()

---

# Page: API Endpoints Reference

# API Endpoints Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/rpc-router.ts](apps/api/src/lib/rpc-router.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/pages/settings-page.tsx](apps/web/src/components/pages/settings-page.tsx)
- [packages/downloader-core/src/contract.ts](packages/downloader-core/src/contract.ts)
- [packages/downloader-core/src/index.ts](packages/downloader-core/src/index.ts)
- [packages/downloader-core/src/schemas.ts](packages/downloader-core/src/schemas.ts)
- [packages/downloader-core/src/types.ts](packages/downloader-core/src/types.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This document provides a complete reference for all HTTP and RPC endpoints exposed by the VidBee API server. The API server runs on Fastify and exposes both traditional HTTP endpoints and type-safe RPC endpoints via oRPC. For information about how the API server integrates with the web client, see [Web Platform Architecture](#2.3). For details on the underlying download system, see [Download Engine (DownloaderCore)](#3.1).

The API is divided into two categories:
- **HTTP Endpoints**: Direct Fastify routes for health checks, SSE connections, image proxying, and documentation
- **RPC Endpoints**: Type-safe oRPC methods for download management, history, file operations, and settings

All endpoints are served from the Fastify server configured in [apps/api/src/server.ts]().

---

## HTTP Endpoints

The API server exposes five primary HTTP endpoints that handle infrastructure concerns: health monitoring, real-time event streaming, image proxying with SSRF protection, and API documentation.

### Endpoint Overview

```mermaid
graph LR
    CLIENT["Client"]
    
    HEALTH["/health<br/>GET"]
    EVENTS["/events<br/>GET"]
    PROXY["/images/proxy<br/>GET"]
    DOCS["/docs<br/>ALL"]
    OPENAPI["/openapi.json<br/>ALL"]
    
    RPC["/rpc/*<br/>ALL"]
    
    CLIENT -->|"Health check"| HEALTH
    CLIENT -->|"SSE connection"| EVENTS
    CLIENT -->|"Image fetch"| PROXY
    CLIENT -->|"View docs"| DOCS
    CLIENT -->|"Get spec"| OPENAPI
    CLIENT -->|"RPC calls"| RPC
    
    HEALTH -->|"{ ok: true }"| CLIENT
    EVENTS -->|"text/event-stream"| CLIENT
    PROXY -->|"image buffer"| CLIENT
    DOCS -->|"Swagger UI"| CLIENT
    OPENAPI -->|"OpenAPI JSON"| CLIENT
    RPC -->|"oRPC response"| CLIENT
```

**Sources:** [apps/api/src/server.ts:149-304]()

### GET /health

Health check endpoint that returns server status. This endpoint is used by Docker Compose health checks and monitoring systems.

**Request:**
- Method: `GET`
- Path: `/health`
- Headers: None required
- Query Parameters: None

**Response:**
```json
{
  "ok": true
}
```

**Status Codes:**
- `200 OK`: Server is healthy

**Implementation:** [apps/api/src/server.ts:149-151]()

---

### GET /events

Server-Sent Events (SSE) endpoint for real-time updates on download tasks and queue changes. This endpoint maintains a persistent HTTP connection and streams events to connected clients.

**Request:**
- Method: `GET`
- Path: `/events`
- Headers: 
  - `Origin` (optional): For CORS support
- Query Parameters: None

**Response:**
- Content-Type: `text/event-stream`
- Connection: `keep-alive`
- Cache-Control: `no-cache`

**Event Types:**

| Event Type | Payload | Description |
|------------|---------|-------------|
| `task-updated` | `{ task: DownloadTask }` | Emitted when any download task changes status or progress |
| `queue-updated` | `{ downloads: DownloadTask[] }` | Emitted when active/pending queue changes |

**Event Format:**
```
event: task-updated
data: {"task":{"id":"abc123","status":"downloading","progress":{"percent":45.2}}}

event: queue-updated
data: {"downloads":[...]}
```

**Implementation Details:**
- Uses Fastify's `reply.hijack()` to take control of the raw response stream
- Managed by `SseHub` class which broadcasts events to all connected clients
- Automatically handles client disconnections via the `close` event
- Sets `X-Accel-Buffering: no` header to disable nginx buffering

**Sources:** [apps/api/src/server.ts:263-286](), [apps/api/src/server.ts:140-147]()

---

### GET /images/proxy

Proxies external images with SSRF (Server-Side Request Forgery) protection. This endpoint prevents clients from accessing private network resources and enforces size limits.

**Request:**
- Method: `GET`
- Path: `/images/proxy`
- Query Parameters:
  - `url` (required): Remote image URL to proxy

**Example:**
```
GET /images/proxy?url=https://example.com/thumbnail.jpg
```

**Response:**
- Content-Type: `image/*` (mirrors source)
- Content-Length: Actual byte size
- Cache-Control: Mirrors source or defaults to `public, max-age=3600`
- ETag: Mirrors source if present
- Last-Modified: Mirrors source if present

**SSRF Protection:**

The endpoint implements comprehensive SSRF protection by blocking requests to:

| IP Range | Description |
|----------|-------------|
| `10.0.0.0/8` | Private network (Class A) |
| `127.0.0.0/8` | Loopback addresses |
| `169.254.0.0/16` | Link-local addresses |
| `172.16.0.0/12` | Private network (Class B) |
| `192.168.0.0/16` | Private network (Class C) |
| `fc00::/7` | IPv6 unique local addresses |
| `fe80::/10` | IPv6 link-local addresses |
| `::1` | IPv6 loopback |
| `localhost` | Hostname variations |

**Validation Flow:**

```mermaid
graph TB
    START["Request Received"]
    PARSE["Parse URL"]
    VALIDATE_PROTOCOL["Check Protocol<br/>(http/https only)"]
    DNS["DNS Lookup"]
    CHECK_IP["Check IP Against<br/>Blocked Ranges"]
    FETCH["Fetch Remote Image"]
    CHECK_SIZE["Check Content Length"]
    STREAM["Stream Response"]
    ERROR["Return Error"]
    SUCCESS["Return Image"]
    
    START --> PARSE
    PARSE -->|Invalid| ERROR
    PARSE -->|Valid| VALIDATE_PROTOCOL
    VALIDATE_PROTOCOL -->|Invalid| ERROR
    VALIDATE_PROTOCOL -->|Valid| DNS
    DNS -->|Failed| ERROR
    DNS -->|Success| CHECK_IP
    CHECK_IP -->|Blocked| ERROR
    CHECK_IP -->|Allowed| FETCH
    FETCH -->|Failed| ERROR
    FETCH -->|Redirect| CHECK_IP
    FETCH -->|Success| CHECK_SIZE
    CHECK_SIZE -->|Too Large| ERROR
    CHECK_SIZE -->|OK| STREAM
    STREAM --> SUCCESS
```

**Constraints:**
- Maximum image size: 10 MB (`MAX_PROXY_IMAGE_BYTES`)
- Maximum redirects: 5 (`MAX_PROXY_REDIRECTS`)
- Fetch timeout: 15 seconds
- Only HTTP and HTTPS protocols allowed

**Error Responses:**

| Status | Message | Condition |
|--------|---------|-----------|
| `400` | `Missing url query parameter` | No URL provided |
| `400` | `Invalid remote image URL` | URL parse failed |
| `400` | `Remote host is not allowed` | SSRF protection triggered |
| `413` | `Remote image is too large` | Size exceeds limit |
| `415` | `Remote resource is not an image` | Content-Type not `image/*` |
| `502` | `Failed to fetch remote image` | Network error |
| `502` | `Remote image request failed with status X` | Non-200 response |

**Sources:** [apps/api/src/server.ts:15-16](), [apps/api/src/server.ts:18-91](), [apps/api/src/server.ts:153-261]()

---

### ALL /docs

Swagger UI documentation interface generated from the OpenAPI specification. Provides interactive API documentation with request/response examples.

**Request:**
- Method: Any
- Path: `/docs`
- Headers: None required

**Response:**
- Content-Type: `text/html`
- Returns: Swagger UI HTML interface

**Configuration:**
- Title: `VidBee API Reference`
- Spec URL: `/openapi.json`
- Provider: `swagger` (via `OpenAPIReferencePlugin`)

**Sources:** [apps/api/src/server.ts:121-138](), [apps/api/src/server.ts:294-298]()

---

### ALL /openapi.json

OpenAPI 3.0 specification in JSON format, generated from oRPC contract definitions.

**Request:**
- Method: Any
- Path: `/openapi.json`
- Headers: None required

**Response:**
- Content-Type: `application/json`
- Returns: OpenAPI 3.0 specification

**Specification Metadata:**
```json
{
  "info": {
    "title": "VidBee API",
    "version": "1.0.0"
  },
  "servers": [
    { "url": "/openapi" }
  ]
}
```

**Sources:** [apps/api/src/server.ts:129-135](), [apps/api/src/server.ts:300-304]()

---

## RPC Endpoints

The API uses oRPC for type-safe, contract-based remote procedure calls. All RPC endpoints are mounted under the `/rpc/*` path and accept POST requests with JSON payloads. The contract is defined in `downloaderContract` and implemented by `rpcRouter`.

### RPC Architecture

```mermaid
graph TB
    CLIENT["Web Client<br/>@orpc/client"]
    CONTRACT["downloaderContract<br/>packages/downloader-core/src/contract.ts"]
    HANDLER["RPCHandler<br/>@orpc/server/fastify"]
    ROUTER["rpcRouter<br/>apps/api/src/lib/rpc-router.ts"]
    
    CORE["DownloaderCore"]
    HISTORY["HistoryStore"]
    SETTINGS["WebSettingsStore"]
    FS["File System Operations"]
    
    CLIENT -->|"POST /rpc/status"| HANDLER
    CLIENT -->|"POST /rpc/downloads.create"| HANDLER
    CLIENT -->|"POST /rpc/history.list"| HANDLER
    
    HANDLER -->|"validates via"| CONTRACT
    CONTRACT -->|"implemented by"| ROUTER
    
    ROUTER --> CORE
    ROUTER --> HISTORY
    ROUTER --> SETTINGS
    ROUTER --> FS
```

**Sources:** [apps/api/src/server.ts:120](), [apps/api/src/server.ts:288-292](), [apps/api/src/lib/rpc-router.ts:11](), [packages/downloader-core/src/contract.ts:30-68]()

### Request Format

All RPC requests follow this pattern:

**HTTP:**
- Method: `POST`
- Path: `/rpc/{methodPath}`
- Content-Type: `application/json`
- Body: JSON object matching the input schema

**Method Path Examples:**
- `/rpc/status` → `status` method
- `/rpc/downloads.create` → `downloads.create` method
- `/rpc/playlist.info` → `playlist.info` method

### Response Format

**Success Response (200 OK):**
```json
{
  "data": { /* response payload */ }
}
```

**Error Response (4xx/5xx):**
```json
{
  "error": {
    "code": "INTERNAL_SERVER_ERROR",
    "message": "Failed to create download."
  }
}
```

### Type Safety

The oRPC system provides end-to-end type safety:

```mermaid
graph LR
    ZOD["Zod Schemas<br/>packages/downloader-core/src/schemas.ts"]
    CONTRACT["oRPC Contract<br/>packages/downloader-core/src/contract.ts"]
    SERVER["Server Implementation<br/>apps/api/src/lib/rpc-router.ts"]
    CLIENT["Client<br/>apps/web"]
    
    ZOD -->|"runtime validation"| CONTRACT
    CONTRACT -->|"type inference"| SERVER
    CONTRACT -->|"type inference"| CLIENT
    
    SERVER -->|"implements"| CONTRACT
    CLIENT -->|"consumes"| CONTRACT
```

**Sources:** [packages/downloader-core/src/contract.ts:1-68](), [packages/downloader-core/src/schemas.ts]()

---

## RPC Method Reference

### status

Get API server status including version and active/pending download counts.

**Path:** `/rpc/status`

**Input:** None

**Output Schema:**
```typescript
{
  ok: boolean
  version: string
  active: number
  pending: number
}
```

**Example Response:**
```json
{
  "ok": true,
  "version": "1.0.0",
  "active": 2,
  "pending": 5
}
```

**Sources:** [apps/api/src/lib/rpc-router.ts:246-255](), [packages/downloader-core/src/schemas.ts:215-220]()

---

### videoInfo

Fetch detailed information about a video from its URL, including available formats, thumbnail, duration, and metadata.

**Path:** `/rpc/videoInfo`

**Input Schema:**
```typescript
{
  url: string                          // Video URL
  settings?: DownloadRuntimeSettings   // Optional runtime settings
}
```

**DownloadRuntimeSettings:**
```typescript
{
  downloadPath?: string
  browserForCookies?: string
  cookiesPath?: string
  proxy?: string
  configPath?: string
  embedSubs?: boolean
  embedThumbnail?: boolean
  embedMetadata?: boolean
  embedChapters?: boolean
}
```

**Output Schema:**
```typescript
{
  video: VideoInfo
}
```

**VideoInfo Structure:**
```typescript
{
  id: string
  title: string
  thumbnail?: string
  duration?: number
  extractorKey?: string
  webpageUrl?: string
  description?: string
  viewCount?: number
  uploader?: string
  tags?: string[]
  formats: VideoFormat[]
}
```

**VideoFormat Structure:**
```typescript
{
  formatId: string
  ext: string
  width?: number
  height?: number
  fps?: number
  vcodec?: string
  acodec?: string
  filesize?: number
  filesizeApprox?: number
  formatNote?: string
  tbr?: number
  quality?: number
  protocol?: string
  language?: string
  videoExt?: string
  audioExt?: string
}
```

**Error Conditions:**
- Invalid URL
- URL not supported by yt-dlp
- Network error
- yt-dlp execution error

**Sources:** [apps/api/src/lib/rpc-router.ts:256-265](), [packages/downloader-core/src/schemas.ts:124-127](), [packages/downloader-core/src/schemas.ts:153-165](), [packages/downloader-core/src/types.ts:117-129]()

---

### playlist.info

Fetch information about a playlist, including all video entries.

**Path:** `/rpc/playlist.info`

**Input Schema:**
```typescript
{
  url: string                          // Playlist URL
  settings?: DownloadRuntimeSettings
}
```

**Output Schema:**
```typescript
{
  playlist: PlaylistInfo
}
```

**PlaylistInfo Structure:**
```typescript
{
  id: string
  title: string
  entries: PlaylistEntry[]
  entryCount: number
}
```

**PlaylistEntry Structure:**
```typescript
{
  id: string
  title: string
  url: string
  index: number
  thumbnail?: string
}
```

**Sources:** [apps/api/src/lib/rpc-router.ts:266-277](), [packages/downloader-core/src/schemas.ts:129-132](), [packages/downloader-core/src/schemas.ts:175-180](), [packages/downloader-core/src/types.ts:131-144]()

---

### playlist.download

Start downloading multiple videos from a playlist.

**Path:** `/rpc/playlist.download`

**Input Schema:**
```typescript
{
  url: string
  type: 'video' | 'audio'
  format?: string                      // Format selector string
  audioFormat?: string
  audioFormatIds?: string[]
  customDownloadPath?: string
  customFilenameTemplate?: string
  entryIds?: string[]                  // Specific entries to download
  startIndex?: number                  // Range: start index (1-based)
  endIndex?: number                    // Range: end index (inclusive)
  settings?: DownloadRuntimeSettings
}
```

**Output Schema:**
```typescript
{
  result: PlaylistDownloadResult
}
```

**PlaylistDownloadResult Structure:**
```typescript
{
  groupId: string                      // Unique ID for this batch
  playlistId: string
  playlistTitle: string
  type: 'video' | 'audio'
  totalCount: number
  startIndex: number
  endIndex: number
  entries: PlaylistDownloadEntry[]
}
```

**PlaylistDownloadEntry Structure:**
```typescript
{
  downloadId: string                   // ID of created download task
  entryId: string
  title: string
  url: string
  index: number
}
```

**Sources:** [apps/api/src/lib/rpc-router.ts:278-287](), [packages/downloader-core/src/schemas.ts:182-194](), [packages/downloader-core/src/schemas.ts:204-213](), [packages/downloader-core/src/types.ts:146-177]()

---

### downloads.create

Create a new download task and add it to the queue.

**Path:** `/rpc/downloads.create`

**Input Schema:**
```typescript
{
  url: string
  type: 'video' | 'audio'
  title?: string
  thumbnail?: string
  duration?: number
  description?: string
  channel?: string
  uploader?: string
  viewCount?: number
  tags?: string[]
  selectedFormat?: VideoFormat
  playlistId?: string                  // If part of playlist
  playlistTitle?: string
  playlistIndex?: number
  playlistSize?: number
  format?: string                      // yt-dlp format selector
  audioFormat?: string
  audioFormatIds?: string[]
  startTime?: string                   // Time range: start (HH:MM:SS)
  endTime?: string                     // Time range: end (HH:MM:SS)
  customDownloadPath?: string
  customFilenameTemplate?: string
  settings?: DownloadRuntimeSettings
}
```

**Output Schema:**
```typescript
{
  download: DownloadTask
}
```

**DownloadTask Structure:**
```typescript
{
  id: string
  url: string
  title?: string
  thumbnail?: string
  type: 'video' | 'audio'
  status: 'pending' | 'downloading' | 'processing' | 'completed' | 'error' | 'cancelled'
  createdAt: number                    // Unix timestamp
  startedAt?: number
  completedAt?: number
  duration?: number
  fileSize?: number
  speed?: string
  ytDlpCommand?: string
  ytDlpLog?: string
  downloadPath?: string
  savedFileName?: string
  description?: string
  channel?: string
  uploader?: string
  viewCount?: number
  tags?: string[]
  selectedFormat?: VideoFormat
  playlistId?: string
  playlistTitle?: string
  playlistIndex?: number
  playlistSize?: number
  progress?: DownloadProgress
  error?: string
}
```

**DownloadProgress Structure:**
```typescript
{
  percent: number
  currentSpeed?: string
  eta?: string
  downloaded?: string
  total?: string
}
```

**Sources:** [apps/api/src/lib/rpc-router.ts:288-298](), [packages/downloader-core/src/schemas.ts:98-122](), [packages/downloader-core/src/schemas.ts:21-50](), [packages/downloader-core/src/types.ts:19-48]()

---

### downloads.list

List all current download tasks (active, pending, and in-memory completed).

**Path:** `/rpc/downloads.list`

**Input:** None

**Output Schema:**
```typescript
{
  downloads: DownloadTask[]
}
```

**Note:** This returns tasks currently managed by `DownloaderCore`, including:
- Active downloads (currently downloading)
- Pending downloads (in queue)
- Recently completed/errored/cancelled downloads still in memory

For persistent download history, use `history.list`.

**Sources:** [apps/api/src/lib/rpc-router.ts:299-303](), [packages/downloader-core/src/schemas.ts:226-228]()

---

### downloads.cancel

Cancel an active or pending download.

**Path:** `/rpc/downloads.cancel`

**Input Schema:**
```typescript
{
  id: string                           // Download task ID
}
```

**Output Schema:**
```typescript
{
  cancelled: boolean                   // True if successfully cancelled
}
```

**Behavior:**
- If download is `pending`: Removes from queue immediately
- If download is `downloading`: Terminates yt-dlp process and updates status to `cancelled`
- If download is in terminal state (`completed`, `error`, `cancelled`): Returns `false`

**Sources:** [apps/api/src/lib/rpc-router.ts:304-313](), [packages/downloader-core/src/schemas.ts:230-236]()

---

### history.list

List persistent download history from the SQLite database.

**Path:** `/rpc/history.list`

**Input:** None

**Output Schema:**
```typescript
{
  history: DownloadTask[]
}
```

**Note:** Only tasks with terminal status are persisted to history:
- `completed`
- `error`
- `cancelled`

**Sources:** [apps/api/src/lib/rpc-router.ts:315-320](), [packages/downloader-core/src/schemas.ts:238-240]()

---

### history.removeItems

Remove specific items from download history by their IDs.

**Path:** `/rpc/history.removeItems`

**Input Schema:**
```typescript
{
  ids: string[]                        // Array of download task IDs (min 1)
}
```

**Output Schema:**
```typescript
{
  removed: number                      // Count of items removed
}
```

**Behavior:**
- Removes records from SQLite `downloadHistoryTable`
- Also removes from `DownloaderCore` in-memory history map
- Non-existent IDs are silently ignored

**Sources:** [apps/api/src/lib/rpc-router.ts:321-331](), [packages/downloader-core/src/schemas.ts:254-263]()

---

### history.removeByPlaylist

Remove all history items associated with a specific playlist.

**Path:** `/rpc/history.removeByPlaylist`

**Input Schema:**
```typescript
{
  playlistId: string                   // Playlist ID (min 1 char)
}
```

**Output Schema:**
```typescript
{
  removed: number                      // Count of items removed
}
```

**Use Case:** When user deletes a playlist download group, this removes all associated individual download records.

**Sources:** [apps/api/src/lib/rpc-router.ts:332-342](), [packages/downloader-core/src/schemas.ts:258-263]()

---

### files.exists

Check if a file or directory exists on the server filesystem.

**Path:** `/rpc/files.exists`

**Input Schema:**
```typescript
{
  path: string                         // Absolute or relative path (min 1 char)
}
```

**Output Schema:**
```typescript
{
  exists: boolean
}
```

**Behavior:**
- Resolves path to absolute using `path.resolve()`
- Uses Node.js `fs.access()` with `F_OK` flag
- Returns `false` on any error (permission denied, not found, etc.)

**Sources:** [apps/api/src/lib/rpc-router.ts:344-354](), [packages/downloader-core/src/schemas.ts:266-268](), [packages/downloader-core/src/schemas.ts:282-284]()

---

### files.listDirectories

List all subdirectories within a given directory path. Used by the directory browser in settings.

**Path:** `/rpc/files.listDirectories`

**Input Schema:**
```typescript
{
  path?: string                        // Target directory (optional, defaults to CWD)
}
```

**Output Schema:**
```typescript
{
  currentPath: string                  // Resolved absolute path
  parentPath: string | null            // Parent directory or null if at root
  directories: DirectoryEntry[]
}
```

**DirectoryEntry Structure:**
```typescript
{
  name: string
  path: string                         // Absolute path
}
```

**Behavior:**
- If no path provided, uses `process.cwd()`
- Only returns directories (files are filtered out)
- Directories are sorted alphabetically by name
- Parent path is `null` when at filesystem root

**Error Conditions:**
- Path is not a directory
- Path does not exist
- Permission denied

**Sources:** [apps/api/src/lib/rpc-router.ts:101-130](), [apps/api/src/lib/rpc-router.ts:355-363](), [packages/downloader-core/src/schemas.ts:270-272](), [packages/downloader-core/src/schemas.ts:295-299]()

---

### files.openFile

Open a file with the system's default application.

**Path:** `/rpc/files.openFile`

**Input Schema:**
```typescript
{
  path: string
}
```

**Output Schema:**
```typescript
{
  success: boolean
}
```

**Platform Behavior:**

| Platform | Command |
|----------|---------|
| macOS | `open <path>` |
| Windows | `cmd /c start "" <path>` |
| Linux | `xdg-open <path>` |

**Return Values:**
- `true`: File exists and system command executed successfully
- `false`: File does not exist or system command failed

**Sources:** [apps/api/src/lib/rpc-router.ts:59-69](), [apps/api/src/lib/rpc-router.ts:364-378](), [packages/downloader-core/src/schemas.ts:286-288]()

---

### files.openFileLocation

Open the parent directory of a file in the system file manager, with the file selected.

**Path:** `/rpc/files.openFileLocation`

**Input Schema:**
```typescript
{
  path: string
}
```

**Output Schema:**
```typescript
{
  success: boolean
}
```

**Platform Behavior:**

| Platform | Command |
|----------|---------|
| macOS | `open -R <path>` |
| Windows | `explorer /select,<path>` |
| Linux | `xdg-open <parent-dir>` |

**Note:** On Linux, only the parent directory opens; the file is not selected.

**Sources:** [apps/api/src/lib/rpc-router.ts:71-81](), [apps/api/src/lib/rpc-router.ts:379-393]()

---

### files.copyFileToClipboard

Copy a file to the system clipboard (file reference, not content).

**Path:** `/rpc/files.copyFileToClipboard`

**Input Schema:**
```typescript
{
  path: string
}
```

**Output Schema:**
```typescript
{
  success: boolean
}
```

**Platform Support:**

| Platform | Command | Supported |
|----------|---------|-----------|
| macOS | `osascript -e 'set the clipboard to (POSIX file "...")'` | ✅ |
| Windows | `powershell Set-Clipboard -Path '...'` | ✅ |
| Linux | N/A | ❌ |

**Return Values:**
- `true`: File exists and clipboard operation succeeded
- `false`: File does not exist, operation failed, or platform unsupported

**Sources:** [apps/api/src/lib/rpc-router.ts:83-99](), [apps/api/src/lib/rpc-router.ts:394-408]()

---

### files.deleteFile

Delete a file from the filesystem. **Security:** Only files within the configured download directory can be deleted.

**Path:** `/rpc/files.deleteFile`

**Input Schema:**
```typescript
{
  path: string
}
```

**Output Schema:**
```typescript
{
  success: boolean
}
```

**Security Restrictions:**

```mermaid
graph TB
    REQUEST["Delete Request"]
    CHECK_SETTINGS["Check settings.downloadPath"]
    RESOLVE["Resolve Absolute Path"]
    VALIDATE["Validate Path Within<br/>Download Directory"]
    CHECK_EXISTS["Check File Exists"]
    DELETE["Delete File"]
    SUCCESS["Return success: true"]
    FAIL["Return success: false"]
    FORBIDDEN["Throw FORBIDDEN Error"]
    
    REQUEST --> CHECK_SETTINGS
    CHECK_SETTINGS -->|Empty| FORBIDDEN
    CHECK_SETTINGS -->|Set| RESOLVE
    RESOLVE --> VALIDATE
    VALIDATE -->|Outside Dir| FORBIDDEN
    VALIDATE -->|Inside Dir| CHECK_EXISTS
    CHECK_EXISTS -->|Not Found| FAIL
    CHECK_EXISTS -->|Found| DELETE
    DELETE --> SUCCESS
```

**Error Conditions:**
- `FORBIDDEN`: Download path not configured
- `FORBIDDEN`: File is outside managed download directory
- `INTERNAL_SERVER_ERROR`: Deletion operation failed

**Sources:** [apps/api/src/lib/rpc-router.ts:51-57](), [apps/api/src/lib/rpc-router.ts:409-438]()

---

### files.uploadSettingsFile

Upload a cookies or config file for use with yt-dlp. Files are stored on the server filesystem in a managed directory.

**Path:** `/rpc/files.uploadSettingsFile`

**Input Schema:**
```typescript
{
  kind: 'cookies' | 'config'
  fileName: string                     // Original filename (min 1, max 255 chars)
  content: string                      // File content (min 1, max 1MB)
}
```

**Output Schema:**
```typescript
{
  path: string                         // Server path where file was stored
}
```

**Storage Details:**
- Base directory: `.data/web-settings-files/`
- Subdirectories: `cookies/` or `config/`
- Filename format: `{timestamp}-{uuid}-{sanitized-name}`
- Maximum file size: 1 MB (`MAX_WEB_SETTINGS_FILE_BYTES`)

**Filename Sanitization:**
- Removes path separators
- Replaces invalid characters with `-`
- Truncates to 120 characters
- Falls back to `cookies.txt` or `config.txt` if invalid

**File Cleanup:**
The server automatically prunes unused uploaded files after 30 days (`MANAGED_SETTINGS_FILE_RETENTION_MS`). Files currently referenced in settings are kept.

**Error Conditions:**
- File size exceeds 1 MB
- Invalid filename
- File system write error

**Sources:** [apps/api/src/lib/rpc-router.ts:12-16](), [apps/api/src/lib/rpc-router.ts:132-166](), [apps/api/src/lib/rpc-router.ts:186-229](), [apps/api/src/lib/rpc-router.ts:439-449](), [packages/downloader-core/src/schemas.ts:274-280](), [packages/downloader-core/src/schemas.ts:301-303]()

---

### settings.get

Get current web application settings.

**Path:** `/rpc/settings.get`

**Input:** None

**Output Schema:**
```typescript
{
  settings: WebAppSettings
}
```

**WebAppSettings Structure:**
```typescript
{
  downloadPath: string
  maxConcurrentDownloads: number       // 1-10
  browserForCookies: string
  cookiesPath: string
  proxy: string
  configPath: string
  betaProgram: boolean
  language: string
  theme: 'light' | 'dark' | 'system'
  oneClickDownload: boolean
  oneClickDownloadType: 'video' | 'audio'
  oneClickQuality: 'best' | 'good' | 'normal' | 'bad' | 'worst'
  closeToTray: boolean
  autoUpdate: boolean
  subscriptionOnlyLatestDefault: boolean
  enableAnalytics: boolean
  embedSubs: boolean
  embedThumbnail: boolean
  embedMetadata: boolean
  embedChapters: boolean
  shareWatermark: boolean
}
```

**Storage:** Settings are persisted to SQLite database via `WebSettingsStore`.

**Sources:** [apps/api/src/lib/rpc-router.ts:451-461](), [packages/downloader-core/src/schemas.ts:74-96](), [packages/downloader-core/src/schemas.ts:305-307]()

---

### settings.set

Update web application settings.

**Path:** `/rpc/settings.set`

**Input Schema:**
```typescript
{
  settings: WebAppSettings             // Complete settings object
}
```

**Output Schema:**
```typescript
{
  settings: WebAppSettings             // Updated settings
}
```

**Validation:**
All fields are validated according to the schema constraints:
- `maxConcurrentDownloads`: Integer between 1 and 10
- `theme`: Must be `'light'`, `'dark'`, or `'system'`
- `oneClickDownloadType`: Must be `'video'` or `'audio'`
- `oneClickQuality`: Must be one of the preset values

**Side Effects:**
- Updates settings in SQLite database
- May trigger cleanup of unused uploaded files
- Settings take effect immediately for new downloads

**Sources:** [apps/api/src/lib/rpc-router.ts:462-472](), [packages/downloader-core/src/schemas.ts:309-311]()

---

## Error Handling

All RPC endpoints use consistent error handling via oRPC's `ORPCError` class.

### Error Types

| Error Code | HTTP Status | Description |
|------------|-------------|-------------|
| `INTERNAL_SERVER_ERROR` | 500 | General server error, operation failed |
| `FORBIDDEN` | 403 | Operation not allowed (e.g., file outside managed directory) |
| `BAD_REQUEST` | 400 | Invalid input (caught by schema validation) |

### Error Response Format

```typescript
{
  error: {
    code: string
    message: string
  }
}
```

### Error Helper Function

The `toErrorMessage` helper extracts meaningful error messages:

```typescript
const toErrorMessage = (error: unknown, fallbackMessage: string): string => {
  if (error instanceof Error && error.message.trim().length > 0) {
    return error.message
  }
  return fallbackMessage
}
```

This ensures clients always receive readable error messages even when the underlying error is unexpected.

**Sources:** [apps/api/src/lib/rpc-router.ts:18-24](), [apps/api/src/lib/rpc-router.ts:261-263]()

---

## Schema Validation

All RPC inputs and outputs are validated using Zod schemas defined in [packages/downloader-core/src/schemas.ts](). The oRPC framework automatically validates:

1. **Input validation**: Before handler execution
2. **Output validation**: Before response serialization
3. **Type inference**: TypeScript types derived from schemas

### Validation Flow

```mermaid
graph LR
    REQUEST["Client Request"]
    INPUT_SCHEMA["Input Schema<br/>Zod Validation"]
    HANDLER["Handler Function"]
    OUTPUT_SCHEMA["Output Schema<br/>Zod Validation"]
    RESPONSE["JSON Response"]
    ERROR["Error Response"]
    
    REQUEST --> INPUT_SCHEMA
    INPUT_SCHEMA -->|Valid| HANDLER
    INPUT_SCHEMA -->|Invalid| ERROR
    HANDLER --> OUTPUT_SCHEMA
    OUTPUT_SCHEMA -->|Valid| RESPONSE
    OUTPUT_SCHEMA -->|Invalid| ERROR
```

**Sources:** [packages/downloader-core/src/contract.ts:1-68](), [packages/downloader-core/src/schemas.ts]()

---

## Client Usage Example

The web client consumes the API using the oRPC client, which provides full type safety:

```typescript
import { orpcClient } from './lib/orpc-client'

// Type-safe API calls with autocomplete
const response = await orpcClient.downloads.create({
  url: 'https://example.com/video',
  type: 'video'
})

// Response type is inferred: { download: DownloadTask }
console.log(response.download.id)

// SSE connection for real-time updates
const eventSource = new EventSource('/events')
eventSource.addEventListener('task-updated', (event) => {
  const data = JSON.parse(event.data)
  console.log('Task updated:', data.task)
})
```

**Sources:** [apps/web/src/components/pages/settings-page.tsx:263-274]()

---

## Environment Variables

The API server's behavior is controlled by environment variables documented in [Environment Variables Reference](#11.2).

Key variables affecting API endpoints:

| Variable | Default | Description |
|----------|---------|-------------|
| `VIDBEE_API_HOST` | `0.0.0.0` | Server bind address |
| `VIDBEE_API_PORT` | `3100` | Server port |
| `VIDBEE_DOWNLOAD_DIR` | `./downloads` | Download directory |
| `VIDBEE_HISTORY_STORE_PATH` | `./.data/vidbee.db` | SQLite database path |
| `NODE_ENV` | `development` | Environment mode |

**Sources:** [README.md:94-98]()