# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces Wirebrowser, its design philosophy, and its core capabilities. It provides a high-level understanding of what Wirebrowser does and how its major components relate to each other. For detailed installation instructions, see [Getting Started](#2). For architectural deep-dives, see [Architecture](#3). For module-specific documentation, see [Network Interceptor](#4), [Memory Analysis](#5), and [Automation](#6).

## What is Wirebrowser?

Wirebrowser is a debugging, interception, and memory-inspection toolkit built on the Chrome DevTools Protocol (CDP). It provides researchers and engineers with precise tools for client-side analysis, reverse engineering, and complex application debugging. The system unifies network manipulation, API testing, automation scripting, and deep JavaScript memory inspection into a single interface.

The application runs as an Electron-based desktop tool that launches and controls a Chromium browser instance via Puppeteer, enabling both high-level automation and low-level protocol access.

**Sources:** [README.md:1-9]()

## Core Capabilities

Wirebrowser is organized into three primary functional modules, each addressing distinct aspects of web application analysis:

```mermaid
graph TB
    Wirebrowser["Wirebrowser Application"]
    
    Network["Network Module"]
    NetworkInterceptor["Request/Response Interception"]
    NetworkBlock["Block Requests"]
    NetworkModify["Modify Headers/Body/URL"]
    NetworkReplay["Replay Requests"]
    
    Memory["Memory Module"]
    LiveSearch["Live Object Search"]
    HeapSnapshot["Heap Snapshot Analysis"]
    BDHS["Origin Trace (BDHS)"]
    ObjectSim["Hybrid Structural Similarity Engine"]
    
    Automation["Automation Module"]
    BrowserScripts["Browser-Side Scripts"]
    PuppeteerScripts["Node-Side Puppeteer Scripts"]
    AutoExec["Auto-Exec Injection Points"]
    
    API["API Collection"]
    Tools["Tools"]
    
    Wirebrowser --> Network
    Wirebrowser --> Memory
    Wirebrowser --> Automation
    Wirebrowser --> API
    Wirebrowser --> Tools
    
    Network --> NetworkInterceptor
    NetworkInterceptor --> NetworkBlock
    NetworkInterceptor --> NetworkModify
    NetworkInterceptor --> NetworkReplay
    
    Memory --> LiveSearch
    Memory --> HeapSnapshot
    Memory --> BDHS
    LiveSearch --> ObjectSim
    HeapSnapshot --> ObjectSim
    BDHS --> ObjectSim
    
    Automation --> BrowserScripts
    Automation --> PuppeteerScripts
    Automation --> AutoExec
```

**Sources:** [README.md:12-42]()

### Network Module

The Network Module provides comprehensive HTTP traffic control through request/response interception. It can block requests matching specific filters, modify request headers, URLs, and bodies before they reach the server, and rewrite response content before it reaches the browser. All intercepted traffic is captured for inspection and can be replayed with modifications.

The module operates through a rule-based interception pipeline that evaluates scope and filters for every browser request. Intercepted requests and responses are parsed into model objects and dispatched to the UI for visibility.

**Sources:** [README.md:14-15](), [README.md:58-61]()

### Memory Module

The Memory Module enables inspection, search, and runtime modification of JavaScript heap state. It offers three distinct analysis modes that share a common object similarity engine:

| Mode | Description | Primary Use Case |
|------|-------------|-----------------|
| **Live Object Search** | Real-time heap scanning with runtime patching | Search live objects by structure or content and modify them in-place |
| **Heap Snapshot** | Point-in-time V8 heap capture and search | Find objects and primitives including unreachable closure-captured values |
| **Origin Trace (BDHS)** | Temporal analysis via debugger breakpoints | Identify the user-land function responsible for object creation or mutation |

All three modes use the **Hybrid Structural Similarity Engine**, which enables shape-based searches, clustering, and origin tracing for objects that evolve over time. The engine employs multiple algorithms including Jaccard similarity, Dice coefficient, and SimHash for object comparison.

**Sources:** [README.md:17-33]()

### Automation Module

The Automation Module provides script execution capabilities in two contexts:

1. **Browser-Side Scripts**: Execute in the page context via `page.evaluate()`, with access to DOM and page globals
2. **Node-Side Scripts**: Execute in Node.js context with Puppeteer API access for browser control

Scripts can be triggered manually, automatically at specific page lifecycle points (created, before-load, after-load), or in response to events. Both execution contexts have access to a global variables system through `Utils.getVar()`.

**Sources:** [README.md:116-125]()

### API Collection

The API Collection module provides structured request management similar to Postman workflows. Users can create, organize, and execute HTTP requests with variable substitution, integrating API testing directly into the debugging environment.

**Sources:** [README.md:112-114]()

### Tools

The Tools module provides utility functions for common debugging tasks, including string encoding/decoding in multiple formats and JWT creation, verification, and decoding.

**Sources:** [README.md:128-134]()

## Application Architecture

Wirebrowser follows an Electron-based multi-process architecture with clear separation between the Node.js backend (main process) and the React frontend (renderer process):

```mermaid
graph TB
    subgraph Electron["Electron Application"]
        subgraph MainProcess["Main Process (Node.js)"]
            MainJS["main.js<br/>Application Entry Point"]
            
            SettingsMgr["Settings Manager<br/>Configuration & Persistence"]
            PagesMgr["Pages Manager<br/>tabId to page mapping"]
            IdMgr["ID Manager<br/>Unique ID generation"]
            
            NetworkMod["Network Module<br/>Request Interception"]
            MemoryMod["Memory Module<br/>Heap Analysis"]
            AutoMod["Automation Module<br/>Script Execution"]
            
            UIEvents["UI Events Bus<br/>IPC Communication Layer"]
        end
        
        subgraph RendererProcess["Renderer Process (React)"]
            AppJSX["App.jsx<br/>Main React Component"]
            
            NetworkUI["Network UI Components"]
            MemoryUI["Memory UI Components"]
            AutoUI["Automation UI Components"]
            APICollUI["API Collection UI Components"]
            ToolsUI["Tools UI Components"]
            
            ConsoleComp["Console Component"]
            SettingsModal["Settings Modal"]
        end
    end
    
    subgraph BrowserLayer["Browser Automation Layer"]
        Puppeteer["Puppeteer Instance"]
        CDP["Chrome DevTools Protocol"]
        ChromiumBrowser["Chromium Browser"]
        Extension["wirebrowser_background.js<br/>Chrome Extension"]
    end
    
    MainJS --> SettingsMgr
    MainJS --> PagesMgr
    MainJS --> IdMgr
    MainJS --> NetworkMod
    MainJS --> MemoryMod
    MainJS --> AutoMod
    MainJS --> UIEvents
    
    NetworkMod --> UIEvents
    MemoryMod --> UIEvents
    AutoMod --> UIEvents
    
    UIEvents <==> AppJSX
    
    AppJSX --> NetworkUI
    AppJSX --> MemoryUI
    AppJSX --> AutoUI
    AppJSX --> APICollUI
    AppJSX --> ToolsUI
    AppJSX --> ConsoleComp
    AppJSX --> SettingsModal
    
    MainJS --> Puppeteer
    Puppeteer --> CDP
    CDP --> ChromiumBrowser
    ChromiumBrowser --> Extension
    
    NetworkMod --> PagesMgr
    MemoryMod --> PagesMgr
    AutoMod --> PagesMgr
```

**Sources:** Diagram 1 from system architecture overview, [README.md:147-154]()

### Main Process Components

The main process, orchestrated by `main.js`, manages all backend logic and browser control:

| Component | File/Module | Responsibility |
|-----------|-------------|----------------|
| Settings Manager | Settings management system | Loads defaults, persists user configuration, provides settings to all modules |
| Pages Manager | Page tracking system | Maps browser tab IDs to Puppeteer page instances and CDP sessions |
| ID Manager | ID generation system | Generates unique identifiers for requests, responses, and other entities |
| Network Module | Network interception system | Intercepts and manipulates HTTP traffic via CDP |
| Memory Module | Memory analysis system | Performs heap scanning, snapshot analysis, and BDHS |
| Automation Module | Script execution system | Executes browser-side and Node-side automation scripts |
| UI Events Bus | IPC communication layer | Bidirectional event system between main and renderer processes |

**Sources:** Diagram 1 from system architecture overview

### Renderer Process Components

The renderer process, rooted in `App.jsx`, provides the React-based user interface:

- UI modules for each functional area (Network, Memory, Automation, API Collection, Tools)
- Console component for displaying logs and execution output
- Settings modal for configuration management
- All UI components communicate with the main process exclusively through the UI Events Bus

**Sources:** Diagram 1 from system architecture overview

### Browser Control Layer

Wirebrowser controls a Chromium browser instance through Puppeteer, which provides a high-level API over CDP:

1. **Puppeteer** manages browser lifecycle and provides page automation APIs
2. **CDP** (Chrome DevTools Protocol) enables low-level browser control
3. **Chromium Browser** is the controlled browser instance
4. **Chrome Extension** (`wirebrowser_background.js`) enhances page coordination and event handling

**Sources:** Diagram 1 from system architecture overview

## Communication and Data Flow

```mermaid
sequenceDiagram
    participant User
    participant ReactUI["React UI<br/>(Renderer Process)"]
    participant UIEvents["UI Events Bus<br/>(IPC)"]
    participant Module["Functional Module<br/>(Main Process)"]
    participant Browser["Puppeteer/CDP<br/>(Browser Control)"]
    
    User->>ReactUI: "User action (e.g., start network interception)"
    ReactUI->>UIEvents: "Dispatch event"
    UIEvents->>Module: "Route to appropriate module"
    Module->>Browser: "Configure via CDP/Puppeteer"
    Browser-->>Module: "Browser events/data"
    Module->>UIEvents: "Dispatch result event"
    UIEvents->>ReactUI: "Update UI state"
    ReactUI-->>User: "Display result"
```

All communication between the renderer process (React UI) and main process (Node.js backend) flows through the UI Events Bus. This event-driven architecture enables loose coupling between components. Functional modules receive commands from the UI, interact with the browser via CDP/Puppeteer, and report results back through the same event bus.

**Sources:** Diagram 2 from system architecture overview

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Application Framework | Electron | Desktop application shell, process management |
| Frontend | React | UI component architecture |
| Backend | Node.js | Main process logic, module coordination |
| Language | JavaScript | Implementation language (no TypeScript) |
| Browser Control | Puppeteer | High-level browser automation API |
| Protocol | Chrome DevTools Protocol | Low-level browser control and inspection |
| Browser | Chromium | Controlled browser instance |
| UI Framework | Ant Design | React component library |
| State Persistence | lowdb | Settings and configuration storage |

**Sources:** [README.md:147-154]()

## Scope of Actions

Most Wirebrowser operations support two scoping modes:

1. **Global**: Actions apply to all open tabs/pages across the browser session
2. **Tab-Specific**: Actions target a single tab identified by its unique integer `tabId`

Every page opened by Wirebrowser receives a unique `tabId` assigned by the Pages Manager. The UI provides scope selectors in most panels for quick switching between global and tab-specific modes.

**Sources:** [README.md:137-145]()

## Key Features Summary

| Feature Category | Capabilities |
|-----------------|--------------|
| **Network Interception** | Block, modify headers/body/URL, replay, scope filtering, request/response models |
| **Live Memory Search** | Regex and structural matching, runtime object patching |
| **Heap Snapshots** | Point-in-time capture, primitive search, closure-captured values |
| **Origin Trace (BDHS)** | Temporal analysis, automatic debugger pauses, framework blackboxing, tolerance windows |
| **Object Similarity** | Hybrid engine with Jaccard, Dice, SimHash algorithms |
| **Automation** | Browser-side and Node-side execution, lifecycle injection points, variable system |
| **API Collection** | Request organization, variable substitution, execution |
| **Tools** | String encoding/decoding, JWT utilities |

**Sources:** [README.md:45-134]()

## Typical Use Cases

Wirebrowser is designed for scenarios requiring deep visibility into web application behavior:

- **Reverse Engineering**: Use Memory Module to trace object origins and understand client-side logic flow
- **Security Research**: Intercept and modify requests to test API behavior, search heap for sensitive data
- **Client-Side Debugging**: Combine Live Object Search with runtime patching to modify application state
- **API Testing**: Use API Collection for structured request management and testing
- **Automation**: Script browser interactions and page manipulations for testing or data extraction
- **Performance Analysis**: Capture heap snapshots to identify memory leaks or excessive object allocation

**Sources:** [README.md:8-9]()

## Navigation

This overview provides context for the entire Wirebrowser system. For specific topics:

- Installation and setup: [Getting Started](#2)
- Detailed architectural patterns: [Architecture](#3)
- Network traffic manipulation: [Network Interceptor](#4)
- Memory inspection techniques: [Memory Analysis](#5)
- Script automation: [Automation](#6)
- Configuration options: [Settings and Configuration](#9)
- Development and extension: [Development](#12)
- Advanced debugging workflows: [Advanced Topics](#13)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page guides you through installing Wirebrowser, configuring prerequisites, and launching the application for the first time. It covers the installation process, platform-specific configuration requirements, and verification steps to ensure the system is properly initialized.

For information about the overall system architecture and how components interact, see [Architecture](#3). For details on configuring browser settings and module options after installation, see [Settings and Configuration](#9).

---

## Prerequisites

Wirebrowser requires Node.js and npm to be installed on your system. The application is built on Electron and uses Puppeteer to control a bundled Chromium browser instance.

**Required Software**

| Software | Minimum Version | Purpose |
|----------|----------------|---------|
| Node.js | 18.x | JavaScript runtime for Electron main process and build tools |
| npm | 8.x | Package manager for dependency installation |
| Git | Any | Source code retrieval |

**Platform Support**

Wirebrowser runs on Linux, macOS, and Windows. Linux users may need additional configuration (see [Linux Sandbox Configuration](#linux-sandbox-configuration)).

Sources: [README.md:78-106]()

---

## Installation

### Clone the Repository

```bash
git clone https://github.com/fcavallarin/wirebrowser.git
cd wirebrowser
```

### Install Dependencies

```bash
npm install
```

This installs all runtime and development dependencies specified in [package.json](), including:

- **electron** - Application shell for the main and renderer processes
- **puppeteer** - Browser automation library and bundled Chromium
- **react** / **react-dom** - UI framework for the renderer process
- **antd** - UI component library
- **lowdb** - Persistent settings storage
- **got** - HTTP client for network operations

The full dependency list is available at [package.json:32-47]().

### Build the Application

```bash
npm run build
```

This executes `vite build` to compile the React application into static assets. The build output is generated in the `dist` directory and consumed by Electron's renderer process.

**Build Process Flow**

```mermaid
graph LR
    subgraph "Build Process"
        A["npm run build"] --> B["vite build"]
        B --> C["Compile JSX/JS"]
        C --> D["Bundle React App"]
        D --> E["Generate dist/ artifacts"]
    end
    
    subgraph "Runtime Loading"
        F["electron main.js"] --> G["Load index.html from dist/"]
        G --> H["Initialize Renderer Process"]
    end
    
    E --> F
```

Sources: [package.json:13](), [README.md:81-86]()

---

## Running Wirebrowser

### Production Mode

Start the application in production mode:

```bash
npm run wirebrowser
```

This executes `electron ./src/electron/main.js`, launching the Electron application with the built React UI.

### Development Mode

For development with hot reload:

```bash
npm run dev
```

This runs two concurrent processes:
- **react-dev**: Vite development server on port 5173
- **electron-dev**: Electron with `ELECTRON_DEV=true` environment variable

**NPM Scripts Reference**

| Script | Command | Purpose |
|--------|---------|---------|
| `wirebrowser` | `electron ./src/electron/main.js` | Launch production build |
| `dev` | `concurrently "npm run react-dev" "npm run electron-dev"` | Development mode with hot reload |
| `react-dev` | `vite` | Start Vite dev server |
| `electron-dev` | `cross-env ELECTRON_DEV=true electron ./src/electron/main.js` | Launch Electron in dev mode |
| `build` | `vite build` | Build production assets |
| `lint` | `eslint "src/**/*.{js,jsx}"` | Run linter |

Sources: [package.json:9-17]()

---

## Application Initialization Flow

When Wirebrowser starts, the following initialization sequence occurs:

```mermaid
graph TB
    Start["npm run wirebrowser"] --> Main["src/electron/main.js"]
    
    Main --> InitManagers["Initialize Core Managers"]
    InitManagers --> SettingsMgr["SettingsManager<br/>(lowdb + defaults.js)"]
    InitManagers --> PagesMgr["PagesManager<br/>(tabId tracking)"]
    InitManagers --> IdMgr["IdManager<br/>(unique ID generation)"]
    
    Main --> LaunchBrowser["Launch Puppeteer Browser<br/>(with settings from SettingsManager)"]
    LaunchBrowser --> ChromiumInstance["Chromium Browser Instance<br/>(bundled with Puppeteer)"]
    
    Main --> CreateWindow["Create BrowserWindow"]
    CreateWindow --> LoadUI["Load dist/index.html"]
    LoadUI --> ReactApp["React Application<br/>(App.jsx)"]
    
    Main --> InitModules["Initialize Functional Modules"]
    InitModules --> NetworkMod["Network Module<br/>(Request Interception)"]
    InitModules --> MemoryMod["Memory Module<br/>(Heap Analysis)"]
    InitModules --> AutoMod["Automation Module<br/>(Script Execution)"]
    
    Main --> IPCBus["UI Events Bus<br/>(IPC Communication)"]
    
    NetworkMod --> IPCBus
    MemoryMod --> IPCBus
    AutoMod --> IPCBus
    ReactApp --> IPCBus
```

**Key Application Entry Points**

- **Main Process Entry**: [src/electron/main.js]() - Orchestrates application startup, module initialization, and browser launch
- **Renderer Entry**: [src/App.jsx]() - React application root component
- **Settings Defaults**: [src/electron/defaults.js]() - Default configuration values
- **Build Entry**: [index.html]() - HTML shell loaded by Electron renderer

Sources: Based on architecture diagrams provided, [package.json:4](), [README.md:88-91]()

---

## Linux Sandbox Configuration

On some Linux distributions, Electron may fail to start due to process sandboxing restrictions enforced by AppArmor. The error message typically appears as:

```
The SUID sandbox helper binary was found, but is not configured correctly.
```

This is a known issue in Electron (see [electron/electron#42510](https://github.com/electron/electron/issues/42510)).

**Solution**

Disable AppArmor restrictions for unprivileged user namespaces:

```bash
sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0
```

**Notes**

- This setting affects system-wide sandboxing policy
- The setting does not persist across reboots; add it to `/etc/sysctl.conf` for persistence
- Alternative solutions may be distribution-specific (consult your distribution's documentation)

Sources: [README.md:93-105]()

---

## Verifying Installation

After launching Wirebrowser, verify that the application is functioning correctly:

### 1. Application Window Opens

The Electron window should appear with the React UI loaded. The interface displays multiple panels for Network, Memory, Automation, and other modules.

### 2. Browser Instance Launches

Wirebrowser automatically launches a Chromium browser instance controlled by Puppeteer. This browser is separate from your system browser and appears with a message indicating it is controlled by automation.

### 3. Settings Load Successfully

The application reads settings from persistent storage (lowdb). On first launch, default settings from [src/electron/defaults.js]() are applied.

**First Launch Directory Structure**

```mermaid
graph TB
    Root["wirebrowser/"]
    Root --> Src["src/"]
    Root --> Dist["dist/<br/>(created by npm run build)"]
    Root --> NodeMods["node_modules/<br/>(created by npm install)"]
    Root --> DataDir["data/<br/>(created on first run)"]
    
    Src --> Electron["electron/<br/>main.js, defaults.js, etc."]
    Src --> Components["components/<br/>React UI components"]
    Src --> Modules["modules/<br/>network, memory, automation"]
    
    DataDir --> SettingsDB["settings.json<br/>(lowdb persistent storage)"]
```

### 4. Check Console Output

The application console (Electron main process) should display initialization messages without errors. Common initialization logs include:

- Puppeteer browser launch
- Settings manager initialization
- Module registration
- IPC handler setup

Sources: Based on architecture diagrams and common Electron patterns

---

## Runtime Architecture Overview

This diagram shows the relationship between installed components and runtime entities:

```mermaid
graph TB
    subgraph "Installed Dependencies<br/>(node_modules/)"
        Electron["electron<br/>Application Shell"]
        Puppeteer["puppeteer<br/>Browser Control + Bundled Chromium"]
        React["react + react-dom<br/>UI Framework"]
        Antd["antd<br/>UI Components"]
        Lowdb["lowdb<br/>Settings Persistence"]
        Got["got<br/>HTTP Client"]
    end
    
    subgraph "Application Code<br/>(src/)"
        MainJS["electron/main.js<br/>Application Entry"]
        AppJSX["App.jsx<br/>React Root"]
        NetworkModule["modules/network/<br/>Interception System"]
        MemoryModule["modules/memory/<br/>Heap Analysis"]
        AutoModule["modules/automation/<br/>Script Execution"]
        SettingsManager["electron/settings-manager.js<br/>Configuration Management"]
    end
    
    subgraph "Runtime Processes"
        MainProcess["Main Process<br/>(Node.js)"]
        RendererProcess["Renderer Process<br/>(Chromium + React)"]
        BrowserProcess["Controlled Browser<br/>(Puppeteer Chromium)"]
    end
    
    Electron --> MainProcess
    Electron --> RendererProcess
    React --> RendererProcess
    Antd --> RendererProcess
    
    MainJS --> MainProcess
    AppJSX --> RendererProcess
    
    Puppeteer --> MainProcess
    Puppeteer --> BrowserProcess
    
    NetworkModule --> MainProcess
    MemoryModule --> MainProcess
    AutoModule --> MainProcess
    SettingsManager --> MainProcess
    
    Lowdb --> SettingsManager
    Got --> NetworkModule
    
    MainProcess -.IPC.-> RendererProcess
    MainProcess -.CDP.-> BrowserProcess
```

**Component Purposes**

| Component | Location | Purpose |
|-----------|----------|---------|
| `main.js` | [src/electron/main.js]() | Application orchestrator, initializes managers and modules |
| `App.jsx` | [src/App.jsx]() | React root component, renders UI modules |
| Network Module | [src/modules/network/]() | HTTP request/response interception via CDP |
| Memory Module | [src/modules/memory/]() | Heap analysis (live search, snapshots, BDHS) |
| Automation Module | [src/modules/automation/]() | Script execution in browser and Node contexts |
| Settings Manager | [src/electron/settings-manager.js]() | Configuration storage and retrieval |
| Pages Manager | [src/electron/pages-manager.js]() | Maps tab IDs to Puppeteer page objects |

Sources: [package.json:32-47](), architecture diagrams provided

---

## Next Steps

After successfully installing and launching Wirebrowser:

1. **Configure Browser Settings** - Customize browser launch options, data directory, and cache settings. See [Global Browser Settings](#9.1).

2. **Explore Network Interception** - Set up request/response interception rules. See [Network Interceptor](#4).

3. **Try Memory Analysis** - Use live object search or heap snapshots to inspect JavaScript memory. See [Memory Analysis](#5).

4. **Create Automation Scripts** - Write scripts to interact with pages or automate browser actions. See [Automation](#6).

5. **Review Module Settings** - Configure module-specific options for Network, Memory, and Automation. See [Module Settings](#9.2).

**Development Resources**

- **Project Structure**: See [Project Structure](#12.1) for codebase organization
- **Dependencies Reference**: See [Dependencies](#12.2) for detailed dependency information
- **Testing**: See [Testing](#12.3) for running and writing tests

Sources: Table of contents structure provided

---

# Page: Architecture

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

# Page: Application Structure

# Application Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/main.js](src/app/main.js)
- [src/electron/main.js](src/electron/main.js)

</details>



This page documents the Electron-based application structure of Wirebrowser, focusing on the separation between the main process (Node.js backend) and renderer process (React frontend), and how they communicate via IPC. For information about how functional modules integrate with this structure, see [Module System](#3.2). For details on state management infrastructure, see [State Management](#3.3).

## Process Architecture Overview

Wirebrowser follows Electron's standard multi-process architecture, where the main process manages system resources and the renderer process handles the user interface. The two processes communicate exclusively through Inter-Process Communication (IPC) mechanisms.

```mermaid
graph TB
    subgraph "Node.js Main Process"
        ElectronMain["src/electron/main.js<br/>BrowserWindow + IPC Setup"]
        AppMain["src/app/main.js<br/>Application Core"]
        
        subgraph "Core Infrastructure"
            UIEvents["UIEvents<br/>IPC Event Bus"]
            SettingsMgr["SettingsManager"]
            PagesMgr["PagesManager"]
            IdMgr["IdManager"]
        end
        
        subgraph "Functional Modules"
            NetworkMod["Network"]
            HeapMod["Heap"]
            AutoMod["Automation"]
        end
        
        Puppeteer["Puppeteer Browser<br/>Chromium Instance"]
    end
    
    subgraph "Chromium Renderer Process"
        Preload["src/electron/preload.js<br/>IPC Bridge"]
        ReactApp["React Application<br/>src/gui/App.jsx"]
        UIComponents["UI Components<br/>Network/Memory/Automation/etc"]
    end
    
    ElectronMain -->|"main(win)"| AppMain
    AppMain --> UIEvents
    AppMain --> SettingsMgr
    AppMain --> PagesMgr
    AppMain --> IdMgr
    
    AppMain -->|"new Module();<br/>module.run()"| NetworkMod
    AppMain -->|"new Module();<br/>module.run()"| HeapMod
    AppMain -->|"new Module();<br/>module.run()"| AutoMod
    
    AppMain -->|"puppeteer.launch()"| Puppeteer
    
    UIEvents <==>|"IPC: webContents.send()<br/>ipcRenderer.on()"| Preload
    Preload <==>|"window.api"| ReactApp
    ReactApp --> UIComponents
    
    ElectronMain -.->|"ipcMain.handle()<br/>Dialog APIs"| Preload
```

**Sources:** [src/electron/main.js:1-109](), [src/app/main.js:1-243]()

## Main Process Structure

### Electron Entry Point

The `src/electron/main.js` file serves as the Electron application entry point, responsible for:

| Responsibility | Implementation | Code Reference |
|---------------|----------------|----------------|
| Window Creation | `createWindow()` function creates BrowserWindow with preload script | [src/electron/main.js:13-38]() |
| Development Mode | Loads Vite dev server or built HTML based on `ELECTRON_DEV` env | [src/electron/main.js:30-36]() |
| File Dialogs | IPC handlers for `select-file`, `select-dir`, `create-file` | [src/electron/main.js:43-68]() |
| Lifecycle Management | Handles `window-all-closed`, `before-quit`, signals | [src/electron/main.js:70-108]() |
| Application Bootstrap | Calls `main(win)` from app/main.js to initialize core logic | [src/electron/main.js:37]() |

```mermaid
sequenceDiagram
    participant Electron
    participant ElectronMain as "electron/main.js"
    participant AppMain as "app/main.js"
    participant BrowserWindow
    participant Preload as "preload.js"
    
    Electron->>ElectronMain: "app.whenReady()"
    ElectronMain->>ElectronMain: "createWindow()"
    ElectronMain->>BrowserWindow: "new BrowserWindow({preload})"
    BrowserWindow->>Preload: "Load preload script"
    Preload->>BrowserWindow: "Expose window.api"
    
    alt ELECTRON_DEV
        ElectronMain->>BrowserWindow: "loadURL('http://localhost:5173')"
    else Production
        ElectronMain->>BrowserWindow: "loadFile('dist/index.html')"
    end
    
    ElectronMain->>AppMain: "main(win)"
    AppMain->>AppMain: "Initialize UIEvents, Managers, Modules"
```

**Sources:** [src/electron/main.js:13-38](), [src/electron/main.js:40-41]()

### Application Core

The `src/app/main.js` file contains the application's core orchestration logic:

```mermaid
graph TB
    MainExport["main(window) export"]
    UIEventsInit["uiEvents = new UIEvents(window)"]
    SettingsMgrInit["new SettingsManager(uiEvents)"]
    
    RunBrowserHandler["uiEvents.on('runBrowser')"]
    NewBrowserFunc["newBrowser(settingsManager)"]
    
    PuppeteerLaunch["puppeteer.launch({<br/>headless: false,<br/>userDataDir,<br/>args: chromeArgs<br/>})"]
    
    InitBrowserFunc["initBrowser(browser, settingsManager)"]
    
    subgraph "Core Managers (Module Scope)"
        PagesMgrVar["pagesManager = new PagesManager()"]
        IdMgrVar["idManager = new IdManager()"]
    end
    
    subgraph "Module Initialization"
        ModulesArray["[Network, Heap, Automation]"]
        ModuleInstantiation["new module(uiEvents, pagesManager,<br/>settingsManager, idManager, browser)"]
        ModuleRun["module.run()"]
    end
    
    MainExport --> UIEventsInit
    MainExport --> SettingsMgrInit
    UIEventsInit --> RunBrowserHandler
    RunBrowserHandler --> NewBrowserFunc
    NewBrowserFunc --> PuppeteerLaunch
    PuppeteerLaunch --> InitBrowserFunc
    
    InitBrowserFunc --> ModulesArray
    ModulesArray --> ModuleInstantiation
    ModuleInstantiation --> ModuleRun
    ModuleInstantiation -.uses.-> PagesMgrVar
    ModuleInstantiation -.uses.-> IdMgrVar
```

**Key responsibilities of `app/main.js`:**

1. **Manager Instantiation**: Creates singleton instances of core managers at module scope [src/app/main.js:21-23]()
2. **Browser Lifecycle**: Manages Puppeteer browser launch, reconnection, and shutdown [src/app/main.js:28-85]()
3. **Module Loading**: Instantiates and starts functional modules (Network, Heap, Automation) [src/app/main.js:165-169]()
4. **Event Wiring**: Sets up browser event handlers for target creation/destruction [src/app/main.js:159-201]()
5. **Auto-exec Scripts**: Injects automation scripts at page creation based on settings [src/app/main.js:131-156]()

**Sources:** [src/app/main.js:20-234]()

## Inter-Process Communication

### IPC Bridge Architecture

Wirebrowser uses a layered IPC architecture to maintain separation between Electron's low-level IPC and application logic:

```mermaid
graph LR
    subgraph "Renderer Process"
        ReactComp["React Components"]
        WindowAPI["window.api<br/>Exposed by Preload"]
    end
    
    subgraph "Preload Context"
        PreloadScript["preload.js<br/>contextBridge"]
        IPCRendererOn["ipcRenderer.on()"]
        IPCRendererSend["ipcRenderer.send()"]
        IPCRendererInvoke["ipcRenderer.invoke()"]
    end
    
    subgraph "Main Process"
        IPCMainHandle["ipcMain.handle()<br/>File Dialogs"]
        WebContentsSend["webContents.send()"]
        IPCMainOn["ipcMain.on()"]
        UIEventsClass["UIEvents Class<br/>Event Abstraction"]
        AppLogic["Application Logic<br/>Managers & Modules"]
    end
    
    ReactComp <-->|"window.api.on()<br/>window.api.send()"| WindowAPI
    WindowAPI <--> PreloadScript
    
    PreloadScript --> IPCRendererOn
    PreloadScript --> IPCRendererSend
    PreloadScript --> IPCRendererInvoke
    
    IPCRendererInvoke -.->|"async/await"| IPCMainHandle
    IPCRendererSend <-->|"events"| IPCMainOn
    
    WebContentsSend --> IPCRendererOn
    
    UIEventsClass <--> WebContentsSend
    UIEventsClass <--> IPCMainOn
    UIEventsClass <--> AppLogic
```

**Sources:** [src/electron/main.js:43-68]()

### UIEvents Event Bus

The `UIEvents` class (documented in [State Management](#3.3)) provides a bidirectional event bus that abstracts IPC communication. Main process components dispatch events to the renderer and listen for events from the renderer:

| Direction | Method | Usage |
|-----------|--------|-------|
| Main → Renderer | `uiEvents.dispatch(event, data)` | Modules send updates to UI |
| Renderer → Main | `uiEvents.on(event, handler)` | Main process listens for UI actions |
| Renderer → Renderer | `window.api.on(event, handler)` | UI components listen for updates |

**Common Events:**

- `runBrowser` / `browserRunning` - Browser launch coordination
- `newPage` / `pageClosed` - Page lifecycle notifications
- `network.newRequest` / `network.newResponse` - Network traffic events
- `consoleAddData` - Browser console messages
- Module-specific events (see [Module System](#3.2))

**Sources:** [src/app/main.js:221-234]()

## Browser Integration

### Puppeteer Launch Configuration

The application launches a Chromium browser via Puppeteer with extensive configuration:

```mermaid
graph TB
    NewBrowserFunc["newBrowser(settingsManager)"]
    ChromeArgs["Chrome Arguments Array"]
    
    subgraph "Security & CORS"
        DisableCORS["--disable-features=OutOfBlinkCors"]
        NoSandbox["--no-sandbox"]
        DisableWebSecurity["--disable-web-security"]
        IgnoreCerts["--ignore-certificate-errors"]
    end
    
    subgraph "Extension Integration"
        DisableExtExcept["--disable-extensions-except=<extpath>"]
        LoadExt["--load-extension=<extpath>"]
    end
    
    subgraph "Performance & Throttling"
        DisableThrottling["--disable-background-timer-throttling"]
        DisableBackgrounding["--disable-backgrounding"]
        DisableRenderer["--disable-renderer-backgrounding"]
    end
    
    subgraph "Settings-Based Configuration"
        OpenDevTools["--auto-open-devtools-for-tabs"]
        ProxyServer["--proxy-server=<value>"]
        DisableCache["--disable-http-cache"]
        UserDataDir["userDataDir: <path>"]
    end
    
    PuppeteerLaunch["puppeteer.launch({<br/>headless: false,<br/>defaultViewport: null,<br/>args: chromeArgs<br/>})"]
    
    BrowserInstance["Browser Instance"]
    
    NewBrowserFunc --> ChromeArgs
    ChromeArgs --> DisableCORS
    ChromeArgs --> NoSandbox
    ChromeArgs --> DisableWebSecurity
    ChromeArgs --> IgnoreCerts
    ChromeArgs --> DisableExtExcept
    ChromeArgs --> LoadExt
    ChromeArgs --> DisableThrottling
    ChromeArgs --> DisableBackgrounding
    ChromeArgs --> DisableRenderer
    
    ChromeArgs --> OpenDevTools
    ChromeArgs --> ProxyServer
    ChromeArgs --> DisableCache
    
    NewBrowserFunc --> PuppeteerLaunch
    PuppeteerLaunch --> UserDataDir
    PuppeteerLaunch --> BrowserInstance
```

**Chrome Arguments Configuration:**

| Category | Arguments | Purpose |
|----------|-----------|---------|
| CORS & Security | `--disable-features=OutOfBlinkCors`, `--disable-web-security` | Allow cross-origin requests for testing |
| Sandbox | `--no-sandbox`, `--disable-setuid-sandbox` | Required for some Linux environments |
| Extension | `--disable-extensions-except`, `--load-extension` | Load wirebrowser_background.js extension |
| Throttling | `--disable-background-timer-throttling`, `--disable-backgrounding-occluded-windows` | Prevent browser from throttling tabs |
| Network | `--disable-http2`, `--proxy-bypass-list` | Control network behavior |

**Sources:** [src/app/main.js:28-84]()

### Target and Page Management

The browser initialization process manages page lifecycle through event handlers:

```mermaid
sequenceDiagram
    participant Browser as "Puppeteer Browser"
    participant InitBrowser as "initBrowser()"
    participant TargetHandler as "handleNewTarget()"
    participant PagesMgr as "pagesManager"
    participant IdMgr as "idManager"
    participant Extension as "Chrome Extension"
    participant Modules as "Functional Modules"
    
    Browser->>InitBrowser: "browser.on('targetcreated')"
    InitBrowser->>TargetHandler: "Register handler"
    
    Browser->>TargetHandler: "New page target"
    TargetHandler->>TargetHandler: "await target.page()"
    TargetHandler->>TargetHandler: "getTargetId(target)"
    
    alt Target already exists
        TargetHandler->>TargetHandler: "Return (reconnect case)"
    else New target
        TargetHandler->>IdMgr: "nextPageId()"
        IdMgr-->>TargetHandler: "tabId"
        TargetHandler->>Extension: "extSendTabId(browser, targetId, tabId)"
        TargetHandler->>PagesMgr: "add(tabId, targetId, page)"
        
        TargetHandler->>TargetHandler: "Setup page.on('console')"
        TargetHandler->>UIEvents: "dispatch('newPage', tabId)"
        
        TargetHandler->>TargetHandler: "Inject autoexec scripts<br/>(created, before-load, after-load)"
    end
    
    InitBrowser->>Modules: "Stop old modules"
    InitBrowser->>Modules: "new Module(...).run()"
    
    Browser->>InitBrowser: "browser.on('targetdestroyed')"
    InitBrowser->>PagesMgr: "delete(pageId)"
    InitBrowser->>UIEvents: "dispatch('pageClosed', pageId)"
```

**Sources:** [src/app/main.js:87-217]()

## Application Initialization Flow

The complete startup sequence coordinates Electron, Puppeteer, and application modules:

```mermaid
sequenceDiagram
    participant User
    participant Electron as "Electron App"
    participant ElectronMain as "electron/main.js"
    participant AppMain as "app/main.js"
    participant UIEvents
    participant Browser as "Puppeteer Browser"
    participant Renderer as "React GUI"
    
    User->>Electron: "Launch application"
    Electron->>ElectronMain: "app.whenReady()"
    ElectronMain->>ElectronMain: "createWindow()"
    ElectronMain->>Renderer: "Load HTML/JS"
    ElectronMain->>AppMain: "main(win)"
    
    AppMain->>UIEvents: "new UIEvents(window)"
    AppMain->>AppMain: "new SettingsManager(uiEvents)"
    AppMain->>AppMain: "Setup event listeners"
    
    Renderer->>User: "Display GUI (browser not started)"
    
    User->>Renderer: "Click 'Run Browser'"
    Renderer->>UIEvents: "dispatch('runBrowser')"
    UIEvents->>AppMain: "Trigger runBrowser handler"
    
    AppMain->>Browser: "newBrowser(settingsManager)"
    Browser-->>AppMain: "Browser instance"
    
    AppMain->>AppMain: "initBrowser(browser, settingsManager)"
    AppMain->>AppMain: "Register targetcreated/destroyed"
    AppMain->>AppMain: "new Network/Heap/Automation"
    AppMain->>AppMain: "module.run() for each"
    
    AppMain->>Browser: "Wait for extension ready"
    AppMain->>Browser: "Close initial page"
    AppMain->>Browser: "Open new page"
    
    AppMain->>UIEvents: "dispatch('browserRunning')"
    UIEvents->>Renderer: "Update UI state"
    Renderer->>User: "Browser ready indicator"
```

**Sources:** [src/electron/main.js:40-41](), [src/app/main.js:220-234]()

## Renderer Process Structure

The renderer process runs a React application that receives events from the main process and sends user actions back. The GUI structure is detailed in [User Interface](#10), but the key integration points with the main process are:

| Component | IPC Integration | File Reference |
|-----------|----------------|----------------|
| App.jsx | Root component that subscribes to all UI events | src/gui/App.jsx |
| Module UIs | Listen for module-specific events (network.*, heap.*, etc.) | src/gui/modules/* |
| Settings Modal | Sends settings updates via `settings.update` event | src/gui/components/Settings/* |
| Console | Displays `consoleAddData` events from browser pages | src/gui/components/Console.jsx |

The renderer process architecture ensures that all state changes originate from the main process, maintaining a unidirectional data flow pattern.

**Sources:** Based on high-level system diagrams

## Lifecycle and Cleanup

### Browser Reconnection

The application implements automatic browser reconnection to handle unexpected disconnections:

```mermaid
graph TB
    Disconnected["browser.on('disconnected')"]
    CheckRelaunch{"relaunchBrowser<br/>flag set?"}
    
    TryReconnect["Try puppeteer.connect()<br/>with browserWSEndpoint"]
    ReconnectSuccess["Reset pages with<br/>pagesManager.resetPages()"]
    ReinitBrowser["initBrowser(browser, settingsManager, isReconnect=true)"]
    
    ReconnectFail["Connection failed"]
    FlushPages["pagesManager.flush()"]
    NewBrowser["newBrowser(settingsManager)"]
    
    Disconnected --> CheckRelaunch
    CheckRelaunch -->|"Yes"| TryReconnect
    TryReconnect -->|"Success"| ReconnectSuccess
    ReconnectSuccess --> ReinitBrowser
    
    TryReconnect -->|"Failure"| ReconnectFail
    ReconnectFail --> FlushPages
    FlushPages --> NewBrowser
    
    CheckRelaunch -->|"No (during quit)"| End["Exit"]
```

**Reconnection Logic:**
- Stores `cdpWsEndpoint` for reconnection attempts [src/app/main.js:88]()
- First attempts to reconnect to existing browser [src/app/main.js:207]()
- On failure, launches new browser instance [src/app/main.js:211-213]()
- During reconnection, skips duplicate page initialization [src/app/main.js:96-98]()

**Sources:** [src/app/main.js:203-216]()

### Application Shutdown

Proper cleanup occurs through the `quit()` export and Electron lifecycle hooks:

```mermaid
sequenceDiagram
    participant User
    participant Electron as "Electron App"
    participant ElectronMain as "electron/main.js"
    participant AppMain as "app/main.js"
    participant Browser as "Puppeteer Browser"
    
    User->>Electron: "Close window / Cmd+Q / SIGTERM"
    Electron->>ElectronMain: "before-quit event"
    
    alt Not already quitting
        ElectronMain->>ElectronMain: "event.preventDefault()"
        ElectronMain->>AppMain: "await quit()"
        AppMain->>AppMain: "relaunchBrowser = false"
        AppMain->>Browser: "browser.close()"
        Browser-->>AppMain: "Closed"
        AppMain-->>ElectronMain: "Cleanup complete"
        ElectronMain->>ElectronMain: "isQuitting = true"
        ElectronMain->>Electron: "app.quit()"
    else Already quitting
        ElectronMain->>Electron: "Proceed with quit"
    end
    
    Electron->>ElectronMain: "will-quit event"
    Electron->>Electron: "Exit process"
```

**Cleanup Steps:**
1. Set `relaunchBrowser = false` to prevent reconnection [src/app/main.js:238]()
2. Close Puppeteer browser [src/app/main.js:240-241]()
3. Allow Electron to complete shutdown [src/electron/main.js:75-85]()

**Sources:** [src/electron/main.js:75-85](), [src/app/main.js:237-242]()

## File System Organization

The application structure is reflected in the directory layout:

```
src/
├── electron/              # Electron process entry points
│   ├── main.js           # Main process bootstrap
│   ├── preload.js        # IPC bridge (not shown but referenced)
│   └── icon.png          # Application icon
├── app/                  # Application core logic
│   ├── main.js          # Core orchestration
│   ├── ui-events.js     # IPC event bus
│   ├── pages-manager.js # Browser page tracking
│   ├── id-manager.js    # ID generation
│   ├── utils.js         # Shared utilities
│   ├── settings/        # Settings management
│   └── modules/         # Functional modules
│       ├── network/     # Network interception
│       ├── heap/        # Memory analysis
│       └── automation/  # Script execution
├── gui/                 # React renderer process
│   ├── App.jsx         # Root React component
│   ├── components/     # Shared UI components
│   ├── modules/        # Module-specific UI
│   └── themes/         # Styling
└── chrome-extension/    # Browser extension
    └── wirebrowser_background.js
```

This separation ensures clear boundaries between Electron concerns, application logic, and user interface code.

**Sources:** [src/electron/main.js:8-9](), [src/app/main.js:1-17]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/main.js](src/app/main.js)
- [src/app/modules/network/network.js](src/app/modules/network/network.js)

</details>



## Purpose and Scope

This document describes the modular architecture of Wirebrowser's functional modules: Network, Memory (Heap), and Automation. It covers how these modules integrate with the core application, how they are instantiated and managed, what shared infrastructure they receive, and how they communicate through the event bus system.

For details on the Settings Manager, Pages Manager, and ID Manager infrastructure, see [State Management](#3.3). For information on the UI Events communication system, see [State Management](#3.3). For module-specific functionality, see [Network Interceptor](#4), [Memory Analysis](#5), and [Automation](#6).

---

## Module Architecture Overview

Wirebrowser's functional modules follow a common architectural pattern: all modules extend a `BaseModule` class and receive a standardized set of shared infrastructure components at instantiation. This design enables loose coupling while providing consistent access to browser control, state management, and inter-component communication.

### Module Class Hierarchy

```mermaid
classDiagram
    class BaseModule {
        +UIEvents uiEvents
        +PagesManager pagesManager
        +SettingsManager settingsManager
        +IdManager idManager
        +Browser browser
        +run()
        +stop()
    }
    
    class Network {
        +Map pendingRequests
        +Map requestsList
        +Map pendingUserRequests
        +run()
        +stop()
        +handleNewTarget(target)
        +onRequest(req)
        +onResponse(res)
        +isRequestInScope(req)
    }
    
    class Heap {
        +run()
        +stop()
    }
    
    class Automation {
        +run()
        +stop()
    }
    
    BaseModule <|-- Network
    BaseModule <|-- Heap
    BaseModule <|-- Automation
```

**Sources:** [src/app/modules/network/network.js:1-5](), [src/app/base-module.js]()

---

## Module Instantiation and Lifecycle

### Instantiation Flow

Modules are instantiated in `main.js` during browser initialization. Each module receives the same five shared infrastructure components:

```mermaid
sequenceDiagram
    participant main as "main.js::initBrowser"
    participant Network
    participant Heap
    participant Automation
    participant UIEvents
    
    main->>Network: "new Network(uiEvents, pagesManager, settingsManager, idManager, browser)"
    Network->>BaseModule: "Store infrastructure references"
    main->>Network: "run()"
    Network->>UIEvents: "Register event handlers"
    
    main->>Heap: "new Heap(uiEvents, pagesManager, settingsManager, idManager, browser)"
    Heap->>BaseModule: "Store infrastructure references"
    main->>Heap: "run()"
    Heap->>UIEvents: "Register event handlers"
    
    main->>Automation: "new Automation(uiEvents, pagesManager, settingsManager, idManager, browser)"
    Automation->>BaseModule: "Store infrastructure references"
    main->>Automation: "run()"
    Automation->>UIEvents: "Register event handlers"
```

The instantiation process occurs in [src/app/main.js:165-169]():

```javascript
for (const module of [Network, Heap, Automation]) {
  const m = new module(uiEvents, pagesManager, settingsManager, idManager, browser);
  m.run();
  loadedModules.push(m);
}
```

**Sources:** [src/app/main.js:165-169](), [src/app/main.js:20-25]()

---

### Module Lifecycle Methods

Each module must implement two lifecycle methods:

| Method | Purpose | Called By | Responsibility |
|--------|---------|-----------|----------------|
| `run()` | Initialize module | `main.js` during browser initialization | Register event handlers, set up internal state, attach browser event listeners |
| `stop()` | Clean up module | `main.js` during reconnection or shutdown | Unregister event handlers, clear state, detach browser listeners |

### Stop and Restart Pattern

Modules are stopped and restarted when the browser reconnects. The `loadedModules` array tracks active modules for cleanup:

```mermaid
graph TB
    BrowserDisconnect["Browser 'disconnected' event"]
    StopModules["Stop all modules in loadedModules[]"]
    ClearArray["loadedModules = []"]
    InitBrowser["initBrowser() called"]
    RestartModules["Re-instantiate and run modules"]
    
    BrowserDisconnect --> StopModules
    StopModules --> ClearArray
    ClearArray --> InitBrowser
    InitBrowser --> RestartModules
    
    StopModules -.calls.-> ModuleStop["module.stop() for each"]
```

Implementation in [src/app/main.js:161-169]():

```javascript
for (const m of loadedModules) {
  m.stop();
}
loadedModules = [];
for (const module of [Network, Heap, Automation]) {
  const m = new module(uiEvents, pagesManager, settingsManager, idManager, browser);
  m.run();
  loadedModules.push(m);
}
```

**Sources:** [src/app/main.js:161-169](), [src/app/main.js:203-216]()

---

## Shared Infrastructure Components

All modules receive five infrastructure components at instantiation. These provide access to browser control, state management, communication, and utility functions.

### Infrastructure Component Reference

```mermaid
graph TB
    subgraph "Module Instance"
        Module["BaseModule-derived module"]
    end
    
    subgraph "Shared Infrastructure"
        UIEvents["UIEvents<br/>Event bus for IPC"]
        PagesManager["PagesManager<br/>Tab-to-page mapping"]
        SettingsManager["SettingsManager<br/>Configuration access"]
        IdManager["IdManager<br/>Unique ID generation"]
        Browser["Browser<br/>Puppeteer browser instance"]
    end
    
    Module -->|"this.uiEvents"| UIEvents
    Module -->|"this.pagesManager"| PagesManager
    Module -->|"this.settingsManager"| SettingsManager
    Module -->|"this.idManager"| IdManager
    Module -->|"this.browser"| Browser
```

| Component | Type | Purpose | Common Usage |
|-----------|------|---------|--------------|
| `uiEvents` | `UIEvents` | Bidirectional event communication with renderer process | Register event handlers with `.on()`, dispatch events with `.dispatch()` |
| `pagesManager` | `PagesManager` | Track browser pages and map tabIds to Puppeteer page objects | Retrieve page by tabId or targetId |
| `settingsManager` | `SettingsManager` | Access global and module-specific configuration | Read settings, apply module-specific rules |
| `idManager` | `IdManager` | Generate unique identifiers | Create IDs for requests, responses, pages |
| `browser` | Puppeteer Browser | Control browser instance | Attach to browser events, access targets |

**Sources:** [src/app/main.js:166]()

---

## Module Communication Pattern

Modules interact with the UI and each other exclusively through the `UIEvents` bus. This enables loose coupling and supports the Electron IPC boundary between main and renderer processes.

### Event Registration Pattern

Each module's `run()` method registers event handlers for commands from the UI:

```mermaid
sequenceDiagram
    participant Module as "Module.run()"
    participant UIEvents
    participant Handler as "Module method"
    
    Module->>UIEvents: "uiEvents.on('network.sendUserRequest', handler)"
    Module->>UIEvents: "uiEvents.on('network.continueRequest', handler)"
    Module->>UIEvents: "uiEvents.on('network.dropRequest', handler)"
    
    Note over Module,UIEvents: "Module listens for UI commands"
    
    UIEvents->>Handler: "Event triggered from UI"
    Handler->>UIEvents: "uiEvents.dispatch('network.newResponse', data)"
    
    Note over Handler,UIEvents: "Module reports results back to UI"
```

Example from Network module [src/app/modules/network/network.js:27-51]():

```javascript
this.uiEvents.on("network.sendUserRequest", async (request, respond) => {
  const vars = this.settingsManager.settings?.global?.variables || {};
  const req = new Request(request);
  const rdata = {
    method: req.method,
    url: req.vurl(vars),
    headers: req.vheaders(vars),
    data: req.vdata(vars)
  }
  const reqId = this.idManager.nextUserRequestId();
  try {
    const req = gotSend(rdata);
    this.pendingUserRequests.set(reqId, req);
    respond("network.sendUserRequestExecuted", reqId);
    const resp = await req;
    respond("network.sendUserRequestDone", gotToResponse(resp));
  } catch (e) {
    if (e.name !== 'CancelError') {
      this.uiEvents.dispatch("Error", `Failed to send request to ${rdata.url}`);
      respond("network.sendUserRequestDone", null);
    }
  } finally {
    this.pendingUserRequests.delete(reqId);
  }
});
```

**Sources:** [src/app/modules/network/network.js:18-119]()

---

### Event Cleanup in stop()

The `stop()` method must unregister all event handlers to prevent memory leaks and ensure clean module restarts:

```javascript
stop = () => {
  for (const e of this.uiEvents.getRegisteredEvents()) {
    if (e.startsWith("network.")) {
      this.uiEvents.off(e);
    }
  }
  try {
    this.browser.off("targetcreated");
  } catch { }
}
```

This pattern removes all handlers with a specific prefix and cleans up browser event listeners.

**Sources:** [src/app/modules/network/network.js:122-131]()

---

## Module Integration Points

### Browser Event Integration

Modules can attach to Puppeteer browser-level events to respond to browser lifecycle changes:

```mermaid
graph LR
    Browser["Puppeteer Browser"]
    targetcreated["'targetcreated' event"]
    Module["Module.handleNewTarget()"]
    Page["Puppeteer Page"]
    Interception["Set up page-level hooks"]
    
    Browser -->|emits| targetcreated
    targetcreated --> Module
    Module --> Page
    Page --> Interception
```

Example from Network module [src/app/modules/network/network.js:12-17]():

```javascript
this.browser.on("targetcreated", this.handleNewTarget);
for (let t of this.browser.targets()) {
  if (t.type() === 'page') {
    this.handleNewTarget(t)
  }
}
```

The `handleNewTarget` method sets up page-level hooks when new tabs are created [src/app/modules/network/network.js:169-178]():

```javascript
handleNewTarget = async (target) => {
  if (target.type() != 'page') {
    return;
  }
  const page = await target.page();
  await page.setRequestInterception(true);

  page.on('response', this.onResponse);
  page.on('request', this.onRequest);
}
```

**Sources:** [src/app/modules/network/network.js:12-17](), [src/app/modules/network/network.js:169-178]()

---

### Settings Access Pattern

Modules read configuration through `this.settingsManager.settings`:

```javascript
const scopeSettings = this.settingsManager.settings.network.interceptor.scope;
const urlsInScope = scopeSettings?.prefixes;
const blockSettings = this.settingsManager.settings.network.interceptor.blockFilters;
```

Settings structure:
- `settings.global.*` - Global browser configuration and variables
- `settings.network.*` - Network module configuration
- `settings.automation.*` - Automation module configuration
- `settings.heap.*` - Memory module configuration

**Sources:** [src/app/modules/network/network.js:149](), [src/app/modules/network/network.js:197]()

---

### PagesManager Integration

Modules use `PagesManager` to map between browser pages and tabIds:

```javascript
// Get page metadata by Puppeteer page object
const page = this.pagesManager.getByPage(req.frame().page());

// Access pageId for scoping
const eventData = new Request({
  id: reqId,
  pageId: `${page.pageId || 'unknown'}`,
  // ...
});
```

This enables modules to scope actions to specific tabs and report events with proper page identification.

**Sources:** [src/app/modules/network/network.js:190-192](), [src/app/modules/network/network.js:218-228]()

---

### IdManager Integration

Modules use `IdManager` to generate unique identifiers for trackable entities:

| Method | Purpose | Used By |
|--------|---------|---------|
| `nextPageId()` | Generate unique page/tab ID | `main.js` when creating new tabs |
| `nextRequestId()` | Generate unique network request ID | Network module for HTTP requests |
| `nextUserRequestId()` | Generate unique user-initiated request ID | Network module for manual API requests |

Example from Network module [src/app/modules/network/network.js:36]():

```javascript
const reqId = this.idManager.nextUserRequestId();
```

**Sources:** [src/app/modules/network/network.js:36](), [src/app/modules/network/network.js:215]()

---

## Module State Management

Each module maintains internal state separately. There is no shared state object between modules; coordination happens exclusively through events and the shared infrastructure components.

### Network Module State

The Network module maintains three state maps:

```javascript
this.pendingRequests = new Map();      // Puppeteer request interception state
this.requestsList = new Map();         // Active intercepted requests
this.pendingUserRequests = new Map();  // User-initiated API requests
```

**Sources:** [src/app/modules/network/network.js:8-10]()

---

## Module Registration List

The three core functional modules and their primary responsibilities:

| Module | Import Path | Primary Responsibilities |
|--------|-------------|-------------------------|
| `Network` | `#src/app/modules/network/network.js` | HTTP request/response interception, blocking, modification, replay |
| `Heap` | `#src/app/modules/heap/heap.js` | Live object search, heap snapshots, BDHS origin tracing, object similarity analysis |
| `Automation` | `#src/app/modules/automation/automation.js` | Script execution (browser-side and Node-side), auto-exec injection, variable substitution |

**Sources:** [src/app/main.js:2-4](), [src/app/main.js:165]()

---

## Module Loading Sequence

Complete initialization sequence when browser starts:

```mermaid
sequenceDiagram
    participant main as "main.js"
    participant Browser as "Puppeteer Browser"
    participant Network
    participant Heap
    participant Automation
    participant Extension as "Chrome Extension"
    
    main->>Browser: "puppeteer.launch()"
    main->>main: "initBrowser(browser, settingsManager)"
    
    main->>Browser: "browser.on('targetcreated', handler)"
    main->>Browser: "browser.on('targetdestroyed', handler)"
    
    loop For each module [Network, Heap, Automation]
        main->>Network: "new Network(...infrastructure)"
        main->>Network: "run()"
        Network->>Network: "Register UIEvents handlers"
        Network->>Browser: "Register browser event handlers"
    end
    
    main->>Extension: "Wait for extension ready (getExtWorker)"
    main->>Browser: "Close initial page, open new page"
    
    Note over main,Browser: "Browser ready, modules active"
```

**Sources:** [src/app/main.js:28-85](), [src/app/main.js:87-217]()

---

## Summary

The Wirebrowser module system provides:

1. **Base class pattern** - All modules extend `BaseModule` with standardized lifecycle methods
2. **Dependency injection** - Five shared infrastructure components injected at instantiation
3. **Event-driven communication** - Loose coupling through `UIEvents` bus
4. **Lifecycle management** - Coordinated start/stop during browser connection/reconnection
5. **Isolation with coordination** - Modules maintain separate state but coordinate through shared infrastructure

This architecture enables independent module development while providing consistent access to browser control, configuration, and communication channels.

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/id-manager.js](src/app/id-manager.js)
- [src/app/main.js](src/app/main.js)
- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



This document describes the core state management infrastructure in Wirebrowser. State is coordinated by four primary components: the **Settings Manager** (persistent configuration), **Pages Manager** (browser page tracking), **ID Manager** (unique identifier generation), and **UI Events Bus** (event-driven communication). These components provide shared infrastructure used by all functional modules (Network, Memory, Automation) and the UI layer.

For information about module-specific settings configuration, see [Module Settings](#9.2). For details on the Settings UI interface, see [Settings UI](#9.3).

## State Management Components

Wirebrowser's state is managed by four singleton-like components instantiated in [src/app/main.js:21-24]():

| Component | Purpose | Lifecycle | Shared With |
|-----------|---------|-----------|-------------|
| `SettingsManager` | Persistent configuration storage and retrieval | Application lifetime | All modules, UI |
| `PagesManager` | Browser page and CDP session tracking | Browser lifetime | All modules |
| `IdManager` | Unique identifier generation | Application lifetime | All modules |
| `UIEvents` | Event-based IPC communication | Application lifetime | All modules, UI |

Sources: [src/app/main.js:1-243]()

### Component Instantiation and Initialization

```mermaid
graph TB
    MainInit["main.js:main()"]
    CreateUIEvents["new UIEvents(window)"]
    CreateSettings["new SettingsManager(uiEvents)"]
    CreatePages["new PagesManager()"]
    CreateIds["new IdManager()"]
    
    BrowserLaunch["newBrowser(settingsManager)"]
    InitBrowser["initBrowser()"]
    
    CreateModules["Initialize Network, Heap, Automation"]
    PassDeps["Pass: uiEvents, pagesManager,<br/>settingsManager, idManager, browser"]
    
    MainInit --> CreateUIEvents
    CreateUIEvents --> CreateSettings
    MainInit --> CreatePages
    MainInit --> CreateIds
    
    MainInit --> BrowserLaunch
    BrowserLaunch --> InitBrowser
    
    InitBrowser --> CreateModules
    CreateModules --> PassDeps
    
    PassDeps -.injected into.-> NetworkModule["Network module"]
    PassDeps -.injected into.-> HeapModule["Heap module"]
    PassDeps -.injected into.-> AutoModule["Automation module"]
```

**Component Initialization Order:**

1. `UIEvents` created first with Electron window reference [src/app/main.js:221]()
2. `SettingsManager` created with `UIEvents` dependency [src/app/main.js:222]()
3. `PagesManager` and `IdManager` created as stateless instances [src/app/main.js:21-22]()
4. All four components injected into each module during browser initialization [src/app/main.js:166]()

Sources: [src/app/main.js:220-234](), [src/app/main.js:165-169]()

## Settings Manager

The `SettingsManager` provides persistent configuration storage using `lowdb`, a JSON file-based database. It manages both global settings (browser configuration, variables) and module-specific settings (network interception rules, automation scripts).

### Settings Structure

```mermaid
graph TB
    SettingsRoot["settings"]
    
    GlobalSettings["global"]
    BrowserSettings["browser"]
    VariablesSettings["variables"]
    
    NetworkSettings["network"]
    InterceptorSettings["interceptor"]
    ScopeSettings["scope"]
    BlockFilters["blockFilters"]
    
    MemorySettings["memory"]
    MemoryHelp["visibleHelpTabs"]
    
    AutoSettings["automation"]
    AutoScripts["scripts.files"]
    PptrScripts["pptrscripts.files"]
    AutoHelp["visibleHelpTabs"]
    
    ApiCollSettings["apicollection"]
    ApiHelp["visibleHelpTabs"]
    
    SettingsRoot --> GlobalSettings
    SettingsRoot --> NetworkSettings
    SettingsRoot --> MemorySettings
    SettingsRoot --> AutoSettings
    SettingsRoot --> ApiCollSettings
    
    GlobalSettings --> BrowserSettings
    GlobalSettings --> VariablesSettings
    
    BrowserSettings --> OpenDevTools["openDevTools: boolean"]
    BrowserSettings --> ProxyServer["proxyServer: string"]
    BrowserSettings --> DataDir["dataDir: string"]
    BrowserSettings --> DisableCache["disableCache: boolean"]
    
    NetworkSettings --> InterceptorSettings
    InterceptorSettings --> ScopeSettings
    InterceptorSettings --> BlockFilters
    
    MemorySettings --> MemoryHelp
    AutoSettings --> AutoScripts
    AutoSettings --> PptrScripts
    AutoSettings --> AutoHelp
    ApiCollSettings --> ApiHelp
```

**Default Configuration:** All settings have defaults defined in [src/app/settings/defaults.js:1-58](). The default structure includes:

- `settings.global.browser`: Browser launch configuration [src/app/settings/defaults.js:51-55]()
- `settings.network.interceptor`: Network interception rules [src/app/settings/defaults.js:3-30]()
- `settings.memory.visibleHelpTabs`: Memory module help visibility [src/app/settings/defaults.js:32-38]()
- `settings.automation`: Script storage and help tabs [src/app/settings/defaults.js:39-44]()

Sources: [src/app/settings/defaults.js:1-60]()

### Settings Consumption Patterns

Settings are consumed directly by modules through the injected `settingsManager` instance:

| Consumer | Settings Path | Usage |
|----------|--------------|-------|
| Browser Launch | `settings.global.browser.*` | Chrome arguments for DevTools, proxy, cache [src/app/main.js:56-66]() |
| Auto-exec Scripts | `settings.automation.scripts.files` | Injected at page lifecycle events [src/app/main.js:131-139]() |
| Variable Access | `settings.global.variables` | Passed to script evaluation contexts [src/app/main.js:130]() |
| Network Module | `settings.network.interceptor.*` | Request interception scope and rules |
| Memory Module | `settings.memory.*` | UI help tab visibility |

Sources: [src/app/main.js:56-156]()

### Settings Persistence and Updates

```mermaid
sequenceDiagram
    participant UI as "Settings UI Component"
    participant UIEvents as "UIEvents Bus"
    participant SettingsMgr as "SettingsManager"
    participant LowDB as "lowdb (JSON file)"
    participant Consumers as "Modules/Browser"
    
    UI->>UIEvents: updateSettings event
    UIEvents->>SettingsMgr: Update path & value
    SettingsMgr->>LowDB: Write to disk
    SettingsMgr->>UIEvents: settings.updated event
    UIEvents->>UI: Refresh UI state
    
    Note over Consumers: Some settings require<br/>browser restart
    
    UI->>UIEvents: restartBrowser event
    UIEvents->>Consumers: Close and relaunch browser
    Consumers->>SettingsMgr: Read updated settings
```

The `SettingsManager` automatically persists changes to disk using `lowdb`. Settings updates flow through the UI Events bus, allowing reactive updates across the application. Browser-level settings (proxy, DevTools, cache) require a browser restart to take effect [src/gui/components/settings-modal.jsx:115-118]().

Sources: [src/gui/components/settings-modal.jsx:163-225](), [src/app/main.js:224-233]()

## Pages Manager

The `PagesManager` maintains the mapping between browser pages, Puppeteer instances, CDP sessions, and internal page identifiers. Each tracked page includes a `Debugger` instance for CDP protocol access.

### Page Tracking Data Structure

Each entry in `PagesManager.pages` Map contains:

```javascript
{
  pageId: string,        // Internal identifier (e.g., "1", "2")
  targetId: string,      // Chrome DevTools target ID
  page: Page,           // Puppeteer Page instance
  debugger: Debugger    // CDP session wrapper
}
```

Sources: [src/app/pages-manager.js:8-14]()

### Page Lifecycle Management

```mermaid
sequenceDiagram
    participant Browser
    participant MainJS as "main.js"
    participant IdMgr as "IdManager"
    participant PagesMgr as "PagesManager"
    participant Extension as "Chrome Extension"
    participant UIEvents as "UIEvents"
    participant Modules as "Network/Memory/Automation"
    
    Browser->>MainJS: targetcreated event
    MainJS->>Browser: target.page()
    Browser-->>MainJS: Puppeteer Page instance
    
    MainJS->>IdMgr: nextPageId()
    IdMgr-->>MainJS: pageId (e.g., 1)
    
    MainJS->>Extension: extSendTabId(targetId, pageId)
    
    MainJS->>PagesMgr: add(pageId, targetId, page)
    PagesMgr->>PagesMgr: Create Debugger instance
    
    MainJS->>UIEvents: dispatch('newPage', pageId)
    UIEvents->>Modules: Notify modules of new page
    
    Note over Browser: Page closed by user
    
    Browser->>MainJS: targetdestroyed event
    MainJS->>PagesMgr: getByPage(page)
    PagesMgr-->>MainJS: Page entry
    MainJS->>PagesMgr: delete(pageId)
    MainJS->>UIEvents: dispatch('pageClosed', pageId)
```

**Page Creation Flow:** When a new browser page is created, the system:
1. Generates a unique `pageId` via `IdManager` [src/app/main.js:100]()
2. Sends `pageId` to Chrome extension for coordination [src/app/main.js:101]()
3. Registers page with `PagesManager` [src/app/main.js:102]()
4. Creates a `Debugger` instance automatically [src/app/pages-manager.js:13]()
5. Dispatches `newPage` event to UI and modules [src/app/main.js:128]()

**Page Cleanup:** When a page closes, the entry is removed from `PagesManager` and a `pageClosed` event is dispatched [src/app/main.js:185-195]().

Sources: [src/app/main.js:89-157](), [src/app/main.js:185-201](), [src/app/pages-manager.js:3-54]()

### Page Retrieval Methods

The `PagesManager` provides multiple lookup methods:

| Method | Parameter | Returns | Use Case |
|--------|-----------|---------|----------|
| `get(pageId)` | Internal page ID | Page entry | Direct lookup by ID [src/app/pages-manager.js:17-19]() |
| `getByPage(page)` | Puppeteer Page | Page entry | Reverse lookup from Puppeteer instance [src/app/pages-manager.js:25-31]() |
| `getByTargetId(targetId)` | Chrome target ID | Page entry | CDP target to page mapping [src/app/pages-manager.js:33-39]() |

**Browser Reconnection:** After a browser disconnect/reconnect, `resetPages()` re-establishes Puppeteer Page instances while preserving the same `pageId` and `targetId` mappings [src/app/pages-manager.js:47-53]().

Sources: [src/app/pages-manager.js:3-54]()

## ID Manager

The `IdManager` provides centralized unique identifier generation for pages and requests. It maintains simple counters that increment for each new entity.

### ID Generation

```mermaid
graph LR
    IdManager["IdManager"]
    
    PageCounter["pageId counter"]
    RequestCounter["requestId counter"]
    UserRequestCounter["userRequestId counter"]
    
    IdManager --> PageCounter
    IdManager --> RequestCounter
    IdManager --> UserRequestCounter
    
    PageCounter --> NextPageId["nextPageId()"]
    RequestCounter --> NextRequestId["nextRequestId()"]
    UserRequestCounter --> NextUserRequestId["nextUserRequestId()"]
    
    NextPageId -.generates.-> PageIds["1, 2, 3, ..."]
    NextRequestId -.generates.-> RequestIds["1, 2, 3, ..."]
    NextUserRequestId -.generates.-> UserRequestIds["1, 2, 3, ..."]
```

The `IdManager` maintains three independent counter sequences:

1. **Page IDs** (`pageId`): Assigned to each new browser page/tab [src/app/id-manager.js:9-11]()
2. **Request IDs** (`requestId`): Assigned to intercepted network requests
3. **User Request IDs** (`userRequestId`): Assigned to manually created/replayed requests

Each counter starts at 0 and increments on each call to the corresponding `next*()` method.

Sources: [src/app/id-manager.js:1-22]()

### ID Usage Patterns

| ID Type | Generated By | Used For | Consumer Modules |
|---------|--------------|----------|------------------|
| `pageId` | `nextPageId()` | Page tracking, UI display, event correlation | All modules, UI |
| `requestId` | `nextRequestId()` | Network request tracking, response correlation | Network module |
| `userRequestId` | `nextUserRequestId()` | Manual request identification, API collection | Network module, API Collection |

The `IdManager` is stateless and deterministic - IDs are assigned sequentially in order of creation. This simplicity ensures no collisions and predictable identifier generation.

Sources: [src/app/id-manager.js:1-22](), [src/app/main.js:100]()

## UI Events Bus

The `UIEvents` class provides an event-driven communication layer between the Electron main process (Node.js) and renderer process (React GUI), as well as inter-module communication within the main process.

### Event Communication Architecture

```mermaid
graph TB
    subgraph "Renderer Process (React GUI)"
        UIComponents["UI Components"]
        GlobalContext["Global Context"]
        DispatchAPI["dispatchGlobalApiEvent()"]
        ListenAPI["useEffect(() => listen())"]
    end
    
    subgraph "IPC Bridge"
        IPC["Electron IPC"]
    end
    
    subgraph "Main Process (Node.js)"
        UIEvents["UIEvents instance"]
        EventMap["Event handlers Map"]
        
        SettingsMgr2["SettingsManager"]
        NetworkMod["Network Module"]
        HeapMod["Heap Module"]
        AutoMod["Automation Module"]
    end
    
    UIComponents --> DispatchAPI
    DispatchAPI --> IPC
    
    IPC --> UIEvents
    UIEvents --> EventMap
    
    EventMap --> SettingsMgr2
    EventMap --> NetworkMod
    EventMap --> HeapMod
    EventMap --> AutoMod
    
    SettingsMgr2 -.dispatch.-> UIEvents
    NetworkMod -.dispatch.-> UIEvents
    HeapMod -.dispatch.-> UIEvents
    AutoMod -.dispatch.-> UIEvents
    
    UIEvents --> IPC
    IPC --> ListenAPI
    ListenAPI --> GlobalContext
    GlobalContext --> UIComponents
```

**Bidirectional Flow:**
- **UI → Main:** User actions dispatch events through `dispatchGlobalApiEvent()` → IPC → `UIEvents.on()` handlers
- **Main → UI:** Modules dispatch events via `UIEvents.dispatch()` → IPC → React components listen and update state

Sources: [src/app/ui-events.js]() (not provided but referenced), [src/app/main.js:221-234]()

### Event Categories

Events can be categorized by their flow direction and purpose:

| Category | Direction | Example Events | Purpose |
|----------|-----------|----------------|---------|
| Browser Control | UI → Main | `runBrowser`, `restartBrowser` | Launch/restart browser [src/app/main.js:224-233]() |
| Page Lifecycle | Main → UI | `newPage`, `pageClosed` | Notify UI of page changes [src/app/main.js:128](), [src/app/main.js:194]() |
| Console Output | Main → UI | `consoleAddData` | Forward browser console messages [src/app/main.js:123-126]() |
| Network Events | Main → UI | `network.newRequest`, `network.newResponse` | Display intercepted traffic |
| Memory Events | Main → UI | Memory analysis results | Display heap search findings |
| Settings Updates | UI → Main | Settings change events | Update persistent configuration |

Sources: [src/app/main.js:104-234](), [src/gui/components/settings-modal.jsx:6]()

### Console Event Integration Example

The console event flow demonstrates how `UIEvents` bridges browser output to the UI:

1. Browser page emits `console` event [src/app/main.js:104]()
2. Main process handler serializes console arguments [src/app/main.js:105-121]()
3. Handler dispatches `consoleAddData` event via `UIEvents` [src/app/main.js:123-126]()
4. UI listens for event and updates Console component
5. Console displays output with associated `pageId` for filtering

Sources: [src/app/main.js:104-127]()

## State Coordination Patterns

### Settings Propagation Pattern

```mermaid
sequenceDiagram
    participant User
    participant SettingsUI as "Settings Modal"
    participant UIEvents
    participant SettingsMgr as "SettingsManager"
    participant Browser
    participant Module as "Network/Memory/Automation"
    
    User->>SettingsUI: Modify setting
    SettingsUI->>UIEvents: updateSettings event
    UIEvents->>SettingsMgr: Store new value
    SettingsMgr->>SettingsMgr: Write to lowdb
    
    alt Browser-level setting changed
        User->>SettingsUI: Click "Restart Browser"
        SettingsUI->>UIEvents: restartBrowser event
        UIEvents->>Browser: Close browser
        Browser->>Browser: Relaunch with new settings
    else Module-level setting changed
        SettingsMgr->>Module: Module reads on next operation
    end
```

Settings changes follow a **pull model** for most module settings - modules read the current settings from `settingsManager.settings` when needed. Browser-level settings require explicit restart to apply [src/gui/components/settings-modal.jsx:115-118]().

Sources: [src/gui/components/settings-modal.jsx:163-225](), [src/app/main.js:28-85]()

### Page Tracking Coordination

All three components coordinate for page management:

1. **IdManager** generates unique `pageId` [src/app/main.js:100]()
2. **PagesManager** stores mapping and creates `Debugger` [src/app/main.js:102]()
3. **UIEvents** broadcasts `newPage` event to all listeners [src/app/main.js:128]()
4. Modules receive event and can retrieve page via `pagesManager.get(pageId)`

This pattern ensures:
- Unique identifiers across all pages
- Centralized page instance storage
- Decoupled notification to interested parties
- Consistent page lookup interface for all modules

Sources: [src/app/main.js:89-128]()

### State Component Dependencies

```mermaid
graph TB
    UIEvents_Instance["UIEvents<br/>(window)"]
    Settings_Instance["SettingsManager<br/>(uiEvents)"]
    Pages_Instance["PagesManager<br/>()"]
    Ids_Instance["IdManager<br/>()"]
    
    Browser_["Browser Control"]
    Modules_["Functional Modules"]
    UI_["React UI"]
    
    UIEvents_Instance -.injected into.-> Settings_Instance
    
    UIEvents_Instance --> Modules_
    Settings_Instance --> Modules_
    Pages_Instance --> Modules_
    Ids_Instance --> Modules_
    
    UIEvents_Instance --> Browser_
    Settings_Instance --> Browser_
    
    UIEvents_Instance --> UI_
    Settings_Instance -.read by.-> UI_
    Pages_Instance -.queried by.-> Modules_
    Ids_Instance -.called by.-> Browser_
    
    Settings_Instance -.persists to.-> Disk["lowdb JSON file"]
```

**Dependency Hierarchy:**
1. `UIEvents` has no dependencies (requires only Electron window)
2. `SettingsManager` depends on `UIEvents` for event communication
3. `PagesManager` and `IdManager` are stateless, no dependencies
4. All modules receive all four components via constructor injection [src/app/main.js:166]()

This design ensures:
- Clear initialization order
- No circular dependencies
- Testable components through dependency injection
- Shared infrastructure without tight coupling

Sources: [src/app/main.js:165-169](), [src/app/main.js:220-222]()

---

# Page: Network Interceptor

# Network Interceptor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/wirebrowser-interceptor.png](docs/screenshots/wirebrowser-interceptor.png)
- [src/app/modules/network/network.js](src/app/modules/network/network.js)

</details>



## Purpose and Scope

The Network Interceptor is Wirebrowser's HTTP traffic manipulation system. It intercepts, inspects, blocks, modifies, and replays HTTP requests and responses in real-time using Puppeteer's request interception capabilities built on the Chrome DevTools Protocol (CDP).

This page covers the core interception engine, request/response lifecycle, scope filtering, and blocking mechanisms. For details on the Request and Response data models and serialization formats, see [Request and Response Models](#4.1). For configuration of interception rules, scope, and filters, see [Interception Rules](#4.2). For the UI component used to view and edit requests, see [Request Editor](#4.3).

---

## Architecture Overview

The Network Interceptor operates as a module within the Electron main process, integrating with Puppeteer to control browser traffic. It maintains state for pending requests, dispatches events to the UI via the UI Events bus, and executes actions based on configured rules.

### High-Level Network Interception Flow

```mermaid
graph TB
    subgraph Browser["Chromium Browser Instance"]
        Page["Puppeteer Page"]
        ReqEvent["'request' event"]
        RespEvent["'response' event"]
    end
    
    subgraph NetworkModule["Network Module (network.js)"]
        NetworkClass["Network class"]
        OnRequest["onRequest()"]
        OnResponse["onResponse()"]
        IsInScope["isRequestInScope()"]
        HandleTarget["handleNewTarget()"]
        RequestsList["requestsList Map"]
        PendingRequests["pendingUserRequests Map"]
    end
    
    subgraph StateManagers["Shared Infrastructure"]
        SettingsMgr["Settings Manager"]
        PagesMgr["Pages Manager"]
        IdMgr["ID Manager"]
        UIEvents["UI Events Bus"]
    end
    
    subgraph UI["React UI (Renderer Process)"]
        NetworkUI["Network UI Component"]
    end
    
    Page -->|fires| ReqEvent
    Page -->|fires| RespEvent
    ReqEvent --> OnRequest
    RespEvent --> OnResponse
    
    OnRequest --> IsInScope
    IsInScope -->|check scope settings| SettingsMgr
    IsInScope -->|yes| RequestsList
    IsInScope -->|no, continue unchanged| Page
    
    OnRequest -->|generate ID| IdMgr
    OnRequest -->|get page info| PagesMgr
    OnRequest -->|check block filters| SettingsMgr
    OnRequest -->|dispatch event| UIEvents
    
    UIEvents -->|network.newRequest| NetworkUI
    UIEvents -->|network.newResponse| NetworkUI
    
    OnResponse --> RequestsList
    OnResponse --> UIEvents
    
    HandleTarget -->|set interception| Page
    NetworkClass -->|manages| RequestsList
    NetworkClass -->|manages| PendingRequests
    
    UIEvents -->|network.continueRequest| NetworkClass
    UIEvents -->|network.dropRequest| NetworkClass
    UIEvents -->|network.respondToRequest| NetworkClass
    UIEvents -->|network.sendUserRequest| NetworkClass
```

**Sources:** [src/app/modules/network/network.js:1-253]()

---

## Network Module Class

The `Network` class extends `BaseModule` and serves as the primary controller for request interception. It is instantiated by the main process and coordinates with other system components.

### Class Structure

| Property | Type | Purpose |
|----------|------|---------|
| `pendingRequests` | `Map` | Tracks requests awaiting continuation decisions |
| `requestsList` | `Map<string, Object>` | Maps Puppeteer request IDs to internal request objects with custom IDs |
| `pendingUserRequests` | `Map<number, Object>` | Tracks manually-sent requests initiated from the UI |
| `browser` | Puppeteer Browser | Browser instance from main process |
| `pagesManager` | PagesManager | Tracks page-to-tabId mappings |
| `settingsManager` | SettingsManager | Provides interception configuration |
| `idManager` | IDManager | Generates unique request IDs |
| `uiEvents` | UIEvents | Event bus for main-renderer communication |

### Lifecycle Methods

The module implements two key lifecycle methods:

**`run()`** [src/app/modules/network/network.js:7-119]()
- Initializes state maps
- Registers event listeners on the browser instance
- Attaches to existing browser targets
- Registers UI event handlers for request manipulation

**`stop()`** [src/app/modules/network/network.js:122-131]()
- Unregisters all `network.*` UI events
- Detaches browser event listeners
- Cleans up resources

**Sources:** [src/app/modules/network/network.js:5-131]()

---

## Request Lifecycle

The following sequence diagram illustrates the complete lifecycle of an intercepted request, from browser initiation through response delivery.

### Request/Response Interception Sequence

```mermaid
sequenceDiagram
    participant Browser as "Puppeteer Page"
    participant OnRequest as "onRequest()"
    participant IsInScope as "isRequestInScope()"
    participant Settings as "Settings Manager"
    participant IdMgr as "ID Manager"
    participant RequestsList as "requestsList Map"
    participant UIEvents as "UI Events Bus"
    participant UI as "Network UI"
    participant OnResponse as "onResponse()"
    
    Browser->>OnRequest: 'request' event fires
    OnRequest->>IsInScope: Check if request should be intercepted
    IsInScope->>Settings: Read network.interceptor.scope
    
    alt Request out of scope
        IsInScope-->>OnRequest: false
        OnRequest->>Browser: req.continue() - pass through
    else Request in scope
        IsInScope-->>OnRequest: true
        OnRequest->>Settings: Read network.interceptor.blockFilters
        OnRequest->>IdMgr: Generate unique request ID
        OnRequest->>RequestsList: Store {req, id} mapping
        
        alt Block filter matches
            OnRequest->>UIEvents: Dispatch network.newRequest (blocked=true)
            UIEvents->>UI: Display blocked request
            Note over OnRequest,Browser: Request NOT continued
        else No block match
            OnRequest->>Browser: req.continue()
            OnRequest->>UIEvents: Dispatch network.newRequest (blocked=false)
            UIEvents->>UI: Display in-flight request
            
            Browser->>OnResponse: 'response' event fires
            OnResponse->>RequestsList: Lookup request by Puppeteer ID
            OnResponse->>UIEvents: Dispatch network.newResponse
            UIEvents->>UI: Display response data
        end
    end
```

### Request Flow Steps

1. **Request Initiation** - Browser fires Puppeteer `'request'` event [src/app/modules/network/network.js:180]()
2. **Scope Check** - `isRequestInScope()` verifies URL prefix and resource type [src/app/modules/network/network.js:146-167]()
3. **Block Filter Check** - Block filters evaluated for enabled status, URL regex, and resource type [src/app/modules/network/network.js:197-214]()
4. **ID Generation** - `idManager.nextRequestId()` assigns unique internal ID [src/app/modules/network/network.js:215]()
5. **State Storage** - Request stored in `requestsList` map [src/app/modules/network/network.js:216]()
6. **Event Dispatch** - `network.newRequest` event sent to UI with `Request` model [src/app/modules/network/network.js:218-230]()
7. **Response Capture** - When response arrives, `onResponse()` retrieves stored request [src/app/modules/network/network.js:233-252]()
8. **Response Dispatch** - `network.newResponse` event sent to UI with `Response` model [src/app/modules/network/network.js:251]()

**Sources:** [src/app/modules/network/network.js:180-252]()

---

## Scope Filtering

The `isRequestInScope()` method determines whether a request should be intercepted based on configured scope rules. Requests outside scope are passed through without inspection.

### Scope Decision Logic

```mermaid
flowchart TD
    Start["Request arrives"]
    CheckURLPrefixes["Check URL prefixes<br/>(settings.network.interceptor.scope.prefixes)"]
    URLMatch{"URL starts with<br/>any prefix?"}
    CheckTypes["Check resource type<br/>(settings.network.interceptor.scope.reqType)"]
    TypeMatch{"Type in allowed list?"}
    InScope["Return true<br/>(in scope)"]
    OutScope["Return false<br/>(out of scope)"]
    
    Start --> CheckURLPrefixes
    CheckURLPrefixes --> URLMatch
    URLMatch -->|No prefixes configured| CheckTypes
    URLMatch -->|Matches prefix| CheckTypes
    URLMatch -->|No match| OutScope
    CheckTypes --> TypeMatch
    TypeMatch -->|Yes or no types configured| InScope
    TypeMatch -->|No| OutScope
```

### Scope Configuration

| Setting Path | Type | Purpose |
|--------------|------|---------|
| `network.interceptor.scope.prefixes` | String (newline-separated) | URL prefixes to intercept (e.g., "https://api.example.com") |
| `network.interceptor.scope.reqType` | Array | Resource types to intercept (e.g., ["xhr", "fetch", "document"]) |

### Implementation Details

The method [src/app/modules/network/network.js:146-167]() performs the following checks:

1. **URL Prefix Match** - If `prefixes` is configured and non-empty, URL must start with at least one prefix (case-insensitive)
2. **Empty Prefixes = All URLs** - If `prefixes` is empty or whitespace, all URLs are in scope
3. **Type Filter** - If `reqType` is configured, request's resource type must be in the list
4. **Conjunction Logic** - Both URL and type conditions must be satisfied

**Sources:** [src/app/modules/network/network.js:146-167]()

---

## Block Filters

Block filters determine whether requests in scope should be blocked before reaching the network. Blocked requests are NOT continued to the browser.

### Block Filter Evaluation

The block filter logic [src/app/modules/network/network.js:197-214]() evaluates multiple conditions:

| Condition | Setting Path | Behavior |
|-----------|--------------|----------|
| Enabled | `blockFilters.enabled` | Must be `true` to apply blocking |
| Resource Type | `blockFilters.reqType` | Request type must be in array |
| URL Regex | `blockFilters.urlFilter` | If set, URL must NOT match regex (inverted logic) |
| Page ID | `blockFilters.pageId` | If set, request's page ID must be in array |

### Block Decision Logic

```mermaid
flowchart TD
    Start["Request in scope"]
    Enabled{"blockFilters.enabled<br/>= true?"}
    TypeMatch{"Request type in<br/>blockFilters.reqType?"}
    URLRegex{"URL matches<br/>blockFilters.urlFilter?"}
    PageMatch{"Page ID in<br/>blockFilters.pageId?"}
    Block["Set blocked = true<br/>Do NOT continue request"]
    Continue["req.continue()<br/>Set blocked = false"]
    
    Start --> Enabled
    Enabled -->|No| Continue
    Enabled -->|Yes| TypeMatch
    TypeMatch -->|No| Continue
    TypeMatch -->|Yes| URLRegex
    URLRegex -->|Matches (exemption)| Continue
    URLRegex -->|No match or not set| PageMatch
    PageMatch -->|Not in list| Continue
    PageMatch -->|In list or not set| Block
```

### Block vs Continue

- **Blocked requests** - `req.continue()` is NOT called, so the request never leaves the browser [src/app/modules/network/network.js:213]()
- **Continued requests** - `req.continue()` is called immediately, allowing the request to proceed [src/app/modules/network/network.js:213]()
- **Blocked flag** - The `blocked` property in the `Request` model indicates the blocking decision [src/app/modules/network/network.js:227]()

**Sources:** [src/app/modules/network/network.js:197-214]()

---

## Request Modification

After a request is displayed in the UI, users can modify it before continuation. The `network.continueRequest` event handler enables this workflow.

### Modification Flow

```mermaid
sequenceDiagram
    participant UI as "Network UI"
    participant UIEvents as "UI Events Bus"
    participant Handler as "network.continueRequest handler"
    participant Settings as "Settings Manager"
    participant Request as "Request model"
    participant RequestsList as "requestsList Map"
    participant PptrReq as "Puppeteer req.continue()"
    participant HTTPSend as "httpSend()"
    participant Respond as "req.respond()"
    
    UI->>UIEvents: Emit network.continueRequest(modifiedData)
    UIEvents->>Handler: Invoke handler
    Handler->>Settings: Get global.variables for substitution
    Handler->>Request: Create Request model with modified data
    Handler->>Request: Apply variable substitution:<br/>vurl(), vheaders(), vdata()
    Handler->>RequestsList: Lookup original Puppeteer request by ID
    Handler->>Settings: Check blockFilters.actions for "block-responses"
    
    alt "block-responses" action enabled
        Handler->>HTTPSend: Send request directly via HTTP
        HTTPSend-->>Handler: Response data
        Handler->>UIEvents: Dispatch network.newResponse
    else Normal flow
        Handler->>PptrReq: continue({headers, method, postData, url})
        
        alt continue() succeeds
            PptrReq-->>Handler: Request proceeds to network
        else continue() fails (unsafe headers)
            Handler->>HTTPSend: Fallback to direct HTTP send
            HTTPSend-->>Handler: Response data
            Handler->>Respond: respond({status, headers, body})
        end
    end
```

### Variable Substitution

The `Request` model provides three methods for variable substitution [src/app/modules/network/network.js:31-35]():

- **`vurl(vars)`** - Substitutes variables in URL
- **`vheaders(vars)`** - Substitutes variables in headers
- **`vdata(vars)`** - Substitutes variables in POST data

Variables are provided by `settingsManager.settings.global.variables` and follow a template syntax (details in [Variables and Utilities](#6.3)).

### Continuation Strategies

The handler implements multiple strategies for request continuation:

1. **Block-Responses Mode** [src/app/modules/network/network.js:78-83]()
   - If `blockFilters.actions` includes `"block-responses"`
   - Request is sent directly via `httpSend()` utility
   - Response is dispatched as an event but NOT delivered to browser
   - Useful for inspection without browser-side effects

2. **Normal Continuation** [src/app/modules/network/network.js:86-91]()
   - Calls Puppeteer's `req.continue()` with modified parameters
   - Request proceeds to network with modifications
   - Browser receives actual response

3. **Fallback Mode** [src/app/modules/network/network.js:92-101]()
   - If `continue()` fails (e.g., unsafe headers like `content-length`)
   - Request is sent via `httpSend()` and response is delivered via `req.respond()`
   - This allows modification of headers that Puppeteer normally blocks

**Sources:** [src/app/modules/network/network.js:67-102]()

---

## User-Initiated Requests

The Network module supports manually sending HTTP requests initiated from the UI (e.g., from the Request Editor or API Collection). These requests are tracked separately from intercepted browser requests.

### User Request Flow

```mermaid
sequenceDiagram
    participant UI as "Request Editor / API Collection"
    participant UIEvents as "UI Events Bus"
    participant Handler as "network.sendUserRequest handler"
    participant Request as "Request model"
    participant IdMgr as "ID Manager"
    participant GotSend as "gotSend()"
    participant PendingMap as "pendingUserRequests Map"
    participant GotToResponse as "gotToResponse()"
    
    UI->>UIEvents: Emit network.sendUserRequest(requestData)
    UIEvents->>Handler: Invoke handler
    Handler->>Request: Create Request model
    Handler->>Request: Apply variable substitution
    Handler->>IdMgr: Generate user request ID
    Handler->>GotSend: Initiate HTTP request via Got library
    GotSend-->>Handler: Got request promise
    Handler->>PendingMap: Store request promise by ID
    Handler->>UIEvents: Respond network.sendUserRequestExecuted(reqId)
    UIEvents->>UI: Display executing state
    
    alt Request completes successfully
        GotSend-->>Handler: HTTP response
        Handler->>GotToResponse: Convert to Response model
        Handler->>UIEvents: Respond network.sendUserRequestDone(response)
        UIEvents->>UI: Display response
    else Request fails
        GotSend-->>Handler: Error (not CancelError)
        Handler->>UIEvents: Dispatch Error event
        Handler->>UIEvents: Respond network.sendUserRequestDone(null)
    end
    
    Handler->>PendingMap: Delete request from map
```

### Cancellation Support

User requests can be cancelled mid-flight via the `network.cancelUserRequest` event [src/app/modules/network/network.js:53-65]():

1. UI sends request ID to cancel
2. Handler looks up request in `pendingUserRequests` map
3. Calls `req.cancel()` on the Got promise
4. Request is removed from tracking map

### Key Differences from Intercepted Requests

| Aspect | Intercepted Requests | User Requests |
|--------|---------------------|---------------|
| Tracking | `requestsList` Map keyed by Puppeteer request ID | `pendingUserRequests` Map keyed by generated ID |
| HTTP Library | Puppeteer (via CDP) | Got library (`gotSend()` utility) |
| Lifecycle | Browser-initiated, may be blocked/modified | Always sent, user-initiated |
| Cancellation | Via `req.abort()` | Via `req.cancel()` on Got promise |
| ID Generation | `idManager.nextRequestId()` | `idManager.nextUserRequestId()` |

**Sources:** [src/app/modules/network/network.js:27-65]()

---

## Response Handling

Responses are captured via Puppeteer's `'response'` event and dispatched to the UI for inspection. The Network module also supports responding to requests with custom data.

### Response Capture

The `onResponse()` method [src/app/modules/network/network.js:233-252]() handles incoming responses:

1. **Request Lookup** - Retrieves original request from `requestsList` using Puppeteer request ID
2. **Data Extraction** - Calls `res.text()` to retrieve response body (with error handling)
3. **Model Creation** - Creates `Response` model with status code, headers, and body
4. **Event Dispatch** - Sends `network.newResponse` event to UI

### Custom Response Injection

The `network.respondToRequest` event handler [src/app/modules/network/network.js:110-118]() allows the UI to inject custom responses:

```mermaid
flowchart LR
    UI["Network UI"]
    Handler["network.respondToRequest handler"]
    RequestsList["requestsList Map"]
    Respond["req.respond()"]
    Browser["Browser receives response"]
    
    UI -->|"Emit event with<br/>Response model"| Handler
    Handler -->|"Lookup by reqId"| RequestsList
    Handler -->|"Call with status,<br/>headers, body"| Respond
    Respond --> Browser
```

### Response Model Structure

The `Response` model (documented in [Request and Response Models](#4.1)) includes:

- `reqId` - ID of the request this response corresponds to
- `pageId` - Page ID where response was received (for user requests)
- `statusCode` - HTTP status code (must be a Number)
- `headers` - Response headers object
- `data` - Response body (string or Buffer)

**Important:** The `statusCode` must be a JavaScript Number, not a string, as Puppeteer will fail silently if given a string [src/app/modules/network/network.js:96, 113]().

**Sources:** [src/app/modules/network/network.js:110-118, 233-252]()

---

## Bulk Operations

The Network module supports bulk continuation of multiple blocked requests simultaneously.

### Bulk Continue Handler

The `network.bulkContinueRequest` event handler [src/app/modules/network/network.js:18-25]() accepts an array of request IDs:

```javascript
// Event data format
const requestIds = [123, 456, 789];

// Handler iterates requestsList and continues matching requests
for (const [k, v] of this.requestsList) {
  if (requestIds.includes(v.id)) {
    await v.req.continue();
  }
}
```

After all requests are continued, the handler responds with `network.bulkContinueRequestDone` to notify the UI.

**Use Case:** When multiple requests are blocked and displayed in the UI, users can select multiple and continue them all at once rather than handling each individually.

**Sources:** [src/app/modules/network/network.js:18-25]()

---

## Event System Integration

The Network module integrates with the application through the UI Events bus, a pub-sub system that bridges the Electron main process with the renderer process.

### Outgoing Events (Module → UI)

| Event Name | Payload | Purpose |
|------------|---------|---------|
| `network.newRequest` | `Request` model | Notify UI of intercepted request |
| `network.newResponse` | `Response` model | Notify UI of received response |
| `network.sendUserRequestExecuted` | Request ID (number) | Confirm user request initiated |
| `network.sendUserRequestDone` | `Response` model or `null` | Deliver user request response |
| `network.bulkContinueRequestDone` | Request IDs array | Confirm bulk continuation complete |
| `Error` | Error message (string) | Report errors to console |

### Incoming Events (UI → Module)

| Event Name | Handler Method | Purpose |
|------------|----------------|---------|
| `network.continueRequest` | Anonymous [src/app/modules/network/network.js:67-102]() | Continue modified request |
| `network.dropRequest` | Anonymous [src/app/modules/network/network.js:105-108]() | Abort request |
| `network.respondToRequest` | Anonymous [src/app/modules/network/network.js:110-118]() | Inject custom response |
| `network.sendUserRequest` | Anonymous [src/app/modules/network/network.js:27-51]() | Send manual request |
| `network.cancelUserRequest` | Anonymous [src/app/modules/network/network.js:53-65]() | Cancel pending user request |
| `network.bulkContinueRequest` | Anonymous [src/app/modules/network/network.js:18-25]() | Continue multiple requests |

### Event Registration

All event handlers are registered in the `run()` method [src/app/modules/network/network.js:7-119]() via `this.uiEvents.on()`. During shutdown, `stop()` unregisters all events prefixed with `"network."` [src/app/modules/network/network.js:123-127]().

**Sources:** [src/app/modules/network/network.js:7-131]()

---

## Target Management

The Network module automatically attaches request interception to new browser pages (targets) as they are created.

### Target Lifecycle

```mermaid
sequenceDiagram
    participant Browser as "Puppeteer Browser"
    participant Module as "Network Module"
    participant HandleTarget as "handleNewTarget()"
    participant Page as "Puppeteer Page"
    
    Note over Module: Module.run() called
    Module->>Browser: Register 'targetcreated' listener
    Module->>Browser: Get existing targets()
    loop For each existing page target
        Module->>HandleTarget: Attach to existing page
    end
    
    Note over Browser: User navigates, opens new tab
    Browser->>HandleTarget: 'targetcreated' event fires
    HandleTarget->>Page: target.page()
    HandleTarget->>Page: setRequestInterception(true)
    HandleTarget->>Page: Register 'request' listener
    HandleTarget->>Page: Register 'response' listener
    
    Note over Page: Page now has interception enabled
```

### Target Handler Implementation

The `handleNewTarget()` method [src/app/modules/network/network.js:169-178]() performs the following:

1. **Type Check** - Only processes `'page'` type targets (ignores workers, service workers, etc.)
2. **Page Retrieval** - Calls `target.page()` to get Puppeteer page object
3. **Interception Enable** - Calls `page.setRequestInterception(true)` to enable CDP request interception
4. **Event Registration** - Attaches `onRequest` and `onResponse` handlers to page events

This ensures that all pages, including those opened after the module starts, have request interception enabled.

**Sources:** [src/app/modules/network/network.js:169-178]()

---

## Integration with Other Systems

The Network module depends on and integrates with several core system components:

### Dependency Diagram

```mermaid
graph TB
    Network["Network module<br/>(network.js)"]
    
    subgraph Core["Core Infrastructure"]
        SettingsMgr["Settings Manager<br/>(settings-manager.js)"]
        PagesMgr["Pages Manager<br/>(pages-manager.js)"]
        IdMgr["ID Manager<br/>(id-manager.js)"]
        UIEvents["UI Events Bus<br/>(ui-events.js)"]
    end
    
    subgraph Models["Data Models"]
        Request["Request class<br/>(models.js)"]
        Response["Response class<br/>(models.js)"]
    end
    
    subgraph Utils["Utility Functions"]
        HttpSend["httpSend()<br/>(utils.js)"]
        GotSend["gotSend()<br/>(utils.js)"]
        GotToResponse["gotToResponse()<br/>(utils.js)"]
    end
    
    subgraph Browser["Browser Layer"]
        Puppeteer["Puppeteer Browser"]
        Pages["Puppeteer Pages"]
    end
    
    Network -->|reads config| SettingsMgr
    Network -->|gets pageId| PagesMgr
    Network -->|generates IDs| IdMgr
    Network -->|dispatch/subscribe| UIEvents
    
    Network -->|creates instances| Request
    Network -->|creates instances| Response
    
    Network -->|sends fallback requests| HttpSend
    Network -->|sends user requests| GotSend
    Network -->|converts responses| GotToResponse
    
    Network -->|controls| Puppeteer
    Puppeteer -->|manages| Pages
    Pages -->|fires events to| Network
```

### Settings Integration

The module reads configuration from multiple settings paths:

- `network.interceptor.scope` - URL prefixes and resource types to intercept
- `network.interceptor.blockFilters` - Block filter configuration
- `global.variables` - Template variables for request substitution

See [Interception Rules](#4.2) for detailed configuration options and [Settings and Configuration](#9) for the overall settings system.

### Pages Manager Integration

The Pages Manager provides the mapping between Puppeteer page objects and numeric tab IDs. The Network module uses this to:

- Retrieve the page ID for each intercepted request [src/app/modules/network/network.js:190-192]()
- Associate requests with specific tabs in the UI
- Support per-tab filtering in block rules

See [Pages Manager](#11.1) for details on page tracking.

### ID Manager Integration

The ID Manager generates unique sequential IDs for:

- **Request IDs** - `nextRequestId()` for intercepted requests [src/app/modules/network/network.js:215]()
- **User Request IDs** - `nextUserRequestId()` for manually-sent requests [src/app/modules/network/network.js:36]()

These IDs are used throughout the UI to reference specific requests and correlate them with responses.

**Sources:** [src/app/modules/network/network.js:1-253](), [README.md:14-15, 58-62]()

---

# Page: Request and Response Models

# Request and Response Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/modules/network/network.js](src/app/modules/network/network.js)
- [src/common/models.js](src/common/models.js)

</details>



## Purpose and Scope

This document describes the `Request` and `Response` data models that represent HTTP network traffic in Wirebrowser. These models provide parsing, serialization, validation, and variable substitution capabilities for intercepted HTTP messages. 

For information about how these models are used in the network interception pipeline, see [Interception Rules](#4.2). For details on the Request Editor UI that displays and modifies these models, see [Request Editor](#4.3).

**Sources:** [src/common/models.js:1-282]()

---

## Model Class Hierarchy

Wirebrowser uses an object-oriented approach to represent HTTP messages. The `NetworkMessage` base class provides common functionality for both requests and responses.

### Class Structure Diagram

```mermaid
classDiagram
    class NetworkMessage {
        +String bodySparator
        +Number id
        +Number reqId
        +Number pageId
        +String type
        +Object headers
        +String data
        +_parse(input, parseFirstLine)
        +_serialize(format, firstLine)
        +vheaders(vars) Object
        +vdata(vars) String
        +parsingError(message)
    }
    
    class Request {
        +Array httpMethods
        +String method
        +String url
        +String httpVersion
        +Response response
        +Boolean blocked
        +String color
        +serialize(format) String
        +compare(request) Boolean
        +matches(pattern, options) Boolean
        +vurl(vars) String
        +validate()
    }
    
    class Response {
        +Number statusCode
        +String httpVersion
        +serialize(format) String
        +validate()
    }
    
    NetworkMessage <|-- Request
    NetworkMessage <|-- Response
```

**Sources:** [src/common/models.js:3-281]()

---

## NetworkMessage Base Class

The `NetworkMessage` class provides shared functionality for parsing and serializing HTTP messages. Both `Request` and `Response` inherit from this base class.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | Number | Unique identifier for the message |
| `pageId` | Number | Browser page/tab identifier where message originated |
| `reqId` | Number | Request identifier (for responses, links to parent request) |
| `type` | String | Resource type (e.g., "document", "xhr", "script") |
| `headers` | Object | HTTP headers as key-value pairs |
| `data` | String | Message body content |
| `bodySparator` | String | Delimiter constant `"◖─────────────────────────────────────────────────────────────◗"` |

**Sources:** [src/common/models.js:3-11]()

### Parsing Algorithm

The `_parse()` method handles multiple input formats:

```mermaid
flowchart TD
    A["_parse(input, parseFirstLine)"] --> B{"Parse as JSON"}
    B -->|Success| C["Extract: firstLine, headers, body"]
    C --> D{"body === bodySparator?"}
    D -->|Yes| E["Set data = null"]
    D -->|No| F["Set data = body"]
    E --> G["Convert array headers to Object"]
    F --> G
    B -->|Failure| H["Split on \\n\\n"]
    H --> I["First part = headers"]
    I --> J["Second part = body"]
    J --> K["Parse headers line-by-line"]
    K --> G
    G --> L["Call parseFirstLine callback"]
```

The parser supports two formats:
1. **JSON format**: `[firstLine, headers, bodySeparator?, body?]`
2. **Text format**: HTTP message as raw text with headers and body separated by `\n\n`

**Sources:** [src/common/models.js:6-40]()

### Serialization Methods

The `_serialize()` method produces output in different formats:

| Format | Output Description | Example Use Case |
|--------|-------------------|------------------|
| `"text"` | Standard HTTP message format | Human-readable display |
| `"json"` | JSON array with structured data | Storage and transmission |

**Text Format Structure:**
```
{firstLine}
{header1}: {value1}
{header2}: {value2}

{body}
```

**JSON Format Structure:**
```json
[
  "firstLine",
  {
    "header1": "value1",
    "header2": "value2"
  },
  "◖─────────────────────────────────────────────────────────────◗",
  {body_as_parsed_json_or_string}
]
```

**Sources:** [src/common/models.js:46-72]()

### Variable Substitution Support

The base class provides methods for replacing template variables in headers and body data:

- **`vheaders(vars)`**: Returns headers with variable substitution applied
- **`vdata(vars)`**: Returns body data with variable substitution applied

These methods call `replaceVars()` from the utils module to perform `${variableName}` replacements.

**Sources:** [src/common/models.js:74-87]()

---

## Request Model

The `Request` class represents an HTTP request with full support for parsing, validation, and multiple serialization formats including curl commands.

### Constructor Behavior

```mermaid
flowchart TD
    A["new Request(r, id, pageId, type)"] --> B{"Input is curl command?"}
    B -->|Yes| C["parseCurlCommand(r)"]
    B -->|No| D{"Input is Object?"}
    C --> D
    D -->|Yes| E["Direct property assignment"]
    D -->|No| F["Call _parse() with parseFirstLine"]
    E --> G["Set properties: method, url, headers, data, etc."]
    F --> H["Parse first line tokens"]
    H --> I["Extract: method, url, httpVersion"]
    I --> J["validate()"]
    G --> K["Constructor complete"]
    J --> K
```

**Sources:** [src/common/models.js:90-147]()

### Request Properties

| Property | Type | Description |
|----------|------|-------------|
| `method` | String | HTTP method (GET, POST, PUT, etc.) |
| `url` | String | Full request URL |
| `httpVersion` | String | HTTP version (enforced as "HTTP/1.1") |
| `response` | Response \| null | Associated response object |
| `blocked` | Boolean | Whether request was blocked |
| `color` | String \| null | UI color coding |
| `httpMethods` | Array | Valid HTTP method names |

**Sources:** [src/common/models.js:93-106]()

### Serialization Formats

The `Request` class supports four serialization formats:

#### 1. Text Format
Standard HTTP request format:
```
GET https://example.com/api HTTP/1.1
Host: example.com
Content-Type: application/json

{"key": "value"}
```

#### 2. JSON Format
Structured JSON array:
```json
[
  "GET https://example.com/api HTTP/1.1",
  {
    "Host": "example.com",
    "Content-Type": "application/json"
  },
  "◖─────────────────────────────────────────────────────────────◗",
  {"key": "value"}
]
```

#### 3. JSON+ Format
Extended JSON with URL components separated:
```json
[
  "GET",
  {"username": "user", "password": "pass"},
  "https://example.com",
  "/api/endpoint",
  ["param1=value1", "param2=value2"],
  "#hash",
  "HTTP/1.1"
]
```

This format facilitates editing individual URL components.

#### 4. Curl Format
Executable curl command:
```bash
curl -X POST -H 'Content-Type: application/json' --data '{"key": "value"}' 'https://example.com/api'
```

The curl command generation:
- Omits `-X GET` for GET requests
- Properly escapes arguments using `bashEscape()`
- Includes all headers and body data

**Sources:** [src/common/models.js:169-205]()

### Parsing First Line

The request first line parsing handles both string and array formats:

**String format parsing:**
```
METHOD URL HTTP/VERSION
```
Tokens are split by spaces, with method extracted first, version extracted last, and URL composed from remaining tokens (to handle URLs with spaces).

**Array format parsing (JSON+):**
The `_parseFirstLineArray()` method reconstructs the URL from components:
1. Extract authentication credentials if present
2. Parse protocol and host
3. Append pathname
4. Add query parameters
5. Append hash fragment

**Sources:** [src/common/models.js:126-167]()

### Comparison and Matching

The `Request` class provides methods for comparing and searching requests:

**`compare(request)`**: Performs deep equality check
- Compares all headers
- Compares method, URL, and body data
- Returns `true` if requests are identical

**`matches(pattern, options)`**: Text-based pattern matching
- Serializes request (and response if available) to text
- Uses `textMatches()` utility for flexible searching
- Supports various matching options (exact, case-sensitive, etc.)

**Sources:** [src/common/models.js:207-232]()

### Validation Rules

The `validate()` method enforces:
1. **URL presence**: Request must have a URL
2. **Valid HTTP method**: Method must be in the `httpMethods` array

Validation errors throw exceptions with descriptive messages via `parsingError()`.

**Sources:** [src/common/models.js:238-245]()

---

## Response Model

The `Response` class represents an HTTP response with a simpler structure than requests.

### Response Properties

| Property | Type | Description |
|----------|------|-------------|
| `reqId` | Number | ID of the associated request |
| `pageId` | Number | Browser page/tab identifier |
| `statusCode` | Number | HTTP status code (100-599) |
| `httpVersion` | String | HTTP version (enforced as "HTTP/1.1") |
| `headers` | Object | Response headers |
| `data` | String | Response body content |

**Sources:** [src/common/models.js:249-269]()

### Constructor Behavior

```mermaid
flowchart TD
    A["new Response(r, reqId, pageId)"] --> B{"Input is Object?"}
    B -->|Yes| C["Direct property assignment"]
    B -->|No| D["Call _parse() with parseFirstLine"]
    C --> E["Set: reqId, pageId, statusCode, headers, data"]
    D --> F["Parse first line as status code"]
    F --> G["Extract Number from firstLine"]
    E --> H["validate()"]
    G --> H
    H --> I["Constructor complete"]
```

**Sources:** [src/common/models.js:251-268]()

### Response First Line

Unlike requests, the response first line contains only the status code:
```
200
```

The `_parse()` method extracts this as a number: `Number(firstLine.trim())`.

**Sources:** [src/common/models.js:262-264]()

### Serialization

The `Response.serialize()` method calls the base class `_serialize()` with the status code as the first line. It supports "text" and "json" formats identical to the request serialization.

**Sources:** [src/common/models.js:271-273]()

### Validation Rules

The `validate()` method ensures:
1. **Status code exists**: Must be present
2. **Valid range**: Must be between 100 and 599 inclusive

Invalid status codes throw parsing errors.

**Sources:** [src/common/models.js:275-279]()

---

## Integration with Network Module

The models are instantiated and used throughout the network interception pipeline:

### Request Creation Flow

```mermaid
sequenceDiagram
    participant Puppeteer as "Puppeteer HTTPRequest"
    participant Network as "Network Module"
    participant RequestModel as "Request Model"
    participant UIEvents as "UI Events Bus"
    
    Puppeteer->>Network: "onRequest(req)"
    Network->>Network: "isRequestInScope(req)"
    Network->>Network: "Check block filters"
    Network->>RequestModel: "new Request({...})"
    RequestModel->>RequestModel: "Parse and validate"
    RequestModel-->>Network: "Request instance"
    Network->>UIEvents: "dispatch('network.newRequest', eventData)"
```

**Request instantiation** [src/app/modules/network/network.js:218-230]():
```javascript
const eventData = new Request({
  id: reqId,
  pageId: `${page.pageId || 'unknown'}`,
  method: req.method(),
  url,
  headers: req.headers(),
  data: req.postData(),
  response: null,
  type,
  blocked
});
```

### Response Creation Flow

```mermaid
sequenceDiagram
    participant Puppeteer as "Puppeteer HTTPResponse"
    participant Network as "Network Module"
    participant ResponseModel as "Response Model"
    participant UIEvents as "UI Events Bus"
    
    Puppeteer->>Network: "onResponse(res)"
    Network->>Network: "Find request by ID"
    Network->>Puppeteer: "await res.text()"
    Puppeteer-->>Network: "Response body"
    Network->>ResponseModel: "new Response({...})"
    ResponseModel->>ResponseModel: "Parse and validate"
    ResponseModel-->>Network: "Response instance"
    Network->>UIEvents: "dispatch('network.newResponse', eventData)"
```

**Response instantiation** [src/app/modules/network/network.js:244-250]():
```javascript
const eventData = new Response({
  reqId: r.id,
  statusCode: res.status(),
  headers: res.headers(),
  data
});
```

### User Request Execution

When users manually send requests (e.g., from Request Editor or API Collection):

```mermaid
flowchart TD
    A["UI: Send Request"] --> B["network.sendUserRequest event"]
    B --> C["new Request(request)"]
    C --> D["Apply variable substitution"]
    D --> E["vurl(vars), vheaders(vars), vdata(vars)"]
    E --> F["gotSend(rdata)"]
    F --> G["Execute HTTP request"]
    G --> H["gotToResponse(resp)"]
    H --> I["network.sendUserRequestDone event"]
```

The network module creates a `Request` instance from user input, applies variable substitution, and executes it:

**Sources:** [src/app/modules/network/network.js:27-51]()

### Request Modification and Replay

When continuing a modified request back to the browser:

```mermaid
flowchart TD
    A["UI: Continue Request"] --> B["network.continueRequest event"]
    B --> C["new Request(data)"]
    C --> D["Apply variable substitution"]
    D --> E["vurl(vars), vheaders(vars), vdata(vars)"]
    E --> F{"block-responses enabled?"}
    F -->|Yes| G["httpSend(rdata)"]
    F -->|No| H["req.continue({...})"]
    H -->|Failure| I["httpSend + req.respond"]
    G --> J["Dispatch response to UI"]
```

**Sources:** [src/app/modules/network/network.js:67-102]()

---

## Variable Substitution System

The models support template variable substitution using the `${variableName}` syntax. This enables dynamic request modification based on configured variables.

### Variable Methods

Each model provides methods to retrieve properties with variables replaced:

| Model | Methods | Return Type |
|-------|---------|-------------|
| `Request` | `vurl(vars)` | String |
| `Request` | `vheaders(vars)` | Object |
| `Request` | `vdata(vars)` | String |
| `NetworkMessage` | `vheaders(vars)` | Object |
| `NetworkMessage` | `vdata(vars)` | String |

### Variable Application Example

```javascript
// Configuration
const vars = {
  apiKey: "abc123",
  userId: "42"
};

// Request with variables
const request = new Request({
  method: "GET",
  url: "https://api.example.com/users/${userId}",
  headers: {
    "Authorization": "Bearer ${apiKey}"
  }
});

// Apply substitution
const url = request.vurl(vars);
// Result: "https://api.example.com/users/42"

const headers = request.vheaders(vars);
// Result: { "Authorization": "Bearer abc123" }
```

The substitution is performed by the `replaceVars()` utility function imported from `#src/common/utils.js`.

**Sources:** [src/common/models.js:74-87](), [src/common/models.js:234-236]()

---

## Error Handling

Both models use the `parsingError()` method for validation failures:

### Parsing Error Flow

```mermaid
flowchart TD
    A["Parse or validate"] --> B{"Valid?"}
    B -->|No| C["parsingError(message)"]
    B -->|Yes| D["Continue processing"]
    C --> E["throw new Error('Parsing error: ...')"]
```

### Common Parsing Errors

| Error | Trigger | Model |
|-------|---------|-------|
| `"url"` | Missing URL | Request |
| `"method {method} not recognised"` | Invalid HTTP method | Request |
| `"status code"` | Invalid or missing status code | Response |
| `"request's first line"` | Malformed first line | Request |
| `"http version"` | Invalid HTTP version format | Request |

**Sources:** [src/common/models.js:42-44](), [src/common/models.js:238-245](), [src/common/models.js:275-279]()

---

## Summary Table

| Feature | Request | Response | Base (NetworkMessage) |
|---------|---------|----------|----------------------|
| Parsing formats | Text, JSON, JSON+, Curl | Text, JSON | - |
| Serialization formats | Text, JSON, JSON+, Curl | Text, JSON | Text, JSON |
| Variable substitution | URL, headers, body | Headers, body | Headers, body |
| Validation | Method, URL | Status code | - |
| Comparison | Deep equality check | - | - |
| Pattern matching | Text search | - | - |
| First line content | Method + URL + Version | Status code | - |

**Sources:** [src/common/models.js:1-282]()

---

# Page: Interception Rules

# Interception Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/modules/network/network.js](src/app/modules/network/network.js)
- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



## Purpose and Scope

This page documents the configuration of **interception rules** in Wirebrowser's Network module. Interception rules determine which HTTP requests are captured by the interceptor and how they are processed. The rules consist of two main components: **scope configuration** (which requests to intercept) and **block filters** (which intercepted requests to block or modify).

For details on the Request and Response data models themselves, see [Request and Response Models](#4.1). For information on manually editing and executing requests in the UI, see [Request Editor](#4.3).

**Sources:** [src/app/modules/network/network.js:1-253](), [src/app/settings/defaults.js:1-60]()

---

## Configuration Structure

Interception rules are stored in the settings system under `settings.network.interceptor` and consist of two main sections:

| Configuration Section | Purpose |
|----------------------|---------|
| `scope` | Defines which requests are intercepted based on URL and resource type |
| `blockFilters` | Defines which intercepted requests are blocked or modified |

### Default Configuration

```javascript
settings: {
  network: {
    interceptor: {
      blockFilters: {
        enabled: true,
        reqType: ["script", "xhr", "fetch"],
        pageId: [],
        actions: ["block-requests"],
        urlFilter: ""
      },
      scope: {
        prefixes: "",
        reqType: [
          "image", "script", "xhr", "stylesheet", "media", 
          "font", "texttrack", "document", "fetch", 
          "eventsource", "websocket", "manifest", "other"
        ]
      }
    }
  }
}
```

**Sources:** [src/app/settings/defaults.js:4-30]()

---

## Scope Configuration

Scope rules determine which requests are **intercepted** at all. Requests outside of scope pass through without inspection. Scope is evaluated first, before block filters.

### Scope Components

#### URL Prefix Filtering

The `scope.prefixes` field contains a newline-separated list of URL prefixes. Only requests whose URLs start with one of these prefixes are intercepted.

```mermaid
flowchart TD
    Request["Incoming Request"]
    CheckScope{"URL starts with<br/>any prefix in<br/>scope.prefixes?"}
    CheckEmpty{"scope.prefixes<br/>empty?"}
    CheckType{"Resource type in<br/>scope.reqType?"}
    InScope["Request In Scope"]
    OutScope["Request Out of Scope<br/>(Pass Through)"]
    
    Request --> CheckEmpty
    CheckEmpty -->|"Yes (empty)"| CheckType
    CheckEmpty -->|"No (has prefixes)"| CheckScope
    CheckScope -->|"Yes"| CheckType
    CheckScope -->|"No"| OutScope
    CheckType -->|"Yes"| InScope
    CheckType -->|"No"| OutScope
```

**URL Prefix Matching Logic:**
- If `scope.prefixes` is empty or contains only whitespace, **all URLs** are considered in scope
- Otherwise, the request URL must start with at least one prefix (case-insensitive)
- Prefixes are trimmed of whitespace and compared using `url.startsWith(prefix)`

**Sources:** [src/app/modules/network/network.js:146-167]()

#### Resource Type Filtering

The `scope.reqType` array contains resource types to intercept. Valid resource types are:

| Resource Type | Description |
|--------------|-------------|
| `document` | Main HTML documents |
| `stylesheet` | CSS files |
| `image` | Image resources |
| `media` | Audio/video files |
| `font` | Font files |
| `script` | JavaScript files |
| `texttrack` | WebVTT files |
| `xhr` | XMLHttpRequest |
| `fetch` | Fetch API requests |
| `eventsource` | Server-sent events |
| `websocket` | WebSocket connections |
| `manifest` | Web app manifests |
| `other` | Other resource types |

**Type Filtering Logic:**
- If a request's resource type is **not** in `scope.reqType`, it is excluded from interception
- This filtering happens **after** URL prefix matching

**Sources:** [src/app/modules/network/network.js:146-167](), [src/app/settings/defaults.js:14-28]()

---

## Block Filters

Block filters determine what happens to requests that are **in scope**. Requests can be blocked, modified, or allowed to continue.

### `isRequestInScope()` Implementation

```mermaid
sequenceDiagram
    participant onRequest as "onRequest()"
    participant isRequestInScope as "isRequestInScope()"
    participant settings as "settingsManager"
    participant req as "Puppeteer Request"
    
    onRequest->>isRequestInScope: Check request
    isRequestInScope->>settings: Get scope.prefixes
    isRequestInScope->>settings: Get scope.reqType
    isRequestInScope->>req: Get URL and type
    
    alt URL prefix match
        isRequestInScope->>isRequestInScope: Check each prefix
        alt Type in reqType
            isRequestInScope-->>onRequest: true (in scope)
        else Type not in reqType
            isRequestInScope-->>onRequest: false (out of scope)
        end
    else No URL match
        isRequestInScope-->>onRequest: false (out of scope)
    end
```

**Sources:** [src/app/modules/network/network.js:146-167]()

### Block Filter Configuration

| Field | Type | Description |
|-------|------|-------------|
| `enabled` | Boolean | Master switch for block filters |
| `reqType` | Array | Resource types to consider for blocking |
| `pageId` | Array | Page IDs to target (empty = all pages) |
| `actions` | Array | Actions to perform (see below) |
| `urlFilter` | String | Regular expression for URL filtering |

### Block Actions

The `actions` array specifies what to do with matching requests:

| Action | Behavior |
|--------|----------|
| `"block-requests"` | Block requests that match the filter, allow them to continue to the network |
| `"block-responses"` | Intercept requests but fetch them server-side and provide the response |

**Sources:** [src/app/settings/defaults.js:5-11]()

### Block Filter Evaluation

```mermaid
flowchart TD
    InScope["Request In Scope"]
    CheckEnabled{"blockFilters.enabled?"}
    CheckType{"Resource type in<br/>blockFilters.reqType?"}
    CheckUrlRegex{"URL matches<br/>blockFilters.urlFilter?"}
    CheckPageId{"Page ID in<br/>blockFilters.pageId?"}
    Blocked["Request Blocked<br/>(sent to UI)"]
    Continue["Request Continues<br/>(sent to UI + network)"]
    
    InScope --> CheckEnabled
    CheckEnabled -->|"No"| Continue
    CheckEnabled -->|"Yes"| CheckType
    CheckType -->|"No"| Continue
    CheckType -->|"Yes"| CheckUrlRegex
    CheckUrlRegex -->|"Yes (matches)"| Continue
    CheckUrlRegex -->|"No (doesn't match)"| CheckPageId
    CheckPageId -->|"Empty or contains page"| Blocked
    CheckPageId -->|"Non-empty and excludes page"| Continue
```

**Filter Inversion Logic:**
- `reqType` filter: Request must be **in the list** to be blocked
- `urlFilter` regex: Request must **NOT match** to be blocked (inverted logic)
- `pageId` filter: If non-empty, request must be **in the list** to be blocked

**Sources:** [src/app/modules/network/network.js:195-214]()

### Block Filter Implementation

The block filter evaluation occurs in the `onRequest()` handler:

```javascript
// Simplified logic from network.js:195-214
let blocked = true;
let urlRegexp;
const blockSettings = this.settingsManager.settings.network.interceptor.blockFilters;

if (blockSettings.urlFilter) {
  try {
    urlRegexp = new RegExp(blockSettings.urlFilter);
  } catch (e) {
    // Invalid regex
  }
}

if (
  !blockSettings.enabled
  || !blockSettings.reqType.includes(type)
  || (urlRegexp && urlRegexp.test(url))
  || (blockSettings.pageId && blockSettings.pageId.length > 0 && !blockSettings.pageId.includes(page.pageId))
) {
  blocked = false;
  req.continue();
}
```

**Sources:** [src/app/modules/network/network.js:195-214]()

---

## Request Interception Flow

This diagram shows the complete flow of a request through scope and block filter evaluation:

```mermaid
flowchart TB
    Browser["Browser Makes Request"]
    onRequest["Network.onRequest()"]
    isRequestInScope["isRequestInScope()"]
    PassThrough["req.continue()<br/>(pass through)"]
    EvalBlock["Evaluate Block Filters"]
    BlockReq["blocked = true<br/>(pause request)"]
    ContinueReq["blocked = false<br/>req.continue()"]
    CreateModel["new Request()<br/>(create model)"]
    DispatchUI["uiEvents.dispatch()<br/>'network.newRequest'"]
    
    Browser --> onRequest
    onRequest --> isRequestInScope
    isRequestInScope -->|"Out of Scope"| PassThrough
    isRequestInScope -->|"In Scope"| EvalBlock
    EvalBlock -->|"Should Block"| BlockReq
    EvalBlock -->|"Should Continue"| ContinueReq
    BlockReq --> CreateModel
    ContinueReq --> CreateModel
    CreateModel --> DispatchUI
    
    subgraph "Settings Manager"
        ScopeSettings["scope.prefixes<br/>scope.reqType"]
        BlockSettings["blockFilters.*"]
    end
    
    isRequestInScope -.reads.-> ScopeSettings
    EvalBlock -.reads.-> BlockSettings
```

**Sources:** [src/app/modules/network/network.js:180-231]()

---

## Request Modification and Continuation

After a request is blocked and sent to the UI, it can be modified and continued via the `network.continueRequest` event:

### Modification Flow

```mermaid
sequenceDiagram
    participant UI as "Network UI"
    participant uiEvents as "uiEvents Bus"
    participant handler as "network.continueRequest Handler"
    participant vars as "Variable Substitution"
    participant req as "Puppeteer Request"
    participant http as "HTTP Send (fallback)"
    
    UI->>uiEvents: Dispatch 'network.continueRequest'
    uiEvents->>handler: Receive modified Request
    handler->>vars: Apply variable substitution
    vars-->>handler: Resolved URL, headers, data
    
    alt Block Responses Enabled
        handler->>http: Send via httpSend()
        http-->>handler: Response
        handler->>uiEvents: Dispatch 'network.newResponse'
    else Normal Flow
        handler->>req: req.continue() with modifications
        alt Continue Succeeds
            req-->>handler: Request sent
        else Continue Fails (unsafe headers)
            handler->>http: Send via httpSend()
            http-->>handler: Response
            handler->>req: req.respond() with response
        end
    end
```

**Sources:** [src/app/modules/network/network.js:67-102]()

### Variable Substitution

When continuing a request, variable substitution is applied to:
- URL via `req.vurl(vars)`
- Headers via `req.vheaders(vars)`
- Body data via `req.vdata(vars)`

For details on variable substitution, see [Variables and Utilities](#6.3).

**Sources:** [src/app/modules/network/network.js:68-76]()

---

## Response Interception

The `blockFilters.actions` array can include `"block-responses"` to intercept responses:

| Action Mode | Request Handling | Response Handling |
|-------------|------------------|-------------------|
| `"block-requests"` | Paused in Puppeteer, sent to UI | Received from network, sent to UI |
| `"block-responses"` | Sent via `httpSend()` from Node.js | Intercepted before browser, sent to UI |

When `"block-responses"` is enabled:
1. Request is sent to UI for inspection/modification
2. Request is executed via `httpSend()` from Node.js
3. Response is sent to UI
4. Browser never sees the original response

**Sources:** [src/app/modules/network/network.js:78-82]()

---

## Page-Specific Filtering

The `blockFilters.pageId` array enables targeting specific browser tabs:

### Page ID Tracking

```mermaid
graph LR
    Browser["Puppeteer Browser"]
    Target["Browser Target"]
    Page["Puppeteer Page"]
    PagesManager["PagesManager"]
    PageObj["Page Object<br/>{pageId, page, targetId}"]
    
    Browser -->|"creates"| Target
    Target -->|"becomes"| Page
    Page -->|"registered in"| PagesManager
    PagesManager -->|"stores"| PageObj
    
    Request["Request"]
    Request -->|"req.frame().page()"| Page
    Page -->|"lookup"| PagesManager
    PagesManager -->|"returns"| PageObj
    PageObj -->|"provides"| pageId["pageId"]
```

**Page ID Usage:**
- Every browser tab/page has a unique integer `pageId`
- If `blockFilters.pageId` is empty, all pages are considered
- If non-empty, only requests from pages in the list are blocked

**Sources:** [src/app/modules/network/network.js:190-210](), [src/app/pages-manager.js:1-54]()

---

## Configuration Interface

Interception rules are configured through the Settings Manager and can be accessed programmatically or through the Settings UI.

### Programmatic Access

```javascript
// Access via settingsManager
const scopeSettings = this.settingsManager.settings.network.interceptor.scope;
const blockSettings = this.settingsManager.settings.network.interceptor.blockFilters;

// Modify settings
this.settingsManager.updateSettings('network.interceptor.scope', {
  prefixes: "https://api.example.com\nhttps://app.example.com",
  reqType: ["xhr", "fetch"]
});
```

**Sources:** [src/app/modules/network/network.js:149-150](), [src/app/modules/network/network.js:197]()

### Settings Persistence

All interception rule changes are persisted to the settings storage (lowdb) and survive application restarts. For details on the settings system, see [Settings and Configuration](#9).

**Sources:** [src/app/settings/defaults.js:1-60]()

---

## Error Handling

### Invalid URL Regex

If `blockFilters.urlFilter` contains an invalid regular expression, the error is caught and dispatched to the UI:

```javascript
if (blockSettings.urlFilter) {
  try {
    urlRegexp = new RegExp(blockSettings.urlFilter);
  } catch (e) {
    this.uiEvents.dispatch("Error", "URL Regexp failed to compile");
  }
}
```

Invalid regex patterns result in the filter being ignored for that request cycle.

**Sources:** [src/app/modules/network/network.js:198-204]()

### Request Continuation Failures

When `req.continue()` fails (e.g., due to unsafe headers), the system falls back to fetching via `httpSend()` and responding with `req.respond()`:

```javascript
try {
  await r.req.continue({
    headers: rdata.headers,
    method: rdata.method,
    postData: rdata.data,
    url: rdata.url
  });
} catch (e) {
  // Fallback to manual fetch
  const resp = await httpSend(rdata);
  r.req.respond({
    status: Number(resp.statusCode),
    headers: resp.headers,
    body: resp.data,
    contentType: resp.headers['content-type'] || 'application/octet-stream',
  });
}
```

**Sources:** [src/app/modules/network/network.js:86-101]()

---

## Summary

Interception rules consist of two layers:

1. **Scope Rules** (inclusive) - Determine which requests are intercepted
   - URL prefix matching
   - Resource type filtering

2. **Block Filters** (selective) - Determine which intercepted requests are blocked/modified
   - Enable/disable toggle
   - Resource type selection
   - Page ID targeting
   - URL regex filtering (inverted logic)
   - Action selection (block-requests vs block-responses)

Both layers work together to provide precise control over network traffic inspection and manipulation.

**Sources:** [src/app/modules/network/network.js:1-253](), [src/app/settings/defaults.js:1-60]()

---

# Page: Request Editor

# Request Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/components/request-creator.jsx](src/gui/components/request-creator.jsx)
- [src/gui/components/request-editor.jsx](src/gui/components/request-editor.jsx)

</details>



## Purpose and Scope

The Request Editor is a dual-panel UI component that provides interactive viewing, editing, and manipulation of HTTP requests and responses. It serves as the primary interface for inspecting intercepted network traffic, modifying request parameters, and viewing response data in multiple formats. The Request Editor is used throughout Wirebrowser in the Network Interceptor, Repeater, and API Collection modules.

For information about the underlying Request and Response data models, see [Request and Response Models](#4.1). For details on automated network interception, see [Interception Rules](#4.2).

## Component Architecture

The Request Editor is implemented as a React component in [src/gui/components/request-editor.jsx:12-331]() and consists of a horizontally split panel layout with request viewing on the left and response viewing on the right.

```mermaid
graph TB
    subgraph RequestEditor["RequestEditor Component"]
        Props["Props<br/>request, onChange<br/>requestActions, responseActions<br/>requestActionsEnabled, responseActionsEnabled"]
        
        subgraph LeftPanel["Request Panel"]
            ReqCodeEditor["CodeEditor<br/>ref: reqEditorRef"]
            ReqViewSelector["View Selector<br/>JSON, JSON+, RAW, cURL"]
            ReqEncodeBtn["URL Encode Button"]
            ReqActionsDropdown["Default Actions Dropdown<br/>Add to Repeater<br/>Add to API Collection<br/>Copy URL"]
            ReqCustomActions["Custom Action Buttons<br/>from requestActions prop"]
        end
        
        subgraph RightPanel["Response Panel"]
            ResCodeEditor["CodeEditor<br/>ref: resEditorRef"]
            ResViewSelector["View Selector<br/>JSON, RAW"]
            ResHTMLPreview["HTML Preview Button"]
            ResCustomActions["Custom Action Buttons<br/>from responseActions prop"]
            HTMLRenderer["HtmlRenderer<br/>overlay component"]
        end
        
        State["Component State<br/>reqView, reqValue, reqModifiedValue<br/>resView, resValue, resModifiedValue<br/>currentRequest<br/>reqActionsEnabled, resActionsEnabled<br/>htmlPreview"]
    end
    
    Props --> State
    State --> ReqCodeEditor
    State --> ResCodeEditor
    ReqViewSelector --> State
    ResViewSelector --> State
    ReqCodeEditor -.onChange.-> State
    ResCodeEditor -.onChange.-> State
    ResHTMLPreview --> HTMLRenderer
    
    ReqCustomActions -.calls.-> getModifiedRequest["getModifiedRequest()"]
    ResCustomActions -.calls.-> getModifiedResponse["getModifiedResponse()"]
    
    getModifiedRequest --> RequestModel["Request Model<br/>new Request(...)"]
    getModifiedResponse --> ResponseModel["Response Model<br/>new Response(...)"]
```

**Sources**: [src/gui/components/request-editor.jsx:12-331]()

## Display Modes and Serialization

The Request Editor supports multiple display formats for both requests and responses, allowing users to view and edit data in the most convenient representation.

### Request Display Formats

| Format | Description | Serialization Method |
|--------|-------------|---------------------|
| `json` | Structured JSON representation with URL, method, headers, and body | `Request.serialize('json')` |
| `json+` | Enhanced JSON with additional metadata | `Request.serialize('json+')` |
| `text` | Raw HTTP request text format | `Request.serialize('text')` |
| `curl` | cURL command format for terminal execution | `Request.serialize('curl')` |

The view format is controlled by a Select component in [src/gui/components/request-editor.jsx:183-193](), and format switching is handled by the `requestViewChange()` function [src/gui/components/request-editor.jsx:106-112]().

### Response Display Formats

| Format | Description | Serialization Method |
|--------|-------------|---------------------|
| `json` | Structured JSON representation with status, headers, and body | `Response.serialize('json')` |
| `text` | Raw HTTP response text format | `Response.serialize('text')` |

Response format is controlled by a Select component in [src/gui/components/request-editor.jsx:280-288](), with switching handled by `responseViewChange()` [src/gui/components/request-editor.jsx:118-125]().

**Sources**: [src/gui/components/request-editor.jsx:102-125](), [src/gui/components/request-editor.jsx:183-193](), [src/gui/components/request-editor.jsx:280-288]()

## Request Modification and Parsing

The Request Editor maintains separate values for the original and modified request/response content, enabling validation and rollback capabilities.

```mermaid
graph LR
    CurrentRequest["currentRequest<br/>Request object"]
    ReqValue["reqValue<br/>serialized string"]
    ReqModifiedValue["reqModifiedValue<br/>user-edited string"]
    
    CodeEditor["CodeEditor<br/>user edits"]
    
    GetModifiedRequest["getModifiedRequest()"]
    ParsedRequest["new Request()<br/>parsed object"]
    
    CurrentRequest -->|serialize| ReqValue
    ReqValue --> CodeEditor
    CodeEditor -->|onChange| ReqModifiedValue
    ReqModifiedValue --> GetModifiedRequest
    GetModifiedRequest -->|parse & validate| ParsedRequest
    
    ParsedRequest -.passed to.-> ActionButtons["Action Button<br/>Callbacks"]
```

The parsing flow is implemented in [src/gui/components/request-editor.jsx:127-140]():

1. **Initial Display**: When a `request` prop is received, it's serialized to the current view format via `requestToString()` [src/gui/components/request-editor.jsx:102-104]()
2. **User Modification**: Edits trigger `handleRequestChange()` [src/gui/components/request-editor.jsx:88-94](), which stores the modified text in `reqModifiedValue`
3. **Action Invocation**: When an action button is clicked, `getModifiedRequest()` parses `reqModifiedValue` back into a Request object [src/gui/components/request-editor.jsx:127-140]()
4. **Error Handling**: Parse errors display a notification and return `undefined` [src/gui/components/request-editor.jsx:134-139]()

The same pattern applies to response modification via `getModifiedResponse()` [src/gui/components/request-editor.jsx:142-155]().

**Sources**: [src/gui/components/request-editor.jsx:88-94](), [src/gui/components/request-editor.jsx:127-155]()

## Default Request Actions

The Request Editor provides three built-in actions accessible via a dropdown menu in the request panel toolbar [src/gui/components/request-editor.jsx:33-60]():

```mermaid
graph LR
    ActionsDropdown["Actions Dropdown<br/>MenuOutlined button"]
    
    AddRepeater["Add to Repeater"]
    AddAPI["Add to API Collection"]
    CopyURL["Copy URL"]
    
    ActionsDropdown --> AddRepeater
    ActionsDropdown --> AddAPI
    ActionsDropdown --> CopyURL
    
    AddRepeater -->|dispatchEvent| RepeaterAdd["repeater.add<br/>highlightTab('repeater')"]
    AddAPI -->|dispatchEvent| APIAdd["apicollection.add<br/>highlightTab('apicollection')"]
    CopyURL -->|copyToClipboard| Clipboard["System Clipboard"]
```

### Action Implementations

| Action | Event Dispatched | Additional Effect | Line Reference |
|--------|------------------|-------------------|----------------|
| Add to Repeater | `repeater.add` | Highlights Repeater tab | [src/gui/components/request-editor.jsx:35-41]() |
| Add to API Collection | `apicollection.add` | Highlights API Collection tab | [src/gui/components/request-editor.jsx:43-50]() |
| Copy URL | N/A (clipboard) | Copies `currentRequest.url` | [src/gui/components/request-editor.jsx:53-58]() |

All actions operate on `currentRequest` and check for its existence before executing [src/gui/components/request-editor.jsx:36-37]().

**Sources**: [src/gui/components/request-editor.jsx:33-60]()

## Custom Action Buttons

The Request Editor accepts custom action configurations through the `requestActions` and `responseActions` props, allowing different usage contexts to provide specialized functionality.

### Action Configuration Structure

```javascript
// Example from RequestCreator component
requestActions={{
  position: "end",  // "start" or "end" - button alignment
  buttons: [
    {
      label: "Send",
      type: "primary",  // Ant Design button type
      onClick: (modifiedRequest) => {
        // Handle the modified request
      }
    }
  ]
}}
```

### Action Button Rendering

The request panel renders custom actions in [src/gui/components/request-editor.jsx:208-253]():

1. **Simple Buttons**: Direct onClick handler receiving the modified Request object [src/gui/components/request-editor.jsx:236-249]()
2. **Dropdown Buttons**: Multiple sub-actions accessible via dropdown menu [src/gui/components/request-editor.jsx:213-234]()

Action buttons are automatically disabled when `requestActionsEnabled` or `responseActionsEnabled` props are `false` [src/gui/components/request-editor.jsx:216](), [src/gui/components/request-editor.jsx:239]().

**Sources**: [src/gui/components/request-editor.jsx:208-253](), [src/gui/components/request-editor.jsx:301-324]()

## URL Encoding Utility

The Request Editor provides a URL encoding button that encodes the request URL while preserving template variable syntax [src/gui/components/request-editor.jsx:157-166]():

```javascript
const encodeRequestUrl = () => {
  const r = getModifiedRequest();
  if(!r) return;
  const url = decodeURI(r.url);
  r.url = encodeURI(url)
    .replace(/%7B/g, "{")
    .replace(/%7D/g, "}");  // Keep variables unencoded
  setCurrentRequest(r);
  setReqValue(r.serialize(reqView));
}
```

This utility is critical for maintaining variable substitution functionality (see [Variable Substitution System](#13.3)) while ensuring URLs are properly encoded for transmission.

**Sources**: [src/gui/components/request-editor.jsx:157-166]()

## HTML Preview Feature

For responses with HTML content, the Request Editor provides an HTML preview overlay that renders the response body in a sandboxed viewer [src/gui/components/request-editor.jsx:262-268](), [src/gui/components/request-editor.jsx:289-294]().

```mermaid
graph TB
    ResPanel["Response Panel"]
    PreviewBtn["HTML Preview Button<br/>FundViewOutlined icon"]
    
    SetState["setHtmlPreview()<br/>html: response.data<br/>baseUrl: request.url"]
    
    Overlay["Absolute Positioned Overlay<br/>z-index: 999"]
    CloseBtn["Close Button<br/>CloseOutlined icon"]
    Renderer["HtmlRenderer Component"]
    
    ResPanel --> PreviewBtn
    PreviewBtn -->|onClick| SetState
    SetState --> Overlay
    Overlay --> CloseBtn
    Overlay --> Renderer
    CloseBtn -->|onClick| ClearState["setHtmlPreview(null)"]
```

The HTML preview:
- Uses the response body as HTML content [src/gui/components/request-editor.jsx:291]()
- Sets the request URL as the base URL for relative resource resolution [src/gui/components/request-editor.jsx:292]()
- Renders in an absolute-positioned overlay at z-index 999 [src/gui/components/request-editor.jsx:263]()
- Can be closed to return to the code editor view [src/gui/components/request-editor.jsx:265]()

**Sources**: [src/gui/components/request-editor.jsx:262-294]()

## RequestCreator Wrapper Component

The `RequestCreator` component [src/gui/components/request-creator.jsx:9-126]() wraps the Request Editor to add request execution capabilities, primarily used in the Repeater module.

```mermaid
sequenceDiagram
    participant User
    participant RequestCreator
    participant History["Request History<br/>Array"]
    participant UIEvents["UI Events Bus"]
    participant Network["Network Module"]
    
    User->>RequestCreator: Click Send button
    RequestCreator->>RequestCreator: Check if request modified
    
    alt Request modified
        RequestCreator->>History: Push new request to history
        RequestCreator->>History: Update currentRequestIndex
    end
    
    RequestCreator->>RequestCreator: setActionsEnabled(false)
    RequestCreator->>UIEvents: dispatchApiEvent("network.sendUserRequest")
    UIEvents->>Network: Execute request
    
    Network->>UIEvents: "network.sendUserRequestExecuted"
    UIEvents->>RequestCreator: Store executingRequestId
    
    Network->>UIEvents: "network.sendUserRequestDone"
    UIEvents->>RequestCreator: Receive Response
    
    RequestCreator->>RequestCreator: Create Response object
    RequestCreator->>History: Update history with response
    RequestCreator->>RequestCreator: setActionsEnabled(true)
    RequestCreator->>User: Display response
```

### Key Features

| Feature | Implementation | Line Reference |
|---------|----------------|----------------|
| History Navigation | Maintains array of requests with prev/next buttons | [src/gui/components/request-creator.jsx:16](), [src/gui/components/request-creator.jsx:66-74]() |
| Request Execution | Dispatches `network.sendUserRequest` event | [src/gui/components/request-creator.jsx:46-55]() |
| Response Handling | Listens for `network.sendUserRequestDone` event | [src/gui/components/request-creator.jsx:31-43]() |
| Loading State | Shows overlay with loading spinner and cancel button | [src/gui/components/request-creator.jsx:105-122]() |
| Request Cancellation | Dispatches `network.cancelUserRequest` event | [src/gui/components/request-creator.jsx:57-64]() |

### Event Integration

The RequestCreator uses the `useApiEvent` hook [src/gui/components/request-creator.jsx:27-44]() to coordinate with the Network module:

- **`network.sendUserRequest`**: Initiates request execution with a Request object
- **`network.sendUserRequestExecuted`**: Confirms request has been sent, provides request ID
- **`network.sendUserRequestDone`**: Delivers the Response object when completed
- **`network.cancelUserRequest`**: Aborts an executing request by ID

**Sources**: [src/gui/components/request-creator.jsx:9-126]()

## Integration with Other Modules

The Request Editor integrates with multiple Wirebrowser modules through event dispatching and shared data models:

```mermaid
graph TB
    RequestEditor["RequestEditor Component"]
    
    subgraph Integrations["Integration Points"]
        Repeater["Repeater Module<br/>repeater.add event"]
        APICollection["API Collection Module<br/>apicollection.add event"]
        Network["Network Module<br/>Request/Response display"]
        Tools["Tools Module<br/>Request editing utilities"]
    end
    
    subgraph SharedModels["Shared Data Models"]
        RequestModel["Request Model<br/>from @/../common/models"]
        ResponseModel["Response Model<br/>from @/../common/models"]
    end
    
    RequestEditor -->|dispatches| Repeater
    RequestEditor -->|dispatches| APICollection
    RequestEditor -->|displays data from| Network
    RequestEditor -->|provides UI for| Tools
    
    RequestEditor -.uses.-> RequestModel
    RequestEditor -.uses.-> ResponseModel
    
    Repeater -.receives.-> RequestModel
    APICollection -.receives.-> RequestModel
```

### Usage Contexts

1. **Network Interceptor**: Displays intercepted requests/responses in read-only mode
2. **Repeater**: Wraps with RequestCreator for request execution and history
3. **API Collection**: Displays and edits saved API requests
4. **Tools Module**: Used for utility features requiring request manipulation

The component's flexibility comes from its prop-based configuration, allowing different modules to provide custom action buttons while maintaining a consistent editing interface.

**Sources**: [src/gui/components/request-editor.jsx:39-49](), [src/gui/components/request-creator.jsx:1-126]()

---

# Page: Memory Analysis

# Memory Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)

</details>



## Purpose and Scope

This document provides an overview of Wirebrowser's memory analysis capabilities, which enable deep inspection of JavaScript heap memory in Chromium-based browser instances. The memory system offers three distinct analysis modes—Live Object Search, Heap Snapshots, and Origin Trace (BDHS)—each designed for specific investigation scenarios. All three modes share a common Object Similarity Engine for structural comparison.

For detailed information on each analysis mode, see:
- Live Object Search: [#5.1](#5.1)
- Heap Snapshots: [#5.2](#5.2)
- Origin Trace (BDHS): [#5.3](#5.3)
- Object Similarity Engine: [#5.4](#5.4)

---

## Three Analysis Modes

The Memory module provides three complementary approaches to JavaScript memory analysis, each with distinct capabilities and constraints:

| Mode | Timing | Target | Patching | Primary Use Case |
|------|--------|--------|----------|------------------|
| **Live Object Search** | Runtime | Objects only | ✅ Yes | Find and modify live objects in memory |
| **Heap Snapshots** | Point-in-time | Objects + primitives | ❌ No | Search complete heap state including strings |
| **Origin Trace (BDHS)** | Temporal (multi-snapshot) | Objects + primitives | ❌ No | Trace when and where values first appear |

### Live Object Search

Scans the active JavaScript heap via Chrome DevTools Protocol's `Runtime` domain. Supports regex, structural, and similarity-based searches. Enables runtime patching—the ability to modify object properties while the application runs.

**Key constraint**: Cannot detect primitives (strings, numbers) due to V8 internals. Only objects with identity are searchable.

### Heap Snapshots

Captures a complete V8 heap snapshot using `HeapProfiler.takeHeapSnapshot`. Includes all objects, primitives, closure-captured values, and unreachable nodes. Enables search for strings and primitive values that Live Object Search cannot detect.

**Key constraint**: Read-only. Snapshots represent frozen memory state at capture time.

### Origin Trace (BDHS)

Performs step-out debugger execution, capturing heap snapshots at each function boundary. Searches each snapshot to identify when a target value first appears. Maps origins to user-land functions while filtering framework internals.

**Key capability**: Provides temporal dimension. Answers "when did this value first exist?" and "which function introduced it?"

Sources: [README.md:18-30](), [docs/BDHS-Origin-Trace.md:218-246]()

---

## Memory Module Architecture

The following diagram shows how the Memory module integrates with Wirebrowser's core architecture:

```mermaid
graph TB
    subgraph "Renderer Process (React)"
        MemoryUI["Memory UI Component"]
        UserActions["User Actions<br/>(search, patch, BDHS)"]
    end
    
    subgraph "Main Process Communication"
        UIEventsBus["UI Events Bus<br/>(IPC Channel)"]
    end
    
    subgraph "Main Process - Memory Module"
        MemoryModule["Memory Module"]
        
        subgraph "Analysis Modes"
            LiveSearch["Live Object Search"]
            SnapshotAnalysis["Heap Snapshot Analysis"]
            BDHS["Origin Trace (BDHS)"]
        end
        
        subgraph "Shared Infrastructure"
            SimilarityEngine["Object Similarity Engine"]
            Tokenizer["Object Tokenizer"]
            JaccardSim["Jaccard Similarity"]
            DiceSim["Dice/Fuzzy Similarity"]
            SimHashGen["SimHash Generator"]
        end
    end
    
    subgraph "Browser Control Layer"
        PagesMgr["Pages Manager"]
        CDPSessions["CDP Sessions"]
    end
    
    subgraph "Browser Instance"
        Browser["Chromium Browser"]
        RuntimeDomain["Runtime Domain"]
        HeapProfiler["HeapProfiler Domain"]
        DebuggerDomain["Debugger Domain"]
    end
    
    UserActions --> MemoryUI
    MemoryUI --> UIEventsBus
    UIEventsBus --> MemoryModule
    
    MemoryModule --> LiveSearch
    MemoryModule --> SnapshotAnalysis
    MemoryModule --> BDHS
    
    LiveSearch --> SimilarityEngine
    SnapshotAnalysis --> SimilarityEngine
    BDHS --> SimilarityEngine
    
    SimilarityEngine --> Tokenizer
    Tokenizer --> JaccardSim
    Tokenizer --> DiceSim
    Tokenizer --> SimHashGen
    
    LiveSearch --> PagesMgr
    SnapshotAnalysis --> PagesMgr
    BDHS --> PagesMgr
    
    PagesMgr --> CDPSessions
    
    LiveSearch --> RuntimeDomain
    SnapshotAnalysis --> HeapProfiler
    BDHS --> HeapProfiler
    BDHS --> DebuggerDomain
    
    CDPSessions --> Browser
    RuntimeDomain --> Browser
    HeapProfiler --> Browser
    DebuggerDomain --> Browser
    
    MemoryModule -.reports results.-> UIEventsBus
    UIEventsBus -.updates.-> MemoryUI
```

**Memory Module Integration**

The Memory module operates in the Electron main process and communicates with the React UI via the UI Events bus (IPC). All three analysis modes access the browser through the Pages Manager, which maintains CDP session mappings. Each mode uses different CDP domains:

- **Live Object Search**: `Runtime.queryObjects`, `Runtime.getProperties`
- **Heap Snapshots**: `HeapProfiler.takeHeapSnapshot`
- **Origin Trace (BDHS)**: `Debugger.stepOut`, `HeapProfiler.takeHeapSnapshot`

Sources: [README.md:8-33](), High-level system diagrams (Diagram 3)

---

## Data Flow: Memory Search Operation

This diagram illustrates the typical flow for a memory search operation:

```mermaid
sequenceDiagram
    participant User
    participant MemoryUI as "Memory UI<br/>(Renderer)"
    participant UIEvents as "UI Events Bus"
    participant MemoryMod as "Memory Module<br/>(Main Process)"
    participant PagesMgr as "Pages Manager"
    participant CDP as "CDP Session"
    participant Browser
    participant SimilarityEngine as "Similarity Engine"
    
    User->>MemoryUI: Initiate search<br/>(value, mode, tabId)
    MemoryUI->>UIEvents: Dispatch memory.search event
    UIEvents->>MemoryMod: Route to Memory Module
    
    alt Live Object Search
        MemoryMod->>PagesMgr: Get CDP session for tabId
        PagesMgr->>CDP: Return active session
        MemoryMod->>CDP: Runtime.queryObjects()
        CDP->>Browser: Execute heap scan
        Browser->>CDP: Return object references
        CDP->>MemoryMod: Object results
        
        opt Similarity search requested
            MemoryMod->>SimilarityEngine: Compare objects
            SimilarityEngine->>MemoryMod: Filtered results
        end
        
    else Heap Snapshot
        MemoryMod->>PagesMgr: Get CDP session for tabId
        PagesMgr->>CDP: Return active session
        MemoryMod->>CDP: HeapProfiler.takeHeapSnapshot()
        CDP->>Browser: Capture heap
        Browser->>CDP: Stream snapshot data
        CDP->>MemoryMod: Parsed snapshot
        MemoryMod->>MemoryMod: Search snapshot nodes
        
        opt Similarity search
            MemoryMod->>SimilarityEngine: Compare objects
            SimilarityEngine->>MemoryMod: Filtered results
        end
        
    else Origin Trace (BDHS)
        MemoryMod->>PagesMgr: Get CDP session for tabId
        PagesMgr->>CDP: Return active session
        MemoryMod->>CDP: Debugger.setBreakpoint()<br/>on user event
        User->>Browser: Trigger event
        Browser->>CDP: Breakpoint hit
        MemoryMod->>CDP: Debugger.stepOut()
        
        loop For each function boundary
            Browser->>CDP: Paused at return
            MemoryMod->>CDP: HeapProfiler.takeHeapSnapshot()
            CDP->>Browser: Capture heap
            Browser->>CDP: Snapshot data
            MemoryMod->>MemoryMod: Search snapshot
            MemoryMod->>SimilarityEngine: Compare objects
            
            alt Target found
                MemoryMod->>MemoryMod: Record origin snapshot
                MemoryMod->>CDP: Continue with tolerance window
            else Target not found
                MemoryMod->>CDP: Debugger.stepOut()
            end
        end
    end
    
    MemoryMod->>UIEvents: Dispatch memory.results
    UIEvents->>MemoryUI: Update UI with results
    MemoryUI->>User: Display results
```

**Search Flow Characteristics**

Each mode follows a different execution pattern:
- **Live Object Search**: Single CDP call, immediate results
- **Heap Snapshots**: Capture once, search locally
- **BDHS**: Iterative stepping with snapshot capture at each pause

All modes integrate the Object Similarity Engine when structural or shape-based searches are requested.

Sources: [docs/BDHS-Origin-Trace.md:55-151](), High-level system diagrams (Diagram 3)

---

## Mode Comparison: Capabilities Matrix

| Feature | Live Object Search | Heap Snapshots | Origin Trace (BDHS) |
|---------|-------------------|----------------|---------------------|
| **Search primitives** | ❌ No (V8 limitation) | ✅ Yes | ✅ Yes |
| **Search objects** | ✅ Yes | ✅ Yes | ✅ Yes |
| **Find closure-captured values** | ❌ Limited | ✅ Yes | ✅ Yes |
| **Runtime patching** | ✅ Yes | ❌ No | ❌ No |
| **Temporal tracking** | ❌ No | ❌ No | ✅ Yes |
| **Function-level origin mapping** | ❌ No | ❌ No | ✅ Yes |
| **Structural similarity** | ✅ Yes | ✅ Yes | ✅ Yes |
| **Performance** | Fast (single scan) | Medium (parse overhead) | Slow (multiple captures) |
| **Memory overhead** | Low | Medium | High |
| **Real-time updates** | ✅ Yes | ❌ No | ❌ No |

### When to Use Each Mode

**Use Live Object Search when:**
- Need to find objects by structure or pattern in real-time
- Want to modify object state without reloading the page
- Investigating state machines, config objects, or handlers
- Need interactive exploration of live heap

**Use Heap Snapshots when:**
- Searching for strings or primitive values (tokens, IDs, URLs)
- Need to find closure-captured variables
- Want to analyze memory at a specific moment
- Investigating memory leaks or object retention

**Use Origin Trace (BDHS) when:**
- Need to know where a value was created
- Tracing data flow through framework layers
- Investigating minified/bundled code
- Analyzing temporal state evolution
- Need to map values to user-land functions

Sources: [docs/BDHS-Origin-Trace.md:218-246](), [README.md:18-30]()

---

## Code Structure

The Memory subsystem consists of backend analysis logic and frontend UI components. The following diagram maps conceptual components to code entities:

```mermaid
graph TB
    subgraph "Frontend Components"
        MemoryJSX["src/ui/memory.jsx<br/>Main Memory UI"]
        LiveSearchUI["Live Search Panel"]
        SnapshotUI["Snapshot Search Panel"]
        BDHSPanel["BDHS/Origin Trace Panel"]
        ResultsDisplay["Results Display<br/>Table + Details"]
    end
    
    subgraph "Backend Memory Logic"
        MemoryModule["lib/memory.js<br/>Memory Module Core"]
        LiveSearchBackend["Live Object Search<br/>Implementation"]
        SnapshotParser["Snapshot Parser<br/>Heap Analysis"]
        BDHSEngine["BDHS Engine<br/>Debugger + Snapshots"]
    end
    
    subgraph "Shared Analysis Infrastructure"
        SimilarityModule["lib/similarity.js<br/>Similarity Engine"]
        TokenizerFunc["tokenize()<br/>Object Tokenization"]
        JaccardFunc["jaccardSimilarity()"]
        DiceFunc["diceSimilarity()"]
        SimHashFunc["generateSimHash()"]
    end
    
    subgraph "CDP Interaction Layer"
        PagesManager["lib/pages.js<br/>Pages Manager"]
        CDPClient["CDP Client Sessions"]
    end
    
    MemoryJSX --> LiveSearchUI
    MemoryJSX --> SnapshotUI
    MemoryJSX --> BDHSPanel
    MemoryJSX --> ResultsDisplay
    
    LiveSearchUI -.IPC.-> MemoryModule
    SnapshotUI -.IPC.-> MemoryModule
    BDHSPanel -.IPC.-> MemoryModule
    
    MemoryModule --> LiveSearchBackend
    MemoryModule --> SnapshotParser
    MemoryModule --> BDHSEngine
    
    LiveSearchBackend --> SimilarityModule
    SnapshotParser --> SimilarityModule
    BDHSEngine --> SimilarityModule
    
    SimilarityModule --> TokenizerFunc
    TokenizerFunc --> JaccardFunc
    TokenizerFunc --> DiceFunc
    TokenizerFunc --> SimHashFunc
    
    LiveSearchBackend --> PagesManager
    SnapshotParser --> PagesManager
    BDHSEngine --> PagesManager
    
    PagesManager --> CDPClient
```

**Code Organization**

While exact file paths would require codebase inspection, the typical structure follows Electron conventions:

- **Frontend**: React components in `src/ui/` for rendering search interfaces and results
- **Backend**: Memory analysis logic in `lib/` or similar, handling CDP communication
- **Shared**: Similarity engine used across all modes, likely in a dedicated module

Key functions typically include:
- Object serialization for display
- Snapshot parsing and node traversal
- Debugger control for BDHS stepping
- Similarity computation (Jaccard, Dice, SimHash)

Sources: High-level system diagrams (Diagram 3)

---

## Object Similarity Engine Integration

All three analysis modes share the Object Similarity Engine, enabling consistent structural comparison across live memory, snapshots, and temporal BDHS traces.

```mermaid
graph LR
    subgraph "Analysis Modes (Consumers)"
        LiveSearch["Live Object Search"]
        SnapshotSearch["Snapshot Search"]
        BDHSSearch["BDHS Search"]
    end
    
    subgraph "Similarity Engine"
        Interface["compare(obj1, obj2)"]
        
        subgraph "Algorithms"
            Tokenizer["Tokenizer<br/>Extract structure"]
            Jaccard["Jaccard Similarity<br/>Token set comparison"]
            Dice["Dice/Fuzzy<br/>Key matching"]
            SimHash["SimHash<br/>Locality-sensitive hash"]
        end
        
        Hybrid["Hybrid Metric<br/>Combined score"]
    end
    
    LiveSearch --> Interface
    SnapshotSearch --> Interface
    BDHSSearch --> Interface
    
    Interface --> Tokenizer
    Tokenizer --> Jaccard
    Tokenizer --> Dice
    Tokenizer --> SimHash
    
    Jaccard --> Hybrid
    Dice --> Hybrid
    SimHash --> Hybrid
    
    Hybrid --> Interface
```

**Hybrid Similarity Approach**

Pure SimHash performs poorly on small or sparse JavaScript objects. The hybrid engine combines:

1. **Jaccard similarity**: Set-based comparison of structural tokens (keys, value types)
2. **Dice/fuzzy similarity**: Fuzzy matching of nested key paths
3. **SimHash**: Locality-sensitive hashing for large objects

This enables robust matching for:
- Small state objects (where SimHash alone fails)
- Deeply nested structures (where token sets alone are insufficient)
- Object families with slight variations (tolerant matching)

The same similarity API is exposed to all three analysis modes, enabling seamless cross-mode queries like:
- "Find all objects shaped like this one" (Live Search)
- "Search snapshot for similar objects" (Snapshot)
- "Trace first appearance of this object family" (BDHS)

Sources: [docs/BDHS-Origin-Trace.md:179-215](), [README.md:31-33]()

---

## Common Investigation Patterns

### Pattern 1: Find → Trace → Patch

**Scenario**: Unknown value appears in application behavior

1. **Find**: Use Live Object Search to locate the value in memory
2. **Trace**: Reload page, run BDHS to identify where it's created
3. **Patch**: Use Live Search to modify related objects and test hypotheses

**Example use case**: Tracing a JWT-like token in request headers

### Pattern 2: Snapshot → Similarity → Temporal

**Scenario**: Investigate object state evolution

1. **Snapshot**: Capture heap at specific moment
2. **Similarity**: Find structurally similar objects
3. **Temporal**: Run BDHS using similarity signature to trace origins

**Example use case**: Finding where configuration objects are initialized

### Pattern 3: Live Scan → Runtime Modification

**Scenario**: Test edge cases without UI interaction

1. **Live Scan**: Find state machine or config object
2. **Modify**: Patch properties to simulate error conditions
3. **Observe**: Watch application behavior change in real-time

**Example use case**: Security testing, bypassing client-side checks

### Pattern 4: BDHS Tolerance Window

**Scenario**: Understanding value creation context

1. **Trigger**: Start BDHS with target value
2. **Capture**: BDHS finds first match and captures N snapshots before/after
3. **Analyze**: Review tolerance window to see precursor data structures

**Example use case**: Identifying which functions prepare data before final state

Sources: [docs/BDHS-Origin-Trace.md:273-391](), [README.md:18-29]()

---

## Performance Characteristics

| Operation | Performance Impact | Recommendations |
|-----------|-------------------|-----------------|
| **Live Object Search** | Low-Medium | Fast for targeted searches; slower for broad scans |
| **Heap Snapshot Capture** | Medium-High | Pauses execution briefly; larger heaps take longer |
| **Snapshot Search** | Low | Fast after initial parse; in-memory operation |
| **BDHS Execution** | High | Multiple snapshots + stepping; expect significant overhead |
| **Similarity Computation** | Medium | Depends on object size and complexity |

**Memory Overhead**

- **Live Search**: Minimal (references only)
- **Single Snapshot**: ~50-500MB depending on application size
- **BDHS**: N × snapshot size (can exceed 1GB for long traces)

**Best Practices**

- Use Live Search for interactive exploration
- Use Snapshots when primitives are needed
- Use BDHS selectively on specific user interactions
- Configure BDHS tolerance window to balance context vs. overhead
- Filter results using similarity thresholds to reduce noise

Sources: [docs/BDHS-Origin-Trace.md:55-70]()

---

## Limitations and Constraints

### Live Object Search Limitations

- **Cannot detect primitives**: V8 does not expose primitive identity via Runtime domain
- **Limited closure visibility**: Only reachable objects are found
- **Performance**: Full heap scans on large applications can be slow

### Heap Snapshot Limitations

- **Read-only**: Cannot modify values in snapshots
- **Capture overhead**: Heap snapshots pause execution
- **Memory cost**: Large snapshots consume significant memory

### BDHS Limitations

- **Function-level granularity**: Cannot pinpoint exact line of origin due to CDP stepping
- **Heuristic handler detection**: Not fully deterministic; works best on common frameworks
- **Not a complete trace**: Step-out creates sparse timeline, not instruction-level trace
- **Performance**: Multiple snapshots make BDHS slow for long executions
- **Framework filtering**: Blackboxing heuristics may miss some framework code

### General Constraints

- **V8-specific**: Features depend on Chrome DevTools Protocol and V8 internals
- **Framework compatibility**: Some SPAs may interfere with debugger attachment
- **Async boundaries**: BDHS follows synchronous step-out, may miss async transitions

Sources: [docs/BDHS-Origin-Trace.md:31-52](), [docs/BDHS-Origin-Trace.md:244-246]()

---

## Integration with Other Modules

The Memory module integrates with other Wirebrowser subsystems:

| Integration Point | Purpose | Related Page |
|------------------|---------|--------------|
| **Network Module** | Correlate request/response payloads with memory objects | [#4](#4) |
| **Automation** | Run scripts to trigger conditions for memory analysis | [#6](#6) |
| **API Collection** | Extract values from memory to populate API requests | [#7](#7) |
| **Pages Manager** | Track which browser page/tab to analyze | [#11.1](#11.1) |
| **Settings** | Configure memory analysis behavior and help visibility | [#9](#9) |

### Cross-Module Workflows

**Network → Memory**: When suspicious data appears in network traffic, use Memory to trace its origin

**Memory → Automation**: Patch objects found via Live Search, then run automation scripts to validate behavior

**BDHS → API Collection**: Extract values discovered via Origin Trace and add to API request templates

Sources: High-level system diagrams (Diagram 2), [README.md:108-126]()

---

## Summary

Wirebrowser's Memory Analysis system provides three complementary modes for JavaScript heap inspection:

1. **Live Object Search**: Real-time scanning and runtime patching of live objects
2. **Heap Snapshots**: Point-in-time analysis including primitives and closure-captured values
3. **Origin Trace (BDHS)**: Temporal multi-snapshot analysis to identify value origins

All modes share a Hybrid Structural Similarity Engine that enables shape-based searches and cross-modal queries. This architecture supports investigation workflows that combine finding, tracing, and patching—capabilities traditional debuggers cannot provide in framework-heavy, async-intensive applications.

For implementation details on each mode, see the child pages: [#5.1](#5.1), [#5.2](#5.2), [#5.3](#5.3), [#5.4](#5.4).

Sources: [README.md:8-33](), [docs/BDHS-Origin-Trace.md:1-448](), High-level system diagrams

---

# Page: Live Object Search

# Live Object Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)
- [src/app/modules/heap/search-byroot.js](src/app/modules/heap/search-byroot.js)
- [src/app/modules/heap/search-global.js](src/app/modules/heap/search-global.js)
- [src/app/object-similarity.js](src/app/object-similarity.js)
- [src/gui/components/console.jsx](src/gui/components/console.jsx)

</details>



## Purpose and Scope

This document describes the **Live Object Search** subsystem, which enables real-time scanning and patching of JavaScript objects in the live heap via Chrome DevTools Protocol (CDP). Live Object Search is one of three memory analysis modes in Wirebrowser, complementing [Heap Snapshots](#5.2) and [Origin Trace (BDHS)](#5.3). Unlike snapshot-based analysis, Live Object Search operates on the runtime heap, allowing both inspection and modification of live objects.

For information about the shared similarity engine used across all memory modes, see [Object Similarity Engine](#5.4). For temporal analysis of value origins, see [Origin Trace (BDHS)](#5.3).

---

## Overview

Live Object Search provides runtime heap exploration capabilities through CDP's `Runtime` domain. It scans live JavaScript objects using regex patterns, structural matching, and similarity-based queries. The system operates in two distinct search modes and supports runtime object patching—the ability to modify objects in-place while the application continues executing.

**Key Characteristics:**
- Operates on live heap (not snapshots)
- Finds objects unreachable from global scope
- Supports regex, structural, and similarity-based search
- Enables runtime patching of matched objects
- Cannot detect primitive values (V8 constraint)
- Returns up to 100 results per search
- Tracks circular references and enforces depth limits

**Sources:** [README.md:18-20](), [docs/BDHS-Origin-Trace.md:240-270]()

---

## Architecture and Search Flow

```mermaid
graph TB
    subgraph "UI Layer"
        MemUI["Memory UI Component"]
        SearchForm["Search Form<br/>(filters, scope, similarity)"]
        ResultsView["Results Viewer<br/>(object list + patching UI)"]
    end
    
    subgraph "Backend Search Logic"
        HeapAPI["heap.js API"]
        SearchGlobal["searchGlobalToEvaluate()<br/>Class instances scan"]
        SearchByRoot["searchByRootToEvaluate()<br/>Root object traversal"]
    end
    
    subgraph "CDP Runtime Domain"
        RuntimeDomain["Runtime.evaluate()<br/>Runtime.queryObjects()"]
        LiveHeap["Live V8 Heap"]
    end
    
    subgraph "Shared Utilities"
        ObjSim["ObjectSimilarity class<br/>hybridSimilarity()"]
        IterateFn["iterate()<br/>Object/Array/Map/Set walker"]
        SerializeFn["safeStringify()<br/>Object serializer"]
        TextMatchesFn["textMatches()<br/>Regex engine"]
    end
    
    MemUI --> SearchForm
    SearchForm --> HeapAPI
    HeapAPI --> SearchGlobal
    HeapAPI --> SearchByRoot
    
    SearchGlobal --> RuntimeDomain
    SearchByRoot --> RuntimeDomain
    
    SearchGlobal --> ObjSim
    SearchGlobal --> IterateFn
    SearchGlobal --> SerializeFn
    SearchGlobal --> TextMatchesFn
    
    SearchByRoot --> ObjSim
    SearchByRoot --> IterateFn
    SearchByRoot --> SerializeFn
    SearchByRoot --> TextMatchesFn
    
    RuntimeDomain --> LiveHeap
    
    HeapAPI --> ResultsView
    ResultsView --> RuntimeDomain
```

**Sources:** [src/app/modules/heap/search-global.js:1-97](), [src/app/modules/heap/search-byroot.js:1-103]()

---

## Search Modes

Live Object Search operates in two distinct modes, each accessing the heap differently.

### Global Class-Based Search

The **global search** mode uses `Runtime.queryObjects()` to retrieve all instances of specified JavaScript classes, then filters them based on search criteria.

**Function:** `searchGlobalToEvaluate()`  
**Location:** [src/app/modules/heap/search-global.js:1-97]()

**Process:**
1. Accept `classInstances` array from `Runtime.queryObjects()`
2. Filter non-inspectable objects via `isInspectable()` [src/app/modules/heap/search-global.js:9-31]()
3. Iterate over each instance using `iterate()` function
4. Match against `propertySearch`, `valueSearch`, `classSearch` criteria
5. Optionally compute object similarity score
6. Serialize and return matched objects

**Inspectability Check:**
Objects are rejected if they:
- Are `null` or non-object types
- Are not `Object`, `Array`, `Map`, or `Set` types
- Contain native code getters (security risk)

**Sources:** [src/app/modules/heap/search-global.js:34-96]()

---

### Root-Based Traversal Search

The **root search** mode traverses the object graph starting from a specified root expression (e.g., `window`, `document`, custom global).

**Function:** `searchByRootToEvaluate()`  
**Location:** [src/app/modules/heap/search-byroot.js:1-103]()

**Process:**
1. Evaluate root expression to obtain starting object [src/app/modules/heap/search-byroot.js:102]()
2. Recursively traverse object graph up to `maxDepth` (default 125)
3. Track visited objects in `WeakSet` to prevent circular references [src/app/modules/heap/search-byroot.js:11-24]()
4. Build property paths (e.g., `window.obj.property`)
5. Match objects against search criteria
6. Optionally compute similarity scores
7. Return matched objects with full property paths

**Path Construction:**
- Standard objects: `root.key`
- Arrays: `root[index]`
- Maps: `root.<map>[key]`
- Sets: `root.<set>[index]`

**Sources:** [src/app/modules/heap/search-byroot.js:9-103]()

---

## Search Criteria System

Both search modes support three independent filter types that can be combined:

| Filter Type | Matches Against | Example |
|-------------|-----------------|---------|
| **Property Search** | Object keys/property names | Regex: `/token/i` finds objects with `authToken` property |
| **Value Search** | Primitive values only | Regex: `/admin/` finds objects containing "admin" strings |
| **Class Search** | Constructor name | Regex: `/^Request/` finds all `Request`, `RequestOptions` instances |

### Filter Logic

All three filters are applied with **AND logic**:
- If no filters specified → all objects match
- If `propertySearch` specified → must have matching property name
- If `valueSearch` specified → must have matching primitive value
- If `classSearch` specified → constructor name must match
- All specified filters must pass

**Implementation:**
```javascript
let propMatches = !propertySearch || !propertySearch[0];
let valMatches = !valueSearch || !valueSearch[0];
let classMatches = !classSearch || !classSearch[0];

// Check each criterion...
if (propMatches && valMatches && classMatches) {
  // Object matches
}
```

**Sources:** [src/app/modules/heap/search-byroot.js:36-68](), [src/app/modules/heap/search-global.js:43-82]()

---

## Object Similarity Integration

Live Object Search integrates the [Object Similarity Engine](#5.4) for structural matching. When enabled, the similarity system compares each matched object against a reference object using hybrid structural similarity.

```mermaid
graph LR
    subgraph "Search Process"
        MatchedObj["Matched Object<br/>(passed regex filters)"]
        RefObj["Reference Object<br/>(user-provided structure)"]
    end
    
    subgraph "ObjectSimilarity"
        HybridSim["hybridSimilarity(obj1, obj2, alpha)"]
        Tokenize["_objectToTokens()<br/>Structural decomposition"]
        Jaccard["_jaccardTokens()<br/>Token set similarity"]
        Fuzzy["_fuzzyKeySimilarity()<br/>Dice coefficient"]
    end
    
    subgraph "Filtering"
        Threshold["Similarity >= threshold<br/>(user-defined)"]
        Results["Final Results<br/>(with similarity scores)"]
    end
    
    MatchedObj --> HybridSim
    RefObj --> HybridSim
    
    HybridSim --> Tokenize
    Tokenize --> Jaccard
    Tokenize --> Fuzzy
    
    Jaccard --> HybridSim
    Fuzzy --> HybridSim
    
    HybridSim --> Threshold
    Threshold --> Results
```

### Similarity Configuration

**Parameters:**
- `osEnabled`: Enable/disable similarity filtering
- `osObject`: JSON-serialized reference object
- `osAlpha`: Weight for Jaccard vs Dice (default 0.3)
- `osThreshold`: Minimum similarity score (0.0 - 1.0)
- `osIncludeValues`: Include primitive values in comparison

**Code Location:** [src/app/modules/heap/search-global.js:71-74](), [src/app/modules/heap/search-byroot.js:56-66]()

**Similarity Calculation:**
```javascript
const similarity = objSimilarity.osEnabled
  ? objectSimilarity.hybridSimilarity(obj, JSON.parse(objSimilarity.osObject), Number(objSimilarity.osAlpha))
  : null;

if (similarity === null || similarity >= Number(objSimilarity.osThreshold)) {
  // Include in results
}
```

**Sources:** [src/app/object-similarity.js:1-256](), [docs/BDHS-Origin-Trace.md:179-214]()

---

## Result Structure and Limits

### Result Format

Each search returns an object containing:

```javascript
{
  results: [
    {
      index: Number,        // Sequential index or object counter
      path: String,         // Property path (byRoot mode only)
      className: String,    // Constructor name
      similarity: Number,   // Similarity score (if enabled, null otherwise)
      obj: String          // Serialized object representation
    }
  ],
  totObjects: Number,            // Total objects scanned
  resultsLimitReached: Boolean   // True if hit MAX_RESULTS
}
```

### Limits and Constraints

**Maximum Results:** 100 objects per search [src/app/modules/heap/search-global.js:2](), [src/app/modules/heap/search-byroot.js:3]()

**Depth Limit (byRoot mode):** 125 levels [src/app/modules/heap/search-byroot.js:9]()

**Circular Reference Protection:** Tracked via `WeakSet` [src/app/modules/heap/search-byroot.js:11-24]()

**Primitive Value Limitation:** Cannot search for standalone primitives (V8 constraint)—only primitive values that are object properties can be matched via `valueSearch`.

**Sources:** [src/app/modules/heap/search-global.js:2-96](), [src/app/modules/heap/search-byroot.js:3-100]()

---

## Runtime Patching

Live Object Search uniquely supports **runtime patching**—modifying live objects in the browser's JavaScript heap while execution continues. This is distinct from snapshot-based analysis, which is read-only.

### Patching Capabilities

| Operation | Description | Use Case |
|-----------|-------------|----------|
| **Field Modification** | Change property values | Fix corrupted state, alter configuration |
| **Flag Toggling** | Toggle boolean flags | Enable debug mode, bypass checks |
| **Handler Replacement** | Replace callback functions | Inject instrumentation, alter behavior |
| **State Mutation** | Modify state machine values | Reproduce edge cases without UI |
| **Instrumentation** | Add logging/tracking properties | Debug without code changes |

### Patching Mechanism

Patching is implemented by:
1. Searching for target objects via Live Object Search
2. Obtaining remote object reference via CDP `Runtime` domain
3. Evaluating modification code in browser context:
   ```javascript
   // Example: Modify object found at specific objectId
   Runtime.evaluate({
     expression: `(${objectId}).targetProperty = newValue`,
     contextId: executionContextId
   })
   ```

**Security Note:** Patching native code properties or objects with native getters is blocked by the `isInspectable()` filter [src/app/modules/heap/search-global.js:9-31]().

**Sources:** [docs/BDHS-Origin-Trace.md:248-270](), [README.md:66-68]()

---

## Code Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant MemoryUI as "Memory UI"
    participant HeapAPI as "heap.js"
    participant CDP as "CDP Runtime Domain"
    participant V8 as "V8 Heap"
    
    User->>MemoryUI: "Configure search<br/>(filters, mode, similarity)"
    MemoryUI->>HeapAPI: "Initiate search"
    
    alt Global Search Mode
        HeapAPI->>CDP: "Runtime.queryObjects(prototype)"
        CDP->>V8: "Get class instances"
        V8-->>CDP: "classInstances[]"
        CDP-->>HeapAPI: "Return instances"
        HeapAPI->>HeapAPI: "searchGlobalToEvaluate()<br/>Filter + serialize"
    else ByRoot Search Mode
        HeapAPI->>CDP: "Runtime.evaluate(rootExpr)"
        CDP->>V8: "Resolve root object"
        V8-->>CDP: "rootObject"
        CDP-->>HeapAPI: "Return root"
        HeapAPI->>HeapAPI: "searchByRootToEvaluate()<br/>Traverse + filter"
    end
    
    HeapAPI->>HeapAPI: "Apply filters<br/>(property, value, class)"
    HeapAPI->>HeapAPI: "ObjectSimilarity.hybridSimilarity()<br/>(if enabled)"
    HeapAPI->>HeapAPI: "safeStringify()<br/>Serialize results"
    
    HeapAPI-->>MemoryUI: "Return results<br/>{results, totObjects, limit}"
    MemoryUI-->>User: "Display objects"
    
    User->>MemoryUI: "Select object to patch"
    MemoryUI->>CDP: "Runtime.evaluate(patchCode)"
    CDP->>V8: "Execute modification"
    V8-->>CDP: "Success"
    CDP-->>MemoryUI: "Patching complete"
```

**Sources:** [src/app/modules/heap/search-global.js:1-97](), [src/app/modules/heap/search-byroot.js:1-103]()

---

## Utility Functions

Live Object Search depends on several shared utility functions that are serialized and evaluated in the browser context:

### iterate()

**Purpose:** Unified iteration over Objects, Arrays, Maps, Sets, NodeLists, HTMLCollections

**Usage in Search:**
```javascript
for (const [k, v] of iterate(obj)) {
  // Process key-value pairs uniformly
}
```

**Referenced:** [src/app/modules/heap/search-global.js:59](), [src/app/modules/heap/search-byroot.js:33]()

---

### textMatches()

**Purpose:** Regex matching engine for property names, values, and class names

**Parameters:** `(text, pattern, flags)`

**Referenced:** [src/app/modules/heap/search-global.js:3](), [src/app/modules/heap/search-byroot.js:4]()

---

### safeStringify()

**Purpose:** Serialize objects for transmission to UI, handling circular references and errors

**Referenced:** [src/app/modules/heap/search-global.js:5](), [src/app/modules/heap/search-byroot.js:6]()

---

### ObjectSimilarity

**Purpose:** Structural similarity engine (see [Object Similarity Engine](#5.4))

**Referenced:** [src/app/modules/heap/search-global.js:6-13](), [src/app/modules/heap/search-byroot.js:7-13]()

**Sources:** [src/app/utils.js](), [src/app/object-similarity.js:1-256]()

---

## Use Cases and Workflows

### Investigation Workflow: Find → Trace → Patch

Live Object Search is designed to work in concert with other memory analysis modes:

1. **Find:** Use Live Object Search to locate suspicious objects in runtime heap
2. **Trace:** Use [Origin Trace (BDHS)](#5.3) to determine where the object was created
3. **Patch:** Use Live Object Search to modify the object or related objects
4. **Validate:** Observe behavior changes or repeat the flow

**Sources:** [docs/BDHS-Origin-Trace.md:276-287]()

---

### Common Use Cases

**Security Research:**
- Locate authentication tokens or session objects
- Find anti-debugging flags and toggle them
- Identify hidden admin panels or feature flags

**Bug Reproduction:**
- Modify state without UI interaction
- Force edge-case values into objects
- Bypass validation logic to test error handling

**Reverse Engineering:**
- Explore internal data structures
- Find configuration objects
- Locate event handlers and callbacks

**State Machine Manipulation:**
- Alter component state in React/Vue/Angular apps
- Modify router state
- Change feature toggles mid-execution

**Sources:** [docs/BDHS-Origin-Trace.md:248-270](), [README.md:66-68]()

---

## Limitations

### V8 Primitive Constraint

Live Object Search **cannot find standalone primitive values** (strings, numbers, booleans) that are not properties of objects. This is a V8 heap architecture constraint—primitives are not individually addressable via CDP unless they are object properties.

**Workaround:** Use [Heap Snapshots](#5.2), which can search all primitives including closure-captured values.

**Sources:** [docs/BDHS-Origin-Trace.md:244](), [README.md:23]()

---

### Result Limit

Searches are capped at **100 results** to prevent memory exhaustion and UI freezing. When this limit is reached, `resultsLimitReached: true` is returned.

**Mitigation:** Refine search criteria using more specific regex patterns or lower similarity thresholds.

**Sources:** [src/app/modules/heap/search-global.js:2](), [src/app/modules/heap/search-byroot.js:3]()

---

### Depth Limit (ByRoot Mode)

Root-based traversal stops at **125 levels** of nesting to prevent stack exhaustion on deeply nested structures.

**Sources:** [src/app/modules/heap/search-byroot.js:9]()

---

### Native Code Protection

Objects with native code getters are excluded from search results via `isInspectable()` filtering to prevent crashes and security issues.

**Sources:** [src/app/modules/heap/search-global.js:19-28]()

---

## Console Integration

Search results and patching operations can output to the Console component for debugging visibility. The Console tracks operations per-page and supports auto-selection when operations complete.

**Console API Events:**
- `consoleAddData`: Add search/patch output to page-specific console
- `consoleSelectPage`: Switch to specific page's console tab

**Sources:** [src/gui/components/console.jsx:67-74]()

---

## Related Systems

- **[Heap Snapshots](#5.2):** Static point-in-time heap analysis with primitive search support
- **[Origin Trace (BDHS)](#5.3):** Temporal analysis to find where objects first appear
- **[Object Similarity Engine](#5.4):** Shared structural comparison system used by all memory modes
- **[Browser Control](#11):** CDP integration and page management infrastructure

---

# Page: Heap Snapshots

# Heap Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)
- [src/app/modules/heap/search-byroot.js](src/app/modules/heap/search-byroot.js)
- [src/app/modules/heap/search-global.js](src/app/modules/heap/search-global.js)
- [src/app/object-similarity.js](src/app/object-similarity.js)
- [src/gui/components/console.jsx](src/gui/components/console.jsx)

</details>



## Purpose and Scope

This page documents the **Static Heap Snapshot** analysis mode in Wirebrowser. Static heap snapshots capture a complete, point-in-time representation of the V8 JavaScript heap, including all objects, primitives, strings, and closure-captured values. Unlike [Live Object Search](#5.1), heap snapshots provide read-only access to memory state but can find primitives and values that are unreachable through the Runtime domain. Unlike [Origin Trace (BDHS)](#5.3), which captures multiple snapshots to track temporal changes, static snapshots represent a single frozen moment.

Static heap snapshots are ideal for:
- Inspecting memory state at a specific execution point
- Searching for primitive values (strings, numbers) in memory
- Examining closure-captured variables
- Analyzing memory structures without triggering object getters
- Investigating values hidden from the Runtime domain

For structural comparison algorithms used in snapshot search, see [Object Similarity Engine](#5.4).

**Sources:** [README.md:22-23](), [docs/BDHS-Origin-Trace.md:224-228]()

---

## Snapshot Capture Process

Heap snapshots are captured via the Chrome DevTools Protocol (CDP) using the `HeapProfiler.takeHeapSnapshot` command. This operation freezes the JavaScript heap momentarily and streams a complete serialization of all memory structures.

### Capture Flow

```mermaid
sequenceDiagram
    participant UI as "Memory UI Component"
    participant Main as "Main Process"
    participant CDP as "CDP Session"
    participant V8 as "V8 Heap Profiler"
    participant Parser as "Snapshot Parser"
    
    UI->>Main: "Request snapshot"
    Main->>CDP: "HeapProfiler.takeHeapSnapshot"
    CDP->>V8: "Serialize heap"
    V8->>CDP: "Chunk 1...N (streamed)"
    CDP->>Parser: "Raw snapshot data"
    Parser->>Parser: "Parse nodes & edges"
    Parser->>Main: "Parsed snapshot structure"
    Main->>UI: "Snapshot ready"
```

**Snapshot Capture Flow** - The process of capturing and parsing a V8 heap snapshot through CDP.

**Sources:** [docs/BDHS-Origin-Trace.md:107-116]()

---

## Snapshot Contents

A V8 heap snapshot contains a comprehensive representation of memory state:

| Component | Description | Accessible via Runtime? |
|-----------|-------------|------------------------|
| **Objects** | All JavaScript objects (Object, Array, Map, Set, etc.) | Yes (if reachable) |
| **Primitives** | Strings, numbers, booleans | No |
| **Closures** | Function closures with captured variables | Partial |
| **Internal Structures** | V8 internal objects, hidden classes | No |
| **Unreachable Nodes** | Objects not accessible from globals | No |
| **Framework Data** | Framework-internal state structures | Depends on framework |

The key advantage over Live Object Search is the ability to find **primitives** and **closure-captured values** that the Runtime domain cannot access.

**Sources:** [docs/BDHS-Origin-Trace.md:109-116](), [README.md:22-23]()

---

## Search Capabilities

Static snapshot search supports multiple search strategies, all implemented through snapshot traversal algorithms.

### Search Types

```mermaid
graph TB
    subgraph "Search Entry Points"
        SearchByRoot["searchByRootToEvaluate()"]
        SearchGlobal["searchGlobalToEvaluate()"]
    end
    
    subgraph "Search Criteria"
        PropertySearch["Property Name Match"]
        ValueSearch["Primitive Value Match"]
        ClassSearch["Class Name Match"]
        SimilaritySearch["Structural Similarity"]
    end
    
    subgraph "Search Execution"
        Traverse["Snapshot Traversal"]
        Filter["Criteria Filtering"]
        Similarity["ObjectSimilarity Engine"]
    end
    
    SearchByRoot --> Traverse
    SearchGlobal --> Traverse
    
    Traverse --> PropertySearch
    Traverse --> ValueSearch
    Traverse --> ClassSearch
    Traverse --> SimilaritySearch
    
    PropertySearch --> Filter
    ValueSearch --> Filter
    ClassSearch --> Filter
    SimilaritySearch --> Similarity
    
    Filter --> Results["Matched Objects"]
    Similarity --> Results
```

**Snapshot Search Architecture** - Search strategies and execution flow for heap snapshot analysis.

**Sources:** [src/app/modules/heap/search-byroot.js:1-103](), [src/app/modules/heap/search-global.js:1-97]()

### Search Parameters

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `propertySearch` | Array | Match object property names | `["token", true]` (regex) |
| `valueSearch` | Array | Match primitive values | `["secret123", false]` (exact) |
| `classSearch` | Array | Match class/constructor names | `["User", true]` (regex) |
| `objSimilarity` | Object | Structural similarity configuration | See [Object Similarity Engine](#5.4) |

**Sources:** [src/app/modules/heap/search-byroot.js:2](), [src/app/modules/heap/search-global.js:1]()

---

## Search Implementation

### Root-Based Search

The `searchByRootToEvaluate` function performs depth-first traversal starting from a specified root object in the snapshot.

```mermaid
graph TB
    Start["searchByRootToEvaluate()"]
    Start --> Initialize["Initialize: seen WeakSet, results array"]
    Initialize --> SearchRoot["searchRoot(root, criteria)"]
    
    SearchRoot --> Recurse["search(obj, path, depth)"]
    Recurse --> CheckLimit{{"results.length >= MAX_RESULTS?"}}
    CheckLimit -->|Yes| Stop["Return results (limit reached)"]
    CheckLimit -->|No| CheckType{{"typeof obj === 'object'?"}}
    
    CheckType -->|No| Recurse
    CheckType -->|Yes| CheckSeen{{"seen.has(obj)?"}}
    CheckSeen -->|Yes| Recurse
    CheckSeen -->|No| CheckDepth{{"depth > maxDepth?"}}
    
    CheckDepth -->|Yes| Recurse
    CheckDepth -->|No| AddSeen["seen.add(obj)"]
    AddSeen --> Iterate["for ([k, v] of iterate(obj))"]
    
    Iterate --> MatchProp{{"Property matches?"}}
    MatchProp --> MatchVal{{"Value matches?"}}
    MatchVal --> MatchClass{{"Class matches?"}}
    MatchClass --> CheckSimilarity{{"Similarity enabled?"}}
    
    CheckSimilarity -->|Yes| CalcSim["objectSimilarity.hybridSimilarity()"]
    CheckSimilarity -->|No| AddResult
    CalcSim --> ThresholdCheck{{"similarity >= threshold?"}}
    ThresholdCheck -->|Yes| AddResult["results.push(match)"]
    ThresholdCheck -->|No| Iterate
    AddResult --> Iterate
    
    Iterate --> Recurse
    Recurse --> Stop
```

**Root-Based Search Algorithm** - Depth-first traversal with criteria matching and similarity scoring.

The implementation handles multiple data structures:
- Arrays and typed arrays: `path[index]` notation
- Maps: `path.<map>[key]` notation  
- Sets: `path.<set>[index]` notation
- Regular objects: `path.property` notation

**Sources:** [src/app/modules/heap/search-byroot.js:9-102]()

### Global Class Instance Search

The `searchGlobalToEvaluate` function searches all instances of specified classes without traversing from a specific root.

Key implementation details:

1. **Inspectability Check** ([src/app/modules/heap/search-global.js:9-31]()):
   - Filters out non-objects and primitives
   - Rejects objects with native code getters
   - Only processes Object, Array, Map, Set types

2. **Shallow Iteration** ([src/app/modules/heap/search-global.js:58-69]()):
   - Iterates properties without deep recursion
   - Constructs shallow copy for matching
   - Maintains original object structure

3. **Similarity Scoring** ([src/app/modules/heap/search-global.js:71-75]()):
   - Uses `ObjectSimilarity.hybridSimilarity()` when enabled
   - Compares against reference object
   - Applies configurable threshold

**Sources:** [src/app/modules/heap/search-global.js:34-94]()

---

## Object Similarity in Snapshots

Structural similarity search uses the `ObjectSimilarity` class to find objects with similar shapes, even if property values differ.

### Similarity Configuration

```mermaid
graph LR
    Config["objSimilarity config"]
    Config --> Enabled["osEnabled: boolean"]
    Config --> Object["osObject: JSON string"]
    Config --> Threshold["osThreshold: number"]
    Config --> Alpha["osAlpha: number"]
    Config --> IncludeValues["osIncludeValues: boolean"]
    
    Enabled --> Engine["ObjectSimilarity instance"]
    Object --> Engine
    Alpha --> Hybrid["hybridSimilarity()"]
    IncludeValues --> Tokenizer["_objectToTokens()"]
    
    Engine --> Hybrid
    Hybrid --> Score["Similarity score (0-1)"]
    Score --> Compare{{"score >= threshold?"}}
    Compare -->|Yes| Match["Include in results"]
    Compare -->|No| Skip["Skip object"]
```

**Similarity Configuration Flow** - How similarity parameters control object matching in snapshots.

The hybrid similarity metric combines:
- **Jaccard similarity** on structural tokens (controlled by `alpha`)
- **Fuzzy Dice similarity** on nested keys (controlled by `1-alpha`)

**Sources:** [src/app/object-similarity.js:22-28](), [src/app/modules/heap/search-byroot.js:56-60]()

---

## Search Execution Context

Both search functions are executed in the browser context via `page.evaluate()`, receiving serialized function definitions:

| Parameter | Purpose | Source |
|-----------|---------|--------|
| `textMatchesFn` | String match function (regex or exact) | Serialized from main process |
| `iterateFn` | Object property iterator | Handles Arrays, Maps, Sets, Objects |
| `serializeFn` | Safe object serializer | Avoids circular references |
| `objSimilarity.os` | ObjectSimilarity class definition | Full class code as string |

This approach allows the search to run directly in the page context where the snapshot resides, avoiding costly serialization of the entire snapshot back to the main process.

**Sources:** [src/app/modules/heap/search-byroot.js:2-6](), [src/app/modules/heap/search-global.js:1-6]()

---

## Results Limitations

Both search implementations enforce a maximum result limit:

```javascript
const MAX_RESULTS = 100;
```

When the limit is reached, the search terminates and sets a flag:
- `resultsLimitReached: true` in the return value
- Remaining snapshot nodes are not examined

This prevents memory exhaustion and UI freezing on large heaps. Users should refine search criteria if results are truncated.

**Sources:** [src/app/modules/heap/search-byroot.js:3,85-88](), [src/app/modules/heap/search-global.js:2,83-86]()

---

## Comparison with Other Memory Analysis Modes

| Feature | Static Snapshot | Live Object Search ([5.1](#5.1)) | BDHS Origin Trace ([5.3](#5.3)) |
|---------|----------------|------------------|------------------|
| **Snapshot Count** | 1 (single point) | 0 (live heap) | N (temporal series) |
| **Finds Primitives** | ✅ Yes | ❌ No (V8 limitation) | ✅ Yes |
| **Finds Closures** | ✅ Yes (all) | ⚠️ Partial | ✅ Yes (all) |
| **Runtime Patching** | ❌ Read-only | ✅ Yes | ❌ Read-only |
| **Temporal Tracking** | ❌ Single moment | ❌ Current state | ✅ Origin + evolution |
| **Search Speed** | Fast (indexed) | Slower (live traversal) | Slow (multiple snapshots) |
| **Use Case** | Point-in-time inspection | Interactive debugging | Origin tracing |

**Sources:** [docs/BDHS-Origin-Trace.md:218-246](), [README.md:18-29]()

---

## Use Cases

### When to Use Static Snapshots

**Ideal scenarios:**
- Searching for specific string values in memory (e.g., tokens, keys)
- Examining closure-captured variables
- Inspecting memory at a breakpoint without resuming execution
- Finding primitives not accessible via Runtime domain
- Analyzing memory structures without triggering side effects

**Example workflow:**
1. Pause execution at a specific point (breakpoint or manual pause)
2. Capture heap snapshot
3. Search for target value (string, number, or object structure)
4. Examine matched objects and their property paths
5. Identify where values are stored

**Sources:** [docs/BDHS-Origin-Trace.md:224-228]()

### When NOT to Use Static Snapshots

**Use Live Object Search ([5.1](#5.1)) if:**
- You need to modify objects at runtime
- You want to test hypotheses by patching values
- Search needs to reflect current live state continuously

**Use BDHS Origin Trace ([5.3](#5.3)) if:**
- You need to find where a value originated
- You want to track how objects evolve over time
- Temporal context is important for understanding value lifecycle

**Sources:** [docs/BDHS-Origin-Trace.md:218-246]()

---

## Technical Constraints

### V8 Snapshot Limitations

1. **Snapshot Size**: Large heaps (>1GB) may take significant time to capture
2. **Execution Pause**: JavaScript execution freezes during snapshot capture
3. **Memory Overhead**: Snapshot temporarily doubles memory usage
4. **Serialization Format**: V8-specific format, not human-readable

### Search Performance

- **Deep recursion** on large objects may approach maximum call stack depth (default: 125 levels)
- **Result limit** (100 objects) prevents exhaustive large-heap searches
- **Similarity computation** adds overhead for each candidate object

**Sources:** [src/app/modules/heap/search-byroot.js:9,22](), [src/app/modules/heap/search-global.js:2]()

---

## Integration with Console Output

Search results are typically displayed in the Console component, which provides per-page log viewers with syntax highlighting and markers for different log types (errors, warnings).

**Sources:** [src/gui/components/console.jsx:1-101]()

---

# Page: Origin Trace (BDHS)

# Origin Trace (BDHS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)

</details>



## Purpose and Scope

Origin Trace, also known as **Breakpoint-Driven Heap Search (BDHS)**, is a temporal heap analysis technique that traces JavaScript value origins by capturing multiple heap snapshots at function boundaries during debugger execution. Unlike Live Object Search ([5.1](#5.1)), which scans the current live heap, and Static Heap Snapshots ([5.2](#5.2)), which analyze a single point in time, BDHS answers the question: **"When did this value first appear, and which user-land function introduced it?"**

BDHS performs automatic debugger pauses at meaningful execution boundaries, captures a full V8 heap snapshot at each pause, and searches each snapshot for the target value. The first snapshot containing the value identifies its temporal origin, which is then mapped to the responsible user-land function while filtering out framework and vendor code.

This document covers BDHS's execution model, handler detection, step-out execution strategy, tolerance window sampling, and integration with the Memory module. For the similarity algorithms used to match objects across snapshots, see [5.4](#5.4).

Sources: [README.md:25-29](), [docs/BDHS-Origin-Trace.md:1-178]()

---

## High-Level BDHS Architecture

```mermaid
graph TB
    subgraph "User Interaction"
        UserEvent["User triggers UI event<br/>(click, input, etc)"]
    end
    
    subgraph "BDHS Execution Pipeline"
        EventBreakpoint["Initial event breakpoint<br/>installed on target"]
        HandlerDetection["Heuristic handler detection<br/>bypasses framework layers"]
        HandlerBreakpoint["Breakpoint on resolved<br/>user-land handler"]
        StepOutLoop["Step-out execution loop<br/>pauses at function returns"]
        SnapshotCapture["HeapProfiler.takeHeapSnapshot<br/>CDP API call"]
        SnapshotSearch["Search snapshot for target<br/>(identity, primitive, structure, similarity)"]
        OriginCheck["First occurrence detection<br/>marks temporal origin"]
        ToleranceWindow["Tolerance window sampling<br/>N snapshots before/after match"]
    end
    
    subgraph "Shared Infrastructure"
        CDP["CDP Session"]
        PagesMgr["Pages Manager"]
        ObjSim["Object Similarity Engine"]
        UIEvents["UI Events Bus"]
    end
    
    subgraph "Results"
        OriginMapping["Origin mapped to user-land<br/>function via script URL + offset"]
        ContextSnapshots["Before/after snapshots<br/>for context analysis"]
        UIDisplay["Memory UI displays<br/>temporal timeline"]
    end
    
    UserEvent --> EventBreakpoint
    EventBreakpoint --> HandlerDetection
    HandlerDetection --> HandlerBreakpoint
    HandlerBreakpoint --> StepOutLoop
    StepOutLoop --> SnapshotCapture
    SnapshotCapture --> SnapshotSearch
    SnapshotSearch --> OriginCheck
    OriginCheck --> ToleranceWindow
    
    StepOutLoop --> CDP
    SnapshotCapture --> CDP
    SnapshotSearch --> ObjSim
    CDP --> PagesMgr
    
    ToleranceWindow --> OriginMapping
    ToleranceWindow --> ContextSnapshots
    OriginMapping --> UIDisplay
    ContextSnapshots --> UIDisplay
    UIDisplay --> UIEvents
    
    StepOutLoop -.continues until.-> OriginCheck
```

**Diagram 1: BDHS execution pipeline from user event to origin detection**

This diagram shows BDHS's complete flow. The process begins with a user event, resolves the actual handler through heuristic detection, executes step-out commands to pause at function boundaries, captures snapshots at each pause, searches for the target value, identifies its first occurrence, samples surrounding snapshots via the tolerance window, and maps the origin to a user-land function.

Sources: [docs/BDHS-Origin-Trace.md:76-103](), [docs/BDHS-Origin-Trace.md:154-176]()

---

## Event-Driven Breakpoint Installation

BDHS does not pause randomly or on every async boundary. Instead, it begins with a **real user event** such as a click, form submission, or input change. This ensures the analysis traces values introduced by actual application behavior rather than initialization code or background tasks.

The initial breakpoint is installed on the event target element for the specific event type. When the event fires, BDHS enters the handler detection phase.

### Handler Detection and Framework Bypass

Modern JavaScript applications wrap user-land logic inside framework event systems (React's synthetic events, Vue's event delegation, Angular's zone-wrapped handlers, etc.). The actual event handler registered on the DOM element is typically a framework dispatcher, not the user's code.

BDHS employs **heuristic handler detection** to identify the actual user-land handler function:

1. Examines the stack trace at the initial breakpoint
2. Applies pattern matching to filter out known framework files (React, Vue, Angular, Svelte)
3. Identifies the first non-framework function in the call stack
4. Attaches a new breakpoint to the resolved handler function

This heuristic approach works effectively in most real-world SPAs but is not fully deterministic. Framework blackboxing ensures BDHS focuses on user code rather than framework internals.

Sources: [docs/BDHS-Origin-Trace.md:76-103]()

---

## Step-Out Execution Model

```mermaid
sequenceDiagram
    participant User
    participant EventTarget as "Event Target"
    participant Debugger as "CDP Debugger"
    participant BDHS as "BDHS Controller"
    participant HeapProfiler as "HeapProfiler API"
    participant Search as "Snapshot Search"
    
    User->>EventTarget: Triggers UI event
    EventTarget->>Debugger: Initial breakpoint hit
    Debugger->>BDHS: Execution paused at event
    BDHS->>Debugger: Apply handler detection heuristics
    BDHS->>Debugger: Install breakpoint on user handler
    Debugger->>BDHS: Handler breakpoint hit
    
    loop Step-Out Execution
        BDHS->>Debugger: Issue stepOut command
        Debugger->>BDHS: Paused at function return
        BDHS->>HeapProfiler: takeHeapSnapshot()
        HeapProfiler->>BDHS: Snapshot data stream
        BDHS->>Search: Parse and search snapshot
        
        alt Target found
            Search->>BDHS: Match detected
            BDHS->>BDHS: Record origin snapshot
            BDHS->>Debugger: Continue tolerance window sampling
        else Target not found
            Search->>BDHS: No match
            BDHS->>Debugger: Continue stepping
        end
    end
    
    BDHS->>User: Display origin + context snapshots
```

**Diagram 2: BDHS step-out execution sequence**

After resolving the user-land handler, BDHS executes in **step-out mode** (`Debugger.stepOut` CDP command). This pauses execution only at function return boundaries, not at every statement or async transition. Step-out execution creates a sparse but semantically meaningful temporal timeline:

- Each pause represents a function completing its work
- Values created or transformed within functions become visible when the function returns
- Async boundaries are not explicitly tracked; BDHS samples only synchronous function exits
- Framework functions are naturally skipped due to their transient nature in step-out mode

This approach differs fundamentally from linear stepping. Traditional stepping attempts to follow every instruction; BDHS samples only user-land boundaries, creating a semantic timeline rather than an instruction trace.

At each pause, BDHS:
1. Calls `HeapProfiler.takeHeapSnapshot` via CDP
2. Receives the snapshot as a streaming JSON payload
3. Parses the snapshot into searchable structures
4. Searches for the target value using identity, primitive matching, structural patterns, or similarity metrics

Sources: [docs/BDHS-Origin-Trace.md:84-101](), [docs/BDHS-Origin-Trace.md:105-131]()

---

## Snapshot Search and Origin Detection

Each heap snapshot captured by BDHS contains:

| Snapshot Content | Description |
|-----------------|-------------|
| **All objects** | Every JavaScript object in the V8 heap, including internal objects |
| **All primitives** | Strings, numbers, booleans, including those in closures |
| **Closure-captured values** | Variables bound in closures, unreachable via `Runtime.evaluate` |
| **Internal structures** | Framework state, virtual DOM trees, scheduler queues |
| **Unreachable nodes** | Garbage collection candidates not yet collected |

BDHS searches each snapshot for the target using multiple query types:

### Search Modes

```mermaid
graph LR
    Target["Target Value<br/>or Structure"]
    
    subgraph "Search Strategies"
        Identity["Object Identity Search<br/>(objectId)"]
        Primitive["Primitive Value Search<br/>(exact string/number match)"]
        KeyValue["Nested Key/Value Search<br/>(path-based matching)"]
        Structural["Structural Pattern Search<br/>(shape matching)"]
        Similarity["Hybrid Similarity Search<br/>(Jaccard + Dice + SimHash)"]
    end
    
    Target --> Identity
    Target --> Primitive
    Target --> KeyValue
    Target --> Structural
    Target --> Similarity
    
    Identity --> FirstMatch["First Match<br/>= Origin"]
    Primitive --> FirstMatch
    KeyValue --> FirstMatch
    Structural --> FirstMatch
    Similarity --> FirstMatch
```

**Diagram 3: BDHS snapshot search strategies**

The **first snapshot** containing the target value marks its **temporal origin**. BDHS records:
- Snapshot sequence number
- Script URL and byte offset of the paused function
- Stack trace at the pause point
- Framework/vendor filtering status

Future enhancements will detect **mutation points** by comparing structural deltas across subsequent snapshots containing the target.

Sources: [docs/BDHS-Origin-Trace.md:105-131](), [docs/BDHS-Origin-Trace.md:132-151]()

---

## Tolerance Window (Contextual Snapshot Sampling)

The **tolerance window** extends BDHS beyond single-point origin detection by sampling execution context around the first match. When BDHS identifies the origin snapshot, it automatically captures:

- **N snapshots before the match** (configurable, default: 5)
- **N snapshots after the match** (configurable, default: 15)

This creates a chronological timeline showing:

| Timeline Phase | Snapshots | Information Revealed |
|----------------|-----------|---------------------|
| **Pre-origin** | N steps before first match | Precursor data structures, preparatory functions, dependencies assembled before value creation |
| **Origin** | First match snapshot | Exact function boundary where value first appears |
| **Post-origin** | N steps after first match | Immediate mutations, downstream usage, value propagation |

### Tolerance Window Benefits

The tolerance window addresses several debugging challenges:

1. **Asynchronous assembly**: Objects may be constructed over multiple steps; the tolerance window reveals the full assembly sequence
2. **Framework indirection**: Even with handler detection, values may be prepared in earlier functions; pre-origin snapshots expose these setup steps
3. **Mutation visibility**: Post-origin snapshots show how the value evolves immediately after introduction
4. **Multi-function lifecycle**: Reveals whether multiple functions participate in creating/mutating the value

### Example Timeline Display

```mermaid
gantt
    title BDHS Tolerance Window Timeline
    dateFormat X
    axisFormat %s
    
    section Before Origin
    Step -5 (no match)    :a1, 0, 1
    Step -4 (no match)    :a2, 1, 2
    Step -3 (no match)    :a3, 2, 3
    Step -2 (precursor?)  :a4, 3, 4
    Step -1 (setup)       :a5, 4, 5
    
    section Origin
    Step 0 FIRST MATCH    :crit, milestone, m1, 5, 6
    
    section After Origin
    Step +1 (mutation)    :b1, 6, 7
    Step +2 (mutation)    :b2, 7, 8
    Step +3 (propagation) :b3, 8, 9
    Step +N               :b4, 9, 10
```

**Diagram 4: Tolerance window timeline visualization**

The UI displays this timeline as a chronological table with snapshot details, function names, script URLs, and search match status. Users can expand individual snapshots to inspect heap contents at each pause point.

Sources: [docs/BDHS-Origin-Trace.md:154-176](), [README.md:27-29]()

---

## Framework and Vendor Code Filtering

BDHS applies **blackboxing heuristics** to distinguish user-land code from framework internals:

### Blackboxing Strategies

| Filter Type | Detection Method | Purpose |
|-------------|-----------------|---------|
| **URL-based** | Match against known framework file patterns (e.g., `react-dom.production.min.js`, `vue.runtime.esm.js`) | Filter out framework library files |
| **Stack pattern** | Identify repetitive internal call patterns typical of framework dispatchers | Skip framework event loops and schedulers |
| **Naming conventions** | Detect internal function name patterns (e.g., `__webpack_require__`, `_classCallCheck`) | Ignore bundler and transpiler artifacts |
| **Minification detection** | Single-character function names, extremely short identifiers | Flag as likely minified framework code |

These heuristics are not deterministic but work effectively in practice. When BDHS identifies an origin in filtered code, it continues searching subsequent snapshots until reaching user-land code.

Sources: [docs/BDHS-Origin-Trace.md:82-83](), [docs/BDHS-Origin-Trace.md:141-146]()

---

## BDHS Integration with Memory Module

```mermaid
graph TB
    subgraph "Memory Module Components"
        MemoryUI["Memory UI Component<br/>(React)"]
        LiveSearch["Live Object Search"]
        HeapSnapshot["Static Heap Snapshot"]
        BDHS["Origin Trace - BDHS"]
    end
    
    subgraph "Shared Analysis Infrastructure"
        ObjSim["Object Similarity Engine<br/>(Jaccard + Dice + SimHash)"]
        Tokenizer["Object Tokenizer"]
        SearchEngine["Unified Search Engine"]
    end
    
    subgraph "CDP Integration Layer"
        RuntimeDomain["Runtime Domain<br/>(Live objects)"]
        DebuggerDomain["Debugger Domain<br/>(Breakpoints, stepping)"]
        HeapProfilerDomain["HeapProfiler Domain<br/>(Snapshots)"]
    end
    
    subgraph "Browser Control"
        PagesMgr["Pages Manager<br/>(tabId mapping)"]
        CDPSession["CDP Session"]
        ChromiumPage["Puppeteer Page"]
    end
    
    MemoryUI --> LiveSearch
    MemoryUI --> HeapSnapshot
    MemoryUI --> BDHS
    
    LiveSearch --> RuntimeDomain
    LiveSearch --> ObjSim
    
    HeapSnapshot --> HeapProfilerDomain
    HeapSnapshot --> ObjSim
    
    BDHS --> DebuggerDomain
    BDHS --> HeapProfilerDomain
    BDHS --> ObjSim
    
    ObjSim --> Tokenizer
    ObjSim --> SearchEngine
    
    RuntimeDomain --> CDPSession
    DebuggerDomain --> CDPSession
    HeapProfilerDomain --> CDPSession
    
    CDPSession --> PagesMgr
    PagesMgr --> ChromiumPage
```

**Diagram 5: BDHS integration within Memory module architecture**

BDHS operates as one of three analysis modes in the Memory module, sharing infrastructure with Live Object Search and Heap Snapshots:

- **Object Similarity Engine**: All three modes use the same hybrid similarity algorithms for structural matching (see [5.4](#5.4))
- **Search Engine**: Common query processing for identity, primitive, key/value, and structural searches
- **Pages Manager**: Coordinates CDP session access for the target browser page
- **UI Events Bus**: Reports progress, snapshot capture events, and origin detection results to the UI

Unlike Live Search (which uses only `Runtime` domain) and Heap Snapshot (which uses only `HeapProfiler`), BDHS requires both `Debugger` and `HeapProfiler` domains:
- `Debugger` for breakpoint installation and step-out execution
- `HeapProfiler` for snapshot capture at each pause

Sources: [README.md:17-34](), [docs/BDHS-Origin-Trace.md:217-246]()

---

## Configuration and Parameters

### BDHS Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| **Target value** | String/Object | (user-provided) | Value or object identity to trace |
| **Search mode** | Enum | `identity` | `identity`, `primitive`, `structural`, `similarity` |
| **Similarity threshold** | Float | `0.75` | Minimum similarity score for structural matching (0.0-1.0) |
| **Tolerance before** | Integer | `5` | Number of snapshots to capture before first match |
| **Tolerance after** | Integer | `15` | Number of snapshots to capture after first match |
| **Framework blackbox** | Boolean | `true` | Enable framework code filtering |
| **Max snapshots** | Integer | `100` | Maximum snapshots to capture (safety limit) |

### Operational Constraints

BDHS execution has inherent constraints:

- **Performance**: Snapshot capture is expensive (~100-500ms per snapshot depending on heap size). Large heaps may slow execution significantly.
- **Timing precision**: BDHS pauses at function boundaries, not exact statement-level positions. The origin function is identified, but not the specific line within that function.
- **Framework dependency**: Handler detection relies on heuristics that may fail for custom frameworks or unusual bundler configurations.
- **Async limitation**: Step-out execution does not follow async boundaries (promises, `setTimeout`, `requestAnimationFrame`). BDHS traces synchronous control flow only.

Sources: [docs/BDHS-Origin-Trace.md:154-176]()

---

## BDHS Results and UI Display

The Memory UI displays BDHS results as a **temporal timeline table**:

### Timeline Table Columns

| Column | Content |
|--------|---------|
| **Step #** | Sequential snapshot number |
| **Match Status** | Icon indicating pre-origin, origin, post-origin, or no-match |
| **Function** | Function name at pause point |
| **Script** | File URL and line number |
| **Stack** | Call stack depth indicator |
| **Blackboxed** | Framework/vendor status |
| **Actions** | Expand snapshot, view heap contents |

### Origin Snapshot Highlighting

The first match snapshot is visually highlighted and labeled as **"ORIGIN"**. Clicking on the origin row expands detailed information:

- Complete call stack at the pause point
- Script URL with byte offset
- Snapshot search results (matched objects/primitives)
- Heap statistics (total objects, strings, arrays, closures)

### Context Snapshot Inspection

Snapshots within the tolerance window (before and after origin) are marked with **"CONTEXT"** badges. Users can expand any context snapshot to:

- Compare heap contents before/after the origin
- Identify precursor data structures in pre-origin snapshots
- Track mutations in post-origin snapshots
- Correlate multiple functions involved in value lifecycle

Sources: [docs/BDHS-Origin-Trace.md:154-176]()

---

## Combined Investigation Workflows

BDHS is designed to work in combination with Live Object Search and Static Heap Snapshots:

### Typical Investigation Flow

```mermaid
graph LR
    Discovery["1. Live Object Search<br/>Find suspicious value"]
    Origin["2. BDHS<br/>Trace origin function"]
    Context["3. Tolerance Window<br/>Inspect before/after"]
    Patch["4. Live Object Search<br/>Patch related objects"]
    Validate["5. Replay<br/>Validate hypothesis"]
    
    Discovery --> Origin
    Origin --> Context
    Context --> Patch
    Patch --> Validate
    Validate -.refine.-> Patch
```

**Diagram 6: Find → Trace → Context → Patch → Validate workflow**

### Example: Tracing a JWT Token

1. **Discovery**: Use Live Object Search with regex to find a token string in memory
2. **Setup**: Reload page to clear memory, then start BDHS with the token as target
3. **Execution**: BDHS performs handler detection, step-out execution, and snapshot capture
4. **Origin**: First snapshot containing the token maps to the user-land function that assembles it
5. **Context**: Tolerance window shows precursor functions that prepare token components
6. **Validation**: Patch related objects (e.g., user ID, timestamp) and verify token generation changes

This workflow reveals logic hidden in minified SPA bundles that manual stepping cannot expose.

Sources: [docs/BDHS-Origin-Trace.md:276-289](), [docs/BDHS-Origin-Trace.md:296-329]()

---

## Comparison with Other Memory Analysis Modes

| Feature | Live Object Search | Heap Snapshot | BDHS (Origin Trace) |
|---------|-------------------|---------------|---------------------|
| **Scope** | Live heap only | Point-in-time snapshot | Temporal snapshots |
| **Primitives** | ❌ Not supported | ✅ Strings, numbers | ✅ Strings, numbers |
| **Patching** | ✅ Runtime mutation | ❌ Read-only | ❌ Analysis only |
| **Origin detection** | ❌ No | ❌ No | ✅ Yes |
| **Closure values** | ⚠️ Limited | ✅ Full access | ✅ Full access |
| **Performance** | Fast (no snapshots) | Medium (one snapshot) | Slow (many snapshots) |
| **Async tracing** | ❌ No | ❌ No | ❌ No |
| **Use case** | Real-time search/patch | Static analysis | Origin investigation |

See [5.1](#5.1) for Live Object Search, [5.2](#5.2) for Heap Snapshots, and [5.4](#5.4) for the shared similarity engine.

Sources: [docs/BDHS-Origin-Trace.md:217-246]()

---

## Advanced Topics and Future Work

### Planned Enhancements

**Object Lifecycle Diffing**: Compare similarity scores across BDHS snapshots to visualize how objects evolve structurally over time, detecting when properties are added, removed, or mutated.

**Mutation Tracking**: Extend origin detection to identify mutation points—snapshots where the target object's structure changes significantly compared to previous snapshots.

**Adaptive Tolerance Window**: Heuristics that automatically adjust the sampling range based on object complexity, execution depth, or detected mutation frequency.

**Deeper Framework Blackboxing**: More robust heuristics for ignoring framework internals in single-file minified bundles, using AST analysis and pattern recognition.

For advanced combined workflows using BDHS with Live Search and patching, see [13.1](#13.1). For framework blackboxing implementation details, see [13.2](#13.2).

Sources: [docs/BDHS-Origin-Trace.md:393-417]()

---

# Page: Object Similarity Engine

# Object Similarity Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)
- [src/app/modules/heap/search-byroot.js](src/app/modules/heap/search-byroot.js)
- [src/app/modules/heap/search-global.js](src/app/modules/heap/search-global.js)
- [src/app/object-similarity.js](src/app/object-similarity.js)
- [src/gui/components/console.jsx](src/gui/components/console.jsx)

</details>



## Purpose and Scope

The Object Similarity Engine is a cross-modal structural comparison system that enables shape-based object matching across all memory analysis modes in Wirebrowser. It provides algorithms for comparing JavaScript objects by structure rather than exact value equality, supporting use cases where objects evolve over time, contain slightly different data, or need to be clustered by structural similarity.

This engine is shared infrastructure used by Live Object Search (see [5.1](#5.1)), Heap Snapshots (see [5.2](#5.2)), and Origin Trace/BDHS (see [5.3](#5.3)). For information about the overall memory analysis capabilities, see [5](#5).

---

## System Architecture

The Object Similarity Engine is implemented as a single `ObjectSimilarity` class that provides multiple similarity computation methods. Each memory analysis mode instantiates this class with mode-specific configuration and invokes its comparison methods during search operations.

### Component Overview

```mermaid
graph TB
    subgraph "ObjectSimilarity Class"
        Config["Configuration<br/>(depth, includeValues, etc.)"]
        Tokenizer["_objectToTokens()<br/>Object → Token Array"]
        Jaccard["_jaccardTokens()<br/>Set Intersection Metric"]
        Dice["_dice() + _fuzzyKeySimilarity()<br/>Bigram String Similarity"]
        SimHash["_simhash64()<br/>64-bit Hash Fingerprint"]
        Hybrid["hybridSimilarity()<br/>α×Jaccard + (1-α)×Dice"]
    end
    
    subgraph "Memory Analysis Consumers"
        LiveSearch["Live Object Search<br/>search-global.js"]
        RootSearch["Root-Based Search<br/>search-byroot.js"]
        SnapshotSearch["Heap Snapshot Search<br/>(via evaluation)"]
        BDHSSearch["BDHS Origin Trace<br/>(via evaluation)"]
    end
    
    Config --> Tokenizer
    Tokenizer --> Jaccard
    Tokenizer --> Dice
    Tokenizer --> SimHash
    Jaccard --> Hybrid
    Dice --> Hybrid
    
    LiveSearch --> Hybrid
    RootSearch --> Hybrid
    SnapshotSearch --> Hybrid
    BDHSSearch --> Hybrid
```

**Sources:** [src/app/object-similarity.js:1-256](), [src/app/modules/heap/search-global.js:1-97](), [src/app/modules/heap/search-byroot.js:1-103]()

---

## Object Tokenization

The tokenization process converts arbitrary JavaScript objects into arrays of string tokens that represent the object's structure. These tokens are then used as the basis for all similarity computations.

### Tokenization Algorithm

```mermaid
flowchart TD
    Start["Input: JavaScript Object"]
    CheckDepth{"depth > maxDepth?"}
    CheckType{"typeof value"}
    CheckSeen{"value in seen?"}
    CheckCircular["Add '[Circular]' token"]
    
    Primitive["Generate primitive token<br/>(key:type or key=value)"]
    Null["Generate null token<br/>(key:object or key=null)"]
    Object["Object/Array"]
    Iterate["Iterate properties via iterate()"]
    Recurse["Recursively walk children<br/>with path.key"]
    
    AddToSeen["Add to WeakSet"]
    EmitToken["Emit token to array"]
    
    Start --> CheckDepth
    CheckDepth -->|Yes| Return
    CheckDepth -->|No| CheckType
    CheckType -->|"null"| Null
    CheckType -->|"object"| CheckSeen
    CheckType -->|"primitive"| Primitive
    
    CheckSeen -->|"Yes"| CheckCircular
    CheckSeen -->|"No"| AddToSeen
    AddToSeen --> Object
    Object --> Iterate
    Iterate --> Recurse
    
    Null --> EmitToken
    Primitive --> EmitToken
    CheckCircular --> EmitToken
    Recurse --> EmitToken
    EmitToken --> Return["Return: Token Array"]
```

### Token Format Examples

The token format depends on the configuration options:

| Configuration | Example Object | Token Output |
|--------------|----------------|--------------|
| `includeValues: false` | `{user: {id: 123}}` | `["user", "user.id"]` |
| `includeValues: true` | `{user: {id: 123}}` | `["user=123", "user.id=123"]` |
| `includePrimitiveValues: true` | `{user: {id: 123}}` | `["user:object", "user.id:number"]` |
| `deepValues: true` | `{data: {x: 1}}` | `["data={\"x\":1}"]` or `["data=<hash>"]` |

**Sources:** [src/app/object-similarity.js:48-125]()

---

## Similarity Algorithms

The Object Similarity Engine implements three distinct similarity algorithms, each suited for different comparison scenarios.

### Jaccard Similarity

Jaccard similarity measures the ratio of shared tokens to total unique tokens. It treats each token as a discrete element and computes set intersection over set union.

**Formula:** `Jaccard(A, B) = |A ∩ B| / |A ∪ B|`

**Implementation:**
- Convert token arrays to Sets
- Count intersection size
- Count union size
- Return ratio (0.0 to 1.0)

```mermaid
graph LR
    T1["Tokens A:<br/>['a', 'b', 'c']"]
    T2["Tokens B:<br/>['b', 'c', 'd']"]
    
    SetA["Set A:<br/>{a, b, c}"]
    SetB["Set B:<br/>{b, c, d}"]
    
    Inter["Intersection:<br/>{b, c}<br/>size = 2"]
    Union["Union:<br/>{a, b, c, d}<br/>size = 4"]
    
    Result["Jaccard = 2/4 = 0.5"]
    
    T1 --> SetA
    T2 --> SetB
    SetA --> Inter
    SetB --> Inter
    SetA --> Union
    SetB --> Union
    Inter --> Result
    Union --> Result
```

**Sources:** [src/app/object-similarity.js:127-133]()

---

### Dice Coefficient (Fuzzy Key Similarity)

The Dice coefficient compares strings using bigram (2-character) overlap. The engine uses this for fuzzy key matching, allowing detection of similar but not identical property names.

**Formula:** `Dice(A, B) = 2 × |bigrams(A) ∩ bigrams(B)| / (|bigrams(A)| + |bigrams(B)|)`

**Fuzzy Key Similarity Process:**
1. Extract key names from each token (the part before `:` or `=`)
2. For each key in tokens1, find the best-matching key in tokens2 using Dice
3. Sum all best matches
4. Normalize by dividing by the number of keys in tokens1

**Sources:** [src/app/object-similarity.js:140-183]()

---

### SimHash (64-bit Fingerprint)

SimHash generates a 64-bit fingerprint of an object's structure using locality-sensitive hashing. Similar objects produce similar hash values (small Hamming distance).

```mermaid
flowchart TD
    Tokens["Token Array"]
    Shingles["Generate Shingles<br/>(sliding window of tokens)"]
    Hash["Hash each shingle<br/>to 64-bit value"]
    
    Vec["64-element vector<br/>(initialized to 0)"]
    Loop["For each bit position<br/>in each hash"]
    BitCheck{"Bit = 1?"}
    Increment["vec[i] += 1"]
    Decrement["vec[i] -= 1"]
    
    Final["For each vec[i]:<br/>if vec[i] > 0, set bit i"]
    Output["64-bit SimHash value"]
    
    Tokens --> Shingles
    Shingles --> Hash
    Hash --> Vec
    Vec --> Loop
    Loop --> BitCheck
    BitCheck -->|"Yes"| Increment
    BitCheck -->|"No"| Decrement
    Increment --> Loop
    Decrement --> Loop
    Loop --> Final
    Final --> Output
```

**Similarity Comparison:**
- Compute SimHash for both objects
- Calculate Hamming distance (number of differing bits)
- Convert to similarity: `1 - (hamming_distance / 64)`

**Sources:** [src/app/object-similarity.js:199-232](), [src/app/object-similarity.js:185-197]()

---

## Hybrid Similarity Metric

The primary similarity method used throughout Wirebrowser is `hybridSimilarity()`, which combines Jaccard and fuzzy key similarity using a weighted average controlled by an alpha (α) parameter.

### Formula

`hybrid(A, B, α) = α × Jaccard(tokens_A, tokens_B) + (1 - α) × FuzzyKeys(tokens_A, tokens_B)`

### Rationale

| Algorithm | Strength | Weakness |
|-----------|----------|----------|
| **Jaccard** | Precise for identical structures | Poor for small objects with few unique tokens |
| **Fuzzy Keys** | Robust for small/sparse objects | Less precise for structural matching |
| **Hybrid** | Balanced performance across all object sizes | Requires tuning α for specific use cases |

### Default Configuration

The default `α = 0.3` gives 30% weight to Jaccard and 70% weight to fuzzy similarity. This balances precision with robustness for typical JavaScript objects found in web applications.

**Sources:** [src/app/object-similarity.js:22-29](), [README.md:31-33](), [docs/BDHS-Origin-Trace.md:179-215]()

---

## Integration with Memory Analysis Modes

The Object Similarity Engine integrates differently with each memory analysis mode, but all modes use the same core algorithms.

### Integration Architecture

```mermaid
graph TB
    subgraph "Live Object Search"
        LiveUI["Memory UI<br/>(Live Mode)"]
        LiveEval["Runtime.evaluate()<br/>search-global.js"]
        LiveOS["ObjectSimilarity instance<br/>(browser context)"]
    end
    
    subgraph "Root Search"
        RootUI["Memory UI<br/>(Root Search)"]
        RootEval["Runtime.evaluate()<br/>search-byroot.js"]
        RootOS["ObjectSimilarity instance<br/>(browser context)"]
    end
    
    subgraph "Heap Snapshot Search"
        SnapUI["Memory UI<br/>(Snapshot Mode)"]
        SnapMain["Main Process<br/>Snapshot Parser"]
        SnapOS["ObjectSimilarity instance<br/>(Node.js context)"]
    end
    
    subgraph "BDHS / Origin Trace"
        BDHSui["Memory UI<br/>(BDHS Mode)"]
        BDHSMain["Main Process<br/>BDHS Controller"]
        BDHSSnap["Multiple Snapshots"]
        BDHSos["ObjectSimilarity instance<br/>(Node.js context)"]
    end
    
    subgraph "Shared Source"
        OSClass["ObjectSimilarity class<br/>src/app/object-similarity.js"]
    end
    
    LiveUI --> LiveEval
    LiveEval --> LiveOS
    
    RootUI --> RootEval
    RootEval --> RootOS
    
    SnapUI --> SnapMain
    SnapMain --> SnapOS
    
    BDHSui --> BDHSMain
    BDHSMain --> BDHSSnap
    BDHSSnap --> BDHSos
    
    OSClass -.serialized.-> LiveOS
    OSClass -.serialized.-> RootOS
    OSClass -.imported.-> SnapOS
    OSClass -.imported.-> BDHSos
```

### Evaluation Context Serialization

For Live Object Search and Root Search, the `ObjectSimilarity` class is serialized as a string and transmitted to the browser context via `Runtime.evaluate()`. This is necessary because these searches execute inside the inspected page's JavaScript environment.

**Serialization Pattern:**

[src/app/modules/heap/search-global.js:6]()
```javascript
const ObjectSimilarity = eval(`(${objSimilarity.os})`);
```

The `objSimilarity.os` parameter contains the stringified class definition, which is evaluated in the browser context to reconstruct the class.

**Usage in Search:**

[src/app/modules/heap/search-global.js:36-37]()
```javascript
const objectSimilarity = new ObjectSimilarity({ includeValues: objSimilarity.osIncludeValues });
```

[src/app/modules/heap/search-global.js:71-74]()
```javascript
const similarity = objSimilarity.osEnabled
  ? objectSimilarity.hybridSimilarity(r, JSON.parse(objSimilarity.osObject), Number(objSimilarity.osAlpha))
  : null;
```

**Sources:** [src/app/modules/heap/search-global.js:1-97](), [src/app/modules/heap/search-byroot.js:1-103]()

---

## Configuration Options

The `ObjectSimilarity` constructor accepts an options object that controls tokenization and comparison behavior.

### Configuration Reference

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `depth` | number | `3` | Maximum recursion depth when walking object properties |
| `shingleWindow` | number | `4` | Size of sliding window for SimHash shingle generation |
| `includeValues` | boolean | `false` | Include actual values in tokens (e.g., `key=value`) |
| `includePrimitiveValues` | boolean | `true` | Include primitive types in tokens (e.g., `key:number`) |
| `deepValues` | boolean | `false` | Include full JSON serialization of nested objects |

### Configuration Impact on Matching

```mermaid
graph TD
    Obj1["Object A:<br/>{user: {id: 123, name: 'Alice'}}"]
    Obj2["Object B:<br/>{user: {id: 456, name: 'Bob'}}"]
    
    Config1["includeValues: false<br/>Match: HIGH<br/>(same structure)"]
    Config2["includeValues: true<br/>Match: LOW<br/>(different values)"]
    Config3["includePrimitiveValues: true<br/>Match: HIGH<br/>(same types)"]
    
    Obj1 --> Config1
    Obj2 --> Config1
    Obj1 --> Config2
    Obj2 --> Config2
    Obj1 --> Config3
    Obj2 --> Config3
```

**Use Case Recommendations:**

- **Structure-only matching:** `includeValues: false` (find objects with same shape)
- **Value-aware matching:** `includeValues: true` (find objects with similar data)
- **Type-aware matching:** `includePrimitiveValues: true` (distinguish number from string)
- **Deep object comparison:** `deepValues: true` (compare nested object content)

**Sources:** [src/app/object-similarity.js:5-15](), [src/app/object-similarity.js:48-125]()

---

## Performance Characteristics

### Algorithmic Complexity

| Algorithm | Time Complexity | Space Complexity | Best For |
|-----------|----------------|------------------|----------|
| Jaccard | O(n + m) | O(n + m) | Medium to large objects |
| Dice/Fuzzy | O(n × m × k²) | O(k) | Small objects, few keys |
| SimHash | O(n × w) | O(1) | Very large objects, clustering |
| Hybrid | O(n × m × k²) | O(n + m) | General purpose |

Where:
- `n` = number of tokens in object A
- `m` = number of tokens in object B
- `k` = average key length
- `w` = shingle window size

### Search Result Limits

Both search implementations enforce a maximum result limit to prevent memory exhaustion:

[src/app/modules/heap/search-global.js:2]()
```javascript
const MAX_RESULTS = 100;
```

When the limit is reached, the search stops and sets a flag indicating truncation:

[src/app/modules/heap/search-global.js:83-86]()
```javascript
if (result.length >= MAX_RESULTS) {
  resultsLimitReached = true;
  break;
}
```

### Threshold Filtering

Similarity results are filtered by a configurable threshold before being returned to the UI. Objects with similarity scores below the threshold are excluded:

[src/app/modules/heap/search-byroot.js:59-60]()
```javascript
if (similarity === null || similarity >= Number(objSimilarity.osThreshold)) {
```

**Sources:** [src/app/modules/heap/search-global.js:2](), [src/app/modules/heap/search-global.js:83-86](), [src/app/modules/heap/search-byroot.js:56-68]()

---

## Usage Patterns

### Pattern 1: Structural Search Without Values

Find all objects with the same property structure, ignoring actual values:

```javascript
const objectSimilarity = new ObjectSimilarity({ 
  includeValues: false,
  depth: 3
});

const similarity = objectSimilarity.hybridSimilarity(
  candidateObject,
  targetStructure,
  0.3  // alpha
);
```

**Use case:** Locating all instances of a component state object, regardless of current state values.

---

### Pattern 2: Value-Aware Clustering

Group objects by both structure and content similarity:

```javascript
const objectSimilarity = new ObjectSimilarity({ 
  includeValues: true,
  depth: 2
});

const similarity = objectSimilarity.hybridSimilarity(
  candidateObject,
  referenceObject,
  0.5  // higher alpha = more weight on exact structure
);
```

**Use case:** Finding API request payloads that are structurally similar and contain related data.

---

### Pattern 3: SimHash-Based Deduplication

Generate fingerprints for large objects to detect duplicates efficiently:

```javascript
const objectSimilarity = new ObjectSimilarity({ 
  shingleWindow: 4,
  depth: 5
});

const hash1 = objectSimilarity.simhashObject(obj1);
const hash2 = objectSimilarity.simhashObject(obj2);
const similarity = objectSimilarity.similaritySimhash(hash1, hash2);
```

**Use case:** Detecting duplicate cached data structures in memory snapshots.

**Sources:** [src/app/object-similarity.js:22-46](), [docs/BDHS-Origin-Trace.md:179-215]()

---

## Cross-Modal Search Workflow

The unified similarity engine enables seamless investigation workflows across memory analysis modes:

```mermaid
sequenceDiagram
    participant User
    participant LiveSearch as "Live Object Search"
    participant OS1 as "ObjectSimilarity<br/>(Browser Context)"
    participant BDHS as "BDHS / Origin Trace"
    participant OS2 as "ObjectSimilarity<br/>(Node Context)"
    participant Snapshots as "Temporal Snapshots"
    
    User->>LiveSearch: "Find objects like {user: {...}}"
    LiveSearch->>OS1: "hybridSimilarity(obj, target, 0.3)"
    OS1-->>LiveSearch: "[Match 1, Match 2, ...]"
    LiveSearch-->>User: "Display matches"
    
    User->>User: "Copy structure from Match 1"
    User->>BDHS: "Trace origin of this structure"
    BDHS->>Snapshots: "Capture snapshots at breakpoints"
    
    loop For each snapshot
        BDHS->>OS2: "hybridSimilarity(snapshotObj, target, 0.3)"
        OS2-->>BDHS: "similarity score"
    end
    
    BDHS-->>User: "First appearance: Snapshot #5<br/>Function: createUserState()"
```

**Key Insight:** Because both Live Search and BDHS use the same `hybridSimilarity()` algorithm with the same configuration, objects found in live memory can be directly traced through BDHS timeline without requiring different query semantics.

**Sources:** [docs/BDHS-Origin-Trace.md:197-215](), [docs/BDHS-Origin-Trace.md:275-287]()

---

# Page: Automation

# Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/main.js](src/app/main.js)
- [src/app/modules/automation/automation.js](src/app/modules/automation/automation.js)

</details>



The Automation module enables execution of custom JavaScript code in two distinct contexts: **browser-side scripts** that run within page contexts using `page.evaluate()`, and **Node-side Puppeteer scripts** that control the browser from the Node.js backend. Scripts can be executed manually on-demand or automatically triggered at specific page lifecycle events.

This page provides an overview of the automation system architecture, script lifecycle, and execution contexts. For detailed information about specific script types, see:
- [Browser-Side Scripts](#6.1) - DOM manipulation, page instrumentation, and runtime patching
- [Puppeteer Scripts](#6.2) - Browser control, multi-page automation, and CDP access
- [Variables and Utilities](#6.3) - Global variables, helper functions, and API reference

## Dual Execution Contexts

The automation system supports two fundamentally different execution environments:

| Execution Context | Runtime Environment | Access | Primary Use Cases |
|------------------|---------------------|---------|-------------------|
| **Browser-Side** | Page JavaScript context | DOM, window, page objects | DOM manipulation, event interception, runtime patching |
| **Node-Side** | Node.js backend | Puppeteer API, CDP, filesystem | Browser control, multi-page workflows, external APIs |

Browser-side scripts execute via `page.evaluate()`, running in the same JavaScript context as the web application. Node-side scripts run as async functions in the Node.js process with full access to Puppeteer and Node APIs.

**Sources:** [README.md:116-125](), [src/app/modules/automation/automation.js:1-89]()

## Script Storage and Management

Scripts are stored in the settings manager under two distinct configurations:

```javascript
settings.automation.scripts.files[]        // Browser-side scripts
settings.automation.pptrscripts.files[]    // Puppeteer scripts
```

Each script file object contains:
- `id` - Unique identifier
- `content` - Script source code
- `meta.autoexec` - Auto-execution trigger point (browser-side only)

Scripts are persisted to disk via the settings manager's lowdb backend and loaded on application start.

**Sources:** [src/app/modules/automation/automation.js:11-28](), [src/app/modules/automation/automation.js:53-64]()

## Auto-Execution System

Browser-side scripts support three auto-execution injection points tied to page lifecycle events:

```mermaid
graph LR
    Target["target.create<br/>(new page)"]
    Created["'created'<br/>immediate"]
    BeforeLoad["'before-load'<br/>evaluateOnNewDocument"]
    Load["page.load event"]
    AfterLoad["'after-load'<br/>on load"]
    
    Target --> Created
    Target --> BeforeLoad
    Load --> AfterLoad
    
    Created --> Exec1["page.evaluate()"]
    BeforeLoad --> Exec2["page.evaluateOnNewDocument()"]
    AfterLoad --> Exec3["page.evaluate()"]
```

### Injection Points

**`created`** - Executes immediately when a new page target is created, before any navigation:
- Runs via `page.evaluate()` 
- Executes before page load begins
- Suitable for early instrumentation

**`before-load`** - Injects into every new document context before scripts execute:
- Uses `page.evaluateOnNewDocument()` 
- Guaranteed to run before any page JavaScript
- Persists across navigations
- Ideal for modifying global objects or intercepting early page behavior

**`after-load`** - Executes after page load event fires:
- Runs via `page.evaluate()` on `load` event
- DOM is fully parsed and ready
- Suitable for post-load manipulation

**Sources:** [src/app/main.js:131-156]()

## Script Execution Flow

### Browser-Side Script Execution

```mermaid
sequenceDiagram
    participant UI as "Automation UI"
    participant Events as "UIEvents Bus"
    participant Module as "Automation Module"
    participant PM as "PagesManager"
    participant Page as "Puppeteer Page"
    
    UI->>Events: "automation.runScript"
    Events->>Module: "data: {pageIds, fileId, content}"
    Module->>PM: "Iterate pages"
    
    loop For each target page
        PM->>Module: "page object"
        Module->>Module: "getPageScriptContent()"
        Module->>Page: "page.evaluate(scriptContent)"
        Page-->>Module: "result or exception"
        Module->>Events: "consoleAddData (on error)"
    end
    
    Module-->>Events: "automation.runScriptResult"
    Events-->>UI: "results[]"
```

The execution process:
1. UI dispatches `automation.runScript` event with script content or file ID
2. Automation module resolves script content from settings if file ID provided
3. Script wrapped with `BrowserUtils` and global variables via `getPageScriptContent()`
4. Executes on specified pages (or all pages if no `pageIds` specified)
5. Results collected per page and returned to UI
6. Errors logged to console with `execerror` type

**Sources:** [src/app/modules/automation/automation.js:8-49]()

### Puppeteer Script Execution

```mermaid
sequenceDiagram
    participant UI as "Automation UI"
    participant Events as "UIEvents Bus"
    participant Module as "Automation Module"
    participant PM as "PagesManager"
    participant Script as "User Script (AsyncFunction)"
    participant Utils as "PptrUtils"
    
    UI->>Events: "automation.runPptrScript"
    Events->>Module: "data: {fileId}"
    Module->>Module: "Load script from settings"
    Module->>Module: "new AsyncFunction('Utils', script)"
    Module->>Utils: "new PptrUtils(pagesManager, settingsManager)"
    Module->>Script: "fn(Utils)"
    
    Script->>Utils: "Utils.getPage()"
    Script->>Utils: "Utils.getVar()"
    Utils-->>Script: "resources"
    
    Script-->>Module: "result"
    Module->>Module: "JSON.stringify(result)"
    Module-->>Events: "automation.runPptrScriptResult"
    Events-->>UI: "result"
```

Node-side execution differs significantly:
1. Script loaded from settings by file ID
2. Script wrapped as `AsyncFunction` with `Utils` parameter
3. `PptrUtils` instance created with access to `pagesManager` and `settingsManager`
4. Script executes asynchronously with full Node.js capabilities
5. Result serialized to JSON to validate serializability
6. Non-serializable results trigger error dispatch to UI

**Sources:** [src/app/modules/automation/automation.js:51-77]()

## Script Context Injection

Browser-side scripts receive an augmented execution context through `getPageScriptContent()`:

```javascript
// Conceptual representation of injected context
(function() {
  const Utils = {
    ...BrowserUtils,    // DOM utilities, helpers
    getVar: (name) => { /* access to global variables */ }
  };
  
  // User script executes here
  ${userScriptContent}
})();
```

The script is wrapped in a closure with:
- `Utils` object containing `BrowserUtils` methods
- `Utils.getVar()` function for accessing global variables from settings
- Variables from `settings.global.variables` available by name

Puppeteer scripts receive `PptrUtils` instance directly as the `Utils` parameter, providing access to browser control, pages, and variables.

**Sources:** [src/app/main.js:143-147](), [src/app/modules/automation/automation.js:33-35](), [src/app/modules/automation/automation.js:66-68]()

## Module Architecture

```mermaid
graph TB
    subgraph "Automation Module"
        Module["Automation<br/>(BaseModule)"]
        Events["UIEvents"]
    end
    
    subgraph "Script Storage"
        Settings["SettingsManager"]
        BrowserScripts["settings.automation.scripts.files[]"]
        PptrScripts["settings.automation.pptrscripts.files[]"]
        GlobalVars["settings.global.variables{}"]
    end
    
    subgraph "Execution Context Providers"
        BrowserUtils["BrowserUtils<br/>(browser-side helpers)"]
        PptrUtils["PptrUtils<br/>(puppeteer control)"]
        ScriptWrapper["getPageScriptContent()"]
    end
    
    subgraph "Browser Control"
        PM["PagesManager"]
        Pages["Puppeteer Page instances"]
    end
    
    Module --> Events
    Module --> Settings
    Module --> PM
    
    Settings --> BrowserScripts
    Settings --> PptrScripts
    Settings --> GlobalVars
    
    Module --> ScriptWrapper
    ScriptWrapper --> BrowserUtils
    ScriptWrapper --> GlobalVars
    
    Module --> PptrUtils
    PptrUtils --> PM
    PptrUtils --> Settings
    
    PM --> Pages
    
    Module -->|"page.evaluate()"| Pages
    Module -->|"AsyncFunction"| PptrUtils
```

The Automation module extends `BaseModule` and integrates with:
- **UIEvents** - Event bus for script execution commands
- **SettingsManager** - Script storage and global variables
- **PagesManager** - Access to browser pages for execution
- **BrowserUtils** - Browser-side utility functions
- **PptrUtils** - Node-side Puppeteer utilities

**Sources:** [src/app/modules/automation/automation.js:1-89](), [src/app/main.js:131-156]()

## Event System Integration

```mermaid
graph TB
    subgraph "UI Layer"
        AutoUI["Automation UI Component"]
    end
    
    subgraph "Event Bus"
        UIEvents["UIEvents"]
    end
    
    subgraph "Automation Module"
        Module["Automation Module"]
        RunScript["automation.runScript handler"]
        RunPptr["automation.runPptrScript handler"]
    end
    
    subgraph "Execution"
        BrowserExec["Browser-side execution"]
        NodeExec["Node-side execution"]
    end
    
    AutoUI -->|"automation.runScript"| UIEvents
    AutoUI -->|"automation.runPptrScript"| UIEvents
    
    UIEvents --> RunScript
    UIEvents --> RunPptr
    
    RunScript --> BrowserExec
    RunPptr --> NodeExec
    
    BrowserExec -.->|"automation.runScriptResult"| UIEvents
    NodeExec -.->|"automation.runPptrScriptResult"| UIEvents
    BrowserExec -.->|"consoleAddData (errors)"| UIEvents
    
    UIEvents -.-> AutoUI
```

The module registers two primary event handlers:

**`automation.runScript`** - Browser-side script execution
- Accepts: `{pageIds, fileId, content}`
- Responds: `automation.runScriptResult` with `[[pageId, result], ...]`
- Emits: `consoleAddData` for execution errors

**`automation.runPptrScript`** - Puppeteer script execution  
- Accepts: `{fileId}`
- Responds: `automation.runPptrScriptResult` with serialized result
- Emits: `Error` event for exceptions

Module cleanup handled by `stop()` method which unregisters all `automation.*` events.

**Sources:** [src/app/modules/automation/automation.js:8-49](), [src/app/modules/automation/automation.js:51-77](), [src/app/modules/automation/automation.js:80-86]()

## Error Handling

Execution failures are handled differently by context:

**Browser-Side Errors:**
- Caught via try/catch around `page.evaluate()`
- Error converted to string and included in results array
- Error dispatched to console via `consoleAddData` with type `execerror`
- Per-page error tracking allows partial success

**Node-Side Errors:**
- Caught during `AsyncFunction` execution
- Result serialization test via `JSON.stringify()` catches non-serializable returns
- Error dispatched to UI via `Error` event
- Execution halts on error (no partial results)

**Sources:** [src/app/modules/automation/automation.js:34-45](), [src/app/modules/automation/automation.js:67-74]()

## Scope and Targeting

Browser-side scripts support targeted execution via the `pageIds` parameter:

```javascript
// Execute on all pages
uiEvents.dispatch("automation.runScript", { content: "..." });

// Execute on specific pages only
uiEvents.dispatch("automation.runScript", { 
  pageIds: [1, 3, 5], 
  content: "..." 
});
```

Puppeteer scripts operate globally without page targeting - they control the browser and pages through the `Utils` object's methods.

Auto-executed browser-side scripts run on every new page automatically according to their configured injection point.

**Sources:** [src/app/modules/automation/automation.js:17-20](), [src/app/main.js:131-156]()

## Integration with Main Application

The Automation module is instantiated in the main application lifecycle:

```mermaid
graph LR
    Main["main.js"]
    Init["initBrowser()"]
    Module["new Automation()"]
    Run["module.run()"]
    
    Main --> Init
    Init --> Module
    Module --> Run
    
    Init -->|"passes"| UIEvents["uiEvents"]
    Init -->|"passes"| PM["pagesManager"]
    Init -->|"passes"| Settings["settingsManager"]
    Init -->|"passes"| ID["idManager"]
    Init -->|"passes"| Browser["browser"]
```

The module receives all core infrastructure dependencies on construction:
- `uiEvents` - Event communication
- `pagesManager` - Page tracking
- `settingsManager` - Configuration and scripts
- `idManager` - ID generation
- `browser` - Puppeteer browser instance

When browser reconnects, modules are stopped and reinitialized to maintain consistency.

**Sources:** [src/app/main.js:165-169](), [src/app/main.js:161-164]()

---

# Page: Browser-Side Scripts

# Browser-Side Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/main.js](src/app/main.js)
- [src/app/modules/automation/automation.js](src/app/modules/automation/automation.js)
- [src/app/utils.js](src/app/utils.js)

</details>



Browser-side scripts are JavaScript programs that execute inside the browser page context using Puppeteer's `page.evaluate()` mechanism. These scripts have direct access to the page's DOM, window object, and JavaScript runtime, enabling page manipulation, DOM inspection, and interaction with page-level JavaScript.

This page covers scripts that execute in the browser context. For Node-side Puppeteer control scripts, see [Puppeteer Scripts](#6.2). For details on global variables and the `Utils.getVar()` system, see [Variables and Utilities](#6.3).

## Execution Context

Browser-side scripts execute within the page's JavaScript context, meaning they:

- Run in the same security context as the page's own JavaScript
- Have access to `window`, `document`, and all page-level globals
- Can manipulate the DOM directly
- Cannot access Node.js APIs or Puppeteer objects
- Execute asynchronously via `page.evaluate()` or `page.evaluateOnNewDocument()`

```mermaid
graph TB
    subgraph NodeJS["Node.js Process"]
        MainJS["main.js"]
        Automation["Automation Module"]
        PagesManager["PagesManager"]
    end
    
    subgraph Browser["Browser Page Context"]
        Window["window object"]
        Document["document object"]
        PageJS["Page JavaScript"]
        InjectedScript["Injected Browser-Side Script"]
    end
    
    MainJS --> PagesManager
    PagesManager --> Puppeteer["page.evaluate()"]
    Automation --> Puppeteer
    
    Puppeteer --> InjectedScript
    InjectedScript --> Window
    InjectedScript --> Document
    InjectedScript --> PageJS
    
    InjectedScript -.cannot access.-> NodeJS
```

**Diagram: Browser-Side Script Execution Context**

Sources: [src/app/main.js:142-156](), [src/app/modules/automation/automation.js:33-35]()

## Auto-Exec Injection Points

Browser-side scripts can be configured to execute automatically at three distinct page lifecycle stages. These injection points are defined in the script metadata using the `autoexec` property.

| Injection Point | Timing | Method | Use Case |
|----------------|--------|--------|----------|
| `created` | Immediately when page target is created | `page.evaluate()` | Early initialization before any page resources load |
| `before-load` | Before page navigation begins | `page.evaluateOnNewDocument()` | Intercept and modify page behavior before DOM construction |
| `after-load` | After page `load` event fires | `page.evaluate()` on `load` event | Manipulate fully loaded page, interact with rendered DOM |

```mermaid
sequenceDiagram
    participant Browser
    participant Main as main.js
    participant SettingsMgr as Settings Manager
    participant Page as Puppeteer Page
    
    Browser->>Main: "targetcreated" event
    Main->>SettingsMgr: Get autoexec scripts
    SettingsMgr-->>Main: autoexecCreated[], autoexecBefore[], autoexecAfter[]
    
    loop For each autoexecCreated script
        Main->>Page: page.evaluate(script)
    end
    
    loop For each autoexecBefore script
        Main->>Page: page.evaluateOnNewDocument(script)
    end
    
    Note over Page: Page navigation begins
    Note over Page: DOM constructs
    Note over Page: Resources load
    
    Page->>Page: "load" event fires
    
    loop For each autoexecAfter script
        Page->>Page: page.evaluate(script)
    end
```

**Diagram: Auto-Exec Script Execution Timeline**

### Created Injection Point

Scripts with `meta.autoexec === "created"` execute immediately after the page target is created, before any navigation begins.

[src/app/main.js:131-144]() shows the implementation:

```
const autoexecCreated = settingsManager?.settings?.automation?.scripts?.files.map(
  f => f.meta?.autoexec === "created" ? f.content : null
).filter(c => c) || [];

for (const ax of autoexecCreated) {
  page.evaluate(getPageScriptContent(ax, BrowserUtils, vars));
}
```

**Use cases:**
- Setting up global hooks or proxies before page code runs
- Initializing page-level monitoring
- Installing early interceptors

Sources: [src/app/main.js:131-144]()

### Before-Load Injection Point

Scripts with `meta.autoexec === "before-load"` execute using `page.evaluateOnNewDocument()`, which registers the script to run before every document navigation on that page.

[src/app/main.js:134-148]() shows the implementation:

```
const autoexecBefore = settingsManager?.settings?.automation?.scripts?.files.map(
  f => f.meta?.autoexec === "before-load" ? f.content : null
).filter(c => c) || [];

for (const ax of autoexecBefore) {
  await page.evaluateOnNewDocument(getPageScriptContent(ax, BrowserUtils, vars));
}
```

**Use cases:**
- Overriding native browser APIs before page scripts access them
- Injecting polyfills or shims
- Setting up persistent monitoring across navigations
- Modifying `document` or `window` before page scripts execute

Sources: [src/app/main.js:134-148]()

### After-Load Injection Point

Scripts with `meta.autoexec === "after-load"` execute after the page's `load` event fires, when all resources have finished loading.

[src/app/main.js:137-156]() shows the implementation:

```
const autoexecAfter = settingsManager?.settings?.automation?.scripts?.files.map(
  f => f.meta?.autoexec === "after-load" ? f.content : null
).filter(c => c) || [];

if (autoexecAfter.length > 0) {
  page.on("load", () => {
    for (const ax of autoexecAfter) {
      page.evaluate(getPageScriptContent(ax, BrowserUtils, vars));
    }
  });
}
```

**Use cases:**
- Interacting with fully rendered DOM
- Extracting data from loaded pages
- Manipulating UI elements after page stabilization
- Running analysis on complete page state

Sources: [src/app/main.js:137-156]()

## Manual Script Execution

Browser-side scripts can also be executed manually from the Automation UI. The Automation module handles the `automation.runScript` event to execute scripts on specified pages.

```mermaid
graph LR
    UI["Automation UI"] --> UIEvents["UI Events Bus"]
    UIEvents --> AutoModule["Automation Module"]
    AutoModule --> SettingsMgr["Settings Manager"]
    AutoModule --> PagesManager["Pages Manager"]
    
    SettingsMgr --> ScriptFiles["Script Files"]
    PagesManager --> PageList["Page Objects"]
    
    AutoModule --> Evaluate["page.evaluate()"]
    Evaluate --> Results["Execution Results"]
    Results --> UIEvents
    UIEvents --> UI
```

**Diagram: Manual Script Execution Flow**

The execution process [src/app/modules/automation/automation.js:8-49]():

1. **Script Selection**: Scripts can be selected by `fileId` from stored scripts, or provided as inline `content`
2. **Page Targeting**: The `pageIds` array specifies which pages to execute on (empty array = all pages)
3. **Script Wrapping**: Script content is wrapped with `Utils` object via `getPageScriptContent()`
4. **Execution**: Script runs via `page.evaluate()` on each targeted page
5. **Result Collection**: Results or errors are collected per page and returned via `automation.runScriptResult`

### Error Handling

When a script throws an exception during manual execution, the error is:
- Caught and converted to string representation
- Included in the results array for that page
- Dispatched to the console with type `execerror`

[src/app/modules/automation/automation.js:36-44]():

```
try {
  results.push([pageId, await page.page.evaluate(scriptContent)]);
} catch (e) {
  results.push([pageId, e.toString()]);
  this.uiEvents.dispatch('consoleAddData', {
    pageId,
    data: {
      type: "execerror",
      text: e.toString()
    }
  });
}
```

Sources: [src/app/modules/automation/automation.js:8-49]()

## Script Environment

Every browser-side script executes inside an async wrapper with a pre-configured `Utils` object injected into its scope.

### The Utils Object

The `Utils` object provides access to:

1. **Variable Access**: `Utils.getVar(name)` - retrieves global variables from settings
2. **Browser Utilities**: All functions from `BrowserUtils` are exposed as `Utils` methods

The script preparation occurs in [src/app/utils.js:290-297]():

```
export const getPageScriptContent = (script, browserUtils, vars) => {
  const utils = [`getVar: function(name){return ${JSON.stringify(vars)}[name];},`];
  for (const u in browserUtils) {
    utils.push(`${u}: ${browserUtils[u].toString()},`);
  }
  const utilsContent = `const Utils = {${utils.join("\n")}};`;
  return `(async () => {${utilsContent};\n${script};\n})();`;
};
```

### Script Structure

Every script is wrapped in this structure:

```javascript
(async () => {
  const Utils = {
    getVar: function(name) { return {...}[name]; },
    // ... BrowserUtils methods ...
  };
  
  // User script content here
  
})();
```

This means scripts:
- Execute asynchronously (can use `await`)
- Have `Utils` available as a local constant
- Return values via the async function return
- Can access all browser context globals (`window`, `document`, etc.)

Sources: [src/app/utils.js:290-297]()

## BrowserUtils API

The `BrowserUtils` module provides utility functions that are injected into browser-side scripts. These utilities are available as methods on the `Utils` object within script execution context.

```mermaid
graph TB
    BrowserUtilsFile["browser-utils.js"] --> Export["Exported Functions"]
    
    Export --> GetVar["getVar(name)"]
    Export --> BrowserUtil1["BrowserUtil Function 1"]
    Export --> BrowserUtil2["BrowserUtil Function 2"]
    Export --> BrowserUtilN["... more utils"]
    
    GetPageScriptContent["getPageScriptContent()"] --> Wrap["Script Wrapper"]
    Wrap --> UtilsObject["Utils Object in Script"]
    
    Export --> UtilsObject
    
    UtilsObject --> UserScript["User Script Code"]
```

**Diagram: BrowserUtils Integration**

Each function in `BrowserUtils` is:
- Defined in [src/app/modules/automation/browser-utils.js]()
- Serialized to string via `.toString()` during script preparation
- Injected into the `Utils` object in the browser context
- Available to call from script code as `Utils.functionName(...)`

### Variable Access via Utils.getVar()

The `Utils.getVar(name)` function provides access to global variables defined in settings:

- Variables are sourced from `settings.global.variables`
- The variable map is serialized and embedded in the script at preparation time
- Variables are static snapshots at script execution time (not live-updated)

Example usage in a script:
```javascript
const apiKey = Utils.getVar('apiKey');
const baseUrl = Utils.getVar('baseUrl');
console.log(`Using API key: ${apiKey}`);
```

Sources: [src/app/main.js:16](), [src/app/main.js:130](), [src/app/utils.js:290-297]()

## Script Configuration Storage

Browser-side scripts are stored in the settings system under the `automation.scripts` configuration:

- **Path**: `settings.automation.scripts.files`
- **Structure**: Array of script objects with `id`, `content`, and `meta` properties
- **Auto-exec metadata**: `meta.autoexec` field specifies injection point (`"created"`, `"before-load"`, or `"after-load"`)

The Settings Manager persists these configurations and provides them to the main process during browser initialization and to the Automation module during manual execution.

Sources: [src/app/main.js:131-139](), [src/app/modules/automation/automation.js:11]()

## Execution Lifecycle Summary

```mermaid
stateDiagram-v2
    [*] --> ScriptStored: Script saved in settings
    ScriptStored --> AutoExec: meta.autoexec set?
    ScriptStored --> Manual: User triggers execution
    
    AutoExec --> Created: autoexec="created"
    AutoExec --> BeforeLoad: autoexec="before-load"
    AutoExec --> AfterLoad: autoexec="after-load"
    
    Created --> Prepare
    BeforeLoad --> Prepare
    AfterLoad --> Prepare
    Manual --> Prepare
    
    Prepare --> Wrap: getPageScriptContent()
    Wrap --> InjectUtils: Add Utils object
    InjectUtils --> WrapAsync: Wrap in async IIFE
    
    WrapAsync --> Execute: page.evaluate()
    Execute --> Success
    Execute --> Error
    
    Success --> Results
    Error --> Results
    Results --> [*]
```

**Diagram: Complete Script Execution Lifecycle**

Sources: [src/app/main.js:131-156](), [src/app/modules/automation/automation.js:8-49](), [src/app/utils.js:290-297]()

## Comparison: Browser-Side vs Puppeteer Scripts

| Aspect | Browser-Side Scripts | Puppeteer Scripts |
|--------|---------------------|-------------------|
| Execution Context | Browser page context | Node.js process |
| Entry Point | `page.evaluate()` | Direct function execution |
| DOM Access | Direct access | Via Puppeteer API |
| Node.js APIs | Not available | Full access |
| Puppeteer Control | Not available | Full browser automation |
| Available Utils | `BrowserUtils` + `getVar()` | `PptrUtils` + `getVar()` |
| Auto-exec Support | Yes (3 injection points) | No |
| Return Values | Must be serializable | Must be serializable |

For Puppeteer script details, see [Puppeteer Scripts](#6.2).

Sources: [src/app/modules/automation/automation.js:1-89]()

## Console Output Integration

Browser-side scripts can use `console.log()` and other console methods. The output is:

1. Captured by Puppeteer's page console event handler [src/app/main.js:104-127]()
2. Serialized to JSON (or fallback to `.outerHTML` for DOM nodes)
3. Dispatched to the UI via `consoleAddData` event
4. Displayed in the Console UI component

This integration allows scripts to provide feedback and debug output visible in Wirebrowser's console panel.

Sources: [src/app/main.js:104-127]()

---

# Page: Puppeteer Scripts

# Puppeteer Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/modules/automation/automation.js](src/app/modules/automation/automation.js)
- [src/app/utils.js](src/app/utils.js)

</details>



## Purpose and Scope

Puppeteer Scripts execute in the Node.js context with full access to Puppeteer's browser automation API. Unlike Browser-Side Scripts (see [Browser-Side Scripts](#6.1)), which run inside the browser's JavaScript environment via `page.evaluate()`, Puppeteer Scripts run in the Electron main process and can perform browser-level operations such as multi-page coordination, navigation control, and HTTP requests from Node.js.

This page documents the execution model, configuration, and API access for Puppeteer Scripts. For information about global variables and utility functions available in both contexts, see [Variables and Utilities](#6.3).

---

## Script Storage and Configuration

Puppeteer Scripts are stored in the application settings under the `automation.pptrscripts.files` path. Each script is an object with the following structure:

```javascript
{
  id: "unique-script-id",
  name: "Script Name",
  content: "// Script code here"
}
```

Scripts are persisted through the Settings Manager (see [Settings and Configuration](#9)) and can be created, edited, and managed through the Automation UI.

**Sources:** [src/app/modules/automation/automation.js:51-64]()

---

## Execution Model

### AsyncFunction Construction

Puppeteer Scripts are executed by constructing an `AsyncFunction` from the script content. This allows the script to use `await` at the top level without requiring explicit function wrappers.

```mermaid
graph LR
    ScriptContent["Script Content<br/>(string)"]
    AsyncFunction["AsyncFunction<br/>Constructor"]
    ExecutableFunction["Executable<br/>async function"]
    Utils["PptrUtils<br/>Instance"]
    Result["Script Result"]
    
    ScriptContent --> AsyncFunction
    AsyncFunction --> ExecutableFunction
    Utils --> ExecutableFunction
    ExecutableFunction --> Result
```

**Execution Flow:**

1. Retrieve script content from settings by file ID
2. Create AsyncFunction using `Object.getPrototypeOf(async function(){}).constructor`
3. Invoke function with `PptrUtils` instance as parameter
4. Capture and serialize return value
5. Report result or error via UI Events

**Sources:** [src/app/modules/automation/automation.js:65-76]()

---

## Script Parameter: Utils

Every Puppeteer Script receives a single parameter named `Utils`, which is an instance of the `PptrUtils` class. This object provides access to:

- **Pages Manager**: Access to all browser pages and their metadata
- **Settings Manager**: Access to application settings and global variables
- **HTTP utilities**: Methods for making HTTP requests from Node.js
- **Variable access**: `Utils.getVar(name)` for retrieving global variables

The `Utils` parameter is the primary interface between the script and the Wirebrowser runtime environment.

**Sources:** [src/app/modules/automation/automation.js:68]()

---

## PptrUtils API

The `PptrUtils` class (defined in `src/app/modules/automation/pptr-utils.js`) provides browser automation utilities in the Node.js context. Key features include:

| Feature | Description |
|---------|-------------|
| **Pages Access** | Iterate over all browser pages via `pagesManager` |
| **Settings Access** | Read global variables and configuration via `settingsManager` |
| **Puppeteer Control** | Direct access to Puppeteer Page objects for automation |
| **Variable Resolution** | `getVar(name)` method for retrieving global variables |

### Accessing Browser Pages

```javascript
// Example: Iterate over all pages
for (const [pageId, pageWrapper] of Utils.pagesManager.pages) {
  const puppeteerPage = pageWrapper.page;
  // Perform Puppeteer operations
  await puppeteerPage.goto("https://example.com");
}
```

### Architecture

```mermaid
graph TB
    PptrScript["Puppeteer Script<br/>(AsyncFunction)"]
    Utils["PptrUtils Instance"]
    PagesManager["Pages Manager"]
    SettingsManager["Settings Manager"]
    PuppeteerPage["Puppeteer Page<br/>Objects"]
    GlobalVars["Global Variables"]
    
    PptrScript --> |"receives"| Utils
    Utils --> |"provides access to"| PagesManager
    Utils --> |"provides access to"| SettingsManager
    PagesManager --> |"contains"| PuppeteerPage
    SettingsManager --> |"contains"| GlobalVars
```

**Sources:** [src/app/modules/automation/automation.js:68](), [src/app/modules/automation/pptr-utils.js]()

---

## Invocation

### Manual Execution

Puppeteer Scripts are executed manually through the UI by dispatching the `automation.runPptrScript` event. Unlike Browser-Side Scripts, Puppeteer Scripts do not support auto-exec injection points (created/before-load/after-load) because they operate at the browser level rather than the page level.

**Event Flow:**

```mermaid
sequenceDiagram
    participant UI as "Automation UI"
    participant UIEvents as "UI Events Bus"
    participant AutoModule as "Automation Module"
    participant Settings as "Settings Manager"
    participant PptrUtils as "PptrUtils Instance"
    participant Script as "Puppeteer Script<br/>(AsyncFunction)"
    
    UI->>UIEvents: dispatch("automation.runPptrScript", {fileId})
    UIEvents->>AutoModule: event handler triggered
    AutoModule->>Settings: retrieve script content by fileId
    Settings-->>AutoModule: script content
    AutoModule->>AutoModule: construct AsyncFunction
    AutoModule->>PptrUtils: create new instance
    AutoModule->>Script: invoke with Utils parameter
    Script-->>AutoModule: return result
    AutoModule->>AutoModule: JSON.stringify to validate
    AutoModule->>UIEvents: respond("automation.runPptrScriptResult", result)
    UIEvents->>UI: display result
```

**Sources:** [src/app/modules/automation/automation.js:51-77]()

---

## Return Values and Serialization

Scripts can return any JavaScript value, but the return value must be JSON-serializable. The Automation module validates this by calling `JSON.stringify()` on the result. If serialization fails, an error is dispatched to the UI.

**Supported Return Types:**
- Primitives: string, number, boolean, null
- Arrays and plain objects
- Nested combinations of the above

**Unsupported Return Types:**
- Functions
- DOM nodes
- Puppeteer objects (Page, Browser, etc.)
- Circular references
- Non-serializable objects

If a script returns an unsupported type, the serialization will fail and trigger an error event.

**Sources:** [src/app/modules/automation/automation.js:69-74]()

---

## Error Handling

The Automation module implements two levels of error handling:

### 1. Execution Errors

If a script throws an exception during execution, it is caught and reported to the UI via the error event system:

```javascript
try {
  results = await fn(new PptrUtils(...));
} catch (e) {
  this.uiEvents.dispatch("Error", `${e}`);
  results = "";
}
```

### 2. Serialization Errors

After execution, the result is tested for JSON serializability. If `JSON.stringify()` fails, the same error handling path is triggered:

```javascript
try {
  results = await fn(...);
  JSON.stringify(results); // Validation check
} catch (e) {
  this.uiEvents.dispatch("Error", `${e}`);
  results = "";
}
```

**Error Response Flow:**

```mermaid
graph TD
    Execute["Execute Script"]
    CheckExec{"Execution<br/>Successful?"}
    CheckSerial{"Serializable<br/>Result?"}
    Success["Return Result"]
    ErrorExec["Catch Exception"]
    ErrorSerial["Catch Serialization Error"]
    DispatchError["Dispatch Error Event"]
    
    Execute --> CheckExec
    CheckExec -->|"Yes"| CheckSerial
    CheckExec -->|"No"| ErrorExec
    CheckSerial -->|"Yes"| Success
    CheckSerial -->|"No"| ErrorSerial
    ErrorExec --> DispatchError
    ErrorSerial --> DispatchError
```

**Sources:** [src/app/modules/automation/automation.js:67-74]()

---

## Comparison: Puppeteer vs Browser-Side Scripts

| Aspect | Puppeteer Scripts | Browser-Side Scripts |
|--------|------------------|---------------------|
| **Execution Context** | Node.js (Main Process) | Browser JavaScript |
| **API Access** | `PptrUtils` | `BrowserUtils` |
| **Puppeteer Control** | Yes (full access) | No |
| **DOM Access** | Via `page.evaluate()` | Direct |
| **HTTP Requests** | Node.js libraries (got) | fetch/XMLHttpRequest |
| **Auto-Exec** | Not supported | created/before-load/after-load |
| **Multi-Page Operations** | Native support | Requires coordination |
| **Return Value Constraint** | Must be JSON-serializable | Must be JSON-serializable |

**Sources:** [src/app/modules/automation/automation.js:8-77]()

---

## Use Cases

### 1. Multi-Page Coordination

```javascript
// Iterate over multiple pages and perform actions
for (const [pageId, pageWrapper] of Utils.pagesManager.pages) {
  await pageWrapper.page.goto("https://example.com");
}
```

### 2. Browser-Level Navigation

```javascript
// Open new tab with specific URL
const page = await Utils.pagesManager.browser.newPage();
await page.goto("https://target.com");
```

### 3. Node.js HTTP Requests

```javascript
// Make HTTP request from Node.js context
const response = await Utils.httpSend({
  method: "POST",
  url: "https://api.example.com",
  data: { key: "value" },
  headers: { "Authorization": "Bearer token" }
});
return response;
```

### 4. Cross-Page Data Collection

```javascript
// Collect data from all open pages
const data = [];
for (const [pageId, pageWrapper] of Utils.pagesManager.pages) {
  const title = await pageWrapper.page.title();
  const url = pageWrapper.page.url();
  data.push({ pageId, title, url });
}
return data;
```

**Sources:** [src/app/modules/automation/pptr-utils.js](), [src/app/modules/automation/automation.js:51-77]()

---

## Event Interface Reference

### Input Event: `automation.runPptrScript`

**Payload:**
```javascript
{
  fileId: string  // ID of script to execute
}
```

### Output Event: `automation.runPptrScriptResult`

**Payload:**
```javascript
results  // Script return value (JSON-serializable)
```

### Error Event: `Error`

**Payload:**
```javascript
errorMessage: string  // Error description
```

**Sources:** [src/app/modules/automation/automation.js:51-77]()

---

# Page: Variables and Utilities

# Variables and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/modules/automation/automation.js](src/app/modules/automation/automation.js)
- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/app/utils.js](src/app/utils.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



This document covers the global variables system and utility functions available within automation scripts. Variables provide a mechanism for storing reusable values that can be referenced in both network requests and automation scripts. The `Utils` object provides a standardized interface for accessing variables and context-specific helper functions.

For information about script execution contexts, see [Browser-Side Scripts](#6.1) and [Puppeteer Scripts](#6.2). For variable substitution in network requests, see [Variable Substitution System](#13.3).

## Global Variables System

### Variable Definition and Storage

Global variables are stored in the settings structure at `settings.global.variables` as a simple key-value object. Each variable consists of a name (key) and a value (string).

Variables persist across application restarts and are managed through the Settings Manager. The default settings structure does not include predefined variables; users must create them explicitly through the Settings UI or by modifying the settings storage.

**Storage Structure:**
```
settings
  └── global
      └── variables: { [name: string]: value: string }
```

Sources: [src/app/settings/defaults.js:50-56](), [src/gui/components/settings-modal.jsx:31-34]()

### Variable Editor UI

The Variables Editor is accessible through the Settings Modal and provides a table-based interface for managing variables.

```mermaid
graph TB
    SettingsModal["SettingsModal Component"]
    VarEditor["VariablesEditor Component"]
    Table["AG-Grid Table"]
    AddButton["Add Variable Button"]
    
    SettingsModal --> VarEditor
    VarEditor --> Table
    VarEditor --> AddButton
    
    Table --> |"Edit cells"| NameCol["Name Column (editable)"]
    Table --> |"Edit cells"| ValueCol["Value Column (editable)"]
    Table --> |"Delete row"| ActionsCol["Actions Column"]
    
    AddButton --> |"Adds empty row"| Table
    
    VarEditor --> |"validate & extract"| SaveAction["Save Action"]
    SaveAction --> |"updateSettings('global')"| SettingsManager["Settings Manager"]
```

**Variable Editor Features:**

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Add Variable | Creates new empty row | [src/gui/components/settings-modal.jsx:59-65]() |
| Edit Name | Inline editing of variable name | [src/gui/components/settings-modal.jsx:14]() |
| Edit Value | Inline editing of variable value | [src/gui/components/settings-modal.jsx:15]() |
| Delete Variable | Remove variable from table | [src/gui/components/settings-modal.jsx:67-69]() |
| Duplicate Detection | Prevents duplicate variable names | [src/gui/components/settings-modal.jsx:44-51]() |

The editor enforces uniqueness constraints on variable names. When saving, if duplicate names are detected, an error notification is displayed and the save operation is aborted.

Sources: [src/gui/components/settings-modal.jsx:9-91]()

### Variable Syntax and Substitution

Variables use a template substitution syntax with double curly braces:

**Syntax Patterns:**

| Syntax | Behavior | Example |
|--------|----------|---------|
| `{{varname}}` | Substitutes with variable value | `{{apiKey}}` → `abc123` |
| `{{=varname}}` | Escapes substitution, displays literally | `{{=apiKey}}` → `{{apiKey}}` |

**Usage Contexts:**

1. **Network Requests** - Variables can be used in request URLs, headers, and body content
2. **Automation Scripts** - Variables are accessible via `Utils.getVar(name)` in all script contexts

The variable substitution system is described in the settings UI documentation:

> Variables are tokens wrapped in {{ }}. They can be used in network requests and are also accessible in scripts through the Utils.getVar(name) function. To display a variable literally (e.g., {{varname}}), use the syntax {{=varname}}.

Sources: [src/gui/components/settings-modal.jsx:84-88]()

## Utils Object in Scripts

### Utils.getVar() Method

The primary method for accessing variables in automation scripts is `Utils.getVar(name)`, which retrieves the value of a named variable.

**Method Signature:**
```javascript
Utils.getVar(name: string): string | undefined
```

**Usage Example:**
```javascript
// Access API key variable
const apiKey = Utils.getVar('apiKey');

// Use in request construction
const response = await fetch('/api/data', {
  headers: { 'Authorization': `Bearer ${apiKey}` }
});
```

The method returns `undefined` if the variable name does not exist in the global variables collection.

Sources: [src/app/utils.js:291](), [src/app/modules/automation/automation.js:12](), [src/app/modules/automation/automation.js:54]()

### Utils Object Construction

The `Utils` object is dynamically constructed for each script execution, with its composition depending on the execution context.

```mermaid
graph TB
    subgraph "Script Preparation"
        VarsSource["settings.global.variables"]
        UtilsSource["BrowserUtils / PptrUtils"]
        ScriptContent["User Script Content"]
    end
    
    subgraph "getPageScriptContent Function"
        BuildGetVar["Build getVar function<br/>JSON.stringify(vars)"]
        IterateUtils["Iterate utility functions<br/>toString() each"]
        ConstructUtils["Construct Utils object<br/>const Utils = {...}"]
        WrapScript["Wrap in async IIFE"]
    end
    
    subgraph "Resulting Script"
        UtilsObject["Utils object with:<br/>- getVar(name)<br/>- ...utility methods"]
        ExecutableScript["Executable Script"]
    end
    
    VarsSource --> BuildGetVar
    UtilsSource --> IterateUtils
    
    BuildGetVar --> ConstructUtils
    IterateUtils --> ConstructUtils
    ConstructUtils --> WrapScript
    ScriptContent --> WrapScript
    
    WrapScript --> UtilsObject
    WrapScript --> ExecutableScript
```

**Construction Process:**

The `getPageScriptContent` function performs the following steps:

1. **Serialize Variables** - Variables object is JSON-stringified and embedded in the `getVar` function
2. **Collect Utility Functions** - All methods from the utilities object are converted to strings via `toString()`
3. **Build Utils Object** - A string representation of the Utils object is constructed
4. **Wrap Script** - The script is wrapped in an async IIFE with the Utils object defined

**Implementation:**
```javascript
export const getPageScriptContent = (script, browserUtils, vars) => {
  const utils = [`getVar: function(name){return ${JSON.stringify(vars)}[name];},`];
  for (const u in browserUtils) {
    utils.push(`${u}: ${browserUtils[u].toString()},`);
  }
  const utilsContent = `const Utils = {${utils.join("\n")}};`;
  return `(async () => {${utilsContent};\n${script};\n})();`;
};
```

The resulting script structure is:
```javascript
(async () => {
  const Utils = {
    getVar: function(name) { return {...}[name]; },
    utilityMethod1: function(...) { ... },
    utilityMethod2: function(...) { ... },
    // ... additional utilities
  };
  
  // User script content
})();
```

Sources: [src/app/utils.js:290-297]()

## Context-Specific Utilities

### Browser-Side Context

Browser-side scripts executed via `page.evaluate()` receive `BrowserUtils` as their utility collection. These utilities operate within the browser's JavaScript context and have access to DOM APIs.

```mermaid
graph LR
    subgraph "Automation Module"
        AutoRun["automation.runScript handler"]
    end
    
    subgraph "Script Preparation"
        GetVars["Retrieve settings.global.variables"]
        GetBrowserUtils["Import BrowserUtils"]
        Prepare["getPageScriptContent(script, BrowserUtils, vars)"]
    end
    
    subgraph "Browser Context"
        PageEval["page.evaluate()"]
        UtilsAvailable["Utils object with:<br/>- getVar<br/>- BrowserUtils methods"]
        ScriptExec["Script execution"]
    end
    
    AutoRun --> GetVars
    AutoRun --> GetBrowserUtils
    GetVars --> Prepare
    GetBrowserUtils --> Prepare
    Prepare --> PageEval
    PageEval --> UtilsAvailable
    UtilsAvailable --> ScriptExec
```

**Browser-Side Script Flow:**

When `automation.runScript` is triggered:
1. Variables are retrieved from `settings.global.variables`
2. `BrowserUtils` is imported (static module)
3. Script content is wrapped with `getPageScriptContent(script, BrowserUtils, vars)`
4. Wrapped script is executed via `page.evaluate()`

**Execution Pattern:**
```javascript
const files = this.settingsManager.settings?.automation?.scripts?.files;
const vars = this.settingsManager.settings?.global?.variables || {};
// ...
const scriptContent = getPageScriptContent(s, BrowserUtils, vars);
results.push([pageId, await page.page.evaluate(scriptContent)]);
```

For detailed information about `BrowserUtils` methods and browser-side script capabilities, see [Browser-Side Scripts](#6.1).

Sources: [src/app/modules/automation/automation.js:8-49](), [src/app/modules/automation/automation.js:33-35]()

### Puppeteer Context

Puppeteer scripts execute in the Node.js context and receive a `PptrUtils` instance. Unlike browser-side scripts, Puppeteer scripts do not use `getPageScriptContent` but instead receive the Utils object as a function parameter.

```mermaid
graph LR
    subgraph "Automation Module"
        PptrRun["automation.runPptrScript handler"]
    end
    
    subgraph "Script Preparation"
        GetVars["Retrieve settings.global.variables"]
        CreateUtils["new PptrUtils(pagesManager, settingsManager)"]
        CreateFn["new AsyncFunction('Utils', scriptContent)"]
    end
    
    subgraph "Node.js Context"
        FnCall["fn(Utils)"]
        UtilsParam["Utils = PptrUtils instance"]
        ScriptExec["Script execution<br/>with Node.js APIs"]
    end
    
    PptrRun --> GetVars
    PptrRun --> CreateUtils
    PptrRun --> CreateFn
    CreateUtils --> FnCall
    CreateFn --> FnCall
    FnCall --> UtilsParam
    UtilsParam --> ScriptExec
```

**Puppeteer Script Flow:**

When `automation.runPptrScript` is triggered:
1. Script file is retrieved from settings
2. Variables are retrieved from `settings.global.variables`
3. `PptrUtils` instance is created with `pagesManager` and `settingsManager`
4. Script is wrapped in an `AsyncFunction` that accepts `Utils` parameter
5. Function is executed with the `PptrUtils` instance passed as `Utils`

**Execution Pattern:**
```javascript
const files = this.settingsManager.settings?.automation?.pptrscripts?.files;
const vars = this.settingsManager.settings?.global?.variables || {};
// ...
const AsyncFunction = Object.getPrototypeOf(async function () { }).constructor;
const fn = new AsyncFunction("Utils", `${script.content};`);
results = await fn(new PptrUtils(this.pagesManager, this.settingsManager));
```

**Key Difference from Browser-Side:**
- Puppeteer scripts receive a `PptrUtils` **instance** (object with state)
- Browser-side scripts receive `BrowserUtils` **methods** (stateless functions)
- `PptrUtils` has access to `pagesManager` and `settingsManager` through its constructor

For detailed information about `PptrUtils` methods and Puppeteer script capabilities, see [Puppeteer Scripts](#6.2).

Sources: [src/app/modules/automation/automation.js:50-77](), [src/app/modules/automation/automation.js:65-68]()

## Variable Access Patterns

### Unified Access Through Utils.getVar

Both browser-side and Puppeteer scripts access variables through the same interface, ensuring consistency across execution contexts.

**Access Pattern Comparison:**

| Context | Utils Source | getVar Implementation | Example |
|---------|--------------|----------------------|---------|
| Browser-Side | `BrowserUtils` + vars | Embedded closure | `Utils.getVar('apiKey')` |
| Puppeteer | `PptrUtils` instance | Instance method | `Utils.getVar('apiKey')` |

**Browser-Side Implementation:**
```javascript
// Variables are JSON-stringified into the function
getVar: function(name) { 
  return {"apiKey":"abc123","baseUrl":"https://api.example.com"}[name]; 
}
```

**Puppeteer Implementation:**
```javascript
// PptrUtils instance has access to settingsManager
class PptrUtils {
  constructor(pagesManager, settingsManager) {
    this.settingsManager = settingsManager;
  }
  
  getVar(name) {
    return this.settingsManager.settings?.global?.variables?.[name];
  }
}
```

The difference in implementation is transparent to script authors, who use the same `Utils.getVar(name)` syntax in both contexts.

Sources: [src/app/utils.js:291](), [src/app/modules/automation/automation.js:68]()

### Error Handling

Variable access does not throw exceptions; undefined variables return `undefined`:

```javascript
// Variable exists
const key = Utils.getVar('apiKey'); // Returns: "abc123"

// Variable does not exist
const missing = Utils.getVar('nonexistent'); // Returns: undefined

// Safe usage with fallback
const timeout = Utils.getVar('timeout') || '5000';
```

This behavior allows scripts to provide default values using standard JavaScript patterns.

## Implementation Details

### Variable Serialization

Variables are serialized using `JSON.stringify()` when embedding them in browser-side scripts. This has important implications:

**Supported Value Types:**
- Strings: `"value"`
- Numbers: Converted to strings in storage, remain strings
- Booleans: Converted to strings (`"true"`, `"false"`)

**Storage Limitation:**
Variables are stored as string values in the settings structure. While they can be used for any purpose, complex data structures must be serialized by the user (e.g., as JSON strings).

Sources: [src/app/utils.js:291]()

### Utility Function Serialization

When constructing the `Utils` object for browser-side scripts, utility functions are converted to strings using `.toString()`:

```javascript
for (const u in browserUtils) {
  utils.push(`${u}: ${browserUtils[u].toString()},`);
}
```

**Implications:**
- Functions must be self-contained (no external dependencies)
- Closures will not work as expected
- Function source code is embedded directly in the script

This serialization approach enables browser-side utilities to operate independently within the isolated `page.evaluate()` context.

Sources: [src/app/utils.js:292-294]()

### Pages Manager Integration

The `PptrUtils` class receives the `pagesManager` instance, enabling Puppeteer scripts to interact with managed pages:

```javascript
new PptrUtils(this.pagesManager, this.settingsManager)
```

This integration allows Puppeteer scripts to:
- Access page objects by `pageId`
- Retrieve page metadata (target ID, debugger instance)
- Perform cross-page operations

For more information about page management, see [Pages Manager](#11.1).

Sources: [src/app/modules/automation/automation.js:68](), [src/app/pages-manager.js:1-54]()

## Summary

The Variables and Utilities system provides:

1. **Global Variables** - Key-value storage accessible across all automation contexts
2. **Unified Access Interface** - `Utils.getVar(name)` works identically in browser-side and Puppeteer scripts
3. **Context-Specific Utilities** - `BrowserUtils` for DOM manipulation, `PptrUtils` for browser control
4. **Template Substitution** - Variables can be used in network requests with `{{varname}}` syntax
5. **Persistent Storage** - Variables are saved in application settings and persist across restarts

The system bridges the gap between configuration (settings) and execution (scripts), enabling dynamic script behavior without hardcoding values.

---

# Page: API Collection

# API Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/screenshots/wirebrowser-api-collection.png](docs/screenshots/wirebrowser-api-collection.png)

</details>



## Purpose and Scope

The API Collection module provides a structured interface for creating, organizing, and executing HTTP requests within Wirebrowser. It integrates Postman-style workflow capabilities into the debugging environment, allowing users to test API endpoints, iterate on backend logic, and interact with services directly alongside network interception and memory analysis tasks.

This document covers the API Collection's architecture, request management capabilities, and integration with other Wirebrowser modules. For network traffic interception and modification, see [Network Interceptor](#4). For variable substitution used in API requests, see [Variables and Utilities](#6.3) and [Variable Substitution System](#13.3).

Sources: [README.md:1-185]()

---

## Overview

The API Collection module enables users to:

- **Organize requests** into collections for structured API testing workflows
- **Create and edit requests** with full control over method, URL, headers, and body
- **Execute requests** directly from the UI with real-time response viewing
- **Use variable substitution** to parameterize requests with dynamic values
- **Store collections persistently** across Wirebrowser sessions
- **Import from Network module** by saving intercepted requests to collections

This functionality complements the Network Interceptor by providing a controlled environment for API testing separate from live traffic interception. Unlike the Network module which captures and modifies in-flight requests, API Collection focuses on manual request creation and repeatable execution.

Sources: [README.md:112-114](), [README.md:35-36]()

---

## Architecture

### Component Overview

The API Collection integrates into Wirebrowser's Electron-React architecture as a UI module in the renderer process, coordinating with the Settings Manager for persistence and the Network module for request execution.

**System Integration Diagram**

```mermaid
graph TB
    subgraph "Renderer Process"
        App["App.jsx<br/>Main UI Controller"]
        APICollUI["API Collection UI"]
        NetworkUI["Network UI"]
        SettingsModal["Settings Modal"]
    end
    
    subgraph "Main Process"
        UIEvents["UI Events Bus<br/>IPC Communication"]
        SettingsMgr["Settings Manager<br/>lowdb Storage"]
        Network["Network Module<br/>Request Executor"]
        Variables["Global Variables<br/>settings.global.variables"]
    end
    
    subgraph "External"
        HTTPTarget["HTTP Services<br/>API Endpoints"]
    end
    
    App --> APICollUI
    App --> NetworkUI
    App --> SettingsModal
    
    APICollUI --> UIEvents
    NetworkUI --> UIEvents
    SettingsModal --> UIEvents
    
    UIEvents --> SettingsMgr
    UIEvents --> Network
    UIEvents --> Variables
    
    SettingsMgr -.persists.-> APICollUI
    Variables -.substitutes.-> APICollUI
    Network --> HTTPTarget
    NetworkUI -.exports.-> APICollUI
    
    APICollUI -.executes via.-> Network
```

Sources: High-level architecture diagrams (Diagram 1, Diagram 2), [README.md:35-36]()

### Data Flow

API Collection follows Wirebrowser's event-driven architecture pattern. User actions in the UI trigger events through the `UIEvents` bus, which coordinates with the Settings Manager for storage and the Network module for execution.

**Request Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant APICollUI as "API Collection UI"
    participant UIEvents as "UI Events Bus"
    participant Variables as "Variables Manager"
    participant Network as "Network Module"
    participant HTTPTarget as "HTTP Service"
    
    User->>APICollUI: "Click Execute Request"
    APICollUI->>UIEvents: "apicoll.execute"
    UIEvents->>Variables: "Resolve {{variables}}"
    Variables-->>UIEvents: "Substituted values"
    UIEvents->>Network: "Execute HTTP request"
    Network->>HTTPTarget: "HTTP Request"
    HTTPTarget-->>Network: "HTTP Response"
    Network->>UIEvents: "network.response"
    UIEvents->>APICollUI: "Display response"
    APICollUI->>User: "Show result"
```

Sources: High-level architecture diagrams (Diagram 2, Diagram 4), [README.md:35-36]()

---

## Collections Structure

API Collection organizes requests into hierarchical collections, similar to Postman's folder structure. Each collection contains multiple requests with associated metadata.

### Data Model

Collections are stored in the Settings Manager's persistent storage (lowdb). The structure follows this pattern:

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Collection name |
| `id` | String | Unique collection identifier |
| `requests` | Array | Array of request objects |
| `variables` | Object | Collection-scoped variables (optional) |

Each request within a collection contains:

| Field | Type | Description |
|-------|------|-------------|
| `id` | String | Unique request identifier |
| `name` | String | Request display name |
| `method` | String | HTTP method (GET, POST, etc.) |
| `url` | String | Target URL (supports variable substitution) |
| `headers` | Object | Request headers |
| `body` | String | Request body content |
| `bodyType` | String | Content type (json, form, text) |

**Collection Storage Architecture**

```mermaid
graph TB
    SettingsMgr["Settings Manager<br/>lowdb"]
    APICollSettings["settings.apicollection<br/>collections array"]
    Collection1["Collection<br/>{name, id, requests}"]
    Collection2["Collection<br/>{name, id, requests}"]
    Request1["Request<br/>{method, url, headers, body}"]
    Request2["Request<br/>{method, url, headers, body}"]
    Request3["Request<br/>{method, url, headers, body}"]
    
    SettingsMgr --> APICollSettings
    APICollSettings --> Collection1
    APICollSettings --> Collection2
    Collection1 --> Request1
    Collection1 --> Request2
    Collection2 --> Request3
```

Sources: High-level architecture diagrams (Diagram 5), [README.md:112-114]()

---

## Request Management

### Creating Requests

Requests can be created in two ways:

1. **Manual creation** - Define request parameters directly in the UI
2. **Import from Network module** - Save intercepted requests from the Network UI to a collection

The manual creation flow allows specifying:
- HTTP method from standard verbs (GET, POST, PUT, PATCH, DELETE, etc.)
- URL with variable substitution support
- Headers as key-value pairs
- Body content with format selection (JSON, form-encoded, raw text)

### Editing Requests

The request editor provides a form-based interface for modifying request parameters. This editor is conceptually similar to the Request Editor used in the Network module (see [Request Editor](#4.3)), but operates on stored collection requests rather than live network traffic.

**Request Editor Components**

```mermaid
graph LR
    Editor["Request Editor"]
    Method["Method Selector<br/>GET/POST/PUT/etc"]
    URL["URL Input<br/>Variable support"]
    Headers["Headers Editor<br/>Key-Value pairs"]
    Body["Body Editor<br/>Format-aware"]
    Variables["Variable Substitution<br/>{{varName}}"]
    
    Editor --> Method
    Editor --> URL
    Editor --> Headers
    Editor --> Body
    
    URL -.uses.-> Variables
    Headers -.uses.-> Variables
    Body -.uses.-> Variables
```

Sources: [README.md:112-114](), [README.md:35-36]()

### Executing Requests

Request execution sends the configured HTTP request through the Network module's execution layer. This provides:

- **Variable resolution** - Substitutes `{{variableName}}` patterns with actual values
- **Response capture** - Full response including status, headers, and body
- **Error handling** - Network errors and timeouts
- **Response display** - Formatted output in the UI

The execution layer reuses the Network module's request infrastructure, ensuring consistency between intercepted and manually executed requests.

Sources: [README.md:112-114]()

---

## Variable Substitution

API Collection integrates with Wirebrowser's global variable system to enable parameterized requests. Variables defined in the Settings Manager can be referenced in:

- Request URLs
- Header values
- Request body content

**Variable Resolution Flow**

```mermaid
graph TB
    Request["Request Definition<br/>url: https://api.example.com/users/{{userId}}"]
    Variables["Global Variables<br/>settings.global.variables"]
    Resolver["Variable Resolver<br/>Utils.getVar"]
    Resolved["Resolved Request<br/>url: https://api.example.com/users/12345"]
    Executor["Network Executor"]
    
    Request --> Resolver
    Variables --> Resolver
    Resolver --> Resolved
    Resolved --> Executor
```

Variable substitution syntax:
- `{{variableName}}` - Replaced with the value of `variableName` from global variables
- Undefined variables remain as literal `{{variableName}}` strings
- Variables can be nested in URLs, headers, and JSON body content

For detailed information about the variable system, see [Variables and Utilities](#6.3) and [Variable Substitution System](#13.3).

Sources: [README.md:112-114](), High-level architecture diagrams (Diagram 6)

---

## Integration with Network Module

The API Collection and Network Interceptor modules are complementary but serve different purposes:

| Aspect | Network Interceptor | API Collection |
|--------|---------------------|----------------|
| **Purpose** | Capture and modify live traffic | Manual request testing |
| **Trigger** | Automatic (browser requests) | Manual (user-initiated) |
| **Scope** | All in-flight requests | Individual saved requests |
| **Modification** | Real-time interception | Pre-execution editing |
| **Persistence** | Transient (session-based) | Persistent (stored collections) |

### Importing from Network

The Network UI provides an "Add to Collection" action for intercepted requests. This workflow:

1. User selects an intercepted request in the Network UI
2. Clicks "Add to API Collection"
3. Request is converted to API Collection format
4. User selects target collection
5. Request is saved to the collection

This enables rapid capture of real API interactions for later testing and iteration.

**Import Workflow**

```mermaid
graph LR
    NetworkUI["Network UI<br/>Intercepted Request"]
    Convert["Request Converter"]
    SelectColl["Collection Selector"]
    APICollUI["API Collection UI"]
    Storage["Settings Manager"]
    
    NetworkUI -->|"Add to Collection"| Convert
    Convert --> SelectColl
    SelectColl --> APICollUI
    APICollUI --> Storage
```

Sources: [README.md:58-62](), [README.md:112-114]()

### Shared Request Model

Both modules use the same underlying Request model for representing HTTP requests. This ensures consistency when:
- Importing requests from Network to API Collection
- Executing collection requests through the Network module
- Displaying request details in the UI

For details on the Request model structure, see [Request and Response Models](#4.1).

Sources: High-level architecture diagrams (Diagram 4), [README.md:35-36]()

---

## Storage and Persistence

API Collection data is persisted through the Settings Manager, which uses lowdb for JSON-based storage. Collections are stored under the `settings.apicollection` namespace.

### Storage Location

Settings are stored in a JSON file managed by lowdb. The location follows Wirebrowser's data directory configuration (see [Global Browser Settings](#9.1)).

### Data Lifecycle

**Persistence Flow**

```mermaid
graph TB
    UI["API Collection UI<br/>User Actions"]
    Events["UI Events Bus"]
    SettingsMgr["Settings Manager"]
    LowDB["lowdb<br/>JSON Storage"]
    DiskFile["settings.json"]
    
    UI -->|"Create/Edit/Delete"| Events
    Events -->|"settings.update"| SettingsMgr
    SettingsMgr --> LowDB
    LowDB --> DiskFile
    
    DiskFile -.loads on startup.-> LowDB
    LowDB -.reads.-> SettingsMgr
    SettingsMgr -.initializes.-> UI
```

### Operations

Common storage operations include:

- **Create Collection** - Add new collection to `settings.apicollection.collections`
- **Update Collection** - Modify collection name, add/remove requests
- **Delete Collection** - Remove collection and all its requests
- **Add Request** - Append request to collection's `requests` array
- **Update Request** - Modify request parameters in place
- **Delete Request** - Remove request from collection's array

All modifications trigger a settings save operation through the Settings Manager, ensuring persistence across application restarts.

Sources: High-level architecture diagrams (Diagram 5), [README.md:112-114]()

---

## Use Cases

### API Development and Testing

API Collection supports iterative API development by:
- **Maintaining request libraries** for frequently accessed endpoints
- **Testing parameter variations** without modifying live traffic
- **Validating responses** against expected formats
- **Debugging authentication flows** with variable-substituted tokens

### Integration Testing

Collection-based organization enables:
- **Grouping related requests** (e.g., "User Management", "Authentication")
- **Executing request sequences** manually or via automation scripts
- **Comparing responses** across different environments using variables

### Documentation and Sharing

Collections serve as executable API documentation:
- **Capturing real request examples** from intercepted traffic
- **Demonstrating API usage patterns** with annotated requests
- **Sharing test cases** through exported collection files (if export feature available)

Sources: [README.md:112-114]()

---

## Settings Configuration

API Collection respects module-specific settings configured through the Settings UI (see [Settings UI](#9.3)). Relevant settings may include:

- **Default collection** - Auto-select collection for new requests
- **Variable scope** - Whether to use global or collection-local variables
- **Response formatting** - Pretty-print JSON responses
- **Timeout configuration** - Request timeout values

For comprehensive settings documentation, see [Module Settings](#9.2).

Sources: High-level architecture diagrams (Diagram 5)

---

## Integration with Automation

API Collection requests can be executed programmatically from automation scripts. The `Utils` object available in automation contexts (see [Variables and Utilities](#6.3)) provides access to:

- **Collection enumeration** - List available collections and requests
- **Request execution** - Trigger collection requests from scripts
- **Response handling** - Process responses in automation workflows

Example conceptual usage:
```javascript
// Automation script accessing API Collection
const response = await Utils.executeCollectionRequest("MyCollection", "GetUser");
console.log("User data:", response.body);
```

This enables complex testing workflows that combine browser automation with API testing.

Sources: [README.md:116-125](), High-level architecture diagrams (Diagram 6)

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/utils.js](src/app/utils.js)

</details>



## Purpose and Scope

The Tools module provides a collection of standalone utilities for common debugging and analysis tasks. These tools assist with data transformation operations frequently needed during security testing, API debugging, and reverse engineering workflows.

The Tools module focuses on lightweight, single-purpose utilities that operate independently of the browser state. For variable substitution and dynamic data injection, see [Variables and Utilities](#6.3). For HTTP request manipulation, see [Network Interceptor](#4).

**Sources:** [README.md:128-134]()

---

## Module Architecture

The Tools module integrates into Wirebrowser's React-based UI as a standalone panel accessible from the main application interface.

```mermaid
graph TB
    subgraph "Renderer Process"
        App["App.jsx<br/>Main UI Controller"]
        ToolsUI["ToolsUI<br/>Tools Module Component"]
        
        subgraph "Tool Components"
            StringTools["String Encoding/Decoding"]
            JWTTools["JWT Operations"]
        end
    end
    
    subgraph "Utilities"
        Utils["utils.js<br/>Helper Functions"]
    end
    
    App --> ToolsUI
    ToolsUI --> StringTools
    ToolsUI --> JWTTools
    
    StringTools --> Utils
    JWTTools --> Utils
    
    style ToolsUI fill:#f9f9f9
```

**Sources:** [README.md:128-134](), Architecture Diagram 1

---

## Available Tools

The Tools module provides two primary categories of utilities:

| Tool Category | Operations | Use Cases |
|--------------|------------|-----------|
| **String Encoding/Decoding** | Multiple encoding formats | Decode obfuscated data, prepare payloads, analyze encoded parameters |
| **JWT Operations** | Create, verify, decode JWTs | Token manipulation, authentication testing, session analysis |

**Sources:** [README.md:128-134]()

### String Encoding and Decoding

The string transformation tools support multiple encoding formats commonly encountered during debugging and security analysis:

**Common Formats:**
- Base64 encoding/decoding
- URL encoding/decoding (percent encoding)
- Hexadecimal encoding/decoding
- HTML entity encoding/decoding

These tools operate on string inputs and produce immediate transformations without requiring browser interaction or page state.

**Typical Workflows:**
1. Copy encoded data from intercepted requests (see [Network Interceptor](#4))
2. Decode using the appropriate format in Tools
3. Analyze or modify the decoded content
4. Re-encode for injection or replay

**Sources:** [README.md:128-134]()

### JWT (JSON Web Token) Operations

The JWT toolset provides three core operations for working with JSON Web Tokens:

```mermaid
graph LR
    subgraph "JWT Operations"
        Create["Create JWT<br/>Sign with secret"]
        Verify["Verify JWT<br/>Validate signature"]
        Decode["Decode JWT<br/>Extract payload"]
    end
    
    Input["Token or Claims"] --> Create
    Create --> Output["Signed JWT"]
    
    JWT["JWT String"] --> Verify
    Verify --> Status["Valid/Invalid"]
    
    JWT --> Decode
    Decode --> Claims["Header + Payload"]
    
    style Create fill:#f9f9f9
    style Verify fill:#f9f9f9
    style Decode fill:#f9f9f9
```

**Create JWT:**
- Define header and payload claims
- Specify signing algorithm (HS256, RS256, etc.)
- Provide secret or private key
- Generate signed token

**Verify JWT:**
- Input existing JWT string
- Provide verification key
- Validate signature and expiration
- Return validity status

**Decode JWT:**
- Parse JWT structure (header.payload.signature)
- Extract and display header claims
- Extract and display payload claims
- No signature verification performed (display-only)

**Common Use Cases:**
- Test authentication bypass by modifying token claims
- Analyze session tokens captured via network interception
- Generate test tokens for API endpoint testing (see [API Collection](#7))
- Verify token signatures during security assessments

**Sources:** [README.md:128-134]()

---

## Integration with Other Modules

The Tools module operates independently but complements other Wirebrowser features:

```mermaid
graph TB
    Network["Network Interceptor<br/>Captures encoded data"]
    Tools["Tools Module<br/>Transforms data"]
    API["API Collection<br/>Uses transformed data"]
    Automation["Automation Scripts<br/>Programmatic transforms"]
    
    Network -->|"Extract encoded<br/>headers/bodies"| Tools
    Tools -->|"Decoded/encoded<br/>data"| API
    Tools -.alternative.-> Automation
    
    Variables["Global Variables<br/>Store transformed values"]
    Tools -->|"Manual copy"| Variables
    Variables --> API
    Variables --> Automation
    
    style Tools fill:#f9f9f9
```

**Integration Points:**

| Source Module | Tools Usage | Target Module |
|--------------|-------------|---------------|
| Network Interceptor | Decode captured Authorization headers, cookies, or request bodies | API Collection or manual analysis |
| API Collection | Encode request bodies or headers before sending | Network Interceptor for execution |
| Automation | Alternative to manual encoding (scripts can use `Utils` functions) | Page scripts or Puppeteer scripts |

**Sources:** [README.md:128-134](), Architecture Diagram 2

---

## Comparison with Automation Utils

The Tools module provides **manual, UI-based** transformations, while the Automation module offers **programmatic** transformations:

| Aspect | Tools Module | Automation Utils |
|--------|-------------|------------------|
| Execution | Manual, single operations via UI | Automated, script-driven |
| Context | Stateless transformations | Can access browser state, pages, variables |
| Use Case | Quick encode/decode during analysis | Repeatable workflows, dynamic processing |
| API Access | No programmatic API | `Utils.getVar()`, HTTP helpers available |

For programmatic encoding/decoding within automation scripts, see [Variables and Utilities](#6.3). The `Utils` object provided to automation scripts includes helper functions that can perform similar transformations in code.

**Sources:** [README.md:128-134](), [src/app/utils.js:1-298]()

---

## Common Workflows

### Workflow 1: Decode and Modify API Token

```mermaid
sequenceDiagram
    participant User
    participant Network as Network Interceptor
    participant Tools as Tools Module
    participant API as API Collection
    
    User->>Network: "Intercept API request"
    Network->>User: "Display Authorization header"
    User->>Tools: "Paste JWT into Decode tool"
    Tools->>User: "Display claims: {userId: 123}"
    User->>Tools: "Create new JWT with userId: 456"
    Tools->>User: "Output modified token"
    User->>API: "Create request with new token"
    API->>Network: "Execute modified request"
```

**Steps:**
1. Capture request with JWT in [Network Interceptor](#4)
2. Copy JWT to Tools → Decode JWT
3. Analyze payload claims
4. Create new JWT with modified claims in Tools → Create JWT
5. Add modified token to [API Collection](#7) request
6. Execute request to test authorization bypass

**Sources:** [README.md:128-134]()

### Workflow 2: Decode Obfuscated Parameter

```mermaid
sequenceDiagram
    participant User
    participant Network as Network Interceptor
    participant Tools as Tools Module
    participant Analysis as Manual Analysis
    
    User->>Network: "View captured request"
    Network->>User: "Query param: ?data=SGVsbG8gV29ybGQ%3D"
    User->>Tools: "URL decode"
    Tools->>User: "SGVsbG8gV29ybGQ="
    User->>Tools: "Base64 decode"
    Tools->>User: "Hello World"
    User->>Analysis: "Analyze decoded content"
```

**Steps:**
1. Identify encoded parameter in [Network Interceptor](#4)
2. URL decode in Tools module
3. Recognize Base64 encoding
4. Base64 decode in Tools module
5. Analyze decoded plaintext

**Sources:** [README.md:128-134]()

---

## Technical Implementation Notes

The Tools module operates entirely in the **Renderer Process** (React UI) without requiring main process interactions for most operations. This architecture provides:

- **Immediate responsiveness:** No IPC overhead for transformations
- **Offline capability:** Encoding/decoding works without active browser session
- **Stateless design:** Each tool operation is independent

For JWT operations requiring cryptographic signing or verification, the module may use standard JavaScript crypto libraries available in the Electron renderer context.

**Sources:** Architecture Diagram 1, [src/app/utils.js:1-298]()

---

## Future Enhancements

Potential additions to the Tools module:

- **Hash Functions:** MD5, SHA-1, SHA-256 for integrity verification
- **Cryptography:** AES encryption/decryption for analyzing encrypted data
- **Text Utilities:** JSON formatting, XML parsing, regex testing
- **Timestamp Conversion:** Unix timestamp ↔ human-readable date
- **Character Encoding:** UTF-8, Latin-1, and other charset conversions

**Sources:** [README.md:128-134]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



This page documents the settings and configuration system in Wirebrowser, including the settings architecture, data structure, persistence model, and how settings are accessed and modified throughout the application. It provides an overview of how configuration flows from storage through the Settings Manager to various consumers.

For details on specific browser launch options and DevTools configuration, see [Global Browser Settings](#9.1). For module-specific configuration options, see [Module Settings](#9.2). For the graphical interface used to modify settings, see [Settings UI](#9.3).

---

## Purpose and Scope

The settings system in Wirebrowser controls:

- Browser launch configuration (data directory, cache, DevTools, proxy)
- Network interception rules (scope, block filters)
- Module visibility and behavior (Memory, Automation, API Collection)
- Global variables used for substitution in requests and scripts

Settings are hierarchical, persisted to disk, and accessible both from the UI and programmatically from within the codebase. Some settings require a browser restart to take effect, while others apply immediately.

---

## Settings Architecture

The settings system follows a centralized architecture where all configuration is managed by a Settings Manager and distributed to consumers throughout the application.

### Settings Flow Diagram

```mermaid
graph TB
    Defaults["defaults.js<br/>Default Configuration"]
    Storage["lowdb<br/>Persistent Storage"]
    Manager["Settings Manager"]
    GlobalSettings["Global Settings<br/>browser, variables"]
    ModuleSettings["Module Settings<br/>network, memory, automation"]
    
    UI["Settings Modal UI<br/>settings-modal.jsx"]
    UIEvents["UI Events Bus"]
    
    MainProcess["main.js<br/>Browser Launch"]
    NetworkMod["Network Module<br/>Interception Rules"]
    MemoryMod["Memory Module<br/>Help Visibility"]
    AutoMod["Automation Module<br/>Script Config"]
    
    Defaults --> Manager
    Storage --> Manager
    Manager --> GlobalSettings
    Manager --> ModuleSettings
    
    UI --> UIEvents
    UIEvents --> Manager
    Manager --> Storage
    
    GlobalSettings --> MainProcess
    GlobalSettings --> AutoMod
    ModuleSettings --> NetworkMod
    ModuleSettings --> MemoryMod
    ModuleSettings --> AutoMod
    
    Manager -.read.-> UI
```

**Sources:** [src/app/settings/defaults.js:1-60](), [src/gui/components/settings-modal.jsx:1-227]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `defaults.js` | Defines default configuration values | [src/app/settings/defaults.js:1-60]() |
| Settings Manager | Manages settings persistence and distribution | Referenced in architecture diagrams |
| lowdb | Provides persistent storage for settings | External dependency |
| Settings Modal UI | Graphical interface for configuration | [src/gui/components/settings-modal.jsx:163-225]() |
| UI Events Bus | Mediates settings updates between UI and backend | Core infrastructure |

---

## Settings Data Structure

Settings are organized hierarchically under a root `settings` object with two main branches: `global` and module-specific settings.

### Hierarchical Structure

```mermaid
graph TB
    Root["settings"]
    
    Global["global"]
    Network["network"]
    Memory["memory"]
    Automation["automation"]
    APICollection["apicollection"]
    
    Browser["browser<br/>openDevTools<br/>dataDir<br/>disableCache<br/>proxyServer"]
    Variables["variables<br/>{'{'}name: value{'}'}"]
    
    Interceptor["interceptor"]
    BlockFilters["blockFilters<br/>enabled<br/>reqType<br/>pageId<br/>actions<br/>urlFilter"]
    Scope["scope<br/>prefixes<br/>reqType"]
    
    MemHelp["visibleHelpTabs<br/>['search-snapshot',<br/>'live-objects',<br/>'origin-trace']"]
    
    AutoHelp["visibleHelpTabs<br/>['scripts',<br/>'pptrscripts']"]
    
    APIHelp["visibleHelpTabs<br/>['apicollection']"]
    
    Root --> Global
    Root --> Network
    Root --> Memory
    Root --> Automation
    Root --> APICollection
    
    Global --> Browser
    Global --> Variables
    
    Network --> Interceptor
    Interceptor --> BlockFilters
    Interceptor --> Scope
    
    Memory --> MemHelp
    Automation --> AutoHelp
    APICollection --> APIHelp
```

**Sources:** [src/app/settings/defaults.js:1-60]()

### Default Configuration Values

The complete default configuration is defined in [src/app/settings/defaults.js:1-60](). Key defaults include:

**Global Settings:**
- `openDevTools`: `false` - DevTools are closed by default
- `dataDir`: `""` - Empty string means ephemeral browser session
- `disableCache`: `true` - Cache disabled to prevent interception issues

**Network Settings:**
- Block filters enabled by default for `script`, `xhr`, `fetch` types
- Scope includes all request types: `image`, `script`, `xhr`, `stylesheet`, `media`, `font`, `texttrack`, `document`, `fetch`, `eventsource`, `websocket`, `manifest`, `other`

**Module Settings:**
- Each module has `visibleHelpTabs` controlling which help panels appear in the UI

---

## Settings Persistence and Lifecycle

### Storage Mechanism

Settings are persisted using `lowdb`, a lightweight JSON database. The Settings Manager handles:

1. **Initialization** - Loading settings from disk or falling back to defaults
2. **Updates** - Writing changes to disk when settings are modified
3. **Validation** - Ensuring settings conform to expected structure

### Update Flow

```mermaid
sequenceDiagram
    participant User
    participant SettingsUI as "Settings Modal UI"
    participant Form as "Ant Design Form"
    participant UIEvents as "UI Events Bus"
    participant Manager as "Settings Manager"
    participant Storage as "lowdb Storage"
    participant Consumers as "Module Consumers"
    
    User->>SettingsUI: Open settings modal
    SettingsUI->>Manager: Request current settings
    Manager->>SettingsUI: Return settings object
    SettingsUI->>Form: Populate form fields
    
    User->>Form: Modify settings
    User->>SettingsUI: Click "Save"
    
    SettingsUI->>SettingsUI: Validate form data
    
    alt Validation fails
        SettingsUI->>User: Show error notification
    else Validation succeeds
        SettingsUI->>UIEvents: Dispatch settings update
        UIEvents->>Manager: Update settings
        Manager->>Storage: Persist to disk
        Manager->>Consumers: Notify of changes
        SettingsUI->>User: Close modal
    end
```

**Sources:** [src/gui/components/settings-modal.jsx:184-195]()

### Runtime vs Restart-Required Settings

| Setting Type | Application Timing | Example |
|--------------|-------------------|---------|
| Runtime | Applied immediately | Variable definitions, block filters |
| Restart-Required | Require browser restart | `dataDir`, `proxyServer`, `disableCache` |

Browser-related settings that control Chromium launch parameters require a restart because they are passed to Puppeteer during browser initialization. The Settings UI displays a warning for restart-required settings and provides a "Save and Restart Browser" button [src/gui/components/settings-modal.jsx:115-118]().

---

## Accessing Settings in Code

### Settings Manager API

The Settings Manager (not directly visible in provided files but referenced in diagrams) provides methods for:

- **Reading settings**: Retrieve current configuration values
- **Updating settings**: Modify specific settings paths
- **Subscribing to changes**: React to settings updates

### Settings in React Components

React components access settings through the `useGlobal()` context hook [src/gui/components/settings-modal.jsx:4]():

```javascript
const { settings, updateSettings } = useGlobal();
```

The `updateSettings` function accepts a path and value:

```javascript
updateSettings("global.browser", form.getFieldsValue());
```

**Sources:** [src/gui/components/settings-modal.jsx:96-118]()

### Settings in Backend Modules

Backend modules receive settings through the Settings Manager. Each module queries the settings it needs:

- **Network Module**: Reads `settings.network.interceptor` for scope and block filters
- **Memory Module**: Reads `settings.memory.visibleHelpTabs` for UI configuration
- **Automation Module**: Reads `settings.automation` and `settings.global.variables`

---

## Global Variables

Global variables are user-defined key-value pairs stored in `settings.global.variables`. They serve two purposes:

1. **Template substitution** in network requests and headers (see [Variable Substitution System](#13.3))
2. **Programmatic access** in automation scripts via `Utils.getVar(name)`

### Variables Editor

The Variables Editor in the Settings Modal [src/gui/components/settings-modal.jsx:9-91]() provides a table-based interface for managing variables:

**Features:**
- Add/edit/delete variable entries
- Duplicate name validation
- Inline editing with Ant Design table component

**Variable Syntax:**
- Variables in templates: `{{variableName}}`
- Literal display (escaping): `{{=variableName}}`

### Variables Data Flow

```mermaid
graph LR
    User["User Input"]
    VarEditor["VariablesEditor<br/>Component"]
    TableRef["tableRef.current<br/>AG Grid Table"]
    SettingsModal["SettingsModal<br/>saveSettings()"]
    GlobalContext["useGlobal()<br/>updateSettings()"]
    SettingsManager["Settings Manager"]
    
    User --> VarEditor
    VarEditor --> TableRef
    TableRef --> SettingsModal
    SettingsModal --> GlobalContext
    GlobalContext --> SettingsManager
    
    SettingsManager -.read by.-> NetworkMod["Network Requests"]
    SettingsManager -.read by.-> AutoScripts["Automation Scripts<br/>Utils.getVar()"]
```

**Sources:** [src/gui/components/settings-modal.jsx:9-91]()

The Variables Editor uses an imperative handle pattern [src/gui/components/settings-modal.jsx:40-57]() to extract data from the table when saving. It validates that variable names are unique before returning the data.

---

## Browser Configuration

Browser settings control Chromium launch parameters and behavior. These are managed in the `settings.global.browser` object.

### Browser Settings Form

The `GeneralSettings` component [src/gui/components/settings-modal.jsx:94-161]() provides form fields for:

| Field | Type | Purpose |
|-------|------|---------|
| `openDevTools` | Boolean Switch | Opens DevTools on each browser window |
| `proxyServer` | Text Input | HTTP proxy server address (e.g., `localhost:8080`) |
| `dataDir` | File Path | Persistent data folder for browser session |
| `disableCache` | Boolean Switch | Disables browser cache (recommended for interception) |

**Cache Recommendation:**  
The UI includes a warning [src/gui/components/settings-modal.jsx:149-151]() recommending that cache be disabled because some intercepted requests may fail when caching is enabled.

### Browser Restart Flow

```mermaid
sequenceDiagram
    participant User
    participant Form as "Browser Settings Form"
    participant Context as "Global Context"
    participant UIEvents as "UI Events Bus"
    participant Main as "main.js"
    participant Browser as "Puppeteer Browser"
    
    User->>Form: Modify browser settings
    User->>Form: Click "Save and Restart"
    
    Form->>Context: updateSettings("global.browser", values)
    Form->>UIEvents: dispatchGlobalApiEvent("restartBrowser")
    
    UIEvents->>Main: Receive restart event
    Main->>Browser: Close current browser
    Main->>Browser: Launch with new settings
    
    Browser->>Main: Browser ready
    Main->>UIEvents: Notify UI
```

**Sources:** [src/gui/components/settings-modal.jsx:115-118]()

The restart flow updates settings first, then dispatches a `restartBrowser` event to the main process, which handles the browser lifecycle.

---

## Module-Specific Settings

Each functional module (Network, Memory, Automation, API Collection) has its own configuration namespace under the root `settings` object.

### Network Module Settings

Located at `settings.network.interceptor`, these control request interception behavior:

**Block Filters** (`blockFilters`):
- `enabled`: Boolean - Whether blocking is active
- `reqType`: Array - Request types to block (`script`, `xhr`, `fetch`, etc.)
- `pageId`: Array - Specific page IDs to target (empty = all pages)
- `actions`: Array - Actions to perform (e.g., `"block-requests"`)
- `urlFilter`: String - URL pattern filter

**Scope** (`scope`):
- `prefixes`: String - URL prefix filter for interception
- `reqType`: Array - Request types to intercept

See [Interception Rules](#4.2) for detailed usage.

### Memory Module Settings

Located at `settings.memory`:

**Visible Help Tabs** (`visibleHelpTabs`):
Array of strings controlling which help panels are shown:
- `"search-snapshot"` - Static heap snapshot help
- `"live-objects"` - Live object search help
- `"origin-trace"` - BDHS/Origin Trace help

### Automation Module Settings

Located at `settings.automation`:

**Visible Help Tabs** (`visibleHelpTabs`):
- `"scripts"` - Browser-side scripts help
- `"pptrscripts"` - Puppeteer scripts help

The Automation module also reads `settings.global.variables` for script variable substitution.

### API Collection Settings

Located at `settings.apicollection`:

**Visible Help Tabs** (`visibleHelpTabs`):
- `"apicollection"` - API collection help

---

## Settings Modal UI Architecture

The Settings Modal is implemented as a React component with tab-based navigation [src/gui/components/settings-modal.jsx:163-225]().

### Component Structure

```mermaid
graph TB
    SettingsModal["SettingsModal<br/>Main Container"]
    Tabs["Ant Design Tabs"]
    VarTab["Variables Tab"]
    BrowserTab["Browser Tab"]
    
    VarEditor["VariablesEditor<br/>Component"]
    VarTable["AG Grid Table<br/>Editable Cells"]
    VarActions["Add/Delete Actions"]
    
    GeneralSettings["GeneralSettings<br/>Component"]
    BrowserForm["Ant Design Form"]
    FormItems["Form.Item<br/>Components"]
    RestartBtn["Save & Restart Button"]
    
    SettingsModal --> Tabs
    Tabs --> VarTab
    Tabs --> BrowserTab
    
    VarTab --> VarEditor
    VarEditor --> VarTable
    VarEditor --> VarActions
    
    BrowserTab --> GeneralSettings
    GeneralSettings --> BrowserForm
    BrowserForm --> FormItems
    BrowserForm --> RestartBtn
```

**Sources:** [src/gui/components/settings-modal.jsx:163-225]()

### Tab Items Configuration

The modal defines tab items [src/gui/components/settings-modal.jsx:169-182]() with:

- `key`: Unique identifier
- `label`: Display name
- `forceRender`: `true` to maintain state when switching tabs
- `children`: React component for tab content

### Validation and Error Handling

The Variables Editor implements validation to prevent duplicate variable names [src/gui/components/settings-modal.jsx:44-51](). When a duplicate is detected, it shows an error notification and returns `null` to prevent saving.

---

## Settings and Browser Page Management

The Pages Manager tracks browser pages and their associated metadata. While not directly part of settings, it's affected by browser configuration settings.

### Pages Manager Structure

The Pages Manager [src/app/pages-manager.js:1-56]() maintains a Map of page objects:

```javascript
{
  targetId,    // Chromium target ID
  page,        // Puppeteer Page object
  pageId,      // Wirebrowser internal page ID
  debugger     // Debugger instance
}
```

When browser settings change and a restart occurs, the Pages Manager must be flushed and repopulated. The `resetPages` method [src/app/pages-manager.js:47-53]() re-establishes page references after a browser restart.

---

## Configuration Best Practices

### Recommended Settings for Development

1. **Disable Cache**: Keep `disableCache: true` to ensure interception works reliably
2. **Persistent Data Directory**: Use a fixed `dataDir` to maintain session state between restarts
3. **Proxy Configuration**: Configure `proxyServer` when routing traffic through other tools

### Recommended Settings for Testing

1. **Enable DevTools**: Set `openDevTools: true` for debugging during test development
2. **Minimal Block Filters**: Start with block filters disabled, then add as needed
3. **Wide Scope**: Use broad request type scope initially, then narrow for performance

### Variable Naming Conventions

- Use descriptive names: `apiToken` not `t1`
- Prefix related variables: `user_id`, `user_name`, `user_email`
- Avoid special characters that might conflict with template syntax

**Sources:** [README.md:79-106](), [src/app/settings/defaults.js:1-60](), [src/gui/components/settings-modal.jsx:1-227](), [src/app/pages-manager.js:1-56]()

---

# Page: Global Browser Settings

# Global Browser Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/main.js](src/app/main.js)
- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



## Purpose and Scope

This document covers the global browser settings in Wirebrowser that control how the Chromium browser instance is launched and configured. These settings include DevTools visibility, proxy configuration, data persistence, and cache behavior.

For module-specific configuration options (Network, Memory, Automation), see [Module Settings](#9.2). For the graphical interface used to modify these settings, see [Settings UI](#9.3).

## Overview

Global browser settings are managed through the Settings Manager and applied when Puppeteer launches the Chromium browser. These settings are persistent across application sessions and require a browser restart to take effect. They control fundamental browser behavior that affects all modules and pages.

**Sources:** [src/app/main.js:28-85](), [src/app/settings/defaults.js:50-56]()

## Settings Architecture

The following diagram shows how browser settings flow from their default definitions through the Settings Manager to the browser launch process:

```mermaid
graph TB
    Defaults["defaults.js<br/>settings.global.browser"]
    SettingsMgr["SettingsManager<br/>(settings-manager.js)"]
    UIModal["SettingsModal<br/>GeneralSettings Component"]
    Storage["lowdb<br/>Persistent Storage"]
    MainJS["main.js<br/>newBrowser()"]
    Puppeteer["puppeteer.launch()"]
    Browser["Chromium Browser"]
    
    Defaults --> SettingsMgr
    SettingsMgr --> UIModal
    UIModal --> SettingsMgr
    SettingsMgr <--> Storage
    SettingsMgr --> MainJS
    MainJS --> Puppeteer
    Puppeteer --> Browser
    
    UIModal -.restart trigger.-> MainJS
    
    subgraph "Configuration"
        Defaults
        SettingsMgr
        Storage
    end
    
    subgraph "User Interface"
        UIModal
    end
    
    subgraph "Browser Launch"
        MainJS
        Puppeteer
        Browser
    end
```

**Sources:** [src/app/main.js:28-85](), [src/app/settings/defaults.js:1-58](), [src/gui/components/settings-modal.jsx:94-161]()

## Available Settings

The following table lists all global browser settings:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `openDevTools` | Boolean | `false` | Automatically opens Chrome DevTools for each browser tab |
| `proxyServer` | String | `""` | HTTP proxy server address (e.g., `localhost:8080`) |
| `dataDir` | String | `""` | Path to persistent user data directory for browser profile storage |
| `disableCache` | Boolean | `true` | Disables browser HTTP cache to prevent interference with request interception |

**Sources:** [src/app/settings/defaults.js:50-56](), [src/gui/components/settings-modal.jsx:122-152]()

### DevTools Auto-Open

When `openDevTools` is enabled, Chromium launches with the `--auto-open-devtools-for-tabs` flag, causing DevTools to open automatically for every new page.

**Implementation:**
```
if (settingsManager.settings?.global?.browser?.openDevTools) {
  chromeArgs.push(`--auto-open-devtools-for-tabs`);
}
```

**Sources:** [src/app/main.js:56-58]()

### Proxy Server

The `proxyServer` setting configures Chromium to route all HTTP/HTTPS traffic through the specified proxy. The format should be `host:port` (e.g., `localhost:8080` or `192.168.1.100:3128`).

**Implementation:**
```
if (settingsManager.settings?.global?.browser?.proxyServer) {
  chromeArgs.push(`--proxy-server=${settingsManager.settings.global.browser.proxyServer}`);
}
```

**Sources:** [src/app/main.js:60-62]()

### Data Directory

The `dataDir` setting specifies a persistent user data directory for Chromium. When set, the browser maintains:
- Cookies
- Local storage
- IndexedDB
- Browser history
- Extensions state
- Other profile data

When empty (default), Puppeteer creates a temporary directory that is deleted when the browser closes.

**Implementation:**
```
userDataDir: settingsManager.settings?.global?.browser?.dataDir || undefined
```

**Sources:** [src/app/main.js:72]()

### Cache Disabling

The `disableCache` setting is enabled by default and adds the `--disable-http-cache` flag to prevent Chromium from using cached responses. This is recommended for request interception scenarios where cached responses can bypass the Network Interceptor.

**Implementation:**
```
if (settingsManager.settings?.global?.browser?.disableCache) {
  chromeArgs.push('--disable-http-cache');
}
```

**Note:** The Settings UI displays a warning that "some intercepted requests may fail when the cache is enabled."

**Sources:** [src/app/main.js:64-66](), [src/gui/components/settings-modal.jsx:149-151]()

## Browser Launch Configuration

The `newBrowser` function in `main.js` orchestrates the Chromium launch process, combining user-configurable settings with hardcoded security and performance arguments.

```mermaid
graph TB
    newBrowser["newBrowser(settingsManager)"]
    BuildArgs["Build chromeArgs Array"]
    HardcodedArgs["Add Hardcoded Arguments"]
    SettingsArgs["Add Settings-Based Arguments"]
    Launch["puppeteer.launch()"]
    InitBrowser["initBrowser()"]
    
    newBrowser --> BuildArgs
    BuildArgs --> HardcodedArgs
    HardcodedArgs --> SettingsArgs
    SettingsArgs --> Launch
    Launch --> InitBrowser
    
    HardcodedArgs -.includes.-> Security["Security Flags<br/>--disable-web-security<br/>--ignore-certificate-errors"]
    HardcodedArgs -.includes.-> Performance["Performance Flags<br/>--disable-background-timer-throttling<br/>--disable-hang-monitor"]
    HardcodedArgs -.includes.-> Extension["Extension Loading<br/>--load-extension<br/>--silent-debugger-extension-api"]
    
    SettingsArgs -.conditional.-> DevTools["--auto-open-devtools-for-tabs"]
    SettingsArgs -.conditional.-> Proxy["--proxy-server=host:port"]
    SettingsArgs -.conditional.-> Cache["--disable-http-cache"]
```

**Sources:** [src/app/main.js:28-85]()

## Hardcoded Chromium Arguments

In addition to user-configurable settings, Wirebrowser launches Chromium with a set of hardcoded arguments to ensure proper operation:

### Security-Related Arguments
| Argument | Purpose |
|----------|---------|
| `--disable-web-security` | Disables same-origin policy for cross-origin testing |
| `--ignore-certificate-errors` | Allows connections to sites with invalid SSL certificates |
| `--ignore-certificate-errors-spki-list` | Ignores certificate pinning failures |
| `--ssl-version-max=tls1.3` | Sets maximum TLS version |
| `--ssl-version-min=tls1` | Sets minimum TLS version |
| `--allow-running-insecure-content` | Permits mixed content (HTTP on HTTPS pages) |

### CORS and Isolation Arguments
| Argument | Purpose |
|----------|---------|
| `--disable-features=OutOfBlinkCors,IsolateOrigins,SitePerProcess` | Disables CORS enforcement and site isolation |
| `--proxy-bypass-list=<-loopback>` | Bypasses proxy for loopback addresses |

### Performance and Background Execution
| Argument | Purpose |
|----------|---------|
| `--disable-background-timer-throttling` | Prevents throttling of background timers |
| `--disable-background-networking` | Disables background network requests |
| `--disable-backgrounding` | Prevents backgrounding of pages |
| `--disable-hang-monitor` | Disables hang detection |
| `--disable-renderer-backgrounding` | Prevents renderer process backgrounding |
| `--disable-backgrounding-occluded-windows` | Prevents backgrounding of occluded windows |
| `--disable-features=CalculateNativeWinOcclusion` | Disables window occlusion calculations |

### Extension and DevTools
| Argument | Purpose |
|----------|---------|
| `--disable-extensions-except={extpath}` | Disables all extensions except Wirebrowser's |
| `--load-extension={extpath}` | Loads the Wirebrowser Chrome extension |
| `--silent-debugger-extension-api` | Suppresses debugger extension warnings |

### Other Arguments
| Argument | Purpose |
|----------|---------|
| `--no-sandbox` | Disables Chromium sandbox (required for some environments) |
| `--disable-setuid-sandbox` | Disables setuid sandbox |
| `--disable-gpu` | Disables GPU hardware acceleration |
| `--mute-audio` | Mutes all audio output |
| `--disable-http2` | Disables HTTP/2 protocol |

**Sources:** [src/app/main.js:30-54]()

## Settings Modification Flow

The following diagram illustrates the process of modifying browser settings and applying them:

```mermaid
sequenceDiagram
    participant User
    participant SettingsModal as "SettingsModal<br/>(GeneralSettings)"
    participant UIEvents as "UIEvents Bus"
    participant SettingsMgr as "SettingsManager"
    participant Storage as "lowdb Storage"
    participant MainJS as "main.js"
    participant Browser as "Chromium Browser"
    
    User->>SettingsModal: Opens settings modal
    SettingsModal->>SettingsMgr: Loads current settings
    SettingsMgr-->>SettingsModal: Returns settings.global.browser
    
    User->>SettingsModal: Modifies settings
    User->>SettingsModal: Clicks "Save and Restart Browser"
    
    SettingsModal->>SettingsMgr: updateSettings("global.browser", newValues)
    SettingsMgr->>Storage: Persist new settings
    SettingsModal->>UIEvents: dispatch("restartBrowser")
    
    UIEvents->>MainJS: on("restartBrowser")
    MainJS->>Browser: browser.close()
    Browser-->>MainJS: disconnected event
    MainJS->>MainJS: newBrowser(settingsManager)
    MainJS->>Browser: Launch with new settings
```

**Sources:** [src/gui/components/settings-modal.jsx:115-118](), [src/app/main.js:231-233]()

## Configuration Storage

Browser settings are stored in the following locations:

### Default Settings
Default values are defined in `defaults.js` and loaded when the Settings Manager initializes:

```javascript
settings: {
  global: {
    browser: {
      openDevTools: false,
      dataDir: "",
      disableCache: true
    }
  }
}
```

**Sources:** [src/app/settings/defaults.js:50-56]()

### Persistent Storage
User-modified settings are persisted using `lowdb` (a lightweight JSON database). The Settings Manager handles reading from and writing to this storage automatically.

**Sources:** [src/app/settings/settings-manager.js]()

## Browser Restart Requirement

All global browser settings require a browser restart to take effect because they are applied during the Puppeteer launch process. The Settings UI displays a warning: **"These settings need a browser restart"**.

The restart process:
1. User clicks "Save and Restart Browser" button
2. Settings are updated and persisted
3. `restartBrowser` event is dispatched
4. `main.js` closes the current browser instance
5. The `disconnected` event triggers automatic browser relaunch
6. New browser instance launches with updated settings

**Sources:** [src/gui/components/settings-modal.jsx:155-157](), [src/app/main.js:203-216](), [src/app/main.js:231-233]()

## Browser Reconnection

When the browser disconnects (either from a manual restart or unexpected crash), Wirebrowser attempts to reconnect:

```mermaid
graph TB
    Disconnect["Browser Disconnects"]
    Check["Check relaunchBrowser flag"]
    TryReconnect["Try puppeteer.connect()"]
    ReconnectSuccess["Reconnection Success"]
    ReconnectFail["Reconnection Failed"]
    ResetPages["Reset Pages Manager"]
    InitBrowser["Re-initialize Browser"]
    NewBrowser["Launch New Browser"]
    
    Disconnect --> Check
    Check -->|true| TryReconnect
    Check -->|false| Exit["Do Nothing"]
    TryReconnect -->|success| ReconnectSuccess
    TryReconnect -->|fail| ReconnectFail
    ReconnectSuccess --> ResetPages
    ResetPages --> InitBrowser
    ReconnectFail --> NewBrowser
    NewBrowser --> InitBrowser
```

This reconnection mechanism preserves the same WebSocket endpoint when possible, maintaining continuity for modules that have active CDP sessions.

**Sources:** [src/app/main.js:203-216]()

## Platform-Specific Considerations

### ARM Linux
On ARM Linux platforms, Puppeteer does not bundle Chromium. The error handling in `newBrowser` provides guidance:

```
If you are on ARM Linux, Puppeteer doesn't provide a bundled Chromium.
Install a compatible version of Chromium manually (e.g. `sudo apt install chromium-browser`), then set:
  export PUPPETEER_EXECUTABLE_PATH=$(which chromium-browser)
```

Users must install Chromium manually and set the `PUPPETEER_EXECUTABLE_PATH` environment variable before launching Wirebrowser.

**Sources:** [src/app/main.js:76-80]()

---

# Page: Module Settings

# Module Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



This document details the per-module configuration options available in Wirebrowser. Each functional module (Network, Memory, Automation, and API Collection) has its own configuration namespace that controls module-specific behavior.

For browser-level configuration such as data directory, cache settings, and DevTools options, see [Global Browser Settings](#9.1). For the GUI interface used to modify these settings, see [Settings UI](#9.3).

## Overview

Module settings are stored in a hierarchical structure under `settings.<module>` and are persisted using `lowdb`. Each module defines its own configuration schema with default values specified in [src/app/settings/defaults.js]().

The settings system distinguishes between:
- **Global settings** (`settings.global`) - Browser configuration and variables
- **Module settings** (`settings.network`, `settings.memory`, `settings.automation`, `settings.apicollection`) - Module-specific behavior

**Settings Structure**

```mermaid
graph TB
    Settings["settings object"]
    
    Network["settings.network"]
    Memory["settings.memory"]
    Automation["settings.automation"]
    APICol["settings.apicollection"]
    Global["settings.global"]
    
    Interceptor["interceptor"]
    BlockFilters["blockFilters"]
    Scope["scope"]
    
    MemoryHelp["visibleHelpTabs"]
    AutoHelp["visibleHelpTabs"]
    APIHelp["visibleHelpTabs"]
    
    Settings --> Network
    Settings --> Memory
    Settings --> Automation
    Settings --> APICol
    Settings --> Global
    
    Network --> Interceptor
    Interceptor --> BlockFilters
    Interceptor --> Scope
    
    Memory --> MemoryHelp
    Automation --> AutoHelp
    APICol --> APIHelp
    
    BlockFilters -.contains.-> BE["enabled"]
    BlockFilters -.contains.-> BRT["reqType[]"]
    BlockFilters -.contains.-> BPG["pageId[]"]
    BlockFilters -.contains.-> BA["actions[]"]
    BlockFilters -.contains.-> BUF["urlFilter"]
    
    Scope -.contains.-> SP["prefixes"]
    Scope -.contains.-> SRT["reqType[]"]
```

**Sources:** [src/app/settings/defaults.js:1-59]()

## Network Module Settings

The Network module settings control request/response interception behavior, including scope filters and blocking rules.

### Settings Namespace

Network settings are stored under `settings.network.interceptor` and consist of two primary configuration objects:

| Setting Path | Type | Purpose |
|-------------|------|---------|
| `network.interceptor.blockFilters` | Object | Controls request blocking behavior |
| `network.interceptor.scope` | Object | Defines which requests are intercepted |

### Block Filters Configuration

The `blockFilters` object controls automatic request blocking based on URL patterns and request types.

**Schema:**

```javascript
blockFilters: {
  enabled: boolean,        // Master toggle for blocking
  reqType: string[],       // Resource types to block
  pageId: number[],        // Page IDs to apply blocking to
  actions: string[],       // Block actions (typically ["block-requests"])
  urlFilter: string        // URL pattern for matching
}
```

**Default Values** ([src/app/settings/defaults.js:4-11]()):

```javascript
blockFilters: {
  enabled: true,
  reqType: ["script", "xhr", "fetch"],
  pageId: [],
  actions: ["block-requests"],
  urlFilter: ""
}
```

**Field Descriptions:**

- `enabled` - When `true`, the block filter system is active
- `reqType` - Array of resource types to block (see Resource Types table below)
- `pageId` - Array of page IDs to apply blocking to; empty array means all pages
- `actions` - Currently supports `["block-requests"]` to abort matching requests
- `urlFilter` - String pattern for URL matching; empty string matches nothing

### Scope Configuration

The `scope` object defines which requests are intercepted and visible in the Network module UI.

**Schema:**

```javascript
scope: {
  prefixes: string,        // URL prefix filter (newline-separated)
  reqType: string[]        // Resource types to intercept
}
```

**Default Values** ([src/app/settings/defaults.js:12-29]()):

```javascript
scope: {
  prefixes: "",
  reqType: [
    "image", "script", "xhr", "stylesheet", 
    "media", "font", "texttrack", "document",
    "fetch", "eventsource", "websocket", 
    "manifest", "other"
  ]
}
```

**Field Descriptions:**

- `prefixes` - Newline-separated list of URL prefixes; only requests matching these prefixes are intercepted. Empty string intercepts all requests.
- `reqType` - Array of resource types to intercept; controls visibility in Network UI

### Resource Types

Both `blockFilters` and `scope` use the same set of resource type identifiers corresponding to Chromium's resource types:

| Type | Description |
|------|-------------|
| `document` | HTML documents |
| `stylesheet` | CSS files |
| `image` | Image resources |
| `media` | Video/audio |
| `font` | Font files |
| `script` | JavaScript files |
| `texttrack` | WebVTT subtitle tracks |
| `xhr` | XMLHttpRequest |
| `fetch` | Fetch API requests |
| `eventsource` | Server-Sent Events |
| `websocket` | WebSocket connections |
| `manifest` | Web app manifests |
| `other` | Other resource types |

**Network Settings Data Flow**

```mermaid
sequenceDiagram
    participant Defaults as "defaults.js"
    participant SM as "Settings Manager"
    participant NM as "Network Module"
    participant Int as "Request Interceptor"
    participant CDP as "CDP Session"
    
    Defaults->>SM: "Load default values"
    Note over SM: "settings.network.interceptor"
    
    SM->>NM: "Provide configuration"
    NM->>Int: "Initialize with settings"
    
    Int->>CDP: "Attach to CDP"
    Note over Int,CDP: "Apply scope and blockFilters"
    
    CDP-->>Int: "Request intercepted"
    Int->>Int: "Check scope.prefixes"
    Int->>Int: "Check scope.reqType"
    
    alt "In scope"
        Int->>Int: "Check blockFilters.enabled"
        alt "Blocking enabled"
            Int->>Int: "Match urlFilter pattern"
            Int->>Int: "Check reqType in blockFilters.reqType"
            alt "Matches block rules"
                Int->>CDP: "Block request (abort)"
            else "No match"
                Int->>CDP: "Allow request"
            end
        else "Blocking disabled"
            Int->>CDP: "Allow request"
        end
    else "Out of scope"
        Int->>CDP: "Pass through"
    end
```

**Sources:** [src/app/settings/defaults.js:3-30]()

## Memory Module Settings

The Memory module has minimal configuration, primarily controlling UI visibility.

### Settings Namespace

Memory settings are stored under `settings.memory`.

**Schema:**

```javascript
memory: {
  visibleHelpTabs: string[]
}
```

**Default Values** ([src/app/settings/defaults.js:32-38]()):

```javascript
memory: {
  visibleHelpTabs: [
    "search-snapshot",
    "live-objects",
    "origin-trace"
  ]
}
```

### Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `visibleHelpTabs` | `string[]` | Controls which help/info tabs are visible in the Memory UI |

**Tab Identifiers:**
- `"search-snapshot"` - Static heap snapshot search help
- `"live-objects"` - Live object search help
- `"origin-trace"` - BDHS/Origin Trace help

This setting allows customization of which memory analysis modes display help content, useful for hiding documentation for unused features.

**Sources:** [src/app/settings/defaults.js:32-38]()

## Automation Module Settings

The Automation module configuration controls UI help visibility.

### Settings Namespace

Automation settings are stored under `settings.automation`.

**Schema:**

```javascript
automation: {
  visibleHelpTabs: string[]
}
```

**Default Values** ([src/app/settings/defaults.js:39-44]()):

```javascript
automation: {
  visibleHelpTabs: [
    "scripts",
    "pptrscripts"
  ]
}
```

### Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `visibleHelpTabs` | `string[]` | Controls which help/info tabs are visible in the Automation UI |

**Tab Identifiers:**
- `"scripts"` - Browser-side script help
- `"pptrscripts"` - Puppeteer/Node-side script help

**Sources:** [src/app/settings/defaults.js:39-44]()

## API Collection Module Settings

The API Collection module has a single configuration option for UI help visibility.

### Settings Namespace

API Collection settings are stored under `settings.apicollection`.

**Schema:**

```javascript
apicollection: {
  visibleHelpTabs: string[]
}
```

**Default Values** ([src/app/settings/defaults.js:45-49]()):

```javascript
apicollection: {
  visibleHelpTabs: [
    "apicollection"
  ]
}
```

### Configuration Fields

| Field | Type | Purpose |
|-------|------|---------|
| `visibleHelpTabs` | `string[]` | Controls which help/info tabs are visible in the API Collection UI |

**Tab Identifiers:**
- `"apicollection"` - API Collection feature help

**Sources:** [src/app/settings/defaults.js:45-49]()

## Settings Defaults Structure

The complete default settings object is defined in [src/app/settings/defaults.js]() and exported as the `def` object.

**Complete Default Settings Tree:**

```mermaid
graph TB
    Root["def.settings"]
    
    Network["network"]
    Memory["memory"]
    Automation["automation"]
    APICol["apicollection"]
    Global["global"]
    
    Root --> Network
    Root --> Memory
    Root --> Automation
    Root --> APICol
    Root --> Global
    
    Interceptor["interceptor"]
    Network --> Interceptor
    
    BlockFilters["blockFilters"]
    Scope["scope"]
    Interceptor --> BlockFilters
    Interceptor --> Scope
    
    BF_Enabled["enabled: true"]
    BF_ReqType["reqType: ['script','xhr','fetch']"]
    BF_PageId["pageId: []"]
    BF_Actions["actions: ['block-requests']"]
    BF_UrlFilter["urlFilter: ''"]
    
    BlockFilters --> BF_Enabled
    BlockFilters --> BF_ReqType
    BlockFilters --> BF_PageId
    BlockFilters --> BF_Actions
    BlockFilters --> BF_UrlFilter
    
    S_Prefixes["prefixes: ''"]
    S_ReqType["reqType: [13 types]"]
    
    Scope --> S_Prefixes
    Scope --> S_ReqType
    
    Memory --> M_Help["visibleHelpTabs: 3 tabs"]
    Automation --> A_Help["visibleHelpTabs: 2 tabs"]
    APICol --> AC_Help["visibleHelpTabs: 1 tab"]
    
    Global --> G_Browser["browser: {...}"]
```

**Sources:** [src/app/settings/defaults.js:1-59]()

## Settings Access Patterns

Module settings are accessed through the Settings Manager and consumed by their respective modules at initialization and runtime.

**Typical Usage Pattern:**

```mermaid
sequenceDiagram
    participant Module as "Functional Module"
    participant SM as "Settings Manager"
    participant Store as "lowdb Storage"
    participant UI as "UI Events Bus"
    
    Module->>SM: "Request settings.network"
    SM->>Store: "Load from storage"
    Store-->>SM: "Return settings object"
    SM-->>Module: "Return settings.network"
    
    Note over Module: "Use settings to configure behavior"
    
    UI->>SM: "updateSettings(path, value)"
    SM->>Store: "Persist update"
    SM->>UI: "Dispatch settings.updated event"
    UI->>Module: "Notify of settings change"
    Module->>SM: "Fetch updated settings"
```

**Settings Read Operations:**

Modules typically read settings during:
1. **Initialization** - Loading configuration on startup
2. **Hot reload** - Responding to settings updates from UI Events Bus
3. **Runtime queries** - Checking configuration during operation

**Settings Write Operations:**

Settings are modified through:
1. **Settings Manager API** - `updateSettings(path, value)` method
2. **UI Events Bus** - Settings changes dispatched to main process
3. **Settings Modal** - User modifications through GUI (see [Settings UI](#9.3))

**Sources:** [src/app/settings/defaults.js:1-59](), [src/gui/components/settings-modal.jsx:1-225]()

## Module Settings vs Global Settings

The settings system separates concerns between module-specific and global configuration:

| Category | Scope | Examples | Affects |
|----------|-------|----------|---------|
| **Module Settings** | Per-module behavior | `network.interceptor`, `memory.visibleHelpTabs` | Individual module functionality |
| **Global Settings** | Application-wide | `global.browser`, `global.variables` | Browser instance, all modules |

**Key Differences:**

1. **Module settings** configure feature-specific behavior and typically do not require browser restart
2. **Global settings** (documented in [Global Browser Settings](#9.1)) affect browser launch parameters and require restart to apply
3. **Variables** (under `global.variables`) are accessible across all modules through `Utils.getVar()`

**Sources:** [src/app/settings/defaults.js:50-56](), [src/gui/components/settings-modal.jsx:94-161]()

---

# Page: Settings UI

# Settings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/gui/components/file-list.jsx](src/gui/components/file-list.jsx)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



The Settings UI provides a graphical interface for configuring Wirebrowser's global settings through a modal dialog. It exposes two primary configuration areas: global variables for template substitution and browser launch parameters. For information about the underlying settings storage and management system, see [State Management](#3.3) and [Settings and Configuration](#9). For module-specific settings (Network, Memory, Automation), see [Module Settings](#9.2).

## Overview

The Settings UI is implemented as a React modal component (`SettingsModal`) that renders a tabbed interface using Ant Design components. It provides direct manipulation of settings that affect the entire application, with immediate validation and feedback. Changes to browser settings require a browser restart, while variable changes take effect immediately.

The modal operates in a non-blocking mode with keyboard and mask interactions disabled to prevent accidental closure during editing. It maintains local state for in-progress edits and only commits changes when the user explicitly saves.

**Sources:** [src/gui/components/settings-modal.jsx:163-225]()

## Modal Structure

```mermaid
graph TB
    SettingsModal["SettingsModal<br/>(Modal Container)"]
    TabsContainer["Tabs Container<br/>(Ant Design Tabs)"]
    VarTab["Variables Tab"]
    BrowserTab["Browser Tab"]
    
    VarEditor["VariablesEditor<br/>Component"]
    VarTable["AG Grid Table<br/>(editable)"]
    VarActions["Add/Delete Actions"]
    
    BrowserForm["GeneralSettings<br/>Component"]
    FormItems["Form Items<br/>(Ant Design Form)"]
    RestartBtn["Save & Restart Button"]
    
    Footer["Modal Footer"]
    SaveBtn["Save Button"]
    CancelBtn["Cancel Button"]
    
    SettingsModal --> TabsContainer
    TabsContainer --> VarTab
    TabsContainer --> BrowserTab
    SettingsModal --> Footer
    
    VarTab --> VarEditor
    VarEditor --> VarTable
    VarEditor --> VarActions
    
    BrowserTab --> BrowserForm
    BrowserForm --> FormItems
    BrowserForm --> RestartBtn
    
    Footer --> SaveBtn
    Footer --> CancelBtn
    
    style SettingsModal fill:#f9f9f9
    style VarEditor fill:#f0f0f0
    style BrowserForm fill:#f0f0f0
```

**Modal Configuration**

The Settings Modal is configured with specific layout properties to provide a full-screen editing experience:

| Property | Value | Purpose |
|----------|-------|---------|
| `open` | boolean | Controls modal visibility |
| `width` | `"90vw"` | Nearly full-width display |
| `style.top` | `20` | 20px from viewport top |
| `style.height` | `"90vh"` | 90% of viewport height |
| `keyboard` | `false` | Prevents ESC key from closing |
| `maskClosable` | `false` | Prevents click-outside from closing |
| `destroyOnHidden` | `true` | Resets state when closed |

**Sources:** [src/gui/components/settings-modal.jsx:198-213]()

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant SettingsModal
    participant VarEditor
    participant GeneralSettings
    participant GlobalContext
    participant SettingsManager
    participant Browser
    
    User->>SettingsModal: "Open Settings"
    SettingsModal->>GlobalContext: "useGlobal()"
    GlobalContext-->>SettingsModal: "settings object"
    
    SettingsModal->>VarEditor: "Load settings.global.variables"
    SettingsModal->>GeneralSettings: "Load settings.global.browser"
    
    VarEditor->>VarEditor: "Populate AG Grid table"
    GeneralSettings->>GeneralSettings: "form.setFieldsValue()"
    
    User->>VarEditor: "Edit variables"
    User->>GeneralSettings: "Modify browser settings"
    
    User->>SettingsModal: "Click Save"
    SettingsModal->>VarEditor: "varEditorRef.current.get()"
    VarEditor-->>SettingsModal: "variables object"
    SettingsModal->>GeneralSettings: "generalSettingsRef.current.get()"
    GeneralSettings-->>SettingsModal: "browser settings"
    
    SettingsModal->>GlobalContext: "updateSettings('global', newSettings)"
    GlobalContext->>SettingsManager: "Persist to lowdb"
    SettingsModal->>SettingsModal: "onClose()"
    
    Note over GeneralSettings,Browser: "Browser settings require restart"
    User->>GeneralSettings: "Click Save & Restart"
    GeneralSettings->>GlobalContext: "updateSettings('global.browser', ...)"
    GeneralSettings->>Browser: "dispatchGlobalApiEvent('restartBrowser')"
```

**Sources:** [src/gui/components/settings-modal.jsx:184-195]()

## Variables Tab

The Variables tab provides an editable table for managing global template variables. Variables are key-value pairs that can be referenced in network requests, automation scripts, and other contexts throughout the application.

### Variables Editor Component

The `VariablesEditor` component uses an imperative handle pattern to expose a `get()` method for retrieving edited data:

```mermaid
graph LR
    VarEditor["VariablesEditor"]
    TableRef["tableRef<br/>(useRef)"]
    ImperativeHandle["useImperativeHandle"]
    AGGrid["AG Grid Table"]
    AddBtn["Add Variable Button"]
    DeleteBtn["Delete Icons"]
    
    VarEditor --> TableRef
    VarEditor --> ImperativeHandle
    TableRef --> AGGrid
    VarEditor --> AddBtn
    AGGrid --> DeleteBtn
    
    ImperativeHandle -.exposes.-> GetMethod["get() method"]
    GetMethod -.returns.-> VarObject["variables object"]
```

**Column Definitions:**

| Field | Header | Width | Editable | Purpose |
|-------|--------|-------|----------|---------|
| `id` | Name | 170px | Yes | Variable name (identifier) |
| `value` | Value | flex:1 | Yes | Variable value |
| `actions` | (empty) | 40px | No | Delete button |

**Sources:** [src/gui/components/settings-modal.jsx:9-91]()

### Variable Data Model

Variables are stored as a flat object in `settings.global.variables` where keys are variable names and values are variable values. The editor loads this structure on mount:

**Loading Process:**

[src/gui/components/settings-modal.jsx:26-38]() demonstrates the initialization:
- Iterates through `settings.global.variables` object
- Creates row objects with `{ id: name, value: value }` structure
- Populates AG Grid table via `tableRef.current.addRows(rows)`

**Validation:**

[src/gui/components/settings-modal.jsx:40-57]() implements duplicate name detection:
- The `get()` method iterates through all table rows
- Checks for duplicate variable names
- Shows error notification if duplicates exist
- Returns `null` to prevent save operation

### Variable Usage

The UI provides inline documentation explaining variable syntax:

| Syntax | Purpose | Example |
|--------|---------|---------|
| `{{varname}}` | Standard substitution | `{{apiKey}}` → actual value |
| `{{=varname}}` | Literal display (escaped) | `{{=apiKey}}` → `{{apiKey}}` |

Variables are accessible in:
- Network request headers, body, and URL
- Automation scripts via `Utils.getVar(name)` function
- API collection requests

**Sources:** [src/gui/components/settings-modal.jsx:83-90]()

## Browser Settings Tab

The Browser tab configures Chromium launch parameters that affect the entire browser instance. These settings control developer tools visibility, proxy configuration, persistent storage, and caching behavior.

### GeneralSettings Component

```mermaid
graph TB
    GenSettings["GeneralSettings<br/>Component"]
    FormRef["form (useRef)"]
    AntForm["Ant Design Form"]
    
    DevTools["openDevTools<br/>(Switch)"]
    Proxy["proxyServer<br/>(Input)"]
    DataDir["dataDir<br/>(FilePathInput)"]
    Cache["disableCache<br/>(Switch)"]
    
    RestartSection["Restart Section"]
    Warning["Warning Text"]
    RestartBtn["Save & Restart Button"]
    
    GenSettings --> FormRef
    FormRef --> AntForm
    AntForm --> DevTools
    AntForm --> Proxy
    AntForm --> DataDir
    AntForm --> Cache
    
    GenSettings --> RestartSection
    RestartSection --> Warning
    RestartSection --> RestartBtn
    
    style RestartSection fill:#f9f9f9
```

**Sources:** [src/gui/components/settings-modal.jsx:94-161]()

### Available Settings

**openDevTools** (Switch)
- **Type:** Boolean (default: `false`)
- **Effect:** Opens Chrome DevTools automatically for each browser window
- **Use Case:** Debugging page-level JavaScript, inspecting DOM, monitoring console output
- **Source:** [src/app/settings/defaults.js:52]()

**proxyServer** (Input)
- **Type:** String (optional)
- **Format:** `hostname:port` (e.g., `localhost:8080`)
- **Effect:** Routes all browser traffic through specified HTTP proxy
- **Use Case:** Intercepting traffic with external tools (Burp, Fiddler)
- **Source:** [src/gui/components/settings-modal.jsx:130-135]()

**dataDir** (FilePathInput)
- **Type:** File path (optional)
- **Effect:** Persistent storage location for browser data (cookies, localStorage, etc.)
- **Default:** Temporary directory (non-persistent)
- **Use Case:** Maintaining session state across restarts
- **Source:** [src/app/settings/defaults.js:53](), [src/gui/components/settings-modal.jsx:136-140]()

**disableCache** (Switch)
- **Type:** Boolean (default: `true`)
- **Effect:** Disables HTTP caching in browser
- **Recommendation:** Keep enabled (disabled cache) to prevent request interception failures
- **Warning Text:** "It is recommended to disable caching, as some intercepted requests may fail when the cache is enabled."
- **Source:** [src/app/settings/defaults.js:54](), [src/gui/components/settings-modal.jsx:142-151]()

### Browser Restart Workflow

Browser settings changes require a full browser restart to take effect:

```mermaid
sequenceDiagram
    participant User
    participant GeneralSettings
    participant AntForm
    participant GlobalContext
    participant UIEvents
    participant Main
    participant Puppeteer
    
    User->>GeneralSettings: "Modify browser settings"
    User->>GeneralSettings: "Click 'Save and Restart Browser'"
    
    GeneralSettings->>AntForm: "form.getFieldsValue()"
    AntForm-->>GeneralSettings: "current form values"
    
    GeneralSettings->>GlobalContext: "updateSettings('global.browser', values)"
    Note over GlobalContext: "Settings persisted to lowdb"
    
    GeneralSettings->>UIEvents: "dispatchGlobalApiEvent('restartBrowser')"
    UIEvents->>Main: "IPC: restartBrowser event"
    
    Main->>Puppeteer: "browser.close()"
    Puppeteer-->>Main: "browser closed"
    
    Main->>Main: "Load updated settings"
    Main->>Puppeteer: "puppeteer.launch(newConfig)"
    Puppeteer-->>Main: "new browser instance"
    
    Main->>UIEvents: "browser restarted"
    UIEvents->>GeneralSettings: "UI notification (implicit)"
```

**Implementation Details:**

The restart button bypasses the modal's standard save flow and directly updates settings before triggering the restart:

[src/gui/components/settings-modal.jsx:115-118]()
- Gets current form values via `form.getFieldsValue()`
- Updates settings with `updateSettings("global.browser", ...)`
- Dispatches `restartBrowser` event to main process

**Warning Display:**

[src/gui/components/settings-modal.jsx:155-156]() shows a prominent warning message in yellow/warning color: "These settings need a browser restart"

**Sources:** [src/gui/components/settings-modal.jsx:115-158]()

## Save and Cancel Operations

### Save Operation

The modal's primary save operation coordinates data retrieval from both tab components:

```mermaid
graph TD
    SaveClick["User Clicks Save"]
    GetVars["varEditorRef.current.get()"]
    ValidateVars{"Variables Valid?"}
    GetBrowser["generalSettingsRef.current.get()"]
    BuildSettings["Build newSettings Object"]
    UpdateGlobal["updateSettings('global', newSettings)"]
    CloseModal["onClose()"]
    
    SaveClick --> GetVars
    GetVars --> ValidateVars
    ValidateVars -->|"null returned"| ShowError["Show notification<br/>(duplicate names)"]
    ValidateVars -->|"valid object"| GetBrowser
    GetBrowser --> BuildSettings
    BuildSettings --> UpdateGlobal
    UpdateGlobal --> CloseModal
    ShowError --> End["Stay on modal"]
    
    style ShowError fill:#ffeeee
    style CloseModal fill:#eeffee
```

**Implementation:**

[src/gui/components/settings-modal.jsx:184-195]()
1. Retrieves variables via ref: `varEditorRef.current.get()`
2. Early return if variables validation fails (returns `null`)
3. Retrieves browser settings via ref: `generalSettingsRef.current.get()`
4. Constructs `newSettings` object with both `browser` and `variables` properties
5. Calls `updateSettings("global", newSettings)` to persist
6. Closes modal via `onClose()`

### Cancel Operation

Cancel simply closes the modal, triggering `destroyOnHidden` to reset component state:

[src/gui/components/settings-modal.jsx:201-202]()
- `onCancel={onClose}` - Same handler as background click (which is disabled)
- Modal destruction ensures no stale state remains

**Sources:** [src/gui/components/settings-modal.jsx:184-225]()

## Component Lifecycle and Refs

The Settings Modal uses React refs to establish communication channels with child components:

### Imperative Handle Pattern

Both `VariablesEditor` and `GeneralSettings` expose imperative APIs:

**VariablesEditor:**
```
useImperativeHandle(ref, () => ({
  get: () => { /* returns variables object or null */ }
}))
```

**GeneralSettings:**
```
useImperativeHandle(ref, () => ({
  get: () => { /* returns form.getFieldsValue() */ }
}))
```

This pattern enables the parent `SettingsModal` to retrieve data from child components without prop drilling or complex state lifting.

**Sources:** [src/gui/components/settings-modal.jsx:40-57](), [src/gui/components/settings-modal.jsx:108-112]()

### Tab Rendering Strategy

[src/gui/components/settings-modal.jsx:169-182]() defines tab items with `forceRender: true`:

```
{
  key: "variables",
  label: "Variables",
  forceRender: true,  // ← Ensures component mounts immediately
  children: <VariablesEditor ref={varEditorRef} />
}
```

This ensures both tabs are rendered when the modal opens, allowing settings to load into both components before the user switches tabs. Without `forceRender`, switching tabs would reload settings unnecessarily.

**Sources:** [src/gui/components/settings-modal.jsx:169-182]()

## Integration with Global Context

The Settings Modal integrates with the application's global state management through the `useGlobal()` hook:

```mermaid
graph LR
    SettingsModal["SettingsModal"]
    UseGlobal["useGlobal() hook"]
    GlobalContext["GlobalContext Provider"]
    
    Settings["settings object<br/>(read)"]
    UpdateSettings["updateSettings()<br/>(write)"]
    Modal["modal (confirmations)"]
    
    SettingsModal --> UseGlobal
    UseGlobal --> GlobalContext
    
    GlobalContext --> Settings
    GlobalContext --> UpdateSettings
    GlobalContext --> Modal
    
    style GlobalContext fill:#f0f0f0
```

**Accessed Properties:**

| Property | Type | Usage |
|----------|------|-------|
| `settings` | Object | Read current settings for initialization |
| `updateSettings` | Function | Persist setting changes |
| `modal` | Object | Display confirmation dialogs |

**Update Pattern:**

Settings updates use a dot-notation path to target specific setting nodes:

- `updateSettings("global", { browser: {...}, variables: {...} })` - Full global settings
- `updateSettings("global.browser", {...})` - Browser settings only

The `updateSettings` function:
1. Merges changes into current settings
2. Persists to lowdb storage
3. Triggers UI Events to notify subscribers

**Sources:** [src/gui/components/settings-modal.jsx:4](), [src/gui/components/settings-modal.jsx:165]()

## Supporting Components

### FilePathInput

The `dataDir` setting uses a custom `FilePathInputFormItem` component that provides a file picker dialog:

[src/gui/components/settings-modal.jsx:136-140]()
- Wraps Ant Design Form.Item with file selection capability
- Validates path existence
- Returns absolute path string

**Sources:** [src/gui/components/settings-modal.jsx:7](), [src/gui/components/file-path-input.jsx]()

### Notification System

User feedback is provided through the `showNotification` utility:

**Duplicate Variable Names:**
[src/gui/components/settings-modal.jsx:45-50]()
```
showNotification({
  type: "error",
  message: "Duplicate Variable Name",
  description: `Variable name must be unique, duplicated: ${row.id}`
})
```

**Sources:** [src/gui/components/settings-modal.jsx:6]()

## Default Settings Structure

Default settings are defined in [src/app/settings/defaults.js:1-60]() and serve as the baseline configuration:

```mermaid
graph TB
    Defaults["defaults.js"]
    SettingsRoot["settings object"]
    
    GlobalNode["global"]
    BrowserNode["browser"]
    VarsNode["variables<br/>(not in defaults)"]
    
    NetworkNode["network"]
    MemoryNode["memory"]
    AutoNode["automation"]
    APINode["apicollection"]
    
    Defaults --> SettingsRoot
    SettingsRoot --> GlobalNode
    SettingsRoot --> NetworkNode
    SettingsRoot --> MemoryNode
    SettingsRoot --> AutoNode
    SettingsRoot --> APINode
    
    GlobalNode --> BrowserNode
    GlobalNode --> VarsNode
    
    BrowserNode --> DevTools["openDevTools: false"]
    BrowserNode --> DataDir["dataDir: ''"]
    BrowserNode --> Cache["disableCache: true"]
    
    style GlobalNode fill:#f0f0f0
    style BrowserNode fill:#f9f9f9
```

**Note:** The `variables` property is not present in defaults. It's initialized as an empty object when the user first adds variables through the UI.

**Sources:** [src/app/settings/defaults.js:1-60]()

## Settings Persistence

Settings are persisted through the Settings Manager using lowdb:

1. **Write Path:** `SettingsModal` → `updateSettings()` → Settings Manager → lowdb file
2. **Read Path:** Settings Manager → `settings` object → `useGlobal()` → Components
3. **File Location:** Determined by Electron's user data directory

The Settings UI doesn't directly interact with persistence—it relies entirely on the global context abstraction.

**Sources:** See [Settings and Configuration](#9) for persistence implementation details.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/tests/html/heap-search-snapshot.html](src/app/tests/html/heap-search-snapshot.html)
- [src/app/tests/test-utils.js](src/app/tests/test-utils.js)
- [src/gui/App.jsx](src/gui/App.jsx)
- [src/gui/index.css](src/gui/index.css)

</details>



## Purpose and Scope

This page documents the React-based graphical user interface (GUI) that runs in Wirebrowser's Electron renderer process. It covers the main application component structure, layout system, IPC communication mechanisms, and styling architecture. For information about specific module UIs (Network, Memory, Automation, etc.), see their respective sections. For backend architecture and main process components, see [Architecture](#3).

---

## React Application Architecture

Wirebrowser's UI is built using React 19 with Ant Design v5 components and Tailwind CSS for styling. The application runs entirely in the Electron renderer process and communicates with the Node.js backend (main process) through Electron's IPC mechanism.

### Component Hierarchy

The UI follows a hierarchical structure with `App.jsx` as the root component:

```mermaid
graph TB
    App["App.jsx<br/>(Root Component)"]
    GlobalContext["GlobalContext.Provider<br/>(State Provider)"]
    StartPage["StartPage<br/>(Pre-launch Screen)"]
    Layout["Layout<br/>(Ant Design)"]
    MainTabs["MainTabs<br/>(Tab Container)"]
    PanelGroup["PanelGroup<br/>(Resizable Layout)"]
    Console["Console<br/>(Output Display)"]
    
    subgraph "Module Tabs"
        Network["Network<br/>(modules/network)"]
        Memory["Memory<br/>(modules/memory)"]
        Automation["Automation<br/>(modules/automation)"]
        ApiCollection["ApiCollection<br/>(modules/api-collection)"]
        Tools["Tools<br/>(modules/tools)"]
    end
    
    subgraph "Modal Components"
        SettingsModal["SettingsModal<br/>(components/settings-modal)"]
        ScratchpadModal["ScratchpadModal<br/>(components/scratchpad-modal)"]
    end
    
    App --> GlobalContext
    GlobalContext --> StartPage
    GlobalContext --> Layout
    Layout --> PanelGroup
    PanelGroup --> MainTabs
    PanelGroup --> Console
    MainTabs --> Network
    MainTabs --> Memory
    MainTabs --> Automation
    MainTabs --> ApiCollection
    MainTabs --> Tools
    GlobalContext --> SettingsModal
    GlobalContext --> ScratchpadModal
```

**Sources:** [src/gui/App.jsx:1-201]()

---

## Main Application Component

The `App` component [src/gui/App.jsx:19-200]() serves as the orchestrator for the entire UI. It manages global state, routes IPC messages to appropriate handlers, and provides context to child components.

### State Management

The App component maintains several pieces of critical state:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `isBrowserRunning` | boolean | Controls display of StartPage vs main interface |
| `pages` | array | List of active browser page IDs (tabIds) |
| `settings` | object | Application settings synchronized with backend |
| `isConsoleOpen` | boolean | Console panel visibility toggle |
| `isSettingsOpen` | boolean | Settings modal visibility |
| `isScratchpadOpen` | boolean | Scratchpad modal visibility |
| `showNotification` | object | Notification state for Ant Design notification API |

**Sources:** [src/gui/App.jsx:20-28]()

### Global Context Provider

The `GlobalContext` [src/gui/global-context.js:1-3]() provides shared state and utilities to all child components:

```javascript
// Available in GlobalContext
{
  pages,           // Array of active page IDs
  settings,        // Current settings object
  updateSettings,  // Function to update settings
  modal           // Ant Design modal API
}
```

The context is provided at the root level [src/gui/App.jsx:146]() and consumed by child components using the `useContext` hook.

**Sources:** [src/gui/App.jsx:4, 146-196]()

---

## IPC Communication Architecture

The UI communicates with the backend main process through Electron's IPC bridge exposed as `window.electronAPI`. All messages flow through a centralized event system.

### IPC Message Flow

```mermaid
sequenceDiagram
    participant UI as "React UI<br/>(Renderer Process)"
    participant API as "window.electronAPI<br/>(IPC Bridge)"
    participant Main as "Main Process<br/>(main.js)"
    participant UIEvents as "UIEvents Bus"
    
    Note over UI,Main: Initialization
    UI->>API: electronAPI.ready()
    Main->>UI: "loadSettings" event
    Main->>UI: "browserRunning" event
    
    Note over UI,Main: Runtime Communication
    Main->>UI: electronAPI.onMessage({event, data})
    UI->>UI: window.dispatchEvent("api.{event}")
    
    Note over UI,Main: Bidirectional Events
    UI->>API: dispatchGlobalApiEvent(event, data)
    API->>Main: IPC send
    Main->>UIEvents: Process event
    UIEvents->>Main: Response/Update
    Main->>UI: electronAPI.onMessage()
```

**Sources:** [src/gui/App.jsx:111-136]()

### Event Types

The IPC layer handles several event categories:

| Event | Direction | Purpose |
|-------|-----------|---------|
| `newPage` | Main → UI | Notify UI of new browser page creation |
| `pageClosed` | Main → UI | Notify UI when page closes |
| `browserRunning` | Main → UI | Signal browser launch completion |
| `loadSettings` | Main → UI | Provide initial/updated settings |
| `Error` | Main → UI | Backend error notifications |
| `api.*` | Main → UI | Module-specific events (network, memory, etc.) |
| `settings.set` | UI → Main | Settings update requests |

The main message handler [src/gui/App.jsx:111-135]() processes incoming events and routes them appropriately:

```javascript
window.electronAPI.onMessage((msg) => {
  switch (msg.event) {
    case "newPage":
      addPage(`${msg.data}`);
      break;
    case "pageClosed":
      removePage(`${msg.data}`);
      break;
    // ... other cases
    default:
      window.dispatchEvent(new CustomEvent(`api.${msg.event}`, { detail: msg }));
  }
});
```

**Sources:** [src/gui/App.jsx:111-135](), [src/gui/utils.js:1-50]()

---

## Module Tabs System

The main interface uses a tab-based layout provided by `MainTabs` component, which wraps Ant Design's `Tabs` component with custom styling.

### Tab Configuration

Tabs are defined as an array of objects [src/gui/App.jsx:59-86]():

```javascript
const tabItems = [
  { key: "network", label: "Network", children: <Network /> },
  { key: "memory", label: "Memory", children: <Memory /> },
  { key: "automation", label: "Automation", children: <Automation /> },
  { key: "apicollection", label: "API Collection", children: <ApiCollection /> },
  { key: "tools", label: "Tools", children: <Tools /> }
]
```

### Tab Bar Controls

The tab bar includes utility icons in the extra content area [src/gui/App.jsx:160-184]():

- **Console Toggle** (`CodeOutlined`): Shows/hides the Console panel
- **Scratchpad** (`SignatureOutlined`): Opens the scratchpad modal
- **Settings** (`SettingOutlined`): Opens the settings modal

**Sources:** [src/gui/App.jsx:59-86, 158-186]()

---

## Layout and Panel System

The application uses a resizable panel layout system provided by the `react-resizable-panels` library, wrapped in custom components.

### Panel Structure

```mermaid
graph TB
    PanelGroup["PanelGroup<br/>(direction='vertical')"]
    Panel1["Panel<br/>(Main Content)"]
    Handle["PanelResizeHandle<br/>(2px border)"]
    Panel2["Panel<br/>(Console)"]
    
    PanelGroup --> Panel1
    PanelGroup --> Handle
    PanelGroup --> Panel2
    
    Panel1 --> MainTabs["MainTabs<br/>(Module Tabs)"]
    Panel2 --> Console["Console<br/>(Output)"]
    
    style Handle fill:#f0f0f0
```

The layout is configured [src/gui/App.jsx:156-192]() to allow the Console panel to:
- Collapse to 0% when closed (`isConsoleOpen = false`)
- Resize between 25-80% when open (`minSize={25} maxSize={80}`)

The resize handle visibility is controlled dynamically:
```javascript
<PanelResizeHandle className={`h-${isConsoleOpen ? "2" : "0"} border-b-2 border-border-600`} />
```

**Sources:** [src/gui/App.jsx:156-192](), [src/gui/components/panels.jsx:1-50]()

---

## Styling Architecture

Wirebrowser uses a hybrid styling approach combining Tailwind CSS utility classes, Ant Design theme customization, and custom CSS.

### CSS Structure

```mermaid
graph LR
    IndexCSS["index.css<br/>(Entry Point)"]
    TailwindBase["@tailwindcss<br/>(Utility Framework)"]
    DarkTheme["themes/dark/tailwind.css<br/>(Theme Variables)"]
    GlobalStyles["Global Styles<br/>(Resets & Overrides)"]
    AntCustom["Ant Design<br/>Customizations"]
    
    IndexCSS --> TailwindBase
    IndexCSS --> DarkTheme
    IndexCSS --> GlobalStyles
    IndexCSS --> AntCustom
```

**Sources:** [src/gui/index.css:1-133]()

### Global Style Rules

The global stylesheet [src/gui/index.css:1-133]() establishes several foundational patterns:

**User Selection Control**
```css
* {
  user-select: none !important;
  cursor: default !important;
}
```
Prevents text selection by default, with exceptions for input fields and text areas [src/gui/index.css:8-22]().

**Focus Management**
```css
*:focus {
  outline: none !important;
}
```
Removes default browser outlines for a cleaner appearance [src/gui/index.css:28-30]().

**Flex Layout Fix**
```css
.flex, .flex-col, .flex-row, [class*="flex"] {
  > * {
    min-height: 0;
    min-width: 0;
  }
}
```
Critical for preventing Chromium/Electron from blocking flex item shrink on resize [src/gui/index.css:109-117]().

**Sources:** [src/gui/index.css:1-133]()

### Ant Design Customizations

Several Ant Design components are customized globally:

| Component | Customization | Purpose |
|-----------|---------------|---------|
| `ant-tree-switcher` | `display: none` | Hides tree expand/collapse icons |
| `ant-tabs` | `height: 100%`, flex layout | Full-height tab containers |
| `ant-tabs-content-holder` | `flex: 1`, `min-height: 0` | Enables internal scrolling |
| `ant-tree-drop-indicator` | Custom styling | Styled drag-and-drop visual |

**Sources:** [src/gui/index.css:49-81]()

### Custom Scrollbars

Webkit scrollbar styling provides a consistent dark theme appearance [src/gui/index.css:86-106]():

```css
::-webkit-scrollbar {
  width: 12px;
}
::-webkit-scrollbar-track {
  background: var(--color-bg-container);
}
::-webkit-scrollbar-thumb {
  background-color: var(--color-bg-container-200);
  border-radius: 10px;
  border: 3px solid var(--color-bg-container);
}
```

### Theme Variables

The dark theme is defined through CSS custom properties loaded from [src/gui/themes/dark/tailwind.css:1-100]() and integrated via Tailwind configuration. Variables follow the pattern `--color-{semantic-name}` and are accessible in both Tailwind utilities and custom CSS.

**Sources:** [src/gui/index.css:82-106](), [src/gui/themes/dark/tailwind.css:1-100]()

### Console Log Styling

Special classes for console output [src/gui/index.css:119-129]():

```css
.console-log-warning { color: var(--color-warning) !important; }
.console-log-error { color: var(--color-error) !important; }
.console-log-success { color: var(--color-success) !important; }
```

**Sources:** [src/gui/index.css:119-129]()

---

## Modal System

Wirebrowser uses Ant Design's modal system with two persistent modals managed by App state:

### Modal Components

| Modal | Component | Trigger | Purpose |
|-------|-----------|---------|---------|
| Settings | `SettingsModal` | Settings icon in tab bar | Configure application and module settings |
| Scratchpad | `ScratchpadModal` | Scratchpad icon in tab bar | Quick code/text editing workspace |

Both modals are rendered conditionally based on state flags [src/gui/App.jsx:149-150]():

```javascript
<SettingsModal open={isSettingsOpen} onClose={() => setIsSettingsOpen(false)} />
<ScratchpadModal open={isScratchpadOpen} onClose={() => setIsScratchpadOpen(false)} />
```

Additionally, the `modal` context from `Modal.useModal()` [src/gui/App.jsx:25]() is provided through `GlobalContext`, allowing child components to spawn dynamic modals programmatically.

**Sources:** [src/gui/App.jsx:25, 149-150, 176-182]()

---

## Notification System

The UI implements a notification system using Ant Design's notification API with stacking support [src/gui/App.jsx:23]().

### Notification Flow

```mermaid
sequenceDiagram
    participant Backend as "Main Process"
    participant IPC as "electronAPI"
    participant App as "App Component"
    participant AntNotif as "Ant Design<br/>Notification API"
    participant LocalEvent as "window event:<br/>'notification'"
    
    Note over Backend,AntNotif: Backend-Triggered Notifications
    Backend->>IPC: onMessage({ event: "Error", data: "..." })
    IPC->>App: Message handler
    App->>App: setShowNotification({ type, message, description })
    App->>AntNotif: notificationApi[type]({ message, description })
    
    Note over Backend,AntNotif: Component-Triggered Notifications
    LocalEvent->>App: CustomEvent with notification data
    App->>App: setShowNotification(e.detail.data)
    App->>AntNotif: notificationApi[type]({ message, description })
```

The notification effect [src/gui/App.jsx:88-95]() triggers whenever `showNotification` state changes:

```javascript
useEffect(() => {
  if (showNotification) {
    notificationApi[showNotification.type || "info"]({
      message: showNotification.message,
      description: showNotification.description
    });
  }
}, [showNotification]);
```

**Sources:** [src/gui/App.jsx:22-23, 88-95, 98-100, 126-130]()

---

## Start Page

Before the browser launches, the UI displays a `StartPage` component [src/gui/App.jsx:151-152]():

```javascript
{!isBrowserRunning && true ? (
  <StartPage />
) : (
  <Layout className="h-screen bg-gray-200 flex flex-col">
    {/* Main interface */}
  </Layout>
)}
```

The `isBrowserRunning` flag is set to `true` when the backend emits the `"browserRunning"` event [src/gui/App.jsx:119-121](), triggering the transition to the main interface.

**Sources:** [src/gui/App.jsx:20, 119-121, 151-195]()

---

## Event Dispatching Utilities

The UI provides helper functions for consistent event dispatching across components:

### dispatchGlobalApiEvent

Sends events from the UI to the backend [src/gui/utils.js:1-10]():

```javascript
export const dispatchGlobalApiEvent = (event, data) => {
  window.electronAPI.sendMessage({ event, data });
};
```

This function is used primarily for settings updates and global actions that require backend processing.

### dispatchEvent

Dispatches local CustomEvents within the renderer process [src/gui/utils.js:12-15]():

```javascript
export const dispatchEvent = (event, data) => {
  window.dispatchEvent(new CustomEvent(event, { detail: { data } }));
};
```

This enables component-to-component communication without involving the backend, useful for UI state coordination.

**Sources:** [src/gui/utils.js:1-50](), [src/gui/App.jsx:5, 46, 105]()

---

## Testing Support

The UI integrates with Wirebrowser's testing infrastructure through test utilities that mock the IPC layer and provide a headless Puppeteer browser instance.

### TestUIEvents

The test utilities [src/app/tests/test-utils.js:42-60]() provide a `TestUIEvents` class that simulates the UI event bus:

```javascript
class TestUIEvents {
  listeners = {}
  
  on = (event, callback) => {
    this.listeners[event] = callback;
  }
  
  dispatch = (event, data) => {
    this.uiEventListeners[event](data)
  }
}
```

This allows modules to be tested in isolation without launching the full Electron renderer process.

**Sources:** [src/app/tests/test-utils.js:42-67]()

---

# Page: Console

# Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/modules/heap/search-byroot.js](src/app/modules/heap/search-byroot.js)
- [src/app/modules/heap/search-global.js](src/app/modules/heap/search-global.js)
- [src/app/object-similarity.js](src/app/object-similarity.js)
- [src/app/tests/html/heap-search-snapshot.html](src/app/tests/html/heap-search-snapshot.html)
- [src/app/tests/test-utils.js](src/app/tests/test-utils.js)
- [src/gui/App.jsx](src/gui/App.jsx)
- [src/gui/components/console.jsx](src/gui/components/console.jsx)

</details>



The Console component provides a tabbed interface for displaying execution logs, debug output, error messages, and script execution results. Each browser page tracked by Wirebrowser receives its own console tab, allowing users to view page-specific output in isolation. The Console is primarily used to display output from automation script execution, memory analysis operations, and general debugging information.

For information about the overall user interface architecture, see [User Interface](#10). For theming and styling of console output, see [Theming and Styles](#10.2).

---

## Purpose and Scope

The Console serves as the primary output destination for:
- **Automation script execution results** - Output from browser-side and Puppeteer scripts
- **Error and warning messages** - Script execution errors, API errors, and warnings
- **Memory analysis output** - Results from heap searches and object patching operations
- **Debugging information** - General debug output from various modules

The Console is displayed at the bottom of the application window in a resizable panel and can be toggled on/off via the UI or programmatically.

**Sources:** [src/gui/components/console.jsx:1-102](), [src/gui/App.jsx:188-191]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Main Application (App.jsx)"
        AppLayout["App Component"]
        ToggleButton["CodeOutlined Icon<br/>Toggle Button"]
        ResizablePanel["PanelGroup<br/>Resizable Layout"]
    end
    
    subgraph "Console Component (console.jsx)"
        ConsoleWrapper["Console Component"]
        TabsManager["Tabs Manager<br/>(Ant Design Tabs)"]
        PagesConsoleMap["pagesConsole Map<br/>pageId -> LogViewer ref"]
    end
    
    subgraph "Per-Page Components"
        PageConsole1["PageConsole<br/>Page 1"]
        PageConsole2["PageConsole<br/>Page 2"]
        PageConsoleN["PageConsole<br/>Page N"]
        
        LogViewer1["LogViewer<br/>with markers & highlighting"]
        LogViewer2["LogViewer<br/>with markers & highlighting"]
        LogViewerN["LogViewer<br/>with markers & highlighting"]
    end
    
    subgraph "Event System"
        APIEvents["API Events<br/>consoleAddData"]
        UIEvents["UI Events<br/>consoleSelectPage"]
    end
    
    subgraph "Global Context"
        PagesState["pages Array<br/>(from GlobalContext)"]
    end
    
    AppLayout --> ToggleButton
    AppLayout --> ResizablePanel
    ResizablePanel --> ConsoleWrapper
    
    ConsoleWrapper --> TabsManager
    ConsoleWrapper --> PagesConsoleMap
    PagesState --> ConsoleWrapper
    
    TabsManager --> PageConsole1
    TabsManager --> PageConsole2
    TabsManager --> PageConsoleN
    
    PageConsole1 --> LogViewer1
    PageConsole2 --> LogViewer2
    PageConsoleN --> LogViewerN
    
    PagesConsoleMap -.stores refs to.-> LogViewer1
    PagesConsoleMap -.stores refs to.-> LogViewer2
    PagesConsoleMap -.stores refs to.-> LogViewerN
    
    APIEvents --> PagesConsoleMap
    UIEvents --> TabsManager
    
    ToggleButton -.calls.-> SetConsoleUtil["setConsole(boolean)"]
```

**Diagram: Console Component Architecture and Data Flow**

The Console uses a hierarchical component structure. The top-level `Console` component manages tabs and maintains a `Map` of page IDs to `LogViewer` component references. Each page gets its own `PageConsole` component containing a `LogViewer`. Event handlers interact with `LogViewer` instances directly via the stored references.

**Sources:** [src/gui/components/console.jsx:1-102](), [src/gui/App.jsx:154-194]()

---

## Component Structure

### Console Component

The `Console` component ([src/gui/components/console.jsx:30-100]()) is the top-level container that manages the tabbed interface:

```mermaid
graph LR
    Console["Console Component"]
    State1["State: tabItems<br/>(Tab configurations)"]
    State2["State: selectedPage<br/>(Active tab key)"]
    Ref["Ref: pagesConsole<br/>(Map of pageId -> LogViewer)"]
    
    Console --> State1
    Console --> State2
    Console --> Ref
```

**Key responsibilities:**
- **Tab lifecycle management** - Creates/removes tabs based on the `pages` array from GlobalContext
- **Reference management** - Maintains a `Map<pageId, LogViewer>` in `pagesConsole.current`
- **Tab synchronization** - Ensures tabs match active browser pages, removing tabs for closed pages
- **Event routing** - Routes `consoleAddData` events to the appropriate `LogViewer` instance

**Sources:** [src/gui/components/console.jsx:30-100]()

### PageConsole Component

The `PageConsole` component ([src/gui/components/console.jsx:10-28]()) wraps a `LogViewer` with console-specific configuration:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Markers** | `{ error: "❗", execerror: "⛔", warn: "▲" }` | Prepends visual indicators to log lines |
| **Highlight Rules** | Regex-based CSS class mapping | Applies color coding to different log types |

The highlighting rules use regular expressions to match marker prefixes and apply CSS classes:

- Lines starting with `❗` → `console-log-error` class
- Lines starting with `⛔` → `console-log-error` class  
- Lines starting with `▲` → `console-log-warning` class

**Sources:** [src/gui/components/console.jsx:10-28]()

---

## Tab Management

### Tab Creation and Lifecycle

```mermaid
sequenceDiagram
    participant GC as GlobalContext<br/>pages Array
    participant Console as Console Component
    participant Tabs as Ant Design Tabs
    participant PageConsole as PageConsole
    participant Map as pagesConsole Map
    
    GC->>Console: pages updated (useEffect trigger)
    Console->>Console: Clean up closed pages from Map
    
    loop For each new page
        Console->>PageConsole: Create PageConsole component
        PageConsole->>Map: Store LogViewer ref
        Console->>Tabs: Add tab item
    end
    
    Console->>Console: Sort tabs by pageId (numeric)
    Console->>Tabs: Update tabItems state
```

**Diagram: Tab Lifecycle Management**

The Console reacts to changes in the `pages` array ([src/gui/components/console.jsx:36-65]()):

1. **Cleanup phase** - Removes entries from `pagesConsole` Map for pages no longer in the `pages` array
2. **Creation phase** - Creates new tab items for pages not yet in the current `tabItems` state
3. **Registration phase** - Each `PageConsole` stores its `LogViewer` ref in the `pagesConsole` Map during render
4. **Sorting phase** - Tabs are sorted numerically by page ID for consistent ordering

**Sources:** [src/gui/components/console.jsx:36-65]()

### Tab Item Structure

Each tab item has the following structure:

```javascript
{
  key: pageId,              // String page ID (e.g., "1", "2")
  label: `Page ${pageId}`,  // Display label
  forceRender: true,        // Ensures component renders even when inactive
  children: <PageConsole />  // The content component
}
```

The `forceRender: true` setting is critical - it ensures all `PageConsole` components are rendered immediately, allowing the Console to store their `LogViewer` references and receive data even when the tab is not active.

**Sources:** [src/gui/components/console.jsx:49-58]()

---

## Log Display and Formatting

### Log Markers

The Console uses Unicode emoji markers to visually distinguish log types:

| Marker | Type | Usage |
|--------|------|-------|
| `❗` | `error` | General errors (API errors, network errors) |
| `⛔` | `execerror` | Script execution errors |
| `▲` | `warn` | Warnings and non-critical issues |

These markers are defined in the `logViewerMarkers` object ([src/gui/components/console.jsx:11-15]()) and passed to the `LogViewer` component. When log data is added with a marker type, the `LogViewer` prepends the corresponding emoji to the beginning of the log line.

**Sources:** [src/gui/components/console.jsx:11-15]()

### Highlighting Rules

The Console applies CSS-based highlighting to colorize different log types. The highlighting rules are defined as an array of objects with `regex` and `className` properties ([src/gui/components/console.jsx:21-25]()):

```javascript
[
  { 
    regex: new RegExp(`^${logViewerMarkers.error}.*`, "gm"), 
    className: "console-log-error" 
  },
  { 
    regex: new RegExp(`^${logViewerMarkers.execerror}.*`, "gm"), 
    className: "console-log-error" 
  },
  { 
    regex: new RegExp(`^${logViewerMarkers.warn}.*`, "gm"), 
    className: "console-log-warning" 
  }
]
```

These rules match entire lines starting with marker emojis. The CSS classes are applied by the `LogViewer` component to style the text appropriately.

**Sources:** [src/gui/components/console.jsx:21-25]()

---

## Event Integration

### consoleAddData API Event

The primary mechanism for adding data to the Console is the `consoleAddData` API event ([src/gui/components/console.jsx:67-74]()):

```mermaid
graph LR
    Backend["Backend Module<br/>(Network, Memory, Automation)"]
    IPC["Electron IPC"]
    APIEvent["API Event:<br/>consoleAddData"]
    Console["Console Component<br/>useApiEvent hook"]
    Map["pagesConsole Map"]
    LogViewer["LogViewer.addData()"]
    
    Backend -->|dispatch event| IPC
    IPC -->|forward to renderer| APIEvent
    APIEvent --> Console
    Console -->|lookup pageId| Map
    Map -->|get ref| LogViewer
    Console -->|call| LogViewer
```

**Diagram: consoleAddData Event Flow**

**Event payload structure:**
```javascript
{
  pageId: "1",              // Target page ID (string)
  data: "log content",      // Log text to display
  autoSelect: false         // Optional: auto-switch to this tab
}
```

The event handler ([src/gui/components/console.jsx:68-73]()):
1. Looks up the `LogViewer` reference from `pagesConsole.current.get(pageId)`
2. Calls `addData(data)` on the `LogViewer` instance
3. If `autoSelect` is true, switches the active tab to the specified page

**Sources:** [src/gui/components/console.jsx:67-74]()

### consoleSelectPage UI Event

The `consoleSelectPage` event allows programmatic tab selection ([src/gui/components/console.jsx:75]()):

```javascript
useEvent("consoleSelectPage", pageId => setSelectedPage(`${pageId}`));
```

This event simply updates the `selectedPage` state, causing the Ant Design `Tabs` component to switch to the specified tab.

**Sources:** [src/gui/components/console.jsx:75]()

---

## User Interface and Interactions

### Toggle Behavior

The Console can be shown or hidden via the `setConsole` utility function. In the main application ([src/gui/App.jsx:102-107]()), this is wired to:

1. **Toggle button** - The `CodeOutlined` icon in the tab bar ([src/gui/App.jsx:163-168]())
2. **Close button** - The `CloseOutlined` icon in the Console's tab bar ([src/gui/components/console.jsx:86-95]())
3. **Programmatic control** - Backend modules can show the Console and select a specific tab

The Console visibility is controlled by the `isConsoleOpen` state in `App.jsx`, which adjusts the panel's `minSize` and `maxSize` properties:

```javascript
<Panel maxSize={isConsoleOpen ? 80 : 0} minSize={isConsoleOpen ? 25 : 0}>
  <Console />
</Panel>
```

When hidden, the panel collapses to 0% size; when shown, it occupies 25-80% of the vertical space.

**Sources:** [src/gui/App.jsx:102-107](), [src/gui/App.jsx:163-168](), [src/gui/App.jsx:189-191](), [src/gui/components/console.jsx:86-95]()

### Tab Bar Layout

```mermaid
graph LR
    TabBar["Tab Bar"]
    PageTabs["Page Tabs<br/>(Page 1, Page 2, ...)"]
    CloseButton["Close Button<br/>(CloseOutlined)"]
    
    TabBar --> PageTabs
    TabBar --> CloseButton
    
    CloseButton -.calls.-> SetConsole["setConsole(false)"]
```

**Diagram: Console Tab Bar Structure**

The tab bar includes:
- **Page tabs** - One tab per active browser page, labeled "Page {pageId}"
- **Close button** - Right-aligned `CloseOutlined` icon to hide the Console

The tab bar styling ([src/gui/components/console.jsx:80]()) uses a compact 25px height with 4px margin for space efficiency.

**Sources:** [src/gui/components/console.jsx:79-97]()

---

## Integration with Application

### Panel System Integration

The Console is integrated into the application's main layout using the `PanelGroup` component system ([src/gui/App.jsx:156-192]()):

```mermaid
graph TB
    PanelGroup["PanelGroup<br/>direction='vertical'"]
    
    MainPanel["Panel<br/>(Main content area)"]
    MainTabs["MainTabs<br/>(Network, Memory, etc.)"]
    
    ResizeHandle["PanelResizeHandle<br/>height: 2px or 0px"]
    
    ConsolePanel["Panel<br/>maxSize: 80% / 0%<br/>minSize: 25% / 0%"]
    ConsoleComp["Console Component"]
    
    PanelGroup --> MainPanel
    PanelGroup --> ResizeHandle
    PanelGroup --> ConsolePanel
    
    MainPanel --> MainTabs
    ConsolePanel --> ConsoleComp
```

**Diagram: Console Panel Integration**

The resize handle visibility is controlled by the `isConsoleOpen` state:
- When console is open: 2px visible border for resizing
- When console is closed: 0px height (invisible)

This allows users to manually resize the Console panel when it's visible while keeping it completely hidden when closed.

**Sources:** [src/gui/App.jsx:156-192]()

### GlobalContext Dependencies

The Console component depends on the `GlobalContext` for access to the `pages` array ([src/gui/components/console.jsx:31]()):

```javascript
const { pages } = useGlobal();
```

This creates a reactive dependency - whenever browser pages are added or removed (tracked by the Pages Manager), the `pages` array updates, triggering the Console's `useEffect` to synchronize tabs.

**Sources:** [src/gui/components/console.jsx:31](), [src/gui/App.jsx:146]()

---

## Usage Patterns

### Adding Console Output from Backend

Backend modules dispatch the `consoleAddData` event through the UI Events bus:

```javascript
// Example from a backend module
uiEvents.dispatch("consoleAddData", {
  pageId: "1",
  data: "Script execution completed successfully",
  autoSelect: true  // Switch to this console tab
});
```

The `data` field can contain:
- Plain text output
- Multi-line strings
- Formatted error messages
- JSON serialized objects (as strings)

**Sources:** [src/gui/components/console.jsx:67-74]()

### Marker Usage

To display output with markers, prefix the data with the marker type:

```javascript
// Display an error
uiEvents.dispatch("consoleAddData", {
  pageId: pageId,
  data: { marker: "error", text: "Connection failed" }
});

// Display a warning
uiEvents.dispatch("consoleAddData", {
  pageId: pageId,
  data: { marker: "warn", text: "Deprecated API usage detected" }
});

// Display an execution error
uiEvents.dispatch("consoleAddData", {
  pageId: pageId,
  data: { marker: "execerror", text: "ReferenceError: undefined variable" }
});
```

The `LogViewer` component processes the marker and prepends the appropriate emoji to the text.

**Sources:** [src/gui/components/console.jsx:11-15]()

---

## Component Reference

### Console Component Props

The `Console` component ([src/gui/components/console.jsx:30]()) takes no props. It reads state from:
- `GlobalContext.pages` - Array of active page IDs
- Event listeners for `consoleAddData` and `consoleSelectPage`

### PageConsole Component Props

| Prop | Type | Description |
|------|------|-------------|
| `pageId` | `string` | The page ID this console instance represents |
| `ref` | `function` | Callback ref to store the `LogViewer` instance |

**Sources:** [src/gui/components/console.jsx:10]()

### LogViewer Integration

The `LogViewer` component is configured with:

```javascript
<LogViewer
  ref={r => pagesConsole.current.set(pageId, r)}
  markers={logViewerMarkers}
  highlightRules={[
    { regex: /^❗.*/, className: "console-log-error" },
    { regex: /^⛔.*/, className: "console-log-error" },
    { regex: /^▲.*/, className: "console-log-warning" }
  ]}
/>
```

The `LogViewer` component must implement:
- `addData(data)` method - Appends log content to the viewer
- Support for `markers` prop - Object mapping marker types to emoji strings
- Support for `highlightRules` prop - Array of regex/className pairs for syntax highlighting

**Sources:** [src/gui/components/console.jsx:18-26]()

---

## Best Practices

### When to Use the Console

Use the Console for:
- ✅ Script execution output and results
- ✅ Error messages from automation operations
- ✅ Debug output from memory analysis
- ✅ Progress updates during long-running operations
- ✅ Warnings about deprecated features or misconfigurations

Avoid using the Console for:
- ❌ User-facing notifications (use the notification system instead)
- ❌ Critical errors that require immediate action (use modals)
- ❌ Structured data display (use dedicated UI components)

### Performance Considerations

The Console maintains a reference to every `LogViewer` instance for all open pages. Since `forceRender: true` is set on all tabs, all `LogViewer` components are mounted even when not visible. This ensures data can be added to any page's console at any time, but means:

- All console data is kept in memory across all pages
- Large amounts of console output can impact performance
- Consider implementing log rotation or size limits in production scenarios

**Sources:** [src/gui/components/console.jsx:52]()

---

## Summary

The Console component provides a multi-page logging interface with the following characteristics:

| Feature | Implementation |
|---------|----------------|
| **Architecture** | Tabbed interface with one tab per browser page |
| **Event System** | `consoleAddData` (API event) and `consoleSelectPage` (UI event) |
| **Log Types** | Error (`❗`), Execution Error (`⛔`), Warning (`▲`) |
| **Visibility** | Resizable panel, toggleable via UI or `setConsole()` utility |
| **Page Tracking** | Syncs with GlobalContext `pages` array automatically |
| **Reference Management** | Uses `Map<pageId, LogViewer>` for direct component access |

The Console is tightly integrated with the Pages Manager, automatically creating and destroying tabs as browser pages are opened and closed, making it a dynamic and context-aware debugging tool.

**Sources:** [src/gui/components/console.jsx:1-102](), [src/gui/App.jsx:154-194]()

---

# Page: Theming and Styles

# Theming and Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/electron/main.js](src/electron/main.js)
- [src/gui/index.css](src/gui/index.css)

</details>



This document describes the CSS architecture, theming system, and style customizations used throughout the Wirebrowser GUI. It covers the dark theme implementation, Ant Design component customizations, Tailwind CSS integration, and global style rules.

For UI component structure and React architecture, see [User Interface](#10). For Settings UI styling specifically, see [Settings UI](#9.3).

---

## Theme Architecture

Wirebrowser uses a layered theming system that combines Ant Design tokens, Tailwind CSS, and custom global styles. The theme configuration flows from JavaScript token definitions through CSS variables to individual components.

```mermaid
graph TB
    subgraph "Theme Definition Layer"
        AntDTokens["antd-tokens.js<br/>Ant Design Token Config"]
        TailwindTheme["tailwind.css<br/>Tailwind Theme Variables"]
    end
    
    subgraph "Application Layer"
        ElectronMain["main.js<br/>Window Background"]
        IndexCSS["index.css<br/>Global Styles"]
    end
    
    subgraph "Component Layer"
        AntDComponents["Ant Design Components<br/>(Button, Modal, Tabs, etc)"]
        TailwindClasses["Tailwind Utility Classes"]
        CustomComponents["Custom React Components"]
    end
    
    subgraph "Style Applications"
        GlobalOverrides["Global CSS Overrides<br/>(user-select, focus, etc)"]
        ComponentOverrides["Component-Specific Overrides<br/>(ag-grid, ant-tabs, etc)"]
        ScrollbarStyles["Scrollbar Styling"]
    end
    
    AntDTokens --> ElectronMain
    AntDTokens --> AntDComponents
    TailwindTheme --> TailwindClasses
    
    IndexCSS --> GlobalOverrides
    IndexCSS --> ComponentOverrides
    IndexCSS --> ScrollbarStyles
    
    AntDComponents --> CustomComponents
    TailwindClasses --> CustomComponents
    
    GlobalOverrides --> CustomComponents
    ComponentOverrides --> CustomComponents
    ScrollbarStyles --> CustomComponents
    
    TailwindTheme -.imports.-> IndexCSS
```

**Sources:** [src/electron/main.js:1-38](), [src/gui/index.css:1-133]()

---

## Dark Theme Configuration

### Ant Design Token System

The dark theme is defined through Ant Design's token system in `antd-tokens.js`. These tokens control the color palette, spacing, typography, and component appearance throughout the application.

The tokens are imported into the Electron main process to set the initial window background color:

```javascript
// Window background matches theme base color
backgroundColor: antdTokens.colorBgBase
```

This ensures the window background is consistent with the theme before the React application fully loads, preventing visual flicker.

| Configuration Point | Purpose |
|-------------------|---------|
| `antdTokens.colorBgBase` | Base background color for the entire application |
| Ant Design ConfigProvider | Applies theme tokens to all Ant Design components |
| Window `backgroundColor` | Sets Electron window background on startup |

**Sources:** [src/electron/main.js:6-28]()

### Tailwind CSS Integration

Tailwind CSS is integrated through two imports in the main CSS file:

1. The core Tailwind CSS library
2. A custom dark theme configuration file

```css
@import "tailwindcss";
@import "./themes/dark/tailwind.css";
```

The `tailwind.css` file defines CSS variables that can be used throughout the application, providing a bridge between Ant Design tokens and Tailwind utility classes.

**Sources:** [src/gui/index.css:82-83]()

---

## Global CSS Styles

### User Interaction Defaults

The application overrides default browser behaviors for cursor and selection to create a more application-like experience:

| Style Rule | Purpose | File Location |
|-----------|---------|---------------|
| `user-select: none` | Disables text selection globally | [src/gui/index.css:8-10]() |
| `cursor: default` | Sets default cursor for all elements | [src/gui/index.css:8-10]() |
| `outline: none` | Removes focus outlines | [src/gui/index.css:28-30]() |

Specific exceptions are made for text input contexts:

```css
input[type="text"],
input[type="password"],
input[type="email"],
input[type="search"],
input[type="url"],
input[type="number"],
textarea,
.monaco-mouse-cursor-text,
[contenteditable="true"] {
  cursor: text !important;
}
```

This allows Monaco Editor instances (used for code editing) and form inputs to maintain proper text editing cursor behavior.

**Sources:** [src/gui/index.css:7-26]()

### ag-Grid Customizations

The application uses ag-Grid for tabular data display (particularly in the Network module). Several ag-Grid default styles are overridden to match the dark theme:

```css
.ag-row-focus {
  outline: none !important;
  box-shadow: none !important;
}

.ag-cell-focus,
.ag-cell:focus,
.ag-cell.ag-cell-focus {
  outline: none !important;
  box-shadow: none !important;
  border-color: rgba(0, 0, 0, 0) !important;
}
```

The column resize cursor is explicitly set to maintain usability:

```css
.ag-header-cell-resize {
  cursor: ew-resize !important;
}
```

**Sources:** [src/gui/index.css:32-47]()

### Ant Design Component Overrides

Several Ant Design components receive global style adjustments:

#### Tree Component

The tree switcher icon is hidden globally:

```css
.ant-tree-switcher {
  display: none;
}
```

The drag-and-drop indicator is customized with specific styling:

```css
.ant-tree-drop-indicator {
  background-color: #868181 !important;
  border-radius: 8px !important;
  height: 30px !important;
  opacity: .5;
}
```

#### Tabs Component

Tabs are configured to fill their container and enable proper internal scrolling:

```css
.ant-tabs {
  height: 100% !important;
  display: flex !important;
  flex-direction: column !important;
}

.ant-tabs-content-holder {
  flex: 1 !important;
  min-height: 0 !important;
}
```

This ensures tab content areas properly scroll when they exceed available space.

**Sources:** [src/gui/index.css:49-68]()

---

## CSS Variable System

The application uses CSS variables for colors that need to be referenced throughout the stylesheet. These are defined in the imported theme files and used via the `var()` function:

| Variable | Usage |
|---------|-------|
| `--color-bg-container` | Base container background color |
| `--color-bg-container-100` | Lighter variant for hover states |
| `--color-bg-container-200` | Darker variant for scrollbar thumbs |
| `--color-warning` | Warning text color (console) |
| `--color-error` | Error text color (console) |
| `--color-success` | Success text color (console) |

These variables enable consistent color usage and provide a single point of configuration for theme changes.

**Sources:** [src/gui/index.css:86-129]()

---

## Scrollbar Styling

Custom scrollbar styles create a consistent appearance across the application:

```css
::-webkit-scrollbar {
  width: 12px;
}

::-webkit-scrollbar-track {
  background: var(--color-bg-container);
}

::-webkit-scrollbar-thumb {
  background-color: var(--color-bg-container-200);
  border-radius: 10px;
  border: 3px solid var(--color-bg-container);
}
```

Hover and active states provide visual feedback:

```css
::-webkit-scrollbar-thumb:hover {
  background-color: var(--color-bg-container-100);
}

::-webkit-scrollbar-thumb:active {
  background-color: var(--color-bg-container-100);
}
```

These styles apply to all scrollable areas including the Network request list, Memory search results, and Console output.

**Sources:** [src/gui/index.css:86-106]()

---

## Flexbox Layout Constraints

A critical CSS rule prevents layout issues in Chrome/Electron when using flexbox:

```css
.flex,
.flex-col,
.flex-row,
[class*="flex"] {
  >* {
    min-height: 0;
    min-width: 0;
  }
}
```

This rule ensures flex children can properly shrink below their content size, which is necessary for scrolling containers and responsive layouts. Without this, flex items may refuse to shrink, breaking the layout when the window is resized.

**Sources:** [src/gui/index.css:108-117]()

---

## Console-Specific Styles

Console log messages use semantic color classes:

```css
.console-log-warning {
  color: var(--color-warning) !important;
}

.console-log-error {
  color: var(--color-error) !important;
}

.console-log-success {
  color: var(--color-success) !important;
}
```

These classes are applied programmatically to console output based on message type, providing visual distinction for different log levels.

**Sources:** [src/gui/index.css:119-129]()

---

## Code Editor Highlighting

Monaco Editor instances use custom highlight colors for selections:

```css
.code-editor-highlight {
  background-color:#0c7209 !important;
}
```

This class is applied to highlighted text in the Request Editor and Automation script editor components.

**Sources:** [src/gui/index.css:131-133]()

---

## Style Loading Flow

The following diagram shows how styles are loaded and applied during application initialization:

```mermaid
sequenceDiagram
    participant Electron as "Electron Main Process"
    participant Window as "BrowserWindow"
    participant React as "React Renderer"
    participant CSS as "index.css"
    participant Theme as "Theme Files"
    
    Electron->>Theme: Import antd-tokens.js
    Theme-->>Electron: Return colorBgBase
    Electron->>Window: Create BrowserWindow<br/>backgroundColor: colorBgBase
    
    Window->>React: Load React application
    React->>CSS: Import index.css
    CSS->>Theme: @import tailwindcss
    CSS->>Theme: @import themes/dark/tailwind.css
    Theme-->>CSS: CSS Variables loaded
    
    React->>React: Render Ant Design ConfigProvider
    React->>React: Apply antd-tokens
    
    Note over React: All components now have:<br/>- Global CSS rules<br/>- Theme CSS variables<br/>- Ant Design tokens
```

**Sources:** [src/electron/main.js:6-37](), [src/gui/index.css:82-83]()

---

## File Structure

| File Path | Purpose |
|-----------|---------|
| `src/gui/themes/dark/antd-tokens.js` | Ant Design theme token definitions |
| `src/gui/themes/dark/tailwind.css` | Tailwind CSS variable definitions |
| `src/gui/index.css` | Global styles and component overrides |

The theme files are located under `src/gui/themes/dark/`, indicating a directory structure that could support multiple themes, though currently only the dark theme is implemented.

**Sources:** [src/electron/main.js:6](), [src/gui/index.css:82-83]()

---

# Page: Browser Control

# Browser Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/main.js](src/app/main.js)
- [src/app/utils.js](src/app/utils.js)

</details>



This document covers the technical implementation of browser control in Wirebrowser, including Puppeteer integration, Chrome DevTools Protocol (CDP) usage, browser lifecycle management, and target tracking. It focuses on the core orchestration logic that launches the browser, manages its lifecycle, and coordinates with the Chrome extension.

For information about the Pages Manager system that tracks tabIds and CDP sessions, see [Pages Manager](#11.1). For details about the Chrome extension coordination, see [Chrome Extension](#11.2).

---

## Overview

Wirebrowser uses Puppeteer to launch and control a Chromium browser instance with specialized configuration flags and a custom extension. The browser control system handles:

- Browser launch with security-relaxed flags for debugging
- Target creation/destruction tracking
- Automatic reconnection on disconnection
- CDP session management for modules
- Extension coordination for page tracking
- Auto-exec script injection at page creation

The core browser control logic resides in [src/app/main.js:1-243]() and utilizes helper functions from [src/app/utils.js:1-298]().

---

## Browser Launch Configuration

### Launch Function

The `newBrowser()` function in [src/app/main.js:28-85]() launches a Chromium instance with extensive configuration:

```mermaid
graph TB
    newBrowser["newBrowser()"]
    loadExtension["Load Chrome Extension<br/>from chrome-extension/"]
    buildArgs["Build chromeArgs Array"]
    applySettings["Apply Settings<br/>- openDevTools<br/>- proxyServer<br/>- disableCache"]
    launchPuppeteer["puppeteer.launch()"]
    initBrowser["initBrowser()"]
    returnBrowser["Return browser"]
    
    newBrowser --> loadExtension
    loadExtension --> buildArgs
    buildArgs --> applySettings
    applySettings --> launchPuppeteer
    launchPuppeteer --> initBrowser
    initBrowser --> returnBrowser
    
    style newBrowser fill:#f9f9f9
    style launchPuppeteer fill:#f9f9f9
    style initBrowser fill:#f9f9f9
```

**Sources:** [src/app/main.js:28-85]()

### Chrome Arguments

The browser is launched with specialized arguments configured in [src/app/main.js:30-54]():

| Argument | Purpose |
|----------|---------|
| `--disable-features=OutOfBlinkCors,IsolateOrigins,SitePerProcess` | Disable security features for interception |
| `--no-sandbox`, `--disable-setuid-sandbox` | Disable sandboxing for debugging |
| `--disable-web-security`, `--allow-running-insecure-content` | Allow cross-origin requests |
| `--ignore-certificate-errors` | Accept invalid SSL certificates |
| `--disable-http2` | Force HTTP/1.1 for simpler debugging |
| `--disable-extensions-except`, `--load-extension` | Load only the Wirebrowser extension |
| `--silent-debugger-extension-api` | Suppress extension debugging messages |
| `--disable-background-timer-throttling`, `--disable-renderer-backgrounding` | Prevent performance throttling |

Settings-based arguments are added conditionally in [src/app/main.js:56-66]():

```javascript
// Auto-open DevTools
if (settings.global.browser.openDevTools) {
  chromeArgs.push('--auto-open-devtools-for-tabs');
}

// Proxy configuration
if (settings.global.browser.proxyServer) {
  chromeArgs.push(`--proxy-server=${settings.global.browser.proxyServer}`);
}

// Disable HTTP cache
if (settings.global.browser.disableCache) {
  chromeArgs.push('--disable-http-cache');
}
```

**Sources:** [src/app/main.js:30-66]()

### Puppeteer Launch Options

The browser is launched with [src/app/main.js:68-74]():

```javascript
browser = await puppeteer.launch({
  headless: false,              // Always visible
  defaultViewport: null,        // Use full window
  ignoreHTTPSErrors: true,      // Accept invalid SSL
  userDataDir: settings.global.browser.dataDir || undefined,
  args: chromeArgs
});
```

The `userDataDir` setting persists browser state (cookies, cache, localStorage) between sessions when specified.

**Sources:** [src/app/main.js:68-74]()

---

## Browser Initialization Flow

### Initialization Sequence

The `initBrowser()` function in [src/app/main.js:87-217]() sets up event handlers and initializes modules:

```mermaid
sequenceDiagram
    participant main as main.js
    participant browser as Browser
    participant ext as Extension
    participant pm as pagesManager
    participant modules as Modules
    
    main->>browser: initBrowser(browser, settings, isReconnect)
    main->>main: Store browser.wsEndpoint()
    main->>browser: Register 'targetcreated' handler
    
    main->>modules: Stop existing modules
    main->>modules: Create new Network, Heap, Automation
    main->>modules: Call module.run()
    
    alt Not reconnecting
        main->>ext: Wait for getExtWorker(browser)
        main->>browser: Close initial blank page
        main->>browser: Open new page
    end
    
    main->>browser: Register 'targetdestroyed' handler
    main->>browser: Register 'disconnected' handler
```

**Sources:** [src/app/main.js:87-217]()

### CDP Endpoint Storage

The browser's WebSocket endpoint is stored in [src/app/main.js:88]() for reconnection:

```javascript
cdpWsEndpoint = browser.wsEndpoint();
```

This endpoint allows reconnecting to the same browser instance if the connection is lost.

**Sources:** [src/app/main.js:88]()

### Module Initialization

Modules are initialized in [src/app/main.js:161-169]():

```javascript
// Stop existing modules
for (const m of loadedModules) {
  m.stop();
}
loadedModules = [];

// Initialize new module instances
for (const module of [Network, Heap, Automation]) {
  const m = new module(uiEvents, pagesManager, settingsManager, idManager, browser);
  m.run();
  loadedModules.push(m);
}
```

Each module receives:
- `uiEvents`: For dispatching events to the renderer
- `pagesManager`: For accessing tracked pages
- `settingsManager`: For reading configuration
- `idManager`: For generating unique IDs
- `browser`: The Puppeteer browser instance

**Sources:** [src/app/main.js:161-169]()

---

## Target Management

### Target Types

Puppeteer tracks multiple target types. Wirebrowser only manages `page` targets, filtering in [src/app/main.js:90-92]():

```javascript
if (target.type() != 'page') {
  return;
}
```

Other target types (`service_worker`, `browser`, etc.) are ignored.

**Sources:** [src/app/main.js:90-92]()

### Target Creation Flow

When a new page is created, the `targetcreated` event fires and `handleNewTarget()` executes:

```mermaid
graph TB
    targetCreated["Browser fires 'targetcreated'"]
    checkType["Check target.type() == 'page'"]
    getPage["target.page()"]
    getTargetId["getTargetId(target)"]
    checkExists["Check if targetId exists<br/>in pagesManager"]
    generateTabId["idManager.nextPageId()"]
    sendToExt["extSendTabId(browser, targetId, tabId)"]
    addToManager["pagesManager.add(tabId, targetId, page)"]
    registerConsole["Register page.on('console')"]
    dispatchNewPage["uiEvents.dispatch('newPage', tabId)"]
    injectAutoexec["Inject autoexec scripts<br/>- created<br/>- before-load<br/>- after-load"]
    
    targetCreated --> checkType
    checkType -->|"page"| getPage
    checkType -->|"other"| return["Return"]
    getPage --> getTargetId
    getTargetId --> checkExists
    checkExists -->|"exists"| return
    checkExists -->|"new"| generateTabId
    generateTabId --> sendToExt
    sendToExt --> addToManager
    addToManager --> registerConsole
    registerConsole --> dispatchNewPage
    dispatchNewPage --> injectAutoexec
    
    style targetCreated fill:#f9f9f9
    style addToManager fill:#f9f9f9
```

**Sources:** [src/app/main.js:89-157]()

### Target ID Resolution

The `getTargetId()` function in [src/app/utils.js:7-15]() retrieves the CDP target ID:

```javascript
export const getTargetId = async (target) => {
  try {
    const cdpSession = await target.createCDPSession();
    const { targetInfo } = await cdpSession.send('Target.getTargetInfo');
    return targetInfo.targetId;
  } catch (e) {
    return null;
  }
};
```

This creates a temporary CDP session to query the target's metadata.

**Sources:** [src/app/utils.js:7-15]()

### Extension Coordination

After generating a `tabId`, it's sent to the Chrome extension via [src/app/main.js:101]() and [src/app/utils.js:50-56]():

```javascript
// In main.js
extSendTabId(browser, targetId, tabId);

// In utils.js
export const extSendTabId = async (browser, targetId, tabId) => {
  const w = await getExtWorker(browser);
  w.evaluate((targetId, tabId) => {
    setNodeTabId(targetId, tabId);  // Executed in extension context
  }, targetId, tabId);
};
```

This allows the extension to associate its internal target IDs with Wirebrowser's `tabId` scheme.

**Sources:** [src/app/main.js:101](), [src/app/utils.js:50-56]()

### Console Message Forwarding

Console messages from each page are forwarded to the UI in [src/app/main.js:104-127]():

```javascript
page.on("console", async (msg) => {
  const evtData = {
    type: msg.type(),
    text: []
  };

  for (const arg of msg.args()) {
    try {
      evtData.text.push(await arg.jsonValue());
    } catch {
      // Fallback for DOM nodes
      try {
        evtData.text.push(await arg.evaluate(el => el.outerHTML));
      } catch {
        evtData.text.push(msg.text());
      }
    }
  }

  uiEvents.dispatch('consoleAddData', {
    pageId: tabId,
    data: evtData
  });
});
```

The handler attempts to serialize console arguments as JSON, falling back to HTML for DOM nodes.

**Sources:** [src/app/main.js:104-127]()

---

## Auto-Exec Script Injection

### Injection Points

Auto-exec scripts are injected at three lifecycle stages, configured in [src/app/main.js:131-156]():

```mermaid
graph LR
    settings["Settings Manager<br/>automation.scripts.files"]
    
    created["'created' scripts"]
    beforeLoad["'before-load' scripts"]
    afterLoad["'after-load' scripts"]
    
    evaluateCreated["page.evaluate()"]
    evaluateOnNewDoc["page.evaluateOnNewDocument()"]
    loadHandler["page.on('load') handler"]
    
    settings --> created
    settings --> beforeLoad
    settings --> afterLoad
    
    created --> evaluateCreated
    beforeLoad --> evaluateOnNewDoc
    afterLoad --> loadHandler
    
    evaluateCreated -.->|"Immediate"| pageContext["Page Context"]
    evaluateOnNewDoc -.->|"Before any script"| pageContext
    loadHandler -.->|"After page load"| pageContext
    
    style settings fill:#f9f9f9
    style pageContext fill:#f9f9f9
```

**Sources:** [src/app/main.js:131-156]()

### Script Preparation

Scripts are prepared with `getPageScriptContent()` from [src/app/utils.js:290-297]():

```javascript
export const getPageScriptContent = (script, browserUtils, vars) => {
  const utils = [`getVar: function(name){return ${JSON.stringify(vars)}[name];},`];
  for (const u in browserUtils) {
    utils.push(`${u}: ${browserUtils[u].toString()},`);
  }
  const utilsContent = `const Utils = {${utils.join("\n")}};`;
  return `(async () => {${utilsContent};\n${script};\n})();`;
};
```

This wraps the user script with a `Utils` object containing:
- `getVar(name)`: Access to global variables
- Functions from `BrowserUtils`: DOM helpers and utilities

**Sources:** [src/app/utils.js:290-297]()

### Injection Execution

The three injection points execute as follows in [src/app/main.js:142-156]():

| Injection Point | Code | Timing |
|-----------------|------|--------|
| `created` | `page.evaluate(script)` | Immediately after page creation |
| `before-load` | `page.evaluateOnNewDocument(script)` | Before any page script executes |
| `after-load` | `page.on("load", () => page.evaluate(script))` | After page `load` event |

The `evaluateOnNewDocument()` method ensures scripts run before the page's own JavaScript, useful for hooking or patching.

**Sources:** [src/app/main.js:142-156]()

---

## Target Destruction

### Cleanup Flow

When a page closes, the `targetdestroyed` event fires in [src/app/main.js:185-201]():

```mermaid
sequenceDiagram
    participant browser as Browser
    participant handler as targetdestroyed handler
    participant pm as pagesManager
    participant ui as UIEvents
    
    browser->>handler: Target destroyed
    handler->>browser: target.page()
    handler->>pm: getByPage(page)
    
    alt Page exists in manager
        handler->>pm: delete(pageId)
        handler->>ui: dispatch('pageClosed', pageId)
    end
    
    handler->>browser: Check pages().length
    
    alt No pages remaining
        handler->>browser: browser.close()
    end
```

**Sources:** [src/app/main.js:185-201]()

### Automatic Browser Closure

If all pages are closed, the browser automatically shuts down in [src/app/main.js:196-200]():

```javascript
if ((await browser.pages()).length == 0) {
  try {
    await browser.close();
  } catch { }
}
```

This triggers the `disconnected` event, which may initiate reconnection logic.

**Sources:** [src/app/main.js:196-200]()

---

## Reconnection Handling

### Disconnection Strategy

The `disconnected` event handler in [src/app/main.js:203-216]() implements automatic reconnection:

```mermaid
graph TB
    disconnected["Browser 'disconnected' event"]
    checkRelaunch["Check relaunchBrowser flag"]
    tryReconnect["Try puppeteer.connect()<br/>to cdpWsEndpoint"]
    resetPages["pagesManager.resetPages(browser)"]
    reinit["initBrowser(browser, settings, true)"]
    
    newBrowser["Launch newBrowser()"]
    flush["pagesManager.flush()"]
    
    disconnected --> checkRelaunch
    checkRelaunch -->|"true"| tryReconnect
    checkRelaunch -->|"false"| exit["Exit"]
    
    tryReconnect -->|"success"| resetPages
    tryReconnect -->|"failure"| flush
    
    resetPages --> reinit
    flush --> newBrowser
    
    style disconnected fill:#f9f9f9
    style tryReconnect fill:#f9f9f9
    style newBrowser fill:#f9f9f9
```

**Sources:** [src/app/main.js:203-216]()

### Reconnection vs. Relaunch

Two reconnection strategies are attempted:

1. **Reconnect** (preferred): Reuse the existing browser process via [src/app/main.js:207-209]()
   ```javascript
   browser = await puppeteer.connect({ 
     browserWSEndpoint: cdpWsEndpoint, 
     defaultViewport: null 
   });
   await pagesManager.resetPages(browser);
   await initBrowser(browser, settingsManager, true);
   ```

2. **Relaunch** (fallback): Launch a new browser process via [src/app/main.js:211-213]()
   ```javascript
   pagesManager.flush();
   browser = await newBrowser(settingsManager);
   ```

The reconnect strategy preserves the browser's state (cookies, localStorage), while relaunch starts fresh.

**Sources:** [src/app/main.js:207-213]()

### Graceful Shutdown

The `quit()` function in [src/app/main.js:237-242]() disables reconnection before closing:

```javascript
export const quit = async () => {
  relaunchBrowser = false;  // Prevent reconnection
  try {
    await browser.close();
  } catch { }
};
```

This prevents reconnection loops when the application is intentionally shutting down.

**Sources:** [src/app/main.js:237-242]()

---

## Extension Integration

### Extension Loading

The Chrome extension is loaded via arguments in [src/app/main.js:29]() and [src/app/main.js:43-44]():

```javascript
const extpath = path.join(`${getCurrentDir(import.meta.url)}`, "..", "chrome-extension");

chromeArgs.push(
  `--disable-extensions-except=${extpath}`,
  `--load-extension=${extpath}`
);
```

This ensures only the Wirebrowser extension runs, avoiding interference from other extensions.

**Sources:** [src/app/main.js:29](), [src/app/main.js:43-44]()

### Extension Worker Access

The `getExtWorker()` function in [src/app/utils.js:36-47]() waits for the extension's service worker:

```javascript
export const getExtWorker = async (browser) => {
  let serviceWorker;
  try {
    serviceWorker = await browser.waitForTarget(
      target => target.type() === 'service_worker' 
        && target.url().endsWith("/wirebrowser_background.js"),
      { timeout: 3000 }
    );
  } catch (e) {
    console.log("Warning: cannot send message to UI, service worker not running");
    return;
  }
  return await serviceWorker.worker();
};
```

The function searches for a `service_worker` target with the specific extension file name.

**Sources:** [src/app/utils.js:36-47]()

### Initial Page Handling

After the extension is ready, the initial blank page is closed in [src/app/main.js:172-183]():

```javascript
if (!isReconnect) {
  // Wait for extension
  await getExtWorker(browser);
  
  // Close initial page before browser.on("targetdestroyed")
  for (let t of browser.targets()) {
    if (t.type() === 'page') {
      const initialPage = await t.page();
      await browser.newPage();
      await initialPage.close();
      break;
    }
  }
}
```

A new page is opened before closing the initial one to prevent the browser from shutting down due to zero pages.

**Sources:** [src/app/main.js:172-183]()

---

## UI Event Integration

### Browser Control Events

The main process listens for UI events to control the browser lifecycle in [src/app/main.js:224-233]():

```mermaid
graph LR
    ui["Renderer Process"]
    runBrowser["'runBrowser' event"]
    restartBrowser["'restartBrowser' event"]
    
    newBrowserFunc["newBrowser(settingsManager)"]
    browserClose["browser.close()"]
    
    browserRunning["dispatch('browserRunning')"]
    
    ui --> runBrowser
    ui --> restartBrowser
    
    runBrowser --> newBrowserFunc
    newBrowserFunc --> browserRunning
    browserRunning --> ui
    
    restartBrowser --> browserClose
    browserClose -.triggers.-> disconnectedEvent["'disconnected' event<br/>(reconnection logic)"]
    
    style runBrowser fill:#f9f9f9
    style restartBrowser fill:#f9f9f9
    style newBrowserFunc fill:#f9f9f9
```

**Sources:** [src/app/main.js:224-233]()

### Event Handlers

Two UI events control the browser:

1. **`runBrowser`**: Launches the browser [src/app/main.js:224-230]()
   ```javascript
   uiEvents.on("runBrowser", async (data) => {
     browser = await newBrowser(settingsManager);
     if (!browser) {
       return;
     }
     uiEvents.dispatch("browserRunning");
   });
   ```

2. **`restartBrowser`**: Closes the browser, triggering reconnection [src/app/main.js:231-233]()
   ```javascript
   uiEvents.on("restartBrowser", async (data) => {
     await browser.close();
   });
   ```

The restart event relies on the `disconnected` handler to automatically relaunch the browser.

**Sources:** [src/app/main.js:224-233]()

---

## CDP Session Management

### Session Creation

CDP sessions are created on-demand by modules. The `getTargetId()` function demonstrates session creation in [src/app/utils.js:9-10]():

```javascript
const cdpSession = await target.createCDPSession();
const { targetInfo } = await cdpSession.send('Target.getTargetInfo');
```

Each module maintains its own CDP sessions for the specific pages it needs to interact with.

**Sources:** [src/app/utils.js:9-10]()

### CDP in Modules

Modules receive the browser instance and pagesManager in their constructors [src/app/main.js:166]():

```javascript
const m = new module(uiEvents, pagesManager, settingsManager, idManager, browser);
```

This allows modules to:
1. Access pages via `pagesManager.getByPageId(pageId).page`
2. Create CDP sessions via `page.createCDPSession()`
3. Send CDP commands via `cdpSession.send(command, params)`

For detailed CDP session usage in modules, see [Network Interceptor](#4), [Memory Analysis](#5), and [Automation](#6).

**Sources:** [src/app/main.js:166]()

---

## Error Handling

### Launch Failures

Browser launch failures are caught in [src/app/main.js:75-82]():

```javascript
try {
  browser = await puppeteer.launch({ /* ... */ });
} catch (e) {
  console.log("\n\nPuppeteer failed to launch.");
  console.log("If you are on ARM Linux, Puppeteer doesn't provide a bundled Chromium.");
  console.log("Install a compatible version of Chromium manually (e.g. `sudo apt install chromium-browser`), then set:");
  console.log("  export PUPPETEER_EXECUTABLE_PATH=$(which chromium-browser)");
  uiEvents.dispatch("Error", `Puppeteer failed to launch, see the console for detailed error messages`);
  return null;
}
```

This provides user-friendly guidance for common issues like ARM Linux compatibility.

**Sources:** [src/app/main.js:75-82]()

### Reconnection Failures

Both reconnection strategies are wrapped in try-catch in [src/app/main.js:205-214]():

```javascript
try {
  console.log("Reconnecting to browser");
  browser = await puppeteer.connect({ browserWSEndpoint: cdpWsEndpoint, defaultViewport: null });
  await pagesManager.resetPages(browser);
  await initBrowser(browser, settingsManager, true);
} catch (e) {
  console.log("Reloading browser");
  pagesManager.flush();
  browser = await newBrowser(settingsManager);
}
```

If reconnection fails (e.g., browser process died), it falls back to launching a new browser.

**Sources:** [src/app/main.js:205-214]()

---

## Summary

The browser control system provides a robust foundation for Wirebrowser's capabilities:

- **Puppeteer Integration**: Launches Chromium with debugging-optimized flags
- **Target Tracking**: Monitors page creation/destruction via Puppeteer events
- **CDP Management**: Provides CDP access to modules for protocol-level control
- **Extension Coordination**: Syncs tabIds between Node.js and Chrome extension
- **Auto-Exec Injection**: Injects scripts at three page lifecycle points
- **Automatic Reconnection**: Recovers from disconnections by reconnecting or relaunching
- **Event-Driven Control**: Integrates with UI via event bus for lifecycle commands

The Pages Manager ([#11.1](#11.1)) builds on this foundation to provide a centralized page tracking system, while the Chrome Extension ([#11.2](#11.2)) assists with page coordination and messaging.

---

# Page: Pages Manager

# Pages Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/main.js](src/app/main.js)
- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



The Pages Manager is a core state management component that maintains mappings between browser pages (tabs) and their associated identifiers and control objects. It serves as the central registry for tracking all active Puppeteer page instances, their Chrome DevTools Protocol (CDP) target IDs, internal tab IDs, and associated Debugger sessions.

This document covers the data structures and lifecycle management of browser pages. For information about how pages are controlled via Puppeteer and CDP, see [Browser Control](#11). For the Chrome extension that assists with page coordination, see [Chrome Extension](#11.2).

## Purpose and Scope

The `PagesManager` class provides a centralized mapping system that enables different modules (Network, Memory, Automation) to access browser pages using consistent identifiers. It solves the problem of tracking multiple browser tabs across their lifecycle, handling browser disconnections/reconnections, and providing multiple lookup methods (by internal ID, by target ID, or by Puppeteer page object).

**Sources:** [src/app/pages-manager.js:1-56]()

## Data Model

### Page Entry Structure

Each tracked page is stored as an object containing four key components:

| Field | Type | Description |
|-------|------|-------------|
| `pageId` | string | Internal numeric identifier (converted to string), assigned by `IdManager` |
| `targetId` | string | Chrome DevTools Protocol target identifier |
| `page` | Puppeteer Page | The Puppeteer page instance for browser control |
| `debugger` | Debugger | CDP debugger session wrapper for low-level protocol commands |

```mermaid
classDiagram
    class PagesManager {
        -Map~string,PageEntry~ pages
        +add(pageId, targetId, page)
        +get(pageId) PageEntry
        +delete(pageId)
        +getByPage(page) PageEntry
        +getByTargetId(targetId) PageEntry
        +flush()
        +resetPages(browser)
    }
    
    class PageEntry {
        +string pageId
        +string targetId
        +Page page
        +Debugger debugger
    }
    
    class Debugger {
        +Page page
        +CDPSession client
        +string pageId
    }
    
    class Page {
        <<Puppeteer>>
    }
    
    PagesManager "1" --> "*" PageEntry : stores
    PageEntry --> Page : references
    PageEntry --> Debugger : contains
    Debugger --> Page : wraps
```

**Diagram: Pages Manager Class Structure and Data Model**

The `pages` Map uses string `pageId` as the key and stores complete `PageEntry` objects. The `Debugger` instance is created during page addition and provides access to raw CDP commands.

**Sources:** [src/app/pages-manager.js:4-14](), [src/app/main.js:5,21]()

## Class Interface

### Core Methods

The `PagesManager` class provides several lookup and management methods:

#### add(pageId, targetId, page)

Registers a new page in the manager. Creates a `Debugger` instance wrapping the page's CDP client.

```javascript
// Called from main.js when new target is created
const tabId = idManager.nextPageId();
extSendTabId(browser, targetId, tabId);
pagesManager.add(tabId, targetId, page);
```

**Sources:** [src/app/pages-manager.js:8-15](), [src/app/main.js:100-102]()

#### get(pageId)

Retrieves a page entry by its internal `pageId`. Returns the complete `PageEntry` object or `undefined` if not found.

**Sources:** [src/app/pages-manager.js:17-19]()

#### getByPage(page)

Finds a page entry by searching for a matching Puppeteer `Page` instance. Iterates through all entries comparing page references.

**Sources:** [src/app/pages-manager.js:25-31](), [src/app/main.js:191]()

#### getByTargetId(targetId)

Locates a page entry using the Chrome target ID. Used during browser reconnection to verify existing pages.

**Sources:** [src/app/pages-manager.js:33-39](), [src/app/main.js:97-99]()

#### delete(pageId)

Removes a page entry from tracking when a tab is closed.

**Sources:** [src/app/pages-manager.js:21-23](), [src/app/main.js:193]()

#### flush()

Clears all page entries. Used when creating a new browser instance after a failed reconnection.

**Sources:** [src/app/pages-manager.js:41-45](), [src/app/main.js:212]()

#### resetPages(browser)

Re-establishes page references after browser reconnection. Updates the `page` field for existing entries by calling `target.page()` on each tracked target.

**Sources:** [src/app/pages-manager.js:47-53](), [src/app/main.js:208]()

## Page Lifecycle Management

### Page Creation Flow

When a user creates a new tab or navigates to a URL that spawns a new page, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Browser as "Puppeteer Browser"
    participant main.js as "main.js"
    participant IdMgr as "IdManager"
    participant Extension as "Chrome Extension"
    participant PagesMgr as "PagesManager"
    participant UIEvents as "UIEvents"
    participant Modules as "Network/Memory/<br/>Automation"
    
    Browser->>main.js: "targetcreated" event
    main.js->>main.js: "target.type() === 'page'?"
    
    alt Is Page Target
        main.js->>Browser: "await target.page()"
        Browser-->>main.js: "page"
        main.js->>main.js: "getTargetId(target)"
        
        main.js->>PagesMgr: "getByTargetId(targetId)"
        PagesMgr-->>main.js: "existing page or undefined"
        
        alt Page Not Tracked Yet
            main.js->>IdMgr: "nextPageId()"
            IdMgr-->>main.js: "tabId"
            
            main.js->>Extension: "extSendTabId(browser, targetId, tabId)"
            
            main.js->>PagesMgr: "add(tabId, targetId, page)"
            PagesMgr->>PagesMgr: "Create Debugger instance"
            
            main.js->>main.js: "Set up console listener"
            main.js->>main.js: "Execute autoexec scripts"
            
            main.js->>UIEvents: "dispatch('newPage', tabId)"
            UIEvents->>Modules: "Notify modules of new page"
        else Already Tracked (Reconnect)
            main.js->>main.js: "Skip duplicate"
        end
    else Not Page Target
        main.js->>main.js: "Ignore target"
    end
```

**Diagram: Page Creation and Registration Sequence**

**Sources:** [src/app/main.js:89-157]()

### Page Destruction Flow

When a browser tab is closed, the cleanup process removes the page from tracking:

```mermaid
sequenceDiagram
    participant Browser as "Puppeteer Browser"
    participant main.js as "main.js"
    participant PagesMgr as "PagesManager"
    participant UIEvents as "UIEvents"
    participant Modules as "Network/Memory/<br/>Automation"
    
    Browser->>main.js: "targetdestroyed" event
    main.js->>main.js: "target.type() === 'page'?"
    
    alt Is Page Target
        main.js->>Browser: "await target.page()"
        Browser-->>main.js: "page"
        
        main.js->>PagesMgr: "getByPage(page)"
        PagesMgr-->>main.js: "pageEntry"
        
        alt Page Found
            main.js->>PagesMgr: "delete(pageId)"
            main.js->>UIEvents: "dispatch('pageClosed', pageId)"
            UIEvents->>Modules: "Notify modules of closure"
            
            main.js->>Browser: "Check remaining pages"
            
            alt No Pages Left
                main.js->>Browser: "browser.close()"
            end
        end
    else Not Page Target
        main.js->>main.js: "Ignore target"
    end
```

**Diagram: Page Destruction and Cleanup Sequence**

**Sources:** [src/app/main.js:185-201]()

## Browser Reconnection Handling

### Reconnection Strategy

The Pages Manager implements a reconnection strategy to handle browser disconnections without losing page state. This is critical for maintaining continuous operation when the browser process crashes or disconnects.

```mermaid
flowchart TB
    Disconnect["Browser 'disconnected' event"]
    
    Disconnect --> TryReconnect["Try puppeteer.connect()<br/>to saved wsEndpoint"]
    
    TryReconnect --> CheckSuccess{"Connection<br/>Successful?"}
    
    CheckSuccess -->|Yes| ResetPages["pagesManager.resetPages(browser)"]
    ResetPages --> GetTargets["Get all page targets<br/>from browser"]
    GetTargets --> UpdateRefs["For each tracked page:<br/>Update page reference<br/>via target.page()"]
    UpdateRefs --> Reinit["Re-initialize modules<br/>and event handlers"]
    Reinit --> Complete["Reconnection Complete"]
    
    CheckSuccess -->|No| FlushPages["pagesManager.flush()"]
    FlushPages --> NewBrowser["Create new browser<br/>via newBrowser()"]
    NewBrowser --> Fresh["Fresh start with<br/>no tracked pages"]
```

**Diagram: Browser Reconnection Decision Flow**

**Sources:** [src/app/main.js:203-216]()

### resetPages Implementation

The `resetPages` method updates page references after reconnection:

1. Calls `getAllPagesTarget(browser)` to get current browser targets
2. For each `targetId` in the manager:
   - Looks up the existing page entry
   - Calls `target.page()` to get a fresh Puppeteer page instance
   - Updates the `page` field in the stored entry

This preserves the `pageId`, `targetId`, and `Debugger` mappings while updating the Puppeteer page reference to the reconnected browser.

**Sources:** [src/app/pages-manager.js:47-53]()

## Integration with Application Modules

### Module Access Pattern

All three core modules (Network, Memory, Automation) receive the `pagesManager` instance during initialization and use it to access browser pages:

```mermaid
graph TB
    main["main.js"]
    PagesManager["PagesManager instance"]
    Network["Network Module"]
    Memory["Heap Module"]
    Automation["Automation Module"]
    
    main -->|"new PagesManager()"| PagesManager
    main -->|"new Network(..., pagesManager, ...)"| Network
    main -->|"new Heap(..., pagesManager, ...)"| Memory
    main -->|"new Automation(..., pagesManager, ...)"| Automation
    
    Network -->|"pagesManager.get(pageId)"| PagesManager
    Memory -->|"pagesManager.get(pageId)"| PagesManager
    Automation -->|"pagesManager.get(pageId)"| PagesManager
    
    Network -.->|"Uses page.debugger<br/>for CDP commands"| Page1["Page Entry"]
    Memory -.->|"Uses page.debugger<br/>for heap snapshots"| Page2["Page Entry"]
    Automation -.->|"Uses page object<br/>for page.evaluate()"| Page3["Page Entry"]
    
    PagesManager --> Page1
    PagesManager --> Page2
    PagesManager --> Page3
```

**Diagram: Pages Manager Integration with Application Modules**

**Sources:** [src/app/main.js:161-169]()

### Typical Usage Pattern

Modules typically follow this pattern to access pages:

1. Receive a `pageId` from a UI event or internal operation
2. Call `pagesManager.get(pageId)` to retrieve the page entry
3. Access the `page` object for Puppeteer operations
4. Access the `debugger` object for CDP protocol commands

Example from module initialization:

```javascript
// In main.js, modules are instantiated with pagesManager
for (const module of [Network, Heap, Automation]) {
  const m = new module(uiEvents, pagesManager, settingsManager, idManager, browser);
  m.run();
  loadedModules.push(m);
}
```

**Sources:** [src/app/main.js:165-169]()

## Identifier Mapping

### Three-Way Mapping System

The Pages Manager maintains three types of identifiers for each page:

| Identifier Type | Source | Scope | Usage |
|----------------|--------|-------|-------|
| `pageId` / `tabId` | `IdManager.nextPageId()` | Internal to Wirebrowser | UI events, module references, user-facing tab IDs |
| `targetId` | Chrome DevTools Protocol | Chrome browser instance | CDP target selection, extension communication |
| `page` object | Puppeteer | Puppeteer API | Direct page manipulation, event handlers |

```mermaid
graph LR
    UI["UI Components"]
    Modules["Application Modules"]
    Extension["Chrome Extension"]
    CDP["CDP Sessions"]
    
    UI -->|"pageId (string)"| PagesMgr["Pages Manager"]
    Modules -->|"pageId (string)"| PagesMgr
    Extension -->|"targetId (string)"| PagesMgr
    CDP -->|"page reference"| PagesMgr
    
    PagesMgr -->|"get(pageId)"| Entry1["Page Entry"]
    PagesMgr -->|"getByTargetId()"| Entry2["Page Entry"]
    PagesMgr -->|"getByPage()"| Entry3["Page Entry"]
    
    Entry1 --> All["pageId + targetId + page"]
    Entry2 --> All
    Entry3 --> All
```

**Diagram: Three-Way Identifier Mapping System**

The mapping enables:
- **UI → Module**: UI events reference pages by `pageId`, modules look up the full entry
- **Extension → Application**: Extension messages use `targetId`, which is mapped to internal `pageId`
- **Puppeteer Events → Application**: Browser events provide `page` objects, which are reverse-mapped to `pageId`

**Sources:** [src/app/pages-manager.js:8-39](), [src/app/main.js:94-102]()

## Console Event Forwarding

The Pages Manager setup includes console event forwarding during page creation. When a page is added, a console listener is attached that:

1. Captures all console messages from the browser context
2. Extracts console type (log, error, warn, etc.)
3. Attempts to serialize console arguments to JSON
4. Falls back to extracting `outerHTML` for DOM nodes
5. Dispatches a `consoleAddData` event with the `pageId` attached

This enables the Console UI component to display browser console output organized by tab.

**Sources:** [src/app/main.js:104-127]()

## Settings Integration

While the Pages Manager itself doesn't directly consume settings, it coordinates with the `SettingsManager` during browser initialization. Settings affect:

- **Browser launch configuration**: Data directory, proxy server, DevTools state
- **Autoexec script injection**: Scripts are evaluated on pages during the add operation
- **Module behavior**: Modules use the Pages Manager to access pages based on settings-driven scope rules

The Pages Manager is instantiated once at application startup and persists across browser restarts, though its contents are flushed when creating a new browser instance.

**Sources:** [src/app/main.js:21,28-84,130-156](), [src/app/settings/defaults.js:50-56]()

---

# Page: Chrome Extension

# Chrome Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/main.js](src/app/main.js)
- [src/app/utils.js](src/app/utils.js)

</details>



## Purpose and Scope

This document describes the Chrome extension component that is loaded into the Puppeteer-controlled browser instance. The extension serves as a coordination layer between the Node.js main process and browser pages, primarily responsible for maintaining tab ID mappings and providing a persistent execution context within the browser.

For information about the Pages Manager system that tracks browser pages using these tab IDs, see [Pages Manager](#11.1). For details on browser launch configuration, see [Global Browser Settings](#9.1).

## Overview

The Chrome extension is a minimal service worker-based extension that runs continuously in the browser. Its primary function is to receive and store tab ID mappings from the Puppeteer backend, enabling coordination between Chrome DevTools Protocol (CDP) target IDs and Wirebrowser's internal page tracking system.

**Key Components:**
- **Extension Directory**: Located at `chrome-extension/` relative to the application root
- **Service Worker**: `wirebrowser_background.js` - the main extension background script
- **Loading Mechanism**: Unpacked extension loaded via Chrome command-line flags
- **Communication Channel**: Direct evaluation via Puppeteer's worker API

## Extension Loading Configuration

### Chrome Launch Arguments

The extension is loaded during browser initialization using specific Chrome command-line flags. The main process constructs the extension path and configures Chrome to load it exclusively.

```mermaid
graph TB
    main["main.js::newBrowser()"]
    getCurrentDir["getCurrentDir(import.meta.url)"]
    extpath["extpath<br/>path.join(currentDir, '..', 'chrome-extension')"]
    chromeArgs["chromeArgs array"]
    
    disableExcept["--disable-extensions-except=extpath"]
    loadExt["--load-extension=extpath"]
    silentAPI["--silent-debugger-extension-api"]
    
    puppeteerLaunch["puppeteer.launch({args: chromeArgs})"]
    browser["Browser Instance"]
    
    main --> getCurrentDir
    getCurrentDir --> extpath
    extpath --> chromeArgs
    chromeArgs --> disableExcept
    chromeArgs --> loadExt
    chromeArgs --> silentAPI
    chromeArgs --> puppeteerLaunch
    puppeteerLaunch --> browser
```

**Diagram: Extension Loading Sequence**

The extension is loaded through three critical Chrome flags configured in the `newBrowser` function:

| Flag | Purpose |
|------|---------|
| `--disable-extensions-except=${extpath}` | Disables all extensions except the specified path |
| `--load-extension=${extpath}` | Loads the extension from the specified directory |
| `--silent-debugger-extension-api` | Suppresses extension API debugging messages |

**Sources:** [src/app/main.js:28-54]()

### Extension Path Resolution

The extension path is resolved relative to the main process location:

```
<current directory of main.js>/../chrome-extension
```

This ensures the extension is located correctly regardless of the application's installation directory.

**Sources:** [src/app/main.js:29]()

## Service Worker Architecture

### Worker Identification

The extension uses a service worker pattern with a specific identifier. The main process waits for the service worker to become available before proceeding with browser initialization.

```mermaid
graph LR
    browser["Browser Instance"]
    waitForTarget["browser.waitForTarget()"]
    targetCheck["target.type() === 'service_worker'<br/>AND<br/>target.url().endsWith('/wirebrowser_background.js')"]
    serviceWorker["Service Worker Target"]
    worker["Worker Instance"]
    
    browser --> waitForTarget
    waitForTarget --> targetCheck
    targetCheck -->|"Match found"| serviceWorker
    serviceWorker -->|"target.worker()"| worker
    
    targetCheck -->|"Timeout (3000ms)"| timeout["Console Warning"]
```

**Diagram: Service Worker Discovery Process**

The `getExtWorker` function implements a polling mechanism with a 3-second timeout:

**Sources:** [src/app/utils.js:36-47]()

### Worker Access Pattern

Once identified, the service worker provides a persistent execution context accessible from the Node.js backend:

```javascript
// From utils.js
const w = await getExtWorker(browser)
w.evaluate((targetId, tabId) => {
  setNodeTabId(targetId, tabId);
}, targetId, tabId);
```

The `worker.evaluate()` method allows direct code execution in the extension's service worker context, with parameter passing from Node.js.

**Sources:** [src/app/utils.js:50-56]()

## Tab ID Coordination System

### Purpose of Tab ID Mapping

The extension's primary responsibility is maintaining a mapping between Chrome's internal target IDs and Wirebrowser's page IDs. This mapping is necessary because:

1. **CDP uses target IDs**: Chrome DevTools Protocol identifies pages by target ID (UUID strings)
2. **Wirebrowser uses sequential page IDs**: The application uses integer page IDs (1, 2, 3...) for UI display and internal tracking
3. **Extension bridges contexts**: The service worker can maintain state across page lifecycles

### Mapping Establishment Flow

```mermaid
sequenceDiagram
    participant Browser
    participant Main as main.js
    participant Target as New Target
    participant IdManager as IdManager
    participant Utils as utils.js
    participant Extension as Service Worker
    
    Browser->>Main: "targetcreated" event
    Main->>Target: getTargetId(target)
    Target-->>Main: targetId (UUID)
    Main->>IdManager: nextPageId()
    IdManager-->>Main: tabId (integer)
    Main->>Utils: extSendTabId(browser, targetId, tabId)
    Utils->>Extension: getExtWorker(browser)
    Extension-->>Utils: Worker instance
    Utils->>Extension: w.evaluate("setNodeTabId(targetId, tabId)")
    Note over Extension: Stores mapping internally
```

**Diagram: Tab ID Mapping Establishment**

The mapping flow occurs during the `handleNewTarget` callback:

1. New page target is created
2. Target's CDP ID is retrieved via `getTargetId()`
3. New sequential page ID is generated via `idManager.nextPageId()`
4. Both IDs are sent to the extension via `extSendTabId()`
5. Extension stores the mapping in `setNodeTabId()`

**Sources:** [src/app/main.js:89-102](), [src/app/utils.js:50-56]()

## Communication Patterns

### Main Process to Extension

The main process communicates with the extension through the service worker's evaluation context:

```mermaid
graph LR
    mainProcess["Main Process (Node.js)"]
    getExtWorker["getExtWorker(browser)"]
    serviceWorker["Service Worker"]
    evaluate["worker.evaluate()"]
    extensionFunction["setNodeTabId()"]
    
    mainProcess --> getExtWorker
    getExtWorker --> serviceWorker
    serviceWorker --> evaluate
    evaluate --> extensionFunction
```

**Diagram: Communication Channel Architecture**

This is a **unidirectional** communication pattern - the main process sends data to the extension, but the extension does not send responses back through this channel.

**Sources:** [src/app/utils.js:50-56]()

### Extension Initialization Timing

The extension must be fully initialized before the main process continues:

```mermaid
graph TB
    newBrowser["newBrowser()"]
    puppeteerLaunch["puppeteer.launch()"]
    initBrowser["initBrowser()"]
    moduleInit["Initialize Network, Heap, Automation modules"]
    
    isReconnect{"isReconnect?"}
    getExtWorker["await getExtWorker(browser)"]
    closeInitialPage["Close initial blank page"]
    setupHandlers["Setup target handlers"]
    
    newBrowser --> puppeteerLaunch
    puppeteerLaunch --> initBrowser
    initBrowser --> moduleInit
    moduleInit --> isReconnect
    isReconnect -->|"false"| getExtWorker
    getExtWorker --> closeInitialPage
    closeInitialPage --> setupHandlers
    isReconnect -->|"true"| setupHandlers
```

**Diagram: Extension Initialization in Browser Lifecycle**

The main process explicitly waits for the extension to be available before performing critical operations like closing the initial blank page. This ensures the extension is ready to receive tab ID mappings.

**Sources:** [src/app/main.js:171-183]()

## Extension Functions

### setNodeTabId

The `setNodeTabId` function is the primary interface exposed by the extension. While the function implementation is not visible in the provided source files (it exists in `wirebrowser_background.js`), its usage pattern is clear:

**Function Signature (inferred):**
```javascript
setNodeTabId(targetId: string, tabId: number): void
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `targetId` | string | Chrome DevTools Protocol target ID (UUID) |
| `tabId` | number | Wirebrowser sequential page ID |

**Called From:** [src/app/utils.js:50-56]()

## Error Handling

### Service Worker Unavailability

If the service worker fails to initialize within the timeout period, the system logs a warning but continues operation:

```javascript
// From utils.js:36-47
try {
  serviceWorker = await browser.waitForTarget(
    target => target.type() === 'service_worker' && 
              target.url().endsWith("/wirebrowser_background.js"),
    { timeout: 3000 }
  );
} catch (e) {
  console.log("Warning: cannot send message to UI, service worker not running");
  return;
}
```

This graceful degradation allows the application to function even if the extension fails to load, though tab ID coordination will not occur.

**Sources:** [src/app/utils.js:36-47]()

## Integration with Pages Manager

The tab IDs established through the extension are immediately used to initialize entries in the Pages Manager:

```mermaid
graph LR
    extSendTabId["extSendTabId(browser, targetId, tabId)"]
    pagesManager["pagesManager.add(tabId, targetId, page)"]
    dispatch["uiEvents.dispatch('newPage', tabId)"]
    
    extSendTabId --> pagesManager
    pagesManager --> dispatch
```

**Diagram: Tab ID Flow to Pages Manager**

The sequence ensures that:
1. Extension receives tab ID mapping first
2. Pages Manager stores the mapping
3. UI is notified of the new page

This ordering guarantees consistency across all components.

**Sources:** [src/app/main.js:100-102]()

## Summary

The Chrome extension in Wirebrowser is a lightweight coordination layer that:

- Runs as a service worker with the identifier `wirebrowser_background.js`
- Is loaded via Chrome command-line flags during browser initialization
- Receives tab ID mappings from the main process via `worker.evaluate()`
- Provides a persistent execution context in the browser
- Enables coordination between CDP target IDs and Wirebrowser page IDs

The extension follows a simple communication pattern where the Node.js backend pushes data into the service worker context. This unidirectional flow is sufficient for the extension's primary purpose of maintaining state synchronization between the application backend and the browser.

**Key Files:**
- Extension directory: `chrome-extension/`
- Service worker: `chrome-extension/wirebrowser_background.js`
- Loading logic: [src/app/main.js:28-54]()
- Communication utilities: [src/app/utils.js:36-56]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/app/tests/html/heap-search-snapshot.html](src/app/tests/html/heap-search-snapshot.html)
- [src/app/tests/test-utils.js](src/app/tests/test-utils.js)
- [src/gui/App.jsx](src/gui/App.jsx)

</details>



This document provides an overview of the development environment, build system, and workflow for contributors working on Wirebrowser. It covers how to set up the development environment, run the application in development mode, understand the build pipeline, and navigate the codebase structure.

For detailed information about specific development topics, see:
- Project file organization and directory structure: [Project Structure](#12.1)
- External dependencies and their roles: [Dependencies](#12.2)
- Testing infrastructure and writing tests: [Testing](#12.3)
- Utility function reference: [Utilities Reference](#12.4)

## Development Environment

Wirebrowser is built using modern JavaScript tooling with ES modules throughout. The application requires Node.js (version compatible with Electron 30.0.0) and uses npm for package management.

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Application Shell | Electron 30.0.0 | Cross-platform desktop application framework |
| Frontend Framework | React 19.1.1 | UI component library and state management |
| UI Components | Ant Design 5.27.1 | Pre-built component library |
| Build Tool | Vite 5.0.0 | Fast development server and production bundler |
| Browser Automation | Puppeteer 24.17.1 | Chrome DevTools Protocol client |
| Persistence | lowdb 7.0.1 | JSON file-based database for settings |
| HTTP Client | got 14.4.8 | HTTP request library for network module |

The project uses ES modules exclusively (`"type": "module"` in [package.json:5]()) with import path aliases configured to simplify imports.

### Import Path Configuration

Wirebrowser uses two import path systems:

**Node.js Subpath Imports**: The `#src/*` alias maps to `./src/*` for backend code [package.json:6-8]()
```javascript
// In electron/main process modules
import SettingsManager from "#src/app/settings-manager.js";
import Network from "#src/app/network/index.js";
```

**Vite Path Aliases**: The `@` alias maps to `./src/gui` for frontend code
```javascript
// In React components
import { GlobalContext } from "@/global-context";
import Network from "@/modules/network";
```

Sources: [package.json:1-48]()

---

## Running the Application

### Development Mode

Development mode runs both the Vite dev server (for React hot module replacement) and Electron with live reloading:

```bash
npm run dev
```

This executes two processes concurrently [package.json:12]():
- `npm run react-dev`: Vite dev server on port 5173
- `npm run electron-dev`: Electron with `ELECTRON_DEV=true` environment variable

The `ELECTRON_DEV` environment variable is used throughout the main process to enable development-specific behavior such as loading from the Vite dev server instead of built files.

### Production Mode

To run the built application:

```bash
npm run build        # Build React app with Vite
npm run wirebrowser  # Launch Electron with built files
```

The build process compiles the React application into static assets that Electron loads from the file system [package.json:13,16]().

### Development-Only Scripts

Individual process execution for debugging [package.json:10-11]():
- `npm run react-dev`: Vite dev server only
- `npm run electron-dev`: Electron only (requires Vite dev server running separately)

Sources: [package.json:9-16]()

---

## Build System Architecture

```mermaid
graph TB
    subgraph "Source Code"
        ElectronSrc["src/electron/<br/>main.js, network/, memory/, automation/"]
        GuiSrc["src/gui/<br/>App.jsx, modules/, components/"]
        AppSrc["src/app/<br/>Shared utilities and managers"]
        ExtSrc["src/chrome-extension/<br/>wirebrowser_background.js"]
    end
    
    subgraph "Build Tools"
        Vite["Vite 5.0.0<br/>React Plugin, Tailwind Plugin"]
        ESLint["ESLint 9.36.0<br/>React, JSX-a11y plugins"]
        Less["Less 4.4.1<br/>Ant Design styling"]
    end
    
    subgraph "Development Workflow"
        ViteDev["vite<br/>Dev server :5173<br/>HMR enabled"]
        ElectronDev["electron main.js<br/>ELECTRON_DEV=true<br/>Loads from Vite"]
        Concurrently["concurrently<br/>Runs both processes"]
    end
    
    subgraph "Production Build"
        ViteBuild["vite build<br/>Bundles React app"]
        DistFiles["dist/<br/>Static HTML/JS/CSS"]
        ElectronProd["electron main.js<br/>Loads from dist/"]
    end
    
    ElectronSrc --> ElectronDev
    GuiSrc --> ViteDev
    AppSrc --> ElectronDev
    AppSrc --> ViteDev
    ExtSrc --> ElectronDev
    ExtSrc --> ElectronProd
    
    ViteDev --> Vite
    GuiSrc --> Vite
    Vite --> Less
    
    ViteDev --> ElectronDev
    ElectronDev --> Concurrently
    ViteDev --> Concurrently
    
    GuiSrc --> ViteBuild
    ViteBuild --> Vite
    ViteBuild --> DistFiles
    DistFiles --> ElectronProd
    ElectronSrc --> ElectronProd
    AppSrc --> ElectronProd
```

**Build Pipeline Flow**

The build system separates the Electron main process (Node.js backend) from the React renderer process (GUI frontend):

1. **Main Process**: Electron loads `src/electron/main.js` directly as ES modules. No bundling or compilation occurs for backend code - it runs directly in Node.js.

2. **Renderer Process**: Vite compiles the React application from `src/gui/` with:
   - React plugin for JSX transformation
   - Tailwind CSS via Vite plugin
   - Less compilation for Ant Design component styles
   - Monaco Editor integration for code editing components

3. **Shared Code**: The `src/app/` directory contains modules used by both processes. Backend code imports these directly; frontend code imports them through Vite's bundling.

4. **Chrome Extension**: The `src/chrome-extension/` code is loaded directly by Chromium without any build step.

Sources: [package.json:1-48]()

---

## Project Structure Overview

```mermaid
graph TB
    subgraph "Root Directory"
        PackageJson["package.json<br/>Dependencies, scripts, aliases"]
        SrcRoot["src/<br/>All source code"]
    end
    
    subgraph "src/"
        Electron["electron/<br/>Main process (Node.js)"]
        Gui["gui/<br/>Renderer process (React)"]
        App["app/<br/>Shared business logic"]
        Extension["chrome-extension/<br/>Browser extension code"]
    end
    
    subgraph "src/electron/"
        MainJs["main.js<br/>Application entry point"]
        Preload["preload.js<br/>IPC bridge"]
    end
    
    subgraph "src/gui/"
        AppJsx["App.jsx<br/>React root component"]
        Modules["modules/<br/>network, memory, automation"]
        Components["components/<br/>UI components"]
        Utils["utils.js<br/>Frontend utilities"]
    end
    
    subgraph "src/app/"
        SettingsMgr["settings-manager.js<br/>Configuration storage"]
        PagesMgr["pages-manager.js<br/>Browser page tracking"]
        IdMgr["id-manager.js<br/>Unique ID generation"]
        NetworkMod["network/<br/>Request interception"]
        MemoryMod["memory/<br/>Heap analysis"]
        AutoMod["automation/<br/>Script execution"]
        Tests["tests/<br/>Test utilities and fixtures"]
    end
    
    PackageJson --> SrcRoot
    SrcRoot --> Electron
    SrcRoot --> Gui
    SrcRoot --> App
    SrcRoot --> Extension
    
    Electron --> MainJs
    Electron --> Preload
    
    Gui --> AppJsx
    Gui --> Modules
    Gui --> Components
    Gui --> Utils
    
    App --> SettingsMgr
    App --> PagesMgr
    App --> IdMgr
    App --> NetworkMod
    App --> MemoryMod
    App --> AutoMod
    App --> Tests
    
    MainJs -.imports.-> SettingsMgr
    MainJs -.imports.-> PagesMgr
    MainJs -.imports.-> NetworkMod
    MainJs -.imports.-> MemoryMod
    MainJs -.imports.-> AutoMod
    
    AppJsx -.imports.-> Modules
    Modules -.imports via IPC.-> NetworkMod
```

**Directory Responsibilities**

- **`src/electron/`**: Main process code that runs in Node.js. Contains `main.js` (application orchestrator) and `preload.js` (IPC security bridge).

- **`src/gui/`**: Renderer process code running in Chromium. React components, UI modules, and frontend utilities.

- **`src/app/`**: Shared business logic modules accessed by both processes. Contains the three core functional modules (Network, Memory, Automation) and shared managers.

- **`src/chrome-extension/`**: Extension code injected into the controlled Chromium instance for enhanced page coordination.

For detailed breakdown of each directory and file, see [Project Structure](#12.1).

Sources: [package.json:1-48](), [src/gui/App.jsx:1-201]()

---

## Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant NPM as npm run dev
    participant Vite as Vite Dev Server
    participant Electron as Electron Process
    participant Browser as Chromium
    
    Dev->>NPM: Start development
    NPM->>Vite: npm run react-dev
    NPM->>Electron: npm run electron-dev
    
    Note over Vite: Compile React app<br/>Start HMR server :5173
    Vite-->>NPM: Ready
    
    Note over Electron: Set ELECTRON_DEV=true<br/>Load main.js
    Electron->>Vite: Request index.html
    Vite-->>Electron: Serve React app
    
    Electron->>Browser: Launch Puppeteer browser
    Note over Browser: Load chrome-extension/<br/>Create CDP sessions
    
    Browser-->>Electron: Browser ready
    Electron-->>NPM: Application running
    
    Dev->>Vite: Edit React component
    Note over Vite: Detect change<br/>HMR update
    Vite->>Electron: Push update
    Note over Electron: Renderer hot reload<br/>State preserved
    
    Dev->>Electron: Edit main.js
    Note over Dev: Manual restart required
    Dev->>NPM: Ctrl+C, restart dev
```

**Hot Module Replacement (HMR)**

Changes to React components and frontend code trigger instant updates without restarting the application. Vite's HMR system preserves application state during updates.

**Main Process Changes**

Modifications to `src/electron/main.js` or `src/app/` modules require restarting the development process. The main Electron process does not support hot reloading.

**Debugging**

- **Renderer Process**: Open Chromium DevTools in the Electron window (standard web debugging)
- **Main Process**: Use `--inspect` flag with Node.js or attach VSCode debugger
- **Puppeteer Browser**: DevTools auto-open for the controlled browser with `--auto-open-devtools-for-tabs`

Sources: [package.json:9-16]()

---

## Testing Infrastructure

Wirebrowser includes test utilities for module testing with Puppeteer integration:

```mermaid
graph TB
    subgraph "Test Utilities"
        TestUtils["test-utils.js<br/>Testing helper functions"]
        PatchModule["patchModule(module, listeners)<br/>Setup test environment"]
        RunHttpServer["runHttpServer(port, htmlPath)<br/>Local test server"]
        CompareObjects["compareObjects(obj1, obj2)<br/>Deep equality check"]
    end
    
    subgraph "Test Environment Setup"
        Browser["Puppeteer Browser<br/>Headless: false<br/>Extension loaded"]
        UIEvents["TestUIEvents<br/>Mock IPC system"]
        PagesMgr["PagesManager<br/>Track test pages"]
    end
    
    subgraph "Test Fixtures"
        HTMLFiles["tests/html/<br/>heap-search-snapshot.html<br/>memory analysis test pages"]
    end
    
    TestUtils --> PatchModule
    TestUtils --> RunHttpServer
    TestUtils --> CompareObjects
    
    PatchModule --> Browser
    PatchModule --> UIEvents
    PatchModule --> PagesMgr
    
    RunHttpServer --> HTMLFiles
    Browser --> HTMLFiles
```

**Test Utilities API** [src/app/tests/test-utils.js:1-160]()

| Function | Purpose | Usage |
|----------|---------|-------|
| `patchModule(module, uiEventListeners)` | Initializes a module with test infrastructure | Sets up `browser`, `pagesManager`, and mock `uiEvents` |
| `runHttpServer(port, htmlPath)` | Starts local HTTP server for test HTML | Serves test fixtures from `tests/html/` directory |
| `compareObjects(obj1, obj2)` | Deep structural comparison | Normalizes key order and serializes for comparison |
| Color functions (`green`, `red`, `yellow`, `cyan`) | Terminal output formatting | Test result visualization |

**Test HTML Fixtures**

Test pages in `src/app/tests/html/` provide controlled environments for testing memory analysis features. For example, [src/app/tests/html/heap-search-snapshot.html:1-147]() creates diverse data structures for testing heap snapshot search with classes, Maps, Sets, cyclic references, and DOM elements.

For comprehensive testing documentation, see [Testing](#12.3).

Sources: [src/app/tests/test-utils.js:1-160](), [src/app/tests/html/heap-search-snapshot.html:1-147]()

---

## Code Quality Tools

### Linting

ESLint 9.36.0 is configured with React-specific rules [package.json:18-26]():

```bash
npm run lint         # Check all src/**/*.{js,jsx} files
npm run lint-quiet   # Only show errors, suppress warnings
```

**ESLint Plugins**:
- `eslint-plugin-react`: React component best practices
- `eslint-plugin-react-hooks`: Hooks rules enforcement
- `eslint-plugin-jsx-a11y`: Accessibility checks for JSX

### Code Organization Principles

**Module Isolation**: Each functional module (Network, Memory, Automation) is self-contained in `src/app/` with minimal coupling.

**Shared Infrastructure**: Common functionality (Settings Manager, Pages Manager, ID Manager) is centralized and used by all modules.

**Event-Driven Communication**: All main-to-renderer communication flows through the UI Events bus to maintain loose coupling.

**Type Safety Through Structure**: While not using TypeScript, the codebase maintains strong structural patterns with documented data models (e.g., Request/Response models in Network module).

Sources: [package.json:14-26]()

---

## Extending Wirebrowser

### Adding a New Module

New functional modules follow the established pattern:

1. Create module directory in `src/app/your-module/`
2. Implement module entry point with `init(browser, settings, pagesManager, uiEvents)` function
3. Register module in `src/electron/main.js` initialization sequence
4. Create corresponding React UI in `src/gui/modules/your-module/`
5. Add module tab to `App.jsx` tabItems array [src/gui/App.jsx:59-86]()

**Required Module Interface**:
```javascript
export default {
  init: async (browser, settings, pagesManager, uiEvents) => {
    // Setup module listeners
    uiEvents.on('yourModule.action', async (data) => {
      // Handle action
      uiEvents.dispatch('yourModule.result', result);
    });
  }
}
```

### Adding UI Components

React components in `src/gui/components/` should:
- Use Ant Design components for consistency
- Access global state via `GlobalContext` [src/gui/App.jsx:146]()
- Communicate with backend via `dispatchGlobalApiEvent` utility
- Follow the resizable panel pattern using `react-resizable-panels`

### Working with the Event System

All backend-to-frontend communication uses the IPC event system:

**Backend Dispatch** (from modules):
```javascript
uiEvents.dispatch('eventName', data);
```

**Frontend Listener** (in React components):
```javascript
useEffect(() => {
  const handler = (e) => {
    const data = e.detail.data;
    // Handle event
  };
  window.addEventListener('api.eventName', handler);
  return () => window.removeEventListener('api.eventName', handler);
}, []);
```

For architecture details, see [State Management](#3.3).

Sources: [src/gui/App.jsx:1-201](), [package.json:1-48]()

---

## Development Resources

### Additional Documentation

- **Module System**: See [Module System](#3.2) for integration patterns
- **Settings Management**: See [Settings and Configuration](#9) for configuration system
- **Network Module**: See [Network Interceptor](#4) for request/response handling
- **Memory Module**: See [Memory Analysis](#5) for heap inspection features
- **Automation Module**: See [Automation](#6) for script execution system

### Key Files to Understand

| File | Purpose | Critical for |
|------|---------|--------------|
| `src/electron/main.js` | Application orchestrator | Overall flow, module initialization |
| `src/gui/App.jsx` | React root component | UI structure, state management |
| `src/app/settings-manager.js` | Configuration system | Understanding settings flow |
| `src/app/pages-manager.js` | Browser page tracking | Page/tab management |
| `package.json` | Dependencies and scripts | Build system, dependencies |

### Common Development Tasks

**Adding a Dependency**:
```bash
npm install package-name           # Runtime dependency
npm install -D package-name        # Development dependency
```

**Updating Dependencies**:
```bash
npm update                         # Update all to latest allowed
npm outdated                       # Check for newer versions
```

**Building for Distribution**: Currently manual - copy built files and Electron main process code. Future versions may include electron-builder configuration.

Sources: [package.json:1-48](), [src/gui/App.jsx:1-201]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page documents the physical organization of the Wirebrowser codebase, including directory layout, key files, module structure, and build configuration. For information about the logical architecture and how components interact, see [Architecture](#3). For details on individual modules, see [Network Interceptor](#4), [Memory Analysis](#5), and [Automation](#6).

## Overview

Wirebrowser is an Electron-based application with the following structural characteristics:

- **Application Framework**: Electron 30.x with separate main and renderer processes
- **UI Framework**: React 19.x with Vite as the build tool
- **Module System**: ES modules (`"type": "module"` in package.json)
- **Language**: Plain JavaScript (no TypeScript)
- **Path Aliases**: `#src/*` maps to `./src/*` for import resolution

The codebase follows a clear separation between backend logic (main process), frontend UI (renderer process), and shared utilities.

**Sources**: [package.json:1-48]()

## Root Directory Structure

```mermaid
graph TB
    root["/ (project root)"]
    
    root --> src["src/"]
    root --> docs["docs/"]
    root --> pkg["package.json"]
    root --> readme["README.md"]
    root --> vite["vite.config.js"]
    root --> eslint["eslint.config.js"]
    root --> tailwind["tailwind.config.js"]
    
    src --> electron["electron/"]
    src --> gui["gui/"]
    src --> modules["modules/"]
    src --> utils["utils/"]
    src --> defaults["defaults.js"]
    
    electron --> main["main.js"]
    electron --> extension["wirebrowser_background.js"]
    
    gui --> app["App.jsx"]
    gui --> components["components/"]
    
    modules --> network["network/"]
    modules --> memory["memory/"]
    modules --> automation["automation/"]
    modules --> apicollection["apicollection/"]
    modules --> tools["tools/"]
    
    style main fill:#e1f5ff
    style app fill:#ffe1e1
    style defaults fill:#e1ffe1
```

**Sources**: [package.json:4](), [README.md:1-185]()

## Source Directory Organization

The `src/` directory contains all application source code, organized by functional area:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `src/electron/` | Electron main process, browser orchestration | `main.js`, `wirebrowser_background.js` |
| `src/gui/` | React UI components and application shell | `App.jsx`, `Console.jsx`, `Settings.jsx` |
| `src/modules/` | Core functional modules (Network, Memory, Automation, etc.) | Module-specific subdirectories |
| `src/utils/` | Shared utility functions and helpers | Various utility files |
| `src/defaults.js` | Default configuration values | Single configuration file |

### Electron Main Process

```mermaid
graph LR
    subgraph "src/electron/"
        main["main.js<br/>Entry Point"]
        
        main --> browser["Browser Launch<br/>Puppeteer Setup"]
        main --> ipc["IPC Handlers<br/>UI Events Bus"]
        main --> managers["Core Managers"]
        main --> moduleInit["Module Initialization"]
        
        managers --> settings["SettingsManager"]
        managers --> pages["PagesManager"]
        managers --> idmgr["IdManager"]
        
        moduleInit --> netMod["Network Module"]
        moduleInit --> memMod["Memory Module"]
        moduleInit --> autoMod["Automation Module"]
        
        extension["wirebrowser_background.js<br/>Chrome Extension"]
    end
    
    style main fill:#e1f5ff
```

The main process entry point is [src/electron/main.js](), which orchestrates:
- Electron window creation and lifecycle
- Puppeteer browser instance initialization
- Core manager instantiation (Settings, Pages, ID)
- Module loading and initialization
- IPC event routing between renderer and modules

The Chrome extension [src/electron/wirebrowser_background.js]() runs inside the Chromium instance to facilitate page coordination and extended browser control.

**Sources**: [README.md:1-185](), package.json references to main entry point

### GUI Components

```mermaid
graph TB
    subgraph "src/gui/"
        app["App.jsx<br/>Root Component"]
        
        app --> console["Console.jsx"]
        app --> settings["Settings.jsx"]
        app --> modules["Module UIs"]
        
        modules --> networkUI["NetworkUI.jsx"]
        modules --> memoryUI["MemoryUI.jsx"]
        modules --> automationUI["AutomationUI.jsx"]
        modules --> apicollUI["APICollectionUI.jsx"]
        modules --> toolsUI["ToolsUI.jsx"]
        
        components["components/<br/>Shared UI Components"]
        components --> reqEditor["RequestEditor.jsx"]
        components --> grid["Grid components"]
        components --> modal["Modal components"]
    end
    
    style app fill:#ffe1e1
```

The React application is rooted in [src/gui/App.jsx](), which renders:
- Main layout and navigation
- Console for logging and output
- Settings modal
- Module-specific UI panels

Shared UI components in `src/gui/components/` provide reusable functionality across modules, such as the RequestEditor for HTTP request manipulation.

**Sources**: [README.md:149-154](), high-level diagrams showing React GUI structure

## Module Organization

Each functional module follows a consistent internal structure:

```mermaid
graph TB
    subgraph "src/modules/[module-name]/"
        index["index.js<br/>Module Entry"]
        models["models.js<br/>Data Models"]
        handlers["handlers.js<br/>Event Handlers"]
        utils["utils.js<br/>Module Utilities"]
        ui["UI.jsx<br/>React Component"]
    end
    
    index --> models
    index --> handlers
    handlers --> utils
    ui --> models
```

### Network Module

Location: `src/modules/network/`

Key components:
- Request/Response models for HTTP traffic representation
- Interception logic using CDP and Puppeteer
- Block/modify/replay actions
- RequestEditor UI for request manipulation

See [Network Interceptor](#4) for detailed documentation.

### Memory Module

Location: `src/modules/memory/`

Key components:
- Live object search using Runtime domain
- Heap snapshot capture and parsing
- BDHS (Breakpoint-Driven Heap Search) temporal analysis
- Object similarity engine with multiple algorithms (Jaccard, Dice, SimHash)

See [Memory Analysis](#5) for detailed documentation.

### Automation Module

Location: `src/modules/automation/`

Key components:
- Script execution contexts (browser-side and Node-side)
- Auto-exec injection points (`created`, `before-load`, `after-load`)
- BrowserUtils and PptrUtils helper libraries
- Variable substitution system

See [Automation](#6) for detailed documentation.

### API Collection Module

Location: `src/modules/apicollection/`

Provides Postman-style request organization, storage, and execution with variable support.

See [API Collection](#7) for detailed documentation.

### Tools Module

Location: `src/modules/tools/`

Contains utility tools for encoding/decoding, JWT manipulation, and other debugging helpers.

See [Tools](#8) for detailed documentation.

**Sources**: High-level module diagrams, README module descriptions

## Core Infrastructure

```mermaid
graph LR
    subgraph "Core Managers"
        settings["SettingsManager<br/>src/modules/settings/"]
        pages["PagesManager<br/>src/modules/pages/"]
        idmgr["IdManager<br/>src/modules/id/"]
    end
    
    subgraph "Shared Utilities"
        defaults["defaults.js<br/>Configuration Defaults"]
        utils["src/utils/<br/>Helper Functions"]
    end
    
    subgraph "Event System"
        uievents["UI Events Bus<br/>IPC Communication"]
    end
    
    settings --> defaults
    pages --> idmgr
    
    settings -.provides config.-> modules["All Modules"]
    pages -.tracks pages.-> modules
    idmgr -.generates IDs.-> modules
    
    uievents -.routes events.-> modules
    
    style settings fill:#e1ffe1
    style uievents fill:#fff4e1
```

### SettingsManager

Manages application configuration with persistence via lowdb:
- Global browser settings (launch args, data directory)
- Module-specific settings (interception rules, script configurations)
- User-defined variables for automation

Default values are defined in [src/defaults.js]().

### PagesManager

Tracks all browser pages/tabs:
- Maps `tabId` (integer) to Puppeteer `Page` objects
- Maintains CDP session references
- Provides page lookup for module operations

### IdManager

Generates unique identifiers for:
- Network requests/responses
- Memory search operations
- Automation script executions

### UI Events Bus

Handles bidirectional IPC communication:
- Renderer → Main: User actions, settings changes, module commands
- Main → Renderer: Status updates, results, logs

Events follow a namespaced pattern: `module.action` (e.g., `network.newRequest`, `memory.searchComplete`).

**Sources**: High-level architecture diagrams showing core managers and event bus

## Configuration Files

### package.json

[package.json:1-48]()

Key configuration:
- `"main": "electron/main.js"` - Electron entry point (note: actual path is `src/electron/main.js`)
- `"type": "module"` - ES modules enabled
- `"imports": { "#src/*": "./src/*" }` - Path alias for cleaner imports

Scripts:
- `wirebrowser` - Launch production application
- `dev` - Run development environment with hot reload
- `build` - Build React frontend with Vite
- `lint` - Run ESLint on source files

### vite.config.js

Configures Vite for React compilation:
- React plugin for JSX transformation
- TailwindCSS integration via `@tailwindcss/vite`
- Build output directory
- Development server settings

### Dependencies

**Runtime Dependencies** ([package.json:32-47]()):
- `electron` (30.x) - Application framework
- `puppeteer` (24.x) - Browser automation and CDP interface
- `react` (19.x) / `react-dom` - UI framework
- `antd` (5.x) - UI component library
- `ag-grid-react` - Data grid for request/response tables
- `@monaco-editor/react` - Code editor for scripts
- `lowdb` (7.x) - JSON file-based database for settings
- `got` (14.x) - HTTP client for API requests
- `shell-quote` - Command-line parsing
- `buffer` - Node.js Buffer polyfill for browser context

**Development Dependencies** ([package.json:18-31]()):
- `vite` (5.x) - Build tool and dev server
- `eslint` (9.x) - Linting with React plugins
- `concurrently` - Run multiple npm scripts
- `tailwindcss` (4.x) - CSS framework
- `less` - CSS preprocessor for Ant Design

**Sources**: [package.json:1-48]()

## Entry Points and Execution Flow

```mermaid
sequenceDiagram
    participant npm
    participant electron as Electron Process
    participant main as main.js
    participant browser as Puppeteer Browser
    participant renderer as React App (App.jsx)
    
    npm->>electron: npm run wirebrowser
    electron->>main: Load src/electron/main.js
    main->>main: Initialize SettingsManager
    main->>main: Initialize PagesManager, IdManager
    main->>browser: Launch Chromium with extension
    main->>main: Initialize modules<br/>(Network, Memory, Automation)
    main->>main: Setup IPC handlers
    main->>renderer: Create Electron window
    renderer->>renderer: Load React app from built files
    renderer->>main: Request initial state via IPC
    main->>renderer: Send settings, module data
    
    Note over renderer,main: Application ready for user interaction
```

### Production Execution

```bash
npm run wirebrowser
```

1. Electron launches [src/electron/main.js]()
2. Main process initializes core managers
3. Puppeteer launches Chromium with extension loaded
4. Modules initialize and register IPC handlers
5. Electron window created, loads React app
6. UI connects to backend via IPC

### Development Execution

```bash
npm run dev
```

Runs two concurrent processes:
1. `vite` - Development server on port 5173 with hot module reload
2. `electron` with `ELECTRON_DEV=true` - Loads React app from Vite dev server instead of built files

**Sources**: [package.json:9-16]()

## Build Output

The `npm run build` command produces:
- Compiled React application in `dist/` directory
- Bundled JavaScript with code splitting
- Optimized assets (CSS, images)
- Source maps for debugging

The built files are loaded by Electron's renderer process in production mode.

**Sources**: [package.json:13](), Vite configuration

## Import Patterns

The codebase uses ES module imports with the `#src/*` alias:

```javascript
// Instead of relative paths:
import { SettingsManager } from '../../../modules/settings/index.js'

// Use alias:
import { SettingsManager } from '#src/modules/settings/index.js'
```

This alias is configured in [package.json:6-8]() and simplifies imports across the deeply nested module structure.

**Sources**: [package.json:6-8]()

## File Naming Conventions

| Pattern | Purpose | Examples |
|---------|---------|----------|
| `*.jsx` | React components | `App.jsx`, `NetworkUI.jsx`, `Console.jsx` |
| `*.js` | JavaScript modules, utilities, Node.js code | `main.js`, `defaults.js`, `utils.js` |
| `index.js` | Module entry point | `src/modules/network/index.js` |
| `models.js` | Data model definitions | Request/Response models |
| `handlers.js` | Event handler functions | IPC event handlers |
| `*_background.js` | Chrome extension background script | `wirebrowser_background.js` |

The codebase does not use TypeScript (`.ts`/`.tsx`) files - all code is plain JavaScript with JSDoc comments for documentation where needed.

**Sources**: [README.md:151-154](), package.json showing no TypeScript dependencies

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a detailed explanation of Wirebrowser's external dependencies, their purposes, and how they integrate into the application architecture. The focus is on production dependencies that are bundled with the application, as well as development dependencies used for building and maintaining the codebase.

For information about the overall project structure and file organization, see [Project Structure](#12.1). For testing-related dependencies and utilities, see [Testing](#12.3).

---

## Overview

Wirebrowser relies on a carefully selected set of external packages to provide its core functionality. Dependencies fall into four main categories:

1. **Application Framework**: Electron and Puppeteer for browser control
2. **UI Framework**: React, Ant Design, and supporting UI libraries
3. **Data Management**: lowdb for persistent storage, got for HTTP requests
4. **Development Tools**: Vite, ESLint, and build utilities

All dependencies are managed through npm and defined in [package.json:1-48]().

---

## Dependency Map

```mermaid
graph TB
    subgraph "Application Core"
        electron["electron<br/>v30.0.0"]
        puppeteer["puppeteer<br/>v24.17.1"]
        browsers["@puppeteer/browsers<br/>v2.10.13"]
    end
    
    subgraph "UI Framework"
        react["react<br/>v19.1.1"]
        reactdom["react-dom<br/>v19.1.1"]
        antd["antd<br/>v5.27.1"]
        v5patch["@ant-design/v5-patch-for-react-19<br/>v1.0.3"]
    end
    
    subgraph "UI Components"
        monaco["@monaco-editor/react<br/>v4.7.0"]
        aggrid["ag-grid-react<br/>v34.1.2"]
        panels["react-resizable-panels<br/>v3.0.5"]
    end
    
    subgraph "Data & Network"
        lowdb["lowdb<br/>v7.0.1"]
        got["got<br/>v14.4.8"]
        buffer["buffer<br/>v6.0.3"]
        shellquote["shell-quote<br/>v1.8.3"]
    end
    
    subgraph "Styling"
        tailwind["tailwindcss<br/>v4.1.12"]
        tailwindvite["@tailwindcss/vite<br/>v4.1.16"]
    end
    
    subgraph "Build Tools"
        vite["vite<br/>v5.0.0"]
        vitereact["@vitejs/plugin-react<br/>v4.0.0"]
        concurrently["concurrently<br/>v9.0.0"]
    end
    
    electron --> App[Wirebrowser Main Process]
    puppeteer --> App
    browsers --> puppeteer
    
    react --> UI[Wirebrowser UI]
    reactdom --> UI
    antd --> UI
    v5patch --> antd
    v5patch --> react
    
    monaco --> UI
    aggrid --> UI
    panels --> UI
    
    lowdb --> App
    got --> App
    buffer --> App
    shellquote --> App
    
    tailwind --> UI
    tailwindvite --> vite
    
    vite --> Build[Build Process]
    vitereact --> Build
    concurrently --> Build
```

**Sources:** [package.json:32-47](), [package-lock.json:1-40]()

---

## Core Application Dependencies

### electron (v30.0.0)

**Purpose**: Provides the cross-platform desktop application framework that wraps the entire Wirebrowser application.

**Key Features Used**:
- Main process (Node.js backend) for application orchestration
- Renderer process for React UI
- IPC (Inter-Process Communication) between main and renderer
- Native system integration (menus, dialogs, tray)
- BrowserWindow creation and management

**Integration Points**: Electron serves as the entry point for the entire application at [src/electron/main.js](). The main process manages settings, pages, and all functional modules (Network, Memory, Automation).

**Sources:** [package.json:39](), [package-lock.json:441-461]()

---

### puppeteer (v24.17.1)

**Purpose**: Core browser automation library that provides programmatic control over Chromium through the Chrome DevTools Protocol (CDP).

**Key Features Used**:
- Chromium browser lifecycle management
- CDP session establishment and management
- Page creation and navigation
- JavaScript execution in browser contexts
- Network interception and monitoring
- Heap profiling and memory analysis

**Integration Points**: Puppeteer is initialized in the main process and provides the `browser` instance used throughout the codebase. All browser control operations (pages, CDP sessions, script execution) flow through Puppeteer's API.

**Key Dependency**: Puppeteer includes `@puppeteer/browsers` (v2.10.13) for downloading and managing Chromium binaries.

**Sources:** [package.json:42](), [package-lock.json:1277-1297]()

---

### lowdb (v7.0.1)

**Purpose**: Lightweight JSON database for persistent storage of application settings and state.

**Key Features Used**:
- File-based JSON storage
- Synchronous read/write operations
- Simple key-value data model
- Automatic file persistence

**Integration Points**: Used by the Settings Manager to persist user configuration, including:
- Browser launch settings
- Network interception rules
- Automation scripts configuration
- Module-specific preferences

The database file is typically stored in the user's application data directory.

**Sources:** [package.json:41](), [package-lock.json:19]()

---

### got (v14.4.8)

**Purpose**: HTTP request library with advanced features for making external API calls.

**Key Features Used**:
- Promise-based HTTP/HTTPS requests
- Request/response streaming
- Automatic retry logic
- Timeout handling
- Redirect following

**Integration Points**: Used in the Network module for request replay functionality and for making HTTP requests outside of the browser context. Provides more control than browser-based fetch for certain network operations.

**Sources:** [package.json:40](), [package-lock.json:18]()

---

## UI Framework Dependencies

```mermaid
graph LR
    subgraph "React Ecosystem"
        React["react<br/>v19.1.1<br/>Core library"]
        ReactDOM["react-dom<br/>v19.1.1<br/>DOM renderer"]
        V5Patch["@ant-design/v5-patch-for-react-19<br/>v1.0.3<br/>Compatibility layer"]
    end
    
    subgraph "Component Libraries"
        AntD["antd<br/>v5.27.1<br/>Primary UI framework"]
        Monaco["@monaco-editor/react<br/>v4.7.0<br/>Code editor"]
        AgGrid["ag-grid-react<br/>v34.1.2<br/>Data grid"]
        Panels["react-resizable-panels<br/>v3.0.5<br/>Layout system"]
    end
    
    React --> ReactDOM
    ReactDOM --> App["App.jsx<br/>Main UI component"]
    V5Patch --> React
    V5Patch --> AntD
    
    AntD --> App
    Monaco --> App
    AgGrid --> App
    Panels --> App
```

**Sources:** [package.json:33-37,43-45]()

---

### react & react-dom (v19.1.1)

**Purpose**: Core UI framework for building the Wirebrowser user interface.

**Key Features Used**:
- Component-based architecture
- Hooks for state management (useState, useEffect, useContext, etc.)
- Virtual DOM for efficient rendering
- Event handling system
- JSX syntax support

**Integration Points**: The entire UI is built as React components starting from `src/App.jsx`. All UI modules (Network, Memory, Automation, API Collection, Tools) are React components that communicate with the main process via IPC.

**Sources:** [package.json:43-44](), [package-lock.json:21-22]()

---

### antd (v5.27.1) & @ant-design/v5-patch-for-react-19

**Purpose**: Ant Design is the primary UI component library providing a comprehensive set of production-ready components.

**Components Used Extensively**:
- **Layout**: Layout, Sider, Header, Content
- **Navigation**: Menu, Tabs, Dropdown
- **Data Display**: Table, Tree, Descriptions, Tag, Badge
- **Data Entry**: Form, Input, Select, Checkbox, Switch, Button
- **Feedback**: Modal, Message, Notification, Spin
- **Other**: Tooltip, Popover, Drawer

**Compatibility Note**: The `@ant-design/v5-patch-for-react-19` package provides compatibility between Ant Design v5 and React 19, which introduced breaking changes in the React rendering API.

**Integration Points**: Ant Design components are used throughout the UI layer. The application uses Ant Design's theming system for dark mode support and consistent styling.

**Sources:** [package.json:33,37](), [package-lock.json:138-151]()

---

### @monaco-editor/react (v4.7.0)

**Purpose**: React wrapper for the Monaco Editor, the same code editor that powers VS Code.

**Key Features Used**:
- Syntax highlighting for JavaScript, JSON, curl commands
- Code completion and IntelliSense
- Multi-line editing with syntax validation
- Theme support (integrated with application theme)
- Read-only mode for viewing code

**Integration Points**: Used in multiple places:
- **Request Editor**: For editing HTTP request bodies (JSON, text, etc.)
- **Automation Module**: For writing and editing browser-side and Puppeteer scripts
- **Console**: For displaying formatted output

**Sources:** [package.json:34](), [package-lock.json:1254-1275]()

---

### ag-grid-react (v34.1.2)

**Purpose**: High-performance data grid component for displaying large datasets with sorting, filtering, and selection.

**Key Features Used**:
- Virtual scrolling for performance with large datasets
- Column sorting and filtering
- Row selection and multi-select
- Custom cell renderers
- Export functionality
- Column resizing and reordering

**Integration Points**: Used primarily in the **Network module** for displaying captured HTTP requests and responses in a tabular format. The grid allows users to efficiently browse through hundreds or thousands of network requests with instant filtering and sorting.

**Sources:** [package.json:36](), [package-lock.json:2201-2229]()

---

### react-resizable-panels (v3.0.5)

**Purpose**: Provides resizable panel layouts for creating flexible, user-adjustable UI sections.

**Key Features Used**:
- Horizontal and vertical panel groups
- Draggable splitters for resizing
- Collapsible panels
- Persistent panel sizes (via localStorage)
- Minimum/maximum size constraints

**Integration Points**: Used to create the main application layout with resizable sections for:
- Network request list vs. request details
- Memory analysis sections
- Console visibility toggle
- Module-specific layouts

**Sources:** [package.json:45](), [package-lock.json:23]()

---

## Styling Dependencies

### tailwindcss & @tailwindcss/vite (v4.1.12 / v4.1.16)

**Purpose**: Utility-first CSS framework for rapid UI development with consistent spacing, colors, and responsive design.

**Key Features Used**:
- Utility classes for layout, spacing, colors, typography
- Dark mode support through CSS variables
- Responsive design utilities
- Custom configuration for theme extension
- Vite plugin for seamless integration

**Integration Points**: Tailwind utilities are used throughout React components for styling. The framework works alongside Ant Design, with Tailwind handling custom layouts and Ant Design providing structured components.

**Configuration**: Tailwind is configured to work with Vite through the `@tailwindcss/vite` plugin, enabling JIT (Just-In-Time) compilation of CSS utilities.

**Sources:** [package.json:29,35](), [package-lock.json:1781-2037]()

---

## Utility Dependencies

### buffer (v6.0.3)

**Purpose**: Polyfill for Node.js Buffer API in browser contexts.

**Why Needed**: Wirebrowser's renderer process (browser context) sometimes needs to handle binary data or Node.js-style buffers when communicating with the main process or processing HTTP response bodies. This package provides the Buffer API in browser environments where it's not natively available.

**Sources:** [package.json:38](), [package-lock.json:16]()

---

### shell-quote (v1.8.3)

**Purpose**: Parse and quote shell commands safely, preventing command injection vulnerabilities.

**Key Features Used**:
- Quote/escape arguments for shell execution
- Parse shell command strings
- Handle special characters and spaces

**Integration Points**: Used when constructing curl commands for HTTP request export functionality. Ensures that headers, URLs, and request bodies are properly escaped for safe shell execution.

**Sources:** [package.json:46](), [package-lock.json:24]()

---

## Development Dependencies

```mermaid
graph TB
    subgraph "Build Pipeline"
        Vite["vite<br/>v5.0.0<br/>Build tool & dev server"]
        ViteReact["@vitejs/plugin-react<br/>v4.0.0<br/>React support"]
        Autoprefixer["autoprefixer<br/>v10.4.21<br/>CSS vendor prefixes"]
    end
    
    subgraph "Development Workflow"
        Concurrently["concurrently<br/>v9.0.0<br/>Run main + renderer"]
        CrossEnv["cross-env<br/>v10.1.0<br/>Environment variables"]
    end
    
    subgraph "Code Quality"
        ESLint["eslint<br/>v9.36.0<br/>Linter"]
        ESLintReact["eslint-plugin-react<br/>v7.37.5"]
        ESLintHooks["eslint-plugin-react-hooks<br/>v6.1.0"]
        ESLintA11y["eslint-plugin-jsx-a11y<br/>v6.10.2"]
    end
    
    subgraph "Styling Tools"
        Less["less<br/>v4.4.1<br/>CSS preprocessor"]
        LessLoader["less-loader<br/>v12.3.0<br/>Webpack integration"]
    end
    
    Vite --> Build[Production Bundle]
    ViteReact --> Vite
    Autoprefixer --> Vite
    
    Concurrently --> DevProcess[Development Mode]
    CrossEnv --> DevProcess
    
    ESLint --> CodeQuality[Code Quality Checks]
    ESLintReact --> ESLint
    ESLintHooks --> ESLint
    ESLintA11y --> ESLint
    
    Less --> Styling[Ant Design Customization]
    LessLoader --> Less
```

**Sources:** [package.json:18-30]()

---

### vite (v5.0.0)

**Purpose**: Next-generation frontend build tool providing fast development server and optimized production builds.

**Key Features Used**:
- Lightning-fast HMR (Hot Module Replacement) during development
- ES module-based development server
- Optimized production builds with code splitting
- Plugin ecosystem (React, Tailwind, etc.)
- Built-in TypeScript support

**Integration Points**: Vite is configured to build the renderer process (React UI). During development, it runs the dev server on a specific port, which Electron's renderer process loads. For production, it creates optimized bundles.

**Build Scripts**:
- `npm run react-dev` - Starts Vite dev server
- `npm run build` - Creates production build

**Sources:** [package.json:30](), [package-lock.json:30]()

---

### @vitejs/plugin-react (v4.0.0)

**Purpose**: Official Vite plugin for React development with Fast Refresh support.

**Key Features**:
- Fast Refresh for instant component updates
- JSX transformation using Babel
- React DevTools integration
- Automatic JSX runtime injection

**Sources:** [package.json:19](), [package-lock.json:2157-2177]()

---

### concurrently (v9.0.0)

**Purpose**: Run multiple npm scripts simultaneously during development.

**Usage**: The `npm run dev` script uses concurrently to run both the Vite dev server (renderer process) and Electron main process in parallel, enabling full-stack development with a single command.

```bash
# From package.json
"dev": "concurrently --handle-input \"npm run react-dev\" \"npm run electron-dev\""
```

**Sources:** [package.json:21](), [package.json:12]()

---

### cross-env (v10.1.0)

**Purpose**: Cross-platform environment variable setter for npm scripts.

**Usage**: Ensures environment variables like `ELECTRON_DEV=true` work consistently across Windows, macOS, and Linux.

```bash
# From package.json
"electron-dev": "cross-env ELECTRON_DEV=true electron ./src/electron/main.js"
```

**Sources:** [package.json:22](), [package.json:11]()

---

### ESLint & Plugins (v9.36.0)

**Purpose**: Static code analysis tool for identifying and fixing problems in JavaScript/JSX code.

**Plugins Used**:
- **eslint-plugin-react** (v7.37.5): React-specific linting rules
- **eslint-plugin-react-hooks** (v6.1.0): Enforces Rules of Hooks
- **eslint-plugin-jsx-a11y** (v6.10.2): Accessibility linting for JSX

**Lint Scripts**:
- `npm run lint` - Full lint with all warnings/errors
- `npm run lint-quiet` - Only show errors, suppress warnings

**Sources:** [package.json:23-26](), [package.json:14-15]()

---

### less & less-loader (v4.4.1 / v12.3.0)

**Purpose**: CSS preprocessor and Webpack loader for compiling Less stylesheets.

**Why Needed**: Ant Design v5 still uses Less for certain customization scenarios, particularly when overriding theme variables or component styles. While Ant Design v5 primarily uses CSS-in-JS, Less support is retained for backward compatibility and advanced theming.

**Sources:** [package.json:27-28](), [package-lock.json:35-36]()

---

## Dependency Relationships and Version Management

### Version Pinning Strategy

Wirebrowser uses caret (`^`) versioning for most dependencies, allowing patch and minor updates:

```json
"electron": "^30.0.0",       // Allows 30.x.x
"puppeteer": "^24.17.1",     // Allows 24.x.x
"react": "^19.1.1",          // Allows 19.x.x
"antd": "^5.27.1"            // Allows 5.x.x
```

**Rationale**: This strategy balances stability with security updates. Major version locks prevent breaking changes while allowing patches.

**Sources:** [package.json:32-47]()

---

### Critical Version Constraints

#### React 19 Compatibility

React 19 introduced significant changes to the rendering API, requiring special handling:

1. **@ant-design/v5-patch-for-react-19** (v1.0.3) bridges Ant Design v5.27.1 with React 19
2. All React-dependent UI libraries must support React 19

**Peer Dependency Tree**:
```
react@19.1.1
├── react-dom@19.1.1
├── antd@5.27.1 (via @ant-design/v5-patch-for-react-19)
├── ag-grid-react@34.3.1
├── @monaco-editor/react@4.7.0
└── react-resizable-panels@3.0.5
```

**Sources:** [package.json:33,43-45](), [package-lock.json:138-151]()

---

#### Puppeteer & Electron Compatibility

Puppeteer bundles its own Chromium version, which must be compatible with Electron's Chromium version:

- **Electron v30** uses Chromium 124
- **Puppeteer v24** uses Chromium 133 (via `@puppeteer/browsers`)

This version mismatch is acceptable because Puppeteer launches its own Chromium instance independent of Electron's embedded Chromium.

**Sources:** [package.json:39,42](), [package-lock.json:441-461,1277-1297]()

---

## Dependency Categories by Module

```mermaid
graph TB
    subgraph "Network Module"
        NetDeps["Dependencies:<br/>• puppeteer (CDP)<br/>• got (HTTP client)<br/>• shell-quote (curl export)"]
    end
    
    subgraph "Memory Module"
        MemDeps["Dependencies:<br/>• puppeteer (CDP HeapProfiler)<br/>• react (UI)<br/>• antd (Table, Tree, Form)"]
    end
    
    subgraph "Automation Module"
        AutoDeps["Dependencies:<br/>• puppeteer (page.evaluate)<br/>• @monaco-editor/react (editor)<br/>• antd (Form, Button)"]
    end
    
    subgraph "Settings Module"
        SettingsDeps["Dependencies:<br/>• lowdb (persistence)<br/>• antd (Modal, Form)<br/>• react (state management)"]
    end
    
    subgraph "UI Shell"
        UIDeps["Dependencies:<br/>• electron (IPC)<br/>• react & react-dom<br/>• antd (Layout, Menu)<br/>• react-resizable-panels<br/>• tailwindcss"]
    end
    
    subgraph "API Collection"
        APIDeps["Dependencies:<br/>• lowdb (storage)<br/>• antd (Tree, Modal)<br/>• @monaco-editor/react (editor)"]
    end
    
    NetDeps --> Core[Core Application]
    MemDeps --> Core
    AutoDeps --> Core
    SettingsDeps --> Core
    UIDeps --> Core
    APIDeps --> Core
```

**Sources:** [package.json:1-48]()

---

## Installation and Updates

### Initial Installation

```bash
# Install all dependencies (production + development)
npm install

# Install production dependencies only
npm install --production
```

Dependencies are installed into `node_modules/` and locked via [package-lock.json:1-289813]().

---

### Updating Dependencies

```bash
# Check for outdated dependencies
npm outdated

# Update to latest allowed versions (respecting ^ constraints)
npm update

# Update specific dependency
npm update <package-name>

# Update to latest major version (breaking changes)
npm install <package-name>@latest
```

**Caution**: Major version updates (especially React, Electron, Puppeteer) should be tested thoroughly as they may introduce breaking changes affecting core functionality.

---

### Security Audits

```bash
# Check for known vulnerabilities
npm audit

# Automatically fix vulnerabilities
npm audit fix

# Force fix (may introduce breaking changes)
npm audit fix --force
```

Regular security audits are recommended, especially for dependencies handling network traffic, browser control, and user data.

**Sources:** [package.json:1-48](), [package-lock.json:1-6]()

---

## Platform-Specific Dependencies

### Optional Dependencies

Some dependencies include platform-specific binaries as optional dependencies:

#### Electron Native Modules
- Platform-specific builds for Windows, macOS, Linux
- Native Node modules compiled for each platform

#### Tailwind CSS Oxide
- Platform-specific Rust binaries for fast CSS processing
- Supported platforms: darwin-arm64, darwin-x64, linux-x64, win32-x64, etc.

**Example from package-lock.json**:
```json
"@tailwindcss/oxide-darwin-arm64": {
    "version": "4.1.16",
    "cpu": ["arm64"],
    "os": ["darwin"],
    "optional": true
}
```

These optional dependencies are automatically selected during installation based on the host platform.

**Sources:** [package-lock.json:1819-2023]()

---

## Build Output and Bundling

### Production Bundle Contents

When building for production (`npm run build`), Vite creates optimized bundles:

**Renderer Process Bundle**:
- React application code
- Ant Design components (tree-shaken)
- Monaco Editor
- AG Grid
- All imported dependencies

**Main Process** (not bundled by Vite):
- Electron main process code
- Puppeteer (with bundled Chromium)
- lowdb
- got
- Native Node modules

**Build Configuration**: Vite is configured to exclude Electron and Node.js-specific dependencies from the renderer bundle, as they're only available in the main process.

**Sources:** [package.json:13]()

---

## Troubleshooting Common Dependency Issues

### Issue: React 19 / Ant Design Compatibility Warnings

**Symptom**: Console warnings about deprecated React APIs when using Ant Design.

**Solution**: Ensure `@ant-design/v5-patch-for-react-19` is installed and properly configured.

```bash
npm install @ant-design/v5-patch-for-react-19
```

**Sources:** [package.json:33]()

---

### Issue: Puppeteer Chromium Download Failure

**Symptom**: `@puppeteer/browsers` fails to download Chromium during installation.

**Solution**: Set environment variables to configure proxy or custom download location:

```bash
export PUPPETEER_DOWNLOAD_HOST=https://custom-mirror.com
npm install
```

**Sources:** [package-lock.json:1277-1297]()

---

### Issue: Native Module Compilation Errors

**Symptom**: Electron native modules fail to compile during `npm install`.

**Solution**: Ensure build tools are installed:
- **Windows**: `npm install --global windows-build-tools`
- **macOS**: Install Xcode Command Line Tools
- **Linux**: Install `build-essential` and `python3`

---

### Issue: Vite Dev Server CORS Issues

**Symptom**: Renderer process cannot load from Vite dev server.

**Solution**: Ensure Electron's `webPreferences.webSecurity` is properly configured to allow loading from `localhost:5173` during development.

**Sources:** Package configuration and Electron main process setup

---

## Summary

Wirebrowser's dependency architecture reflects its dual nature as both an Electron desktop application and a CDP-powered browser automation tool. The dependency stack can be summarized as:

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| **Application Shell** | electron, puppeteer | Desktop app framework + browser control |
| **UI Framework** | react, react-dom, antd | Component-based UI development |
| **Data Management** | lowdb, got | Settings persistence + HTTP requests |
| **Code Editing** | @monaco-editor/react | Script editing and request bodies |
| **Data Visualization** | ag-grid-react | Network request table display |
| **Build Tools** | vite, @vitejs/plugin-react | Development + production builds |
| **Styling** | tailwindcss, @tailwindcss/vite | Utility-first CSS framework |

Version management follows semver conventions with caret versioning to allow non-breaking updates while maintaining stability. Critical compatibility constraints (React 19, Ant Design v5) are managed through compatibility patches and peer dependencies.

**Sources:** [package.json:1-48](), [package-lock.json:1-40]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/tests/html/heap-search-snapshot.html](src/app/tests/html/heap-search-snapshot.html)
- [src/app/tests/test-utils.js](src/app/tests/test-utils.js)
- [src/gui/App.jsx](src/gui/App.jsx)

</details>



This document describes the testing infrastructure for Wirebrowser, including test utilities, fixtures, and patterns for writing tests. It covers the test harness setup, module patching system, HTTP test server utilities, and object comparison functions used throughout the test suite.

For information about the overall development workflow, see [Development](#12). For details on specific utility functions used in production code, see [Utilities Reference](#12.4).

---

## Testing Infrastructure Overview

Wirebrowser's testing system is designed to test individual modules (Network, Memory, Automation) in isolation by mocking their dependencies and providing controlled browser environments. The test infrastructure provides utilities for launching Puppeteer browsers, patching module dependencies, running local HTTP servers for test fixtures, and comparing complex JavaScript objects.

```mermaid
graph TB
    subgraph "Test Harness"
        TestFile["Test File<br/>(module-specific)"]
        TestUtils["test-utils.js<br/>Shared Utilities"]
    end
    
    subgraph "Module Under Test"
        Module["Module Instance<br/>(Network/Memory/Automation)"]
        ModuleDeps["Module Dependencies"]
    end
    
    subgraph "Test Infrastructure"
        PatchedBrowser["Patched Browser<br/>puppeteer.launch()"]
        TestUIEvents["TestUIEvents<br/>Mock Event Bus"]
        TestPagesManager["PagesManager<br/>Test Instance"]
    end
    
    subgraph "Test Fixtures"
        HTTPServer["HTTP Test Server<br/>runHttpServer()"]
        HTMLFixtures["HTML Test Pages<br/>src/app/tests/html/"]
    end
    
    TestFile --> TestUtils
    TestUtils --> PatchedBrowser
    TestUtils --> TestUIEvents
    TestUtils --> TestPagesManager
    
    TestFile --> Module
    Module --> ModuleDeps
    
    TestUtils -.patches.-> ModuleDeps
    ModuleDeps --> PatchedBrowser
    ModuleDeps --> TestUIEvents
    ModuleDeps --> TestPagesManager
    
    PatchedBrowser --> HTMLFixtures
    HTTPServer --> HTMLFixtures
    
    style TestUtils fill:#f9f9f9
    style TestUIEvents fill:#f9f9f9
    style Module fill:#f0f0f0
```

**Sources:** [src/app/tests/test-utils.js:1-160]()

---

## Module Patching System

The `patchModule` function is the core of the test infrastructure. It sets up a test environment by launching a real Chromium browser and replacing module dependencies with test doubles. This allows modules to be tested in an environment that closely mimics production while maintaining control over external dependencies.

### patchModule Function

**Function Signature:**
```javascript
patchModule(module, uiEventListeners)
```

**Parameters:**
- `module` - The module object to patch (e.g., Network module, Memory module)
- `uiEventListeners` - Object mapping event names to listener functions for simulating UI events

**Patched Properties:**
| Property | Type | Purpose |
|----------|------|---------|
| `module.uiEvents` | `TestUIEvents` | Mock event bus for dispatching and listening to UI events |
| `module.browser` | `Browser` | Real Puppeteer browser instance with Chrome extension loaded |
| `module.pagesManager` | `PagesManager` | Pages manager instance with initial test page |

```mermaid
sequenceDiagram
    participant Test as "Test File"
    participant PatchModule as "patchModule()"
    participant Puppeteer as "puppeteer.launch()"
    participant Browser as "Chromium Browser"
    participant Module as "Module Under Test"
    
    Test->>PatchModule: Call with module & listeners
    PatchModule->>Puppeteer: Launch browser with args
    Note over Puppeteer: --disable-web-security<br/>--load-extension=chrome-extension<br/>--auto-open-devtools-for-tabs
    Puppeteer->>Browser: Browser instance created
    PatchModule->>PatchModule: Create TestUIEvents(listeners)
    PatchModule->>PatchModule: Create PagesManager()
    Browser->>Browser: newPage()
    PatchModule->>Module: module.browser = browser
    PatchModule->>Module: module.uiEvents = testUIEvents
    PatchModule->>Module: module.pagesManager = pagesManager
    PatchModule->>Test: Return (patched module ready)
```

**Browser Launch Configuration:**

The patched browser is launched with specific flags to facilitate testing:

- `--disable-features=OutOfBlinkCors,IsolateOrigins,SitePerProcess` - Disable CORS and isolation features
- `--no-sandbox`, `--disable-setuid-sandbox` - Disable sandboxing for test environments
- `--disable-web-security` - Allow cross-origin requests
- `--load-extension=${extpath}` - Load the Wirebrowser Chrome extension
- `--auto-open-devtools-for-tabs` - Automatically open DevTools (useful for debugging tests)

**Sources:** [src/app/tests/test-utils.js:16-67]()

---

## TestUIEvents Class

The `TestUIEvents` class provides a mock implementation of the UI Events bus used in production. It allows tests to dispatch events to modules and register listeners for events emitted by modules.

```mermaid
classDiagram
    class TestUIEvents {
        -listeners: Object
        -uiEventListeners: Object
        +on(event, callback)
        +off(event)
        +dispatch(event, data)
    }
    
    class Module {
        +uiEvents: TestUIEvents
    }
    
    class TestFile {
        +uiEventListeners: Object
    }
    
    TestFile --> TestUIEvents : provides listeners
    Module --> TestUIEvents : uses for events
    TestUIEvents --> TestFile : dispatches to listeners
```

**Methods:**

| Method | Parameters | Purpose |
|--------|------------|---------|
| `on(event, callback)` | event: string, callback: function | Register a listener for events emitted by the module |
| `off(event)` | event: string | Unregister a listener |
| `dispatch(event, data)` | event: string, data: any | Dispatch an event to the module (simulates UI action) |

**Usage Pattern:**
```javascript
// In test file
const uiEventListeners = {
  'network.newRequest': (data) => {
    // Handle network.newRequest event from module
  },
  'memory.searchResults': (data) => {
    // Handle memory.searchResults event from module
  }
};

await patchModule(module, uiEventListeners);

// Dispatch event to module (simulates user action)
module.uiEvents.dispatch('network.start', { tabId: '1' });
```

**Sources:** [src/app/tests/test-utils.js:42-60]()

---

## HTTP Test Server

The `runHttpServer` function starts a local HTTP server to serve HTML test fixtures. This allows tests to load controlled web pages in the browser for testing Network interception, Memory analysis, and Automation features.

### runHttpServer Function

**Function Signature:**
```javascript
runHttpServer(port, htmlPath)
```

**Parameters:**
- `port` - Port number to listen on (e.g., 3000)
- `htmlPath` - Optional array of path segments relative to `src/app/tests/` (defaults to `["html"]`)

**Returns:** `Promise<void>` - Resolves when server is listening

**Supported MIME Types:**

| Extension | MIME Type |
|-----------|-----------|
| `.html` | `text/html` |
| `.js` | `application/javascript` |
| `.css` | `text/css` |
| `.json` | `application/json` |
| `.png`, `.jpg`, `.jpeg` | `image/png`, `image/jpeg` |
| `.gif`, `.svg`, `.ico` | `image/gif`, `image/svg+xml`, `image/x-icon` |
| `.txt` | `text/plain` |

**Request Handling:**
- Defaults to serving `index.html` for root path (`/`)
- Defaults to serving `index.html` for paths without extensions
- Returns 404 for missing files

```mermaid
graph LR
    subgraph "Test Setup"
        TestFile["Test File"]
        RunServer["runHttpServer(3000)"]
    end
    
    subgraph "HTTP Server"
        HTTPServer["http.createServer()"]
        FileSystem["fs.readFileSync()"]
    end
    
    subgraph "Test Fixtures"
        HTMLDir["src/app/tests/html/"]
        IndexHTML["index.html"]
        TestHTML["heap-search-snapshot.html"]
        Assets["CSS, JS, Images"]
    end
    
    subgraph "Browser"
        Page["page.goto('http://localhost:3000')"]
    end
    
    TestFile --> RunServer
    RunServer --> HTTPServer
    HTTPServer --> FileSystem
    FileSystem --> HTMLDir
    HTMLDir --> IndexHTML
    HTMLDir --> TestHTML
    HTMLDir --> Assets
    Page --> HTTPServer
```

**Usage Example:**
```javascript
// Start server on port 3000 serving from src/app/tests/html/
await runHttpServer(3000);

// Navigate browser to test fixture
await page.goto('http://localhost:3000/heap-search-snapshot.html');
```

**Sources:** [src/app/tests/test-utils.js:70-111]()

---

## Object Comparison Utilities

The test utilities provide two functions for comparing JavaScript objects: `compareObjects` (JSON-based) and `compareObjectsReal` (recursive structural comparison).

### compareObjects

**Purpose:** Compare objects by serializing to sorted JSON strings. Fast and simple, but does not handle special values (NaN, undefined in arrays) or circular references.

**Function Signature:**
```javascript
compareObjects(obj1, obj2, debug = false)
```

**Algorithm:**
1. Recursively sort all object keys alphabetically
2. Serialize both objects to JSON strings
3. Compare strings for equality

**Debug Mode:** When `debug=true`, prints both sorted objects to console for manual inspection.

### compareObjectsReal

**Purpose:** Deep structural comparison that handles special cases like NaN values.

**Function Signature:**
```javascript
compareObjectsReal(a, b)
```

**Handles:**
- Primitive type differences
- Object key count and key name mismatches
- Recursive property comparison
- `NaN` equality (both `NaN` values are considered equal)

**Comparison Table:**

| Case | `compareObjects` | `compareObjectsReal` |
|------|------------------|---------------------|
| Basic objects | ✓ | ✓ |
| Nested objects | ✓ | ✓ |
| Arrays | ✓ | ✓ |
| `NaN` values | ✗ (serializes to `null`) | ✓ |
| Circular references | ✗ (throws) | ✗ (stack overflow) |
| Order-independent keys | ✓ | ✓ |
| Performance | Fast (JSON) | Slower (recursive) |

**Sources:** [src/app/tests/test-utils.js:113-158]()

---

## Console Color Utilities

Simple ANSI color formatters for improving test output readability:

| Function | Color | Use Case |
|----------|-------|----------|
| `green(s)` | Green | Success messages |
| `yellow(s)` | Yellow | Warnings |
| `red(s)` | Red | Errors |
| `cyan(s)` | Cyan | Informational messages |

**Usage:**
```javascript
import { green, red, yellow } from '#src/app/tests/test-utils.js';

console.log(green("✓ Test passed"));
console.log(red("✗ Test failed"));
console.log(yellow("⚠ Warning: deprecated API"));
```

**Sources:** [src/app/tests/test-utils.js:11-14]()

---

## Test Fixtures

Test fixtures are HTML pages located in `src/app/tests/html/` that provide controlled environments for testing browser features.

### heap-search-snapshot.html

**Purpose:** Comprehensive test fixture for Memory module heap search and snapshot analysis features. Contains a wide variety of JavaScript data structures to validate search algorithms.

**Test Data Structures:**

| Category | Examples | Purpose |
|----------|----------|---------|
| **Classes** | `Class1`, `Class2`, `NoMatch` | Test class instance search |
| **Cyclic References** | `makeCyclic()` | Validate circular reference handling |
| **Symbol Keys** | `symTestKey`, `symPlain` | Test symbol property search |
| **Collections** | `Map`, `Set`, `WeakMap`, `WeakSet` | Test collection data structure search |
| **Numeric Types** | SMI arrays, `FixedDoubleArray`, `BigInt`, `TypedArray` | Test numeric value search |
| **Nested Objects** | Deep object trees | Test recursive search |
| **DOM Elements** | `createElement`, attributes | Test DOM node search |
| **Special Values** | `null`, `undefined`, `true`, `false` | Test edge cases |

**Search Test Cases:**

The fixture defines objects with keys/values matching patterns:
- `keyReg=/.*testKey.*/` - Matches properties like `testKeyTop`, `testKeyInClass1`, `prefix-testKey-suffix`
- `valueReg=/.*testValue.*/` - Matches values like `"testValue"`, `"has testValue here"`

**Example Test Objects:**
```javascript
// Key match only
const onlyKeyMatch = { testKeyOnly: 12345 };

// Value match only  
const onlyValueMatch = { foo: "zz-testValue-zz" };

// Both match
const objSimple = {
  testKeyTop: "top-level testValue",
  other: "nope"
};
```

**Runtime Search Objects:**

Special objects created for live heap search testing:
```javascript
window.rts = {};
window.rts.runtimeSearch = new RTClass1("rtVal");
window.rts.runtimeSearch2 = [{ rtProp: "rtVal" }];
```

**Sources:** [src/app/tests/html/heap-search-snapshot.html:1-147]()

---

## Writing Tests

### Basic Test Structure

A typical test file for a Wirebrowser module follows this pattern:

```mermaid
graph TB
    subgraph "Test Initialization"
        Import["Import module & test-utils"]
        SetupListeners["Define uiEventListeners"]
        Patch["Call patchModule()"]
        StartServer["Call runHttpServer()"]
    end
    
    subgraph "Test Execution"
        Navigate["Navigate to test page"]
        DispatchEvent["Dispatch UI event to module"]
        WaitForResult["Wait for module response"]
        Assert["Assert expectations"]
    end
    
    subgraph "Test Cleanup"
        ClosePages["Close browser pages"]
        CloseBrowser["Close browser"]
        StopServer["Stop HTTP server"]
    end
    
    Import --> SetupListeners
    SetupListeners --> Patch
    Patch --> StartServer
    StartServer --> Navigate
    Navigate --> DispatchEvent
    DispatchEvent --> WaitForResult
    WaitForResult --> Assert
    Assert --> ClosePages
    ClosePages --> CloseBrowser
    CloseBrowser --> StopServer
```

### Module Testing Pattern

**Step 1: Import and Setup**
```javascript
import Module from '#src/app/modules/memory/index.js';
import { patchModule, runHttpServer, compareObjects } from '#src/app/tests/test-utils.js';

const module = new Module();
```

**Step 2: Define Event Listeners**
```javascript
const results = {};
const uiEventListeners = {
  'module.eventName': (data) => {
    results.eventData = data;
  }
};
```

**Step 3: Patch Module**
```javascript
await patchModule(module, uiEventListeners);
```

**Step 4: Start Test Server**
```javascript
await runHttpServer(3000);
```

**Step 5: Navigate and Test**
```javascript
const page = module.pagesManager.get('1');
await page.goto('http://localhost:3000/test-fixture.html');

// Dispatch event to module
module.uiEvents.dispatch('module.action', { 
  tabId: '1',
  params: { /* ... */ }
});

// Wait for result
await new Promise(resolve => setTimeout(resolve, 1000));

// Assert
if (compareObjects(results.eventData, expectedData)) {
  console.log(green("✓ Test passed"));
} else {
  console.log(red("✗ Test failed"));
}
```

**Step 6: Cleanup**
```javascript
await module.browser.close();
```

**Sources:** [src/app/tests/test-utils.js:16-67]()

---

## Test Utilities API Reference

### Module Patching

```javascript
async function patchModule(module, uiEventListeners)
```

**Effect:** Modifies `module` object by adding:
- `module.browser` - Puppeteer browser instance
- `module.uiEvents` - TestUIEvents instance
- `module.pagesManager` - PagesManager with one page (tabId='1', pageId='1')

---

### HTTP Server

```javascript
async function runHttpServer(port, htmlPath)
```

**Parameters:**
- `port: number` - Port to listen on
- `htmlPath: string[]` - Optional path segments (default: `["html"]`)

**Serves from:** `src/app/tests/{htmlPath}/`

---

### Object Comparison

```javascript
function compareObjects(obj1, obj2, debug = false)
```

**Returns:** `boolean` - True if objects are equal after key sorting and JSON serialization

```javascript
function compareObjectsReal(a, b)
```

**Returns:** `boolean` - True if objects are structurally equal, handles NaN

---

### Color Utilities

```javascript
function green(s)    // Returns green ANSI-colored string
function yellow(s)   // Returns yellow ANSI-colored string  
function red(s)      // Returns red ANSI-colored string
function cyan(s)     // Returns cyan ANSI-colored string
```

**Sources:** [src/app/tests/test-utils.js:1-160]()

---

## Best Practices

### Test Isolation

- Each test should create its own module instance
- Use separate ports for concurrent test servers (3000, 3001, etc.)
- Close browsers after each test to prevent resource leaks

### Async Handling

- Always `await` `patchModule()` and `runHttpServer()`
- Use appropriate timeouts when waiting for module events
- Consider using Promise-based event listeners instead of timeouts

### Event Listener Pattern

```javascript
// Good: Promise-based waiting
const waitForEvent = (module, eventName) => {
  return new Promise(resolve => {
    const listeners = { [eventName]: resolve };
    // Setup temporary listener
  });
};

// Avoid: Fixed timeouts
setTimeout(() => { /* check result */ }, 1000); // Brittle
```

### Browser Cleanup

Always close the browser to prevent orphaned Chromium processes:
```javascript
try {
  // Test code
} finally {
  await module.browser.close();
}
```

### Debugging Tests

- Use `debug=true` parameter in `compareObjects()` to print object diffs
- Keep DevTools open automatically with `--auto-open-devtools-for-tabs`
- Use color utilities to highlight test output

**Sources:** [src/app/tests/test-utils.js:1-160]()

---

# Page: Utilities Reference

# Utilities Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/id-manager.js](src/app/id-manager.js)
- [src/app/utils.js](src/app/utils.js)

</details>



This document provides an API reference for utility functions and helper classes used throughout the Wirebrowser codebase. These utilities support core operations such as browser target management, HTTP communication, safe serialization, and unique ID generation.

For automation-specific utilities available to user scripts (e.g., `BrowserUtils`, `PptrUtils`), see [Variables and Utilities](#6.3). For configuration and settings management, see [Settings and Configuration](#9).

---

## Overview

Wirebrowser provides two primary utility modules:

1. **General Utilities** (`src/app/utils.js`) - Functions for browser control, HTTP requests, JSON serialization, and script injection
2. **ID Manager** (`src/app/id-manager.js`) - Centralized unique ID generation for pages and requests

These utilities are used internally by the main process and functional modules to coordinate browser operations and manage application state.

---

## Utility Categories

```mermaid
graph TB
    subgraph "src/app/utils.js"
        Browser["Browser/Target Management<br/>getTargetId()<br/>getAllPagesTarget()<br/>getExtWorker()<br/>extSendTabId()"]
        HTTP["HTTP/Network Utilities<br/>gotSend()<br/>gotToResponse()<br/>httpSend()"]
        Serialization["Serialization Utilities<br/>safeJsonStringify()<br/>iterate()"]
        Script["Script Injection Utilities<br/>getPageScriptContent()"]
        File["File System Utilities<br/>getCurrentDir()"]
    end
    
    subgraph "src/app/id-manager.js"
        IDMgr["ID Manager<br/>nextPageId()<br/>nextRequestId()<br/>nextUserRequestId()"]
    end
    
    subgraph "Consumers"
        MainProcess["main.js"]
        NetworkModule["Network Module"]
        AutomationModule["Automation Module"]
        MemoryModule["Memory Module"]
    end
    
    Browser --> MainProcess
    Browser --> NetworkModule
    Browser --> MemoryModule
    HTTP --> NetworkModule
    Serialization --> MainProcess
    Serialization --> MemoryModule
    Script --> AutomationModule
    IDMgr --> MainProcess
    IDMgr --> NetworkModule
    
    style Browser fill:#f9f9f9
    style HTTP fill:#f9f9f9
    style Serialization fill:#f9f9f9
    style Script fill:#f9f9f9
    style IDMgr fill:#f9f9f9
```

**Sources:** [src/app/utils.js:1-298](), [src/app/id-manager.js:1-22]()

---

## Browser and Target Management

These utilities interact with Puppeteer targets and the Chrome DevTools Protocol (CDP) to manage browser pages and the Wirebrowser extension.

### getTargetId()

Retrieves the CDP target ID for a given Puppeteer target.

**Signature:**
```javascript
async getTargetId(target) -> string | null
```

**Parameters:**
- `target` - Puppeteer Target object

**Returns:**
- Target ID string, or `null` if retrieval fails

**Implementation Details:**
- Creates a CDP session on the target
- Calls `Target.getTargetInfo` to retrieve the target ID
- Returns `null` on error (e.g., target no longer exists)

**Sources:** [src/app/utils.js:7-15]()

---

### getAllPagesTarget()

Enumerates all page targets in the browser, excluding DevTools pages.

**Signature:**
```javascript
async getAllPagesTarget(browser) -> Object<string, Target>
```

**Parameters:**
- `browser` - Puppeteer Browser instance

**Returns:**
- Object mapping target IDs to Puppeteer Target objects

**Filtering Logic:**
- Only includes targets of type `'page'`
- Excludes DevTools pages (URLs starting with `"devtools://"`)
- Skips targets where `getTargetId()` returns `null`

**Usage Pattern:**
```javascript
const targets = await getAllPagesTarget(browser);
for (const [targetId, target] of Object.entries(targets)) {
  // Process each page target
}
```

**Sources:** [src/app/utils.js:17-33]()

---

### getExtWorker()

Locates and returns the Wirebrowser Chrome extension service worker.

**Signature:**
```javascript
async getExtWorker(browser) -> Worker | undefined
```

**Parameters:**
- `browser` - Puppeteer Browser instance

**Returns:**
- Puppeteer Worker object for the extension, or `undefined` if not found

**Behavior:**
- Waits up to 3 seconds for a service worker target with URL ending in `/wirebrowser_background.js`
- Logs a warning if the service worker is not found
- Used to communicate with the extension via `Worker.evaluate()`

**Sources:** [src/app/utils.js:36-47]()

---

### extSendTabId()

Sends the Node.js-assigned tab ID to the Chrome extension for a specific target.

**Signature:**
```javascript
async extSendTabId(browser, targetId, tabId) -> void
```

**Parameters:**
- `browser` - Puppeteer Browser instance
- `targetId` - CDP target ID
- `tabId` - Node.js-side tab ID to associate

**Purpose:**
This function bridges the Node.js Pages Manager with the Chrome extension, allowing the extension to map CDP targets to Wirebrowser's internal tab IDs. The extension calls its `setNodeTabId()` function with these parameters.

**Sources:** [src/app/utils.js:50-56]()

---

## HTTP and Network Utilities

These utilities provide HTTP request capabilities using the `got` library, with Response model conversion for integration with Wirebrowser's network system.

### gotSend()

Sends an HTTP request using the `got` library with Wirebrowser's standard configuration.

**Signature:**
```javascript
gotSend({ method, url, data, headers }) -> Promise<got.Response>
```

**Parameters:**
- `method` - HTTP method (GET, POST, etc.)
- `url` - Target URL
- `data` - Request body (string or object)
- `headers` - HTTP headers object (optional)

**Returns:**
- Promise resolving to `got` Response object

**Configuration:**
- No retries (`retry.limit: 0`)
- Does not throw on HTTP errors
- Allows GET requests with body
- Disables SSL certificate validation (`https.rejectUnauthorized: false`)
- Auto-stringifies object bodies to JSON

**Sources:** [src/app/utils.js:65-80]()

---

### gotToResponse()

Converts a `got` Response object to Wirebrowser's Response model.

**Signature:**
```javascript
gotToResponse(res) -> Response
```

**Parameters:**
- `res` - `got` Response object

**Returns:**
- Response model instance ([src/common/models.js]())

**Conversion:**
- Body: `res.rawBody.toString()`
- Headers: `res.headers`
- Status code: `res.statusCode`

**Sources:** [src/app/utils.js:83-89]()

---

### httpSend()

High-level function that sends an HTTP request and returns a Response model.

**Signature:**
```javascript
async httpSend({ method, url, data, headers }) -> Response
```

**Parameters:**
- Same as `gotSend()`

**Returns:**
- Response model instance

**Implementation:**
This is a convenience wrapper combining `gotSend()` and `gotToResponse()`:
```javascript
const res = await gotSend({ method, url, data, headers });
return gotToResponse(res);
```

**Usage:**
Used by the Network module for request replay and the Automation module for HTTP operations.

**Sources:** [src/app/utils.js:92-95]()

---

## Serialization Utilities

These utilities handle safe serialization of complex JavaScript objects and iteration over various data structures.

### safeJsonStringify()

Serializes JavaScript objects to JSON while handling circular references, BigInts, and deep nesting.

**Signature:**
```javascript
safeJsonStringify(obj, maxDepth = 50) -> string
```

**Parameters:**
- `obj` - Object to serialize
- `maxDepth` - Maximum recursion depth (default: 50)

**Returns:**
- JSON string representation

**Special Handling:**

| Type | Handling |
|------|----------|
| `bigint` | Converted to string with `"n"` suffix |
| `function` | Converted to `undefined` |
| `Date` | Converted to ISO string |
| Circular reference | Replaced with `"[Circular]"` |
| Max depth exceeded | Replaced with `"[MaxDepth]"` |
| `Map` | Converted to array of entries |
| `Set` | Converted to array |
| `null` | Preserved as `null` |

**Implementation:**
Uses iterative depth-first search (DFS) with explicit stack management to avoid call stack overflow. Tracks seen objects with `WeakSet` to detect circular references.

**Sources:** [src/app/utils.js:114-240]()

---

### iterate()

Generator function that provides unified iteration over various JavaScript data structures.

**Signature:**
```javascript
*iterate(obj) -> Generator<[key, value]>
```

**Parameters:**
- `obj` - Object to iterate over

**Yields:**
- `[key, value]` tuples for each element

**Supported Types:**

```mermaid
graph LR
    Input["iterate(obj)"]
    
    Array["Array<br/>[index, element]"]
    TypedArray["TypedArray<br/>[index, element]"]
    Set["Set<br/>[index, element]"]
    Map["Map<br/>[key, value]"]
    NodeList["NodeList<br/>[index, node]"]
    HTMLCollection["HTMLCollection<br/>[index, element]"]
    Object["Plain Object<br/>[key, value]"]
    
    Input --> Array
    Input --> TypedArray
    Input --> Set
    Input --> Map
    Input --> NodeList
    Input --> HTMLCollection
    Input --> Object
    
    style Input fill:#f9f9f9
```

**Iteration Order:**
- Arrays, Sets, TypedArrays: Indexed by position (0, 1, 2, ...)
- Maps: Original key-value pairs
- NodeList, HTMLCollection: Indexed by position
- Objects: Enumerable own properties only

**Error Handling:**
Silently catches and ignores iteration errors (e.g., inaccessible properties), allowing partial iteration.

**Sources:** [src/app/utils.js:243-287]()

---

## Script Injection Utilities

These utilities prepare user scripts for injection into browser contexts with access to utility functions and variables.

### getPageScriptContent()

Wraps a user script with the `Utils` object, providing access to variables and browser utilities.

**Signature:**
```javascript
getPageScriptContent(script, browserUtils, vars) -> string
```

**Parameters:**
- `script` - User's JavaScript code (string)
- `browserUtils` - Object containing utility functions (e.g., from `BrowserUtils`)
- `vars` - Object mapping variable names to values

**Returns:**
- Complete script string ready for `page.evaluate()`

**Generated Structure:**
```javascript
(async () => {
  const Utils = {
    getVar: function(name){ return {...vars}[name]; },
    utilityFunc1: function(...) {...},
    utilityFunc2: function(...) {...},
    // ... more utilities
  };
  
  // User script goes here
  
})();
```

**Usage Pattern:**
This function is used by the Automation module to inject browser-side scripts with access to `Utils.getVar()` and other browser utilities. See [Browser-Side Scripts](#6.1) for details on the available utilities.

**Sources:** [src/app/utils.js:290-297]()

---

## File System Utilities

### getCurrentDir()

Converts an ES module file URL to a directory path.

**Signature:**
```javascript
getCurrentDir(fileUrl) -> string
```

**Parameters:**
- `fileUrl` - ES module file URL (typically `import.meta.url`)

**Returns:**
- Directory path string

**Purpose:**
Used to locate resources relative to the current module in ES module context, where `__dirname` is not available.

**Sources:** [src/app/utils.js:59-62]()

---

## ID Manager

The `IdManager` class provides centralized unique ID generation for various Wirebrowser entities.

### Class Overview

```mermaid
graph TB
    IdMgr["IdManager"]
    
    Properties["Properties<br/>pageId: number<br/>requestId: number<br/>userRequestId: number"]
    
    Methods["Methods<br/>nextPageId()<br/>nextRequestId()<br/>nextUserRequestId()"]
    
    UseCases["Use Cases"]
    
    Pages["Page IDs<br/>Unique identifier for browser pages<br/>Assigned by Pages Manager"]
    Requests["Request IDs<br/>Unique identifier for network requests<br/>Assigned by Network Module"]
    UserRequests["User Request IDs<br/>Unique identifier for manual/replayed requests<br/>Assigned by Request Editor"]
    
    IdMgr --> Properties
    IdMgr --> Methods
    
    Methods --> UseCases
    UseCases --> Pages
    UseCases --> Requests
    UseCases --> UserRequests
    
    style IdMgr fill:#f9f9f9
```

**Sources:** [src/app/id-manager.js:1-22]()

---

### Constructor

**Signature:**
```javascript
new IdManager()
```

**Initialization:**
- `pageId = 0`
- `requestId = 0`
- `userRequestId = 0`

**Sources:** [src/app/id-manager.js:3-7]()

---

### nextPageId()

Generates the next unique page ID.

**Signature:**
```javascript
nextPageId() -> number
```

**Returns:**
- Integer page ID (starting from 1)

**Usage:**
Called by the Pages Manager when a new browser page is created or discovered.

**Sources:** [src/app/id-manager.js:9-11]()

---

### nextRequestId()

Generates the next unique request ID.

**Signature:**
```javascript
nextRequestId() -> number
```

**Returns:**
- Integer request ID (starting from 1)

**Usage:**
Called by the Network module for each intercepted HTTP request.

**Sources:** [src/app/id-manager.js:13-15]()

---

### nextUserRequestId()

Generates the next unique user request ID.

**Signature:**
```javascript
nextUserRequestId() -> number
```

**Returns:**
- Integer user request ID (starting from 1)

**Usage:**
Called by the Request Editor or API Collection when the user creates or replays a request manually.

**Sources:** [src/app/id-manager.js:17-19]()

---

## Utility Function Usage Patterns

This diagram shows how different modules consume these utilities:

```mermaid
graph TB
    subgraph "main.js"
        MainProcess["Main Process"]
    end
    
    subgraph "Utilities"
        TargetUtils["getTargetId()<br/>getAllPagesTarget()"]
        ExtUtils["getExtWorker()<br/>extSendTabId()"]
        HTTPUtils["httpSend()"]
        SerUtils["safeJsonStringify()"]
        ScriptUtils["getPageScriptContent()"]
        IdMgr["IdManager"]
    end
    
    subgraph "Network Module"
        NetInterceptor["Network Interceptor"]
    end
    
    subgraph "Memory Module"
        MemoryOps["Memory Operations"]
    end
    
    subgraph "Automation Module"
        ScriptExec["Script Executor"]
    end
    
    subgraph "Pages Manager"
        PagesMgr["Pages Manager"]
    end
    
    MainProcess --> TargetUtils
    MainProcess --> ExtUtils
    MainProcess --> IdMgr
    MainProcess --> SerUtils
    
    PagesMgr --> TargetUtils
    PagesMgr --> ExtUtils
    PagesMgr --> IdMgr
    
    NetInterceptor --> HTTPUtils
    NetInterceptor --> IdMgr
    NetInterceptor --> SerUtils
    
    MemoryOps --> SerUtils
    
    ScriptExec --> ScriptUtils
    ScriptExec --> HTTPUtils
    
    style TargetUtils fill:#f9f9f9
    style ExtUtils fill:#f9f9f9
    style HTTPUtils fill:#f9f9f9
    style SerUtils fill:#f9f9f9
    style ScriptUtils fill:#f9f9f9
    style IdMgr fill:#f9f9f9
```

**Sources:** [src/app/utils.js:1-298](), [src/app/id-manager.js:1-22]()

---

## Summary

The Wirebrowser utilities provide essential low-level functionality organized into clear categories:

| Category | Functions | Primary Consumers |
|----------|-----------|-------------------|
| **Browser/Target Management** | `getTargetId()`, `getAllPagesTarget()`, `getExtWorker()`, `extSendTabId()` | Pages Manager, main process |
| **HTTP/Network** | `gotSend()`, `gotToResponse()`, `httpSend()` | Network module, Automation module |
| **Serialization** | `safeJsonStringify()`, `iterate()` | Memory module, main process, Network module |
| **Script Injection** | `getPageScriptContent()` | Automation module |
| **ID Generation** | `IdManager` class | Pages Manager, Network module |
| **File System** | `getCurrentDir()` | Main process, module initialization |

These utilities are designed for internal use by Wirebrowser's core systems. User-facing utilities for automation scripts are documented in [Variables and Utilities](#6.3).

**Sources:** [src/app/utils.js:1-298](), [src/app/id-manager.js:1-22]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)

</details>



This section covers advanced features and usage patterns that combine multiple Wirebrowser subsystems or require deep understanding of internal mechanisms. These topics build on the foundational concepts covered in the core module documentation ([Network Interceptor](#4), [Memory Analysis](#5), [Automation](#6)).

For detailed guides on individual systems, see:
- Basic memory analysis modes: [Memory Analysis](#5)
- Network interception rules: [Interception Rules](#4.2)
- Script execution basics: [Automation](#6)

The advanced topics covered here include:
- **Combined Investigation Workflows** ([#13.1](#13.1)): Multi-system debugging patterns that leverage BDHS, Live Object Search, and runtime patching together
- **Framework Blackboxing** ([#13.2](#13.2)): How BDHS identifies and bypasses framework internals to focus on user-land code
- **Variable Substitution System** ([#13.3](#13.3)): The template variable mechanism used across requests, automation scripts, and API collections

---

## Advanced Feature Overview

Wirebrowser's advanced capabilities emerge from the interaction between its three core modules (Network, Memory, Automation) and shared infrastructure (Settings Manager, Pages Manager, UI Events bus). While basic usage involves operating each module independently, advanced workflows leverage cross-system integration to solve complex debugging scenarios.

### Key Advanced Capabilities

| Feature | Primary Systems | Technical Complexity |
|---------|----------------|---------------------|
| Temporal value tracing | Memory (BDHS) + Live Search | High - multi-snapshot analysis with debugger control |
| Runtime object patching | Memory (Live Search) | Medium - requires understanding heap access patterns |
| Cross-modal correlation | Network + Memory | Medium - linking HTTP payloads to heap objects |
| Dynamic script execution | Automation + Browser Control | Medium - dual-context (browser/Node.js) execution |
| Variable interpolation | Settings + All modules | Low - template substitution in multiple contexts |

Sources: [README.md:1-185](), [docs/BDHS-Origin-Trace.md:1-448]()

---

## Multi-System Integration Architecture

The advanced features rely on coordination between modules through shared infrastructure. The following diagram shows how systems interact during complex investigations:

```mermaid
graph TB
    subgraph "Investigation Entry Points"
        UserAction["User Action<br/>(click, navigation)"]
        NetworkEvent["Network Event<br/>(request/response)"]
        ConsoleInspection["Console Inspection<br/>(manual search)"]
    end
    
    subgraph "Memory Analysis Chain"
        LiveSearch["Live Object Search<br/>Runtime.evaluate"]
        BDHS["BDHS Origin Trace<br/>Debugger.stepOut"]
        SnapshotSearch["Heap Snapshot Search<br/>HeapProfiler.takeHeapSnapshot"]
        SimilarityEngine["Hybrid Similarity Engine<br/>Jaccard + Dice + SimHash"]
    end
    
    subgraph "Coordination Layer"
        UIEvents["UI Events Bus<br/>IPC communication"]
        PagesMgr["Pages Manager<br/>tabId mapping"]
        SettingsMgr["Settings Manager<br/>lowdb persistence"]
    end
    
    subgraph "Action Systems"
        LivePatch["Live Object Patching<br/>Runtime.callFunctionOn"]
        AutomationScript["Automation Scripts<br/>page.evaluate"]
        NetworkReplay["Request Replay<br/>fetch modifications"]
    end
    
    UserAction --> BDHS
    NetworkEvent --> LiveSearch
    ConsoleInspection --> SnapshotSearch
    
    LiveSearch --> SimilarityEngine
    BDHS --> SimilarityEngine
    SnapshotSearch --> SimilarityEngine
    
    BDHS --> UIEvents
    LiveSearch --> UIEvents
    
    UIEvents --> LivePatch
    UIEvents --> AutomationScript
    UIEvents --> NetworkReplay
    
    PagesMgr --> LiveSearch
    PagesMgr --> BDHS
    PagesMgr --> LivePatch
    
    SettingsMgr --> BDHS
    SettingsMgr --> AutomationScript
    
    SimilarityEngine -.feeds results.-> LivePatch
    BDHS -.identifies origin.-> AutomationScript
```

**Title**: Cross-System Investigation Flow

This architecture enables workflows where:
1. Network interception identifies suspicious payloads
2. Live Search locates those values in memory
3. BDHS traces their origins to user-land functions
4. Automation scripts reproduce or test hypotheses
5. Live patching validates behavioral changes

Sources: [docs/BDHS-Origin-Trace.md:270-287](), [README.md:108-126]()

---

## BDHS Execution Pipeline

Breakpoint-Driven Heap Search (BDHS) represents Wirebrowser's most complex technical feature. Unlike traditional debugging, BDHS performs automated temporal analysis by capturing multiple heap snapshots during step-out execution.

### BDHS vs. Traditional Debugging

| Aspect | Traditional DevTools | BDHS (Wirebrowser) |
|--------|---------------------|-------------------|
| Pause mechanism | Manual breakpoints | Automatic step-out at function returns |
| Heap visibility | Single snapshot at arbitrary time | Multiple snapshots at semantic boundaries |
| Framework handling | Shows all framework internals | Heuristic blackboxing of vendor code |
| Value tracing | Stack inspection only | Full heap search across time |
| Primitive detection | Globals and closures only | All primitives via `HeapProfiler` |

### BDHS Technical Flow

```mermaid
sequenceDiagram
    participant UI as "Memory UI"
    participant BDHS as "BDHS Module"
    participant Debugger as "CDP Debugger"
    participant HeapProfiler as "CDP HeapProfiler"
    participant HandlerDetect as "Handler Detection<br/>Heuristics"
    participant Search as "Snapshot Search<br/>Engine"
    
    UI->>BDHS: "Start Origin Trace"<br/>target value + tabId
    BDHS->>Debugger: "Debugger.enable"
    BDHS->>Debugger: "Debugger.setBreakpointByUrl"<br/>on user event
    
    Note over Debugger: User triggers event
    
    Debugger->>BDHS: "Debugger.paused"<br/>at event
    BDHS->>HandlerDetect: "Identify actual handler"
    HandlerDetect-->>BDHS: "Handler function location"
    BDHS->>Debugger: "Debugger.setBreakpoint"<br/>at handler
    BDHS->>Debugger: "Debugger.resume"
    
    loop Step-Out Execution
        Debugger->>BDHS: "Debugger.paused"<br/>at function return
        BDHS->>HeapProfiler: "HeapProfiler.takeHeapSnapshot"
        HeapProfiler-->>BDHS: "Snapshot data stream"
        BDHS->>Search: "Search snapshot for target"
        
        alt Target found
            Search-->>BDHS: "Match at snapshot N"
            BDHS->>HeapProfiler: "Capture tolerance window"<br/>N-5 to N+15
            BDHS->>UI: "Origin identified"
            Note over BDHS: Stop execution
        else Target not found
            Search-->>BDHS: "No match"
            BDHS->>Debugger: "Debugger.stepOut"
        end
    end
```

**Title**: BDHS Debugger and Snapshot Capture Pipeline

The key CDP methods used by BDHS:
- `Debugger.setBreakpointByUrl` - initial event breakpoint
- `Debugger.stepOut` - step-out execution at function boundaries
- `HeapProfiler.takeHeapSnapshot` - full V8 heap capture
- `Debugger.paused` event - pause notifications with call frame data

Sources: [docs/BDHS-Origin-Trace.md:76-103](), [docs/BDHS-Origin-Trace.md:105-132]()

---

## Variable Substitution Architecture

The variable substitution system provides template-based dynamic values across Network, Automation, and API Collection modules. Variables are stored in `settings.global.variables` and resolved at runtime using `Utils.getVar()`.

### Variable Resolution Flow

```mermaid
graph TB
    subgraph "Variable Storage"
        SettingsDB["Settings Manager<br/>lowdb storage"]
        GlobalVars["settings.global.variables<br/>{key: value} map"]
    end
    
    subgraph "Usage Contexts"
        RequestEditor["Request Editor<br/>URL, headers, body"]
        AutoBrowser["Browser-Side Scripts<br/>page.evaluate context"]
        AutoNode["Node-Side Scripts<br/>Puppeteer context"]
        APICollection["API Collection<br/>stored requests"]
    end
    
    subgraph "Resolution Engine"
        UtilsGetVar["Utils.getVar(key)<br/>variable accessor"]
        TemplateParser["Template Parser<br/>{{varName}} syntax"]
    end
    
    SettingsDB --> GlobalVars
    GlobalVars --> UtilsGetVar
    
    RequestEditor --> TemplateParser
    APICollection --> TemplateParser
    TemplateParser --> UtilsGetVar
    
    AutoBrowser --> UtilsGetVar
    AutoNode --> UtilsGetVar
    
    UtilsGetVar -.returns value.-> RequestEditor
    UtilsGetVar -.returns value.-> AutoBrowser
    UtilsGetVar -.returns value.-> AutoNode
    UtilsGetVar -.returns value.-> APICollection
```

**Title**: Variable Substitution System Architecture

### Variable Usage Examples

**In Network Requests (template syntax)**:
```javascript
// URL with variable substitution
https://api.example.com/users/{{userId}}

// Header with variable
Authorization: Bearer {{authToken}}

// Body with variable
{"user_id": "{{userId}}", "session": "{{sessionId}}"}
```

**In Automation Scripts (direct access)**:
```javascript
// Browser-side script
const userId = Utils.getVar("userId");
console.log(`Current user: ${userId}`);

// Node-side Puppeteer script
const page = Utils.getPage(1);
const token = Utils.getVar("authToken");
await page.goto(`https://example.com?token=${token}`);
```

The template parser (`{{varName}}`) is used in declarative contexts (Request Editor, API Collection) where the system automatically interpolates values before execution. Direct `Utils.getVar()` access is used in imperative contexts (automation scripts) where the code controls resolution timing.

Sources: [README.md:119-126](), [docs/BDHS-Origin-Trace.md:296-310]()

---

## Framework Blackboxing Mechanism

BDHS uses heuristic-based framework detection to filter out vendor and framework code during origin tracing. This ensures that identified origins point to user-land logic rather than React internals, Angular framework code, or bundler boilerplate.

### Blackboxing Heuristics

The framework detection system examines:

| Heuristic | Detection Method | Purpose |
|-----------|-----------------|---------|
| Script URL patterns | Matches `node_modules/`, `vendor/`, known CDN domains | Filter external dependencies |
| Function name patterns | Identifies `react-dom`, `angular.js`, framework-specific prefixes | Skip framework internals |
| Call stack depth | Analyzes ratio of framework vs. user-land frames | Identify framework boundaries |
| Minification indicators | Detects single-letter variable names, mangled identifiers | Distinguish bundler output |

### Handler Detection Flow

```mermaid
graph TB
    EventBreakpoint["User Event Triggered<br/>(e.g., click)"]
    
    subgraph "Handler Detection Phase"
        InspectTarget["Inspect Event Target<br/>element properties"]
        CheckListeners["Check Event Listeners<br/>getEventListeners()"]
        InspectReact["React Fiber Detection<br/>__reactProps, _reactInternals"]
        InspectAngular["Angular Detection<br/>ng-* attributes"]
        InspectVue["Vue Detection<br/>__vue__ property"]
    end
    
    subgraph "Heuristic Analysis"
        FrameworkCheck["Is handler in<br/>framework code?"]
        WrapperCheck["Is handler a<br/>framework wrapper?"]
        UnwrapHandler["Unwrap to find<br/>user callback"]
    end
    
    subgraph "Result"
        UserLandHandler["User-Land Handler<br/>Function Location"]
        FallbackHandler["Fallback: First<br/>Non-Framework Frame"]
    end
    
    EventBreakpoint --> InspectTarget
    InspectTarget --> CheckListeners
    CheckListeners --> InspectReact
    CheckListeners --> InspectAngular
    CheckListeners --> InspectVue
    
    InspectReact --> FrameworkCheck
    InspectAngular --> FrameworkCheck
    InspectVue --> FrameworkCheck
    
    FrameworkCheck -->|"Framework code"| WrapperCheck
    FrameworkCheck -->|"User code"| UserLandHandler
    
    WrapperCheck -->|"Wrapper detected"| UnwrapHandler
    WrapperCheck -->|"Cannot unwrap"| FallbackHandler
    
    UnwrapHandler --> UserLandHandler
```

**Title**: Framework Handler Detection and Unwrapping Logic

The handler detection attempts to resolve the *actual* user-defined callback that will process the event, rather than the framework's event system wrapper. This is not fully deterministic but works reliably in most SPA architectures by:

1. Inspecting framework-specific properties on DOM elements (`__reactProps`, `__vue__`, Angular scope)
2. Following framework event delegation patterns to locate user callbacks
3. Filtering out functions defined in `node_modules` or vendor bundles
4. Selecting the first user-land frame in the call stack as a fallback

When BDHS begins step-out execution from this resolved handler, subsequent snapshots are more likely to capture meaningful user-land state transitions rather than framework internal operations.

Sources: [docs/BDHS-Origin-Trace.md:76-103](), [docs/BDHS-Origin-Trace.md:133-151]()

---

## Tolerance Window Implementation

The tolerance window extends BDHS by capturing a configurable range of snapshots before and after the first match. This provides temporal context that reveals how values are prepared, created, and evolved across multiple function calls.

### Snapshot Sampling Strategy

When BDHS identifies the first snapshot containing the target value:
1. **Before window**: Capture N previous snapshots (default: 5)
2. **Origin point**: The first matching snapshot
3. **After window**: Capture M subsequent snapshots (default: 15)

The asymmetric window (more after than before) reflects the typical pattern where objects are created and then immediately mutated or passed through multiple functions. The "after" snapshots reveal the object's initial lifecycle, while "before" snapshots show preparatory state.

### Temporal Context Visualization

```mermaid
graph LR
    S1["Snapshot -5<br/>No match"]
    S2["Snapshot -4<br/>No match"]
    S3["Snapshot -3<br/>No match"]
    S4["Snapshot -2<br/>Precursor data"]
    S5["Snapshot -1<br/>Precursor data"]
    S6["Snapshot 0<br/>FIRST MATCH<br/>Origin Function"]
    S7["Snapshot +1<br/>Initial mutation"]
    S8["Snapshot +2<br/>Property added"]
    S9["Snapshot +3<br/>Passed to handler"]
    
    S1 --> S2 --> S3 --> S4 --> S5 --> S6
    S6 --> S7 --> S8 --> S9
    
    style S6 stroke-width:3px
```

**Title**: Tolerance Window Snapshot Timeline

The UI displays this timeline as a table with:
- Function name/location for each snapshot
- Match status (empty, first match, subsequent matches)
- Structural deltas when available
- Links to inspect individual snapshots

This temporal context is especially valuable when:
- Objects are assembled over multiple function calls
- Async operations introduce the value incrementally  
- Framework code prepares state before user code receives it
- Multiple components participate in the value's creation

Sources: [docs/BDHS-Origin-Trace.md:153-176](), [docs/BDHS-Origin-Trace.md:318-329]()

---

## Cross-Modal Investigation Patterns

Advanced debugging scenarios combine multiple Wirebrowser systems in sequence. The most powerful pattern is the **find → trace → patch → validate** cycle described in the BDHS technical documentation.

### Investigation Workflow Pattern

```mermaid
flowchart TD
    Start["Observe suspicious<br/>behavior or value"]
    
    subgraph "Phase 1: Discovery"
        NetworkCapture["Capture via<br/>Network Interceptor"]
        ConsoleInspect["Inspect via<br/>Console/DevTools"]
        UIObserve["Observe in UI<br/>behavior"]
    end
    
    subgraph "Phase 2: Location"
        LiveSearch["Live Object Search<br/>Find in heap"]
        SnapshotSearch["Snapshot Search<br/>Find in dump"]
    end
    
    subgraph "Phase 3: Origin Analysis"
        ReloadPage["Reload page<br/>clear memory"]
        StartBDHS["Start BDHS<br/>with target value"]
        BDHSResult["Origin function<br/>identified"]
    end
    
    subgraph "Phase 4: Validation"
        LivePatch["Patch live object<br/>to test hypothesis"]
        AutoScript["Run automation<br/>to reproduce"]
        Verify["Verify behavior<br/>change"]
    end
    
    Start --> NetworkCapture
    Start --> ConsoleInspect
    Start --> UIObserve
    
    NetworkCapture --> LiveSearch
    ConsoleInspect --> LiveSearch
    UIObserve --> SnapshotSearch
    
    LiveSearch --> ReloadPage
    SnapshotSearch --> ReloadPage
    
    ReloadPage --> StartBDHS
    StartBDHS --> BDHSResult
    
    BDHSResult --> LivePatch
    BDHSResult --> AutoScript
    
    LivePatch --> Verify
    AutoScript --> Verify
    
    Verify -->|"Hypothesis confirmed"| End["Investigation<br/>complete"]
    Verify -->|"Hypothesis rejected"| LiveSearch
```

**Title**: Combined Multi-System Investigation Workflow

### Real-World Usage Example

**Scenario**: A JWT-like token appears in an `Authorization` header. You need to identify where it's generated and how to manipulate it.

**Phase 1 - Discovery**: Network Interceptor shows the request with token `eyJhbGc...`

**Phase 2 - Location**:
```javascript
// Live Object Search (regex mode)
// Search pattern: eyJhbGc
// Result: Found in object at path: window.state.auth.accessToken
```

**Phase 3 - Origin Analysis**:
```
1. Copy token value
2. Reload page (clears memory)
3. Start BDHS with token string as target
4. Trigger login action
5. BDHS captures snapshots during step-out execution
6. First match at snapshot 12
7. Origin: getUserAuthToken() in app.bundle.js:12045
8. Tolerance window shows token assembled from userId + timestamp + signature
```

**Phase 4 - Validation**:
```javascript
// Live Object Search -> Find state.auth object
// Live Patch: 
state.auth.accessToken = "modified_token_here"

// Verify: Trigger API call, check Network Interceptor
// Result: Modified token appears in Authorization header
```

This pattern combines systems that would be separate in traditional tools (DevTools network tab, memory profiler, debugger) into a unified investigation flow.

Sources: [docs/BDHS-Origin-Trace.md:275-287](), [docs/BDHS-Origin-Trace.md:296-310]()

---

## Advanced Settings and Configuration

Advanced features require specific configuration through the Settings Manager. These settings control behavior that affects multiple systems or enables complex features.

### Critical Advanced Settings

| Setting Path | Type | Purpose | Default |
|-------------|------|---------|---------|
| `settings.global.variables` | Object | Variable substitution key-value pairs | `{}` |
| `settings.memory.showHelp` | Boolean | Display BDHS help/guidance in UI | `true` |
| `settings.automation.scripts.files` | Array | Browser-side script configurations | `[]` |
| `settings.automation.pptrscripts.files` | Array | Node-side Puppeteer script configurations | `[]` |
| `settings.network.scope` | Object | Global network interception scope | `{}` |

### Script Auto-Execution Configuration

Browser-side automation scripts support three injection points that determine when they execute relative to page lifecycle:

```javascript
// Example script configuration in settings
{
  "name": "inject-utils",
  "code": "window.DEBUG = { enabled: true };",
  "exec": "before-load",  // Options: "created", "before-load", "after-load"
  "autoExec": true
}
```

**Injection Points**:
- `"created"`: Immediate execution on page object creation (earliest possible)
- `"before-load"`: Via `page.evaluateOnNewDocument()` before any page scripts run
- `"after-load"`: On page load event, after DOM ready

The `"before-load"` injection is most useful for advanced scenarios like:
- Instrumenting browser APIs before frameworks initialize
- Injecting hooks into `XMLHttpRequest` or `fetch` before app code runs  
- Overriding global objects that frameworks depend on
- Setting up debugging proxies before user code executes

Sources: [README.md:116-126](), [docs/BDHS-Origin-Trace.md:119-126]()

---

## Performance Considerations

Advanced features, particularly BDHS, have performance implications due to their extensive use of CDP and heap analysis.

### BDHS Performance Characteristics

| Operation | Typical Duration | Impact |
|-----------|-----------------|--------|
| Single heap snapshot capture | 100-500ms | Pauses JavaScript execution |
| Snapshot search (10MB heap) | 50-200ms | Background processing |
| Step-out pause | 1-10ms | Minimal overhead |
| Handler detection heuristics | 5-20ms | One-time per BDHS session |
| Tolerance window capture (20 snapshots) | 2-10 seconds | Extended pause duration |

**Optimization Strategies**:

1. **Scope BDHS to specific pages**: Use `tabId` parameter to limit snapshots to target tab
2. **Reduce tolerance window**: Smaller before/after ranges = fewer snapshots
3. **Use specific search patterns**: Regex or structural similarity is faster than broad searches
4. **Limit snapshot retention**: Clear old snapshots from memory after analysis
5. **Prefer Live Object Search for simple queries**: BDHS is overkill for static value lookups

### Memory Usage

Each heap snapshot consumes memory proportional to the target page's heap size:
- Small page (5MB heap) → ~8MB snapshot
- Medium page (50MB heap) → ~70MB snapshot  
- Large SPA (200MB heap) → ~280MB snapshot

With default tolerance window (5 before + 15 after = 20 snapshots), memory requirements multiply accordingly. Monitor Wirebrowser's own memory usage during extended BDHS sessions.

Sources: [docs/BDHS-Origin-Trace.md:105-132]()

---

## Summary

Advanced Wirebrowser features enable investigation patterns impossible with traditional tooling:

**Cross-System Workflows**: Combining Network Interceptor, Live Object Search, BDHS, and automation scripts creates powerful debugging cycles (find → trace → patch → validate).

**Temporal Heap Analysis**: BDHS provides visibility into *when* and *where* values appear in JavaScript memory, even through framework abstractions and async boundaries.

**Variable Substitution**: The global variable system unifies dynamic values across Network, Automation, and API Collection modules.

**Framework Blackboxing**: Heuristic-based handler detection and vendor code filtering ensure BDHS results point to user-land logic rather than framework internals.

**Tolerance Windows**: Contextual snapshot sampling around origin points reveals how values are prepared, created, and evolved across multiple function calls.

For detailed implementation guides, see the subsection pages:
- [Combined Investigation Workflows](#13.1)
- [Framework Blackboxing](#13.2)  
- [Variable Substitution System](#13.3)

Sources: [docs/BDHS-Origin-Trace.md:1-448](), [README.md:1-185]()

---

# Page: Combined Investigation Workflows

# Combined Investigation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)

</details>



## Purpose and Scope

This page demonstrates how to orchestrate Wirebrowser's three memory analysis modes—Live Object Search, Heap Snapshots, and BDHS (Origin Trace)—into unified investigation workflows for complex debugging scenarios. It focuses on the iterative cycle of **finding values**, **tracing their origins**, **patching state**, and **validating hypotheses**.

For detailed documentation of individual modes:
- Live Object Search fundamentals: [#5.1](#5.1)
- Static Heap Snapshot analysis: [#5.2](#5.2)
- BDHS (Origin Trace) technical details: [#5.3](#5.3)
- Object Similarity Engine internals: [#5.4](#5.4)
- Network interception integration: [#4](#4)

This page assumes familiarity with basic memory concepts and focuses on **workflow composition** rather than individual feature documentation.

---

## The Three Memory Analysis Modes

Wirebrowser provides three complementary approaches to JavaScript memory inspection, each with distinct capabilities and constraints:

| Mode | Execution Context | Search Targets | Mutation Support | Temporal Analysis |
|------|------------------|----------------|------------------|-------------------|
| **Live Object Search** | Runtime heap via CDP | Objects only | ✅ Yes (patching) | ❌ No |
| **Heap Snapshot** | Static V8 snapshot | Objects + primitives | ❌ Read-only | ❌ No |
| **BDHS (Origin Trace)** | Multi-snapshot timeline | Objects + primitives | ❌ Read-only | ✅ Yes |

### Complementary Strengths

- **Live Object Search** excels at runtime manipulation and state exploration
- **Heap Snapshots** capture unreachable values and primitives in closures
- **BDHS** provides temporal dimension: when values appear and which functions introduce them

The power emerges when these modes are **combined sequentially** in investigation workflows.

**Sources:** [README.md:1-185](), [docs/BDHS-Origin-Trace.md:218-246]()

---

## Core Investigation Pattern: Find → Trace → Patch → Validate

The canonical workflow cycle combines all three modes:

```mermaid
graph TB
    subgraph "Phase 1: Discovery"
        Find["<b>Live Object Search</b><br/>Find suspicious value<br/>in runtime heap"]
        Network["<b>Network Interceptor</b><br/>Observe value in<br/>request/response"]
    end
    
    subgraph "Phase 2: Temporal Analysis"
        Trace["<b>BDHS / Origin Trace</b><br/>Trace first appearance<br/>Map to user-land function"]
        Tolerance["<b>Tolerance Window</b><br/>Inspect N snapshots<br/>before/after origin"]
    end
    
    subgraph "Phase 3: Hypothesis Testing"
        Patch["<b>Live Object Patching</b><br/>Modify state/flags<br/>to test causality"]
        Validate["<b>Re-execution</b><br/>Trigger UI action<br/>Observe outcome"]
    end
    
    Network --> Find
    Find --> Trace
    Trace --> Tolerance
    Tolerance --> Patch
    Patch --> Validate
    Validate -.refine hypothesis.-> Trace
    Validate -.new targets.-> Find
    
    style Find fill:#f9f9f9
    style Trace fill:#f9f9f9
    style Patch fill:#f9f9f9
```

**Diagram: Core Investigation Cycle**

This cycle is **not** achievable with traditional debugging tools, which lack:
- Full-heap search capabilities (Live Search)
- Temporal value tracking (BDHS)
- Runtime state mutation (patching)

**Sources:** [docs/BDHS-Origin-Trace.md:274-288]()

---

## Workflow 1: Tracing a Token in an HTTP Request

### Scenario

A suspicious JWT-like token appears in an outgoing request header. DevTools shows only framework internals. The token does not exist in global scope.

### Investigation Steps

```mermaid
sequenceDiagram
    participant User
    participant Network as "Network Module<br/>(Request Interception)"
    participant LiveSearch as "Live Object Search<br/>(Runtime.queryObjects)"
    participant BDHS as "BDHS Module<br/>(HeapProfiler)"
    participant Page as "Puppeteer Page"
    
    User->>Network: Observe token in request header
    User->>LiveSearch: Search live heap with regex
    LiveSearch->>Page: Runtime.queryObjects + remoteObjectId
    Page-->>LiveSearch: Found token in closure
    
    Note over User: Reload page to clear memory
    
    User->>BDHS: Start BDHS with token value
    BDHS->>Page: Set breakpoint on UI event
    BDHS->>Page: Heuristic handler detection
    BDHS->>Page: Step-out execution loop
    
    loop Each function return
        BDHS->>Page: HeapProfiler.takeHeapSnapshot
        BDHS->>BDHS: Parse snapshot, search for token
    end
    
    BDHS-->>User: First match at snapshot N<br/>Function: assembleAuthPayload
    
    Note over User: Token originates from line 1247<br/>in bundle.min.js
```

**Diagram: Token Origin Investigation Sequence**

### Code Flow Mapping

1. **Network observation**: Request intercepted by [src/modules/network/interceptor.js]()
2. **Live search execution**: Uses `Runtime.queryObjects` and `Runtime.getProperties` via CDP
3. **BDHS initialization**: Configures breakpoints and step-out logic in BDHS module
4. **Snapshot capture**: Calls `HeapProfiler.takeHeapSnapshot` at each pause
5. **Snapshot parsing**: Parses `.heapsnapshot` format to search for token

### Critical Code Entities

- Network request model: Captured as `Request` object
- Live search query: Executes via `Runtime.queryObjects` CDP command
- BDHS step-out: Issues `Debugger.stepOut` repeatedly
- Snapshot search: Parses nodes/edges graph to find matching strings

**Sources:** [README.md:14-15](), [README.md:296-310](), [docs/BDHS-Origin-Trace.md:296-310]()

---

## Workflow 2: React State Corruption Investigation

### Scenario

A React component occasionally enters an impossible state: `{ loading: true, error: true }`. Manual debugging cannot reproduce the condition reliably.

### Investigation Strategy

```mermaid
graph TB
    subgraph "Step 1: Structural Search"
        LiveSearch["Live Object Search<br/>(structural similarity)"]
        Pattern["Define pattern:<br/>{loading:true, error:true}"]
    end
    
    subgraph "Step 2: Origin Trace"
        BDHS["BDHS Execution"]
        Handler["Detect event handler<br/>heuristically"]
        StepOut["Step-out loop:<br/>capture snapshot at<br/>each function return"]
    end
    
    subgraph "Step 3: Temporal Context"
        Window["Tolerance Window<br/>(N=5 before, N=15 after)"]
        Before["Snapshots 1-5:<br/>State valid"]
        Origin["Snapshot 6:<br/>Invalid state appears"]
        After["Snapshots 7-21:<br/>State propagates"]
    end
    
    subgraph "Step 4: Patching Test"
        Patch["Patch reducer function<br/>to prevent invalid state"]
        Test["Re-trigger UI flow<br/>Validate fix"]
    end
    
    Pattern --> LiveSearch
    LiveSearch --> BDHS
    BDHS --> Handler
    Handler --> StepOut
    StepOut --> Window
    
    Window --> Before
    Window --> Origin
    Window --> After
    
    Origin --> Patch
    Patch --> Test
```

**Diagram: State Corruption Investigation Flow**

### Detailed Execution Trace

| Snapshot # | Function | State | Match |
|------------|----------|-------|-------|
| 1-5 | `handleClick` → `fetchData` → `updateState` | `{loading: true, error: false}` | ❌ |
| **6** | **`errorReducer`** | **`{loading: true, error: true}`** | ✅ **ORIGIN** |
| 7-15 | `dispatch` → `render` → `commitEffects` | Invalid state persists | ✅ |

### Key Insight

The **tolerance window** reveals the snapshots **before** the invalid state, showing that a race condition in the reducer logic allows both flags to be set simultaneously. Without temporal context, this would appear as a single atomic mutation.

### Patching Strategy

1. **Locate reducer function**: Found in snapshot #6 metadata
2. **Use Live Object Search** to find the reducer in current runtime
3. **Patch reducer** to add state validation logic
4. **Re-trigger** the UI action
5. **Confirm** invalid state no longer occurs

**Sources:** [docs/BDHS-Origin-Trace.md:313-328]()

---

## Workflow 3: DOM XSS Taint Tracing

### Scenario

A potentially dangerous string appears in `innerHTML`. The string originates from user input but has been transformed by unknown processing logic.

### Combined Mode Usage

```mermaid
flowchart TD
    subgraph "Phase 1: Locate Tainted String"
        Observe["Observe dangerous string<br/>in DOM sink (DevTools)"]
        Copy["Copy tainted string value"]
        LiveRegex["Live Object Search<br/>(regex: exact match)"]
        Results["Find 3 object instances<br/>containing string"]
    end
    
    subgraph "Phase 2: Trace All Instances"
        BDHS1["BDHS on Instance 1"]
        BDHS2["BDHS on Instance 2"]
        BDHS3["BDHS on Instance 3"]
        Origins["Compare origin functions"]
    end
    
    subgraph "Phase 3: Identify Common Origin"
        Common["All trace to:<br/>parseUserInput()"]
        Snapshot["Inspect tolerance window:<br/>see sanitization bypass"]
    end
    
    subgraph "Phase 4: Validation"
        PatchValidator["Patch parseUserInput<br/>to log all inputs"]
        TestPayload["Test XSS payload"]
        Confirm["Confirm bypass mechanism"]
    end
    
    Observe --> Copy
    Copy --> LiveRegex
    LiveRegex --> Results
    
    Results --> BDHS1
    Results --> BDHS2
    Results --> BDHS3
    
    BDHS1 --> Origins
    BDHS2 --> Origins
    BDHS3 --> Origins
    
    Origins --> Common
    Common --> Snapshot
    Snapshot --> PatchValidator
    PatchValidator --> TestPayload
    TestPayload --> Confirm
```

**Diagram: DOM XSS Taint Analysis Workflow**

### Investigation Outcomes

1. **Live Search**: Identifies all memory locations containing the tainted string
2. **BDHS (3x runs)**: Confirms all instances originate from `parseUserInput` at line 892
3. **Tolerance Window**: Reveals that a sanitization function executes **before** `parseUserInput` but fails to escape a specific character sequence
4. **Live Patching**: Temporarily replaces `parseUserInput` to log all transformations
5. **Validation**: Confirms the bypass and isolates the vulnerable pattern

### Code Entity Mapping

- **Live Search query**: Uses `Runtime.evaluate` to execute regex against all objects
- **BDHS pause points**: Set via `Debugger.setBreakpoint` on DOM mutation events
- **Snapshot search**: Parses string nodes in heap snapshot graph
- **Patch execution**: Uses `Runtime.callFunctionOn` with modified function body

**Sources:** [docs/BDHS-Origin-Trace.md:332-345]()

---

## Workflow 4: Structural Similarity for Evolving Objects

### Scenario

A minified SPA generates configuration objects with slightly varying structures. Direct value search fails because the object shape changes between runs.

### Similarity-Based Investigation

```mermaid
graph TB
    subgraph "Phase 1: Capture Reference Object"
        Trigger["Trigger UI action once"]
        LiveSearch["Live Object Search<br/>(find config object)"]
        Extract["Extract structure:<br/>{auth:{...}, endpoints:[...]}"]
    end
    
    subgraph "Phase 2: Similarity Search"
        Tokenize["Object Tokenizer<br/>Generate structural tokens"]
        SimHash["Hybrid Similarity Engine<br/>(Jaccard + Dice + SimHash)"]
        FindSimilar["Find all objects with<br/>similarity > 0.85"]
    end
    
    subgraph "Phase 3: Origin Trace"
        BDHS["BDHS using similarity<br/>as search key"]
        Timeline["Capture snapshots<br/>Search each for similar objects"]
        FirstMatch["First match at snapshot N:<br/>Function: buildConfig()"]
    end
    
    subgraph "Phase 4: Mutation Tracking"
        Window["Tolerance window shows:<br/>Object evolves over 8 steps"]
        Mutations["Track structural changes:<br/>endpoints property added at step 3<br/>auth property at step 5"]
    end
    
    Trigger --> LiveSearch
    LiveSearch --> Extract
    Extract --> Tokenize
    Tokenize --> SimHash
    SimHash --> FindSimilar
    
    FindSimilar --> BDHS
    BDHS --> Timeline
    Timeline --> FirstMatch
    FirstMatch --> Window
    Window --> Mutations
```

**Diagram: Structural Similarity Investigation**

### Similarity Engine Details

The Hybrid Structural Similarity Engine operates across all memory modes:

| Component | Algorithm | Purpose |
|-----------|-----------|---------|
| **Tokenizer** | Structural decomposition | Converts objects to comparable tokens |
| **Jaccard** | Set-based similarity | Compares key presence/absence |
| **Dice** | Fuzzy matching | Handles nested key variations |
| **SimHash** | Locality-sensitive hashing | Fast approximate matching |

### Practical Application

1. **Live Search** finds the initial reference object
2. **Similarity Engine** computes structural signature
3. **BDHS** searches each snapshot for objects matching the signature (threshold: 0.85)
4. **Tolerance Window** reveals how the object is **assembled incrementally** over multiple function calls
5. **Live Patching** can modify `buildConfig()` to inject custom properties

This workflow handles cases where **exact value matching fails** due to runtime variations.

**Sources:** [docs/BDHS-Origin-Trace.md:179-215](), [docs/BDHS-Origin-Trace.md:363-375]()

---

## Integrating Network and Memory Analysis

Network interception and memory analysis can be **correlated** to trace data flow from HTTP layer to memory.

### Cross-Layer Investigation Pattern

```mermaid
sequenceDiagram
    participant User
    participant Network as "Network Module"
    participant Memory as "Memory Modules"
    participant Browser as "Puppeteer Browser"
    
    User->>Network: Configure interception scope
    Network->>Browser: Intercept response
    Network->>User: Display response body
    
    User->>Memory: Copy JSON field from response
    User->>Memory: Live Object Search (exact match)
    Memory->>Browser: Runtime.queryObjects
    Browser-->>Memory: Found object in app state
    
    User->>Memory: Start BDHS for object
    Memory->>Browser: Set breakpoint + step-out loop
    
    loop Snapshot capture
        Browser->>Memory: HeapProfiler.takeHeapSnapshot
        Memory->>Memory: Search snapshot
    end
    
    Memory-->>User: Origin: parseAPIResponse()<br/>Line 3421 in bundle.js
    
    Note over User: Response field flows to<br/>memory via parseAPIResponse
```

**Diagram: Network-to-Memory Correlation Flow**

### Use Cases

1. **API Response Tracing**: Intercept response → search JSON field in memory → trace to parsing function
2. **Request Body Origin**: Find request body object in memory → BDHS traces to assembly function
3. **Header Manipulation**: Observe custom header → Live Search finds header builder object → patch to modify value
4. **Variable Substitution**: Network module uses variables → Memory analysis finds where variables are set

### Code Integration Points

- **Network interception**: [src/modules/network/interceptor.js]() captures requests/responses
- **Request/Response models**: Serialize to JSON for easy copying
- **Live Search**: Can paste JSON values directly as search targets
- **BDHS**: Can search for serialized response data in snapshots
- **Variable system**: Shared between Network and Automation modules via Settings Manager

**Sources:** [README.md:137-145]()

---

## Workflow 5: Anti-Bot Flag Reverse Engineering

### Scenario

A minified SPA (~200k lines) contains hidden anti-bot logic controlled by boolean flags. Traditional debugging is impractical due to bundle size.

### Targeted Investigation

```mermaid
graph LR
    subgraph "Phase 1: Flag Discovery"
        Observe["Observe bot detection<br/>behavior"]
        Hypothesis["Hypothesis: boolean flag<br/>controls detection"]
        LivePattern["Live Object Search<br/>(pattern: isBot-like keys)"]
        Found["Find candidate objects<br/>with flag properties"]
    end
    
    subgraph "Phase 2: Similarity Clustering"
        Similar["Similarity Search<br/>Find all similar objects"]
        Cluster["Cluster by structure<br/>(6 object families)"]
    end
    
    subgraph "Phase 3: Origin Mapping"
        BDHS["BDHS on cluster<br/>representative"]
        Origin["Origin: initSecurityFlags()<br/>Lines 134219-134237"]
        Narrow["Narrow from 200k lines<br/>to ~20 line region"]
    end
    
    subgraph "Phase 4: Validation"
        Patch["Live Patch:<br/>Set flag to false"]
        Test["Trigger bot detection"]
        Success["Detection bypassed"]
    end
    
    Observe --> Hypothesis
    Hypothesis --> LivePattern
    LivePattern --> Found
    
    Found --> Similar
    Similar --> Cluster
    
    Cluster --> BDHS
    BDHS --> Origin
    Origin --> Narrow
    
    Narrow --> Patch
    Patch --> Test
    Test --> Success
```

**Diagram: Anti-Bot Logic Investigation**

### Key Techniques

1. **Pattern-based Live Search**: Search for objects with keys matching `/bot|detect|security/i`
2. **Structural Clustering**: Group similar objects to identify related flags
3. **BDHS with Tolerance Window**: Reveals initialization sequence and flag dependencies
4. **Live Patching**: Test hypothesis by toggling flags without code modification

### Investigation Efficiency

| Method | Search Space | Time |
|--------|--------------|------|
| Manual code reading | 200,000 lines | Days/weeks |
| Traditional debugging | All execution paths | Hours |
| **Combined workflow** | **~20 line region** | **Minutes** |

The workflow reduces the investigation space by **4 orders of magnitude**.

**Sources:** [docs/BDHS-Origin-Trace.md:348-361]()

---

## Workflow 6: Closure-Captured Handler Tracing

### Scenario

A dynamically generated event handler exists inside closures, unreachable from global scope. DevTools cannot locate it.

### Closure Analysis Strategy

```mermaid
graph TB
    subgraph "Limitation: Unreachable from Globals"
        DevTools["DevTools Scope Inspector"]
        Globals["window.* search"]
        Fail["Cannot locate handler"]
    end
    
    subgraph "Solution 1: Live Object Search"
        LiveSearch["Live Object Search<br/>(type: function)"]
        Filter["Filter by properties:<br/>length, name pattern"]
        CandidateHandler["Find candidate handlers"]
    end
    
    subgraph "Solution 2: Heap Snapshot"
        Snapshot["Take heap snapshot"]
        ParseNodes["Parse closure nodes"]
        FindClosure["Locate function with<br/>captured environment"]
    end
    
    subgraph "Solution 3: BDHS"
        BDHS["BDHS on function object"]
        Timeline["Capture snapshots including<br/>internal function objects"]
        Factory["Origin: createHandler()<br/>Factory function at line 5629"]
    end
    
    DevTools --> Fail
    Globals --> Fail
    Fail --> LiveSearch
    Fail --> Snapshot
    
    LiveSearch --> CandidateHandler
    Snapshot --> FindClosure
    
    CandidateHandler --> BDHS
    FindClosure --> BDHS
    
    BDHS --> Timeline
    Timeline --> Factory
```

**Diagram: Closure-Captured Handler Investigation**

### Why Traditional Debugging Fails

- **Scope limitation**: DevTools only shows scope chain for paused execution
- **Global search**: Handlers exist only in closures, not on `window`
- **Stack inspection**: Shows framework code, not handler creation point

### Combined Mode Solution

1. **Live Object Search**: Finds function objects by type and pattern matching
2. **Heap Snapshot**: Captures closure environments including `[[Scopes]]` internal property
3. **BDHS**: Traces back to the **factory function** that created the handler
4. **Tolerance Window**: Shows what other closures were created in the same sequence

### Technical Implementation

- **Live Search**: Uses `Runtime.queryObjects` with `function` prototype
- **Snapshot parsing**: Extracts closure nodes from `.heapsnapshot` file format
- **BDHS function search**: Searches snapshot nodes of type `closure`
- **Origin mapping**: Maps byte offset back to factory function in bundle

**Sources:** [docs/BDHS-Origin-Trace.md:377-391]()

---

## Best Practices for Combined Workflows

### 1. Start with the Right Mode

| Investigation Goal | Recommended Starting Mode |
|-------------------|---------------------------|
| Find unknown objects by pattern | **Live Object Search** |
| Inspect specific value in closure | **Heap Snapshot** |
| Trace when/where value appears | **BDHS** |
| Test state mutation hypothesis | **Live Patching** |

### 2. Leverage Tolerance Windows

Always configure BDHS tolerance windows (default: N=5 before, N=15 after) to understand **contextual execution flow**, not just the single origin point.

### 3. Use Structural Similarity for Evolving Objects

When exact value matching fails due to runtime variations, switch to **similarity-based search** with threshold tuning:
- High similarity (>0.95): Nearly identical objects
- Medium similarity (0.80-0.95): Same shape family
- Low similarity (0.60-0.80): Loosely related structures

### 4. Correlate Network and Memory

For API-driven applications:
1. **Intercept** API response
2. **Copy** specific JSON field
3. **Live Search** for field value in memory
4. **BDHS** traces to parsing/processing function
5. **Patch** parser to modify data flow

### 5. Iterate Hypotheses

The workflow is **iterative**, not linear:
- BDHS reveals unexpected origin → refine Live Search query
- Patching fails to affect behavior → run BDHS again to find additional state
- Snapshot search finds multiple instances → use similarity to cluster

### 6. Preserve Investigation State

Use the **API Collection** module to store:
- Network requests that trigger interesting behavior
- Live Search queries that found relevant objects
- BDHS configurations (breakpoint locations, search patterns)
- Patching scripts for reproducible state mutations

**Sources:** [docs/BDHS-Origin-Trace.md:274-288]()

---

## Limitations and Workarounds

### Live Object Search Cannot Find Primitives

**Problem**: Live Search uses `Runtime.queryObjects`, which only returns object references.

**Workaround**: Use **Heap Snapshot Search** for primitives (strings, numbers) in closures.

### BDHS Granularity: Function-Level, Not Line-Level

**Problem**: BDHS maps origins to **function boundaries**, not exact lines.

**Workaround**: Use **tolerance window** to inspect surrounding snapshots and narrow the region manually.

### Framework Noise in BDHS Traces

**Problem**: Step-out pauses may include framework internals.

**Workaround**: Configure **framework blackboxing** heuristics (based on script URLs) to filter vendor code.

### Similarity Threshold Tuning

**Problem**: Structural similarity requires threshold tuning per use case.

**Workaround**: Start with 0.85, adjust based on result quality:
- Too many false positives → increase threshold
- Missing expected matches → decrease threshold

**Sources:** [docs/BDHS-Origin-Trace.md:218-246]()

---

## Summary

Combined investigation workflows leverage the unique strengths of each memory analysis mode:

1. **Live Object Search**: Runtime visibility and state manipulation
2. **Heap Snapshots**: Comprehensive memory dumps including unreachable values
3. **BDHS**: Temporal analysis revealing origins and mutation points

The canonical pattern is **find → trace → patch → validate**, but real investigations require flexible mode switching based on intermediate findings.

By integrating network interception, similarity-based clustering, and tolerance windows for contextual analysis, these workflows enable investigation of deeply obfuscated, framework-heavy, asynchronous JavaScript applications that resist traditional debugging approaches.

**Sources:** [README.md:1-185](), [docs/BDHS-Origin-Trace.md:1-448]()

---

# Page: Framework Blackboxing

# Framework Blackboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BDHS-Origin-Trace.md](docs/BDHS-Origin-Trace.md)
- [docs/index.md](docs/index.md)

</details>



**Purpose and Scope**: This page explains how BDHS (Breakpoint-Driven Heap Search) bypasses framework internals to focus on user-land code during temporal heap analysis. Framework blackboxing enables BDHS to identify the actual user functions responsible for creating or modifying values, rather than attributing origins to framework wrapper code that obscures causality.

For comprehensive BDHS feature documentation, see [Origin Trace (BDHS)](#5.3). For workflows combining BDHS with other memory tools, see [Combined Investigation Workflows](#13.1).

---

## The Framework Visibility Problem

Modern JavaScript frameworks wrap user code in layers of abstraction, making it difficult to trace where values originate or which user-land function is responsible for a specific behavior.

### Framework Abstraction Layers

```mermaid
graph TB
    UserEvent["User Event<br/>(click, input, etc.)"]
    BrowserAPI["Browser Event API<br/>addEventListener"]
    FrameworkEventSystem["Framework Event System<br/>(React SyntheticEvent,<br/>Vue event handlers, etc.)"]
    FrameworkInternals["Framework Internals<br/>(reconciliation, scheduling,<br/>state updates, diffing)"]
    UserHandler["User-Land Handler<br/>(your onClick function)"]
    UserLogic["User-Land Logic<br/>(business logic, state updates)"]
    
    UserEvent --> BrowserAPI
    BrowserAPI --> FrameworkEventSystem
    FrameworkEventSystem --> FrameworkInternals
    FrameworkInternals --> UserHandler
    UserHandler --> UserLogic
    
    style UserHandler fill:#f9f9f9
    style UserLogic fill:#f9f9f9
```

**Diagram: Event flow through framework abstraction layers**

When a user clicks a button in a React application, the actual execution path involves:

1. Browser native event dispatch
2. React's synthetic event system
3. React's event delegation and batching
4. React's reconciliation scheduler
5. Framework-managed callback invocation
6. Finally, the user's `onClick` handler

Traditional debugging tools show all these layers. A stack trace reveals dozens of framework functions before reaching user code. Setting breakpoints naively would pause execution inside framework internals, making it difficult to understand which user-land function is responsible for a value's origin.

Sources: [docs/BDHS-Origin-Trace.md:36-51]()

---

## Handler Detection Heuristics

BDHS uses **handler detection** to bypass framework event systems and locate the actual user-land handler function associated with a DOM event.

### Handler Detection Process

```mermaid
graph TB
    UserTriggersEvent["User triggers event<br/>(e.g., button click)"]
    InitialBreakpoint["Initial breakpoint<br/>on event"]
    HeuristicAnalysis["Heuristic Handler Detection"]
    
    CheckReactFiber["Check React Fiber<br/>for event props"]
    CheckVueListeners["Check Vue<br/>__vueParentComponent"]
    CheckDOMProps["Check DOM element<br/>event properties"]
    CheckEventListeners["Enumerate getEventListeners()"]
    
    IdentifyHandler["Resolve user-land<br/>handler function"]
    AttachBreakpoint["Attach breakpoint<br/>to handler"]
    StepOutExecution["Begin step-out<br/>execution"]
    
    UserTriggersEvent --> InitialBreakpoint
    InitialBreakpoint --> HeuristicAnalysis
    
    HeuristicAnalysis --> CheckReactFiber
    HeuristicAnalysis --> CheckVueListeners
    HeuristicAnalysis --> CheckDOMProps
    HeuristicAnalysis --> CheckEventListeners
    
    CheckReactFiber --> IdentifyHandler
    CheckVueListeners --> IdentifyHandler
    CheckDOMProps --> IdentifyHandler
    CheckEventListeners --> IdentifyHandler
    
    IdentifyHandler --> AttachBreakpoint
    AttachBreakpoint --> StepOutExecution
```

**Diagram: Handler detection heuristics pipeline**

Handler detection is **not fully deterministic** but works effectively in most real-world SPAs. The heuristics attempt to:

| Framework | Detection Strategy |
|-----------|-------------------|
| **React** | Inspect React Fiber internals (`__reactFiber$...`, `memoizedProps`) to find event handler props |
| **Vue** | Check `__vueParentComponent` or internal listener maps |
| **Angular** | Examine `__ngContext__` or event manager registrations |
| **Vanilla** | Use `getEventListeners()` (Chrome DevTools API) to enumerate registered handlers |
| **Framework-agnostic** | Fall back to inspecting DOM element properties (`onclick`, `__handler__`, etc.) |

The goal is to resolve a breakpoint target that represents **user code** rather than framework dispatch logic.

Sources: [docs/BDHS-Origin-Trace.md:76-86]()

---

## Step-Out Execution Strategy

After identifying the user-land handler, BDHS uses **step-out stepping** to create a sparse, semantically meaningful execution timeline.

### Step-Out vs. Traditional Stepping

```mermaid
sequenceDiagram
    participant User as "User-Land Code"
    participant Framework as "Framework Internals"
    participant BDHS as "BDHS Execution"
    
    Note over User,BDHS: Traditional Step-In/Over
    User->>Framework: Call framework API
    Framework->>Framework: Internal scheduling
    Framework->>Framework: Virtual DOM operations
    Framework->>Framework: Batching/reconciliation
    Framework->>User: Invoke callback
    Note over Framework: Debugger pauses at EVERY step<br/>(hundreds of framework functions)
    
    Note over User,BDHS: BDHS Step-Out Strategy
    User->>Framework: Call framework API
    Note over Framework: Framework executes<br/>(no pause)
    Framework->>User: Invoke callback
    Note over BDHS: PAUSE: function boundary
    User->>User: Execute logic
    Note over BDHS: PAUSE: function boundary
    User->>Framework: Another API call
    Note over Framework: Framework executes<br/>(no pause)
    Framework->>User: Return to user code
    Note over BDHS: PAUSE: function boundary
```

**Diagram: Step-out execution creates sparse semantic timeline**

### Why Step-Out?

Traditional stepping approaches:
- **Step-in**: Follows every function call, including deep framework internals
- **Step-over**: Still executes line-by-line, pausing thousands of times
- **Conditional breakpoints**: Require knowing where to break in advance

**BDHS step-out execution**:
- Issues sequential `Debugger.stepOut` CDP commands
- Pauses only at **function return boundaries**
- Skips framework internals entirely
- Creates a **sparse sampling** of meaningful execution points

This produces a timeline aligned with:
- Real user-land logic boundaries
- Places where values are typically created or transformed
- Semantic control flow rather than low-level instruction flow

The result is not a complete execution trace, but a **semantically filtered timeline** that focuses on user code.

Sources: [docs/BDHS-Origin-Trace.md:87-102]()

---

## Snapshot Capture at Function Boundaries

At each step-out pause, BDHS captures a complete heap snapshot using `HeapProfiler.takeHeapSnapshot`.

### Temporal Snapshot Timeline

```mermaid
graph LR
    Handler["User Handler<br/>Invoked"]
    Snap1["Snapshot 1<br/>Handler return"]
    Snap2["Snapshot 2<br/>Helper return"]
    Snap3["Snapshot 3<br/>setState return"]
    Snap4["Snapshot 4<br/>Callback return"]
    SnapN["Snapshot N<br/>Event complete"]
    
    Handler -->|"step-out"| Snap1
    Snap1 -->|"step-out"| Snap2
    Snap2 -->|"step-out"| Snap3
    Snap3 -->|"step-out"| Snap4
    Snap4 -->|"step-out"| SnapN
    
    Snap1 -.->|"search"| Search1["Search for<br/>target value"]
    Snap2 -.->|"search"| Search2["Search for<br/>target value"]
    Snap3 -.->|"search"| Search3["Search for<br/>target value"]
    Snap4 -.->|"search"| Search4["✓ FOUND<br/>First occurrence"]
```

**Diagram: Snapshot capture and search timeline**

Each snapshot includes:
- All objects in the heap
- All primitives (strings, numbers)
- Closure-captured values
- Internal framework data structures
- Unreachable nodes

BDHS searches each snapshot for the target value or structural pattern. The **first snapshot** containing a match represents the origin in time.

Sources: [docs/BDHS-Origin-Trace.md:105-131]()

---

## Origin Mapping and Blackboxing

When BDHS identifies the origin snapshot, it must map that temporal point back to a **user-land function** rather than framework code.

### Origin to Code Mapping Process

```mermaid
graph TB
    OriginSnapshot["Origin Snapshot<br/>(first match found)"]
    CallStack["Extract Call Stack<br/>from paused state"]
    FilterFramework["Filter Framework Frames"]
    
    CheckScriptURL["Check script URL"]
    IsNodeModules{"URL contains<br/>node_modules/<br/>webpack/<br/>framework name?"}
    IsMinified{"Function name<br/>is minified or<br/>framework internal?"}
    IsUserCode["Identify as<br/>User Code"]
    
    MapToFunction["Map to User-Land<br/>Function"]
    ReportOrigin["Report Origin:<br/>script URL + byte offset"]
    
    OriginSnapshot --> CallStack
    CallStack --> FilterFramework
    
    FilterFramework --> CheckScriptURL
    CheckScriptURL --> IsNodeModules
    IsNodeModules -->|"No"| IsMinified
    IsNodeModules -->|"Yes"| FilterFramework
    
    IsMinified -->|"No"| IsUserCode
    IsMinified -->|"Yes"| FilterFramework
    
    IsUserCode --> MapToFunction
    MapToFunction --> ReportOrigin
```

**Diagram: Origin mapping with framework blackboxing**

### Blackboxing Heuristics

BDHS applies heuristics to filter out framework code when mapping origins:

| Heuristic | Description |
|-----------|-------------|
| **URL patterns** | Exclude frames from `node_modules/`, `webpack/`, `react-dom.production.min.js` |
| **Function name patterns** | Skip functions named like `__webpack_require__`, `schedulerCallback`, `performUnitOfWork` |
| **Internal markers** | Ignore frames with framework-specific internal naming conventions |
| **Source map hints** | Use source maps to identify original user code vs. bundled framework code |

The result is a reference to the **user-land function** responsible for introducing the value, expressed as:
- Script URL
- Byte offset (or line/column if source maps available)
- Function name (if available and meaningful)

Sources: [docs/BDHS-Origin-Trace.md:133-150]()

---

## Tolerance Window Context

The tolerance window enhances framework blackboxing by providing execution context around the origin.

### Tolerance Window Snapshot Range

```mermaid
graph LR
    Before5["Snapshot N-5<br/>(before)"]
    Before4["Snapshot N-4"]
    Before3["Snapshot N-3"]
    Before2["Snapshot N-2"]
    Before1["Snapshot N-1"]
    Origin["Snapshot N<br/>✓ ORIGIN<br/>(first match)"]
    After1["Snapshot N+1"]
    After2["Snapshot N+2"]
    AfterN["Snapshot N+15<br/>(after)"]
    
    Before5 --> Before4
    Before4 --> Before3
    Before3 --> Before2
    Before2 --> Before1
    Before1 --> Origin
    Origin --> After1
    After1 --> After2
    After2 --> AfterN
    
    style Origin fill:#f9f9f9
```

**Diagram: Tolerance window captures snapshots before and after origin**

The tolerance window (configurable, e.g., 5 before / 15 after) provides:
- **Precursor context**: Snapshots before origin show preparatory data structures
- **Origin snapshot**: First appearance of target value
- **Evolution context**: Snapshots after origin show how value mutates

This helps understand:
- Which functions prepare data before the value appears
- Whether multiple user-land functions participate in creation
- How framework state updates propagate after user code returns

In framework-heavy SPAs, objects are often assembled across multiple user-land functions with framework coordination in between. The tolerance window makes this collaborative construction visible.

Sources: [docs/BDHS-Origin-Trace.md:152-176]()

---

## Limitations and Trade-offs

Framework blackboxing in BDHS involves heuristics and trade-offs.

### Known Limitations

| Limitation | Impact | Mitigation |
|------------|--------|------------|
| **Handler detection is heuristic** | May fail to identify handler in some frameworks or custom event systems | Falls back to initial event breakpoint; user may need to manually identify handler |
| **Step-out is not complete trace** | Misses code paths not in direct call chain (e.g., async callbacks scheduled for later) | BDHS captures snapshots at available boundaries; async values may appear in later snapshots |
| **Single-file bundles** | All code (user + framework) in one file makes URL-based blackboxing impossible | Relies on function name heuristics and internal markers; less reliable |
| **Minified code** | Function names lost, making blackboxing harder | Falls back to URL patterns and structural analysis |
| **Framework updates** | Framework internals change, breaking detection heuristics | Heuristics designed to be framework-agnostic where possible |

### Design Trade-offs

**Precision vs. Completeness**:
- BDHS prioritizes **semantic relevance** (user-land functions) over completeness (every instruction)
- A sparse timeline is more useful than an overwhelming trace of framework internals

**Determinism vs. Practicality**:
- Handler detection is not guaranteed to work in all cases
- In practice, it works for the majority of real-world SPAs (React, Vue, Angular, Svelte)

**Granularity**:
- BDHS identifies the **function** responsible, not the exact line
- This is due to:
  - Snapshot capture timing (at function boundaries, not mid-execution)
  - CDP granularity limitations
  - Framework code obfuscation

The tolerance window compensates for some granularity loss by providing contextual snapshots.

Sources: [docs/BDHS-Origin-Trace.md:413-416](), [docs/BDHS-Origin-Trace.md:143-150]()

---

## Practical Examples

### Example: Tracing a Token Through React Layers

A JWT-like string appears in an outgoing request. Traditional debugging shows only React framework calls.

**Without framework blackboxing**:
```
Stack trace at token appearance:
1. scheduleCallback (react-dom.production.min.js:1234)
2. performSyncWorkOnRoot (react-dom.production.min.js:5678)
3. commitRoot (react-dom.production.min.js:9012)
4. commitMutationEffects (react-dom.production.min.js:3456)
5. ... (dozens more framework functions)
99. ??? (user code buried somewhere)
```

**With BDHS handler detection + step-out + blackboxing**:
1. BDHS detects the click handler: `handleLogin` in `LoginForm.jsx`
2. Step-out execution captures snapshots at user-land function boundaries
3. First snapshot containing token: after `assembleAuthPayload()` returns
4. **Origin mapped to**: `assembleAuthPayload` function in `auth-utils.js:45`

The investigation immediately identifies the user function responsible, skipping all React internals.

---

### Example: Invalid State in Minified Vue Bundle

A component enters an impossible state. The bundle is a single 200KB minified file.

**BDHS behavior**:
- Handler detection attempts to find Vue event handler using `__vueParentComponent`
- Step-out execution creates sparse timeline
- Blackboxing heuristics examine function names in call stack
- Functions named like `_vm._s`, `_c`, `_l` (Vue internal) are filtered
- User-land function identified by naming convention: `updateCartState` (not minified because it's exported)

**Result**: Origin narrowed to ~20 lines in the minified bundle where `updateCartState` appears.

Sources: [docs/BDHS-Origin-Trace.md:295-360]()

---

## Integration with Other BDHS Features

Framework blackboxing works in combination with other BDHS capabilities:

| Feature | How Framework Blackboxing Helps |
|---------|--------------------------------|
| **Structural similarity search** | Origins are mapped to user code even when searching by object shape |
| **Primitive value search** | String/number origins traced to user functions, not framework serializers |
| **Tolerance window** | Before/after snapshots show user-land functions in context |
| **Live Object Search integration** | Values found in live heap can be traced to user origins via BDHS |

Framework blackboxing is a **cross-cutting concern** that improves all BDHS analysis modes by focusing results on actionable user code.

Sources: [docs/BDHS-Origin-Trace.md:179-214]()

---

## Future Enhancements

Planned improvements to framework blackboxing:

- **Deeper single-file bundle analysis**: Use AST parsing to identify framework vs. user code regions within minified bundles
- **Adaptive heuristics**: Learn framework patterns from previous executions to improve handler detection
- **Source map integration**: Better utilization of source maps to identify user code boundaries
- **Custom blackbox rules**: Allow users to define their own framework/vendor code patterns to ignore
- **Framework-specific profiles**: Pre-configured detection strategies for popular frameworks

Sources: [docs/BDHS-Origin-Trace.md:413-416]()

---

# Page: Variable Substitution System

# Variable Substitution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/common/models.js](src/common/models.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



## Purpose

This document describes the variable substitution system in Wirebrowser, which provides a template mechanism for parameterizing network requests and automation scripts. The system allows users to define reusable named values that can be referenced throughout the application using a `{{ }}` syntax.

For information about how variables integrate with automation scripts, see [Variables and Utilities](#6.3). For details on network request manipulation, see [Request and Response Models](#4.1).

---

## Overview

The Variable Substitution System enables users to define named template variables that are dynamically replaced at runtime. Variables are stored in global settings and can be referenced in:

- Network request URLs
- Network request headers (both names and values)
- Network request body data
- Automation scripts (via `Utils.getVar()`)

Variables use a double-brace syntax: `{{variableName}}`. When a string containing this syntax is processed, the system replaces the token with the variable's configured value.

**Sources:** [src/gui/components/settings-modal.jsx:84-88]()

---

## Variable Syntax

### Basic Substitution

Variables are referenced using the syntax `{{variableName}}`, where `variableName` is the identifier defined in settings. The system performs text replacement wherever this pattern appears.

### Literal Display (Escape Syntax)

To display the literal text `{{variableName}}` without substitution, use the escape syntax: `{{=variableName}}`. The equals sign prefix prevents the variable from being expanded.

**Sources:** [src/gui/components/settings-modal.jsx:87]()

---

## Variable Definition and Storage

### Settings Storage

Variables are stored in the global settings hierarchy at `settings.global.variables`. Each variable is a key-value pair where:
- **Key**: Variable name (used in the `{{ }}` syntax)
- **Value**: The text that will replace the variable reference

### Variables Editor UI

The Settings Modal provides a dedicated Variables Editor interface for managing variables:

```mermaid
graph TB
    SettingsModal["SettingsModal Component"]
    VariablesEditor["VariablesEditor Component"]
    TableComponent["Table Component<br/>(AG-Grid wrapper)"]
    GlobalSettings["settings.global.variables<br/>(lowdb storage)"]
    
    SettingsModal -->|"tabItems[0]"| VariablesEditor
    VariablesEditor -->|"tableRef.current"| TableComponent
    VariablesEditor -->|"varEditorRef.current.get()"| SettingsModal
    SettingsModal -->|"updateSettings('global', ...)"| GlobalSettings
    
    TableComponent -->|"displays rows"| VariableRows["Variable Rows<br/>{id: name, value: value}"]
    TableComponent -->|"add/delete/edit"| VariableRows
```

The editor provides:
- **Add Variable**: Creates a new name-value pair
- **Edit**: In-place editing of variable names and values
- **Delete**: Removes a variable
- **Validation**: Prevents duplicate variable names

**Sources:** [src/gui/components/settings-modal.jsx:9-91](), [src/gui/components/settings-modal.jsx:40-56]()

---

## Variable Substitution in Network Requests

### Request Model Integration

The `Request` class in [src/common/models.js]() provides methods for obtaining variable-substituted versions of request components:

| Method | Purpose | Returns |
|--------|---------|---------|
| `vurl(vars)` | Substitutes variables in URL | String with variables replaced |
| `vheaders(vars)` | Substitutes variables in all header names and values | Object with substituted headers |
| `vdata(vars)` | Substitutes variables in request body | String with variables replaced |

### Substitution Flow

```mermaid
sequenceDiagram
    participant User as "User/Network Module"
    participant Request as "Request Model Instance"
    participant ReplaceVars as "replaceVars() function"
    participant Settings as "Global Variables"
    
    User->>Request: "request.vurl(vars)"
    Request->>ReplaceVars: "replaceVars(this.url, vars)"
    ReplaceVars->>Settings: "Lookup {{var}} tokens"
    Settings-->>ReplaceVars: "Variable values"
    ReplaceVars-->>Request: "Substituted URL string"
    Request-->>User: "Return processed URL"
    
    User->>Request: "request.vheaders(vars)"
    loop For each header
        Request->>ReplaceVars: "replaceVars(name, vars)"
        Request->>ReplaceVars: "replaceVars(value, vars)"
    end
    Request-->>User: "Return substituted headers object"
    
    User->>Request: "request.vdata(vars)"
    Request->>ReplaceVars: "replaceVars(this.data, vars)"
    Request-->>User: "Return substituted body"
```

### Implementation Details

The `NetworkMessage` base class (parent of both `Request` and `Response`) implements the variable substitution methods:

#### URL Substitution
[src/common/models.js:234-236]()
```
vurl(vars) {
  return replaceVars(this.url, vars);
}
```

#### Header Substitution
[src/common/models.js:74-80]()
```
vheaders(vars) {
  const h = {};
  for (const n in this.headers) {
    h[replaceVars(n, vars)] = replaceVars(this.headers[n], vars);
  }
  return h;
}
```

This method:
1. Creates a new headers object
2. Iterates through each header
3. Substitutes variables in both the header name and value
4. Returns the fully-substituted headers object

#### Data Substitution
[src/common/models.js:82-87]()
```
vdata(vars) {
  if (!this.data) {
    return this.data;
  }
  return replaceVars(this.data, vars);
}
```

**Sources:** [src/common/models.js:74-87](), [src/common/models.js:234-236]()

---

## Variable Access in Automation Scripts

### Utils.getVar() Function

Automation scripts (both browser-side and Puppeteer-side) can access variable values programmatically using the `Utils.getVar(name)` function. This provides runtime access to the variable registry.

```mermaid
graph TB
    Script["Automation Script<br/>(Browser or Node context)"]
    UtilsAPI["Utils.getVar(name) API"]
    GlobalVars["settings.global.variables"]
    
    Script -->|"Utils.getVar('apiKey')"| UtilsAPI
    UtilsAPI -->|"lookup in"| GlobalVars
    GlobalVars -->|"return value"| UtilsAPI
    UtilsAPI -->|"return value"| Script
    
    Script -->|"Example: Use in request"| HTTPRequest["fetch(url, {<br/>headers: {<br/>  'X-API-Key': Utils.getVar('apiKey')<br/>}<br/>})"]
```

This allows scripts to:
- Read variable values dynamically
- Construct parameterized requests
- Share configuration between manual requests and automated scripts
- Avoid hardcoding sensitive values like API keys

For complete documentation of the `Utils` API in automation contexts, see [Variables and Utilities](#6.3).

**Sources:** [src/gui/components/settings-modal.jsx:85-86]()

---

## Variable Substitution Engine

### The replaceVars Function

The core substitution logic is implemented in the `replaceVars` function from `src/common/utils.js`. This function:

1. **Scans** the input string for `{{...}}` patterns
2. **Extracts** variable names from within the braces
3. **Looks up** values from the provided `vars` object
4. **Replaces** tokens with their corresponding values
5. **Handles** the escape syntax `{{=...}}` for literal display

```mermaid
graph TB
    Input["Input String<br/>'GET {{baseUrl}}/api/{{endpoint}}'"]
    Scanner["Pattern Scanner<br/>Detect {{ }} tokens"]
    Escape["Escape Handler<br/>Check for {{= prefix"]
    Lookup["Variable Lookup<br/>vars[name]"]
    Replace["String Replacement"]
    Output["Output String<br/>'GET https://example.com/api/users'"]
    
    Input --> Scanner
    Scanner --> Escape
    
    Escape -->|"{{=name}}"| Literal["Keep literal {{name}}"]
    Escape -->|"{{name}}"| Lookup
    
    Lookup -->|"found"| Replace
    Lookup -->|"not found"| KeepToken["Keep {{name}} unchanged"]
    
    Replace --> Output
    Literal --> Output
    KeepToken --> Output
```

### Integration Points

The `replaceVars` function is imported and used by:

- **Request Model**: For URL, header, and body substitution [src/common/models.js:1]()
- **Response Model**: Inherits header and data substitution from `NetworkMessage`
- **Network Module**: When executing or replaying requests with variables
- **Automation Module**: When `Utils.getVar()` is called from scripts

**Sources:** [src/common/models.js:1](), [src/common/models.js:74-87]()

---

## Usage Examples

### Example 1: API Endpoint Configuration

**Variables Defined:**
| Name | Value |
|------|-------|
| `baseUrl` | `https://api.example.com` |
| `apiVersion` | `v2` |
| `apiKey` | `sk_live_abc123...` |

**Request with Variables:**
```
GET {{baseUrl}}/{{apiVersion}}/users HTTP/1.1
Host: api.example.com
Authorization: Bearer {{apiKey}}
Content-Type: application/json
```

**After Substitution:**
```
GET https://api.example.com/v2/users HTTP/1.1
Host: api.example.com
Authorization: Bearer sk_live_abc123...
Content-Type: application/json
```

### Example 2: Environment Switching

Variables enable easy switching between environments:

| Name | Development | Production |
|------|------------|------------|
| `baseUrl` | `http://localhost:3000` | `https://api.prod.com` |
| `dbName` | `dev_database` | `prod_database` |
| `debug` | `true` | `false` |

### Example 3: Literal Display

**Input:**
```
The variable syntax is {{=userName}}, not {userName}.
```

**Output:**
```
The variable syntax is {{userName}}, not {userName}.
```

The `{{=` prefix prevents substitution.

---

## Architecture Integration

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Settings Layer"
        UI["Settings Modal UI<br/>VariablesEditor"]
        Storage["lowdb Storage<br/>settings.global.variables"]
    end
    
    subgraph "Network Module"
        RequestEditor["Request Editor"]
        RequestModel["Request Model Instance"]
        NetworkInterceptor["Network Interceptor"]
    end
    
    subgraph "Automation Module"
        BrowserScript["Browser-Side Script"]
        NodeScript["Puppeteer Script"]
        UtilsAPI["Utils.getVar()"]
    end
    
    subgraph "Substitution Engine"
        ReplaceVars["replaceVars(str, vars)<br/>from utils.js"]
    end
    
    UI -->|"save variables"| Storage
    
    Storage -->|"provide vars object"| RequestModel
    Storage -->|"provide vars object"| UtilsAPI
    
    RequestEditor -->|"request.vurl(vars)"| RequestModel
    RequestEditor -->|"request.vheaders(vars)"| RequestModel
    RequestEditor -->|"request.vdata(vars)"| RequestModel
    
    NetworkInterceptor -->|"applies variables when executing"| RequestModel
    
    RequestModel -->|"calls"| ReplaceVars
    
    BrowserScript -->|"Utils.getVar('name')"| UtilsAPI
    NodeScript -->|"Utils.getVar('name')"| UtilsAPI
    
    UtilsAPI -->|"returns value from"| Storage
```

The variable system acts as a cross-cutting concern, providing configuration values to multiple modules through a unified interface.

**Sources:** [src/common/models.js:1](), [src/common/models.js:74-87](), [src/gui/components/settings-modal.jsx:9-91]()

---

## Validation and Error Handling

### Duplicate Name Prevention

The Variables Editor validates that variable names are unique before saving:

[src/gui/components/settings-modal.jsx:43-51]()
```
for (const row of tableRef.current.getAllRows()) {
  if (row.id in rows) {
    showNotification({
      type: "error",
      message: "Duplicate Variable Name",
      description: `Variable name must be unique, duplicated: ${row.id}`
    })
    return null;
  }
  rows[row.id] = row.value;
}
```

### Undefined Variable Behavior

When a variable reference like `{{undefinedVar}}` is encountered but the variable is not defined in settings:
- The token is typically left unchanged in the output
- No error is raised (fail-safe behavior)
- This allows requests to be stored with variable placeholders even before the variables are defined

**Sources:** [src/gui/components/settings-modal.jsx:43-51]()

---

## Implementation Summary

### Key Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `VariablesEditor` | [src/gui/components/settings-modal.jsx:9-91]() | UI for defining and managing variables |
| `replaceVars()` | `src/common/utils.js` | Core substitution algorithm |
| `Request.vurl()` | [src/common/models.js:234-236]() | URL substitution interface |
| `Request.vheaders()` | [src/common/models.js:74-80]() | Header substitution interface |
| `Request.vdata()` | [src/common/models.js:82-87]() | Body substitution interface |
| `Utils.getVar()` | Referenced in automation contexts | Script-side variable access |
| Settings storage | `settings.global.variables` | Persistent variable storage |

### Variable Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Undefined: "Variable not yet created"
    Undefined --> Defined: "User creates via Settings UI"
    Defined --> Referenced: "Used in {{var}} syntax"
    Referenced --> Substituted: "replaceVars() called"
    Substituted --> Referenced: "Can be reused multiple times"
    Defined --> Updated: "User edits value in Settings"
    Updated --> Defined: "Changes saved"
    Defined --> Deleted: "User removes variable"
    Deleted --> [*]
```

**Sources:** [src/common/models.js:74-87](), [src/gui/components/settings-modal.jsx:9-91]()