<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Electron Main Process · fetched 2026-11-19 -->

# Electron Main Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi/src/main/index.ts](apps/stage-tamagotchi/src/main/index.ts)
- [apps/stage-tamagotchi/src/main/libs/electron/persistence.test.ts](apps/stage-tamagotchi/src/main/libs/electron/persistence.test.ts)
- [apps/stage-tamagotchi/src/main/libs/electron/persistence.ts](apps/stage-tamagotchi/src/main/libs/electron/persistence.ts)
- [apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.ts](apps/stage-tamagotchi/src/main/services/airi/http-server/static-assets/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.test.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/features/static-assets/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/config.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/config.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/debug.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/debug.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/host/registry.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/host/registry.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/gamelet/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/gamelet/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/asset-url.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/asset-url.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/index.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/widget/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/types.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/types.ts)
- [apps/stage-tamagotchi/src/main/services/electron/index.ts](apps/stage-tamagotchi/src/main/services/electron/index.ts)
- [apps/stage-tamagotchi/src/main/services/electron/window.ts](apps/stage-tamagotchi/src/main/services/electron/window.ts)
- [apps/stage-tamagotchi/src/main/windows/about/index.ts](apps/stage-tamagotchi/src/main/windows/about/index.ts)
- [apps/stage-tamagotchi/src/main/windows/caption/index.ts](apps/stage-tamagotchi/src/main/windows/caption/index.ts)
- [apps/stage-tamagotchi/src/main/windows/chat/index.ts](apps/stage-tamagotchi/src/main/windows/chat/index.ts)
- [apps/stage-tamagotchi/src/main/windows/devtools/index.ts](apps/stage-tamagotchi/src/main/windows/devtools/index.ts)
- [apps/stage-tamagotchi/src/main/windows/editor/index.ts](apps/stage-tamagotchi/src/main/windows/editor/index.ts)
- [apps/stage-tamagotchi/src/main/windows/inlay/index.ts](apps/stage-tamagotchi/src/main/windows/inlay/index.ts)
- [apps/stage-tamagotchi/src/main/windows/inlay/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/inlay/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/main/windows/main/index.ts](apps/stage-tamagotchi/src/main/windows/main/index.ts)
- [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/main/windows/notice/index.ts](apps/stage-tamagotchi/src/main/windows/notice/index.ts)
- [apps/stage-tamagotchi/src/main/windows/settings/index.ts](apps/stage-tamagotchi/src/main/windows/settings/index.ts)
- [apps/stage-tamagotchi/src/main/windows/settings/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/settings/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/app-icon.test.ts](apps/stage-tamagotchi/src/main/windows/shared/app-icon.test.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/index.ts](apps/stage-tamagotchi/src/main/windows/shared/index.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/window.ts](apps/stage-tamagotchi/src/main/windows/shared/window.ts)
- [apps/stage-tamagotchi/src/renderer/pages/editor/index.vue](apps/stage-tamagotchi/src/renderer/pages/editor/index.vue)
- [apps/stage-tamagotchi/src/renderer/pages/inlay/index.vue](apps/stage-tamagotchi/src/renderer/pages/inlay/index.vue)
- [apps/stage-tamagotchi/src/renderer/pages/notice/fade-on-hover.vue](apps/stage-tamagotchi/src/renderer/pages/notice/fade-on-hover.vue)
- [apps/stage-tamagotchi/src/shared/eventa/plugin/host.ts](apps/stage-tamagotchi/src/shared/eventa/plugin/host.ts)

</details>



## Purpose and Scope

The Electron main process is the Node.js runtime environment implemented in `apps/stage-tamagotchi/src/main/index.ts` that coordinates the lifecycle of the `stage-tamagotchi` desktop application. It manages operating-system-level integrations, initializes services using the `injeca` dependency injection framework, and orchestrates multiple specialized `BrowserWindow` instances and IPC communication channels.

Sources: [apps/stage-tamagotchi/src/main/index.ts:1-24]()

---

## Entry Point and Application Initialization

Execution begins in `apps/stage-tamagotchi/src/main/index.ts`. The main process initializes the logging infrastructure via `@guiiai/logg`, applies platform-specific Chromium flags (particularly for Linux WebGPU support), registers custom protocols (`airi-model`, `airi-sherpaw`), and installs a single-instance guard.

### Key Initialization Steps

