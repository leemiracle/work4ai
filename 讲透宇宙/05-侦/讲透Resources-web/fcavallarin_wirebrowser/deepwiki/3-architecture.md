<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/main.js](src/app/main.js)
- [src/electron/main.js](src/electron/main.js)

</details>



## Purpose and Scope

This document provides a high-level overview of Wirebrowser's system architecture, explaining how the Electron application shell, Node.js backend, React frontend, and Puppeteer-controlled browser interact to deliver network interception, memory analysis, and automation capabilities.

For detailed information about:
- Electron process separation and IPC communication mechanisms, see [Application Structure](#3.1)
- How functional modules integrate with core infrastructure, see [Module System](#3.2)
- State management systems (Settings, Pages, ID managers), see [State Management](#3.3)

---

## Architectural Overview

Wirebrowser is built as an Electron application with a three-layer architecture:

1. **Electron Application Shell** - Provides the desktop application container and process isolation
2. **Main Process (Node.js Backend)** - Orchestrates browser control, module execution, and state management
3. **Renderer Process (React Frontend)** - Delivers the user interface and visualization components

These layers communicate through an event-driven architecture, coordinating to control a Puppeteer-managed Chromium browser instance via the Chrome DevTools Protocol (CDP).

```mermaid
graph TB
    subgraph ElectronShell["Electron Application Shell"]
        subgraph MainProc["Main Process (Node.js)"]
            main_js["main.js<br/>Application Orchestrator"]
            
            subgraph CoreMgr["Core Managers"]
                SettingsMgr["SettingsManager"]
                PagesMgr["PagesManager"]
                IdMgr["IdManager"]
            end
            
            subgraph Modules["Functional Modules"]
                NetworkMod["Network Module"]
                HeapMod["Heap Module"]
                AutoMod["Automation Module"]
            end
            
            UIEvts["UIEvents<br/>Event Bus"]
        end
        
        subgraph RendProc["Renderer Process (React)"]
            App_jsx["App.jsx<br/>Main UI Controller"]
            
            subgraph UI["UI Components"]
                NetUI["NetworkUI"]
                MemUI["MemoryUI"]
                AutoUI["AutomationUI"]
                APICollUI["APICollectionUI"]
            end
        end
    end
    
    subgraph BrowserLayer["Browser Control Layer"]
        Puppeteer["puppeteer"]
        CDP["Chrome DevTools Protocol"]
        Browser["Chromium Browser Instance"]
        Ext["Chrome Extension<br/>wirebrowser_background.js"]
    end
    
    main_js --> SettingsMgr
    main_js --> PagesMgr
    main_js --> IdMgr
    main_js --> NetworkMod
    main_js --> HeapMod
    main_js --> AutoMod
    main_js --> UIEvts
    
    NetworkMod --> UIEvts
    HeapMod --> UIEvts
    AutoMod --> UIEvts
    
    UIEvts <==> App_jsx
    
    App_jsx --> NetUI
    App_jsx --> MemUI
    App_jsx --> AutoUI
    App_jsx --> APICollUI
    
    main_js --> Puppeteer
    Puppeteer --> CDP
    CDP --> Browser
    Browser --> Ext
    
    NetworkMod --> PagesMgr
    HeapMod --> PagesMgr
    AutoMod --> PagesMgr
    
    PagesMgr --> Browser
```

**Diagram: Overall System Architecture**

Sources: [src/electron/main.js:1-109](), [src/app/main.js:1-243]()

---

## Three-Layer Architecture

### Electron Application Shell

The Electron shell provides process isolation and native OS integration. The application entry point creates the `BrowserWindow` and loads the React UI.

| Component | File | Responsibility |
|-----------|------|----------------|
| Electron Main | [src/electron/main.js:13-38]() | Creates `BrowserWindow`, initializes IPC handlers |
| Preload Script | [src/electron/preload.js]() | Exposes safe APIs to renderer process |
| App Initialization | [src/app/main.js:220-234]() | Instantiates core systems and module loader |

The `createWindow()` function instantiates the Electron window and invokes `main(win)` to bootstrap the application:

```mermaid
sequenceDiagram
    participant Electron as "Electron Main"
    participant main_js as "app/main.js::main()"
    participant UIEvents as "UIEvents"
    participant SettingsMgr as "SettingsManager"
    participant Browser as "newBrowser()"
    
    Electron->>Electron: "app.whenReady()"
    Electron->>Electron: "createWindow()"
    Electron->>main_js: "main(win)"
    main_js->>UIEvents: "new UIEvents(window)"
    main_js->>SettingsMgr: "new SettingsManager(uiEvents)"
    
    Note over main_js: "Waits for 'runBrowser' event"
    
    UIEvents->>main_js: "runBrowser event"
    main_js->>Browser: "newBrowser(settingsManager)"
    Browser-->>main_js: "browser instance"
    main_js->>UIEvents: "dispatch('browserRunning')"
```

**Diagram: Application Initialization Sequence**

Sources: [src/electron/main.js:13-38](), [src/app/main.js:220-234]()

### Main Process (Node.js Backend)

The main process orchestrates all backend operations. Key responsibilities include:

- **Browser Management**: Launches and controls Puppeteer browser instance
- **Module Coordination**: Instantiates and runs functional modules (Network, Heap, Automation)
- **State Management**: Maintains settings, page mappings, and ID generation
- **Event Routing**: Coordinates communication between modules and UI via `UIEvents`

The `main.js` file contains the core orchestration logic:

```mermaid
graph LR
    main["main(window)"]
    uiEvents["new UIEvents(window)"]
    settingsMgr["new SettingsManager(uiEvents)"]
    newBrowser["newBrowser(settingsManager)"]
    initBrowser["initBrowser(browser, settingsManager)"]
    loadModules["Load Network, Heap, Automation"]
    
    main --> uiEvents
    main --> settingsMgr
    main --> newBrowser
    newBrowser --> initBrowser
    initBrowser --> loadModules
```

**Diagram: Main Process Bootstrap Flow**

Sources: [src/app/main.js:220-243]()

### Renderer Process (React Frontend)

The renderer process runs the React-based UI. It receives events from the main process via `UIEvents` and dispatches user actions back to the main process.

| Component | Responsibility |
|-----------|----------------|
| [src/gui/App.jsx]() | Root React component, manages global UI state |
| [src/gui/modules/network/]() | Network interception UI |
| [src/gui/modules/memory/]() | Memory analysis UI |
| [src/gui/modules/automation/]() | Script execution UI |
| [src/gui/components/Console.jsx]() | Console output display |

The renderer process is isolated from Node.js APIs and communicates exclusively through the IPC bridge exposed by the preload script.

Sources: [src/gui/App.jsx](), [src/electron/preload.js]()

---

## Module Loading and Coordination

Functional modules are instantiated in [src/app/main.js:165-169]() during browser initialization:

```javascript
for (const module of [Network, Heap, Automation]) {
  const m = new module(uiEvents, pagesManager, settingsManager, idManager, browser);
  m.run();
  loadedModules.push(m);
}
```

Each module receives shared infrastructure dependencies:

| Dependency | Type | Purpose |
|------------|------|---------|
| `uiEvents` | `UIEvents` | Event communication with UI |
| `pagesManager` | `PagesManager` | Browser page tracking and CDP session access |
| `settingsManager` | `SettingsManager` | Configuration access |
| `idManager` | `IdManager` | Unique ID generation for requests/responses |
| `browser` | Puppeteer Browser | Direct browser control |

```mermaid
graph TB
    initBrowser["initBrowser()"]
    
    subgraph SharedInfra["Shared Infrastructure"]
        UIEvents["UIEvents"]
        PagesManager["PagesManager"]
        SettingsManager["SettingsManager"]
        IdManager["IdManager"]
        Browser["Browser Instance"]
    end
    
    subgraph ModuleLoader["Module Instantiation"]
        NetworkMod["new Network(deps)"]
        HeapMod["new Heap(deps)"]
        AutoMod["new Automation(deps)"]
    end
    
    initBrowser --> NetworkMod
    initBrowser --> HeapMod
    initBrowser --> AutoMod
    
    UIEvents --> NetworkMod
    UIEvents --> HeapMod
    UIEvents --> AutoMod
    
    PagesManager --> NetworkMod
    PagesManager --> HeapMod
    PagesManager --> AutoMod
    
    SettingsManager --> NetworkMod
    SettingsManager --> HeapMod
    SettingsManager --> AutoMod
    
    IdManager --> NetworkMod
    Browser --> NetworkMod
    Browser --> HeapMod
    Browser --> AutoMod
    
    NetworkMod --> |"run()"| NetworkRun["Module Execution"]
    HeapMod --> |"run()"| HeapRun["Module Execution"]
    AutoMod --> |"run()"| AutoRun["Module Execution"]
```

**Diagram: Module Loading and Dependency Injection**

Sources: [src/app/main.js:165-169](), [src/app/modules/network/network.js](), [src/app/modules/heap/heap.js](), [src/app/modules/automation/automation.js]()

---

## Browser Control Layer

Wirebrowser controls a Chromium browser through Puppeteer, which communicates via CDP. The browser is launched with custom flags and a custom extension.

### Browser Launch Configuration

The `newBrowser()` function in [src/app/main.js:28-85]() configures the Chromium instance:

| Configuration | Source | Purpose |
|---------------|--------|---------|
| Chrome Arguments | [src/app/main.js:30-54]() | Disables security restrictions, loads extension |
| User Data Directory | `settingsManager.settings.global.browser.dataDir` | Persistent browser storage |
| DevTools Auto-Open | `settingsManager.settings.global.browser.openDevTools` | Development mode |
| Proxy Server | `settingsManager.settings.global.browser.proxyServer` | HTTP proxy routing |
| Cache Disabling | `settingsManager.settings.global.browser.disableCache` | Force fresh requests |

Key Chrome flags include:
- `--disable-web-security`: Allows CORS bypass for interception
- `--load-extension=${extpath}`: Loads the custom Wirebrowser extension
- `--silent-debugger-extension-api`: Suppresses extension warnings
- `--disable-features=OutOfBlinkCors,IsolateOrigins,SitePerProcess`: Disables process isolation for better control

### Page Lifecycle Management

When new browser tabs are created, `initBrowser()` sets up a `targetcreated` event handler [src/app/main.js:89-157]():

```mermaid
sequenceDiagram
    participant Browser as "Puppeteer Browser"
    participant Handler as "handleNewTarget()"
    participant IdMgr as "IdManager"
    participant PagesMgr as "PagesManager"
    participant Ext as "Chrome Extension"
    participant UIEvts as "UIEvents"
    participant Page as "Puppeteer Page"
    
    Browser->>Handler: "targetcreated event"
    Handler->>Handler: "target.type() === 'page'"
    Handler->>Handler: "target.page()"
    Handler->>IdMgr: "nextPageId()"
    IdMgr-->>Handler: "tabId"
    Handler->>Ext: "extSendTabId(browser, targetId, tabId)"
    Handler->>PagesMgr: "add(tabId, targetId, page)"
    Handler->>UIEvts: "dispatch('newPage', tabId)"
    Handler->>Page: "Setup console listener"
    Handler->>Page: "Setup autoexec scripts"
```

**Diagram: New Page Registration Flow**

Each page receives:
1. A unique `tabId` from `IdManager`
2. Registration in `PagesManager` for CDP session access
3. Console output forwarding to UI
4. Auto-exec script injection (created, before-load, after-load)

Sources: [src/app/main.js:89-157](), [src/app/pages-manager.js](), [src/app/id-manager.js]()

---

## Communication Architecture

### UIEvents Bus

The `UIEvents` class [src/app/ui-events.js]() provides bidirectional event communication between the main process and renderer process. It wraps Electron's IPC mechanism with a simpler pub/sub interface.

**Main Process → Renderer Process** (dispatch):
```javascript
uiEvents.dispatch('networkNewRequest', requestData);
uiEvents.dispatch('newPage', tabId);
uiEvents.dispatch('consoleAddData', { pageId, data });
```

**Renderer Process → Main Process** (event listeners):
```javascript
uiEvents.on('runBrowser', async (data) => { ... });
uiEvents.on('networkReplayRequest', async (data) => { ... });
uiEvents.on('heapSearchLive', async (data) => { ... });
```

```mermaid
graph TB
    subgraph MainProcess["Main Process"]
        Module["Module<br/>(Network/Heap/Automation)"]
        UIEvts["UIEvents"]
        IPC_Main["IPC Main Channel"]
    end
    
    subgraph RendererProcess["Renderer Process"]
        IPC_Renderer["IPC Renderer Channel"]
        Preload["Preload Script<br/>(window.uiEvents)"]
        ReactUI["React UI Components"]
    end
    
    Module -->|"dispatch(event, data)"| UIEvts
    UIEvts -->|"window.webContents.send()"| IPC_Main
    IPC_Main -->|"Electron IPC"| IPC_Renderer
    IPC_Renderer -->|"ipcRenderer.on()"| Preload
    Preload -->|"Event Callbacks"| ReactUI
    
    ReactUI -->|"window.uiEvents.send()"| Preload
    Preload -->|"ipcRenderer.send()"| IPC_Renderer
    IPC_Renderer -->|"Electron IPC"| IPC_Main
    IPC_Main -->|"ipcMain.on()"| UIEvts
    UIEvts -->|"Emit to listeners"| Module
```

**Diagram: Bidirectional IPC Communication via UIEvents**

Sources: [src/app/ui-events.js](), [src/electron/preload.js]()

### Module-to-Module Communication

Modules do not communicate directly with each other. Instead, they:
1. Share access to common state managers (`PagesManager`, `SettingsManager`)
2. Can dispatch UI events that other modules may listen to
3. Operate on the same browser instance and CDP sessions

This loose coupling allows modules to be independently developed and tested.

Sources: [src/app/main.js:165-169]()

---

## Data Flow Patterns

### Request Interception Flow

```mermaid
sequenceDiagram
    participant Chromium as "Chromium Browser"
    participant Ext as "Chrome Extension"
    participant Network as "Network Module"
    participant PagesMgr as "PagesManager"
    participant UIEvts as "UIEvents"
    participant UI as "Network UI"
    
    Chromium->>Ext: "HTTP Request"
    Ext->>Network: "Request Intercepted"
    Network->>PagesMgr: "getByTabId(tabId)"
    PagesMgr-->>Network: "Page object with CDP session"
    Network->>Network: "Check scope & rules"
    Network->>UIEvts: "dispatch('networkNewRequest', request)"
    UIEvts->>UI: "Display request"
    
    alt "Block Rule Match"
        Network->>Chromium: "Abort request"
    else "Modification Rule"
        Network->>Network: "Apply modifications"
        Network->>Chromium: "Continue with modified request"
    else "No Rules"
        Network->>Chromium: "Continue unchanged"
    end
```

**Diagram: Network Interception Data Flow**

Sources: [src/app/modules/network/network.js]()

### Memory Analysis Flow

```mermaid
sequenceDiagram
    participant UI as "Memory UI"
    participant UIEvts as "UIEvents"
    participant Heap as "Heap Module"
    participant PagesMgr as "PagesManager"
    participant CDP as "CDP Session"
    participant Browser as "Chromium"
    
    UI->>UIEvts: "send('heapSearchLive', { tabId, query })"
    UIEvts->>Heap: "heapSearchLive event"
    Heap->>PagesMgr: "get(tabId)"
    PagesMgr-->>Heap: "Page with CDP client"
    Heap->>CDP: "Runtime.evaluate() with search logic"
    CDP->>Browser: "Execute in browser context"
    Browser-->>CDP: "Matching objects"
    CDP-->>Heap: "Search results"
    Heap->>UIEvts: "dispatch('heapSearchResults', results)"
    UIEvts->>UI: "Display results"
```

**Diagram: Memory Module Query Flow**

Sources: [src/app/modules/heap/heap.js](), [src/app/pages-manager.js]()

---

## Browser Reconnection and Recovery

Wirebrowser handles browser disconnections gracefully. When the browser process terminates or loses connection, the system attempts to reconnect:

```mermaid
graph TB
    Disconnected["Browser 'disconnected' event"]
    TryReconnect["puppeteer.connect(browserWSEndpoint)"]
    ResetPages["pagesManager.resetPages(browser)"]
    Reinit["initBrowser(browser, settingsManager, true)"]
    NewBrowser["newBrowser(settingsManager)"]
    Flush["pagesManager.flush()"]
    
    Disconnected --> TryReconnect
    TryReconnect -->|"Success"| ResetPages
    ResetPages --> Reinit
    TryReconnect -->|"Failure"| Flush
    Flush --> NewBrowser
    NewBrowser --> Reinit
```

**Diagram: Browser Reconnection Logic**

The reconnection logic [src/app/main.js:203-216]() preserves existing pages when possible or creates a fresh browser instance if reconnection fails.

Sources: [src/app/main.js:203-216](), [src/app/pages-manager.js]()

---

## Summary

Wirebrowser's architecture is designed around several key principles:

| Principle | Implementation |
|-----------|----------------|
| **Separation of Concerns** | Clear boundaries between Electron shell, main process (backend), and renderer process (frontend) |
| **Loose Coupling** | Modules communicate via shared managers and event bus, not direct references |
| **Shared Infrastructure** | `PagesManager`, `SettingsManager`, and `IdManager` provide common services to all modules |
| **Event-Driven** | `UIEvents` bus enables reactive UI updates and command dispatching |
| **Resilient Browser Control** | Automatic reconnection and page recovery on browser disconnection |

The architecture enables each functional module (Network, Heap, Automation) to operate independently while sharing access to the controlled browser and coordinating through a unified event system. This modular design facilitates extending Wirebrowser with new capabilities without modifying existing module implementations.

Sources: [src/electron/main.js:1-109](), [src/app/main.js:1-243](), [src/app/ui-events.js](), [README.md:1-185]()

---

