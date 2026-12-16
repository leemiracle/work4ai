<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 1 Overview · fetched 2026-11-16 -->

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

