# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida_ui/server.py](frida_ui/server.py)
- [setup.py](setup.py)

</details>



This page guides you through installing frida-ui, launching the web server, and connecting to target devices. It covers installation methods, version compatibility requirements, command-line options, and device setup procedures for both USB and network connections.

For information about the overall system architecture and how components interact, see [Overview](#1). For detailed workflow examples after initial setup, see [Core Workflows](#5).

---

## Prerequisites

Before installing frida-ui, ensure your environment meets the following requirements:

| Requirement | Details |
|------------|---------|
| Python Version | Python 3.7 or higher |
| Package Manager | One of: `uv` (recommended), `pipx`, or `pip` |
| Target Device | Android or iOS device with `frida-server` binary (installation covered below) |
| Network/USB Access | Either USB with ADB or network connectivity to target device |

**Sources:** [README.md:69-72](), [setup.py:42]()

---

## Installation Methods

### Package Installation

Frida-ui is distributed via PyPI and can be installed using modern Python package managers. The recommended approach uses `uv` for isolated tool installation:

```bash
# Recommended: Install using uv
uv tool install frida-ui

# Alternative: Install using pipx (isolated environment)
pipx install frida-ui

# Alternative: Install using pip (global or virtualenv)
pip install frida-ui
```

After installation, the `frida-ui` command becomes available as a console script entry point defined in [setup.py:32-36]().

**Diagram: Installation Flow**

```mermaid
graph TB
    PyPI["PyPI Repository<br/>frida-ui package"]
    
    subgraph "Installation Tools"
        UV["uv tool install<br/>(recommended)"]
        PIPX["pipx install<br/>(isolated)"]
        PIP["pip install<br/>(global/venv)"]
    end
    
    subgraph "Installed Package"
        PkgDir["frida_ui/<br/>Python package"]
        Entry["Console Script<br/>'frida-ui' → server:main"]
        Deps["Dependencies<br/>fastapi, uvicorn<br/>frida, pydantic"]
        Static["static/ directory<br/>HTML, CSS, JS"]
    end
    
    PyPI --> UV
    PyPI --> PIPX
    PyPI --> PIP
    
    UV --> PkgDir
    PIPX --> PkgDir
    PIP --> PkgDir
    
    PkgDir --> Entry
    PkgDir --> Deps
    PkgDir --> Static
    
    User["User"] -->|"$ frida-ui"| Entry
    Entry -->|"executes"| Main["server.py:main()"]
```

**Sources:** [README.md:74-87](), [setup.py:26-36]()

---

### Version Compatibility

The Frida Python library version installed with frida-ui **must match** the `frida-server` binary version running on your target device. Version mismatches will cause connection failures or runtime errors.

**Specifying Frida Version**

To install frida-ui with a specific Frida version:

```bash
# With uv (using --with flag)
uv tool install frida-ui --with frida==16.7.19

# From source (bleeding edge) with custom Frida version
uv tool install git+https://github.com/adityatelange/frida-ui --with frida==16.7.19

# With pip (install Frida separately first)
pip install frida==16.7.19
pip install frida-ui
```

**Version Verification Process**

```mermaid
graph LR
    Install["Install frida-ui<br/>with Frida version X"]
    Download["Download frida-server<br/>version X for device"]
    Check{{"Versions<br/>match?"}}
    Success["Connection<br/>Successful"]
    Fail["Connection<br/>Failed"]
    
    Install --> Check
    Download --> Check
    Check -->|"Yes"| Success
    Check -->|"No"| Fail
```

The server prints the detected Frida version on startup at [server.py:243](), allowing you to verify the installed version before connecting to devices.

**Sources:** [README.md:82-101](), [server.py:243]()

---

## Launching the Application

### Basic Launch

Start the frida-ui web server using the default configuration:

```bash
frida-ui
```

This launches the server on `http://127.0.0.1:8000` using the default parameters defined in [server.py:229-231]().

### Command-Line Options

The `frida-ui` command accepts the following arguments:

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | `127.0.0.1` | Host address to bind the server |
| `--port` | `8000` | Port number for the web server |
| `--reload` | `False` | Enable auto-reload for development (hot reloading) |

**Example with custom options:**

```bash
frida-ui --host 127.0.0.1 --port 8000 --reload
```

**Diagram: Server Startup Sequence**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "frida-ui<br/>console script"
    participant Main as "server.py:main()"
    participant Parser as "argparse.ArgumentParser"
    participant FridaMgr as "FridaManager"
    participant Uvicorn as "uvicorn.run()"
    participant FastAPI as "FastAPI app"
    
    User->>CLI: $ frida-ui --host 127.0.0.1 --port 8000
    CLI->>Main: Execute entry point
    Main->>Parser: Parse arguments
    Parser-->>Main: args (host, port, reload)
    
    Note over Main: FridaManager initialized<br/>at module load time<br/>(server.py:23-28)
    
    Main->>Main: Print startup info<br/>(server.py:240-244)
    Main->>Uvicorn: uvicorn.run()<br/>"frida_ui.server:app"
    Uvicorn->>FastAPI: Load application
    FastAPI->>FastAPI: Mount /static directory<br/>(server.py:21)
    FastAPI-->>Uvicorn: App ready
    Uvicorn-->>User: Server listening on<br/>http://127.0.0.1:8000
```

**Sources:** [server.py:225-254](), [setup.py:32-36]()

---

### Accessing the Web Interface

Once the server is running, open your web browser and navigate to:

```
http://localhost:8000
```

The root endpoint `/` serves the static `index.html` file from [server.py:31-33](), which loads the complete single-page application including JavaScript and CSS assets from the `/static` mount point.

**Sources:** [server.py:18-33]()

---

## Target Device Setup

Before frida-ui can interact with applications, you must have `frida-server` running on your target device. The setup process differs based on connection method.

### Connection Architecture Overview

```mermaid
graph TB
    subgraph "Developer Machine"
        Browser["Web Browser<br/>localhost:8000"]
        Server["FastAPI Server<br/>server.py"]
        FridaMgr["FridaManager<br/>frida_manager.py"]
        FridaLib["Frida Python Library<br/>frida.*"]
    end
    
    subgraph "Connection Methods"
        USB["USB Connection<br/>via ADB"]
        Network["Network Connection<br/>TCP/IP"]
    end
    
    subgraph "Target Device"
        FridaServer["frida-server process<br/>listening on port"]
        Apps["Target Applications"]
    end
    
    Browser -->|"HTTP"| Server
    Server -->|"delegates"| FridaMgr
    FridaMgr -->|"uses"| FridaLib
    
    FridaLib -.->|"Option 1"| USB
    FridaLib -.->|"Option 2"| Network
    
    USB -.-> FridaServer
    Network -.-> FridaServer
    
    FridaServer -.->|"instruments"| Apps
```

**Sources:** [README.md:123-165]()

---

### Option 1: USB Connection (via ADB)

This method requires Android Debug Bridge (ADB) installed on the developer machine.

**Step 1: Download frida-server Binary**

Visit the [Frida releases page](https://github.com/frida/frida/releases) and download the appropriate binary:

- Match the version to your installed Frida Python library
- Select the correct architecture for your device (e.g., `frida-server-16.7.19-android-arm64.xz`)

Common architectures:
- `arm64`: Modern 64-bit ARM devices (most common)
- `arm`: 32-bit ARM devices (older)
- `x86_64`: x86 64-bit emulators
- `x86`: 32-bit emulators

**Step 2: Extract and Push to Device**

```bash
# Extract the compressed binary
unxz frida-server-16.7.19-android-arm64.xz

# Rename for convenience
mv frida-server-16.7.19-android-arm64 frida-server

# Push to device temporary directory
adb push frida-server /data/local/tmp/
```

**Step 3: Run frida-server on Device**

```bash
# Make executable
adb shell "chmod 755 /data/local/tmp/frida-server"

# Run in daemon mode (-D flag)
adb shell "/data/local/tmp/frida-server -D"
```

The `-D` flag runs frida-server as a daemon in the background.

**Step 4: Verify ADB Connection**

```bash
# Check device is visible
adb devices
```

Output should show your device with status "device":
```
List of devices attached
XXXXXXXXXX      device
```

Frida-ui automatically detects USB-connected devices when listing devices via the `/api/devices` endpoint at [server.py:36-38]().

**Sources:** [README.md:127-150]()

---

### Option 2: Network Connection (Remote Device)

This method does not require ADB and works across network boundaries.

**Step 1: Start frida-server with Network Listener**

On the target device, run frida-server with network binding:

```bash
./frida-server -l 0.0.0.0:27042 -D
```

Parameters:
- `-l 0.0.0.0:27042`: Listen on all interfaces on port 27042 (default Frida port)
- `-D`: Daemon mode

**Step 2: Add Remote Device in frida-ui**

In the web interface, use the device controls to add a remote device:

1. Click the "+" button in the device dropdown header
2. Enter the device IP address and port (e.g., `192.168.1.100:27042`)
3. The device is added via POST request to `/api/devices/remote` endpoint at [server.py:46-53]()

**Remote Device Management**

The `FridaManager` class maintains a `remote_devices` dictionary to track manually added network devices, as referenced in the backend architecture diagrams. Remote devices can be removed via DELETE request to `/api/devices/remote/{device_id}` at [server.py:56-62]().

**Diagram: Remote Device Registration Flow**

```mermaid
sequenceDiagram
    participant UI as "Browser UI"
    participant API as "POST /api/devices/remote"
    participant FridaMgr as "FridaManager.add_remote_device()"
    participant Frida as "frida.get_device_manager()"
    participant Remote as "frida-server<br/>192.168.x.x:27042"
    
    UI->>API: POST {host, port}
    API->>FridaMgr: add_remote_device(host, port)
    FridaMgr->>Frida: add_remote_device("host:port")
    Frida->>Remote: Connect via TCP
    Remote-->>Frida: Connection established
    Frida-->>FridaMgr: Device object
    FridaMgr->>FridaMgr: Store in remote_devices dict
    FridaMgr-->>API: device_info {id, name, type, ...}
    API-->>UI: Device added to list
```

**Sources:** [README.md:152-165](), [server.py:41-62]()

---

## Initial Device Connection

### Device Discovery

After launching frida-ui and setting up frida-server, the web interface displays available devices in the top header dropdown.

**Device Sources:**
1. **Local Devices**: Automatically discovered by Frida (USB devices via ADB, local emulators)
2. **Remote Devices**: Manually added network devices stored in `FridaManager.remote_devices`

The device list is fetched via GET request to `/api/devices` at [server.py:36-38](), which delegates to `FridaManager.list_devices()`.

**Device Selection:**

1. Click the device dropdown in the header
2. Select your target device
3. The selection persists to `localStorage` using the `DEVICE_KEY` constant (see [Frontend Architecture](#3) for details)

**Sources:** [server.py:36-38](), [README.md:169]()

---

### Application Discovery

Once a device is selected, frida-ui fetches the list of installed applications and running processes:

**API Endpoints:**
- **Applications**: GET `/api/devices/{device_id}/apps` at [server.py:73-78]()
- **Processes**: GET `/api/devices/{device_id}/processes` at [server.py:65-70]()

Both endpoints delegate to the `FridaManager` class methods (`list_applications()` and `list_processes()`).

**Application List Features:**
- Searchable sidebar with real-time filtering
- Displays application names and identifiers
- Separates installed apps from running processes
- Selection persists across sessions

**Sources:** [server.py:65-78](), [README.md:170]()

---

## Verification

### Confirming Successful Setup

After completing the setup, verify your installation works correctly:

**Checklist:**

| Step | Expected Result | Troubleshooting |
|------|----------------|-----------------|
| Server starts | Console shows `Starting frida-ui on http://...` and Frida version | Check Python 3.7+ installed, dependencies installed |
| Browser loads UI | Dark theme interface with device dropdown and sidebar | Check `http://localhost:8000` accessible, no browser console errors |
| Device appears | Device visible in dropdown with system info | Verify `frida-server` running, ADB connection or network reachable |
| Apps load | Applications visible in sidebar when device selected | Check frida-server version matches Python library version |

**Console Output on Successful Start:**

```
[+] Starting frida-ui on http://127.0.0.1:8000
[+] Using Frida version: 16.7.19
[+] Press CTRL+C to stop the server
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

The startup sequence prints the detected Frida version from `frida_mgr.version` at [server.py:243]().

**Sources:** [server.py:240-254]()

---

### Next Steps

With frida-ui successfully installed and connected to a device, you can:

1. **Select an application** from the sidebar
2. **Write or load Frida scripts** in the editor
3. **Attach to running processes** or **spawn new instances**
4. **Monitor real-time console output** from injected scripts

For detailed workflow documentation, see:
- [Session Lifecycle Management](#5.2) for attach/spawn/spawn_and_run operations
- [Script Injection and Execution](#5.3) for script creation and CodeShare integration
- [Message Handling and Console Output](#5.4) for debugging output

For troubleshooting common issues, see [Troubleshooting](#8).

**Sources:** [README.md:167-194]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/static/index.html](frida_ui/static/index.html)
- [frida_ui/static/script.js](frida_ui/static/script.js)
- [frida_ui/static/styles.css](frida_ui/static/styles.css)

</details>



## Purpose and Scope

This page documents the frontend architecture of Frida-UI, a single-page web application consisting of three static files: `index.html`, `script.js`, and `styles.css`. The frontend provides the complete user interface for device management, application selection, script editing, and console output visualization. 

For details on how the frontend communicates with the backend REST API, see [API Communication Layer](#3.3). For information about specific user workflows like session management and script execution, see [Core Workflows](#5).

**Sources:** [frida_ui/static/index.html:1-180](), [frida_ui/static/script.js:1-1405](), [frida_ui/static/styles.css:1-802]()

---

## Single-Page Application Architecture

Frida-UI implements a traditional SPA architecture where all application logic resides in the browser. The application never performs full-page reloads; instead, it dynamically updates the DOM in response to user interactions and server state changes.

### Three-File Architecture

**System Component Diagram**

```mermaid
graph TB
    subgraph Browser["Browser Runtime"]
        HTML["index.html<br/>DOM Structure<br/>177 lines"]
        JS["script.js<br/>Application Logic<br/>1405 lines"]
        CSS["styles.css<br/>Visual Theme<br/>802 lines"]
        
        Monaco["Monaco Editor<br/>CDN-loaded<br/>vs-dark theme"]
        LocalStorage["localStorage<br/>Persistence Layer"]
    end
    
    HTML -->|"defines structure"| JS
    CSS -->|"styles"| HTML
    JS -->|"manipulates"| HTML
    JS -->|"loads"| Monaco
    JS -->|"reads/writes"| LocalStorage
    
    JS -->|"apiCall()"| Backend["Backend REST API<br/>/api/*"]
    Backend -->|"JSON responses"| JS
```

**Sources:** [frida_ui/static/index.html:1-180](), [frida_ui/static/script.js:1-1405](), [frida_ui/static/styles.css:1-802]()

| File | Lines | Role | Key Features |
|------|-------|------|--------------|
| `index.html` | 177 | DOM structure definition | Header, sidebar, editor, console, controls |
| `script.js` | 1405 | Application state and logic | Global state, API calls, event handlers, polling |
| `styles.css` | 802 | Visual design system | Dark theme, CSS variables, responsive layout |

**Sources:** [frida_ui/static/index.html:1-180](), [frida_ui/static/script.js:1-1405](), [frida_ui/static/styles.css:1-802]()

### Initialization Sequence

When the page loads, the following initialization occurs:

```mermaid
sequenceDiagram
    participant Browser
    participant HTML as index.html
    participant CSS as styles.css
    participant JS as script.js
    participant API as Backend API
    
    Browser->>HTML: Load page
    HTML->>CSS: Link stylesheet
    CSS->>HTML: Apply dark theme
    HTML->>JS: Execute script
    
    Note over JS: Initialize global state<br/>lines 4-9
    JS->>JS: Query DOM elements<br/>els object (lines 19-60)
    JS->>JS: Setup resizers<br/>lines 1259-1261
    JS->>JS: Bind event listeners<br/>lines 1263-1397
    
    JS->>LocalStorage: Restore saved state<br/>QUEUE_KEY, SEARCH_KEY, etc.
    LocalStorage-->>JS: Return cached values
    
    JS->>JS: loadDevices()<br/>line 1402
    JS->>API: GET /api/devices
    API-->>JS: Device list
    JS->>JS: Populate device dropdown
    
    JS->>JS: renderCodeshareQueue()<br/>line 1403
    JS->>JS: setupMonacoEditor()<br/>line 1404
```

**Sources:** [frida_ui/static/script.js:1-1405](), [frida_ui/static/index.html:177]()

The initialization sequence executes synchronously at lines 1402-1404:
- `loadDevices()` populates the device dropdown
- `renderCodeshareQueue()` restores saved CodeShare URIs
- `setupMonacoEditor()` lazy-loads the Monaco editor from CDN

**Sources:** [frida_ui/static/script.js:1402-1404]()

---

## HTML Structure and DOM Elements

### Hierarchical Layout

The `index.html` file defines a fixed hierarchical structure with no dynamic template rendering:

```mermaid
graph TB
    Body["body"]
    
    Body --> Header["header<br/>Device controls & links"]
    Body --> Container["div.container<br/>Main layout"]
    
    Header --> H1["h1: 'Frida UI'"]
    Header --> DeviceControls["div.device-controls"]
    Header --> HeaderLinks["div.header-links"]
    
    DeviceControls --> DevicesSelect["select#devices<br/>Device dropdown"]
    DeviceControls --> RefreshBtn["button#refreshDevices"]
    DeviceControls --> RemoteForm["div#remoteForm<br/>Remote device form"]
    
    Container --> Sidebar["div.sidebar#sidebar"]
    Container --> SidebarResizer["div.resizer-h#sidebarResizer"]
    Container --> Workspace["div.workspace"]
    
    Sidebar --> SidebarHeader["div.sidebar-header"]
    Sidebar --> AppList["div#appList<br/>Application list"]
    
    SidebarHeader --> AppSearch["input#appSearch<br/>Search box"]
    SidebarHeader --> RefreshApps["button#refreshApps"]
    
    Workspace --> EmptyState["div#emptyState<br/>Device info panel"]
    Workspace --> SessionView["div#sessionView.hidden<br/>Main workspace"]
    
    SessionView --> SessionHeader["div.session-header"]
    SessionView --> EditorContainer["div#editorContainer<br/>Script editor"]
    SessionView --> EditorResizer["div.resizer-v#editorResizer"]
    SessionView --> ControlsArea["div#controlsArea<br/>Script controls"]
    SessionView --> ConsoleResizer["div.resizer-v#consoleResizer"]
    SessionView --> ConsoleContainer["div#consoleContainer<br/>Console output"]
```

**Sources:** [frida_ui/static/index.html:12-175]()

### DOM Element Registry

The `script.js` file maintains a centralized registry of all interactive DOM elements in the `els` object:

```javascript
// Lines 18-60
const els = {
    devices: document.getElementById('devices'),
    refreshDevices: document.getElementById('refreshDevices'),
    appList: document.getElementById('appList'),
    appSearch: document.getElementById('appSearch'),
    sessionView: document.getElementById('sessionView'),
    scriptArea: document.getElementById('scriptArea'),
    consoleOutput: document.getElementById('consoleOutput'),
    // ... 40+ more elements
};
```

This pattern eliminates repeated `document.getElementById()` calls and provides a single point of reference for all interactive elements.

**Sources:** [frida_ui/static/script.js:18-60]()

### Key UI Sections

| Section | Element ID | Purpose | Visibility |
|---------|-----------|---------|------------|
| Header | `header` | Device selection and navigation | Always visible |
| Sidebar | `sidebar` | Application list with search | Always visible (unless focus mode) |
| Empty State | `emptyState` | Device info when no app selected | Visible when `selectedApp === null` |
| Session View | `sessionView` | Main workspace for selected app | Visible when app selected |
| Editor Container | `editorContainer` | Script editing (Monaco or textarea) | Part of session view |
| Controls Area | `controlsArea` | CodeShare queue and action buttons | Part of session view |
| Console Container | `consoleContainer` | Real-time log output | Part of session view |

**Sources:** [frida_ui/static/index.html:13-175]()

---

## Global State Management

### State Variables

The application maintains all state in global JavaScript variables declared at the top of `script.js`:

```mermaid
graph TB
    subgraph "Global State Variables"
        AppSessions["appSessions<br/>{}<br/>Per-app session data"]
        AllApps["allApps<br/>[]<br/>Cached app list"]
        SelectedApp["selectedApp<br/>null<br/>Currently selected app"]
        CodeshareQueue["codeshareQueue<br/>[]<br/>URIs to load on spawn"]
        DeviceCache["deviceCache<br/>{}<br/>Device info cache"]
        MonacoEditor["monacoEditor<br/>null<br/>Editor instance"]
    end
    
    AppSessions -->|"Key: app.identifier"| SessionData["sessionId<br/>scriptIds[]<br/>consoleLog[]<br/>pollInterval"]
    SelectedApp -->|"References"| AllApps
    CodeshareQueue -->|"Persisted to"| LSQueue["localStorage<br/>QUEUE_KEY"]
    SelectedApp -->|"Persisted to"| LSApp["localStorage<br/>SELECTED_APP_KEY"]
```

**Sources:** [frida_ui/static/script.js:3-9]()

### Per-Application Session State

The `appSessions` object stores session data keyed by application identifier:

```javascript
// Lines 4, 111-118
let appSessions = {}; // { appIdentifier: { sessionId, scriptIds, consoleLog, pollInterval } }

function ensureAppSession() {
    if (!selectedApp) return null;
    if (!appSessions[selectedApp.identifier]) {
        appSessions[selectedApp.identifier] = {
            sessionId: null,
            scriptIds: [],
            consoleLog: [],
            pollInterval: null
        };
    }
    return appSessions[selectedApp.identifier];
}
```

This design allows users to switch between applications without losing console logs or session state.

**Sources:** [frida_ui/static/script.js:4](), [frida_ui/static/script.js:108-119]()

### LocalStorage Persistence

The application persists critical state to `localStorage` for session continuity:

| Key | Content | Write Location | Read Location |
|-----|---------|----------------|---------------|
| `QUEUE_KEY` | `codeshareQueue` array | `saveCodeshareQueue()` line 991 | `renderCodeshareQueue()` line 936 |
| `SEARCH_KEY` | Search filter text | `appSearch.oninput` line 1282 | Initialization line 1255 |
| `SELECTED_APP_KEY` | Selected app identifier + device | `selectApp()` line 478 | `loadDevices()` line 244 |
| `SELECTED_DEVICE_KEY` | Device ID | `devices.onchange` line 1294 | `loadDevices()` line 238 |
| `APP_LIST_SCROLL_KEY` | Sidebar scroll position | `appList.onscroll` line 1289 | `renderApps()` line 337 |
| `size-${targetId}` | Panel dimensions | `setupResizer()` line 1239 | `setupResizer()` line 1242 |

**Sources:** [frida_ui/static/script.js:11-16](), [frida_ui/static/script.js:1254-1261]()

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> NoDevices: Initial load
    NoDevices --> DevicesLoaded: loadDevices()
    DevicesLoaded --> NoAppSelected: Device selected
    NoAppSelected --> AppSelected: selectApp()
    
    AppSelected --> AttachInProgress: doAttach()
    AppSelected --> SpawnInProgress: doSpawn()
    AppSelected --> SpawnRunInProgress: doSpawnAndRun()
    
    AttachInProgress --> SessionActive: startSession()
    SpawnInProgress --> SessionActive: startSession()
    SpawnRunInProgress --> SessionActive: startSession()
    
    SessionActive --> PollingMessages: pollMessages() loop
    PollingMessages --> SessionActive: Session alive
    PollingMessages --> SessionEnded: Session dead
    
    SessionEnded --> AppSelected: updateSessionUI()
    AppSelected --> NoAppSelected: deselectApp()
    
    SessionActive --> SessionEnded: detach()
```

**Sources:** [frida_ui/static/script.js:341-505](), [frida_ui/static/script.js:523-560](), [frida_ui/static/script.js:789-872]()

---

## Event-Driven Architecture

### Event Listener Registration

All event listeners are registered at initialization in a dedicated section at the end of `script.js`:

**Event Registration Map**

```mermaid
graph LR
    subgraph "DOM Events (lines 1263-1397)"
        AppSearchInput["appSearch.oninput"]
        AppListScroll["appList.onscroll"]
        RefreshDevicesClick["refreshDevices.onclick"]
        DevicesChange["devices.onchange"]
        AttachClick["attachBtn.onclick"]
        SpawnClick["spawnBtn.onclick"]
        SendScriptClick["sendScript.onclick"]
        ToggleConsole["toggleConsoleBtn.onclick"]
    end
    
    AppSearchInput -->|"line 1281"| RenderApps["renderApps()"]
    AppListScroll -->|"line 1288"| SaveScroll["Save to localStorage"]
    RefreshDevicesClick -->|"line 1292"| LoadDevices["loadDevices()"]
    DevicesChange -->|"line 1293"| LoadApps["loadApps()"]
    AttachClick -->|"line 1308"| DoAttach["doAttach()"]
    SpawnClick -->|"line 1309"| DoSpawn["doSpawn()"]
    SendScriptClick -->|"line 1313"| RunScript["runScript()"]
    ToggleConsole -->|"line 1394"| ToggleConsoleMode["toggleConsoleMode()"]
```

**Sources:** [frida_ui/static/script.js:1263-1397]()

### Action Handler Functions

Button click handlers delegate to dedicated action functions:

| Handler Function | Lines | Triggered By | Backend API Called | State Updated |
|------------------|-------|--------------|-------------------|---------------|
| `doAttach()` | 591-634 | `attachBtn.onclick` | `POST /api/attach` | `startSession()`, update PID |
| `doSpawn()` | 636-665 | `spawnBtn.onclick` | `POST /api/spawn` | `startSession()`, update PID |
| `doSpawnAndRun()` | 667-701 | `spawnRunBtn.onclick` | `POST /api/spawn_and_run` | `startSession()`, add script ID |
| `detach()` | 703-722 | `detachBtn.onclick` | `POST /api/detach` | Clear session, stop polling |
| `killApp()` | 724-751 | `killBtn.onclick` | `POST /api/kill` | Clear session and PID |
| `runScript()` | 753-784 | `sendScript.onclick` | `POST /api/script` | Add script ID to session |

**Sources:** [frida_ui/static/script.js:589-786]()

### Keyboard Shortcuts

Global keyboard event listener handles application-wide shortcuts:

```javascript
// Lines 1266-1279
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        if (remoteForm.classList.contains('show')) {
            closeRemoteForm();
        } else if (document.body.classList.contains('editor-only')) {
            setEditorMode(false);
        } else if (document.body.classList.contains('console-only')) {
            setConsoleMode(false);
        } else if (selectedApp) {
            deselectApp();
        }
    }
});
```

The Escape key provides contextual navigation: close forms, exit focus modes, or deselect the current app.

**Sources:** [frida_ui/static/script.js:1266-1279]()

---

## API Communication Layer

### Centralized API Helper

All backend communication flows through the `apiCall()` helper function:

```javascript
// Lines 80-93
async function apiCall(endpoint, method = 'GET', body = null) {
    const opts = { method };
    if (body) {
        opts.headers = { 'Content-Type': 'application/json' };
        opts.body = JSON.stringify(body);
    }
    const r = await fetch(endpoint, opts);
    if (!r.ok) {
        let msg = 'Error';
        try { msg = (await r.json()).detail; } catch (e) { msg = await r.text(); }
        throw new Error(msg);
    }
    return r.json();
}
```

This function handles JSON serialization, error extraction from response bodies, and provides a consistent async/await interface.

**Sources:** [frida_ui/static/script.js:80-93]()

### API Endpoint Registry

All API endpoints are defined as constants in the `API` object:

```javascript
// Lines 62-77
const API = {
    DEVICES: '/api/devices',
    REMOTE_DEVICES: '/api/devices/remote',
    REMOTE_DEVICE: (id) => `/api/devices/remote/${id}`,
    APPS: (devId) => `/api/devices/${devId}/apps`,
    ATTACH: '/api/attach',
    SPAWN: '/api/spawn',
    SPAWN_AND_RUN: '/api/spawn_and_run',
    DETACH: '/api/detach',
    KILL: '/api/kill',
    SCRIPT: '/api/script',
    SESSION_ALIVE: (sessionId) => `/api/session/${sessionId}/alive`,
    SCRIPT_MESSAGES: (scriptId) => `/api/scripts/${scriptId}/messages?clear=true`,
    CODESHARE_LOAD: '/api/codeshare/load'
};
```

**Sources:** [frida_ui/static/script.js:62-77]()

### Polling Mechanism

The `pollMessages()` function implements a continuous polling loop to fetch new console messages:

```mermaid
sequenceDiagram
    participant JS as script.js
    participant API as Backend API
    participant Session as appSession
    
    loop Every 1 second
        JS->>API: GET /api/session/:id/alive
        API-->>JS: {alive: true/false}
        
        alt Session dead
            JS->>Session: Clear sessionId
            JS->>JS: Stop polling
            JS->>JS: updateSessionUI()
        else Session alive
            loop For each scriptId
                JS->>API: GET /api/scripts/:id/messages?clear=true
                API-->>JS: messages[]
                JS->>JS: Process messages
                JS->>JS: logConsole()
            end
            JS->>JS: setTimeout(pollMessages, 1000)
        end
    end
```

**Sources:** [frida_ui/static/script.js:789-872]()

The polling mechanism:
1. Checks session liveness every second (line 795)
2. Fetches messages from all active scripts (lines 818-867)
3. Processes different message types: `send`, `log`, `error` (lines 826-846)
4. Auto-detects console forwarding wrapper payloads (lines 828-832)
5. Reschedules itself via `setTimeout` (line 870)

**Sources:** [frida_ui/static/script.js:789-872]()

### Loading States

The `setLoading()` helper provides visual feedback during async operations:

```javascript
// Lines 563-587
function setLoading(btn, isLoading, loadingText) {
    if (!btn) return;
    if (isLoading) {
        if (btn.dataset.originalText === undefined) btn.dataset.originalText = btn.textContent;
        if (loadingText === null) {
            btn.classList.add('spinner-only');
        } else {
            btn.classList.remove('spinner-only');
        }
        if (loadingText !== undefined && loadingText !== null) {
            btn.textContent = loadingText;
        }
        btn.disabled = true;
        btn.classList.add('btn-loading');
    } else {
        if (btn.dataset.originalText !== undefined) btn.textContent = btn.dataset.originalText;
        btn.disabled = false;
        btn.classList.remove('btn-loading');
        btn.classList.remove('spinner-only');
    }
}
```

The `.btn-loading` class triggers a CSS spinner animation. When `loadingText` is `null`, the button enters spinner-only mode (line 570), hiding button text and centering the spinner.

**Sources:** [frida_ui/static/script.js:563-587](), [frida_ui/static/styles.css:523-562]()

---

## Visual Design System

### CSS Custom Properties Theme

The dark theme is implemented entirely with CSS custom properties defined in the `:root` selector:

```css
/* Lines 1-50 */
:root {
    /* Base Backgrounds */
    --bg-color: #0d0d0d;
    --sidebar-bg: #161616;
    --header-bg: #1e1e1e;
    --panel-bg: #161616;
    
    /* Text Colors */
    --text-color: #e0e0e0;
    --text-bright: #ffffff;
    --text-muted: #aaaaaa;
    
    /* Accents & Status */
    --accent-color: #59bcff;
    --success-color: #50fa7b;
    --danger-color: #ff6060;
    
    /* Borders & Separators */
    --border-color: #333333;
    --separator-color: #222222;
    
    /* ... 30+ more variables */
}
```

This design enables:
- Single point of theme customization
- Consistent color usage across components
- Easy theme switching (if needed in future)
- Semantic color naming (e.g., `--accent-color` vs `#59bcff`)

**Sources:** [frida_ui/static/styles.css:1-50]()

### Responsive Layout System

The layout uses flexbox with dynamic resizing:

```mermaid
graph TB
    Body["body<br/>display: flex<br/>flex-direction: column<br/>height: 100vh"]
    
    Body --> Header["header<br/>height: 50px<br/>flex-shrink: 0"]
    Body --> Container["div.container<br/>flex: 1<br/>display: flex"]
    
    Container --> Sidebar["div.sidebar<br/>width: 300px<br/>resizable"]
    Container --> SidebarResizer["div.resizer-h<br/>width: 4px<br/>cursor: ew-resize"]
    Container --> Workspace["div.workspace<br/>flex: 1<br/>display: flex<br/>flex-direction: column"]
    
    Workspace --> SessionView["div.session-view<br/>display: flex<br/>flex-direction: column"]
    
    SessionView --> SessionHeader["div.session-header<br/>flex-shrink: 0"]
    SessionView --> EditorContainer["div#editorContainer<br/>flex: 1<br/>resizable"]
    SessionView --> EditorResizer["div.resizer-v<br/>height: 4px"]
    SessionView --> ControlsArea["div#controlsArea<br/>min-height: 150px"]
    SessionView --> ConsoleResizer["div.resizer-v<br/>height: 4px"]
    SessionView --> ConsoleContainer["div#consoleContainer<br/>flex: 0 0 250px<br/>resizable"]
```

**Sources:** [frida_ui/static/styles.css:52-293]()

### Interactive Resizers

The `setupResizer()` function enables panel resizing via drag handles:

```javascript
// Lines 1196-1250
function setupResizer(resizerId, targetId, direction, property, invert = false, minSize = 50, maxSize = null) {
    const resizer = document.getElementById(resizerId);
    const target = document.getElementById(targetId);
    if (!resizer || !target) return;

    let startPos, startSize;

    resizer.addEventListener('mousedown', (e) => {
        e.preventDefault();
        resizer.classList.add('resizing');
        startPos = direction === 'v' ? e.clientY : e.clientX;
        // ... track startSize
        document.addEventListener('mousemove', onMouseMove);
        document.addEventListener('mouseup', onMouseUp);
    });
    // ... mousemove calculates delta and updates size
}
```

Three resizers are configured at initialization:
- `sidebarResizer`: Horizontal, controls sidebar width (200-600px)
- `editorResizer`: Vertical, controls editor height (100-800px)
- `consoleResizer`: Vertical inverted, controls console height (50-600px)

**Sources:** [frida_ui/static/script.js:1196-1250](), [frida_ui/static/script.js:1259-1261]()

### Focus Modes

The application supports two focus modes that hide unnecessary UI:

**Editor-Only Mode:**
```css
/* Lines 793-801 */
body.editor-only #sidebar,
body.editor-only #sidebarResizer,
body.editor-only #editorResizer,
body.editor-only #consoleContainer,
body.editor-only #controlsArea,
body.editor-only #consoleResizer {
    display: none !important;
}
```

**Console-Only Mode:**
```css
/* Lines 783-791 */
body.console-only #sidebar,
body.console-only #sidebarResizer,
body.console-only #editorContainer,
body.console-only #editorResizer,
body.console-only #controlsArea,
body.console-only #consoleResizer {
    display: none !important;
}
```

Toggle buttons apply/remove the `editor-only` or `console-only` class on the `<body>` element, triggering these CSS rules.

**Sources:** [frida_ui/static/styles.css:783-801](), [frida_ui/static/script.js:1163-1193]()

---

## Monaco Editor Integration

### Lazy Loading Strategy

The Monaco editor loads from CDN only when the page loads, avoiding a mandatory dependency:

```javascript
// Lines 1075-1127
function loadMonaco() {
    return new Promise((resolve, reject) => {
        if (window.require && window.monaco) return resolve();
        const loader = document.createElement('script');
        loader.src = 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.40.0/min/vs/loader.min.js';
        loader.onload = () => {
            require.config({ paths: { vs: 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.40.0/min/vs' } });
            require(['vs/editor/editor.main'], () => resolve(), reject);
        };
        loader.onerror = reject;
        document.head.appendChild(loader);
    });
}
```

On failure, the application falls back to a plain `<textarea>`:

```javascript
// Lines 1090-1127
function setupMonacoEditor() {
    if (!els.scriptEditor) return;
    loadMonaco().then(() => {
        monacoEditor = monaco.editor.create(els.scriptEditor, {
            value: els.scriptArea.value || '',
            language: 'javascript',
            automaticLayout: true,
            minimap: { enabled: false },
            fontSize: 13,
            theme: 'vs-dark',
            scrollBeyondLastLine: false,
        });
        // Sync Monaco -> textarea
        monacoEditor.getModel().onDidChangeContent(() => {
            const text = monacoEditor.getValue();
            if (els.scriptArea) els.scriptArea.value = text;
        });
        els.scriptEditor.classList.remove('hidden');
        if (els.scriptArea) els.scriptArea.classList.add('hidden');
    }).catch(e => {
        console.warn('Failed to load Monaco editor', e);
        // Ensure fallback textarea is visible
        if (els.scriptArea) els.scriptArea.classList.remove('hidden');
        els.scriptEditor.classList.add('hidden');
    });
}
```

**Monaco Configuration:**
- Language: JavaScript with syntax highlighting
- Theme: `vs-dark` (matches application dark theme)
- Minimap: Disabled to save space
- `automaticLayout: true`: Auto-resizes with container

**Sources:** [frida_ui/static/script.js:1075-1127]()

### Dual Editor Architecture

The HTML contains both editor elements:

```html
<!-- Lines 105-107 -->
<textarea id="scriptArea" spellcheck="false" autocomplete="off"></textarea>
<div id="scriptEditor" class="monaco-editor hidden" role="textbox"></div>
```

The `setupMonacoEditor()` function:
1. Attempts to load Monaco from CDN
2. On success: shows `#scriptEditor`, hides `#scriptArea`
3. On failure: shows `#scriptArea`, hides `#scriptEditor`
4. Syncs content bidirectionally when Monaco is active

**Sources:** [frida_ui/static/index.html:105-107](), [frida_ui/static/script.js:1090-1127]()

---

## Application Lifecycle Summary

**Complete Initialization and Runtime Flow**

```mermaid
graph TB
    PageLoad["Page Load<br/>index.html"]
    
    PageLoad --> CSSLoad["Load styles.css<br/>Apply dark theme"]
    PageLoad --> JSLoad["Load script.js<br/>Parse & execute"]
    
    JSLoad --> InitState["Initialize global state<br/>appSessions, selectedApp, etc."]
    JSLoad --> InitEls["Query DOM elements<br/>els object"]
    JSLoad --> InitResizers["Setup resizers<br/>3 resizable panels"]
    JSLoad --> InitEvents["Bind event listeners<br/>40+ UI interactions"]
    
    InitEvents --> RestoreState["Restore from localStorage<br/>Device, app, queue, scroll"]
    RestoreState --> LoadDevices["loadDevices()<br/>GET /api/devices"]
    LoadDevices --> RenderQueue["renderCodeshareQueue()"]
    RenderQueue --> SetupMonaco["setupMonacoEditor()<br/>Lazy load from CDN"]
    
    SetupMonaco --> Ready["Ready State<br/>Awaiting user interaction"]
    
    Ready --> UserAction["User Action<br/>Click, type, select"]
    UserAction --> EventHandler["Event handler<br/>Function call"]
    EventHandler --> StateUpdate["Update global state<br/>selectedApp, appSessions"]
    StateUpdate --> APICall["apiCall()<br/>Backend communication"]
    APICall --> DOMUpdate["Update DOM<br/>renderApps(), logConsole()"]
    DOMUpdate --> PersistState["Save to localStorage<br/>Selected app, queue, etc."]
    PersistState --> Ready
    
    StateUpdate --> StartPolling["startSession()<br/>Begin pollMessages loop"]
    StartPolling --> PollLoop["Every 1 second:<br/>Check alive, fetch messages"]
    PollLoop --> ProcessMessages["Process console.log<br/>Update console output"]
    ProcessMessages --> PollLoop
    PollLoop --> StopPolling["Session ended<br/>Stop polling"]
    StopPolling --> Ready
```

**Sources:** [frida_ui/static/script.js:1-1405](), [frida_ui/static/index.html:1-180](), [frida_ui/static/styles.css:1-802]()

---

# Page: UI Structure and Components

# UI Structure and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/static/index.html](frida_ui/static/index.html)
- [frida_ui/static/styles.css](frida_ui/static/styles.css)

</details>



This document describes the HTML structure and component hierarchy defined in [frida_ui/static/index.html](). It details the DOM layout, element IDs, CSS classes, and how components are organized to create the user interface. For information about how these components interact with application state, see [Application State Management](#3.2). For styling details, see [Visual Design System](#3.4).

## Overview

The UI is structured as a single-page application with a fixed header and a flexible three-panel layout. The main areas are: a device/application sidebar on the left, a central workspace containing the script editor and controls, and a console panel at the bottom. The interface adapts between an "empty state" view (when no application is selected) and a "session view" (when working with a specific application).

## Top-Level Structure

The document follows a standard HTML5 structure with semantic organization:

```mermaid
graph TB
    html["&lt;html&gt;"]
    head["&lt;head&gt;<br/>Links to styles.css, favicon"]
    body["&lt;body&gt;"]
    header["&lt;header&gt;<br/>Device controls and branding"]
    container[".container<br/>Main application area"]
    script["&lt;script&gt;<br/>Loads script.js"]
    
    html --> head
    html --> body
    body --> header
    body --> container
    body --> script
    
    style header fill:#f9f9f9
    style container fill:#f9f9f9
```

**Sources:** [frida_ui/static/index.html:1-11](), [frida_ui/static/index.html:177-180]()

## Header Section

The header contains device management controls and navigation links:

```mermaid
graph LR
    header["header"]
    h1["h1 'Frida UI'"]
    deviceControls[".device-controls"]
    headerLinks[".header-links"]
    
    select["#devices<br/>Device dropdown"]
    refreshBtn["#refreshDevices<br/>Refresh button"]
    disconnectBtn["#disconnectRemoteBtn<br/>Disconnect remote"]
    toggleBtn["#toggleRemoteBtn<br/>Add remote button"]
    remoteForm["#remoteForm<br/>Remote connection form"]
    
    csLink["CodeShare link"]
    ghLink["GitHub link"]
    
    header --> h1
    header --> deviceControls
    header --> headerLinks
    
    deviceControls --> select
    deviceControls --> refreshBtn
    deviceControls --> disconnectBtn
    deviceControls --> toggleBtn
    deviceControls --> remoteForm
    
    headerLinks --> csLink
    headerLinks --> ghLink
```

**Sources:** [frida_ui/static/index.html:13-49]()

### Device Controls

| Element ID | Purpose | Initial State |
|------------|---------|---------------|
| `#devices` | Dropdown for selecting local or remote devices | Shows "Loading devices..." |
| `#refreshDevices` | Button to refresh device list | Visible |
| `#disconnectRemoteBtn` | Button to disconnect current remote device | Hidden (`.hidden` class) |
| `#toggleRemoteBtn` | Button to show/hide remote device form | Visible |

**Sources:** [frida_ui/static/index.html:15-27]()

### Remote Connection Form

The remote form (`#remoteForm`) is initially hidden and contains:

| Element ID | Type | Default Value | Purpose |
|------------|------|---------------|---------|
| `#remoteHost` | text input | Empty | Host/IP address |
| `#remotePort` | number input | 27042 | Port number |
| `#connectRemoteBtn` | button | - | Submit connection |
| `#cancelRemoteBtn` | button | - | Close form |

**Sources:** [frida_ui/static/index.html:28-37]()

## Main Container Layout

The `.container` div uses flexbox to create a horizontal layout with three main areas:

```mermaid
graph LR
    container[".container"]
    sidebar[".sidebar #sidebar<br/>Application list"]
    sidebarResizer[".resizer-h #sidebarResizer<br/>Horizontal resizer"]
    workspace[".workspace<br/>Central work area"]
    
    container --> sidebar
    container --> sidebarResizer
    container --> workspace
    
    style sidebar fill:#f9f9f9
    style workspace fill:#f9f9f9
```

**Sources:** [frida_ui/static/index.html:51-175]()

## Sidebar Component

The sidebar displays the list of applications available on the selected device:

```mermaid
graph TB
    sidebar[".sidebar #sidebar"]
    sidebarHeader[".sidebar-header"]
    appList["#appList .app-list"]
    
    searchBox["#appSearch<br/>Search input"]
    refreshApps["#refreshApps<br/>Refresh button"]
    
    sidebar --> sidebarHeader
    sidebar --> appList
    sidebarHeader --> searchBox
    sidebarHeader --> refreshApps
    
    appList -.populated by.-> appItems[".app-item elements<br/>Created dynamically"]
```

**Sources:** [frida_ui/static/index.html:52-60]()

### Application List Items

Application items are created dynamically by JavaScript but follow this structure:

```html
<div class="app-item [active]">
  <div>
    <span class="app-name">App Name</span>
    <span class="app-id">com.example.app</span>
  </div>
  <span class="badge [running]">PID or indicator</span>
</div>
```

The `.active` class marks the currently selected application. The `.running` class on badges indicates a running process.

**Sources:** Referenced structure from [frida_ui/static/styles.css:210-267]()

## Workspace Area

The workspace contains two mutually exclusive views controlled by the `.hidden` class:

```mermaid
graph TB
    workspace[".workspace"]
    emptyState["#emptyState .empty-state<br/>Shown when no app selected"]
    sessionView["#sessionView .session-view<br/>Shown when app selected"]
    
    deviceInfo["#deviceInfo .device-info-panel<br/>Device details table"]
    emptyHint[".empty-hint<br/>Instruction text"]
    
    workspace --> emptyState
    workspace --> sessionView
    emptyState --> deviceInfo
    emptyState --> emptyHint
    
    style emptyState fill:#f9f9f9
    style sessionView fill:#f9f9f9
```

**Sources:** [frida_ui/static/index.html:63-174]()

### Empty State View

Displays when no application is selected:

| Element ID/Class | Content |
|------------------|---------|
| `#deviceInfo` | Device information panel (populated by JavaScript) |
| `.empty-hint` | "Select an application from the sidebar to **Attach** or **Spawn**." |

**Sources:** [frida_ui/static/index.html:64-69]()

## Session View Structure

When an application is selected, the session view becomes visible and contains multiple panels arranged vertically:

```mermaid
graph TB
    sessionView["#sessionView .session-view"]
    sessionHeader[".session-header<br/>App info and action buttons"]
    editorContainer["#editorContainer .editor-container<br/>Script editor"]
    editorResizer["#editorResizer .resizer-v"]
    controlsArea["#controlsArea<br/>CodeShare and controls"]
    consoleResizer["#consoleResizer .resizer-v"]
    consoleContainer["#consoleContainer .console-container<br/>Output display"]
    
    sessionView --> sessionHeader
    sessionView --> editorContainer
    sessionView --> editorResizer
    sessionView --> controlsArea
    sessionView --> consoleResizer
    sessionView --> consoleContainer
    
    style sessionHeader fill:#f9f9f9
    style editorContainer fill:#f9f9f9
    style controlsArea fill:#f9f9f9
    style consoleContainer fill:#f9f9f9
```

**Sources:** [frida_ui/static/index.html:71-173]()

### Session Header

The session header displays application information and primary action buttons:

```mermaid
graph LR
    sessionHeader[".session-header"]
    sessionInfo[".session-info"]
    actions[".actions"]
    
    sessionName["#sessionName<br/>App name"]
    sessionId["#sessionIdentifier<br/>App identifier"]
    sessionPid["#sessionPid<br/>PID badge"]
    
    attachBtn["#attachBtn<br/>Attach"]
    spawnBtn["#spawnBtn<br/>Spawn & Attach"]
    killBtn["#killBtn<br/>Kill (hidden)"]
    detachBtn["#detachBtn<br/>Detach (hidden)"]
    
    sessionHeader --> sessionInfo
    sessionHeader --> actions
    sessionInfo --> sessionName
    sessionInfo --> sessionId
    sessionInfo --> sessionPid
    actions --> attachBtn
    actions --> spawnBtn
    actions --> killBtn
    actions --> detachBtn
```

**Sources:** [frida_ui/static/index.html:72-91]()

| Element ID | Purpose | Initial State |
|------------|---------|---------------|
| `#sessionName` | Displays application name | Empty span |
| `#sessionIdentifier` | Displays bundle/package ID | Empty span |
| `#sessionPid` | Shows process ID when attached | "PID: -" |
| `#attachBtn` | Attaches to running process | Visible, `.primary` class |
| `#spawnBtn` | Spawns and attaches to process | Visible, `.primary` class |
| `#killBtn` | Kills the current process | Hidden, `.danger` class |
| `#detachBtn` | Detaches from current session | Hidden |

**Sources:** [frida_ui/static/index.html:73-90]()

## Script Editor Container

The editor container houses the script editing interface with Monaco editor fallback:

```mermaid
graph TB
    editorContainer["#editorContainer .editor-container"]
    editorHeader[".editor-header"]
    editorWrapper[".editor-wrapper"]
    
    panelTitle[".panel-title 'Script Editor'"]
    loadedFilename["#loadedFilename<br/>Filename badge (hidden)"]
    editorActions[".editor-actions"]
    
    downloadBtn["#downloadScriptBtn<br/>Download script"]
    toggleBtn["#toggleEditorBtn<br/>Expand editor"]
    
    scriptArea["#scriptArea<br/>Textarea fallback"]
    scriptEditor["#scriptEditor .monaco-editor<br/>Monaco editor (hidden)"]
    editorHint[".editor-hint<br/>Drag & drop hint"]
    
    editorContainer --> editorHeader
    editorContainer --> editorWrapper
    editorHeader --> panelTitle
    editorHeader --> loadedFilename
    editorHeader --> editorActions
    editorActions --> downloadBtn
    editorActions --> toggleBtn
    editorWrapper --> scriptArea
    editorWrapper --> scriptEditor
    editorWrapper --> editorHint
```

**Sources:** [frida_ui/static/index.html:93-110]()

### Editor Components

| Element ID | Type | Purpose |
|------------|------|---------|
| `#scriptArea` | textarea | Fallback editor when Monaco isn't available |
| `#scriptEditor` | div | Container for Monaco editor instance |
| `.editor-hint` | div | Shows "Drag & drop a .js file here" hint |
| `#loadedFilename` | span | Displays loaded filename when file is loaded |
| `#downloadScriptBtn` | button | Downloads current script content |
| `#toggleEditorBtn` | button | Toggles editor-only focus mode |

**Sources:** [frida_ui/static/index.html:96-109]()

## Controls Area

The controls area is split into two sections: CodeShare management and manual script controls:

```mermaid
graph LR
    controlsArea["#controlsArea"]
    codeshareManager[".codeshare-manager<br/>Queue management"]
    manualControls[".manual-controls<br/>Script execution"]
    
    controlsArea --> codeshareManager
    controlsArea --> manualControls
    
    style codeshareManager fill:#f9f9f9
    style manualControls fill:#f9f9f9
```

**Sources:** [frida_ui/static/index.html:114-151]()

### CodeShare Queue Manager

```mermaid
graph TB
    codeshareManager[".codeshare-manager"]
    panelTitle[".panel-title 'CodeShare Queue'"]
    inputRow[".codeshare-input-row"]
    codeshareList["#codeshareList<br/>Queue list container"]
    
    codeshareUri["#codeshareUri<br/>URI input field"]
    addBtn["#addCodeshareBtn<br/>Add to queue"]
    
    codeshareManager --> panelTitle
    codeshareManager --> inputRow
    codeshareManager --> codeshareList
    inputRow --> codeshareUri
    inputRow --> addBtn
    
    codeshareList -.populated by.-> items[".codeshare-item elements<br/>Created dynamically"]
```

**Sources:** [frida_ui/static/index.html:116-125]()

| Element ID | Purpose |
|------------|---------|
| `#codeshareUri` | Input for CodeShare URIs (e.g., "frida/android-ssl-pinning") |
| `#addCodeshareBtn` | Adds URI to the queue |
| `#codeshareList` | Container for queued script URIs |

### Manual Script Controls

```mermaid
graph TB
    manualControls[".manual-controls"]
    fileInput["#loadFileInput<br/>Hidden file input"]
    fileControls[".file-controls<br/>Hidden wrapper"]
    loadFileBtn["#loadFileBtn<br/>Load File button"]
    spawnRunBtn["#spawnRunBtn<br/>Spawn, Attach & Run"]
    sendScript["#sendScript<br/>Run Editor Script"]
    loadSequence["#loadCodeshareSequenceBtn<br/>Run CodeShare Scripts"]
    
    manualControls --> fileInput
    manualControls --> fileControls
    manualControls --> spawnRunBtn
    manualControls --> sendScript
    manualControls --> loadSequence
    fileControls --> loadFileBtn
```

**Sources:** [frida_ui/static/index.html:128-150]()

| Element ID | Purpose | Classes |
|------------|---------|---------|
| `#loadFileInput` | Hidden file picker (`.js`, `.txt`) | - |
| `#loadFileBtn` | Triggers file picker | Hidden by CSS |
| `#spawnRunBtn` | Spawns app and runs all scripts | `.primary` |
| `#sendScript` | Runs script in editor only | - |
| `#loadCodeshareSequenceBtn` | Runs all queued CodeShare scripts | `.secondary` |

The `#spawnRunBtn` includes an SVG play icon and is the primary action button in this section.

**Sources:** [frida_ui/static/index.html:129-149]()

## Console Container

The console displays real-time output from injected scripts:

```mermaid
graph TB
    consoleContainer["#consoleContainer .console-container"]
    consoleHeader[".console-header"]
    consoleOutput["#consoleOutput .console-output<br/>Log display area"]
    
    consoleTitle[".console-title"]
    consoleActions[".console-actions"]
    
    titleSpan["'Console Output'"]
    clearBtn["#clearConsoleBtn<br/>Clear button"]
    downloadBtn["#downloadConsoleBtn<br/>Download button"]
    toggleBtn["#toggleConsoleBtn<br/>Expand console"]
    
    consoleContainer --> consoleHeader
    consoleContainer --> consoleOutput
    consoleHeader --> consoleTitle
    consoleHeader --> consoleActions
    consoleTitle --> titleSpan
    consoleTitle --> clearBtn
    consoleActions --> downloadBtn
    consoleActions --> toggleBtn
    
    consoleOutput -.populated by.-> logEntries[".log-entry elements<br/>Created dynamically"]
```

**Sources:** [frida_ui/static/index.html:155-172]()

| Element ID | Purpose |
|------------|---------|
| `#consoleOutput` | Scrollable container for log entries |
| `#clearConsoleBtn` | Clears console output |
| `#downloadConsoleBtn` | Downloads console output as text file |
| `#toggleConsoleBtn` | Toggles console-only focus mode |

### Log Entry Structure

Log entries are dynamically created with this structure:

```html
<div class="log-entry">
  <span class="ts">HH:MM:SS.mmm</span>
  <span class="data">Log message content</span>
</div>
```

**Sources:** Referenced from [frida_ui/static/styles.css:437-451]()

## Resizable Panels

The interface includes three resizer elements for adjusting panel sizes:

| Element ID | Type | Purpose |
|------------|------|---------|
| `#sidebarResizer` | `.resizer-h` | Horizontal resizer between sidebar and workspace |
| `#editorResizer` | `.resizer-v` | Vertical resizer between editor and controls |
| `#consoleResizer` | `.resizer-v` | Vertical resizer between controls and console |

All resizers use CSS cursor changes and highlight on hover/drag to indicate interactivity.

**Sources:** [frida_ui/static/index.html:61](), [frida_ui/static/index.html:112](), [frida_ui/static/index.html:153](), [frida_ui/static/styles.css:564-595]()

## Focus Modes

The UI supports two focus modes implemented via CSS classes on the `<body>` element:

1. **Editor-Only Mode** (`.editor-only`): Hides sidebar, console, controls, and all resizers
2. **Console-Only Mode** (`.console-only`): Hides sidebar, editor, controls, and all resizers

These modes are toggled by the expand buttons (`#toggleEditorBtn` and `#toggleConsoleBtn`) in their respective sections.

**Sources:** [frida_ui/static/styles.css:783-801]()

## DOM Element Summary

### Key Interactive Elements

| Category | Element IDs |
|----------|-------------|
| **Device Management** | `#devices`, `#refreshDevices`, `#disconnectRemoteBtn`, `#toggleRemoteBtn`, `#remoteHost`, `#remotePort`, `#connectRemoteBtn`, `#cancelRemoteBtn` |
| **App Selection** | `#appSearch`, `#refreshApps`, `#appList` |
| **Session Actions** | `#attachBtn`, `#spawnBtn`, `#killBtn`, `#detachBtn` |
| **Editor Controls** | `#scriptArea`, `#scriptEditor`, `#loadFileInput`, `#loadFileBtn`, `#downloadScriptBtn`, `#toggleEditorBtn` |
| **Script Execution** | `#sendScript`, `#spawnRunBtn`, `#loadCodeshareSequenceBtn` |
| **CodeShare Queue** | `#codeshareUri`, `#addCodeshareBtn`, `#codeshareList` |
| **Console Controls** | `#consoleOutput`, `#clearConsoleBtn`, `#downloadConsoleBtn`, `#toggleConsoleBtn` |

### Key Display Elements

| Category | Element IDs |
|----------|-------------|
| **Session Info** | `#sessionName`, `#sessionIdentifier`, `#sessionPid`, `#loadedFilename` |
| **Device Info** | `#deviceInfo` |
| **Views** | `#emptyState`, `#sessionView` |
| **Containers** | `#sidebar`, `#editorContainer`, `#controlsArea`, `#consoleContainer` |
| **Resizers** | `#sidebarResizer`, `#editorResizer`, `#consoleResizer` |

**Sources:** [frida_ui/static/index.html:1-180]()

---

# Page: Application State Management

# Application State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/static/index.html](frida_ui/static/index.html)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

This document describes how the Frida-UI frontend manages application state within the browser. It covers the global state variables defined in `script.js`, the structure of session state, persistence mechanisms using `localStorage`, and the functions that coordinate state transitions. For information about how state is communicated to the backend, see [API Communication Layer](#3.3). For details on how state affects the visual presentation, see [Visual Design System](#3.4).

## Global State Architecture

The Frida-UI frontend maintains all application state in global JavaScript variables defined at the top of `script.js`. This approach provides a centralized state model that can be accessed from any event handler or function.

```mermaid
graph TB
    subgraph GlobalState["Global State Variables (script.js:3-9)"]
        appSessions["appSessions<br/>{identifier → session data}"]
        selectedApp["selectedApp<br/>Currently selected app"]
        allApps["allApps<br/>Array of all apps"]
        codeshareQueue["codeshareQueue<br/>Array of URIs"]
        deviceCache["deviceCache<br/>{device_id → device info}"]
        monacoEditor["monacoEditor<br/>Editor instance"]
    end
    
    subgraph LocalStorageKeys["localStorage Keys (script.js:11-16)"]
        QUEUE_KEY["QUEUE_KEY<br/>'frida-ui-codeshare-queue'"]
        SEARCH_KEY["SEARCH_KEY<br/>'frida-ui-app-search'"]
        SELECTED_APP_KEY["SELECTED_APP_KEY<br/>'frida-ui-selected-app'"]
        SELECTED_DEVICE_KEY["SELECTED_DEVICE_KEY<br/>'frida-ui-selected-device'"]
        APP_LIST_SCROLL_KEY["APP_LIST_SCROLL_KEY<br/>'frida-ui-app-list-scroll'"]
    end
    
    subgraph AccessorFunctions["State Accessor Functions"]
        getCurrentAppSession["getCurrentAppSession()<br/>(script.js:103-106)"]
        ensureAppSession["ensureAppSession()<br/>(script.js:108-119)"]
    end
    
    appSessions --> getCurrentAppSession
    appSessions --> ensureAppSession
    selectedApp --> getCurrentAppSession
    selectedApp --> ensureAppSession
    
    appSessions -.persists to.-> SELECTED_APP_KEY
    codeshareQueue -.persists to.-> QUEUE_KEY
    selectedApp -.persists to.-> SELECTED_APP_KEY
    allApps -.search filter.-> SEARCH_KEY
```

**Sources:** [frida_ui/static/script.js:3-16]()

## Session State Structure

The `appSessions` object is the central state container for managing multiple concurrent sessions with different applications. Each application identifier maps to a session data object.

### appSessions Object Schema

```mermaid
graph LR
    appSessions["appSessions"]
    
    subgraph AppIdentifiers["App Identifiers (keys)"]
        app1["'com.example.app1'"]
        app2["'com.android.chrome'"]
        appN["'...'"]
    end
    
    subgraph SessionData["Session Data Structure"]
        sessionId["sessionId: string | null<br/>Backend session UUID"]
        scriptIds["scriptIds: string[]<br/>Loaded script IDs"]
        consoleLog["consoleLog: LogEntry[]<br/>Console history"]
        pollInterval["pollInterval: number | null<br/>Polling timer ID"]
    end
    
    subgraph LogEntry["LogEntry Structure"]
        time["time: string<br/>Timestamp"]
        source["source: string<br/>Log source"]
        text["text: string<br/>Log message"]
    end
    
    appSessions --> app1
    appSessions --> app2
    appSessions --> appN
    app1 --> SessionData
    consoleLog --> LogEntry
```

| Field | Type | Purpose |
|-------|------|---------|
| `sessionId` | `string \| null` | Backend session identifier returned from attach/spawn operations |
| `scriptIds` | `string[]` | Array of script IDs associated with this session |
| `consoleLog` | `LogEntry[]` | Complete console output history for this app |
| `pollInterval` | `number \| null` | Timer ID for the active polling loop, or null if not polling |

The session data structure is initialized by `ensureAppSession()` [frida_ui/static/script.js:108-119]() which creates default values if the session doesn't exist:

```javascript
{
    sessionId: null,
    scriptIds: [],
    consoleLog: [],
    pollInterval: null
}
```

**Sources:** [frida_ui/static/script.js:4](), [frida_ui/static/script.js:108-119](), [frida_ui/static/script.js:874-895]()

## Selected Application State

The `selectedApp` variable [frida_ui/static/script.js:6]() tracks which application is currently active in the UI. This determines what is displayed in the session view and which session receives polling updates.

### Application Object Schema

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Human-readable application name |
| `identifier` | `string` | Unique application identifier (bundle ID) |
| `pid` | `number \| null` | Process ID if running, null otherwise |

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> NoSelection: Initial state
    NoSelection --> AppSelected: selectApp(app)
    AppSelected --> NoSelection: deselectApp()
    AppSelected --> AppSelected: selectApp(differentApp)
    
    note right of NoSelection
        selectedApp = null
        emptyState visible
        sessionView hidden
    end note
    
    note right of AppSelected
        selectedApp = app object
        emptyState hidden
        sessionView visible
        Console restored
        Polling resumed if session exists
    end note
```

The `selectApp()` function [frida_ui/static/script.js:341-352]() handles state transitions:

1. **Stops polling for previous app**: Clears the `pollInterval` timer if switching apps
2. **Updates `selectedApp`**: Sets the new selected app
3. **Persists selection**: Saves to `localStorage` with device ID
4. **Updates UI**: Shows session view, restores console logs
5. **Resumes polling**: Starts `pollMessages()` if an active session exists

The `deselectApp()` function [frida_ui/static/script.js:354-380]() reverses this:

1. **Stops polling**: Clears the `pollInterval` timer
2. **Clears selection**: Sets `selectedApp` to `null`
3. **Removes persistence**: Deletes from `localStorage`
4. **Resets UI**: Hides session view, shows empty state

**Sources:** [frida_ui/static/script.js:6](), [frida_ui/static/script.js:341-380](), [frida_ui/static/script.js:474-505]()

## Application List State

The `allApps` array [frida_ui/static/script.js:5]() contains the complete list of applications available on the currently selected device. This list is populated by `loadApps()` [frida_ui/static/script.js:264-304]() which fetches from the `/api/devices/:id/apps` endpoint.

### State Flow

```mermaid
sequenceDiagram
    participant User
    participant loadApps as "loadApps()"
    participant API as "API.APPS(devId)"
    participant allApps as "allApps[]"
    participant renderApps as "renderApps()"
    participant DOM as "DOM (#appList)"
    
    User->>loadApps: Device changed / Refresh clicked
    loadApps->>API: GET /api/devices/:id/apps
    API-->>loadApps: Array of app objects
    loadApps->>allApps: Update array
    
    alt selectedApp exists in new list
        loadApps->>loadApps: Update selectedApp.pid
    end
    
    loadApps->>renderApps: Trigger render
    renderApps->>renderApps: Apply search filter
    renderApps->>DOM: Render filtered apps
    renderApps->>DOM: Restore scroll position
```

The `renderApps()` function [frida_ui/static/script.js:306-338]() applies filtering based on the search input:

1. **Retrieves filter**: Gets search text from `els.appSearch.value`
2. **Filters apps**: Matches against `name` and `identifier` fields
3. **Renders DOM**: Creates `app-item` divs with active state highlighting
4. **Restores scroll**: Retrieves scroll position from `localStorage` or memory

**Sources:** [frida_ui/static/script.js:5](), [frida_ui/static/script.js:264-338]()

## CodeShare Queue State

The `codeshareQueue` array [frida_ui/static/script.js:7]() maintains an ordered list of CodeShare script URIs to be loaded when spawning an application.

### Queue Operations

```mermaid
graph TB
    subgraph QueueOperations["Queue Operations"]
        addCodeshare["addCodeshare()<br/>(script.js:994-1027)"]
        removeCodeshare["removeCodeshare(index)<br/>(script.js:1029-1033)"]
        moveCodeshare["moveCodeshare(index, direction)<br/>(script.js:1035-1042)"]
        loadCodeshareSequence["loadCodeshareSequence()<br/>(script.js:1044-1070)"]
    end
    
    subgraph QueueState["codeshareQueue[]"]
        uri1["'frida/universal-android-ssl-pinning-bypass'"]
        uri2["'oleavr/ios-ssl-pinning'"]
        uri3["'...'"]
    end
    
    subgraph Persistence["localStorage"]
        QUEUE_KEY_store["QUEUE_KEY<br/>'frida-ui-codeshare-queue'"]
    end
    
    subgraph Rendering["UI Rendering"]
        renderCodeshareQueue["renderCodeshareQueue()<br/>(script.js:932-988)"]
        codeshareList["#codeshareList DOM"]
    end
    
    addCodeshare -->|URI validation & normalization| QueueState
    removeCodeshare -->|splice| QueueState
    moveCodeshare -->|reorder| QueueState
    
    QueueState -.->|saveCodeshareQueue| QUEUE_KEY_store
    QUEUE_KEY_store -.->|restore on init| QueueState
    
    QueueState -->|read| renderCodeshareQueue
    renderCodeshareQueue --> codeshareList
    
    QueueState -->|read| loadCodeshareSequence
```

### URI Normalization

The `addCodeshare()` function [frida_ui/static/script.js:994-1027]() normalizes CodeShare URIs:

1. **Full URL handling**: Strips `https://codeshare.frida.re/` prefix
2. **Slash cleanup**: Removes leading/trailing slashes and `@` symbols
3. **Format validation**: Ensures `owner/project-slug` format
4. **Duplicate prevention**: Checks if URI already exists in queue

### Integration with Spawn Operations

The queue is automatically consumed during `doSpawnAndRun()` [frida_ui/static/script.js:667-701]():

```javascript
const res = await apiCall(API.SPAWN_AND_RUN, 'POST', {
    device_id: devId,
    identifier: selectedApp.identifier,
    script: code,
    codeshare_uris: codeshareQueue  // Passed to backend
});
```

The backend fetches and concatenates all scripts before injection.

**Sources:** [frida_ui/static/script.js:7](), [frida_ui/static/script.js:932-1070](), [frida_ui/static/script.js:667-701]()

## Device Cache State

The `deviceCache` object [frida_ui/static/script.js:8]() stores complete device information to avoid repeated API calls. It is populated by `loadDevices()` [frida_ui/static/script.js:213-262]() and accessed by `updateDeviceInfo()` [frida_ui/static/script.js:382-472]().

### Cache Structure

```javascript
deviceCache = {
    "local": {
        id: "local",
        name: "Local System",
        type: "local",
        can_disconnect: false,
        icon: "[1,2,3,...]",  // Raw byte array as JSON string
        parameters: {
            platform: "linux",
            arch: "x64",
            os: { id: "linux", name: "Linux", version: "5.15.0" },
            "api-level": null,
            access: "full"
        }
    },
    "192.168.1.100:27042": {
        id: "192.168.1.100:27042",
        name: "Samsung Galaxy S21",
        type: "remote",
        can_disconnect: true,
        parameters: { ... }
    }
}
```

The cache enables instant device info panel updates when switching apps or devices without additional API requests.

**Sources:** [frida_ui/static/script.js:8](), [frida_ui/static/script.js:213-262](), [frida_ui/static/script.js:382-472]()

## localStorage Persistence

State persistence to `localStorage` ensures session continuity across page reloads and browser sessions.

### Persistence Strategy

```mermaid
graph TB
    subgraph PersistentState["Persistent State"]
        device["Selected Device<br/>SELECTED_DEVICE_KEY"]
        app["Selected App<br/>SELECTED_APP_KEY"]
        search["Search Filter<br/>SEARCH_KEY"]
        queue["CodeShare Queue<br/>QUEUE_KEY"]
        scroll["Scroll Position<br/>APP_LIST_SCROLL_KEY"]
    end
    
    subgraph WriteOperations["Write Operations"]
        selectApp_write["selectApp() saves device + app"]
        search_input["appSearch.oninput saves filter"]
        scroll_event["appList.onscroll saves position"]
        queue_modify["Queue operations save queue"]
    end
    
    subgraph ReadOperations["Read Operations"]
        loadDevices_read["loadDevices() restores device"]
        continueSelectApp_read["continueSelectApp() uses app"]
        renderApps_read["renderApps() applies filter + scroll"]
        renderQueue_read["renderCodeshareQueue() restores queue"]
    end
    
    selectApp_write -->|write| device
    selectApp_write -->|write| app
    search_input -->|write| search
    scroll_event -->|write| scroll
    queue_modify -->|write| queue
    
    device -.read.-> loadDevices_read
    app -.read.-> continueSelectApp_read
    search -.read.-> renderApps_read
    scroll -.read.-> renderApps_read
    queue -.read.-> renderQueue_read
```

### Selected App Persistence Format

The `SELECTED_APP_KEY` stores both device and app identifier as JSON:

```javascript
{
    device: "local",           // Device ID
    identifier: "com.app.id"   // App identifier
}
```

This dual storage ensures the correct app is restored even when switching between devices [frida_ui/static/script.js:476-485]().

### Restoration Flow

On page load:

1. **Search filter** [frida_ui/static/script.js:1254-1256](): Immediately restored to input element
2. **CodeShare queue** [frida_ui/static/script.js:934-938](): Restored in `renderCodeshareQueue()`
3. **Device selection** [frida_ui/static/script.js:236-252](): Restored in `loadDevices()`
4. **App selection**: Restored after apps load (not shown in current code)
5. **Scroll position** [frida_ui/static/script.js:336-337](): Restored in `renderApps()`

**Sources:** [frida_ui/static/script.js:11-16](), [frida_ui/static/script.js:476-485](), [frida_ui/static/script.js:1254-1296]()

## State Accessor Functions

Two utility functions provide safe access to session state:

### getCurrentAppSession()

[frida_ui/static/script.js:103-106]()

```javascript
function getCurrentAppSession() {
    if (!selectedApp) return null;
    return appSessions[selectedApp.identifier] || null;
}
```

Returns the session data for the currently selected app, or `null` if no app is selected or no session exists.

### ensureAppSession()

[frida_ui/static/script.js:108-119]()

```javascript
function ensureAppSession() {
    if (!selectedApp) return null;
    if (!appSessions[selectedApp.identifier]) {
        appSessions[selectedApp.identifier] = {
            sessionId: null,
            scriptIds: [],
            consoleLog: [],
            pollInterval: null
        };
    }
    return appSessions[selectedApp.identifier];
}
```

Ensures a session data object exists for the selected app, creating it with default values if necessary. Used before storing session-related data like console logs.

**Usage Pattern:**

```javascript
const appSession = getCurrentAppSession();
if (appSession && appSession.sessionId) {
    // Session is active, can perform operations
}

// When guaranteed to need session state:
const appSession = ensureAppSession();
appSession.consoleLog.push({ time, source, text });
```

**Sources:** [frida_ui/static/script.js:103-119]()

## Session Lifecycle State Management

Session state transitions are managed by dedicated lifecycle functions that coordinate between global state, UI updates, and backend communication.

```mermaid
stateDiagram-v2
    [*] --> NoSession: Initial / Detached
    NoSession --> SessionActive: startSession(sid, name, pid)
    SessionActive --> NoSession: detach() / process dies
    
    state NoSession {
        [*] --> ShowAttach: app.pid exists
        [*] --> ShowSpawn: app.pid null
        ShowAttach --> ShowSpawn: process killed
        ShowSpawn --> ShowAttach: process started
    }
    
    state SessionActive {
        [*] --> Polling
        Polling --> Polling: pollMessages() every 1s
        Polling --> CheckAlive: Check session liveness
        CheckAlive --> Polling: alive = true
        CheckAlive --> [*]: alive = false
        
        Polling --> FetchMessages: scriptIds.length > 0
        FetchMessages --> DisplayConsole: Append messages
        DisplayConsole --> Polling: Continue loop
    }
    
    note right of NoSession
        appSession.sessionId = null
        Buttons: Attach/Spawn visible
        No polling active
    end note
    
    note right of SessionActive
        appSession.sessionId = UUID
        Detach button visible
        pollInterval active
    end note
```

### startSession()

[frida_ui/static/script.js:523-533]()

Called after successful attach/spawn operations:

1. **Ensures session exists**: Calls `ensureAppSession()`
2. **Sets session ID**: Stores backend-provided session UUID
3. **Clears scripts**: Resets `scriptIds` array
4. **Updates PID display**: Shows process ID in UI
5. **Updates UI state**: Calls `updateSessionUI()` to show/hide buttons
6. **Starts polling**: Initiates `pollMessages()` loop

### updateSessionUI()

[frida_ui/static/script.js:536-560]()

Synchronizes button visibility with session state:

| Condition | Visible Buttons |
|-----------|----------------|
| `hasSession = true` | Detach |
| `hasSession = false && app.pid exists` | Attach, Kill, Spawn & Run |
| `hasSession = false && app.pid null` | Spawn & Attach, Spawn & Run |

### pollMessages()

[frida_ui/static/script.js:789-872]()

Continuous polling loop that:

1. **Checks liveness**: Calls `/api/session/:id/alive` endpoint
2. **Handles death**: Clears session state if process terminated
3. **Fetches messages**: Calls `/api/scripts/:id/messages?clear=true` for each script
4. **Logs output**: Calls `logConsole()` to display messages
5. **Schedules next poll**: Sets `pollInterval` timeout for 1 second

The polling loop continues until either:
- Session becomes inactive (`sessionId = null`)
- `pollInterval` is cleared by `detach()` or `deselectApp()`

**Sources:** [frida_ui/static/script.js:523-560](), [frida_ui/static/script.js:789-872]()

## Console Log State Management

Each app maintains an independent console log history stored in `appSession.consoleLog` [frida_ui/static/script.js:114]().

### Log Entry Structure

```mermaid
graph LR
    subgraph ConsoleLog["appSession.consoleLog[]"]
        entry1["LogEntry 1"]
        entry2["LogEntry 2"]
        entryN["..."]
    end
    
    subgraph LogEntry["LogEntry Structure"]
        time["time: '14:32:05'<br/>Local time string"]
        source["source: 'System' | 'Script' | 'LOG' | 'Error'"]
        text["text: 'Log message content'"]
    end
    
    entry1 --> LogEntry
```

### Log Operations

**logConsole(source, text)** [frida_ui/static/script.js:874-895]()

1. **Generates timestamp**: `new Date().toLocaleTimeString()`
2. **Stores in app history**: Appends to `appSession.consoleLog`
3. **Clears empty state**: Removes placeholder message if present
4. **Renders to DOM**: Creates `log-entry` div and appends
5. **Auto-scrolls**: Sets `scrollTop` to `scrollHeight`

**restoreConsoleForApp()** [frida_ui/static/script.js:507-521]()

Called when switching apps to restore console output:

1. **Clears current display**: `els.consoleOutput.innerHTML = ''`
2. **Retrieves app session**: Gets `appSession.consoleLog`
3. **Renders all entries**: Iterates and creates DOM elements
4. **Auto-scrolls**: Scrolls to bottom
5. **Shows empty state**: Displays placeholder if no logs exist

**Clear console** [frida_ui/static/script.js:1315-1321]()

Button handler that:

1. **Clears history**: `appSession.consoleLog = []`
2. **Resets display**: Shows empty state message

This approach maintains complete console history per application across session switches and page reloads (via `selectedApp` persistence).

**Sources:** [frida_ui/static/script.js:507-521](), [frida_ui/static/script.js:874-895](), [frida_ui/static/script.js:1315-1321]()

## State Synchronization Patterns

The frontend uses several patterns to keep state synchronized across components:

### Reactive Updates

When state changes, specific update functions are called:

| State Change | Triggers |
|-------------|----------|
| `selectedApp` set | `renderApps()`, `updateSessionUI()`, `restoreConsoleForApp()` |
| `appSessions[id]` modified | `updateSessionUI()` |
| `allApps` updated | `renderApps()` |
| `codeshareQueue` modified | `saveCodeshareQueue()`, `renderCodeshareQueue()` |
| Device selected | `loadApps()`, `updateDeviceInfo()` |

### Polling-Based Sync

For runtime changes (process state, messages), the frontend polls:

```javascript
// Every 1 second
pollMessages() {
    // Check if process still alive
    const alive = await apiCall(API.SESSION_ALIVE(sessionId));
    
    // Fetch new messages
    const msgs = await apiCall(API.SCRIPT_MESSAGES(scriptId));
    
    // Schedule next poll
    setTimeout(pollMessages, 1000);
}
```

This pattern enables real-time updates without WebSocket complexity.

### State-UI Binding

No reactive framework is used. Instead, explicit function calls update the DOM:

1. **State mutation**: Modify global variable
2. **Explicit render**: Call specific render function
3. **Persist if needed**: Save to `localStorage`

Example from `selectApp()` [frida_ui/static/script.js:474-505]():

```javascript
selectedApp = app;                           // 1. Mutate
localStorage.setItem(SELECTED_APP_KEY, ...); // 2. Persist
renderApps();                                // 3. Render
els.sessionName.textContent = app.name;      // 3. Render
restoreConsoleForApp();                      // 3. Render
updateSessionUI();                           // 3. Render
```

**Sources:** [frida_ui/static/script.js:341-505](), [frida_ui/static/script.js:789-872]()

---

# Page: API Communication Layer

# API Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

This document describes the HTTP REST API communication layer between the browser frontend and the FastAPI backend. It covers the `apiCall` helper function, all REST API endpoints used by the frontend, request/response formats, the polling mechanism for real-time message updates, and error handling patterns.

For information about how API responses update application state, see [Application State Management](#3.2). For details about the backend REST API implementation, see [REST API Server](#4.1).

---

## The apiCall Helper Function

The frontend centralizes all HTTP communication through a single helper function that handles common concerns like JSON serialization, error extraction, and response parsing.

### Implementation

[frida_ui/static/script.js:80-93]()

```javascript
async function apiCall(endpoint, method = 'GET', body = null)
```

The `apiCall` function accepts three parameters:
- `endpoint`: The API path (e.g., `/api/devices`)
- `method`: HTTP method (defaults to `GET`)
- `body`: Optional request payload (JavaScript object)

**Request Processing:**
1. If a body is provided, sets `Content-Type: application/json` header
2. Serializes body to JSON string using `JSON.stringify(body)`
3. Executes fetch request with configured options

**Response Handling:**
1. Checks `r.ok` status
2. On success: parses and returns JSON response
3. On error: attempts to extract `.detail` from JSON error response, falls back to raw text
4. Throws `Error` with extracted message

**Error Extraction Logic:**
```javascript
let msg = 'Error';
try { msg = (await r.json()).detail; } catch (e) { msg = await r.text(); }
throw new Error(msg);
```

This pattern ensures that FastAPI's Pydantic validation errors (which include `.detail` field) are properly surfaced to the user.

**Sources:** [frida_ui/static/script.js:80-93]()

---

## API Endpoint Catalog

All API endpoints are defined as constants in the `API` object for easy reference and to avoid hardcoding strings throughout the codebase.

### Endpoint Definitions

[frida_ui/static/script.js:62-77]()

```mermaid
graph TB
    subgraph "Device Management Endpoints"
        DEVICES["/api/devices<br/>GET - List all devices"]
        REMOTE_DEVICES["/api/devices/remote<br/>POST - Add remote device"]
        REMOTE_DEVICE["/api/devices/remote/:id<br/>DELETE - Remove remote device"]
    end
    
    subgraph "Application Discovery Endpoints"
        APPS["/api/devices/:devId/apps<br/>GET - List applications"]
    end
    
    subgraph "Session Lifecycle Endpoints"
        ATTACH["/api/attach<br/>POST - Attach to process"]
        SPAWN["/api/spawn<br/>POST - Spawn app"]
        SPAWN_AND_RUN["/api/spawn_and_run<br/>POST - Spawn with script"]
        DETACH["/api/detach<br/>POST - Detach session"]
        SESSION_ALIVE["/api/session/:id/alive<br/>GET - Check session liveness"]
    end
    
    subgraph "Script Management Endpoints"
        SCRIPT["/api/script<br/>POST - Create script"]
        CODESHARE_LOAD["/api/codeshare/load<br/>POST - Load CodeShare script"]
        SCRIPT_MESSAGES["/api/scripts/:id/messages<br/>GET - Fetch script messages"]
    end
    
    subgraph "Process Control Endpoints"
        KILL["/api/kill<br/>POST - Terminate process"]
    end
```

**Sources:** [frida_ui/static/script.js:62-77]()

---

## Endpoint Details by Category

### Device Management

#### GET /api/devices

**Purpose:** Enumerate all available Frida devices (local USB, remote, local system)

**Request:** None (GET request)

**Response:**
```json
[
  {
    "id": "device-id-string",
    "name": "Device Name",
    "type": "usb | remote | local",
    "can_disconnect": false,
    "icon": "[byte-array-json]",
    "parameters": {
      "platform": "linux | darwin | windows",
      "arch": "x64 | arm64 | ...",
      "os": { "id": "android", "name": "Android", "version": "13" },
      "api-level": 33,
      "access": "full"
    }
  }
]
```

**Usage:** [frida_ui/static/script.js:213-262]()

**Backend Implementation:** [frida_ui/server.py:36-38]()

---

#### POST /api/devices/remote

**Purpose:** Add a remote Frida server to the device list

**Request Body:**
```json
{
  "host": "192.168.1.100",
  "port": 27042
}
```

**Response:**
```json
{
  "id": "remote-device-id",
  "name": "Remote Device Name",
  "type": "remote",
  "can_disconnect": true
}
```

**Usage:** [frida_ui/static/script.js:143-171]()

**Backend Implementation:** [frida_ui/server.py:41-54]()

---

#### DELETE /api/devices/remote/:id

**Purpose:** Remove a remote device from the tracked devices list

**Request:** Device ID in URL path

**Response:**
```json
{ "ok": true }
```

**Usage:** [frida_ui/static/script.js:185-209]()

**Backend Implementation:** [frida_ui/server.py:56-62]()

---

### Application Discovery

#### GET /api/devices/:devId/apps

**Purpose:** List all installed applications on the specified device

**Request:** Device ID in URL path

**Response:**
```json
[
  {
    "identifier": "com.example.app",
    "name": "App Display Name",
    "pid": 1234
  }
]
```

The `pid` field is present only if the application is currently running.

**Usage:** [frida_ui/static/script.js:264-304]()

**Backend Implementation:** [frida_ui/server.py:73-78]()

---

### Session Lifecycle

#### POST /api/attach

**Purpose:** Attach Frida to an already-running process

**Request Body:**
```json
{
  "device_id": "device-id-string",
  "target": "1234"
}
```

The `target` field accepts either a PID (numeric string) or process name.

**Response:**
```json
{
  "session_id": "uuid-session-id",
  "pid": 1234
}
```

**Usage:** [frida_ui/static/script.js:591-634]()

**Backend Implementation:** [frida_ui/server.py:81-93]()

---

#### POST /api/spawn

**Purpose:** Spawn an application in suspended state and attach to it

**Request Body:**
```json
{
  "device_id": "device-id-string",
  "identifier": "com.example.app"
}
```

**Response:**
```json
{
  "session_id": "uuid-session-id",
  "pid": 1234
}
```

**Usage:** [frida_ui/static/script.js:636-665]()

**Backend Implementation:** [frida_ui/server.py:95-108]()

---

#### POST /api/spawn_and_run

**Purpose:** Spawn app, inject script(s), and resume execution in one operation

**Request Body:**
```json
{
  "device_id": "device-id-string",
  "identifier": "com.example.app",
  "script": "console.log('Injected!');",
  "codeshare_uris": ["owner/script-slug", "owner2/script2"]
}
```

The `script` field contains the editor's script content. The `codeshare_uris` array is populated from the CodeShare queue (see [CodeShare Queue System](#5.5)).

**Response:**
```json
{
  "session_id": "uuid-session-id",
  "pid": 1234,
  "script_id": "uuid-script-id"
}
```

**Usage:** [frida_ui/static/script.js:667-701]()

**Backend Implementation:** [frida_ui/server.py:110-144]()

**Backend Processing Flow:**

```mermaid
sequenceDiagram
    participant Frontend as "script.js<br/>doSpawnAndRun()"
    participant Server as "server.py<br/>/api/spawn_and_run"
    participant CodeShare as "codeshare.py<br/>fetch_codeshare_script()"
    participant FridaMgr as "frida_manager.py<br/>spawn_and_run_with_payload()"
    
    Frontend->>Server: "POST { device_id, identifier, script, codeshare_uris }"
    
    alt "codeshare_uris not empty"
        loop "For each URI in codeshare_uris"
            Server->>CodeShare: "fetch_codeshare_script(uri)"
            CodeShare-->>Server: "Script source code"
            Server->>Server: "Append to parts[]"
        end
        Server->>Server: "Append editor script to parts[]"
        Server->>Server: "final_script = join(parts)"
    else "codeshare_uris empty"
        Server->>Server: "final_script = req.script"
    end
    
    Server->>FridaMgr: "spawn_and_run_with_payload(device_id, identifier, final_script)"
    FridaMgr-->>Server: "{ session_id, pid, script_id }"
    Server-->>Frontend: "{ session_id, pid, script_id }"
```

**Sources:** [frida_ui/server.py:117-144](), [frida_ui/static/script.js:667-701]()

---

#### GET /api/session/:id/alive

**Purpose:** Check if a session's target process is still running

**Request:** Session ID in URL path

**Response:**
```json
{ "alive": true }
```

**Usage:** [frida_ui/static/script.js:794-807]()

This endpoint is called every second by the `pollMessages` loop to detect when the target process terminates.

**Backend Implementation:** [frida_ui/server.py:147-154]()

---

#### POST /api/detach

**Purpose:** Detach Frida session from target process

**Request Body:**
```json
{ "session_id": "uuid-session-id" }
```

**Response:**
```json
{ "ok": true }
```

**Usage:** [frida_ui/static/script.js:703-722]()

**Backend Implementation:** [frida_ui/server.py:197-207]()

---

### Script Management

#### POST /api/script

**Purpose:** Create and load a script in an existing session

**Request Body:**
```json
{
  "session_id": "uuid-session-id",
  "script": "Interceptor.attach(...);"
}
```

**Response:**
```json
{ "script_id": "uuid-script-id" }
```

**Usage:** [frida_ui/static/script.js:753-784]()

The script is automatically wrapped with console forwarding logic by the backend (see [Script Injection and Execution](#5.3)).

**Backend Implementation:** [frida_ui/server.py:157-168]()

---

#### POST /api/codeshare/load

**Purpose:** Fetch a script from codeshare.frida.re and load it into a session

**Request Body:**
```json
{
  "session_id": "uuid-session-id",
  "uri": "owner/script-slug"
}
```

**Response:**
```json
{ "script_id": "uuid-script-id" }
```

**Usage:** [frida_ui/static/script.js:1044-1070]()

**Backend Implementation:** [frida_ui/server.py:171-188]()

---

#### GET /api/scripts/:id/messages

**Purpose:** Retrieve queued messages from an injected script

**Request:** 
- Script ID in URL path
- Query parameter: `?clear=true` (always set by frontend)

**Response:**
```json
[
  {
    "message": {
      "type": "send | log | error",
      "payload": { ... }
    }
  }
]
```

**Message Types:**

| Type | Content | Usage |
|------|---------|-------|
| `send` | `payload.__console` with forwarded console.log calls | Console forwarding wrapper |
| `send` | `payload` as custom data | User's `send()` calls |
| `log` | `payload` as string or object | Frida's internal logging |
| `error` | `description` and `stack` fields | Script runtime errors |

**Usage:** [frida_ui/static/script.js:818-867]()

The `clear=true` parameter causes the backend to clear the message queue after retrieval, preventing duplicate messages.

**Backend Implementation:** [frida_ui/server.py:191-194]()

---

### Process Control

#### POST /api/kill

**Purpose:** Terminate a process on the target device

**Request Body:**
```json
{
  "device_id": "device-id-string",
  "pid": 1234
}
```

**Response:**
```json
{ "ok": true }
```

**Usage:** [frida_ui/static/script.js:724-751]()

**Backend Implementation:** [frida_ui/server.py:210-222]()

---

## Polling Mechanism for Real-Time Updates

The frontend implements a continuous polling loop to retrieve messages from injected scripts and monitor session liveness. This compensates for the lack of WebSocket support.

### The pollMessages Function

[frida_ui/static/script.js:789-872]()

```mermaid
graph TB
    Start["pollMessages() called"]
    GetSession["Get current appSession"]
    CheckSession{"Has sessionId?"}
    CheckAlive["GET /api/session/:id/alive"]
    AliveCheck{"Session alive?"}
    CheckScripts{"Has scriptIds?"}
    LoopScripts["For each scriptId"]
    FetchMessages["GET /api/scripts/:id/messages?clear=true"]
    ProcessMessages["Process messages:<br/>- console.__console → logConsole()<br/>- send → logConsole('Script')<br/>- log → logConsole('Log')<br/>- error → logConsole('Error')"]
    ScheduleNext["setTimeout(pollMessages, 1000)"]
    EndSession["Clear sessionId<br/>Clear scriptIds<br/>Stop polling<br/>updateSessionUI()"]
    
    Start --> GetSession
    GetSession --> CheckSession
    CheckSession -->|No| ScheduleNext
    CheckSession -->|Yes| CheckAlive
    CheckAlive --> AliveCheck
    AliveCheck -->|No| EndSession
    AliveCheck -->|Yes| CheckScripts
    CheckScripts -->|No scripts| ScheduleNext
    CheckScripts -->|Has scripts| LoopScripts
    LoopScripts --> FetchMessages
    FetchMessages --> ProcessMessages
    ProcessMessages --> ScheduleNext
```

**Sources:** [frida_ui/static/script.js:789-872]()

### Polling Interval

The polling interval is hardcoded to **1000ms (1 second)**. This value balances responsiveness with server load:

[frida_ui/static/script.js:814]()
```javascript
appSession.pollInterval = setTimeout(pollMessages, 1000);
```

[frida_ui/static/script.js:870]()
```javascript
appSession.pollInterval = setTimeout(pollMessages, 1000);
```

### Session Liveness Detection

The polling loop first checks if the session is still alive before fetching messages:

[frida_ui/static/script.js:794-807]()

**Liveness Check Flow:**
1. Call `GET /api/session/:id/alive`
2. If `alive === false`:
   - Log "Session ended (process not running)"
   - Clear `sessionId` and `scriptIds`
   - Cancel polling interval
   - Update UI to show attach/spawn buttons
   - Refresh app list to update running badges

This mechanism automatically detects when the target process terminates, even if the user doesn't manually detach.

**Sources:** [frida_ui/static/script.js:794-807]()

### Message Processing

Messages are processed based on their `type` field:

[frida_ui/static/script.js:821-847]()

**Console Forwarding Messages:**
```javascript
if (payload && payload.__console) {
    const level = (payload.__console.level || 'log').toUpperCase();
    const parts = payload.__console.payload || [];
    const text = parts.join(' ');
    logConsole(level, text);
}
```

The `__console` marker is added by the console forwarding wrapper injected by the backend (see [Message Handling and Console Output](#5.4)).

**Generic Send Messages:**
```javascript
const text = (typeof payload === 'string') ? payload : JSON.stringify(payload);
logConsole('Script', text);
```

**Log Messages:**
```javascript
const text = payload !== null ? ... : JSON.stringify(msg);
logConsole('Log', text);
```

**Error Messages:**
```javascript
const desc = msg.description || JSON.stringify(msg);
const stack = msg.stack || '';
logConsole('Error', desc + '\n' + stack);
```

**Sources:** [frida_ui/static/script.js:821-847]()

### Polling Lifecycle Management

**Start Polling:**
Polling is initiated by `startSession()` after successful attach/spawn operations:

[frida_ui/static/script.js:523-533]()

**Stop Polling:**
Polling is stopped in several scenarios:
1. User clicks Detach button: [frida_ui/static/script.js:703-722]()
2. Session liveness check fails: [frida_ui/static/script.js:797-807]()
3. User switches to different app: [frida_ui/static/script.js:343-349]()
4. User deselects current app: [frida_ui/static/script.js:354-380]()

**Resume Polling:**
When switching back to an app with an active session, polling resumes:

[frida_ui/static/script.js:500-505]()

**Sources:** [frida_ui/static/script.js:500-505](), [frida_ui/static/script.js:343-349](), [frida_ui/static/script.js:703-722]()

---

## Error Handling Patterns

### Backend Error Extraction

The `apiCall` helper extracts structured error messages from FastAPI responses:

[frida_ui/static/script.js:87-91]()

**Extraction Strategy:**
1. Attempt to parse response as JSON and extract `.detail` field (FastAPI convention)
2. If JSON parsing fails, fall back to raw text body
3. Throw `Error` with extracted message

This ensures that Pydantic validation errors from the backend are properly displayed to the user.

### User-Facing Error Display

Errors are displayed through two mechanisms:

**Alert Dialogs:**
Used for critical operations that require user acknowledgment:

```javascript
catch (e) {
    alert(e.message);
}
```

Examples:
- Attach failures: [frida_ui/static/script.js:616]()
- Spawn failures: [frida_ui/static/script.js:661]()
- Spawn and run failures: [frida_ui/static/script.js:697]()
- Kill failures: [frida_ui/static/script.js:747]()
- Remote device connection failures: [frida_ui/static/script.js:166]()

**Console Logging:**
Used for non-critical errors that should be recorded but not interrupt workflow:

```javascript
catch (e) {
    logConsole('Error', e.message);
}
```

Examples:
- Script loading errors: [frida_ui/static/script.js:779]()
- CodeShare loading errors: [frida_ui/static/script.js:1067]()

### Error Recovery Patterns

**Automatic Retry:**
The polling mechanism tolerates transient errors:

[frida_ui/static/script.js:848-866]()

If message fetching fails, the loop performs a secondary liveness check to distinguish between temporary network issues and session termination.

**State Cleanup:**
On attach failures, the frontend clears invalid state:

[frida_ui/static/script.js:617-630]()
```javascript
selectedApp.pid = null;
els.sessionPid.textContent = 'Not Running';
const appSession = appSessions[selectedApp.identifier];
if (appSession) {
    appSession.sessionId = null;
    appSession.scriptIds = [];
    if (appSession.pollInterval) {
        clearTimeout(appSession.pollInterval);
        appSession.pollInterval = null;
    }
}
updateSessionUI();
loadApps();
```

**Sources:** [frida_ui/static/script.js:617-630](), [frida_ui/static/script.js:848-866]()

---

## Request/Response Type Summary

| Endpoint | Method | Request Type | Response Type |
|----------|--------|--------------|---------------|
| `/api/devices` | GET | None | `Device[]` |
| `/api/devices/remote` | POST | `{ host, port }` | `Device` |
| `/api/devices/remote/:id` | DELETE | None | `{ ok: boolean }` |
| `/api/devices/:id/apps` | GET | None | `Application[]` |
| `/api/attach` | POST | `{ device_id, target }` | `{ session_id, pid }` |
| `/api/spawn` | POST | `{ device_id, identifier }` | `{ session_id, pid }` |
| `/api/spawn_and_run` | POST | `{ device_id, identifier, script, codeshare_uris }` | `{ session_id, pid, script_id }` |
| `/api/detach` | POST | `{ session_id }` | `{ ok: boolean }` |
| `/api/kill` | POST | `{ device_id, pid }` | `{ ok: boolean }` |
| `/api/script` | POST | `{ session_id, script }` | `{ script_id }` |
| `/api/codeshare/load` | POST | `{ session_id, uri }` | `{ script_id }` |
| `/api/session/:id/alive` | GET | None | `{ alive: boolean }` |
| `/api/scripts/:id/messages` | GET | Query: `clear=true` | `Message[]` |

**Sources:** [frida_ui/static/script.js:62-77](), [frida_ui/server.py:1-259]()

---

## Loading State Management

Button loading states provide visual feedback during API operations. This is handled by the `setLoading` helper function:

[frida_ui/static/script.js:562-587]()

**Usage Pattern:**
```javascript
const btn = els.attachBtn;
setLoading(btn, true, 'Attaching...');
try {
    const res = await apiCall(API.ATTACH, 'POST', { ... });
    // Handle response
} catch (e) {
    alert(e.message);
} finally {
    setLoading(btn, false);
}
```

**Loading States:**

| Loading Text | Behavior | Usage |
|--------------|----------|-------|
| `'Attaching...'` | Shows text + spinner | Attach button |
| `'Spawning...'` | Shows text + spinner | Spawn button |
| `'Running...'` | Shows text + spinner | Run Script button |
| `'Killing...'` | Shows text + spinner | Kill button |
| `'Detaching...'` | Shows text + spinner | Detach button |
| `'Connecting...'` | Shows text + spinner | Connect Remote button |
| `'Disconnecting...'` | Shows text + spinner | Disconnect Remote button |
| `null` | Shows spinner only | Refresh Devices/Apps buttons |

The spinner-only mode (`loadingText === null`) is used for refresh operations where the button already has an icon and text replacement would be jarring.

**Sources:** [frida_ui/static/script.js:562-587]()

---

# Page: Visual Design System

# Visual Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/static/index.html](frida_ui/static/index.html)
- [frida_ui/static/styles.css](frida_ui/static/styles.css)

</details>



This document describes the visual design implementation in `frida_ui/static/styles.css`, including the CSS custom properties system, dark theme color palette, responsive flexbox layout, resizable panel mechanics, focus modes, and interactive component states.

For information about the HTML structure that these styles apply to, see [UI Structure and Components](#3.1). For details on how the UI state is managed in JavaScript, see [Application State Management](#3.2).

## CSS Custom Properties Foundation

The visual design system is built on CSS custom properties (CSS variables) defined at the `:root` level, enabling consistent theming throughout the application. These variables are organized into semantic categories that establish the design tokens for the entire interface.

```mermaid
graph TB
    subgraph "CSS Custom Properties [:root]"
        BaseColors["Base Backgrounds<br/>--bg-color: #0d0d0d<br/>--sidebar-bg: #161616<br/>--header-bg: #1e1e1e<br/>--panel-bg: #161616"]
        TextColors["Text Colors<br/>--text-color: #e0e0e0<br/>--text-bright: #ffffff<br/>--text-muted: #aaaaaa<br/>--text-dim: #888888"]
        AccentColors["Accents & Status<br/>--accent-color: #59bcff<br/>--success-color: #50fa7b<br/>--warning-color: #ffb86c<br/>--danger-color: #ff6060"]
        Borders["Borders & Separators<br/>--border-color: #333333<br/>--separator-color: #222222<br/>--item-border: #222222"]
        Inputs["Inputs & Controls<br/>--input-bg: #252525<br/>--btn-bg: #333333<br/>--btn-hover: #444444"]
        ListItems["List Items<br/>--item-hover-bg: #2a2a2a<br/>--item-active-bg: #333333<br/>--item-bg: #222222"]
        Scrollbar["Scrollbar<br/>--scrollbar-track: #0d0d0d<br/>--scrollbar-thumb: #333333<br/>--scrollbar-thumb-hover: #444444"]
    end
    
    subgraph "Applied to Components"
        Header["header<br/>background: var(--header-bg)"]
        Sidebar[".sidebar<br/>background: var(--sidebar-bg)"]
        Buttons["button<br/>background: var(--btn-bg)"]
        Console[".console-container<br/>background: var(--bg-color)"]
        AppItems[".app-item.active<br/>background: var(--item-active-bg)"]
    end
    
    BaseColors --> Header
    BaseColors --> Sidebar
    BaseColors --> Console
    TextColors --> Header
    TextColors --> Sidebar
    Inputs --> Buttons
    ListItems --> AppItems
    AccentColors --> Buttons
    Borders --> Header
    Borders --> Sidebar
```

**Sources:** [frida_ui/static/styles.css:1-50]()

### Variable Categories

| Category | Purpose | Example Variables |
|----------|---------|-------------------|
| Base Backgrounds | Primary surfaces | `--bg-color`, `--sidebar-bg`, `--header-bg`, `--panel-bg` |
| Text Colors | Typography hierarchy | `--text-color`, `--text-bright`, `--text-muted`, `--text-dim` |
| Accents & Status | Interactive elements and states | `--accent-color`, `--success-color`, `--warning-color`, `--danger-color` |
| Borders & Separators | Visual boundaries | `--border-color`, `--separator-color`, `--item-border` |
| Inputs & Controls | Form elements | `--input-bg`, `--input-bg-dark`, `--btn-bg`, `--btn-hover` |
| List Items | Selectable items | `--item-hover-bg`, `--item-active-bg`, `--item-bg` |
| Scrollbar | Custom scrollbar styling | `--scrollbar-track`, `--scrollbar-thumb`, `--scrollbar-thumb-hover` |

**Sources:** [frida_ui/static/styles.css:1-50]()

## Dark Theme Color Palette

The interface implements a comprehensive dark theme optimized for low-light usage and reduced eye strain during extended instrumentation sessions. The palette uses deep blacks and grays with high-contrast accents.

### Core Colors

| Color | Hex Value | Usage |
|-------|-----------|-------|
| Primary Background | `#0d0d0d` | Main workspace area (`--bg-color`) |
| Secondary Background | `#161616` | Sidebar and panels (`--sidebar-bg`, `--panel-bg`) |
| Header Background | `#1e1e1e` | Top header bar (`--header-bg`) |
| Tertiary Background | `#222222` | Sub-headers (`--secondary-header-bg`) |

### Text Hierarchy

| Level | Color | Usage |
|-------|-------|-------|
| Bright | `#ffffff` | Primary headings, button labels (`--text-bright`, `--text-inverse`) |
| Normal | `#e0e0e0` | Body text, general content (`--text-color`, `--text-editor`) |
| Muted | `#aaaaaa` | Secondary information (`--text-muted`) |
| Dim | `#888888` | Tertiary information, hints (`--text-dim`) |
| Hint | `rgba(255,255,255,0.35)` | Placeholder text (`--text-hint`) |

### Status Colors

| Status | Color | Usage |
|--------|-------|-------|
| Accent/Primary | `#59bcff` | Primary actions, focus indicators, resizer highlights |
| Accent Hover | `#4fb6ff` | Hover state for accent elements |
| Success | `#50fa7b` | Running process badges |
| Warning | `#ffb86c` | Console output, disconnect button, delete actions |
| Danger | `#ff6060` | Kill button, error messages |
| Danger Hover | `#ff4c4c` | Hover state for danger buttons |

**Sources:** [frida_ui/static/styles.css:1-50]()

## Layout Architecture

The layout uses CSS Flexbox extensively to create a responsive, multi-panel interface with dynamic resizing capabilities. The structure follows a nested flex container pattern.

```mermaid
graph TB
    Body["body<br/>display: flex<br/>flex-direction: column<br/>height: 100vh"]
    
    Header["header<br/>height: 50px<br/>flex-shrink: 0"]
    
    Container[".container<br/>display: flex<br/>flex: 1<br/>overflow: hidden"]
    
    Sidebar[".sidebar<br/>width: 300px<br/>display: flex<br/>flex-direction: column"]
    
    ResizerH[".resizer-h#sidebarResizer<br/>width: 4px<br/>cursor: ew-resize"]
    
    Workspace[".workspace<br/>flex: 1<br/>display: flex<br/>flex-direction: column"]
    
    SessionView[".session-view<br/>display: flex<br/>flex-direction: column<br/>height: 100%"]
    
    EditorContainer[".editor-container<br/>flex: 1<br/>min-height: 100px"]
    
    ResizerV1[".resizer-v#editorResizer<br/>height: 4px<br/>cursor: ns-resize"]
    
    ControlsArea["#controlsArea<br/>flex: 1<br/>min-height: 150px"]
    
    ResizerV2[".resizer-v#consoleResizer<br/>height: 4px<br/>cursor: ns-resize"]
    
    ConsoleContainer[".console-container<br/>flex: 0 0 250px"]
    
    Body --> Header
    Body --> Container
    Container --> Sidebar
    Container --> ResizerH
    Container --> Workspace
    Workspace --> SessionView
    SessionView --> EditorContainer
    SessionView --> ResizerV1
    SessionView --> ControlsArea
    SessionView --> ResizerV2
    SessionView --> ConsoleContainer
```

**Sources:** [frida_ui/static/styles.css:52-60,94-104,169-173,175-183,268-274,287-292,321-329,402-410,637-645](), [frida_ui/static/index.html:12-175]()

### Flexbox Properties by Component

| Component | Flex Properties | Dimensions |
|-----------|----------------|------------|
| `body` | `display: flex`, `flex-direction: column`, `height: 100vh` | Full viewport |
| `header` | `flex-shrink: 0` | Fixed 50px height |
| `.container` | `display: flex`, `flex: 1`, `overflow: hidden` | Fills remaining space |
| `.sidebar` | `display: flex`, `flex-direction: column`, `width: 300px` | Fixed width, vertically stacked |
| `.workspace` | `flex: 1`, `display: flex`, `flex-direction: column` | Expands to fill space |
| `.editor-container` | `flex: 1`, `min-height: 100px` | Flexible height with minimum |
| `#controlsArea` | `flex: 1`, `min-height: 150px` | Flexible with minimum |
| `.console-container` | `flex: 0 0 250px` | Fixed 250px height |

**Sources:** [frida_ui/static/styles.css:52-60,94-104,169-183,268-292,321-329,402-410,637-645]()

## Resizable Panel System

The interface implements drag-to-resize functionality for three areas: sidebar width, editor height, and console height. Resizers are implemented as invisible hit areas that highlight on hover.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Hover: Mouse over .resizer-v/.resizer-h
    Hover --> Idle: Mouse out
    Hover --> Resizing: Mouse down
    Resizing --> Idle: Mouse up
    
    note right of Idle
        background: transparent
    end note
    
    note right of Hover
        background: var(--accent-color)
        transition: 0.2s
    end note
    
    note right of Resizing
        background: var(--accent-color)
        .resizing class added
        document mousemove/mouseup listeners
    end note
```

### Resizer Implementation

**Vertical Resizers** (`.resizer-v`):
- Used for horizontal splits (editor/console boundary)
- Properties: `height: 4px`, `cursor: ns-resize`
- IDs: `#editorResizer`, `#consoleResizer`
- Hover/active state: `background: var(--accent-color)`

**Horizontal Resizers** (`.resizer-h`):
- Used for vertical splits (sidebar boundary)
- Properties: `width: 4px`, `cursor: ew-resize`
- ID: `#sidebarResizer`
- Hover/active state: `background: var(--accent-color)`

**Sources:** [frida_ui/static/styles.css:564-595](), [frida_ui/static/index.html:61,112,153]()

### Resizer Visual States

| State | Selector | Styling |
|-------|----------|---------|
| Default | `.resizer-v`, `.resizer-h` | `background: transparent` |
| Hover | `.resizer-v:hover`, `.resizer-h:hover` | `background: var(--accent-color)` |
| Active | `.resizer-v.resizing`, `.resizer-h.resizing` | `background: var(--accent-color)` |

**Sources:** [frida_ui/static/styles.css:564-595]()

## Component-Specific Styling

### Header Components

The header uses a horizontal flexbox layout with device controls on the left and external links on the right.

| Element | Styles |
|---------|--------|
| `header` | `background: var(--header-bg)`, `padding: 10px 20px`, `height: 50px`, `border-bottom: 1px solid var(--border-color)` |
| `h1` | `font-size: 18px`, `font-weight: 600`, `color: var(--text-inverse)` |
| `.device-controls` | `display: flex`, `gap: 10px` |
| `.header-links` | `margin-left: auto`, `display: flex`, `gap: 10px` |
| `select` | `background: var(--input-bg)`, `min-width: 250px`, `height: 28px` |

**Sources:** [frida_ui/static/styles.css:94-128,602-607](), [frida_ui/static/index.html:13-49]()

### Sidebar Application List

The sidebar implements a searchable, scrollable list with visual feedback for selection and hover states.

| Class | Styles | Purpose |
|-------|--------|---------|
| `.sidebar` | `width: 300px`, `background: var(--sidebar-bg)` | Container |
| `.sidebar-header` | `background: var(--panel-bg)`, `padding: 10px`, `border-bottom: 1px solid var(--border-color)` | Search box container |
| `.search-box` | `flex: 1`, `background: var(--input-bg)`, `height: 28px` | Application search input |
| `.app-list` | `flex: 1`, `overflow-y: auto` | Scrollable list container |
| `.app-item` | `padding: 8px 10px`, `cursor: pointer`, `border-left: 3px solid transparent` | List item |
| `.app-item:hover` | `background: var(--item-hover-bg)` | Hover state |
| `.app-item.active` | `background: var(--item-active-bg)`, `border-left-color: var(--accent-color)` | Selected state |

**Sources:** [frida_ui/static/styles.css:175-249](), [frida_ui/static/index.html:52-60]()

### Button Variants

```mermaid
graph LR
    ButtonBase["button<br/>background: var(--btn-bg)<br/>padding: 5px 10px<br/>min-height: 28px"]
    
    Primary["button.primary<br/>background: var(--accent-color)<br/>color: var(--bg-color)<br/>font-weight: 600"]
    
    Danger["button.danger<br/>background: var(--danger-color)<br/>color: var(--bg-color)<br/>font-weight: 600"]
    
    IconBtn[".icon-btn<br/>font-size: 12px<br/>padding: 5px 10px<br/>min-height: auto"]
    
    Secondary[".btn.secondary<br/>(inherits base styles)"]
    
    ButtonBase --> Primary
    ButtonBase --> Danger
    ButtonBase --> IconBtn
    ButtonBase --> Secondary
```

**Sources:** [frida_ui/static/styles.css:130-168,453-467]()

### Editor and Console

| Component | Key Styles |
|-----------|------------|
| `.editor-container` | `flex: 1`, `padding: 10px`, `min-height: 100px`, `overflow: hidden` |
| `textarea#scriptArea` | `flex: 1`, `background: var(--bg-color)`, `color: var(--text-editor)`, `resize: none` |
| `#scriptEditor` (Monaco) | `flex: 1`, `min-height: 50px`, `border-radius: 3px` |
| `.editor-hint` | `position: absolute`, `top: 50%`, `left: 50%`, `transform: translate(-50%, -50%)`, `color: var(--text-hint)`, `pointer-events: none` |
| `.console-container` | `flex: 0 0 250px`, `border-top: 1px solid var(--border-color)` |
| `.console-output` | `flex: 1 1 auto`, `overflow: auto`, `font: 13px/1 ui-monospace, monospace`, `white-space: pre-wrap` |
| `.log-entry` | `margin-bottom: 4px`, `border-bottom: 1px solid var(--separator-color)` |

**Sources:** [frida_ui/static/styles.css:321-452](), [frida_ui/static/index.html:93-172]()

### CodeShare Queue

| Class | Styles |
|-------|--------|
| `.codeshare-manager` | `flex: 1`, `display: flex`, `flex-direction: column`, `gap: 5px` |
| `#codeshareUri` | `flex: 1`, `background: var(--input-bg-dark)`, `border: 1px solid var(--border-color)` |
| `#codeshareList` | `flex: 1`, `min-height: 40px`, `overflow-y: auto`, `background: var(--panel-bg)` |
| `.codeshare-item` | `display: flex`, `justify-content: space-between`, `background: var(--item-bg)`, `padding: 5px` |

**Sources:** [frida_ui/static/styles.css:647-697](), [frida_ui/static/index.html:116-125]()

## Interactive States

The design system implements multiple interactive states for buttons, inputs, and draggable areas.

```mermaid
stateDiagram-v2
    [*] --> Default
    Default --> Hover: :hover
    Default --> Active: :active / .active
    Default --> Disabled: .hidden / disabled
    Default --> Loading: .btn-loading
    Default --> Dragover: .dragover
    
    Hover --> Default: mouse out
    Active --> Default: deactivate
    Disabled --> Default: show / enable
    Loading --> Default: operation complete
    Dragover --> Default: drag leave / drop
    
    note right of Default
        Standard styling
        Full opacity
    end note
    
    note right of Hover
        opacity: 0.9 (buttons)
        background: var(--item-hover-bg) (items)
        background: var(--btn-hover) (buttons)
    end note
    
    note right of Loading
        opacity: 0.7
        cursor: not-allowed
        spinner animation
    end note
    
    note right of Dragover
        border: 2px dashed var(--accent-color)
        background: var(--accent-faint)
    end note
```

### Button States

| State | Implementation | Styling |
|-------|---------------|---------|
| Default | Base `button` | `background: var(--btn-bg)`, `color: var(--text-inverse)` |
| Hover | `button:hover` | `opacity: 0.9` |
| Primary | `button.primary` | `background: var(--accent-color)`, `font-weight: 600` |
| Danger | `button.danger` | `background: var(--danger-color)` |
| Danger Hover | `button.danger:hover` | `background: var(--danger-hover)` |
| Hidden | `button.hidden` | `display: none !important` |
| Loading | `button.btn-loading` | `opacity: 0.7`, `cursor: not-allowed`, spinner animation |
| Loading (spinner-only) | `button.btn-loading.spinner-only` | `color: transparent`, centered spinner |

**Sources:** [frida_ui/static/styles.css:130-168,522-562]()

### Loading Animation

The `.btn-loading` class adds a rotating spinner using CSS animations:

```
.btn-loading::after {
    content: "";
    width: 10px;
    height: 10px;
    margin-left: 8px;
    border: 2px solid var(--loader-border);
    border-radius: 50%;
    border-top-color: var(--text-bright);
    animation: spin 1s ease-in-out infinite;
}
```

The `.spinner-only` modifier hides the button text and centers the spinner.

**Sources:** [frida_ui/static/styles.css:522-562]()

### Drag and Drop States

Editor and Monaco editor support drag-and-drop file loading with visual feedback:

| Element | State | Styling |
|---------|-------|---------|
| `textarea#scriptArea` | `.dragover` | `border: 2px dashed var(--accent-color)`, `background: var(--accent-faint)` |
| `#scriptEditor` | `.dragover` | `border: 2px dashed var(--accent-color)`, `background: var(--accent-faint)` |
| `.editor-hint` | During dragover | `display: none` |
| `.editor-hint` | With content | `display: none` (via `.editor-container.has-content`) |

**Sources:** [frida_ui/static/styles.css:352-400]()

### List Item States

| Class | Styling | Purpose |
|-------|---------|---------|
| `.app-item` | `border-left: 3px solid transparent` | Default state |
| `.app-item:hover` | `background: var(--item-hover-bg)` | Mouse hover feedback |
| `.app-item.active` | `background: var(--item-active-bg)`, `border-left-color: var(--accent-color)` | Selected application |

**Sources:** [frida_ui/static/styles.css:210-232]()

## Focus Modes

The design system implements two focus modes that hide specific UI sections, controlled by CSS classes on the `body` element.

```mermaid
graph TB
    NormalMode["Normal Mode<br/>(no body class)<br/>All panels visible"]
    
    EditorOnly["Editor-Only Mode<br/>body.editor-only<br/>Hides: sidebar, console,<br/>controls, all resizers"]
    
    ConsoleOnly["Console-Only Mode<br/>body.console-only<br/>Hides: sidebar, editor,<br/>controls, all resizers"]
    
    NormalMode -->|"#toggleEditorBtn click"| EditorOnly
    NormalMode -->|"#toggleConsoleBtn click"| ConsoleOnly
    EditorOnly -->|"#toggleEditorBtn click"| NormalMode
    ConsoleOnly -->|"#toggleConsoleBtn click"| NormalMode
    
    subgraph "Hidden Elements"
        HiddenInEditor["#sidebar<br/>#sidebarResizer<br/>#editorResizer<br/>#consoleContainer<br/>#controlsArea<br/>#consoleResizer"]
        
        HiddenInConsole["#sidebar<br/>#sidebarResizer<br/>#editorContainer<br/>#editorResizer<br/>#controlsArea<br/>#consoleResizer"]
    end
    
    EditorOnly -.hides.-> HiddenInEditor
    ConsoleOnly -.hides.-> HiddenInConsole
```

### Console-Only Mode

Applied via `body.console-only` class. Hides all elements except the console, allowing full-screen console output viewing.

**Hidden Elements:**
- `#sidebar` - Application list sidebar
- `#sidebarResizer` - Sidebar drag handle
- `#editorContainer` - Script editor panel
- `#editorResizer` - Editor-controls boundary resizer
- `#controlsArea` - CodeShare queue and manual controls
- `#consoleResizer` - Controls-console boundary resizer

**Sources:** [frida_ui/static/styles.css:783-791]()

### Editor-Only Mode

Applied via `body.editor-only` class. Hides all elements except the editor, providing distraction-free script editing.

**Hidden Elements:**
- `#sidebar` - Application list sidebar
- `#sidebarResizer` - Sidebar drag handle
- `#editorResizer` - Editor-controls boundary resizer
- `#consoleContainer` - Console output panel
- `#controlsArea` - CodeShare queue and manual controls
- `#consoleResizer` - Controls-console boundary resizer

**Sources:** [frida_ui/static/styles.css:793-801]()

### Implementation Pattern

Both focus modes use the same CSS pattern with `!important` to ensure visibility overrides:

```css
body.console-only #elementId,
body.console-only #otherElement {
    display: none !important;
}
```

This allows JavaScript to toggle focus modes by simply adding/removing the `console-only` or `editor-only` class from the `body` element. The toggle buttons are `#toggleEditorBtn` (labeled "🗖") and `#toggleConsoleBtn` (labeled "🗖").

**Sources:** [frida_ui/static/styles.css:783-801](), [frida_ui/static/index.html:100-101,167-168]()

## Scrollbar Customization

The interface implements custom scrollbar styling for WebKit-based browsers to maintain visual consistency with the dark theme.

| Pseudo-Element | Styling |
|----------------|---------|
| `::-webkit-scrollbar` | `width: 12px`, `height: 12px` |
| `::-webkit-scrollbar-track` | `background: var(--scrollbar-track)` (#0d0d0d) |
| `::-webkit-scrollbar-thumb` | `background: var(--scrollbar-thumb)` (#333333), `border-radius: 6px`, `border: 2px solid var(--bg-color)` |
| `::-webkit-scrollbar-thumb:hover` | `background: var(--scrollbar-thumb-hover)` (#444444) |

For Firefox and other browsers, the standard `scrollbar-width` and `scrollbar-color` properties are applied universally via the `*` selector:

```css
* {
    scrollbar-width: thin;
    scrollbar-color: var(--scrollbar-thumb) var(--scrollbar-track);
}
```

**Sources:** [frida_ui/static/styles.css:68-92]()

## Badge System

Badges provide visual indicators for status and metadata.

| Badge Type | Implementation | Styling |
|------------|---------------|---------|
| Default | `.badge` | `font-size: 10px`, `padding: 1px 5px`, `background: var(--input-bg)`, `border: 1px solid var(--border-color)` |
| Running Process | `.badge.running` | `background: var(--success-color)`, `color: var(--bg-color)`, `border: 0` |
| Session PID | `#sessionPid.badge` | Displays "PID: X" for active sessions |

Badges appear in:
- Application list items (running process indicator)
- Session header (PID display)
- Editor header (loaded filename display)

**Sources:** [frida_ui/static/styles.css:251-266](), [frida_ui/static/index.html:76,96]()

## Remote Device Form

The remote device connection form uses a collapsible design that appears inline in the header.

| Class | Visibility | Styling |
|-------|-----------|---------|
| `.remote-form` | `display: none` (default) | Inline form container |
| `.remote-form.show` | `display: flex` | Visible state with flex layout |
| `.remote-form input[type="text"]` | Always | `width: 140px` (host input) |
| `.remote-form input[type="number"]` | Always | `width: 70px` (port input) |

The form toggles visibility when `#toggleRemoteBtn` is clicked, and is controlled by adding/removing the `.show` class.

**Sources:** [frida_ui/static/styles.css:485-520](), [frida_ui/static/index.html:28-37]()

## Utility Classes

| Class | Purpose | Implementation |
|-------|---------|---------------|
| `.hidden` | Hide element | `display: none !important` |
| `.status-msg` | Status message styling | `padding: 10px`, `color: var(--text-muted)`, `text-align: center` |
| `.error-msg` | Error message styling | `padding: 10px`, `color: var(--danger-color)` |
| `.secondary` | Secondary button variant | Inherits base button styles (no background override) |

**Sources:** [frida_ui/static/styles.css:469-483]()

## Device Info Panel

The empty state displays device information in a structured panel when no application is selected.

| Class | Styling |
|-------|---------|
| `.device-info-panel` | `max-width: 600px`, `padding: 20px`, `background: var(--sidebar-bg)`, `border-radius: 8px` |
| `.device-info-header` | `display: flex`, `justify-content: space-between`, `border-bottom: 1px solid var(--border-color)` |
| `.device-info-title` | `font-size: 18px`, `font-weight: 600`, `color: var(--text-bright)` |
| `.device-info-table` | `width: 100%`, `border-collapse: collapse`, `font-size: 13px` |
| `.device-info-table td:first-child` | `width: 50%`, `color: var(--text-muted)`, `font-weight: 500` (property names) |
| `.device-info-table td:last-child` | `color: var(--text-color)`, `word-break: break-all` (property values) |

**Sources:** [frida_ui/static/styles.css:723-782](), [frida_ui/static/index.html:64-67]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/codeshare.py](frida_ui/modules/codeshare.py)
- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)

</details>



## Purpose and Scope

This document describes the backend architecture of frida-ui, which provides a REST API layer over the Frida Python library. The backend implements a three-layer design that separates HTTP request handling, Frida operations, and external script fetching into distinct modules. 

For information about the REST API endpoints and their request/response formats, see [REST API Server](#4.1). For details on session lifecycle and script execution flows, see [Core Workflows](#5). For frontend-backend communication patterns, see [API Communication Layer](#3.3).

## Architectural Overview

The backend follows a layered architecture where each module has a single, well-defined responsibility:

| Module | File | Primary Responsibility |
|--------|------|------------------------|
| REST API Layer | `frida_ui/server.py` | Expose HTTP endpoints, validate requests, delegate to FridaManager |
| Frida Abstraction Layer | `frida_ui/modules/frida_manager.py` | Manage devices, sessions, scripts; provide thread-safe state tracking |
| External Integration Layer | `frida_ui/modules/codeshare.py` | Fetch community scripts from codeshare.frida.re |

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "FastAPI Application Layer"
        App["FastAPI app<br/>(server.py)"]
        StaticMount["/static mount<br/>StaticFiles"]
        IndexRoute["GET /<br/>index()"]
        
        subgraph "Device Management Endpoints"
            GetDevices["GET /api/devices<br/>devices()"]
            AddRemote["POST /api/devices/remote<br/>add_remote_device()"]
            RemoveRemote["DELETE /api/devices/remote/:id<br/>remove_remote_device()"]
            GetApps["GET /api/devices/:id/apps<br/>apps()"]
            GetProcs["GET /api/devices/:id/processes<br/>processes()"]
        end
        
        subgraph "Session Management Endpoints"
            PostAttach["POST /api/attach<br/>attach()"]
            PostSpawn["POST /api/spawn<br/>spawn()"]
            PostSpawnRun["POST /api/spawn_and_run<br/>spawn_and_run()"]
            GetAlive["GET /api/session/:id/alive<br/>session_alive()"]
            PostDetach["POST /api/detach<br/>detach()"]
            PostKill["POST /api/kill<br/>kill()"]
        end
        
        subgraph "Script Management Endpoints"
            PostScript["POST /api/script<br/>create_script()"]
            PostCodeshare["POST /api/codeshare/load<br/>load_codeshare()"]
            GetMessages["GET /api/scripts/:id/messages<br/>script_messages()"]
        end
    end
    
    subgraph "Frida Abstraction Layer"
        FridaMgr["FridaManager instance<br/>(frida_mgr)"]
        
        subgraph "FridaManager State"
            Sessions["sessions: Dict[str, Any]<br/>{session_id: {device, session, pid}}"]
            Scripts["scripts: Dict[str, Any]<br/>{script_id: {session_id, script}}"]
            MsgQueues["message_queues: Dict[str, List]<br/>{script_id: [messages]}"]
            RemoteDevs["remote_devices: Dict[str, Any]<br/>{device_id: {host, port, device}}"]
            Lock["lock: threading.Lock<br/>(thread safety)"]
        end
        
        subgraph "FridaManager Methods"
            DevMethods["add_remote_device()<br/>remove_remote_device()<br/>list_devices()<br/>get_device_by_id()"]
            AppMethods["list_applications()<br/>list_processes()"]
            SessMethods["attach()<br/>spawn_and_attach()<br/>spawn_and_run()<br/>spawn_and_run_with_payload()<br/>detach()<br/>is_session_alive()"]
            ScriptMethods["create_script()<br/>list_script_messages()"]
            ProcMethods["kill_process()"]
        end
    end
    
    subgraph "External Integration"
        CodeShare["fetch_codeshare_script()<br/>(codeshare.py)"]
        CSService["codeshare.frida.re<br/>API"]
    end
    
    subgraph "Frida Library"
        FridaLib["frida Python package<br/>- get_device_manager()<br/>- enumerate_devices()<br/>- Device.attach()<br/>- Device.spawn()"]
    end
    
    GetDevices --> FridaMgr
    AddRemote --> FridaMgr
    RemoveRemote --> FridaMgr
    GetApps --> FridaMgr
    GetProcs --> FridaMgr
    
    PostAttach --> FridaMgr
    PostSpawn --> FridaMgr
    PostSpawnRun --> FridaMgr
    PostSpawnRun --> CodeShare
    GetAlive --> FridaMgr
    PostDetach --> FridaMgr
    PostKill --> FridaMgr
    
    PostScript --> FridaMgr
    PostCodeshare --> FridaMgr
    PostCodeshare --> CodeShare
    GetMessages --> FridaMgr
    
    FridaMgr --> Sessions
    FridaMgr --> Scripts
    FridaMgr --> MsgQueues
    FridaMgr --> RemoteDevs
    FridaMgr --> Lock
    
    DevMethods --> FridaLib
    AppMethods --> FridaLib
    SessMethods --> FridaLib
    ScriptMethods --> FridaLib
    ProcMethods --> FridaLib
    
    CodeShare --> CSService
```

**Sources:** [frida_ui/server.py:1-259](), [frida_ui/modules/frida_manager.py:1-432](), [frida_ui/modules/codeshare.py:1-54]()

The architecture maintains strict separation of concerns:
- **server.py** handles HTTP routing, request validation with Pydantic models, and error translation to HTTP status codes
- **frida_manager.py** encapsulates all Frida library interactions and maintains thread-safe state
- **codeshare.py** isolates external HTTP requests to the CodeShare service

## REST API Layer (server.py)

The `server.py` module creates a FastAPI application and exposes 15 REST endpoints organized into three functional groups. A single `FridaManager` instance (`frida_mgr`) is created at module initialization and shared across all requests.

### FastAPI Application Initialization

```mermaid
graph TB
    ServerPy["server.py module"]
    AppInit["app = FastAPI(title='frida-ui')"]
    StaticMount["app.mount('/static', StaticFiles)"]
    FridaMgrInit["frida_mgr = FridaManager()"]
    
    ServerPy --> AppInit
    ServerPy --> StaticMount
    ServerPy --> FridaMgrInit
    
    StaticMount --> StaticDir["STATIC_DIR<br/>os.path.join(__file__, 'static')"]
    
    FridaMgrInit -.-> InitCheck{"Initialization<br/>successful?"}
    InitCheck -->|No| Exit["exit('Fatal error')"]
    InitCheck -->|Yes| Ready["Server ready<br/>frida_mgr available"]
```

**Sources:** [frida_ui/server.py:16-28]()

The module performs critical initialization checks at [frida_ui/server.py:24-28](). If `FridaManager` construction fails (e.g., Frida library not installed), the server exits immediately rather than starting without Frida capabilities.

### Endpoint Organization and Pydantic Models

The REST API uses Pydantic `BaseModel` classes for request validation. Each endpoint function receives a typed request object and returns a dictionary that FastAPI automatically serializes to JSON:

| Endpoint Group | Endpoints | Request Models | Purpose |
|----------------|-----------|----------------|---------|
| Device Management | `GET /api/devices`<br/>`POST /api/devices/remote`<br/>`DELETE /api/devices/remote/:id`<br/>`GET /api/devices/:id/apps`<br/>`GET /api/devices/:id/processes` | `AddRemoteDeviceRequest` | Enumerate devices, add/remove remote connections, list applications/processes |
| Session Lifecycle | `POST /api/attach`<br/>`POST /api/spawn`<br/>`POST /api/spawn_and_run`<br/>`GET /api/session/:id/alive`<br/>`POST /api/detach` | `AttachRequest`<br/>`SpawnRequest`<br/>`SpawnAndRunRequest`<br/>`DetachRequest` | Create sessions by attaching or spawning, check liveness, terminate sessions |
| Script Management | `POST /api/script`<br/>`POST /api/codeshare/load`<br/>`GET /api/scripts/:id/messages` | `ScriptRequest`<br/>`CodeShareRequest` | Inject scripts, load from CodeShare, retrieve messages |
| Process Control | `POST /api/kill` | `KillRequest` | Terminate processes on devices |

**Sources:** [frida_ui/server.py:36-223]()

### Request Validation Example

The Pydantic models provide automatic validation and documentation:

```mermaid
graph LR
    Client["Client Request"]
    FastAPI["FastAPI Framework"]
    PydanticModel["SpawnAndRunRequest<br/>- device_id: str<br/>- identifier: str<br/>- script: str<br/>- codeshare_uris: List[str]"]
    Validation{"Valid?"}
    Handler["spawn_and_run()<br/>endpoint handler"]
    Error422["HTTP 422<br/>Validation Error"]
    
    Client --> FastAPI
    FastAPI --> PydanticModel
    PydanticModel --> Validation
    Validation -->|Yes| Handler
    Validation -->|No| Error422
```

**Sources:** [frida_ui/server.py:110-115](), [frida_ui/server.py:117-144]()

### Error Handling Pattern

All endpoints follow a consistent error handling pattern where `FridaError` exceptions from `frida_manager.py` are caught and translated to HTTP 400 responses:

**Sources:** [frida_ui/server.py:86-92](), [frida_ui/server.py:100-107](), [frida_ui/server.py:162-168]()

The custom `FridaError` exception class defined at [frida_ui/modules/frida_manager.py:12-13]() enables clean separation between Frida-related errors and HTTP error responses.

### Static File Serving

The root path `GET /` at [frida_ui/server.py:31-33]() returns the `index.html` file, while the `/static` mount at [frida_ui/server.py:21]() serves CSS, JavaScript, and other assets. The `STATIC_DIR` path is resolved relative to the `server.py` module location at [frida_ui/server.py:18]().

## Frida Abstraction Layer (frida_manager.py)

The `FridaManager` class provides a thread-safe abstraction over the Frida Python API. It maintains all session state and ensures concurrent API requests can safely access shared data structures.

### FridaManager Class Structure

```mermaid
classDiagram
    class FridaManager {
        +str version
        +Dict sessions
        +Dict scripts
        +Dict message_queues
        +Dict remote_devices
        +Lock lock
        
        +add_remote_device(host, port) dict
        +remove_remote_device(device_id) bool
        +list_devices() List
        +get_device_by_id(device_id) Device
        +list_processes(device_id) List
        +list_applications(device_id) List
        +attach(device_id, target) Tuple
        +spawn_and_attach(device_id, identifier) Tuple
        +spawn_and_run(device_id, identifier, script_source) Tuple
        +spawn_and_run_with_payload(device_id, identifier, final_script) Tuple
        +detach(session_id) bool
        +kill_process(device_id, pid) bool
        +create_script(session_id, script_source) str
        +list_script_messages(script_id, clear) List
        +is_session_alive(session_id) bool
    }
    
    class FridaError {
        <<exception>>
    }
    
    FridaManager ..> FridaError : raises
```

**Sources:** [frida_ui/modules/frida_manager.py:16-432]()

### State Tracking Dictionaries

The `FridaManager.__init__()` method at [frida_ui/modules/frida_manager.py:19-25]() initializes four dictionaries for state tracking:

| Dictionary | Key | Value | Purpose |
|------------|-----|-------|---------|
| `sessions` | `session_id` (UUID) | `{"device": device_id, "session": Session, "pid": int}` | Track active Frida sessions by unique identifier |
| `scripts` | `script_id` (UUID) | `{"session_id": str, "script": Script}` | Map script IDs to their session and Script object |
| `message_queues` | `script_id` (UUID) | `[{"message": dict, "data": bytes}, ...]` | Queue messages from injected scripts |
| `remote_devices` | `device_id` (str) | `{"id": str, "name": str, "host": str, "port": int, ...}` | Track manually-added remote devices for disconnect capability |

**Sources:** [frida_ui/modules/frida_manager.py:19-25]()

### Thread Safety Mechanism

A `threading.Lock` instance at [frida_ui/modules/frida_manager.py:25]() protects shared state from concurrent modifications. Critical sections use context managers:

**Lock usage patterns:**
- Reading/writing `remote_devices`: [frida_ui/modules/frida_manager.py:52-53](), [frida_ui/modules/frida_manager.py:60-80]()
- Querying `sessions` for device filtering: [frida_ui/modules/frida_manager.py:87-90]()
- Detaching sessions: [frida_ui/modules/frida_manager.py:329-330]()
- Appending to `message_queues`: [frida_ui/modules/frida_manager.py:397-398]()
- Reading/clearing message queues: [frida_ui/modules/frida_manager.py:407-410]()

**Sources:** [frida_ui/modules/frida_manager.py:25](), [frida_ui/modules/frida_manager.py:52-53](), [frida_ui/modules/frida_manager.py:329-330](), [frida_ui/modules/frida_manager.py:397-398](), [frida_ui/modules/frida_manager.py:407-410]()

### Device Management Operations

The device management methods interact with `frida.get_device_manager()` and `frida.enumerate_devices()`:

**Remote device management flow:**
```mermaid
sequenceDiagram
    participant Client
    participant FridaMgr as "FridaManager"
    participant DevMgr as "frida.get_device_manager()"
    participant Device as "Frida Device"
    
    Client->>FridaMgr: add_remote_device(host, port)
    FridaMgr->>DevMgr: add_remote_device(address)
    DevMgr-->>FridaMgr: Device object
    FridaMgr->>Device: query_system_parameters()
    Device-->>FridaMgr: params or exception
    alt Connection successful
        FridaMgr->>FridaMgr: Store in remote_devices dict
        FridaMgr-->>Client: device_info dict
    else Connection failed
        FridaMgr->>DevMgr: remove_remote_device(address)
        FridaMgr-->>Client: FridaError exception
    end
```

**Sources:** [frida_ui/modules/frida_manager.py:27-56]()

The `list_devices()` method at [frida_ui/modules/frida_manager.py:83-123]() implements custom sorting logic that prioritizes devices with active sessions and orders by type (remote, USB, other).

### Session Lifecycle Methods

Three methods create sessions with different initialization strategies:

| Method | Signature | Behavior | Return Value |
|--------|-----------|----------|--------------|
| `attach()` | `attach(device_id, target)` | Attach to existing process by PID or name | `(session_id, pid)` |
| `spawn_and_attach()` | `spawn_and_attach(device_id, identifier)` | Spawn app, attach, then resume immediately | `(session_id, pid)` |
| `spawn_and_run()` | `spawn_and_run(device_id, identifier, script_source)` | Spawn app, attach, load script, then resume | `(session_id, pid, script_id)` |
| `spawn_and_run_with_payload()` | `spawn_and_run_with_payload(device_id, identifier, final_script)` | Like `spawn_and_run()` but accepts pre-assembled script | `(session_id, pid, script_id)` |

**Sources:** [frida_ui/modules/frida_manager.py:199-225](), [frida_ui/modules/frida_manager.py:227-256](), [frida_ui/modules/frida_manager.py:258-288](), [frida_ui/modules/frida_manager.py:290-319]()

The distinction between `spawn_and_run()` and `spawn_and_run_with_payload()` exists to support CodeShare integration. The `/api/spawn_and_run` endpoint at [frida_ui/server.py:117-144]() fetches CodeShare scripts and concatenates them with the user script before calling `spawn_and_run_with_payload()`.

### Script Creation and Console Forwarding

The `create_script()` method at [frida_ui/modules/frida_manager.py:359-403]() wraps user scripts with console forwarding logic:

**Console forwarding mechanism:**
```mermaid
graph TB
    UserScript["User-provided<br/>JavaScript"]
    Forwarder["Console Forwarder<br/>(lines 371-388)"]
    WrappedScript["wrapped_source =<br/>forwarder + user_script"]
    CreateScript["session.create_script()"]
    ScriptLoad["script.load()"]
    OnMessage["script.on('message', on_message)"]
    
    UserScript --> Forwarder
    Forwarder --> WrappedScript
    WrappedScript --> CreateScript
    CreateScript --> ScriptLoad
    CreateScript --> OnMessage
    
    OnMessage --> MsgCallback["on_message callback<br/>(lines 394-398)"]
    MsgCallback --> Queue["Append to<br/>message_queues[script_id]"]
```

**Sources:** [frida_ui/modules/frida_manager.py:359-403]()

The console forwarder defined at [frida_ui/modules/frida_manager.py:371-388]() replaces `console.log`, `console.error`, `console.warn`, and `console.info` with functions that serialize arguments and send them via Frida's `send()` mechanism. The wrapper uses a `safe_serialize()` helper to handle objects that cannot be stringified. Importantly, it does **not** call the original console methods, preventing output from appearing in the target process's stdout.

The `on_message` callback at [frida_ui/modules/frida_manager.py:394-398]() appends received messages to the `message_queues` dictionary under lock protection. Messages are retrieved via the `list_script_messages()` method at [frida_ui/modules/frida_manager.py:405-411]().

### Session Liveness Checking

The `is_session_alive()` method at [frida_ui/modules/frida_manager.py:413-431]() determines whether a session's target process still exists by enumerating device processes and searching for the tracked PID. The frontend polls `GET /api/session/:id/alive` every second to detect process termination.

**Sources:** [frida_ui/modules/frida_manager.py:413-431](), [frida_ui/server.py:147-154]()

### Process Termination and Cleanup

The `kill_process()` method at [frida_ui/modules/frida_manager.py:333-357]() calls `device.kill(pid)` and performs comprehensive cleanup:

1. Terminate the process via `device.kill(pid)` at [frida_ui/modules/frida_manager.py:338]()
2. Handle `frida.ProcessNotFoundError` as success at [frida_ui/modules/frida_manager.py:339-340]()
3. Iterate through all sessions to find matching device/PID at [frida_ui/modules/frida_manager.py:347-348]()
4. Detach sessions and remove from tracking at [frida_ui/modules/frida_manager.py:349-355]()

**Sources:** [frida_ui/modules/frida_manager.py:333-357]()

## External Integration Layer (codeshare.py)

The `codeshare.py` module provides a single function `fetch_codeshare_script()` that retrieves JavaScript source code from the Frida CodeShare community repository.

### URI Parsing and Normalization

The function accepts multiple URI formats and normalizes them to owner/slug format:

| Input Format | Example | Normalization |
|--------------|---------|---------------|
| Owner/slug | `frida/universal-android-ssl-pinning-bypass-with-frida` | Used as-is |
| Full URL | `https://codeshare.frida.re/@frida/universal-android-ssl-pinning-bypass-with-frida/` | Extract owner/slug, remove `@` prefix |
| URL with trailing slash | `https://codeshare.frida.re/@owner/slug/` | Strip slashes and `@` |

**Sources:** [frida_ui/modules/codeshare.py:18-35]()

The normalization logic at [frida_ui/modules/codeshare.py:24-30]() handles the `@` prefix that appears in CodeShare URLs and removes trailing slashes. Validation ensures at least two path components (owner and slug) exist at [frida_ui/modules/codeshare.py:33-35]().

### HTTP Request Implementation

The function constructs the API URL `https://codeshare.frida.re/api/project/{uri}/` and makes a request with proper headers:

```mermaid
graph LR
    Input["URI input"]
    Normalize["Normalize to<br/>owner/slug"]
    Construct["Construct API URL<br/>/api/project/{uri}/"]
    Request["urllib.request.urlopen<br/>User-Agent: frida-ui/version"]
    Response["JSON response"]
    Extract["Extract 'source' field"]
    Return["Return script source"]
    
    Input --> Normalize
    Normalize --> Construct
    Construct --> Request
    Request --> Response
    Response --> Extract
    Extract --> Return
    
    Request -.->|HTTPError/URLError| ErrorHandler["Raise RuntimeError"]
```

**Sources:** [frida_ui/modules/codeshare.py:38-53]()

The implementation at [frida_ui/modules/codeshare.py:40-46]() uses `urllib.request` with a custom `User-Agent` header that includes the frida-ui version from [frida_ui/modules/codeshare.py:6](). The timeout is set to 5 seconds at [frida_ui/modules/codeshare.py:42]().

Error handling at [frida_ui/modules/codeshare.py:50-53]() catches `HTTPError`, `URLError`, and generic exceptions, wrapping them in `RuntimeError` with descriptive messages. These exceptions propagate to the calling endpoint (`POST /api/spawn_and_run` or `POST /api/codeshare/load`) where they are translated to HTTP 400 or 500 responses.

## Request Flow Patterns

### Complete Spawn & Run Request Flow

The most complex workflow involves spawning an application with multiple scripts from the CodeShare queue:

```mermaid
sequenceDiagram
    participant Frontend as "Frontend<br/>(script.js)"
    participant Server as "server.py<br/>/api/spawn_and_run"
    participant CodeShare as "codeshare.py<br/>fetch_codeshare_script()"
    participant FridaMgr as "frida_manager.py<br/>spawn_and_run_with_payload()"
    participant Frida as "Frida Library"
    
    Frontend->>Server: POST {device_id, identifier,<br/>script, codeshare_uris[]}
    
    alt codeshare_uris not empty
        loop For each URI
            Server->>CodeShare: fetch_codeshare_script(uri)
            CodeShare->>CodeShare: Normalize URI
            CodeShare->>CodeShare: HTTP GET to CodeShare API
            CodeShare-->>Server: Script source
        end
        Server->>Server: parts.append(each script)
        Server->>Server: parts.append(user script)
        Server->>Server: final_script = "\n\n".join(parts)
    else codeshare_uris empty
        Server->>Server: final_script = req.script
    end
    
    Server->>FridaMgr: spawn_and_run_with_payload(device_id,<br/>identifier, final_script)
    FridaMgr->>Frida: device.spawn(identifier)
    Frida-->>FridaMgr: pid
    FridaMgr->>Frida: device.attach(pid)
    Frida-->>FridaMgr: session
    FridaMgr->>FridaMgr: Generate session_id UUID
    FridaMgr->>FridaMgr: Wrap script with console forwarder
    FridaMgr->>Frida: session.create_script(wrapped_source)
    FridaMgr->>Frida: script.load()
    FridaMgr->>FridaMgr: Register on_message callback
    FridaMgr->>FridaMgr: Store in sessions/scripts/message_queues
    FridaMgr->>Frida: device.resume(pid)
    FridaMgr-->>Server: (session_id, pid, script_id)
    Server-->>Frontend: {session_id, pid, script_id}
```

**Sources:** [frida_ui/server.py:117-144](), [frida_ui/modules/codeshare.py:9-53](), [frida_ui/modules/frida_manager.py:290-319]()

The concatenation logic at [frida_ui/server.py:124-137]() fetches all CodeShare scripts sequentially, validates that each returns source code, appends them to a `parts` list, adds the user script if non-empty, and joins with double newlines. This allows multiple CodeShare scripts to be loaded in a single operation.

### Message Polling and Retrieval Flow

The frontend polls for messages every second to update the console:

```mermaid
sequenceDiagram
    participant Frontend as "Frontend<br/>pollMessages()"
    participant Server as "server.py<br/>/api/scripts/:id/messages"
    participant FridaMgr as "frida_manager.py<br/>list_script_messages()"
    participant MsgQueue as "message_queues<br/>dictionary"
    
    loop Every 1 second
        Frontend->>Server: GET /api/scripts/{script_id}/messages?clear=true
        Server->>FridaMgr: list_script_messages(script_id, clear=True)
        FridaMgr->>MsgQueue: Read with lock
        FridaMgr->>FridaMgr: Copy messages to list
        alt clear=True
            FridaMgr->>MsgQueue: Empty the queue
        end
        FridaMgr-->>Server: messages[]
        Server-->>Frontend: messages[]
        Frontend->>Frontend: Display in console
    end
    
    Note over MsgQueue: Messages appended by<br/>on_message callback<br/>(async, separate thread)
```

**Sources:** [frida_ui/modules/frida_manager.py:405-411](), [frida_ui/server.py:191-194]()

The `clear` parameter at [frida_ui/modules/frida_manager.py:409-410]() is critical for preventing memory leaks. The frontend always passes `clear=true` to empty the queue after retrieval. The lock at [frida_ui/modules/frida_manager.py:407]() ensures thread safety since the `on_message` callback appends to the same dictionary from a different thread.

### Device Addition and Verification Flow

Adding a remote device involves connection verification before tracking:

```mermaid
sequenceDiagram
    participant Frontend
    participant Server as "server.py<br/>/api/devices/remote"
    participant FridaMgr as "frida_manager.py<br/>add_remote_device()"
    participant DevMgr as "frida.get_device_manager()"
    participant Device as "Remote Device"
    
    Frontend->>Server: POST {host, port}
    Server->>FridaMgr: add_remote_device(host, port)
    FridaMgr->>FridaMgr: address = f"{host}:{port}"
    FridaMgr->>DevMgr: add_remote_device(address)
    DevMgr-->>FridaMgr: device
    
    FridaMgr->>Device: query_system_parameters()
    
    alt Connection successful
        Device-->>FridaMgr: parameters dict
        FridaMgr->>FridaMgr: Store in remote_devices[device.id]
        FridaMgr-->>Server: device_info dict
        Server-->>Frontend: 200 OK with device_info
    else Connection failed
        Device-->>FridaMgr: Exception
        FridaMgr->>DevMgr: remove_remote_device(address)
        FridaMgr-->>Server: FridaError
        Server-->>Frontend: 400 Bad Request
    end
```

**Sources:** [frida_ui/modules/frida_manager.py:27-56](), [frida_ui/server.py:46-53]()

The verification step at [frida_ui/modules/frida_manager.py:38-42]() calls `query_system_parameters()` immediately after adding the device. If this fails, the device is removed from the device manager before raising an exception, preventing invalid devices from appearing in the device list.

## Summary

The backend architecture achieves clean separation of concerns through three focused modules:

- **server.py**: Thin REST API layer with 15 endpoints, Pydantic validation, and consistent error handling
- **frida_manager.py**: Thread-safe Frida abstraction with session/script/message tracking, console forwarding, and lifecycle management
- **codeshare.py**: Isolated external integration for community script fetching

The singleton `FridaManager` instance maintains all state using dictionaries protected by a `threading.Lock`, enabling concurrent API requests and asynchronous Frida callbacks. The design allows the frontend to remain stateless while the backend coordinates between multiple sessions, scripts, and devices through UUID-based identifiers.

---

# Page: REST API Server

# REST API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)

</details>



## Purpose and Scope

This document describes the FastAPI-based REST API server implemented in [frida_ui/server.py](). The server acts as a thin HTTP translation layer between the browser-based frontend and the Frida instrumentation backend. It exposes endpoints for device management, application discovery, session lifecycle operations, script injection, and process control.

For details on how the frontend communicates with these endpoints, see [API Communication Layer](#3.3). For the Frida abstraction layer that these endpoints delegate to, see [Frida Manager](#4.2). For CodeShare script fetching logic, see [CodeShare Integration](#4.3).

---

## Application Initialization

The FastAPI application is initialized at module level with a global `FridaManager` instance that persists for the lifetime of the server process.

**Initialization Sequence:**

```mermaid
graph TB
    ModuleLoad["Module Load<br/>frida_ui/server.py"]
    CreateApp["FastAPI() instantiation<br/>app = FastAPI(title='frida-ui')"]
    StaticMount["Mount static files<br/>/static → STATIC_DIR"]
    InitManager["FridaManager() initialization<br/>frida_mgr = FridaManager()"]
    CheckFrida["Check Frida availability"]
    
    ModuleLoad --> CreateApp
    CreateApp --> StaticMount
    StaticMount --> InitManager
    InitManager --> CheckFrida
    CheckFrida -->|Success| Ready["Server Ready"]
    CheckFrida -->|Failure| Exit["exit() with error"]
    
    style InitManager fill:#f9f9f9
    style Ready fill:#f9f9f9
```

**Sources:** [frida_ui/server.py:16-28]()

The application performs critical initialization at import time:

| Component | Line Range | Purpose |
|-----------|------------|---------|
| `app` | [16]() | FastAPI application instance with title "frida-ui" |
| `STATIC_DIR` | [18]() | Path to static assets (HTML, CSS, JS) resolved relative to module |
| Static mount | [21]() | Serves frontend files from `/static/*` |
| `frida_mgr` | [23-28]() | Global `FridaManager` singleton; exits if initialization fails |

If `FridaManager` initialization fails (e.g., Frida library not installed), the server aborts startup with [exit()]() to prevent running without instrumentation capabilities.

**Sources:** [frida_ui/server.py:16-28]()

---

## Endpoint Organization

The REST API is organized into five functional groups, each handling a specific aspect of Frida operations:

```mermaid
graph LR
    subgraph "Device Management"
        GetDevices["/api/devices<br/>GET"]
        AddRemote["/api/devices/remote<br/>POST"]
        RemoveRemote["/api/devices/remote/:id<br/>DELETE"]
    end
    
    subgraph "Application Discovery"
        GetApps["/api/devices/:id/apps<br/>GET"]
        GetProcs["/api/devices/:id/processes<br/>GET"]
    end
    
    subgraph "Session Lifecycle"
        Attach["/api/attach<br/>POST"]
        Spawn["/api/spawn<br/>POST"]
        SpawnRun["/api/spawn_and_run<br/>POST"]
        CheckAlive["/api/session/:id/alive<br/>GET"]
        Detach["/api/detach<br/>POST"]
    end
    
    subgraph "Script Management"
        CreateScript["/api/script<br/>POST"]
        LoadCodeShare["/api/codeshare/load<br/>POST"]
        GetMessages["/api/scripts/:id/messages<br/>GET"]
    end
    
    subgraph "Process Control"
        Kill["/api/kill<br/>POST"]
    end
```

**Sources:** [frida_ui/server.py:36-223]()

---

## Device Management Endpoints

These endpoints manage the list of available Frida devices, including adding/removing remote devices.

### GET /api/devices

Lists all available Frida devices (USB, local, remote).

```mermaid
sequenceDiagram
    participant Client
    participant Server as "devices()"
    participant Manager as "frida_mgr"
    participant Frida as "frida.enumerate_devices()"
    
    Client->>Server: "GET /api/devices"
    Server->>Manager: "list_devices()"
    Manager->>Frida: "enumerate_devices()"
    Frida-->>Manager: "Device objects"
    Manager-->>Server: "Device list with metadata"
    Server-->>Client: "JSON array"
```

**Implementation:** [frida_ui/server.py:36-38]()

```python
@app.get("/api/devices")
def devices():
    return frida_mgr.list_devices()
```

**Response Format:** Array of device objects with fields: `id`, `name`, `icon`, `type`, `can_disconnect`, `parameters`. Devices are sorted by active sessions first, then by type (remote, USB, other).

**Sources:** [frida_ui/server.py:36-38](), [frida_ui/modules/frida_manager.py:83-123]()

### POST /api/devices/remote

Adds a remote Frida server to the device list by establishing a network connection.

**Request Schema:** [frida_ui/server.py:41-43]()

```python
class AddRemoteDeviceRequest(BaseModel):
    host: str
    port: int = 27042
```

**Implementation:** [frida_ui/server.py:46-53]()

The endpoint delegates to `frida_mgr.add_remote_device()`, which:
1. Calls `frida.get_device_manager().add_remote_device(address)`
2. Verifies connection with `device.query_system_parameters()`
3. Stores device info in `remote_devices` tracking dict
4. Returns device metadata with `is_remote: True` flag

**Error Handling:** Raises `HTTPException(status_code=400)` if connection fails. If verification fails, removes the device from Frida's device manager before propagating error.

**Sources:** [frida_ui/server.py:46-53](), [frida_ui/modules/frida_manager.py:27-56]()

### DELETE /api/devices/remote/{device_id}

Removes a previously added remote device from tracking.

**Implementation:** [frida_ui/server.py:56-62]()

```python
@app.delete("/api/devices/remote/{device_id}")
def remove_remote_device(device_id: str):
    success = frida_mgr.remove_remote_device(device_id)
    if not success:
        raise HTTPException(status_code=404, detail="Remote device not found")
    return {"ok": True}
```

Calls `frida.get_device_manager().remove_remote_device(address)` and removes from `remote_devices` dict. Returns success even if Frida removal fails, ensuring tracking state is cleaned up.

**Sources:** [frida_ui/server.py:56-62](), [frida_ui/modules/frida_manager.py:58-81]()

---

## Application Discovery Endpoints

These endpoints enumerate processes and installed applications on target devices.

### GET /api/devices/{device_id}/processes

Lists all running processes on the specified device.

**Implementation:** [frida_ui/server.py:65-70]()

```python
@app.get("/api/devices/{device_id}/processes")
def processes(device_id: str):
    try:
        return frida_mgr.list_processes(device_id)
    except FridaError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

Delegates to `frida_mgr.list_processes()`, which calls `device.enumerate_processes()` and returns array of `{"pid": int, "name": str}` objects.

**Sources:** [frida_ui/server.py:65-70](), [frida_ui/modules/frida_manager.py:132-136]()

### GET /api/devices/{device_id}/apps

Lists installed applications on the specified device with running status.

**Implementation:** [frida_ui/server.py:73-78]()

Delegates to `frida_mgr.list_applications()`, which implements a sophisticated enumeration strategy:
1. Attempts `device.enumerate_applications()` (available on mobile devices)
2. Matches running processes to installed apps to set `pid` field
3. Falls back to process-based heuristics if app enumeration unavailable
4. Deduplicates by `identifier` field

**Response Format:** Array of `{"identifier": str, "name": str, "pid": int|null}` objects.

**Sources:** [frida_ui/server.py:73-78](), [frida_ui/modules/frida_manager.py:138-197]()

---

## Session Lifecycle Endpoints

These endpoints manage Frida session creation, monitoring, and termination.

### POST /api/attach

Attaches to an already-running process by PID or name.

**Request Schema:** [frida_ui/server.py:81-83]()

```python
class AttachRequest(BaseModel):
    device_id: str
    target: str  # pid or process name
```

**Implementation Flow:**

```mermaid
graph TB
    Endpoint["/api/attach<br/>POST"]
    Validate["Parse AttachRequest"]
    Delegate["frida_mgr.attach(device_id, target)"]
    ResolvePID["Resolve target to PID"]
    Attach["device.attach(pid)"]
    StoreSession["Generate UUID<br/>Store in sessions dict"]
    Return["Return session_id, pid"]
    
    Endpoint --> Validate
    Validate --> Delegate
    Delegate --> ResolvePID
    ResolvePID --> Attach
    Attach --> StoreSession
    StoreSession --> Return
```

**Sources:** [frida_ui/server.py:86-92](), [frida_ui/modules/frida_manager.py:199-225]()

The `target` parameter accepts either:
- Numeric PID (e.g., `"1234"`)
- Process name (e.g., `"com.example.app"`)

Returns `{"session_id": str, "pid": int}`. The `session_id` is a UUID used for subsequent script injection and session management operations.

### POST /api/spawn

Spawns an installed application in paused state, attaches, and resumes.

**Request Schema:** [frida_ui/server.py:95-97]()

```python
class SpawnRequest(BaseModel):
    device_id: str
    identifier: str
```

**Implementation:** [frida_ui/server.py:100-107]()

Delegates to `frida_mgr.spawn_and_attach()`, which:
1. Calls `device.spawn(identifier)` to launch app in paused state
2. Attaches to spawned PID with `device.attach(pid)`
3. Resumes process with `device.resume(pid)`
4. Returns `{"session_id": str, "pid": int}`

**Note:** This spawns and immediately resumes without injecting a script. For script injection before resume, use `/api/spawn_and_run`.

**Sources:** [frida_ui/server.py:100-107](), [frida_ui/modules/frida_manager.py:227-256]()

### POST /api/spawn_and_run

Spawns an application, injects script(s), then resumes execution. This is the most complex endpoint, integrating CodeShare script fetching with user-provided code.

**Request Schema:** [frida_ui/server.py:110-114]()

```python
class SpawnAndRunRequest(BaseModel):
    device_id: str
    identifier: str
    script: str
    codeshare_uris: List[str] = []
```

**Implementation Flow:**

```mermaid
graph TB
    Endpoint["/api/spawn_and_run"]
    ParseReq["Parse SpawnAndRunRequest"]
    FetchCS{"codeshare_uris<br/>provided?"}
    LoopFetch["Loop: fetch_codeshare_script(uri)"]
    Concat["Concatenate:<br/>CS scripts + user script"]
    Spawn["spawn_and_run_with_payload()"]
    CreateSession["device.spawn(identifier)"]
    Attach["device.attach(pid)"]
    InjectScript["create_script(session_id, final_script)"]
    Resume["device.resume(pid)"]
    Return["Return session_id, pid, script_id"]
    
    Endpoint --> ParseReq
    ParseReq --> FetchCS
    FetchCS -->|Yes| LoopFetch
    FetchCS -->|No| Spawn
    LoopFetch --> Concat
    Concat --> Spawn
    Spawn --> CreateSession
    CreateSession --> Attach
    Attach --> InjectScript
    InjectScript --> Resume
    Resume --> Return
```

**Sources:** [frida_ui/server.py:117-144]()

**Script Composition:** [frida_ui/server.py:122-137]()
1. If `codeshare_uris` provided, fetch each via `fetch_codeshare_script(uri)`
2. Concatenate fetched scripts with `"\n\n".join(parts)`
3. Append user-provided `script` if non-empty
4. Inject combined payload before process resume

This ensures all scripts (both CodeShare and user-provided) are active from the first instruction of the target process.

**Response:** `{"session_id": str, "pid": int, "script_id": str}`

### GET /api/session/{session_id}/alive

Checks if a session's target process is still running.

**Implementation:** [frida_ui/server.py:147-154]()

```python
@app.get("/api/session/{session_id}/alive")
def session_alive(session_id: str):
    try:
        alive = frida_mgr.is_session_alive(session_id)
        return {"alive": alive}
    except FridaError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

Delegates to `is_session_alive()`, which enumerates device processes and checks if the session's stored PID still exists. Returns `{"alive": bool}`.

**Frontend Usage:** Polled every 1 second by `pollMessages()` loop to detect process termination.

**Sources:** [frida_ui/server.py:147-154](), [frida_ui/modules/frida_manager.py:413-431]()

### POST /api/detach

Detaches from a session and cleans up resources.

**Request Schema:** [frida_ui/server.py:197-198]()

```python
class DetachRequest(BaseModel):
    session_id: str
```

**Implementation:** [frida_ui/server.py:201-207]()

Calls `session.detach()` and removes from `sessions` dict. Uses `finally` block to ensure cleanup even if detach fails.

**Sources:** [frida_ui/server.py:201-207](), [frida_ui/modules/frida_manager.py:321-331]()

---

## Script Management Endpoints

These endpoints handle script injection, CodeShare loading, and message retrieval.

### POST /api/script

Creates and loads a script into an existing session.

**Request Schema:** [frida_ui/server.py:157-159]()

```python
class ScriptRequest(BaseModel):
    session_id: str
    script: str
```

**Implementation:** [frida_ui/server.py:162-168]()

Delegates to `frida_mgr.create_script()`, which:
1. Wraps user script with console forwarding wrapper (see [Console Forwarding](#console-forwarding))
2. Calls `session.create_script(wrapped_source)`
3. Registers `on_message` callback to queue messages
4. Loads script with `script.load()`
5. Stores in `scripts` dict with generated UUID
6. Returns `{"script_id": str}`

**Sources:** [frida_ui/server.py:162-168](), [frida_ui/modules/frida_manager.py:359-403]()

#### Console Forwarding

The `create_script()` method automatically wraps user scripts with a console forwarding mechanism that intercepts JavaScript `console.log()` calls and sends them as Frida messages.

**Wrapper Code:** [frida_ui/modules/frida_manager.py:371-388]()

The wrapper:
- Replaces `console.log`, `console.error`, `console.warn`, `console.info`
- Serializes arguments with `JSON.stringify()` fallback
- Sends messages with format: `{__console: {level: str, payload: str[]}}`
- **Does NOT call original console methods** to avoid stdout pollution

### POST /api/codeshare/load

Fetches a script from codeshare.frida.re and injects it into a session.

**Request Schema:** [frida_ui/server.py:171-173]()

```python
class CodeShareRequest(BaseModel):
    session_id: str
    uri: str  # owner/slug or full /api/project/... url
```

**Implementation:** [frida_ui/server.py:176-188]()

```python
@app.post("/api/codeshare/load")
def load_codeshare(req: CodeShareRequest):
    try:
        source = fetch_codeshare_script(req.uri)
        if not source:
            raise FridaError("Script source not found on codeshare for uri: " + req.uri)
        script_id = frida_mgr.create_script(req.session_id, source)
        return {"script_id": script_id}
    except FridaError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

Calls `fetch_codeshare_script(uri)` to retrieve script source, then delegates to `create_script()`. Returns `{"script_id": str}`.

**Sources:** [frida_ui/server.py:176-188]()

### GET /api/scripts/{script_id}/messages

Retrieves queued messages from a script.

**Implementation:** [frida_ui/server.py:191-194]()

```python
@app.get("/api/scripts/{script_id}/messages")
def script_messages(script_id: str, clear: bool = False):
    msgs = frida_mgr.list_script_messages(script_id, clear=clear)
    return msgs
```

**Query Parameters:**
- `clear` (bool, default `False`): If `True`, clears message queue after retrieval

**Response Format:** Array of `{"message": dict, "data": any}` objects. Messages are accumulated in `message_queues[script_id]` by the `on_message` callback.

**Frontend Usage:** Polled every 1 second by `pollMessages()` loop with `clear=true` to retrieve and display new console output.

**Sources:** [frida_ui/server.py:191-194](), [frida_ui/modules/frida_manager.py:405-411]()

---

## Process Control Endpoints

### POST /api/kill

Terminates a process on the target device and cleans up associated sessions.

**Request Schema:** [frida_ui/server.py:210-212]()

```python
class KillRequest(BaseModel):
    device_id: str
    pid: int
```

**Implementation:** [frida_ui/server.py:215-222]()

Delegates to `frida_mgr.kill_process()`, which:
1. Calls `device.kill(pid)` to terminate process
2. Iterates through `sessions` dict to find sessions with matching PID
3. Detaches and removes affected sessions
4. Returns `{"ok": True}` even if process already terminated

**Sources:** [frida_ui/server.py:215-222](), [frida_ui/modules/frida_manager.py:333-357]()

---

## Error Handling Pattern

All endpoints follow a consistent error handling pattern that translates `FridaError` exceptions into HTTP error responses.

### Exception Translation

```mermaid
graph LR
    FridaOp["FridaManager Operation"]
    FridaError["Raises FridaError"]
    Catch["Catch in endpoint handler"]
    HTTPError["Raise HTTPException<br/>status_code=400"]
    Client["Client receives<br/>HTTP 400 with detail"]
    
    FridaOp --> FridaError
    FridaError --> Catch
    Catch --> HTTPError
    HTTPError --> Client
```

**Pattern:** [frida_ui/server.py:86-92]()

```python
try:
    result = frida_mgr.some_operation(...)
    return result
except FridaError as e:
    raise HTTPException(status_code=400, detail=str(e))
```

### HTTP Status Codes

| Status Code | Usage | Example Endpoints |
|-------------|-------|-------------------|
| 200 | Successful operation | All `GET` endpoints, successful `POST` operations |
| 400 | Client error (invalid parameters, Frida operation failed) | Most endpoints when `FridaError` raised |
| 404 | Resource not found | `DELETE /api/devices/remote/{device_id}` |
| 500 | Server error (unexpected exceptions) | `/api/codeshare/load` for non-Frida errors |

**Sources:** [frida_ui/server.py:52-53, 61-62, 69-70, 91-92, 106-107, 143-144, 153-154, 167-168, 185-188, 206-207, 221-222]()

---

## Server Startup and Configuration

The `main()` function configures and launches the server using Uvicorn.

### Command-Line Arguments

**Argument Parsing:** [frida_ui/server.py:225-238]()

| Argument | Default | Description |
|----------|---------|-------------|
| `--host` | `127.0.0.1` | Host to bind server |
| `--port` | `8000` | Port to listen on |
| `--reload` | `False` | Enable auto-reload on code changes (development mode) |

### Uvicorn Configuration

**Launch Code:** [frida_ui/server.py:240-254]()

```python
log_level = "debug" if args.reload else "info"
uvicorn.run(
    "frida_ui.server:app",
    host=args.host,
    port=args.port,
    log_level=log_level,
    reload=args.reload,
    access_log=args.reload,
)
```

**Configuration Details:**
- Uses string module path `"frida_ui.server:app"` (required for `reload` mode)
- Sets `log_level="debug"` and `access_log=True` when `--reload` enabled
- Prints startup banner with Frida version: [frida_ui/server.py:240-244]()

**Sources:** [frida_ui/server.py:225-254]()

---

## Static File Serving

The root route serves the frontend HTML, and `/static/*` serves CSS, JavaScript, and other assets.

### Root Route

**Implementation:** [frida_ui/server.py:31-33]()

```python
@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))
```

Serves `frida_ui/static/index.html` as the application entry point.

### Static Assets Mount

**Mount Configuration:** [frida_ui/server.py:21]()

```python
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
```

Serves all files from `frida_ui/static/` directory:
- `index.html` (UI structure)
- `script.js` (frontend logic)
- `styles.css` (dark theme)
- `favicon.ico` (browser icon)

**Sources:** [frida_ui/server.py:18-21, 31-33]()

---

## API Endpoint Reference Table

| Endpoint | Method | Request Body | Response | Purpose |
|----------|--------|--------------|----------|---------|
| `/api/devices` | GET | - | Device[] | List available devices |
| `/api/devices/remote` | POST | `{host, port}` | Device | Add remote device |
| `/api/devices/remote/:id` | DELETE | - | `{ok}` | Remove remote device |
| `/api/devices/:id/processes` | GET | - | Process[] | List running processes |
| `/api/devices/:id/apps` | GET | - | App[] | List installed apps |
| `/api/attach` | POST | `{device_id, target}` | `{session_id, pid}` | Attach to process |
| `/api/spawn` | POST | `{device_id, identifier}` | `{session_id, pid}` | Spawn and attach |
| `/api/spawn_and_run` | POST | `{device_id, identifier, script, codeshare_uris}` | `{session_id, pid, script_id}` | Spawn with script |
| `/api/session/:id/alive` | GET | - | `{alive}` | Check session liveness |
| `/api/detach` | POST | `{session_id}` | `{ok}` | Detach from session |
| `/api/script` | POST | `{session_id, script}` | `{script_id}` | Inject script |
| `/api/codeshare/load` | POST | `{session_id, uri}` | `{script_id}` | Load CodeShare script |
| `/api/scripts/:id/messages` | GET | - | Message[] | Get script messages |
| `/api/kill` | POST | `{device_id, pid}` | `{ok}` | Kill process |

**Sources:** [frida_ui/server.py:36-223]()

---

# Page: Frida Manager

# Frida Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)

</details>



The `FridaManager` class provides a thread-safe abstraction layer over the Frida Python library, managing device connections, process sessions, script injection, and message routing. This module handles all direct interactions with the Frida API, exposing simplified methods to the REST layer in `server.py`. For details on how REST endpoints delegate to this manager, see [REST API Server](#4.1). For information on how scripts are fetched from external sources, see [CodeShare Integration](#4.3).

**Sources:** [frida_ui/modules/frida_manager.py:1-432]()

## Class Structure and State Management

The `FridaManager` class maintains internal state tracking for all active Frida operations. The state is organized into four primary dictionaries, all protected by a single `threading.Lock` to ensure thread-safe concurrent access.

### State Dictionaries

```mermaid
classDiagram
    class FridaManager {
        +version: str
        +sessions: Dict[str, Any]
        +scripts: Dict[str, Any]
        +message_queues: Dict[str, List[dict]]
        +remote_devices: Dict[str, Any]
        +lock: threading.Lock
    }
    
    class sessions {
        "session_id (UUID)": {device, session, pid}
    }
    
    class scripts {
        "script_id (UUID)": {session_id, script}
    }
    
    class message_queues {
        "script_id (UUID)": [messages]
    }
    
    class remote_devices {
        "device_id": {id, name, type, host, port, is_remote}
    }
    
    FridaManager --> sessions
    FridaManager --> scripts
    FridaManager --> message_queues
    FridaManager --> remote_devices
```

**State Dictionary Details:**

| Dictionary | Key Type | Value Structure | Purpose |
|-----------|----------|-----------------|---------|
| `sessions` | `session_id` (UUID string) | `{device: str, session: frida.Session, pid: int}` | Tracks active Frida sessions attached to processes |
| `scripts` | `script_id` (UUID string) | `{session_id: str, script: frida.Script}` | Maps injected scripts to their parent sessions |
| `message_queues` | `script_id` (UUID string) | `List[{message: dict, data: Any}]` | Buffers messages sent from injected scripts |
| `remote_devices` | `device_id` (string) | `{id, name, type, host, port, is_remote}` | Tracks manually-added remote device connections |

**Sources:** [frida_ui/modules/frida_manager.py:16-25]()

### Thread-Safety Mechanism

The `FridaManager` uses a single `threading.Lock` to synchronize access to shared state. This is critical because:

1. **Concurrent REST requests** from the frontend may access the same state simultaneously
2. **Asynchronous Frida callbacks** (e.g., `on_message`) execute on separate threads
3. **Session cleanup operations** must atomically remove entries from multiple dictionaries

```mermaid
sequenceDiagram
    participant API1 as "REST Request 1"
    participant API2 as "REST Request 2"
    participant Callback as "Frida Callback"
    participant Lock as "threading.Lock"
    participant State as "Shared State Dicts"
    
    API1->>Lock: acquire()
    Lock-->>API1: locked
    API1->>State: Read sessions dict
    
    API2->>Lock: acquire() (blocked)
    Callback->>Lock: acquire() (blocked)
    
    API1->>State: Modify sessions dict
    API1->>Lock: release()
    
    Lock-->>API2: locked
    API2->>State: Read scripts dict
    API2->>Lock: release()
    
    Lock-->>Callback: locked
    Callback->>State: Append to message_queues
    Callback->>Lock: release()
```

Critical sections protected by the lock:

- **Device tracking:** [frida_ui/modules/frida_manager.py:52-53]() - Adding remote devices
- **Session cleanup:** [frida_ui/modules/frida_manager.py:329-330]() - Removing sessions during detach
- **Message handling:** [frida_ui/modules/frida_manager.py:396-398]() - Appending messages from callbacks
- **Message retrieval:** [frida_ui/modules/frida_manager.py:407-410]() - Reading and clearing message queues
- **Process kill cleanup:** [frida_ui/modules/frida_manager.py:346-355]() - Removing sessions tied to killed processes

**Sources:** [frida_ui/modules/frida_manager.py:25](), [frida_ui/modules/frida_manager.py:52-53](), [frida_ui/modules/frida_manager.py:329-330](), [frida_ui/modules/frida_manager.py:396-398](), [frida_ui/modules/frida_manager.py:407-410](), [frida_ui/modules/frida_manager.py:346-355]()

## Error Handling

The `FridaError` exception class wraps all Frida-related errors, providing a consistent interface for the REST layer to translate into HTTP error responses.

```python
class FridaError(RuntimeError):
    pass
```

Methods raise `FridaError` for predictable failures (device not found, process not found, connection failures) while allowing unexpected exceptions to propagate. The REST layer in `server.py` catches `FridaError` and converts it to HTTP 400 Bad Request responses.

**Sources:** [frida_ui/modules/frida_manager.py:12-13]()

## Method Organization by Functionality

The `FridaManager` class organizes its methods into five functional categories:

```mermaid
graph TB
    subgraph "Device Management"
        add_remote["add_remote_device()<br/>lines 27-56"]
        remove_remote["remove_remote_device()<br/>lines 58-81"]
        list_devices["list_devices()<br/>lines 83-123"]
        get_device["get_device_by_id()<br/>lines 125-130"]
        list_procs["list_processes()<br/>lines 132-136"]
        list_apps["list_applications()<br/>lines 138-197"]
    end
    
    subgraph "Session Lifecycle"
        attach["attach()<br/>lines 199-225"]
        spawn_attach["spawn_and_attach()<br/>lines 227-256"]
        spawn_run["spawn_and_run()<br/>lines 258-288"]
        spawn_payload["spawn_and_run_with_payload()<br/>lines 290-319"]
        detach["detach()<br/>lines 321-331"]
        is_alive["is_session_alive()<br/>lines 413-431"]
    end
    
    subgraph "Script Management"
        create_script["create_script()<br/>lines 359-403"]
        list_messages["list_script_messages()<br/>lines 405-411"]
    end
    
    subgraph "Process Control"
        kill_process["kill_process()<br/>lines 333-357"]
    end
    
    subgraph "Frida Library"
        frida_lib["frida.enumerate_devices()<br/>frida.get_device_manager()<br/>device.attach()<br/>device.spawn()<br/>session.create_script()"]
    end
    
    add_remote --> frida_lib
    remove_remote --> frida_lib
    list_devices --> frida_lib
    get_device --> frida_lib
    list_procs --> frida_lib
    list_apps --> frida_lib
    
    attach --> frida_lib
    spawn_attach --> frida_lib
    spawn_run --> frida_lib
    spawn_payload --> frida_lib
    detach --> frida_lib
    is_alive --> frida_lib
    
    create_script --> frida_lib
    
    kill_process --> frida_lib
```

**Sources:** [frida_ui/modules/frida_manager.py:27-431]()

### Device Management Methods

These methods handle device enumeration, remote device registration, and application discovery.

#### add_remote_device(host, port)

Registers a remote Frida server in the device manager and verifies connectivity by querying system parameters. On success, stores device info in `self.remote_devices` for later disconnection support.

**Implementation:** [frida_ui/modules/frida_manager.py:27-56]()

**Key operations:**
1. Call `frida.get_device_manager().add_remote_device(address)`
2. Verify connection via `device.query_system_parameters()`
3. Store device metadata in `self.remote_devices` with lock protection
4. On failure, remove device from Frida manager and raise `FridaError`

#### remove_remote_device(device_id)

Disconnects a remote device from the Frida device manager and removes it from internal tracking. Handles cases where the device may already be disconnected.

**Implementation:** [frida_ui/modules/frida_manager.py:58-81]()

#### list_devices()

Enumerates all available Frida devices and enriches them with metadata including connection status and system parameters. Devices are sorted by priority: active sessions first, then remote devices, then USB devices, then others.

**Implementation:** [frida_ui/modules/frida_manager.py:83-123]()

**Sorting algorithm:** [frida_ui/modules/frida_manager.py:110-122]()

```python
def sort_key(d):
    # 1. Active session? (0=Yes, 1=No)
    k1 = 0 if d["id"] in active_ids else 1
    # 2. Type? (0=Remote, 1=USB, 2=Other)
    if d["type"] == "remote":
        k2 = 0
    elif d["type"] == "usb":
        k2 = 1
    else:
        k2 = 2
    return (k1, k2)
```

#### list_applications(device_id)

Returns installed applications for a device. Attempts to use `device.enumerate_applications()` when available (mobile devices), falling back to process-based heuristics for other device types. Enriches application data with running process IDs.

**Implementation:** [frida_ui/modules/frida_manager.py:138-197]()

**Heuristic fallback:** [frida_ui/modules/frida_manager.py:181-187]() - Infers applications from process names using pattern matching (package-like names with dots, capitalized names)

**Sources:** [frida_ui/modules/frida_manager.py:27-197]()

### Session Lifecycle Methods

These methods manage the lifecycle of Frida sessions, from attachment through script injection to detachment.

```mermaid
stateDiagram-v2
    [*] --> NoSession
    NoSession --> Attached: attach(device_id, target)
    NoSession --> Spawned: spawn_and_attach(device_id, identifier)
    NoSession --> SpawnedWithScript: spawn_and_run(device_id, identifier, script)
    
    Attached --> ScriptInjected: create_script(session_id, script)
    Spawned --> ScriptInjected: create_script(session_id, script)
    SpawnedWithScript --> ScriptInjected: (automatic)
    
    ScriptInjected --> MessagesQueued: on_message callback
    MessagesQueued --> MessagesQueued: continuous
    
    Attached --> [*]: detach(session_id)
    Spawned --> [*]: detach(session_id)
    ScriptInjected --> [*]: detach(session_id)
    MessagesQueued --> [*]: detach(session_id)
    
    NoSession --> [*]: kill_process(device_id, pid)
    Attached --> [*]: kill_process(device_id, pid)
    Spawned --> [*]: kill_process(device_id, pid)
    ScriptInjected --> [*]: kill_process(device_id, pid)
```

**Sources:** [frida_ui/modules/frida_manager.py:199-357]()

#### attach(device_id, target)

Attaches to an existing process by PID or name. Resolves process names to PIDs by enumerating processes. Returns `(session_id, pid)` tuple.

**Implementation:** [frida_ui/modules/frida_manager.py:199-225]()

**Process resolution:** [frida_ui/modules/frida_manager.py:206-215]()

```python
# resolve pid
pid = None
if str(target).isdigit():
    pid = int(target)
else:
    for p in d.enumerate_processes():
        if p.name == target:
            pid = p.pid
            break
```

#### spawn_and_attach(device_id, identifier)

Spawns an application in paused state, attaches to it, and immediately resumes execution. Used when script injection is not required at startup. Returns `(session_id, pid)` tuple.

**Implementation:** [frida_ui/modules/frida_manager.py:227-256]()

**Key sequence:**
1. `device.spawn([identifier])` - Spawn app (paused)
2. `device.attach(pid)` - Attach to spawned process
3. Store session metadata with UUID
4. `device.resume(pid)` - Resume execution

#### spawn_and_run(device_id, identifier, script_source)

The critical method for early instrumentation. Spawns an application, attaches, **injects and loads the script while paused**, then resumes. This ensures the script is active from the very first instruction of the process. Returns `(session_id, pid, script_id)` tuple.

**Implementation:** [frida_ui/modules/frida_manager.py:258-288]()

**Critical ordering:** [frida_ui/modules/frida_manager.py:278-284]()

```python
# create and load script BEFORE resume
script_id = self.create_script(session_id, script_source)

try:
    d.resume(pid)
except Exception:
    pass
```

#### spawn_and_run_with_payload(device_id, identifier, final_script)

Similar to `spawn_and_run()` but accepts a pre-composed script payload. This is used by the `/api/spawn_and_run` endpoint after concatenating CodeShare scripts with user-provided scripts.

**Implementation:** [frida_ui/modules/frida_manager.py:290-319]()

#### detach(session_id)

Detaches from a session and removes it from internal tracking. Always attempts cleanup even if detachment fails.

**Implementation:** [frida_ui/modules/frida_manager.py:321-331]()

#### is_session_alive(session_id)

Checks if a session's target process still exists by enumerating device processes. Used by the frontend's polling loop to detect process termination.

**Implementation:** [frida_ui/modules/frida_manager.py:413-431]()

**Sources:** [frida_ui/modules/frida_manager.py:199-431]()

### Script Management and Console Forwarding

The script injection system includes a sophisticated console forwarding mechanism that intercepts JavaScript console output and routes it to the Python message handler.

#### create_script(session_id, script_source)

Creates and loads a script into a session. Automatically wraps the user's script with a console forwarding layer that intercepts `console.log()`, `console.error()`, `console.warn()`, and `console.info()` calls.

**Implementation:** [frida_ui/modules/frida_manager.py:359-403]()

#### Console Forwarding Wrapper

The console forwarder is a self-executing JavaScript function injected before every user script. It replaces the global console methods and forwards their output as Frida messages with a special `__console` payload structure.

**Wrapper code:** [frida_ui/modules/frida_manager.py:371-388]()

```javascript
// Console forwarding wrapper
(function () {
    function safe_serialize(v) {
        try { return JSON.stringify(v); } 
        catch (e) { 
            try { return String(v); } 
            catch (e2) { return '<unserializable>'; } 
        }
    }
    function forward(level, args) {
        try { 
            send({ 
                __console: { 
                    level: level, 
                    payload: args.map(function (a) { 
                        try { 
                            return (typeof a === 'object') ? safe_serialize(a) : String(a); 
                        } catch (e) { 
                            return String(a); 
                        } 
                    }) 
                } 
            }); 
        } catch (e) { }
    }
    // Replace console methods (do NOT call originals)
    console.log = function () { forward('log', Array.prototype.slice.call(arguments)); };
    console.error = function () { forward('error', Array.prototype.slice.call(arguments)); };
    console.warn = function () { forward('warn', Array.prototype.slice.call(arguments)); };
    console.info = function () { forward('info', Array.prototype.slice.call(arguments)); };
})();
```

**Key design decisions:**
- **No original console invocation:** Original console methods are replaced, not wrapped, to prevent duplicate output to stdout
- **Safe serialization:** Objects are JSON-stringified with multiple fallback levels to handle unserializable values
- **Multiple log levels:** Preserves semantic meaning of log/error/warn/info calls
- **Error suppression:** All operations are wrapped in try-catch to prevent forwarding failures from breaking user scripts

**Message structure sent via `send()`:**
```javascript
{
  __console: {
    level: "log" | "error" | "warn" | "info",
    payload: [string, string, ...]
  }
}
```

#### Message Handler and Queuing

When a script calls `send()` (including via the console forwarder), Frida invokes the `on_message` callback on a separate thread. The callback appends messages to the script's queue in a thread-safe manner.

**Callback registration:** [frida_ui/modules/frida_manager.py:394-400]()

```python
def on_message(message, data):
    entry = {"message": message, "data": data}
    # store message
    with self.lock:
        self.message_queues[script_id].append(entry)

script.on("message", on_message)
script.load()
```

#### list_script_messages(script_id, clear)

Returns accumulated messages for a script. When `clear=True`, atomically retrieves and clears the queue, preventing duplicate message delivery to the frontend.

**Implementation:** [frida_ui/modules/frida_manager.py:405-411]()

```python
def list_script_messages(self, script_id: str, clear: bool = False):
    """List messages received from the specified script."""
    with self.lock:
        msgs = list(self.message_queues.get(script_id, []))
        if clear:
            self.message_queues[script_id] = []
    return msgs
```

**Sources:** [frida_ui/modules/frida_manager.py:359-411]()

## Process Control

#### kill_process(device_id, pid)

Terminates a process on a device and performs comprehensive cleanup of all associated sessions and scripts. This ensures that orphaned session state doesn't accumulate.

**Implementation:** [frida_ui/modules/frida_manager.py:333-357]()

**Cleanup logic:** [frida_ui/modules/frida_manager.py:344-355]()

```python
# if we have any sessions tied to this pid, detach and remove them
to_remove = []
with self.lock:
    for sid, info in list(self.sessions.items()):
        if info.get("pid") == pid and info.get("device") == device_id:
            try:
                info.get("session").detach()
            except Exception:
                pass
            to_remove.append(sid)
    for sid in to_remove:
        self.sessions.pop(sid, None)
```

**Sources:** [frida_ui/modules/frida_manager.py:333-357]()

## Integration with REST Layer

The `FridaManager` instance is instantiated once at server startup and shared across all REST endpoint handlers. Each endpoint delegates to the appropriate `FridaManager` method and translates exceptions into HTTP responses.

```mermaid
sequenceDiagram
    participant Client as "Frontend (script.js)"
    participant Server as "server.py Endpoint"
    participant Manager as "FridaManager Instance"
    participant Frida as "Frida Python Library"
    participant Device as "Target Device"
    
    Client->>Server: POST /api/spawn_and_run
    Server->>Manager: spawn_and_run_with_payload(device_id, identifier, script)
    Manager->>Frida: device.spawn([identifier])
    Frida->>Device: Spawn process (paused)
    Device-->>Frida: PID
    
    Manager->>Frida: device.attach(pid)
    Frida->>Device: Attach to process
    Device-->>Frida: Session object
    
    Manager->>Manager: generate session_id (UUID)
    Manager->>Manager: wrap script with console forwarder
    Manager->>Frida: session.create_script(wrapped)
    Manager->>Frida: script.load()
    Manager->>Manager: register on_message callback
    Manager->>Manager: store in sessions, scripts dicts
    
    Manager->>Frida: device.resume(pid)
    Frida->>Device: Resume execution
    
    Manager-->>Server: (session_id, pid, script_id)
    Server-->>Client: JSON response
    
    Device->>Frida: Script sends message
    Frida->>Manager: on_message callback (async)
    Manager->>Manager: Append to message_queues[script_id]
```

**Server initialization:** [frida_ui/server.py:23-28]()

```python
frida_mgr = None
try:
    frida_mgr = FridaManager()
except Exception as e:
    # Frida is required — abort startup
    exit(f"Fatal error: could not initialize FridaManager: {e}")
```

**Example delegation pattern:** [frida_ui/server.py:117-144]()

```python
@app.post("/api/spawn_and_run")
def spawn_and_run(req: SpawnAndRunRequest):
    """Spawn, attach, load script (including optional CodeShare queue), and resume."""
    try:
        # ... fetch and compose final_script ...
        sid, pid, script_id = frida_mgr.spawn_and_run_with_payload(
            req.device_id, req.identifier, final_script
        )
        return {"session_id": sid, "pid": pid, "script_id": script_id}
    except FridaError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

**Sources:** [frida_ui/server.py:23-28](), [frida_ui/server.py:117-144]()

## UUID-Based Identity Management

All sessions and scripts are assigned UUIDs to avoid collisions and enable stable references across the REST API. This design allows multiple concurrent sessions to the same device, multiple scripts per session, and safe asynchronous cleanup operations.

**UUID generation:** [frida_ui/modules/frida_manager.py:217](), [frida_ui/modules/frida_manager.py:241](), [frida_ui/modules/frida_manager.py:271](), [frida_ui/modules/frida_manager.py:302](), [frida_ui/modules/frida_manager.py:391]()

**Identity flow:**
1. Create session → Generate `session_id` UUID → Store in `self.sessions[session_id]`
2. Create script → Generate `script_id` UUID → Store in `self.scripts[script_id]` and `self.message_queues[script_id]`
3. Return IDs to REST layer → Frontend uses IDs for all subsequent operations
4. Cleanup → Use IDs to atomically remove all related state

**Sources:** [frida_ui/modules/frida_manager.py:217](), [frida_ui/modules/frida_manager.py:241](), [frida_ui/modules/frida_manager.py:271](), [frida_ui/modules/frida_manager.py:302](), [frida_ui/modules/frida_manager.py:391]()

---

# Page: CodeShare Integration

# CodeShare Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/codeshare.py](frida_ui/modules/codeshare.py)
- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

This document describes how frida-ui integrates with [codeshare.frida.re](https://codeshare.frida.re), a community repository of Frida scripts. The CodeShare integration allows users to fetch and execute publicly shared scripts without manually copying code. The system supports two main workflows: loading scripts into existing sessions and queuing multiple scripts for automatic injection during application spawn.

For information about script injection mechanics and the console forwarding wrapper, see [Script Injection and Execution](#5.3). For details on session lifecycle, see [Session Lifecycle Management](#5.2).

---

## Architecture Overview

The CodeShare integration spans three layers: a Python HTTP client module, FastAPI endpoints, and a browser-based queue management system.

```mermaid
graph TB
    subgraph "Browser (script.js)"
        QueueUI["CodeShare Queue UI<br/>codeshareList element"]
        QueueState["codeshareQueue Array<br/>localStorage persistence"]
        AddBtn["addCodeshare()<br/>URI validation"]
        LoadBtn1["loadCodeshareSequence()<br/>Sequential loading"]
        LoadBtn2["doSpawnAndRun()<br/>Queue in payload"]
    end
    
    subgraph "FastAPI Server (server.py)"
        EP1["/api/codeshare/load<br/>POST endpoint"]
        EP2["/api/spawn_and_run<br/>POST endpoint"]
    end
    
    subgraph "CodeShare Module (codeshare.py)"
        Fetcher["fetch_codeshare_script(uri)<br/>HTTP client"]
        Parser["URI normalization<br/>owner/slug extraction"]
        Validator["URI validation<br/>format checking"]
    end
    
    subgraph "External Service"
        CSAPI["codeshare.frida.re<br/>/api/project/:owner/:slug/"]
    end
    
    QueueUI --> AddBtn
    AddBtn --> QueueState
    QueueState --> LoadBtn1
    QueueState --> LoadBtn2
    
    LoadBtn1 -->|"POST {session_id, uri}"| EP1
    LoadBtn2 -->|"POST {identifier, script, codeshare_uris}"| EP2
    
    EP1 --> Fetcher
    EP2 -->|"loop: fetch each uri"| Fetcher
    
    Fetcher --> Parser
    Parser --> Validator
    Validator -->|"GET request"| CSAPI
    CSAPI -->|"JSON {source: '...'}"| Fetcher
    
    Fetcher -->|"script source"| EP1
    Fetcher -->|"concatenated sources"| EP2
```

**Sources**: [frida_ui/static/script.js:930-1070](), [frida_ui/server.py:176-188](), [frida_ui/server.py:117-144](), [frida_ui/modules/codeshare.py:9-53]()

---

## URI Parsing and Normalization

The `fetch_codeshare_script()` function accepts URIs in multiple formats and normalizes them to the `owner/project-slug` format expected by the CodeShare API.

### Accepted URI Formats

| Input Format | Example | Normalized Output |
|-------------|---------|-------------------|
| Owner/slug | `frida/universal-android-ssl-pinning-bypass-with-frida` | `frida/universal-android-ssl-pinning-bypass-with-frida` |
| Full URL | `https://codeshare.frida.re/@frida/universal-android-ssl-pinning-bypass-with-frida/` | `frida/universal-android-ssl-pinning-bypass-with-frida` |
| With @ prefix | `@frida/universal-android-ssl-pinning-bypass-with-frida` | `frida/universal-android-ssl-pinning-bypass-with-frida` |
| With trailing slash | `frida/universal-android-ssl-pinning-bypass-with-frida/` | `frida/universal-android-ssl-pinning-bypass-with-frida` |

### Normalization Logic

```mermaid
flowchart TD
    Start["Input URI"]
    CheckHTTPS{"URI starts with<br/>'https://'?"}
    ValidateDomain{"Contains<br/>'codeshare.frida.re'?"}
    RemovePrefix["Remove 'https://codeshare.frida.re/'"]
    StripLeading["Strip leading '@'"]
    StripTrailing["Strip trailing '/'"]
    SplitParts["Split by '/'"]
    ValidateCount{"parts.length == 2?"}
    ConstructAPI["Construct API URL:<br/>https://codeshare.frida.re/api/project/{uri}/"]
    Error1["ValueError:<br/>Invalid domain"]
    Error2["ValueError:<br/>Expected owner/slug"]
    
    Start --> CheckHTTPS
    CheckHTTPS -->|Yes| ValidateDomain
    CheckHTTPS -->|No| StripLeading
    ValidateDomain -->|Yes| RemovePrefix
    ValidateDomain -->|No| Error1
    RemovePrefix --> StripLeading
    StripLeading --> StripTrailing
    StripTrailing --> SplitParts
    SplitParts --> ValidateCount
    ValidateCount -->|Yes| ConstructAPI
    ValidateCount -->|No| Error2
```

The normalization process is implemented in [frida_ui/modules/codeshare.py:18-38]():

1. **HTTPS validation**: If URI starts with `https://`, verify it contains `codeshare.frida.re`
2. **Prefix removal**: Strip `https://codeshare.frida.re/` if present
3. **Symbol stripping**: Remove leading `@` characters using `lstrip("@")`
4. **Trailing slash removal**: Use `rstrip("/")` to clean trailing slashes
5. **Format validation**: Split by `/` and ensure exactly 2 parts (owner and slug)

Frontend validation mirrors this logic in [frida_ui/static/script.js:994-1016]().

**Sources**: [frida_ui/modules/codeshare.py:18-38](), [frida_ui/static/script.js:994-1016]()

---

## HTTP Client Implementation

The `fetch_codeshare_script()` function implements a simple HTTP client using Python's standard library `urllib` module.

### Request Construction

```python
# Constructed in fetch_codeshare_script()
api_url = f"https://codeshare.frida.re/api/project/{uri}/"
req = Request(api_url, headers={"User-Agent": f"frida-ui/{__version__}"})
```

The function performs the following steps:

1. **API URL construction**: Appends normalized URI to `/api/project/` endpoint [codeshare.py:38]()
2. **User-Agent header**: Identifies requests as `frida-ui/{version}` [codeshare.py:41]()
3. **Timeout**: Sets 5-second timeout to prevent hanging [codeshare.py:42]()
4. **Status validation**: Checks for HTTP 200 response [codeshare.py:43-45]()
5. **JSON parsing**: Extracts `source` field from response [codeshare.py:47-49]()

### Error Handling Strategy

```mermaid
graph TD
    Start["urlopen(req, timeout=5)"]
    HTTPError{"HTTPError<br/>raised?"}
    URLError{"URLError<br/>raised?"}
    GenericError{"Other Exception<br/>raised?"}
    StatusCheck{"status == 200?"}
    JSONParse["json.loads(text)"]
    ExtractSource["data.get('source', '')"]
    Success["Return source code"]
    Fail1["RuntimeError:<br/>CodeShare returned HTTP {status}"]
    Fail2["RuntimeError:<br/>Failed to fetch from CodeShare: {e}"]
    
    Start --> StatusCheck
    Start --> HTTPError
    Start --> URLError
    Start --> GenericError
    StatusCheck -->|No| Fail1
    StatusCheck -->|Yes| JSONParse
    JSONParse --> ExtractSource
    ExtractSource --> Success
    HTTPError --> Fail2
    URLError --> Fail2
    GenericError --> Fail2
```

All exceptions are converted to `RuntimeError` with descriptive messages [codeshare.py:50-53](). This allows FastAPI endpoints to catch and return appropriate HTTP error responses.

**Sources**: [frida_ui/modules/codeshare.py:9-53]()

---

## API Endpoints

Two FastAPI endpoints utilize the CodeShare integration, each serving different workflows.

### POST /api/codeshare/load

Fetches a script from CodeShare and creates it in an existing session.

**Request Schema**:
```python
class CodeShareRequest(BaseModel):
    session_id: str  # Active session UUID
    uri: str         # owner/slug or full URL
```

**Response**:
```json
{
  "script_id": "uuid-string"
}
```

**Implementation Flow**:

```mermaid
sequenceDiagram
    participant Browser
    participant Endpoint as /api/codeshare/load
    participant Fetcher as fetch_codeshare_script
    participant CS as codeshare.frida.re
    participant FridaMgr as FridaManager
    
    Browser->>Endpoint: POST {session_id, uri}
    Endpoint->>Fetcher: fetch_codeshare_script(uri)
    Fetcher->>CS: GET /api/project/{owner}/{slug}/
    CS-->>Fetcher: JSON {source: "..."}
    Fetcher-->>Endpoint: script source
    
    alt source is empty
        Endpoint->>Endpoint: raise FridaError
        Endpoint-->>Browser: HTTP 400
    end
    
    Endpoint->>FridaMgr: create_script(session_id, source)
    FridaMgr-->>Endpoint: script_id
    Endpoint-->>Browser: {script_id}
```

**Error Handling**:
- `FridaError` from fetcher or manager → HTTP 400 [server.py:185-186]()
- Generic exceptions → HTTP 500 [server.py:187-188]()

**Sources**: [frida_ui/server.py:176-188](), [frida_ui/modules/codeshare.py:9-53]()

### POST /api/spawn_and_run

Spawns an application and injects a composite script that includes all queued CodeShare URIs plus the editor script.

**Request Schema**:
```python
class SpawnAndRunRequest(BaseModel):
    device_id: str
    identifier: str              # App bundle identifier
    script: str                  # Editor script content
    codeshare_uris: List[str]    # Queue of URIs to fetch
```

**Response**:
```json
{
  "session_id": "uuid-string",
  "pid": 12345,
  "script_id": "uuid-string"
}
```

**Script Composition Logic**:

The endpoint concatenates multiple script sources in order:

1. **Fetch all CodeShare URIs sequentially** [server.py:123-131]()
2. **Validate each source is non-empty** [server.py:128-130]()
3. **Append editor script if present** [server.py:133-134]()
4. **Join with double newlines** [server.py:137]()

```python
# Pseudocode from server.py:121-137
final_script = req.script or ""
if req.codeshare_uris:
    parts = []
    for uri in req.codeshare_uris:
        source = fetch_codeshare_script(uri)
        if not source:
            raise FridaError(f"Script source not found for: {uri}")
        parts.append(source)
    
    if final_script.strip():
        parts.append(final_script)
    
    final_script = "\n\n".join(parts)
```

This allows multiple community scripts to be chained together, followed by custom instrumentation code.

**Sources**: [frida_ui/server.py:117-144](), [frida_ui/modules/codeshare.py:9-53]()

---

## Frontend Queue System

The browser maintains a persistent queue of CodeShare URIs that users can manage before spawning applications.

### Queue State Management

```mermaid
graph LR
    subgraph "In-Memory State"
        QueueArray["codeshareQueue: string[]<br/>Global array"]
    end
    
    subgraph "localStorage"
        QueueKey["'frida-ui-codeshare-queue'<br/>JSON-serialized array"]
    end
    
    subgraph "DOM"
        Input["codeshareUri input field"]
        List["codeshareList container"]
        AddBtn["addCodeshareBtn"]
        LoadBtn["loadCodeshareSequenceBtn"]
    end
    
    QueueKey <-->|"JSON.parse/stringify"| QueueArray
    QueueArray -->|"renderCodeshareQueue()"| List
    Input --> AddBtn
    AddBtn -->|"addCodeshare()"| QueueArray
    QueueArray --> LoadBtn
```

**State Persistence**: The `codeshareQueue` array is synchronized with localStorage using key `QUEUE_KEY = 'frida-ui-codeshare-queue'` [script.js:12](). Persistence occurs on every modification [script.js:990-991]().

**Sources**: [frida_ui/static/script.js:7](), [frida_ui/static/script.js:12](), [frida_ui/static/script.js:990-991]()

### Queue Operations

| Operation | Function | Description |
|-----------|----------|-------------|
| Add | `addCodeshare()` | Validates and adds URI to queue [script.js:994-1027]() |
| Remove | `removeCodeshare(index)` | Removes URI at index [script.js:1029-1033]() |
| Move Up | `moveCodeshare(index, -1)` | Moves URI earlier in sequence [script.js:1035-1042]() |
| Move Down | `moveCodeshare(index, 1)` | Moves URI later in sequence [script.js:1035-1042]() |
| Render | `renderCodeshareQueue()` | Updates DOM to reflect current queue [script.js:932-988]() |

**URI Validation in Frontend**:

The `addCodeshare()` function validates user input [script.js:994-1016]():

1. **Domain check**: If HTTPS URL, must contain `codeshare.frida.re`
2. **Prefix stripping**: Remove `https://codeshare.frida.re/` if present
3. **Symbol cleaning**: Strip leading/trailing slashes and `@` symbols
4. **Format check**: Split by `/` and verify exactly 2 parts
5. **Duplicate prevention**: Don't add if URI already in queue

**Sources**: [frida_ui/static/script.js:932-1042]()

### Queue UI Components

```mermaid
graph TB
    subgraph "CodeShare Controls"
        Input["<input id='codeshareUri'>"]
        AddBtn["<button id='addCodeshareBtn'>"]
        LoadBtn["<button id='loadCodeshareSequenceBtn'>"]
    end
    
    subgraph "Queue Display"
        List["<div id='codeshareList'>"]
        EmptyMsg["'No scripts in queue'"]
        
        subgraph "Per-Item Controls"
            Item["<div class='codeshare-item'>"]
            URI["<span class='codeshare-uri'>"]
            UpBtn["⬆ Move up"]
            DownBtn["⬇ Move down"]
            DelBtn["✖ Remove"]
        end
    end
    
    Input --> AddBtn
    AddBtn -->|"Enter or click"| List
    LoadBtn -->|"Load all in sequence"| API["POST /api/codeshare/load"]
    
    List --> EmptyMsg
    List --> Item
    Item --> URI
    Item --> UpBtn
    Item --> DownBtn
    Item --> DelBtn
```

Each queue item displays the normalized URI with three control buttons for reordering and deletion [script.js:948-987]().

**Sources**: [frida_ui/static/script.js:932-988]()

---

## Integration Workflows

The CodeShare integration supports two distinct workflows: loading scripts into existing sessions and automatic injection during spawn.

### Workflow 1: Sequential Loading into Active Session

Users can load queued scripts one-by-one into an already-attached session using the "Load CodeShare Sequence" button.

```mermaid
sequenceDiagram
    participant User
    participant UI as script.js
    participant API as /api/codeshare/load
    participant Frida as FridaManager
    
    User->>UI: Click "Load CodeShare Sequence"
    UI->>UI: Check appSession.sessionId exists
    
    alt No active session
        UI->>UI: Auto-attach if app selected
        alt Has PID
            UI->>API: POST /api/attach
        else No PID
            UI->>API: POST /api/spawn
        end
    end
    
    loop For each URI in codeshareQueue
        UI->>API: POST /api/codeshare/load<br/>{session_id, uri}
        API->>API: fetch_codeshare_script(uri)
        API->>Frida: create_script(session_id, source)
        Frida-->>API: script_id
        API-->>UI: {script_id}
        UI->>UI: Push to appSession.scriptIds
        UI->>UI: logConsole('System', 'Loaded {uri}')
    end
```

**Implementation**: [script.js:1044-1070]()

**Key Characteristics**:
- Scripts are loaded sequentially (not in parallel)
- Each script gets its own `script_id` tracked in `appSession.scriptIds`
- Errors loading individual scripts don't stop the sequence
- Queue persists after loading (not cleared)

**Sources**: [frida_ui/static/script.js:1044-1070]()

### Workflow 2: Spawn with Script Queue

When users click "Spawn & Run", all queued CodeShare URIs are concatenated with the editor script and injected atomically during app startup.

```mermaid
sequenceDiagram
    participant User
    participant UI as script.js
    participant API as /api/spawn_and_run
    participant CS as codeshare.frida.re
    participant Frida as FridaManager
    participant Device as Target Device
    
    User->>UI: Click "Spawn & Run"
    UI->>UI: Collect codeshareQueue + editor script
    UI->>API: POST /api/spawn_and_run<br/>{device_id, identifier,<br/>script, codeshare_uris}
    
    rect rgb(240, 240, 240)
        Note over API: Script Composition Phase
        loop For each URI in codeshare_uris
            API->>CS: fetch_codeshare_script(uri)
            CS-->>API: source code
            API->>API: Append to parts[]
        end
        
        alt Editor script not empty
            API->>API: Append editor script to parts[]
        end
        
        API->>API: final_script = "\n\n".join(parts)
    end
    
    rect rgb(240, 240, 240)
        Note over API,Device: Spawn & Inject Phase
        API->>Frida: spawn_and_run_with_payload
        Frida->>Device: device.spawn(identifier)
        Device-->>Frida: PID (paused)
        Frida->>Device: device.attach(pid)
        Frida->>Device: session.create_script(final_script)
        Frida->>Device: script.load()
        Frida->>Device: device.resume(pid)
    end
    
    Frida-->>API: (session_id, pid, script_id)
    API-->>UI: {session_id, pid, script_id}
    UI->>UI: Store single script_id
    UI->>UI: Start pollMessages loop
```

**Implementation**: [script.js:667-700]() frontend, [server.py:117-144]() backend

**Key Characteristics**:
- All scripts merged into single payload before injection
- App spawned in paused state, scripts injected, then resumed
- Single `script_id` returned for entire composite script
- Queue automatically included without user explicitly loading it

**Advantages**:
- Scripts execute from app initialization (no race conditions)
- Atomic operation (all scripts succeed or fail together)
- Simpler message polling (one script_id to track)

**Sources**: [frida_ui/static/script.js:667-700](), [frida_ui/server.py:117-144]()

---

## Error Handling

Error handling occurs at three layers with appropriate error propagation.

### Error Types and Handling

| Layer | Error Type | Handling | HTTP Status |
|-------|-----------|----------|-------------|
| `fetch_codeshare_script()` | `HTTPError` | Convert to `RuntimeError` | N/A |
| `fetch_codeshare_script()` | `URLError` | Convert to `RuntimeError` | N/A |
| `fetch_codeshare_script()` | Generic exception | Convert to `RuntimeError` | N/A |
| `/api/codeshare/load` | `FridaError` | Raise `HTTPException` | 400 |
| `/api/codeshare/load` | Generic exception | Raise `HTTPException` | 500 |
| `/api/spawn_and_run` | `FridaError` | Raise `HTTPException` | 400 |
| Frontend | HTTP 400/500 | Display `alert(e.message)` and log | N/A |

**Error Propagation Flow**:

```mermaid
flowchart TD
    Fetch["fetch_codeshare_script()"]
    HTTP["HTTPError/<br/>URLError"]
    Generic["Other Exception"]
    Runtime["RuntimeError:<br/>'Failed to fetch from CodeShare'"]
    
    Endpoint["FastAPI Endpoint"]
    FridaErr["FridaError"]
    GenericEndpoint["Generic Exception"]
    HTTP400["HTTPException(400)"]
    HTTP500["HTTPException(500)"]
    
    Browser["Browser"]
    Alert["alert(error message)"]
    ConsoleLog["logConsole('Error', msg)"]
    
    Fetch --> HTTP
    Fetch --> Generic
    HTTP --> Runtime
    Generic --> Runtime
    
    Runtime --> Endpoint
    Endpoint --> FridaErr
    Endpoint --> GenericEndpoint
    FridaErr --> HTTP400
    GenericEndpoint --> HTTP500
    
    HTTP400 --> Browser
    HTTP500 --> Browser
    Browser --> Alert
    Browser --> ConsoleLog
```

**Sources**: [frida_ui/modules/codeshare.py:50-53](), [frida_ui/server.py:185-188](), [frida_ui/static/script.js:1066-1068]()

---

## Summary

The CodeShare integration provides a seamless way to incorporate community scripts into frida-ui workflows:

- **Backend**: Simple HTTP client in `codeshare.py` with robust URI normalization and error handling
- **API**: Two endpoints supporting different use cases (load into session vs spawn with queue)
- **Frontend**: Persistent queue with reordering capabilities and localStorage synchronization
- **Workflows**: Sequential loading for experimentation, atomic spawn injection for production scripts

The architecture maintains clear separation of concerns while enabling flexible script composition patterns.

---

# Page: Core Workflows

# Core Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

This page describes the end-to-end operational flows in frida-ui, showing how user actions trigger coordinated interactions between the browser frontend, FastAPI backend, and Frida instrumentation layer. Each workflow section details the complete request-response cycle, state transitions, and component interactions required to accomplish common instrumentation tasks.

For detailed information about specific subsystems, see:
- Device enumeration and remote device management: [Device and Application Discovery](#5.1)
- Session creation, attachment, and termination: [Session Lifecycle Management](#5.2)
- Script creation and injection mechanics: [Script Injection and Execution](#5.3)
- Console output and message queuing: [Message Handling and Console Output](#5.4)
- CodeShare URI management: [CodeShare Queue System](#5.5)

## Workflow Categories

Frida-ui workflows fall into five primary categories:

| Category | User Operations | Frontend Entry Points | Backend Endpoints |
|----------|----------------|----------------------|-------------------|
| **Device Discovery** | Select device, add remote device, disconnect | `loadDevices()`, `addRemoteDevice()` | `GET /api/devices`, `POST /api/devices/remote` |
| **Application Discovery** | Browse apps, search, select app | `loadApps()`, `selectApp()` | `GET /api/devices/{id}/apps` |
| **Session Management** | Attach, spawn, spawn & run, detach, kill | `doAttach()`, `doSpawn()`, `doSpawnAndRun()` | `POST /api/attach`, `POST /api/spawn`, `POST /api/spawn_and_run` |
| **Script Execution** | Load script, run script, load from file | `runScript()`, `loadCodeshareSequence()` | `POST /api/script`, `POST /api/codeshare/load` |
| **Real-time Monitoring** | View console output, check session status | `pollMessages()`, `logConsole()` | `GET /api/session/{id}/alive`, `GET /api/scripts/{id}/messages` |

Sources: [frida_ui/static/script.js:1-1405](), [frida_ui/server.py:1-259]()

## User Action to Code Entity Mapping

```mermaid
graph TB
    subgraph "User Actions"
        UA1["Click 'Refresh Devices'"]
        UA2["Click 'Attach'"]
        UA3["Click 'Spawn'"]
        UA4["Click 'Spawn & Run'"]
        UA5["Click 'Run Script'"]
        UA6["Select Application"]
    end
    
    subgraph "Frontend Functions (script.js)"
        FN1["loadDevices()"]
        FN2["doAttach()"]
        FN3["doSpawn()"]
        FN4["doSpawnAndRun()"]
        FN5["runScript()"]
        FN6["selectApp(app)"]
    end
    
    subgraph "API Endpoints (server.py)"
        EP1["GET /api/devices"]
        EP2["POST /api/attach"]
        EP3["POST /api/spawn"]
        EP4["POST /api/spawn_and_run"]
        EP5["POST /api/script"]
        EP6["GET /api/devices/{id}/apps"]
    end
    
    subgraph "FridaManager Methods (frida_manager.py)"
        FM1["list_devices()"]
        FM2["attach(device_id, target)"]
        FM3["spawn_and_attach(device_id, identifier)"]
        FM4["spawn_and_run_with_payload(...)"]
        FM5["create_script(session_id, script)"]
        FM6["list_applications(device_id)"]
    end
    
    subgraph "Frida Python Library"
        FR1["frida.enumerate_devices()"]
        FR2["device.attach(pid)"]
        FR3["device.spawn(identifier)"]
        FR4["session.create_script(source)"]
        FR5["device.enumerate_applications()"]
    end
    
    UA1 --> FN1
    UA2 --> FN2
    UA3 --> FN3
    UA4 --> FN4
    UA5 --> FN5
    UA6 --> FN6
    
    FN1 -->|"apiCall()"| EP1
    FN2 -->|"apiCall()"| EP2
    FN3 -->|"apiCall()"| EP3
    FN4 -->|"apiCall()"| EP4
    FN5 -->|"apiCall()"| EP5
    FN6 -->|"apiCall()"| EP6
    
    EP1 --> FM1
    EP2 --> FM2
    EP3 --> FM3
    EP4 --> FM4
    EP5 --> FM5
    EP6 --> FM6
    
    FM1 --> FR1
    FM2 --> FR2
    FM3 --> FR3
    FM4 --> FR4
    FM5 --> FR4
    FM6 --> FR5
```

**Diagram: User Action to Code Entity Mapping**

This diagram shows the complete call chain from user interaction to Frida library invocation, bridging the UI layer with the instrumentation layer.

Sources: [frida_ui/static/script.js:213-304](), [frida_ui/static/script.js:591-784](), [frida_ui/server.py:36-223](), [frida_ui/modules/frida_manager.py:83-403]()

## Request-Response Flow Pattern

All workflows follow a consistent pattern for communication between tiers:

```mermaid
sequenceDiagram
    participant User
    participant DOM as "DOM Elements<br/>(els.*)"
    participant Handler as "Event Handler<br/>(do* functions)"
    participant API as "apiCall()<br/>helper"
    participant FastAPI as "FastAPI Endpoint<br/>(@app.post/get)"
    participant FridaMgr as "FridaManager<br/>instance"
    participant State as "Global State<br/>(appSessions, etc)"
    
    User->>DOM: Clicks button/selects item
    DOM->>Handler: Triggers onclick handler
    Handler->>Handler: setLoading(btn, true)
    Handler->>API: apiCall(endpoint, method, body)
    API->>FastAPI: HTTP Request + JSON payload
    FastAPI->>FridaMgr: Calls method with parameters
    FridaMgr->>FridaMgr: Executes Frida operations
    FridaMgr-->>FastAPI: Returns result/raises FridaError
    FastAPI-->>API: JSON response / HTTPException
    API-->>Handler: Parsed JSON / Error
    Handler->>State: Updates appSessions/selectedApp
    Handler->>DOM: Updates UI elements
    Handler->>Handler: setLoading(btn, false)
```

**Diagram: Standard Request-Response Flow**

Sources: [frida_ui/static/script.js:80-93](), [frida_ui/static/script.js:562-587](), [frida_ui/server.py:86-223]()

### Error Handling Pattern

Every workflow follows this error handling convention:

1. **Frontend**: Wraps API calls in `try-catch` blocks
2. **API Helper**: The `apiCall()` function at [frida_ui/static/script.js:80-93]() extracts error messages from HTTP responses
3. **Backend**: Catches `FridaError` exceptions and converts them to `HTTPException` with status code 400
4. **Display**: Errors are shown via `alert()` or logged to console via `logConsole('Error', message)`

Sources: [frida_ui/static/script.js:591-633](), [frida_ui/server.py:86-92](), [frida_ui/modules/frida_manager.py:12-13]()

## State Management Across Workflows

```mermaid
stateDiagram-v2
    [*] --> NoDevice: Initial Load
    NoDevice --> DeviceSelected: loadDevices() + select
    DeviceSelected --> AppListLoaded: loadApps()
    AppListLoaded --> AppSelected: selectApp(app)
    
    AppSelected --> AttachedSession: doAttach() / doSpawn()
    AppSelected --> SpawnedWithScript: doSpawnAndRun()
    
    AttachedSession --> ScriptLoaded: runScript()
    SpawnedWithScript --> ScriptLoaded: [script auto-loaded]
    
    ScriptLoaded --> Polling: startSession() → pollMessages()
    Polling --> Polling: Every 1000ms
    Polling --> SessionEnded: Process killed / detached
    
    SessionEnded --> AppSelected: Process restarted
    AppSelected --> NoApp: deselectApp()
    NoApp --> AppSelected: selectApp(different_app)
    
    note right of Polling
        appSession.pollInterval
        Checks alive status
        Fetches messages
    end note
    
    note right of AppSelected
        appSessions[identifier]
        Session state persisted
        per-app basis
    end note
```

**Diagram: Application State Transitions**

The global state variables manage workflow progression:

| State Variable | Scope | Purpose | Persistence |
|---------------|-------|---------|-------------|
| `els.devices.value` | Global | Currently selected device ID | `localStorage[SELECTED_DEVICE_KEY]` |
| `selectedApp` | Global | Currently selected application object | `localStorage[SELECTED_APP_KEY]` |
| `appSessions[identifier]` | Per-app | Session ID, script IDs, console log, poll interval | Memory (cleared on detach) |
| `allApps[]` | Device | All applications on selected device | Memory (refreshed per device) |
| `codeshareQueue[]` | Global | Queued CodeShare URIs | `localStorage[QUEUE_KEY]` |

Sources: [frida_ui/static/script.js:3-16](), [frida_ui/static/script.js:103-119](), [frida_ui/static/script.js:341-505]()

## Button State Management

The UI adapts based on application and session state:

```mermaid
graph TB
    subgraph "UI State Determination"
        Check["updateSessionUI()"]
    end
    
    subgraph "Conditions"
        HasSession["appSession &&<br/>appSession.sessionId"]
        HasPID["selectedApp.pid"]
    end
    
    subgraph "Button Visibility"
        AttachBtn["attachBtn.hidden = false"]
        SpawnBtn["spawnBtn.hidden = false"]
        DetachBtn["detachBtn.hidden = false"]
        KillBtn["killBtn.hidden = false"]
        SpawnRunBtn["spawnRunBtn.hidden = false"]
    end
    
    Check --> HasSession
    
    HasSession -->|"true"| DetachBtn
    HasSession -->|"true"| HideOthers1["Hide: attach, spawn,<br/>kill, spawnRun"]
    
    HasSession -->|"false"| SpawnRunBtn
    HasSession -->|"false"| HasPID
    
    HasPID -->|"true"| AttachBtn
    HasPID -->|"true"| KillBtn
    HasPID -->|"true"| HideSpawn["Hide: spawn"]
    
    HasPID -->|"false"| SpawnBtn
    HasPID -->|"false"| HideAttachKill["Hide: attach, kill"]
```

**Diagram: Button State Logic**

The `updateSessionUI()` function at [frida_ui/static/script.js:536-560]() determines which action buttons are visible based on two key conditions:
1. Whether an active session exists (`appSession.sessionId !== null`)
2. Whether the selected app has a running process (`selectedApp.pid !== null`)

Sources: [frida_ui/static/script.js:536-560]()

## Polling Mechanism

The `pollMessages()` function runs continuously during active sessions:

```mermaid
sequenceDiagram
    participant Poll as "pollMessages()"
    participant Session as "Session Alive API"
    participant Messages as "Script Messages API"
    participant State as "appSession"
    participant Console as "Console Output"
    
    loop Every 1000ms
        Poll->>Session: GET /api/session/{id}/alive
        Session-->>Poll: {alive: true/false}
        
        alt Session dead
            Poll->>State: Clear sessionId, scriptIds
            Poll->>Poll: clearTimeout(pollInterval)
            Poll->>Console: Log "Session ended"
        else Session alive
            loop For each scriptId
                Poll->>Messages: GET /api/scripts/{id}/messages?clear=true
                Messages-->>Poll: Array of message objects
                Poll->>Poll: Parse message types
                Poll->>Console: logConsole(level, text)
                Poll->>State: Append to consoleLog[]
            end
            Poll->>State: Set pollInterval = setTimeout(pollMessages, 1000)
        end
    end
```

**Diagram: Real-time Polling Loop**

The polling mechanism serves two purposes:
1. **Liveness checking**: Verifies the target process still exists via `is_session_alive()` at [frida_ui/modules/frida_manager.py:413-431]()
2. **Message fetching**: Retrieves queued messages from `message_queues[script_id]` at [frida_ui/modules/frida_manager.py:405-411]()

The `clear=true` parameter ensures messages are removed from the server-side queue after being fetched, preventing duplicate delivery.

Sources: [frida_ui/static/script.js:789-872](), [frida_ui/server.py:147-154](), [frida_ui/server.py:191-194](), [frida_ui/modules/frida_manager.py:405-431]()

## Workflow Coordination Helpers

Several helper functions coordinate workflow execution:

### Session Management Helpers

| Function | Purpose | Returns | Location |
|----------|---------|---------|----------|
| `getCurrentAppSession()` | Retrieves session state for selected app | `appSession` object or `null` | [frida_ui/static/script.js:103-106]() |
| `ensureAppSession()` | Creates session state if it doesn't exist | `appSession` object | [frida_ui/static/script.js:108-119]() |
| `startSession(sid, name, pid)` | Initializes session and starts polling | `void` | [frida_ui/static/script.js:524-533]() |

### UI State Helpers

| Function | Purpose | Effect | Location |
|----------|---------|--------|----------|
| `updateSessionUI()` | Updates button visibility | Shows/hides attach/spawn/detach/kill buttons | [frida_ui/static/script.js:536-560]() |
| `setLoading(btn, loading, text)` | Shows loading spinner | Disables button, shows spinner | [frida_ui/static/script.js:563-587]() |
| `logConsole(source, text)` | Adds message to console | Appends to DOM and `consoleLog[]` | [frida_ui/static/script.js:874-895]() |

### Application Selection

The `selectApp()` function at [frida_ui/static/script.js:341-352]() handles:
1. **Stopping previous polling**: Clears `pollInterval` for the previously selected app
2. **Persistence**: Saves selection to `localStorage[SELECTED_APP_KEY]`
3. **State restoration**: Calls `restoreConsoleForApp()` to reload cached console output
4. **UI update**: Calls `renderApps()` to highlight the selected app in the list
5. **Polling resumption**: Restarts `pollMessages()` if an active session exists

Sources: [frida_ui/static/script.js:103-521]()

## Asynchronous Operations

All Frida operations are asynchronous, requiring careful coordination:

### Auto-attach Pattern

Several operations auto-attach if no session exists:

```javascript
// From runScript() and loadCodeshareSequence()
if (!appSession || !appSession.sessionId) {
    if (selectedApp.pid) await doAttach();
    else await doSpawn();
}
```

This pattern appears in:
- `runScript()` at [frida_ui/static/script.js:757-767]()
- `loadCodeshareSequence()` at [frida_ui/static/script.js:1046-1055]()

### Loading State Management

The `setLoading()` function provides three modes:

1. **Button with text**: `setLoading(btn, true, "Attaching...")`
2. **Spinner only**: `setLoading(btn, true, null)` - adds `spinner-only` class
3. **Restore**: `setLoading(btn, false)` - restores original button text

Sources: [frida_ui/static/script.js:563-587]()

## Thread Safety in Backend

The `FridaManager` class uses a `threading.Lock` to synchronize access to shared state:

```python
# Initialization
self.lock = threading.Lock()

# Usage in add_remote_device()
with self.lock:
    self.remote_devices[device.id] = device_info

# Usage in on_message callback
with self.lock:
    self.message_queues[script_id].append(entry)
```

The lock protects:
- `self.sessions` - Active session dictionary
- `self.scripts` - Loaded scripts dictionary
- `self.message_queues` - Message buffers per script
- `self.remote_devices` - Remote device tracking

This ensures thread-safe access when:
1. HTTP request handlers modify session state
2. Frida's `on_message()` callbacks append to message queues asynchronously
3. Multiple concurrent API requests access device/session state

Sources: [frida_ui/modules/frida_manager.py:19-26](), [frida_ui/modules/frida_manager.py:52-54](), [frida_ui/modules/frida_manager.py:396-398]()

## Workflow-Specific State Transitions

### Device Selection Workflow

When a device is selected via `els.devices.onchange`:

1. Save device ID to `localStorage[SELECTED_DEVICE_KEY]` at [frida_ui/static/script.js:1294]()
2. Call `updateDisconnectButton()` to show/hide disconnect button at [frida_ui/static/script.js:1295]()
3. Call `loadApps()` to fetch applications for the new device at [frida_ui/static/script.js:1296]()
4. Update device info panel via `updateDeviceInfo()` at [frida_ui/static/script.js:271]()

### Application Selection Workflow

The `selectApp(app, persist)` function coordinates:

```mermaid
flowchart TD
    Start["selectApp(app, persist=true)"] --> CheckPrev["Previous app selected?"]
    CheckPrev -->|"Yes"| StopPoll["clearTimeout(prevSession.pollInterval)"]
    CheckPrev -->|"No"| Continue
    StopPoll --> Continue["continueSelectApp(app, persist)"]
    Continue --> UpdateState["selectedApp = app"]
    UpdateState --> Persist["Save to localStorage"]
    Persist --> RenderUI["renderApps() - highlight selection"]
    RenderUI --> ShowSession["Show sessionView, hide emptyState"]
    ShowSession --> RestoreConsole["restoreConsoleForApp()"]
    RestoreConsole --> UpdateButtons["updateSessionUI()"]
    UpdateButtons --> CheckActive["Active session exists?"]
    CheckActive -->|"Yes"| ResumePoll["pollMessages()"]
    CheckActive -->|"No"| End["End"]
    ResumePoll --> End
```

**Diagram: Application Selection Flow**

Sources: [frida_ui/static/script.js:341-505]()

### Session Creation Workflows

Three distinct session creation paths exist:

| Operation | API Endpoint | FridaManager Method | Process State After | Script Loaded? |
|-----------|-------------|---------------------|---------------------|----------------|
| **Attach** | `POST /api/attach` | `attach(device_id, target)` | Already running | No |
| **Spawn** | `POST /api/spawn` | `spawn_and_attach(device_id, identifier)` | Spawned, resumed, running | No |
| **Spawn & Run** | `POST /api/spawn_and_run` | `spawn_and_run_with_payload(...)` | Spawned, script injected, resumed | Yes |

The key difference in "Spawn & Run":
1. Process spawned in **paused** state at [frida_ui/modules/frida_manager.py:297]()
2. Script created and loaded **before** resume at [frida_ui/modules/frida_manager.py:310]()
3. Process resumed **after** script injection at [frida_ui/modules/frida_manager.py:312]()

This ensures the instrumentation script is active from the first instruction of the target process.

Sources: [frida_ui/static/script.js:591-701](), [frida_ui/server.py:86-144](), [frida_ui/modules/frida_manager.py:199-319]()

## Console Forwarding Mechanism

Scripts injected by frida-ui have their `console.log()` calls intercepted:

```mermaid
sequenceDiagram
    participant Script as "Injected Script<br/>(target process)"
    participant Wrapper as "Console Wrapper<br/>(frida_manager.py:371-388)"
    participant Callback as "on_message()<br/>(frida_manager.py:394-399)"
    participant Queue as "message_queues[script_id]"
    participant Poll as "pollMessages()"
    participant UI as "Console Output"
    
    Script->>Wrapper: console.log("Hello")
    Wrapper->>Wrapper: Serialize arguments
    Wrapper->>Callback: send({__console: {level: 'log', payload: [...]}})
    Callback->>Queue: Append message with lock
    
    Poll->>Queue: GET /api/scripts/{id}/messages?clear=true
    Queue-->>Poll: Array of messages
    Poll->>Poll: Check for __console payload
    Poll->>UI: logConsole('LOG', 'Hello')
```

**Diagram: Console Log Forwarding**

The console wrapper at [frida_ui/modules/frida_manager.py:371-388]() replaces `console.log`, `console.error`, `console.warn`, and `console.info` with custom implementations that:
1. Serialize all arguments safely
2. Send via Frida's `send()` with a special `__console` marker
3. Do **not** call the original console methods (prevents stdout pollution)

The frontend recognizes this format at [frida_ui/static/script.js:828-833]() and displays it with the appropriate log level.

Sources: [frida_ui/modules/frida_manager.py:359-403](), [frida_ui/static/script.js:818-847]()

## CodeShare Integration Workflow

The CodeShare queue enables batch script loading:

```mermaid
flowchart LR
    AddURI["addCodeshare()"] --> Validate["Validate URI format"]
    Validate --> Queue["codeshareQueue.push(uri)"]
    Queue --> Save["localStorage.setItem(QUEUE_KEY)"]
    Save --> Render["renderCodeshareQueue()"]
    
    User["User clicks<br/>'Spawn & Run'"] --> Collect["Collect editor script<br/>+ codeshare_uris"]
    Collect --> API["POST /api/spawn_and_run"]
    API --> Loop["For each URI:<br/>fetch_codeshare_script(uri)"]
    Loop --> Concat["Concatenate all scripts"]
    Concat --> Inject["spawn_and_run_with_payload()"]
```

**Diagram: CodeShare Queue Workflow**

The `doSpawnAndRun()` function at [frida_ui/static/script.js:667-701]() passes the entire `codeshareQueue` array to the backend, which:

1. Fetches each script from codeshare.frida.re via [frida_ui/modules/codeshare.py]()
2. Concatenates them with the editor script at [frida_ui/server.py:122-137]()
3. Injects the combined payload before process resume

The queue persists in localStorage and survives page reloads, but is **not** cleared after use (allowing repeated spawn operations with the same script set).

Sources: [frida_ui/static/script.js:667-679](), [frida_ui/static/script.js:994-1027](), [frida_ui/server.py:117-144]()

## Workflow Error Recovery

Common failure scenarios and recovery mechanisms:

| Scenario | Detection | Recovery | Code Location |
|----------|-----------|----------|---------------|
| **Session dies** | `GET /api/session/{id}/alive` returns `false` | Clear session state, stop polling, call `updateSessionUI()` | [frida_ui/static/script.js:796-807]() |
| **Device disconnects** | `FridaError` on API call | Show alert, call `loadDevices()` to refresh list | [frida_ui/static/script.js:256-258]() |
| **Script injection fails** | `FridaError` from `create_script()` | Log error to console, don't add to `scriptIds[]` | [frida_ui/static/script.js:772-780]() |
| **Attach fails (process not found)** | `FridaError` from `attach()` | Clear PID, reset session state, call `loadApps()` | [frida_ui/static/script.js:616-630]() |

The backend raises `FridaError` for all Frida-related failures, which FastAPI converts to HTTP 400 responses. The frontend's `apiCall()` helper extracts the error message and throws a JavaScript `Error`, which workflows catch and display via `alert()` or `logConsole()`.

Sources: [frida_ui/static/script.js:80-93](), [frida_ui/static/script.js:591-750](), [frida_ui/server.py:86-92](), [frida_ui/modules/frida_manager.py:12-13]()

---

# Page: Device and Application Discovery

# Device and Application Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/index.html](frida_ui/static/index.html)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



This document explains how frida-ui discovers, manages, and displays Frida devices (both local and remote) and enumerates applications on those devices. It covers the device connection lifecycle, application listing strategies, the user interface for browsing devices/apps, and state persistence mechanisms.

For information about what happens after an application is selected (attaching, spawning, script injection), see [Session Lifecycle Management](#5.2).

---

## Overview

Device and application discovery is the first step in the frida-ui workflow. The system must:

1. **Enumerate devices**: Discover all available Frida devices (USB-connected phones, local system, remote servers)
2. **Manage remote connections**: Allow users to add/remove remote frida-server instances
3. **List applications**: For each device, enumerate installed applications and their running status
4. **Provide search/filter**: Enable users to quickly find target applications from potentially hundreds of entries
5. **Persist selections**: Remember device and application choices across browser sessions

The discovery system operates on-demand through explicit refresh actions and is cached to minimize overhead. Remote device connections are managed separately from local device enumeration.

---

## Device Discovery Architecture

### Device Enumeration Flow

```mermaid
sequenceDiagram
    participant User
    participant Browser as "Browser<br/>(script.js)"
    participant API as "FastAPI<br/>(server.py)"
    participant FM as "FridaManager<br/>(frida_manager.py)"
    participant Frida as "Frida Library"
    participant FS as "frida-server<br/>(Local/Remote)"
    
    User->>Browser: "Page Load / Click Refresh"
    Browser->>API: "GET /api/devices"
    API->>FM: "list_devices()"
    
    FM->>FM: "Lock sessions dict"
    Note over FM: "Extract active device IDs<br/>and remote device IDs"
    
    FM->>Frida: "frida.enumerate_devices()"
    Frida->>FS: "Query available devices"
    FS-->>Frida: "Device list"
    Frida-->>FM: "[Device objects]"
    
    loop "For each Device"
        FM->>Frida: "device.query_system_parameters()"
        Frida->>FS: "Get system info"
        FS-->>Frida: "{platform, arch, os, api-level...}"
        Frida-->>FM: "parameters dict"
        
        FM->>Frida: "device.icon"
        Frida-->>FM: "Raw RGBA bytes"
        
        FM->>FM: "Build device_info dict<br/>{id, name, type, icon,<br/>can_disconnect, parameters}"
    end
    
    FM->>FM: "Sort devices by:<br/>1. Active sessions<br/>2. Type (remote, usb, other)"
    FM-->>API: "[{device_info...}]"
    API-->>Browser: "JSON array of devices"
    
    Browser->>Browser: "Update deviceCache<br/>Populate #devices dropdown<br/>Restore selection from localStorage"
    Browser->>Browser: "updateDisconnectButton()<br/>loadApps()"
```

**Sources**: [frida_ui/server.py:36-38](), [frida_ui/modules/frida_manager.py:83-123](), [frida_ui/static/script.js:213-262]()

### Device Data Structure

Each device in the system is represented by a comprehensive information object:

| Field | Type | Description | Source |
|-------|------|-------------|--------|
| `id` | `str` | Unique Frida device identifier | `device.id` |
| `name` | `str` | Human-readable device name | `device.name` |
| `type` | `str` | Device type: "local", "usb", "remote" | `str(device.type)` |
| `icon` | `str` (JSON) | Device icon as JSON-serialized RGBA byte array (16×16) | `json.dumps(list(device.icon["image"]))` |
| `can_disconnect` | `bool` | True if this is a removable remote connection | Tracked in `remote_devices` |
| `parameters` | `dict` | System parameters: platform, arch, os, api-level, access | `device.query_system_parameters()` |

**Sources**: [frida_ui/modules/frida_manager.py:94-106]()

### Device Sorting Logic

Devices are sorted to prioritize the most relevant ones:

```python
def sort_key(d):
    # 1. Active session? (0=Yes, 1=No)
    k1 = 0 if d["id"] in active_ids else 1
    # 2. Type? (0=Remote, 1=USB, 2=Other)
    if d["type"] == "remote":
        k2 = 0
    elif d["type"] == "usb":
        k2 = 1
    else:
        k2 = 2
    return (k1, k2)
```

This ensures:
1. Devices with active sessions appear first
2. Among devices at the same activity level, remote devices come first, then USB, then other types

**Sources**: [frida_ui/modules/frida_manager.py:110-121]()

---

## Remote Device Management

### Adding Remote Devices

Remote devices (frida-server instances running on the network) are added through a dedicated workflow:

```mermaid
graph TB
    User["User Action:<br/>Click '+ Remote' button"]
    ShowForm["toggleRemoteForm()<br/>Display input form"]
    UserInput["User enters:<br/>- host: IP/hostname<br/>- port: default 27042"]
    ClickConnect["Click 'Connect' button"]
    
    Validate["Validate host not empty"]
    APICall["POST /api/devices/remote<br/>{host, port}"]
    Backend["add_remote_device(host, port)"]
    
    FridaAddRemote["frida.get_device_manager()<br/>.add_remote_device(address)"]
    FridaVerify["device.query_system_parameters()<br/>Verify connection"]
    
    StoreDev["Store in remote_devices dict<br/>{device_id: {host, port, device}}"]
    ReturnInfo["Return device_info<br/>{id, name, type, host, port, is_remote}"]
    
    UpdateUI["closeRemoteForm()<br/>loadDevices()<br/>Select new device<br/>loadApps()"]
    
    ErrorHandler["Display error alert<br/>Show in console"]
    
    User --> ShowForm
    ShowForm --> UserInput
    UserInput --> ClickConnect
    ClickConnect --> Validate
    
    Validate -->|"Valid"| APICall
    Validate -->|"Empty host"| ErrorHandler
    
    APICall --> Backend
    Backend --> FridaAddRemote
    FridaAddRemote --> FridaVerify
    
    FridaVerify -->|"Success"| StoreDev
    FridaVerify -->|"Connection failed"| ErrorHandler
    
    StoreDev --> ReturnInfo
    ReturnInfo --> UpdateUI
```

**Sources**: [frida_ui/static/script.js:143-171](), [frida_ui/server.py:46-53](), [frida_ui/modules/frida_manager.py:27-56]()

### Connection Verification

When adding a remote device, the system performs a verification step:

```python
# After adding the device, verify connection
try:
    device.query_system_parameters()
except Exception as e:
    dm.remove_remote_device(address)
    raise Exception(f"Connection failed: {e}")
```

This prevents stale or unreachable device entries from remaining in the device list.

**Sources**: [frida_ui/modules/frida_manager.py:38-42]()

### Removing Remote Devices

```mermaid
sequenceDiagram
    participant User
    participant UI as "script.js"
    participant API as "server.py"
    participant FM as "FridaManager"
    participant Frida as "Frida Library"
    
    User->>UI: "Click disconnect button"
    UI->>UI: "Check dataset.isRemote === 'true'"
    UI->>User: "Confirm dialog"
    User->>UI: "Confirm"
    
    UI->>API: "DELETE /api/devices/remote/{device_id}"
    API->>FM: "remove_remote_device(device_id)"
    
    FM->>FM: "Lookup device in remote_devices<br/>Extract host:port"
    FM->>Frida: "get_device_manager()<br/>.remove_remote_device(address)"
    Frida-->>FM: "Success/Error"
    
    FM->>FM: "Pop device_id from remote_devices<br/>(even if Frida removal fails)"
    FM-->>API: "True"
    API-->>UI: "{ok: true}"
    
    UI->>UI: "logConsole('System', 'Disconnected')<br/>loadDevices()"
```

**Sources**: [frida_ui/static/script.js:185-209](), [frida_ui/server.py:56-62](), [frida_ui/modules/frida_manager.py:58-81]()

### Disconnect Button Visibility

The disconnect button is dynamically shown/hidden based on whether the selected device is remote:

```javascript
function updateDisconnectButton() {
    const selectedOption = els.devices.options[els.devices.selectedIndex];
    const disconnectBtn = els.disconnectRemoteBtn;
    if (selectedOption && selectedOption.dataset.isRemote === 'true') {
        disconnectBtn.classList.remove('hidden');
    } else {
        disconnectBtn.classList.add('hidden');
    }
}
```

The `isRemote` data attribute is set during device rendering based on the `can_disconnect` field.

**Sources**: [frida_ui/static/script.js:174-182](), [frida_ui/static/script.js:233]()

---

## Application Discovery

### Application Enumeration Strategy

Application discovery uses a tiered approach with fallback mechanisms:

```mermaid
graph TB
    Start["get_device_by_id(device_id)"]
    TryEnum["Try device.enumerate_applications()"]
    
    Success["Success: Installed apps list"]
    BuildAppList["Build apps[] with:<br/>{identifier, name, pid: None}"]
    
    Fail["Exception: Method not available"]
    EmptyList["apps = []"]
    
    EnumProc["device.enumerate_processes()"]
    AttachPID["Loop processes:<br/>Match by name/identifier<br/>Set app['pid']"]
    
    NoApps{"apps is empty?"}
    Heuristic["Infer apps from processes:<br/>if '.' in name OR name[0].isupper()<br/>Add to apps list with pid"]
    
    Dedupe["Deduplicate by identifier<br/>Keep first occurrence"]
    Return["Return apps[]"]
    
    Start --> TryEnum
    TryEnum -->|"Available"| Success
    TryEnum -->|"Not available"| Fail
    
    Success --> BuildAppList
    Fail --> EmptyList
    
    BuildAppList --> EnumProc
    EmptyList --> EnumProc
    
    EnumProc --> AttachPID
    AttachPID --> NoApps
    
    NoApps -->|"Yes"| Heuristic
    NoApps -->|"No"| Dedupe
    
    Heuristic --> Dedupe
    Dedupe --> Return
```

**Sources**: [frida_ui/modules/frida_manager.py:138-197]()

### Preferred Method: `enumerate_applications()`

On mobile devices (Android, iOS), Frida provides `device.enumerate_applications()` which returns a list of installed applications. Each application object has:

- `identifier`: Package name (e.g., "com.example.app")
- `name`: Display name (e.g., "Example App")

The manager extracts these fields with defensive fallbacks:

```python
for a in installed:
    apps.append({
        "identifier": getattr(a, "identifier", getattr(a, "name", None) or str(a)),
        "name": getattr(a, "name", getattr(a, "identifier", None) or str(a)),
        "pid": None,
    })
```

**Sources**: [frida_ui/modules/frida_manager.py:150-163]()

### PID Attachment

After building the applications list, the system attaches PID information by cross-referencing with running processes:

```python
procs = d.enumerate_processes()
for p in procs:
    for app in apps:
        if (p.name == app["identifier"] 
            or p.name == app["name"] 
            or app["identifier"] in p.name):
            app["pid"] = p.pid
            break
```

This allows the UI to display a "Running" badge and enables the "Attach" action for running apps.

**Sources**: [frida_ui/modules/frida_manager.py:169-179]()

### Fallback Heuristic

On devices without `enumerate_applications()` (e.g., desktop systems), the system infers applications from the process list:

```python
if not apps:
    for p in procs:
        # heuristic: package-like names or capitalized names often represent apps
        if "." in p.name or (p.name and p.name[0].isupper()):
            apps.append({"identifier": p.name, "name": p.name, "pid": p.pid})
```

This heuristic catches:
- Package-style identifiers: "com.example.app"
- Capitalized executables: "Firefox", "Chrome", "Calculator"

**Sources**: [frida_ui/modules/frida_manager.py:181-187]()

### Deduplication

Since the same application might be matched multiple times, the final step deduplicates by identifier:

```python
seen = {}
for a in apps:
    if a["identifier"] not in seen:
        seen[a["identifier"]] = a
return list(seen.values())
```

**Sources**: [frida_ui/modules/frida_manager.py:193-197]()

---

## Frontend Discovery Implementation

### Application Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "script.js"
    participant DOM
    participant API as "server.py"
    participant LS as "localStorage"
    
    User->>UI: "Device selected / Refresh clicked"
    UI->>UI: "setLoading(refreshApps, true)"
    UI->>DOM: "appList.innerHTML = 'Loading...'"
    UI->>DOM: "appSearch.disabled = true"
    
    par "Parallel Requests"
        UI->>API: "GET /api/devices/{devId}/apps"
        and
        UI->>UI: "updateDeviceInfo(devId)"
    end
    
    API-->>UI: "[{identifier, name, pid}...]"
    UI->>UI: "allApps = response"
    
    alt "selectedApp exists"
        UI->>UI: "Find selectedApp in new allApps<br/>Update selectedApp object<br/>Update sessionPid text"
    end
    
    UI->>UI: "renderApps()"
    UI->>LS: "Get APP_LIST_SCROLL_KEY"
    
    UI->>DOM: "Create app-item divs<br/>Apply filter<br/>Set .active class<br/>Restore scroll position"
    
    UI->>UI: "setLoading(refreshApps, false)"
    UI->>DOM: "appSearch.disabled = false"
```

**Sources**: [frida_ui/static/script.js:264-304]()

### Application Rendering and Filtering

The `renderApps()` function applies client-side search filtering:

```javascript
const filter = els.appSearch.value.toLowerCase();
const filtered = allApps.filter(a =>
    a.name.toLowerCase().includes(filter) ||
    a.identifier.toLowerCase().includes(filter)
);
```

For each filtered app, an `app-item` div is created with:
- App name (`app-name` span)
- App identifier (`app-id` span)
- Running badge if `app.pid` is present
- Active state if this app is currently selected
- Click handler calling `selectApp(app)`

**Sources**: [frida_ui/static/script.js:306-338]()

### Application Selection

```mermaid
stateDiagram-v2
    [*] --> NoSelection: "Page Load"
    
    NoSelection --> AppSelected: "User clicks app"
    AppSelected --> DifferentApp: "User clicks different app"
    DifferentApp --> AppSelected
    AppSelected --> NoSelection: "deselectApp() / ESC key"
    
    state AppSelected {
        [*] --> StopPreviousPolling: "Check if switching apps"
        StopPreviousPolling --> UpdateSelectedApp: "selectedApp = app"
        UpdateSelectedApp --> SaveToLocalStorage
        SaveToLocalStorage --> UpdateUI: "renderApps()<br/>Show sessionView<br/>Hide emptyState"
        UpdateUI --> RestoreConsole: "restoreConsoleForApp()"
        RestoreConsole --> UpdateSessionUI: "updateSessionUI()"
        UpdateSessionUI --> ResumePoll: "if session exists,<br/>pollMessages()"
        ResumePoll --> [*]
    }
```

**Sources**: [frida_ui/static/script.js:341-505]()

When an app is selected:

1. **Stop previous polling**: If switching apps, clear the previous app's `pollInterval`
2. **Update state**: Set `selectedApp = app`
3. **Persist**: Save to `localStorage` with device ID and identifier
4. **Update UI**: Mark app as active, show session view, hide empty state
5. **Restore console**: Display cached console logs for this app
6. **Resume polling**: If there's an active session, restart the message polling loop

**Sources**: [frida_ui/static/script.js:341-505]()

---

## Device Information Panel

### Device Info Display

The device information panel shows detailed system parameters:

```mermaid
graph LR
    DeviceCache["deviceCache[devId]"]
    Parameters["device.parameters"]
    
    Render["_renderIcon(icon)<br/>Create 16x16 canvas<br/>Render RGBA bytes<br/>Convert to dataURL"]
    
    BuildHTML["HTML table with:<br/>- Device ID<br/>- Platform<br/>- Architecture<br/>- OS name & version<br/>- API level<br/>- Access level<br/>- Other parameters"]
    
    Panel["#deviceInfo element"]
    
    DeviceCache --> Parameters
    DeviceCache --> Render
    Parameters --> BuildHTML
    Render --> BuildHTML
    BuildHTML --> Panel
```

**Sources**: [frida_ui/static/script.js:382-472]()

### Icon Rendering

Device icons are transmitted as JSON-serialized RGBA byte arrays and rendered client-side:

```javascript
function _renderIcon(rawByteString) {
    const arr = JSON.parse(rawByteString);
    const bytes = new Uint8ClampedArray(arr);
    
    if (bytes.length !== 16 * 16 * 4) {
        return null; // Invalid icon size
    }
    
    const canvas = document.createElement('canvas');
    canvas.width = 16;
    canvas.height = 16;
    const ctx = canvas.getContext('2d');
    const imageData = new ImageData(bytes, 16, 16);
    ctx.putImageData(imageData, 0, 0);
    const dataUrl = canvas.toDataURL("image/png");
    canvas.remove();
    
    return dataUrl;
}
```

**Sources**: [frida_ui/static/script.js:384-402]()

### Displayed Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| Platform | OS platform | "android", "ios", "linux", "windows" |
| Architecture | CPU architecture | "arm64", "x86_64", "arm" |
| OS Name | Operating system name | "Android", "iOS" |
| OS Version | OS version string | "13", "16.4" |
| API Level | Android API level | "33" (Android 13) |
| Access | Permission level | "full", "jailed" |

**Sources**: [frida_ui/static/script.js:418-467]()

---

## State Persistence

### LocalStorage Keys

The discovery system persists state across browser sessions:

| Key | Purpose | Value Format |
|-----|---------|--------------|
| `frida-ui-selected-device` | Currently selected device ID | String (device ID) |
| `frida-ui-selected-app` | Currently selected app | JSON: `{device, identifier}` |
| `frida-ui-app-search` | Search filter text | String |
| `frida-ui-app-list-scroll` | Scroll position of app list | String (number) |

**Sources**: [frida_ui/static/script.js:12-16]()

### Device Selection Restoration

On page load, the system attempts to restore the previously selected device:

```javascript
try {
    const savedDevice = localStorage.getItem(SELECTED_DEVICE_KEY);
    if (savedDevice) {
        const found = Array.from(els.devices.options).find(o => o.value === savedDevice);
        if (found) els.devices.value = savedDevice;
    } else {
        // Fallback to SELECTED_APP_KEY
        const raw = localStorage.getItem(SELECTED_APP_KEY);
        if (raw) {
            const obj = JSON.parse(raw);
            if (obj && obj.device) {
                const found = Array.from(els.devices.options).find(o => o.value === obj.device);
                if (found) els.devices.value = obj.device;
            }
        }
    }
} catch (e) { /* ignore */ }
```

This provides a seamless experience where users don't need to reselect their target device on every page load.

**Sources**: [frida_ui/static/script.js:237-253]()

### Application Selection Restoration

When an app is selected, both device and app information are persisted:

```javascript
localStorage.setItem(SELECTED_APP_KEY, JSON.stringify({
    device: els.devices.value,
    identifier: app.identifier
}));
localStorage.setItem(SELECTED_DEVICE_KEY, els.devices.value);
```

**Sources**: [frida_ui/static/script.js:478-485]()

### Scroll Position Persistence

The app list scroll position is saved to maintain visual context:

```javascript
// On scroll
els.appList.addEventListener('scroll', function () {
    const scrollTop = els.appList.scrollTop;
    localStorage.setItem(APP_LIST_SCROLL_KEY, scrollTop);
});

// On render
const savedScroll = scrollTop || parseInt(localStorage.getItem(APP_LIST_SCROLL_KEY) || '0');
els.appList.scrollTop = savedScroll;
```

**Sources**: [frida_ui/static/script.js:336-337](), [frida_ui/static/script.js:1287-1290]()

---

## UI Component Reference

### Device Controls (Header)

Located in `index.html`, the device controls section contains:

- **`#devices`**: Dropdown (select) element populated with device options
- **`#refreshDevices`**: Button to reload device list
- **`#disconnectRemoteBtn`**: Button to disconnect from selected remote device (hidden by default)
- **`#toggleRemoteBtn`**: Button to show/hide remote device connection form
- **`#remoteForm`**: Form container with:
  - `#remoteHost`: Input for IP/hostname
  - `#remotePort`: Input for port (default 27042)
  - `#connectRemoteBtn`: Submit button
  - `#cancelRemoteBtn`: Close form button

**Sources**: [frida_ui/static/index.html:15-38]()

### Application Sidebar

The sidebar contains:

- **`#appSearch`**: Search input for filtering applications
- **`#refreshApps`**: Button to reload application list
- **`#appList`**: Scrollable container for application items

Each application item (`.app-item`) displays:
- App name (`.app-name`)
- App identifier (`.app-id`)
- Running badge (`.badge.running`) if PID exists

**Sources**: [frida_ui/static/index.html:52-60]()

### Device Information Panel

Displayed in the empty state when no app is selected:

- **`#deviceInfo`**: Container showing device details table
- Rendered with icon, device ID, platform, architecture, OS, API level, access level

**Sources**: [frida_ui/static/index.html:65-67]()

---

## API Endpoint Reference

### `GET /api/devices`

Returns list of all available Frida devices.

**Response**:
```json
[
  {
    "id": "local",
    "name": "Local System",
    "type": "local",
    "icon": "[...]",
    "can_disconnect": false,
    "parameters": {
      "platform": "linux",
      "arch": "x86_64",
      "os": {"name": "Linux", "version": "6.1.0"}
    }
  }
]
```

**Sources**: [frida_ui/server.py:36-38]()

### `POST /api/devices/remote`

Add a remote device connection.

**Request**:
```json
{
  "host": "192.168.1.100",
  "port": 27042
}
```

**Response**:
```json
{
  "id": "tcp@192.168.1.100:27042",
  "name": "Android Device",
  "type": "remote",
  "host": "192.168.1.100",
  "port": 27042,
  "is_remote": true
}
```

**Sources**: [frida_ui/server.py:46-53]()

### `DELETE /api/devices/remote/{device_id}`

Remove a remote device connection.

**Response**:
```json
{
  "ok": true
}
```

**Sources**: [frida_ui/server.py:56-62]()

### `GET /api/devices/{device_id}/apps`

List applications on the specified device.

**Response**:
```json
[
  {
    "identifier": "com.example.app",
    "name": "Example App",
    "pid": 12345
  },
  {
    "identifier": "com.other.app",
    "name": "Other App",
    "pid": null
  }
]
```

**Sources**: [frida_ui/server.py:73-78]()

### `GET /api/devices/{device_id}/processes`

List running processes on the specified device.

**Response**:
```json
[
  {
    "pid": 1234,
    "name": "system_server"
  }
]
```

**Sources**: [frida_ui/server.py:65-70]()

---

# Page: Session Lifecycle Management

# Session Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

This page details how Frida sessions are created, monitored, and terminated in frida-ui. A session represents an active connection between the frontend, the backend, and a running process on a target device through Frida's instrumentation framework. This page covers:

- The three session initiation modes: **attach**, **spawn**, and **spawn_and_run**
- Session state tracking in both frontend (`appSessions`) and backend (`FridaManager.sessions`)
- The polling mechanism that monitors session liveness and retrieves messages
- Session termination through detach and kill operations

For information about script injection and execution within an active session, see [Script Injection and Execution](#5.3). For details about message handling and console output, see [Message Handling and Console Output](#5.4).

---

## Session State Model

Sessions are tracked in two locations: the browser's `appSessions` object and the backend's `FridaManager.sessions` dictionary.

### Frontend Session State

The frontend maintains per-application session state in the `appSessions` global object:

```javascript
appSessions = {
  "com.example.app": {
    sessionId: "uuid-string",
    scriptIds: ["script-uuid-1", "script-uuid-2"],
    consoleLog: [{time, source, text}, ...],
    pollInterval: timeoutId
  }
}
```

This structure is defined at [frida_ui/static/script.js:4]() and initialized by `ensureAppSession()` at [frida_ui/static/script.js:108-119](). Each application identifier maps to an object containing:

| Field | Type | Purpose |
|-------|------|---------|
| `sessionId` | string or null | UUID of the active Frida session |
| `scriptIds` | array | List of script UUIDs injected into this session |
| `consoleLog` | array | Stored console messages for this app |
| `pollInterval` | timeout ID or null | Reference to the active polling timer |

### Backend Session State

The backend `FridaManager` class maintains session state in its `sessions` dictionary:

```python
self.sessions = {
  "session-uuid": {
    "device": "device-id",
    "session": <frida.Session object>,
    "pid": 12345
  }
}
```

Defined at [frida_ui/modules/frida_manager.py:21](), this dictionary maps session UUIDs to objects containing the Frida `Session` instance, the associated device ID, and the process ID. Access to this dictionary is protected by `self.lock` (a `threading.Lock`) at [frida_ui/modules/frida_manager.py:25]() to ensure thread-safety during concurrent API requests and asynchronous Frida callbacks.

**Sources:** [frida_ui/static/script.js:4](), [frida_ui/static/script.js:108-119](), [frida_ui/modules/frida_manager.py:19-25]()

---

## Session Initiation Modes

Frida-UI supports three distinct session initiation workflows, each suited to different instrumentation scenarios.

### Mode 1: Attach

**Attach** connects to an already-running process. The user selects an app with an active PID, and Frida attaches to that existing process without spawning a new one.

#### Frontend Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "script.js"
    participant API as "POST /api/attach"
    participant FM as "FridaManager.attach()"
    participant Frida as "frida.Device"
    
    User->>UI: "Click Attach button"
    UI->>UI: "doAttach() [591-634]"
    UI->>UI: "setLoading(attachBtn, true)"
    UI->>API: "{device_id, target: pid}"
    API->>FM: "attach(device_id, target)"
    FM->>FM: "Resolve PID from target"
    FM->>Frida: "device.attach(pid)"
    Frida-->>FM: "Session object"
    FM->>FM: "Generate session_id (UUID)"
    FM->>FM: "sessions[session_id] = {device, session, pid}"
    FM-->>API: "{session_id, pid}"
    API-->>UI: "{session_id, pid}"
    UI->>UI: "startSession(sid, name, pid)"
    UI->>UI: "appSession.sessionId = sid"
    UI->>UI: "updateSessionUI()"
    UI->>UI: "pollMessages()"
```

The attach flow begins when the user clicks the "Attach" button (visible when `selectedApp.pid` is set). The `doAttach()` function at [frida_ui/static/script.js:591-634]() sends a POST request to `/api/attach` with the device ID and target PID. The backend's `attach()` endpoint at [frida_ui/server.py:86-92]() delegates to `FridaManager.attach()` at [frida_ui/modules/frida_manager.py:199-226]().

The backend resolves the target to a PID (supporting both numeric PIDs and process names), calls `device.attach(pid)`, generates a unique session ID, and stores the session information. Upon receiving the response, the frontend calls `startSession()` at [frida_ui/static/script.js:524-533]() to update local state and begin polling.

**Sources:** [frida_ui/static/script.js:591-634](), [frida_ui/server.py:86-92](), [frida_ui/modules/frida_manager.py:199-226]()

### Mode 2: Spawn

**Spawn** launches an application in a suspended state, attaches to it, and then resumes execution. This mode is useful when you need to instrument an app from startup but don't need to inject scripts before execution begins.

#### Backend Implementation

The `spawn_and_attach()` method at [frida_ui/modules/frida_manager.py:227-256]() implements this workflow:

1. Call `device.spawn(identifier)` to launch the app in suspended state
2. Call `device.attach(pid)` to establish a Frida session
3. Store session metadata in `self.sessions`
4. Call `device.resume(pid)` to allow the process to execute

The frontend `doSpawn()` function at [frida_ui/static/script.js:636-665]() mirrors the attach flow but uses the `/api/spawn` endpoint at [frida_ui/server.py:100-107](). After receiving the session ID and PID, it updates the UI to show the "Running" badge and initiates polling.

**Sources:** [frida_ui/static/script.js:636-665](), [frida_ui/server.py:100-107](), [frida_ui/modules/frida_manager.py:227-256]()

### Mode 3: Spawn and Run

**Spawn and Run** is the most sophisticated mode, combining spawning, script injection, and CodeShare queue processing into a single atomic operation. This ensures scripts are loaded **before** the process resumes, allowing instrumentation of initialization code.

#### Complete Flow with CodeShare Integration

```mermaid
graph TB
    subgraph "Frontend [script.js]"
        A["doSpawnAndRun() [667-701]"]
        B["Collect scriptArea.value"]
        C["Collect codeshareQueue"]
        D["POST /api/spawn_and_run"]
        E["startSession()"]
        F["appSession.scriptIds.push()"]
        
        A-->B
        A-->C
        B-->D
        C-->D
        D-->E
        E-->F
    end
    
    subgraph "Backend [server.py]"
        G["spawn_and_run() endpoint [117-144]"]
        H["Fetch each codeshare_uris[i]"]
        I["fetch_codeshare_script()"]
        J["Concatenate all scripts"]
        K["spawn_and_run_with_payload()"]
        
        G-->H
        H-->I
        I-->J
        J-->K
    end
    
    subgraph "FridaManager [frida_manager.py]"
        L["spawn_and_run_with_payload() [290-319]"]
        M["device.spawn(identifier)"]
        N["device.attach(pid)"]
        O["create_script(session_id, final_script)"]
        P["Wrap with console_forwarder"]
        Q["session.create_script()"]
        R["script.load()"]
        S["device.resume(pid)"]
        
        L-->M
        M-->N
        N-->O
        O-->P
        P-->Q
        Q-->R
        R-->S
    end
    
    D-->G
    K-->L
```

The critical difference in this mode is the **ordering of operations**. The `spawn_and_run_with_payload()` method at [frida_ui/modules/frida_manager.py:290-319]() performs the following sequence:

1. **Spawn** the process (suspended)
2. **Attach** to the spawned PID
3. **Create and load** the script (before resume)
4. **Resume** the process

This ensures the injected script is active from the very first instruction of the target process. The script creation at [frida_ui/modules/frida_manager.py:310]() automatically wraps the user's code with the `console_forwarder` (defined at [frida_ui/modules/frida_manager.py:371-388]()) to intercept `console.log()` calls and forward them as Frida messages.

When CodeShare URIs are present in the queue, the backend's `spawn_and_run()` endpoint at [frida_ui/server.py:117-144]() fetches each script, concatenates them with the editor script, and passes the combined payload to `spawn_and_run_with_payload()`.

**Sources:** [frida_ui/static/script.js:667-701](), [frida_ui/server.py:117-144](), [frida_ui/modules/frida_manager.py:290-319](), [frida_ui/modules/frida_manager.py:371-388]()

---

## Session Monitoring and Liveness

Once a session is established, the frontend continuously monitors it through the `pollMessages()` loop.

### The pollMessages Loop

```mermaid
graph TB
    A["pollMessages() [789-872]"]
    B["GET /api/session/:id/alive"]
    C{"alive == true?"}
    D["Clear session state"]
    E["updateSessionUI()"]
    F["loadApps()"]
    G{"scriptIds.length > 0?"}
    H["For each scriptId"]
    I["GET /api/scripts/:id/messages?clear=true"]
    J["Process messages"]
    K["logConsole()"]
    L["setTimeout(pollMessages, 1000)"]
    
    A-->B
    B-->C
    C--No-->D
    D-->E
    E-->F
    C--Yes-->G
    G--No-->L
    G--Yes-->H
    H-->I
    I-->J
    J-->K
    K-->L
    L-->A
```

The `pollMessages()` function at [frida_ui/static/script.js:789-872]() runs in a continuous loop with a 1-second interval. Each iteration:

1. **Checks session liveness** via `GET /api/session/{session_id}/alive` at [frida_ui/server.py:147-154]()
2. If the session is dead (process no longer running), clears local state and updates UI
3. **Fetches new messages** for each script via `GET /api/scripts/{script_id}/messages?clear=true`
4. Processes and displays messages in the console
5. Schedules the next poll with `setTimeout(pollMessages, 1000)`

The `pollInterval` timeout ID is stored in `appSession.pollInterval` at [frida_ui/static/script.js:814]() and [frida_ui/static/script.js:870](), allowing the loop to be stopped when switching apps or terminating sessions.

### Backend Liveness Check

The `is_session_alive()` method at [frida_ui/modules/frida_manager.py:413-431]() determines liveness by:

1. Retrieving the session's device ID and PID from `self.sessions`
2. Enumerating all processes on that device
3. Checking if the PID still exists in the process list

This approach is more reliable than relying solely on Frida's session object, as it handles cases where the process crashes or is killed externally.

**Sources:** [frida_ui/static/script.js:789-872](), [frida_ui/server.py:147-154](), [frida_ui/modules/frida_manager.py:413-431]()

---

## Session Termination

Sessions can be terminated in two ways: **detach** (disconnect from the process without killing it) or **kill** (forcefully terminate the process).

### Detach Operation

Detaching gracefully disconnects from the target process while leaving it running.

#### Frontend Detach Flow

The `detach()` function at [frida_ui/static/script.js:703-722]() performs:

```javascript
1. POST /api/detach with session_id
2. Clear appSession.sessionId
3. Clear appSession.scriptIds
4. Stop polling: clearTimeout(pollInterval)
5. updateSessionUI() to show attach/spawn buttons again
```

#### Backend Detach Implementation

The `FridaManager.detach()` method at [frida_ui/modules/frida_manager.py:321-331]() calls `session.detach()` on the Frida session object and removes the session from `self.sessions`. The `finally` block ensures cleanup occurs even if detachment fails.

**Sources:** [frida_ui/static/script.js:703-722](), [frida_ui/server.py:201-207](), [frida_ui/modules/frida_manager.py:321-331]()

### Kill Operation

Killing terminates the target process forcefully and cleans up all associated session state.

#### Kill Process with Session Cleanup

The `killApp()` function at [frida_ui/static/script.js:724-751]() first prompts for confirmation, then sends a POST request to `/api/kill` with the device ID and PID. The backend's `kill_process()` method at [frida_ui/modules/frida_manager.py:333-357]() performs:

1. Call `device.kill(pid)` to terminate the process
2. Scan `self.sessions` for any sessions with matching PID and device
3. Detach and remove those sessions
4. Handle `ProcessNotFoundError` gracefully (process already terminated)

The frontend then updates the UI to clear the PID, reset session state, and refresh the app list to remove the "Running" badge.

| Operation | Process State After | Session State | UI State |
|-----------|---------------------|---------------|----------|
| Detach | Running | Cleared | Shows Attach button |
| Kill | Terminated | Cleared | Shows Spawn button |

**Sources:** [frida_ui/static/script.js:724-751](), [frida_ui/server.py:215-222](), [frida_ui/modules/frida_manager.py:333-357]()

---

## Session State Transitions

The following diagram illustrates the complete session lifecycle and state transitions:

```mermaid
stateDiagram-v2
    [*] --> NoSession: "App selected"
    
    NoSession --> Attaching: "doAttach() [591]"
    NoSession --> Spawning: "doSpawn() [636]"
    NoSession --> SpawningWithScript: "doSpawnAndRun() [667]"
    
    Attaching --> ActiveSession: "Session created"
    Spawning --> ActiveSession: "Session created"
    SpawningWithScript --> ActiveSession: "Session created + script loaded"
    
    ActiveSession --> Polling: "pollMessages() starts [789]"
    Polling --> Polling: "1 second interval"
    
    Polling --> SessionDead: "alive == false"
    SessionDead --> NoSession: "Clear state, updateSessionUI()"
    
    ActiveSession --> Detaching: "detach() [703]"
    Detaching --> NoSession: "Session cleared"
    
    ActiveSession --> Killing: "killApp() [724]"
    Killing --> NoSession: "Process terminated"
    
    NoSession --> [*]: "App deselected"
```

### State Synchronization Points

When switching between apps, the `selectApp()` function at [frida_ui/static/script.js:341-352]() ensures proper cleanup by:

1. Stopping the previous app's poll interval with `clearTimeout()`
2. Calling `continueSelectApp()` to set the new `selectedApp`
3. Restoring console logs from `appSession.consoleLog`
4. Resuming polling if the new app has an active session

This design allows users to switch between multiple instrumented apps without losing session state or console history for any of them.

**Sources:** [frida_ui/static/script.js:341-352](), [frida_ui/static/script.js:474-505](), [frida_ui/static/script.js:507-521]()

---

## Error Handling and Recovery

### Session Death Detection

If `pollMessages()` detects that a session is no longer alive at [frida_ui/static/script.js:796-807](), it:

1. Logs "Session ended (process not running)" to the console
2. Nullifies `sessionId` and clears `scriptIds`
3. Cancels the polling interval
4. Calls `updateSessionUI()` to revert button states
5. Calls `loadApps()` to refresh the process list

This same cleanup is performed if message fetching fails repeatedly at [frida_ui/static/script.js:851-863](), with an additional liveness check to confirm the session is dead before clearing state.

### Attach Failures

If attachment fails (e.g., the process terminates between app list refresh and attach), the `doAttach()` error handler at [frida_ui/static/script.js:616-631]() clears any stale PID and session state, updates the UI, and refreshes the app list to reflect current reality.

**Sources:** [frida_ui/static/script.js:796-807](), [frida_ui/static/script.js:851-863](), [frida_ui/static/script.js:616-631]()

---

## API Reference

### Session Lifecycle Endpoints

| Endpoint | Method | Request Schema | Response Schema |
|----------|--------|----------------|-----------------|
| `/api/attach` | POST | `{device_id, target}` | `{session_id, pid}` |
| `/api/spawn` | POST | `{device_id, identifier}` | `{session_id, pid}` |
| `/api/spawn_and_run` | POST | `{device_id, identifier, script, codeshare_uris[]}` | `{session_id, pid, script_id}` |
| `/api/session/:id/alive` | GET | - | `{alive: boolean}` |
| `/api/detach` | POST | `{session_id}` | `{ok: true}` |
| `/api/kill` | POST | `{device_id, pid}` | `{ok: true}` |

### Key Frontend Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `doAttach()` | [script.js:591-634]() | Attach to running process |
| `doSpawn()` | [script.js:636-665]() | Spawn app and attach |
| `doSpawnAndRun()` | [script.js:667-701]() | Spawn, inject scripts, and run |
| `detach()` | [script.js:703-722]() | Disconnect from session |
| `killApp()` | [script.js:724-751]() | Terminate process |
| `pollMessages()` | [script.js:789-872]() | Monitor session and fetch messages |
| `startSession()` | [script.js:524-533]() | Initialize session state |
| `updateSessionUI()` | [script.js:536-560]() | Update button visibility |

### Key Backend Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `FridaManager.attach()` | [frida_manager.py:199-226]() | Attach to process by PID/name |
| `FridaManager.spawn_and_attach()` | [frida_manager.py:227-256]() | Spawn and attach |
| `FridaManager.spawn_and_run_with_payload()` | [frida_manager.py:290-319]() | Spawn with script injection |
| `FridaManager.detach()` | [frida_manager.py:321-331]() | Detach from session |
| `FridaManager.kill_process()` | [frida_manager.py:333-357]() | Terminate process |
| `FridaManager.is_session_alive()` | [frida_manager.py:413-431]() | Check session liveness |

**Sources:** All citations listed in the tables above

---

# Page: Script Injection and Execution

# Script Injection and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



This document explains how JavaScript code is injected into target processes, executed, and monitored through the frida-ui system. It covers the complete pipeline from the browser-based code editor to running instrumentation code in the target application.

For information about how messages from injected scripts are handled and displayed, see [Message Handling and Console Output](#5.4). For details on session creation before scripts can be injected, see [Session Lifecycle Management](#5.2).

## Purpose and Scope

This page documents:
- How scripts move from the editor to the target process
- The console forwarding wrapper that intercepts JavaScript console output
- Script creation and loading in Frida sessions
- The spawn_and_run workflow that combines process spawning with immediate script injection
- Integration with the CodeShare queue for multi-script execution
- Script ID generation and tracking across frontend and backend

## Script Injection Flow Overview

The following diagram shows the complete path a script takes from the editor to execution in the target process:

```mermaid
graph TB
    Editor["scriptArea / monacoEditor<br/>(Browser)"]
    RunBtn["Run Script Button<br/>sendScript"]
    SpawnRunBtn["Spawn & Run Button<br/>spawnRunBtn"]
    
    APICall["apiCall()<br/>POST /api/script<br/>or<br/>POST /api/spawn_and_run"]
    
    ServerEndpoint["server.py<br/>create_script()<br/>or<br/>spawn_and_run()"]
    
    CodeShareFetch["codeshare.py<br/>fetch_codeshare_script()"]
    
    FridaCreate["frida_manager.py<br/>create_script()<br/>or<br/>spawn_and_run_with_payload()"]
    
    Wrapper["Console Forwarding Wrapper<br/>(lines 371-388)"]
    
    FridaSession["session.create_script()<br/>(Frida Python API)"]
    
    ScriptLoad["script.load()<br/>(Frida Python API)"]
    
    Target["Injected Script Running<br/>in Target Process"]
    
    Editor --> RunBtn
    Editor --> SpawnRunBtn
    RunBtn --> APICall
    SpawnRunBtn --> APICall
    
    APICall --> ServerEndpoint
    ServerEndpoint --> CodeShareFetch
    CodeShareFetch --> FridaCreate
    ServerEndpoint --> FridaCreate
    
    FridaCreate --> Wrapper
    Wrapper --> FridaSession
    FridaSession --> ScriptLoad
    ScriptLoad --> Target
```

**Sources:** [frida_ui/static/script.js:753-784](), [frida_ui/server.py:162-168](), [frida_ui/server.py:117-144](), [frida_ui/modules/frida_manager.py:359-403]()

## Script Creation Workflow

### From Editor to Backend

When a user clicks the "Run Script" button, the frontend executes the `runScript()` function which collects the script content from either the Monaco editor or the fallback textarea:

| Step | Component | Action |
|------|-----------|--------|
| 1 | script.js | Retrieve code from `monacoEditor.getValue()` or `scriptArea.value` |
| 2 | script.js | Call `apiCall(API.SCRIPT, 'POST', {session_id, script})` |
| 3 | server.py | Receive POST request at `/api/script` endpoint |
| 4 | server.py | Delegate to `frida_mgr.create_script(session_id, script)` |
| 5 | frida_manager.py | Wrap script, create Frida script object, load it |
| 6 | frida_manager.py | Return script_id (UUID) |

The frontend code checks if a session exists and auto-attaches if necessary:

```javascript
// script.js lines 757-767
if (!appSession || !appSession.sessionId) {
    // Auto-attach if possible
    if (selectedApp) {
        if (selectedApp.pid) await doAttach();
        else await doSpawn();
    } else {
        alert("No session active and no app selected.");
        return;
    }
}
```

**Sources:** [frida_ui/static/script.js:753-784](), [frida_ui/server.py:162-168]()

### Backend Script Creation

The `FridaManager.create_script()` method handles the actual injection:

```mermaid
sequenceDiagram
    participant Server as server.py
    participant FM as FridaManager
    participant Frida as Frida Python API
    participant Target as Target Process
    
    Server->>FM: create_script(session_id, script_source)
    FM->>FM: Retrieve session from sessions dict
    FM->>FM: Wrap script with console forwarder
    FM->>Frida: session.create_script(wrapped_source)
    Frida-->>FM: script object
    FM->>FM: Generate script_id (UUID)
    FM->>FM: Initialize message_queues[script_id] = []
    FM->>FM: Register on_message callback
    FM->>Frida: script.load()
    Frida->>Target: Inject and execute script
    FM->>FM: Store in scripts dict
    FM-->>Server: script_id
```

**Sources:** [frida_ui/modules/frida_manager.py:359-403](), [frida_ui/server.py:162-168]()

### Script State Tracking

The system maintains script state in multiple locations:

| Location | Data Structure | Contents |
|----------|----------------|----------|
| FridaManager.scripts | `Dict[str, Any]` | Maps script_id → `{session_id, script}` |
| FridaManager.message_queues | `Dict[str, List[dict]]` | Maps script_id → message list |
| appSessions[app_id].scriptIds | `List[str]` | List of script IDs for this app session |

**Sources:** [frida_ui/modules/frida_manager.py:22-23](), [frida_ui/static/script.js:4]()

## Console Forwarding Mechanism

### Wrapper Implementation

Before any user script is injected, `FridaManager.create_script()` prepends a console forwarding wrapper that intercepts all `console.log`, `console.error`, `console.warn`, and `console.info` calls:

```mermaid
graph LR
    UserCode["User Script Code<br/>console.log('hello')"]
    Wrapper["Console Forwarder<br/>(lines 371-388)"]
    Send["send() to Frida<br/>{ __console: {...} }"]
    Callback["on_message callback<br/>(Python)"]
    Queue["message_queues<br/>[script_id]"]
    
    Wrapper --> UserCode
    UserCode --> Send
    Send --> Callback
    Callback --> Queue
```

The wrapper replaces native console methods with custom implementations that use Frida's `send()` function:

**Wrapper Structure** (from [frida_manager.py:371-388]()):

```javascript
// Console forwarding wrapper
(function () {
    function safe_serialize(v) {
        try { return JSON.stringify(v); } 
        catch (e) { 
            try { return String(v); } 
            catch (e2) { return '<unserializable>'; } 
        }
    }
    function forward(level, args) {
        try { 
            send({ 
                __console: { 
                    level: level, 
                    payload: args.map(function (a) { ... }) 
                } 
            }); 
        } catch (e) { }
    }
    // Replace console methods
    console.log = function () { forward('log', Array.prototype.slice.call(arguments)); };
    console.error = function () { forward('error', Array.prototype.slice.call(arguments)); };
    console.warn = function () { forward('warn', Array.prototype.slice.call(arguments)); };
    console.info = function () { forward('info', Array.prototype.slice.call(arguments)); };
})();
```

### Message Callback Registration

The `on_message` callback appends messages to the queue for later retrieval:

```python
# frida_manager.py lines 394-398
def on_message(message, data):
    entry = {"message": message, "data": data}
    # store message
    with self.lock:
        self.message_queues[script_id].append(entry)

script.on("message", on_message)
```

This enables asynchronous message collection while the script runs independently in the target process.

**Sources:** [frida_ui/modules/frida_manager.py:371-403]()

## Spawn and Run Integration

### Purpose

The "Spawn & Run" workflow combines three operations atomically:
1. Spawn a new process (paused)
2. Attach to the paused process
3. Inject script(s) before the process starts
4. Resume execution

This ensures scripts are active from the very first instruction of the application, enabling hooking of initialization code.

### Spawn and Run Flow

```mermaid
sequenceDiagram
    participant UI as script.js<br/>doSpawnAndRun()
    participant Server as server.py<br/>/api/spawn_and_run
    participant CS as codeshare.py<br/>fetch_codeshare_script()
    participant FM as FridaManager<br/>spawn_and_run_with_payload()
    participant Device as Frida Device
    
    UI->>Server: POST {device_id, identifier, script, codeshare_uris}
    
    alt codeshare_uris provided
        loop For each URI
            Server->>CS: fetch_codeshare_script(uri)
            CS-->>Server: script source
        end
        Server->>Server: Concatenate all scripts + user script
    end
    
    Server->>FM: spawn_and_run_with_payload(device_id, identifier, final_script)
    FM->>Device: device.spawn(identifier)
    Device-->>FM: pid (paused process)
    FM->>Device: device.attach(pid)
    Device-->>FM: session
    FM->>FM: create_script(session_id, final_script)
    Note over FM: Script injected while process paused
    FM->>Device: device.resume(pid)
    Device-->>Device: Process starts with script active
    FM-->>Server: (session_id, pid, script_id)
    Server-->>UI: {session_id, pid, script_id}
```

**Sources:** [frida_ui/static/script.js:667-701](), [frida_ui/server.py:117-144](), [frida_ui/modules/frida_manager.py:290-319]()

### Implementation Details

The backend endpoint at `/api/spawn_and_run` handles CodeShare queue fetching:

```python
# server.py lines 122-137
final_script = req.script or ""
if req.codeshare_uris:
    parts = []
    for uri in req.codeshare_uris:
        source = fetch_codeshare_script(uri)
        if not source:
            raise FridaError(f"Script source not found on codeshare for uri: {uri}")
        parts.append(source)
    
    if final_script.strip():
        parts.append(final_script)
    
    # concat code fragments into a single JS payload
    final_script = "\n\n".join(parts)
```

The `FridaManager.spawn_and_run_with_payload()` method ensures the script is loaded before resuming:

```python
# frida_manager.py lines 296-315
pid = d.spawn([identifier])
session = d.attach(pid)
session_id = str(uuid.uuid4())
self.sessions[session_id] = {
    "device": device_id,
    "session": session,
    "pid": pid,
}

# inject provided final script BEFORE resume
script_id = self.create_script(session_id, final_script)

try:
    d.resume(pid)
except Exception:
    pass

return session_id, pid, script_id
```

**Sources:** [frida_ui/server.py:117-144](), [frida_ui/modules/frida_manager.py:290-319]()

## CodeShare Queue Integration

### Queue Management

The CodeShare queue allows users to prepare a sequence of community scripts that will be automatically fetched and injected during spawn_and_run:

| Operation | Function | Storage |
|-----------|----------|---------|
| Add URI | `addCodeshare()` | `codeshareQueue` array in memory, `localStorage` |
| Remove URI | `removeCodeshare(index)` | Remove from array and localStorage |
| Reorder | `moveCodeshare(index, direction)` | Splice and re-insert in array |
| Fetch & Inject | `doSpawnAndRun()` | Sends queue to backend as `codeshare_uris` |

**Sources:** [frida_ui/static/script.js:930-1042]()

### Script Concatenation

The backend concatenates scripts in order:

```mermaid
graph TB
    Queue["codeshareQueue<br/>['owner1/script1', 'owner2/script2']"]
    Fetch1["fetch_codeshare_script('owner1/script1')"]
    Fetch2["fetch_codeshare_script('owner2/script2')"]
    UserScript["User's Editor Script"]
    Concat["Concatenate with \\n\\n separator"]
    Final["final_script<br/>(Single JS payload)"]
    Inject["spawn_and_run_with_payload()"]
    
    Queue --> Fetch1
    Queue --> Fetch2
    Fetch1 --> Concat
    Fetch2 --> Concat
    UserScript --> Concat
    Concat --> Final
    Final --> Inject
```

The concatenation happens at [server.py:124-137]():

```python
parts = []
for uri in req.codeshare_uris:
    source = fetch_codeshare_script(uri)
    if not source:
        raise FridaError(f"Script source not found on codeshare for uri: {uri}")
    parts.append(source)

if final_script.strip():
    parts.append(final_script)

# concat code fragments into a single JS payload
final_script = "\n\n".join(parts)
```

**Sources:** [frida_ui/server.py:117-144](), [frida_ui/modules/codeshare.py:1-43]()

### Alternative: Load Sequence into Existing Session

Users can also load the CodeShare queue into an already-running session using the "Load CodeShare Sequence" button, which calls `loadCodeshareSequence()`:

```javascript
// script.js lines 1044-1070
async function loadCodeshareSequence() {
    const appSession = getCurrentAppSession();
    if (!appSession || !appSession.sessionId) {
        // Try auto-attach if app selected
        if (selectedApp) {
            if (selectedApp.pid) await doAttach();
            else await doSpawn();
        } else {
            alert('Attach to a session first');
            return;
        }
    }
    if (codeshareQueue.length === 0) return;

    const currentAppSession = getCurrentAppSession();
    logConsole('System', 'Loading CodeShare sequence...');
    for (const uri of codeshareQueue) {
        try {
            logConsole('System', `Fetching ${uri}...`);
            const res = await apiCall(API.CODESHARE_LOAD, 'POST', 
                { session_id: currentAppSession.sessionId, uri });
            currentAppSession.scriptIds.push(res.script_id);
            logConsole('System', `Loaded ${uri}`);
        } catch (e) {
            logConsole('Error', `Failed to load ${uri}: ${e.message}`);
        }
    }
}
```

This creates multiple separate scripts in the session, each with its own script_id.

**Sources:** [frida_ui/static/script.js:1044-1070](), [frida_ui/server.py:176-188]()

## Script ID Tracking

### ID Generation and Storage

Script IDs are UUIDs generated by `FridaManager`:

```python
# frida_manager.py lines 391-402
script_id = str(uuid.uuid4())
self.message_queues[script_id] = []

def on_message(message, data):
    entry = {"message": message, "data": data}
    with self.lock:
        self.message_queues[script_id].append(entry)

script.on("message", on_message)
script.load()
self.scripts[script_id] = {"session_id": session_id, "script": script}
return script_id
```

### Frontend Tracking

The frontend stores script IDs in the per-application session state:

```javascript
// script.js lines 693-694 (doSpawnAndRun)
const appSession = getCurrentAppSession();
appSession.scriptIds.push(res.script_id);

// script.js lines 775-776 (runScript)
currentAppSession.scriptIds.push(res.script_id);
```

### Polling and Message Retrieval

Script IDs are used to poll for messages:

```javascript
// script.js lines 818-820
for (const sid of appSession.scriptIds) {
    const msgs = await apiCall(API.SCRIPT_MESSAGES(sid));
    // process messages...
}
```

The backend endpoint clears messages after retrieval:

```python
# server.py lines 191-194
@app.get("/api/scripts/{script_id}/messages")
def script_messages(script_id: str, clear: bool = False):
    msgs = frida_mgr.list_script_messages(script_id, clear=clear)
    return msgs
```

**Sources:** [frida_ui/modules/frida_manager.py:391-403](), [frida_ui/static/script.js:693-694](), [frida_ui/static/script.js:775-776](), [frida_ui/static/script.js:818-820](), [frida_ui/server.py:191-194]()

## Summary

The script injection system follows a clear pipeline:

1. **Editor** → User writes JavaScript in Monaco editor or textarea
2. **Frontend** → `runScript()` or `doSpawnAndRun()` sends code to backend
3. **Backend** → Server fetches CodeShare scripts if needed and concatenates
4. **FridaManager** → Wraps script with console forwarder
5. **Frida** → Creates script object, loads into session
6. **Target** → Script executes in target process
7. **Messages** → Console output forwarded via `send()` to message queue

The console forwarding wrapper ensures all `console.log()` calls are captured and available for display in the web UI. The spawn_and_run workflow guarantees scripts are active from process initialization. Script IDs provide a reliable way to track and retrieve messages from multiple injected scripts.

---

# Page: Message Handling and Console Output

# Message Handling and Console Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/static/index.html](frida_ui/static/index.html)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

This document explains how messages generated by injected Frida scripts are captured, queued, transmitted, and displayed in the browser console. It covers the complete asynchronous pipeline from script execution in the target process to visual output in the web UI, including the console forwarding mechanism, message queuing, polling architecture, and per-application log persistence.

For information about script injection and execution, see [Script Injection and Execution](#5.3). For session lifecycle management, see [Session Lifecycle Management](#5.2).

---

## Message Pipeline Architecture

The message handling system implements an asynchronous pipeline with four key stages: console forwarding in the injected script, callback handling in Python, message queueing in the backend, and periodic polling from the browser.

### End-to-End Message Flow

```mermaid
sequenceDiagram
    participant Script as "Injected Script<br/>(Target Process)"
    participant Frida as "Frida Core"
    participant Callback as "on_message callback<br/>frida_manager.py:394-399"
    participant Queue as "message_queues<br/>Dict[script_id, List[dict]]"
    participant API as "GET /api/scripts/:id/messages"
    participant Poll as "pollMessages()<br/>script.js:789-872"
    participant Console as "logConsole()<br/>script.js:874-895"
    participant DOM as "consoleOutput<br/>DOM Element"
    
    Script->>Script: "console.log('Hello')"
    Note over Script: "Console forwarder intercepts"
    Script->>Frida: "send({__console: {level: 'log', payload: ['Hello']}})"
    Frida->>Callback: "on_message(message, data)"
    Callback->>Queue: "message_queues[script_id].append(entry)"
    
    loop "Every 1 second"
        Poll->>API: "GET /api/scripts/:id/messages?clear=true"
        API->>Queue: "list_script_messages(script_id, clear=True)"
        Queue-->>API: "messages[]"
        API-->>Poll: "JSON response"
        Poll->>Poll: "Process message types"
        Poll->>Console: "logConsole('LOG', 'Hello')"
        Console->>DOM: "Append <div class='log-entry'>"
        Console->>DOM: "scrollTop = scrollHeight"
    end
```

**Sources:** [frida_ui/modules/frida_manager.py:371-411](), [frida_ui/static/script.js:789-895]()

---

## Console Forwarding Wrapper

When a script is created, `FridaManager.create_script()` automatically wraps the user's script with a console forwarding layer that intercepts standard JavaScript console methods and sends their output as Frida messages.

### Console Forwarder Implementation

The wrapper is injected before the user's script code and replaces `console.log`, `console.error`, `console.warn`, and `console.info` with custom implementations that use Frida's `send()` function.

```mermaid
graph LR
    UserScript["User Script Code<br/>script_source"] --> Wrapper["Console Forwarder<br/>frida_manager.py:371-388"]
    Wrapper --> WrappedSource["wrapped_source<br/>= forwarder + script"]
    WrappedSource --> SessionCreate["session.create_script()<br/>frida_manager.py:390"]
    
    subgraph "Console Forwarder Logic"
        Intercept["Intercept console.log()"]
        Serialize["safe_serialize()<br/>JSON.stringify fallback"]
        Send["send({__console: {...}})"]
        
        Intercept --> Serialize
        Serialize --> Send
    end
    
    Wrapper -.-> Intercept
```

**Sources:** [frida_ui/modules/frida_manager.py:359-403]()

### Wrapper Code Structure

The console forwarder is defined in [frida_manager.py:371-388]() as a `textwrap.dedent` string:

| Component | Purpose | Line Reference |
|-----------|---------|----------------|
| `safe_serialize(v)` | Safely convert objects to JSON strings with fallbacks | Lines 375-376 |
| `forward(level, args)` | Send console arguments as `__console` message payload | Lines 378-380 |
| `console.log` replacement | Intercepts all `console.log()` calls | Line 382 |
| `console.error` replacement | Intercepts all `console.error()` calls | Line 383 |
| `console.warn` replacement | Intercepts all `console.warn()` calls | Line 384 |
| `console.info` replacement | Intercepts all `console.info()` calls | Line 385 |

The wrapper does **not** call the original console methods, preventing duplicate output to stdout while ensuring all messages are captured by the Frida message handler.

**Sources:** [frida_ui/modules/frida_manager.py:371-388]()

---

## Message Queue System

The Python backend maintains in-memory message queues for each active script, using thread-safe operations to handle concurrent message callbacks from Frida and HTTP requests from the frontend.

### Backend State Management

```mermaid
graph TB
    subgraph "FridaManager State"
        MessageQueues["message_queues<br/>Dict[str, List[dict]]<br/>frida_manager.py:23"]
        Lock["threading.Lock<br/>frida_manager.py:25"]
        Scripts["scripts<br/>Dict[str, Any]<br/>frida_manager.py:22"]
    end
    
    subgraph "Frida Callback Thread"
        OnMessage["on_message(message, data)<br/>frida_manager.py:394-399"]
        AppendEntry["message_queues[script_id].append(entry)"]
    end
    
    subgraph "HTTP Request Thread"
        ListMessages["list_script_messages(script_id, clear)<br/>frida_manager.py:405-411"]
        GetMessages["msgs = list(message_queues.get(script_id, []))"]
        ClearQueue["message_queues[script_id] = []"]
    end
    
    OnMessage --> Lock
    ListMessages --> Lock
    Lock --> AppendEntry
    Lock --> GetMessages
    Lock --> ClearQueue
    
    AppendEntry --> MessageQueues
    GetMessages --> MessageQueues
    ClearQueue --> MessageQueues
```

**Sources:** [frida_ui/modules/frida_manager.py:19-25](), [frida_ui/modules/frida_manager.py:394-411]()

### Message Entry Structure

Each message in the queue is stored as a dictionary with two fields:

```python
entry = {
    "message": message,  # Frida message dict with 'type', 'payload', etc.
    "data": data         # Binary data if any (typically None for console messages)
}
```

The `message` field contains Frida's standard message format with a `type` field (`'send'`, `'log'`, or `'error'`) and additional fields depending on the type.

**Sources:** [frida_ui/modules/frida_manager.py:395-398]()

### Thread Safety

The `message_queues` dictionary is accessed from multiple threads:
- **Frida callback thread**: Appends new messages via `on_message`
- **HTTP request threads**: Reads and optionally clears messages via `list_script_messages`

All access to `message_queues` is protected by `self.lock` (a `threading.Lock`) to prevent race conditions.

| Operation | Lock Usage | Line Reference |
|-----------|------------|----------------|
| Append message in callback | `with self.lock:` before append | Lines 397-398 |
| Read messages in API | `with self.lock:` before accessing queue | Lines 407-410 |
| Clear queue after read | Inside same `with self.lock:` block | Line 410 |

**Sources:** [frida_ui/modules/frida_manager.py:25](), [frida_ui/modules/frida_manager.py:397-398](), [frida_ui/modules/frida_manager.py:407-410]()

---

## Polling Mechanism

The frontend implements a continuous polling loop that checks session liveness and fetches new messages every second. Polling is managed per-app session and starts automatically when a session becomes active.

### pollMessages Function Flow

```mermaid
flowchart TD
    Start["pollMessages()<br/>script.js:789"] --> GetSession["appSession = getCurrentAppSession()"]
    GetSession --> CheckSession{appSession &&<br/>appSession.sessionId?}
    CheckSession -->|No| End["return"]
    
    CheckSession -->|Yes| CheckAlive["await apiCall(SESSION_ALIVE)"]
    CheckAlive --> AliveCheck{alive.alive?}
    
    AliveCheck -->|No| LogEnd["logConsole('System', 'Session ended')"]
    LogEnd --> Cleanup["Clear sessionId, scriptIds, pollInterval"]
    Cleanup --> UpdateUI["updateSessionUI()"]
    UpdateUI --> Refresh["loadApps()"]
    Refresh --> End
    
    AliveCheck -->|Yes| HasScripts{scriptIds.length > 0?}
    HasScripts -->|No| Schedule["setTimeout(pollMessages, 1000)"]
    Schedule --> End
    
    HasScripts -->|Yes| LoopScripts["for (const sid of scriptIds)"]
    LoopScripts --> FetchMsgs["await apiCall(SCRIPT_MESSAGES(sid))"]
    FetchMsgs --> ProcessMsgs["msgs.forEach(m => process message)"]
    ProcessMsgs --> MoreScripts{More scripts?}
    MoreScripts -->|Yes| LoopScripts
    MoreScripts -->|No| StillAlive{appSession.sessionId<br/>still set?}
    StillAlive -->|Yes| Schedule
    StillAlive -->|No| End
```

**Sources:** [frida_ui/static/script.js:789-872]()

### Polling Lifecycle

| Event | Action | Line Reference |
|-------|--------|----------------|
| Session starts | `startSession()` calls `pollMessages()` | Lines 524-533 |
| App selection | If session exists, call `pollMessages()` | Lines 500-504 |
| Session alive check fails | Clear session state, stop polling | Lines 796-806 |
| Polling continues | `setTimeout(pollMessages, 1000)` | Lines 814, 870 |
| Session detached | `clearTimeout(pollInterval)` | Lines 716-717 |
| App deselected | `clearTimeout(pollInterval)` | Lines 359-361 |

The polling interval handle is stored in `appSession.pollInterval` and is cleared when the session ends or the app is deselected, preventing memory leaks from orphaned timers.

**Sources:** [frida_ui/static/script.js:500-504](), [frida_ui/static/script.js:524-533](), [frida_ui/static/script.js:789-872]()

---

## Message Type Processing

The frontend handles three primary Frida message types (`'send'`, `'log'`, `'error'`) with special processing for console-forwarded messages that contain the `__console` marker.

### Message Routing Logic

```mermaid
graph TB
    FetchedMsg["Fetched message 'm'<br/>from API"] --> ExtractFields["msg = m.message || {}<br/>payload = msg.payload || m.data"]
    
    ExtractFields --> TypeCheck{msg.type}
    
    TypeCheck -->|"'send'"| CheckConsole{payload &&<br/>payload.__console?}
    CheckConsole -->|Yes| ExtractConsole["level = __console.level<br/>parts = __console.payload"]
    ExtractConsole --> JoinParts["text = parts.join(' ')"]
    JoinParts --> LogWithLevel["logConsole(level.toUpperCase(), text)"]
    
    CheckConsole -->|No| FormatPayload["text = typeof payload === 'string' ?<br/>payload : JSON.stringify(payload)"]
    FormatPayload --> LogScript["logConsole('Script', text)"]
    
    TypeCheck -->|"'log'"| FormatLog["text = payload ? ... : JSON.stringify(msg)"]
    FormatLog --> LogLog["logConsole('Log', text)"]
    
    TypeCheck -->|"'error'"| ExtractError["desc = msg.description<br/>stack = msg.stack"]
    ExtractError --> CombineError["text = desc + '\\n' + stack"]
    CombineError --> LogError["logConsole('Error', text)"]
    
    TypeCheck -->|Other| LogRaw["logConsole('Msg', JSON.stringify(m))"]
```

**Sources:** [frida_ui/static/script.js:818-847]()

### Message Type Table

| Message Type | Condition | Source Label | Processing | Line Reference |
|--------------|-----------|--------------|------------|----------------|
| Console forwarded | `msg.type === 'send'` && `payload.__console` | Level from `__console.level` (uppercase) | Extract parts array, join with spaces | Lines 826-832 |
| Generic send | `msg.type === 'send'` && no `__console` | `'Script'` | Stringify payload if not already string | Lines 833-836 |
| Log message | `msg.type === 'log'` | `'Log'` | Stringify payload or entire message | Lines 837-839 |
| Error message | `msg.type === 'error'` | `'Error'` | Combine description and stack trace | Lines 840-843 |
| Unknown type | Other | `'Msg'` | Stringify entire message object | Lines 844-846 |

**Sources:** [frida_ui/static/script.js:821-846]()

---

## Console Display and Persistence

The `logConsole` function handles both visual display of messages in the DOM and persistent storage in the per-app session state for restoration when switching between applications.

### logConsole Function Architecture

```mermaid
graph TB
    LogConsole["logConsole(source, text)<br/>script.js:874-895"] --> GetTime["time = new Date().toLocaleTimeString()"]
    
    GetTime --> EnsureSession["appSession = ensureAppSession()"]
    EnsureSession --> PushLog["appSession.consoleLog.push({<br/>time, source, text<br/>})"]
    
    PushLog --> CheckEmpty{"consoleOutput contains<br/>.status-msg?"}
    CheckEmpty -->|Yes| ClearEmpty["consoleOutput.innerHTML = ''"]
    
    CheckEmpty -->|No| CreateDiv["Create div.log-entry"]
    ClearEmpty --> CreateDiv
    
    CreateDiv --> SetHTML["div.innerHTML = '<span class=ts>[time] source:</span><br/><span class=data>escapeHtml(text)</span>'"]
    SetHTML --> AppendDiv["consoleOutput.appendChild(div)"]
    AppendDiv --> AutoScroll["consoleOutput.scrollTop = scrollHeight"]
```

**Sources:** [frida_ui/static/script.js:874-895]()

### Per-App Console Log Storage

Each application maintains its own console history in the `appSessions` global object:

```javascript
appSessions[app.identifier] = {
    sessionId: null,          // Current Frida session ID
    scriptIds: [],            // Array of loaded script IDs
    consoleLog: [],           // Array of {time, source, text} entries
    pollInterval: null        // setTimeout handle for polling
}
```

| Operation | Function | Line Reference |
|-----------|----------|----------------|
| Initialize app session | `ensureAppSession()` | Lines 108-119 |
| Append log entry | `logConsole()` → `consoleLog.push()` | Lines 878-881 |
| Restore logs on selection | `restoreConsoleForApp()` | Lines 507-521 |
| Clear logs | Clear console button → `consoleLog = []` | Lines 1316-1320 |

**Sources:** [frida_ui/static/script.js:4](), [frida_ui/static/script.js:108-119](), [frida_ui/static/script.js:507-521](), [frida_ui/static/script.js:878-881]()

### Console Log Restoration

When selecting an app that already has console history, `restoreConsoleForApp` rebuilds the DOM from the stored log entries:

```mermaid
flowchart LR
    SelectApp["selectApp(app)"] --> Continue["continueSelectApp()"]
    Continue --> Restore["restoreConsoleForApp()"]
    Restore --> ClearDOM["consoleOutput.innerHTML = ''"]
    ClearDOM --> GetSession["appSession = getCurrentAppSession()"]
    
    GetSession --> CheckLogs{consoleLog &&<br/>length > 0?}
    CheckLogs -->|No| ShowEmpty["Show 'No console output yet' message"]
    
    CheckLogs -->|Yes| Loop["forEach(entry => ...)"]
    Loop --> CreateEntry["Create div.log-entry"]
    CreateEntry --> SetContent["innerHTML with time, source, text"]
    SetContent --> Append["appendChild to consoleOutput"]
    Append --> MoreEntries{More entries?}
    MoreEntries -->|Yes| Loop
    MoreEntries -->|No| Scroll["scrollTop = scrollHeight"]
```

**Sources:** [frida_ui/static/script.js:474-505](), [frida_ui/static/script.js:507-521]()

---

## API Endpoint Integration

The message handling system integrates with the backend REST API through two primary endpoints defined in the `API` constants object.

### Message-Related Endpoints

```mermaid
graph LR
    subgraph "Frontend (script.js)"
        PollLoop["pollMessages() loop"]
        AliveCheck["Session liveness check"]
        MessageFetch["Message retrieval"]
    end
    
    subgraph "Backend API"
        AliveEndpoint["GET /api/session/:id/alive<br/>Returns {alive: bool}"]
        MessagesEndpoint["GET /api/scripts/:id/messages?clear=true<br/>Returns messages[]"]
    end
    
    subgraph "FridaManager"
        IsAlive["is_session_alive(session_id)<br/>frida_manager.py:413-431"]
        ListMsgs["list_script_messages(script_id, clear)<br/>frida_manager.py:405-411"]
    end
    
    AliveCheck --> AliveEndpoint
    AliveEndpoint --> IsAlive
    
    MessageFetch --> MessagesEndpoint
    MessagesEndpoint --> ListMsgs
```

**Sources:** [frida_ui/static/script.js:74-76](), [frida_ui/modules/frida_manager.py:405-431]()

### API Usage Pattern

| Endpoint | Purpose | Request Frequency | Clear Queue? | Line Reference |
|----------|---------|-------------------|--------------|----------------|
| `/api/session/:id/alive` | Check if target process still running | Every 1 second | N/A | Lines 794-806 |
| `/api/scripts/:id/messages?clear=true` | Fetch queued messages | Every 1 second per script | Yes | Lines 820, 408-410 |

The `clear=true` query parameter is critical: after retrieving messages, the backend clears them from the queue to prevent re-fetching the same messages on the next poll cycle.

**Sources:** [frida_ui/static/script.js:75](), [frida_ui/static/script.js:820](), [frida_ui/modules/frida_manager.py:405-411]()

---

## Error Handling and Edge Cases

The message handling system includes robust error handling to maintain stability when processes crash, sessions end unexpectedly, or network requests fail.

### Session Liveness Monitoring

```mermaid
flowchart TD
    PollStart["pollMessages() iteration"] --> CheckAlive["await apiCall(SESSION_ALIVE)"]
    
    CheckAlive --> AliveAPI{API request<br/>succeeds?}
    AliveAPI -->|Fail| Warn["console.warn('Session alive check failed')"]
    Warn --> ContinuePoll["Continue to message fetching"]
    
    AliveAPI -->|Success| CheckResult{alive.alive<br/>=== true?}
    CheckResult -->|No| SessionDead["Process has ended"]
    SessionDead --> LogSystem["logConsole('System', 'Session ended')"]
    LogSystem --> ClearState["sessionId = null<br/>scriptIds = []<br/>clearTimeout(pollInterval)"]
    ClearState --> UpdateUI["updateSessionUI()"]
    UpdateUI --> Refresh["loadApps()"]
    Refresh --> StopPoll["return (stop polling)"]
    
    CheckResult -->|Yes| ContinuePoll
    ContinuePoll --> FetchMessages["Fetch messages for each script"]
```

**Sources:** [frida_ui/static/script.js:794-810]()

### Message Fetch Error Handling

If fetching messages fails repeatedly, the frontend performs a secondary liveness check:

| Scenario | Behavior | Line Reference |
|----------|----------|----------------|
| Single fetch failure | Log warning, continue polling | Line 849 |
| Repeated fetch failures | Double-check session liveness | Lines 851-865 |
| Liveness check confirms dead | Stop polling, clear state, refresh apps | Lines 854-863 |
| Liveness check confirms alive | Ignore fetch error, continue polling | Lines 851-865 |

This two-tier error handling prevents premature session termination due to transient network issues while still detecting genuine process termination.

**Sources:** [frida_ui/static/script.js:848-866]()

### Empty State Messages

The console displays contextual messages when no logs are available:

| Condition | Message | Line Reference |
|-----------|---------|----------------|
| No session active | "No console output yet. Run a script or attach to see messages." | Lines 519, 1320 |
| New logs received | Empty message automatically removed | Lines 884-887 |

**Sources:** [frida_ui/static/script.js:519](), [frida_ui/static/script.js:884-887](), [frida_ui/static/script.js:1320]()

---

## Console UI Actions

The console container includes action buttons for managing console output.

### Console Action Buttons

```mermaid
graph TB
    subgraph "Console Header (index.html:156-169)"
        ClearBtn["clearConsoleBtn<br/>'Clear' button"]
        DownloadBtn["downloadConsoleBtn<br/>'Download' button"]
        ToggleBtn["toggleConsoleBtn<br/>'🗖' expand button"]
    end
    
    subgraph "Button Handlers (script.js)"
        ClearHandler["Clear: Set consoleLog = []<br/>Show empty state message<br/>Lines 1315-1321"]
        DownloadHandler["Download: Export innerText<br/>as .txt file with timestamp<br/>Lines 897-910"]
        ToggleHandler["Toggle: Enter/exit console-only<br/>focus mode<br/>Lines 1157-1160"]
    end
    
    ClearBtn --> ClearHandler
    DownloadBtn --> DownloadHandler
    ToggleBtn --> ToggleHandler
```

**Sources:** [frida_ui/static/index.html:156-169](), [frida_ui/static/script.js:897-910](), [frida_ui/static/script.js:1157-1160](), [frida_ui/static/script.js:1315-1321]()

### Download Console Implementation

The `downloadConsole` function exports the current console output as a plain text file:

| Step | Implementation | Line Reference |
|------|----------------|----------------|
| Extract text | `consoleOutput.innerText` | Line 898 |
| Create blob | `new Blob([text], {type: 'text/plain'})` | Line 899 |
| Generate filename | `${app_identifier}-${timestamp}.txt` | Lines 902-903 |
| Trigger download | Create temporary `<a>` element with `download` attribute | Lines 904-908 |
| Cleanup | Remove element and revoke object URL | Lines 908-909 |

**Sources:** [frida_ui/static/script.js:897-910]()

---

# Page: CodeShare Queue System

# CodeShare Queue System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/modules/codeshare.py](frida_ui/modules/codeshare.py)
- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/index.html](frida_ui/static/index.html)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



## Purpose and Scope

This document describes the CodeShare Queue System, which allows users to create and manage an ordered list of community scripts from codeshare.frida.re that can be automatically loaded and executed during instrumentation. The queue provides a way to compose multiple scripts together without manually copying and pasting code.

For information about how individual scripts are created and executed outside the queue context, see [Script Injection and Execution](#5.3). For details on how CodeShare scripts are fetched from the external service, see [CodeShare Integration](#4.3).

## System Overview

The CodeShare Queue is a client-side feature that maintains an ordered list of CodeShare URIs (in `owner/project-slug` format) that will be fetched and concatenated when the user spawns an application. The queue is persisted to `localStorage` for session continuity and provides UI controls for adding, removing, and reordering scripts.

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `codeshareQueue` | [frida_ui/static/script.js:7]() | Global array storing URIs |
| `codeshareList` | [frida_ui/static/index.html:124]() | DOM element displaying queue items |
| `renderCodeshareQueue()` | [frida_ui/static/script.js:932-988]() | Renders queue UI with controls |
| `/api/spawn_and_run` | [frida_ui/server.py:117-144]() | Backend endpoint that processes queue |
| `fetch_codeshare_script()` | [frida_ui/modules/codeshare.py:9-53]() | Fetches script source from codeshare.frida.re |

Sources: [frida_ui/static/script.js:1-1070](), [frida_ui/static/index.html:116-125](), [frida_ui/server.py:117-144]()

## Frontend Architecture

```mermaid
graph TB
    subgraph "Browser State"
        codeshareQueue["codeshareQueue<br/>(Array&lt;string&gt;)"]
        localStorage["localStorage<br/>QUEUE_KEY"]
    end
    
    subgraph "UI Components (index.html)"
        codeshareUri["#codeshareUri<br/>(input field)"]
        addCodeshareBtn["#addCodeshareBtn"]
        codeshareList["#codeshareList<br/>(container)"]
        loadCodeshareSequenceBtn["#loadCodeshareSequenceBtn"]
        spawnRunBtn["#spawnRunBtn"]
    end
    
    subgraph "Queue Operations (script.js)"
        addCodeshare["addCodeshare()"]
        removeCodeshare["removeCodeshare(index)"]
        moveCodeshare["moveCodeshare(index, direction)"]
        renderCodeshareQueue["renderCodeshareQueue()"]
        saveCodeshareQueue["saveCodeshareQueue()"]
    end
    
    codeshareUri -->|User input| addCodeshare
    addCodeshare -->|Validates & pushes| codeshareQueue
    addCodeshare -->|Calls| saveCodeshareQueue
    addCodeshare -->|Calls| renderCodeshareQueue
    
    removeCodeshare -->|Splices array| codeshareQueue
    moveCodeshare -->|Reorders| codeshareQueue
    
    renderCodeshareQueue -->|Reads| codeshareQueue
    renderCodeshareQueue -->|Creates UI| codeshareList
    
    codeshareQueue -->|Persisted by| saveCodeshareQueue
    saveCodeshareQueue -->|JSON.stringify| localStorage
    localStorage -->|Restored on load| codeshareQueue
    
    spawnRunBtn -->|Sends codeshareQueue| doSpawnAndRun
    loadCodeshareSequenceBtn -->|Iterates codeshareQueue| loadCodeshareSequence
```

**Title:** CodeShare Queue Frontend Architecture

The queue is implemented as a simple JavaScript array stored in global state. All queue modifications trigger `saveCodeshareQueue()` to persist changes and `renderCodeshareQueue()` to update the UI.

Sources: [frida_ui/static/script.js:3-60](), [frida_ui/static/script.js:930-1072](), [frida_ui/static/index.html:116-125]()

## Queue State Management

The queue state follows a read-restore-modify-persist pattern:

```mermaid
sequenceDiagram
    participant Page as Page Load
    participant Render as renderCodeshareQueue()
    participant LS as localStorage
    participant Queue as codeshareQueue
    
    Page->>Render: Initial call
    Render->>LS: getItem(QUEUE_KEY)
    LS-->>Render: JSON string or null
    Render->>Queue: JSON.parse(saved) or []
    Render->>Render: Generate DOM elements
    
    Note over Render: User adds/removes/moves items
    
    Render->>Queue: Modify array
    Render->>LS: saveCodeshareQueue()
    LS->>LS: setItem(QUEUE_KEY, JSON.stringify(queue))
    Render->>Render: Re-render UI
```

**Title:** Queue State Lifecycle

The `renderCodeshareQueue()` function serves dual purposes: it both restores the queue from localStorage on initial load and renders the UI on every modification.

Sources: [frida_ui/static/script.js:932-942](), [frida_ui/static/script.js:990-992]()

## Queue Operations

### Adding Scripts to Queue

```mermaid
flowchart TD
    Start["User enters URI in #codeshareUri"]
    Trim["Trim whitespace"]
    ValidateHTTPS{"Starts with https://<br/>but not codeshare.frida.re?"}
    Alert1["Alert: Invalid URI"]
    
    NormalizeURL{"Starts with<br/>codeshare.frida.re URL?"}
    StripURL["Strip https://codeshare.frida.re/"]
    
    StripSlash["Remove leading/trailing slashes<br/>and @ prefix"]
    ValidateParts{"Split by '/' has<br/>exactly 2 parts?"}
    Alert2["Alert: Expected format<br/>owner/project-slug"]
    
    CheckDupe{"URI already<br/>in queue?"}
    ClearInput["Clear input field"]
    
    PushQueue["codeshareQueue.push(uri)"]
    Save["saveCodeshareQueue()"]
    Render["renderCodeshareQueue()"]
    End["Done"]
    
    Start --> Trim
    Trim --> ValidateHTTPS
    ValidateHTTPS -->|Yes| Alert1
    ValidateHTTPS -->|No| NormalizeURL
    Alert1 --> End
    
    NormalizeURL -->|Yes| StripURL
    NormalizeURL -->|No| StripSlash
    StripURL --> StripSlash
    
    StripSlash --> ValidateParts
    ValidateParts -->|No| Alert2
    ValidateParts -->|Yes| CheckDupe
    Alert2 --> End
    
    CheckDupe -->|Yes| ClearInput
    CheckDupe -->|No| PushQueue
    ClearInput --> End
    
    PushQueue --> Save
    Save --> Render
    Render --> ClearInput
    ClearInput --> End
```

**Title:** URI Validation and Addition Flow

The `addCodeshare()` function performs extensive validation to ensure URIs conform to the `owner/project-slug` format. It accepts both full URLs and short-form URIs, normalizing them to the canonical format.

Sources: [frida_ui/static/script.js:994-1027]()

### Reordering and Removing Scripts

Queue items are rendered with three control buttons:

| Button | Action | Implementation |
|--------|--------|----------------|
| ⬆ (Up) | Move script earlier in execution order | [frida_ui/static/script.js:959-964]() |
| ⬇ (Down) | Move script later in execution order | [frida_ui/static/script.js:966-971]() |
| ✖ (Remove) | Delete script from queue | [frida_ui/static/script.js:973-978]() |

The `moveCodeshare(index, direction)` function uses array splice operations to reorder items:

```javascript
// From script.js:1035-1042
const newIndex = index + direction;
if (newIndex < 0 || newIndex >= codeshareQueue.length) return;
const item = codeshareQueue.splice(index, 1)[0];
codeshareQueue.splice(newIndex, 0, item);
saveCodeshareQueue();
renderCodeshareQueue();
```

Sources: [frida_ui/static/script.js:932-988](), [frida_ui/static/script.js:1029-1042]()

## Queue Execution Workflows

### Spawn & Run with Queue

The primary use case for the queue is the "Spawn, Attach & Run" operation, which executes all queued scripts along with the editor script when spawning an application:

```mermaid
sequenceDiagram
    participant User
    participant Browser as script.js<br/>doSpawnAndRun()
    participant Server as server.py<br/>/api/spawn_and_run
    participant CodeShare as codeshare.py<br/>fetch_codeshare_script()
    participant FridaMgr as frida_manager.py<br/>spawn_and_run_with_payload()
    participant CSAPI as codeshare.frida.re API
    
    User->>Browser: Click "Spawn, Attach & Run"
    Browser->>Browser: Collect editor script<br/>and codeshareQueue array
    Browser->>Server: POST /api/spawn_and_run<br/>{device_id, identifier, script, codeshare_uris}
    
    alt codeshare_uris not empty
        loop For each URI in codeshare_uris
            Server->>CodeShare: fetch_codeshare_script(uri)
            CodeShare->>CSAPI: GET /api/project/{owner}/{slug}/
            CSAPI-->>CodeShare: {"source": "..."}
            CodeShare-->>Server: Script source string
            Server->>Server: Append to parts[] array
        end
        
        alt Editor script not empty
            Server->>Server: Append editor script to parts[]
        end
        
        Server->>Server: final_script = "\n\n".join(parts)
    else codeshare_uris empty
        Server->>Server: final_script = req.script
    end
    
    Server->>FridaMgr: spawn_and_run_with_payload(device_id, identifier, final_script)
    FridaMgr-->>Server: (session_id, pid, script_id)
    Server-->>Browser: {session_id, pid, script_id}
    Browser->>Browser: startSession() and begin polling
```

**Title:** Spawn & Run with CodeShare Queue Workflow

The backend concatenates all fetched scripts with double newlines (`\n\n`) between them, then passes the combined payload to `spawn_and_run_with_payload()`. This creates a single Frida script containing all queued scripts plus the editor content.

Sources: [frida_ui/static/script.js:667-701](), [frida_ui/server.py:117-144]()

### Load Queue into Active Session

Users can also load the entire queue into an already-running session using the "Run CodeShare Scripts" button:

```mermaid
flowchart TD
    Start["User clicks loadCodeshareSequenceBtn"]
    CheckSession{"getCurrentAppSession()<br/>has sessionId?"}
    TryAttach["Attempt auto-attach<br/>doAttach() or doSpawn()"]
    AlertNoSession["Alert: 'Attach to a session first'"]
    
    CheckEmpty{"codeshareQueue.length > 0?"}
    Return["Return early"]
    
    LogStart["logConsole('System', 'Loading CodeShare sequence...')"]
    LoopStart["For each uri in codeshareQueue"]
    LogFetch["logConsole('System', 'Fetching {uri}...')"]
    ApiCall["POST /api/codeshare/load<br/>{session_id, uri}"]
    Success["Push script_id to appSession.scriptIds<br/>logConsole('System', 'Loaded {uri}')"]
    Error["logConsole('Error', 'Failed to load {uri}: {error}')"]
    LoopEnd["Next URI"]
    End["Done"]
    
    Start --> CheckSession
    CheckSession -->|No| TryAttach
    CheckSession -->|Yes| CheckEmpty
    TryAttach --> CheckEmpty
    CheckEmpty -->|No| Return
    CheckEmpty -->|Yes| LogStart
    
    LogStart --> LoopStart
    LoopStart --> LogFetch
    LogFetch --> ApiCall
    ApiCall -->|Success| Success
    ApiCall -->|Error| Error
    Success --> LoopEnd
    Error --> LoopEnd
    LoopEnd -->|More URIs| LoopStart
    LoopEnd -->|Done| End
    Return --> End
```

**Title:** Load Queue into Active Session Flow

The `loadCodeshareSequence()` function iterates through the queue and makes individual API calls to `/api/codeshare/load` for each URI. Unlike spawn_and_run, this creates separate Frida script objects for each CodeShare script.

Sources: [frida_ui/static/script.js:1044-1070](), [frida_ui/server.py:176-188]()

## Backend Processing

### API Request Models

```mermaid
classDiagram
    class SpawnAndRunRequest {
        +str device_id
        +str identifier
        +str script
        +List[str] codeshare_uris
    }
    
    class CodeShareRequest {
        +str session_id
        +str uri
    }
    
    SpawnAndRunRequest --> spawn_and_run_endpoint : Used by
    CodeShareRequest --> load_codeshare_endpoint : Used by
```

**Title:** Backend Request Models for Queue Operations

Both endpoints accept CodeShare URIs and delegate to `fetch_codeshare_script()` for retrieval.

Sources: [frida_ui/server.py:110-115](), [frida_ui/server.py:171-174]()

### Script Concatenation Logic

The `/api/spawn_and_run` endpoint implements the following concatenation strategy:

```python
# From server.py:122-137
final_script = req.script or ""
if req.codeshare_uris:
    parts = []
    for uri in req.codeshare_uris:
        source = fetch_codeshare_script(uri)
        if not source:
            raise FridaError(f"Script source not found on codeshare for uri: {uri}")
        parts.append(source)
    
    if final_script.strip():
        parts.append(final_script)
    
    # concat code fragments into a single JS payload
    final_script = "\n\n".join(parts)
```

**Order of Execution:**
1. Scripts from `codeshare_uris` in queue order (fetched sequentially)
2. Editor script from `req.script` (if non-empty)

The concatenated script is passed to `spawn_and_run_with_payload()` as a single JavaScript payload.

Sources: [frida_ui/server.py:117-144]()

## UI Rendering

The queue is rendered as a list of items with inline controls:

```mermaid
graph TB
    subgraph "Rendered Queue Item"
        Item["div.codeshare-item"]
        Span["span.codeshare-uri<br/>(displays URI text)"]
        Controls["div.codeshare-controls"]
        UpBtn["button.icon-btn '⬆'<br/>onclick: moveCodeshare(index, -1)"]
        DownBtn["button.icon-btn '⬇'<br/>onclick: moveCodeshare(index, 1)"]
        DelBtn["button.icon-btn.btn-delete '✖'<br/>onclick: removeCodeshare(index)"]
    end
    
    Item --> Span
    Item --> Controls
    Controls --> UpBtn
    Controls --> DownBtn
    Controls --> DelBtn
```

**Title:** Queue Item DOM Structure

When the queue is empty, a status message is displayed: `"No scripts in queue. Add a CodeShare URI above."`

Sources: [frida_ui/static/script.js:943-987]()

## URI Validation Rules

| Validation Check | Acceptance Criteria | Error Message |
|-----------------|---------------------|---------------|
| HTTPS check | Must not start with `https://` unless it's `codeshare.frida.re` | "Invalid CodeShare URI. Must be a codeshare.frida.re URL or owner/slug format." |
| Format normalization | Strips `https://codeshare.frida.re/` prefix, leading/trailing slashes, and `@` prefix | N/A (automatic) |
| Structure validation | Must split into exactly 2 parts on `/` | "Invalid CodeShare URI. Expected format: owner/project-slug" |
| Duplicate check | URI must not already exist in queue | Silent (just clears input) |

**Accepted Formats:**
- `owner/project-slug` (canonical)
- `https://codeshare.frida.re/owner/project-slug` (normalized to canonical)
- `@owner/project-slug` (leading @ stripped)
- `/owner/project-slug/` (slashes stripped)

Sources: [frida_ui/static/script.js:994-1027](), [frida_ui/modules/codeshare.py:18-35]()

## Integration with Session Management

The queue is tightly integrated with the application's session lifecycle:

**Key Integration Points:**

| Operation | Queue Interaction | Session State |
|-----------|------------------|---------------|
| Select app | Queue preserved across app switches | Per-app sessions maintained |
| Spawn & Run | Queue URIs sent in request, then scripts loaded before resume | New session created with combined script |
| Load Sequence | Each URI loaded as separate script into existing session | Existing session, multiple script IDs |
| Detach | Queue unchanged | Session cleared but queue persists |

The queue is application-independent—switching between applications preserves the queue contents. This allows users to set up a standard set of scripts and apply them to multiple applications.

Sources: [frida_ui/static/script.js:667-701](), [frida_ui/static/script.js:1044-1070]()

## Persistence Strategy

The queue uses `localStorage` with key `QUEUE_KEY = 'frida-ui-codeshare-queue'`:

```javascript
// Save operation (script.js:990-992)
function saveCodeshareQueue() {
    try { 
        localStorage.setItem(QUEUE_KEY, JSON.stringify(codeshareQueue)); 
    } catch (e) { 
        console.warn('Failed to save codeshare queue', e); 
    }
}

// Restore operation (script.js:935-938)
try {
    const saved = localStorage.getItem(QUEUE_KEY);
    if (saved) codeshareQueue = JSON.parse(saved);
} catch (e) { /* ignore */ }
```

The queue is automatically restored when `renderCodeshareQueue()` is called during page initialization. All mutation operations (`addCodeshare`, `removeCodeshare`, `moveCodeshare`) call `saveCodeshareQueue()` to persist changes immediately.

Sources: [frida_ui/static/script.js:12](), [frida_ui/static/script.js:932-942](), [frida_ui/static/script.js:990-992]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [frida_ui/__init__.py](frida_ui/__init__.py)
- [setup.py](setup.py)

</details>



This guide is intended for developers who want to contribute to or modify frida-ui. It covers the package structure, development environment setup, and key extension points for adding functionality.

For general usage instructions, see [Getting Started](#2). For details on the backend architecture, see [Backend Architecture](#4). For frontend architecture details, see [Frontend Architecture](#3).

---

## Package Structure

The frida-ui project follows standard Python package conventions with a specific directory layout designed for distribution via PyPI.

### Directory Layout

```mermaid
graph TB
    Root["frida-ui/<br/>(Repository Root)"]
    
    Root --> Setup["setup.py<br/>Package Configuration"]
    Root --> ReadMe["README.md<br/>Documentation"]
    Root --> GitIgnore[".gitignore<br/>VCS Exclusions"]
    
    Root --> FridaUI["frida_ui/<br/>(Python Package)"]
    
    FridaUI --> InitPy["__init__.py<br/>Package Metadata"]
    FridaUI --> ServerPy["server.py<br/>FastAPI Application"]
    FridaUI --> StaticDir["static/<br/>(Bundled Assets)"]
    FridaUI --> ModulesDir["modules/<br/>(Backend Logic)"]
    
    StaticDir --> IndexHTML["index.html"]
    StaticDir --> ScriptJS["script.js"]
    StaticDir --> StylesCSS["styles.css"]
    StaticDir --> FaviconICO["favicon.ico"]
    
    ModulesDir --> FridaMgr["frida_manager.py"]
    ModulesDir --> CodeShare["codeshare.py"]
    
    Setup -.defines.-> EntryPoint["Console Script<br/>'frida-ui' command"]
    EntryPoint -.executes.-> ServerMain["server:main()"]
    
    Setup -.bundles.-> StaticDir
    Setup -.specifies.-> Dependencies["Dependencies<br/>- fastapi<br/>- uvicorn<br/>- frida<br/>- pydantic"]
```

**Sources:** [setup.py:1-44](), [frida_ui/__init__.py:1-4](), [README.md:1-215]()

### Package Configuration (setup.py)

The [setup.py:1-44]() file defines the package metadata, dependencies, and installation behavior:

| Configuration | Value/Purpose |
|--------------|---------------|
| **Package Name** | `frida-ui` |
| **Version Source** | Imported from [frida_ui/__init__.py:3]() using `__version__` |
| **Package Discovery** | `find_packages()` automatically discovers the `frida_ui` package |
| **Static Asset Bundling** | [setup.py:23-25]() `package_data` includes `frida_ui/static/*` |
| **Dependencies** | [setup.py:26-31]() lists `fastapi`, `uvicorn`, `frida`, `pydantic` |
| **Console Script** | [setup.py:32-36]() creates `frida-ui` command pointing to `frida_ui.server:main` |
| **Python Requirement** | [setup.py:42]() requires Python >= 3.7 |

The `include_package_data=True` flag at [setup.py:22]() combined with `package_data` ensures that the entire `static/` directory is included in the distribution package, allowing the FastAPI server to serve frontend files after installation.

**Sources:** [setup.py:1-44]()

### Console Script Entry Point Mechanism

```mermaid
sequenceDiagram
    participant User as "Developer/User"
    participant Shell as "Shell Environment"
    participant EntryPoint as "frida-ui<br/>Console Script"
    participant SetupTools as "setuptools<br/>Entry Point System"
    participant ServerMain as "frida_ui.server:main()"
    participant Uvicorn as "uvicorn.run()"
    
    User->>Shell: $ frida-ui --reload
    Shell->>EntryPoint: Execute console script
    EntryPoint->>SetupTools: Lookup entry_points['console_scripts']
    SetupTools->>ServerMain: Import and call main()
    ServerMain->>ServerMain: Parse CLI arguments (--host, --port, --reload)
    ServerMain->>Uvicorn: uvicorn.run(app, host, port, reload=True)
    Uvicorn-->>User: Server listening on host:port
```

The console script mechanism defined at [setup.py:32-36]() creates an executable `frida-ui` command that:

1. Is installed to the Python environment's `bin/` or `Scripts/` directory
2. Imports the `main` function from `frida_ui.server` module
3. Executes `main()` with command-line arguments passed through

This allows users to run `frida-ui` from any directory after installation, without needing to know the module path.

**Sources:** [setup.py:32-36](), [README.md:106-119]()

### Package Version Management

The package version is centrally defined in [frida_ui/__init__.py:3]():

```python
__version__ = "1.1.0"
```

This version string is:
- Imported by [setup.py:12]() for package registration
- Used in [setup.py:19-20]() to construct the download URL
- Available at runtime for version checking

When releasing a new version, only [frida_ui/__init__.py:3]() needs to be updated.

**Sources:** [frida_ui/__init__.py:1-4](), [setup.py:12](), [setup.py:19-20]()

---

## Development Setup

### Installing from Source

For development work, install the package in editable mode to avoid reinstalling after each code change:

```bash
# Clone the repository
git clone https://github.com/adityatelange/frida-ui.git
cd frida-ui

# Install in editable mode with uv (recommended)
uv pip install -e .

# Or with pip
pip install -e .
```

The `-e` flag creates an editable installation where changes to source files are immediately reflected without reinstalling. This is essential for iterative development.

**Customizing Frida Version During Development:**

Match your `frida-server` version by specifying the frida package version:

```bash
# Install with specific Frida version
uv pip install -e . --override frida==16.7.19

# Or with pip
pip install -e . frida==16.7.19
```

**Sources:** [README.md:88-98]()

### Running the Development Server

The `--reload` flag enables auto-reload, which automatically restarts the server when source files change:

```bash
frida-ui --reload
```

This invokes `uvicorn.run()` with `reload=True`, which watches Python files for changes. When a file is modified, Uvicorn restarts the worker process, loading the updated code.

**Available CLI Arguments:**

| Argument | Default | Purpose |
|----------|---------|---------|
| `--host` | `127.0.0.1` | Bind address for the server |
| `--port` | `8000` | Port to listen on |
| `--reload` | `False` | Enable auto-reload on code changes |

Example with all options:

```bash
frida-ui --host 0.0.0.0 --port 9000 --reload
```

**Sources:** [README.md:106-121]()

### Development Workflow Diagram

```mermaid
graph LR
    subgraph "Development Cycle"
        Edit["Edit Source Files<br/>- server.py<br/>- frida_manager.py<br/>- codeshare.py<br/>- static files"]
        
        Save["Save Changes"]
        
        Reload["Uvicorn Detects Change<br/>(if --reload enabled)"]
        
        Restart["Server Restarts<br/>Automatically"]
        
        Test["Test in Browser<br/>http://localhost:8000"]
        
        Debug["Debug Issues<br/>- Console logs<br/>- Browser DevTools<br/>- Python exceptions"]
        
        Edit --> Save
        Save --> Reload
        Reload --> Restart
        Restart --> Test
        Test --> Debug
        Debug --> Edit
    end
    
    subgraph "Static File Changes"
        EditStatic["Edit static/<br/>- index.html<br/>- script.js<br/>- styles.css"]
        
        RefreshBrowser["Refresh Browser<br/>(no server restart needed)"]
        
        EditStatic --> Save
        Save --> RefreshBrowser
        RefreshBrowser --> Test
    end
```

**Key Points:**

- **Backend changes** (`.py` files) require server restart, which is automatic with `--reload`
- **Frontend changes** (files in `static/`) only require browser refresh, no server restart needed
- FastAPI serves static files directly from [frida_ui/static/](), so changes are immediately visible

**Sources:** [README.md:106-121]()

### Understanding .gitignore Patterns

The [.gitignore:1-208]() file excludes development artifacts and build outputs from version control:

**Critical Patterns for Development:**

| Pattern | Purpose |
|---------|---------|
| `__pycache__/` | Excludes Python bytecode cache directories |
| `*.py[cod]` | Excludes compiled Python files |
| `build/`, `dist/` | Excludes package build artifacts |
| `*.egg-info/` | Excludes package metadata generated during installation |
| `.venv/`, `venv/` | Excludes virtual environments |
| `.ruff_cache/` | Excludes Ruff linter cache |

**When working on the package:**

1. Build artifacts (`dist/`, `build/`) are regenerated by `python setup.py sdist bdist_wheel`
2. `.egg-info` directories are created during `pip install -e .`
3. `__pycache__` directories are automatically created by Python runtime
4. Virtual environments should be created outside the repository or in ignored directories

These patterns ensure that only source code and configuration files are tracked, not generated artifacts.

**Sources:** [.gitignore:1-208]()

---

## Key Extension Points

This section identifies where to add new functionality to frida-ui.

### Adding New API Endpoints

```mermaid
graph TB
    subgraph "API Endpoint Addition Flow"
        Requirement["New Feature Requirement<br/>(e.g., 'List installed certificates')"]
        
        Step1["1. Add Method to FridaManager<br/>frida_ui/modules/frida_manager.py"]
        Step2["2. Define Pydantic Model<br/>frida_ui/server.py<br/>(if needed for request/response)"]
        Step3["3. Create FastAPI Endpoint<br/>frida_ui/server.py<br/>@app.get() or @app.post()"]
        Step4["4. Update Frontend<br/>frida_ui/static/script.js<br/>Add API call + UI handler"]
        Step5["5. Update UI Structure<br/>frida_ui/static/index.html<br/>(if new controls needed)"]
        Step6["6. Style New Elements<br/>frida_ui/static/styles.css<br/>(if new controls added)"]
        
        Requirement --> Step1
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
        Step4 --> Step5
        Step5 --> Step6
    end
    
    Example["Example: Get Device Battery<br/>1. frida_manager.get_battery(device_id)<br/>2. BatteryResponse model<br/>3. @app.get('/api/devices/{id}/battery')<br/>4. apiCall('/api/devices/...', 'GET')<br/>5. Add battery indicator to header<br/>6. Style battery indicator"]
    
    Step6 -.example.-> Example
```

**Detailed Steps:**

**1. Backend Logic (FridaManager):**

Add new methods to `frida_manager.py` to encapsulate Frida operations. Follow the existing pattern:

```python
def new_frida_operation(self, device_id, ...):
    """
    Description of operation.
    Returns dict with operation results.
    """
    with self._lock:
        # Thread-safe state access
        device = self._get_device(device_id)
        # Frida operation
        result = device.some_frida_method()
        return {"status": "success", "data": result}
```

**2. Request/Response Models (server.py):**

Define Pydantic models for type validation if the endpoint has structured input/output.

**3. FastAPI Endpoint (server.py):**

Create the endpoint following REST conventions:

```python
@app.get("/api/devices/{device_id}/new-operation")
async def new_operation(device_id: str):
    result = frida_manager.new_frida_operation(device_id)
    return result
```

**4-6. Frontend Updates:**

Update `script.js` to call the endpoint, `index.html` for UI elements, and `styles.css` for styling.

**Sources:** Architecture diagrams

### Frontend Modification Points

**Key Files and Their Roles:**

| File | Modification Type | Examples |
|------|------------------|----------|
| **index.html** | Add UI elements | New buttons, forms, panels, modals |
| **script.js** | Add behavior | Event handlers, API calls, state management |
| **styles.css** | Add styles | Component styling, layout adjustments, theme colors |

**Common Modification Patterns:**

**Adding a New Button:**
1. Add button element to `index.html` with unique ID
2. Add click event listener in `script.js`
3. Implement handler function that calls backend API
4. Update UI based on response
5. Style button in `styles.css` using existing CSS variables

**Adding State Tracking:**
1. Create global variable in `script.js` (e.g., `let newFeatureState = {};`)
2. Implement `saveToLocalStorage()` and `loadFromLocalStorage()` for persistence
3. Update state in response to user actions
4. Restore state on page load

**Sources:** Architecture diagrams

### Backend Service Extension Points

```mermaid
graph TB
    subgraph "FridaManager Extension Points"
        StateTracking["Thread-Safe State<br/>- sessions: dict<br/>- scripts: dict<br/>- message_queues: dict<br/>- _lock: threading.Lock"]
        
        DeviceOps["Device Operations<br/>- add_remote_device()<br/>- remove_remote_device()<br/>- _get_device()"]
        
        SessionOps["Session Operations<br/>- attach()<br/>- spawn_and_attach()<br/>- spawn_and_run()<br/>- detach()"]
        
        ScriptOps["Script Operations<br/>- create_script()<br/>- _wrap_script()<br/>- list_script_messages()"]
        
        NewDeviceOp["New Device Op<br/>(e.g., list_certs)"]
        NewSessionOp["New Session Op<br/>(e.g., trace_method)"]
        NewScriptOp["New Script Op<br/>(e.g., hot_reload)"]
        
        DeviceOps -.extend.-> NewDeviceOp
        SessionOps -.extend.-> NewSessionOp
        ScriptOps -.extend.-> NewScriptOp
        
        NewDeviceOp -.accesses.-> StateTracking
        NewSessionOp -.accesses.-> StateTracking
        NewScriptOp -.accesses.-> StateTracking
    end
    
    subgraph "External Integration Points"
        CodeShareFetch["codeshare.py<br/>fetch_codeshare_script()"]
        
        NewExternal["New External Service<br/>(e.g., fetch from GitHub Gists)"]
        
        CodeShareFetch -.pattern.-> NewExternal
    end
```

**Adding New FridaManager Operations:**

1. **Device-level operations:** Add methods that call `self._get_device(device_id)` and use Frida device APIs
2. **Session-level operations:** Add methods that track sessions in `self.sessions` dict and use Frida session APIs
3. **Script-level operations:** Add methods that manage scripts in `self.scripts` dict and handle message queues

**Thread Safety:**

All state modifications must be protected by `self._lock`:

```python
def new_operation(self, ...):
    with self._lock:
        # Safe to read/write self.sessions, self.scripts, etc.
        pass
```

**Adding External Service Integrations:**

Follow the pattern established in `codeshare.py`:
1. Create new module in `frida_ui/modules/`
2. Implement fetch function with error handling
3. Return standardized response format
4. Import and use in `server.py` endpoints

**Sources:** Architecture diagrams

### Testing Changes

**Manual Testing Workflow:**

1. **Start development server:** `frida-ui --reload`
2. **Connect target device:** Ensure `frida-server` is running and device is visible
3. **Test in browser:** Navigate to `http://localhost:8000`
4. **Check browser console:** Open DevTools (F12) to see JavaScript errors and API responses
5. **Check server logs:** Uvicorn prints logs to terminal, including Python exceptions
6. **Test edge cases:** Try invalid inputs, network failures, device disconnections

**Debugging Tools:**

- **Browser DevTools:** Network tab shows API requests/responses, Console shows JS errors
- **Python print/logging:** Add `print()` statements in backend code (visible in server logs)
- **Frida errors:** `FridaManager` catches and returns Frida exceptions as error responses

**Common Issues:**

| Issue | Cause | Solution |
|-------|-------|----------|
| Static files not updating | Browser cache | Hard refresh (Ctrl+Shift+R) |
| API endpoint not found | Route not defined or typo | Check FastAPI routes and browser Network tab |
| Session disconnected | Frida version mismatch | Ensure frida-ui and frida-server versions match |
| Script injection fails | JavaScript syntax error | Check script syntax and Frida console output |

**Sources:** [README.md:100-101]()

---

## Build and Distribution

### Creating Distribution Packages

To build distributable packages for PyPI:

```bash
# Install build tools
pip install build twine

# Create source distribution and wheel
python -m build

# This creates:
# - dist/frida-ui-<version>.tar.gz (source distribution)
# - dist/frida_ui-<version>-py3-none-any.whl (wheel)
```

The build process:
1. Reads [setup.py:1-44]() for package configuration
2. Includes all Python files from `find_packages()`
3. Bundles static assets specified in [setup.py:23-25]() `package_data`
4. Creates importable package with console script entry point

**Sources:** [setup.py:1-44]()

### Package Distribution Structure

After installation via pip, the package structure in the Python environment:

```
site-packages/
└── frida_ui/
    ├── __init__.py
    ├── server.py
    ├── modules/
    │   ├── frida_manager.py
    │   └── codeshare.py
    └── static/
        ├── index.html
        ├── script.js
        ├── styles.css
        └── favicon.ico

Scripts/  (or bin/ on Unix)
└── frida-ui  (executable console script)
```

The console script at `Scripts/frida-ui` contains auto-generated code that imports and calls `frida_ui.server:main`, enabling users to run `frida-ui` from any directory.

**Sources:** [setup.py:21-36]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/__init__.py](frida_ui/__init__.py)
- [frida_ui/modules/__init__.py](frida_ui/modules/__init__.py)
- [setup.py](setup.py)

</details>



This document describes the Python package layout of frida-ui, explaining how the source code is organized into a distributable package, how static frontend assets are bundled, and how the console script entrypoint is configured for command-line execution. For information about setting up a development environment, see [Development Setup](#6.2). For information about the REST API implementation, see [REST API Server](#4.1).

## Package Layout Overview

Frida-ui follows the standard Python package structure with a top-level `frida_ui` package directory containing all application code and assets. The package is configured for distribution via PyPI using `setuptools`.

```mermaid
graph TD
    Root["Repository Root"]
    Setup["setup.py<br/>Package Configuration"]
    Readme["README.md<br/>Package Description"]
    
    PkgDir["frida_ui/<br/>Main Package"]
    Init["frida_ui/__init__.py<br/>Version Definition"]
    Server["frida_ui/server.py<br/>FastAPI Application"]
    
    ModulesDir["frida_ui/modules/<br/>Subpackage"]
    ModulesInit["frida_ui/modules/__init__.py<br/>Empty Initializer"]
    FridaMgr["frida_ui/modules/frida_manager.py<br/>Frida Abstraction"]
    CodeShare["frida_ui/modules/codeshare.py<br/>Script Fetching"]
    
    StaticDir["frida_ui/static/<br/>Frontend Assets"]
    HTML["frida_ui/static/index.html"]
    CSS["frida_ui/static/styles.css"]
    JS["frida_ui/static/script.js"]
    Favicon["frida_ui/static/favicon.ico"]
    
    Root --> Setup
    Root --> Readme
    Root --> PkgDir
    
    PkgDir --> Init
    PkgDir --> Server
    PkgDir --> ModulesDir
    PkgDir --> StaticDir
    
    ModulesDir --> ModulesInit
    ModulesDir --> FridaMgr
    ModulesDir --> CodeShare
    
    StaticDir --> HTML
    StaticDir --> CSS
    StaticDir --> JS
    StaticDir --> Favicon
```

**Sources:** [setup.py:1-44](), [frida_ui/__init__.py:1-4](), [frida_ui/modules/__init__.py:1]()

The package structure consists of:

| Path | Type | Purpose |
|------|------|---------|
| `frida_ui/` | Package directory | Main package containing all application code |
| `frida_ui/__init__.py` | Module initializer | Defines package version |
| `frida_ui/server.py` | Python module | FastAPI application and main entry point |
| `frida_ui/modules/` | Subpackage | Contains backend logic modules |
| `frida_ui/modules/__init__.py` | Module initializer | Empty file marking directory as package |
| `frida_ui/modules/frida_manager.py` | Python module | Frida abstraction layer |
| `frida_ui/modules/codeshare.py` | Python module | CodeShare script fetching |
| `frida_ui/static/` | Directory | Frontend static assets |
| `frida_ui/static/*.html` | HTML files | UI structure |
| `frida_ui/static/*.css` | CSS files | Visual styling |
| `frida_ui/static/*.js` | JavaScript files | Application logic |
| `setup.py` | Configuration | Package metadata and installation config |

## Version Management

The package version is defined in a single location and imported by `setup.py` during package building. This pattern ensures version consistency across the codebase.

```mermaid
graph LR
    Init["frida_ui/__init__.py<br/>__version__ = '1.1.0'"]
    Setup["setup.py<br/>Line 12"]
    Import["__import__('frida_ui').__version__"]
    
    Init --> Import
    Import --> Setup
    Setup --> Distribution["Package Metadata<br/>version='1.1.0'"]
```

**Sources:** [frida_ui/__init__.py:3](), [setup.py:12](), [setup.py:19-20]()

The version string `__version__` is defined at [frida_ui/__init__.py:3]() and dynamically imported by [setup.py:12]() using `__import__("frida_ui").__version__`. This approach allows the version to be accessed programmatically within the application while ensuring that `setup.py` always uses the same version value. The version is also used to construct the download URL at [setup.py:19-20]().

## Package Configuration

The `setup.py` file configures all aspects of the package distribution using `setuptools`. This includes metadata, dependencies, package discovery, static file bundling, and console script registration.

### Package Discovery and Data Files

```mermaid
graph TB
    SetupCall["setup()<br/>Function Call"]
    
    FindPkg["find_packages()<br/>Auto-discovers packages"]
    IncludeData["include_package_data=True<br/>Enables MANIFEST.in"]
    PkgData["package_data={'frida_ui': ['static/*']}<br/>Explicit static file glob"]
    
    Discovery["Package Discovery"]
    Bundling["Static File Bundling"]
    
    SetupCall --> FindPkg
    SetupCall --> IncludeData
    SetupCall --> PkgData
    
    FindPkg --> Discovery
    IncludeData --> Bundling
    PkgData --> Bundling
    
    Discovery --> Result["Packages:<br/>- frida_ui<br/>- frida_ui.modules"]
    Bundling --> Included["Bundled Files:<br/>- static/index.html<br/>- static/styles.css<br/>- static/script.js<br/>- static/favicon.ico"]
```

**Sources:** [setup.py:21-25]()

The [setup.py:21]() call to `find_packages()` automatically discovers the `frida_ui` package and its `frida_ui.modules` subpackage by scanning for directories containing `__init__.py` files. 

Static assets are bundled using two mechanisms:
- [setup.py:22]() sets `include_package_data=True` to enable `MANIFEST.in` inclusion patterns
- [setup.py:23-25]() explicitly declares `package_data={"frida_ui": ["static/*"]}` to bundle all files in the `static/` directory

This ensures that HTML, CSS, JavaScript, and other frontend assets are included in the distributed wheel package and accessible at runtime via the `frida_ui.static` package resource.

### Dependency Specification

The package declares four runtime dependencies that are automatically installed when frida-ui is installed:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `fastapi` | (none) | Web framework for REST API |
| `uvicorn` | (none) | ASGI server for serving FastAPI |
| `frida` | (none) | Python bindings for Frida instrumentation |
| `pydantic` | (none) | Data validation for API schemas |

**Sources:** [setup.py:26-31]()

The [setup.py:26-31]() `install_requires` list specifies these dependencies without version constraints, allowing pip to install the latest compatible versions. Version compatibility between the `frida` Python package and the `frida-server` binary running on target devices must be managed manually by the user (see [Getting Started](#2)).

### Console Script Entrypoint

The package registers a console script that creates a `frida-ui` command-line executable when the package is installed.

```mermaid
graph LR
    EntryPoint["entry_points Configuration<br/>setup.py:32-36"]
    ConsoleScript["console_scripts List"]
    Mapping["'frida-ui=frida_ui.server:main'"]
    
    Command["Command Line<br/>$ frida-ui"]
    Function["frida_ui.server:main()<br/>Function Invocation"]
    UvicornRun["Uvicorn ASGI Server<br/>Serves FastAPI App"]
    
    EntryPoint --> ConsoleScript
    ConsoleScript --> Mapping
    
    Command --> Mapping
    Mapping --> Function
    Function --> UvicornRun
```

**Sources:** [setup.py:32-36]()

The [setup.py:32-36]() `entry_points` configuration registers `frida-ui` as a console script that invokes the `main()` function in `frida_ui.server` when executed. This mechanism:

1. Creates a platform-specific executable (e.g., `frida-ui` on Unix, `frida-ui.exe` on Windows)
2. Installs it in the Python environment's `bin/` or `Scripts/` directory
3. Automatically makes it available in the system PATH
4. Handles Python environment activation transparently

When a user runs `frida-ui` from the command line, Python invokes `frida_ui.server:main()`, which starts the Uvicorn server to serve the FastAPI application on `localhost:8000`.

## Package Metadata

The setup configuration includes standard metadata fields required for PyPI distribution:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"frida-ui"` | PyPI package name |
| `version` | Imported from `__version__` | Semantic version string |
| `description` | Short description | PyPI listing summary |
| `long_description` | Contents of `README.md` | Full documentation on PyPI |
| `long_description_content_type` | `"text/markdown"` | Enables Markdown rendering |
| `author` | `"adityatelange"` | Package maintainer |
| `license` | `"MIT"` | Open source license |
| `url` | GitHub repository URL | Project homepage |
| `download_url` | GitHub release archive URL | Source code download |
| `python_requires` | `">=3.7"` | Minimum Python version |

**Sources:** [setup.py:10-42]()

The [setup.py:7-8]() code reads the `README.md` file and uses its contents as the `long_description` at [setup.py:14](), ensuring that PyPI displays the full project documentation. The [setup.py:42]() `python_requires=">=3.7"` constraint ensures the package is only installed on compatible Python versions.

## Static Asset Access Pattern

At runtime, the FastAPI application in `server.py` serves static files using the bundled `frida_ui.static` package resource. The pattern for accessing bundled static files is:

```mermaid
graph TB
    Request["HTTP Request<br/>GET /static/index.html"]
    StaticMount["StaticFiles Mount<br/>app.mount('/static')"]
    PkgResource["importlib.resources<br/>or __file__ resolution"]
    StaticDir["frida_ui/static/<br/>Installed Directory"]
    File["index.html<br/>Served to Browser"]
    
    Request --> StaticMount
    StaticMount --> PkgResource
    PkgResource --> StaticDir
    StaticDir --> File
```

**Sources:** [setup.py:23-25]()

The [setup.py:23-25]() `package_data` configuration ensures that all files matching `frida_ui/static/*` are copied into the installed package directory. The FastAPI application then mounts this directory to serve frontend assets at the `/static/` URL path. This approach allows the entire application (frontend and backend) to be distributed as a single Python package without requiring separate asset management or build tools.

## Installation Workflow

The package can be installed using standard Python package managers. The installation process handles all dependencies and console script registration automatically.

```mermaid
sequenceDiagram
    participant User
    participant PkgMgr as "Package Manager<br/>(pip/pipx/uv)"
    participant PyPI
    participant Setup as "setup.py"
    participant Site as "site-packages/"
    
    User->>PkgMgr: pip install frida-ui
    PkgMgr->>PyPI: Download frida-ui wheel/sdist
    PyPI-->>PkgMgr: Package archive
    
    alt Source Distribution
        PkgMgr->>Setup: python setup.py build
        Setup->>Setup: Execute find_packages()
        Setup->>Setup: Read __version__
        Setup->>Setup: Read README.md
        Setup-->>PkgMgr: Built wheel
    end
    
    PkgMgr->>PkgMgr: Check install_requires
    PkgMgr->>PyPI: Download dependencies<br/>(fastapi, uvicorn, frida, pydantic)
    PyPI-->>PkgMgr: Dependency packages
    
    PkgMgr->>Site: Install packages to site-packages/
    PkgMgr->>Site: Copy frida_ui/ directory
    PkgMgr->>Site: Copy frida_ui/modules/ directory
    PkgMgr->>Site: Copy frida_ui/static/* files
    
    PkgMgr->>PkgMgr: Process entry_points
    PkgMgr->>Site: Create frida-ui executable in bin/
    
    PkgMgr-->>User: Installation complete
    User->>Site: frida-ui (execute command)
    Site->>Site: Invoke frida_ui.server:main()
```

**Sources:** [setup.py:1-44]()

When installing from source, the package manager executes [setup.py:1-44]() to build the distribution. The [setup.py:4]() import of `find_packages()` discovers all packages, [setup.py:12]() imports the version from `__init__.py`, and [setup.py:7-8]() reads the README for the long description. The built package includes all Python modules and static files specified in [setup.py:23-25](), and creates the console script executable as defined in [setup.py:32-36]().

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [frida_ui/server.py](frida_ui/server.py)
- [setup.py](setup.py)

</details>



This document guides developers through setting up a local development environment for frida-ui, running the server with hot-reload capabilities, and understanding the project's development workflow. For information about the package structure and how components are organized, see [Package Structure](#6.1). For production deployment and installation from PyPI, see [Getting Started](#2).

---

## Prerequisites

Before setting up the development environment, ensure you have the following installed:

- **Python 3.7+** - Required runtime for the application
- **Git** - For cloning the repository
- **pip/pipx/uv** - Package management tools (uv recommended for development)
- **frida-server** - Must be running on target device (see [Getting Started](#2))

The development setup assumes you want to modify frida-ui source code and test changes locally before contributing or deploying.

Sources: [README.md:69-72]()

---

## Cloning the Repository

Clone the frida-ui repository from GitHub:

```bash
git clone https://github.com/adityatelange/frida-ui.git
cd frida-ui
```

The repository structure includes:
- `frida_ui/` - Main Python package containing server code
- `frida_ui/static/` - Frontend assets (HTML, CSS, JS)
- `frida_ui/modules/` - Backend modules (frida_manager, codeshare)
- `setup.py` - Package configuration and dependencies
- `README.md` - User-facing documentation

### Development Repository Structure

```mermaid
graph TB
    Repo["frida-ui/<br/>Git Repository"]
    
    Repo --> Setup["setup.py<br/>Package Metadata"]
    Repo --> Gitignore[".gitignore<br/>Exclusion Rules"]
    Repo --> Package["frida_ui/<br/>Python Package"]
    
    Package --> ServerPy["server.py<br/>FastAPI App & Entry Point"]
    Package --> InitPy["__init__.py<br/>Version Info"]
    Package --> Modules["modules/<br/>Backend Logic"]
    Package --> Static["static/<br/>Frontend Assets"]
    
    Modules --> FridaMgr["frida_manager.py"]
    Modules --> CodeShare["codeshare.py"]
    
    Static --> HTML["index.html"]
    Static --> CSS["styles.css"]
    Static --> JS["script.js"]
    Static --> Favicon["favicon.ico"]
    
    Setup -->|"Defines dependencies"| Deps["Dependencies:<br/>fastapi, uvicorn,<br/>frida, pydantic"]
    Setup -->|"Defines entry point"| EntryPoint["console_scripts:<br/>frida-ui=frida_ui.server:main"]
```

Sources: [setup.py:1-43](), [README.md:1-215]()

---

## Installing in Development Mode

Install the package in editable mode so that code changes take effect without reinstalling:

### Using uv (Recommended)

```bash
# Install in editable mode with all dependencies
uv pip install -e .

# Or specify a specific Frida version
uv pip install -e . --with frida==16.7.19
```

### Using pip

```bash
# Install in editable mode
pip install -e .

# Or with specific Frida version
pip install -e . "frida==16.7.19"
```

The `-e` flag installs the package in "editable" or "development" mode, which creates a symbolic link from the site-packages directory to your source code directory. This means:
- Changes to Python files (`.py`) take effect immediately with `--reload`
- Changes to static files (HTML, CSS, JS) take effect after browser refresh
- No need to reinstall after each change

### Dependency Installation

The [setup.py:26-31]() file defines four core dependencies:

| Dependency | Purpose | Version Requirements |
|-----------|---------|---------------------|
| `fastapi` | Web framework for REST API | No pinned version |
| `uvicorn` | ASGI server to run FastAPI | No pinned version |
| `frida` | Python bindings for Frida | Must match frida-server version |
| `pydantic` | Data validation for API models | No pinned version |

Sources: [setup.py:26-31](), [README.md:78-98]()

---

## Running the Development Server

The development server supports hot-reload, which automatically restarts the server when Python source files change.

### Basic Development Command

```bash
frida-ui --reload
```

This starts the server on `http://127.0.0.1:8000` with auto-reload enabled.

### Command-Line Options

The `main()` function in [server.py:225-254]() defines three command-line arguments:

```bash
frida-ui [OPTIONS]
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--host` | string | `127.0.0.1` | Host address to bind the server |
| `--port` | integer | `8000` | Port number to listen on |
| `--reload` | flag | `False` | Enable auto-reload on code changes |

**Examples:**

```bash
# Development mode with reload
frida-ui --reload

# Custom host and port with reload
frida-ui --host 0.0.0.0 --port 9000 --reload

# Production mode (no reload)
frida-ui
```

### Development vs Production Mode

The `--reload` flag affects several server behaviors:

```mermaid
graph LR
    ReloadFlag["--reload flag"]
    
    ReloadFlag -->|"True"| DevMode["Development Mode"]
    ReloadFlag -->|"False"| ProdMode["Production Mode"]
    
    DevMode --> LogLevel1["log_level='debug'"]
    DevMode --> AccessLog1["access_log=True"]
    DevMode --> Reload1["reload=True"]
    DevMode --> WatchFiles["Watches .py files<br/>Auto-restarts on change"]
    
    ProdMode --> LogLevel2["log_level='info'"]
    ProdMode --> AccessLog2["access_log=False"]
    ProdMode --> Reload2["reload=False"]
    ProdMode --> NoWatch["No file watching<br/>Manual restart required"]
```

Implementation in [server.py:246-254]():

```python
log_level = "debug" if args.reload else "info"
uvicorn.run(
    "frida_ui.server:app",
    host=args.host,
    port=args.port,
    log_level=log_level,
    reload=args.reload,
    access_log=args.reload,
)
```

**Development Mode Benefits:**
- **Auto-reload**: Server restarts when `.py` files change
- **Debug logging**: Verbose logs for troubleshooting
- **Access logs**: HTTP request/response logging for debugging

**Production Mode Characteristics:**
- **No auto-reload**: Requires manual restart for changes
- **Info logging**: Less verbose, cleaner output
- **No access logs**: Reduced log volume

Sources: [server.py:225-254](), [README.md:103-121]()

---

## Development Workflow

### Server Startup Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "frida-ui CLI<br/>(server:main)"
    participant ArgParse as "argparse<br/>Argument Parser"
    participant Uvicorn as "uvicorn.run()"
    participant FastAPI as "FastAPI App<br/>(server:app)"
    participant FridaMgr as "FridaManager<br/>Instance"
    participant Browser as "Web Browser"
    
    Dev->>CLI: "frida-ui --reload"
    CLI->>ArgParse: "Parse arguments"
    ArgParse-->>CLI: "args object"
    
    CLI->>Uvicorn: "uvicorn.run(<br/>reload=True,<br/>log_level='debug')"
    
    Uvicorn->>FastAPI: "Import frida_ui.server:app"
    
    FastAPI->>FridaMgr: "Initialize FridaManager()"
    
    alt Frida initialization fails
        FridaMgr-->>FastAPI: "Exception"
        FastAPI->>CLI: "exit('Fatal error...')"
        CLI-->>Dev: "Error message & exit"
    else Frida initialized successfully
        FridaMgr-->>FastAPI: "FridaManager instance"
        FastAPI->>Uvicorn: "App ready"
        Uvicorn->>Dev: "Print startup info"
        
        Note over Uvicorn: "Watching .py files<br/>for changes"
        
        Dev->>Browser: "Open localhost:8000"
        Browser->>FastAPI: "GET /"
        FastAPI-->>Browser: "index.html"
    end
```

Sources: [server.py:225-254](), [server.py:23-28]()

### Making Code Changes

**Backend Changes (Python files):**

When you modify any `.py` file in the `frida_ui/` directory with `--reload` enabled:

1. Uvicorn's file watcher detects the change
2. Server process is terminated gracefully
3. New process starts with updated code
4. Active sessions may be lost (browser reconnects automatically)

**Frontend Changes (Static files):**

When you modify files in `frida_ui/static/`:

1. No server restart required
2. Refresh browser to see changes (`Ctrl+R` or `Cmd+R`)
3. Hard refresh may be needed for CSS changes (`Ctrl+Shift+R` or `Cmd+Shift+R`)

**Example Development Cycle:**

```mermaid
graph TB
    Start["Developer makes changes"]
    
    Start -->|"Edit .py file"| PyChange["Python Code Change"]
    Start -->|"Edit .html/.css/.js"| StaticChange["Static File Change"]
    
    PyChange --> UvicornDetects["Uvicorn detects change"]
    UvicornDetects --> Restart["Server auto-restarts"]
    Restart --> BrowserReconnect["Browser reconnects<br/>(may need refresh)"]
    
    StaticChange --> BrowserRefresh["Refresh browser<br/>(F5 or Ctrl+R)"]
    
    BrowserReconnect --> Test["Test changes"]
    BrowserRefresh --> Test
    
    Test -->|"Issues found"| Start
    Test -->|"Works correctly"| Commit["Commit changes"]
```

Sources: [server.py:246-254]()

---

## Understanding .gitignore Patterns

The [.gitignore:1-208]() file excludes files from version control. Understanding these patterns helps maintain a clean repository.

### Key Exclusion Categories

| Category | Patterns | Reason |
|----------|----------|--------|
| **Python Bytecode** | `__pycache__/`, `*.pyc`, `*.pyo` | Generated at runtime, not source code |
| **Build Artifacts** | `build/`, `dist/`, `*.egg-info/` | Generated by setup.py, not needed in VCS |
| **Virtual Environments** | `.venv`, `venv/`, `env/` | Local Python environments |
| **IDE/Editor Files** | `.vscode/`, `.idea/`, `.cursorignore` | User-specific settings |
| **Dependency Locks** | `uv.lock`, `Pipfile.lock`, `poetry.lock` | (Commented out - could be tracked) |
| **Cache Files** | `.ruff_cache/`, `.pytest_cache/` | Tool-specific cache directories |
| **Config Files** | `.pypirc`, `.env` | May contain secrets |

### Build and Distribution Exclusions

The following patterns ensure only source code is committed, not build artifacts:

```
build/              # setuptools build directory
dist/               # Distribution packages (wheels, tarballs)
*.egg-info/         # Package metadata
.eggs/              # Legacy egg format
__pycache__/        # Python bytecode cache
*.pyc, *.pyo        # Compiled Python files
```

**Why this matters:** When you run `pip install -e .`, these directories are created but should never be committed. The [setup.py:10-43]() file defines how to rebuild them from source.

### Development Environment Exclusions

Virtual environments and local configuration are excluded:

```
.venv               # Common venv directory name
venv/               # Alternative venv name
env/                # Another alternative
.env                # Environment variables file
.envrc              # direnv configuration
```

**Why this matters:** Each developer may use different tools (venv, virtualenv, conda, uv) with different paths. These should be created locally, not shared.

### IDE and Editor Exclusions

```
.vscode/            # Visual Studio Code settings
.idea/              # PyCharm/IntelliJ settings
.cursorignore       # Cursor AI editor config
```

**Why this matters:** Each developer may use different editors with different configurations. These settings are personal preferences and should not be forced on all contributors.

Sources: [.gitignore:1-208]()

---

## Testing Changes

### Manual Testing Workflow

1. **Start development server:**
   ```bash
   frida-ui --reload
   ```

2. **Open browser:**
   Navigate to `http://localhost:8000`

3. **Verify device connection:**
   - Ensure frida-server is running on target device
   - Check that device appears in dropdown
   - Select device and verify app list loads

4. **Test modified functionality:**
   - For API changes: Use browser DevTools Network tab to inspect requests
   - For UI changes: Inspect elements and verify behavior
   - For Frida operations: Check console output for errors

5. **Check server logs:**
   - Watch terminal output for debug logs (enabled with `--reload`)
   - Look for error tracebacks or warnings
   - Verify API endpoints are hit correctly

### Backend Change Testing

When modifying [frida_ui/server.py]() or [frida_ui/modules/frida_manager.py]():

1. Save the file
2. Uvicorn automatically restarts the server
3. Browser may need to reconnect or refresh
4. Test the specific API endpoint that changed
5. Verify error handling works as expected

**Example: Testing a new endpoint**

```mermaid
graph TB
    EditPy["Edit server.py<br/>Add new endpoint"]
    Save["Save file"]
    AutoRestart["Uvicorn auto-restarts"]
    TestAPI["Test with curl or browser"]
    
    EditPy --> Save
    Save --> AutoRestart
    AutoRestart --> TestAPI
    
    TestAPI --> CheckLogs["Check server logs"]
    TestAPI --> CheckResponse["Check HTTP response"]
    
    CheckLogs -->|"Error"| Debug["Debug & fix"]
    CheckResponse -->|"Error"| Debug
    
    CheckLogs -->|"Success"| Pass["Change works"]
    CheckResponse -->|"Success"| Pass
    
    Debug --> EditPy
```

### Frontend Change Testing

When modifying [frida_ui/static/script.js](), [frida_ui/static/index.html](), or [frida_ui/static/styles.css]():

1. Save the file
2. Refresh browser (no server restart needed)
3. Use browser DevTools Console to check for JavaScript errors
4. Use DevTools Elements tab to verify HTML/CSS changes
5. Test user interactions (clicks, keyboard shortcuts, etc.)

**Common Issues:**
- **Cached CSS/JS**: Hard refresh (`Ctrl+Shift+R`) to bypass cache
- **JavaScript errors**: Check browser console for error messages
- **API failures**: Check Network tab for failed HTTP requests

### Version Compatibility Testing

When changing Frida integration code in [frida_ui/modules/frida_manager.py]():

1. Verify the Frida Python library version:
   ```bash
   python -c "import frida; print(frida.__version__)"
   ```

2. Verify frida-server version on device:
   ```bash
   adb shell "/data/local/tmp/frida-server --version"
   ```

3. Ensure versions match (major.minor must be identical)

4. Test core Frida operations:
   - Device enumeration
   - Process listing
   - Attach/spawn operations
   - Script injection
   - Message handling

Sources: [README.md:100-102](), [server.py:225-254]()

---

## Console Script Entry Point

The [setup.py:32-36]() defines the `frida-ui` command as a console script entry point:

```python
entry_points={
    "console_scripts": [
        "frida-ui=frida_ui.server:main",
    ],
}
```

This means:
- Running `frida-ui` executes the `main()` function in [server.py:225-254]()
- The command is available system-wide after installation
- In development mode (`pip install -e .`), changes to `main()` take effect after server restart

### How the Entry Point Works

```mermaid
graph LR
    Shell["Shell Command:<br/>$ frida-ui --reload"]
    
    Shell --> EntryPoint["Console Script Entry Point<br/>Defined in setup.py"]
    
    EntryPoint --> Import["Import:<br/>from frida_ui.server import main"]
    
    Import --> Execute["Execute:<br/>main()"]
    
    Execute --> ArgParse["Parse CLI arguments"]
    ArgParse --> Uvicorn["Start uvicorn server"]
    Uvicorn --> FastAPI["Run FastAPI app"]
```

**Key Files:**
- [setup.py:32-36]() - Defines the entry point mapping
- [server.py:225-254]() - Implements the `main()` function
- [server.py:247-254]() - Calls `uvicorn.run()` with arguments

Sources: [setup.py:32-36](), [server.py:225-254]()

---

## Summary

The development setup for frida-ui involves:

1. **Cloning** the repository from GitHub
2. **Installing** in editable mode with `pip install -e .` or `uv pip install -e .`
3. **Running** with `frida-ui --reload` for auto-restart on code changes
4. **Testing** changes by refreshing browser (frontend) or letting server restart (backend)
5. **Understanding** which files are excluded from version control via `.gitignore`

The `--reload` flag is essential for development as it enables hot-reloading of Python code changes without manual server restarts. Frontend changes (HTML/CSS/JS) only require browser refresh since they are served as static files.

For information about the package structure and how components are organized, see [Package Structure](#6.1). For production deployment instructions, see [Getting Started](#2).

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_ui/server.py](frida_ui/server.py)
- [frida_ui/static/script.js](frida_ui/static/script.js)

</details>



This document provides a comprehensive reference for all REST API endpoints exposed by the Frida-UI backend server. The API is implemented using FastAPI and follows RESTful conventions for resource management. For information about how the frontend consumes these endpoints, see [Frontend Architecture](#3). For implementation details of the backend services that handle these requests, see [Backend Architecture](#4).

## API Overview

The Frida-UI server exposes a JSON-based REST API on port 8000 (configurable via `--port` flag). All endpoints except the root path return JSON responses. There is no authentication mechanism - the server is designed to run locally and communicate with local or remote Frida servers.

**Base URL**: `http://127.0.0.1:8000` (default, configurable via `--host` and `--port`)

**Content Type**: All POST/PUT/DELETE requests must include `Content-Type: application/json`

**Error Handling**: Errors return standard HTTP status codes (400, 404, 500) with JSON body containing a `detail` field describing the error.

Sources: [frida_ui/server.py:1-259]()

### API Endpoint Groups

```mermaid
graph TB
    subgraph "Device Management"
        GET_devices["GET /api/devices"]
        POST_remote["POST /api/devices/remote"]
        DELETE_remote["DELETE /api/devices/remote/:id"]
        GET_processes["GET /api/devices/:id/processes"]
        GET_apps["GET /api/devices/:id/apps"]
    end
    
    subgraph "Session Lifecycle"
        POST_attach["POST /api/attach"]
        POST_spawn["POST /api/spawn"]
        POST_spawn_run["POST /api/spawn_and_run"]
        GET_alive["GET /api/session/:id/alive"]
        POST_detach["POST /api/detach"]
    end
    
    subgraph "Script Management"
        POST_script["POST /api/script"]
        POST_codeshare["POST /api/codeshare/load"]
        GET_messages["GET /api/scripts/:id/messages"]
    end
    
    subgraph "Process Control"
        POST_kill["POST /api/kill"]
    end
    
    subgraph "Static Resources"
        GET_root["GET /"]
        GET_static["GET /static/*"]
    end
    
    Client[Frontend script.js]
    
    Client -->|Device Discovery| GET_devices
    Client -->|Add Remote| POST_remote
    Client -->|Remove Remote| DELETE_remote
    Client -->|List Apps| GET_apps
    Client -->|Session Creation| POST_attach
    Client -->|Session Creation| POST_spawn
    Client -->|Quick Start| POST_spawn_run
    Client -->|Polling Loop| GET_alive
    Client -->|Polling Loop| GET_messages
    Client -->|Script Injection| POST_script
    Client -->|Script Injection| POST_codeshare
    Client -->|Cleanup| POST_detach
    Client -->|Force Stop| POST_kill
```

Sources: [frida_ui/server.py:31-223](), [frida_ui/static/script.js:63-77]()

---

## Device Management Endpoints

These endpoints handle device enumeration, remote device connections, and application/process listing.

### GET /api/devices

List all available Frida devices (USB, network, local).

**Request**: None

**Response**: `200 OK`
```json
[
  {
    "id": "local",
    "name": "Local System",
    "type": "local",
    "icon": "[1, 2, 3, ...]",
    "parameters": {
      "platform": "linux",
      "arch": "x64",
      "os": {"name": "Linux", "version": "5.15.0"},
      "access": "full"
    },
    "can_disconnect": false
  },
  {
    "id": "192.168.1.100:27042",
    "name": "Android Device",
    "type": "remote",
    "icon": "[...]",
    "parameters": {
      "platform": "android",
      "arch": "arm64",
      "os": {"name": "Android", "version": "12"},
      "api-level": 31,
      "access": "jailed"
    },
    "can_disconnect": true
  }
]
```

**Response Fields**:
- `id`: Unique device identifier
- `name`: Human-readable device name
- `type`: Device type (`local`, `usb`, `remote`)
- `icon`: Raw RGBA byte array (16x16 pixels, 1024 bytes) as JSON array
- `parameters`: Device-specific metadata from Frida
- `can_disconnect`: Whether device can be removed via DELETE endpoint

Sources: [frida_ui/server.py:36-38](), [frida_ui/modules/frida_manager.py]()

---

### POST /api/devices/remote

Add a remote Frida server to the device list.

**Request**: `AddRemoteDeviceRequest`
```json
{
  "host": "192.168.1.100",
  "port": 27042
}
```

**Request Fields**:
- `host` (required): Hostname or IP address of the remote Frida server
- `port` (optional): Port number, defaults to `27042`

**Response**: `200 OK`
```json
{
  "id": "192.168.1.100:27042",
  "name": "Android Device",
  "type": "remote",
  "icon": "[...]",
  "parameters": {...},
  "can_disconnect": true
}
```

**Error Responses**:
- `400 Bad Request`: Connection failed or invalid host/port
  ```json
  {"detail": "unable to connect to remote frida-server at 192.168.1.100:27042"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/devices/remote \
  -H "Content-Type: application/json" \
  -d '{"host": "192.168.1.100", "port": 27042}'
```

Sources: [frida_ui/server.py:41-53](), [frida_ui/static/script.js:143-171]()

---

### DELETE /api/devices/remote/{device_id}

Remove a previously added remote device from tracking.

**Request**: URL parameter `device_id`

**Response**: `200 OK`
```json
{"ok": true}
```

**Error Responses**:
- `404 Not Found`: Device ID not found in remote devices registry
  ```json
  {"detail": "Remote device not found"}
  ```

**Example**:
```bash
curl -X DELETE http://127.0.0.1:8000/api/devices/remote/192.168.1.100:27042
```

Sources: [frida_ui/server.py:56-62](), [frida_ui/static/script.js:185-209]()

---

### GET /api/devices/{device_id}/processes

List all running processes on a device.

**Request**: URL parameter `device_id`

**Response**: `200 OK`
```json
[
  {
    "pid": 1234,
    "name": "com.example.app",
    "parameters": {}
  },
  {
    "pid": 5678,
    "name": "system_server",
    "parameters": {}
  }
]
```

**Error Responses**:
- `400 Bad Request`: Invalid device ID or device unavailable
  ```json
  {"detail": "Device not found: invalid_id"}
  ```

**Example**:
```bash
curl http://127.0.0.1:8000/api/devices/local/processes
```

Sources: [frida_ui/server.py:65-70]()

---

### GET /api/devices/{device_id}/apps

List all installed applications on a device.

**Request**: URL parameter `device_id`

**Response**: `200 OK`
```json
[
  {
    "identifier": "com.example.app",
    "name": "Example App",
    "pid": 1234,
    "parameters": {}
  },
  {
    "identifier": "com.another.app",
    "name": "Another App",
    "pid": 0,
    "parameters": {}
  }
]
```

**Response Fields**:
- `identifier`: Bundle ID or package name
- `name`: Human-readable application name
- `pid`: Process ID if currently running, `0` if not running
- `parameters`: App-specific metadata from Frida

**Example**:
```bash
curl http://127.0.0.1:8000/api/devices/local/apps
```

Sources: [frida_ui/server.py:73-78](), [frida_ui/static/script.js:264-304]()

---

## Session Lifecycle Endpoints

These endpoints manage the lifecycle of Frida instrumentation sessions - attaching to processes, spawning applications, and maintaining session state.

### Session Lifecycle Flow

```mermaid
sequenceDiagram
    participant C as "Client (script.js)"
    participant S as "Server (server.py)"
    participant FM as "FridaManager"
    participant FS as "frida-server"
    
    Note over C,FS: Scenario 1: Attach to Running Process
    C->>S: POST /api/attach<br/>{device_id, target}
    S->>FM: attach(device_id, target)
    FM->>FS: device.attach(pid)
    FS-->>FM: Session object
    FM-->>S: (session_id, pid)
    S-->>C: {session_id, pid}
    
    Note over C,FS: Scenario 2: Spawn Application
    C->>S: POST /api/spawn<br/>{device_id, identifier}
    S->>FM: spawn_and_attach(device_id, identifier)
    FM->>FS: device.spawn(identifier)
    FS-->>FM: pid (paused)
    FM->>FS: device.attach(pid)
    FM->>FS: device.resume(pid)
    FM-->>S: (session_id, pid)
    S-->>C: {session_id, pid}
    
    Note over C,FS: Scenario 3: Spawn + Run Script
    C->>S: POST /api/spawn_and_run<br/>{device_id, identifier, script, codeshare_uris}
    S->>FM: spawn_and_run_with_payload(...)
    FM->>FS: spawn + attach + create_script + resume
    FM-->>S: (session_id, pid, script_id)
    S-->>C: {session_id, pid, script_id}
    
    Note over C,FS: Monitor Session
    loop Every 1 second
        C->>S: GET /api/session/{session_id}/alive
        S->>FM: is_session_alive(session_id)
        FM-->>S: {alive: true/false}
        S-->>C: {alive: true/false}
    end
    
    Note over C,FS: Cleanup
    C->>S: POST /api/detach<br/>{session_id}
    S->>FM: detach(session_id)
    FM->>FS: session.detach()
    FM-->>S: ok
    S-->>C: {ok: true}
```

Sources: [frida_ui/server.py:81-223](), [frida_ui/static/script.js:591-751]()

---

### POST /api/attach

Attach to a running process on the device.

**Request**: `AttachRequest`
```json
{
  "device_id": "local",
  "target": "1234"
}
```

**Request Fields**:
- `device_id` (required): Device identifier from GET /api/devices
- `target` (required): Process ID (numeric string) or process name

**Response**: `200 OK`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "pid": 1234
}
```

**Error Responses**:
- `400 Bad Request`: Process not found or attach failed
  ```json
  {"detail": "Failed to attach: process not found"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/attach \
  -H "Content-Type: application/json" \
  -d '{"device_id": "local", "target": "com.example.app"}'
```

Sources: [frida_ui/server.py:81-92](), [frida_ui/static/script.js:591-634]()

---

### POST /api/spawn

Spawn an installed application and attach to it in suspended state.

**Request**: `SpawnRequest`
```json
{
  "device_id": "local",
  "identifier": "com.example.app"
}
```

**Request Fields**:
- `device_id` (required): Device identifier
- `identifier` (required): Bundle ID (iOS) or package name (Android)

**Response**: `200 OK`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "pid": 5678
}
```

**Behavior**: The process is spawned in a **paused state** and automatically resumed after attachment. No script is injected by this endpoint.

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/spawn \
  -H "Content-Type: application/json" \
  -d '{"device_id": "local", "identifier": "com.example.app"}'
```

Sources: [frida_ui/server.py:95-107](), [frida_ui/static/script.js:636-665]()

---

### POST /api/spawn_and_run

Spawn an application, inject script(s), and resume execution in a single operation.

**Request**: `SpawnAndRunRequest`
```json
{
  "device_id": "local",
  "identifier": "com.example.app",
  "script": "console.log('Hello from user script');",
  "codeshare_uris": [
    "owner/frida-script-example",
    "another-owner/android-ssl-pinning-bypass"
  ]
}
```

**Request Fields**:
- `device_id` (required): Device identifier
- `identifier` (required): Application bundle ID/package name
- `script` (optional): JavaScript code to inject
- `codeshare_uris` (optional): Array of CodeShare URIs to fetch and concatenate

**Script Execution Order**:
1. All CodeShare scripts are fetched and concatenated in array order
2. User-provided `script` is appended to the end
3. Combined payload is wrapped with console forwarding wrapper
4. Final script is injected before process resumes

**Response**: `200 OK`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "pid": 5678,
  "script_id": "script-uuid-1234"
}
```

**Error Responses**:
- `400 Bad Request`: Spawn failed, script compilation error, or CodeShare fetch failed
  ```json
  {"detail": "Script source not found on codeshare for uri: invalid/script"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/spawn_and_run \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "local",
    "identifier": "com.example.app",
    "script": "console.log(\"Injected\");",
    "codeshare_uris": ["owner/ssl-bypass"]
  }'
```

Sources: [frida_ui/server.py:110-144](), [frida_ui/static/script.js:667-701]()

---

### GET /api/session/{session_id}/alive

Check if a session's target process is still running.

**Request**: URL parameter `session_id`

**Response**: `200 OK`
```json
{"alive": true}
```

or

```json
{"alive": false}
```

**Usage**: The frontend polls this endpoint every 1 second to detect process termination and update UI state accordingly.

**Error Responses**:
- `400 Bad Request`: Unknown session ID
  ```json
  {"detail": "Session not found: invalid-session-id"}
  ```

**Example**:
```bash
curl http://127.0.0.1:8000/api/session/550e8400-e29b-41d4-a716-446655440000/alive
```

Sources: [frida_ui/server.py:147-154](), [frida_ui/static/script.js:794-810]()

---

### POST /api/detach

Detach from an active session, cleaning up resources.

**Request**: `DetachRequest`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response**: `200 OK`
```json
{"ok": true}
```

**Behavior**: 
- Detaches the Frida session from the target process
- Removes session from internal tracking
- Clears associated message queues
- Process continues running after detach

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/detach \
  -H "Content-Type: application/json" \
  -d '{"session_id": "550e8400-e29b-41d4-a716-446655440000"}'
```

Sources: [frida_ui/server.py:197-207](), [frida_ui/static/script.js:703-722]()

---

## Script Management Endpoints

These endpoints handle script injection and message retrieval from injected scripts.

### Script Message Flow

```mermaid
graph LR
    subgraph "Target Process"
        JS["Injected JavaScript<br/>console.log()"]
        Wrapper["Console Wrapper<br/>send({__console: {...}})"]
    end
    
    subgraph "FridaManager (server-side)"
        Callback["on_message callback"]
        Queue["message_queues[script_id]"]
    end
    
    subgraph "Client Polling"
        Poll["GET /api/scripts/:id/messages"]
        Console["Console UI Display"]
    end
    
    JS -->|"intercepts"| Wrapper
    Wrapper -->|"frida.send()"| Callback
    Callback -->|"append"| Queue
    Poll -->|"fetch & clear"| Queue
    Queue -->|"messages array"| Console
```

Sources: [frida_ui/modules/frida_manager.py](), [frida_ui/static/script.js:789-872]()

---

### POST /api/script

Create and load a script into an existing session.

**Request**: `ScriptRequest`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "script": "console.log('Runtime injection');\nInterceptor.attach(...);"
}
```

**Request Fields**:
- `session_id` (required): Active session ID from attach/spawn endpoints
- `script` (required): JavaScript code to inject

**Response**: `200 OK`
```json
{
  "script_id": "script-uuid-5678"
}
```

**Behavior**: The script is wrapped with a console forwarding wrapper before injection. All `console.log()`, `console.warn()`, `console.error()` calls are intercepted and sent as Frida messages.

**Error Responses**:
- `400 Bad Request`: Session not found or script compilation error
  ```json
  {"detail": "Script compilation failed: SyntaxError at line 5"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/script \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "script": "console.log(\"Injected at runtime\");"
  }'
```

Sources: [frida_ui/server.py:157-168](), [frida_ui/static/script.js:753-784]()

---

### POST /api/codeshare/load

Fetch a script from codeshare.frida.re and inject it into a session.

**Request**: `CodeShareRequest`
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "uri": "owner/script-slug"
}
```

**Request Fields**:
- `session_id` (required): Active session ID
- `uri` (required): CodeShare URI in `owner/slug` format or full URL

**Supported URI Formats**:
- `owner/script-slug`
- `https://codeshare.frida.re/owner/script-slug`
- `/owner/script-slug`
- `@owner/script-slug`

**Response**: `200 OK`
```json
{
  "script_id": "script-uuid-9012"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid URI or script not found on CodeShare
  ```json
  {"detail": "Script source not found on codeshare for uri: invalid/script"}
  ```
- `500 Internal Server Error`: Network error fetching from codeshare.frida.re

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/codeshare/load \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "uri": "owner/android-ssl-unpinning"
  }'
```

Sources: [frida_ui/server.py:171-188](), [frida_ui/modules/codeshare.py]()

---

### GET /api/scripts/{script_id}/messages

Retrieve queued messages from an injected script.

**Request**: 
- URL parameter: `script_id`
- Query parameter: `clear` (optional, boolean, default: `false`)

**Response**: `200 OK`
```json
[
  {
    "message": {
      "type": "send",
      "payload": {
        "__console": {
          "level": "log",
          "payload": ["Hello", "from", "script"]
        }
      }
    }
  },
  {
    "message": {
      "type": "error",
      "description": "TypeError: Cannot read property 'x' of undefined",
      "stack": "at <eval>:5:10\n...",
      "fileName": "<eval>",
      "lineNumber": 5,
      "columnNumber": 10
    }
  }
]
```

**Query Parameters**:
- `clear=true`: Clear the message queue after retrieval (default behavior in frontend)
- `clear=false`: Retrieve messages without clearing queue

**Message Types**:
| Type | Description | Fields |
|------|-------------|--------|
| `send` | User-initiated message via `send()` | `payload` |
| `log` | Frida internal log | `payload` (string) |
| `error` | Runtime error in script | `description`, `stack`, `fileName`, `lineNumber` |

**Console Forwarding Format**: Messages from `console.log()`, `console.warn()`, `console.error()` are wrapped:
```json
{
  "type": "send",
  "payload": {
    "__console": {
      "level": "log",
      "payload": ["arg1", "arg2", "arg3"]
    }
  }
}
```

**Example**:
```bash
# Fetch and clear messages
curl http://127.0.0.1:8000/api/scripts/script-uuid-5678/messages?clear=true

# Fetch without clearing
curl http://127.0.0.1:8000/api/scripts/script-uuid-5678/messages?clear=false
```

Sources: [frida_ui/server.py:191-194](), [frida_ui/static/script.js:818-847]()

---

## Process Control Endpoints

### POST /api/kill

Forcefully terminate a process on the device.

**Request**: `KillRequest`
```json
{
  "device_id": "local",
  "pid": 1234
}
```

**Request Fields**:
- `device_id` (required): Device identifier
- `pid` (required): Process ID to terminate

**Response**: `200 OK`
```json
{"ok": true}
```

**Behavior**:
- Sends SIGKILL to the process (on Unix-like systems)
- Terminates process immediately without cleanup
- Any active sessions attached to this PID become invalid

**Error Responses**:
- `400 Bad Request`: Process not found or insufficient permissions
  ```json
  {"detail": "Failed to kill process 1234: permission denied"}
  ```

**Example**:
```bash
curl -X POST http://127.0.0.1:8000/api/kill \
  -H "Content-Type: application/json" \
  -d '{"device_id": "local", "pid": 1234}'
```

Sources: [frida_ui/server.py:210-222](), [frida_ui/static/script.js:724-751]()

---

## Request/Response Models

The API uses Pydantic models for request validation and response serialization. All models are defined in [frida_ui/server.py]().

### Request Models Summary

| Model | Fields | Used By |
|-------|--------|---------|
| `AddRemoteDeviceRequest` | `host: str`, `port: int` | POST /api/devices/remote |
| `AttachRequest` | `device_id: str`, `target: str` | POST /api/attach |
| `SpawnRequest` | `device_id: str`, `identifier: str` | POST /api/spawn |
| `SpawnAndRunRequest` | `device_id: str`, `identifier: str`, `script: str`, `codeshare_uris: List[str]` | POST /api/spawn_and_run |
| `ScriptRequest` | `session_id: str`, `script: str` | POST /api/script |
| `CodeShareRequest` | `session_id: str`, `uri: str` | POST /api/codeshare/load |
| `DetachRequest` | `session_id: str` | POST /api/detach |
| `KillRequest` | `device_id: str`, `pid: int` | POST /api/kill |

Sources: [frida_ui/server.py:41-213]()

---

## Error Handling

All endpoints follow consistent error response patterns:

### Error Response Format

```json
{
  "detail": "Human-readable error message"
}
```

### HTTP Status Codes

| Code | Meaning | Common Causes |
|------|---------|---------------|
| `200` | Success | Request completed successfully |
| `400` | Bad Request | Invalid parameters, device/session not found, Frida operation failed |
| `404` | Not Found | Remote device not found (DELETE endpoint only) |
| `500` | Internal Server Error | Unexpected server error, network issues with CodeShare |

### FridaError Exception

Most backend errors originate from the `FridaError` exception raised by `FridaManager`. These are caught and converted to `400 Bad Request` responses.

**Example Error Scenarios**:
- Attaching to non-existent process: `"Failed to attach: process not found"`
- Invalid device ID: `"Device not found: invalid_id"`
- Script compilation error: `"Script compilation failed: SyntaxError at line 5"`
- CodeShare fetch failure: `"Script source not found on codeshare for uri: invalid/script"`

Sources: [frida_ui/server.py:52-53, 69-70, 77-78, 91-92, 106-107, 143-144, 153-154, 167-168, 185-188, 206-207, 221-222](), [frida_ui/modules/frida_manager.py]()

---

## Complete API Endpoint Reference Table

| Method | Path | Purpose | Request Body | Response |
|--------|------|---------|--------------|----------|
| GET | `/` | Serve index.html | - | HTML file |
| GET | `/static/*` | Serve static assets | - | File |
| GET | `/api/devices` | List all devices | - | Device[] |
| POST | `/api/devices/remote` | Add remote device | `{host, port}` | Device |
| DELETE | `/api/devices/remote/:id` | Remove remote device | - | `{ok}` |
| GET | `/api/devices/:id/processes` | List processes | - | Process[] |
| GET | `/api/devices/:id/apps` | List applications | - | Application[] |
| POST | `/api/attach` | Attach to process | `{device_id, target}` | `{session_id, pid}` |
| POST | `/api/spawn` | Spawn and attach | `{device_id, identifier}` | `{session_id, pid}` |
| POST | `/api/spawn_and_run` | Spawn + inject + run | `{device_id, identifier, script, codeshare_uris}` | `{session_id, pid, script_id}` |
| GET | `/api/session/:id/alive` | Check session liveness | - | `{alive}` |
| POST | `/api/script` | Inject script | `{session_id, script}` | `{script_id}` |
| POST | `/api/codeshare/load` | Load CodeShare script | `{session_id, uri}` | `{script_id}` |
| GET | `/api/scripts/:id/messages` | Get script messages | Query: `clear` | Message[] |
| POST | `/api/detach` | Detach session | `{session_id}` | `{ok}` |
| POST | `/api/kill` | Kill process | `{device_id, pid}` | `{ok}` |

Sources: [frida_ui/server.py:31-223]()

---

## Example Workflow: Complete Session with Script Injection

This example demonstrates a complete workflow from device selection to script execution:

```bash
# 1. List available devices
curl http://127.0.0.1:8000/api/devices

# 2. List apps on selected device
curl http://127.0.0.1:8000/api/devices/local/apps

# 3. Spawn app with script and CodeShare queue
curl -X POST http://127.0.0.1:8000/api/spawn_and_run \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "local",
    "identifier": "com.example.app",
    "script": "console.log(\"User script loaded\");",
    "codeshare_uris": ["owner/ssl-bypass", "owner/root-detection"]
  }'
# Response: {"session_id": "abc123", "pid": 5678, "script_id": "def456"}

# 4. Poll for messages
curl "http://127.0.0.1:8000/api/scripts/def456/messages?clear=true"

# 5. Inject additional runtime script
curl -X POST http://127.0.0.1:8000/api/script \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc123",
    "script": "console.log(\"Runtime injection\");"
  }'
# Response: {"script_id": "ghi789"}

# 6. Check session is alive
curl http://127.0.0.1:8000/api/session/abc123/alive
# Response: {"alive": true}

# 7. Detach when done
curl -X POST http://127.0.0.1:8000/api/detach \
  -H "Content-Type: application/json" \
  -d '{"session_id": "abc123"}'
# Response: {"ok": true}
```

Sources: [frida_ui/server.py:31-223](), [frida_ui/static/script.js:667-872]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frida_ui/modules/frida_manager.py](frida_ui/modules/frida_manager.py)
- [frida_ui/server.py](frida_ui/server.py)

</details>



This page provides diagnostic guidance and solutions for common issues encountered when installing, configuring, and operating frida-ui. It covers problems across the entire system stack: installation, version compatibility, device connectivity, session management, script execution, and message handling.

For general usage instructions, see [Getting Started](#2). For understanding the underlying workflows that may fail, see [Core Workflows](#5).

---

## Installation and Environment Issues

### Symptom: `ModuleNotFoundError: No module named 'frida'`

**Root Cause**: The Frida Python library is not installed or not available in the current Python environment.

**Solution**:
```bash
# If using uv
uv tool install frida-ui

# If using pip in a virtual environment
pip install frida-ui

# Verify Frida is available
python -c "import frida; print(frida.__version__)"
```

**Code Reference**: [frida_ui/server.py:23-28]() initializes `FridaManager` which imports `frida`. If the import fails, the server exits with a fatal error.

**Sources**: frida_ui/server.py, frida_ui/modules/frida_manager.py

---

### Symptom: `Fatal error: could not initialize FridaManager`

**Root Cause**: The `FridaManager` constructor fails during server startup, typically due to Frida library issues or system incompatibilities.

**Diagnostic Steps**:
1. Check Python version (must be 3.7+)
2. Verify Frida installation: `python -c "import frida; print(frida.__version__)"`
3. Check for conflicting system libraries

**Solution**: Reinstall frida-ui with a specific Frida version:
```bash
uv tool install frida-ui --with frida==16.7.19
```

**Code Reference**: [frida_ui/server.py:23-28]() performs initialization check and aborts if `FridaManager()` raises an exception.

**Sources**: frida_ui/server.py, frida_ui/modules/frida_manager.py

---

## Version Compatibility Issues

### Symptom: `Failed to spawn: unable to communicate with remote frida-server`

**Root Cause**: Version mismatch between the Frida Python library (used by frida-ui) and the `frida-server` binary running on the target device.

**Diagnostic Flow**:

```mermaid
graph TB
    Start["User runs frida-ui"] --> CheckPyVer["Check Python Frida version"]
    CheckPyVer --> ServerVer["frida-server reports version"]
    ServerVer --> Compare{"Versions match?"}
    Compare -->|"No"| VersionMismatch["Version Mismatch Error"]
    Compare -->|"Yes"| Success["Operations succeed"]
    
    VersionMismatch --> CheckPy["Run: python -c 'import frida; print(frida.__version__)'"]
    VersionMismatch --> CheckDevice["Run: adb shell '/data/local/tmp/frida-server --version'"]
    
    CheckPy --> PyVer["e.g., 16.7.19"]
    CheckDevice --> DeviceVer["e.g., 16.5.0"]
    
    PyVer --> Fix["Reinstall matching versions"]
    DeviceVer --> Fix
```

**Version Check Commands**:

| Component | Command | Code Reference |
|-----------|---------|---------------|
| frida-ui Python version | `python -c "import frida; print(frida.__version__)"` | [frida_ui/modules/frida_manager.py:20]() stores version in `self.version` |
| frida-server device version | `adb shell '/data/local/tmp/frida-server --version'` | N/A (external binary) |
| Server startup displays version | Check console output when running `frida-ui` | [frida_ui/server.py:243]() prints Frida version on startup |

**Solution**:
1. Determine required version from device: `adb shell '/data/local/tmp/frida-server --version'`
2. Reinstall frida-ui with matching version: `uv tool install frida-ui --with frida==<version>`
3. Or download matching frida-server from https://github.com/frida/frida/releases

**Sources**: README.md:100-101, frida_ui/server.py:243, frida_ui/modules/frida_manager.py:20

---

## Device Connection Issues

### USB Device Not Appearing

#### Symptom: Device dropdown shows "No devices available" despite USB connection

**Root Cause**: ADB connection not established, USB debugging disabled, or `frida-server` not running on device.

**Diagnostic Checklist**:

```mermaid
graph TB
    Issue["Device not visible"] --> CheckADB{"adb devices<br/>shows device?"}
    CheckADB -->|"No"| USBDebug["Enable USB debugging<br/>in Developer Options"]
    CheckADB -->|"Unauthorized"| Authorize["Accept authorization<br/>on device screen"]
    CheckADB -->|"Yes"| CheckFrida{"frida-server<br/>running?"}
    
    CheckFrida -->|"No"| StartServer["adb shell<br/>/data/local/tmp/frida-server -D"]
    CheckFrida -->|"Yes"| CheckEnum["Check device enumeration"]
    
    CheckEnum --> DeviceAPI["GET /api/devices"]
    DeviceAPI --> ListDevices["frida_mgr.list_devices()"]
    ListDevices --> FridaEnum["frida.enumerate_devices()"]
```

**Diagnostic Commands**:
```bash
# 1. Check ADB connection
adb devices

# 2. Verify frida-server process
adb shell "ps | grep frida-server"

# 3. Test Frida Python library directly
python -c "import frida; print([d.name for d in frida.enumerate_devices()])"
```

**Code Reference**: [frida_ui/modules/frida_manager.py:83-123]() implements `list_devices()` which calls `frida.enumerate_devices()` at line 93. If a device fails to query system parameters (line 96), it's silently excluded (line 107-108).

**Solution**:
1. Enable USB debugging on device
2. Authorize computer when prompted
3. Start frida-server: `adb shell "/data/local/tmp/frida-server -D &"`
4. Refresh device list in frida-ui

**Sources**: frida_ui/modules/frida_manager.py:83-123, README.md:123-151

---

### Remote Device Connection Failures

#### Symptom: "Connection failed" when adding remote device

**Root Cause**: Network connectivity issues, incorrect host/port, or frida-server not listening on network interface.

**Connection Validation Flow**:

```mermaid
sequenceDiagram
    participant UI as "Browser UI"
    participant Server as "POST /api/devices/remote"
    participant FridaMgr as "FridaManager.add_remote_device"
    participant Frida as "frida.DeviceManager"
    participant Device as "frida-server (remote)"
    
    UI->>Server: {"host": "192.168.1.x", "port": 27042}
    Server->>FridaMgr: add_remote_device(host, port)
    FridaMgr->>Frida: dm.add_remote_device(address)
    Frida->>Device: Connect to host:port
    
    alt Connection Success
        Device-->>Frida: Connected
        Frida->>Device: Query system parameters
        Device-->>Frida: Parameters OK
        Frida-->>FridaMgr: Device object
        FridaMgr-->>Server: device_info dict
        Server-->>UI: 200 OK
    else Connection Failure
        Device-->>Frida: Timeout/Refused
        Frida->>Frida: dm.remove_remote_device(address)
        Frida-->>FridaMgr: Exception
        FridaMgr-->>Server: FridaError
        Server-->>UI: 400 Bad Request
    end
```

**Code Reference**: [frida_ui/modules/frida_manager.py:27-56]() implements `add_remote_device()`:
- Line 34: Calls `dm.add_remote_device(address)`
- Line 38-42: Verifies connection with `query_system_parameters()`, removes device on failure
- Line 55-56: Wraps exceptions in `FridaError`

**Diagnostic Steps**:
1. **Verify frida-server is listening on network interface**:
   ```bash
   adb shell "netstat -an | grep 27042"
   ```
   Should show `0.0.0.0:27042` not `127.0.0.1:27042`

2. **Test network connectivity**:
   ```bash
   telnet 192.168.1.x 27042
   # Or
   nc -zv 192.168.1.x 27042
   ```

3. **Check firewall rules** on device and host machine

**Solution**:
- Start frida-server with network listener: `./frida-server -l 0.0.0.0:27042 -D`
- Ensure device is on same network as host machine
- Check firewall allows port 27042
- If behind NAT, set up port forwarding

**Sources**: frida_ui/modules/frida_manager.py:27-56, frida_ui/server.py:46-53, README.md:152-166

---

### Symptom: Remote device disconnects after adding

**Root Cause**: `frida-server` process terminated, network interruption, or device sleep.

**Code Reference**: Remote devices are tracked in [frida_ui/modules/frida_manager.py:24]() as `self.remote_devices` dict. However, the actual device connection is managed by Frida's device manager, which may lose connection without updating this tracking dict.

**Solution**:
- Use persistent frida-server execution: `nohup ./frida-server -l 0.0.0.0:27042 -D &`
- Check for device power management interfering with network
- Remove and re-add the device via [frida_ui/server.py:56-62]() `DELETE /api/devices/remote/{device_id}`

**Sources**: frida_ui/modules/frida_manager.py:58-81, frida_ui/server.py:56-62

---

## Session and Process Management Issues

### Spawn Failures

#### Symptom: "Failed to spawn and attach" error

**Root Cause**: Invalid application identifier, insufficient permissions, or app already running.

**Spawn Operation Code Path**:

```mermaid
graph LR
    Spawn["spawn_and_attach"] --> DeviceSpawn["device.spawn(identifier)"]
    DeviceSpawn --> AttachPID["device.attach(pid)"]
    AttachPID --> Resume["device.resume(pid)"]
    
    DeviceSpawn -->|"TypeError"| Fallback["Try device.spawn([identifier])"]
    Fallback --> AttachPID
    
    DeviceSpawn -->|"Error"| SpawnErr["FridaError:<br/>Failed to spawn"]
    AttachPID -->|"Error"| AttachErr["FridaError:<br/>Failed to attach"]
```

**Code Reference**: [frida_ui/modules/frida_manager.py:227-256]() implements `spawn_and_attach()`:
- Line 235-237: Attempts `d.spawn([identifier])`, falls back to `d.spawn(identifier)` on TypeError
- Line 240: Attaches to spawned PID
- Line 249-252: Resumes process, ignores resume failures
- Line 255-256: Wraps all exceptions in `FridaError`

**Common Identifier Issues**:

| Problem | Symptom | Solution |
|---------|---------|----------|
| Wrong package name | `Failed to spawn: unable to find application` | Verify identifier in app list |
| App already running | Spawn succeeds but duplicate process | Kill existing instance first |
| Permissions | `Failed to spawn: unable to spawn application` | Check SELinux/root permissions |
| Invalid characters | `Failed to spawn: invalid identifier` | Use exact package name from app list |

**Diagnostic Commands**:
```bash
# List installed packages to verify identifier
adb shell pm list packages | grep <partial_name>

# Check if app is running
adb shell "ps | grep <identifier>"

# Kill existing instances
adb shell "am force-stop <identifier>"
```

**Solution**:
1. Use app identifier from the application list (retrieved via [frida_ui/modules/frida_manager.py:138-197]() `list_applications()`)
2. Kill existing instances before spawning
3. Ensure frida-server has sufficient permissions (root if needed)

**Sources**: frida_ui/modules/frida_manager.py:227-256, frida_ui/server.py:100-107

---

### Attach Failures

#### Symptom: "Failed to attach to process"

**Root Cause**: Process not found, invalid PID, or permission denied (SELinux/app protection).

**Attach Logic**:

```mermaid
graph TB
    AttachReq["attach(device_id, target)"] --> IsDigit{"target.isdigit()?"}
    IsDigit -->|"Yes"| UsePID["pid = int(target)"]
    IsDigit -->|"No"| EnumProcs["enumerate_processes()"]
    
    EnumProcs --> FindProc["Search for p.name == target"]
    FindProc -->|"Found"| UsePID2["pid = p.pid"]
    FindProc -->|"Not Found"| Error1["FridaError:<br/>Process not found"]
    
    UsePID --> DoAttach["device.attach(pid)"]
    UsePID2 --> DoAttach
    
    DoAttach -->|"Success"| Store["Store in sessions dict"]
    DoAttach -->|"Failure"| Error2["FridaError:<br/>Failed to attach"]
```

**Code Reference**: [frida_ui/modules/frida_manager.py:199-225]() implements `attach()`:
- Line 206-213: Resolves target to PID (either directly or via process name)
- Line 214-215: Raises error if process not found
- Line 216: Performs `device.attach(pid)`
- Line 224-225: Wraps exceptions in `FridaError`

**Common Causes**:

| Cause | Diagnostic | Solution |
|-------|-----------|----------|
| Process not running | List processes via API | Start the process first, or use Spawn |
| Protected app (banking, DRM) | Attach fails with permission error | Use rooted device, disable SELinux |
| Wrong device selected | Process exists on different device | Verify device selection in UI |
| PID changed | Old PID no longer valid | Refresh process list |

**Solution**:
1. Verify process is running: `GET /api/devices/{device_id}/processes`
2. Use process name instead of PID for reliability
3. For protected apps, consider using `spawn_and_run` instead of attach
4. Check frida-server has root permissions if attaching to system processes

**Sources**: frida_ui/modules/frida_manager.py:199-225, frida_ui/server.py:86-92

---

### Symptom: Session shows alive but process terminated

**Root Cause**: Stale session state. The session object exists in [frida_ui/modules/frida_manager.py:21]() `self.sessions` dict, but the actual device process has terminated.

**Session Liveness Check**:

```mermaid
sequenceDiagram
    participant Poll as "Browser Poll Loop"
    participant API as "GET /api/session/:id/alive"
    participant FridaMgr as "is_session_alive"
    participant Device as "Device.enumerate_processes"
    
    Poll->>API: Check session liveness
    API->>FridaMgr: is_session_alive(session_id)
    FridaMgr->>FridaMgr: Get device_id and pid from sessions dict
    FridaMgr->>Device: enumerate_processes()
    Device-->>FridaMgr: Process list
    FridaMgr->>FridaMgr: Search for matching PID
    
    alt PID Found
        FridaMgr-->>API: {"alive": true}
    else PID Not Found
        FridaMgr-->>API: {"alive": false}
    end
    
    API-->>Poll: Response
    Poll->>Poll: Stop polling if alive=false
```

**Code Reference**: [frida_ui/modules/frida_manager.py:413-431]() implements `is_session_alive()`:
- Line 415-420: Retrieves session info and PID
- Line 422-427: Enumerates device processes and searches for matching PID
- Line 428: Returns False if PID not found
- Line 429-431: Returns False on enumeration errors

**Solution**:
- The UI polling mechanism (1-second interval) should detect this automatically
- Manually detach stale sessions via "Detach" button
- Session cleanup happens automatically in [frida_ui/modules/frida_manager.py:321-331]() `detach()`

**Sources**: frida_ui/modules/frida_manager.py:413-431, frida_ui/modules/frida_manager.py:321-331

---

## Script Execution Errors

### JavaScript Runtime Errors

#### Symptom: Script injection succeeds but no output, or error messages in console

**Root Cause**: JavaScript exceptions in injected script, invalid Frida API usage, or Java class not found.

**Script Injection Pipeline**:

```mermaid
graph TB
    CreateScript["create_script(session_id, source)"] --> Wrap["Prepend console forwarder"]
    Wrap --> CreateObj["session.create_script(wrapped_source)"]
    CreateObj --> Register["Register on_message callback"]
    Register --> Load["script.load()"]
    
    Load -->|"Success"| Store["Store in scripts dict"]
    Load -->|"Exception"| JSError["FridaError: Script load failed"]
    
    Store --> Runtime["Script executes in target"]
    Runtime -->|"JS Error"| SendError["send() with error payload"]
    Runtime -->|"Success"| SendLog["send() with console payload"]
    
    SendError --> Callback["on_message callback"]
    SendLog --> Callback
    Callback --> Queue["Append to message_queues[script_id]"]
```

**Code Reference**: [frida_ui/modules/frida_manager.py:359-403]() implements `create_script()`:
- Line 371-388: Defines console forwarding wrapper to intercept `console.log/error/warn/info`
- Line 389: Concatenates wrapper with user script
- Line 390: Creates script object via `session.create_script(wrapped_source)`
- Line 394-398: Defines `on_message` callback that queues messages
- Line 401: Loads script (this is where JS syntax/runtime errors occur)

**Console Forwarding Mechanism**: [frida_ui/modules/frida_manager.py:371-388]() wraps user scripts to intercept console methods. The wrapper:
- Line 375-376: Defines `safe_serialize()` to handle unserializable objects
- Line 378-379: Defines `forward()` that calls `send()` with `__console` payload
- Line 382-385: Replaces `console.log/error/warn/info` to forward to backend

**Common Script Errors**:

| Error Type | Example | Solution |
|-----------|---------|----------|
| Syntax error | `Unexpected token {` | Validate JS syntax before injection |
| Class not found | `java.lang.ClassNotFoundException` | Verify class exists in target app |
| Java.perform timing | `Java.perform() called from non-Java thread` | Wrap in `Java.perform(() => {...})` |
| Invalid Frida API | `ReferenceError: javaMethod is not defined` | Check Frida API documentation |
| Null reference | `TypeError: cannot read property of null` | Add null checks in script |

**Diagnostic Approach**:
1. **Check message queue** for error payloads: `GET /api/scripts/{script_id}/messages`
2. **Simplify script** to minimal test case
3. **Test script** in frida CLI first: `frida -U -f <package> -l script.js`
4. **Verify target app** has the classes/methods being hooked

**Solution**:
- Use try-catch blocks in scripts to handle errors gracefully
- Check Frida version compatibility with script syntax
- Test scripts incrementally (start simple, add complexity)
- Review error messages in console output

**Sources**: frida_ui/modules/frida_manager.py:359-403

---

### Spawn & Run with Empty Script

#### Symptom: "Spawn & Run" button spawns app but doesn't inject script

**Root Cause**: No script in editor and no CodeShare URIs queued.

**Code Reference**: [frida_ui/server.py:117-144]() implements `POST /api/spawn_and_run`:
- Line 122: Gets `req.script or ""` (empty string if editor empty)
- Line 123-137: Fetches CodeShare scripts if `req.codeshare_uris` provided
- Line 133-137: Only adds editor script if `final_script.strip()` is non-empty
- Line 139-141: Calls `spawn_and_run_with_payload()` with concatenated script

**Expected Behavior**: If both editor and CodeShare queue are empty, `final_script` is an empty string, and [frida_ui/modules/frida_manager.py:290-319]() injects an empty script (which does nothing but still succeeds).

**Solution**:
- Add script content to editor, OR
- Add CodeShare URIs to queue before clicking "Spawn & Run"

**Sources**: frida_ui/server.py:117-144, frida_ui/modules/frida_manager.py:290-319

---

## Message and Console Output Issues

### Symptom: Console output not appearing in UI

**Root Cause**: Polling loop not started, script not using `console.log`, or message queue not being consumed.

**Message Flow Architecture**:

```mermaid
sequenceDiagram
    participant Script as "Injected Script"
    participant Frida as "Frida Runtime"
    participant Callback as "on_message callback"
    participant Queue as "message_queues[script_id]"
    participant Poll as "Browser Poll Loop"
    participant API as "GET /api/scripts/:id/messages"
    
    Script->>Script: console.log("Hello")
    Note over Script: Intercepted by forwarding wrapper
    Script->>Frida: send({__console: {...}})
    Frida->>Callback: on_message(message, data)
    Callback->>Queue: Append message entry
    
    loop Every 1 second
        Poll->>API: Fetch messages (clear=true)
        API->>Queue: list_script_messages(script_id, clear=true)
        Queue-->>API: messages[] array
        API-->>Poll: JSON response
        Poll->>Poll: Display in console div
    end
```

**Code References**:
- Console forwarding wrapper: [frida_ui/modules/frida_manager.py:371-388]()
- Message callback: [frida_ui/modules/frida_manager.py:394-398]() appends to `self.message_queues[script_id]`
- Message retrieval: [frida_ui/modules/frida_manager.py:405-411]() `list_script_messages()`
- API endpoint: [frida_ui/server.py:191-194]() `GET /api/scripts/{script_id}/messages`

**Diagnostic Steps**:

1. **Verify script is using console methods**:
   ```javascript
   console.log("Test output");  // This should appear
   send("Direct send");         // This won't be formatted as console.log
   ```

2. **Check polling is active**: Open browser DevTools Network tab, should see requests to `/api/scripts/{script_id}/messages` every second

3. **Check message queue directly**: Make manual GET request to `/api/scripts/{script_id}/messages?clear=false`

4. **Verify session is alive**: Check `/api/session/{session_id}/alive` returns `{"alive": true}`

**Solution**:
- Ensure script uses `console.log()` not direct `send()` for console output
- Check browser console for JavaScript errors preventing polling
- Verify session didn't terminate (check session alive endpoint)
- Try detaching and re-attaching/spawning

**Sources**: frida_ui/modules/frida_manager.py:371-388, frida_ui/modules/frida_manager.py:394-398, frida_ui/modules/frida_manager.py:405-411, frida_ui/server.py:191-194

---

### Symptom: Error messages show as `[object Object]` in console

**Root Cause**: Complex JavaScript objects not serialized properly by console forwarding wrapper.

**Code Reference**: [frida_ui/modules/frida_manager.py:375-376]() defines `safe_serialize()` which attempts `JSON.stringify()` and falls back to `String()`. Line 378 maps arguments through serialization logic.

**Solution**: The wrapper handles this automatically. If still seeing `[object Object]`:
- Update frida-ui to latest version
- Manually stringify objects in scripts: `console.log(JSON.stringify(obj, null, 2))`

**Sources**: frida_ui/modules/frida_manager.py:375-376

---

## CodeShare Integration Issues

### Symptom: "Failed to fetch CodeShare script"

**Root Cause**: Invalid URI format, network connectivity issues, or script not found on codeshare.frida.re.

**CodeShare Fetch Flow**:

```mermaid
graph TB
    Fetch["fetch_codeshare_script(uri)"] --> Parse{"URI format?"}
    Parse -->|"owner/slug"| Build["Build full URL"]
    Parse -->|"Full URL"| Extract["Extract owner/slug"]
    Parse -->|"Invalid"| Error1["Return None"]
    
    Build --> Request["HTTP GET to codeshare.frida.re/api/project/:owner/:slug/"]
    Extract --> Request
    
    Request -->|"200 OK"| ParseJSON["Parse JSON response"]
    Request -->|"404"| Error2["Return None"]
    Request -->|"Network Error"| Error3["Return None"]
    
    ParseJSON --> GetSource["Extract response['source']"]
    GetSource -->|"Present"| Return["Return script source"]
    GetSource -->|"Missing"| Error4["Return None"]
```

**Code Reference**: While `codeshare.py` is not provided in the file list, [frida_ui/server.py:14]() imports `fetch_codeshare_script` from `frida_ui.modules.codeshare`. The function is used at:
- [frida_ui/server.py:126](): In `spawn_and_run` endpoint to fetch queued scripts
- [frida_ui/server.py:180](): In `load_codeshare` endpoint to fetch single script

**Common URI Formats**:

| Format | Example | Valid |
|--------|---------|-------|
| Owner/slug | `oleavr/ios-binary-protector` | ✓ |
| Full codeshare URL | `https://codeshare.frida.re/@oleavr/ios-binary-protector/` | ✓ |
| API URL | `https://codeshare.frida.re/api/project/oleavr/ios-binary-protector/` | ✓ |
| Invalid | `frida-scripts/test` (wrong domain) | ✗ |

**Diagnostic Steps**:
1. **Manually test the CodeShare URL** in browser: `https://codeshare.frida.re/@<owner>/<slug>/`
2. **Test API endpoint**: `curl https://codeshare.frida.re/api/project/<owner>/<slug>/`
3. **Check network connectivity**: Ensure server can reach codeshare.frida.re

**Solution**:
- Verify script exists on CodeShare website
- Use correct URI format (owner/slug or full URL)
- Check firewall/proxy isn't blocking access to codeshare.frida.re
- If script source is empty, the script may have been deleted from CodeShare

**Sources**: frida_ui/server.py:14, frida_ui/server.py:126, frida_ui/server.py:180

---

### Symptom: CodeShare queue not executing during Spawn & Run

**Root Cause**: CodeShare URIs not properly saved to queue, or queue not passed in request.

**Frontend-Backend CodeShare Integration**:

```mermaid
graph LR
    UIQueue["codeshareQueue array<br/>(localStorage)"] --> SpawnBtn["Spawn & Run button click"]
    SpawnBtn --> BuildReq["Build SpawnAndRunRequest"]
    BuildReq --> POST["POST /api/spawn_and_run<br/>{codeshare_uris: []}"]
    
    POST --> ServerLoop["Loop over codeshare_uris"]
    ServerLoop --> Fetch["fetch_codeshare_script(uri)"]
    Fetch --> Concat["Concatenate all sources"]
    Concat --> Inject["spawn_and_run_with_payload"]
```

**Code Reference**: [frida_ui/server.py:123-137]() loops over `req.codeshare_uris`:
- Line 125: Iterates over each URI
- Line 126: Calls `fetch_codeshare_script(uri)`
- Line 127-130: Raises error if source is None
- Line 131: Appends source to parts list
- Line 137: Joins all parts with double newline

**Diagnostic Approach**:
1. Check browser DevTools → Application → Local Storage for `codeshareQueue` key
2. Inspect network request payload for `POST /api/spawn_and_run` - should include `codeshare_uris` array
3. Check server logs for fetch errors

**Solution**:
- Verify URIs are added to queue in UI before clicking "Spawn & Run"
- Clear browser cache and localStorage if state is corrupted
- Manually test each CodeShare URI individually first

**Sources**: frida_ui/server.py:123-137

---

## Performance and Stability Issues

### Symptom: UI becomes unresponsive during long console output

**Root Cause**: Large message queue consuming memory, or rapid polling overwhelming browser.

**Message Queue Growth**:

| Scenario | Message Rate | Queue Size (1 min) | Impact |
|----------|-------------|-------------------|---------|
| Normal logging | 10 msg/sec | 600 messages | Low |
| Verbose loop | 1000 msg/sec | 60,000 messages | High memory usage |
| Recursive hook | 10,000+ msg/sec | 600,000+ messages | UI freeze |

**Code Reference**: [frida_ui/modules/frida_manager.py:23]() defines `self.message_queues` dict with no size limit. Messages accumulate until cleared via [frida_ui/modules/frida_manager.py:405-411]() `list_script_messages(script_id, clear=True)`.

**Solution**:
- Add throttling to script logging: Only log important events
- Use `clear=true` parameter consistently in polling (already done by UI)
- Consider adding message queue size limits in future enhancements
- Detach and reattach to clear accumulated messages

**Sources**: frida_ui/modules/frida_manager.py:23, frida_ui/modules/frida_manager.py:405-411

---

### Symptom: Memory leak in long-running sessions

**Root Cause**: Sessions and scripts not being cleaned up properly after detach.

**Cleanup Flow**:

```mermaid
graph TB
    Detach["User clicks Detach"] --> DetachAPI["POST /api/detach"]
    DetachAPI --> FridaDetach["frida_mgr.detach(session_id)"]
    
    FridaDetach --> SessionDetach["session.detach()"]
    SessionDetach --> RemoveSession["sessions.pop(session_id)"]
    
    Kill["User clicks Kill"] --> KillAPI["POST /api/kill"]
    KillAPI --> FridaKill["frida_mgr.kill_process(device_id, pid)"]
    
    FridaKill --> DeviceKill["device.kill(pid)"]
    DeviceKill --> Cleanup["Find sessions by pid"]
    Cleanup --> DetachAll["Detach all matching sessions"]
    DetachAll --> RemoveAll["Remove from sessions dict"]
```

**Code Reference**:
- Detach cleanup: [frida_ui/modules/frida_manager.py:321-331]() pops session from dict
- Kill cleanup: [frida_ui/modules/frida_manager.py:333-357]() finds and removes sessions by PID
- Thread safety: [frida_ui/modules/frida_manager.py:25]() `self.lock` protects shared state access

**Note**: Message queues in `self.message_queues` are NOT automatically cleaned up when sessions are removed. This is a potential memory leak for long-running servers with many session cycles.

**Solution**:
- Manually clear message queues by periodically restarting frida-ui server
- Use "Detach" button instead of just killing process
- Future enhancement: Add message queue cleanup to `detach()` method

**Sources**: frida_ui/modules/frida_manager.py:321-331, frida_ui/modules/frida_manager.py:333-357

---

## Error Message Reference

### Common FridaError Messages

| Error Message | Source Location | Typical Cause |
|--------------|----------------|---------------|
| `Failed to add remote device at {address}` | [frida_ui/modules/frida_manager.py:56]() | Network/connection issues |
| `Device {device_id} not found` | [frida_ui/modules/frida_manager.py:130]() | Invalid device ID or device disconnected |
| `Process {target} not found` | [frida_ui/modules/frida_manager.py:215]() | Process not running or wrong name |
| `Failed to attach to {target}` | [frida_ui/modules/frida_manager.py:225]() | Permission denied or protected app |
| `Failed to spawn and attach` | [frida_ui/modules/frida_manager.py:256]() | Invalid identifier or spawn permissions |
| `Failed to spawn and run` | [frida_ui/modules/frida_manager.py:288]() | Spawn error or script injection failure |
| `Session not found` | [frida_ui/modules/frida_manager.py:325, 364]() | Session already detached or invalid ID |
| `Failed to kill pid {pid}` | [frida_ui/modules/frida_manager.py:342]() | Process already terminated or permissions |
| `Script source not found on codeshare` | [frida_ui/server.py:128-129, 182]() | CodeShare URI invalid or script deleted |

**Sources**: frida_ui/modules/frida_manager.py, frida_ui/server.py

---

## Thread Safety and Concurrency Issues

### Race Conditions in Session Management

**Thread-Safe Operations**: [frida_ui/modules/frida_manager.py:25]() defines `self.lock = threading.Lock()` to protect shared state.

**Protected Sections**:

| Operation | Lock Used | Location |
|-----------|-----------|----------|
| Adding remote device | ✓ Line 52-53 | [frida_ui/modules/frida_manager.py:52-53]() |
| Removing remote device | ✓ Line 60 | [frida_ui/modules/frida_manager.py:60]() |
| Listing devices (reading sessions) | ✓ Line 87-90 | [frida_ui/modules/frida_manager.py:87-90]() |
| Message callback appending | ✓ Line 397 | [frida_ui/modules/frida_manager.py:397]() |
| Listing messages | ✓ Line 407-410 | [frida_ui/modules/frida_manager.py:407-410]() |
| Detaching session | ✓ Line 329-330 | [frida_ui/modules/frida_manager.py:329-330]() |
| Killing process cleanup | ✓ Line 346-355 | [frida_ui/modules/frida_manager.py:346-355]() |

**Potential Issues**:
- Session creation ([frida_ui/modules/frida_manager.py:218-222](), [frida_ui/modules/frida_manager.py:242-246]()) does NOT use lock, but UUID generation makes collisions unlikely
- Script creation and `self.scripts` dict updates ([frida_ui/modules/frida_manager.py:392, 402]()) are NOT locked

**Sources**: frida_ui/modules/frida_manager.py:25, frida_ui/modules/frida_manager.py:52-53, frida_ui/modules/frida_manager.py:397

---

## Logging and Diagnostics

### Enable Debug Logging

**Server-Side Logging**: [frida_ui/server.py:246]() sets uvicorn log level based on `--reload` flag:
```python
log_level = "debug" if args.reload else "info"
```

**Running in Debug Mode**:
```bash
frida-ui --reload  # Enables debug logging and auto-reload
```

**Useful Log Output**:
- Startup logs at [frida_ui/server.py:240-244]() show Frida version
- All API exceptions are logged by FastAPI/Uvicorn
- Frida warnings go to stderr

**Sources**: frida_ui/server.py:246, frida_ui/server.py:240-244

---

### Browser-Side Diagnostics

**Network Tab**: Monitor API calls and responses
- Device list: `GET /api/devices`
- App list: `GET /api/devices/{device_id}/apps`
- Polling: `GET /api/scripts/{script_id}/messages?clear=true` (every 1 second)
- Session liveness: `GET /api/session/{session_id}/alive` (every 1 second)

**Console Tab**: Check for JavaScript errors in UI logic

**Application Tab**: Inspect localStorage state:
- `DEVICE_KEY`: Selected device ID
- `APP_KEY`: Selected app identifier
- `SEARCH_KEY`: Search filter state
- `QUEUE_KEY`: CodeShare queue
- Session logs: `frida_ui_log_<app_identifier>`

**Sources**: For storage keys, see [Getting Started](#2) and [Frontend Architecture](#3)