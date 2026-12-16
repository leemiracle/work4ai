<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/contracts/app.ts](packages/core/src/contracts/app.ts)
- [packages/core/src/contracts/ipc-channels.ts](packages/core/src/contracts/ipc-channels.ts)
- [packages/core/src/web/management-server.ts](packages/core/src/web/management-server.ts)
- [packages/electron/src/main/ipc.ts](packages/electron/src/main/ipc.ts)
- [packages/electron/src/main/main-app.ts](packages/electron/src/main/main-app.ts)
- [packages/electron/src/main/preload.ts](packages/electron/src/main/preload.ts)
- [packages/ui/src/pages/home/App.tsx](packages/ui/src/pages/home/App.tsx)
- [packages/ui/src/pages/home/components/providers.tsx](packages/ui/src/pages/home/components/providers.tsx)
- [packages/ui/src/pages/home/shared/i18n.tsx](packages/ui/src/pages/home/shared/i18n.tsx)
- [packages/ui/src/pages/home/shared/providers.ts](packages/ui/src/pages/home/shared/providers.ts)
- [packages/ui/src/pages/home/shared/types.ts](packages/ui/src/pages/home/shared/types.ts)
- [packages/ui/src/types/electron.d.ts](packages/ui/src/types/electron.d.ts)
- [packages/ui/src/web-client-bridge.ts](packages/ui/src/web-client-bridge.ts)
- [packages/ui/test/integration/providers.test.ts](packages/ui/test/integration/providers.test.ts)

</details>



This document provides a high-level overview of the internal architecture of Claude Code Router (CCR). It outlines the Electron process model, IPC/RPC control plane, SQLite configuration stores, and the React renderer, serving as a parent guide to the detailed child pages.

## System Process Model

CCR Desktop is built on Electron, utilizing a multi-process architecture to isolate the user interface from the heavy lifting of the gateway service, proxy routing, and data persistence.

```mermaid
graph TB
    subgraph "Electron Main Process"
        Main["main-app.ts"]
        Config["config.ts<br/>(AppConfig)"]
        IPC["ipc.ts<br/>(Handlers)"]
        Tray["tray-controller.ts<br/>(System Tray)"]
    end

    subgraph "Renderer Process (UI)"
        React["App.tsx<br/>(React UI)"]
        Preload["preload.ts<br/>(contextBridge)"]
    end

    subgraph "Gateway Service Process"
        Gateway["service.ts<br/>(HTTP Server)"]
    end

    subgraph "Storage Layer (SQLite)"
        ConfigDB["config.sqlite"]
        LogDB["request-logs.sqlite"]
        UsageDB["usage.sqlite"]
        KeyDB["api-keys.sqlite"]
    end

    Main --> IPC
    Main --> Gateway
    IPC <--> Preload
    Preload <--> React
    Main --> Config
    Config --> ConfigDB
    Main --> KeyDB
    Gateway --> LogDB
    Gateway --> UsageDB
```

**Sources:** [packages/electron/src/main/main-app.ts:23-120](), [packages/core/src/contracts/app.ts:1-15](), [packages/core/src/config/config.ts:6-11]()

## Subsystem Overviews