1. **Logging and Debugging Setup**: Configures global log formatting (`Format.Pretty`) and verbosity (`LogLevel.Log`) using `@guiiai/logg`, and hooks up debugging utilities via `setupDebugger()` [apps/stage-tamagotchi/src/main/index.ts:18-28, 89-91]().
2. **Protocol and Scheme Registration**: Calls `protocol.registerSchemesAsPrivileged` for custom secure schemes (`airi-model`, `airi-sherpaw`) supporting fetch APIs, CORS, and streams [apps/stage-tamagotchi/src/main/index.ts:82-88]().
3. **Single-Instance Enforcement**: Installs a guard via `installSingleInstanceGuard()` to prevent duplicate process spawning [apps/stage-tamagotchi/src/main/index.ts:31]().
4. **DI Container and Lifecycle Bootstrapping**: Uses `injeca` to bind configurations, services, and window managers [apps/stage-tamagotchi/src/main/index.ts:23]().

### Startup Lifecycle Sequence

Title: "Startup Lifecycle Sequence"
```mermaid
sequenceDiagram
    participant "ElectronApp" as "app[electron]"
    participant "MainIndex" as "mainIndex[apps/stage-tamagotchi/src/main/index.ts]"
    participant "InjecaDI" as "injecaContainer[injeca]"
    participant "LifecycleHook" as "lifecycleStart[lifecycle]"
    participant "WindowMgr" as "WindowManagers"

    "ElectronApp"->>"MainIndex": "app.whenReady()"
    "MainIndex"->>"MainIndex": "setupDebugger()"
    "MainIndex"->>"InjecaDI": "injeca.provide()"
    "InjecaDI"->>"LifecycleHook": "lifecycle.start()"
    "LifecycleHook"->>"WindowMgr": "setupMainWindow(), setupSettingsWindowReusableFunc()"
    "WindowMgr"->>"WindowMgr": "new BrowserWindow()"
    "WindowMgr"->>"ElectronApp": "window.show()"
```

Sources: [apps/stage-tamagotchi/src/main/index.ts:13-136]()

---

## Dependency Injection Architecture with `injeca`

The main process leverages the TypeScript-based DI container `injeca` to manage service lifecycles, guaranteeing strict initialization order and clean teardowns.

### Service and Window Manager Bindings

`injeca.provide()` wires configurations, core background services, and window controllers:

- **Configurations**: `createGlobalAppConfig()`, `createArtistryConfig()`, and `createI18n()` [apps/stage-tamagotchi/src/main/index.ts:32-38]().
- **Core Services**: `setupServerChannel()`, `setupGodotStageManager()`, `setupMcpManager()`, `setupAutoUpdater()`, and `setupGlobalShortcutService()` [apps/stage-tamagotchi/src/main/index.ts:39-55]().
- **Window Managers**: `setupMainWindow()`, `setupSettingsWindowReusableFunc()`, and `setupChatWindowManager()` [apps/stage-tamagotchi/src/main/windows/main/index.ts:60](), [apps/stage-tamagotchi/src/main/windows/settings/index.ts:36](), [apps/stage-tamagotchi/src/main/windows/chat/index.ts:126]().

### Dependency Graph to Code Entities

Title: "Dependency Graph to Code Entities"
```mermaid
graph TB
    subgraph "ConfigsAndCore" ["Configs and Core Space"]
        "globalConfig"["createGlobalAppConfig[apps/stage-tamagotchi/src/main/configs/global.ts]"]
        "artistryConfig"["createArtistryConfig[apps/stage-tamagotchi/src/main/configs/artistry.ts]"]
        "i18n"["createI18n[apps/stage-tamagotchi/src/main/libs/i18n/index.ts]"]
    end

    subgraph "CoreServices" ["Core Services Space"]
        "serverChannel"["setupServerChannel[apps/stage-tamagotchi/src/main/services/airi/channel-server]"]
        "godotStage"["setupGodotStageManager[apps/stage-tamagotchi/src/main/services/airi/godot-stage]"]
        "mcpManager"["setupMcpManager[apps/stage-tamagotchi/src/main/services/airi/mcp-servers]"]
        "autoUpdater"["setupAutoUpdater[apps/stage-tamagotchi/src/main/services/electron/auto-updater]"]
        "globalShortcut"["setupGlobalShortcutService[apps/stage-tamagotchi/src/main/services/electron/global-shortcut]"]
    end

    subgraph "WindowManagers" ["Window Manager Space"]
        "mainWindow"["setupMainWindow[apps/stage-tamagotchi/src/main/windows/main]"]
        "settingsWindow"["setupSettingsWindowReusableFunc[apps/stage-tamagotchi/src/main/windows/settings]"]
        "chatWindow"["setupChatWindowManager[apps/stage-tamagotchi/src/main/windows/chat]"]
    end

    "globalConfig" --> "i18n"
    "globalConfig" --> "autoUpdater"
    "serverChannel" --> "mainWindow"
    "serverChannel" --> "settingsWindow"
    "serverChannel" --> "chatWindow"
    "mcpManager" --> "mainWindow"
    "godotStage" --> "mainWindow"
    "settingsWindow" --> "mainWindow"
```

