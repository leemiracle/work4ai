# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)
- [docs/en/desktop/01-desktop-app.md](docs/en/desktop/01-desktop-app.md)
- [docs/zh-cn/install/01-install.md](docs/zh-cn/install/01-install.md)
- [server/src/app.ts](server/src/app.ts)

</details>



FreeLLMAPI is a high-level LLM gateway designed to aggregate the free tiers of multiple AI providers into a single, OpenAI-compatible endpoint. It supports **34 providers** and **635 free model endpoints**, providing a combined inference capacity of approximately **7.4 billion tokens per month** [README.md:5-7](). 

The system handles the operational complexity of managing disparate provider SDKs, rate limit ledgers, and shifting model catalogs by offering a transparent routing layer that manages automatic fallbacks, cryptographic key protection, and dynamic model discovery [README.md:60-65]().

---

## System Architecture

The codebase is structured as a monorepo containing server, client dashboard, CLI, and shared packages. The Express backend orchestrated via `createApp` [server/src/app.ts:96-104]() acts as the central orchestrator, bridging inbound client protocols to backend provider adapters via an intelligent routing engine.

### High-Level Component Relationship

```mermaid
graph TD
    subgraph "ClientSpace"
        UserClient["UserClient"] -- "OpenAI API (/v1)" --> proxyRouter["proxyRouter<br/>(server/src/routes/proxy.ts)"]
        WebBrowser["WebBrowser"] -- "Admin UI (/api)" --> ReactDashboard["ReactDashboard<br/>(client/src/App.tsx)"]
        MCPClient["MCPClient"] -- "JSON-RPC (/mcp)" --> mcpRouter["mcpRouter<br/>(server/src/routes/mcp.ts)"]
        AnthropicClient["AnthropicClient"] -- "Messages API (/v1/messages)" --> anthropicRouter["anthropicRouter<br/>(server/src/routes/anthropic.ts)"]
        OllamaClient["OllamaClient"] -- "Ollama API (/api/*)" --> ollamaRouter["ollamaRouter<br/>(server/src/routes/ollama.ts)"]
    end

    subgraph "ServerSpace"
        ReactDashboard -- "Authenticated API Calls" --> AdminRoutes["keysRouter<br/>(server/src/routes/keys.ts)"]
        proxyRouter -- "routeRequest()" --> RoutingEngine["RoutingEngine<br/>(server/src/services/router.ts)"]
        anthropicRouter -- "runInboundChat()" --> RoutingEngine
        ollamaRouter -- "runInboundChat()" --> RoutingEngine
        AdminRoutes -- "CRUD Operations" --> DatabaseSQLite["initDb()<br/>(server/src/db/index.ts)"]
        RoutingEngine -- "Query Model/Key" --> DatabaseSQLite
        RoutingEngine -- "Call Provider" --> ProviderRegistry["resolveProvider()<br/>(server/src/providers/index.ts)"]
    end

    subgraph "ExternalLLMSpace"
        ProviderRegistry -- "HTTPS" --> GoogleProvider["GoogleProvider"]
        ProviderRegistry -- "HTTPS" --> OpenAICompatProvider["OpenAICompatProvider"]
        ProviderRegistry -- "HTTPS" --> CustomEndpoints["CustomEndpoints<br/>(llama.cpp, vLLM)"]
    end

    DatabaseSQLite -- "Read/Write" --> DiskStorage["DiskStorage"]
```
Sources: [server/src/app.ts:7-33](), [server/src/app.ts:98-108](), [server/src/db/index.ts:1-10]()

---

## Key Capabilities

* **OpenAI Compatibility**: Exposes standard `/v1/chat/completions` and `/v1/models` endpoints handled by `proxyRouter` [README.md:62-63](), [server/src/app.ts:12-12]() compatible with any official OpenAI client library.
* **Multi-Protocol Emulation**: Implements shims for the **Anthropic Messages API** (`/v1/messages`) via `anthropicRouter` [server/src/app.ts:14-14](), **Ollama** (`/api/*`) via `ollamaRouter` [server/src/app.ts:32-32](), **Gemini** (`/v1beta`) via `geminiRouter` [server/src/app.ts:31-31](), and the **Model Context Protocol** (`/mcp`) via `mcpRouter` [server/src/app.ts:29-29]().
* **Intelligent Routing & Fallbacks**: Automatically selects optimal models based on profiles and strategies, executing serial retries across fallback chains when rate limits occur [README.md:7]().
* **Encrypted Key Management**: Securely stores provider API keys using AES-256-GCM encryption [.env.example:1-7]().
* **Live Catalog Sync**: Periodically pulls a signed model catalog feed via `startCatalogSync` [desktop/src/server-host.ts:37-37]() to keep model lists and quotas updated.
* **Multi-Modal Support**: Routes chat, embeddings, image generation, video generation, and audio transcripts via `embeddingsRouter` and `mediaRouter` [server/src/app.ts:17-18]().

Sources: [README.md:5-65](), [.env.example:1-7](), [server/src/app.ts:1-45]()

---

## Major Subsystems

### Server Architecture
The backend Express application instantiated via `createApp` [server/src/app.ts:96-104]() manages security middleware (`helmet`, `cors`, `createProxyRateLimiter`) [server/src/app.ts:36-36](), [server/src/app.ts:127-135](), database initializations `initDb` [desktop/src/server-host.ts:37-37](), and background maintenance workers like `startHealthChecker` [desktop/src/server-host.ts:37-37](). 

Sources: [server/src/app.ts:96-110](), [desktop/src/server-host.ts:30-40]()

### Routing Engine
Intersects incoming proxy calls via `proxyRouter` [server/src/app.ts:12-12](), executing the core request dispatcher and managing sliding-window rate limit ledgers, cooldown tiers, and error classification loops.

Sources: [server/src/app.ts:12-12]()

### Provider Adapters
Leverages a provider registry pattern via `resolveProvider` to normalize platform-specific wire formats into internal chat message structures.

### Provider Class Hierarchy
```mermaid
classDiagram
    class BaseProvider {
        <<abstract>>
        +platform: string
        +chatCompletion(key, messages, model, options)
        +validateKey(key)
    }
    class OpenAICompatProvider {
        +executeRequest()
        +toolCallRescue()
    }
    class GoogleProvider {
        +toGeminiContents()
        +sanitizeForGemini()
        +google_search_grounding
    }
    class ProviderRegistry {
        +register(provider)
        +getProvider(platform)
        +resolveProvider(model)
    }

    BaseProvider <|-- OpenAICompatProvider
    BaseProvider <|-- GoogleProvider
    ProviderRegistry o-- BaseProvider
```
Sources: [README.md:70-101](), [.env.example:108-117]()

### React Dashboard
A Single Page Application (SPA) built with React and Tailwind CSS providing KPI summaries, key management, fallback chain reordering, and an interactive playground.

Sources: [README.md:28-28]()

---

## Deployment & Client Integration

FreeLLMAPI supports multiple runtime configurations and integration surfaces across distinct subsystems:

* **Getting Started & Deployment**: How to install, configure, and run FreeLLMAPI — Docker, desktop Electron app, bare-metal Node.js. Environment variables, first-run setup, declarative config interface. For details, see [Getting Started & Deployment](#1.1).
* **Desktop Application (Electron)**: The Electron menu-bar wrapper: tray popover, IPC bridge, LAN access toggle, theme/locale mirroring, and how it embeds the server and React dashboard. For details, see [Desktop Application (Electron)](#1.2).
* **CLI & Coding Agent Setup**: The `npx freellmapi` CLI: commands for auto-configuring coding agents, `--dry-run` diffs, non-destructive config merging, backups, and launch credential injection. Covers supported agents and wire formats. For details, see [CLI & Coding Agent Setup](#1.3).

Sources: [README.md:20-35](), [desktop/src/server-host.ts:30-54](), [docs/en/install/01-install.md:1-16]()

---

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [docker/README.md](docker/README.md)
- [docs/README.md](docs/README.md)
- [docs/api.md](docs/api.md)
- [docs/en/install/01-install.md](docs/en/install/01-install.md)
- [docs/install.md](docs/install.md)
- [server/src/__tests__/db/init-db-options.test.ts](server/src/__tests__/db/init-db-options.test.ts)
- [server/src/__tests__/lib/client-context.test.ts](server/src/__tests__/lib/client-context.test.ts)
- [server/src/__tests__/lib/config.test.ts](server/src/__tests__/lib/config.test.ts)
- [server/src/__tests__/lib/process-safety-net.test.ts](server/src/__tests__/lib/process-safety-net.test.ts)
- [server/src/__tests__/routes/fallback-detail-header.test.ts](server/src/__tests__/routes/fallback-detail-header.test.ts)
- [server/src/__tests__/services/catalog-sync.test.ts](server/src/__tests__/services/catalog-sync.test.ts)
- [server/src/__tests__/services/declarative-config.test.ts](server/src/__tests__/services/declarative-config.test.ts)
- [server/src/lib/client-context.ts](server/src/lib/client-context.ts)
- [server/src/lib/config.ts](server/src/lib/config.ts)
- [server/src/lib/process-safety-net.ts](server/src/lib/process-safety-net.ts)
- [server/src/routes/premium.ts](server/src/routes/premium.ts)
- [server/src/services/catalog-sync.ts](server/src/services/catalog-sync.ts)
- [server/src/services/declarative-config.ts](server/src/services/declarative-config.ts)

</details>



## Purpose & Scope
This page details how to install, configure, and run FreeLLMAPI across containerized (Docker), bare-metal Node.js, and desktop environments. It covers runtime configuration loading via `loadConfig()` [server/src/lib/config.ts:70-93](), environment variables and encryption requirements, the declarative configuration interface (`applyDeclarativeConfig()`) [server/src/services/declarative-config.ts:98-136](), and the first-run security boot sequence.

Sources: [docs/en/install/01-install.md:1-144]()

---

## Deployment Options & Topologies

FreeLLMAPI supports multiple deployment targets, requiring **Node.js >= 20.18.0** and **npm >= 10.0.0** for bare-metal executions [docs/en/install/01-install.md:85-88]().

### Docker Deployment
The containerized runtime bundles the Express server and the pre-built React dashboard into a single process exposed on port `3001`, persisting SQLite data within a named volume [docker/README.md:1-3](). Privilege separation and volume permission normalization are handled during container bootstrap [docs/en/install/01-install.md:1-144]().

### Bare-Metal Node.js Deployment
For local development or headless server nodes, dependencies are managed via npm workspaces [docs/en/install/01-install.md:85-108](). The process initializes by reading environment variables and running database migrations before binding to the network interface specified in `loadConfig()` [server/src/lib/config.ts:70-93]().

### Desktop Application (Electron)
The Electron desktop application bundles the FreeLLMAPI server and React dashboard. It provides a tray popover, IPC bridge for communication, LAN access toggle, and theme/locale mirroring. The desktop app is available as an `.exe` installer for Windows and other platform-specific packages from the GitHub Releases page [docs/en/install/01-install.md:28-29]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Deploy Docker Container"]
        B["Run Bare-Metal Node"]
        F["Install Desktop App"]
    end
    subgraph "CodeEntitySpace"
        C["docker-compose.yml"]
        G["npm run dev"]
        H["Electron Main Process"]
        D["loadConfig() server/src/lib/config.ts"]
        E["createApp() server/src/app.ts"]
    end
    A --> C
    C --> D
    C --> E
    B --> G
    G --> D
    G --> E
    F --> H
    H --> D
    H --> E

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Deployment pathways bridging infrastructure execution to server initialization code entities.*

Sources: [docs/en/install/01-install.md:1-144](), [docker/README.md:1-125](), [server/src/lib/config.ts:70-93]()

---

## Configuration & Environment Variables

Runtime configuration parameters are loaded and normalized by `loadConfig()`, returning a structured `Config` object [server/src/lib/config.ts:38-68]().

### Master Encryption Key
At-rest provider API keys and client credentials are encrypted using AES-256-GCM. The encryption key is sourced from `ENCRYPTION_KEY` or falls back to an auto-generated `.encryption-key` file stored with strict `0600` permissions next to the SQLite database [docs/en/install/01-install.md:109-114]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Read Environment Variables"]
        B["Resolve Encryption Key"]
    end
    subgraph "CodeEntitySpace"
        C["loadConfig() server/src/lib/config.ts"]
        D["parseTrustProxy() server/src/lib/config.ts"]
        E["parseRequestBodyLimitBytes() server/src/lib/config.ts"]
        F["ENCRYPTION_KEY (env var)"]
        G["crypto.randomBytes() (Node.js)"]
    end
    A --> C
    C --> D
    C --> E
    B --> F
    B --> G
    F -- "Explicitly set" --> C
    G -- "Auto-generated fallback" --> C

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Configuration parsing pipeline mapping environment properties to `loadConfig()` execution routines.*

### Core Environment Parameters

| Variable | Default | Purpose / Implementation |
| :--- | :--- | :--- |
| `PORT` | `3001` | Express server listener port [server/src/lib/config.ts:72]() |
| `HOST` | `::` | Dual-stack network interface binding [server/src/lib/config.ts:76]() |
| `ENCRYPTION_KEY` | Required in prod | AES-256-GCM master key [docs/en/install/01-install.md:48-49]() |
| `TRUST_PROXY` | `false` | Parsed by `parseTrustProxy()` for header handling [server/src/lib/config.ts:100-112]() |
| `REQUEST_BODY_LIMIT_MB` | `25` | Maximum JSON request payload for `/v1` and inference endpoints [server/src/lib/config.ts:20-36]() |
| `PROXY_RATE_LIMIT_RPM` | `120` | Sliding-window rate limit per client IP on proxy routes [server/src/lib/config.ts:1-28]() |
| `FREEAPI_DB_PATH` | `/app/server/data/freellmapi.db` | SQLite database file path [docker/README.md:79]() |
| `FREEAPI_CONFIG_PATH` | None | Path to a declarative JSON config file [docker/README.md:84]() |
| `FREEAPI_CONFIG_JSON` | None | Inline JSON config string (takes precedence over `FREEAPI_CONFIG_PATH`) [docker/README.md:85]()
| `CATALOG_BASE_URL` | `https://api.freellmapi.co` | Base URL for fetching the model catalog [server/src/services/catalog-sync.ts:69-70]() |
| `CATALOG_PUBKEY` | `PINNED_CATALOG_PUBKEY` | Ed25519 public key for catalog signature verification [server/src/services/catalog-sync.ts:72-75]() |

Sources: [server/src/lib/config.ts:1-121](), [docker/README.md:75-87](), [server/src/services/catalog-sync.ts:69-75]()

---

## Declarative Configuration Interface

FreeLLMAPI supports bootstrapping and updating configuration idempotently via JSON files or inline environment variables (`FREEAPI_CONFIG_PATH` or `FREEAPI_CONFIG_JSON`) [docker/README.md:84-85]().

The validation and persistence pipeline is governed by `applyDeclarativeConfig()` using the `declarativeConfigSchema` definition [server/src/services/declarative-config.ts:98-120](). It handles:
- Initial administrator account creation if no user accounts exist [server/src/services/declarative-config.ts:87-97]()
- Provider API key encryption and storage [server/src/services/declarative-config.ts:161-164]()
- Custom provider and model registrations [server/src/services/declarative-config.ts:49-77]()
- Fallback priority ordering and routing strategy adjustments [server/src/services/declarative-config.ts:79-117]()
- Premium license key activation [server/src/services/declarative-config.ts:102]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Provide JSON Config File"]
        B["Execute Startup Sync"]
    end
    subgraph "CodeEntitySpace"
        C["declarativeConfigSchema server/src/services/declarative-config.ts"]
        D["readConfigFromEnv() server/src/services/declarative-config.ts"]
        E["applyDeclarativeConfig() server/src/services/declarative-config.ts"]
        F["encryptedKey() server/src/services/declarative-config.ts"]
        G["syncCatalog() server/src/services/catalog-sync.ts"]
        H["createUser() server/src/services/auth.ts"]
        I["upsertModelOverrides() server/src/services/model-state.ts"]
        J["setRoutingStrategy() server/src/services/router.ts"]
    end
    A --> D
    D --> C
    C -- "Validated Config" --> E
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    B --> E

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
    style I fill:none,stroke:#333,stroke-width:2px
    style J fill:none,stroke:#333,stroke-width:2px
```
*Figure 3: Declarative configuration validation and application control flow.*

Sources: [server/src/services/declarative-config.ts:1-136](), [docker/README.md:73-116](), [server/src/__tests__/services/declarative-config.test.ts:32-58]()

---

## First-Run Setup & Security Boot Sequence

During a fresh installation where no user records exist in the database, the system allows the creation of the primary administrative account. When accessed via network interfaces other than loopback, initialization requires a one-time setup code printed in the server logs.

Declarative configuration containing an `admin` block can provision this initial account automatically before HTTP listeners start, immediately closing the unauthenticated setup window [server/src/services/declarative-config.ts:87-97](). The `adminSchema` defines the required `email` and `password` fields for this purpose [server/src/services/declarative-config.ts:93-96]().

Sources: [server/src/services/declarative-config.ts:87-97](), [server/src/services/declarative-config.ts:93-96]()

---

## Network Security & Reverse Proxy Settings

When operating behind a reverse proxy (such as Nginx, Caddy, or Cloudflare Tunnels), correct client IP resolution and secure header propagation are critical.
- `TRUST_PROXY` is evaluated by `parseTrustProxy()` to safely configure Express `trust proxy` settings based on explicit hop counts, boolean flags, or CIDR allowlists [server/src/lib/config.ts:100-112]().
- The `cspUpgradeInsecureRequests` setting provides a tri-state control over Content Security Policy header generation depending on TLS termination state [server/src/lib/config.ts:60-68]().

Sources: [server/src/lib/config.ts:60-121]()

---

# Page: Desktop Application (Electron)

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [desktop/README.md](desktop/README.md)
- [desktop/electron-builder.yml](desktop/electron-builder.yml)
- [desktop/package-lock.json](desktop/package-lock.json)
- [desktop/package.json](desktop/package.json)
- [desktop/scripts/merge-mac-update-metadata.mjs](desktop/scripts/merge-mac-update-metadata.mjs)
- [desktop/scripts/smoke-mac-package.mjs](desktop/scripts/smoke-mac-package.mjs)
- [desktop/src/__tests__/logger.test.ts](desktop/src/__tests__/logger.test.ts)
- [desktop/src/__tests__/merge-mac-update-metadata.test.ts](desktop/src/__tests__/merge-mac-update-metadata.test.ts)
- [desktop/src/__tests__/server-host-boot.test.ts](desktop/src/__tests__/server-host-boot.test.ts)
- [desktop/src/__tests__/tray-visibility.test.ts](desktop/src/__tests__/tray-visibility.test.ts)
- [desktop/src/config.ts](desktop/src/config.ts)
- [desktop/src/i18n.ts](desktop/src/i18n.ts)
- [desktop/src/logger.ts](desktop/src/logger.ts)
- [desktop/src/main.ts](desktop/src/main.ts)
- [desktop/src/server-host.ts](desktop/src/server-host.ts)
- [desktop/src/tray-visibility.ts](desktop/src/tray-visibility.ts)
- [desktop/src/tray.ts](desktop/src/tray.ts)
- [package.json](package.json)
- [server/src/db/migrations/20260903_000002_response_cache.ts](server/src/db/migrations/20260903_000002_response_cache.ts)

</details>



The FreeLLMAPI Desktop application is a lean, menu-bar-centric wrapper designed to host the entire LLM routing stack locally. It encapsulates the Node.js Express server, the SQLite database, and the React dashboard into a single executable, providing a "Control Center" experience via a tray popover and a native-feeling management interface (`desktop/README.md:1-7()`, `desktop/src/main.ts:19-20()`).

Sources: `[desktop/src/main.ts:19-20]`, `[desktop/README.md:1-7]()`

---

## System Architecture & Process Roles

The desktop application operates as a multi-process system where Electron's Main process manages the lifecycle of an embedded Express server and system UI chrome.

- **Main Process (`src/main.ts`)**: Orchestrates the application lifecycle, enforces single-instance locks (`app.requestSingleInstanceLock()` [desktop/src/main.ts:22]()), initializes the file logger (`installFileLogger()` [desktop/src/main.ts:28]()), starts the background Express server (`startServer()` [desktop/src/main.ts:4]()), and manages system tray and window integrations [desktop/src/main.ts:16-54]().
- **Server (Embedded)**: A bundled ESM module (`server.mjs`) running within the Main process context, mirroring the startup sequence of the standalone server [desktop/src/main.ts:4](), `[desktop/src/server-host.ts:54-128]()`.
- **Dashboard Window (`src/window.ts`)**: A standard Electron browser window that loads the React SPA from the local Express server [desktop/src/main.ts:9](). It uses a specialized session token seeded via process arguments to authenticate without manual login.
- **Popover Renderer (`src/popover.ts`)**: A specialized `file://` based window with a vibrant, transparent background that provides quick stats and controls directly from the tray [desktop/src/main.ts:105-122]().

Sources: `[desktop/src/main.ts:16-54]`, `[desktop/src/server-host.ts:54-128]`, `[desktop/README.md:1-7]()`

---

## Data Flow & IPC Bridge

The application uses an IPC (Inter-Process Communication) bridge to synchronize state between the React dashboard, the native tray, and the popover.

| Channel | Direction | Purpose | Code Reference |
| :--- | :--- | :--- | :--- |
| `freeapi:snapshot` | Popover → Main | Fetches 24h stats, request counts, tokens, last model, version, theme, and localized strings | `[desktop/src/main.ts:105-122]()` |
| `freeapi:theme-changed` | Dashboard → Main | Mirrors the React-selected theme (`dark`/`light`/`system`) to native vibrancy and `nativeTheme.themeSource` | `[desktop/src/main.ts:123-139]()` |
| `freeapi:locale-changed` | Dashboard → Main | Mirrors UI language changes to update the tray menu and popover bundle | `[desktop/src/main.ts:140-149]()` |
| `freeapi:open-dashboard` | Popover → Main | Triggers the creation or focusing of the main dashboard window | `[desktop/src/main.ts:150]()` |

Sources: `[desktop/src/main.ts:105-150]()`

---

## Configuration & Embedded Server Lifecycle

Configuration state is managed persistently via JSON in the user data directory using `loadConfig()` and `saveConfig()` [desktop/src/config.ts:28-43]().

### Desktop Configuration Parameters
- `port`: The listening port (default: `31415`) [desktop/src/main.ts:14]()
- `theme`: UI theme choice (`'dark' | 'light' | 'system'`) [desktop/src/config.ts:7]()
- `locale`: BCP-47 locale mirrored from the dashboard (`en`, `zh-CN`, `fr`, `es`, `pt-BR`, `it`) [desktop/src/config.ts:9](), `[desktop/src/i18n.ts:9]()`
- `lanAccess`: Binds the embedded server to `0.0.0.0` instead of `127.0.0.1` when enabled [desktop/src/config.ts:10-13](), `[desktop/src/tray.ts:39]()`
- `showInDock`: Toggles visibility in the macOS Dock alongside the tray icon [desktop/src/config.ts:18-21](), `[desktop/src/tray.ts:46]()`
- `trayHiddenNoticeVersion`: Tracks the app version the macOS hidden tray warning was last shown for [desktop/src/config.ts:16-17]()

Sources: `[desktop/src/config.ts:5-22]`, `[desktop/src/main.ts:14-44]`, `[desktop/src/tray.ts:39-47]()`

---

## Native Components, Tray & Popover

The tray (`tray.ts`) serves as the primary interaction point for monitoring and quick navigation [desktop/src/tray.ts:18-60]().
- **Left-Click**: Invokes `togglePopover(tray)` to display or hide the glass popover window [desktop/src/tray.ts:34]().
- **Right-Click**: Builds a native context menu via `Menu.buildFromTemplate` displaying server binding addresses, dashboard links, LAN toggles, Dock visibility toggles, log/backup folder shortcuts, and the quit action [desktop/src/tray.ts:35-56]().

Sources: `[desktop/src/tray.ts:18-60]()`

---

## Entity Mapping & Code Space Bridges

### Diagram: Theme and Locale Synchronization Flow
```mermaid
graph TD
    subgraph "ReactDashboard_Renderer"
        A["document.documentElement"] -- "MutationObserver" --> B["src/preload.ts"]
        B -- "ipcRenderer.send('freeapi:theme-changed')" --> C["src/main.ts"]
        B -- "ipcRenderer.send('freeapi:locale-changed')" --> C
    end

    subgraph "MainProcess"
        C -- "saveConfig()" --> D["config.json"]
        C -- "nativeTheme.themeSource" --> E["NativeTheme"]
        C -- "refreshTrayLocale()" --> F["src/tray.ts"]
        C -- "webContents.send('freeapi:refresh')" --> G["PopoverWindow"]
    end

    subgraph "PopoverRenderer"
        G -- "ipcRenderer.invoke('freeapi:snapshot')" --> C
        C -- "nativeStrings()" --> H["src/i18n.ts"]
    end
```
Sources: `[desktop/src/main.ts:123-149]`, `[desktop/src/i18n.ts:176-178]()`

### Diagram: Desktop to Server Entity Mapping
```mermaid
graph LR
    subgraph "ElectronMainSpace"
        MA["src/main.ts"]
        TR["src/tray.ts"]
        CFG["src/config.ts"]
    end

    subgraph "ServerCodeEntitySpace"
        START["startServer()"]
        UK["getUnifiedApiKey()"]
        LOG["installFileLogger()"]
    end

    subgraph "DataSpace"
        DB[("better-sqlite3")]
        JCFG[("config.json")]
        FSLOG["freeapi.log"]
    end

    MA -- "invokes" --> START
    MA -- "invokes" --> UK
    MA -- "calls" --> CFG
    
    START -- "initDb()" --> DB
    MA -- "calls" --> LOG
    LOG -- "writes" --> FSLOG
    CFG -- "reads/writes" --> JCFG
    TR -- "dt()" --> MA
```
Sources: `[desktop/src/main.ts:3-9]`, `[desktop/src/config.ts:28-43]`, `[desktop/src/tray.ts:7-8]()`

---

## Build & Distribution Pipeline

The application uses `electron-builder` and `esbuild` for its multi-stage packaging pipeline [desktop/package.json:14-25](), `[desktop/electron-builder.yml:1-82]()`.

| Stage | Command | Description |
| :--- | :--- | :--- |
| **Bundle Server** | `npm run bundle:server` | Flattens server source into `build/server.mjs` [desktop/package.json:15]() |
| **Build Main** | `npm run build:main` | Compiles `src/main.ts` into ESM `build/main.mjs` via esbuild [desktop/package.json:16]() |
| **Build Preload** | `npm run build:preload` | Compiles preload scripts into CJS `build/preload.cjs` [desktop/package.json:17]() |
| **Stage Client** | `npm run stage:client` | Copies client production build into `desktop/client-dist` for extraResources bundling [desktop/package.json:19](), `[desktop/electron-builder.yml:28-30]()` |

### Native Modules & CI
The app relies on `better-sqlite3` [desktop/package.json:29]() which requires native compilation (`electron-rebuild`) [desktop/package.json:20](). Packaging configurations unpack `.node` binaries via `asarUnpack` in `electron-builder.yml` [desktop/electron-builder.yml:21-24](). Automated builds and releases are orchestrated via GitHub Actions workflows supporting Windows, macOS, and Linux [`.github/workflows/desktop-release.yml:40-86]()`.

Sources: `[desktop/package.json:14-39]`, `[desktop/electron-builder.yml:1-83]`, `[.github/workflows/desktop-release.yml:40-86]()`

---

# Page: CLI & Coding Agent Setup

# CLI & Coding Agent Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/README.md](cli/README.md)
- [cli/package.json](cli/package.json)
- [cli/src/__snapshots__/tools.test.ts.snap](cli/src/__snapshots__/tools.test.ts.snap)
- [cli/src/config-files.test.ts](cli/src/config-files.test.ts)
- [cli/src/index.ts](cli/src/index.ts)
- [cli/src/keys.test.ts](cli/src/keys.test.ts)
- [cli/src/keys.ts](cli/src/keys.ts)
- [cli/src/tools.test.ts](cli/src/tools.test.ts)
- [cli/src/tools.ts](cli/src/tools.ts)
- [cli/src/types.ts](cli/src/types.ts)
- [cli/tools.json](cli/tools.json)
- [client/src/components/agent-icons.tsx](client/src/components/agent-icons.tsx)
- [client/src/data/agent-tools.json](client/src/data/agent-tools.json)
- [client/src/pages/AgentsPage.tsx](client/src/pages/AgentsPage.tsx)
- [server/src/__tests__/lib/client-classifier.test.ts](server/src/__tests__/lib/client-classifier.test.ts)
- [server/src/__tests__/routes/cli-keys.test.ts](server/src/__tests__/routes/cli-keys.test.ts)
- [server/src/lib/client-classifier.ts](server/src/lib/client-classifier.ts)

</details>



The purpose of this page is to document the `npx freellmapi` CLI (`cli`), a non-destructive configuration utility designed to bridge local coding agents, developer tooling, and provider credential management with the FreeLLMAPI gateway [cli/README.md:3-3](). It automates tool configuration by fetching the live model catalog from a running gateway instance [cli/README.md:4-5](), manages provider encryption keys via administrative dashboard sessions [cli/README.md:55-60](), and injects launch credentials into isolated child processes [cli/README.md:101-103]().

Sources: [cli/README.md:3-5](), [cli/README.md:55-60](), [cli/README.md:101-103]()

---

## Supported Agents & Wire Formats

The CLI supports multiple wire formats and configuration targets depending on the requested tool [cli/src/tools.ts:52-400]().

| Agent | CLI Command | Wire Format | Base URL Requirement |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `setup-claude` or `launch` | Anthropic Messages | Server Root (`/`) [client/src/data/agent-tools.json:2]() |
| **Codex CLI** | `setup-codex` or `launch-codex` | OpenAI Responses | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:3]() |
| **Cline** | `setup-cline` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:4]() |
| **Continue** | `setup-continue` | OpenAI Chat / legacy Completions | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:5]() |
| **Aider** | `setup-aider` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:6]() |
| **OpenCode** | `setup-opencode` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:7]() |
| **Goose** | `setup-goose` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:8]() |
| **Qwen Code** | `setup-qwen` | OpenAI Chat (native Gemini also works) | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:9]() |
| **Roo Code** | `setup-roo` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:10]() |
| **Kilo Code** | `setup-kilo` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:11]() |
| **Crush** | `setup-crush` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:12]() |
| **DeepSeek Harness** | `setup-dsh` | OpenAI Chat (`api: openai-completions`) | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:13]() |
| **MiMo Code** | `setup-mimo` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:14]() |
| **AtomCode** | `setup-atomcode` | OpenAI Chat (`type = "openai"`) | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:15]() |
| **OpenClaw** | `setup-openclaw` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:16]() |
| **Hermes Agent** | `setup-hermes` | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:17]() |
| **Cursor** | `setup-cursor` (prints guide) | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:18]() |
| **Generic OpenAI client** | `setup-generic` (prints block) | OpenAI Chat | OpenAI-compatible (`/v1`) [client/src/data/agent-tools.json:19]() |

Sources: [cli/src/tools.ts:52-400](), [cli/README.md:16-35](), [client/src/data/agent-tools.json:1-20]()

---

## CLI Implementation & Safety Workflow

The CLI package relies on `jsonc-parser` and `yaml` to perform non-destructive configuration merging, ensuring user comments and extraneous settings are preserved [cli/package.json:63-64](). 

### Configuration Lifecycle
1. **Discovery**: The CLI queries `GET /v1/models` from the gateway URL to build an array of `CatalogModel` items via `catalog()` [cli/src/index.ts:162-182]().
2. **Resolution**: `primaryModel()` in `cli/src/tools.ts` evaluates user-supplied `--model` flags or defaults to serving the `auto` routing model [cli/src/tools.ts:17-31]().
3. **Generation**: Individual tool generators (`claude()`, `codex()`, `cline()`, etc.) construct structured `Generation` objects containing files and operational notes [cli/src/tools.ts:52-190]().
4. **Safety & Merging**: Target configurations are merged safely via `applyGeneratedFiles()`. If a file already exists, a timestamped backup is generated prior to writing [cli/README.md:97-99]().
5. **Dry Run**: Passing `--dry-run` prints a diff via `printDryRunDiff()` of the proposed updates to `stdout` without writing to disk [cli/src/index.ts:9-9](), [cli/README.md:49-49]().

### Diagram: CLI Generation & Merging Pipeline
```mermaid
graph TD
    CLIArgs["CLI Arguments"] --> ParseArgs["parseArgs()"]
    ParseArgs --> Main["main()"]
    Main --> CatalogFetch["catalog(url, apiKey)"]
    CatalogFetch --> CatalogModels["CatalogModel[]"]
    Main --> PrimaryModel["primaryModel(models, requestedId)"]
    PrimaryModel --> GenContext["GenerateContext"]
    GenContext --> ToolGenerate["tools.find(tool.id).generate(ctx)"]
    ToolGenerate --> GenOutput["Generation"]
    GenOutput --> ApplyFiles["applyGeneratedFiles(generation.files, dryRun)"]
    ApplyFiles --> Backup["Timestamped Backup Files"]
    ApplyFiles --> MergeWrite["Agent Configuration Files"]
    ApplyFiles --> DryRun["printDryRunDiff(diff)"]
    Main --> DryRunFlag["--dry-run"]
    DryRunFlag --> DryRun
```
Sources: [cli/src/index.ts:50-182](), [cli/src/tools.ts:17-31](), [cli/README.md:97-99]()

---

## Provider Keys Management (`keys` Commands)

The CLI provides administrative management of upstream provider API keys via the `keys` subcommand suite (`add`, `list`, `remove`, `test`) [cli/src/keys.ts:29-45]().

*   **Dashboard Authentication**: Unlike coding agent commands which accept the unified gateway API key (`FREELLMAPI_API_KEY`), the `keys` commands require a **dashboard session token** (`FREELLMAPI_DASHBOARD_TOKEN` or `--token`) [cli/README.md:55-59](). The CLI never persists this token [cli/README.md:60-60]().
*   **Interactive vs Non-Interactive Add**: `keys add <platform>` prompts securely for input via a muted readline stream if `--key` is omitted [cli/src/index.ts:110-160](), unless the provider is keyless [cli/src/keys.ts:105-109]().
*   **Validation & Error Handling**: `add` and `test` trigger server-side health checks via `POST /api/health/check/:id` [cli/src/keys.ts:127-138](). If validation fails or is inconclusive, the command exits with code `1` but **preserves the saved key** for debugging [cli/README.md:81-83]().

### Diagram: Provider Key Management Flow
```mermaid
graph TD
    User["User Input"] --> ParseArgs["parseArgs()"]
    ParseArgs --> RunKeys["runKeys(options, promptForKey)"]

    subgraph Key Management Commands
        Add["keys add <platform>"]
        List["keys list"]
        Remove["keys remove <platform>"]
        Test["keys test <platform>"]
    end

    RunKeys --> Add
    RunKeys --> List
    RunKeys --> Remove
    RunKeys --> Test

    Add --> PromptForKey["promptForKey()"]
    PromptForKey --> KeyInput["Key (interactive or --key)"]
    Add --> RequestProviders["request('/api/keys/providers')"]
    RequestProviders --> ProviderList["Available Providers"]
    Add --> AddKeyRequest["request('/api/keys', 'POST', { platform, key })"]
    AddKeyRequest --> KeyAdded["Key Saved (DB)"]
    KeyAdded --> CheckKey["check(keyId, platform)"]

    List --> ListKeysRequest["request('/api/keys')"]
    ListKeysRequest --> KeyRows["KeyRow[]"]
    ListKeysRequest --> ModelRows["request('/api/models')"]
    ModelRows --> ModelCount["modelCount(key, models)"]
    ModelCount --> OutputList["stdout: Key Metadata & Model Counts"]

    Remove --> ListKeysForRemoval["listKeys()"]
    ListKeysForRemoval --> FindKey["Find matching key(s)"]
    FindKey --> ConfirmID["Confirm --id if multiple"]
    ConfirmID --> RemoveKeyRequest["request('/api/keys/:id', 'DELETE')"]
    RemoveKeyRequest --> KeyRemoved["Key Deleted (DB)"]

    Test --> ListKeysForTest["listKeys()"]
    ListKeysForTest --> FindKeysToTest["Find matching key(s)"]
    FindKeysToTest --> CheckKey["check(keyId, platform)"]
    CheckKey --> HealthCheckRequest["request('/api/health/check/:id', 'POST')"]
    HealthCheckRequest --> HealthStatus["Key Health Status"]
    HealthStatus --> OutputStatus["stdout: Health Status"]
    HealthStatus --> ExitCode["Exit Code (0 for healthy, 1 for unhealthy/inconclusive)"]

    RunKeys --> GatewayRoot["gatewayRoot(options.url)"]
    RunKeys --> DashboardToken["options.token (FREELLMAPI_DASHBOARD_TOKEN)"]
    DashboardToken --> AuthHeader["Authorization: Bearer <token>"]
    AuthHeader --> Request["fetch()"]
    Request --> Gateway["FreeLLMAPI Gateway"]
    Gateway --> DB["Database (api_keys table)"]

    style PromptForKey fill:#f9f,stroke:#333,stroke-width:2px
    style AddKeyRequest fill:#f9f,stroke:#333,stroke-width:2px
    style RemoveKeyRequest fill:#f9f,stroke:#333,stroke-width:2px
    style HealthCheckRequest fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [cli/src/keys.ts:29-147](), [cli/README.md:53-94](), [cli/src/index.ts:110-160]()

---

## Credential Injection (`launch` Commands)

For zero-persistence setups where API keys should not be written to disk, the CLI offers `launch` (Claude Code) and `launch-codex` wrappers [cli/README.md:101-103]().

*   **Environment Sanitization**: The launching harness strips pre-existing provider keys (`ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`) from the parent environment to prevent leakage and injects the gateway's unified key [cli/src/index.ts:400-409]().
*   **Process Spawning**: Using Node.js `node:child_process` `spawn`, the CLI initiates the target coding agent as a child process with customized environment bindings [cli/src/index.ts:6-6]().
*   **Context Scaling**: For Claude Code (`launch`), `CLAUDE_CODE_AUTO_COMPACT_WINDOW` is calculated dynamically based on the target model's `context_window` metadata [cli/src/tools.ts:70-70]().

Sources: [cli/src/index.ts:6-6](), [cli/src/index.ts:400-409](), [cli/src/tools.ts:70-70]()

---

## System Diagnostics & Agent Classification

The `freellmapi doctor` subcommand audits local environments via `diagnose()` to verify tool installations, file permissions, and connectivity [cli/src/doctor.ts:1-12](). Incoming traffic from coding agents is classified on the server side via `classifyClientAgent()` for metric collection [server/src/lib/client-classifier.ts:1-40]().

### Diagram: Agent Classification & Health Probing Flow
```mermaid
graph TD
    ClientAgent["Incoming HTTP Request"] --> Classifier["classifyClientAgent()"]
    Classifier --> HeaderCheck["Request Headers & User-Agent Inspection"]
    HeaderCheck --> AgentType["Client Agent ID (e.g., 'claude-code')"]
    
    DoctorCLI["freellmapi doctor"] --> Diagnose["diagnose()"]
    Diagnose --> ProbeGateway["probeGateway()"]
    ProbeGateway --> LivezProbe["GET /livez"]
    LivezProbe --> DBStatus["Database & Key Status"]
    Diagnose --> ToolReports["ToolReport[]"]
    ToolReports --> FormatReport["formatReport()"]
    FormatReport --> Stdout["stdout: Diagnostic Report"]
```
Sources: [server/src/lib/client-classifier.ts:1-40](), [cli/src/doctor.ts:1-60](), [server/src/__tests__/lib/client-classifier.test.ts:1-50]()

---

## Summary of CLI Options

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--url` | Gateway base URL (root) | `http://localhost:3001` [cli/README.md:45-45]() |
| `--api-key` | Unified API key | `process.env.FREELLMAPI_API_KEY` [cli/README.md:46-46]() |
| `--token` | Dashboard session token for `keys` commands | `process.env.FREELLMAPI_DASHBOARD_TOKEN` [cli/README.md:55-57]() |
| `--profile` | Custom configuration profile name | `default` [cli/README.md:47-47]() |
| `--model` | Explicitly pin a model ID | `auto` (heuristic) [cli/src/tools.ts:27-31]() |
| `--key` | Provider secret for `keys add` | Prompted interactively [cli/README.md:66-67]() |
| `--id` | Specific key ID for `keys remove` / `test` | Optional (required if multiple keys match) [cli/README.md:78-79]() |
| `--dry-run` | Preview file changes without writing | `false` [cli/README.md:49-49]() |

Sources: [cli/src/index.ts:50-108](), [cli/src/keys.ts:1-15](), [cli/README.md:43-51]()

---

# Page: Server Architecture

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

# Page: Authentication & Security

# Authentication & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/components/auth-gate.desktop.test.tsx](client/src/components/auth-gate.desktop.test.tsx)
- [client/src/components/auth-gate.login-identifier.test.tsx](client/src/components/auth-gate.login-identifier.test.tsx)
- [client/src/components/auth-gate.tsx](client/src/components/auth-gate.tsx)
- [client/src/components/ui/field-error.tsx](client/src/components/ui/field-error.tsx)
- [client/src/lib/validate.ts](client/src/lib/validate.ts)
- [server/src/__tests__/lib/crypto-init.test.ts](server/src/__tests__/lib/crypto-init.test.ts)
- [server/src/__tests__/lib/crypto.test.ts](server/src/__tests__/lib/crypto.test.ts)
- [server/src/__tests__/lib/proxy-restore.test.ts](server/src/__tests__/lib/proxy-restore.test.ts)
- [server/src/__tests__/lib/proxy.test.ts](server/src/__tests__/lib/proxy.test.ts)
- [server/src/__tests__/lib/url-guard.test.ts](server/src/__tests__/lib/url-guard.test.ts)
- [server/src/__tests__/routes/auth-login-identifier.test.ts](server/src/__tests__/routes/auth-login-identifier.test.ts)
- [server/src/__tests__/routes/auth-login-throttle.test.ts](server/src/__tests__/routes/auth-login-throttle.test.ts)
- [server/src/__tests__/routes/auth-setup-code.test.ts](server/src/__tests__/routes/auth-setup-code.test.ts)
- [server/src/__tests__/routes/keys-ssrf-guard.test.ts](server/src/__tests__/routes/keys-ssrf-guard.test.ts)
- [server/src/__tests__/routes/settings-proxy.test.ts](server/src/__tests__/routes/settings-proxy.test.ts)
- [server/src/__tests__/services/router.test.ts](server/src/__tests__/services/router.test.ts)
- [server/src/__tests__/services/routing-exhaustion.test.ts](server/src/__tests__/services/routing-exhaustion.test.ts)
- [server/src/index.ts](server/src/index.ts)
- [server/src/lib/crypto.ts](server/src/lib/crypto.ts)
- [server/src/lib/proxy.ts](server/src/lib/proxy.ts)
- [server/src/lib/setup-code.ts](server/src/lib/setup-code.ts)
- [server/src/lib/url-guard.ts](server/src/lib/url-guard.ts)
- [server/src/routes/auth.ts](server/src/routes/auth.ts)
- [server/src/services/auth.ts](server/src/services/auth.ts)

</details>



FreeLLMAPI implements a multi-layered security architecture designed to protect provider API keys, prevent unauthorized access to administrative dashboards, safeguard against Server-Side Request Forgery (SSRF), enforce brute-force throttling, and sanitize logs and error payloads. This page details the implementation of dashboard authentication flows, AES-256-GCM encryption for provider credentials, rate-limiting throttles, error redaction, SSRF mitigation, Content Security Policy (CSP) enforcement, and the `AuthGate` React component.

---

## 1. Dashboard Authentication & Sessions

The dashboard administrative interface is managed via `authRouter` defined in `server/src/routes/auth.ts` [server/src/routes/auth.ts:1-19](). The system supports bootstrap setup, session creation, token validation, and explicit logouts.

### First-Run Setup & Setup Code
When the database contains zero users (`userCount() === 0`), the application enters an unauthenticated setup state [server/src/routes/auth.ts:126-133]().
*   **Loopback Auto-Claiming**: Requests originating from local loopback addresses (`127.0.0.1`, `::1`, or IPv4-mapped loopback) bypass the one-time setup code requirement via `isLoopbackRemote()` [server/src/routes/auth.ts:114-123]().
*   **Remote Setup Code**: Remote callers must supply a valid `setupCode` generated at server boot. If missing or incorrect, the server returns a `403` status with type `setup_code_required` [server/src/routes/auth.ts:148-157]().
*   **State Transition**: Upon successful account creation via `createUser()`, `clearSetupCode()` invalidates the bootstrap code, locking down further signups [server/src/routes/auth.ts:138-142]().

### Session Tokens
*   Successful authentication returns a Bearer token stored in the browser's `localStorage` under `freellmapi_dashboard_token`.
*   The client-side `apiFetch` utility automatically injects this token into the `Authorization` header [client/src/components/auth-gate.tsx:4]().
*   If a `401 Unauthorized` response is received, the client dispatches an unauthorized event, prompting the `AuthGate` component to re-verify or redirect [client/src/components/auth-gate.tsx:4]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ClientApp["React Dashboard Client"]
        AuthServer["Express Authentication Router"]
        Database["SQLite User Store"]
    end

    subgraph "CodeEntitySpace"
        API_FETCH["apiFetch() [client/src/components/auth-gate.tsx:4]()"]
        AUTH_ROUTER["authRouter [server/src/routes/auth.ts:19]()"]
        CHECK_REMOTE["isLoopbackRemote() [server/src/routes/auth.ts:114]()"]
        CREATE_USER["createUser() [server/src/services/auth.ts:34]()"]
        VALIDATE_SESSION["validateSession() [server/src/services/auth.ts:67]()"]
    end

    ClientApp --> API_FETCH
    API_FETCH -- "POST /api/auth/setup" --> AUTH_ROUTER
    AUTH_ROUTER --> CHECK_REMOTE
    AUTH_ROUTER --> CREATE_USER
    CREATE_USER --> Database
    API_FETCH -- "GET /api/auth/status" --> AUTH_ROUTER
    AUTH_ROUTER --> VALIDATE_SESSION
    VALIDATE_SESSION --> Database
```
Sources: [server/src/routes/auth.ts:1-162](), [client/src/components/auth-gate.tsx:1-163](), [server/src/services/auth.ts:1-81]()

---

## 2. Provider Key Encryption (AES-256-GCM)

Provider API keys are encrypted at rest using AES-256-GCM within the database `api_keys` table.

### Key Management (`ENCRYPTION_KEY`)
*   **Production Requirement**: `ENCRYPTION_KEY` must be a 64-character hex string representing 32 raw bytes. Missing or invalid keys abort server startup [server/src/lib/crypto.ts:18-37, 102-104]().
*   **Development Fallback**: In non-production environments, if `ENCRYPTION_KEY` is unset, the application auto-generates a key and writes it atomically to a local `.encryption-key` file with `0600` permissions [server/src/lib/crypto.ts:75-84, 149-152]().
*   **Legacy Migration**: Older installations storing keys in the SQLite `settings` table are automatically migrated to file-backed keys via `writeKeyFileAtomic()` followed by verification and row deletion [server/src/lib/crypto.ts:131-147]().

### Cryptographic Operations
The `encrypt` and `decrypt` helpers in `server/src/lib/crypto.ts` ensure authenticated encryption:
*   A cryptographically secure 16-byte IV is generated per payload.
*   The resulting GCM `authTag` prevents tampering or ciphertext forgery.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EnvConfig["Environment Configuration"]
        CryptoSubsystem["AES-256-GCM Cipher Engine"]
        StorageLayer["SQLite Ciphertext Storage"]
    end

    subgraph "CodeEntitySpace"
        INIT_KEY["initEncryptionKey() [server/src/lib/crypto.ts:94]()"]
        PARSE_KEY["parseHexKey() [server/src/lib/crypto.ts:29]()"]
        ENCRYPT_FN["encrypt() [server/src/lib/crypto.ts:139]()"]
        DECRYPT_FN["decrypt() [server/src/lib/crypto.ts:140]()"]
    end

    EnvConfig --> INIT_KEY
    INIT_KEY --> PARSE_KEY
    PARSE_KEY -- "Valid 32-byte Buffer" --> CRYPTO_ENGINE["cachedKey [server/src/lib/crypto.ts:9]()"]
    CRYPTO_ENGINE --> ENCRYPT_FN
    ENCRYPT_FN --> StorageLayer
    StorageLayer --> DECRYPT_FN
```
Sources: [server/src/lib/crypto.ts:1-151](), [server/src/__tests__/lib/crypto-init.test.ts:1-107]()

---

## 3. Brute-Force Throttle & Rate Limiting

To mitigate credential-stuffing and password-guessing attacks against the dashboard login route (`/api/auth/login`), an in-memory throttle is enforced [server/src/routes/auth.ts:46-88]().

*   **Attempt Threshold**: Maximum of `5` failed login attempts (`MAX_ATTEMPTS`) per lowercase email address [server/src/routes/auth.ts:49-60]().
*   **Lockout Duration**: Exceeding the threshold triggers a `15-minute` lockout (`LOCKOUT_MS`) returning HTTP status `429 Too Many Requests` [server/src/routes/auth.ts:50, 73-77]().
*   **Enumeration Prevention**: Failed login attempts return a uniform generic error regardless of whether the account exists [server/src/routes/auth.ts:70-87]().

Sources: [server/src/routes/auth.ts:46-88]()

---

## 4. Error & Log Redaction

To prevent sensitive tokens, bearer headers, and provider secrets from leaking into application logs or client-facing stack traces, the logging pipeline applies systematic redaction rules.
*   **Proxy and Relay URLs**: Proxy URLs containing credentials or bearer tokens are redacted using `redactProxyUrl()`, masking usernames, passwords, and query parameters before printing to console logs [server/src/lib/proxy.ts:93-102]().
*   **Error Sanitization**: Internal error objects are filtered to remove stack traces and sensitive path information in production environments, ensuring that database credentials or internal filesystem layouts are not exposed via API error payloads. The `installLogRedaction()` function is called early in `server/src/index.ts` to ensure redaction is active for the entire process lifetime, including startup logging [server/src/index.ts:20-27]().

Sources: [server/src/lib/proxy.ts:93-102](), [server/src/index.ts:20-27]()

---

## 5. Server-Side Request Forgery (SSRF) Guard & Proxy Hardening

Because users can register custom OpenAI-compatible provider endpoints via the dashboard, the server implements an SSRF guard in `server/src/lib/url-guard.ts` to prevent internal network scanning and cloud metadata theft [server/src/lib/url-guard.ts:1-37]().

### IP Classification & Assessment
The `classifyIp` function categorizes target addresses into discrete security classes [server/src/lib/url-guard.ts:38-132]():
*   `metadata`: Cloud metadata services (e.g., AWS `169.254.169.254`, Alibaba `100.100.100.200`, AWS IPv6 IMDS) — **Always Blocked** [server/src/lib/url-guard.ts:40-54, 121]().
*   `link-local`: Link-local blocks (`169.254.0.0/16`, `fe80::/10`) — **Always Blocked** [server/src/lib/url-guard.ts:59, 122]().
*   `loopback` & `private`: Allowed by default to support local LLM tools (Ollama, LM Studio) on `localhost` or LAN, but **Blocked** when `FREEAPI_BLOCK_PRIVATE_PROVIDER_URLS=true` is set [server/src/__tests__/lib/url-guard.test.ts:106-119]().
*   `public`: Standard internet routes — **Allowed** [server/src/__tests__/lib/url-guard.test.ts:123-127]().

### Redirection & Relay Protections
*   `proxyFetch` explicitly refuses HTTP redirects from custom providers to prevent bypasses via 302 location re-binding [server/src/lib/url-guard.ts:26-29]().
*   Fetch Relays enforce TLS (`https:`) unless communicating over designated loopback addresses (`localhost`, `127.0.0.1`, `::1`) [server/src/lib/proxy.ts:56-81]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CustomProviderInput["User-Supplied Provider URL"]
        SecurityValidator["SSRF Evaluation Engine"]
        NetworkDispatch["Outbound HTTP Dispatcher"]
    end

    subgraph "CodeEntitySpace"
        ASSESS_URL["assessProviderUrl() [server/src/lib/url-guard.ts:69]()"]
        CLASSIFY_IP["classifyIp() [server/src/lib/url-guard.ts:127]()"]
        PROXY_FETCH["proxyFetch() [server/src/lib/proxy.ts:20]()"]
    end

    CustomProviderInput --> ASSESS_URL
    ASSESS_URL --> CLASSIFY_IP
    CLASSIFY_IP -- "Metadata / Link-Local" --> REJECT["Throw SSRF Error"]
    CLASSIFY_IP -- "Public / Allowed Local" --> PROXY_FETCH
```
Sources: [server/src/lib/url-guard.ts:1-145](), [server/src/lib/proxy.ts:1-145](), [server/src/__tests__/lib/url-guard.test.ts:1-142]()

---

## 6. Content Security Policy (CSP) & Web Security

The server injects strict security headers on all HTTP responses via `helmet` middleware in `server/src/app.ts` [server/src/app.ts:127-135]().

*   **CSP Directives**: Enforces `default-src 'self'`, `script-src 'self'`, and permits React hydration styles via `style-src 'self' 'unsafe-inline'` along with explicit script hashes (`INLINE_BOOTSTRAP_SHA`) [server/src/app.ts:58, 128-135]().
*   **Insecure Upgrade Logic**: `upgrade-insecure-requests` is conditionally emitted based on protocol detection and reverse proxy headers (`X-Forwarded-Proto`) [server/src/app.ts:81-86]().
*   **Secure Context Gating**: Headers such as `Cross-Origin-Opener-Policy` (COOP) and `Origin-Agent-Cluster` are restricted to secure contexts or loopback environments (`LOOPBACK_HOST_RE`) [server/src/app.ts:76-94]().

Sources: [server/src/app.ts:48-135]()

---

## 7. AuthGate React Component

The `AuthGate` component (`client/src/components/auth-gate.tsx`) manages frontend authentication state and guards dashboard rendering [client/src/components/auth-gate.tsx:1-50]().

*   **Status Query**: On mount, queries `/api/auth/status` via React Query to check `needsSetup`, `authenticated`, and user email status [client/src/components/auth-gate.tsx:33-37]().
*   **Desktop Shell Integration**: In desktop Electron builds (`__FREEAPI_DESKTOP__`), missing sessions query the preload IPC bridge (`__FREEAPI_SESSION__`) for a fresh machine token rather than rendering a login prompt [client/src/components/auth-gate.tsx:16-31]().
*   **Accessibility**: Form inputs implement ARIA validation attributes (`aria-invalid`, `aria-describedby`) paired with screen-reader accessible alert roles via the `FieldError` component [client/src/components/auth-gate.tsx:140-165](), [client/src/components/ui/field-error.tsx:1-13]().

Sources: [client/src/components/auth-gate.tsx:1-165](), [client/src/components/ui/field-error.tsx:1-13]()

---

# Page: Database Layer & Migrations

# Database Layer & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.html](docs/index.html)
- [docs/install.sh](docs/install.sh)
- [server/src/__tests__/db/idempotency.test.ts](server/src/__tests__/db/idempotency.test.ts)
- [server/src/__tests__/db/migrate/roundtrip.test.ts](server/src/__tests__/db/migrate/roundtrip.test.ts)
- [server/src/__tests__/routes/custom-endpoint-identity.test.ts](server/src/__tests__/routes/custom-endpoint-identity.test.ts)
- [server/src/db/index.ts](server/src/db/index.ts)
- [server/src/db/migrate/defaults.ts](server/src/db/migrate/defaults.ts)
- [server/src/db/migrations/20260913_000001_request_model_attribution.ts](server/src/db/migrations/20260913_000001_request_model_attribution.ts)
- [server/src/db/model-pricing.ts](server/src/db/model-pricing.ts)
- [server/src/lib/request-log.ts](server/src/lib/request-log.ts)

</details>



The database layer of FreeLLMAPI provides a local-first persistence engine built on **SQLite**, leveraging the `better-sqlite3` driver with a platform-aware fallback to `node:sqlite` for constrained execution environments such as Android/Termux [server/src/db/index.ts:45-47](). It manages model metadata, API keys, routing strategies, request logs, rate limit/quota telemetry, idempotency claims, and global settings.

## SQLite Lifecycle & Configuration

The database subsystem is initialized, connected, and maintained via `server/src/db/index.ts` [server/src/db/index.ts:18-25](). The default file path resolves to `server/data/freeapi.db`, which can be overridden via the `FREEAPI_DB_PATH` environment variable [server/src/db/index.ts:27-29]().

### Connection Setup & Pragmas
When `connectDb()` executes, it instantiates the connection through a platform-specific factory function `defaultDbFactory()` [server/src/db/index.ts:45-63](). To optimize concurrency, guarantee referential integrity, and handle lock contention, the connection configures three primary pragmas [server/src/db/index.ts:82-87]():
1. **WAL Mode**: `journal_mode = WAL` allows concurrent readers alongside a single active writer without immediate lock contention [server/src/db/index.ts:82]().
2. **Foreign Keys**: `foreign_keys = ON` enforces referential constraints across relational tables [server/src/db/index.ts:83]().
3. **Busy Timeout**: `busy_timeout = 5000` grants up to 5 seconds of retry windows for write operations during concurrent dashboard polling and request logging [server/src/db/index.ts:85-87]().

File permissions on the data directory and the database files are secured to owner-only access using `shouldHardenDataDir()` and `restrictDataDir()` [server/src/db/index.ts:89,122-165]().

Sources: [server/src/db/index.ts:1-166]()

## Schema Overview

The SQLite schema establishes relational mappings among models, API keys, fallback configurations, request logs, and telemetry stores. Recent schema expansions include concrete request attribution via `model_db_id` in the `requests` table [server/src/db/migrations/20260913_000001_request_model_attribution.ts:1-35]().

Title: Database Entity Relationships
```mermaid
erDiagram
    models {
        int id PK
        text platform
        text model_id
        int enabled
        int supports_tools
        int context_window
        text source
        text endpoint_scope
    }
    api_keys {
        int id PK
        text platform
        text encrypted_key
        text status
        text base_url
    }
    fallback_config {
        int id PK
        int model_db_id FK
        int priority
        int enabled
    }
    settings {
        text key PK
        text value
    }
    requests {
        int id PK
        text platform
        text model_id
        int status
        int input_tokens
        int output_tokens
        int model_db_id FK
    }
    idempotency_claims {
        int id PK
        text key_hash UNIQUE
        text request_fingerprint
        int response_status
        text response_body
        text execution_id
        int created_at_ms
        int expires_at_ms
    }

    api_keys ||--o{ requests : "used_by"
    models ||--|| fallback_config : "routing_priority"
    models ||--o{ requests : "logged_in"
    api_keys ||--o{ models : "provides_access"
    idempotency_claims }|--|| api_keys : "claimed_by"
```

Sources: [server/src/db/migrations/20260101_000000_legacy_baseline.ts:60-189](), [server/src/db/migrations/20260901_000001_idempotency_claims.ts:27-35](), [server/src/db/migrations/20260913_000001_request_model_attribution.ts:1-75]()

## Migration Runner & Idempotency Guarantees

Schema evolution is managed via a custom migration runner located under `server/src/db/migrate/` [server/src/db/migrate/defaults.ts:40-48](). Migrations are TypeScript modules exporting `up(db: Db)` and `down(db: Db)` functions [server/src/db/migrate/defaults.ts:40-43]().

- **Runner Execution**: `runMigrations` tracks applied migration names in a dedicated `migrations` table, executing unapplied modules in chronological order from `DEFAULT_MIGRATIONS` [server/src/db/migrate/defaults.ts:90-92](), [server/src/__tests__/db/migrate/roundtrip.test.ts:4-90]().
- **Baseline Migration**: `20260101_000000_legacy_baseline.ts` establishes the core relational schema and seeds initial model definitions [server/src/__tests__/db/migrate/roundtrip.test.ts:5-80]().
- **Idempotency Verification**: Migrations are strictly idempotent. Re-running initialization methods like `initDb()` on an existing database file yields identical row counts and constraint invariants, as validated by `idempotency.test.ts` [server/src/__tests__/db/idempotency.test.ts:9-45]().

Sources: [server/src/db/migrate/defaults.ts:40-92](), [server/src/__tests__/db/migrate/roundtrip.test.ts:4-143](), [server/src/__tests__/db/idempotency.test.ts:9-45]()

## Request Retention & Aggregates

To prevent unbounded database growth from high-frequency telemetry, the application runs automated retention sweeps via background services.

- **Request Analytics**: The `requests` table logs individual proxy requests [server/src/db/migrations/20260101_000000_legacy_baseline.ts:92-103](). Request logging is driven by `logRequest()` in `server/src/lib/request-log.ts`, which resolves concrete model row IDs via `resolveModelDbId()` [server/src/lib/request-log.ts:38-58,77-119](). It is bounded by retention limits via `pruneRequestAnalytics()` [server/src/services/request-retention.ts:3-5,50-54]().
- **Hourly Aggregates**: The `request_hourly` table rolls up metrics into hourly buckets using `hourKey()` [server/src/lib/request-log.ts:11-13,131-134](), retaining records for 30 days to power dashboard trends even after raw rows are pruned [server/src/db/migrations/20260628_120000_request_aggregates.ts:33-45]().
- **Pricing Catalog**: Paid-equivalent reference pricing is maintained in `MODEL_PRICING` within `server/src/db/model-pricing.ts` to compute estimated cost savings in the analytics dashboard [server/src/db/model-pricing.ts:18-175]().

Sources: [server/src/services/request-retention.ts:1-158](), [server/src/lib/request-log.ts:1-134](), [server/src/db/migrations/20260628_120000_request_aggregates.ts:1-45](), [server/src/db/model-pricing.ts:18-175]()

## Idempotency Key Subsystem

The idempotency module enables clients to safely retry non-streaming chat requests using the `Idempotency-Key` header, preventing duplicate free-tier quota consumption [server/src/services/idempotency.ts:1-25]().

- **Key Hashing**: Raw headers are hashed with SHA-256 via `hashIdempotencyKey()` prior to database lookup [server/src/services/idempotency.ts:46-48]().
- **Request Fingerprinting**: `computeIdempotencyFingerprint()` generates a canonical SHA-256 hash of model parameters, messages, and tools [server/src/services/idempotency.ts:51-70](). Mismatches against an existing stored key result in a `409 Conflict` response [server/src/services/idempotency.ts:73-90]().
- **Replay Storage**: Completed responses are stored in `idempotency_claims` with an expiry window, and replayed verbatim on cache hits [server/src/services/idempotency.ts:39-42,125-157]().

Sources: [server/src/services/idempotency.ts:1-181](), [server/src/__tests__/services/idempotency.test.ts:1-126]()

## Settings Key-Value Store

Global configuration states and lifetime counters are maintained in the `settings` table. Values are upserted using `INSERT ... ON CONFLICT(key) DO UPDATE` semantics via helper functions like `incrementSetting()` and `setSettingIfMissing()` [server/src/lib/request-log.ts:15-30](). Critical keys include unified keys, encryption metadata, and cumulative lifetime analytics counters (`total_requests`, `total_input_tokens`, `total_output_tokens`, `first_request_at`) [server/src/db/migrations/20260628_120000_request_aggregates.ts:98-106]().

Sources: [server/src/lib/request-log.ts:15-30](), [server/src/db/migrations/20260628_120000_request_aggregates.ts:98-107]()

## Implementation Mappings

Title: Database Initialization and Connection Flow
```mermaid
graph TD
    connectDb["connectDb()"] --> factorySelector["defaultDbFactory()"]
    factorySelector -->|"platform === android"| nodeSqlite["nodeSqliteFactory()"]
    factorySelector -->|"default"| betterSqlite["betterSqliteFactory()"]
    betterSqlite --> sqlitePragmas["db.pragma('journal_mode = WAL')"]
    sqlitePragmas --> foreignKeys["db.pragma('foreign_keys = ON')"]
    foreignKeys --> busyTimeout["db.pragma('busy_timeout = 5000')"]
    busyTimeout --> permissionCheck["restrictDbFilePermissions()"]
```

Sources: [server/src/db/index.ts:45-93]()

Title: Request Logging and Model Attribution Flow
```mermaid
graph TD
    inboundRequest["logRequest()"] --> resolveId["resolveModelDbId()"]
    resolveId -->|"Platform != custom"| queryCatalog["SELECT id FROM models WHERE platform = ? AND model_id = ?"]
    resolveId -->|"Platform == custom"| queryCustom["SELECT id FROM models WHERE platform = custom AND endpoint_scope = ?"]
    queryCatalog --> dbInsert["INSERT INTO requests(...)"]
    queryCustom --> dbInsert
    dbInsert --> hourlyRollup["INSERT INTO request_hourly(...) ON CONFLICT"]
```

Sources: [server/src/lib/request-log.ts:38-134]()

---

# Page: Background Services

# Background Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/api/02-idempotency.md](docs/en/api/02-idempotency.md)
- [docs/en/architecture/03-streaming-pipeline.md](docs/en/architecture/03-streaming-pipeline.md)
- [docs/zh-cn/api/01-rest-api.md](docs/zh-cn/api/01-rest-api.md)
- [docs/zh-cn/api/02-idempotency.md](docs/zh-cn/api/02-idempotency.md)
- [docs/zh-cn/architecture/03-streaming-pipeline.md](docs/zh-cn/architecture/03-streaming-pipeline.md)
- [server/src/__tests__/routes/proxy-cache.test.ts](server/src/__tests__/routes/proxy-cache.test.ts)
- [server/src/__tests__/routes/status.test.ts](server/src/__tests__/routes/status.test.ts)
- [server/src/__tests__/services/cache.test.ts](server/src/__tests__/services/cache.test.ts)
- [server/src/__tests__/services/quota-forecast.test.ts](server/src/__tests__/services/quota-forecast.test.ts)
- [server/src/routes/health.ts](server/src/routes/health.ts)
- [server/src/routes/status.ts](server/src/routes/status.ts)
- [server/src/services/cache.ts](server/src/services/cache.ts)
- [server/src/services/health.ts](server/src/services/health.ts)
- [server/src/services/quota-forecast.ts](server/src/services/quota-forecast.ts)

</details>



Background services in FreeLLMAPI manage the long-running operational lifecycle of the system. They handle self-healing tasks such as key health validation, synchronization with the remote model catalog, automated database maintenance, global system degradation monitoring, runtime probe execution, and recurring task scheduling.

---

## Scheduler Abstraction

The system uses a `Scheduler` interface to decouple task logic from the underlying timer implementation. This allows for clean lifecycle management and facilitates unit testing by allowing the injection of mocked clocks.

### Core Interface
The `Scheduler` provides two primary methods:
*   `every(ms, fn)`: Executes a function repeatedly at a fixed interval. Returns a cancel handle [server/src/lib/scheduler.ts:10-12]().
*   `after(ms, fn)`: Executes a function once after a specified delay. Returns a cancel handle [server/src/lib/scheduler.ts:13-15]().

The production implementation, `NodeScheduler`, is instantiated in the main entry point and passed to various services to manage their execution loops [server/src/lib/scheduler.ts:16]() [server/src/index.ts:38-38]().

Sources: `[server/src/lib/scheduler.ts:1-16]()`, `[server/src/index.ts:38-38]()`

---

## Health Checker

The Health Checker ensures that API keys remain valid and routable. It proactively validates credentials against provider endpoints to prevent the routing engine from hitting known-bad keys.

### Key Validation Lifecycle
1.  **Trigger**: Runs on a jittered interval around 5 minutes (`HEALTH_CHECK_INTERVAL_MS`) [server/src/services/health.ts:13-20](). A ±20% jitter (`CHECK_INTERVAL_JITTER`) prevents multiple gateway instances from phase-locking their probes [server/src/services/health.ts:22-26]().
2.  **Recency Skip**: To reduce unnecessary traffic, keys validated within the last 3.5 minutes (`RECENT_CHECK_SKIP_MS`) are skipped [server/src/services/health.ts:32-32]().
3.  **Validation**: Calls `provider.validateKey` [server/src/services/health.ts:97-103](). The probe is performed using the key's configured proxy if applicable via `withKeyProxy` [server/src/services/health.ts:97-97]().
4.  **State Update**: 
    *   **If valid**: Status is set to `healthy` and the `failureCount` for that `keyId` is cleared [server/src/services/health.ts:113-119]().
    *   **If invalid (401/403)**: Increments `failureCount` [server/src/services/health.ts:64-66](). If it reaches `CONSECUTIVE_FAILURES_TO_DISABLE` (3), the key is marked `enabled = 0` in the `api_keys` table [server/src/services/health.ts:68-70]().
    *   **If transport error**: Marks `last_health_error` but preserves the current status to avoid removing capacity due to transient network flakiness [server/src/services/health.ts:139-151]().

### Code-to-System Mapping: Health Service
| System Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Validation Loop** | `checkAllKeys()` | `[server/src/services/health.ts:178-178]()` |
| **Individual Check** | `checkKeyHealth(keyId)` | `[server/src/services/health.ts:83-83]()` |
| **Failure Tracker** | `failureCount: Map<number, number>` | `[server/src/services/health.ts:62-62]()` |
| **Concurrency Control**| `getHealthCheckConcurrency()` | `[server/src/services/health.ts:42-44]()` |

### Health Checker Execution Flow
```mermaid
graph TD
    subgraph "CodeEntitySpace [health.ts]"
        A["startHealthChecker(scheduler)"] --> B["checkAllKeys()"]
        B --> C["checkKeyHealth(keyId)"]
        C --> D["withKeyProxy()"]
        D --> E["provider.validateKey()"]
        E --> F{"isValid?"}
        F -- "Yes" --> G["Set status = 'healthy'"]
        F -- "No" --> H["recordInvalidFailure()"]
        H --> I{"Count >= 3?"}
        I -- "Yes" --> J["UPDATE api_keys SET enabled = 0"]
    end
```

Sources: `[server/src/services/health.ts:13-151]()`, `[server/src/routes/health.ts:63-80]()`

---

## Degradation Monitoring

The `degradation.ts` service monitors the overall health of the provider fleet. When a significant portion of providers fail simultaneously, the system enters a "degraded" state to protect the routing engine from wasting retry budgets on dead routes.

*   **Threshold**: Triggered if the ratio of healthy providers drops below `DEGRADED_HEALTHY_RATIO` (default 0.5) [server/src/services/degradation.ts:50-50]().
*   **Grace Periods**: Requires a sustained failure for `DEGRADED_ENTRY_GRACE_MS` (60s) to enter and `DEGRADED_EXIT_GRACE_MS` (120s) of health to exit [server/src/services/degradation.ts:56-59]().
*   **Behavior**: While `isDegraded()` is true, the router skips bandit exploration and sticks to known-healthy providers [server/src/services/degradation.ts:10-12]().

Sources: `[server/src/services/degradation.ts:4-153]()`

---

## Catalog Sync Service

The `catalog-sync` service keeps the local model catalog (metadata, intelligence ranks, and provider limits) aligned with the published FreeLLMAPI catalog.

### Synchronization Logic
*   **Cadence**: Runs twice daily (`SYNC_INTERVAL_MS`) [server/src/services/catalog-sync.ts:53-53]().
*   **Tiering**: Premium license holders receive the "live" tier; free users receive a monthly snapshot [server/src/services/catalog-sync.ts:25-28]().
*   **Security**: The catalog is verified against a pinned Ed25519 public key [server/src/services/catalog-sync.ts:44-47]().
*   **Precedence**: A catalog is only applied if its version is newer than `MIN_CATALOG_VERSION` [server/src/services/catalog-sync.ts:51-51]().

### Catalog Update Flow

```mermaid
graph TD
    subgraph "CatalogSyncPipeline [catalog-sync.ts]"
        A["Scheduler Trigger (12h)"] --> B["fetchCatalog()"]
        B --> C["verifySignature()"]
        C -- "Valid" --> D["Version Check"]
        D -- "Newer" --> E["applyCatalog()"]
        E --> F["Update models table"]
        E --> G["Update embedding_models table"]
        E --> H["Update media_models table"]
        E --> I["reinstateUpstreamRetiredCatalogModel()"]
    end
```

Sources: `[server/src/services/catalog-sync.ts:23-63]()`, `[server/src/services/catalog-sync.ts:162-180]()`, `[server/src/__tests__/services/catalog-sync.test.ts:103-130]()`

---

## Database Maintenance & Backups

The system ensures data integrity through automated maintenance and recovery tasks via `db-backup.ts` and `backups.ts`.

### DB Backup Pump
The system manages periodic backups of the SQLite database to a configured target (local path or Hugging Face). 
*   **Encryption**: Backups are AES-256-GCM encrypted using `FREEAPI_DB_BACKUP_KEY` or `ENCRYPTION_KEY` [server/src/lib/db-backup.ts:55-62]().
*   **Restoration**: Before initialization, `restoreDbBackupIfNeeded` checks if the primary file is missing and restores from the target if available [server/src/lib/db-backup.ts:204-204]().
*   **Hugging Face Integration**: Supports uploading to HF via the Commit API, encoding binary blobs as base64 [server/src/lib/db-backup.ts:129-152]().

```mermaid
graph LR
    subgraph "InfrastructureSpace [index.ts]"
        S["NodeScheduler [scheduler.ts]"] --> CS["startCatalogSync [catalog-sync.ts]"]
        CS --> DB["sqliteDatabase"]
        
        S --> HC["startHealthChecker [health.ts]"]
        HC --> VK["validateKey [base.ts]"]
        
        S --> BKP["startDbBackupPump [db-backup.ts]"]
        BKP --> HFT["uploadToHuggingFace [db-backup.ts]"]
    end
```

Sources: `[server/src/lib/db-backup.ts:1-180]()`, `[server/src/services/health.ts:145-155]()`, `[server/src/services/catalog-sync.ts:8-15]()`, `[server/src/index.ts:82-87]()`

---

## Quota Forecasting

The quota forecasting service provides insights into daily free-tier balances, aggregating provider-reported quota states to predict remaining capacity and warn of low balances. This helps prevent 429 errors by allowing agents to gate requests before sending them [server/src/services/quota-forecast.ts:10-12]().

### Forecasting Logic
*   **Metric Focus**: Primarily forecasts for `requests` metrics, as token pools have too much variability in reset semantics [server/src/services/quota-forecast.ts:57-58]().
*   **Data Source**: Aggregates data from `getQuotaStateForKeys()` [server/src/services/quota-forecast.ts:2-2]().
*   **Low Balance Thresholds**:
    *   `LOW_BALANCE_THRESHOLD`: Warns if less than 10% of the daily window remains [server/src/services/quota-forecast.ts:16-16]().
    *   `LOW_BALANCE_ABSOLUTE`: Warns if fewer than 20 requests remain, applicable only for limits above `LOW_BALANCE_ABSOLUTE_MIN_LIMIT` (200) [server/src/services/quota-forecast.ts:17-22]().
*   **Deduplication**: For shared account pools across multiple keys, the forecast dedupes to the *tightest* remaining quota [server/src/services/quota-forecast.ts:90-92]().
*   **Rate Estimation**: Estimates `rate_per_min` based on recent successful requests within `RATE_OBSERVATION_WINDOW_MINUTES` (10 minutes) [server/src/services/quota-forecast.ts:29-30](). Requires at least `MIN_FORECAST_REQUESTS` (3) to provide an honest estimate [server/src/services/quota-forecast.ts:31-31]().
*   **Estimated Exhaustion**: Calculates `estimated_exhaustion_at` based on `remaining` quota and `rate_per_min`, capped by the natural `reset_at` [server/src/services/quota-forecast.ts:97-117]().

### Quota Forecast Entry Structure
Each forecast entry (`QuotaForecastEntry`) includes:
*   `platform`: The provider platform (e.g., `groq`) [server/src/services/quota-forecast.ts:26-26]().
*   `pool`: A human-readable pool label (e.g., `groq::account`) [server/src/services/quota-forecast.ts:28-28]().
*   `used`, `remaining`, `limit`: Numeric values for quota consumption, remaining, and total limit [server/src/services/quota-forecast.ts:30-34]().
*   `remaining_pct`: Percentage of the window still available [server/src/services/quota-forecast.ts:36-36]().
*   `reset_at`: ISO timestamp of the window reset [server/src/services/quota-forecast.ts:38-38]().
*   `low_balance`: Boolean flag indicating if the quota is low [server/src/services/quota-forecast.ts:40-43]().
*   `seconds_until_reset`: Seconds until the quota resets [server/src/services/quota-forecast.ts:45-45]().
*   `rate_per_min`: Observed request rate in the last `RATE_OBSERVATION_WINDOW_MINUTES` [server/src/services/quota-forecast.ts:57-60]().
*   `estimated_exhaustion_at`: ISO timestamp of when the current window is expected to be exhausted [server/src/services/quota-forecast.ts:61-65]().

```mermaid
graph TD
    subgraph "QuotaForecastingService [quota-forecast.ts]"
        A["getQuotaStateForKeys()"] --> B["Filter requests metric and limits"]
        B --> C["getRecentQuotaActivity()"]
        C --> D["entryFor(QuotaObservationView, ratePerMin, now)"]
        D --> E["Calculate used, remaining_pct, low_balance"]
        E --> F["estimateExhaustionAt(remaining, ratePerMin, resetAt, now)"]
        F --> G["Deduplicate by pool"]
        G --> H["Sort by low_balance, then platform"]
        H --> I["QuotaForecastEntry[]"]
    end
```

Sources: `[server/src/services/quota-forecast.ts:1-110]()`, `[server/src/__tests__/services/quota-forecast.test.ts:1-119]()`

---

## Status and Readiness Probes

FreeLLMAPI exposes machine-readable endpoints for liveness and readiness checks, crucial for orchestrators and load balancers.

### Liveness Probe (`/livez`)
*   **Purpose**: Indicates if the process is running and fundamental dependencies are met [server/src/routes/status.ts:38-38]().
*   **Conditions**: Returns 200 if the database is reachable (`isDbReachable()`) and the encryption key is initialized (`isEncryptionKeyInitialized()`) [server/src/routes/status.ts:42-43](). Otherwise, returns 503 [server/src/routes/status.ts:47-53]().
*   **Response**: Includes `status`, `version`, `uptime_s`, and `checks` for DB and encryption key status [server/src/routes/status.ts:56-57]().

### Readiness Probe (`/readyz`)
*   **Purpose**: Indicates if the instance can serve requests, meaning at least one upstream provider is available [server/src/routes/status.ts:60-62]().
*   **Conditions**: Returns 200 if `ready_upstreams` (enabled keys with `healthy` or `unknown` status) is greater than 0 [server/src/routes/status.ts:70-80]().
*   **Reasons for 503**: Distinguishes between `db_unreachable`, `no_upstreams_configured`, `all_upstreams_rate_limited`, and `all_upstreams_unhealthy` [server/src/routes/status.ts:87-95]().

### Provider Status Endpoint (`/v1/providers`)
*   **Purpose**: Provides aggregate per-upstream state for smart routers, without exposing sensitive key material [server/src/routes/status.ts:108-110]().
*   **Authentication**: Requires the unified API key [server/src/routes/status.ts:113-116]().
*   **Data Included**:
    *   Per-platform key status rollup (enabled, healthy, unknown, invalid, error keys) [server/src/routes/status.ts:123-133]().
    *   Active cooldowns (rate limiting) rolled up to the platform, with the soonest resume time [server/src/routes/status.ts:137-145]().
    *   Most recent probe error per platform [server/src/routes/status.ts:148-159]().
    *   Best-effort request-quota headroom [server/src/routes/status.ts:162-168]().

### Probe Routing & Execution Flow
```mermaid
graph TD
    subgraph "StatusRouterCodeEntitySpace [status.ts]"
        A["GET /livez"] --> A1["isDbReachable()"]
        A1 --> A2["isEncryptionKeyInitialized()"]
        A2 --> A3["200 OK / 503 Unavailable"]

        B["GET /readyz"] --> B1["isDbReachable()"]
        B1 --> B2["Query api_keys table"]
        B2 --> B3["ready_upstreams > 0?"]
        B3 -- "No" --> B4["getSoonestCooldownExpiry()"]
        B4 --> B5["Return specific reason code"]

        C["GET /v1/providers"] --> C1["extractApiToken()"]
        C1 --> C2["timingSafeStringEqual(token, unifiedKey)"]
        C2 --> C3["Query api_keys and rate_limit_cooldowns"]
    end
```

Sources: `[server/src/routes/status.ts:1-168]()`, `[server/src/__tests__/routes/status.test.ts:1-107]()`

---

## Response Cache

The response cache is an opt-in, exact-match cache designed to reduce quota consumption and latency by serving identical requests from memory or disk without re-querying providers [server/src/services/cache.ts:1-8]().

### Design Principles
*   **Exact Match Only**: Keys are SHA-256 hashes of canonicalized requests, ensuring no fuzzy matching returns incorrect responses [server/src/services/cache.ts:10-13]().
*   **Request-based Keying**: The key is derived from the request content, not the route, maximizing hit rates for auto-routed traffic [server/src/services/cache.ts:14-17]().
*   **Opt-in**: Disabled by default, activated via `RESPONSE_CACHE` environment variable or `response_cache_enabled` setting [server/src/services/cache.ts:18-20]().
*   **Temperature-gated**: Only caches requests with `temperature` at or below `RESPONSE_CACHE_MAX_TEMPERATURE` (default 1.0), as high-temperature requests seek variety [server/src/services/cache.ts:21-23]().
*   **In-memory and Bounded**: Uses a size-capped LRU map (`cacheMaxEntries`) to prevent unbounded memory growth [server/src/services/cache.ts:24-26]().
*   **Optionally Durable**: Can persist entries to the `response_cache` SQLite table if `RESPONSE_CACHE_PERSIST` is enabled, allowing cache hits across restarts [server/src/services/cache.ts:27-33]().
*   **Fail-safe Reads**: Degrades gracefully to "no setting stored" if the DB is not yet initialized, preventing errors in the proxy hot path [server/src/services/cache.ts:34-36]() [server/src/services/cache.ts:59-65]().

### Cache Configuration
Configuration is read on each call to allow live toggling via the dashboard or tests [server/src/services/cache.ts:42-43]().
*   `CACHE_ENABLED_SETTING`: `response_cache_enabled` [server/src/services/cache.ts:68-68]().
*   `isCacheEnabled()`: Master switch, `response_cache_enabled` setting takes precedence over `RESPONSE_CACHE` env var [server/src/services/cache.ts:75-81]().
*   `cachePersistenceEnabled()`: Controls write-through to SQLite [server/src/services/cache.ts:89-90]().
*   `cacheTtlMs()`: Entry lifetime, default 1 hour [server/src/services/cache.ts:93-96]().
*   `cacheMaxTemperature()`: Maximum temperature for cacheable requests, default 1.0 [server/src/services/cache.ts:100-103]().
*   `cacheMaxEntries()`: Hard cap on stored entries, default 5000 [server/src/services/cache.ts:107-110]().

### Per-request Directives
The `X-FreeLLM-Cache` header (`on`|`off`) and standard `Cache-Control: no-store` allow callers to override the global cache setting for a single request [server/src/services/cache.ts:119-137](). `cacheActive()` resolves the final cache status [server/src/services/cache.ts:140-144]().

### Canonical Key Generation
`computeCacheKey()` generates a deterministic SHA-256 hash of the request, ensuring consistent keying regardless of object key order or default-valued sampling parameters [server/src/services/cache.ts:146-148]() [server/src/__tests__/services/cache.test.ts:73-78](). It distinguishes between different models, sampling parameters, tools, and response formats [server/src/__tests__/services/cache.test.ts:86-163]().

### Cache Interaction Flow
```mermaid
graph TD
    subgraph "ResponseCacheService [cache.ts]"
        A["Incoming Request"] --> B{"cacheActive(directive)?"}
        B -- "No" --> C["Bypass Cache"]
        B -- "Yes" --> D["computeCacheKey(request)"]
        D --> E{"getCachedResponse(key)?"}
        E -- "Hit" --> F["Serve from Cache (X-FreeLLM-Cache: HIT)"]
        E -- "Miss" --> G["Forward to Provider"]
        G --> H["Provider Response"]
        H --> I{"isCacheableTemperature(temp)?"}
        I -- "Yes" --> J["storeCachedResponse(key, response)"]
        I -- "No" --> K["Do Not Cache"]
    end
```

Sources: `[server/src/services/cache.ts:1-148]()`, `[server/src/__tests__/services/cache.test.ts:1-165]()`, `[server/src/__tests__/routes/proxy-cache.test.ts:129-145]()`

---

## Idempotency Key Service

The Idempotency Key service provides safe retries for non-streaming chat completions, preventing duplicate requests from consuming additional provider quota [docs/en/api/02-idempotency.md:7-7]().

### Key Concepts
*   **`Idempotency-Key` Header**: Clients provide an opaque token in this header for non-streaming requests [docs/en/api/02-idempotency.md:13-16]().
*   **Normalization**: The key is trimmed, length-checked (max 255 UTF-8 bytes), and only the first value is used if repeated [docs/en/api/02-idempotency.md:19-24]().
*   **SHA-256 Hashing**: Only a SHA-256 hash of the key is stored, not the raw key [docs/en/api/02-idempotency.md:25-26]().
*   **Non-streaming Only**: Idempotency is bypassed for streaming requests (`stream: true`) [docs/en/api/02-idempotency.md:27-28]().
*   **Fingerprint Composition**: A `request_fingerprint` (SHA-256 of canonicalized `model`, `messages`, and sampling parameters) is used to detect content changes for the same key [docs/en/api/02-idempotency.md:51-70]().
*   **TTL**: Claims expire after `IDEMPOTENCY_TTL_MS` (default 24 hours) [docs/en/api/02-idempotency.md:86-91]().

### States and Behavior
*   **`miss`**: No unexpired claim found, or DB unavailable. Proceeds normally; if successful, the response is stored [docs/en/api/02-idempotency.md:36-37]().
*   **`replay`**: An unexpired claim with a matching `request_fingerprint` is found. The stored response is replayed with `X-Routed-Via: idempotency`, consuming zero provider quota [docs/en/api/02-idempotency.md:38-39]().
*   **`409 conflict`**: An unexpired claim exists, but the `request_fingerprint` differs. A `409 Conflict` error is returned, indicating the client reused a key with different content [docs/en/api/02-idempotency.md:40-41]().
*   **No In-flight Deduplication**: Requests arriving while an original is still running are not coalesced; both execute, and the last one to store its result wins [docs/en/api/02-idempotency.md:77-82]().

### Idempotency Flow
```mermaid
graph TD
    subgraph "IdempotencyService [idempotency.ts]"
        A["Incoming POST /v1/chat/completions"] --> B{"stream: true?"}
        B -- "Yes" --> C["Bypass Idempotency"]
        B -- "No" --> D["normalizeIdempotencyKey(header)"]
        D --> E["hashIdempotencyKey(key)"]
        E --> F["computeIdempotencyFingerprint(request)"]
        F --> G["lookupIdempotencyReplay(keyHash, fingerprint)"]
        G -- "Replay" --> H["Serve Stored Response (X-Routed-Via: idempotency)"]
        G -- "Conflict" --> I["Return 409 Conflict"]
        G -- "Miss" --> J["Forward to Provider"]
        J --> K["Provider Response"]
        K --> L{"finish_reason !== 'length'?"}
        L -- "Yes" --> M["storeIdempotencyResult(keyHash, fingerprint, response)"]
        L -- "No" --> N["Do Not Store (truncated)"]
    end
```

Sources: `[docs/en/api/02-idempotency.md:1-125]()`, `[docs/zh-cn/api/02-idempotency.md:1-125]()`

---

## Service Lifecycle Summary

| Service | Key Logic File | Interval | Purpose |
| :--- | :--- | :--- | :--- |
| **Health Checker** | `health.ts` | ~5 Min (Jittered) | Validate API key status and auto-disable bad keys |
| **Catalog Sync** | `catalog-sync.ts` | 12 Hours | Update model metadata, intelligence ranks, and provider limits |
| **Degradation State** | `degradation.ts` | Post-Health Pass | Monitor healthy provider ratio and flip gateway state |
| **DB Backup Pump** | `db-backup.ts` | 5 Min (Default) | Encrypt and upload DB snapshots to remote targets |
| **Quota Forecasting** | `quota-forecast.ts` | On-demand | Aggregate provider quota states to predict remaining capacity |
| **Response Cache** | `cache.ts` | LRU / TTL | Store and replay exact-match responses to save quota and latency |
| **Idempotency Key** | `idempotency.ts` | TTL (24h) | Provide safe retries for non-streaming requests, preventing duplicate quota use |

Sources: `[server/src/services/health.ts:13-20]()`, `[server/src/services/catalog-sync.ts:53-54]()`, `[server/src/services/degradation.ts:106-107]()`, `[server/src/services/quota-forecast.ts:1-110]()`, `[server/src/services/cache.ts:93-96]()`, `[docs/en/api/02-idempotency.md:86-91]()`

---

# Page: Prompt Compression Pipeline

# Prompt Compression Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/__tests__/services/compression.test.ts](server/src/__tests__/services/compression.test.ts)
- [server/src/services/compression/engines/toolfilter.ts](server/src/services/compression/engines/toolfilter.ts)
- [server/src/services/compression/preservation.ts](server/src/services/compression/preservation.ts)
- [server/vitest.config.ts](server/vitest.config.ts)

</details>



The prompt-compression subsystem is an optional feature designed to reduce request sizes before they reach LLM providers, saving token costs and reducing latency while preserving critical data types such as code, error messages, file paths, numbers, and tool definitions [client/src/i18n/locales/en.json:113-114](). Controlled via configuration settings and runtime headers, the pipeline dispatches requests through specialized transformation engines and verifies safety invariants via a fidelity gate.

Sources: [client/src/i18n/locales/en.json:113-114](), [server/src/__tests__/services/compression.test.ts:4-27]()

---

## Overview and Modes

The pipeline evaluates requests prior to routing. The active compression mode is determined by combining persistent server settings, environment variables, and per-request headers via `resolveCompressionMode()` and `parseCompressionDirective()` [server/src/__tests__/services/compression.test.ts:4-10]().

The operational modes include:
*   **Off**: Requests pass through untouched [client/src/i18n/locales/en.json:118-118]().
*   **Lossless**: Removes only duplicated and redundant text, guaranteeing no information loss [client/src/i18n/locales/en.json:119-119]().
*   **Standard**: Extends lossless reduction by shortening tool outputs [client/src/i18n/locales/en.json:120-120]().
*   **Aggressive**: Maximizes savings by condensing older conversation turns and applying strict budgeting [client/src/i18n/locales/en.json:121-121]().

An auto-trigger mechanism automatically promotes requests exceeding a configured estimated token count to aggressive mode [client/src/i18n/locales/en.json:141-142](). Additionally, prefix freezing detects recurring system prompt prefixes (e.g., seen $\ge 3$ times) and bypasses re-compression to preserve provider-side prompt caching [client/src/i18n/locales/en.json:143-144]().

Sources: [server/src/__tests__/services/compression.test.ts:4-10](), [client/src/i18n/locales/en.json:118-144]()

---

## Compression Engines and Pipeline Architecture

The pipeline (`compressRequest` in `server/src/services/compression/pipeline.ts` [server/src/__tests__/services/compression.test.ts:18-21]()) coordinates modular transformation engines configured via `getCompressionConfig()` and `setCompressionConfig()` [server/src/__tests__/services/compression.test.ts:4-10](). Each engine targets specific content domains:

*   **Repeated blocks (`engineDedup`)**: Replaces previously encountered text segments with compact references [client/src/i18n/locales/en.json:125-126]().
*   **Whitespace cleanup (`engineLite`)**: Trims trailing spaces, collapses repeated blank lines, and drops duplicate system messages [client/src/i18n/locales/en.json:127-128]().
*   **Superseded file reads (`engineReadLifecycle`)**: Replaces earlier file read outputs with summary markers when the same file is read or edited again [client/src/i18n/locales/en.json:129-130]().
*   **Tool output filter (`engineToolfilter`)**: Shortens tool and command execution outputs (builds, tests) while protecting error lines and stack traces (`applyRule` in `server/src/services/compression/engines/toolfilter.ts` [server/src/services/compression/engines/toolfilter.ts:106-156]()).
*   **JSON tables (`engineJsoncompact`)**: Re-encodes uniform JSON arrays into compact, reversible tabular strings (`encodeJsonTable` / `decodeJsonTables` [server/src/__tests__/services/compression.test.ts:22-25]()).
*   **Relevance filter (`engineRelevance`)**: Drops sentences least relevant to the latest message once size budgets are exceeded [client/src/i18n/locales/en.json:135-136]().
*   **Older turns (`engineAging`)**: Summarizes conversation turns outside the recent sliding window [client/src/i18n/locales/en.json:137-138]().
*   **Token ceiling (`engineHardBudget`)**: Iteratively drops lowest-value lines until hard token limits are satisfied [client/src/i18n/locales/en.json:139-140]().

```mermaid
graph TD
    IncomingAPIRequest["IncomingAPIRequest"] --> ResolveModeConfig["resolveCompressionMode"];
    ResolveModeConfig --> CompressRequestFunc["compressRequest"];
    CompressRequestFunc --> ScanSpans["scanProtectedSpans"];
    ScanSpans --> ToolFilterEngine["toolfilter"];
    ToolFilterEngine --> ApplyRuleFunc["applyRule"];
    ApplyRuleFunc --> CheckFidelityFunc["checkFidelity"];
    CheckFidelityFunc --> CompressedPayload["CompressedPayload"];
```
Title: "Pipeline Execution Mapping Natural Language to Code Entities"

Sources: [server/src/__tests__/services/compression.test.ts:18-25](), [server/src/services/compression/engines/toolfilter.ts:106-156]()

---

## Preservation Rules and Fidelity Gate

To prevent semantic corruption, the pipeline scans text for protected spans prior to transformation (`scanProtectedSpans` and `hasProtectedSpan` in `server/src/services/compression/preservation.ts` [server/src/services/compression/preservation.ts:56-113]()). 

The rule set (`RULES`) protects 12 distinct categories:
1. `fenced-code` (`/```[\s\S]*?```/g`) [server/src/services/compression/preservation.ts:21-22]()
2. `inline-code` (`/`[^`\n]+`/g`) [server/src/services/compression/preservation.ts:23-23]()
3. `url` (`/\bhttps?:\/\/[^\s<>()]+/gi`) [server/src/services/compression/preservation.ts:24-24]()
4. `path` (`/(?:\b[A-Za-z]:\\(?:[^\\\s:"<>|?*]+\\)*[^\\\s:"<>|?*]*|\B~?\/(?:[\w.@%+~=-]+\/)*[\w.@%+~=-]+|\B\.{1,2}\/(?:[\w.@%+~=-]+\/)*[\w.@%+~=-]+)/g`) [server/src/services/compression/preservation.ts:25-25]()
5. `json-key` (`/"(?:\\.|[^"\\])+"\s*:/g`) [server/src/services/compression/preservation.ts:26-26]()
6. `number` (`/(?<![\w])[-+]?(?:0[xX][0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)(?![\w])/g`) [server/src/services/compression/preservation.ts:27-27]()
7. `stack-trace` (`/^\s*at\s+.+$/gm`) [server/src/services/compression/preservation.ts:28-28]()
8. `diff-hunk` (`/^@@[^\n]*@@[^\n]*$/gm`) [server/src/services/compression/preservation.ts:29-29]()
9. `key-value` (`/\b[A-Za-z_][A-Za-z0-9_.-]*=(?:"[^"]*"|'[^']*'|[^\s]+)/g`) [server/src/services/compression/preservation.ts:30-30]()
10. `error` (`/^.*\b(?:error|exception|fatal|failed|failure|traceback|panic)\b.*$/gim`) [server/src/services/compression/preservation.ts:31-31]()
11. `constraint` (`/^.*\b(?:must(?:\s+not)?|do\s+not|don't|never|always|require(?:d|ment|ments)?|constraint|important|warning|security|permission|authorization|forbidden|prohibited)\b.*$/gim`) [server/src/services/compression/preservation.ts:32-37]()

The **Fidelity Gate** (`checkFidelity` in `server/src/services/compression/fidelity-gate.ts` [server/src/__tests__/services/compression.test.ts:11-11]()) validates compressed outputs against the original input. Any transformation that drops protected numbers, modifies JSON keys, strips diff hunks, or results in payload inflation is automatically rejected.

Sources: [server/src/services/compression/preservation.ts:21-37](), [server/src/__tests__/services/compression.test.ts:11-143]()

---

## Data Flow and Settings UI Integration

The compression subsystem exposes configuration and live preview capabilities via REST endpoints managed by the settings router (`server/src/routes/settings.ts`).

```mermaid
graph TD
    SettingsUICompressionTab["SettingsUICompressionTab"] --> LivePreviewComponent["LivePreviewComponent"];
    LivePreviewComponent --> SettingsRouter["SettingsRouter"];
    SettingsRouter --> GetConfig["getCompressionConfig"];
    SettingsRouter --> SetConfig["setCompressionConfig"];
    SettingsRouter --> CompressReq["compressRequest"];
    CompressReq --> CheckFidelity["checkFidelity"];
```
Title: "Settings UI and Preview Data Flow Architecture"

Sources: [server/src/__tests__/services/compression.test.ts:4-27](), [client/src/i18n/locales/en.json:106-150]()

---

# Page: Routing Engine

# Routing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/01-rest-api.md](docs/api/01-rest-api.md)
- [server/src/__tests__/lib/task-type.test.ts](server/src/__tests__/lib/task-type.test.ts)
- [server/src/__tests__/routes/reasoning-only-failover.test.ts](server/src/__tests__/routes/reasoning-only-failover.test.ts)
- [server/src/__tests__/routes/settings-task-weight-share.test.ts](server/src/__tests__/routes/settings-task-weight-share.test.ts)
- [server/src/__tests__/services/model-listing-execution-status.test.ts](server/src/__tests__/services/model-listing-execution-status.test.ts)
- [server/src/__tests__/services/router-bandit.test.ts](server/src/__tests__/services/router-bandit.test.ts)
- [server/src/__tests__/services/router-task-type.test.ts](server/src/__tests__/services/router-task-type.test.ts)
- [server/src/__tests__/services/scoring.test.ts](server/src/__tests__/services/scoring.test.ts)
- [server/src/lib/inbound-chat.ts](server/src/lib/inbound-chat.ts)
- [server/src/lib/task-type.ts](server/src/lib/task-type.ts)
- [server/src/routes/anthropic.ts](server/src/routes/anthropic.ts)
- [server/src/routes/proxy.ts](server/src/routes/proxy.ts)
- [server/src/routes/responses.ts](server/src/routes/responses.ts)
- [server/src/routes/settings.ts](server/src/routes/settings.ts)
- [server/src/services/model-listing.ts](server/src/services/model-listing.ts)
- [server/src/services/router.ts](server/src/services/router.ts)
- [server/src/services/scoring.ts](server/src/services/scoring.ts)

</details>



The Routing Engine is the core decision-making layer of FreeLLMAPI. It selects the optimal provider and model for every incoming request based on availability, performance history, and user-defined strategies. Instead of a static configuration, the engine dynamically adjusts to provider outages, rate limits, and token budgets in real-time.

As a parent page, this section provides a high-level overview of how requests are routed across providers, while detailed implementations for specific routing concerns are covered in the child pages.

Sources: [server/src/services/router.ts:1-160]()

## System Overview

The engine evaluates a **Fallback Chain**—a prioritized list of models derived from the global catalog, configured API keys, and active profiles [server/src/services/router.ts:151-170](). When a request arrives, the engine filters this chain against request requirements (such as vision support, tool-calling, or context window limits) and applies scoring strategies to select the best candidate.

### Request Routing Flow

The following diagram illustrates the transition from an API request to the specific code entities that resolve it, bridging natural language input to concrete service modules.

**Routing Logic to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language / API Space"
        APIRequest["POST /v1/chat/completions"]
        APIRequest --> routeRequestCall["routeRequest()"]
    end

    subgraph "Routing Engine (Code Space)"
        routeRequestCall -- "server/src/services/router.ts" --> ScoringStrategy["Scoring Strategy (Bandit/Manual)"]
        ScoringStrategy -- "server/src/services/scoring.ts" --> CanMakeRequest["canMakeRequest()"]
        CanMakeRequest -- "server/src/services/ratelimit.ts" --> GetProvider["getProvider()"]
        GetProvider -- "server/src/providers/index.ts" --> BaseProviderInstance["BaseProvider Instance"]
    end

    subgraph "Execution Space"
        BaseProviderInstance --> RunFallbackLoop["runFallbackLoop()"]
        RunFallbackLoop -- "server/src/lib/fallback-loop.ts" --> UpstreamAPICall["Upstream API Call"]
    end
```
Sources: [server/src/services/router.ts:1-50](), [server/src/providers/index.ts:1-10](), [server/src/services/ratelimit.ts:6-17](), [server/src/services/scoring.ts:25-54]()

## Core Routing Concerns

The routing architecture is divided into four modular subsystems, each detailed in its respective child page:

1.  **Fallback Chain, Routing Strategies & Profiles** (#3.1) — Covers how the fallback chain is built, routing strategies, Multi-Armed Bandit scoring via Thompson sampling, task-type weighting, and named profiles. For details, see [Fallback Chain, Routing Strategies & Profiles](#3.1).
2.  **Rate Limiting & Cooldown Ledger** (#3.2) — Sliding-window rate-limit tracking (RPM/RPD/TPM/TPD), cooldown ladder execution, dynamic limit discovery, and provider-wide daily caps. For details, see [Rate Limiting & Cooldown Ledger](#3.2).
3.  **Fallback Loop & Error Classification** (#3.3) — The `runFallbackLoop` control-flow engine handling serial retries, error taxonomy, wall-clock budgets, and auth key rotation. For details, see [Fallback Loop & Error Classification](#3.3).
4.  **Sticky Sessions & Context Handoff** (#3.4) — Multi-turn conversation pinning via `X-Session-Id`, reasoning memory preservation, and automated system message injection on model switches. For details, see [Sticky Sessions & Context Handoff](#3.4).

Sources: [server/src/services/router.ts:19-28](), [server/src/services/scoring.ts:25-54]()

## The Routing Decision Matrix

The core `routeRequest` function performs validation steps across candidates before dispatch [server/src/services/router.ts:1-50]():

| Step | Entity / Function | Responsibility |
| :--- | :--- | :--- |
| **Filter** | `context_window` | Skips models where estimated prompt tokens exceed the window limit |
| **Validate** | `supports_vision` | Ensures the model supports multimodal image inputs if present |
| **Check** | `isOnCooldown` | Excludes models currently cooling down from recent 429 responses [server/src/services/ratelimit.ts:8]() |
| **Guardrail** | `canUseTokens` | Rejects models if projected consumption violates RPD/TPD limits [server/src/services/ratelimit.ts:11]() |
| **Score** | `combineScore` | Computes final weights across Intelligence, Speed, and Reliability [server/src/services/scoring.ts:23]() |

### Database-Driven Routing Resolution

The routing engine queries SQLite persistence tables to assemble candidate chains and calculate runtime scores.

**Database-Driven Routing Resolution**
```mermaid
graph LR
    subgraph "Database (SQLite Storage)"
        ModelsTable["models (table)"]
        FallbackConfigTable["fallback_config (table)"]
        ApiKeysTable["api_keys (table)"]
        ProfileModelsTable["profile_models (table)"]
    end

    subgraph "Execution & Logic (server/src/services/router.ts)"
        DatabaseQueries["Database Queries"]
        ScoringCalculation["Scoring & Bandit Calculation"]
        RouteResultDispatchTarget["RouteResult Dispatch Target"]
        SummarizeExhaustion["summarizeExhaustion()"]
    end

    ModelsTable --> DatabaseQueries
    FallbackConfigTable --> DatabaseQueries
    ApiKeysTable --> DatabaseQueries
    ProfileModelsTable --> DatabaseQueries

    DatabaseQueries --> ScoringCalculation
    ScoringCalculation --> RouteResultDispatchTarget
    RouteResultDispatchTarget -- "Empty Pool" --> SummarizeExhaustion
```
Sources: [server/src/services/router.ts:1-150]()

## Diagnostics and Exhaustion

When no models are available to serve a request, the engine throws a `RouteError` containing per-model disposition diagnostics [server/src/services/router.ts:47-60](). The `summarizeExhaustion` utility groups rejections into actionable buckets (such as rate limits, missing keys, or context overflow) and appends a human-readable reset ETA via `formatResetEta` [server/src/services/router.ts:62-129]().

Sources: [server/src/services/router.ts:47-129]()

---

# Page: Fallback Chain, Routing Strategies & Profiles

# Fallback Chain, Routing Strategies & Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/dev/mockApi.ts](client/dev/mockApi.ts)
- [client/src/components/chain-manager.test.ts](client/src/components/chain-manager.test.ts)
- [client/src/components/chain-manager.tsx](client/src/components/chain-manager.tsx)
- [client/src/components/token-usage-bar.tsx](client/src/components/token-usage-bar.tsx)
- [client/src/lib/budget-legend.test.ts](client/src/lib/budget-legend.test.ts)
- [client/src/lib/budget-legend.ts](client/src/lib/budget-legend.ts)
- [client/src/pages/FallbackPage.tsx](client/src/pages/FallbackPage.tsx)
- [client/src/pages/FusionPage.tsx](client/src/pages/FusionPage.tsx)
- [client/src/pages/KeysPage.tsx](client/src/pages/KeysPage.tsx)
- [docs/api/01-rest-api.md](docs/api/01-rest-api.md)
- [server/src/__tests__/helpers/chain.ts](server/src/__tests__/helpers/chain.ts)
- [server/src/__tests__/lib/budget.test.ts](server/src/__tests__/lib/budget.test.ts)
- [server/src/__tests__/lib/task-type.test.ts](server/src/__tests__/lib/task-type.test.ts)
- [server/src/__tests__/routes/anthropic.test.ts](server/src/__tests__/routes/anthropic.test.ts)
- [server/src/__tests__/routes/fallback.test.ts](server/src/__tests__/routes/fallback.test.ts)
- [server/src/__tests__/routes/profiles-chains.test.ts](server/src/__tests__/routes/profiles-chains.test.ts)
- [server/src/__tests__/routes/routing-semantics.test.ts](server/src/__tests__/routes/routing-semantics.test.ts)
- [server/src/__tests__/routes/settings-task-weight-share.test.ts](server/src/__tests__/routes/settings-task-weight-share.test.ts)
- [server/src/__tests__/services/anthropic-map.test.ts](server/src/__tests__/services/anthropic-map.test.ts)
- [server/src/__tests__/services/model-listing-execution-status.test.ts](server/src/__tests__/services/model-listing-execution-status.test.ts)
- [server/src/__tests__/services/router-bandit.test.ts](server/src/__tests__/services/router-bandit.test.ts)
- [server/src/__tests__/services/router-key-bandit.test.ts](server/src/__tests__/services/router-key-bandit.test.ts)
- [server/src/__tests__/services/router-priority-penalty.test.ts](server/src/__tests__/services/router-priority-penalty.test.ts)
- [server/src/__tests__/services/router-task-type.test.ts](server/src/__tests__/services/router-task-type.test.ts)
- [server/src/__tests__/services/scoring.test.ts](server/src/__tests__/services/scoring.test.ts)
- [server/src/lib/budget.ts](server/src/lib/budget.ts)
- [server/src/lib/task-type.ts](server/src/lib/task-type.ts)
- [server/src/routes/fallback.ts](server/src/routes/fallback.ts)
- [server/src/routes/profiles.ts](server/src/routes/profiles.ts)
- [server/src/routes/settings.ts](server/src/routes/settings.ts)
- [server/src/services/anthropic-map.ts](server/src/services/anthropic-map.ts)
- [server/src/services/model-listing.ts](server/src/services/model-listing.ts)
- [server/src/services/profile-models.ts](server/src/services/profile-models.ts)
- [server/src/services/scoring.ts](server/src/services/scoring.ts)

</details>



## Purpose and Scope
This document details the routing engine architecture in FreeLLMAPI, covering fallback chain construction, model unification, routing strategies, Multi-Armed Bandit (MAB) scoring via Thompson sampling, task-type weighting, named profiles, and the `FallbackPage` user interface.

Sources: [server/src/services/router.ts:1-43](), [server/src/services/scoring.ts:1-35]()

## The Fallback Chain

The fallback chain defines the ordered sequence of models attempted for an inbound request. If a primary model fails due to rate limits, authentication issues, or provider outages, the request automatically falls back to subsequent models in the chain.

### Chain Construction & Unification
FreeLLMAPI uses a unification layer to group identical logical models served by different providers (e.g., Groq, Cerebras, Google) into single operational entities while maintaining provider-specific routing bindings [server/src/services/model-groups.ts:2-15]().

1.  **Normalization**: Display names are normalized to strip provider suffixes [client/src/lib/model-groups.ts:10-12]().
2.  **Grouping**: Models are mapped to a shared `groupKey` [client/src/lib/model-groups.ts:13-15]().
3.  **Dispatch Resolution**: When a client requests a unified model slug, `resolveRequestedIdForDispatch` resolves it to all eligible member models across providers [server/src/services/model-groups.ts:241-260]().

### Data Flow: Request to Provider
The following diagram maps natural language routing concepts to core TypeScript functions and execution entities in the routing subsystem (`routeRequest`, `getActiveProfileId`, `resolveRequestedIdForDispatch`, `combineScore`, `runFallbackLoop`).

```mermaid
graph TD
    InboundRequestEndpoint["/v1/chat/completions"] --> ModelResolution[resolveRequestedIdForDispatch]
    ModelResolution --> RouterDispatch[routeRequest]
    RouterDispatch --> ProfileLookup[getActiveProfileId]
    ProfileLookup --> DatabaseProfileMapping[profile_models]
    DatabaseProfileMapping --> BanditScoreCalculation[combineScore]
    BanditScoreCalculation --> SortedCandidateListFormation[ChainRow]
    SortedCandidateListFormation --> SerialRetryEngine[runFallbackLoop]
    SerialRetryEngine --> UpstreamAttempt[BaseProvider.chatCompletion]
```
Sources: [server/src/services/router.ts:358-400](), [server/src/services/model-groups.ts:241-260](), [server/src/services/profile-models.ts:29-29]()

Sources: [server/src/services/router.ts:1-43](), [server/src/services/model-groups.ts:2-15]()

## Routing Strategies

The system supports multiple execution strategies governed by the `RoutingStrategy` type [server/src/services/scoring.ts:34]().

| Strategy | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Priority (Manual)** | Strictly respects user-defined chain order in the dashboard. | Uses `priority ASC` from `profile_models` or `fallback_config` [server/src/routes/fallback.ts:124-142](). |
| **Balanced** | Balanced blend of reliability, speed, and intelligence. | Bandit weights: `rel: 0.5, spd: 0.25, int: 0.25` [server/src/services/scoring.ts:46](). |
| **Smartest** | Favors models with higher catalog `intelligence_rank`. | Bandit weights: `rel: 0.35, spd: 0.1, int: 0.55` [server/src/services/scoring.ts:49](). |
| **Fastest** | Favors models offering high throughput and low TTFB. | Bandit weights: `rel: 0.35, spd: 0.55, int: 0.1` [server/src/services/scoring.ts:51](). |
| **Reliable** | Maximizes weight on historical error-free completion rates. | Bandit weights: `rel: 0.7, spd: 0.15, int: 0.15` [server/src/services/scoring.ts:53](). |
| **Custom** | Custom operator-defined weights across the three axes. | Persisted via `setCustomWeights` [server/src/routes/fallback.ts:75-82](). |

### Peak Hours Adjustment
During operator-declared peak windows (`PeakHoursConfig`), the router shifts weight from `speed` to `reliability` to mitigate free-relay congestion [server/src/services/scoring.ts:61-67](). This is evaluated via `peakAdjustedWeights` in an explicit IANA timezone [server/src/services/scoring.ts:239-258]().

Sources: [server/src/services/scoring.ts:36-54](), [server/src/routes/fallback.ts:40-62](), [server/src/services/router.ts:18-28]()

## Multi-Armed Bandit Scoring, Thompson Sampling & Task-Type Weighting

Except for the `priority` mode, model selection relies on a Multi-Armed Bandit (MAB) scoring framework combined with task-type weighting.

### The Scoring Formula
The effective score for a model combines weighted axes with runtime guardrail multipliers [server/src/services/scoring.ts:1-23]():

$$Score = (W_{rel} \cdot S_{rel} + W_{spd} \cdot S_{spd} + W_{int} \cdot S_{int}) \cdot F_{headroom} \cdot F_{rateLimit}$$

*   **Reliability ($S_{rel}$)**: Computed via **Thompson Sampling** on a Beta posterior (`reliabilityPosterior`, `expectedReliability`) [server/src/services/scoring.ts:265-274]().
*   **Speed ($S_{spd}$)**: Blends token throughput and Time-to-First-Byte (TTFB) latency (`speedScore`) [server/src/services/scoring.ts:315-321]().
*   **Intelligence ($S_{int}$)**: Normalized composite score derived from `intelligence_rank` and size tiers (`intelligenceComposite`) [server/src/services/scoring.ts:348-352]().
*   **Headroom Factor ($F_{headroom}$)**: Gracefully penalizes models nearing quota exhaustion (`headroomFactor`) [server/src/services/scoring.ts:363-376]().
*   **Rate Limit Factor ($F_{rateLimit}$)**: Downranks models currently encountering HTTP 429 pressure (`rateLimitFactor`) [server/src/services/scoring.ts:379-385]().
*   **Task-Type Weighting**: Dynamically adjusts preset weights depending on classification of the incoming payload (e.g., coding, reasoning, extraction) via `taskAdjustedWeights` [server/src/services/scoring.ts:8-10]().

### Key Selection Strategy
Distinct from model-level ranking, key selection among multi-key platform pools uses either `auto` (bandit/round-robin) or `least-remaining` (prioritizing keys with highest observed quota headroom) (`KeySelectionStrategy`) [server/src/services/scoring.ts:36-42]().

### Mapping Natural Language Space to Scoring Entities
The following diagram connects conceptual scoring metrics to their executing TypeScript functions.

```mermaid
graph TD
    ReliabilityAxis[reliabilityPosterior] -->|ExpectedValue| ThompsonSampling[expectedReliability]
    SpeedAxis[speedScore] -->|ThroughputAndTTFB| CombinedScore[combineScore]
    IntelligenceAxis[intelligenceComposite] -->|NormalizedRank| CombinedScore
    HeadroomGuardrail[headroomFactor] -->|TokenFraction| EffectiveScore[EffectiveScore]
    RateLimitGuardrail[rateLimitFactor] -->|PressureFactor| EffectiveScore
    CombinedScore --> EffectiveScore
    TaskTypeWeighting[taskAdjustedWeights] --> CombinedScore
```
Sources: [server/src/services/scoring.ts:25-54](), [server/src/services/router.ts:517-540](), [server/src/services/ratelimit.ts:6-17](), [server/src/services/scoring.ts:400-420]()

Sources: [server/src/services/scoring.ts:1-54](), [server/src/services/router.ts:517-540]()

## Named Profiles

Profiles allow operators to maintain multiple independent fallback configurations.

### Profile CRUD & Active Switching
*   **Storage**: Stored in the `profiles` table, bound to model lists in `profile_models` [server/src/routes/fallback.ts:124-138]().
*   **Active Resolution**: `getActiveProfileId` queries the persistent settings table to resolve the active profile context [server/src/services/profile-models.ts:15-20]().
*   **Chain Selection**: The router queries `profile_models` if an active profile is set, falling back to global `fallback_config` otherwise [server/src/routes/fallback.ts:140-165]().

Sources: [server/src/services/profile-models.ts:5-20](), [server/src/routes/fallback.ts:124-165]()

## FallbackPage & UI Components

The `FallbackPage` React component provides the frontend interface for managing chains, strategies, and profiles [client/src/pages/FallbackPage.tsx:94-118]().

### Key UI Features
*   **Strategy Selector**: Switches strategy presets or custom weight sliders [client/src/pages/FallbackPage.tsx:54-61]().
*   **Drag-and-Drop Reordering**: Uses `@dnd-kit/core` to reorder chains in manual `priority` mode [client/src/pages/FallbackPage.tsx:4-17]().
*   **Penalty Inspector**: Diagnostic view surfacing active model cooldowns and rate-limit penalties [client/src/pages/FallbackPage.tsx:48]().
*   **Token Usage Bar**: Visualizes aggregate monthly token budgets and model-level allocation (`TokenUsageBar`) [client/src/components/token-usage-bar.tsx:14-127]().

```mermaid
graph TD
    subgraph ClientUIComponents
        FallbackPage[FallbackPage.tsx]
        CustomWeightsPopover[custom-weights-popover.tsx]
        PenaltyInspector[penalty-inspector.tsx]
        ChainManager[chain-manager.tsx]
        TokenUsageBar[token-usage-bar.tsx]
    end

    subgraph ServerEndpointsAndServices
        fallbackRouter[routes/fallback.ts]
        scoringService[services/scoring.ts]
        routerService[services/router.ts]
        profileModelsService[services/profile-models.ts]
    end

    FallbackPage -->|GET /api/fallback| fallbackRouter
    FallbackPage -->|PUT /api/fallback/routing| fallbackRouter
    ChainManager -->|GET /api/profiles| profileModelsService
    PenaltyInspector -->|GET /api/fallback/penalty-inspector| fallbackRouter
    fallbackRouter --> scoringService
    fallbackRouter --> routerService
    fallbackRouter --> profileModelsService
```
Sources: [client/src/pages/FallbackPage.tsx:92-161](), [server/src/routes/fallback.ts:25-38](), [client/src/components/chain-manager.tsx:1-20](), [client/src/components/token-usage-bar.tsx:27-113]()

Sources: [client/src/pages/FallbackPage.tsx:1-60](), [client/src/components/chain-manager.tsx:1-50]()

## Diagnostics and Error Handling

When all candidates in a fallback chain are exhausted, the router throws a `RouteError` containing structured per-model failure diagnostics [server/src/services/router.ts:45-60]().

The `summarizeExhaustion` function aggregates these failure reasons into human-readable buckets [server/src/services/router.ts:82-129]():
*   `rate-limited or on cooldown`: Rate limits (`rpm`, `tpm`) or active cooldowns [server/src/services/router.ts:111]().
*   `no usable key configured`: Missing enabled, healthy decryption keys [server/src/services/router.ts:105]().
*   `prompt too large for the model`: Request token length exceeds context window limits [server/src/services/router.ts:106]().

Sources: [server/src/services/router.ts:45-129](), [server/src/__tests__/services/router-bandit.test.ts:38-80]()

---

# Page: Rate Limiting & Cooldown Ledger

# Rate Limiting & Cooldown Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/components/keys/shared.tsx](client/src/components/keys/shared.tsx)
- [client/src/lib/routing.ts](client/src/lib/routing.ts)
- [server/src/__tests__/lib/key-parser.test.ts](server/src/__tests__/lib/key-parser.test.ts)
- [server/src/__tests__/routes/keys.test.ts](server/src/__tests__/routes/keys.test.ts)
- [server/src/__tests__/routes/status.test.ts](server/src/__tests__/routes/status.test.ts)
- [server/src/__tests__/services/provider-quota.test.ts](server/src/__tests__/services/provider-quota.test.ts)
- [server/src/__tests__/services/quota-forecast.test.ts](server/src/__tests__/services/quota-forecast.test.ts)
- [server/src/__tests__/services/ratelimit.test.ts](server/src/__tests__/services/ratelimit.test.ts)
- [server/src/lib/key-parser.ts](server/src/lib/key-parser.ts)
- [server/src/providers/index.ts](server/src/providers/index.ts)
- [server/src/routes/keys.ts](server/src/routes/keys.ts)
- [server/src/routes/status.ts](server/src/routes/status.ts)
- [server/src/services/provider-quota.ts](server/src/services/provider-quota.ts)
- [server/src/services/quota-forecast.ts](server/src/services/quota-forecast.ts)
- [server/src/services/ratelimit.ts](server/src/services/ratelimit.ts)
- [shared/types.ts](shared/types.ts)

</details>



The Rate Limiting & Cooldown Ledger is a multi-tier service responsible for tracking provider-imposed limits and enforcing temporary "cool down" periods for models and keys. It combines high-performance in-memory sliding windows with SQLite persistence to ensure that rate limits are respected across server restarts while maintaining low latency during request routing.

## 1. Rate Limiting Implementation

The system tracks four primary metrics: **RPM** (Requests Per Minute), **RPD** (Requests Per Day), **TPM** (Tokens Per Minute), and **TPD** (Tokens Per Day) [server/src/services/ratelimit.ts:12-15]().

### 1.1. Sliding Window Strategy
Usage is tracked using a sliding window algorithm implemented in `server/src/services/ratelimit.ts`. The system maintains two data stores:
*   **In-Memory Maps**: Fast tracking for short-term windows (RPM/TPM) using the `Window` interface [server/src/services/ratelimit.ts:6-10]().
*   **SQLite Persistence**: Long-term tracking for daily limits (RPD/TPD) via the `rate_limit_usage` table [server/src/services/ratelimit.ts:241-248]().

Sources: [server/src/services/ratelimit.ts:1-248]()

### 1.2. In-flight Leases (Provisional Usage)
Usage is recorded *after* an attempt succeeds. To close the "check-then-act" race condition under parallel load, the system uses memory-only **Leases** [server/src/services/ratelimit.ts:50-58]().
*   **Acquisition**: A lease is taken via `acquireLease` before dispatching a request [server/src/services/ratelimit.ts:127-138]().
*   **Accounting**: Quota gates add in-flight leases on top of recorded counters via `provisionalRequests` and `provisionalTokens` [server/src/services/ratelimit.ts:163-179]().
*   **Release**: The fallback loop ensures leases are released in a `finally` block to prevent budget leaks [server/src/services/ratelimit.ts:71-73]().
*   **Safety**: Leases age out automatically after 2 minutes (`LEASE_MAX_AGE_MS`) to prevent a single leaked lease from blocking a key indefinitely [server/src/services/ratelimit.ts:75-83]().

Sources: [server/src/services/ratelimit.ts:50-144]()

### 1.3. Key Logic Flow
| Function | Purpose | Logic |
| :--- | :--- | :--- |
| `canMakeRequest` | Checks RPM/RPD | Compares `requestCount` + provisional leases against limits [server/src/services/ratelimit.ts:333-353](). |
| `canUseTokens` | Checks TPM/TPD | Adds `estimatedTokens` to current usage and leases; checks against limits [server/src/services/ratelimit.ts:355-378](). |
| `pruneTimestamps` | Window Maintenance | Removes timestamps older than the window duration (e.g., 60s or 24h) [server/src/services/ratelimit.ts:27-30](). |
| `canUseKeyConcurrency` | Concurrency Gate | Enforces `MAX_CONCURRENT_REQUESTS_PER_KEY` per platform/key [server/src/services/ratelimit.ts:120-124](). |

Sources: [server/src/services/ratelimit.ts:26-30](), [server/src/services/ratelimit.ts:120-124](), [server/src/services/ratelimit.ts:333-378]()

---

## 2. Cooldown Ledger & Escalation

When a provider returns a `429 Too Many Requests` error, the system places that specific `(Platform, Model, Key)` triplet into a cooldown state via `setCooldown` [server/src/services/ratelimit.ts:474-486]().

### 2.1. Escalation Ladder
For daily quota exhaustion, the system uses an escalating cooldown ladder. If a key hits a limit multiple times within 24 hours, the duration increases [server/src/services/ratelimit.ts:512-520]():
1.  **1st Hit**: 2 Minutes
2.  **2nd Hit**: 10 Minutes
3.  **3rd Hit**: 1 Hour
4.  **4th Hit+**: 24 Hours (Quarantine)

Sources: [server/src/services/ratelimit.ts:474-520]()

### 2.2. Transient vs. Fatal 429s
The ledger distinguishes between "transient" 429s (RPM/TPM spikes) and "quota" 429s (RPD/TPD exhaustion) [server/src/services/ratelimit.ts:536-562]().
*   **Transient**: Uses a short, non-escalating cooldown (default 90s) if the daily quota is NOT exhausted [server/src/__tests__/services/ratelimit.test.ts:129-137]().
*   **Quota**: Triggers the escalation ladder once the counter exceeds documented RPD/TPD limits or crosses a heuristic threshold (2 hits) for null-limit providers [server/src/__tests__/services/ratelimit.test.ts:148-170]().
*   **Daily Allocation**: Specific 429s like Cloudflare's daily free allocation limits bench until the next UTC midnight [server/src/__tests__/routes/fallback-hardening.test.ts:108-128]().

Sources: [server/src/services/ratelimit.ts:536-562](), [server/src/__tests__/services/ratelimit.test.ts:129-170](), [server/src/__tests__/routes/fallback-hardening.test.ts:108-128]()

### 2.3. Model Access Forbidden (403/400)
Specific errors indicating a key cannot access a model (e.g., "model not available on your plan" or "user is not allowed to access model") trigger a special `MODEL_FORBIDDEN_COOLDOWN_MS` (24 hours) with the source `tier` [server/src/__tests__/routes/proxy-retry.test.ts:7-44](), [server/src/__tests__/routes/proxy-retry.test.ts:67-75]().

Sources: [server/src/__tests__/routes/proxy-retry.test.ts:7-75]()

---

## 3. Provider-Wide & Account Caps
Beyond per-model limits, the system enforces provider-wide caps to protect account-level pools.

### 3.1. Provider-Wide Daily Caps
*   **OpenRouter**: Defaults to 1000 requests/day [server/src/services/ratelimit.ts:400-401]().
*   **NavyAI**: Defaults to 150,000 tokens/day [server/src/services/ratelimit.ts:407-408]().
*   **Implementation**: `canUseProvider` aggregates usage across all models for a specific `keyId` [server/src/services/ratelimit.ts:439-445]().

Sources: [server/src/services/ratelimit.ts:397-456]()

### 3.2. Provider-Wide Minute Caps
Designed for providers that meter across the entire account regardless of the model used [server/src/services/ratelimit.ts:200-205]().
*   **Config**: Controlled via `PROVIDER_MINUTE_REQUEST_CAP_<PLATFORM>` environment variables [server/src/services/ratelimit.ts:209-217]().
*   **Default**: NVIDIA is defaulted to 40 RPM [server/src/services/ratelimit.ts:202-202]().
*   **Aggregation**: `providerMinuteRequestCount` sums usage across every model on the same account and key [server/src/__tests__/services/provider-minute-cap.test.ts:48-56]().

Sources: [server/src/services/ratelimit.ts:200-238](), [server/src/__tests__/services/provider-minute-cap.test.ts:48-56]()

---

## 4. Quota Observation & Diagnostics

### 4.1. Dynamic Limit Discovery
The system extracts limit information from provider responses (headers or error bodies).
*   **Observation Flow**: `parseQuotaObservationsFromResponse` in `provider-quota.ts` identifies remaining capacity and reset times [server/src/services/provider-quota.ts:153-166]().
*   **Pool Inference**: Quotas are bucketed by account or model based on the provider's known pooling logic (e.g., Groq is account-wide, OpenRouter separates free vs paid) [server/src/services/provider-quota.ts:112-163](). The `inferPoolForPlatform` function determines the appropriate quota pool key for a given platform and model ID [server/src/services/provider-quota.ts:112-163](). For example, OpenRouter distinguishes between free and account models, while Groq uses a single account-wide pool [server/src/__tests__/services/provider-quota.test.ts:41-75]().

Title: Upstream Quota Discovery Flow
```mermaid
sequenceDiagram
    participant P as "Provider (e.g., Groq)"
    participant S as "proxyRouter"
    participant Q as "provider-quota.ts"
    participant D as "provider_quota_state"
    participant R as "ratelimit.ts"

    P-->>S: "429 Too Many Requests"
    S->>Q: "parseQuotaObservationsFromResponse(resp)"
    Q->>Q: "inferPoolForPlatform(platform, modelId)"
    Q->>D: "recordQuotaObservation(metric, remaining)"
    D-->>Q: "UpdatedState"
    S->>R: "setCooldown(platform, model, key, 60000)"
    R->>D: "INSERT INTO rate_limit_cooldowns"
```
Sources: [server/src/services/provider-quota.ts:1-166](), [server/src/__tests__/services/provider-quota.test.ts:41-75]()

### 4.2. Quota Observation Retention
The `provider_quota_observations` table stores an append-only audit trail of quota observations. This log can grow very large, so it is pruned regularly.
*   **Retention Policy**: Configurable via `QUOTA_OBSERVATIONS_RETENTION_DAYS` (default 30 days) and `QUOTA_OBSERVATIONS_MAX_ROWS` (default 200,000 rows) [server/src/services/request-retention.ts:76-79]().
*   **Pruning Mechanism**: The `pruneQuotaObservations` function deletes old and excess rows in chunks to avoid blocking the event loop [server/src/services/request-retention.ts:105-158](). It uses indexes `idx_provider_quota_observations_latest` and `idx_provider_quota_observations_created_at` for efficient deletion and lookup [server/src/db/migrations/20260901_000002_quota_observation_lookup.ts:27-32]().
*   **Purpose**: While `provider_quota_state` holds the current reading, the observation log is primarily for diagnostics and ensuring the newest observation per pool is always available [server/src/services/request-retention.ts:96-97](), [server/src/__tests__/services/provider-quota.test.ts:68-94]().

Sources: [server/src/services/request-retention.ts:70-158](), [server/src/db/migrations/20260901_000002_quota_observation_lookup.ts:1-40](), [server/src/__tests__/services/provider-quota.test.ts:68-94]()

### 4.3. Health Diagnostics
Key health is monitored to prevent routing to invalid credentials.
*   **Transport Errors**: Errors like DNS timeouts or TLS failures preserve the existing status to avoid demoting keys due to transient network blips [server/src/__tests__/services/health-log.test.ts:63-72](), [server/src/__tests__/services/health-transport-preserve.test.ts:51-57]().
*   **Fatal Errors**: Confirmed rejections (HTTP 401) demote keys to `invalid` and record the diagnostic reason in `last_health_error` [server/src/__tests__/services/health-error.test.ts:44-58]().
*   **Auth Rotation**: If a key returns a 401, the system benches it and rotates to a sibling key immediately [server/src/__tests__/routes/proxy-auth-rotation.test.ts:112-137]().

Sources: [server/src/__tests__/services/health-log.test.ts:1-104](), [server/src/__tests__/services/health-error.test.ts:1-82](), [server/src/__tests__/services/health-transport-preserve.test.ts:1-135](), [server/src/__tests__/routes/proxy-auth-rotation.test.ts:1-155]()

---

## 5. System Entity Mapping

Title: Entity Mapping: Rate Limiting & Code Entity Space
```mermaid
graph TD
    subgraph "Logic Services"
        RLS["ratelimit.ts"]
        QS["provider-quota.ts"]
        HS["health.ts"]
        RRS["request-retention.ts"]
    end

    subgraph "Database Entities"
        RLU["rate_limit_usage"]
        RLC["rate_limit_cooldowns"]
        AK["api_keys"]
        PQS["provider_quota_state"]
        PQO["provider_quota_observations"]
    end

    subgraph "Invariants"
        LEASE["Lease (interface)"]
        WINDOW["Window (interface)"]
    end

    RLS --> CMR["canMakeRequest()"]
    RLS --> CUT["canUseTokens()"]
    RLS --> AL["acquireLease()"]
    AL --> LEASE
    CMR --> RLU
    CMR --> RLC
    QS --> RCO["recordQuotaObservation()"]
    QS --> PQS
    QS --> PQO
    HS --> CKH["checkKeyHealth()"]
    CKH --> AK
    RRS --> PQO_PRUNE["pruneQuotaObservations()"]
    PQO_PRUNE --> PQO
```
Sources: [server/src/services/ratelimit.ts:6-15](), [server/src/services/ratelimit.ts:60-66](), [server/src/services/health.ts:1-200](), [server/src/services/request-retention.ts:105-158]()

---

## 6. Multi-Key Scaling & Capacity
The router scales resilience based on the number of usable keys.
*   **Key Multiplier**: Monthly token budgets are scaled by the count of `healthy` and `enabled` keys [server/src/__tests__/routes/fallback-keycount-parity.test.ts:22-26]().
*   **Reasoning Timeouts**: Reasoning models (e.g., Mistral, OpenRouter, NVIDIA) are registered with extended timeouts (60s-180s) to prevent premature aborts during hidden reasoning phases [server/src/__tests__/providers/reasoning-timeouts.test.ts:19-33]().

Sources: [server/src/__tests__/routes/fallback-keycount-parity.test.ts:1-71](), [server/src/__tests__/providers/reasoning-timeouts.test.ts:1-63]()

---

# Page: Fallback Loop & Error Classification

# Fallback Loop & Error Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/__tests__/lib/anthropic-documents.test.ts](server/src/__tests__/lib/anthropic-documents.test.ts)
- [server/src/__tests__/lib/fallback-loop-account-suspended.test.ts](server/src/__tests__/lib/fallback-loop-account-suspended.test.ts)
- [server/src/__tests__/lib/fallback-loop.test.ts](server/src/__tests__/lib/fallback-loop.test.ts)
- [server/src/__tests__/routes/anthropic-documents.test.ts](server/src/__tests__/routes/anthropic-documents.test.ts)
- [server/src/__tests__/routes/anthropic-fallback-convergence.test.ts](server/src/__tests__/routes/anthropic-fallback-convergence.test.ts)
- [server/src/__tests__/routes/csp-inline-bootstrap.test.ts](server/src/__tests__/routes/csp-inline-bootstrap.test.ts)
- [server/src/__tests__/routes/keys-import-selected-custom.test.ts](server/src/__tests__/routes/keys-import-selected-custom.test.ts)
- [server/src/__tests__/routes/proxy-empty-completion.test.ts](server/src/__tests__/routes/proxy-empty-completion.test.ts)
- [server/src/__tests__/routes/proxy-retry.test.ts](server/src/__tests__/routes/proxy-retry.test.ts)
- [server/src/__tests__/routes/responses-fallback-convergence.test.ts](server/src/__tests__/routes/responses-fallback-convergence.test.ts)
- [server/src/lib/anthropic-documents.ts](server/src/lib/anthropic-documents.ts)
- [server/src/lib/error-classify.ts](server/src/lib/error-classify.ts)
- [server/src/lib/fallback-loop.ts](server/src/lib/fallback-loop.ts)

</details>



This page details the implementation of the `runFallbackLoop` control-flow engine, upstream error classification taxonomy, request-level wall-clock budgets, hedging, tool-capability routing, model-level failure benching, and attempt trail persistence across FreeLLMAPI proxy surfaces.

---

## Purpose and Scope

The fallback loop subsystem is responsible for executing reliable upstream requests across a prioritized, fault-tolerant chain of providers and models. It abstracts away protocol-specific response serialization while enforcing centralized accounting for rate limits, authentication failures, model availability, and wall-clock time bounds.

Sources: [server/src/lib/fallback-loop.ts:1-18]()

---

## 1. The `runFallbackLoop` Control-Flow Engine

The `runFallbackLoop` function serves as the single source of truth for the serial retry lifecycle across OpenAI-compatible (`routes/proxy.ts`), Anthropic (`routes/anthropic.ts`), and Responses (`routes/responses.ts`) proxy surfaces [server/src/lib/fallback-loop.ts:1-11](). It manages attempt accounting, cooldown selection, exhaustion formatting, and circuit breaking while delegating wire-format serialization to surface-specific hooks.

The loop maintains a `FallbackState` structure tracking skipped keys, models, and platforms. Up to `FALLBACK_MAX_RETRIES` (20) serial attempts are permitted per request [server/src/lib/fallback-loop.ts:65-66]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        API["Inbound API Proxy Request"]
        ProxyRouter["Proxy Routing Engine"]
        RetryLoop["Serial Retry Loop"]
    end

    subgraph "Code Entity Space [server/src/lib/fallback-loop.ts]"
        Engine["runFallbackLoop"]
        State["newFallbackState"]
        FailureRecorder["recordRetryableFailure"]
    end

    subgraph "Classification & Safety [server/src/lib/error-classify.ts]"
        Classify["isRetryableError"]
        AuthCheck["isKeyAuthError"]
    end

    API -->|"calls"| ProxyRouter
    ProxyRouter -->|"dispatches"| RetryLoop
    RetryLoop -->|"invokes"| Engine
    Engine -->|"initializes"| State
    Engine -->|"catches upstream error"| FailureRecorder
    FailureRecorder -->|"delegates"| Classify
    FailureRecorder -->|"delegates"| AuthCheck
```
Sources: [server/src/lib/fallback-loop.ts:1-66](), [server/src/lib/error-classify.ts:6-48]()

---

## 2. Error Classification Taxonomy

The system classifies upstream errors to determine whether an error is transient (triggering failover), credential-fatal (triggering key rotation), or model-fatal (benching the model). Classification logic resides in `server/src/lib/error-classify.ts` [server/src/lib/error-classify.ts:1-5]().

### Retryable Errors
Identified via `isRetryableError`, transient failures allow failover to subsequent providers or models [server/src/lib/error-classify.ts:6]()
*   **HTTP Status Codes**: Statuses `408`, `409`, `410`, `422`, `429`, and all `5xx` responses are considered retryable [server/src/lib/error-classify.ts:24]().
*   **Transport & Text Signals**: Substrings including `'fetch failed'`, `'econnrefused'`, `'timeout'`, `'rate limit'`, and `'resource_exhausted'` [server/src/lib/error-classify.ts:25-29]().
*   **Context Too Large**: Errors indicating the context or prompt is too large (`isContextTooLargeError`) are retryable, as another provider in the chain might have a larger limit [server/src/lib/error-classify.ts:46]().
*   **Model Not Found/Gone**: Errors like `404` or `410` (model deprecated/removed upstream) are retryable, leading to rotation to the next model [server/src/lib/error-classify.ts:48-56]().
*   **Model Access Forbidden**: `403` errors where the key is valid but the model is off-limits for the key's tier are retryable, allowing failover to another model [server/src/lib/error-classify.ts:57-63]().
*   **Bad Request**: `400` errors with specific patterns like `'api error 400'` or `422` (Unprocessable Entity) are retryable, as another provider might accept the payload [server/src/lib/error-classify.ts:64-73]().
*   **Payment Required**: `402` errors (e.g., out of credits) are retryable, as the same model might be available on another provider [server/src/lib/error-classify.ts:74-79]().
*   **Stream Integrity**: Anomalies like `'empty completion'`, `'truncated json'`, and `'stream stalled'` [server/src/lib/error-classify.ts:83-95]().

### Key-Fatal & Auth Errors
Identified via `isKeyAuthError`, status `401` or auth-specific text patterns (such as Google API key expiration errors) trigger key rotation rather than failing the request [server/src/lib/error-classify.ts:36](), [server/src/__tests__/lib/fallback-loop.test.ts:93-120](). When a `401` is encountered, the engine invokes background revalidation via `checkKeyHealth` [server/src/lib/fallback-loop.ts:56]().

### Model-Fatal & Access Errors
Identified via `isModelAccessForbiddenError` (HTTP `403` or model-restriction `400` bodies like issue #618), these indicate that a valid API key lacks access to a specific model tier [server/src/lib/error-classify.ts:63](), [server/src/__tests__/routes/proxy-retry.test.ts:28-44](). The engine excludes the model from the remainder of the request execution [server/src/lib/fallback-loop.ts:103-111](). Furthermore, full account suspensions (such as NavyAI free-tier abuse flags) invoke platform-wide key benching via `isAccountSuspendedError` [server/src/__tests__/lib/fallback-loop-account-suspended.test.ts:96-131]().

Sources: [server/src/lib/error-classify.ts:6-101](), [server/src/lib/fallback-loop.ts:56-111](), [server/src/__tests__/routes/proxy-retry.test.ts:28-76](), [server/src/__tests__/lib/fallback-loop-account-suspended.test.ts:96-131]()

---

## 3. Wall-Clock Budget, Hedging, Circuit Breakers & Tool Capability

FreeLLMAPI enforces strict time bounds and safety limits across the fallback chain.

### Wall-Clock Retry Budget & Hedging
*   **Time Budget**: Controlled by `FALLBACK_TIME_BUDGET_MS` (default 45s, setting `fallback_time_budget_ms`), checked before starting each retry (attempt ≥ 1). At least one failover hop is guaranteed.
*   **Hedging (Abort In-Flight)**: When budget expires mid-attempt, an abort controller cancels the upstream fetch via `AbortController` (`CompletionOptions.signal`). Streaming surfaces disarm hedging upon receiving the first byte.

### Tool-Request Deferral (`lib/tool-capability.ts`)
To prevent relay models that declare support for tools (`supports_tools = 1`) but fail with HTTP `400` on tool calls from wasting chain attempts, `noteToolRejection` tracks distinct tool rejections [server/src/lib/tool-capability.ts:1-53](). Once `TOOL_REJECTION_LIMIT` (3) failures occur within `TOOL_REJECTION_WINDOW_MS`, the model is deferred (`benchForTools`) for tool-carrying requests only, without modifying global configuration or affecting plain chat routing [server/src/lib/tool-capability.ts:22-45]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Prompt with Tools"]
        RouterEngine["Fallback Engine Dispatcher"]
    end

    subgraph "Code Entity Space [server/src/lib/tool-capability.ts]"
        ToolCheck["toolCapabilityKey"]
        NoteRej["noteToolRejection"]
        BenchTools["benchForTools"]
    end

    subgraph "Execution Guardrails [server/src/lib/guardrails.ts]"
        Breaker["newBreaker"]
        RecFail["recordBreakerFailure"]
    end

    UserReq -->|"routes to"| RouterEngine
    RouterEngine -->|"evaluates tool error"| ToolCheck
    ToolCheck -->|"records failure"| NoteRej
    NoteRej -->|"exceeds limit"| BenchTools
    RouterEngine -->|"updates breaker"| Breaker
    Breaker -->|"records error"| RecFail
```
Sources: [server/src/lib/tool-capability.ts:1-53](), [server/src/lib/guardrails.ts:1-60]()

---

## 4. Model-Level Failure Benching & Key Rotation

To prevent routing requests to models experiencing sustained upstream degradation across keys, the engine implements sliding-window model-level failure benching [server/src/lib/fallback-loop.ts:67-118]().

*   **Threshold & Window**: When a model accumulates `MODEL_FAILURE_THRESHOLD` (3) failures within a `MODEL_FAILURE_WINDOW_MS` (15-minute) window via `noteModelFailure`, it is benched across all keys capable of routing to it [server/src/lib/fallback-loop.ts:82-95]().
*   **Cooldown Duration**: Model-level benches last for `MODEL_FAILURE_COOLDOWN_MS` (10 minutes) unless cleared by a successful upstream response (`clearModelFailure`) [server/src/lib/fallback-loop.ts:84-118]().
*   **Daily Quota Benching**: Errors matching daily free tier exhaustion utilize `msUntilNextUtcMidnight` to bench the key or model until UTC midnight [server/src/__tests__/lib/fallback-loop.test.ts:122-141]().

Sources: [server/src/lib/fallback-loop.ts:67-118](), [server/src/__tests__/lib/fallback-loop.test.ts:122-147]()

---

## 5. Attempt Trail, Stream Integrity & Observability

Every proxied request captures an attempt trace via `server/src/lib/attempt-trace.ts`, recording ordinal steps, outcomes, latencies, and redacted error messages [server/src/lib/attempt-trace.ts:1-5]().

*   **Persistence**: Completed attempt records are persisted asynchronously via `persistRequestAttempts` into the SQLite database [server/src/lib/fallback-loop.ts:61](), [server/src/lib/request-log.ts:1-10]().
*   **Stream Integrity**: The stream turn-integrity layer ensures responses deliver valid agent turns rather than transport bytes. Zero-chunk streams or streams opening with in-band error frames trigger failover before committing headers [server/src/__tests__/routes/proxy-empty-completion.test.ts:108-122](), [server/src/__tests__/routes/responses-fallback-convergence.test.ts:119-142]().
*   **Error Redaction**: Provider messages pass through `sanitizeProviderErrorMessage` and `summarizeAttemptError` to strip sensitive credentials and constrain length [server/src/lib/error-redaction.ts:1-51]().
*   **Anthropic Document Block Handling**: For Anthropic `/v1/messages` requests, `document` content blocks are processed by `server/src/lib/anthropic-documents.ts`. Text-based document sources are inlined into the prompt, while binary formats (e.g., PDF) are refused with an actionable error message to prevent silent discarding by upstream providers [server/src/lib/anthropic-documents.ts:1-25](), [server/src/__tests__/routes/anthropic-documents.test.ts:96-110](). This ensures that models only receive content they can process and avoids wasting quota on unsupported attachments [server/src/__tests__/routes/anthropic-documents.test.ts:112-124]().

Sources: [server/src/lib/attempt-trace.ts:1-74](), [server/src/lib/request-log.ts:1-60](), [server/src/__tests__/routes/proxy-empty-completion.test.ts:108-122](), [server/src/__tests__/routes/responses-fallback-convergence.test.ts:119-142](), [server/src/lib/anthropic-documents.ts:1-154](), [server/src/__tests__/routes/anthropic-documents.test.ts:96-124]()

---

# Page: Sticky Sessions & Context Handoff

# Sticky Sessions & Context Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/lib/model-groups.ts](client/src/lib/model-groups.ts)
- [server/src/__tests__/routes/proxy-auto-model.test.ts](server/src/__tests__/routes/proxy-auto-model.test.ts)
- [server/src/__tests__/routes/proxy-model-groups.test.ts](server/src/__tests__/routes/proxy-model-groups.test.ts)
- [server/src/__tests__/routes/reasoning-only-failover.test.ts](server/src/__tests__/routes/reasoning-only-failover.test.ts)
- [server/src/__tests__/services/model-groups.test.ts](server/src/__tests__/services/model-groups.test.ts)
- [server/src/lib/inbound-chat.ts](server/src/lib/inbound-chat.ts)
- [server/src/routes/anthropic.ts](server/src/routes/anthropic.ts)
- [server/src/routes/proxy.ts](server/src/routes/proxy.ts)
- [server/src/routes/responses.ts](server/src/routes/responses.ts)
- [server/src/services/model-groups.ts](server/src/services/model-groups.ts)
- [server/src/services/router.ts](server/src/services/router.ts)

</details>



This page details the mechanisms for maintaining conversation continuity in a multi-model routing environment. It covers **Sticky Sessions**, which ensure a conversation remains pinned to a specific provider/model combination to avoid state fragmentation, and **Context Handoff**, which injects synthetic system instructions via `maybeInjectContextHandoff` when a model switch is forced by failures or routing logic [server/src/services/context-handoff.js:21]().

Sources: [server/src/services/context-handoff.js:21](), [server/src/lib/inbound-chat.ts:105-154]()

---

## Sticky Sessions (`X-Session-Id`)

Sticky sessions provide stability in multi-turn conversations. When a client provides session identifiers or request headers, the system routes subsequent requests to the same provider and model that successfully handled previous turns.

### Implementation Details
Stickiness is managed across proxy routes and inbound chat handlers using helper utilities like `getStickyModel` and `setStickyModel` [server/src/routes/responses.ts:25-26](), [server/src/lib/inbound-chat.ts:47]().

1. **Resolution**: During request initialization, `resolvePin` or `resolveStickyPreference` evaluates the requested model against existing session state [server/src/lib/inbound-chat.ts:111-154]().
2. **Persistence**: The mapping is updated upon successful upstream responses using `setStickyModel` [server/src/routes/responses.ts:26](), [server/src/lib/inbound-chat.ts:47]().
3. **Disabled Model Protection**: If a previously "sticky" model is disabled or removed from the active routing chain, the router ignores the preference and falls back to the standard chain [server/src/lib/inbound-chat.ts:135-138]().

**Diagram: Sticky Session Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Conversation Continuity"]
        NL2["Session Pinning"]
        NL3["Model Fallback Protection"]
    end

    subgraph "Code Entity Space"
        CE1["stickySessionMap"]
        CE2["getStickyModelAndSetStickyModel[\"getStickyModel() and setStickyModel()\"]"]
        CE3["resolvePinAndResolveStickyPreference[\"resolvePin() and resolveStickyPreference()\"]"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources: [server/src/routes/responses.ts:25-26](), [server/src/lib/inbound-chat.ts:47](), [server/src/lib/inbound-chat.ts:111-154]()

### Sticky Session Flow
The following diagram illustrates how a session ID influences routing logic to prefer a previously successful model.

**Diagram: Sticky Session Resolution Logic**
```mermaid
sequenceDiagram
    participant C as "Client"
    participant P as "proxyRouter"
    participant IC as "runInboundChat"
    participant R as "routeRequest"

    C->>P: "POST /v1/chat/completions (X-Session-Id)"
    P->>IC: "runInboundChat(req, res, input, wire)"
    IC->>IC: "resolvePin(model, messages, sessionId)"
    IC->>R: "routeRequest({ preferredModel, ... })"
    R-->>IC: "Resolved RouteResult"
    IC-->>P: "Upstream Execution & Response"
```
Sources: [server/src/routes/proxy.ts:1-117](), [server/src/lib/inbound-chat.ts:105-189]()

---

## Context Handoff & Model Switching

Context Handoff mitigates "context shock" when a session switches between distinct LLMs. When enabled, the system monitors model transitions across session turns and injects synthetic guidance via `maybeInjectContextHandoff` to maintain execution context.

### Handoff Mechanics & Token Budgets
*   **Switch Detection**: Evaluates `hasPriorModel` and `getContextHandoffMode` to detect when a session shifts providers or model identifiers [server/src/services/context-handoff.js:21]().
*   **Prompt Augmentation**: `maybeInjectContextHandoff` inserts synthetic system messages containing summary or transition instructions into the message stack [server/src/services/context-handoff.js:21]().
*   **Token Budget Safety**: Bounded by `HANDOFF_MAX_TOKENS` [server/src/services/context-handoff.js:21](), ensuring that injected handoff messages do not exhaust the target model's remaining context or trigger rate limit violations [server/src/lib/inbound-chat.ts:180-189]().

**Diagram: Context Handoff Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SwitchDetected["Model Switch Detected"]
        ConvSummary["Context Handoff Injection"]
        HandoffInst["Token Budget Enforcement"]
    end

    subgraph "Code Entity Space"
        MICH["maybeInjectContextHandoff[\"maybeInjectContextHandoff()\"]"]
        RIM["recordSuccessfulModel[\"recordSuccessfulModel()\"]"]
        BS["HANDOFF_MAX_TOKENS[\"HANDOFF_MAX_TOKENS\"]"]
    end

    SwitchDetected --> MICH
    ConvSummary --> RIM
    HandoffInst --> BS
```
Sources: [server/src/services/context-handoff.js:21](), [server/src/lib/inbound-chat.ts:180-189]()

---

## Cross-Router Integration

The sticky session and context handoff logic is shared across all API proxy surfaces in the codebase:
*   **OpenAI Proxy (`proxyRouter`)**: Manages primary inference traffic, session tracking, and handoff hooks [server/src/services/context-handoff.js:21](), [server/src/routes/proxy.ts:40]().
*   **Anthropic Messages API Shim (`anthropicRouter`)**: Reuses shared fallback loops and session helpers (`getStickyModel`, `setStickyModel`) [server/src/routes/anthropic.ts:23]() to support Anthropic-native clients.
*   **Responses API (`responsesRouter`)**: Translates Codex and Responses-shaped payloads while maintaining identical session pinning and retry semantics [server/src/routes/responses.ts:25-32]().

Sources: [server/src/services/context-handoff.js:21](), [server/src/routes/proxy.ts:40](), [server/src/routes/anthropic.ts:23](), [server/src/routes/responses.ts:25-32]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/architecture/06-observability.md](docs/en/architecture/06-observability.md)
- [docs/en/clients/01-agent-clients.md](docs/en/clients/01-agent-clients.md)
- [docs/en/env/01-variables.md](docs/en/env/01-variables.md)
- [examples/chatgpt/tunnel-client.yaml.example](examples/chatgpt/tunnel-client.yaml.example)
- [server/src/__tests__/routes/mcp.test.ts](server/src/__tests__/routes/mcp.test.ts)
- [server/src/__tests__/routes/reasoning-only-failover.test.ts](server/src/__tests__/routes/reasoning-only-failover.test.ts)
- [server/src/lib/inbound-chat.ts](server/src/lib/inbound-chat.ts)
- [server/src/routes/anthropic.ts](server/src/routes/anthropic.ts)
- [server/src/routes/mcp.ts](server/src/routes/mcp.ts)
- [server/src/routes/proxy.ts](server/src/routes/proxy.ts)
- [server/src/routes/responses.ts](server/src/routes/responses.ts)
- [server/src/services/router.ts](server/src/services/router.ts)

</details>



FreeLLMAPI exposes two distinct API surfaces: the public-facing **V1 API**, which provides multi-provider proxying for LLM clients, and the internal **Admin API**, which powers the React dashboard. The V1 surface is designed for high compatibility, supporting OpenAI, Anthropic, and Gemini wire formats, alongside a specialized **MCP (Model Context Protocol)** server and an Ollama-compatible emulation layer.

Sources: [server/src/app.ts:7-35]()

## Overview of API Surfaces

The server mounts routers based on the protocol and intended consumer. While the Admin API requires session-based authentication via `requireAuth` [server/src/app.ts:35](), the V1 API and MCP surfaces use a Unified API Key (Bearer, `x-api-key`, or `x-goog-api-key`) extracted via `extractApiToken` [server/src/routes/proxy.ts:72-83]().

### API Surface Mapping

| Surface | Path Prefix | Purpose | Auth Mechanism |
| :--- | :--- | :--- | :--- |
| **OpenAI Proxy** | `/v1` | Chat, Completions, Embeddings, Media | Unified API Key [server/src/routes/proxy.ts:60-67]() |
| **Anthropic Shim** | `/v1` | Messages API for Claude Code / SDKs | Unified API Key [server/src/routes/proxy.ts:72-83]() |
| **Gemini /v1beta** | `/v1beta` | Native Gemini SDK / CLI support | `x-goog-api-key` [server/src/routes/proxy.ts:85-86]() |
| **Codex Shim** | `/v1` | Responses API for Codex CLI | Unified API Key [server/src/routes/proxy.ts:60-67]() |
| **Ollama Emulation**| `/api` | Legacy Ollama client support | Key-required mode or Session [server/src/app.ts:32]() |
| **MCP Server** | `/mcp` | Gateway introspection for agents | Unified API Key [server/src/routes/mcp.ts:29]() |
| **Admin API** | `/api` | Key management, analytics, settings | Session Cookie [server/src/app.ts:35]() |
| **Documentation** | `/v1` | OpenAPI Spec and HTML Viewer | Public (No Auth) [server/src/app.ts:28]() |

Sources: [server/src/app.ts:7-35](), [server/src/routes/proxy.ts:60-86](), [server/src/routes/responses.ts:60-77](), [server/src/routes/anthropic.ts:34-46](), [server/src/routes/mcp.ts:29]()

## Protocol Translation Architecture

The following diagram illustrates how incoming requests from different "Natural Language Space" clients (OpenAI SDK, Anthropic SDK, Codex, and MCP Agents) are mapped to the "Code Entity Space" routers and unified into the internal `ChatMessage` format or gateway tools.

Title: Request Protocol Normalization
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space Clients"]
        OpenAI["OpenAISDK"]
        Claude["ClaudeCode"]
        GeminiSDK["GeminiSDK"]
        Codex["CodexCLI"]
        MCPAgent["MCPAgent"]
        OllamaClient["OllamaClient"]
    end

    subgraph CodeEntitySpace["Code Entity Space Routers"]
        PR["proxyRouter (server/src/routes/proxy.ts)"]
        AR["anthropicRouter (server/src/routes/anthropic.ts)"]
        GR["geminiRouter (server/src/routes/gemini.ts)"]
        RR["responsesRouter (server/src/routes/responses.ts)"]
        MR["mcpRouter (server/src/routes/mcp.ts)"]
        OR["ollamaRouter (server/src/routes/ollama.ts)"]
        FL["runFallbackLoop (server/src/lib/fallback-loop.ts)"]
        IC["runInboundChat (server/src/lib/inbound-chat.ts)"]
    end

    OpenAI -- "POST /v1/chat/completions" --> PR
    Claude -- "POST /v1/messages" --> AR
    GeminiSDK -- "POST /v1beta/models/...:generateContent" --> GR
    Codex -- "POST /v1/responses" --> RR
    MCPAgent -- "POST /mcp (JSON-RPC)" --> MR
    OllamaClient -- "POST /api/chat" --> OR

    PR -- "ChatMessage[]" --> FL
    AR -- "toChatMessages()" --> IC
    GR -- "toChatMessages()" --> IC
    RR -- "toChatMessages()" --> IC
    OR -- "toChatMessages()" --> IC
    
    MR -- "Introspection Tools" --> DB["getDb (server/src/db/index.ts)"]

    IC -- "Provider Selection" --> BaseProvider["BaseProvider (server/src/providers/base.ts)"]
    FL -- "Provider Selection" --> BaseProvider

    IC -- "Shared Logic" --> FL
```
Sources: [server/src/routes/proxy.ts:12](), [server/src/routes/responses.ts:13](), [server/src/app.ts:7-32](), [server/src/routes/anthropic.ts:14](), [server/src/lib/inbound-chat.ts:172-177]()

---

## OpenAI-Compatible Proxy (/v1) {#4.1}

The `proxyRouter` [server/src/routes/proxy.ts:40]() is the primary entry point for standard chat completions, legacy text completions, model discovery, and media/embedding routing. It handles streaming, tool-call rescue, response caching, sampling parameters, and content normalization.

For details, see [OpenAI-Compatible Proxy (/v1)](#4.1).

Sources: [server/src/app.ts:12](), [server/src/routes/proxy.ts:40]()

## Anthropic Messages API Shim (/v1/messages) {#4.2}

The `anthropicRouter` [server/src/routes/anthropic.ts:46]() provides wire-format translation from Anthropic's Messages API to internal `ChatMessage` structures, enabling seamless integration for tools like Claude Code. It includes an SSE adapter, dialect rescue, document block handling, model mapping, and a token counting endpoint.

For details, see [Anthropic Messages API Shim (/v1/messages)](#4.2).

Sources: [server/src/app.ts:14](), [server/src/routes/anthropic.ts:34-46]()

## Embeddings & Media Endpoints {#4.3}

These endpoints handle non-chat modalities, routing requests to specialized vector embedding models and media generation backends. This includes family-based embedding routing, Matryoshka dimension support, image/video generation, TTS and transcription routing, and provider-specific adapters. The `EmbeddingsPage` and `MediaPage` UIs are also related.

For details, see [Embeddings & Media Endpoints](#4.3).

Sources: [server/src/routes/proxy.ts:8-10]()

## Fusion Multi-Model Synthesis {#4.4}

Fusion fans out a single request to a panel of models concurrently, using a judge model to synthesize the final output. This system supports a "BestOf" strategy and allows for explicit or automatic panel selection. The `FusionPage` UI provides an interface for this functionality.

For details, see [Fusion Multi-Model Synthesis](#4.4).

Sources: [server/src/routes/proxy.ts:22]()

---

## MCP Server & OpenAPI Docs {#4.5}

The stateless Model Context Protocol (MCP) server at `POST /mcp` [server/src/routes/mcp.ts:14-17]() exposes gateway introspection tools via JSON-RPC, accompanied by OpenAPI documentation endpoints. It uses a unified API key for authentication and supports methods like `listModels`, `providerHealth`, and `usageSummary`.

For details, see [MCP Server & OpenAPI Docs](#4.5).

Sources: [server/src/routes/mcp.ts:29](), [server/src/routes/mcp.ts:14-17](), [server/src/routes/mcp.ts:77-94](), [server/src/routes/mcp.ts:96-130](), [server/src/routes/mcp.ts:134-152]()

---

## Responses API, Gemini & Ollama Emulation Surfaces {#4.6}

Non-OpenAI inbound protocol surfaces include the OpenAI Responses API shim for Codex [server/src/routes/responses.ts:60-77](), native Gemini `/v1beta` routing, Ollama emulation, and shared inbound execution logic via `runInboundChat` [server/src/lib/inbound-chat.ts:173](). These surfaces translate their respective wire formats to the internal `ChatMessage` format and leverage the shared routing, retry, cooldown, and accounting mechanisms.

For details, see [Responses API, Gemini & Ollama Emulation Surfaces](#4.6).

Sources: [server/src/routes/responses.ts:60-77](), [server/src/lib/inbound-chat.ts:173]()

## Admin Surface

The Admin API (`/api/*`) is restricted to the dashboard. It handles the management of encrypted keys, routing penalties, and analytics. It is protected by rate limiting and session validation middleware.

Title: Admin API Routing
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Administrative Intent Space"]
        AdminUser["DashboardUser"]
    end

    subgraph CodeEntitySpace["Admin API Routers"]
        Keys["keysRouter"]
        Models["modelsRouter"]
        Profiles["profilesRouter"]
        Fallback["fallbackRouter"]
        Analytics["analyticsRouter"]
        Settings["settingsRouter"]
        Logs["logsRouter"]
        Backups["backupsRouter"]
        Cache["cacheRouter"]
        Compression["compressionRouter"]
        Auth["authRouter"]
        Status["statusRouter"]
        Update["updateRouter"]
        ClientProfiles["clientProfilesRouter"]
        Conversations["conversationsRouter"]
        FreeTier["freeTierRouter"]
        Health["healthRouter"]
        Premium["premiumRouter"]
    end

    AdminUser -- "Authenticated Session" --> AuthGate["requireAuth"]
    AuthGate --> Keys
    AuthGate --> Models
    AuthGate --> Profiles
    AuthGate --> Fallback
    AuthGate --> Analytics
    AuthGate --> Settings
    AuthGate --> Logs
    AuthGate --> Backups
    AuthGate --> Cache
    AuthGate --> Compression
    AuthGate --> Auth
    AuthGate --> Status
    AuthGate --> Update
    AuthGate --> ClientProfiles
    AuthGate --> Conversations
    AuthGate --> FreeTier
    AuthGate --> Health
    AuthGate --> Premium
```
Sources: [server/src/app.ts:7-35]()

---

# Page: OpenAI-Compatible Proxy (/v1)

# OpenAI-Compatible Proxy (/v1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/api/02-idempotency.md](docs/en/api/02-idempotency.md)
- [docs/en/architecture/03-streaming-pipeline.md](docs/en/architecture/03-streaming-pipeline.md)
- [docs/zh-cn/api/01-rest-api.md](docs/zh-cn/api/01-rest-api.md)
- [docs/zh-cn/api/02-idempotency.md](docs/zh-cn/api/02-idempotency.md)
- [docs/zh-cn/architecture/03-streaming-pipeline.md](docs/zh-cn/architecture/03-streaming-pipeline.md)
- [server/src/__tests__/integration/full-flow.test.ts](server/src/__tests__/integration/full-flow.test.ts)
- [server/src/__tests__/lib/content.test.ts](server/src/__tests__/lib/content.test.ts)
- [server/src/__tests__/lib/unified-max-tokens.test.ts](server/src/__tests__/lib/unified-max-tokens.test.ts)
- [server/src/__tests__/providers/aclide.test.ts](server/src/__tests__/providers/aclide.test.ts)
- [server/src/__tests__/providers/moondream.test.ts](server/src/__tests__/providers/moondream.test.ts)
- [server/src/__tests__/routes/auth.test.ts](server/src/__tests__/routes/auth.test.ts)
- [server/src/__tests__/routes/proxy-array-content.test.ts](server/src/__tests__/routes/proxy-array-content.test.ts)
- [server/src/__tests__/routes/proxy-auth-cors.test.ts](server/src/__tests__/routes/proxy-auth-cors.test.ts)
- [server/src/__tests__/routes/proxy-cache.test.ts](server/src/__tests__/routes/proxy-cache.test.ts)
- [server/src/__tests__/routes/proxy-rate-limit.test.ts](server/src/__tests__/routes/proxy-rate-limit.test.ts)
- [server/src/__tests__/routes/proxy-stream-integrity.test.ts](server/src/__tests__/routes/proxy-stream-integrity.test.ts)
- [server/src/__tests__/routes/proxy-tools.test.ts](server/src/__tests__/routes/proxy-tools.test.ts)
- [server/src/__tests__/routes/proxy-vision.test.ts](server/src/__tests__/routes/proxy-vision.test.ts)
- [server/src/__tests__/routes/reasoning-only-failover.test.ts](server/src/__tests__/routes/reasoning-only-failover.test.ts)
- [server/src/__tests__/services/cache.test.ts](server/src/__tests__/services/cache.test.ts)
- [server/src/lib/content.ts](server/src/lib/content.ts)
- [server/src/lib/inbound-chat.ts](server/src/lib/inbound-chat.ts)
- [server/src/lib/sampling-params.ts](server/src/lib/sampling-params.ts)
- [server/src/providers/aclide.ts](server/src/providers/aclide.ts)
- [server/src/providers/moondream.ts](server/src/providers/moondream.ts)
- [server/src/routes/anthropic.ts](server/src/routes/anthropic.ts)
- [server/src/routes/proxy.ts](server/src/routes/proxy.ts)
- [server/src/routes/responses.ts](server/src/routes/responses.ts)
- [server/src/services/cache.ts](server/src/services/cache.ts)
- [server/src/services/router.ts](server/src/services/router.ts)

</details>



The `proxyRouter` serves as the primary ingress point for all OpenAI-compatible traffic [server/src/routes/proxy.ts:39-40](). It is responsible for translating incoming requests into internal formats, executing routing logic across multiple providers [server/src/services/router.ts:6-6](), applying response caching [server/src/services/cache.ts:25-27](), and normalizing responses to ensure strict compliance with the OpenAI API specification.

Sources: [server/src/routes/proxy.ts:39-40](), [server/src/services/router.ts:6-6](), [server/src/services/cache.ts:25-27]()

## Overview and Purpose

The proxy layer acts as a sophisticated traffic manager. It handles more than simple forwarding: it provides error recovery ("rescue") for common LLM malformations, manages stateful sticky sessions, implements exact-match response caching, and unifies disparate endpoints including Chat Completions, Legacy Completions, Embeddings, and Media Generation.

### Key Capabilities
- **Protocol Translation:** Maps legacy `/v1/completions` and newer surfaces like `/v1/responses` to internal chat structures [server/src/routes/responses.ts:61-68](). It also handles Anthropic's Messages API (`/v1/messages`) by converting its wire format to the internal ChatMessage structure [server/src/routes/anthropic.ts:34-46]().
- **Content Normalization:** Coerces varied provider outputs and multimodal array contents back into clean strings [server/src/lib/content.ts:14-34]().
- **Tool-Call Rescue:** Heals double-encoded JSON arguments and parses inline XML/marker-based tool calls from models lacking native tool-calling capabilities [server/src/lib/tool-args.ts:1-20](), [server/src/lib/tool-call-rescue.ts:1-25]().
- **Structured Output Enforcement:** For non-streaming requests, verifies if a model's response matches requested JSON schemas or objects via `enforceJsonContent` [server/src/lib/structured-output.ts:1-35]().
- **State Management:** Implements sticky sessions via `X-Session-Id` to pin multi-turn conversations to specific models [server/src/routes/proxy.ts:20-20]().
- **Extended Sampling Support:** Forwards advanced sampling parameters like `seed`, `min_p`, `presence_penalty`, and `response_format` while stripping unsupported knobs per platform [server/src/lib/sampling-params.ts:1-22]().
- **Request Compression:** Supports transparent request compression (Gzip/Brotli) to reduce payload size [server/src/routes/proxy.ts:37-38]().

Sources: [server/src/routes/proxy.ts:37-40](), [server/src/routes/responses.ts:61-68](), [server/src/routes/anthropic.ts:34-46](), [server/src/lib/content.ts:14-34](), [server/src/lib/tool-args.ts:1-20](), [server/src/lib/tool-call-rescue.ts:1-25](), [server/src/lib/structured-output.ts:1-35](), [server/src/lib/sampling-params.ts:1-22]()

## System Architecture & Data Flow

The following diagram outlines the execution lifecycle of an inbound request through the `proxyRouter` and its interaction with underlying services.

### Proxy Request Lifecycle
```mermaid
graph TD
    Client["Client Request"] --> Auth["requireInferenceAuth (server/src/routes/proxy.ts)"]
    Auth --> RouteSelect["proxyRouter Endpoint Handler (server/src/routes/proxy.ts)"]
    
    subgraph "Request Processing"
        RouteSelect --> Sticky["resolveStickyPreference (server/src/services/router.ts)"]
        Sticky --> Cache["getCachedResponse (server/src/services/cache.ts)"]
        Cache -- "Cache Miss" --> Loop["runFallbackLoop (server/src/lib/fallback-loop.ts)"]
    end

    subgraph "The Fallback Loop"
        Loop --> RouterSvc["routeRequest (server/src/services/router.ts)"]
        RouterSvc --> Dispatch["dispatch_InboundChat_Proxy (server/src/lib/inbound-chat.ts)"]
        Dispatch -- "Success" --> Struct["enforceJsonContent (server/src/lib/structured-output.ts)"]
        Dispatch -- "Error/Empty" --> Retry["isRetryableError (server/src/lib/error-classify.ts)"]
        Retry -- "Yes" --> Loop
    end

    subgraph "Response Sanitization"
        Struct --> Rescue["rescueInlineToolCalls (server/src/lib/tool-call-rescue.ts)"]
        Rescue --> Repair["repairToolArguments (server/src/lib/tool-args.ts)"]
        Repair --> Norm["normalizeOutboundContent (server/src/lib/content.ts)"]
        Norm --> Sanitize["sanitizeResponse (server/src/routes/proxy.ts)"]
        Sanitize --> Client
    end

    Client -.-> |"SSE Stream"| Stream["StreamNormalization"]
    Stream --> Client
```
Sources: [server/src/routes/proxy.ts:63-71](), [server/src/lib/fallback-loop.ts:27-30](), [server/src/lib/error-classify.ts:22-26](), [server/src/services/router.ts:6-6](), [server/src/services/cache.ts:25-27](), [server/src/lib/inbound-chat.ts:173-178](), [server/src/lib/structured-output.ts:1-35](), [server/src/lib/tool-call-rescue.ts:1-25](), [server/src/lib/tool-args.ts:1-20](), [server/src/lib/content.ts:14-34]()

## Key Components & Implementation

### 1. Unified Authentication
The proxy supports OpenAI-style `Authorization: Bearer`, Anthropic-style `x-api-key`, and Gemini-style `x-goog-api-key` headers via `extractApiToken` [server/src/routes/proxy.ts:76-87](). It uses `requireInferenceAuth` to validate tokens before allowing execution [server/src/routes/proxy.ts:63-71]().

Sources: [server/src/routes/proxy.ts:63-87]()

### 2. Request Normalization & Images
The proxy downscales over-threshold inline images before routing via `normalizeMessageImages` [server/src/routes/proxy.ts:16-16](). It uses `contentToString` to flatten multimodal message parts into strings for text-only backends [server/src/lib/content.ts:14-34]().

Sources: [server/src/routes/proxy.ts:16-16](), [server/src/lib/content.ts:14-34]()

### 3. Response Caching
An opt-in exact-match response cache (`services/cache.ts`) stores successful completions keyed by a canonical hash of the request [server/src/services/cache.ts:25-27]().
- **Cache Key:** Computed via stable JSON serialization to ensure identical prompts hash identically regardless of object key ordering [server/src/services/cache.ts:146-200]().
- **Temperature Gate:** Caching is restricted by `isCacheableTemperature` to prevent freezing high-temperature creative outputs [server/src/services/cache.ts:112-117]().

Sources: [server/src/services/cache.ts:25-27](), [server/src/services/cache.ts:112-117](), [server/src/services/cache.ts:146-200]()

### 4. Structured Output Enforcement
When a client specifies `response_format`, the proxy applies `enforceJsonContent` to guarantee schema compliance and heal prose-wrapped JSON payloads [server/src/lib/structured-output.ts:1-35]().

Sources: [server/src/lib/structured-output.ts:1-35]()

### 5. Fallback & Retry Logic
The proxy utilizes a shared `runFallbackLoop` engine to manage serial provider retries [server/src/lib/fallback-loop.ts:27-30](). Upstream failures are classified via `isRetryableError` to determine whether fallback or immediate exhaustion is warranted [server/src/lib/error-classify.js:23-23]().

Sources: [server/src/lib/fallback-loop.ts:27-30](), [server/src/lib/error-classify.js:23-23]()

## Data Mapping: Code Entity Space

This diagram bridges natural-language functional concepts to concrete code entities within the proxy subsystem.

### Proxy Subsystem Component Map
```classDiagram
    class proxyRouter {
        +extractApiToken()
        +requireInferenceAuth()
        +isAutoModel()
        +getRequestGroupId()
        +sanitizeResponse()
    }
    class FallbackLoop {
        +runFallbackLoop()
        +fallbackRoutingTokens()
        +recordUpstreamSuccess()
    }
    class ErrorClassifier {
        +isRetryableError()
        +isPaymentRequiredError()
        +isModelNotFoundError()
    }
    class SamplingParams {
        +pickSamplingParams()
        +normalizeReasoningEffort()
        +supportedParametersForPlatforms()
    }
    class ToolRescue {
        +rescueInlineToolCalls()
        +repairToolArguments()
    }
    class ResponseCache {
        +computeCacheKey()
        +getCachedResponse()
        +storeCachedResponse()
    }
    class ContentUtils {
        +normalizeMessageImages()
        +normalizeOutboundContent()
        +contentToString()
    }
    class StructuredOutput {
        +enforceJsonContent()
    }

    proxyRouter --> FallbackLoop : "Executes loop"
    FallbackLoop --> ErrorClassifier : "Categorizes failures"
    FallbackLoop --> ResponseCache : "Bypasses upstream"
    proxyRouter --> SamplingParams : "Filters LLM knobs"
    proxyRouter --> ToolRescue : "Fixes tool output"
    proxyRouter --> ContentUtils : "Handles content normalization"
    proxyRouter --> StructuredOutput : "Enforces JSON output"
```
Sources: [server/src/routes/proxy.ts:1-38](), [server/src/lib/fallback-loop.ts:27-30](), [server/src/lib/error-classify.js:23-23](), [server/src/lib/sampling-params.ts:1-47](), [server/src/services/cache.ts:25-27](), [server/src/lib/content.ts:14-34](), [server/src/lib/structured-output.ts:1-35](), [server/src/lib/tool-call-rescue.ts:1-25](), [server/src/lib/tool-args.ts:1-20]()

### Data Flow Mapping
```mermaid
graph TD
    UserReq["User Request"] --> InboundAuth["requireInferenceAuth (server/src/routes/proxy.ts)"]
    InboundAuth --> CacheCheck["getCachedResponse (server/src/services/cache.ts)"]
    CacheCheck --> FallbackControl["runFallbackLoop (server/src/lib/fallback-loop.ts)"]
    FallbackControl --> ProviderRoute["routeRequest (server/src/services/router.ts)"]
    ProviderRoute --> OutboundNorm["normalizeOutboundContent (server/src/lib/content.ts)"]
    OutboundNorm --> ClientResp["Client Response"]
```
Sources: [server/src/routes/proxy.ts:63-71](), [server/src/services/cache.ts:25-27](), [server/src/lib/fallback-loop.ts:27-30](), [server/src/services/router.ts:6-6](), [server/src/lib/content.ts:14-34]()

## Endpoint Specifications

| Endpoint | Purpose | Key Implementation Logic |
| :--- | :--- | :--- |
| `POST /v1/chat/completions` | Primary Chat Completions API | Entry point for `runFallbackLoop` and `AUTO_MODEL_ID` resolution [server/src/routes/proxy.ts:39-46]() |
| `POST /v1/responses` | Codex & Responses API Shim | Translates Codex `input` items into `ChatMessage` structures [server/src/routes/responses.ts:61-68]() |
| `POST /v1/messages` | Anthropic Messages API Shim | Translates Anthropic wire formats to internal chat format [server/src/routes/anthropic.ts:34-46]() |
| `GET /v1/models` | Model Discovery | Returns normalized model listing via `buildModelListing` [server/src/routes/proxy.ts:36-36]() |
| `POST /v1/embeddings` | Embeddings Routing | Routes embedding requests via `runEmbeddings` [server/src/routes/proxy.ts:8-8]() |
| `POST /v1/images/generations` | Image Generation | Routes image requests via `runImageGeneration` [server/src/routes/proxy.ts:10-10]() |
| `POST /v1/audio/speech` | Text-to-Speech (TTS) | Routes speech requests via `runSpeech` [server/src/routes/proxy.ts:10-10]() |
| `POST /v1/audio/transcriptions` | Audio Transcription | Routes transcription requests via `runTranscription` [server/src/routes/proxy.ts:10-10]() |

Sources: [server/src/routes/proxy.ts:8-36](), [server/src/routes/responses.ts:61-68](), [server/src/routes/anthropic.ts:34-46]()

## Error Classification & Failover

The proxy distinguishes between error types using `lib/error-classify.ts` to determine fallback eligibility:
- **Retryable:** Rate limits (`429`), server errors (`5xx`), and timeout/network abort markers [server/src/routes/proxy.ts:23-23]().
- **Client Abort:** Detected via `isClientAbortError` to cleanly tear down upstream streams [server/src/routes/proxy.ts:23-23]().
- **Exhaustion Summarization:** When all routes fail, `summarizeExhaustion` aggregates diagnostic metrics to explain why the model pool was empty [server/src/services/router.ts:82-129]().

Sources: [server/src/routes/proxy.ts:23-23](), [server/src/services/router.ts:82-129]()

---

# Page: Anthropic Messages API Shim (/v1/messages)

# Anthropic Messages API Shim (/v1/messages)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/components/chain-manager.test.ts](client/src/components/chain-manager.test.ts)
- [client/src/components/chain-manager.tsx](client/src/components/chain-manager.tsx)
- [server/src/__tests__/helpers/chain.ts](server/src/__tests__/helpers/chain.ts)
- [server/src/__tests__/routes/anthropic.test.ts](server/src/__tests__/routes/anthropic.test.ts)
- [server/src/__tests__/routes/profiles-chains.test.ts](server/src/__tests__/routes/profiles-chains.test.ts)
- [server/src/__tests__/routes/reasoning-only-failover.test.ts](server/src/__tests__/routes/reasoning-only-failover.test.ts)
- [server/src/__tests__/routes/routing-semantics.test.ts](server/src/__tests__/routes/routing-semantics.test.ts)
- [server/src/__tests__/services/anthropic-map.test.ts](server/src/__tests__/services/anthropic-map.test.ts)
- [server/src/__tests__/services/router-key-bandit.test.ts](server/src/__tests__/services/router-key-bandit.test.ts)
- [server/src/__tests__/services/router-priority-penalty.test.ts](server/src/__tests__/services/router-priority-penalty.test.ts)
- [server/src/lib/inbound-chat.ts](server/src/lib/inbound-chat.ts)
- [server/src/routes/anthropic.ts](server/src/routes/anthropic.ts)
- [server/src/routes/proxy.ts](server/src/routes/proxy.ts)
- [server/src/routes/responses.ts](server/src/routes/responses.ts)
- [server/src/services/anthropic-map.ts](server/src/services/anthropic-map.ts)
- [server/src/services/profile-models.ts](server/src/services/profile-models.ts)
- [server/src/services/router.ts](server/src/services/router.ts)

</details>



The `anthropicRouter` provides a wire-format translation layer that allows clients compatible with the Anthropic Messages API (such as Claude Code, Cursor, or Cline) to interact with FreeLLMAPI. It maps Anthropic's specific request and response payloads to the internal `ChatMessage` format, enabling these clients to benefit from the system's routing engine, fallback loops, and telemetry machinery [server/src/routes/anthropic.ts:34-45]().

## Purpose and Scope

This page documents the implementation of `POST /v1/messages` and its associated utilities. It covers inbound request parsing, model family mapping (`anthropic_model_map`), dialect rescue for tool use, document block processing, token counting, Server-Sent Events (SSE) adapters, and error convergence with the shared fallback loop [server/src/routes/anthropic.ts:34-45](), [server/src/services/anthropic-map.ts:4-13]().

Sources: [server/src/routes/anthropic.ts:34-45](), [server/src/services/anthropic-map.ts:4-13]()

## Data Flow & Architecture

The shim acts as an inbound protocol proxy. It ingests Anthropic-formatted JSON, converts it to an internal OpenAI-shaped chat representation, executes `runFallbackLoop`, and reformats responses (including streamed SSE events) back into Anthropic's wire format [server/src/routes/anthropic.ts:34-45]().

Title: "Natural Language to Code Entity Routing Flow in anthropicRouter"
```mermaid
graph TD
    Client["ClaudeCodeClient(NaturalLanguageSpace)"] -- "POST /v1/messages" --> Router["anthropicRouter(server/src/routes/anthropic.ts)"]
    Router --> Auth["requireInferenceAuth(server/src/routes/proxy.ts:64-71)"]
    Auth -- "x-api-key / Bearer" --> Token["extractApiToken(server/src/routes/proxy.ts:74-87)"]
    Token --> Parse["messagesSchema.parse(server/src/routes/anthropic.ts:90-117)"]
    Parse --> Translate["AnthropicToChatMessageTranslation"]
    Translate --> ModelMap["resolveAnthropicModel(server/src/services/anthropic-map.ts:91-121)"]
    ModelMap --> Loop["runFallbackLoop(server/src/lib/fallback-loop.ts:24-26)"]
    Loop --> Normalize["ResponseNormalization"]
    Normalize --> Outbound["AnthropicJsonOrSseResponse"]
    Outbound --> Client
```
Sources: [server/src/routes/anthropic.ts:34-46](), [server/src/routes/proxy.ts:61-85](), [server/src/services/anthropic-map.ts:91-121](), [server/src/lib/fallback-loop.ts:24-26]()

---

## Key Implementation Details

### 1. Request Translation & Reasoning Control
The router processes several Anthropic-specific structures via specialized mapping helpers:
*   **System Prompt:** Anthropic accepts system prompts as a top-level string or an array of blocks. The shim normalized these into the internal conversation context [server/src/routes/anthropic.ts:96-96]().
*   **Vision & Document Blocks:** Image contents encoded in base64 are transformed into OpenAI-compatible `image_url` blocks via `normalizeMessageImages` [server/src/routes/anthropic.ts:32-32](), while complex documents are converted using `convertDocumentBlock` [server/src/routes/anthropic.ts:20-20]().
*   **Reasoning Budgets:** Anthropic's native `thinking` parameter (denoting a token budget) is translated to the internal `ReasoningEffort` scale via `effortFromAnthropicThinking` [server/src/routes/anthropic.ts:124-130](), triggering reasoning workflows on supporting providers like Google Gemini or OpenAI o1.

Sources: [server/src/routes/anthropic.ts:20-130]()

### 2. Model Mapping & Claude Families
Because Anthropic clients hardcode model identifiers (e.g., `claude-3-5-sonnet` or `claude-sonnet-4-5`), FreeLLMAPI maps each Claude family to either `auto` (dynamic router selection) or a concrete model ID pinned by the operator [server/src/services/anthropic-map.ts:4-13]().

*   **Classification:** `classifyClaudeFamily` parses requested strings into `opus`, `sonnet`, `haiku`, or `default` (catch-all) [server/src/services/anthropic-map.ts:62-74]().
*   **Alias Resolution:** Planning aliases like `opusplan` are explicitly redirected to the `default` family [server/src/services/anthropic-map.ts:67-67]().
*   **Resolution Rule:** `resolveAnthropicModel` checks the `anthropic_model_map` setting. If a family points to a valid enabled model, it returns a pinned `preferredModelDbId`; otherwise, it returns `{ pinned: false }` for auto-routing [server/src/services/anthropic-map.ts:91-121]().

Title: "Claude Family Model Resolution Architecture"
```mermaid
graph TD
    NaturalInput["NaturalLanguageAlias(claude-sonnet-4-5)"] --> Classify["classifyClaudeFamily(server/src/services/anthropic-map.ts:62-74)"]
    Classify --> FamilyDecision{"ClaudeFamily?"}
    FamilyDecision -- "Yes" --> Map["getClaudeModelMap(server/src/services/anthropic-map.ts:31-45)"]
    FamilyDecision -- "No" --> Lookup["lookupEnabled(server/src/services/anthropic-map.ts:98-106)"]
    Map --> TargetCheck{"Target == 'auto'?"}
    TargetCheck -- "Yes" --> Auto["Return { pinned: false }"]
    TargetCheck -- "No" --> Lookup
    Lookup --> Resolved["resolveAnthropicModel(server/src/services/anthropic-map.ts:91-121)"]
```
Sources: [server/src/services/anthropic-map.ts:31-121](), [server/src/routes/anthropic.ts:27-27]()

### 3. Dialect Rescue & Tool Use
The shim integrates downstream dialect repair to handle models that emit text-based tool representations rather than structured tool calls [server/src/routes/anthropic.ts:18-18]().
*   **Inline Tool Rescue:** `rescueInlineToolCalls` detects text markers like `<function=...` and transforms them into proper Anthropic `tool_use` content blocks [server/src/routes/proxy.ts:19-19]().
*   **Argument Repair:** Malformed JSON arguments generated by open-weights models are corrected via `repairToolArguments` [server/src/routes/anthropic.ts:16-16]().

Sources: [server/src/routes/anthropic.ts:16-19](), [server/src/routes/proxy.ts:19-19]()

### 4. Token Counting, Documents & Model Discovery
*   **GET /v1/models:** Exposes model listings including `CLAUDE_FAMILY_ALIASES` so clients requiring Claude-formatted IDs discover valid targets [server/src/services/anthropic-map.ts:125-143]().
*   **Token Defaults:** If `max_tokens` is omitted by a client, the shim defaults to `DEFAULT_MAX_TOKENS` (1024) [server/src/routes/anthropic.ts:57-59]().

Sources: [server/src/routes/anthropic.ts:57-59](), [server/src/services/anthropic-map.ts:125-143]()

---

## Response & SSE Mapping

The shim translates internal completion envelopes back into Anthropic structures.

| Anthropic Field | Source / Logic |
| :--- | :--- |
| `stop_reason` | Mapped from internal `finish_reason` (`tool_calls` $\rightarrow$ `tool_use`, `stop` $\rightarrow$ `end_turn`) [server/src/routes/anthropic.ts:34-45]() |
| `usage` | Aggregated from underlying provider token counts [server/src/routes/anthropic.ts:5-11]() |

Sources: [server/src/routes/anthropic.ts:34-45]()

### SSE Event Sequence (`stream: true`)
1.  `message_start`: Initial envelope carrying model and role.
2.  `content_block_start`: Initialization of text or tool blocks.
3.  `content_block_delta`: Incremental text, JSON arguments, or thinking chunks.
4.  `content_block_stop`: Termination of the active block.
5.  `message_delta`: Final usage statistics and stop reasons.
6.  `message_stop`: Terminal event.

Sources: [server/src/routes/anthropic.ts:34-45](), [server/src/__tests__/routes/anthropic.test.ts:56-68]()

---

## Error Handling & Fallback Convergence

Errors are serialized into Anthropic's envelope format: `{ "type": "error", "error": { "type": "...", "message": "..." } }`.
*   **Exhaustion Behavior:** Following fallback loop convergence, if all candidate providers reject a request as invalid (returning HTTP 400), the shim returns a `400 invalid_request_error` rather than a rate limit error [server/src/lib/fallback-loop.ts:24-26]().
*   **Rate Limits:** Provider rate limit responses are translated to `429 rate_limit_error` [server/src/lib/fallback-loop.ts:24-26]().
*   **Reasoning-Only Failover:** A key improvement ensures that responses containing only reasoning traces (without actual content or tool calls) are treated as failures, triggering the fallback mechanism. This prevents coding agents from stalling on empty responses [server/src/__tests__/routes/reasoning-only-failover.test.ts:4-17]().

Sources: [server/src/lib/fallback-loop.ts:24-26](), [server/src/__tests__/routes/reasoning-only-failover.test.ts:4-17]()

---

# Page: Embeddings & Media Endpoints

# Embeddings & Media Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/components/media-models.tsx](client/src/components/media-models.tsx)
- [client/src/lib/api.test.ts](client/src/lib/api.test.ts)
- [client/src/lib/api.ts](client/src/lib/api.ts)
- [client/src/pages/EmbeddingsPage.tsx](client/src/pages/EmbeddingsPage.tsx)
- [client/src/pages/PremiumPage.tsx](client/src/pages/PremiumPage.tsx)
- [docs/en/api/01-rest-api.md](docs/en/api/01-rest-api.md)
- [server/src/__tests__/lib/module-purity.test.ts](server/src/__tests__/lib/module-purity.test.ts)
- [server/src/__tests__/routes/custom-modalities.test.ts](server/src/__tests__/routes/custom-modalities.test.ts)
- [server/src/__tests__/routes/custom-provider.test.ts](server/src/__tests__/routes/custom-provider.test.ts)
- [server/src/__tests__/routes/embeddings-retry-after.test.ts](server/src/__tests__/routes/embeddings-retry-after.test.ts)
- [server/src/__tests__/routes/media-retry-after.test.ts](server/src/__tests__/routes/media-retry-after.test.ts)
- [server/src/__tests__/routes/media-usage.test.ts](server/src/__tests__/routes/media-usage.test.ts)
- [server/src/__tests__/services/embeddings.test.ts](server/src/__tests__/services/embeddings.test.ts)
- [server/src/__tests__/services/media.test.ts](server/src/__tests__/services/media.test.ts)
- [server/src/lib/retry-hint.ts](server/src/lib/retry-hint.ts)
- [server/src/routes/embeddings.ts](server/src/routes/embeddings.ts)
- [server/src/routes/media.ts](server/src/routes/media.ts)
- [server/src/routes/ollama.ts](server/src/routes/ollama.ts)
- [server/src/services/embeddings.ts](server/src/services/embeddings.ts)
- [server/src/services/media.ts](server/src/services/media.ts)

</details>



This page details the specialized routing and management of non-chat modalities within FreeLLMAPI, specifically **Text Embeddings**, **Image Generation**, **Video Generation**, **Text-to-Speech (TTS)**, and **Speech-to-Text (Transcription)**. Unlike the chat routing engine, these modalities utilize dedicated database tables (`embedding_models` and `media_models`) and isolated failover mechanics to guarantee vector space consistency and modality isolation [server/src/services/embeddings.ts:1-5](), [server/src/services/media.ts:3-9]().

## 1. Embeddings Subsystem

The embeddings service provides OpenAI-compatible vector generation. A core architectural invariant is that embeddings can **not** fail over across different model families: vectors from distinct models occupy incompatible mathematical vector spaces, and silently switching models would corrupt any downstream vector store [server/src/services/embeddings.ts:1-5]().

### 1.1 Family-Based Routing & Matryoshka Dimensions
Routing is performed at the "Family" level. A family represents a specific model identity and its associated vector dimensions (e.g., `bge-m3` at 1024 dimensions) [server/src/services/embeddings.ts:21-33](). Failover operates strictly among different providers serving the *same* family [server/src/services/embeddings.ts:1-5]().

*   **Family Resolution:** The `resolveFamily` function maps incoming `model` strings (or `auto`) to a canonical family name or resolves provider-specific `model_id` values back to their parent family [server/src/services/embeddings.ts:79-91]().
*   **Chain Execution:** The `runEmbeddings` function iterates through enabled providers in the family ordered by `priority`, executing requests until a successful response is returned [server/src/__tests__/services/embeddings.test.ts:128-140]().
*   **Matryoshka Representation Learning (MRL):** For models supporting MRL (such as NVIDIA NeMo NIM, Google Gemini Embedding, OpenAI v3), `openAiStyleEmbed` forwards the `dimensions` parameter in the request body to enable upstream vector truncation without breaking constraints [server/src/services/embeddings.ts:134-140]().

### 1.2 Custom Embedding Endpoints & Probing
Operators can register custom OpenAI-compatible embedding endpoints via `POST /api/embeddings/custom` [server/src/routes/embeddings.ts:85-87](). To prevent vector store corruption, the system performs a **Dimension Probe** during registration:
1.  The server executes `probeEmbeddingDimensions`, sending a test input to the custom `baseUrl` [server/src/services/embeddings.ts:161-163]().
2.  It inspects the length of the returned vector array [server/src/services/embeddings.ts:163-167]().
3.  `registerCustomEmbeddingModel` validates that the probed dimension matches the family's established schema [server/src/services/embeddings.ts:131-139]().

### Diagram: Embedding Request Lifecycle
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["Embed this document text"]
    end

    subgraph "Code Entity Space"
        Route["POST /v1/embeddings"] --> Resolve["resolveFamily()"]
        Resolve --> List["listEmbeddingModels()"]
        List --> Run["runEmbeddings()"]
        Run --> Embed["openAiStyleEmbed()"]
    end

    subgraph "Data Space"
        DB1[("embedding_models")]
        DB2[("api_keys")]
    end

    NL --> Route
    List -- "Query" --> DB1
    Embed -- "Decrypt" --> DB2
    Embed -- "HTTP POST" --> Upstream["UpstreamProvider"]
```
Sources: [server/src/services/embeddings.ts:1-166](), [server/src/routes/embeddings.ts:20-63](), [server/src/__tests__/services/embeddings.test.ts:103-120]()

---

## 2. Media Subsystem (Image, Video & Audio)

Generative media routing manages Image, Video, TTS, and Transcription requests. Models are stored in the `media_models` table, preventing pollution of chat candidate pools or token budgets [server/src/services/media.ts:3-9]().

### 2.1 Modality Adapters & Voice Mapping
Modality adapters handle request translation, response normalization, and voice vocabulary mapping:
*   **Voice Normalization:** OpenAI clients frequently transmit default voice names (`alloy`, `nova`, etc.). The system translates these into native provider vocabularies via `siliconFlowVoice`, `pollinationsVoice`, and `geminiVoice` [server/src/services/media.ts:102-181]().
*   **SiliconFlow TTS:** Maps OpenAI voices to native names like `alex` or `anna` and prepends the model identifier [server/src/services/media.ts:116-130]().
*   **Google Gemini TTS:** Translates voice strings using `GEMINI_OPENAI_VOICE_MAP` to map standard names to native voices like `Schedar` or `Kore` [server/src/services/media.ts:144-158]().
*   **Video & Transcription:** `runVideoGeneration` and `runTranscription` manage asynchronous pipelines and multipart uploads, with subtitle formats and size caps stored in `meta_json` [server/src/services/media.ts:38-42](), [server/src/services/media.ts:85-90]().

### 2.2 Media Provider Selection
Media routing follows a priority failover model scoped by `modality` (`image`, `video`, `audio`, or `transcription`) [server/src/services/media.ts:35-43]().

| Modality | OpenAI Endpoint | Internal Service Function | Default Timeout |
| :--- | :--- | :--- | :--- |
| Image | `/v1/images/generations` | `runImageGeneration` | 30s [server/src/services/media.ts:104]() |
| Video | `/v1/video/generations` | `runVideoGeneration` | 300s [server/src/services/media.ts:93]() |
| Audio | `/v1/audio/speech` | `runSpeech` | 60s [server/src/services/media.ts:92]() |
| Transcription | `/v1/audio/transcriptions` | `runTranscription` | 60s [server/src/services/media.ts:36]() |

### Diagram: Media Routing Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        ImgReq["Generate a scenic photo"]
        AudioReq["Synthesize speech audio"]
    end

    subgraph "Code Entity Space"
        Router["mediaRouter"] --> Svc["media.ts"]
        Svc --> RunImg["runImageGeneration()"]
        Svc --> RunSpeech["runSpeech()"]
        RunSpeech --> VoiceMap["siliconFlowVoice() / geminiVoice()"]
    end

    subgraph "Data Space"
        Table[("media_models")]
    end

    ImgReq --> Router
    AudioReq --> Router
    Svc -- "SELECT WHERE enabled=1" --> Table
    VoiceMap --> Out["UpstreamMediaProvider"]
```
Sources: [server/src/services/media.ts:1-181](), [server/src/routes/media.ts:15-61]()

---

## 3. Dashboard Management UIs

The React frontend exposes dedicated interfaces under the dashboard for configuring embeddings and generative media.

### 3.1 Embeddings Management (`EmbeddingsPage`)
The `EmbeddingsPage` view provides:
*   **Provider Reordering:** Drag-and-drop provider priority reordering within a family using `@dnd-kit/sortable` [client/src/pages/EmbeddingsPage.tsx:92-108]().
*   **Toggles:** Enabling or disabling individual provider rows or changing the `defaultFamily` setting [client/src/pages/EmbeddingsPage.tsx:142](), [client/src/pages/EmbeddingsPage.tsx:175-183]().
*   **Usage Tracking:** Periodic polling of `/api/embeddings/usage` every 30 seconds to render request counts and token consumption [client/src/pages/EmbeddingsPage.tsx:168-172]().

### 3.2 Media Management (`MediaModelsView`)
The media views consolidate providers by logical model name, displaying provider counts, key health status, and enable toggles [client/src/components/media-models.tsx:48-130]().
*   **Modality Tabs:** Image, Video, and Audio tabs fetch per-modality usage via `/api/media/usage?modality=...` [server/src/routes/media.ts:56-62](), [client/src/components/media-models.tsx:140-153]().
*   **Custom Endpoints:** `POST /api/media/custom` registers custom image, audio, or transcription endpoints with automatic API key encryption [server/src/routes/media.ts:102-165]().

### 3.3 Custom Endpoint Cleanup
To maintain database hygiene, the system invokes `deleteUnusedCustomEndpointKey`. When a custom embedding or media model is removed, the cleanup routine verifies whether the associated credential row in `api_keys` has any remaining model references. If orphaned, the key row is deleted automatically [server/src/lib/custom-provider-cleanup.ts:1-15]().

Sources: [client/src/pages/EmbeddingsPage.tsx:1-197](), [client/src/components/media-models.tsx:1-176](), [server/src/routes/media.ts:1-207](), [server/src/lib/custom-provider-cleanup.ts:1-15]()

---

# Page: Fusion Multi-Model Synthesis

# Fusion Multi-Model Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/dev/mockApi.ts](client/dev/mockApi.ts)
- [client/src/components/token-usage-bar.tsx](client/src/components/token-usage-bar.tsx)
- [client/src/lib/budget-legend.test.ts](client/src/lib/budget-legend.test.ts)
- [client/src/lib/budget-legend.ts](client/src/lib/budget-legend.ts)
- [client/src/pages/FallbackPage.tsx](client/src/pages/FallbackPage.tsx)
- [client/src/pages/FusionPage.tsx](client/src/pages/FusionPage.tsx)
- [client/src/pages/KeysPage.tsx](client/src/pages/KeysPage.tsx)
- [server/src/__tests__/db/migrate/unified-key-output.test.ts](server/src/__tests__/db/migrate/unified-key-output.test.ts)
- [server/src/__tests__/lib/budget.test.ts](server/src/__tests__/lib/budget.test.ts)
- [server/src/__tests__/routes/fallback.test.ts](server/src/__tests__/routes/fallback.test.ts)
- [server/src/__tests__/routes/fusion.test.ts](server/src/__tests__/routes/fusion.test.ts)
- [server/src/__tests__/routes/responses-fusion.test.ts](server/src/__tests__/routes/responses-fusion.test.ts)
- [server/src/__tests__/routes/responses-translate.test.ts](server/src/__tests__/routes/responses-translate.test.ts)
- [server/src/__tests__/routes/responses.test.ts](server/src/__tests__/routes/responses.test.ts)
- [server/src/__tests__/services/fusion.test.ts](server/src/__tests__/services/fusion.test.ts)
- [server/src/db/migrations/20260101_000000_legacy_baseline.ts](server/src/db/migrations/20260101_000000_legacy_baseline.ts)
- [server/src/lib/budget.ts](server/src/lib/budget.ts)
- [server/src/routes/fallback.ts](server/src/routes/fallback.ts)
- [server/src/routes/profiles.ts](server/src/routes/profiles.ts)
- [server/src/services/fusion.ts](server/src/services/fusion.ts)

</details>



The Fusion system is a multi-model ensemble architecture implemented in `server/src/services/fusion.ts` [server/src/services/fusion.ts:1-24](). It fans out a single user prompt to a panel of diverse LLMs concurrently, then synthesizes their outputs into a single consolidated response or picks the best individual answer. This mitigates model hallucinations and harnesses the collective intelligence of the free-tier model pool.

## System Overview & Core Capabilities

Fusion is triggered by sending a chat completion request with the virtual model identifier `FUSION_MODEL_ID` (`fusion`) or a suffixed form like `fusion:smart` [server/src/services/fusion.ts:24-30](). When intercepted by the routing engine, it executes a multi-step parallel evaluation instead of a standard serial fallback loop.

### Key Capabilities
*   **Concurrent Fan-out**: Dispatches requests in parallel to multiple models (the "Panel") via `Promise.allSettled` [server/src/services/fusion.ts:2-6]().
*   **Synthesis Strategies**:
    *   `synthesize`: A designated "Judge" model reviews all successful panel answers and synthesizes a final unified response [server/src/services/fusion.ts:104-118]().
    *   `best_of`: Bypasses the judge pass, returning the longest individual panel answer to save tokens and reduce latency [server/src/services/fusion.ts:104-118]().
*   **Dynamic vs Explicit Panel Selection**: 
    *   *Auto Mode*: Automatically selects `k` models from the top of the ranked Fallback Chain while maximizing provider and family diversity using routing helpers [server/src/services/fusion.ts:4-6]().
    *   *Explicit Mode*: Uses an operator- or client-defined list of model IDs in the `models` array [server/src/services/fusion.ts:104-118]().
*   **Vision Awareness**: Automatically detects image content in chat messages and filters potential panel members to ensure only vision-capable models are included [server/src/services/fusion.ts:17](), [server/src/__tests__/routes/responses.test.ts:82-108]().

Sources: [server/src/services/fusion.ts:1-30](), [server/src/services/fusion.ts:104-118](), [server/src/__tests__/routes/responses.test.ts:82-108]()

## Implementation & Data Flow

The fusion execution flow is orchestrated via core service routines in `server/src/services/fusion.ts` [server/src/services/fusion.ts:1-24]().

### 1. Panel Formation & Configuration Resolution
Incoming requests are parsed against `fusionConfigSchema` [server/src/services/fusion.ts:104-118]() and merged with the dashboard-managed saved default retrieved via `getSavedFusionConfig()` [server/src/services/fusion.ts:149-156](). Panel sizes are bounded by `DEFAULT_PANEL_K` (4) and `HARD_MAX_PANEL_K` (8) [server/src/services/fusion.ts:40-41]().

### 2. Parallel Execution (Fan-out)
Each slot in the panel is executed concurrently. If a slot encounters a rate limit or payment required error, it rotates keys or drops out cleanly without failing the entire panel [server/src/services/fusion.ts:3-11](). Tool-bearing panel candidates are bounded by `withToolCallDeadline` to prevent stalled providers from blocking the ensemble [server/src/services/fusion.ts:80-95]().

### 3. Synthesis and Quorum
If the strategy is `synthesize` and the number of successful answers meets `SYNTHESIS_QUORUM` (2), judge synthesis is invoked [server/src/services/fusion.ts:44](). If only one panel member succeeds, that survivor is returned directly, avoiding an unnecessary single-input judge call [server/src/services/fusion.ts:42-44]().

Title: "Fusion Request Lifecycle and Code Entity Mapping"
```mermaid
graph TD
    UserPrompt["UserPrompt"] -- "POST /v1/chat/completions {model: 'fusion'}" --> proxyRouter["proxyRouter"]
    proxyRouter -- "isFusionModel()" --> fusionChatCompletion["fusionChatCompletion"]
    
    subgraph "PanelGeneration"
        fusionChatCompletion -- "resolveEffectiveConfig()" --> fusionConfigSchema["fusionConfigSchema"]
        fusionConfigSchema -- "Auto Mode" --> routeRequest["routeRequest()"]
        fusionConfigSchema -- "Explicit Mode" --> dbSettings["settings table"]
        fusionChatCompletion -- "contentToString()" --> selectPanel["selectPanel()"]
    end
    
    routeRequest -- "k candidates" --> fanOut["Promise.allSettled()"]
    dbSettings -- "fixed list" --> fanOut
    
    subgraph "ParallelExecution"
        fanOut --> runPanelSlot_1["runPanelSlot_1"]
        fanOut --> runPanelSlot_2["runPanelSlot_2"]
        fanOut --> runPanelSlot_N["runPanelSlot_N"]
    end
    
    runPanelSlot_1 & runPanelSlot_2 & runPanelSlot_N --> quorumCheck{"SYNTHESIS_QUORUM reached?"}
    
    subgraph "Synthesis"
        quorumCheck -- "Yes (Strategy: synthesize)" --> runJudgeSynthesis["runJudgeSynthesis()"]
        quorumCheck -- "Yes (Strategy: best_of)" --> bestOf["Select Longest Response"]
        quorumCheck -- "No (1 survivor)" --> returnSingle["Return survivor directly"]
    end
    
    runJudgeSynthesis -- "stripImagesFromMessages()" --> finalResponse["Final ChatCompletionResponse"]
    bestOf & returnSingle --> finalResponse
```
Sources: [server/src/services/fusion.ts:1-30](), [server/src/services/fusion.ts:80-118](), [server/src/services/fusion.ts:149-156]()

## Saved Configuration & Pruning

The dashboard manages global defaults persisted in the SQLite `settings` table under the key `fusion_config`, validated by `savedFusionConfigSchema` [server/src/services/fusion.ts:134-143]().

| Setting Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `mode` | `auto` \| `explicit` | `auto` | Panel source selection mechanism [server/src/services/fusion.ts:135]() |
| `models` | `string[]` | `[]` | Explicit model IDs when mode is `explicit` [server/src/services/fusion.ts:136]() |
| `judge` | `string \| null` | `null` | Specific judge model ID, or `null` for auto [server/src/services/fusion.ts:137]() |
| `k` | `number` | `4` | Panel size `k`, clamped to `panelMaxK()` [server/src/services/fusion.ts:97-102](), [server/src/services/fusion.ts:138]() |
| `strategy` | `synthesize` \| `best_of` | `synthesize` | Ensemble consolidation strategy [server/src/services/fusion.ts:139]() |
| `expose_panel` | `boolean` | `false` | Include per-model panel outputs under `x_fusion` [server/src/services/fusion.ts:140]()

Sources: [server/src/services/fusion.ts:97-102](), [server/src/services/fusion.ts:134-143]()

## Dashboard UI & Integration (`FusionPage.tsx`)

The React frontend interface is located at `client/src/pages/FusionPage.tsx` [client/src/pages/FusionPage.tsx:46-53](). It provides controls for panel mode toggling, explicit model selection with search and provider filtering [client/src/pages/FusionPage.tsx:84-90](), panel size scaling (`k`), strategy selection, and judge model configuration. It leverages `buildModelOptions` from `client/src/lib/model-groups.ts` to respect model unification settings [client/src/pages/FusionPage.tsx:73]().

Title: "Fusion UI-to-Code Mapping"
```mermaid
graph LR
    subgraph "Frontend [FusionPage.tsx]"
        Toggle["Panel Source Toggle"]
        KInput["Panel Size Input"]
        JudgeSelect["Judge Model Picker"]
        StrategyRadio["Strategy Selector"]
        SearchInput["Search & Filter"]
    end

    subgraph "Settings API [Express]"
        RouteGET["GET /api/settings/fusion"]
        RoutePUT["PUT /api/settings/fusion"]
    end

    subgraph "Backend [services/fusion.ts]"
        SvcGet["getSavedFusionConfig()"]
        SvcSet["setSavedFusionConfig()"]
        Schema["savedFusionConfigSchema"]
    end

    Toggle & KInput & JudgeSelect & StrategyRadio --> RoutePUT
    RoutePUT --> Schema
    Schema --> SvcSet
    SvcSet -- "setSetting()" --> DB[("SQLite settings table")]
    DB -- "fusion_config" --> SvcGet
    SvcGet --> RouteGET
    RouteGET --> Toggle
```
Sources: [client/src/pages/FusionPage.tsx:46-109](), [client/src/lib/model-groups.ts:40-74](), [server/src/services/fusion.ts:134-156]()

## Logging, Analytics & Constraints

*   **Request Attribution**: Every sub-call dispatched during panel execution and judge synthesis is logged via `logRequest` and tagged with `FUSION_TAG` (`fusion`) for analytics tracking [server/src/services/fusion.ts:12-34]().
*   **Error Sanity**: Upstream provider errors encountered by panel members are sanitized using `sanitizeProviderErrorMessage` before being added to response metadata [server/src/services/fusion.ts:18]().
*   **Token Aggregation**: Token usage and latencies across all panel members and the judge call are aggregated and recorded into request metrics via `recordTokens` and `recordRequest` [server/src/services/fusion.ts:7-11]().

Sources: [server/src/services/fusion.ts:7-34]()

---

# Page: MCP Server & OpenAPI Docs

# MCP Server & OpenAPI Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/architecture/06-observability.md](docs/en/architecture/06-observability.md)
- [docs/en/clients/01-agent-clients.md](docs/en/clients/01-agent-clients.md)
- [docs/en/env/01-variables.md](docs/en/env/01-variables.md)
- [examples/chatgpt/tunnel-client.yaml.example](examples/chatgpt/tunnel-client.yaml.example)
- [server/src/__tests__/routes/mcp.test.ts](server/src/__tests__/routes/mcp.test.ts)
- [server/src/routes/mcp.ts](server/src/routes/mcp.ts)

</details>



FreeLLMAPI provides two specialized API surfaces beyond its primary OpenAI and Anthropic proxies: a **Model Context Protocol (MCP)** server for agentic introspection and a self-hosted **OpenAPI documentation** suite. These endpoints allow both machines (agents) and humans to understand the gateway's current state, available models, and routing logic without external internet dependencies.

Sources: [server/src/routes/mcp.ts:15-34]()

---

## Model Context Protocol (MCP) Server

The MCP server is a stateless, Streamable HTTP implementation of the Model Context Protocol. It is mounted at `POST /mcp` [server/src/routes/mcp.ts:15-16]() and serves as a gateway introspection surface for MCP-speaking agents such as Claude Code, Cursor, or Cline [docs/en/clients/01-agent-clients.md:43-69]().

### Protocol Implementation
The server implementation is located in `server/src/routes/mcp.ts`. It provides a hand-rolled JSON-RPC 2.0 interface designed to be lightweight and compatible with the latest MCP specifications without heavy external SDK dependencies [server/src/routes/mcp.ts:26-30]().

- **Transport**: Stateless HTTP (`POST` only). GET requests result in a `405` error [server/src/routes/mcp.ts:29-30]().
- **Protocol Version**: Always negotiated to `2025-06-18`, which rejects JSON-RPC batches to align strictly with transport guarantees [server/src/routes/mcp.ts:37-42](). This behavior is tested in [server/src/__tests__/routes/mcp.test.ts:48-62]().
- **Authentication**: Mirrors the `/v1` proxy using the unified API key as a Bearer token or `x-api-key` header [server/src/routes/mcp.ts:32-32](), validated via `extractApiToken` [server/src/routes/mcp.ts:4-4]() and `timingSafeStringEqual` [server/src/routes/mcp.ts:4-4](). Requests without valid auth receive a `401` JSON-RPC error [server/src/__tests__/routes/mcp.test.ts:42-46]().

### Introspection & Inference Tools
The MCP server exposes a robust suite of tools for inspecting system health, usage, and configuration, plus a dedicated inference tool (`ask_freellmapi`) that routes execution through the standard `/v1/chat/completions` pipeline [server/src/routes/mcp.ts:18-24](), [server/src/__tests__/routes/mcp.test.ts:131-144]():

| Tool Name | Purpose | Implementation Source |
| :--- | :--- | :--- |
| `list_models` | Lists all usable models and their capabilities. | `buildModelListing()` [server/src/routes/mcp.ts:5-5]() |
| `provider_health` | Reports platform key status and active cooldowns. | `getDb()` queries [server/src/routes/mcp.ts:96-130]() |
| `usage_summary` | Aggregates request counts and token usage over ranges. | `request_hourly` queries [server/src/routes/mcp.ts:134-152]() |
| `cache_stats` | Displays cache hits and token savings. | `getCacheStats()` [server/src/routes/mcp.ts:9-9]() |
| `compression_stats` | Reports prompt compression pipeline performance. | `getCompressionStats()` [server/src/routes/mcp.ts:10-10]() |
| `routing_info` | Shows current strategy and model routing scores. | `getRoutingScores()` [server/src/routes/mcp.ts:7-7]() |
| `set_routing_strategy` | Allows agents to modify the active routing strategy. | `setRoutingStrategy()` [server/src/routes/mcp.ts:7-7]() |
| `ask_freellmapi` | Executes a non-streaming chat completion via `/v1`. | Local proxy route loop [server/src/routes/mcp.ts:22-24]() |

The `usage_summary` tool correctly handles time range calculations, including boundary days, as demonstrated in [server/src/__tests__/routes/mcp.test.ts:106-129](). It also gracefully falls back to a 24-hour range if an invalid range is provided [server/src/__tests__/routes/mcp.test.ts:97-104]().

### MCP Data Flow and Code Mapping

The following diagram illustrates how an MCP request is processed through the server architecture, bridging natural language interactions with specific codebase entities.

Title: "MCP Request Lifecycle"
```mermaid
graph TD
    subgraph "RequestEntry"
        A["POST_/mcp"] --> B["mcpRouter (server/src/routes/mcp.ts)"]
    end

    subgraph "mcpRouterLogic"
        B --> C{"JSON-RPC Method"}
        C -- "initialize" --> D["NegotiateVersion"]
        C -- "tools/list" --> E["ReturnToolDefinitions"]
        C -- "tools/call" --> F["ExecuteToolLogic"]
    end

    subgraph "BackendEntityMapping"
        F -- "list_models" --> G["buildModelListing (server/src/services/model-listing.ts)"]
        F -- "routing_info" --> H["getRoutingStrategy, getRoutingScores (server/src/services/router.ts)"]
        F -- "provider_health" --> I["api_keys_and_cooldowns_query (server/src/routes/mcp.ts)"]
        F -- "ask_freellmapi" --> J["runInboundChat (server/src/routes/proxy.ts)"]
    end
```
Sources: [server/src/routes/mcp.ts](), [server/src/routes/proxy.ts](), [server/src/services/model-listing.ts](), [server/src/services/router.ts]()

---

## Health & Operational Endpoints

FreeLLMAPI provides machine-readable status endpoints for meta-gateways and load balancers. These are managed by the health and status routing layers.

- **`GET /health`**: General health check endpoint.
- **`GET /api/status`**: Detailed system status rollup.
- **`GET /api/providers`**: Returns an aggregate per-platform status rollup, including active cooldowns and key counts.

Sources: [server/src/routes/mcp.ts:96-130]()

---

## OpenAPI Documentation

The server provides a self-hosted documentation surface via its documentation router. This allows developers to view the API contract without external internet access.

### Endpoints
- **`GET /v1/openapi.json`**: Serves the OpenAPI specification file.
- **`GET /v1/docs`**: Serves an interactive documentation UI for exploring endpoints.

### Implementation Details
The documentation surface describes the primary inference and management routes:
- **Proxy Chat**: `/v1/chat/completions`
- **Anthropic Shim**: `/v1/messages`
- **Gemini Native**: `/v1beta/models`
- **Ollama Emulation**: `/api/*`

The `ask_freellmapi` MCP tool deliberately loops through the same local `/v1/chat/completions` route, ensuring consistent routing, fallback, caching, token accounting, and error handling [docs/en/architecture/06-observability.md:88-93]().

### Code Entity Mapping: Documentation & Routing

This diagram maps the public documentation routes to the actual internal router entities.

Title: "Documentation Service Mapping"
```mermaid
graph LR
    subgraph "ClientInterface"
        U1["GET_/v1/docs"]
        U2["GET_/v1/openapi.json"]
    end

    subgraph "ServerRouters"
        U1 --> DR["docsRouter (server/src/routes/docs.ts)"]
        U2 --> DR
        DR --> SPEC["OpenAPISpecDefinition"]
    end

    subgraph "DocumentedRouteEntities"
        SPEC -.-> PR["proxyRouter (server/src/routes/proxy.ts)"]
        SPEC -.-> AR["anthropicRouter (server/src/routes/anthropic.ts)"]
        SPEC -.-> GR["geminiRouter (server/src/routes/gemini.ts)"]
        SPEC -.-> OR["ollamaRouter (server/src/routes/ollama.ts)"]
    end
```
Sources: [server/src/routes/docs.ts]()

---

## Technical Summary Table

| Feature | Endpoint | Auth Method | Implementation File |
| :--- | :--- | :--- | :--- |
| **MCP Gateway** | `POST /mcp` | Unified Key (Bearer) | `server/src/routes/mcp.ts` |
| **OpenAPI Spec** | `GET /v1/openapi.json` | None | `server/src/routes/docs.ts` |
| **Interactive UI** | `GET /v1/docs` | None | `server/src/routes/docs.ts` |
| **Provider Status** | `GET /api/providers` | Dashboard Token / Auth | `server/src/routes/status.ts` |
| **Model Catalog** | `GET /api/models` | Dashboard Token / Auth | `server/src/routes/models.ts` |

Sources: [server/src/routes/mcp.ts:15-35](), [server/src/routes/docs.ts]()

---

# Page: Responses API, Gemini & Ollama Emulation Surfaces

# Responses API, Gemini & Ollama Emulation Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/api/01-rest-api.md](docs/en/api/01-rest-api.md)
- [server/src/__tests__/db/migrate/unified-key-output.test.ts](server/src/__tests__/db/migrate/unified-key-output.test.ts)
- [server/src/__tests__/lib/module-purity.test.ts](server/src/__tests__/lib/module-purity.test.ts)
- [server/src/__tests__/routes/embeddings-retry-after.test.ts](server/src/__tests__/routes/embeddings-retry-after.test.ts)
- [server/src/__tests__/routes/fusion.test.ts](server/src/__tests__/routes/fusion.test.ts)
- [server/src/__tests__/routes/reasoning-only-failover.test.ts](server/src/__tests__/routes/reasoning-only-failover.test.ts)
- [server/src/__tests__/routes/responses-fusion.test.ts](server/src/__tests__/routes/responses-fusion.test.ts)
- [server/src/__tests__/routes/responses-translate.test.ts](server/src/__tests__/routes/responses-translate.test.ts)
- [server/src/__tests__/routes/responses.test.ts](server/src/__tests__/routes/responses.test.ts)
- [server/src/__tests__/services/embeddings.test.ts](server/src/__tests__/services/embeddings.test.ts)
- [server/src/__tests__/services/fusion.test.ts](server/src/__tests__/services/fusion.test.ts)
- [server/src/db/migrations/20260101_000000_legacy_baseline.ts](server/src/db/migrations/20260101_000000_legacy_baseline.ts)
- [server/src/lib/inbound-chat.ts](server/src/lib/inbound-chat.ts)
- [server/src/lib/retry-hint.ts](server/src/lib/retry-hint.ts)
- [server/src/routes/anthropic.ts](server/src/routes/anthropic.ts)
- [server/src/routes/ollama.ts](server/src/routes/ollama.ts)
- [server/src/routes/proxy.ts](server/src/routes/proxy.ts)
- [server/src/routes/responses.ts](server/src/routes/responses.ts)
- [server/src/services/embeddings.ts](server/src/services/embeddings.ts)
- [server/src/services/fusion.ts](server/src/services/fusion.ts)
- [server/src/services/router.ts](server/src/services/router.ts)

</details>



This page details the non-OpenAI inbound protocol surfaces supported by FreeLLMAPI. This includes the OpenAI Responses API shim (`/v1/responses`) for Codex `[server/src/routes/responses.ts:61-77]()`, the native Gemini (`/v1beta`) wire surface, Ollama emulation (`/api/tags`, `/api/chat`, `/api/generate`, `/api/embed`) `[server/src/routes/ollama.ts:15-124]()`, revocable URL tokens (`/v1/t/:token`) `[server/src/routes/proxy.ts:52-57]()`, and the shared `runInboundChat` helper function `[server/src/lib/inbound-chat.ts:173-178]()` that underpins these implementations. These surfaces allow various clients and tools to interact with FreeLLMAPI using their native protocols, which are then translated to FreeLLMAPI's internal chat message format and routed through its robust fallback and routing engine.

Sources: `[server/src/routes/responses.ts:61-77]()`, `[server/src/lib/inbound-chat.ts:173-178]()`, `[server/src/routes/proxy.ts:52-57]()`, `[server/src/routes/ollama.ts:15-124]()`

## OpenAI Responses API Shim (`/v1/responses`)

The Responses API shim at `POST /v1/responses` provides compatibility for clients that speak the OpenAI Responses API, such as Codex `[server/src/routes/responses.ts:61-77]()`. This endpoint accepts a Responses-shaped request, translates it to the internal chat-message format, runs it through the SAME shared fallback loop as the proxy (`runFallbackLoop`), and translates the result back into the Responses object / SSE event stream Codex expects `[server/src/routes/responses.ts:61-77]()`. This ensures that features like cooldowns, rate limiting, and intelligent routing are applied consistently across all inbound protocols.

The shim handles various message types, including `message`, `function_call`, `function_call_output`, `computer_call`, `computer_call_output`, `reasoning`, and `local_shell_call` `[server/src/routes/responses.ts:94-154]()`. It is designed to be lenient, accepting and ignoring unknown fields to maintain compatibility with evolving API surfaces.

### Request Schema and Translation

The incoming request body is validated against a permissive Zod schema (`messageItemSchema`, `contentPartSchema`, etc.) that captures essential fields for chat completion `[server/src/routes/responses.ts:94-156]()`. Key fields include `input`, `model`, `stream`, `max_tokens`, `temperature`, `top_p`, `stop_sequences`, `tools`, and `tool_choice`.

The `input` array containing conversation history is mapped to FreeLLMAPI's internal `ChatMessage` structure:
*   **Role Mapping**: `user`, `assistant`, `system`, and `developer` roles map directly `[server/src/routes/responses.ts:98]()`.
*   **Content Handling**: `input_text` parts map to text blocks; `input_image` parts with `image_url` convert to `image_url` content blocks, triggering vision routing (`requireVision = true`) `[server/src/__tests__/routes/responses.test.ts:78-108]()`. `file_id`-only image parts are rejected with HTTP 422 `[server/src/__tests__/routes/responses.test.ts:148-161]()`.
*   **Tool Calls**: `function_call` items are transformed into `ChatToolCall` objects `[server/src/routes/responses.ts:102-108]()`.
*   **Reasoning**: `reasoning` items feed the `reasoningEffort` parameter `[server/src/routes/responses.ts:141-146]()`.

### Response Handling and Error Convergence

For non-streaming responses, the final `ChatMessage` output is converted back into a Responses-compatible JSON payload containing `output_text`, `output_reasoning`, `output_function_call`, and `usage` statistics. For streaming requests, Server-Sent Events (SSE) emit `response.started`, `response.delta`, `response.reasoning_delta`, `response.function_call_delta`, and `response.completed` events. The SSE skeleton is held until the first meaningful content chunk arrives, enabling transparent failover.

```mermaid
graph TD
    Client["Client (Codex)"] -->|"POST /v1/responses"| responsesRouter["server/src/routes/responses.ts:responsesRouter"]
    responsesRouter -->|"z.object() Zod Parse"| messageItemSchema["server/src/routes/responses.ts:messageItemSchema"]
    messageItemSchema -->|"Map to ChatMessage"| runInboundChat["server/src/lib/inbound-chat.ts:runInboundChat"]
    runInboundChat -->|"runFallbackLoop()"| runFallbackLoop["server/src/lib/fallback-loop.ts:runFallbackLoop"]
    runFallbackLoop -->|"dispatch()"| BaseProvider["server/src/providers/base.js:BaseProvider"]
    BaseProvider -->|"SSE / JSON"| responsesRouter
    responsesRouter -->|"Responses Object / SSE"| Client
```
**Responses API Shim Natural Language to Code Entity Mapping**
Sources: `[server/src/routes/responses.ts:50-156]()`, `[server/src/__tests__/routes/responses.test.ts:54-161]()`, `[server/src/lib/inbound-chat.ts:173-189]()`

## Gemini (`/v1beta`) Wire Surface & Ollama Emulation

FreeLLMAPI provides native endpoint implementations for alternative wire protocols, mapping them directly into the shared inbound chat infrastructure:
*   **Gemini Surface (`/v1beta`)**: Maps native Gemini protocol payloads, multimodal inputs, `tool_config`, and `safety_settings` into internal `ChatMessage` structs and delegates to `runInboundChat` `[server/src/lib/inbound-chat.ts:173-178]()`.
*   **Ollama Emulation (`/api/tags`, `/api/chat`, `/api/generate`, `/api/embed`)**: Supported via `ollamaRouter` in `[server/src/routes/ollama.ts:15]()`. It exposes model metadata through `buildModelListing` `[server/src/routes/ollama.ts:98]()`, handles execution for `/api/chat` and `/api/generate` via `runInboundChat`, and routes embeddings for `/api/embed` through `runEmbeddings` `[server/src/routes/ollama.ts:12]()`. Access is governed by `getOllamaEmulationMode` and loopback validation rules `[server/src/routes/ollama.ts:17-37]()`.

Sources: `[server/src/lib/inbound-chat.ts:173-178]()`, `[server/src/routes/ollama.ts:15-181]()`, `[server/src/routes/ollama.ts:98]()`, `[server/src/routes/ollama.ts:12]()`, `[server/src/routes/ollama.ts:17-37]()`

## Revocable URL Tokens (`/v1/t/:token`)

The `/v1/t/:token` endpoint issues revocable URL tokens to grant temporary or constrained access to inference endpoints without exposing primary API keys. Secure comparison of tokens uses `timingSafeStringEqual` `[server/src/routes/proxy.ts:54-57]()` to prevent timing attacks. This function is re-exported from `system-prompt.ts` `[server/src/routes/proxy.ts:54]()` for use across various routes.

Sources: `[server/src/routes/proxy.ts:54-57]()`, `[server/src/routes/proxy.ts:54]()`

## Shared `runInboundChat` Helper and Execution Pipeline

The `runInboundChat` function (`[server/src/lib/inbound-chat.ts:173-178]()`) provides provider-neutral execution for all non-OpenAI inbound protocol surfaces. It encapsulates common routing, retries, cooldown updates, usage accounting, and request state tracking.

### Workflow

1.  **Image Normalization**: Inline images are scaled down via `normalizeMessageImages` if they exceed size thresholds before token estimation `[server/src/lib/inbound-chat.ts:179-183]()`.
2.  **Token Estimation & Budgeting**: Estimates input tokens (`estimateTokens`) `[server/src/lib/inbound-chat.ts:89-96]()` and applies token budget guardrails via `applyTokenBudget` `[server/src/lib/inbound-chat.ts:184-188]()`.
3.  **Model Resolution**: Resolves pinned models through `resolvePin` `[server/src/lib/inbound-chat.ts:111-154]()`, checks unification group bindings (`getModelGroups`, `resolveRequestedIdForDispatch`), and verifies model availability.
4.  **Fallback Loop Execution**: Delegates execution to `runFallbackLoop` (`[server/src/lib/fallback-loop.ts:26-30]()`) for retries, error classification, cooldown management, and metric logging via `logRequest` (`[server/src/lib/request-log.ts:49-81]()`).
5.  **Wire Translation**: Formats output using the `InboundChatWire` abstraction methods (`sendNonStream`, `startStream`, `sendTextDelta`, `finishStream`) `[server/src/lib/inbound-chat.ts:78-87]()`.

```mermaid
graph TD
    NonOpenAI["Ollama / Gemini / Responses"] -->|"Call"| runInboundChat["server/src/lib/inbound-chat.ts:runInboundChat"]
    runInboundChat -->|"Normalize"| normalizeMessageImages["server/src/lib/image-normalize.ts:normalizeMessageImages"]
    normalizeMessageImages -->|"Estimate Tokens"| estimateTokens["server/src/lib/inbound-chat.ts:estimateTokens"]
    estimateTokens -->|"Budget"| applyTokenBudget["server/src/lib/guardrails.ts:applyTokenBudget"]
    applyTokenBudget -->|"Resolve Model Pin"| resolvePin["server/src/lib/inbound-chat.ts:resolvePin"]
    resolvePin -->|"Execute Fallback Loop"| runFallbackLoop["server/src/lib/fallback-loop.ts:runFallbackLoop"]
    runFallbackLoop -->|"Log Request"| logRequest["server/src/lib/request-log.ts:logRequest"]
    logRequest -->|"Wire Translation"| InboundChatWire["server/src/lib/inbound-chat.ts:InboundChatWire"]
```
**`runInboundChat` Natural Language to Code Entity Execution Pipeline**
Sources: `[server/src/lib/inbound-chat.ts:78-189]()`, `[server/src/lib/request-log.ts:49-81]()`, `[server/src/lib/inbound-chat.ts:89-96]()`, `[server/src/lib/inbound-chat.ts:111-154]()`

---

# Page: Provider Adapters

# Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/providers/01-supported-platforms.md](docs/en/providers/01-supported-platforms.md)
- [docs/en/providers/04-recurring-credit-gateways.md](docs/en/providers/04-recurring-credit-gateways.md)
- [docs/en/providers/OVERVIEW.md](docs/en/providers/OVERVIEW.md)
- [docs/zh-cn/providers/01-supported-platforms.md](docs/zh-cn/providers/01-supported-platforms.md)
- [docs/zh-cn/providers/04-recurring-credit-gateways.md](docs/zh-cn/providers/04-recurring-credit-gateways.md)
- [docs/zh-cn/providers/OVERVIEW.md](docs/zh-cn/providers/OVERVIEW.md)
- [server/src/__tests__/providers/google.test.ts](server/src/__tests__/providers/google.test.ts)
- [server/src/__tests__/providers/openai-compat.test.ts](server/src/__tests__/providers/openai-compat.test.ts)
- [server/src/__tests__/providers/recurring-credit-gateways.test.ts](server/src/__tests__/providers/recurring-credit-gateways.test.ts)
- [server/src/providers/aihorde.ts](server/src/providers/aihorde.ts)
- [server/src/providers/base.ts](server/src/providers/base.ts)
- [server/src/providers/cloudflare.ts](server/src/providers/cloudflare.ts)
- [server/src/providers/cohere.ts](server/src/providers/cohere.ts)
- [server/src/providers/electronhub.ts](server/src/providers/electronhub.ts)
- [server/src/providers/google.ts](server/src/providers/google.ts)
- [server/src/providers/openai-compat.ts](server/src/providers/openai-compat.ts)

</details>



The **Provider Adapter** layer serves as the translation and normalization tier between FreeLLMAPI's internal routing engine and the diverse APIs of various LLM providers [docs/en/providers/01-supported-platforms.md:1-12](). By implementing a unified interface, the system can treat heterogeneous services (like Google Gemini's native format, Cloudflare Workers AI, and standard OpenAI endpoints) as interchangeable components in a fallback chain.

### Provider Registry Pattern

FreeLLMAPI uses a registry pattern to manage available platforms across its supported ecosystem. Each platform is associated with a specific implementation of the `BaseProvider` class [server/src/providers/base.ts:1-154]().

*   **Registry Initialization**: The providers map serves as the central lookup table for supported platforms [server/src/providers/index.ts:12-174]().
*   **Registration**: Providers are instantiated and registered during server startup with platform-specific configuration like custom timeouts or headers [server/src/providers/index.ts:14-174]().
*   **Resolution**: The routing engine and key management routes use the `Platform` type to retrieve the appropriate adapter at runtime [server/src/routes/keys.ts:7]().

For detailed information on registry internals, model discovery, tombstoning, and custom endpoints, see [Provider Registry & Custom Providers](#5.3).

Sources: [server/src/providers/index.ts:12-174](), [server/src/routes/keys.ts:7](), [server/src/providers/base.ts:1-154]()

### The BaseProvider Interface

All adapters extend the `BaseProvider` abstract class, which defines the contract for chat completions, streaming, and key validation.

| Method / Property | Description |
| :--- | :--- |
| `chatCompletion` | Executes a non-streaming chat request and returns a normalized `ChatCompletionResponse` [server/src/providers/base.ts:100-154](). |
| `streamChatCompletion` | Returns an `AsyncGenerator` yielding `ChatCompletionChunk` objects for SSE streaming [server/src/providers/base.ts:100-154](). |
| `validateKey` | Probes the provider's API endpoint to check key health and report validation status [server/src/providers/base.ts:131-147](). |
| `readSseStream` | A utility for parsing Server-Sent Events with inactivity timeouts and first-byte grace budgets [server/src/providers/base.ts:1-14](). |
| `keyless` | A boolean flag indicating if the provider supports anonymous access (e.g., Kilo, OVH, AI Horde) [server/src/providers/aihorde.ts:65-72](). |

Sources: [server/src/providers/base.ts:1-154](), [server/src/providers/aihorde.ts:65-72]()

### Entity Mapping: Code to Logic

The following diagrams bridge natural language system descriptions to concrete code entities within the codebase.

#### Provider Registry Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1["Google Gemini"]
        P2["NVIDIA NIM"]
        P3["Cohere"]
        P4["Cloudflare Workers AI"]
        P5["AI Horde"]
        P6["OpenAI-Compatible (Generic)"]
        P7["Custom OpenAI Endpoint"]
    end

    subgraph "CodeEntitySpace"
        Registry["providersMap"]
        Base["BaseProvider"]
        
        Google["GoogleProvider"]
        OpenAICompat["OpenAICompatProvider"]
        Cohere["CohereProvider"]
        Cloudflare["CloudflareProvider"]
        AIHorde["AIHordeProvider"]
    end

    P1 --> Google
    P2 --> OpenAICompat
    P3 --> Cohere
    P4 --> Cloudflare
    P5 --> AIHorde
    P6 --> OpenAICompat
    P7 --> OpenAICompat

    Google -- "extends" --> Base
    OpenAICompat -- "extends" --> Base
    Cohere -- "extends" --> Base
    Cloudflare -- "extends" --> Base
    AIHorde -- "extends" --> Base

    Google -- "register" --> Registry
    OpenAICompat -- "register" --> Registry
    Cohere -- "register" --> Registry
    Cloudflare -- "register" --> Registry
    AIHorde -- "register" --> Registry
```
Sources: [server/src/providers/openai-compat.ts:67-106](), [server/src/providers/google.ts:10-15](), [server/src/providers/cloudflare.ts:26-36]()

#### Request Execution Flow
```mermaid
sequenceDiagram
    participant R as "routingEngine"
    participant P as "ProviderRegistry"
    participant A as "BaseProviderAdapter"
    participant U as "UpstreamAPI"

    R->>P: "resolveProvider(platform)"
    P-->>R: "Instance of BaseProvider"
    R->>A: "chatCompletion(apiKey, messages, modelId, options)"
    A->>A: "fetchWithTimeout()"
    A->>U: "HTTP POST (Provider Endpoint)"
    U-->>A: "Raw JSON or SSE Stream"
    A->>A: "recordQuotaObservationsFromResponse()"
    A-->>R: "Normalized ChatCompletionResponse"
```
Sources: [server/src/providers/openai-compat.ts:157-223](), [server/src/providers/cloudflare.ts:52-106](), [server/src/services/provider-quota.ts:1-100]()

### Specialized Provider Implementations

While a vast majority of registered platforms ride directly on the `OpenAICompatProvider` base class [docs/en/providers/01-supported-platforms.md:1-12](), several providers require dedicated native subclasses to handle unique payload structures, authentication formats, or protocol quirks:

*   **OpenAI-Compatible Provider (Base Class)**: Powers the majority of integrated platforms (Groq, Mistral, Cerebras, OpenRouter, etc.). This class handles common OpenAI-compatible API interactions, including request preparation, SSE streaming, tool-call rescue, and response normalization. It also includes logic for keyless support and platform-specific quirks like Moonshot's `partial` prefill flag [server/src/providers/openai-compat.ts:77-116](). For details, see [OpenAI-Compatible Provider (Base Class)](#5.1).
*   **Google Gemini Provider**: Implements native Gemini wire-format translation, multimodal input conversion, and `thoughtSignature` caching. It handles the specific requirements of the Gemini API, such as `systemInstruction` translation and streaming SSE deduplication. For details, see [Google Gemini Provider](#5.2).
*   **Cloudflare Workers AI**: Handles compound credential parsing (`account_id:api_token`), message content flattening, and extended timeouts for reasoning models [server/src/providers/cloudflare.ts:26-50]().
*   **Cohere**: Sanitizes JSON-Schema parameters for compatibility with Cohere's OpenAI-compatible endpoint, stripping unsupported keys like `additionalProperties` and `$schema` [server/src/providers/cohere.ts:15-30]().
*   **AI Horde**: Manages queued execution, token usage estimation from kudos, and anonymous sentinel key support. It also normalizes OpenAI parameters that the AI Horde proxy rejects, such as `max_tokens` and `stop` format [server/src/providers/aihorde.ts:13-42]().
*   **ElectronHub & Experiential Labs**: Manages shared weekly/monthly credit pools and handles specific proxy-error banners or model sampling compatibility [docs/en/providers/04-recurring-credit-gateways.md:1-40]().

Sources: [docs/en/providers/01-supported-platforms.md:1-52](), [server/src/providers/cloudflare.ts:26-50](), [server/src/providers/cohere.ts:15-30](), [server/src/providers/aihorde.ts:13-42](), [docs/en/providers/04-recurring-credit-gateways.md:1-40](), [server/src/providers/openai-compat.ts:77-116]()

---

# Page: OpenAI-Compatible Provider (Base Class)

# OpenAI-Compatible Provider (Base Class)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/router9-septor.md](docs/router9-septor.md)
- [server/src/__tests__/providers/clod-speechify-blaze.test.ts](server/src/__tests__/providers/clod-speechify-blaze.test.ts)
- [server/src/__tests__/providers/google.test.ts](server/src/__tests__/providers/google.test.ts)
- [server/src/__tests__/providers/openai-compat.test.ts](server/src/__tests__/providers/openai-compat.test.ts)
- [server/src/__tests__/providers/router9-septor.test.ts](server/src/__tests__/providers/router9-septor.test.ts)
- [server/src/__tests__/providers/sail.test.ts](server/src/__tests__/providers/sail.test.ts)
- [server/src/providers/aihorde.ts](server/src/providers/aihorde.ts)
- [server/src/providers/base.ts](server/src/providers/base.ts)
- [server/src/providers/clod.ts](server/src/providers/clod.ts)
- [server/src/providers/cloudflare.ts](server/src/providers/cloudflare.ts)
- [server/src/providers/cohere.ts](server/src/providers/cohere.ts)
- [server/src/providers/google.ts](server/src/providers/google.ts)
- [server/src/providers/openai-compat.ts](server/src/providers/openai-compat.ts)
- [server/src/providers/router9.ts](server/src/providers/router9.ts)
- [server/src/providers/sail.ts](server/src/providers/sail.ts)
- [server/src/providers/septor.ts](server/src/providers/septor.ts)

</details>



The `OpenAICompatProvider` class serves as the primary base implementation for interfacing with LLM providers that expose an OpenAI-compatible REST API [server/src/providers/openai-compat.ts:67-76](). It handles request preparation, internal `ChatMessage` translation into the OpenAI wire format, Server-Sent Events (SSE) streaming management, and critical resilience pipelines such as tool-call rescue and response normalization.

---

## 1. Overview and Class Structure

The `OpenAICompatProvider` extends the abstract `BaseProvider` class [server/src/providers/openai-compat.ts:67-67](). It functions as a generic adapter for platforms including Groq, Cerebras, NVIDIA NIM, Mistral, OpenRouter, GitHub Models, and Fireworks AI [server/src/providers/openai-compat.ts:63-65](). 

### Configuration Options

The constructor initializes several parameters that allow the instance to adapt to upstream requirements:
*   **`baseUrl`**: The root URL for the OpenAI-compatible API endpoint [server/src/providers/openai-compat.ts:70-70]().
*   **`extraHeaders`**: Custom headers required by specific providers [server/src/providers/openai-compat.ts:71-71]().
*   **`forceSingleToolCall`**: Forces `parallel_tool_calls` to `false` when tools are present to prevent `400` validation errors on restrictive gateways like NVIDIA NIM [server/src/providers/openai-compat.ts:77-79](), [server/src/providers/openai-compat.ts:112-115]().
*   **`keyless`**: Indicates whether the provider supports anonymous or credential-free access [server/src/providers/openai-compat.ts:103-103]().
*   **`timeoutMs`**: Per-provider HTTP timeout override, governed by `providerTimeoutMs()` [server/src/providers/openai-compat.ts:73-76](), [server/src/providers/openai-compat.ts:102-102]().

### Diagram: Code Entity Architecture for "OpenAICompatProvider"
```mermaid
classDiagram
    class BaseProvider {
        <<abstract>>
        +boolean keyless
        +chatCompletion()
        +streamChatCompletion()
        #readSseStream()
        #fetchWithTimeout()
    }
    class OpenAICompatProvider {
        +Platform platform
        +string name
        -string baseUrl
        -Record extraHeaders
        -number timeoutMs
        -boolean forceSingleToolCall
        -boolean forwardsPartial
        -resolveParallelToolCalls()
        -rescueFailedGeneration()
    }
    class ClodProvider {
        #validationResult()
        +chatCompletion()
        +streamChatCompletion()
    }
    BaseProvider <|-- OpenAICompatProvider
    OpenAICompatProvider <|-- ClodProvider
```
Sources: [server/src/providers/base.ts:1-14](), [server/src/providers/openai-compat.ts:67-106](), [server/src/providers/clod.ts:16-51]()

---

## 2. Tool-Call Rescue Pipeline

A key capability implemented within `OpenAICompatProvider` is the `rescueFailedGeneration` method [server/src/providers/openai-compat.ts:127-139](). 

Some upstreams (such as Groq serving Llama models) fail to parse tool calls when a model emits them as inline dialect text (`<function=NAME{...}</function>`, XML formats, etc.) rather than structured JSON. These providers answer with an HTTP `400 tool_use_failed` response carrying the raw text inside an `error.failed_generation` property [server/src/providers/openai-compat.ts:127-128]().

### Rescue Sequence

1.  **Intercept**: The adapter intercepts the `400` error payload [server/src/providers/openai-compat.ts:127-128]().
2.  **Extract**: The `failed_generation` string is read from the error body [server/src/providers/openai-compat.ts:128-129]().
3.  **Parse**: `rescueInlineToolCalls()` parses the raw text into structured tool names and arguments [server/src/providers/openai-compat.ts:132-132]().
4.  **Repair**: `repairToolArguments()` aligns malformed JSON arguments against schema definitions [server/src/providers/openai-compat.ts:134-138]().
5.  **Synthesize**: Returns a rescued list of `ChatToolCall` objects, allowing the agent turn to continue without failing over [server/src/providers/openai-compat.ts:135-139]().

Sources: [server/src/providers/openai-compat.ts:127-139](), [server/src/lib/tool-call-rescue.js:1-20](), [server/src/lib/tool-args.ts:1-20]()

---

## 3. SSE Streaming Logic & Timeouts

Streaming requests leverage `readSseStream`, a method inherited from `BaseProvider` [server/src/providers/base.ts:1-14]() that includes stall guards and watchdog timers:

*   **Inactivity Timeouts**: Enforces `streamStallTimeoutMs` to drop connections that stop emitting frames [server/src/providers/base.ts:12-14]().
*   **First-Byte Grace**: Accepts `firstByteTimeoutMs` to allow slow reasoning models adequate time before token emission begins [server/src/providers/base.ts:12-14]().
*   **Stream Integrity**: Validates EOF conditions to ensure incomplete streams lacking `[DONE]` markers or valid completion states are intercepted [server/src/providers/base.ts:12-14]().

### Diagram: Request Flow and Rescue Pipeline
```mermaid
sequenceDiagram
    participant R as "RoutingEngine"
    participant P as "OpenAICompatProvider"
    participant B as "BaseProvider"
    participant U as "Upstream API"

    R->>P: "chatCompletion(apiKey, messages, modelId, options)"
    P->>B: "fetchWithTimeout(url, init, timeoutMs)"
    B->>U: "HTTP POST /chat/completions"
    U-->>B: "HTTP Response"
    
    alt "HTTP 400 with failed_generation"
        P->>P: "rescueFailedGeneration(errBody, options)"
        P->>P: "rescueInlineToolCalls() & repairToolArguments()"
        P-->>R: "Synthetic Rescued ChatCompletionResponse"
    else "HTTP 200 OK"
        P->>P: "res.json()"
        P-->>R: "Standard ChatCompletionResponse"
    end
```
Sources: [server/src/providers/openai-compat.ts:127-139](), [server/src/providers/base.ts:1-14]()

---

## 4. Platform-Specific Quirks & Special Handlers

The provider manages platform-specific edge cases during request preparation and error processing:

### 1. NVIDIA NIM Force Single Tool Call
NVIDIA NIM endpoints reject parallel tool call configurations with a `400` error code. The `resolveParallelToolCalls()` method automatically forces `parallel_tool_calls` to `false` when tools are present [server/src/providers/openai-compat.ts:112-115]().

### 2. Moonshot `partial` Prefill Flag
For custom endpoints pointing at Moonshot's API (`api.moonshot.ai`, `api.moonshot.cn`, `api.kimi.com`), `isMoonshotEndpoint()` identifies the host and sets `forwardsPartial = true` [server/src/providers/openai-compat.ts:31-39](), [server/src/providers/openai-compat.ts:83-105](). This permits forwarding the assistant message `partial: true` prefill flag required by Kimi models [server/src/providers/openai-compat.ts:23-30]().

### 3. In-Band Credits Detection
Certain free-tier upstreams (such as Pollinations) return HTTP `200` responses with credit-exhaustion notices inside the assistant message body rather than returning `402`. The `inBandCreditsError()` function scans response texts for credit exhaustion patterns to trigger fallback rotation [server/src/providers/openai-compat.ts:43-60]().

Sources: [server/src/providers/openai-compat.ts:31-115]()

---

## 5. Specialized Subclasses and Adapters

Several providers extend `BaseProvider` or `OpenAICompatProvider` directly to handle unique protocol formats:

| Class | Platform | Key Deviations & Implementations |
| :--- | :--- | :--- |
| `ClodProvider` | `clod` | Inherits from `OpenAICompatProvider`; validates model identity matching (`checkModel`) and injects Cloudflare-compatible user-agent headers [server/src/providers/clod.ts:16-51](). |
| `CloudflareProvider` | `cloudflare` | Parses `account_id:api_token` credentials and flattens multimodal content blocks to strings [server/src/providers/cloudflare.ts:38-50](). |
| `CohereProvider` | `cohere` | Strips JSON-schema keys unsupported by Cohere (`additionalProperties`, `$schema`) [server/src/providers/cohere.ts:15-30](). |
| `GoogleProvider` | `google` | Translates payloads to Gemini wire format, maintaining `thoughtSignature` caches for multi-turn tool logic [server/src/providers/google.ts:27-106](). |
| `AIHordeProvider` | `aihorde` | Integrates AI Horde's community-powered inference, handling anonymous sentinel keys (`0000000000`) and estimating token usage from kudos responses [server/src/providers/aihorde.ts:43-122](). |
| `SailProvider` | `sail` | Submits requests to the OpenAI Responses API with `background: true` and polls until terminal completion [server/src/providers/sail.ts:86-96](). |
| `Router9Provider` | `router9` | Extends `OpenAICompatProvider`. Validates keys using a no-generation auth probe and normalizes inline reasoning from non-streaming answers [server/src/__tests__/providers/router9-septor.test.ts:50-57](), [server/src/__tests__/providers/router9-septor.test.ts:104-109](). |
| `SeptorProvider` | `septor` | Extends `OpenAICompatProvider`. Validates keys via its authenticated model endpoint and handles Cloudflare challenges [server/src/__tests__/providers/router9-septor.test.ts:83-90](), [server/src/__tests__/providers/router9-septor.test.ts:96-102](). |

Sources: [server/src/providers/clod.ts:16-51](), [server/src/providers/cloudflare.ts:38-50](), [server/src/providers/cohere.ts:15-30](), [server/src/providers/google.ts:27-106](), [server/src/providers/aihorde.ts:43-122](), [server/src/providers/sail.ts:86-96](), [server/src/__tests__/providers/router9-septor.test.ts:50-57](), [server/src/__tests__/providers/router9-septor.test.ts:104-109](), [server/src/__tests__/providers/router9-septor.test.ts:83-90](), [server/src/__tests__/providers/router9-septor.test.ts:96-102]()

---

# Page: Google Gemini Provider

# Google Gemini Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/src/__tests__/lib/sampling-params.test.ts](server/src/__tests__/lib/sampling-params.test.ts)
- [server/src/__tests__/providers/google-params.test.ts](server/src/__tests__/providers/google-params.test.ts)
- [server/src/__tests__/providers/google.test.ts](server/src/__tests__/providers/google.test.ts)
- [server/src/__tests__/providers/openai-compat.test.ts](server/src/__tests__/providers/openai-compat.test.ts)
- [server/src/__tests__/routes/analytics-client.test.ts](server/src/__tests__/routes/analytics-client.test.ts)
- [server/src/__tests__/routes/audio-transcriptions.test.ts](server/src/__tests__/routes/audio-transcriptions.test.ts)
- [server/src/__tests__/routes/media-transcription-dashboard.test.ts](server/src/__tests__/routes/media-transcription-dashboard.test.ts)
- [server/src/__tests__/routes/reasoning-control.test.ts](server/src/__tests__/routes/reasoning-control.test.ts)
- [server/src/__tests__/services/catalog-sync-source.test.ts](server/src/__tests__/services/catalog-sync-source.test.ts)
- [server/src/providers/aihorde.ts](server/src/providers/aihorde.ts)
- [server/src/providers/base.ts](server/src/providers/base.ts)
- [server/src/providers/cloudflare.ts](server/src/providers/cloudflare.ts)
- [server/src/providers/cohere.ts](server/src/providers/cohere.ts)
- [server/src/providers/google.ts](server/src/providers/google.ts)
- [server/src/providers/openai-compat.ts](server/src/providers/openai-compat.ts)

</details>



The `GoogleProvider` implementation facilitates the translation between OpenAI-compatible API requests and the Google Gemini (Generative Language API) protocol. It manages complex schema transformations, multimodal content handling, and specialized state persistence for Gemini's unique tool-calling requirements.

## Overview and Implementation

The `GoogleProvider` extends the `BaseProvider` class [server/src/providers/base.ts:239-240]() (via [server/src/providers/google.ts:10]()). It targets the Google AI Studio `v1beta` endpoint [server/src/providers/google.ts:20]() to support features like grounding, advanced tool-calling, and reasoning configurations.

### Key Responsibilities
*   **Protocol Translation**: Converts OpenAI `messages` to Gemini `contents` and `systemInstruction` [server/src/providers/google.ts:164-200]().
*   **Schema Sanitization**: Strips incompatible JSON Schema keywords from tool definitions via `sanitizeForGemini` [server/src/providers/google.ts:15]().
*   **Thought Signature Management**: Caches and restores Gemini-specific `thoughtSignature` strings to prevent 400 errors during multi-turn tool loops [server/src/providers/google.ts:22-35]().
*   **Gemma Compatibility**: Automatically folds system instructions into user messages for Gemma-family models using `contentsForModel` [server/src/providers/google.ts:144-164]().
*   **Grounding Tool**: Translates the `google_search` tool into Gemini's native grounding mechanism [server/src/providers/google.ts:370-379]().
*   **Reasoning Control**: Maps `reasoning_effort` to Gemini's `thinkingConfig` with appropriate `thinkingBudget` values [server/src/providers/google.ts:400-415]().

### Data Flow: Request Translation
The following diagram illustrates the transformation from an OpenAI-formatted request to the Gemini-native payload, bridging natural language spaces to code entity spaces.

**Request Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt[""What is the weather?""]
        SysMsg[""You are a helpful assistant""]
        Tools[""Tool Definitions""]
        ReasoningEffort[""reasoning_effort: high""]
    end

    subgraph "Code Entity Space: GoogleProvider"
        OPAI[ChatMessageArray] -->|toGeminiContents [server/src/providers/google.ts:164-200]| GC[GeminiContentArray]
        OPAI -->|systemInstructionText [server/src/providers/google.ts:149-155]| GSI[systemInstruction]
        
        subgraph "Tool & Grounding Logic"
            Tools -->|sanitizeForGemini [server/src/providers/google.ts:15]| GS["Sanitized JSON Schema"]
            Tools -->|toGeminiTools [server/src/providers/google.ts:358-368]| GT["Gemini Tool Declarations"]
            Tools -->|toGeminiGrounding [server/src/providers/google.ts:370-379]| GG["Gemini Grounding Tool"]
            GS --> GT
        end
        
        ReasoningEffort -->|toGeminiExtendedConfig [server/src/providers/google.ts:390-415]| GTC[thinkingConfig]

        GC --> Payload[FinalAPI1Payload]
        GSI --> Payload
        GT --> Payload
        GG --> Payload
        GTC --> Payload
    end

    Payload -->|proxyFetch [server/src/lib/proxy.ts:1-10]| GAPI["GoogleGenerativeLanguageAPI"]
```
Sources: [server/src/providers/google.ts:10](), [server/src/providers/google.ts:15](), [server/src/providers/google.ts:144-164](), [server/src/providers/google.ts:149-155](), [server/src/providers/google.ts:164-200](), [server/src/providers/google.ts:358-368](), [server/src/providers/google.ts:370-379](), [server/src/providers/google.ts:390-415](), [server/src/lib/proxy.ts:1-10]()

---

## Tool Calling & Thought Signatures

Gemini models (specifically Gemini reasoning chains) often emit a `thoughtSignature` during tool use. If this signature is not echoed back in subsequent turns of the conversation history, the API rejects the request with a `400 "Function call is missing a thought_sig"` error [server/src/providers/google.ts:22-32]().

### `thoughtSigCache`
FreeLLMAPI implements a bounded, TTL-based cache to manage these signatures because standard OpenAI clients do not have a field to store this provider-specific metadata.
*   **Keys**: Signatures are keyed by both `callId` (prefixed with `id:`) and a stable fingerprint of the function name/arguments (prefixed with `call:`) generated via `thoughtSigCallKey` [server/src/providers/google.ts:44-47]().
*   **TTL**: Entries expire after 30 minutes (`THOUGHT_SIG_TTL_MS`) [server/src/providers/google.ts:33]().
*   **Sentinel**: If a signature is missing from history and the cache, the provider uses the documented sentinel `context_engineering_is_the_way_to_go` to skip validation [server/src/providers/google.ts:57](). A warning is logged once per process when this fallback occurs [server/src/providers/google.ts:66-75]().

**Thought Signature Lifecycle**
```mermaid
sequenceDiagram
    participant P as "GoogleProvider"
    participant C as "thoughtSigCache"
    participant G as "GeminiAPI"

    P->>G: "generateContent(ToolCallRequest)"
    G-->>P: "Response with tool_call + thoughtSignature"
    P->>C: "rememberThoughtSig(callId, sig, name, args) [server/src/providers/google.ts:87-90]"
    P-->>User: "OpenAI Compatible Tool Call"

    User->>P: "Tool Result (Next Turn)"
    P->>C: "recallThoughtSig(callId, name, args) [server/src/providers/google.ts:103-106]"
    alt Signature Found
        C-->>P: "Found Signature"
        P->>G: "generateContent(echoes thoughtSignature)"
    else Signature Not Found
        C-->>P: "Undefined"
        P->>P: "noteDummyThoughtSignature() [server/src/providers/google.ts:66-75]"
        P->>G: "generateContent(DUMMY_THOUGHT_SIGNATURE) [server/src/providers/google.ts:57]"
    end
```
Sources: [server/src/providers/google.ts:22-106](), [server/src/providers/google.ts:33](), [server/src/providers/google.ts:44-47](), [server/src/providers/google.ts:57](), [server/src/providers/google.ts:66-75](), [server/src/providers/google.ts:87-90](), [server/src/providers/google.ts:103-106]()

---

## Schema Sanitization (`sanitizeForGemini`)

Google Gemini accepts a strict subset of JSON Schema. Standard tools generated by libraries like Zod often include keywords that cause Gemini to return `400 Unknown name`.

The `sanitizeForGemini` function recursively removes the following:
*   **Structural Keywords**: `$schema`, `$id`, `$ref`, `$defs`, `definitions` [server/src/providers/google.ts:290-291]().
*   **Constraints**: `exclusiveMinimum`, `uniqueItems`, `multipleOf` [server/src/providers/google.ts:292-293]().
*   **Metadata**: `examples`, `readOnly`, `writeOnly`, `deprecated` [server/src/providers/google.ts:294-295]().
*   **Logic**: `if`, `then`, `else`, `not`, `allOf`, `oneOf` (only `anyOf` is supported) [server/src/providers/google.ts:296-297]().
*   **Vendor Extensions**: Any key starting with `x-` [server/src/providers/google.ts:298]().

Sources: [server/src/providers/google.ts:15](), [server/src/providers/google.ts:290-298]()

---

## Multimodal Content & Image Fetching

The provider supports OpenAI-style multimodal messages. When a `user` message contains an `image_url`:
1.  **Data URLs**: Directly converted to Gemini `inlineData` parts [server/src/providers/google.ts:201-209](), as demonstrated in tests [server/src/__tests__/providers/google.test.ts:49-69]().
2.  **Remote URLs**: Fetched by the server via `proxyFetch` [server/src/lib/proxy.ts:1-10](), converted to base64, and sent as `inlineData` to avoid Gemini's restriction on external image linking [server/src/providers/google.ts:210-220]().

Sources: [server/src/providers/google.ts:201-209](), [server/src/providers/google.ts:210-220](), [server/src/__tests__/providers/google.test.ts:49-69](), [server/src/lib/proxy.ts:1-10]()

---

## Grounding Tool (`google_search`)

The `GoogleProvider` specifically handles the `google_search` tool. Instead of treating it as a regular `functionDeclaration`, it translates it into Gemini's native `tool_config.grounding_config` [server/src/providers/google.ts:370-379](). This allows the model to use Google Search for grounding its responses.

This special handling also means that the presence of `google_search` as a tool does not suppress structured output (e.g., `responseMimeType`) if no other non-grounding tools are present [server/src/__tests__/providers/google-params.test.ts:49-57](). However, if a `google_search` tool is provided alongside other function tools, structured output is still suppressed, as Gemini rejects this combination [server/src/__tests__/providers/google-params.test.ts:59-68]().

Sources: [server/src/providers/google.ts:370-379](), [server/src/__tests__/providers/google-params.test.ts:49-57](), [server/src/__tests__/providers/google-params.test.ts:59-68]()

---

## Reasoning Control (`reasoning_effort`)

The `GoogleProvider` supports the `reasoning_effort` parameter, which maps to Gemini's `thinkingConfig` [server/src/providers/google.ts:390-415](). This allows users to control the model's internal reasoning budget.

| `reasoning_effort` Value | `thinkingBudget` | `includeThoughts` |
| :----------------------- | :--------------- | :---------------- |
| `low`                    | `1024`           | `true`            |
| `medium`                 | `8192`           | `true`            |
| `high`                   | `24576`          | `true`            |
| `none`, `minimal`        | `0`              | `undefined`       |

If `reasoning_effort` is not provided, `thinkingConfig` is omitted, allowing the model to use its default reasoning behavior [server/src/__tests__/providers/google-params.test.ts:92-94]().

Sources: [server/src/providers/google.ts:390-415](), [server/src/__tests__/providers/google-params.test.ts:76-94](), [server/src/__tests__/lib/sampling-params.test.ts:127-155](), [server/src/__tests__/routes/reasoning-control.test.ts:132-167]()

---

## Error Taxonomy and Key Validation

The `validateKey` implementation distinguishes between fatal key errors and temporary environment/region restrictions [server/src/__tests__/providers/google.test.ts:84-128]().

| HTTP Status | Reason / Error Detail | Action |
| :--- | :--- | :--- |
| `400` | `API_KEY_INVALID` | Returns `false` (Auto-disables key) [server/src/__tests__/providers/google.test.ts:94-108]() |
| `403` | `PERMISSION_DENIED` / `SERVICE_DISABLED` | Throws "inconclusive" (Does NOT disable key) [server/src/__tests__/providers/google.test.ts:114-128]() |
| `429` | `RESOURCE_EXHAUSTED` | Throws retryable error [server/src/__tests__/providers/google.test.ts:71-82]() |

Sources: [server/src/__tests__/providers/google.test.ts:71-128]()

---

## Streaming and SSE Deduplication

Gemini's `streamGenerateContent` endpoint can emit duplicate text fragments or partial tool calls. The `streamChatCompletion` method implements deduplication logic to ensure the OpenAI-compatible SSE stream remains clean [server/src/providers/google.ts:600-603]().

*   **Chunk Processing**: Transforms Gemini's candidate parts into `ChatCompletionChunk` structures [server/src/providers/google.ts:600-603]().
*   **Finish Reason Mapping**: Maps Gemini's safety or blocklist reasons to standard OpenAI finish reasons [server/src/providers/google.ts:600-603]().

Sources: [server/src/providers/google.ts:600-603]()

---

# Page: Provider Registry & Custom Providers

# Provider Registry & Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/components/keys/discover-models-dialog.tsx](client/src/components/keys/discover-models-dialog.tsx)
- [client/src/components/keys/shared.tsx](client/src/components/keys/shared.tsx)
- [client/src/components/media-models.tsx](client/src/components/media-models.tsx)
- [client/src/lib/api.test.ts](client/src/lib/api.test.ts)
- [client/src/lib/api.ts](client/src/lib/api.ts)
- [client/src/lib/routing.ts](client/src/lib/routing.ts)
- [client/src/pages/EmbeddingsPage.tsx](client/src/pages/EmbeddingsPage.tsx)
- [client/src/pages/PremiumPage.tsx](client/src/pages/PremiumPage.tsx)
- [server/src/__tests__/lib/key-parser.test.ts](server/src/__tests__/lib/key-parser.test.ts)
- [server/src/__tests__/lib/proxy-restore.test.ts](server/src/__tests__/lib/proxy-restore.test.ts)
- [server/src/__tests__/lib/proxy.test.ts](server/src/__tests__/lib/proxy.test.ts)
- [server/src/__tests__/lib/url-guard.test.ts](server/src/__tests__/lib/url-guard.test.ts)
- [server/src/__tests__/routes/custom-modalities.test.ts](server/src/__tests__/routes/custom-modalities.test.ts)
- [server/src/__tests__/routes/custom-model-discovery.test.ts](server/src/__tests__/routes/custom-model-discovery.test.ts)
- [server/src/__tests__/routes/custom-provider.test.ts](server/src/__tests__/routes/custom-provider.test.ts)
- [server/src/__tests__/routes/keys-ssrf-guard.test.ts](server/src/__tests__/routes/keys-ssrf-guard.test.ts)
- [server/src/__tests__/routes/keys.test.ts](server/src/__tests__/routes/keys.test.ts)
- [server/src/__tests__/routes/media-usage.test.ts](server/src/__tests__/routes/media-usage.test.ts)
- [server/src/__tests__/routes/settings-proxy.test.ts](server/src/__tests__/routes/settings-proxy.test.ts)
- [server/src/__tests__/services/model-discovery.test.ts](server/src/__tests__/services/model-discovery.test.ts)
- [server/src/__tests__/services/provider-quota.test.ts](server/src/__tests__/services/provider-quota.test.ts)
- [server/src/index.ts](server/src/index.ts)
- [server/src/lib/key-parser.ts](server/src/lib/key-parser.ts)
- [server/src/lib/proxy.ts](server/src/lib/proxy.ts)
- [server/src/lib/url-guard.ts](server/src/lib/url-guard.ts)
- [server/src/providers/index.ts](server/src/providers/index.ts)
- [server/src/routes/embeddings.ts](server/src/routes/embeddings.ts)
- [server/src/routes/keys.ts](server/src/routes/keys.ts)
- [server/src/routes/media.ts](server/src/routes/media.ts)
- [server/src/services/model-discovery.ts](server/src/services/model-discovery.ts)
- [server/src/services/provider-quota.ts](server/src/services/provider-quota.ts)
- [shared/types.ts](shared/types.ts)

</details>



The purpose of this page is to detail how LLM providers are registered, resolved, and managed within FreeLLMAPI. This covers the provider registry architecture, the lifecycle of custom OpenAI-compatible providers, model discovery and tombstones, server-side request forgery (SSRF) guards, outbound proxy support (including per-key proxy routing), and model binding.

---

## Provider Registration & Resolution

The provider registry serves as the central authority for resolving how the system communicates with various upstream LLM backends. It maintains a mapping of `Platform` identifiers to singleton `BaseProvider` instances [server/src/providers/index.ts:1-32]().

Built-in platforms (such as Google, Groq, Cerebras, and NVIDIA) are registered at server startup in `server/src/providers/index.ts` [server/src/providers/index.ts:34-153](). The set of supported platforms is strictly typed via the `Platform` union type [shared/types.ts:63-170]() and mirrored in the server router allowlist [server/src/routes/keys.ts:34-43]().

### Key Functions & Classes
- `register(provider: BaseProvider)`: Adds a provider instance to the internal `providers` map [server/src/providers/index.ts:30-32]().
- `resolveProvider(platform: Platform, baseUrl?: string | null)`: Resolves an execution target. For built-in platforms, it returns the registered singleton. For the `custom` platform, it dynamically instantiates an `OpenAICompatProvider` bound to the provided `baseUrl` [server/src/providers/index.ts:1-153]().

### Registry Data Flow

**Provider Resolution Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["Incoming Chat Completion Request"]
    end

    subgraph "Code Entity Space: server/src/services/router.ts"
        RouteRequest["routeRequest()"]
    end

    subgraph "Code Entity Space: server/src/providers/index.ts"
        ResolveProvider["resolveProvider(platform, baseUrl)"]
        ProvidersMap["providers Map<Platform, BaseProvider>"]
        NewCustom["new OpenAICompatProvider(customConfig)"]
    end

    UserRequest --> RouteRequest
    RouteRequest -- "Platform + baseUrl" --> ResolveProvider
    ResolveProvider -- "Lookup" --> ProvidersMap
    ResolveProvider -- "If platform === 'custom'" --> NewCustom
    
    ProvidersMap -- "Built-in Singleton" --> Result["BaseProvider Instance"]
    NewCustom -- "Dynamic Custom Instance" --> Result
```
Sources: [server/src/providers/index.ts:1-32](), [server/src/routes/keys.ts:34-43](), [shared/types.ts:63-170]()

---

## Custom OpenAI-Compatible Providers & Lifecycle

FreeLLMAPI enables users to connect to arbitrary local or remote OpenAI-compatible servers (such as Ollama, vLLM, LM Studio, or llama.cpp) via the `custom` platform designation [shared/types.ts:163]().

### Custom Provider Lifecycle
1.  **Model Discovery**: Users query their endpoint via `discoverEndpointModels` [server/src/routes/keys.ts:19](), which inspects standard schemas (`/v1/models`) to retrieve available model IDs and capabilities.
2.  **Registration**: Endpoints are registered by submitting a base URL and optional models via the keys router [server/src/routes/keys.ts:68-73]().
3.  **Persistence**: Credentials and endpoint URLs are encrypted and stored in the `api_keys` table, while models are bound via `registerCustomModels` or `registerCustomChatModels` [server/src/routes/keys.ts:17-18]().
4.  **Execution**: When a custom model is selected, `resolveProvider` constructs an `OpenAICompatProvider` instance targeting the stored base URL [server/src/providers/index.ts:1-153]().
5.  **Tombstones**: Deleting a custom model writes an entry to the custom model tombstone ledger (`recordCustomModelTombstone`), preventing catalog sync services from automatically re-adding it [server/src/routes/keys.ts:22]().

Sources: [server/src/routes/keys.ts:17-22](), [server/src/routes/keys.ts:68-73](), [server/src/providers/index.ts:1-153]()

---

## SSRF Guard & Outbound Proxy Support

Because custom endpoints allow operators to define outbound URLs, the application enforces strict Server-Side Request Forgery (SSRF) protections [server/src/lib/url-guard.ts:7]().

### URL Assessment Policy
The `assessProviderUrl` utility evaluates every custom URL before it is saved or queried:
-   **Cloud Metadata Services**: Addresses such as `169.254.169.254` are unconditionally rejected.
-   **Loopback & Private Networks**: Allowed by default to support local engines like Ollama, but checked against network scoping rules [server/src/lib/url-guard.ts:7]().
-   **Scheme Validation**: Proxy URLs are validated using `isValidKeyProxyUrl` to restrict schemes to HTTP, HTTPS, or supported SOCKS variants (`PROXY_SCHEMES`) including SOCKS5h/SOCKS4a (`isSocksProxyUrl`) [server/src/lib/proxy.ts:48-51](), [server/src/lib/proxy.ts:84-88]().

### Request-Time Enforcement & Proxies
Outbound requests flow through `proxyFetch` [server/src/lib/proxy.ts:20](), which coordinates global and per-key proxies:
-   **Per-Key Proxies**: Operators can assign specific proxy URLs to individual keys. These are temporarily injected into request scopes using `AsyncLocalStorage` via `withKeyProxy` [server/src/lib/proxy.ts:15-20]().
-   **Proxy Resolution Hierarchy**: `resolveProxySource` resolves the effective proxy URL by checking `PROXY_URL`, dashboard settings, and environment fallbacks (`ALL_PROXY`, `HTTPS_PROXY`, `HTTP_PROXY`) [server/src/lib/proxy.ts:124-143]().

**Custom Provider Security & Proxy Resolution Flow**
```mermaid
sequenceDiagram
    participant Client as Dashboard Client
    participant Router as keysRouter (/api/keys)
    participant Guard as url-guard.ts (assessProviderUrl)
    participant DB as SQLite Database (api_keys)
    participant Proxy as proxy.ts (proxyFetch)

    Client->>Router: POST /api/keys (platform: "custom", baseUrl: "http://169.254.169.254")
    Router->>Guard: assessProviderUrl(baseUrl)
    Guard-->>Router: Throws SSRF Violation (Metadata Service)
    Router-->>Client: 400 Bad Request

    Client->>Router: POST /api/keys (platform: "custom", baseUrl: "http://localhost:11434")
    Router->>Guard: assessProviderUrl(baseUrl)
    Guard-->>Router: Pass (Allowed Loopback)
    Router->>DB: Store Encrypted Credential & Base URL
    Router-->>Client: 201 Created

    Note over Client, Proxy: Request Execution Phase
    Proxy->>Proxy: resolveProxySource()
    Proxy->>Proxy: withKeyProxy(proxyUrl, fn)
```
Sources: [server/src/lib/url-guard.ts:7](), [server/src/lib/proxy.ts:15-51](), [server/src/lib/proxy.ts:84-88](), [server/src/lib/proxy.ts:124-143]()

---

## Model Binding, Key Management & Quota Pools

### Model Binding & Keyless Support
Custom models associate with provider credentials via foreign key relations (`key_id`) in the underlying database schema.
-   **Key Schemas & Scoping**: Keys support optional model scoping via `modelScope` arrays, restricting which models a specific credential may serve [server/src/routes/keys.ts:78-81](). Monthly request and token caps (`monthlyRequestCap`, `monthlyTokenCap`) enforce usage limits [server/src/routes/keys.ts:84-86]().
-   **Keyless Gateways**: Providers that support anonymous access (e.g., Kilo, OVH, AI Horde) are registered with `keyless: true` in the UI [client/src/components/keys/shared.tsx:28-84](), bypassing credential requirements.
-   **Key Masking**: Sensitive keys are sanitized before UI transmission using `maskKey` [server/src/routes/keys.ts:10]().

### Quota Tracking & Pools
Rate limits and quotas are tracked per platform and account pool via `inferPoolForPlatform` [server/src/services/provider-quota.ts:112-163]().

| Platform Family | Quota Pool Logic | Source |
| :--- | :--- | :--- |
| `openrouter` | Split between `openrouter::free` and `openrouter::account` | [server/src/services/provider-quota.ts:114]() |
| `google` | Account-level `google::project` bucket | [server/src/services/provider-quota.ts:115]() |
| `groq` | Account-level `groq::account` bucket | [server/src/services/provider-quota.ts:116]() |
| `custom` | Scoped per endpoint base URL | [server/src/routes/keys.ts:16-21]() |

Sources: [server/src/routes/keys.ts:10](), [server/src/routes/keys.ts:78-86](), [client/src/components/keys/shared.tsx:28-84](), [server/src/services/provider-quota.ts:112-163]()

---

# Page: Dashboard (React Frontend)

# Dashboard (React Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/public/favicon.svg](client/public/favicon.svg)
- [client/src/App.tsx](client/src/App.tsx)
- [client/src/components/keys/custom-provider-section.tsx](client/src/components/keys/custom-provider-section.tsx)
- [client/src/components/model-combobox.tsx](client/src/components/model-combobox.tsx)
- [client/src/components/page-header.tsx](client/src/components/page-header.tsx)
- [client/src/components/tooltip.tsx](client/src/components/tooltip.tsx)
- [client/src/components/ui/button.tsx](client/src/components/ui/button.tsx)
- [client/src/components/ui/card.tsx](client/src/components/ui/card.tsx)
- [client/src/components/ui/popover.tsx](client/src/components/ui/popover.tsx)
- [client/src/components/ui/segmented-control.tsx](client/src/components/ui/segmented-control.tsx)
- [client/src/components/ui/select.tsx](client/src/components/ui/select.tsx)
- [client/src/index.css](client/src/index.css)
- [desktop/renderer/popover.html](desktop/renderer/popover.html)
- [desktop/src/preload.ts](desktop/src/preload.ts)
- [server/src/__tests__/routes/keys-export-custom-roundtrip.test.ts](server/src/__tests__/routes/keys-export-custom-roundtrip.test.ts)

</details>



The FreeLLMAPI Dashboard is a React-based Single Page Application (SPA) serving as the primary administrative interface for managing the inference proxy, tracking provider keys, configuring fallback routing chains, and testing models interactively.

Built with React 19, TypeScript, Tailwind CSS 4, and TanStack Query v5 [client/src/App.tsx:3-4](), the frontend is embedded directly within the Express server and supports both browser-based web access and desktop app wrapping via Electron [client/src/App.tsx:146-148]().

---

## 1. Navigation & Routing Structure

Client-side routing is managed via `react-router-dom` [client/src/App.tsx:2](). The main application layout defines primary navigation items covering chat fallback tables, the interactive playground, key management vaults, agent setup guides, analytics, and license management [client/src/App.tsx:67-74]().

Modality-specific pages (`FallbackPage`, `EmbeddingsPage`, `ImagePage`, `VideoPage`, `AudioPage`, `FusionPage`) are organized under dropdown submenus to keep the top-level bar clean [client/src/App.tsx:79-86](). Similarly, server logs (`LogsPage`) hang off the analytics tree rather than taking up primary navbar slots [client/src/App.tsx:88-93]().

| Path | Component | Description |
| :--- | :--- | :--- |
| `/models/chat` | `FallbackPage` | Drag-and-drop routing table and model fallback reordering [client/src/App.tsx:31](). |
| `/keys` | `KeysPage` | Provider key vault, custom endpoint registration, and quota management [client/src/App.tsx:29](). |
| `/analytics` | `AnalyticsPage` | Visual token usage, TTFT metrics, and error distributions [client/src/App.tsx:40](). |
| `/playground` | `PlaygroundPage` | Interactive multi-turn chat testing environment [client/src/App.tsx:30](). |
| `/agents` | `AgentsPage` | Auto-configuration guides for coding agents [client/src/App.tsx:44](). |
| `/premium` | `PremiumPage` | Catalog subscription tiers and license management [client/src/App.tsx:42](). |

Sources: [client/src/App.tsx:2](), [client/src/App.tsx:29-44](), [client/src/App.tsx:67-93]()

---

## 2. Core Infrastructure & Data Flow

The dashboard relies on several core infrastructure providers initialized at the root of the React application in `client/src/App.tsx`:

*   **QueryClient & Mutation Management**: Configured with a default `staleTime` of 30 seconds (`queryClient`) to prevent redundant network requests during mount storms [client/src/App.tsx:49-58](). A global `MutationCache` automatically intercepts failed mutations and surfaces toast errors, unless explicitly bypassed with `meta: { silenceToast: true }` [client/src/App.tsx:59-64]().
*   **Authentication Gate**: All administrative routes are guarded by the `AuthGate` wrapper component [client/src/App.tsx:17]() to secure proxy access.
*   **Theming & Desktop Integration**: Supports dark mode via `ThemeProvider` [client/src/App.tsx:28]() and adapts automatically when running inside the Electron desktop shell by reading `window.__FREEAPI_DESKTOP__` [client/src/App.tsx:146-148](). This enables translucent glass backdrops (`html.desktop`) [client/src/index.css:143-149]() and turns the navigation bar into a draggable window title bar, communicating theme/locale updates through `desktop/src/preload.ts` [desktop/src/preload.ts:65-79]().

Sources: [client/src/App.tsx:17](), [client/src/App.tsx:28](), [client/src/App.tsx:49-64](), [client/src/App.tsx:146-148](), [client/src/index.css:143-149](), [desktop/src/preload.ts:65-79]()

---

## 3. Shared UI Component Library & Command Palette

To maintain visual and functional consistency across feature modules, the frontend utilizes a shared UI component library built on top of Tailwind CSS and Base UI primitives:

*   **Command Palette**: A global command menu (`CommandPalette`) accessible via keyboard shortcuts or the search icon for quick navigation and actions [client/src/App.tsx:18-19]().
*   **Model Combobox**: A searchable model selector (`ModelCombobox`) supporting substring filtering over identifiers, custom display names, provider badges, and tool/vision notes [client/src/components/model-combobox.tsx:1-164]().
*   **Custom Provider Section**: Reusable input forms (`CustomProviderSection`) for registering custom OpenAI-compatible endpoints with auto-model discovery options [client/src/components/keys/custom-provider-section.tsx:1-165]().
*   **Tooltip & Layout Components**: Portal-based tooltips (`Tooltip`) that avoid clipping inside table scroll containers [client/src/components/tooltip.tsx:4-7]().

Sources: [client/src/App.tsx:18-19](), [client/src/components/model-combobox.tsx:1-164](), [client/src/components/keys/custom-provider-section.tsx:1-165](), [client/src/components/tooltip.tsx:4-7]()

---

## 4. UI-to-Backend Architecture

```mermaid
graph TD
    subgraph "React UI (Client Space)"
        App["App.tsx"]
        AuthGate["AuthGate (auth-gate.tsx)"]
        QueryClient["QueryClient (App.tsx)"]
        KeysPage["KeysPage.tsx"]
        FallbackPage["FallbackPage.tsx"]
    end

    subgraph "Backend API (Server Space)"
        AuthRouter["/api/auth (auth.ts)"]
        KeysRouter["/api/keys (keys.ts)"]
        FallbackRouter["/api/fallback (fallback.ts)"]
        ProxyRouter["/v1 (proxy.ts)"]
    end

    QueryClient -- "apiFetch()" --> KeysRouter
    QueryClient -- "apiFetch()" --> FallbackRouter
    AuthGate -- "checkStatus()" --> AuthRouter
    KeysPage -- "Mutation" --> KeysRouter
    FallbackPage -- "Reorder Chain" --> FallbackRouter
```
Sources: [client/src/App.tsx:17](), [client/src/App.tsx:49](), [client/src/App.tsx:29](), [client/src/App.tsx:31]()

---

## 5. Component Composition Map

```mermaid
graph LR
    subgraph "Shared UI Components"
        Combo["ModelCombobox (model-combobox.tsx)"]
        Tooltip["Tooltip (tooltip.tsx)"]
    end

    subgraph "Feature Pages & Sections"
        CustomSec["CustomProviderSection (custom-provider-section.tsx)"]
        Keys["KeysPage.tsx"]
        Playground["PlaygroundPage.tsx"]
        Fallback["FallbackPage.tsx"]
    end

    Keys --> CustomSec
    Keys --> Combo
    CustomSec --> Tooltip
    Playground --> Combo
    Combo --> Tooltip
```
Sources: [client/src/components/model-combobox.tsx:1-164](), [client/src/components/tooltip.tsx:1-91](), [client/src/components/keys/custom-provider-section.tsx:1-165]()

---

## 6. Sub-Topics & Child Pages

For granular technical details on specific dashboard subsystems, refer to the child pages:

- **[Key Management UI](#6.1)** — The `KeysPage` and its sub-components: adding/editing/deleting provider keys, custom endpoint registration, import/export pipeline, quota signals, unified key display, client profiles, and Anthropic mapping.
- **[Models & Fallback Management UI](#6.2)** — The `FallbackPage` and `ModelDetailPage`: drag-and-drop chain reordering, routing strategy selector, model overrides, unified model grouping, axis bars, guardrail multipliers, Penalty Inspector, and named profiles.
- **[Analytics Dashboard UI](#6.3)** — The `AnalyticsPage`: KPI summary, platform/model/key breakdowns, timeline charts, error distribution, cost-savings estimation, TTFT metrics, client IP/UA tracking, and the two-tier data persistence strategy.
- **[Playground & Premium UI](#6.4)** — The `PlaygroundPage` for interactive model testing, conversation sidebar and settings rail, the `PremiumPage` for license management and catalog tier selection, and markdown rendering.
- **[Internationalization (i18n)](#6.5)** — The i18n system: 60 supported locales including RTL support, `I18nProvider`, locale switching, desktop locale mirroring via IPC, the `SUPPORTED_LOCALES` registry, and key terminology translations.

Sources: [client/src/App.tsx:25](), [client/src/App.tsx:29-44]()

---

# Page: Key Management UI

# Key Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/dev/mockApi.ts](client/dev/mockApi.ts)
- [client/src/components/keys/anthropic-section.tsx](client/src/components/keys/anthropic-section.tsx)
- [client/src/components/keys/proxy-settings-section.tsx](client/src/components/keys/proxy-settings-section.tsx)
- [client/src/components/keys/quota-signals-section.tsx](client/src/components/keys/quota-signals-section.tsx)
- [client/src/components/keys/shared.tsx](client/src/components/keys/shared.tsx)
- [client/src/components/keys/unified-key-section.test.tsx](client/src/components/keys/unified-key-section.test.tsx)
- [client/src/components/keys/unified-key-section.tsx](client/src/components/keys/unified-key-section.tsx)
- [client/src/components/token-usage-bar.tsx](client/src/components/token-usage-bar.tsx)
- [client/src/lib/budget-legend.test.ts](client/src/lib/budget-legend.test.ts)
- [client/src/lib/budget-legend.ts](client/src/lib/budget-legend.ts)
- [client/src/lib/routing.ts](client/src/lib/routing.ts)
- [client/src/pages/FallbackPage.tsx](client/src/pages/FallbackPage.tsx)
- [client/src/pages/FusionPage.tsx](client/src/pages/FusionPage.tsx)
- [client/src/pages/KeysPage.tsx](client/src/pages/KeysPage.tsx)
- [server/src/__tests__/lib/budget.test.ts](server/src/__tests__/lib/budget.test.ts)
- [server/src/__tests__/lib/key-parser.test.ts](server/src/__tests__/lib/key-parser.test.ts)
- [server/src/__tests__/routes/fallback.test.ts](server/src/__tests__/routes/fallback.test.ts)
- [server/src/__tests__/routes/keys.test.ts](server/src/__tests__/routes/keys.test.ts)
- [server/src/__tests__/services/provider-quota.test.ts](server/src/__tests__/services/provider-quota.test.ts)
- [server/src/lib/budget.ts](server/src/lib/budget.ts)
- [server/src/lib/key-parser.ts](server/src/lib/key-parser.ts)
- [server/src/providers/index.ts](server/src/providers/index.ts)
- [server/src/routes/fallback.ts](server/src/routes/fallback.ts)
- [server/src/routes/keys.ts](server/src/routes/keys.ts)
- [server/src/routes/profiles.ts](server/src/routes/profiles.ts)
- [server/src/services/provider-quota.ts](server/src/services/provider-quota.ts)
- [shared/types.ts](shared/types.ts)

</details>



The Key Management UI provides a centralized interface for managing API credentials, custom endpoints, outbound proxies, quota observability, client profiles, backups, and agent compatibility settings. It is implemented primarily within the `KeysPage` component and its specialized sub-components, facilitating secure credential storage, health monitoring, and proxy routing [client/src/pages/KeysPage.tsx:32-133]().

## Purpose and Scope
This page covers the implementation details of the Key Management subsystem in FreeLLMAPI, including frontend tab states, provider key CRUD operations, custom endpoint registration, file import/export pipelines, quota telemetry tracking, unified key settings, client profiles, and Anthropic mapping.

---

## Component Architecture

The `KeysPage` serves as the top-level container, utilizing a segmented control tabbed interface to organize providers, quota signals, unified API settings, Anthropic mapping, and coding agent setups [client/src/pages/KeysPage.tsx:23-35]().

### Data Flow and State Management
The UI leverages `@tanstack/react-query` for asynchronous state management and `apiFetch` for backend communication [client/src/pages/KeysPage.tsx:2-3]().

| Component | Role | Data Source / Mutation |
| :--- | :--- | :--- |
| `KeysPage` | Root container and tab switcher. | `GET /api/keys`, `GET /api/health` [client/src/pages/KeysPage.tsx:49-58]() |
| `ProviderList` | Displays grouped provider keys and per-key actions. | `GET /api/keys`, `GET /api/health` [client/src/pages/KeysPage.tsx:122]() |
| `AddKeyDialog` | Multi-pane dialog for adding keys and endpoints. | `POST /api/keys` [client/src/pages/KeysPage.tsx:127]() |
| `ExportKeysDialog` | Two-step flow for key backup with re-auth. | `GET /api/keys/export` [client/src/pages/KeysPage.tsx:130]() |
| `ProxySettingsSection` | Outbound proxy configuration (SOCKS5/HTTP). | `GET /api/settings/proxy` [client/src/pages/KeysPage.tsx:107]() |
| `QuotaSignalsSection` | Visualizes rate limit and quota telemetry. | `healthData.quotaStates` [client/src/pages/KeysPage.tsx:115-116]() |
| `AnthropicSection` | Manages model mapping for the Anthropic shim. | `GET /api/settings/anthropic` [client/src/pages/KeysPage.tsx:112]() |
| `ClientProfilesSection` | Manages client-specific authentication profiles. | `GET /api/client-profiles` [client/src/pages/KeysPage.tsx:106]() |
| `BackupsSection` | Automated and manual database/key backups. | `GET /api/backups` [client/src/pages/KeysPage.tsx:108]() |

**Diagram: Key Management Entity Mapping**
This diagram bridges natural language space to code entities for the key management subsystem.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Dashboard["KeyManagementDashboard"]
        NS_Quota["QuotaObservation"]
        NS_Health["HealthStatus"]
        NS_Proxy["OutboundProxy"]
    end

    subgraph "CodeEntitySpace"
        KP["client/src/pages/KeysPage.tsx"]
        PL["client/src/components/keys/provider-list.tsx"]
        AKD["client/src/components/keys/add-key-dialog.tsx"]
        PSS["client/src/components/keys/proxy-settings-section.tsx"]
        QSS["client/src/components/keys/quota-signals-section.tsx"]
        KR["server/src/routes/keys.ts"]
        DB["server/src/db/index.js"]
        
        KP --> PL
        KP --> AKD
        KP --> QSS
        KP --> PSS
        AKD -- "POST /api/keys" --> KR
        PL -- "GET /api/keys" --> KR
        KR -- "getDb()" --> DB
    end
```
Sources: [client/src/pages/KeysPage.tsx:32-133](), [client/src/components/keys/shared.tsx:28-90](), [server/src/routes/keys.ts:24-66]()

---

## Provider Key Management

The `ProviderList` organizes keys by their platform (e.g., Google, Groq, Mistral) using collapsible groups [client/src/pages/KeysPage.tsx:119-124]().

### Health and Monitoring
- **Real-time Status**: Displays status by merging `keys` data with `healthData` [client/src/pages/KeysPage.tsx:49-58]().
- **Check All**: Triggers `POST /api/health/check-all` to refresh the status of all credentials [client/src/pages/KeysPage.tsx:60-66]().
- **Keyless Support**: Recognizes providers like `kilo`, `ovh`, or `aihorde` where `keyless: true` is set, allowing routing without a physical key [client/src/components/keys/shared.tsx:25-81](), [server/src/providers/index.ts:1-25]().

### Custom Provider Registration
Registration of user-configured OpenAI-compatible endpoints is handled through a specialized form validated by `addKeySchema` and `updateKeySchema` [server/src/routes/keys.ts:63-86]().
- **Endpoint Scope**: Every custom row carries an `endpointScope` (the base URL) to disambiguate models when multiple endpoints serve the same model ID [client/src/lib/routing.ts:40-41]().
- **Discovery**: The system can probe custom endpoints to discover available models using `discoverEndpointModels` [server/src/routes/keys.ts:17]().

Sources: [client/src/pages/KeysPage.tsx:49-66](), [client/src/components/keys/shared.tsx:28-118](), [server/src/routes/keys.ts:63-86]()

---

## Import and Export Pipeline

### Key Parsing Logic
The backend `keysRouter` handles file uploads via `multer` with strict file size (5MB) and extension checks (`.env`, `.json`, `.jsonc`, `.md`, `.txt`, `.csv`) [server/src/routes/keys.ts:38-53]().
- **Detection**: The `detectPlatform` function uses a `PREFIX_MAP` to infer the provider from environment variable prefixes (e.g., `GOOGLE_` or `GROQ_`) [server/src/lib/key-parser.ts:40-127]().
- **Format Support**: Supports standard `.env` files, FreeLLMAPI export JSON, and specialized `auth.json` formats via `AUTH_JSON_PROVIDER_MAP` [server/src/lib/key-parser.ts:129-203]().

### Export Security
The `ExportKeysDialog` implements a secure two-step export flow [client/src/pages/KeysPage.tsx:130]().
- **Encryption**: Keys are stored encrypted in the `api_keys` table using AES-256-GCM via `encrypt` and decrypted via `decrypt` [server/src/routes/keys.ts:8-8]().
- **Import Validation**: `importKeySchema` validates incoming keys, ensuring custom providers include a valid base URL [server/src/routes/keys.ts:88-102]().

**Diagram: Key Import & Data Flow**
This diagram bridges the natural language import/export actions to code parser and crypto entities.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NLS_Upload["FileUpload"]
        NLS_Export["ExportBackup"]
    end

    subgraph "CodeEntitySpace"
        MUL["multer"]
        KPS["server/src/lib/key-parser.ts"]
        PM["PREFIX_MAP"]
        CRY["server/src/lib/crypto.js"]
        DB["SQLite api_keys table"]
        
        NLS_Upload --> MUL
        MUL --> KPS
        KPS -- "detectPlatform()" --> PM
        KPS -- "ParsedKey" --> CRY
        CRY -- "encrypt()" --> DB
        NLS_Export --> CRY
        CRY -- "decrypt()" --> DB
    end
```
Sources: [server/src/routes/keys.ts:38-155](), [server/src/lib/key-parser.ts:40-127](), [server/src/lib/crypto.js:8]()

---

## Outbound Proxy Settings & Per-Key Overrides

The `ProxySettingsSection` configures global and per-key egress proxies [client/src/pages/KeysPage.tsx:107]().

- **Per-Key Proxy**: Individual keys accept an optional `proxyUrl` override validated by `proxyUrlSchema` and `isValidKeyProxyUrl` [server/src/routes/keys.ts:58-67](). This takes precedence over global settings.
- **Security**: Stored encrypted in the database and dispatched through the proxy layer.

Sources: [client/src/pages/KeysPage.tsx:107](), [server/src/routes/keys.ts:58-79]()

---

## Quota Signals, Unified Key, and Client Profiles

### Quota Signals Section
Displays telemetry from `healthData.quotaStates` [client/src/pages/KeysPage.tsx:115-116](). The backend aggregates these signals using `inferPoolForPlatform` to group metrics by provider pools (e.g., `google::project`, `groq::account`) [server/src/services/provider-quota.ts:112-166]().

### Unified Key and Client Profiles
- **UnifiedKeySection**: Displays the primary API key for FreeLLMAPI used by external clients and coding agents [client/src/pages/KeysPage.tsx:105]().
- **ClientProfilesSection**: Manages client-specific access profiles and granular permissions [client/src/pages/KeysPage.tsx:106]().
- **AnthropicSection**: Manages model mapping for the Anthropic-compatible shim (`/v1/messages`), translating external Anthropic model IDs to internal platform/model pairs [client/src/pages/KeysPage.tsx:112]().

Sources: [client/src/pages/KeysPage.tsx:105-116](), [server/src/services/provider-quota.ts:112-166]()

---

# Page: Models & Fallback Management UI

# Models & Fallback Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/dev/mockApi.ts](client/dev/mockApi.ts)
- [client/src/components/model-table.tsx](client/src/components/model-table.tsx)
- [client/src/components/token-usage-bar.tsx](client/src/components/token-usage-bar.tsx)
- [client/src/lib/budget-legend.test.ts](client/src/lib/budget-legend.test.ts)
- [client/src/lib/budget-legend.ts](client/src/lib/budget-legend.ts)
- [client/src/lib/routing.test.ts](client/src/lib/routing.test.ts)
- [client/src/pages/FallbackPage.tsx](client/src/pages/FallbackPage.tsx)
- [client/src/pages/FusionPage.tsx](client/src/pages/FusionPage.tsx)
- [client/src/pages/KeysPage.tsx](client/src/pages/KeysPage.tsx)
- [client/src/pages/ModelDetailPage.tsx](client/src/pages/ModelDetailPage.tsx)
- [server/src/__tests__/lib/budget.test.ts](server/src/__tests__/lib/budget.test.ts)
- [server/src/__tests__/routes/fallback.test.ts](server/src/__tests__/routes/fallback.test.ts)
- [server/src/__tests__/routes/keys-import-models.test.ts](server/src/__tests__/routes/keys-import-models.test.ts)
- [server/src/__tests__/routes/models-management.test.ts](server/src/__tests__/routes/models-management.test.ts)
- [server/src/__tests__/services/model-state-overrides.test.ts](server/src/__tests__/services/model-state-overrides.test.ts)
- [server/src/lib/budget.ts](server/src/lib/budget.ts)
- [server/src/routes/fallback.ts](server/src/routes/fallback.ts)
- [server/src/routes/models.ts](server/src/routes/models.ts)
- [server/src/routes/profiles.ts](server/src/routes/profiles.ts)
- [server/src/services/model-state.ts](server/src/services/model-state.ts)

</details>



The Models & Fallback Management UI provides a unified interface for configuring how FreeLLMAPI routes requests across different providers and models. It encompasses the `FallbackPage` and `ModelDetailPage`, handling drag-and-drop chain reordering, routing strategy selection, model overrides, unified model grouping, axis bars, guardrail multipliers, the Penalty Inspector, and named profile management.

## Overview of Model Management

The UI aggregates redundant entries using **Logical Model Groups** [client/src/lib/routing.ts:23-36](). Because a single model (e.g., `gpt-4o`) can be served by multiple providers (OpenAI, GitHub, custom endpoints), the dashboard collapses these into unified rows. Operators can drill down via `ModelDetailPage` to manage provider-specific overrides, reorder priorities, and adjust toggles [client/src/pages/ModelDetailPage.tsx:57-60]().

### Frontend-to-Backend API Mapping
The dashboard interacts with Express routers to fetch and mutate configuration states:

| Action | Frontend Component | API Endpoint | Backend Handler |
| :--- | :--- | :--- | :--- |
| Fetch Fallback Chain | `FallbackPage` | `GET /api/fallback` | `fallbackRouter` [server/src/routes/fallback.ts:22]() |
| Reorder/Toggle Models | `FallbackPage` | `PUT /api/fallback` | `fallbackRouter` [server/src/routes/fallback.ts:22]() |
| Switch Strategy | `FallbackPage` | `PUT /api/fallback/routing` | `fallbackRouter` [server/src/routes/fallback.ts:89-115]() |
| Inspect Penalties | `PenaltyInspector` | `GET /api/fallback/penalty-inspector` | `fallbackRouter` [server/src/routes/fallback.ts:45-47]() |
| Fetch Active Profile | `FallbackPage` | `GET /api/profiles/active` | `getActiveProfileId` [server/src/services/profile-models.ts:16]() |
| Manage Profiles | `ChainManager` | `GET/POST/DELETE /api/profiles` | `profilesRouter` [server/src/routes/profiles.ts:14-64]() |
| Model Overrides | `ModelDetailPage` | `PATCH /api/models/:id` | `modelsRouter` [server/src/routes/models.ts:27]() |

Sources: [server/src/routes/fallback.ts:22-115](), [client/src/pages/FallbackPage.tsx:94-130](), [server/src/services/profile-models.ts:16](), [server/src/routes/profiles.ts:14-64](), [server/src/routes/models.ts:27]().

---

## Fallback Page & Drag-and-Drop Chain Reordering

The `FallbackPage` component implements the primary chat-completion pipeline management view [client/src/pages/FallbackPage.tsx:95]() using `@dnd-kit` primitives (`DndContext`, `SortableContext`, `verticalListSortingStrategy`) [client/src/pages/FallbackPage.tsx:4-17]().

- **Unified Grouping (`buildGroups`)**: Aggregates models by canonical ID or group key [client/src/lib/routing.ts:23-36]() to avoid UI clutter.
- **Filtering & Search**: Filters models by Vision support, Tool-calling capability, and Minimum Context Window buckets (`32K+`, `128K+`, `1M+`) [client/src/pages/FallbackPage.tsx:105-109]().
- **Progressive Rendering**: Large catalogs render in chunks of 50 rows (`RENDER_CHUNK`) to optimize initial paint performance without requiring virtualized scrolling libraries that interfere with `@dnd-kit` [client/src/pages/FallbackPage.tsx:75]().

Sources: [client/src/pages/FallbackPage.tsx:1-159](), [client/src/components/model-table.tsx:93-124](), [client/src/lib/routing.ts:23-36]().

---

## Routing Strategies, Custom Weights & Named Profiles

The routing strategy engine supports multiple algorithms via the `RoutingStrategy` definition [server/src/routes/fallback.ts:57]():

1.  **Priority (Manual):** Follows the explicit user-defined sequence (`'priority'`) [client/src/pages/FallbackPage.tsx:55]().
2.  **Balanced / Smartest / Fastest / Reliable:** Multi-Armed Bandit scoring strategies driven by live runtime performance metrics [server/src/routes/fallback.ts:57]().
3.  **Custom:** Operator-defined weight vectors over Reliability, Speed, and Intelligence axes managed via `CustomWeightsPopover` [client/src/pages/FallbackPage.tsx:39]().

**Named Profiles & Chain Isolation:**
The `ChainManager` component enables creation, activation, and removal of named fallback profiles [client/src/pages/FallbackPage.tsx:51](). When an active profile ID is resolved via `getActiveProfileId` [server/src/services/profile-models.ts:16](), the server reads from profile configurations [server/src/routes/fallback.ts:127](). Staged edits are bound to their specific profile ID, preventing unsaved row changes from bleeding across profile switches [client/src/pages/FallbackPage.tsx:98-137]().

Sources: [server/src/routes/fallback.ts:56-137](), [client/src/pages/FallbackPage.tsx:39-51](), [server/src/services/profile-models.ts:16]().

---

## Model Detail Page & Overrides

Reached from the Models index, `ModelDetailPage` provides isolated control over a specific logical model and its underlying provider relays [client/src/pages/ModelDetailPage.tsx:60]().

-   **Local Overrides (`PATCH /api/models/:id`)**: Allows custom tuning of `displayName`, capability flags (`supportsVision`, `supportsTools`), context window size, and rate limits [client/src/pages/ModelDetailPage.tsx:102-111](), [server/src/routes/models.ts:34-52](). Catalog-managed models write durable overrides into `model_overrides` so they survive remote catalog sync operations [server/src/services/model-state.ts:120-132](). Only true divergences from the base catalog are stored; returning a field to its baseline automatically removes the override key and badge (`#1178`) [server/src/__tests__/routes/models-management.test.ts:75-152]().
-   **Unify & Split Management (`PUT /api/settings/unify`)**: Allows splitting a provider relay out of a unified model group into an independent entry, or merging custom provider aliases back into the unified model group [client/src/pages/ModelDetailPage.tsx:125-156](). The `memberOverrideKey` function [client/src/lib/routing.test.ts:9]() generates a unique identifier for each model member, ensuring that split/merge operations target the correct relay, especially when multiple custom endpoints serve the same model ID [client/src/lib/routing.test.ts:118-129]().

Sources: [client/src/pages/ModelDetailPage.tsx:60-156](), [server/src/routes/models.ts:34-52](), [server/src/services/model-state.ts:120-132](), [server/src/__tests__/routes/models-management.test.ts:75-152](), [client/src/lib/routing.test.ts:9](), [client/src/lib/routing.test.ts:118-129]().

---

## Scoring, Axis Bars & Penalty Inspector

### Axis Bars & Guardrails
-   **`AxisBar`**: Visualizes 0–1 normalized scores for Reliability, Speed, and Intelligence [client/src/components/model-table.tsx:28-40]().
-   **`AxisRangeBar`**: Displays a group's axis score as a min–max band across its provider pool when scores diverge, collapsing to a single bar when they agree [client/src/components/model-table.tsx:70-89]().
-   **`AxisNoData`**: Rendered for unmeasured providers using exploration priors rather than misleading real-world scores [client/src/components/model-table.tsx:47-57]().
-   **Guardrail Multipliers & Rate Limits**: Combines raw performance with headroom factors, concurrency leases, and time-window rate-limit usage badges (`RateLimitBadge`) [client/src/components/model-table.tsx:131-147]().
-   **Token Usage Bar & Budget Legend**: Visualizes the monthly token allowance as a stacked breakdown bar (`TokenUsageBar`), complemented by an intelligently sorted budget legend (`sortByIntelligence`, `buildBudgetLegend`) [client/src/components/token-usage-bar.tsx:14-128](), [client/src/lib/budget-legend.ts:30-59](). The `parseBudget` function [server/src/lib/budget.ts:5-19]() extracts numerical token limits from human-readable strings (e.g., "~120M"), which is then used by `monthlyBudgetScore` [server/src/lib/budget.ts:28-34]() for sorting and quota calculations.

### Penalty Inspector
The `PenaltyInspector` component queries `GET /api/fallback/penalty-inspector` [server/src/routes/fallback.ts:45-47]() to diagnose why models are actively avoided. The underlying service `getPenaltyInspector()` aggregates failure streaks, cooldown timers, and active penalties into categorized reasons [server/src/routes/fallback.ts:14]().

Title: Penalty Inspector Data Flow
```mermaid
graph TD
    UI["FallbackPage.tsx"] -- "GET /api/fallback/penalty-inspector" --> API["fallbackRouter"]
    API -- "invokes" --> SVC["getPenaltyInspector"]
    SVC -- "queries" --> DB[("SQLite: models & requests")]
    SVC -- "checks" --> RL["isOnCooldown"]
    SVC -- "aggregates" --> DATA["PenaltyInspectorData"]
    DATA -- "reasons: penalty | cooldown | recent_errors" --> UI
```
Sources: [client/src/components/model-table.tsx:28-147](), [client/src/pages/FallbackPage.tsx:49](), [server/src/routes/fallback.ts:45-47](), [server/src/services/penalty-inspector.ts:14](), [client/src/components/token-usage-bar.tsx:14-128](), [client/src/lib/budget-legend.ts:30-59](), [server/src/lib/budget.ts:5-34]().

---

## Data Flow: Model Selection to Provider Execution

The routing engine resolves an incoming inference request through profile checks, model group dispatch resolution, rate limit validation, and multi-armed bandit scoring.

Title: Routing Request Execution Sequence
```mermaid
sequenceDiagram
    participant User as "ClientApp"
    participant Proxy as "proxyRouter"
    participant Router as "routePinnedModel"
    participant Scoring as "getRoutingScores"
    participant RL as "canMakeRequest"
    participant ModelGroups as "resolveRequestedIdForDispatch"
    participant ProfileModels as "getActiveProfileId"

    User->>Proxy: "POST /v1/chat/completions"
    Proxy->>ProfileModels: "getActiveProfileId()"
    ProfileModels-->>Proxy: "activeProfileId"
    Proxy->>ModelGroups: "resolveRequestedIdForDispatch()"
    ModelGroups-->>Proxy: "Resolved model group"
    Proxy->>Router: "routePinnedModel()"
    Router->>RL: "canMakeRequest()"
    RL-->>Router: "Filtered healthy providers"
    Router->>Scoring: "getRoutingScores()"
    Scoring-->>Router: "Scored execution targets"
    Router-->>Proxy: "RouteResult (BaseProvider + Key)"
```
Sources: [server/src/routes/models.ts:21](), [server/src/services/profile-models.ts:16](), [server/src/services/model-groups.ts:13]().

---

## Key Components and Functions

| Component / Function | File Path | Role |
| :--- | :--- | :--- |
| `FallbackPage` | [client/src/pages/FallbackPage.tsx:95]() | Main view for global routing and model chain management. |
| `ModelTableHead` | [client/src/components/model-table.tsx:93]() | Standardized table headers for model lists. |
| `AxisBar` / `AxisRangeBar` | [client/src/components/model-table.tsx:28]() | Visualizes 0–1 axis scores and score distribution ranges. |
| `TokenUsageBar` | [client/src/components/token-usage-bar.tsx:14]() | Displays monthly token budget and usage breakdown across models. |
| `PenaltyInspector` | [server/src/services/penalty-inspector.ts:14]() | Surfaces active penalties, cooldowns, and recent error reasons. |
| `ModelDetailPage` | [client/src/pages/ModelDetailPage.tsx:60]() | Granular control view for local model overrides, splitting, and merging. |
| `memberOverrideKey` | [client/src/lib/routing.ts:38]() | Generates a unique key for a model member for split/merge operations. |
| `parseBudget` | [server/src/lib/budget.ts:5]() | Parses human-readable budget strings into numerical token counts. |

Sources: [client/src/pages/FallbackPage.tsx:95](), [client/src/components/model-table.tsx:28-93](), [client/src/components/token-usage-bar.tsx:14](), [server/src/services/penalty-inspector.ts:14](), [client/src/pages/ModelDetailPage.tsx:60](), [client/src/lib/routing.ts:38](), [server/src/lib/budget.ts:5]().

---

# Page: Analytics Dashboard UI

# Analytics Dashboard UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/pages/AnalyticsPage.tsx](client/src/pages/AnalyticsPage.tsx)
- [server/src/__tests__/db/migrate/roundtrip.test.ts](server/src/__tests__/db/migrate/roundtrip.test.ts)
- [server/src/__tests__/lib/error-redaction.test.ts](server/src/__tests__/lib/error-redaction.test.ts)
- [server/src/__tests__/routes/analytics.test.ts](server/src/__tests__/routes/analytics.test.ts)
- [server/src/__tests__/routes/custom-endpoint-identity.test.ts](server/src/__tests__/routes/custom-endpoint-identity.test.ts)
- [server/src/__tests__/routes/proxy-error-redaction.test.ts](server/src/__tests__/routes/proxy-error-redaction.test.ts)
- [server/src/db/migrate/defaults.ts](server/src/db/migrate/defaults.ts)
- [server/src/db/migrations/20260913_000001_request_model_attribution.ts](server/src/db/migrations/20260913_000001_request_model_attribution.ts)
- [server/src/lib/error-redaction.ts](server/src/lib/error-redaction.ts)
- [server/src/lib/request-log.ts](server/src/lib/request-log.ts)
- [server/src/routes/analytics.ts](server/src/routes/analytics.ts)

</details>





The `AnalyticsPage` provides a comprehensive visual overview of the system's performance, cost efficiency, and reliability [client/src/pages/AnalyticsPage.tsx:1-45](). It aggregates data from the routing engine and provider sub-requests to display Key Performance Indicators (KPIs), latency distributions, error distributions, client IP/UA tracking, and usage trends across configurable time ranges (`24h`, `7d`, `30d`, `90d`) [client/src/pages/AnalyticsPage.tsx:47-49](). The selected time window persists in `localStorage` under `analytics.range` so that navigating away and back preserves the operator's view [client/src/pages/AnalyticsPage.tsx:51-61]().

Sources: [client/src/pages/AnalyticsPage.tsx:1-61]()

## Two-Tier Data Persistence Strategy

FreeLLMAPI employs a multi-tier persistence strategy to balance high-granularity debugging with long-term trend analysis while maintaining a compact database footprint:

1.  **Raw Requests Table (`requests`)**: Stores detailed logs for every individual request, including client IP, User-Agent, full error strings, attempt trails, Time-To-First-Token (TTFT), and the concrete model row attribution via `model_db_id` [server/src/lib/request-log.ts:82-119](), [server/src/db/migrations/20260913_000001_request_model_attribution.ts:1-32](). This table is pruned by `pruneRequestAnalytics` to bound storage growth [server/src/lib/request-log.ts:2]().
2.  **Hourly Aggregates (`request_hourly`)**: A durable rollup table that stores counts and token sums bucketed by the hour [server/src/lib/request-log.ts:131-140](). This table powers headline KPIs and timeline charts to ensure historical accuracy even after raw request rows are pruned [server/src/routes/analytics.ts:48-75](). The hour key is stored as `YYYY-MM-DD HH:00:00` with a space separator [server/src/routes/analytics.ts:55-56](), [server/src/__tests__/routes/analytics.test.ts:60-62]().
3.  **Lifetime Counters (`settings`)**: Key-value pairs in the `settings` table track absolute totals for requests and tokens since the system's first run (e.g., `first_request_at`) [server/src/routes/analytics.ts:77-83](), [server/src/__tests__/routes/analytics.test.ts:84-86]().

### Analytics Data Flow

```mermaid
graph TD
    subgraph "IngestionSpace"
        Proxy["proxyRouter"] -- "calls" --> LogReq["logRequest()"]
        LogReq -- "updates" --> T_Hour["request_hourly Table"]
    end

    subgraph "PersistenceSpace"
        LogReq -- "INSERT" --> T_Raw["requests Table"]
        LogReq -- "INCREMENT" --> T_Settings["settings Table (Lifetime)"]
        Attribution["20260913_000001_request_model_attribution.ts"] -- "stamps model_db_id" --> T_Raw
    end

    subgraph "QuerySpace"
        R_Summary["analyticsRouter.get('/summary')"] -- "readAggregateSince()" --> T_Hour
        R_Summary -- "AVG/Percentile" --> T_Raw
        R_Summary -- "readLifetimeSettings()" --> T_Settings
        R_Platform["analyticsRouter.get('/by-platform')"] -- "Groups by platform + base_url" --> T_Raw
        R_Errors["analyticsRouter.get('/errors')"] -- "Redacts secrets" --> T_Raw
    end

    subgraph "UISpace"
        Page["AnalyticsPage.tsx"] -- "useQuery" --> R_Summary
        Page -- "useQuery" --> R_Timeline["/api/analytics/timeline"]
        Page -- "useQuery" --> R_Errors
    end
```
Sources: [server/src/routes/analytics.ts:48-157](), [client/src/pages/AnalyticsPage.tsx:1-45](), [server/src/lib/request-log.ts:82-123](), [server/src/db/migrations/20260913_000001_request_model_attribution.ts:1-75]()

## KPI Summary & Metrics

The dashboard displays a row of summary cards representing system health and efficiency [client/src/pages/AnalyticsPage.tsx:1-45]().

| Metric | Calculation / Source | Purpose |
| :--- | :--- | :--- |
| **Success Rate** | `success_count / (success_count + error_count)` from `request_hourly` [server/src/routes/analytics.ts:103-104]() | Measures routing reliability; ignores 'canceled' requests [server/src/routes/analytics.ts:100-102](). |
| **Avg Latency** | `AVG(latency_ms)` from `requests` [server/src/routes/analytics.ts:108-110]() | Overall responsiveness. |
| **P95 Latency** | Nearest-rank percentile from `requests` [server/src/routes/analytics.ts:140-146]() | Tail latency monitoring. |
| **Avg TTFT** | `AVG(ttfb_ms)` from `requests` [server/src/routes/analytics.ts:149-152]() | Responsiveness of streaming responses. |
| **Cost Savings** | Tokens multiplied by model-specific pricing [server/src/routes/analytics.ts:115-125]() | ROI of using free/subsidized tiers. |
| **Pin Honor Rate** | `pin_honored_count / pinned_count` [server/src/routes/analytics.ts:129-134]() | Effectiveness of sticky sessions vs. fallbacks. |

### Estimated Cost Savings
The savings calculation evaluates consumed tokens against `paid_input_per_m` and `paid_output_per_m` rates for the specific model that served the request [server/src/routes/analytics.ts:116-120](). If a model lacks specific catalog pricing, it falls back to `FALLBACK_INPUT_PER_M` and `FALLBACK_OUTPUT_PER_M` constants [server/src/routes/analytics.ts:125](), [server/src/routes/analytics.ts:4]().

Sources: [server/src/routes/analytics.ts:86-157](), [server/src/routes/analytics.ts:4]()

## Visualizations and Breakdowns

The UI utilizes `recharts` to render performance trends and distribution panels [client/src/pages/AnalyticsPage.tsx:4-6]().

### Chart Axis Optimization
To prevent `recharts` from dropping labels when categories are crowded, the UI uses axis adaptation utilities (`categoryAxisProps`) [client/src/lib/chart-axis.ts:108-117](). This enforces tick display (`interval: 0`) and applies tiered rotations and truncations based on category count [client/src/lib/chart-axis.ts:76-80]().

*   **Timeline Chart**: Displays request volume, successes, and failures over the selected time window [client/src/pages/AnalyticsPage.tsx:109-116]().
*   **Platform/Model Breakdowns**: Tables tracking which providers and models handle traffic. Custom endpoints are identified by their host/path via `providerIdFor` to prevent collisions among multiple custom relays [server/src/lib/provider-identity.ts:46-52]().
*   **Error Distribution**: Categorical breakdown of errors. Custom relays are distinguished in SQL using `ENDPOINT_ID_SQL` which normalizes `base_url` [server/src/routes/analytics.ts:21]().

### UI Component & Sorting Architecture

```mermaid
classDiagram
    class AnalyticsPage {
        +TimeRange range
        +useQuery summary
        +useQuery timeline
        +storedRange()
    }
    class useTableSort {
        +sortRows()
        +RECENT_CALLS_SORT_KEY
        +BY_MODEL_SORT_KEY
        +BY_KEY_SORT_KEY
    }
    class CategoryAxisProps {
        +interval: 0
        +angle: number
        +height: number
        +tickFormatter(value)
    }
    class providerIdentity {
        +providerIdFor(platform, baseUrl)
        +providerDisplayName(platform, baseUrl)
    }
    class errorRedaction {
        +sanitizeProviderErrorMessage(message)
        +summarizeAttemptError(message)
    }

    AnalyticsPage --> useTableSort : "sorts table rows"
    AnalyticsPage ..> CategoryAxisProps : "uses for charts"
    AnalyticsPage ..> providerIdentity : "labels rows"
    AnalyticsPage ..> errorRedaction : "displays redacted errors"
```
Sources: [client/src/lib/chart-axis.ts:76-117](), [server/src/lib/provider-identity.ts:46-107](), [client/src/pages/AnalyticsPage.tsx:1-91](), [server/src/lib/error-redaction.ts:18-51](), [client/src/lib/table-sort.ts:1-42]()

## Implementation Details

### Custom Endpoint Identity
Because all custom OpenAI-compatible endpoints share the platform ID `custom`, the analytics engine uses the `base_url` to distinguish them [server/src/routes/analytics.ts:10-21]().
*   `providerIdFor`: Returns `custom:<base_url>` for stable identity [server/src/lib/provider-identity.ts:46-52]().
*   `providerDisplayName`: Returns the host and non-trivial path (e.g., `relay.example.com/tenant-a`) so operators can differentiate between multiple relays on the same host [server/src/lib/provider-identity.ts:98-107]().

### Client Tracking
The `RecentCallRow` captures `clientIp` and `clientUserAgent` [client/src/pages/AnalyticsPage.tsx:68-81](). The UI condenses user agents to display only the primary product token (e.g., `python-requests/2.32.3`) to save table space while preserving the full string on hover [client/src/pages/AnalyticsPage.tsx:68-91]().

### Time Windowing
The server calculates a rolling cutoff timestamp based on the `range` parameter. `getSinceTimestamp` converts the range into a SQLite-compatible string [server/src/routes/analytics.ts:28-42](). The `readAggregateSince` function floors the cutoff to the hour to match the `request_hourly` keys [server/src/routes/analytics.ts:48-56]().

### Error Redaction
Provider error messages are sanitized using `sanitizeProviderErrorMessage` before being stored or displayed [server/src/lib/error-redaction.ts:18-34](). This utility redacts sensitive information such as API keys, access tokens, and full URLs [server/src/lib/error-redaction.ts:3-16](), ensuring credentials do not leak into analytics logs or dashboard views [server/src/__tests__/routes/proxy-error-redaction.test.ts:98-104](). Individual attempt drill-downs use `summarizeAttemptError` to enforce a tight 200-character line cap per hop [server/src/lib/error-redaction.ts:45-51]().

### Failover Ladder Visualization
The `RequestDetail` view includes attempt trace records, allowing the UI to render the failover ladder [server/src/lib/request-log.ts:129-135](). This displays each retry attempt's platform, model, duration, and key label [server/src/lib/request-log.ts:129-135]().

Sources: [server/src/routes/analytics.ts:28-75](), [server/src/lib/provider-identity.ts:46-107](), [client/src/pages/AnalyticsPage.tsx:68-91](), [server/src/lib/error-redaction.ts:18-51](), [server/src/__tests__/routes/proxy-error-redaction.test.ts:98-104]()

---

# Page: Playground & Premium UI

# Playground & Premium UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nvmrc](.nvmrc)
- [client/package.json](client/package.json)
- [client/src/components/copy-button.tsx](client/src/components/copy-button.tsx)
- [client/src/components/markdown.tsx](client/src/components/markdown.tsx)
- [client/src/components/media-models.tsx](client/src/components/media-models.tsx)
- [client/src/lib/api.test.ts](client/src/lib/api.test.ts)
- [client/src/lib/api.ts](client/src/lib/api.ts)
- [client/src/pages/EmbeddingsPage.tsx](client/src/pages/EmbeddingsPage.tsx)
- [client/src/pages/PlaygroundPage.tsx](client/src/pages/PlaygroundPage.tsx)
- [client/src/pages/PremiumPage.tsx](client/src/pages/PremiumPage.tsx)
- [server/src/__tests__/routes/custom-modalities.test.ts](server/src/__tests__/routes/custom-modalities.test.ts)
- [server/src/__tests__/routes/custom-provider.test.ts](server/src/__tests__/routes/custom-provider.test.ts)
- [server/src/__tests__/routes/media-usage.test.ts](server/src/__tests__/routes/media-usage.test.ts)
- [server/src/routes/embeddings.ts](server/src/routes/embeddings.ts)
- [server/src/routes/media.ts](server/src/routes/media.ts)

</details>



The **Playground** and **Premium** interfaces provide the core interactive testing environment and administrative license/catalog control planes for FreeLLMAPI. The `PlaygroundPage` [client/src/pages/PlaygroundPage.tsx]() implements an interactive sandbox supporting chat completions, Fusion multi-model synthesis, reasoning traces, artifact rendering, and multimodal attachments. The `PremiumPage` [client/src/pages/PremiumPage.tsx]() manages license key activation, billing portals, and catalog feed synchronization tiers.

---

## Playground Interface

The `PlaygroundPage` component [client/src/pages/PlaygroundPage.tsx:1-169]() orchestrates interactive model testing, conversation histories, and streaming responses.

### Message Handling and Data Flow
Conversation state and transcripts are managed via storage utilities imported from `client/src/lib/playground-conversations.ts` [client/src/pages/PlaygroundPage.tsx:54-66](). When a user submits a prompt via the `LiquidComposer` [client/src/pages/PlaygroundPage.tsx:34](), the client constructs chat messages and initiates streaming requests:
1. **Standard Streaming**: Uses `readChatStream` [client/src/pages/PlaygroundPage.tsx:31]() to consume SSE chunks and update the assistant transcript.
2. **Fusion Multi-Model Streaming**: Manages panels of concurrent model executions, rendering raw token streams via `FusionTrace` [client/src/pages/PlaygroundPage.tsx:97-144]() and synthesizing them through a designated judge model [client/src/pages/PlaygroundPage.tsx:134-139]().
3. **Reasoning Traces**: The `ReasoningTrace` component [client/src/pages/PlaygroundPage.tsx:150-169]() captures model thought tokens inside the assistant bubble, defaulting to open during generation and auto-collapsing once the final output stream starts.

### Multimodal Attachments
File uploads are handled by the attachment subsystem (`client/src/lib/attachments.ts`), which classifies files (`classifyFile`), reads image payloads (`readImageAttachment`), and composes text contexts [client/src/pages/PlaygroundPage.tsx:14-30](). Strict enforcement is applied using constants such as `MAX_ATTACHMENTS`, `MAX_IMAGE_BYTES`, and `MAX_TEXT_BYTES` [client/src/pages/PlaygroundPage.tsx:16-20]().

### Navigation Rails
* **`ConversationSidebar`**: Located at [client/src/pages/PlaygroundPage.tsx:32](), this component handles session listing, renaming, deletion, and active ID persistence.
* **`SettingsRail`**: Located at [client/src/pages/PlaygroundPage.tsx:33](), this rail exposes model selection options [client/src/lib/model-groups.ts:1]() (via `buildModelOptions` [client/src/pages/PlaygroundPage.tsx:5]()), system prompts, and sampling parameters managed by `readSampling` and `writeSampling` [client/src/pages/PlaygroundPage.tsx:46-51]().

```mermaid
graph TD
    subgraph "PlaygroundUILayer [client/src/pages/PlaygroundPage.tsx]"
        PlaygroundPage["PlaygroundPage"] --> ConversationSidebar["ConversationSidebar"]
        PlaygroundPage --> SettingsRail["SettingsRail"]
        PlaygroundPage --> FusionTrace["FusionTrace"]
        PlaygroundPage --> ReasoningTrace["ReasoningTrace"]
        PlaygroundPage --> LiquidComposer["LiquidComposer"]
    end

    subgraph "StateAndStorageLib [client/src/lib/]"
        PlaygroundPage -- "persists via" --> ConvStore["playground-conversations.ts"]
        PlaygroundPage -- "streams via" --> StreamLib["playground-stream.ts"]
        PlaygroundPage -- "reads/writes" --> SamplingLib["playground-sampling.ts"]
        PlaygroundPage -- "processes" --> AttachLib["attachments.ts"]
    end

    subgraph "APICommunication"
        StreamLib -- "fetches /v1/chat/completions" --> ApiFetch["api.ts apiFetch"]
    end
```
Sources: [client/src/pages/PlaygroundPage.tsx:1-169](), [client/src/lib/api.ts:25-78](), [client/src/pages/PlaygroundPage.tsx:5](), [client/src/pages/PlaygroundPage.tsx:31](), [client/src/pages/PlaygroundPage.tsx:32](), [client/src/pages/PlaygroundPage.tsx:33](), [client/src/pages/PlaygroundPage.tsx:34](), [client/src/pages/PlaygroundPage.tsx:14-30](), [client/src/pages/PlaygroundPage.tsx:16-20](), [client/src/pages/PlaygroundPage.tsx:46-51](), [client/src/pages/PlaygroundPage.tsx:54-66](), [client/src/pages/PlaygroundPage.tsx:97-144](), [client/src/pages/PlaygroundPage.tsx:134-139](), [client/src/pages/PlaygroundPage.tsx:150-169]()

---

## Premium & Catalog Management

The `PremiumPage` component [client/src/pages/PremiumPage.tsx]() manages license activation, subscription tiers, and live catalog synchronization.

### License and Tier Lifecycle
The UI evaluates license state and catalog tiers via the `usePremium` hook [client/src/pages/PremiumPage.tsx:31]():
*   **Monthly Snapshot**: The default fallback tier [client/src/pages/PremiumPage.tsx:102]().
*   **Live Feed**: Unlocked with a valid subscription license key, enabling real-time signed catalog updates [client/src/pages/PremiumPage.tsx:110-112]().

### Key Mutations
*   **`activate`**: Posts a license key to `/api/premium/key` [client/src/pages/PremiumPage.tsx:39-47]().
*   **`syncNow`**: Triggers immediate catalog feeds via `/api/premium/sync` [client/src/pages/PremiumPage.tsx:54-57]().
*   **`openPortal`**: Requests a secure Stripe billing portal URL via `/api/premium/portal` [client/src/pages/PremiumPage.tsx:59-65]().

```mermaid
graph TD
    subgraph "FrontendDashboard [client/src/pages/PremiumPage.tsx]"
        PremiumPage["PremiumPage"] --> usePremium["usePremium Hook"]
        PremiumPage --> activateMutation["activate Mutation"]
        PremiumPage --> syncNowMutation["syncNow Mutation"]
        PremiumPage --> openPortalMutation["openPortal Mutation"]
    end

    subgraph "ExpressServerRoutes [server/src/routes/premium.ts]"
        usePremium -. "GET /api/premium" .-> premiumRouter["premiumRouter"]
        activateMutation -. "POST /api/premium/key" .-> premiumRouter
        syncNowMutation -. "POST /api/premium/sync" .-> premiumRouter
        openPortalMutation -. "POST /api/premium/portal" .-> premiumRouter
    end

    subgraph "BackendLogic"
        premiumRouter --> PremiumService["PremiumService"]
        premiumRouter --> CatalogSyncService["CatalogSyncService"]
        PremiumService --> SQLiteDB["SQLite Database"]
        CatalogSyncService --> SQLiteDB
    end
```
Sources: [client/src/pages/PremiumPage.tsx:25-65](), [client/src/pages/PremiumPage.tsx:31](), [client/src/pages/PremiumPage.tsx:102](), [client/src/pages/PremiumPage.tsx:110-112](), [client/src/pages/PremiumPage.tsx:39-47](), [client/src/pages/PremiumPage.tsx:54-57](), [client/src/pages/PremiumPage.tsx:59-65]()

---

## Markdown & Media Rendering

The dashboard incorporates a specialized markdown rendering subsystem and administrative interfaces for non-text modalities.

### Markdown Pipeline
The `Markdown` component [client/src/components/markdown.tsx]() parses chat outputs using `react-markdown` and `remarkGfm` [client/src/components/markdown.tsx:175]():
*   **`Pre` / `ArtifactCard`**: Detects executable blocks (`html`, `svg`, `react`) and renders interactive preview cards via `ArtifactHostContext` [client/src/components/markdown.tsx:20-48](). Standard blocks include hover copy actions driven by `CopyButton` [client/src/components/markdown.tsx:70-74]().
*   **`nodeText`**: Recursively extracts raw text from nested React syntax trees for clipboard operations [client/src/components/markdown.tsx:52-58]().

### Media Models & Embeddings Views
*   **`MediaModelsView` [client/src/components/media-models.tsx]()**: Consolidates generative image, video, audio (TTS), and transcription (STT) models into logical groups via `groupMedia` [client/src/components/media-models.tsx:51-61](). Supports per-provider enable toggles and custom endpoint removal. The `/api/media/usage` endpoint [server/src/routes/media.ts:56-99]() provides usage statistics for these models, scoped by modality.
*   **`EmbeddingsPage` [client/src/pages/EmbeddingsPage.tsx]()**: Manages vector embedding families, dimension verification, and priority reordering using `@dnd-kit` sortable contexts [client/src/pages/EmbeddingsPage.tsx:5-14](). The `/api/embeddings/usage` endpoint [client/src/pages/EmbeddingsPage.tsx:168-172]() provides usage data for embedding models.

```mermaid
graph LR
    subgraph "UIComponents"
        MediaModelsView["MediaModelsView client/src/components/media-models.tsx"] -- "filters by modality" --> ModalityProp["modality prop"]
        MediaModelsView -- "calls" --> GroupMedia["groupMedia function"]
        GroupMedia -- "returns" --> MediaGroupArr["MediaGroup[] array"]
        EmbeddingsPage["EmbeddingsPage client/src/pages/EmbeddingsPage.tsx"] -- "uses" --> UseSortable["useSortable Hook"]
        EmbeddingsPage -- "manages" --> LocalFamilies["localFamilies state"]
    end

    subgraph "APICommunication"
        MediaModelsView -- "useQuery: GET /api/media" --> GetMediaEndpoint["GET /api/media"]
        MediaModelsView -- "useQuery: GET /api/media/usage" --> GetMediaUsageEndpoint["GET /api/media/usage"]
        EmbeddingsPage -- "useQuery: GET /api/embeddings" --> GetEmbeddingsEndpoint["GET /api/embeddings"]
        EmbeddingsPage -- "useQuery: GET /api/embeddings/usage" --> GetEmbeddingsUsageEndpoint["GET /api/embeddings/usage"]
        EmbeddingsPage -- "useMutation: PUT /api/embeddings" --> PutEmbeddingsEndpoint["PUT /api/embeddings"]
        EmbeddingsPage -- "useMutation: DELETE /api/embeddings/custom/:id" --> DeleteEmbeddingsEndpoint["DELETE /api/embeddings/custom/:id"]
    end

    subgraph "ServerRoutes"
        GetMediaEndpoint --> MediaRouter["mediaRouter server/src/routes/media.ts"]
        GetMediaUsageEndpoint --> MediaRouter
        GetEmbeddingsEndpoint --> EmbeddingsRouter["embeddingsRouter server/src/routes/embeddings.ts"]
        GetEmbeddingsUsageEndpoint --> EmbeddingsRouter
        PutEmbeddingsEndpoint --> EmbeddingsRouter
        DeleteEmbeddingsEndpoint --> EmbeddingsRouter
    end
```
Sources: [client/src/components/markdown.tsx:1-182](), [client/src/components/markdown.tsx:175](), [client/src/components/markdown.tsx:20-48](), [client/src/components/markdown.tsx:70-74](), [client/src/components/markdown.tsx:52-58](), [client/src/components/media-models.tsx:51-61](), [client/src/components/media-models.tsx:1-176](), [client/src/pages/EmbeddingsPage.tsx:5-14](), [client/src/pages/EmbeddingsPage.tsx:1-197](), [client/src/pages/EmbeddingsPage.tsx:168-172](), [server/src/routes/media.ts:16-44](), [server/src/routes/media.ts:56-99](), [server/src/routes/embeddings.ts:20-63]()

---

## Custom Provider Integration

The dashboard supports registering custom OpenAI-compatible endpoints across chat, embeddings, and generative media modalities.

*   **Embeddings Probing**: `embeddingsRouter.post('/custom')` [server/src/routes/embeddings.ts:85-172]() invokes `probeEmbeddingDimensions` [server/src/services/embeddings.js:11-15]() to verify vector dimensions prior to persistence. This is tested in `client/src/__tests__/routes/custom-modalities.test.ts` [server/src/__tests__/routes/custom-modalities.test.ts:76-104]().
*   **Media & STT Registration**: `mediaRouter.post('/custom')` [server/src/routes/media.ts:115-165]() handles image, audio, and transcription endpoints, utilizing `resolveCustomEndpointKey` [server/src/services/custom-endpoint.js:7]() to share credentials safely across models sharing a base URL. This functionality is tested in `client/src/__tests__/routes/custom-modalities.test.ts` [server/src/__tests__/routes/custom-modalities.test.ts:128-160]() for image and audio, and [server/src/__tests__/routes/custom-modalities.test.ts:162-181]() for transcription.
*   **Chat Model Registration**: Custom chat models are registered via `POST /api/keys/custom` [server/src/__tests__/routes/custom-provider.test.ts:73-108](), which creates an API key and a corresponding model entry in the database.

```mermaid
graph TD
    subgraph "ClientInput"
        CustomFormUI["Custom Model Form UI"] -- "POST /api/embeddings/custom" --> EmbeddingsAPI["Embeddings API"]
        CustomFormUI -- "POST /api/media/custom" --> MediaAPI["Media API"]
        CustomFormUI -- "POST /api/keys/custom" --> KeysAPI["Keys API"]
    end

    subgraph "ServerRoutes"
        EmbeddingsAPI --> embeddingsRouter["embeddingsRouter server/src/routes/embeddings.ts"]
        MediaAPI --> mediaRouter["mediaRouter server/src/routes/media.ts"]
        KeysAPI --> customProviderTest["custom-provider.test.ts"]
    end

    subgraph "BackendServices"
        embeddingsRouter -- "calls" --> probeEmbed["probeEmbeddingDimensions"]
        embeddingsRouter -- "calls" --> regEmbedModel["registerCustomEmbeddingModel"]
        mediaRouter -- "calls" --> regMediaModel["registerCustomMediaModel"]
        embeddingsRouter -- "calls" --> resolveKey["resolveCustomEndpointKey"]
        mediaRouter -- "calls" --> resolveKey
        customProviderTest -- "tests" --> resolveProv["resolveProvider"]
    end

    subgraph "DataStorage"
        resolveKey --> SqliteKeys["api_keys table"]
        regEmbedModel --> SqliteEmbed["embedding_models table"]
        regMediaModel --> SqliteMedia["media_models table"]
        resolveProv --> SqliteModels["models table"]
    end

    SqliteKeys -- "FK" --> SqliteEmbed
    SqliteKeys -- "FK" --> SqliteMedia
    SqliteKeys -- "FK" --> SqliteModels
```
Sources: [server/src/routes/media.ts:115-165](), [server/src/routes/embeddings.ts:85-172](), [server/src/services/custom-endpoint.js:7](), [server/src/__tests__/routes/custom-modalities.test.ts:76-104](), [server/src/__tests__/routes/custom-modalities.test.ts:128-160](), [server/src/__tests__/routes/custom-modalities.test.ts:162-181](), [server/src/__tests__/routes/custom-provider.test.ts:73-108]()

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/i18n/locales/am.json](client/src/i18n/locales/am.json)
- [client/src/i18n/locales/ar.json](client/src/i18n/locales/ar.json)
- [client/src/i18n/locales/az.json](client/src/i18n/locales/az.json)
- [client/src/i18n/locales/bg.json](client/src/i18n/locales/bg.json)
- [client/src/i18n/locales/bn.json](client/src/i18n/locales/bn.json)
- [client/src/i18n/locales/cs.json](client/src/i18n/locales/cs.json)
- [client/src/i18n/locales/da.json](client/src/i18n/locales/da.json)
- [client/src/i18n/locales/de.json](client/src/i18n/locales/de.json)
- [client/src/i18n/locales/el.json](client/src/i18n/locales/el.json)
- [client/src/i18n/locales/en.json](client/src/i18n/locales/en.json)
- [client/src/i18n/locales/es.json](client/src/i18n/locales/es.json)
- [client/src/i18n/locales/fr.json](client/src/i18n/locales/fr.json)
- [client/src/i18n/locales/it.json](client/src/i18n/locales/it.json)
- [client/src/i18n/locales/ja.json](client/src/i18n/locales/ja.json)
- [client/src/i18n/locales/pt-BR.json](client/src/i18n/locales/pt-BR.json)
- [client/src/i18n/locales/zh-CN.json](client/src/i18n/locales/zh-CN.json)
- [client/src/i18n/locales/zh-TW.json](client/src/i18n/locales/zh-TW.json)

</details>



This page details the internationalization (i18n) system of FreeLLMAPI, which provides multi-language support across 60 locales, Right-to-Left (RTL) layout capabilities, dynamic locale switching via `I18nProvider`, desktop locale mirroring through IPC, and extensive terminology translations for complex domains like prompt compression, model routing, and authentication.

## Supported Locales and Registry

The i18n infrastructure relies on a comprehensive registry of supported languages covering diverse regional formats and scripts.

### Locale Registry
The `SUPPORTED_LOCALES` registry contains 60+ entries, categorized by script family and region:
*   **Western & Latin Scripts**: English (`en`), French (`fr`), Spanish (`es`), Italian (`it`), Portuguese (`pt-BR`), German (`de`), Danish (`da`), Czech (`cs`). [client/src/i18n/locales/en.json:1-143](), [client/src/i18n/locales/fr.json:1-135](), [client/src/i18n/locales/de.json:1-137](), [client/src/i18n/locales/es.json:1-135](), [client/src/i18n/locales/it.json:1-139](), [client/src/i18n/locales/pt-BR.json:1-139](), [client/src/i18n/locales/cs.json:1-142](), [client/src/i18n/locales/da.json:1-142]()
*   **East Asian Scripts**: Chinese Simplified (`zh-CN`), Chinese Traditional (`zh-TW`), Japanese (`ja`), Korean (`ko`). [client/src/i18n/locales/zh-CN.json:1-197](), [client/src/i18n/locales/zh-TW.json:1-196]()
*   **Right-to-Left (RTL) Scripts**: Arabic (`ar`), Hebrew (`he`), Persian (`fa`), Urdu (`ur`). [client/src/i18n/locales/ar.json:1-5]()
*   **Cyrillic & Greek Scripts**: Bulgarian (`bg`), Greek (`el`). [client/src/i18n/locales/bg.json:1-140]()
*   **Indic & Ethiopic Scripts**: Hindi (`hi`), Bengali (`bn`), Tamil (`ta`), Amharic (`am`). [client/src/i18n/locales/am.json:1-158]()

### RTL Support
The system identifies RTL locales using the `RTL_LOCALES` set. When an RTL locale is detected, `I18nProvider` updates the document root direction (`dir="rtl"`) to ensure proper rendering of navigation flows, iconography, and text alignments.
Sources: [client/src/i18n/locales/ar.json:1-5]()

## System Architecture

The architecture connects the React dashboard client with the native Electron application wrapper to maintain consistency across desktop and web deployments.

### Dashboard Layer (React)
The dashboard wraps its component tree in `I18nProvider`, which exposes the active translation dictionary through the `useI18n()` hook.
*   **Key Terminology**: Covers specialized modules including Prompt Compression [client/src/i18n/locales/en.json:109-143](), Model Management [client/src/i18n/locales/zh-CN.json:171-197](), and Authentication [client/src/i18n/locales/en.json:21-64]().
*   **Dynamic Loading**: Locale bundles are loaded asynchronously based on user preferences stored in application settings [client/src/i18n/locales/zh-CN.json:97-104]().

### Desktop Layer (Electron)
The Electron desktop wrapper synchronizes the active locale via Inter-Process Communication (IPC). Native elements, such as tray menus and popover windows, receive updated translation strings directly from the renderer process.

**Locale Synchronization Flow**
```mermaid
sequenceDiagram
    participant D as "Dashboard (React)"
    participant P as "preload.ts (IPC Bridge)"
    participant M as "main.ts (Electron Main)"
    participant C as "config.ts (saveConfig)"
    participant T as "tray.ts (refreshTrayLocale)"

    D->>P: "send('freeapi:locale-changed', 'zh-CN')"
    P->>M: "ipcMain.on('freeapi:locale-changed')"
    M->>M: "normalizeLocale('zh-CN')"
    M->>C: "saveConfig({ locale: 'zh-CN' })"
    M->>T: "refreshTrayLocale('zh-CN')"
    M->>M: "getPopoverWindow().send('freeapi:refresh')"
```
Sources: [client/src/i18n/locales/zh-CN.json:14-15](), [client/src/i18n/locales/en.json:15-16]()

## Key Implementation Entities

| Component / Entity | File Location / Symbol | Role |
| :--- | :--- | :--- |
| Translation Hook | `useI18n` | React hook used across dashboard components to retrieve localized strings. |
| Context Provider | `I18nProvider` | Context provider managing locale state and document direction. |
| Locale Registry | `SUPPORTED_LOCALES` | Central registry containing all 60 supported language identifiers. |
| RTL Set | `RTL_LOCALES` | Collection of locale codes requiring right-to-left layout adjustments. |
| Terminology Bundles | `JSON Locales` (`en.json`, `zh-CN.json`, etc.) | Key-value dictionaries translating technical domains (e.g., `engineDedup`). |

### Code Entity Mapping
The following diagram maps natural language space and UI terminology to specific code entities and translation keys in the codebase.

**I18n Data Mapping**
```mermaid
graph TD
    subgraph "Translation_Assets"
        EN["en.json"]
        ZH_CN["zh-CN.json"]
        AR["ar.json"]
        AM["am.json"]
        DA["da.json"]
        CS["cs.json"]
        DE["de.json"]
        BG["bg.json"]
        ES["es.json"]
        FR["fr.json"]
        IT["it.json"]
        PT_BR["pt-BR.json"]
        ZH_TW["zh-TW.json"]
    end

    subgraph "React_Dashboard"
        Provider["I18nProvider.tsx"]
        Hook["useI18n() Hook"]
        Settings["Settings UI"]
    end

    subgraph "Electron_Native"
        Main["main.ts (IPC Handler)"]
        Tray["tray.ts (Native Menu)"]
        Config["config.ts (Persistence)"]
    end

    EN & ZH_CN & AR & AM & DA & CS & DE & BG & ES & FR & IT & PT_BR & ZH_TW -->|Imported into| Provider
    Provider -->|Context| Hook
    Hook -->|t('nav.models')| Settings
    Settings -->|IPC: locale-changed| Main
    Main -->|Persist| Config
    Main -->|Update UI| Tray
```
Sources: [client/src/i18n/locales/en.json:1-143](), [client/src/i18n/locales/zh-CN.json:1-197](), [client/src/i18n/locales/da.json:1-142](), [client/src/i18n/locales/am.json:1-158](), [client/src/i18n/locales/cs.json:1-142](), [client/src/i18n/locales/de.json:1-137](), [client/src/i18n/locales/bg.json:1-140](), [client/src/i18n/locales/es.json:1-135](), [client/src/i18n/locales/fr.json:1-135](), [client/src/i18n/locales/it.json:1-139](), [client/src/i18n/locales/pt-BR.json:1-139](), [client/src/i18n/locales/zh-TW.json:1-196]()

## Implementation Details

### Right-to-Left (RTL) Handling
For locales included in the `RTL_LOCALES` collection (such as Arabic `ar`), the system modifies layout rendering rules. The `I18nProvider` injects the `dir="rtl"` attribute into the DOM root, ensuring that navigation sidebars, flexbox layouts, and text alignment adapt seamlessly. [client/src/i18n/locales/ar.json:1-5]()

### Terminology Translation
Technical AI domains are fully localized across all supported JSON bundles:
*   **Prompt Compression**: Specialized engines like `engineDedup` (Repeated blocks), `engineLite` (Whitespace cleanup), and `engineAging` (Older turns) are translated to maintain conceptual clarity [client/src/i18n/locales/en.json:125-138](), [client/src/i18n/locales/zh-CN.json:125-138](), [client/src/i18n/locales/fr.json:125-135](), [client/src/i18n/locales/de.json:125-137]().
*   **Model Modalities**: Headings for chat models, image generation (`imageDesc`), audio modalities (`audioDesc`), and text-to-speech features (`ttsHeading`) are consistently structured [client/src/i18n/locales/en.json:171-185](), [client/src/i18n/locales/zh-CN.json:171-187]().
*   **Authentication & Security**: Multi-step workflows including `setupCode`, `resetCode`, and server unreachable messaging are fully translated to support onboarding [client/src/i18n/locales/en.json:39-64](), [client/src/i18n/locales/zh-CN.json:39-64](), [client/src/i18n/locales/es.json:39-63](), [client/src/i18n/locales/it.json:39-63]().

Sources: [client/src/i18n/locales/en.json:1-143](), [client/src/i18n/locales/zh-CN.json:1-197](), [client/src/i18n/locales/es.json:1-135](), [client/src/i18n/locales/fr.json:1-135](), [client/src/i18n/locales/pt-BR.json:1-139](), [client/src/i18n/locales/it.json:1-139](), [client/src/i18n/locales/bg.json:1-140]()

---

# Page: Live Catalog & Model Management

# Live Catalog & Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docs/en/install/01-install.md](docs/en/install/01-install.md)
- [server/src/__tests__/services/catalog-sync.test.ts](server/src/__tests__/services/catalog-sync.test.ts)
- [server/src/__tests__/services/declarative-config.test.ts](server/src/__tests__/services/declarative-config.test.ts)
- [server/src/routes/premium.ts](server/src/routes/premium.ts)
- [server/src/services/catalog-sync.ts](server/src/services/catalog-sync.ts)
- [server/src/services/declarative-config.ts](server/src/services/declarative-config.ts)

</details>



The Model Catalog is the backbone of FreeLLMAPI, providing the metadata (ranks, limits, capabilities) required for the routing engine to function. While initial models are seeded via migrations `[server/src/db/migrations/20260101_000000_legacy_baseline.ts:10-35]()`, the system maintains a live state by synchronizing with a remote, signed catalog service. This ensures that model metadata remains accurate as providers update their offerings without requiring a full application binary update.

For deep technical details, see the child pages:
- [Catalog Sync & Signature Verification](#7.1)
- [Model Discovery, State & Tombstones](#7.2)

---

## Catalog Sync & Tiers

The `catalog-sync` service running in `[server/src/services/catalog-sync.ts:23-25]()` keeps the local SQLite database in sync with the published catalog feed. The system operates on a two-tier cadence:
*   **Live Tier:** Refreshed every 2-3 days. Requires a valid Premium license key stored under `premium_license_key` `[server/src/services/catalog-sync.ts:58-61]()`, `[server/src/services/catalog-sync.ts:26-28]()`.
*   **Monthly Tier:** A slower snapshot refreshed once a month, serving as a self-healing mechanism for free installations `[server/src/services/catalog-sync.ts:26-28]()`.

To prevent Man-in-the-Middle (MITM) attacks or compromised CDNs, payloads are verified using Ed25519 signature checks against a pinned public key `[server/src/services/catalog-sync.ts:44-47]()`, `[server/src/services/catalog-sync.ts:28-31]()`.

For full details on fetching logic, signature verification, and license validation, see [Catalog Sync & Signature Verification](#7.1).

Sources: `[server/src/services/catalog-sync.ts:23-73]()`, `[server/src/db/migrations/20260101_000000_legacy_baseline.ts:36-43]()`

---

## Catalog Application & Conflict Resolution

The function `applyCatalog()` in `[server/src/services/catalog-sync.ts:241]()` merges remote data into the local `models` table within an atomic transaction. It balances upstream updates with user customizations, manual disables, and tombstones.

### Rules of Engagement
| Scenario | Resolution Logic | Code Reference |
| :--- | :--- | :--- |
| **Metadata Update** | `display_name`, `intelligence_rank`, `limits`, and `context_window` track the catalog feed. | `[server/src/services/catalog-sync.ts:243-255]()` |
| **Local Overrides** | User-configured overrides in `model_overrides` are reapplied via `applyAllModelOverrides()`. | `[server/src/services/catalog-sync.ts:9-11]`, `[server/src/services/model-state.ts:64-73]()` |
| **Manual Disables** | User manual disables (`enabled=0`) survive catalog updates, but dead upstream models are forced off. | `[server/src/services/catalog-sync.ts:246-248]()` |
| **Custom Models** | Custom endpoints and platform `custom` models are untouched by synchronization. | `[server/src/services/catalog-sync.ts:249-250]`, `[server/src/__tests__/services/catalog-sync.test.ts:175-188]()` |
| **Vanished Models** | Models removed from the catalog feed are purged along with their `fallback_config` entries. | `[server/src/services/catalog-sync.ts:252-254]()` |

### Data Flow: Catalog to Database
This diagram bridges Natural Language concepts to code entities inside `[server/src/services/catalog-sync.ts]()` and SQLite.

```mermaid
graph TD
    subgraph "Remote Catalog Space"
        C["Catalog Object"]
        CM["CatalogModel"]
        CE["CatalogEmbedding"]
        CT["CatalogTranscriptionModel"]
        CV["CatalogVideoModel"]
    end

    subgraph "Code Entity Space (catalog-sync.ts)"
        FN_AC["applyCatalog()"]
        FN_V["isCatalog() validation"]
        FN_AOM["applyAllModelOverrides()"]
        FN_EAMIP["ensureAllModelsInProfiles()"]
    end

    subgraph "SQLite Database Space"
        DB_M[("models table")]
        DB_F[("fallback_config table")]
        DB_PM[("profile_models table")]
        DB_EM[("embedding_models table")]
        DB_MM[("media_models table")]
    end

    C --> FN_V
    FN_V --> FN_AC
    CM -- "upsert chat models" --> DB_M
    CM -- "ensure fallback config" --> DB_F
    CE -- "upsert embedding models" --> DB_EM
    CT -- "upsert transcription models" --> DB_MM
    CV -- "upsert video models" --> DB_MM
    FN_AC -- "calls applyAllModelOverrides()" --> DB_M
    FN_AC -- "calls ensureAllModelsInProfiles()" --> DB_PM
```
Sources: `[server/src/services/catalog-sync.ts:162-180]`, `[server/src/services/catalog-sync.ts:241-280]`, `[server/src/services/model-state.ts:122-129]`, `[server/src/services/catalog-sync.ts:9-11]()`

For full conflict resolution logic, see [Catalog Sync & Signature Verification](#7.1).

---

## Model Lifecycle, State & Tombstones

The system tracks model lifecycle states to ensure user intent and upstream availability are respected:
1.  **User Deletions:** When a model is deleted via `DELETE /api/models/:id`, a user tombstone is recorded via `[server/src/routes/models.ts:186-192]()` and `[server/src/services/model-state.ts:131-151]()`.
2.  **Upstream Retirement:** Permanently retired models trigger `retireCatalogModelUpstream()`, marking them as disabled while preserving rows for potential reinstatement `[server/src/services/model-state.ts:164-177]()`.
3.  **Local Overrides:** User modifications are persisted via `upsertModelOverrides()` and merged during sync `[server/src/services/model-state.ts:64-73]()`.

For details on runtime discovery, custom endpoints, and tombstone management, see [Model Discovery, State & Tombstones](#7.2).

Sources: `[server/src/services/model-state.ts:75-200]`, `[server/src/routes/models.ts:130-177]()`

---

## Quirk Management & Overrides

Quirks supply metadata flags to warn users or modify provider behavior (e.g., rate-limit constraints or single-tool-call enforcement) `[server/src/services/catalog-sync.ts:85-91]()`. They target specific platforms or model globs with severity levels like `blocker`, `warning`, or `info` `[server/src/services/catalog-sync.ts:89-92]()`.

For details on quirk targets and application, see [Catalog Sync & Signature Verification](#7.1).

Sources: `[server/src/services/catalog-sync.ts:85-92]()`, `[server/src/services/catalog-sync.ts:179]()`

---

## Embeddings & Media Catalog

Catalog synchronization extends beyond chat models to manage specialized modalities through dedicated registries:
1.  **Embeddings:** The `embeddings` registry updates `embedding_models`, scoped by family to protect vector spaces `[server/src/services/catalog-sync.ts:169]`, `[server/src/services/embeddings.ts:1-5]()`.
2.  **Media & Transcription:** Image, audio, video, and transcription models populate the `media_models` table with distinct modalities `[server/src/services/catalog-sync.ts:20-21]`, `[server/src/services/media.ts:3-39]()`.

### Modality Entity Mapping
```mermaid
graph LR
    subgraph "Catalog JSON Space"
        CM["models[] (text)"]
        CE["embeddings[]"]
        CT["transcriptionModels[]"]
        CV["videoModels[]"]
    end

    subgraph "Code Entity & DB Space (media.ts / embeddings.ts)"
        DB_M[("models table")]
        DB_EM[("embedding_models table")]
        DB_MM[("media_models table")]
    end

    CM --> DB_M
    CE --> DB_EM
    CT --> DB_MM
    CV --> DB_MM
```
Sources: `[server/src/services/catalog-sync.ts:118-179]`, `[server/src/services/embeddings.ts:48-52]`, `[server/src/services/media.ts:34-52]()`

For comprehensive coverage of custom endpoints and discovery, see [Model Discovery, State & Tombstones](#7.2).

---

# Page: Catalog Sync & Signature Verification

# Catalog Sync & Signature Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/README.md](docker/README.md)
- [docs/en/install/01-install.md](docs/en/install/01-install.md)
- [docs/index.html](docs/index.html)
- [docs/install.sh](docs/install.sh)
- [server/src/__tests__/db/idempotency.test.ts](server/src/__tests__/db/idempotency.test.ts)
- [server/src/__tests__/services/catalog-sync.test.ts](server/src/__tests__/services/catalog-sync.test.ts)
- [server/src/__tests__/services/declarative-config.test.ts](server/src/__tests__/services/declarative-config.test.ts)
- [server/src/db/index.ts](server/src/db/index.ts)
- [server/src/db/model-pricing.ts](server/src/db/model-pricing.ts)
- [server/src/routes/premium.ts](server/src/routes/premium.ts)
- [server/src/services/catalog-sync.ts](server/src/services/catalog-sync.ts)
- [server/src/services/declarative-config.ts](server/src/services/declarative-config.ts)

</details>



This page details the `catalog-sync` service (`server/src/services/catalog-sync.ts`), which is responsible for maintaining the local model catalog in step with the published catalog from `freellmapi.co`. It covers the fetching mechanism, Ed25519 signature verification, the distinction between Live and Monthly tiers, conflict resolution during catalog application (`applyCatalog`), the quirks system, pricing tables (`MODEL_PRICING`), and local overrides.

Sources:
- [server/src/services/catalog-sync.ts:24-40]()

---

## Catalog Fetching and Tiers

The `catalog-sync` service periodically fetches the signed model catalog from `https://api.freellmapi.co` (or a configurable `CATALOG_BASE_URL` environment variable) [server/src/services/catalog-sync.ts:41, 68-70](). This synchronization runs twice daily via the background scheduler and can also be triggered on demand through admin routes [server/src/services/catalog-sync.ts:55](), [server/src/routes/premium.ts:85-90]().

There are two primary catalog tiers available to instances:
*   **Live Tier**: Available to installations configured with a valid Premium license key (`premium_license_key`). This tier is refreshed every 2-3 days, providing the most up-to-date frontier model definitions and rate limits.
*   **Monthly Tier**: Provided by default to all free installations. This tier is a monthly snapshot, ensuring that even free self-hosted instances self-heal and receive updates on a stable monthly cadence.

To protect instances against rollbacks, fetched catalogs are only applied if their version string is strictly newer than the bundled application floor defined by `MIN_CATALOG_VERSION` [server/src/services/catalog-sync.ts:35-38, 53](). This ensures that older monthly snapshots cannot inadvertently roll back model additions introduced by newer binary versions via SQLite migrations.

Title: "Catalog Sync Data Flow"
```mermaid
graph TD
    subgraph "server/src/services/catalog-sync.ts"
    syncCatalog["syncCatalog()"] -->|"fetch()"| catalogBaseUrl["catalogBaseUrl()"]
    catalogBaseUrl --> catalogService["freellmapi.co Catalog Service"]
    catalogService -->|"Signed Payload (Ed25519)"| catalogPublicKey["catalogPublicKey()"]
    catalogPublicKey --> verifySig["crypto.verify()"]
    verifySig -->|"Valid"| versionCheck{"version > MIN_CATALOG_VERSION?"}
    versionCheck -->|"No"| discardPayload["Discard Payload"]
    versionCheck -->|"Yes"| applyCatalog["applyCatalog(db, catalog)"]
    end
    subgraph "server/src/services/model-state.ts"
    applyCatalog --> applyAllModelOverrides["applyAllModelOverrides()"]
    end
    subgraph "server/src/services/profile-models.ts"
    applyAllModelOverrides --> ensureAllModelsInProfiles["ensureAllModelsInProfiles()"]
    end
```

Sources:
- [server/src/services/catalog-sync.ts:24-55]()
- [server/src/services/catalog-sync.ts:68-75]()
- [server/src/routes/premium.ts:85-90]()

---

## Ed25519 Signature Verification

A critical security boundary of the catalog sync mechanism is Ed25519 signature verification. Every fetched catalog response is verified against a pinned Ed25519 public key (`PINNED_CATALOG_PUBKEY`) over the exact raw response bytes received from the network [server/src/services/catalog-sync.ts:29-33, 46-49](). 

Any unsigned, malformed, or cryptographically tampered response is immediately discarded. This hard guarantee ensures that a compromised CDN or Man-in-the-Middle (MITM) attacker cannot inject unauthorized models, malicious quirks, or altered rate limits into the local routing engine [server/src/services/catalog-sync.ts:30-33](). Self-hosted deployments operating their own catalog infrastructure can override the default verification key via the `CATALOG_PUBKEY` environment variable [server/src/services/catalog-sync.ts:72-75]().

Sources:
- [server/src/services/catalog-sync.ts:29-33]()
- [server/src/services/catalog-sync.ts:46-49]()
- [server/src/services/catalog-sync.ts:72-75]()

---

## Catalog Data Structure

The published catalog payload contains multiple typed sub-registries, mapped into corresponding SQLite storage tables during synchronization:

*   **`CatalogModel`**: Defines text and generative chat models with fields such as `platform`, `modelId`, `displayName`, `intelligenceRank`, `speedRank`, `sizeLabel`, `limits` (`rpm`, `rpd`, `tpm`, `tpd`), `contextWindow`, `supportsVision`, and `supportsTools` [server/src/services/catalog-sync.ts:95-108](). The `modality` property handles segregation: text models route to the chat `models` table, while `image` or `audio` modalities are routed into the dedicated `media_models` table [server/src/services/catalog-sync.ts:20-22, 109-110]().
*   **`CatalogEmbedding`**: Describes embedding models, capturing `family`, `platform`, `modelId`, `displayName`, `dimensions`, `maxInputTokens`, and `priority` [server/src/services/catalog-sync.ts:120-130]().
*   **`CatalogTranscriptionModel`**: Defines speech-to-text models containing `platform`, `modelId`, `displayName`, `priority`, `subtitleFormats`, `maxBytes`, and `requestStyle` [server/src/services/catalog-sync.ts:132-148]().
*   **`CatalogVideoModel`**: Defines video generation deployments with `platform`, `modelId`, `displayName`, `priority`, `quotaLabel`, and `providerModelId` [server/src/services/catalog-sync.ts:150-162]().
*   **`CatalogQuirk`**: Represents operational advisories or platform quirks with a `slug`, `title`, `body`, `severity` (`blocker`, `warning`, `info`), and `targets` mapping platforms to model globs [server/src/services/catalog-sync.ts:87-93]().

Dedicated top-level keys for transcription and video models ensure full backward compatibility across different binary upgrade cycles without risking unknown modalities being misparsed as chat models [server/src/services/catalog-sync.ts:170-175]().

Sources:
- [server/src/services/catalog-sync.ts:20-22]()
- [server/src/services/catalog-sync.ts:87-175]()

---

## `applyCatalog` Conflict Resolution

The `applyCatalog` function is the core write path that reconciles published catalog entries with the local SQLite database [server/src/__tests__/services/catalog-sync.test.ts:7-10](). It implements precise conflict-resolution rules:

1.  **New Models**: Models present in the fetched catalog but absent locally are inserted into the `models` table alongside an initialized `fallback_config` row [server/src/__tests__/services/catalog-sync.test.ts:103-116]().
2.  **Metadata Updates**: Existing catalog-managed models have their display names, rankings, limits, and context windows updated in place [server/src/__tests__/services/catalog-sync.test.ts:132-149]().
3.  **Local Disables**: If an administrator has manually disabled a model locally (`enabled = 0`), this local state is strictly preserved during catalog synchronization even if the remote catalog marks the model as enabled [server/src/__tests__/services/catalog-sync.test.ts:136-149]().
4.  **Upstream Disables**: Conversely, if the remote catalog explicitly disables a model due to upstream deprecation or failure, it is forced off locally regardless of prior user re-enabling [server/src/__tests__/services/catalog-sync.test.ts:151-160]().
5.  **Removed Models**: Models that have left the published catalog are pruned from the local database in a foreign-key-safe order, along with their cascading `fallback_config` records [server/src/__tests__/services/catalog-sync.test.ts:163-170]().
6.  **Custom Endpoints Immunity**: Models added via custom user endpoints (`platform = 'custom'`) are completely ignored by catalog synchronization [server/src/__tests__/services/catalog-sync.test.ts:42-51]().

Sources:
- [server/src/services/catalog-sync.ts:1-895]()
- [server/src/__tests__/services/catalog-sync.test.ts:1-170]()

---

## Quirks System

The catalog payload supports publishing structured operational advisories via the `CatalogQuirk` schema [server/src/services/catalog-sync.ts:87-93](). Quirks allow maintainers to broadcast guidance regarding upstream rate changes, unexpected output formatting anomalies, or maintenance alerts. Each quirk defines a severity level (`blocker`, `warning`, or `info`) and target selectors matching platform names and model ID globs [server/src/services/catalog-sync.ts:91-92](). During synchronization, these are upserted into the local database for dashboard observability.

Sources:
- [server/src/services/catalog-sync.ts:87-93]()

---

## Pricing Tables

Paid-equivalent market pricing per model is codified in `MODEL_PRICING` (`server/src/db/model-pricing.ts`) [server/src/db/model-pricing.ts:1-18](). This table records the baseline cost per million input and output tokens on standard paid APIs for each catalog entry [server/src/db/model-pricing.ts:3-16](). It powers the analytics dashboard's estimated savings calculator (`Est. savings`), ensuring cost-reduction metrics reflect realistic market pricing rather than treating every free token as a frontier-model equivalent [server/src/db/model-pricing.ts:3-12]().

Sources:
- [server/src/db/model-pricing.ts:1-18]()

---

## Local Overrides

Administrators can apply local configuration adjustments to catalog-managed models. These overrides are stored separately in the `model_overrides` table, persisting customizations across automated catalog sync cycles [server/src/services/catalog-sync.ts:10-17](), [server/src/__tests__/services/catalog-sync.test.ts:85-86]().

When `applyCatalog()` completes, the helper function `applyAllModelOverrides()` (`server/src/services/model-state.ts`) iterates through stored overrides and applies them to the refreshed base model records [server/src/services/catalog-sync.ts:10-17](). Custom user models do not utilize this override table since they are entirely managed by user configuration rather than remote catalogs.

Title: "Model Override Application Flow"
```mermaid
graph TD
    subgraph "server/src/services/catalog-sync.ts"
    applyCatalog["applyCatalog()"] --> isCatalogManagedModel["isCatalogManagedModel()"]
    end
    subgraph "server/src/services/model-state.ts"
    isCatalogManagedModel -->|"Yes"| upsertModelOverrides["upsertModelOverrides()"]
    upsertModelOverrides --> applyModelOverrides["applyModelOverrides()"]
    isCatalogManagedModel -->|"No"| customSkip["Skip Override Table (Custom Model)"]
    end
```

Sources:
- [server/src/services/catalog-sync.ts:10-17]()
- [server/src/services/model-state.ts:10-23]()
- [server/src/__tests__/services/catalog-sync.test.ts:85-86]()

---

# Page: Model Discovery, State & Tombstones

# Model Discovery, State & Tombstones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/src/components/keys/discover-models-dialog.tsx](client/src/components/keys/discover-models-dialog.tsx)
- [client/src/lib/model-groups.ts](client/src/lib/model-groups.ts)
- [server/src/__tests__/routes/custom-model-discovery.test.ts](server/src/__tests__/routes/custom-model-discovery.test.ts)
- [server/src/__tests__/routes/models-management.test.ts](server/src/__tests__/routes/models-management.test.ts)
- [server/src/__tests__/routes/proxy-auto-model.test.ts](server/src/__tests__/routes/proxy-auto-model.test.ts)
- [server/src/__tests__/routes/proxy-model-groups.test.ts](server/src/__tests__/routes/proxy-model-groups.test.ts)
- [server/src/__tests__/services/model-discovery.test.ts](server/src/__tests__/services/model-discovery.test.ts)
- [server/src/__tests__/services/model-groups.test.ts](server/src/__tests__/services/model-groups.test.ts)
- [server/src/__tests__/services/model-state-overrides.test.ts](server/src/__tests__/services/model-state-overrides.test.ts)
- [server/src/routes/models.ts](server/src/routes/models.ts)
- [server/src/services/model-discovery.ts](server/src/services/model-discovery.ts)
- [server/src/services/model-groups.ts](server/src/services/model-groups.ts)
- [server/src/services/model-state.ts](server/src/services/model-state.ts)

</details>



This page details how FreeLLMAPI discovers models from custom endpoints, registers them, manages runtime model states and local overrides, handles model grouping/unification, and manages retirement through tombstones. It covers the runtime discovery process, parsing tolerances, custom-model synchronization, execution status tracking (`#1100`), availability filtering (`#242`), and the override baseline reconciliation lifecycle (`#1178`).

---

## Custom Model Discovery

FreeLLMAPI supports custom OpenAI-compatible endpoints [server/src/services/model-discovery.ts:5-18](). Because upstream relays modify their available models frequently, runtime discovery queries the user's custom endpoint directly rather than relying on stale static configurations.

The discovery subsystem involves several core components implemented in `server/src/services/model-discovery.ts` and exposed via the dashboard component `DiscoverModelsDialog`:
1.  **Endpoint Fetching**: The system queries the configured `base_url` using the user's API key to retrieve the current model listing [server/src/__tests__/routes/custom-model-discovery.test.ts:105-109]() and [client/src/components/keys/discover-models-dialog.tsx:69-78]().
2.  **Tolerant Parsing (`parseModelCatalog`)**: Upstream providers vary widely in their `/v1/models` envelope structures. `parseModelCatalog` accepts bare arrays, nested structures (`data`, `models`, `result`, `results`, `items`), and numerous ID aliases (`id`, `name`, `model`, `model_id`, `modelId`, `slug`) [server/src/services/model-discovery.ts:67-71,108-121](). It extracts attributes including `ownedBy`, `contextWindow`, `priceNote`, `isFree`, `vision`, and non-chat `kind` tags [server/src/services/model-discovery.ts:33-51,71-92]().
3.  **Payload Guards**: To prevent denial-of-service vectors via malformed responses, `MAX_CATALOG_BYTES` caps the body size read (`2MB`), and `MAX_DISCOVERED_MODELS` caps the number of parsed items (`500`) [server/src/services/model-discovery.ts:22-25](). Invalid or overly long IDs (`MAX_MODEL_ID_LENGTH = 256`) are dropped [server/src/services/model-discovery.ts:27-28]().
4.  **Error Handling (`ModelDiscoveryError`)**: Upstream HTTP status codes are preserved using `ModelDiscoveryError`, ensuring that a relay authentication failure (`401`) or network error maintains accurate status propagation [server/src/services/model-discovery.ts:56-63]().

```mermaid
graph TD
    UI["DiscoverModelsDialog<br/>client/src/components/keys/discover-models-dialog.tsx"] -->|"POST /api/keys/custom/discover-models"| Route["modelsRouter<br/>server/src/routes/models.ts"]
    Route --> Disc["parseModelCatalog<br/>server/src/services/model-discovery.ts"]
    Disc --> Fetch["readCappedBody<br/>server/src/services/model-discovery.ts"]
    Fetch --> Resp["DiscoveredModel[]"]

    style UI fill:none,stroke:#000,stroke-width:1px
    style Route fill:none,stroke:#000,stroke-width:1px
    style Disc fill:none,stroke:#000,stroke-width:1px
    style Fetch fill:none,stroke:#000,stroke-width:1px
    style Resp fill:none,stroke:#000,stroke-width:1px
```

Sources:
- `server/src/services/model-discovery.ts:5-139`
- `client/src/components/keys/discover-models-dialog.tsx:15-78`
- `server/src/__tests__/routes/custom-model-discovery.test.ts:105-109`

---

## Custom Model Synchronization and Registration

Custom models can be added manually through the dashboard [client/src/components/keys/discover-models-dialog.tsx:49-59]() or declared via declarative configuration files.

### Manual & Interactive Registration
The dashboard component `DiscoverModelsDialog` invokes `apiFetch` on `/api/keys/custom/discover-models` to render an interactive checklist of discovered models, clearly distinguishing between already-registered items and newly discovered candidates [client/src/components/keys/discover-models-dialog.tsx:69-90,156-168](). Selected models are registered via `POST /api/keys/custom`, associating them with the appropriate `endpoint_scope` [server/src/routes/models.ts:119-130]().

### Endpoint Scoping & Conflict Resolution
When creating custom models [server/src/routes/models.ts:104-143](), the backend verifies that the model belongs to a valid custom endpoint key (`endpointScopeOfKey`) [server/src/routes/models.ts:121-122](). Existing conflicts are rejected with a `409 Conflict` status if the model already exists under the same platform and endpoint scope [server/src/routes/models.ts:136-143]().

Sources:
- `server/src/routes/models.ts:104-143`
- `client/src/components/keys/discover-models-dialog.tsx:49-99`

---

## Model State, Overrides and Tombstones

Model attributes retrieved from catalogs or custom endpoints can be locally modified, grouped, and protected by lifecycle tombstones.

### Model Overrides & Baselines (`model-state.ts`)
Operators can patch metadata (such as `displayName`, intelligence/speed ranks, context windows, and capability flags) via `PATCH /api/models/:id` [server/src/routes/models.ts:34-68](). 
-   **`ModelOverridePatch`**: Defines mutable fields that override upstream catalog defaults [server/src/services/model-state.ts:6-20]().
-   **Baselines (`CATALOG_BASELINE_KEY`)**: When a catalog update occurs, `refreshModelOverrideBaselines` recalculates pre-override baselines [server/src/services/model-state.ts:27-32,119-132](). If a user-asserted override matches the newly published catalog baseline, the override is automatically pruned (`#1178`), restoring catalog parity and clearing override badges [server/src/__tests__/services/model-state-overrides.test.ts:34-41]() and [server/src/__tests__/routes/models-management.test.ts:125-152]().
-   **`overriddenFieldNames`**: Parses the stored JSON overrides blob to identify precisely which fields diverge from baseline norms for dashboard indicators [server/src/services/model-state.ts:140-143]().

```mermaid
graph TD
    Patch["PATCH /api/models/:id<br/>server/src/routes/models.ts"] --> Upsert["upsertModelOverrides<br/>server/src/services/model-state.ts"]
    Upsert --> Store["model_overrides table"]
    Store --> Refresh["refreshModelOverrideBaselines<br/>server/src/services/model-state.ts"]
    Refresh --> Check{"Matches Catalog Baseline?"}
    Check -- Yes --> Prune["Prune Override Field (#1178)"]
    Check -- No --> Retain["Retain Custom Override"]

    style Patch fill:none,stroke:#000,stroke-width:1px
    style Upsert fill:none,stroke:#000,stroke-width:1px
    style Store fill:none,stroke:#000,stroke-width:1px
    style Refresh fill:none,stroke:#000,stroke-width:1px
    style Check fill:none,stroke:#000,stroke-width:1px
    style Prune fill:none,stroke:#000,stroke-width:1px
    style Retain fill:none,stroke:#000,stroke-width:1px
```

Sources:
- `server/src/services/model-state.ts:6-143`
- `server/src/routes/models.ts:34-68`
- `server/src/__tests__/services/model-state-overrides.test.ts:1-58`
- `server/src/__tests__/routes/models-management.test.ts:125-152`

---

## Model Grouping, Unification & Execution Status

### Model Unification (`model-groups.ts`)
To present a clean API surface, the routing engine groups provider-specific model rows sharing the same logical identity into a single canonical entry [server/src/services/model-groups.ts:1-14](). 
-   **`stripProviderSuffix` & `normalizeGroupKey`**: Remove trailing parenthetical provider tags (e.g., `(Groq)`) and normalize whitespace and casing so equivalent models across different providers coalesce under one canonical group [server/src/services/model-groups.ts:120-143]().
-   **`slugifyGroupLabel`**: Generates stable, human-friendly slugs advertised on `/v1/models` [server/src/services/model-groups.ts:145-153]().

```mermaid
graph TD
    RawModels["models table<br/>(platform, model_id, display_name)"] --> Grouping["groupRows<br/>server/src/services/model-groups.ts"]
    Grouping --> StripSuffix["stripProviderSuffix<br/>server/src/services/model-groups.ts"]
    StripSuffix --> NormalizeKey["normalizeGroupKey<br/>server/src/services/model-groups.ts"]
    NormalizeKey --> Slugify["slugifyGroupLabel<br/>server/src/services/model-groups.ts"]
    Slugify --> ModelGroups["ModelGroup[]<br/>(groupKey, canonicalId, groupLabel, members)"]

    style RawModels fill:none,stroke:#000,stroke-width:1px
    style Grouping fill:none,stroke:#000,stroke-width:1px
    style StripSuffix fill:none,stroke:#000,stroke-width:1px
    style NormalizeKey fill:none,stroke:#000,stroke-width:1px
    style Slugify fill:none,stroke:#000,stroke-width:1px
    style ModelGroups fill:none,stroke:#000,stroke-width:1px
```

Sources:
- `server/src/services/model-groups.ts:1-153`

### Execution Status & Tombstones
-   **Availability & Execution Status (`#242`, `#1100`)**: Models exposed on `/v1/models` are tagged with an `execution_status` (`ready`, `needsKey`, or `exhausted`), reflecting real-time key availability and cooldown ledger states [server/src/__tests__/routes/proxy-auto-model.test.ts:96-150](). Query parameters like `?available=true` and `?execution_status=ready` allow calling agents to filter models dynamically [server/src/__tests__/routes/proxy-auto-model.test.ts:116-150]().
-   **Tombstones**: When an operator deletes a custom model or endpoint, a tombstone is recorded (`recordCustomModelTombstone` / `recordCatalogModelTombstone`) to prevent automatic synchronization services from inadvertently re-adding retired items [server/src/routes/models.ts:11-19](). Explicit manual re-creation clears the tombstone [server/src/routes/models.ts:149-153]().

Sources:
- `server/src/routes/models.ts:1-26`
- `server/src/__tests__/routes/proxy-auto-model.test.ts:96-150`

---

# Page: Infrastructure & CI/CD

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/contributing-check.mjs](.claude/hooks/contributing-check.mjs)
- [.claude/hooks/contributing-check.test.mjs](.claude/hooks/contributing-check.test.mjs)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-release.yml](.github/workflows/cli-release.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cli/LICENSE](cli/LICENSE)
- [scripts/dev-bootstrap.ps1](scripts/dev-bootstrap.ps1)
- [scripts/dev-bootstrap.sh](scripts/dev-bootstrap.sh)
- [scripts/dev-bootstrap.test.mjs](scripts/dev-bootstrap.test.mjs)

</details>



This page provides an overview of the FreeLLMAPI infrastructure, covering Docker containerization, multi-architecture GitHub Actions CI/CD pipelines, release workflows, environment bootstrapping, and contribution standards [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89](), [/.github/workflows/docker.yml:1-137](). FreeLLMAPI is designed as a local-first application emphasizing low-latency SQLite storage, multi-architecture support (`linux/amd64` and `linux/arm64`), and automated delivery.

For detailed information, refer to the child pages:
- [Docker & Container Deployment](#8.1) — Multi-stage Dockerfile, multi-arch CI pipeline, docker-compose configuration, healthcheck endpoint, volume persistence, and ENCRYPTION_KEY lifecycle / key rotation script.
- [Testing Infrastructure](#8.2) — Test organization across server/client/cli/desktop, integration vs unit tests, test helpers, key patterns (idempotency, stream integrity, fallback convergence, module purity), and how to run the suite.
- [Documentation Site, Examples & Repo Tooling](#8.3) — The docs/ tree (architecture, api, env, providers, fallback, logs, testing, install guides) and its zh-CN mirror, the docs landing page and install.sh, examples/fetch-relay-worker, scripts/dev-bootstrap, repo-assets, and .claude contributing hooks.

---

## System Infrastructure & Runtime Flow

The infrastructure manages configuration generation, containerization, native dependency compilation (`better-sqlite3` via `node-gyp`), and automated lifecycle hooks [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89](), [/.github/workflows/docker.yml:1-137]().

**Build and Runtime Configuration Flow**
```mermaid
graph TD
  subgraph "Environment_&_Config"
    devBootstrapSh["scripts/dev-bootstrap.sh"] -- "generates" --> envFile[".env"]
    devBootstrapPs1["scripts/dev-bootstrap.ps1"] -- "generates" --> envFile
    envFile -- "defines" --> encKey["ENCRYPTION_KEY"]
    encKey -- "secures" --> sqliteDb["SQLite_DB"]
    pkgJson["package.json"] -- "defines" --> engines["engines"]
  end

  subgraph "Process_Lifecycle"
    dockerfile["Dockerfile"] -- "entrypoint" --> dockerEntrypoint["docker-entrypoint.sh"]
    dockerEntrypoint -- "starts" --> indexJs["index.js"]
    dockerfile -- "checks" --> healthcheck["HEALTHCHECK"]
    healthcheck -- "pings" --> pingRoute["/api/ping"]
  end

  subgraph "Storage"
    sqliteDb -- "mounted to" --> dataDir["/app/server/data"]
    betterSqlite["better-sqlite3"] -- "native build" --> nodeGyp["node-gyp"]
  end

  pkgJson -- "scripts" --> buildArtifacts["Build_Artifacts"]
  dockerfile -- "multi-stage build" --> dockerImage["Docker_Image"]
```
Sources: [/Dockerfile:1-86](), [/docker-entrypoint.sh:1-51](), [/.github/workflows/docker.yml:1-137](), [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89]().

---

## Environment Configuration & Deployment

FreeLLMAPI relies on environment variables for core configuration, most notably `ENCRYPTION_KEY`, which secures provider API keys at rest. Local environments can be bootstrapped via cross-platform shell scripts that verify Node.js and npm versions, install dependencies idempotently, and generate missing `.env` files [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89]().

- **Multi-Runtime Support**: The codebase supports Docker containers [/Dockerfile:1-86](), desktop Electron apps, and bare-metal Node.js engines `>=20.18.0 <25.0.0` [/.github/workflows/ci.yml:16-19]().
- **Health Monitoring**: Docker deployments use a built-in health check script querying `/api/ping` [/Dockerfile:83-84]().
- **Volume Persistence**: SQLite state is persisted via named volumes mapped to `/app/server/data` [/Dockerfile:55-55](), with entrypoint permission handling for unprivileged execution [/docker-entrypoint.sh:32-49]().

For detailed deployment guides, volume management, and key rotation scripts, see [Docker & Container Deployment](#8.1).

Sources: [/Dockerfile:1-86](), [/docker-entrypoint.sh:1-51](), [/.github/workflows/ci.yml:10-20](), [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89]().

---

## Multi-Arch CI/CD Pipeline

The project utilizes native GitHub Actions runners to build and publish container images and CLI packages efficiently without QEMU emulation overhead [/.github/workflows/docker.yml:17-21]().

- **Multi-Arch Docker Build**: Builds natively for `linux/amd64` and `linux/arm64` using `ubuntu-24.04` and `ubuntu-24.04-arm` runners [/.github/workflows/docker.yml:23-33]().
- **Manifest Merging**: A dedicated `merge` job stitches architecture-specific digests into a single manifest pushed to the GitHub Container Registry (`ghcr.io`) [/.github/workflows/docker.yml:88-134]().
- **CLI Publishing**: The `cli-release.yml` workflow publishes the `freellmapi` package to npm using OIDC trusted publishing and provenance generation [/.github/workflows/cli-release.yml:1-116]().
- **Continuous Integration**: The `ci.yml` workflow runs migration round-trip tests, the complete test suite across matrix Node versions (`20` and `22`), code linting, and workspace compilation [/.github/workflows/ci.yml:10-49]().

For detailed pipeline configurations, see [Docker & Container Deployment](#8.1).

Sources: [/.github/workflows/docker.yml:1-137](), [/.github/workflows/cli-release.yml:1-116](), [/.github/workflows/ci.yml:1-49]().

---

## Development & Contributing Guidelines

Contributions are governed by strict verification loops, schema migration policies, and automated developer tooling.

| Component | Responsibility | Key Command |
| :--- | :--- | :--- |
| **Bootstrap** | Sets up `.env` and checks `node_modules` against `package-lock.json`. | `./scripts/dev-bootstrap.sh` [scripts/dev-bootstrap.sh:61-65]() |
| **Migrations** | Manages incremental schema changes in `server/src/db/migrations/`. | `npm run test:migrations` [/.github/workflows/ci.yml:31-32]() |
| **Testing** | Executes test suites for server, CLI, and client workspaces. | `npm test` [/.github/workflows/ci.yml:38-41]() |
| **Linting** | Enforces style guidelines across workspaces. | `npm run lint` [/.github/workflows/ci.yml:45-46]() |

Sources: [/.github/workflows/ci.yml:31-48](), [CONTRIBUTING.md:8-13]().

- **Schema Integrity**: Database migrations must use discrete files under `server/src/db/migrations/`. Previously applied migrations must never be modified [CONTRIBUTING.md:34-36]().
- **Commit Guardrails**: The repository includes optional Claude Code hooks that read `CONTRIBUTING.md` to remind agents of contribution rules before `git commit` or `git push` [CONTRIBUTING.md:56-58](), [/.claude/hooks/contributing-check.mjs:1-292]().

For comprehensive testing patterns and helper documentation, see [Testing Infrastructure](#8.2). For documentation site structure and repo tooling, see [Documentation Site, Examples & Repo Tooling](#8.3).

Sources: [/.github/workflows/ci.yml:1-49](), [/.github/workflows/docker.yml:1-137](), [CONTRIBUTING.md:1-117](), [/.claude/hooks/contributing-check.mjs:1-292]().

---

## Code-to-Infrastructure Mapping

This diagram maps infrastructure subsystem components to their implementing files and scripts in the repository, bridging natural language concepts to concrete code entities.

**Infrastructure Mapping**
```mermaid
graph LR
  subgraph "CI/CD_Workflows"
    githubActions["GitHub_Actions"] -- "runs" --> ciYml[".github/workflows/ci.yml"]
    githubActions -- "builds" --> dockerYml[".github/workflows/docker.yml"]
    githubActions -- "publishes" --> cliReleaseYml[".github/workflows/cli-release.yml"]
    dependabot[".github/dependabot.yml"] -- "updates" --> githubActions
  end

  subgraph "Container_Runtime"
    dockerEngine["Docker_Engine"] -- "parses" --> dockerfile["Dockerfile"]
    dockerCompose["Docker_Compose"] -- "configures" --> dockerComposeYml["docker-compose.yml"]
    healthcheck["HEALTHCHECK"] -- "probes" --> pingRoute["/api/ping"]
  end

  subgraph "Local_Tooling"
    devBootstrapSh["scripts/dev-bootstrap.sh"] -- "bootstraps" --> envFile[".env"]
    devBootstrapPs1["scripts/dev-bootstrap.ps1"] -- "bootstraps" --> envFile
    contributingMd["CONTRIBUTING.md"] -- "defines rules for" --> claudeHook[".claude/hooks/contributing-check.mjs"]
    claudeHook -- "validates" --> gitCommands["git commit/push"]
  end

  dockerfile -- "pushes_to" --> ghcr["ghcr.io"]
  cliPkg["cli/package.json"] -- "publishes_to" --> npmjs["npmjs.com"]
```
Sources: [/.github/workflows/docker.yml:14-15](), [/.github/workflows/ci.yml:1-38](), [/.github/workflows/cli-release.yml:1-116](), [/Dockerfile:83-84](), [scripts/dev-bootstrap.sh:1-79](), [scripts/dev-bootstrap.ps1:1-89](), [CONTRIBUTING.md:1-117](), [/.claude/hooks/contributing-check.mjs:1-292](), [/.github/dependabot.yml:1-8]().

---

# Page: Docker & Container Deployment

# Docker & Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cli-release.yml](.github/workflows/cli-release.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [cli/LICENSE](cli/LICENSE)
- [client/src/components/settings-dialog.tsx](client/src/components/settings-dialog.tsx)
- [desktop/src/__tests__/window-chrome.test.ts](desktop/src/__tests__/window-chrome.test.ts)
- [desktop/src/window-chrome.ts](desktop/src/window-chrome.ts)
- [desktop/src/window.ts](desktop/src/window.ts)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/README.md](docs/README.md)
- [docs/api.md](docs/api.md)
- [docs/install.md](docs/install.md)
- [server/src/__tests__/lib/app-version.test.ts](server/src/__tests__/lib/app-version.test.ts)
- [server/src/__tests__/routes/fallback-detail-header.test.ts](server/src/__tests__/routes/fallback-detail-header.test.ts)

</details>



This page details the containerization strategy for FreeLLMAPI, covering the multi-stage build process, native multi-architecture CI/CD pipelines, container entrypoint permission handling, Docker Compose configurations, and the lifecycle/rotation of sensitive cryptographic keys within a containerized environment.

---

## Multi-Stage Dockerfile

The `Dockerfile` utilizes a multi-stage build pattern to minimize the final image size while providing the necessary build-time compilation dependencies for native Node.js modules.

### Build Stages
1. **`deps` stage**: Based on `node:20-bookworm-slim` [Dockerfile:3-5](). It installs `python3`, `make`, and `g++` [Dockerfile:12-14](). These are required by `node-gyp` to compile `better-sqlite3` from source, particularly for architectures like `linux/arm64` where prebuilt binaries may not be available [Dockerfile:8-11]().
2. **`build` stage**: Copies the entire source tree and executes `npm run build` followed by `npm prune --omit=dev` to strip out development dependencies before assembling the runtime artifact [Dockerfile:24-30]().
3. **`runtime` stage**: The final production image. It only contains the compiled distribution assets, the pruned `node_modules`, and workspace metadata files [Dockerfile:32-53](). Crucially, it copies `server/node_modules` to ensure nested dependencies like `undici` (the HTTP dispatcher used for upstream proxying) are available, preventing silent request failures [Dockerfile:41-45](). It also copies `desktop/package.json` so the runtime dashboard can display the active release version [Dockerfile:48-51]().

### Data Persistence and Health
The container exposes port `3001` [Dockerfile:73](). A data directory is created at `/app/server/data` and initialized with permissions for the `node` user [Dockerfile:55](). Note that `VOLUME` is deliberately omitted from the `Dockerfile` to prevent anonymous volume sprawl on PaaS runtimes; persistence is expected to be managed via `docker-compose.yml` or explicit orchestration mounts [Dockerfile:75-81]().

A native container `HEALTHCHECK` runs `node -e` to perform a `fetch` against the `/api/ping` endpoint on the active port [Dockerfile:83-84](). If the Express server fails to respond within the configured interval, the container status transitions to unhealthy.

### Container Filesystem & Runtime Architecture
The diagram below maps container filesystem paths and process execution to underlying code entities.

**Container Filesystem and Execution Mapping**
```mermaid
graph TD
    subgraph "HostEnvironment"
        ENV_FILE[".env"] -->|"InjectedVars"| PROC_ENV["Process.env"]
        VOL_DIR["freellmapi-data"] -->|"VolumeMount"| DATA_PATH["/app/server/data"]
    end

    subgraph "DockerRuntimeContainer"
        PROC_ENV --> APP_SRV["Node.js Server Process index.js"]
        DATA_PATH --> DB_FILE["SQLite Database freeapi.db"]
        
        subgraph "AppRootApp"
            DIST_SRV["server/dist/index.js"]
            DIST_CLI["client/dist"]
            MOD_ROOT["node_modules"]
            MOD_SRV["server/node_modules"]
            DESK_PKG["desktop/package.json"]
        end
        
        ENTRY["docker-entrypoint.sh"] -->|"setpriv drop to node"| APP_SRV
        APP_SRV --> DIST_SRV
        APP_SRV --> DIST_CLI
        DIST_SRV --> DB_FILE
        DIST_SRV --> MOD_ROOT
        DIST_SRV --> MOD_SRV
        DIST_SRV --> DESK_PKG
    end
```
Sources: [Dockerfile:1-86](), [docker-entrypoint.sh:1-51](), [docker-compose.yml:1-39]()

---

## Runtime Entrypoint & Volume Permissions

The `docker-entrypoint.sh` script manages permission normalization for persistent volume mounts [docker-entrypoint.sh:1-51](). On PaaS platforms like Railway or Render, persistent volumes are frequently mounted with root ownership, while the container process runs as the unprivileged `node` user [docker-entrypoint.sh:4-5]().

### Permission Normalization (`ensure_owned`)
The entrypoint executes `ensure_owned()` to inspect and recursively `chown` target directories (`/app/server/data`, `FREEAPI_DB_PATH`, and `FREEAPI_DB_BACKUP_PATH`) if they are not already owned by the `node` user UID/GID [docker-entrypoint.sh:12-44](). 

To optimize boot time, it checks `stat -c %u` to skip the recursive walk if the tree is already owned by the correct user [docker-entrypoint.sh:22-25](). It operates on a best-effort basis (ignoring failures under restricted capability drops or CIFS/NFS mounts) and finally uses `setpriv` to drop root privileges while keeping Node.js as PID 1 for proper signal propagation [docker-entrypoint.sh:9-11, 46-48]().

Sources: [docker-entrypoint.sh:1-51](), [Dockerfile:67-71]()

---

## Docker Compose Configuration

The `docker-compose.yml` configuration standardizes local or self-hosted multi-container orchestration.

### Key Configuration Elements
*   **Port Binding**: Binds by default to `127.0.0.1:${PORT:-3001}` to prevent accidental public internet exposure, since FreeLLMAPI is a single-user gateway [docker-compose.yml:12-15]().
*   **Host Resolution**: Configures `extra_hosts` with `"host.docker.internal:host-gateway"` to allow outbound proxy configurations inside the container (e.g., `PROXY_URL=http://host.docker.internal:7890`) to reach local host services on Linux platforms where Docker Desktop integration is absent [docker-compose.yml:18-23]().
*   **Named Volume**: Mounts the `freellmapi-data` volume to `/app/server/data` for SQLite WAL state persistence [docker-compose.yml:16-17, 38-39]().
*   **Healthcheck**: The `healthcheck` configuration in `docker-compose.yml` mirrors the `HEALTHCHECK` instruction in the `Dockerfile`, ensuring consistent health monitoring across different deployment methods [docker-compose.yml:25-36]().

Sources: [docker-compose.yml:1-39]()

---

## Multi-Arch CI Pipeline

The project uses GitHub Actions to build and push container images for both `linux/amd64` and `linux/arm64` architectures [.github/workflows/docker.yml:23-33]().

### Native Runner Strategy
To circumvent the significant performance penalties of QEMU emulation (which previously caused ARM64 builds via `node-gyp` compilation of `better-sqlite3` to take ~20 minutes), the workflow targets native runner pools: `ubuntu-24.04` for AMD64 and `ubuntu-24.04-arm` for ARM64 [.github/workflows/docker.yml:17-33](). This reduces native build times to approximately 3 minutes per architecture.

### Build and Manifest Merging Workflow
1.  **Parallel Native Build**: Each platform runner builds its image and pushes it to GHCR by **digest** rather than a shared tag [.github/workflows/docker.yml:58-70]().
2.  **Digest Artifact Upload**: Unique digests are uploaded as temporary workflow artifacts [.github/workflows/docker.yml:72-87]().
3.  **Manifest Stitching**: A subsequent `merge` job downloads all platform digests and uses `docker buildx imagetools create` to generate a unified multi-arch manifest list [.github/workflows/docker.yml:88-134]().
4.  **Tagging Rules**: The `latest` tag is strictly restricted to stable semantic release tags (excluding pre-releases and main branch pushes) so that downstream consumers pulling `latest` are guaranteed stable code [.github/workflows/docker.yml:119-127]().

Sources: [.github/workflows/docker.yml:1-137]()

---

## ENCRYPTION_KEY Lifecycle and Rotation

The `ENCRYPTION_KEY` environment variable protects sensitive database records, including provider API keys, custom endpoint configurations, client profile credentials, and Fetch Relay tokens, using `aes-256-gcm` encryption.

### Key Rotation Tooling (`rotate-encryption-key.ts`)
Because AES-256-GCM is authenticated, directly swapping out the `ENCRYPTION_KEY` renders existing ciphertexts unreadable. The `rotate-encryption-key` script safely walks stored rows, decrypts them with an old key, and re-encrypts them under a new key in a single atomic transaction.

### Key Functions and Data Flow
*   `encrypt`: Generates a 16-byte random IV, creates a cipher via `crypto.createCipheriv`, and returns ciphertext, IV hex, and auth tag hex.
*   `decrypt`: Opens authenticated ciphertexts matching the application's cryptographic parameters.
*   `rotateSecrets`: Prepares the migration payload by validating decryption across `api_keys`, `client_profiles`, and JSON blobs stored in `settings` without mutating the database prematurely.
*   `applyRotation`: Commits the re-encrypted secrets inside an atomic database transaction.

**Key Rotation Execution Flow**
```mermaid
graph TD
    subgraph "CLIExecutionSpace"
        CLI_RUN["rotate-encryption-key.ts"] -->|"oldKey / newKey"| ROTATE_FN["rotateSecrets()"]
    end

    subgraph "DatabaseOperations"
        ROTATE_FN -->|QueryTables| FETCH_ROWS["Read api_keys, client_profiles, settings"]
        FETCH_ROWS --> DECRYPT_CALL["decryptWith()"]
        DECRYPT_CALL -->|PlaintextVerified| ENCRYPT_CALL["encryptWith()"]
        ENCRYPT_CALL --> APPLY_FN["applyRotation() / Transaction"]
        APPLY_FN -->|CommitRowUpdates| SQLITE_DB["SQLiteDatabase freeapi.db"]
    end
```
Sources: [server/src/__tests__/routes/fallback-detail-header.test.ts:27-28, 124-125, 170-171]() (indirectly, as `ENCRYPTION_KEY` is set for tests), [server/src/lib/crypto.js]() (not provided in full, but implied by usage)

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [server/package.json](server/package.json)
- [server/src/__tests__/integration/full-flow.test.ts](server/src/__tests__/integration/full-flow.test.ts)
- [server/src/__tests__/lib/content.test.ts](server/src/__tests__/lib/content.test.ts)
- [server/src/__tests__/routes/auth.test.ts](server/src/__tests__/routes/auth.test.ts)
- [server/src/__tests__/routes/proxy-array-content.test.ts](server/src/__tests__/routes/proxy-array-content.test.ts)
- [server/src/__tests__/routes/proxy-auth-cors.test.ts](server/src/__tests__/routes/proxy-auth-cors.test.ts)
- [server/src/__tests__/routes/proxy-rate-limit.test.ts](server/src/__tests__/routes/proxy-rate-limit.test.ts)
- [server/src/__tests__/routes/proxy-stream-integrity.test.ts](server/src/__tests__/routes/proxy-stream-integrity.test.ts)
- [server/src/__tests__/routes/proxy-tools.test.ts](server/src/__tests__/routes/proxy-tools.test.ts)
- [server/src/__tests__/routes/proxy-vision.test.ts](server/src/__tests__/routes/proxy-vision.test.ts)
- [server/src/lib/content.ts](server/src/lib/content.ts)

</details>



The testing infrastructure in FreeLLMAPI ensures the correctness and reliability of a local-first aggregator managing upstream provider failovers, complex routing strategies, database migrations, and sensitive credential encryption. Powered by **Vitest**, the test suite separates unit logic from full integration flows across the monorepo workspaces (`server`, `client`, `cli`) [package-lock.json:8-12]().

---

## Test Organization & Execution

The monorepo distributes tests across its workspaces, orchestrated by root scripts in `package.json` [package-lock.json:8-12]() and configured via `server/vitest.config.ts` (not provided in content).

| Workspace / Path | Scope | Key Focus |
| :--- | :--- | :--- |
| **Server Unit Tests** | `server/src/__tests__/lib/` | Pure functions, content sanitization, prompt compression, module purity guards [server/src/__tests__/lib/content.test.ts:1-5]() |
| **Server Service Tests** | `server/src/__tests__/services/` | Rate limiter concurrency, leasing, compression fidelity gates (not provided in content) |
| **Server Route Tests** | `server/src/__tests__/routes/` | Protocol compatibility (`/v1/*`, `/v1/messages`), tool-calling, stream integrity, auth gates [server/src/__tests__/routes/proxy-stream-integrity.test.ts:8-11](), [server/src/__tests__/routes/proxy-tools.test.ts:35-43]() |
| **Integration Suite** | `server/src/__tests__/integration/` | End-to-end request lifecycle, catalog seeding, and database persistence [server/src/__tests__/integration/full-flow.test.ts:34-48]() |
| **Dev Scripts & CLI** | `scripts/` & CLI workspace | Shell bootstrapper validation and CLI command diffs [package-lock.json:14-15]() |

### Running the Suite
* `npm test`: Runs the bootstrap check, contributing hooks, server tests, CLI tests, and client tests [server/package.json:10]().
* `npm run test:migrations`: Executes server database migration integrity verification [server/package.json:13]().
* `npm run test:coverage`: Generates a test coverage report [server/package.json:12]().

Sources: [package-lock.json:8-12](), [server/package.json:10-13]()

---

## Unit vs. Integration Tests

The test suite draws a clear line between **unit tests**, which isolate pure data transformations and business rules, and **integration tests**, which spin up ephemeral Express instances (`app.listen(0)`) backed by SQLite in-memory databases (`initDb(':memory:')`) [server/src/__tests__/routes/proxy-stream-integrity.test.ts:13-31]().

*   **Unit Tests**: Exercises helpers like `contentToString()`, `flattenMessageContent()`, and `messageHasImage()` without mocking HTTP or database state [server/src/__tests__/lib/content.test.ts:5-45]().
*   **Integration Tests**: Instantiates `createApp()`, mints dashboard tokens via `mintDashboardToken()`, seeds model catalogs, and intercepts upstream HTTP calls using `vi.spyOn(global, 'fetch')` or `mockUpstream()` [server/src/__tests__/routes/proxy-stream-integrity.test.ts:50-70](), [server/src/__tests__/integration/full-flow.test.ts:37-46]().

Sources: [server/src/__tests__/routes/proxy-stream-integrity.test.ts:13-70](), [server/src/__tests__/lib/content.test.ts:1-10]()

---

## Test Helpers & Mocking Patterns

Tests leverage centralized utility functions to replicate authentication, server binding, and provider response mocking without duplicating boilerplate:

*   **Authentication Helpers**: Mints valid JWT tokens for gated `/api/*` endpoints [server/src/__tests__/routes/proxy-stream-integrity.test.ts:6-80](), while `getUnifiedApiKey()` generates valid keys for `/v1/*` proxy routing [server/src/__tests__/routes/proxy-stream-integrity.test.ts:21-21]().
*   **Ephemeral Server Request Wrapper**: Integration tests instantiate an Express listener on a random port (`127.0.0.1:0`), execute `fetch()`, and tear down the server in a single helper [server/src/__tests__/routes/proxy-stream-integrity.test.ts:13-31]().
*   **Upstream Stream Mocking (`mockUpstream`)**: Intercepts provider HTTP fetches sequentially, feeding crafted SSE bodies and status codes to test failover behaviors before or after headers are sent [server/src/__tests__/routes/proxy-stream-integrity.test.ts:50-70]().

### Diagram: Request Flow and Helper Integration

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1[""Dashboard API Auth""]
        N2[""Proxy Client Call""]
        N3[""Upstream Stream Scripting""]
    end

    subgraph "CodeEntitySpace"
        H1["mintDashboardToken()"]
        H2["getUnifiedApiKey()"]
        H3["mockUpstream(script)"]
        AP["app.listen(0)"]
        FS["vi.spyOn(global, 'fetch')"]
        RE["fetch(url, options)"]

        N1 --> H1
        N2 --> H2
        N3 --> H3
        
        H1 --> AP
        H2 --> AP
        H3 --> FS
        
        AP --> RE
        FS --> RE
    end

    subgraph "TestVerification"
        T1["proxy-stream-integrity.test.ts"]
        T2["proxy-tools.test.ts"]
        T3["full-flow.test.ts"]

        RE --> T1
        RE --> T2
        RE --> T3
    end
```
Sources: [server/src/__tests__/routes/proxy-stream-integrity.test.ts:13-80](), [server/src/__tests__/routes/proxy-tools.test.ts:10-29](), [server/src/__tests__/integration/full-flow.test.ts:9-28]()

---

## Key Test Patterns & Architectural Invariants

### 1. Stream Turn-Integrity & Finish Synthesis (`proxy-stream-integrity.test.ts`)
Exercises upstream SSE bodies through mocked fetch to ensure agent-usable turns rather than transport bytes. Validates in-band error failovers (e.g., Groq `tool_use_failed` error frames) and synthesizes missing `finish_reason` tool calls and IDs for streams ending without terminal markers [server/src/__tests__/routes/proxy-stream-integrity.test.ts:8-139]().

### 2. Tool-Calling & Multimodal Array Envelope Support (`proxy-tools.test.ts`, `proxy-array-content.test.ts`)
Validates that tool calls, `tool_choice`, follow-up tool-message turns, and reasoning content (`reasoning_content`) round-trip correctly [server/src/__tests__/routes/proxy-tools.test.ts:64-190](). Multimodal test suites assert that array-shaped content blocks (such as those from `opencode` or `continue.dev`) are safely normalized or filtered [server/src/__tests__/routes/proxy-array-content.test.ts:61-134]().

### 3. Vision-Aware Routing (`proxy-vision.test.ts`)
Tests ensure that requests containing image content are correctly routed only to models flagged with `supports_vision: true`. It verifies that if no vision-capable models are enabled, such requests are rejected with a specific `422 no_vision_model` error, rather than attempting to route to text-only models [server/src/__tests__/routes/proxy-vision.test.ts:32-75]().

### 4. Content Normalization & Validation (`content.test.ts`)
Tests string extraction, image detection (`messageHasImage()`, `stripImagesFromMessages()`), and outbound schema sanitation (`sanitizeResponse()`, `normalizeOutboundContent()`) to guarantee compatibility across diverse upstream clients [server/src/__tests__/lib/content.test.ts:5-166]().

### Diagram: Invariant Enforcement and Verification Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L1[""Stream Turn Integrity""]
        L2[""Tool Calling and Tool Messages""]
        L3[""Vision-Aware Routing""]
    end

    subgraph "CodeEntitySpace"
        P1["mockUpstream(script)"]
        P2["request(app, 'POST', '/v1/chat/completions')"]
        P3["post(app, '/v1/chat/completions', IMAGE_MESSAGE, key)"]
        
        L1 --> P1
        L2 --> P2
        L3 --> P3
        
        T1["proxy-stream-integrity.test.ts"]
        T2["proxy-tools.test.ts"]
        T3["proxy-vision.test.ts"]

        P1 --> T1
        P2 --> T2
        P3 --> T3
    end

    subgraph "AssertionTargets"
        A1["asserts failover on in-band error frames"]
        A2["asserts tool_calls and reasoning round-trip"]
        A3["asserts correct routing/rejection for image requests"]

        T1 --> A1
        T2 --> A2
        T3 --> A3
    end
```
Sources: [server/src/__tests__/routes/proxy-stream-integrity.test.ts:101-139](), [server/src/__tests__/routes/proxy-tools.test.ts:64-188](), [server/src/__tests__/routes/proxy-vision.test.ts:32-75]()

Sources: [server/src/__tests__/routes/proxy-stream-integrity.test.ts:1-139](), [server/src/__tests__/routes/proxy-tools.test.ts:1-195](), [server/src/__tests__/routes/proxy-array-content.test.ts:1-178](), [server/src/__tests__/routes/proxy-vision.test.ts:1-96](), [server/src/__tests__/lib/content.test.ts:1-166]()

---

# Page: Documentation Site, Examples & Repo Tooling

# Documentation Site, Examples & Repo Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/contributing-check.mjs](.claude/hooks/contributing-check.mjs)
- [.claude/hooks/contributing-check.test.mjs](.claude/hooks/contributing-check.test.mjs)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.zh-cn.md](README.zh-cn.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/README.md](docs/README.md)
- [docs/api.md](docs/api.md)
- [docs/en/architecture/06-observability.md](docs/en/architecture/06-observability.md)
- [docs/en/clients/01-agent-clients.md](docs/en/clients/01-agent-clients.md)
- [docs/en/desktop/01-desktop-app.md](docs/en/desktop/01-desktop-app.md)
- [docs/en/env/01-variables.md](docs/en/env/01-variables.md)
- [docs/install.md](docs/install.md)
- [docs/zh-cn/install/01-install.md](docs/zh-cn/install/01-install.md)
- [examples/chatgpt/tunnel-client.yaml.example](examples/chatgpt/tunnel-client.yaml.example)
- [scripts/dev-bootstrap.ps1](scripts/dev-bootstrap.ps1)
- [scripts/dev-bootstrap.sh](scripts/dev-bootstrap.sh)
- [scripts/dev-bootstrap.test.mjs](scripts/dev-bootstrap.test.mjs)
- [server/src/__tests__/routes/fallback-detail-header.test.ts](server/src/__tests__/routes/fallback-detail-header.test.ts)
- [server/src/__tests__/routes/mcp.test.ts](server/src/__tests__/routes/mcp.test.ts)
- [server/src/routes/mcp.ts](server/src/routes/mcp.ts)

</details>



This wiki page covers the technical structure of the FreeLLMAPI documentation tree (`docs/`), internationalization mirrors, landing pages, installation scripts (`docs/install.sh`), example integrations (`examples/fetch-relay-worker`), cross-platform development bootstrapping scripts (`scripts/dev-bootstrap.sh`, `scripts/dev-bootstrap.ps1`), repository assets, and the `.claude` contributing verification hooks.

---

## 1. Documentation Structure & Internationalization (`docs/`)

The documentation repository provides comprehensive guides for architecture, APIs, environment configuration, provider adapters, fallback mechanisms, testing, and installation.

### Documentation Tree & Subsystems

The documentation is organized into subdirectories mirroring the monorepo architecture:
- **`docs/en/architecture/`**: Design documents detailing system architecture, streaming pipelines, and server observability [docs/en/architecture/06-observability.md:1-12]().
- **`docs/en/api/`**: REST API specifications, emulation endpoints, and idempotency guarantees [docs/api.md:1-3]().
- **`docs/en/env/`**: Reference for environment variables, grouped by security, rate limiting, server binding, and routing overrides [docs/en/env/01-variables.md:1-17]().
- **`docs/providers/`**: Guides for adding platform adapters, authentication methods, and model registration [CONTRIBUTING.md:1-3]().

### Internationalization (i18n)

The documentation maintains a Simplified Chinese (`zh-CN`) mirror [docs/README.md:1-8](). English acts as the source of truth, and translations mirror structural headings and domain terminology [CONTRIBUTING.md:47-52]().

```mermaid
graph TD
    sub5["Natural_Language_Space"]
    DocRoot["docs/en/"] --> Arch["docs/en/architecture/"]
    DocRoot --> API["docs/en/api/"]
    DocRoot --> Env["docs/en/env/"]
    DocRoot --> Clients["docs/en/clients/"]
    DocRoot --> Install["docs/en/install/"]

    sub6["Code_Entity_Space"]
    Arch --> ObservabilityCode["server/src/lib/server-logs.ts"]
    API --> ProxyRouter["server/src/routes/proxy.ts"]
    Env --> ConfigCode["server/src/lib/config.ts"]
    Clients --> CliSetup["cli/src/commands/setup.ts"]
    Install --> InstallScript["install.sh"]
```
*Diagram: Bridging documentation paths to underlying server implementation files.*

Sources:
- [docs/en/architecture/06-observability.md:1-12]()
- [docs/api.md:1-3]()
- [docs/en/env/01-variables.md:1-17]()
- [CONTRIBUTING.md:1-3]()
- [CONTRIBUTING.md:47-52]()
- [docs/README.md:1-8]()
- [docs/en/clients/01-agent-clients.md:1-16]()
- [docs/install.md:1-3]()

---

## 2. Landing Pages, Installation Scripts & Bootstrapping

Deployment and bootstrapping assets automate local environment setup and remote containerization.

### Documentation Landing Pages
- **`docs/README.md`**: The main entry point for the documentation, providing language selection for English and Simplified Chinese [docs/README.md:1-8]().
- **`docs/install.md`**: A redirect page indicating that the installation guide has moved to `docs/en/install/01-install.md` and `docs/zh-cn/install/01-install.md` [docs/install.md:1-3]().

### Dev Bootstrap Scripts
To guarantee repeatable local setups without redundant package reinstalls, cross-platform scripts inspect workspace state:
- **`scripts/dev-bootstrap.sh`**: Unix shell script verifying `package-lock.json`, conditionally running `npm install`, and provisioning default `.env` files from templates [CONTRIBUTING.md:15-25]().
- **`scripts/dev-bootstrap.ps1`**: PowerShell equivalent for Windows environments [CONTRIBUTING.md:19-22]().
- **`scripts/dev-bootstrap.test.mjs`**: Test suite validating bootstrap logic and idempotency guarantees.

```mermaid
graph TD
    sub1["Natural_Language_Space"]
    BootstrapSH["scripts/dev-bootstrap.sh"] --> LockCheck["Check package-lock.json"]
    BootstrapPS["scripts/dev-bootstrap.ps1"] --> LockCheck

    sub2["Code_Entity_Space"]
    LockCheck -- "Changed" --> NPMInstall["npm install"]
    LockCheck -- "Absent .env" --> CopyEnv["Create .env from template"]
    NPMInstall --> Ready["Environment Ready"]
    CopyEnv --> Ready
```
*Diagram: Dev bootstrap workflow across script entry points (`scripts/dev-bootstrap.sh`, `scripts/dev-bootstrap.ps1`).*

Sources:
- [docs/install.md:1-3]()
- [CONTRIBUTING.md:15-25]()
- [docs/README.md:1-8]()
- [scripts/dev-bootstrap.sh]()
- [scripts/dev-bootstrap.ps1]()
- [scripts/dev-bootstrap.test.mjs]()

---

## 3. Example Applications (`examples/`)

The `examples/` directory houses sample integration patterns:
- **`examples/chatgpt/tunnel-client.yaml.example`**: An example configuration for connecting FreeLLMAPI to ChatGPT via a private MCP (Model Context Protocol) tunnel. It demonstrates how to configure `control_plane` and `mcp` settings, including `server_urls` and `extra_headers` for authorization, reading secrets from environment variables [examples/chatgpt/tunnel-client.yaml.example:1-26]().
- **`examples/fetch-relay-worker`**: Demonstrates routing provider HTTP payloads through a user-controlled, streaming application-layer relay using lightweight proxy interception patterns.

Sources:
- [examples/chatgpt/tunnel-client.yaml.example:1-26]()
- [CONTRIBUTING.md:1-15]()

---

## 4. Repository Tooling & Claude Contributing Hooks (`.claude/`)

To enforce contribution guidelines and code standards when using AI coding assistants, the repository includes automated hook validation tooling.

### Contributing Check Hook (`.claude/hooks/contributing-check.mjs`)
- Parses `CONTRIBUTING.md` at runtime to evaluate agent diffs and commit proposals against project rules [CONTRIBUTING.md:54-88]().
- Runs as a non-blocking advisory tool via Claude Code's `PreToolUse` hook interface [CONTRIBUTING.md:56-58]().
- The hook configuration is stored in `.claude/settings.local.json` and specifies the command to execute [CONTRIBUTING.md:68-79]().
- Supports CLI preview execution modes [CONTRIBUTING.md:60-64]().

```mermaid
graph TD
    sub3["Natural_Language_Rules"]
    ContribMD["CONTRIBUTING.md"] --> HookScript[".claude/hooks/contributing-check.mjs"]

    sub4["Code_Entity_Space"]
    Agent["Claude Code Agent"] -- "PreToolUse hook" --> HookScript
    HookScript -- "Parses rules & diff" --> Feedback["Advisory Feedback Output"]
    Feedback -- "Allowed to proceed" --> GitCommit["git commit / git push"]
```
*Diagram: Claude hook integration mapping rules from `CONTRIBUTING.md` to `.claude/hooks/contributing-check.mjs` execution.*

- **`.claude/hooks/contributing-check.test.mjs`**: Unit test suite validating hook output under varying git diff conditions.

Sources:
- [CONTRIBUTING.md:54-88]()
- [.claude/hooks/contributing-check.mjs]()
- [.claude/hooks/contributing-check.test.mjs]()

---

## 5. Monorepo Build & Development Scripts (`package.json`)

The root `package.json` coordinates monorepo workspaces (`shared`, `server`, `client`, `cli`) and defines standard local development workflows [CONTRIBUTING.md:5-13]().

| Script | Command | Purpose |
| --- | --- | --- |
| `dev` | `concurrently ...` | Starts server and client concurrently with Hot Module Replacement (HMR) [CONTRIBUTING.md:5-13](). |
| `dev:lan` | `concurrently ... -- --host` | Starts server and client with LAN accessibility network bindings. |
| `test` | `npm run test:bootstrap && ...` | Executes bootstrap tests, hook tests, server unit tests, and client tests [CONTRIBUTING.md:11](). |
| `build` | `npm run build -w server ...` | Compiles server, CLI, and client packages for production deployment [CONTRIBUTING.md:12](). |
| `db:migration:up` | `npm run db:migration:up -w server` | Applies pending SQLite database migrations [CONTRIBUTING.md:10](). |

Sources:
- [CONTRIBUTING.md:5-13]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [client/src/i18n/locales/en.json](client/src/i18n/locales/en.json)
- [client/src/i18n/locales/es.json](client/src/i18n/locales/es.json)
- [client/src/i18n/locales/fr.json](client/src/i18n/locales/fr.json)
- [client/src/i18n/locales/it.json](client/src/i18n/locales/it.json)
- [client/src/i18n/locales/pt-BR.json](client/src/i18n/locales/pt-BR.json)
- [client/src/i18n/locales/zh-CN.json](client/src/i18n/locales/zh-CN.json)
- [client/src/i18n/locales/zh-TW.json](client/src/i18n/locales/zh-TW.json)
- [server/src/__tests__/lib/fallback-loop-account-suspended.test.ts](server/src/__tests__/lib/fallback-loop-account-suspended.test.ts)
- [server/src/__tests__/lib/fallback-loop.test.ts](server/src/__tests__/lib/fallback-loop.test.ts)
- [server/src/__tests__/routes/proxy-retry.test.ts](server/src/__tests__/routes/proxy-retry.test.ts)
- [server/src/app.ts](server/src/app.ts)
- [server/src/lib/error-classify.ts](server/src/lib/error-classify.ts)
- [server/src/lib/fallback-loop.ts](server/src/lib/fallback-loop.ts)

</details>





This page provides definitions for the domain-specific terminology, architectural patterns, and abbreviations used throughout the FreeLLMAPI codebase.

## Purpose and Scope

The FreeLLMAPI glossary serves as a technical reference for engineers to understand the mapping between abstract concepts (like "Routing Strategies") and their concrete implementations (like `scoring.ts`). It bridges the gap between the Natural Language Space used in documentation and the Code Entity Space.

---

## Core Domain Terms

### Fallback Chain
The ordered list of models and providers that the system attempts to use for a single request. If the first model fails due to rate limits, auth errors, or timeouts, the system falls back to the next one in the chain.
*   **Implementation:** Resolved by `resolveRoutingChain` which joins fallback configuration and models [server/src/services/router.ts:1-46]().
*   **Logic:** Execution of this chain is handled by `runFallbackLoop`, managing serial retries across providers [server/src/lib/fallback-loop.ts:1-67]().
Sources: [server/src/services/router.ts:1-46](), [server/src/lib/fallback-loop.ts:1-67]()

### Routing Strategy
The logic used to determine the order of the Fallback Chain. Strategies can be static (Manual) or dynamic (Bandit-based).
*   **Manual (Priority):** Uses the exact priority order defined by the user [server/src/services/router.ts:1-46]().
*   **Dynamic (Scoring):** Uses live performance metrics to rank models (`balanced`, `smartest`, `fastest`, `reliable`) [server/src/services/router.ts:18-28]().
*   **Implementation:** Defined via `RoutingStrategy` and `BANDIT_PRESETS` [server/src/services/router.ts:18-28]().
Sources: [server/src/services/router.ts:1-46]()

### Multi-Armed Bandit (MAB)
The mathematical framework used for dynamic routing. The system treats each model as an arm and uses Thompson Sampling to balance exploration and exploitation.
*   **Key Metrics:** Reliability via `reliabilityPosterior`, Speed via `speedScore`, and Intelligence via `intelligenceScore` [server/src/services/router.ts:18-28]().
Sources: [server/src/services/router.ts:18-28]()

### Model Unification (Unify)
A feature that collapses the same logical model served by multiple different providers into a single entry in the UI and a single virtual ID in the API.
*   **Implementation:** Managed by `isUnifyEnabled` and `getModelGroups` [server/src/services/router.ts:34-36]().
*   **Logic:** Resolves request IDs for dispatch via `resolveRequestedIdForDispatch` [server/src/services/router.ts:34-36]().
Sources: [server/src/services/router.ts:34-36]()

### Quirk
A structured, reusable note about a catalog model describing specific behaviors, limitations, or requirements (e.g., single tool call enforcement).
*   **Implementation:** Tracked to handle platform-specific behavior across adapters [server/src/services/router.ts:30-43]().
Sources: [server/src/services/router.ts:30-43]()

### Thought Signature
A provider-specific metadata field required by Google Gemini for multi-turn tool conversations. FreeLLMAPI caches these to allow standard OpenAI-compatible clients to maintain state across turns.
*   **Implementation:** Handled within the Google provider implementation [server/src/lib/error-classify.ts:1-10]().
Sources: [server/src/lib/error-classify.ts:1-10]()

---

## Code Entity Mapping

The following diagram illustrates the flow of a request through the system's primary entities, mapping natural language subsystems to code entities.

**Request Lifecycle Diagram**
```mermaid
graph TD
    ClientRequest["Client Request"] -->|"POST /v1/chat/completions"| proxyRouter["proxyRouter [server/src/routes/proxy.ts:40-40]"]
    proxyRouter -->|"1. Resolve Chain"| routeRequest["routeRequest [server/src/services/router.ts:1-46]"]
    routeRequest -->|"Fetch Scores"| scoring["scoring [server/src/services/scoring.ts:1-30]"]
    routeRequest -->|"Check Limits"| ratelimit["ratelimit [server/src/services/ratelimit.ts:1-17]"]
    proxyRouter -->|"2. Execute Loop"| fallbackLoop["runFallbackLoop [server/src/lib/fallback-loop.ts:1-67]"]
    fallbackLoop -->|"Try Provider"| baseProvider["BaseProvider [server/src/providers/base.ts:1-10]"]
```
Sources: [server/src/routes/proxy.ts:40-40](), [server/src/services/router.ts:1-46](), [server/src/lib/fallback-loop.ts:1-67]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **RPM / RPD** | Requests Per Minute / Day | Hard constraints on the number of calls allowed to a provider key. | [server/src/services/router.ts:1-46]() |
| **TPM / TPD** | Tokens Per Minute / Day | Constraints on the volume of data processed by a provider key. | [server/src/services/router.ts:1-46]() |
| **TTFT** | Time To First Token | A latency metric used to calculate the speed score in routing. | [server/src/services/router.ts:18-28]() |
| **SSE** | Server-Sent Events | The protocol used for streaming LLM responses. | [server/src/lib/fallback-loop.ts:1-67]() |
| **GCM** | Galois/Counter Mode | The AES-256 mode used for encrypting API keys at rest. | [README.md:1-101]() |
| **WAL** | Write-Ahead Logging | SQLite journal mode used for better concurrency. | [.env.example:1-130]() |
Sources: [server/src/services/router.ts:18-46](), [README.md:1-101](), [.env.example:1-130]()

---

## System Components

### Rate Limit Ledger
A sliding-window tracker that persists usage data to SQLite to ensure limits are respected across restarts.
*   **Implementation:** `canMakeRequest`, `canUseTokens`, and `isOnCooldown` [server/src/services/router.ts:6-17]().
Sources: [server/src/services/router.ts:6-17]()

### Context Handoff
A mechanism to maintain conversation quality when a fallback occurs mid-session by injecting a summary or system message.
*   **Implementation:** Managed via session headers and routing state logic [server/src/services/router.ts:35-39]().
Sources: [server/src/services/router.ts:35-39]()

### The "Auto" Model
A virtual model ID (`auto`) that instructs the server to ignore the client's requested model and use the internal routing engine instead.
*   **Implementation:** Resolved via `resolveRequestedIdForDispatch` [server/src/services/router.ts:34-36]().
Sources: [server/src/services/router.ts:34-36]()

### Guardrails
Multipliers applied to a model's score based on available quota headroom and recent failure penalties.
*   **Implementation:** `headroomFactor` and `rateLimitFactor` [server/src/services/router.ts:22-23]().
Sources: [server/src/services/router.ts:22-23]()

### Unified API Key
A single, server-generated key used by clients to authenticate with the FreeLLMAPI proxy, which then maps to various underlying provider keys.
*   **Implementation:** Handled via custom endpoint and key resolution services [server/src/services/router.ts:37-42]().
Sources: [server/src/services/router.ts:37-42]()

### Lease
A mechanism to track in-flight requests that have not yet succeeded or failed, closing check-then-act race conditions during parallel routing.
*   **Implementation:** `acquireLease` and `releaseLease` [server/src/services/router.ts:13-14]().
Sources: [server/src/services/router.ts:13-14]()

---

## Database Entity Mapping

The following diagram maps high-level system concepts to specific SQLite tables and columns.

**Data Entity Space Diagram**
```mermaid
erDiagram
    fallback_config ||--|| models : "references"
    models ||--o| api_keys : "references"
    models ||--o| model_weight_overrides : "references"
    
    fallback_config {
        int model_db_id PK
        int priority
        int enabled
    }
    
    models {
        int id PK
        string platform
        string model_id
        int intelligence_rank
        int supports_vision
        int key_id FK
    }
    
    api_keys {
        int id PK
        string platform
        string encrypted_key
        string iv
        string auth_tag
        string status
        string model_scope_json
        string proxy_encrypted
        string proxy_iv
        string proxy_auth_tag
    }
    
    settings {
        string key PK
        string value
    }
```
Sources: [server/src/services/router.ts:131-156]()