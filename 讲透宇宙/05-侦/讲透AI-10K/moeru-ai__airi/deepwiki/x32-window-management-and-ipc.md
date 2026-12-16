<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Window Management and IPC · fetched 2026-11-19 -->

# Window Management and IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/component-calling/src/App.vue](apps/component-calling/src/App.vue)
- [apps/stage-tamagotchi/src/main/index.ts](apps/stage-tamagotchi/src/main/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/onboarding/index.ts](apps/stage-tamagotchi/src/main/services/airi/onboarding/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/plugins/kits/gamelet/orchestration.ts](apps/stage-tamagotchi/src/main/services/airi/plugins/kits/gamelet/orchestration.ts)
- [apps/stage-tamagotchi/src/main/services/airi/widgets/index.ts](apps/stage-tamagotchi/src/main/services/airi/widgets/index.ts)
- [apps/stage-tamagotchi/src/main/services/airi/widgets/validation.test.ts](apps/stage-tamagotchi/src/main/services/airi/widgets/validation.test.ts)
- [apps/stage-tamagotchi/src/main/services/airi/widgets/validation.ts](apps/stage-tamagotchi/src/main/services/airi/widgets/validation.ts)
- [apps/stage-tamagotchi/src/main/services/electron/index.ts](apps/stage-tamagotchi/src/main/services/electron/index.ts)
- [apps/stage-tamagotchi/src/main/services/electron/window.ts](apps/stage-tamagotchi/src/main/services/electron/window.ts)
- [apps/stage-tamagotchi/src/main/tray/index.ts](apps/stage-tamagotchi/src/main/tray/index.ts)
- [apps/stage-tamagotchi/src/main/windows/about/index.ts](apps/stage-tamagotchi/src/main/windows/about/index.ts)
- [apps/stage-tamagotchi/src/main/windows/caption/index.ts](apps/stage-tamagotchi/src/main/windows/caption/index.ts)
- [apps/stage-tamagotchi/src/main/windows/chat/index.ts](apps/stage-tamagotchi/src/main/windows/chat/index.ts)
- [apps/stage-tamagotchi/src/main/windows/dashboard/index.ts](apps/stage-tamagotchi/src/main/windows/dashboard/index.ts)
- [apps/stage-tamagotchi/src/main/windows/dashboard/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/dashboard/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/main/windows/devtools/index.ts](apps/stage-tamagotchi/src/main/windows/devtools/index.ts)
- [apps/stage-tamagotchi/src/main/windows/editor/index.ts](apps/stage-tamagotchi/src/main/windows/editor/index.ts)
- [apps/stage-tamagotchi/src/main/windows/inlay/index.ts](apps/stage-tamagotchi/src/main/windows/inlay/index.ts)
- [apps/stage-tamagotchi/src/main/windows/inlay/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/inlay/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/main/windows/main/index.ts](apps/stage-tamagotchi/src/main/windows/main/index.ts)
- [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/main/windows/notice/index.ts](apps/stage-tamagotchi/src/main/windows/notice/index.ts)
- [apps/stage-tamagotchi/src/main/windows/settings/index.ts](apps/stage-tamagotchi/src/main/windows/settings/index.ts)
- [apps/stage-tamagotchi/src/main/windows/settings/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/settings/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/animator.test.ts](apps/stage-tamagotchi/src/main/windows/shared/animator.test.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/animator.ts](apps/stage-tamagotchi/src/main/windows/shared/animator.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/display.test.ts](apps/stage-tamagotchi/src/main/windows/shared/display.test.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/display.ts](apps/stage-tamagotchi/src/main/windows/shared/display.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/index.ts](apps/stage-tamagotchi/src/main/windows/shared/index.ts)
- [apps/stage-tamagotchi/src/main/windows/shared/window.ts](apps/stage-tamagotchi/src/main/windows/shared/window.ts)
- [apps/stage-tamagotchi/src/main/windows/widgets/iframe-request-coordinator.ts](apps/stage-tamagotchi/src/main/windows/widgets/iframe-request-coordinator.ts)
- [apps/stage-tamagotchi/src/main/windows/widgets/index.test.ts](apps/stage-tamagotchi/src/main/windows/widgets/index.test.ts)
- [apps/stage-tamagotchi/src/main/windows/widgets/index.ts](apps/stage-tamagotchi/src/main/windows/widgets/index.ts)
- [apps/stage-tamagotchi/src/main/windows/widgets/rpc/index.electron.ts](apps/stage-tamagotchi/src/main/windows/widgets/rpc/index.electron.ts)
- [apps/stage-tamagotchi/src/renderer/pages/dashboard/index.vue](apps/stage-tamagotchi/src/renderer/pages/dashboard/index.vue)
- [apps/stage-tamagotchi/src/renderer/pages/devtools/widgets-calling.vue](apps/stage-tamagotchi/src/renderer/pages/devtools/widgets-calling.vue)
- [apps/stage-tamagotchi/src/renderer/pages/editor/index.vue](apps/stage-tamagotchi/src/renderer/pages/editor/index.vue)
- [apps/stage-tamagotchi/src/renderer/pages/inlay/index.vue](apps/stage-tamagotchi/src/renderer/pages/inlay/index.vue)
- [apps/stage-tamagotchi/src/renderer/pages/notice/fade-on-hover.vue](apps/stage-tamagotchi/src/renderer/pages/notice/fade-on-hover.vue)
- [apps/stage-tamagotchi/src/renderer/pages/widgets.vue](apps/stage-tamagotchi/src/renderer/pages/widgets.vue)
- [apps/stage-tamagotchi/src/renderer/stores/tools/builtin/weather-api.ts](apps/stage-tamagotchi/src/renderer/stores/tools/builtin/weather-api.ts)
- [apps/stage-tamagotchi/src/renderer/stores/tools/builtin/weather.test.ts](apps/stage-tamagotchi/src/renderer/stores/tools/builtin/weather.test.ts)
- [apps/stage-tamagotchi/src/renderer/stores/tools/builtin/weather.ts](apps/stage-tamagotchi/src/renderer/stores/tools/builtin/weather.ts)
- [apps/stage-tamagotchi/src/renderer/stores/tools/builtin/widgets.test.ts](apps/stage-tamagotchi/src/renderer/stores/tools/builtin/widgets.test.ts)
- [apps/stage-tamagotchi/src/renderer/stores/tools/builtin/widgets.ts](apps/stage-tamagotchi/src/renderer/stores/tools/builtin/widgets.ts)
- [apps/stage-tamagotchi/src/renderer/widgets/weather/components/Weather.vue](apps/stage-tamagotchi/src/renderer/widgets/weather/components/Weather.vue)
- [apps/stage-web/src/components/AudioWaveform.vue](apps/stage-web/src/components/AudioWaveform.vue)