Sources: [apps/stage-tamagotchi/src/main/index.ts:31-74](), [apps/stage-tamagotchi/src/main/windows/main/index.ts:60-96]()

---

## Window Management and Service Bindings

The main process controls multiple specialized windows using helper modules under `apps/stage-tamagotchi/src/main/windows/`. Each window utilizes transparent configurations, shared window navigation guards, and scoped IPC setups.

| Window Manager | Function Symbol | Role & Configuration | Source Reference |
|---|---|---|---|
| **Main Window** | `setupMainWindow` | Primary application window with persisted bounds, panel type on macOS, and preload scripts. | [apps/stage-tamagotchi/src/main/windows/main/index.ts:60-130]() |
| **Settings Window** | `setupSettingsWindowReusableFunc` | Reusable settings window supporting dynamic hash routing and global shortcuts. | [apps/stage-tamagotchi/src/main/windows/settings/index.ts:36-106]() |
| **Chat Window** | `setupChatWindowManager` | Manages floating chat interactions and draft preservation. | [apps/stage-tamagotchi/src/main/windows/chat/index.ts:126-158]() |
| **Inlay Window** | `setupInlayWindowReusable` | Transparent, click-through voice capsule positioned at the bottom center of the screen. | [apps/stage-tamagotchi/src/main/windows/inlay/index.ts:27-84]() |

Sources: [apps/stage-tamagotchi/src/main/windows/main/index.ts:60-130](), [apps/stage-tamagotchi/src/main/windows/settings/index.ts:36-106](), [apps/stage-tamagotchi/src/main/windows/inlay/index.ts:27-84]()

---

## IPC and RPC Communication via `eventa`

Communication between renderer views and the main process is handled by `@moeru/eventa` adapters wrapping `ipcMain`.

- Each window establishes a dedicated event context using `createWindowContext(window)` or `createContext(ipcMain, window)` [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:68]()
- RPC handlers are registered via `defineInvokeHandler` to expose actions like window centering, opening devtools, navigating settings, and triggering editor dialogs [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:83-97]().

### IPC Communication Flow

Title: "IPC Communication Flow"
```mermaid
graph TB
    subgraph "RendererProcess" ["Renderer Process Space"]
        "vueComponent"["App[apps/stage-tamagotchi/src/renderer/App.vue]"]
        "eventaInvoke"["useElectronEventaInvoke[@moeru/eventa]"]
    end

    subgraph "MainProcess" ["Main Process Space"]
        "ipcMainObj"["ipcMain[electron]"]
        "eventaContext"["createContext[@moeru/eventa/adapters/electron/main]"]
        "invokeHandler"["defineInvokeHandler[@moeru/eventa]"]
        "services"["ServicesAndManagers[apps/stage-tamagotchi/src/main/services]"]
    end

    "vueComponent" --> "eventaInvoke"
    "eventaInvoke" --> "ipcMainObj"
    "ipcMainObj" --> "eventaContext"
    "eventaContext" --> "invokeHandler"
    "invokeHandler" --> "services"
```

Sources: [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:42-98]()

---

## Platform-Specific Configurations

- **Linux**: Appends Chromium command-line switches for WebGPU (`app.commandLine.appendSwitch('enable-unsafe-webgpu')`) and `SharedArrayBuffer` support [apps/stage-tamagotchi/src/main/index.ts:119-123]().
- **macOS**: Configures windows as `panel` types and hides them from Mission Control or standard window buttons when necessary to support overlay rendering across spaces [apps/stage-tamagotchi/src/main/windows/main/index.ts:128](), [apps/stage-tamagotchi/src/main/windows/inlay/index.ts:50-53]().

Sources: [apps/stage-tamagotchi/src/main/index.ts:108-124](), [apps/stage-tamagotchi/src/main/windows/main/index.ts:128](), [apps/stage-tamagotchi/src/main/windows/inlay/index.ts:50-53]()

---

## Lifecycle and Shutdown Management

The main process manages shutdown sequencing and resource cleanup through bootkit lifecycle listeners:
- Listens to app shutdown events (`onAppBeforeQuit`) to allow window close handlers and state stores to persist configuration data [apps/stage-tamagotchi/src/main/index.ts:36]().
- Cleans up renderer loop timers and event listeners when windows close [apps/stage-tamagotchi/src/main/services/electron/window.ts:48-54]().

Sources: [apps/stage-tamagotchi/src/main/index.ts:36](), [apps/stage-tamagotchi/src/main/services/electron/window.ts:48-54]()

---

