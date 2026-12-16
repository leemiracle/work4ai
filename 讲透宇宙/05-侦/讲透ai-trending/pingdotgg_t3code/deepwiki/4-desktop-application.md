<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 4 Desktop Application · fetched 2026-11-19 -->

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/app/DesktopAppActivation.test.ts](apps/desktop/src/app/DesktopAppActivation.test.ts)
- [apps/desktop/src/app/DesktopAppActivation.ts](apps/desktop/src/app/DesktopAppActivation.ts)
- [apps/desktop/src/app/DesktopAppActivationBroker.ts](apps/desktop/src/app/DesktopAppActivationBroker.ts)
- [apps/desktop/src/app/DesktopAppIdentity.test.ts](apps/desktop/src/app/DesktopAppIdentity.test.ts)
- [apps/desktop/src/app/DesktopAppIdentity.ts](apps/desktop/src/app/DesktopAppIdentity.ts)
- [apps/desktop/src/app/DesktopAssets.ts](apps/desktop/src/app/DesktopAssets.ts)
- [apps/desktop/src/app/DesktopExitChildren.test.ts](apps/desktop/src/app/DesktopExitChildren.test.ts)
- [apps/desktop/src/app/DesktopExitChildren.ts](apps/desktop/src/app/DesktopExitChildren.ts)
- [apps/desktop/src/app/DesktopLifecycle.test.ts](apps/desktop/src/app/DesktopLifecycle.test.ts)
- [apps/desktop/src/app/DesktopLifecycle.ts](apps/desktop/src/app/DesktopLifecycle.ts)
- [apps/desktop/src/electron/ElectronApp.test.ts](apps/desktop/src/electron/ElectronApp.test.ts)
- [apps/desktop/src/electron/ElectronApp.ts](apps/desktop/src/electron/ElectronApp.ts)
- [apps/desktop/src/ipc/methods/appActivation.ts](apps/desktop/src/ipc/methods/appActivation.ts)
- [apps/desktop/src/telemetry/DesktopTelemetryPublisher.test.ts](apps/desktop/src/telemetry/DesktopTelemetryPublisher.test.ts)
- [apps/desktop/src/window/DesktopApplicationMenu.test.ts](apps/desktop/src/window/DesktopApplicationMenu.test.ts)
- [apps/desktop/src/window/DesktopApplicationMenu.ts](apps/desktop/src/window/DesktopApplicationMenu.ts)
- [apps/desktop/src/window/DesktopWindow.test.ts](apps/desktop/src/window/DesktopWindow.test.ts)
- [apps/desktop/src/window/DesktopWindow.ts](apps/desktop/src/window/DesktopWindow.ts)

</details>



The Desktop Application package (`apps/desktop`) provides an Electron-based native wrapper around T3Code, targeting macOS, Linux, and Windows [apps/desktop/src/main.ts:1-66](). It unifies the React frontend with a managed Node.js backend server process and native OS capabilities through a secure inter-process communication (IPC) bridge [apps/desktop/src/preload.ts:77-152]().