</details>



## Purpose and Scope

This document covers the window management system and inter-process communication (IPC) architecture in the Stage Tamagotchi desktop application (`apps/stage-tamagotchi`). It details:

- Window types, specialized window managers (`WidgetsWindowManager`), and lifecycle persistence [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-185]().
- Specialized window instances including caption overlays (`setupCaptionWindowManager`), widgets (`setupWidgetsWindowManager`), inlay (`setupInlayWindowReusable`), dashboard, beat-sync background windows (`setupBeatSync`), and global shortcuts [apps/stage-tamagotchi/src/main/windows/caption/index.ts:142-176](), [apps/stage-tamagotchi/src/main/index.ts:60-74]().
- The `eventa`-based type-safe IPC system bridging the main process and renderer processes (`createContext`, `defineInvokeHandler`, `useElectronEventaInvoke`) [apps/stage-tamagotchi/src/renderer/pages/widgets.vue:39-42]().
- Window coordination, resizing, display anchoring, and global shortcut registration [apps/stage-tamagotchi/src/main/windows/shared/display.ts:85-137](), [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:72]().
- Platform-specific behaviors across macOS, Linux, and Windows.

For information about main process initialization and dependency injection, see **2.2.1 Electron Main Process**. For renderer UI components and Electron composables, see **2.2.4 Renderer Process and UI Components**.

Sources: [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-185](), [apps/stage-tamagotchi/src/main/windows/caption/index.ts:142-176](), [apps/stage-tamagotchi/src/main/index.ts:60-74](), [apps/stage-tamagotchi/src/renderer/pages/widgets.vue:39-42](), [apps/stage-tamagotchi/src/main/windows/shared/display.ts:85-137](), [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:72]()

