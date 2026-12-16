<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 1 VidBee Overview · fetched 2026-11-17 -->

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