This page provides a high-level overview of the desktop application architecture. For detailed technical discussions, refer to the child pages:
- [Electron Architecture](#4.1)
- [IPC & Native Integration](#4.2)
- [Auto-Updates & Lifecycle](#4.3)
- [In-App Browser Preview & Snapshots](#4.4)

---

## Purpose and Deployment Model

The Electron wrapper distributes T3Code as a standalone desktop executable while maintaining a shared web frontend codebase (`@t3tools/web`). It delivers native capabilities through several key modules:

- **Native OS Integration:** Integrates native menus via `ElectronMenu.ts`, dialogs via `ElectronDialog.ts`, custom URI protocols via `ElectronProtocol.ts`, power monitoring via `ElectronPowerMonitor.ts`, and safe storage via `ElectronSafeStorage.ts` [apps/desktop/src/main.ts:18-35]().
- **Process Isolation:** Employs a sandboxed renderer process with context isolation and a strictly typed preload bridge (`window.desktopBridge`) defined in `apps/desktop/src/preload.ts` [apps/desktop/src/preload.ts:77-152]().
- **Local Environment Supervision:** Automatically spawns, monitors, and restarts local Node.js backend servers via `DesktopBackendPool.ts`, including specialized handling for WSL (`DesktopWslBackend.ts`) and SSH remote targets [apps/desktop/src/main.ts:46-76]().

For details on bootstrap sequencing, runtime layer composition, and custom protocols, see [Electron Architecture](#4.1).

Sources: [apps/desktop/src/main.ts:18-76](), [apps/desktop/src/preload.ts:77-152]()

---

## Three-Process Architecture

T3Code separates concerns across three distinct operating system processes:

### Desktop Process Model Diagram

```mermaid
graph TD
    subgraph MainProcess["Main Process ('apps/desktop/src/main.ts')"]
        MainEntry["main.ts"] --> DesktopAppService["DesktopApp.ts"]
        DesktopAppService --> DesktopBackendPoolService["DesktopBackendPool.ts"]
        DesktopAppService --> DesktopIpcService["DesktopIpc.ts"]
        DesktopAppService --> ElectronUpdaterService["ElectronUpdater.ts"]
    end
    
    subgraph RendererProcess["Renderer Process ('apps/desktop/src/preload.ts')"]
        DesktopWindowService["DesktopWindow.ts"] --> PreloadScript["preload.ts"]
        PreloadScript --> DesktopBridgeGlobal["window.desktopBridge"]
        DesktopBridgeGlobal --> WebApp["React SPA ('@t3tools/web')"]
    end
    
    subgraph BackendChildProcess["Backend Child Process ('apps/server/src/main.ts')"]
        ServerEntry["ServerEntry.ts"] --> WebSocketHTTPServer["WebSocket & HTTP Server"]
    end
    
    DesktopBackendPoolService -->|"Spawns and monitors"| ServerEntry
    DesktopIpcService -.->|"IPC channels ('apps/desktop/src/ipc/channels.ts')"| PreloadScript
    WebApp -.->|"WebSocket / HTTP RPC"| WebSocketHTTPServer
```

- **Main Process (`apps/desktop/src/main.ts`):** Manages application lifecycle, backend process spawning via `DesktopBackendPool.ts`, auto-updates via `ElectronUpdater.ts`, and native window creation via `DesktopWindow.ts` [apps/desktop/src/main.ts:18-46]().
- **Renderer Process (`apps/desktop/src/preload.ts`):** Hosts the Chromium-rendered React UI. It interacts with the main process exclusively via typed IPC methods exposed on `window.desktopBridge` [apps/desktop/src/preload.ts:77-152]().
- **Backend Child Process (`apps/server/src/main.ts`):** A spawned Node.js instance running Effect-based server services, orchestration engines, and WebSocket RPC routing [apps/desktop/src/main.ts:46-52]().

Sources: [apps/desktop/src/main.ts:18-52](), [apps/desktop/src/preload.ts:77-152]()

---

### Main Process Responsibilities

The Electron main process is structured using Effect dependency injection layers. Key responsibilities include:

| Subsystem | Core Module / Service | Description |
| :--- | :--- | :--- |
| **Lifecycle & Shutdown** | `DesktopLifecycle.ts` [apps/desktop/src/main.ts:50]() | Coordinates startup sequences, window focus, and graceful shutdown holds [apps/desktop/src/main.ts:50](). |
| **Backend Pool** | `DesktopBackendPool.ts` [apps/desktop/src/main.ts:46]() | Spawns, health-checks, and restarts local or WSL backend instances [apps/desktop/src/main.ts:46](). |
| **IPC Broker** | `DesktopIpc.ts` [apps/desktop/src/main.ts:25]() & `DesktopIpcHandlers.ts` [apps/desktop/src/ipc/DesktopIpcHandlers.ts]() | Registers synchronous and asynchronous IPC channels [apps/desktop/src/ipc/DesktopIpcHandlers.ts](). |
| **Updates** | `ElectronUpdater.ts` [apps/desktop/src/main.ts:34]() | Interfaces with `electron-updater` for release checks and differential downloads [apps/desktop/src/main.ts:34](). |
| **Application Identity** | `DesktopAppIdentity.ts` [apps/desktop/src/main.ts:39]() | Manages application branding, user data paths, and Electron's `app` module settings [apps/desktop/src/main.ts:39](). |
| **Application Menu** | `DesktopApplicationMenu.ts` [apps/desktop/src/main.ts:43]() | Configures the native application menu, handling actions like "Check for Updates" and "Settings" [apps/desktop/src/main.ts:43](). |

For details on security boundaries and context isolation, see [IPC & Native Integration](#4.2).

Sources: [apps/desktop/src/main.ts:25-52](), [apps/desktop/src/ipc/DesktopIpcHandlers.ts]()

---

## Backend Process Lifecycle Management

The main process manages the lifecycle of the Node.js backend server through `DesktopBackendPool.ts` [apps/desktop/src/main.ts:46]() and coordinates window exposure via `DesktopWindow.ts` [apps/desktop/src/window/DesktopWindow.ts:122-147]().

### Backend Lifecycle Sequence

```mermaid
sequenceDiagram
    participant MainProcess as "Main Process ('main.ts')"
    participant BackendPool as "Backend Pool ('DesktopBackendPool.ts')"
    participant ChildServer as "Backend Node Process ('apps/server')"
    participant WindowService as "Window Manager ('DesktopWindow.ts')"

    MainProcess->>BackendPool: "Initialize environment layers"
    BackendPool->>ChildServer: "Spawn child process (Node.js/WSL/SSH)"
    Note over ChildServer: "Server initializes Effect layers & binds port"
    ChildServer-->>BackendPool: "Report readiness & httpBaseUrl"
    BackendPool->>WindowService: "handleBackendReady(httpBaseUrl)"
    WindowService->>WindowService: "createMainIfBackendReady()"
    WindowService->>MainProcess: "Reveal primary BrowserWindow"

    alt Application Shutdown
        MainProcess->>WindowService: "Flush window bounds and state"
        WindowService->>BackendPool: "Terminate backend instances"
        BackendPool->>ChildServer: "SIGTERM / process exit"
        ChildServer-->>BackendPool: "Process exited"
        BackendPool-->>MainProcess: "Shutdown complete, exit app"
    end
```
Sources: [apps/desktop/src/main.ts:46](), [apps/desktop/src/window/DesktopWindow.ts:122-147]()

For details on process failure recovery, restart strategies, and WSL integration, see [Electron Architecture](#4.1).

Sources: [apps/desktop/src/main.ts:46](), [apps/desktop/src/window/DesktopWindow.ts:122-147]()

---

## Network Exposure and Preview System

The desktop app bridges native UI capabilities with advanced developer tooling:
- **Server Exposure:** Managed via `DesktopServerExposure.ts` [apps/desktop/src/main.ts:54]() and `DesktopNetworkInterfaces.ts` [apps/desktop/src/main.ts:48]() to control local bindings and Tailscale serve integrations [apps/desktop/src/main.ts:48,54]().
- **In-App Browser Preview:** Managed via `Manager.ts` [apps/desktop/src/main.ts:73]() and `BrowserSession.ts` [apps/desktop/src/main.ts:71]() to host interactive tabs, Playwright runtimes, and element pickers inside Electron views [apps/desktop/src/main.ts:71-73]().

For details on preview tabs, navigation, recording, and native window snapshot helpers, see [In-App Browser Preview & Snapshots](#4.4).

Sources: [apps/desktop/src/main.ts:48-73]()

---

## Centralized Logging and Observability

Observability across the main process, renderer, and backend child process is centralized via `DesktopObservability.ts` [apps/desktop/src/main.ts:53](). Correlated logging and error reporting ensure robust debugging during auto-updates and remote environment connections.

For auto-update mechanics and release channels, see [Auto-Updates & Lifecycle](#4.3).

Sources: [apps/desktop/src/main.ts:53]()

---

## Child Pages

- [Electron Architecture](#4.1) — Three-process model, process lifecycle, backend spawn/restart, custom protocols, `userData` paths, and runtime composition.
- [IPC & Native Integration](#4.2) — IPC handlers, `desktopBridge` API, context isolation via preload, native dialogs/menus, and security boundaries.
- [Auto-Updates & Lifecycle](#4.3) — `electron-updater` integration, update state machine, differential downloads, and UI update state synchronization.
- [In-App Browser Preview & Snapshots](#4.4) — Browser sessions, tabs, navigation, Playwright runtime, native snapshot helpers, and web preview store.

Sources: [apps/desktop/src/main.ts:1-79](), [apps/desktop/src/preload.ts:1-152]()

---