---

## Window Architecture and Specialized Managers

The application manages multiple specialized Electron `BrowserWindow` instances initialized from the main entry point (`apps/stage-tamagotchi/src/main/index.ts`) [apps/stage-tamagotchi/src/main/index.ts:60-75](). Rather than treating windows as isolated documents, the main process exposes specialized managers and controllers such as `WidgetsWindowManager`, settings managers, and tray coordinators to orchestrate visibility, bounds, and IPC channels [apps/stage-tamagotchi/src/main/tray/index.ts:105-116](), [apps/stage-tamagotchi/src/main/windows/settings/index.ts:27-34](), [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-48]().

Title: Window Architecture to Code Entity Space
```mermaid
graph TB
    subgraph MainProcess ["Main Process (apps/stage-tamagotchi/src/main/)"]
        MainIndex["index.ts"]
        WinMain["setupMainWindow()"]
        WidgetsMgr["WidgetsWindowManager<br/>apps/stage-tamagotchi/src/main/windows/widgets/index.ts"]
        CaptionMgr["setupCaptionWindowManager()<br/>apps/stage-tamagotchi/src/main/windows/caption/index.ts"]
        InlayMgr["setupInlayWindowReusable()<br/>apps/stage-tamagotchi/src/main/windows/inlay/index.ts"]
    end

    subgraph RendererProcess ["Renderer Process (apps/stage-tamagotchi/src/renderer/)"]
        WidgetsPage["widgets.vue<br/>apps/stage-tamagotchi/src/renderer/pages/widgets.vue"]
        InlayPage["index.vue<br/>apps/stage-tamagotchi/src/renderer/pages/inlay/index.vue"]
    end

    subgraph SharedContracts ["Shared Layer"]
        Eventa["@moeru/eventa"]
    end

    MainIndex --> WinMain
    MainIndex --> WidgetsMgr
    MainIndex --> CaptionMgr
    MainIndex --> InlayMgr

    WidgetsMgr -->|"emits events"| Eventa
    Eventa -->|"subscribed by"| WidgetsPage
    InlayMgr -->|"IPC & RPC"| InlayPage
```
Sources:  
[apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-185](),  
[apps/stage-tamagotchi/src/main/windows/caption/index.ts:102-139](),  
[apps/stage-tamagotchi/src/main/windows/inlay/index.ts:17-60](),  
[apps/stage-tamagotchi/src/renderer/pages/widgets.vue:40-155](),
[apps/stage-tamagotchi/src/main/index.ts:60-75](),
[apps/stage-tamagotchi/src/main/tray/index.ts:105-116](),
[apps/stage-tamagotchi/src/main/windows/settings/index.ts:27-34]()

---

## Specialized Window Instances

- **Main Window (`mainWindow`)**  
  Hosts the primary character stage and default interaction loop, initialized via `setupMainWindow` [apps/stage-tamagotchi/src/main/index.ts:68](). It manages bounds, visibility, and animation coordination.  

- **Caption Window (`captionWindow`)**  
  Provides a floating subtitle/overlay window that can follow or be positioned relative to the main window or other displays, managed by `setupCaptionWindowManager` [apps/stage-tamagotchi/src/main/index.ts:62](). It persists relative position to maintain UX on display changes [apps/stage-tamagotchi/src/main/windows/caption/index.ts:142-176]().

- **Widgets Window (`widgetsWindow`)**  
  Manages multiple overlay widgets each hosted in either the main widgets window or spawnable separate windows, initialized by `setupWidgetsWindowManager` [apps/stage-tamagotchi/src/main/index.ts:74](). Controlled by `WidgetsWindowManager`, it handles widget lifecycle, snapshots, and synchronized IPC events [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-185](), [apps/stage-tamagotchi/src/renderer/pages/widgets.vue:46-155]().

- **Inlay Window (`inlayWindow`)**  
  A native vibrancy panel used for quick access features (such as voice drafts or lightweight floating controls) configured via `setupInlayWindowReusable` [apps/stage-tamagotchi/src/main/windows/inlay/index.ts:17-60](), [apps/stage-tamagotchi/src/main/index.ts:67]().