### Electron Main Process
The Main process acts as the application's orchestrator, managing the lifecycle of the Electron app, window management through `windowsManager`, tray controller integration, deep links, native theme handling, and backend services coordination [packages/electron/src/main/main-app.ts:37-84](). 
For details, see [Electron Main Process](#3.1).

**Sources:** [packages/electron/src/main/main-app.ts:37-84]()

### IPC Bridge, Preload, and Web RPC
The IPC layer coordinates secure communication between the privileged Main process and the unprivileged Renderer process via `ipcMain` handlers and `window.ccr` exposed through `contextBridge`. Headless and browser-based deployments rely on equivalent JSON-RPC handlers in the web management server and client bridge [packages/electron/src/main/ipc.ts:69-96](), [packages/core/src/web/management-server.ts:134-153]().
For details, see [IPC Bridge, Preload and Web RPC](#3.2).

**Sources:** [packages/electron/src/main/ipc.ts:69-96](), [packages/core/src/web/management-server.ts:134-153]()

### Configuration and Data Persistence
CCR manages application state via `AppConfig` contracts and persisted SQLite stores. Configuration workflows use `loadAppConfig` and `saveAppConfig` lifecycles, environment variable interpolation, and disk sanitation [packages/core/src/config/config.ts:6-11](), [packages/core/src/contracts/app.ts:160-187]().

| Store | File | Responsibility |
|-------|------|----------------|
| `AppConfigStore` | `config.sqlite` | Main application settings and routing rules |
| `ApiKeyStore` | `api-keys.sqlite` | Local client access keys with usage limits |
| `RequestLogStore` | `request-logs.sqlite` | Full history of request/response metadata |
| `UsageStore` | `usage.sqlite` | Aggregated token usage and cost statistics |

For details, see [Configuration and Data Persistence](#3.3).

**Sources:** [packages/core/src/config/config.ts:6-11](), [packages/core/src/contracts/app.ts:1-15]()

### React Renderer and UI Framework
The Renderer process hosts the React UI (`App.tsx`), managing dashboard views, tray and browser entry points, state handling, internationalization, and design components [packages/ui/src/pages/home/App.tsx:1-42](), [packages/ui/src/pages/home/shared/i18n.tsx:1-124]().
For details, see [React Renderer and UI Framework](#3.4).

**Sources:** [packages/ui/src/pages/home/App.tsx:1-42](), [packages/ui/src/pages/home/shared/i18n.tsx:1-124]()

## System Integration Mapping

This diagram bridges natural language concepts with concrete code entities across the CCR architecture.

```mermaid
graph LR
    subgraph "Code Entity Space"
        GWS["gatewayService"]
        AC["AppConfig"]
        AKS["loadPersistedApiKeys"]
        PC["ProfileConfig"]
        TTC["trayController"]
    end

    subgraph "Natural Language Space"
        Gateway["Local HTTP Gateway"]
        Settings["System Settings"]
        Security["API Key Management"]
        Profiles["Agent Config"]
        Tray["System Tray UI"]
    end

    GWS --- Gateway
    AC --- Settings
    AKS --- Security
    PC --- Profiles
    TTC --- Tray
```

**Sources:** [packages/core/src/config/config.ts:6-11](), [packages/core/src/contracts/app.ts:160-187]()

## Gateway Process Lifecycle

The gateway service handles request proxying, protocol translation, and rule evaluation. It is managed as a lifecycle-aware component during application startup and shutdown.

```mermaid
graph TD
    subgraph "Gateway Lifecycle"
        Start["gatewayService.start()"]
        Auth["ApiKey Validation"]
        Route["RouterRule Evaluation"]
        Protocol["Protocol Translation"]
        Stop["gatewayService.stop()"]
    end

    Start --> Auth
    Auth --> Route
    Route --> Protocol
    Protocol --> Stop
```

**Sources:** [packages/electron/src/main/main-app.ts:182-184](), [packages/core/src/contracts/app.ts:160-187]()

## Child Pages

- [Electron Main Process](#3.1) — main-app.ts lifecycle, window management, tray controller, deep links, native theme, update service, and orchestration of backend services.
- [IPC Bridge, Preload and Web RPC](#3.2) — IPC_CHANNELS contracts, ipcMain handlers, preload contextBridge window.ccr API, and the equivalent JSON-RPC handlers in the web management server plus web-client-bridge.
- [Configuration and Data Persistence](#3.3) — AppConfig contracts, loadAppConfig/saveAppConfig lifecycle, env interpolation, sanitizeConfigForDisk, SQLite stores and migrations.
- [React Renderer and UI Framework](#3.4) — packages/ui structure: home App.tsx views, tray and browser entrypoints, shared utilities, controls, i18n, component library and styling.

---

