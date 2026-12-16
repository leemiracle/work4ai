<!-- source: DeepWiki mcp.deepwiki.com · repo adityatelange/frida-ui · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

Frida-UI is a web-based user interface for [Frida](https://frida.re/), the dynamic instrumentation toolkit. It provides a browser-accessible control panel for connecting to devices, managing application processes, injecting JavaScript instrumentation scripts, and monitoring real-time console output. The system is designed primarily for Android application penetration testing and reverse engineering workflows.

This document provides a high-level architectural overview of the three-tier system architecture, identifies the major components and their responsibilities, and explains how data flows between the browser frontend, Python backend, and target devices. For installation and setup instructions, see [Getting Started](#2). For detailed subsystem documentation, refer to [Frontend Architecture](#3) and [Backend Architecture](#4).

**Sources:** [README.md:1-11](), [README.md:26-43]()

---

## System Architecture

Frida-UI implements a classic three-tier web application architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph Browser["Browser Tier"]
        HTML["index.html<br/>UI Structure"]
        CSS["styles.css<br/>Visual Theme"]
        JS["script.js<br/>Application Logic"]
    end
    
    subgraph Backend["Backend Tier (Python)"]
        Server["server.py<br/>FastAPI REST Server"]
        FridaMgr["frida_manager.py<br/>Frida Abstraction Layer"]
        CodeShare["codeshare.py<br/>Script Fetching"]
    end
    
    subgraph Target["Target Tier"]
        FridaServer["frida-server<br/>(Android/iOS Device)"]
        Apps["Target Applications"]
    end
    
    JS -->|"HTTP REST<br/>(apiCall)"| Server
    Server -->|"Delegates to"| FridaMgr
    Server -->|"Fetches from"| CodeShare
    FridaMgr -->|"Frida Protocol<br/>(USB/Network)"| FridaServer
    CodeShare -->|"HTTPS GET"| CSService["codeshare.frida.re"]
    FridaServer -->|"Instruments"| Apps
```

**Diagram: Three-Tier System Architecture**

The **Browser Tier** hosts the complete user interface as a single-page application (SPA) that runs entirely in the user's web browser. The **Backend Tier** provides a REST API layer and abstracts Frida's Python library, handling device management, session lifecycle, and script injection. The **Target Tier** consists of mobile devices running `frida-server`, which performs the actual instrumentation of target applications.

**Sources:** [frida_ui/server.py:1-34](), [frida_ui/static/script.js:1-93](), [frida_ui/modules/frida_manager.py:1-26]()

---

## Component Responsibilities

### Frontend Components

| File | Lines | Role |
|------|-------|------|
| `frida_ui/static/index.html` | N/A | Defines the DOM structure including device dropdown, application sidebar, script editor container, console output, and CodeShare queue |
| `frida_ui/static/script.js` | ~1350 | Manages all application state (`appSessions`, `selectedApp`, `codeshareQueue`), implements REST API communication via `apiCall()`, handles UI events, and polls for script messages every 1 second |
| `frida_ui/static/styles.css` | N/A | Implements dark theme with CSS custom properties, defines resizable panel layouts, and provides interactive component states |

The frontend maintains application state in global JavaScript variables and persists critical data (selected device, selected app, CodeShare queue, panel sizes) to `localStorage` for session continuity.

**Sources:** [frida_ui/static/script.js:3-16](), [frida_ui/static/script.js:18-60]()

### Backend Components

```mermaid
graph LR
    subgraph FastAPI["server.py FastAPI App"]
        Routes["REST Endpoints"]
    end
    
    subgraph FridaManager["frida_manager.py FridaManager Class"]
        DeviceMgmt["Device Management<br/>add_remote_device()<br/>list_devices()"]
        SessionMgmt["Session Management<br/>attach()<br/>spawn_and_attach()<br/>spawn_and_run()"]
        ScriptMgmt["Script Management<br/>create_script()<br/>list_script_messages()"]
        State["State Tracking<br/>sessions{}<br/>scripts{}<br/>message_queues{}"]
    end
    
    subgraph CodeShareModule["codeshare.py"]
        Fetch["fetch_codeshare_script()"]
    end
    
    Routes -->|"Delegates"| DeviceMgmt
    Routes -->|"Delegates"| SessionMgmt
    Routes -->|"Delegates"| ScriptMgmt
    SessionMgmt -->|"Uses"| State
    ScriptMgmt -->|"Uses"| State
    Routes -->|"Calls"| Fetch
```

**Diagram: Backend Component Structure**

The `FridaManager` class maintains three core dictionaries protected by `threading.Lock`:
- `sessions`: Maps session IDs to device/session/PID tuples
- `scripts`: Maps script IDs to session IDs and script objects
- `message_queues`: Maps script IDs to lists of messages received from injected scripts

**Sources:** [frida_ui/modules/frida_manager.py:16-25](), [frida_ui/server.py:16-28]()

---

## Communication Patterns

### REST API Endpoints

The backend exposes the following endpoint groups:

| Endpoint Pattern | HTTP Method | Purpose |
|-----------------|-------------|---------|
| `/api/devices` | GET | List all available Frida devices |
| `/api/devices/remote` | POST | Add a remote device connection |
| `/api/devices/remote/{id}` | DELETE | Remove a remote device |
| `/api/devices/{id}/apps` | GET | List installed applications on device |
| `/api/attach` | POST | Attach to a running process |
| `/api/spawn` | POST | Spawn an application (paused) |
| `/api/spawn_and_run` | POST | Spawn + inject script + resume |
| `/api/script` | POST | Inject script into existing session |
| `/api/codeshare/load` | POST | Fetch and inject CodeShare script |
| `/api/session/{id}/alive` | GET | Check if session process is running |
| `/api/scripts/{id}/messages` | GET | Retrieve queued messages from script |
| `/api/detach` | POST | Detach from session |
| `/api/kill` | POST | Terminate a process |

**Sources:** [frida_ui/static/script.js:62-77](), [frida_ui/server.py:36-223]()

### Message Polling Mechanism

```mermaid
sequenceDiagram
    participant Browser as "script.js<br/>pollMessages()"
    participant Backend as "server.py"
    participant FridaMgr as "FridaManager"
    participant Queue as "message_queues{}"
    
    loop Every 1 second
        Browser->>Backend: "GET /api/session/{id}/alive"
        Backend->>FridaMgr: "is_session_alive(session_id)"
        FridaMgr-->>Backend: "true/false"
        Backend-->>Browser: "{alive: true}"
        
        Browser->>Backend: "GET /api/scripts/{id}/messages?clear=true"
        Backend->>FridaMgr: "list_script_messages(script_id)"
        FridaMgr->>Queue: "Read and clear"
        Queue-->>FridaMgr: "messages[]"
        FridaMgr-->>Backend: "messages[]"
        Backend-->>Browser: "messages[]"
        Browser->>Browser: "logConsole() and display"
    end
```

**Diagram: Message Polling Flow**

The frontend's `pollMessages()` function executes every 1000ms when a session is active. It first checks session liveness, then fetches any new messages from each active script. Messages are queued asynchronously by Frida's `on_message` callback and retrieved synchronously by the frontend.

**Sources:** [frida_ui/static/script.js:789-872](), [frida_ui/modules/frida_manager.py:405-411](), [frida_ui/modules/frida_manager.py:394-402]()

---

## State Management

### Frontend State Variables

The frontend maintains state in global variables defined in `script.js`:

```mermaid
graph TB
    subgraph GlobalState["Global State (script.js)"]
        appSessions["appSessions{}<br/>Per-app session data"]
        selectedApp["selectedApp<br/>Current application"]
        allApps["allApps[]<br/>Device application list"]
        codeshareQueue["codeshareQueue[]<br/>CodeShare URIs"]
        deviceCache["deviceCache{}<br/>Device metadata"]
    end
    
    subgraph LocalStorage["localStorage Persistence"]
        QUEUE_KEY["'frida-ui-codeshare-queue'"]
        SELECTED_APP_KEY["'frida-ui-selected-app'"]
        SELECTED_DEVICE_KEY["'frida-ui-selected-device'"]
        SEARCH_KEY["'frida-ui-app-search'"]
        SCROLL_KEY["'frida-ui-app-list-scroll'"]
    end
    
    appSessions -.->|"Stores"| SessionData["sessionId<br/>scriptIds[]<br/>consoleLog[]<br/>pollInterval"]
    appSessions <-->|"Persists logs"| LocalStorage
    selectedApp <-->|"Persists selection"| SELECTED_APP_KEY
    codeshareQueue <-->|"Persists queue"| QUEUE_KEY
```

**Diagram: Frontend State Management**

The `appSessions` object is keyed by application identifier and stores per-application session state, allowing users to switch between apps without losing console history or session context. State persistence enables the UI to restore the previous working context across browser refreshes.

**Sources:** [frida_ui/static/script.js:3-16](), [frida_ui/static/script.js:108-119]()

### Backend State Tracking

The `FridaManager` class tracks active sessions and scripts:

| Dictionary | Key Type | Value Type | Purpose |
|------------|----------|------------|---------|
| `sessions` | `str` (UUID) | `dict` with `device`, `session`, `pid` keys | Maps session IDs to Frida session objects and metadata |
| `scripts` | `str` (UUID) | `dict` with `session_id`, `script` keys | Maps script IDs to parent session and Frida script objects |
| `message_queues` | `str` (script UUID) | `list[dict]` | Queues messages sent from injected scripts |
| `remote_devices` | `str` (device ID) | `dict` with `host`, `port`, `device` keys | Tracks manually added remote devices |

All dictionaries are protected by `self.lock` (a `threading.Lock`) to ensure thread-safe access from FastAPI's concurrent request handlers and Frida's asynchronous callback threads.

**Sources:** [frida_ui/modules/frida_manager.py:19-25](), [frida_ui/modules/frida_manager.py:394-402]()

---

## Key Workflows

### Device and Application Discovery

1. Browser loads and calls `GET /api/devices` to enumerate connected devices
2. Backend calls `FridaManager.list_devices()` which invokes `frida.enumerate_devices()`
3. User selects a device; browser calls `GET /api/devices/{id}/apps`
4. Backend calls `FridaManager.list_applications(device_id)` which uses `device.enumerate_applications()`
5. Application list rendered in sidebar with search/filter capability

**Sources:** [frida_ui/static/script.js:213-262](), [frida_ui/modules/frida_manager.py:83-123](), [frida_ui/modules/frida_manager.py:138-197]()

### Spawn and Run Workflow

The "Spawn & Run" operation is the most complex workflow, integrating CodeShare queue execution:

```mermaid
sequenceDiagram
    participant User
    participant Browser as "script.js"
    participant Backend as "server.py"
    participant CodeShare as "codeshare.py"
    participant FridaMgr as "FridaManager"
    participant Device as "frida-server"
    
    User->>Browser: "Click 'Spawn & Run'"
    Browser->>Backend: "POST /api/spawn_and_run<br/>{device_id, identifier, script, codeshare_uris[]}"
    
    loop For each CodeShare URI
        Backend->>CodeShare: "fetch_codeshare_script(uri)"
        CodeShare-->>Backend: "script source code"
    end
    
    Backend->>Backend: "Concatenate editor script + CodeShare scripts"
    Backend->>FridaMgr: "spawn_and_run_with_payload(device_id, identifier, final_script)"
    FridaMgr->>Device: "device.spawn(identifier)"
    Device-->>FridaMgr: "PID (paused)"
    FridaMgr->>Device: "device.attach(pid)"
    Device-->>FridaMgr: "Session object"
    FridaMgr->>FridaMgr: "create_script(session_id, wrapped_script)"
    FridaMgr->>Device: "script.load()"
    FridaMgr->>Device: "device.resume(pid)"
    FridaMgr-->>Backend: "{session_id, pid, script_id}"
    Backend-->>Browser: "{session_id, pid, script_id}"
    Browser->>Browser: "startSession() and begin pollMessages()"
```

**Diagram: Spawn and Run Workflow**

The script injection occurs while the process is paused, ensuring instrumentation is active from the application's entry point. The `FridaManager.create_script()` method wraps user scripts with a console forwarding preamble that redirects `console.log()` calls to `send()` messages.

**Sources:** [frida_ui/static/script.js:667-701](), [frida_ui/server.py:117-144](), [frida_ui/modules/frida_manager.py:290-319]()

### Console Forwarding Mechanism

All user scripts are automatically wrapped with a JavaScript preamble that intercepts `console.log()`, `console.error()`, `console.warn()`, and `console.info()` calls and forwards them as Frida messages with a special `__console` payload structure. The backend's `on_message` callback queues these messages, and the frontend's polling loop retrieves and displays them.

**Sources:** [frida_ui/modules/frida_manager.py:371-389](), [frida_ui/static/script.js:821-847]()

---

## Technology Stack

### Frontend
- Vanilla JavaScript (ES6+) with no framework dependencies
- [Monaco Editor](https://microsoft.github.io/monaco-editor/) (optional, loaded from CDN) for advanced code editing
- Native browser APIs: `fetch()`, `localStorage`, `FileReader`, `Blob`
- CSS Grid and Flexbox for responsive layout

### Backend
- [FastAPI](https://fastapi.tiangolo.com/) for REST API server
- [Uvicorn](https://www.uvicorn.org/) as ASGI server
- [Frida Python library](https://pypi.org/project/frida/) for device communication
- [Pydantic](https://docs.pydantic.dev/) for request/response validation
- `threading.Lock` for thread-safe state management

### Target
- `frida-server` binary (must match Python library version)
- Android Debug Bridge (ADB) for USB device connectivity (optional)
- Network connectivity for remote device support

**Sources:** [README.md:70-73](), [frida_ui/server.py:7-11](), [frida_ui/static/script.js:1075-1088]()

---

## Distribution and Deployment

Frida-UI is distributed as a Python package via PyPI. Installation via `uv`, `pipx`, or `pip` pulls in all dependencies and creates a `frida-ui` console script entry point. The package bundles all static frontend assets (HTML, CSS, JS) in the `frida_ui/static/` directory, which FastAPI serves via `StaticFiles` mount.

The recommended installation command is:
```bash
uv tool install frida-ui --with frida==16.7.19
```

The Frida Python library version must match the `frida-server` version running on target devices. Version mismatches result in protocol incompatibility errors.

After installation, launching `frida-ui` starts Uvicorn on `127.0.0.1:8000` by default. The server immediately initializes a `FridaManager` instance, which connects to the Frida device manager and begins enumerating available devices.

**Sources:** [README.md:74-102](), [frida_ui/server.py:225-255]()

---

## Next Steps

- For detailed installation instructions and device setup, see [Getting Started](#2)
- For frontend implementation details, see [Frontend Architecture](#3)
- For backend implementation details, see [Backend Architecture](#4)
- For end-to-end workflow documentation, see [Core Workflows](#5)

---