- **Dashboard, Settings, and Beat-Sync Windows**  
  Additional utility windows such as the beat-sync background synchronization worker (`setupBeatSync`) [apps/stage-tamagotchi/src/main/index.ts:61](), the reusable settings window manager (`setupSettingsWindowReusableFunc`) [apps/stage-tamagotchi/src/main/windows/settings/index.ts:36-50](), and dashboard views supporting performance diagnostics, settings overrides, and audio synchronization routines.

- **Global Shortcut Integration**  
  Window contexts register global shortcut bindings for features like push-to-talk via `globalShortcut.registerWindow` [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:72](), ensuring that hotkeys are scoped appropriately depending on active window focus.

Sources:  
[apps/stage-tamagotchi/src/main/windows/caption/index.ts:142-176](),  
[apps/stage-tamagotchi/src/main/windows/inlay/index.ts:17-60](),  
[apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-185](),  
[apps/stage-tamagotchi/src/renderer/pages/widgets.vue:46-155](),
[apps/stage-tamagotchi/src/main/index.ts:61-74](),
[apps/stage-tamagotchi/src/main/windows/settings/index.ts:36-50](),
[apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:72]()

---

## Window Creation, Lifecycle, and Persistence

### Window Configuration and Reusability

Windows are created using common patterns and reusable helpers to ensure consistent behavior:

- Windows share configuration patterns such as `transparentWindowConfig`, enforcing transparent backgrounds and disabling default window frames for overlay windows [apps/stage-tamagotchi/src/main/windows/caption/index.ts:117-120](), [apps/stage-tamagotchi/src/main/windows/shared/window.ts:33-40]().
- Privileged navigation is locked down by `protectPrivilegedWindowNavigation` to prevent unsafe URL loads [apps/stage-tamagotchi/src/main/windows/shared/window.ts:54-80]().
- macOS specifics include using a `panel` window type and disabling full-screen or window buttons as appropriate [apps/stage-tamagotchi/src/main/windows/caption/index.ts:118-133]().
- Window bounds and state are persisted via `createConfig` using schemas validated by Valibot [apps/stage-tamagotchi/src/main/windows/caption/index.ts:30-44](), [apps/stage-tamagotchi/src/main/windows/main/index.ts:47-56]().
- `createReusableWindow` wraps `BrowserWindow` creation providing singleton semantics and delayed creation for lazy windows [apps/stage-tamagotchi/src/main/windows/settings/index.ts:55-107]().

Sources:  
[apps/stage-tamagotchi/src/main/windows/caption/index.ts:30-133](),  
[apps/stage-tamagotchi/src/main/windows/shared/window.ts:33-80](),  
[apps/stage-tamagotchi/src/main/windows/settings/index.ts:55-107](),
[apps/stage-tamagotchi/src/main/windows/main/index.ts:47-56]()

---

## Eventa IPC System and Inter-Process Communication

AIRI uses the `eventa` library internally (`@moeru/eventa`), along with Electron IPC (`ipcMain`, `ipcRenderer`), to implement type-safe, structured event and invoke messaging between main and renderer processes [apps/stage-tamagotchi/src/main/index.ts:19](), [apps/stage-tamagotchi/src/renderer/pages/widgets.vue:4-41](). 

- Each window creates an isolated `eventa` IPC context via `createContext`, scoped to the window, ensuring clean event routing [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:68](), [apps/stage-tamagotchi/src/main/windows/settings/rpc/index.electron.ts:84]().
- Main processes register invoke handlers (`defineInvokeHandler`) to listen for renderer requests and respond asynchronously [apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:83]().
- Renderers use `useElectronEventaInvoke` or contextual `defineInvoke` to send requests that are routed over `ipcRenderer.invoke` and `ipcMain.handle` [apps/stage-tamagotchi/src/renderer/pages/widgets.vue:4-41]().
- Events can be broadcast and listened for via typed event definitions [apps/stage-tamagotchi/src/renderer/pages/widgets.vue:91-153]().

Title: Eventa IPC Bridge Flow and Code Entities
```mermaid
sequenceDiagram
    participant Renderer as "widgets.vue"
    participant Invoker as "useElectronEventaInvoke(widgetsFetch)"
    participant IPC as "ipcRenderer / ipcMain"
    participant MainHandler as "WidgetsWindowManager"

    Renderer->>Invoker: "fetch({ id })"
    Invoker->>IPC: "invoke('eventa:invoke:widgetsFetch')"
    IPC->>MainHandler: "getWidgetSnapshot(id)"
    MainHandler-->>IPC: "WidgetSnapshot"
    IPC-->>Invoker: "Promise resolved"
    Invoker-->>Renderer: "applySnapshot(snapshot)"
```

Sources:  
[apps/stage-tamagotchi/src/renderer/pages/widgets.vue:4-153](),  
[apps/stage-tamagotchi/src/main/index.ts:19](),
[apps/stage-tamagotchi/src/main/windows/main/rpc/index.electron.ts:68-83](),
[apps/stage-tamagotchi/src/main/windows/settings/rpc/index.electron.ts:84]()

---

## Window Coordination and Specialized Subsystems

### Dynamic Widgets Management

`WidgetsWindowManager` is responsible for:

- Maintaining a registry of widget instances, each identified by a unique ID [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-60]().
- Opening a widgets window and focusing on prepared widget routes [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:61-74]().
- Creating new widget overlays by pushing widget payloads (`WidgetsAddPayload`) [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:75-88]().
- Updating existing widgets with partial changes (`WidgetsUpdatePayload`) [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:89-102]().
- Handling removal and clearing of widgets [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:103-128]().
- Coordinating iframe requests and responses between main process and renderer via `createWidgetIframeRequestCoordinator` [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:31](), [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:144-174]().

On the renderer side, `widgets.vue` listens to eventa events (`widgetsRenderEvent`, `widgetsUpdateEvent`, `widgetsIframeRequestEvent`, `widgetsRemoveEvent`, `widgetsClearEvent`) to keep UI state in sync with main process reactivity [apps/stage-tamagotchi/src/renderer/pages/widgets.vue:90-155]().

Sources:  
[apps/stage-tamagotchi/src/main/windows/widgets/index.ts:31](),
[apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-185](),  
[apps/stage-tamagotchi/src/renderer/pages/widgets.vue:90-155]()

---

## Summary of IPC Handlers and Services

| Service / Handler Creator           | Source File                                                  | Purpose                                                                                                                               |
|-----------------------------------|--------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------|
| `setupCaptionWindowManager`       | [apps/stage-tamagotchi/src/main/windows/caption/index.ts:142-176]()     | Initializes the subtitle/caption window with transparency, panel type on macOS, and global display work area constraints.             |
| `setupInlayWindowReusable`       | [apps/stage-tamagotchi/src/main/windows/inlay/index.ts:17-60]()         | Manages the reusable inlay vibrancy window for voice drafts and quick interactions.                                                   |
| `WidgetsWindowManager`           | [apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-185]()           | Manages overlay widgets: lifecycle, snapshots, events, iframe request coordination, and window spawning/removal.                      |
| `setupSettingsWindowReusableFunc`| [apps/stage-tamagotchi/src/main/windows/settings/index.ts:36-50]()      | Controls the reusable settings window instance, route navigation, and RPC binding.                                                    |

Sources:  
[apps/stage-tamagotchi/src/main/windows/caption/index.ts:142-176](),  
[apps/stage-tamagotchi/src/main/windows/inlay/index.ts:17-60](),  
[apps/stage-tamagotchi/src/main/windows/widgets/index.ts:47-185](),
[apps/stage-tamagotchi/src/main/windows/settings/index.ts:36-50]()

---

# Summary

The Stage Tamagotchi application leverages a modular window management system with:

- Multiple specialized Electron `BrowserWindow` instances managed by lifecycle-aware managers.
- Configurable window bounds with display-aware anchoring and persistence via Valibot schemas.
- A robust, type-safe IPC system based on `eventa` ensuring isolation between windows and reliable renderer-to-main communication.
- Dynamically managed overlay widgets and inlay windows with coordinated state sharing and iframe request mapping.
- Cross-platform adaptations ensuring consistent window behaviors on macOS, Linux, and Windows.

# End of 2.2.2 Window Management and IPC

---

