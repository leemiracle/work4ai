# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [mobilesecurity.py](mobilesecurity.py)
- [package.json](package.json)

</details>



Runtime Mobile Security (RMS) is a web-based framework for dynamic analysis and manipulation of mobile applications during runtime. Powered by [FRIDA](https://frida.re), RMS provides an intuitive interface to inspect, modify, and analyze the behavior of both Android and iOS applications without requiring modifications to the application source code. For installation instructions, see [Installation](#1.1), and for details about the system architecture, see [System Architecture](#1.2).

## Purpose and Scope

RMS enables security researchers, penetration testers, and mobile developers to:

- Dynamically analyze application behavior at runtime
- Intercept and modify method calls
- Inspect and search through memory objects
- Monitor sensitive API calls 
- Access and explore file systems on mobile devices
- Execute custom scripts for advanced manipulations

This document provides a high-level overview of RMS, its main components, features, and how they interact to deliver runtime analysis capabilities.

Sources: [README.md:18-21](), [package.json:4](), [rms.js:99-104]()

## System Components and Architecture

RMS consists of several interconnected components that work together to provide runtime analysis capabilities.

```mermaid
flowchart TB
    User["User"] --> |"Interacts with"| WebUI["Web UI\n(http://127.0.0.1:5491)"]
    
    subgraph "RMS System"
        WebUI <--> |"HTTP/Socket.IO"| Server["RMS Server\n(rms.js)"]
        Server --> |"Loads"| FridaAgent["FRIDA Agent\n(agent/compiled_RMS_core.js)"]
        Server --> |"Reads"| ConfigFiles["Configuration Files\n(config.json, api_monitor.json)"]
        Server --> |"Loads"| CustomScripts["Custom Scripts\n(custom_scripts/)"]
    end
    
    subgraph "Mobile Device"
        FridaServer["frida-server"] --> |"Runs on"| TargetApp["Target Mobile Application"]
        FridaAgent --> |"Hooks into"| TargetApp
    end
    
    Server <--> |"Communicates via\nfrida-node"| FridaServer
```

### Core Components:

1. **Web Interface**: A browser-based UI that provides access to all RMS features.
2. **RMS Server**: Node.js application (`rms.js`) that orchestrates communication between the web UI and mobile devices.
3. **FRIDA Agent**: JavaScript code (`agent/RMS_core.js`) compiled via `frida-compile` into `agent/compiled_RMS_core.js` and injected into target applications.
4. **Configuration Files**: Define system settings (`config.json`) and API monitoring rules (`api_monitor.json`).
5. **Custom Scripts**: User-defined scripts for specialized analysis tasks stored in the `custom_scripts/` directory.

Sources: [rms.js:1-19](), [rms.js:20-28](), [README.md:63-71](), [package.json:12-13]()

## How RMS Works

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface"
    participant RMSServer as "RMS Server (rms.js)"
    participant FridaAPI as "FRIDA API (frida-node)"
    participant TargetApp as "Target App"
    
    User->>WebUI: Select target app & options
    WebUI->>RMSServer: POST /device (pkg_name)
    RMSServer->>FridaAPI: frida.getUsbDevice()
    
    alt Spawn Mode
        RMSServer->>FridaAPI: device.spawn([pkg_name])
    else Attach Mode
        RMSServer->>FridaAPI: device.attach(pkg_name)
    end
    
    RMSServer->>FridaAPI: session.createScript(compiled_RMS_core)
    FridaAPI->>TargetApp: Load agent code
    RMSServer->>FridaAPI: script.exports.loadclasses()
    FridaAPI->>TargetApp: Java.enumerateLoadedClasses / ObjC.classes
    TargetApp-->>FridaAPI: Return class information
    FridaAPI-->>RMSServer: Send class data
    RMSServer-->>WebUI: Display available classes
    
    User->>WebUI: Request method hooking
    WebUI->>RMSServer: POST /hook_lab
    RMSServer->>FridaAPI: script.exports.hookclassesandmethods()
    FridaAPI->>TargetApp: Interceptor.attach / Java.use
    
    TargetApp-->>FridaAPI: script.events (message)
    FridaAPI-->>RMSServer: io.emit('message')
    RMSServer-->>WebUI: Update UI via Socket.io
    WebUI-->>User: Display results
```

The diagram above illustrates how RMS components interact during a typical analysis session. The RMS server acts as an intermediary between the user interface and the target application, relaying commands and data via the FRIDA API.

Sources: [rms.js:444-642](), [README.md:121-134](), [package.json:44-50]()

## Data Flow in RMS

```mermaid
flowchart LR
    subgraph "User Interface (Nunjucks Templates)"
        direction TB
        DeviceTab["/device"]
        DumpTab["/dump"]
        HookLabTab["/hook_lab"]
        HeapSearchTab["/heap_search"]
        APIMonitorTab["/api_monitor"]
        FileManagerTab["/file_manager"]
        LoadScriptTab["/load_frida_script"]
        ConsoleOutputTab["/console_output"]
    end
    
    subgraph "RMS Server (Node.js)"
        direction TB
        Express["Express Server"]
        SocketIO["Socket.io (io)"]
        FridaModule["frida-node"]
        Templates["views/templates/"]
        APIExports["rpc.exports"]
    end
    
    subgraph "FRIDA Agent (RMS_core.js)"
        direction TB
        CoreLogic["Java.perform / ObjC"]
        ClassDumper["loadclasses()"]
        MethodHooker["hookclassesandmethods()"]
        HeapSearcher["heapsearchtemplate()"]
        APIMonitor["apimonitor()"]
        FileSystemAccess["ls() / cat()"]
    end
    
    Express <--> DeviceTab
    Express <--> DumpTab
    Express <--> HookLabTab
    Express <--> HeapSearchTab
    Express <--> APIMonitorTab
    Express <--> FileManagerTab
    Express <--> LoadScriptTab
    
    SocketIO <--> ConsoleOutputTab
    
    Express <--> FridaModule
    FridaModule <--> APIExports
    
    APIExports <--> ClassDumper
    APIExports <--> MethodHooker
    APIExports <--> HeapSearcher
    APIExports <--> APIMonitor
    APIExports <--> FileSystemAccess
```

This diagram shows how data flows between the different components of RMS. The Express server handles HTTP requests from the web interface, while Socket.IO manages real-time communication for console output. The FRIDA module interacts with the mobile device, and the `rpc.exports` in the agent provide access to the functionality of the FRIDA agent.

Sources: [rms.js:64-86](), [rms.js:111-117](), [package.json:41-51]()

## Key Features

RMS provides several key features for mobile application analysis:

### 1. Class and Method Dumping
Allows users to enumerate all loaded classes in the target application and inspect their methods. This feature provides the foundation for understanding the application structure.
Sources: [rms.js:692-836](), [README.md:134-142]()

### 2. Method Hooking
Enables interception of method calls to monitor inputs, outputs, and modify behavior. This is the core functionality for runtime analysis, managed through the Hook Lab.
Sources: [rms.js:904-984](), [README.md:143-150]()

### 3. Heap Search
Allows searching for instances of specific classes in the application's memory using `Java.choose` (Android) or `ObjC.choose` (iOS) and interacting with them.
Sources: [rms.js:992-1071](), [README.md:151-156]()

### 4. API Monitoring
Tracks calls to sensitive system APIs based on categories defined in `api_monitor.json`. This feature is particularly useful for Android applications.
Sources: [rms.js:610-622](), [README.md:164-170]()

### 5. File Manager
Provides access to the application's file system, allowing users to explore sandbox directories and download files via `frida-fs`.
Sources: [views/templates/file_manager.html:21-193](), [README.md:180-188](), [package.json:45]()

### 6. Custom Scripts
Enables loading and execution of user-defined FRIDA scripts from the `custom_scripts/` directory for specialized analysis tasks like SSL pinning bypass or root detection bypass.
Sources: [rms.js:598-600](), [README.md:157-163]()

## System Requirements and Prerequisites

RMS requires the following components to function properly:

1. **Node.js 18+** installed on the host computer.
2. **FRIDA CLI tools** installed on the host computer.
3. **frida-server** running on the target mobile device (Android/iOS).
4. A **mobile device** (physical or emulator) with USB debugging or network connectivity.

Before using RMS, it's recommended to perform a quick smoke test to ensure FRIDA is properly configured using the `frida-ps -U` command.

Sources: [README.md:36-55](), [package.json:38]()

## Architecture Details

### RMS Server
The RMS server is a Node.js application (`rms.js`) that serves as the core of the system. It uses Express for handling HTTP requests and Socket.IO for real-time telemetry streaming.
Sources: [rms.js:64-86](), [rms.js:94-117]()

### FRIDA Agent
The FRIDA agent is the JavaScript code injected into the target application. It is written in `agent/RMS_core.js` and compiled to `agent/compiled_RMS_core.js` to resolve dependencies like `frida-java-bridge` and `frida-fs`.
Sources: [package.json:12](), [README.md:121-188]()

## Device Connection and Launch Modes

RMS supports different connection modes (`USB`, `Remote`, `ID`) and two launch modes:
1. **Spawn Mode**: RMS launches the application from scratch to hook early execution.
2. **Attach Mode**: RMS attaches to an already running process.

RMS also utilizes a **Persistence Process** (`com.android.systemui` on Android and `SpringBoard` on iOS) to maintain session stability.

Sources: [rms.js:13-18](), [rms.js:560-597](), [README.md:121-134]()

## Conclusion

Runtime Mobile Security (RMS) provides a comprehensive set of tools for dynamic analysis of mobile applications. By leveraging the power of FRIDA, it enables security researchers and developers to inspect and manipulate application behavior at runtime, making it an invaluable tool for mobile security testing and reverse engineering.

For more detailed information about specific components and features, please refer to the relevant documentation sections such as [RMS Server (Node.js)](#2.1), [FRIDA Agent](#2.2), or specific features like [Method Hooking](#3.2) and [API Monitoring](#3.4).

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deepsource.toml](.deepsource.toml)
- [.gitattributes](.gitattributes)
- [.npmignore](.npmignore)
- [Dockerfile/Dockerfile](Dockerfile/Dockerfile)
- [Dockerfile/README.md](Dockerfile/README.md)
- [README.md](README.md)
- [mobilesecurity.py](mobilesecurity.py)
- [package.json](package.json)

</details>



This document provides detailed installation instructions for Runtime Mobile Security (RMS), a web-based framework powered by FRIDA for dynamic analysis of mobile applications. It covers prerequisites, various installation methods (NPM, Development, Docker), and troubleshooting common setup issues.

## Prerequisites

Before installing RMS, ensure your environment meets the following technical requirements:

### System Requirements
- **Node.js**: Version 18+ is required [package.json:38]().
- **FRIDA CLI tools**: Must be installed on the host machine [README.md:38]().
- **Target Mobile Device**: An Android or iOS device with a running `frida-server` [README.md:39]().
- **Web Browser**: **Google Chrome** is the only fully supported browser; others like Safari have known issues with Socket.io communication [README.md:79, 113]().

### FRIDA Server Setup
The `frida-server` version on the mobile device must match the `frida` version used by RMS (currently `^17.5.1`) [package.json:44]().

1.  **Android**: Download the server from the official FRIDA releases, push it to `/data/local/tmp/`, and execute it with root privileges [README.md:40]().
2.  **iOS**: Install FRIDA via Cydia/Sileo on a jailbroken device [README.md:41]().
3.  **Verification**: Run `frida-ps -U` from your terminal. If you see the process list, the connection is successful [README.md:47-55]().

Sources: [README.md:36-62](), [package.json:36-51]()

## Installation Methods

### 1. Standard Installation (NPM)
This is the recommended method for most users. RMS is distributed as a global CLI tool.

```bash
# Install the package globally
npm install -g rms-runtime-mobile-security

# Launch the application
rms
```
*Note: If `rms` fails, you can use the full binary name `RMS-Runtime-Mobile-Security`* [package.json:6-8]().

### 2. Development Mode (Source)
Use this method if you intend to modify the FRIDA agent or the Node.js server.

```bash
git clone https://github.com/m0bilesecurity/RMS-Runtime-Mobile-Security.git
cd RMS-Runtime-Mobile-Security
npm install
node rms.js
```

**The Compilation Pipeline**:
RMS uses `frida-compile` to bundle the agent. If you modify `agent/RMS_core.js`, you must recompile it to update `agent/compiled_RMS_core.js` [package.json:12-13]().
- **Manual**: `npm run compile`
- **Auto-watch**: `npm run watch`

### 3. Docker Setup
For environments where local Node.js dependencies are difficult to manage, a Kali Linux-based Dockerfile is provided.

```bash
# Build the image
docker build -t runtimemobilesecurity ./Dockerfile

# Run the container (Mapping port 5491)
docker run --rm -it --pid=host -v /var/run:/var/run -p 5491:5491 runtimemobilesecurity
```

Sources: [README.md:63-72](), [README.md:86-98](), [package.json:10-14](), [Dockerfile/Dockerfile:1-5](), [Dockerfile/README.md:1-3]()

## System Architecture & Data Flow

The following diagram illustrates how the installation components interact across the host and the mobile device.

### Installation Component Interaction
```mermaid
graph TD
    subgraph "Host Machine (Node.js 18+)"
        CLI["bin/rms [rms.js]"] -- "Starts" --> Express["Express Server [rms.js]"]
        Express -- "Loads" --> Config["config.json"]
        Express -- "Uses" --> FridaNode["frida-node [npm]"]
        FridaNode -- "Injects" --> Agent["agent/compiled_RMS_core.js"]
    end

    subgraph "Mobile Device"
        FS["frida-server"] -- "Receives Agent" --> Target["Target App Process"]
        Target -- "Runs" --> AgentRPC["RPC.exports"]
    end

    subgraph "Web Browser (Chrome)"
        UI["Web Interface"] -- "Socket.io" --> Express
    end

    CLI -.-> |"Port 5491"| UI
```

Sources: [rms.js:1-50](), [package.json:5-9](), [agent/RMS_core.js:1-20](), [README.md:71-75]()

## Configuration & Post-Installation

### Port Settings
By default, RMS listens on port **5491**. This is a change from port 5000 to avoid conflicts with macOS Ventura's Control Center [README.md:74-75]().
To override this:
```bash
rms --port 9000
```

### Python Migration Note
The legacy `mobilesecurity.py` script is deprecated. Running it will now only output instructions to switch to the Node.js version [mobilesecurity.py:6-11]().

Sources: [README.md:74-76](), [mobilesecurity.py:1-19]()

## Troubleshooting

| Symptom | Cause | Resolution |
| :--- | :--- | :--- |
| `frida-node` installation fails | Incompatible Node.js version | Use Node.js 18 or 20. Check [README.md:66]() for the troubleshooting link. |
| "Device not detected" | `frida-server` not running or multiple devices | Ensure `frida-ps -U` works. RMS only supports **one** connected device at a time [README.md:84, 114](). |
| Logs not appearing in UI | Browser incompatibility | Switch to **Google Chrome**. Safari is known to fail with the Socket.io implementation [README.md:113](). |
| Port 5491 already in use | Ghost process | Kill existing RMS processes or use the `--port` flag [README.md:75](). |
| Changes to `RMS_core.js` not reflecting | Missing compilation | Run `npm run compile` to update `agent/compiled_RMS_core.js` [package.json:12](). |

### Logical Troubleshooting Flow
```mermaid
flowchart TD
    A["Launch 'rms'"] --> B{"Server Started?"}
    B -- "No" --> C["Check Node.js Version & npm install"]
    B -- "Yes" --> D["Open http://127.0.0.1:5491"]
    D --> E{"Device Detected?"}
    E -- "No" --> F["Run 'frida-ps -U' in Terminal"]
    F -- "Fails" --> G["Restart frida-server on Mobile"]
    F -- "Works" --> H["Ensure only 1 device is connected"]
    E -- "Yes" --> I{"Logs visible?"}
    I -- "No" --> J["Switch to Google Chrome"]
    I -- "Yes" --> K["Ready for Analysis"]
```

Sources: [README.md:77-85](), [README.md:111-117](), [package.json:10-14]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [rms.js](rms.js)

</details>



This document outlines the architecture of Runtime Mobile Security (RMS), explaining the key components, their interactions, and the underlying technologies. RMS is a web-based framework for dynamic analysis and manipulation of mobile applications that leverages FRIDA, a dynamic instrumentation toolkit.

## 1. High-Level Architecture

RMS follows a client-server model where a Node.js server orchestrates communication between a web interface and a mobile device.

```mermaid
flowchart TB
    subgraph "User Environment"
        User["User"]
        Browser["Web Browser (Chrome-only)"]
    end

    subgraph "RMS Server (Node.js)"
        ExpressServer["Express Server\n(rms.js)"]
        SocketIO["Socket.io\n(Real-time Telemetry)"]
        FridaNode["Frida Node.js Bindings"]
        
        subgraph "Agent Pipeline"
            RMSCore["RMS_core.js"]
            FridaCompile["frida-compile"]
            CompiledAgent["compiled_RMS_core.js"]
        end
    end

    subgraph "Mobile Device"
        FridaServer["frida-server"]
        TargetApp["Target Application"]
        InjectedAgent["Injected Agent\n(RPC Interface)"]
    end

    User --> Browser
    Browser <--> |"HTTP / Socket.io"| ExpressServer
    ExpressServer --> FridaNode
    FridaNode <--> |"TCP/USB"| FridaServer
    FridaServer <--> |"Ptrace/Injected"| TargetApp
    RMSCore --> FridaCompile
    FridaCompile --> CompiledAgent
    CompiledAgent -.-> |"Injected via Frida"| InjectedAgent
    InjectedAgent <--> |"RPC.exports"| FridaNode
```

The system is built on a Node.js backend using Express for the web server and Socket.io for streaming instrumentation logs in real-time. The core instrumentation logic resides in a Frida agent that is compiled into a single file before injection.

**Sources:** [rms.js:3-10]() [package.json:10-14]() [package.json:41-51]()

## 2. Component Details

### 2.1 RMS Server (Node.js)

The server ([rms.js]()) acts as the central hub. It manages the lifecycle of Frida sessions, serves the Nunjucks templates, and routes WebSocket data.

```mermaid
classDiagram
    class RMSServer {
        +api: rpc_exports
        +app: Express
        +io: SocketIO
        +startServer()
        +load_frida_agent()
    }
    class FridaSession {
        +target_package: string
        +device: FridaDevice
        +script: FridaScript
    }
    RMSServer --> FridaSession : manages
    RMSServer --> SocketIO : broadcasts telemetry
```

- **Express & Nunjucks:** Handles routing and server-side rendering of the web interface. [rms.js:64-86]()
- **Frida Integration:** Uses the `frida` npm package to interact with local or remote devices. [rms.js:96]()
- **Socket.io:** Streams console logs from the agent to the browser. [rms.js:70-73]()

**Sources:** [rms.js:64-117]() [package.json:41-51]()

### 2.2 FRIDA Agent & Compilation Pipeline

The agent logic is split between `agent/RMS_core.js` (source) and `agent/compiled_RMS_core.js` (distributed/runtime).

- **frida-compile:** RMS uses `frida-compile` to bundle the agent and its dependencies (like `frida-java-bridge` and `frida-objc-bridge`) into a single script. [package.json:10-14]()
- **RPC Exports:** The agent exposes a unified API via `rpc.exports` that the server calls to perform actions like dumping classes or searching the heap. [agent/RMS_core.js:18-84]()
- **Cross-Platform Dispatch:** Functions in the agent detect the OS (Android/iOS) and route calls to the appropriate platform-specific implementation. [agent/RMS_core.js:19-23]()

```mermaid
flowchart LR
    subgraph "Source Space"
        Core["RMS_core.js"]
        JavaBridge["frida-java-bridge"]
        ObjCBridge["frida-objc-bridge"]
    end

    subgraph "Build Process"
        Compile["npm run compile\n(frida-compile)"]
    end

    subgraph "Runtime Space"
        Compiled["compiled_RMS_core.js"]
    end

    Core & JavaBridge & ObjCBridge --> Compile
    Compile --> Compiled
```

**Sources:** [package.json:10-14]() [agent/RMS_core.js:15-18]() [agent/RMS_core.js:18-84]()

## 3. Communication Flow (Real-Time)

RMS relies heavily on Socket.io to bridge the gap between Frida's `send()` calls in the mobile process and the user's browser.

```mermaid
sequenceDiagram
    participant Agent as "Frida Agent (Mobile)"
    participant Server as "RMS Server (Node.js)"
    participant Web as "Web Interface (Browser)"

    Note over Agent, Web: Method Hook Triggered
    Agent->>Server: send({type: 'send', payload: '[Hook_Stack]...'})
    Server->>Server: onMessage(script_message)
    Server->>Web: io.emit('message', data)
    Web->>Web: Append to Console UI
```

1. **Instrumentation:** A hook in the agent triggers and calls the Frida `send()` function. [rms.js:146-157]()
2. **Server Handling:** The server's message handler receives the payload. [rms.js:539-550]()
3. **Socket Broadcast:** The server emits the data via Socket.io to the connected web client. [rms.js:73]()

**Sources:** [rms.js:146-157]() [rms.js:539-550]() [rms.js:70-73]()

## 4. Architectural Constraints

RMS is designed with specific technical limitations to maintain simplicity and performance:

| Constraint | Technical Implementation / Reason |
| :--- | :--- |
| **Single Device** | The server maintains a global `api` variable for the agent export, limiting one active session at a time. [rms.js:32]() |
| **Chrome-only** | Optimized for Chromium-based engines for consistent Socket.io and CSS rendering. |
| **Port Conflict** | Defaults to port `5491` to avoid conflicts with macOS Ventura's AirPlay Receiver (port 5000). [rms.js:99]() |
| **Static Templates** | Hooks are generated using string replacement on predefined templates before execution. [rms.js:138-355]() |

**Sources:** [rms.js:32]() [rms.js:99]() [rms.js:138-355]()

## 5. Data Flow: Hooking System

When a user initiates a hook from the "Hook Lab", the data follows a specific path to generate and inject code.

```mermaid
flowchart TD
    UI["Web UI: POST /hook_lab"] --> Route["rms.js: app.post('/hook_lab')"]
    Route --> Template["Select Template\n(template_hook_lab_Android)"]
    Template --> Replace["Replace {className}, {classMethod}, etc."]
    Replace --> RPC["api.loadcustomfridascript(generated_code)"]
    RPC --> Agent["RMS_core.js: load_frida_custom_script_Android()"]
    Agent --> Eval["eval(generated_code)"]
```

**Sources:** [rms.js:203-231]() [rms.js:691-720]() [agent/RMS_core.js:42-47]() [agent/RMS_core.js:1135-1142]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [package.json](package.json)
- [rms.js](rms.js)

</details>



This page provides a comprehensive overview of the main components that constitute the Runtime Mobile Security (RMS) framework. It explains their roles, interactions, and technical implementation details. For information about the installation process, see [Installation](#1.1), and for the high-level architecture overview, see [System Architecture](#1.2).

## System Overview

RMS operates as a coordinated system with several interconnected components that work together to enable runtime analysis and manipulation of mobile applications. The framework bridges the gap between the user's web browser and the mobile application being analyzed through a series of components that communicate with each other.

### Code-to-System Mapping

The following diagram bridges the high-level system names to the specific files and modules that implement them.

```mermaid
flowchart TD
    subgraph "RMS Node.js Environment"
        RMSServer["RMS Server\n(rms.js)"]
        WebInterface["Web Interface\n(views/templates/)"]
        SocketIO["Socket.IO Server\n(io)"]
    end

    subgraph "Agent Compilation Pipeline"
        SourceAgent["agent/RMS_core.js"]
        Compiler["frida-compile"]
        CompiledAgent["agent/compiled_RMS_core.js"]
    end

    subgraph "Mobile Runtime"
        FridaBridge["frida-java-bridge\nfrida-objc-bridge"]
        RPCHandler["rpc.exports"]
        TargetApp["Target App Process"]
    end

    RMSServer -->|"renders"| WebInterface
    RMSServer -->|"broadcasts via"| SocketIO
    SourceAgent -->|"compiled by"| Compiler
    Compiler --> CompiledAgent
    RMSServer -->|"injects"| CompiledAgent
    CompiledAgent -->|"uses"| FridaBridge
    CompiledAgent -->|"exposes"| RPCHandler
    RPCHandler <-->|"RPC calls"| RMSServer
    FridaBridge <-->|"instrumentation"| TargetApp
```

Sources: [rms.js:1-110](), [package.json:10-14](), [agent/RMS_core.js:15-18]()

## 1. RMS Server (Node.js)

The RMS Server is the central orchestration layer implemented in Node.js using Express. It handles all communication between the user interface and the target mobile device, coordinates the injection of the FRIDA agent, and processes the telemetry returned from the mobile application.

For details, see [RMS Server (Node.js)](#2.1).

### Key Server Components

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| Express Application | Web server framework (`app`) handling HTTP requests | [rms.js:64]() |
| HTTP Server | Underlying server (`server`) that Express runs on | [rms.js:67]() |
| Socket.IO Server | Provides real-time communication (`io`) | [rms.js:70]() |
| Nunjucks | Template engine for rendering HTML views | [rms.js:82-86]() |
| FRIDA API | Node.js bindings for FRIDA communication | [rms.js:7](), [rms.js:96]() |

Sources: [rms.js:64-129]()

## 2. FRIDA Agent

The FRIDA agent (`agent/RMS_core.js`) is the JavaScript code injected into the target mobile application. It provides the low-level functionality for analyzing and manipulating the application at runtime, exposing a cross-platform API via `rpc.exports`.

For details, see [FRIDA Agent](#2.2).

### Agent Dispatch Pattern

The agent uses a dispatch pattern to handle Android and iOS logic through a single interface.

```mermaid
flowchart TD
    subgraph "RMS_core.js RPC Interface"
        RPC_LC["rpc.exports.loadclasses"]
        RPC_LM["rpc.exports.loadmethods"]
        RPC_AM["rpc.exports.apimonitor"]
    end

    subgraph "Logic Dispatcher"
        CheckOS{"Java.available?"}
    end

    subgraph "Android Implementation"
        LC_A["load_classes_Android()"]
        LM_A["load_methods_Android()"]
        AM_A["api_monitor_Android()"]
    end

    subgraph "iOS Implementation"
        LC_I["load_classes_iOS()"]
        LM_I["load_methods_iOS()"]
        AM_I["api_monitor_iOS()"]
    end

    RPC_LC --> CheckOS
    RPC_LM --> CheckOS
    RPC_AM --> CheckOS

    CheckOS -->|Yes| LC_A
    CheckOS -->|Yes| LM_A
    CheckOS -->|Yes| AM_A

    CheckOS -->|No| LC_I
    CheckOS -->|No| LM_I
    CheckOS -->|No| AM_I
```

Sources: [agent/RMS_core.js:18-84]()

## 3. Web Interface

The web interface is the user-facing component built using Nunjucks server-side templates, Bootstrap, and jQuery. It provides a visual dashboard for device selection, class dumping, method hooking, and real-time log viewing.

For details, see [Web Interface](#2.3).

### View Routing Table

| Route | Template File | Feature |
|-------|---------------|---------|
| `/` | `device.html` | Device and App selection |
| `/dump` | `dump.html` | Class/Method exploration |
| `/hook_lab` | `hook_lab.html` | Dynamic instrumentation |
| `/api_monitor` | `api_monitor.html` | Real-time API tracking |
| `/file_manager` | `file_manager.html` | Filesystem access (BETA) |

Sources: [rms.js:363-1641](), [rms.js:28]()

## 4. Communication Flow

RMS uses a combination of HTTP requests for state transitions and WebSockets (Socket.io) for streaming telemetry.

```mermaid
sequenceDiagram
    participant User as "User's Browser"
    participant Server as "rms.js (Express)"
    participant Agent as "compiled_RMS_core.js"
    participant App as "Target App"
    
    User->>Server: HTTP POST / (Select App)
    Server->>Agent: script.load()
    Agent->>App: Java.perform() / Interceptor.attach()
    App-->>Agent: Method Call Event
    Agent-->>Server: send(telemetry_data)
    Server-->>User: socket.emit('model_console_output', data)
```

Sources: [rms.js:580-596](), [rms.js:116-122](), [agent/RMS_core.js:117-159]()

## 5. Configuration and Resources

RMS behavior is governed by local configuration files and a library of custom FRIDA scripts.

*   **System Config**: `config/config.json` stores device connection preferences and package names [rms.js:21]().
*   **API Monitor Rules**: `config/api_monitor.json` defines the categories and methods tracked by the monitor [rms.js:22]().
*   **Custom Scripts**: The `custom_scripts/` directory contains platform-specific JS files for tasks like SSL pinning bypass or root detection [rms.js:23]().

Sources: [rms.js:21-25]()

---

# Page: RMS Server (Node.js)

# RMS Server (Node.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/api_monitor.json](config/api_monitor.json)
- [config/config.json](config/config.json)
- [rms.js](rms.js)

</details>



This document provides a detailed explanation of the RMS Server component, the core orchestration layer of the RMS-Runtime-Mobile-Security framework. The server is responsible for coordinating communication between the web interface, the Frida instrumentation toolkit, and the target mobile applications.

## 1. Overview

The RMS Server is a Node.js application built with Express and Socket.io. It manages the session lifecycle, handles device and process orchestration via the Frida API, and provides a dynamic script generation pipeline for instrumentation.

```mermaid
flowchart TB
    subgraph "RMS Server (rms.js)"
        Server["Express Server"]
        SocketIO["Socket.io Engine"]
        FridaAPI["Frida Node.js Bindings"]
        TemplateEng["Nunjucks Engine"]
        LogIndex["Log Indexer & Buffer"]
    end

    subgraph "Data Sources"
        Config["config.json"]
        APIMon["api_monitor.json"]
        Custom["/custom_scripts/"]
    end

    subgraph "Execution"
        Agent["compiled_RMS_core.js"]
        Target["Target Process"]
    end

    Server <--> SocketIO
    Server <--> FridaAPI
    FridaAPI <--> Agent
    Agent <--> Target
    Config & APIMon & Custom --> Server
    Server --> TemplateEng
```

Sources: [rms.js:3-10](), [rms.js:64-73](), [rms.js:94-117]()

## 2. Server Architecture and Implementation

### 2.1 Initialization and Environment
The server starts by importing the `frida` module and initializing the Express application [rms.js:94-117](). It defaults to port `5491`, though this is configurable via the `--port` flag [rms.js:99-101]().

Key configuration paths defined at startup:
* **Frida Agent**: `agent/compiled_RMS_core.js` [rms.js:20]()
* **Config Files**: `config/config.json` and `config/api_monitor.json` [rms.js:21-22]()
* **Log Storage**: `./console_logs` [rms.js:24]()

### 2.2 Session Lifecycle and Process Management
The server manages the transition from device discovery to process attachment. It supports three connection modes defined in `FRIDA_DEVICE_OPTIONS`: `USB`, `Remote`, and `ID` [rms.js:13-18]().

**Process Attachment Flow:**
1. **Device Selection**: Retrieves the device handle based on `config.json` [rms.js:377-398]().
2. **Application Discovery**: Calls `device.enumerateApplications()` to populate the `app_list` [rms.js:401-411]().
3. **Instrumentation Injection**: 
    * Spawns or attaches to the `target_package` [rms.js:559-575]().
    * Reads the compiled agent from `FRIDA_AGENT_PATH` [rms.js:580]().
    * Creates a Frida script and maps `rpc.exports` to the global `api` variable [rms.js:581-586]().

Sources: [rms.js:13-18](), [rms.js:377-411](), [rms.js:559-586]()

## 3. Dynamic Script Generation Pipeline

RMS uses a placeholder-based template system to generate Frida scripts on-the-fly. This allows users to perform complex hooks without writing boilerplate code.

### 3.1 Template Placeholders
Templates use specific tokens that the server replaces before injection:
* `{className}`: The target class name.
* `{classMethod}`: The method name.
* `{methodSignature}`: Full Smali or ObjC signature.
* `{overload}`: Frida-specific overload syntax (e.g., `.overload('int')`).
* `{args}`: Comma-separated argument names.
* `{{stacktrace}}`: Node.js-side managed placeholder for stack trace logic [rms.js:137-138]().

### 3.2 Key Templates
| Template Variable | Role | Target Platform |
|-------------------|------|-----------------|
| `template_massive_hook_Android` | Bulk instrumentation of multiple methods. | Android [rms.js:138-162]() |
| `template_massive_hook_iOS` | Bulk instrumentation using `Interceptor.attach`. | iOS [rms.js:164-201]() |
| `template_hook_lab_Android` | Detailed method interception with arg/return logging. | Android [rms.js:203-241]() |
| `template_heap_search_Android` | Instance tracking via `Java.choose`. | Android [rms.js:283-314]() |

Sources: [rms.js:138-314]()

## 4. Communication and Telemetry

### 4.1 WebSocket Interface (Socket.io)
Socket.io is used for real-time telemetry streaming from the mobile device to the web interface. The server listens for a `connection` event and sets up a global `io` instance [rms.js:70-73]().

### 4.2 Message Handling and Log Indexing
All messages from the Frida agent are routed through the `onMessage` handler [rms.js:588](). The server parses these messages based on specific tags to categorize telemetry:

| Tag | Buffer Variable | Destination UI |
|-----|-----------------|----------------|
| `[Call_Stack]` | `calls_console_output` | Call Stack view [rms.js:51, 629]() |
| `[Hook_Stack]` | `hooks_console_output` | Hook Lab / Massive Hook [rms.js:52, 634]() |
| `[Heap_Search]` | `heap_console_output` | Heap Search view [rms.js:53, 639]() |
| `[API_Monitor]` | `api_monitor_console_output` | API Monitor view [rms.js:55, 644]() |

The server also maintains a `call_count` and `call_count_stack` to correlate multiple calls to the same method [rms.js:59-60, 631-633]().

Sources: [rms.js:51-60](), [rms.js:588](), [rms.js:627-658]()

## 5. API Routes Implementation

The server exposes a RESTful API for orchestration.

```mermaid
classDiagram
    class RMSRoutes {
        +GET / () : App/Device Selection
        +POST / () : Launch Target
        +GET /dump () : Class/Method Dumping
        +POST /dump () : Execute Massive Hook
        +GET /api_monitor () : API Category Selection
        +POST /api_monitor () : Start Monitoring
        +GET /file_manager () : Browse Filesystem
        +GET /load_frida_script () : Custom Script Loader
    }
    RMSRoutes --> FridaAPI : Calls RPC Exports
```

### 5.1 Device and App Management
* **`GET /`**: Renders `index.html` with `app_list` and `device_type` [rms.js:363-441]().
* **`POST /`**: Handles the logic for spawning or attaching to the package, including loading the Frida agent [rms.js:448-674]().

### 5.2 Instrumentation and Scripting
* **`POST /dump`**: Orchestrates the "Massive Hook" feature. It iterates through `selected_methods`, populates the `template_massive_hook`, and executes it via `api.eval_script_and_redirect()` [rms.js:763-836]().
* **`POST /load_custom_script`**: Reads a script from the `custom_scripts/` directory and sends it to the agent via `api.loadcustomfridascript()` [rms.js:1198-1236]().

### 5.3 API Monitoring
* **`POST /api_monitor`**: Reads `api_monitor.json`, filters by user-selected categories, and passes the JSON structure to `api.apimonitor()` [rms.js:1094-1122]().

Sources: [rms.js:363-441](), [rms.js:448-674](), [rms.js:763-836](), [rms.js:1094-1122](), [rms.js:1198-1236]()

## 6. Log Handling
The server provides endpoints to manage the telemetry state:
* **`/save_console_logs`**: Aggregates all global console buffers and writes them to a file in `CONSOLE_LOGS_PATH` with a timestamp [rms.js:1262-1319]().
* **`/reset_console_logs`**: Clears all global buffer variables (`calls_console_output`, etc.) and resets the `call_count` [rms.js:1326-1341]().

Sources: [rms.js:1262-1341]()

---

# Page: FRIDA Agent

# FRIDA Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [package.json](package.json)

</details>



The FRIDA Agent is the core instrumentation component of Runtime Mobile Security (RMS). It is a JavaScript module injected into the target mobile application's process to perform real-time introspection and manipulation. The agent abstracts platform-specific complexities (Android ART vs. iOS ObjC Runtime) into a unified RPC interface used by the Node.js server.

## 1. Architecture and Compilation Pipeline

The agent follows a modular design where `agent/RMS_core.js` serves as the source of truth. Because FRIDA requires a single standalone script for injection, RMS utilizes a compilation pipeline to bundle dependencies (like `frida-java-bridge` and `frida-objc-bridge`) into a final payload.

### 1.1 Compilation Workflow
The source code uses ES6 imports which are not natively supported by the Frida environment without bundling. The `package.json` defines scripts to manage this:
*   **Compile**: `npm run compile` executes `frida-compile agent/RMS_core.js -o agent/compiled_RMS_core.js -c` [package.json:12]().
*   **Watch**: `npm run watch` allows for real-time development by recompiling on file changes [package.json:13]().

### 1.2 Component Relationship
The diagram below illustrates the flow from source code to execution within the target process.

```mermaid
flowchart TD
    subgraph "Development Space"
        SRC["agent/RMS_core.js"]
        BETA["agent/RMS_core_BETA.js"]
    end

    subgraph "Build Pipeline (frida-compile)"
        COMP["compiled_RMS_core.js"]
    end

    subgraph "Runtime Space (Target App)"
        JAVA["frida-java-bridge"]
        OBJC["frida-objc-bridge"]
        FS["frida-fs (BETA only)"]
        EXPORTS["rpc.exports Interface"]
    end

    SRC -- "npm run compile" --> COMP
    BETA -- "BETA Extension" --> COMP
    COMP -- "Injected via Frida" --> EXPORTS
    EXPORTS --> JAVA
    EXPORTS --> OBJC
    EXPORTS --> FS
```
Sources: [package.json:10-14](), [agent/RMS_core.js:15-18](), [agent/RMS_core_BETA.js:24-29]()

---

## 2. RPC Exports Interface

The agent communicates with the RMS Server (`rms.js`) via the `rpc.exports` object. This interface defines the capabilities available to the web frontend.

| Exported Function | Implementation Logic | Key Dependency |
|:---|:---|:---|
| `checkmobileos` | Detects platform via `Java.available` or `ObjC.available` | [agent/RMS_core.js:19-23]() |
| `loadclasses` | Enumerates all loaded classes in the runtime | [agent/RMS_core.js:24-29]() |
| `loadmethods` | Reflectively extracts methods for a given class list | [agent/RMS_core.js:36-41]() |
| `hookclassesandmethods` | Dynamically generates and applies Interceptor/Java hooks | [agent/RMS_core.js:48-53]() |
| `apimonitor` | Attaches hooks to pre-defined sensitive API categories | [agent/RMS_core.js:66-71]() |
| `listfilesatpath` | Browses the device filesystem | [agent/RMS_core.js:78-83]() |
| `downloadfileatpath` | (BETA) Reads file buffers via `frida-fs` | [agent/RMS_core_BETA.js:89-94]() |

Sources: [agent/RMS_core.js:18-84](), [agent/RMS_core_BETA.js:29-101]()

---

## 3. Android Method Parsing Pipeline

One of the most complex tasks handled by the agent is the transformation of raw Java reflection data into a format suitable for the RMS UI and hook generation.

### 3.1 Data Flow: Reflection to UI
When `loadmethods` is called, the agent executes `load_methods_Android(loaded_classes)` [agent/RMS_core.js:38]().

1.  **Reflection**: Uses `Java.use(className).class.getDeclaredMethods()` [agent/RMS_core.js:174-175]().
2.  **Sanitization**: 
    *   Removes Generics using regex `/<.*?>/g` [agent/RMS_core.js:191]().
    *   Strips `throws` declarations [agent/RMS_core.js:194-196]().
    *   Extracts method name and arguments via `split("(")` [agent/RMS_core.js:203]().
3.  **Smali Conversion**: Converts Java types to Smali notation (e.g., `boolean` to `Z`, `int[]` to `[I`) to ensure compatibility with Frida's overload resolution [agent/RMS_core.js:215-243]().

```mermaid
flowchart LR
    subgraph "Reflection Layer"
        RAW["getDeclaredMethods()"]
    end

    subgraph "Parsing Pipeline"
        GEN["Strip Generics"]
        THR["Strip Throws"]
        SMALI["Smali Type Mapper"]
    end

    subgraph "Output Object"
        UI["ui_name"]
        NAME["name"]
        ARGS["args_array"]
    end

    RAW --> GEN --> THR --> SMALI
    SMALI --> UI
    SMALI --> NAME
    SMALI --> ARGS
```
Sources: [agent/RMS_core.js:164-245]()

---

## 4. API Monitoring Sub-system

The API Monitor is a specialized sub-system that applies a massive set of hooks based on a configuration file.

### 4.1 Implementation Strategy
*   **Android**: Uses `Java.use()` to hook high-level Java APIs (e.g., `android.util.Log.v`) and `Interceptor.attach` for native libc functions like `open`, `read`, and `write` [agent/RMS_core.js:511-525]().
*   **iOS**: Uses `Interceptor.attach` on exported symbols from libraries like `libsqlite3.dylib` or `Foundation` [agent/RMS_core.js:933-945]().
*   **Telemetry**: Every hook uses the `send()` function to transmit a JSON object containing the category, method name, arguments, and a timestamp back to the server [agent/RMS_core.js:511-519]().

Sources: [agent/RMS_core.js:487-601](), [agent/RMS_core.js:908-1011]()

---

## 5. BETA File Operations Extension

The `agent/RMS_core_BETA.js` extends the core functionality by integrating `frida-fs`, allowing for actual file manipulation rather than just path listing.

### 5.1 `downloadfileatpath`
This function enables binary data extraction from the device:
1.  It checks for `Java.available` to determine the path resolution logic [agent/RMS_core_BETA.js:90]().
2.  It utilizes `fs.readFileSync(path)` (from the `frida-fs` dependency) to read the target file into a buffer [agent/RMS_core_BETA.js:25]().
3.  The data is sent to the server via `send({type: 'download', ...}, buffer)`.

Sources: [agent/RMS_core_BETA.js:24-25](), [agent/RMS_core_BETA.js:89-94]()

---

## 6. Template Execution Lifecycle

RMS uses a "Template" system for Hooking and Heap Searching. This allows the server to send a logic string that the agent executes dynamically.

1.  **Generation**: `generatehooktemplate` creates the JavaScript code string on the agent side based on selected methods [agent/RMS_core.js:54-59]().
2.  **Transmission**: The server receives this string, allows user modification in the Hook Lab, and sends it back.
3.  **Execution**: The agent uses `eval()` within a `Java.perform` or `ObjC` block to activate the logic [agent/RMS_core.js:248-254]().

Sources: [agent/RMS_core.js:248-254](), [agent/RMS_core.js:314-370](), [agent/RMS_core.js:769-812]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [views/static/bootstrap.min.css](views/static/bootstrap.min.css)
- [views/static/css_style.css](views/static/css_style.css)
- [views/static/jquery.min.js](views/static/jquery.min.js)
- [views/templates/api_monitor.html](views/templates/api_monitor.html)
- [views/templates/config.html](views/templates/config.html)
- [views/templates/console_output.html](views/templates/console_output.html)
- [views/templates/device.html](views/templates/device.html)
- [views/templates/diff_classes.html](views/templates/diff_classes.html)
- [views/templates/dump.html](views/templates/dump.html)
- [views/templates/file_manager.html](views/templates/file_manager.html)
- [views/templates/heap_search.html](views/templates/heap_search.html)
- [views/templates/hook_lab.html](views/templates/hook_lab.html)
- [views/templates/load_frida_script.html](views/templates/load_frida_script.html)
- [views/templates/static_analysis.html](views/templates/static_analysis.html)
- [views/templates/t_navbar.html](views/templates/t_navbar.html)
- [views/templates/t_sidebar.html](views/templates/t_sidebar.html)

</details>



The Web Interface is the primary user interaction layer of the Runtime Mobile Security (RMS) framework. It provides a browser-based dashboard for performing dynamic analysis and manipulation of mobile applications. Through this interface, users can connect to devices, inspect applications, hook methods, monitor API calls, search for objects in memory, and more.

## 1. Architecture Overview

The Web Interface is built as a modern web application served by an Express.js server with real-time capabilities via Socket.IO. It utilizes server-side rendering (SSR) for page transitions and WebSockets for live telemetry.

```mermaid
flowchart TD
    subgraph "Client Browser (Frontend Stack)"
        WebUI["Web UI (Bootstrap 4.3.1)"]
        JQuery["jQuery 3.4.1"]
        CodeMirror["CodeMirror Editor (Dracula Theme)"]
        SocketClient["Socket.IO Client"]
    end
    
    subgraph "RMS Server (Backend Stack)"
        Express["Express Server (rms.js)"]
        Nunjucks["Nunjucks Template Engine"]
        SocketServer["Socket.IO Server"]
        Routes["HTTP Routes"]
    end
    
    WebUI --> |"HTTP Requests"| Express
    Express --> |"HTML Responses"| WebUI
    Express --> Nunjucks
    Nunjucks --> |"Renders Templates (.html)"| Express
    SocketClient <--> |"Bidirectional Telemetry"| SocketServer
    WebUI --> CodeMirror
    Routes --> |"Handle API Calls"| RMSCore["RMS Core Logic"]
```

Sources: [views/static/bootstrap.min.css:1-6](), [views/static/jquery.min.js:1-2](), [views/templates/config.html:6-12](), [views/templates/console_output.html:145-176]()

## 2. Navigation and Layout

The interface uses a standard sidebar-and-navbar layout defined in reusable Nunjucks partials.

*   **Sidebar (`t_sidebar.html`)**: Contains links to all functional modules including Device, Dump, Hook Lab, and API Monitor.
*   **Navbar (`t_navbar.html`)**: Provides global actions and status indicators.
*   **Content Wrapper**: A responsive container that adjusts based on the sidebar's toggled state.

```mermaid
graph LR
    subgraph "Navigation Logic"
        S["t_sidebar.html"] -- "Links to" --> D["/ (device.html)"]
        S -- "Links to" --> DU["/dump (dump.html)"]
        S -- "Links to" --> HL["/hook_lab (hook_lab.html)"]
        S -- "Links to" --> AM["/api_monitor (api_monitor.html)"]
        S -- "Links to" --> FM["/file_manager (file_manager.html)"]
        S -- "Links to" --> C["/config (config.html)"]
    end
    
    subgraph "Layout CSS"
        CW["#page-content-wrapper"]
        SW["#sidebar-wrapper"]
    end
```

Sources: [views/static/css_style.css:10-51](), [views/templates/config.html:10-18]()

## 3. Core Functional Templates

### 3.1 Device Management (`device.html`)
The entry point for the system. It handles:
*   **Device Detection**: Displays detected hardware info [views/templates/device.html:98-104]().
*   **App Selection**: Uses a `<datalist>` to suggest installed package names [views/templates/device.html:126-130]().
*   **Session Initialization**: Allows choosing between `Spawn` and `Attach` modes [views/templates/device.html:139-144]().
*   **Script Preloading**: Options to load custom Frida scripts from the `custom_scripts` folder during startup [views/templates/device.html:181-197]().

### 3.2 Dump and Hooking (`dump.html`)
Facilitates bulk instrumentation:
*   **Filtering**: Provides Regex, case-sensitive, and whole-word filtering for class dumping [views/templates/dump.html:36-53]().
*   **Bulk Actions**: "Hook all methods" button with an optional StackTrace toggle [views/templates/dump.html:168-173]().
*   **Safety Limits**: Warning prompts against hooking more than 500 classes to prevent application crashes [views/templates/dump.html:59-60]().

### 3.3 Hook Lab (`hook_lab.html`)
A specialized environment for surgical instrumentation:
*   **Class/Method Browser**: A modal interface (`#ModalFilterView`) to browse and select specific methods [views/templates/hook_lab.html:21-44]().
*   **Template Editor**: Uses CodeMirror with the Dracula theme to edit Frida script templates [views/templates/hook_lab.html:154-160]().
*   **Status Indicators**: Displays a checkmark (✅) next to methods that have been successfully executed at least once during the session [views/templates/hook_lab.html:75-78]().

### 3.4 API Monitor (`api_monitor.html`)
Provides high-level monitoring of sensitive system APIs:
*   **Category Selection**: Users can select from 20+ predefined categories (e.g., Crypto, File System, Network) [views/templates/api_monitor.html:85-112]().
*   **Real-time Feed**: A dedicated console area that updates via the `api_monitor` Socket.IO event [views/templates/api_monitor.html:200-205]().

### 3.5 File Manager (`file_manager.html`)
A BETA feature for exploring the app sandbox:
*   **Environment Discovery**: Lists platform-specific paths like `cacheDirectory` (Android) or `DocumentDirectory` (iOS) [views/templates/file_manager.html:28-80]().
*   **Command Generation**: Generates ADB commands for manual file retrieval [views/templates/file_manager.html:161-170]().
*   **Direct Download**: If `BETA` mode is enabled, provides direct file download links via the `/file_manager?download=` route [views/templates/file_manager.html:175-187]().

## 4. Console and Telemetry

RMS uses multiple specialized consoles to organize the high volume of data generated by Frida.

| Console Type | Template ID | Socket.IO Event | Purpose |
| :--- | :--- | :--- | :--- |
| **Call Stack** | `calls_stack` | `call_stack` | Tracks method execution flow. |
| **I/O Hooks** | `hooks_stack` | `hook_stack` | Displays method arguments and return values. |
| **Global** | `global_console_output` | `global_console` | General system logs and Frida `send()` messages. |
| **Heap Search** | `heap_search_console` | `heap_search` | Results of memory object searches. |

Sources: [views/templates/console_output.html:93-127](), [views/templates/console_output.html:190-208](), [views/templates/heap_search.html:139-141](), [views/templates/heap_search.html:184-189]()

## 5. Configuration Interface (`config.html`)

The configuration page allows runtime modification of the `config.json` parameters:
*   **System Packages**: Defines the persistent processes (e.g., `com.android.systemui`) used for class diffing [views/templates/config.html:43-50]().
*   **Connection Mode**: Dynamically enables/disables input fields based on whether `USB`, `Remote`, or `ID` is selected [views/templates/config.html:127-157]().

```mermaid
sequenceDiagram
    participant UI as Web Interface (config.html)
    participant JQ as jQuery Logic
    participant Srv as Express Server (/config)
    
    UI->>JQ: Change Device Type (e.g., "Remote")
    JQ->>UI: Enable 'host' field, Disable 'id' field
    UI->>Srv: POST /config (new settings)
    Srv->>Srv: Update config.json
    Srv-->>UI: Redirect to Home
```

Sources: [views/templates/config.html:127-158](), [views/templates/config.html:36-40]()

---

# Page: Features

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_1_Device.gif](DEMO/Android/DEMO_1_Device.gif)
- [DEMO/iOS/DEMO_1_Device.gif](DEMO/iOS/DEMO_1_Device.gif)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [rms.js](rms.js)

</details>



This page provides a comprehensive overview of the core features provided by RMS (Runtime Mobile Security). It covers the primary capabilities that enable security researchers, developers, and penetration testers to analyze and manipulate Android and iOS applications at runtime. For information about specific implementation details, see the respective child pages.

## Feature Overview

Runtime Mobile Security (RMS) leverages FRIDA's dynamic instrumentation capabilities to provide a comprehensive toolkit for mobile application analysis. The system orchestrates interactions between a web interface, a Node.js server, and a mobile agent.

### System Interaction Diagram
This diagram bridges the Natural Language concepts of "Features" to the Code Entity Space by showing how the `rms.js` server manages various data categories and routes.

```mermaid
graph TD
    subgraph "Web Interface (views/templates/)"
        UI["Bootstrap/Nunjucks UI"]
    end

    subgraph "RMS Server (rms.js)"
        direction TB
        Routes["Express Routes"]
        Logs["Console Log Buffers"]
        
        subgraph "Global State"
            LC["loaded_classes"]
            LM["loaded_methods"]
            CC["call_count"]
        end
    end

    subgraph "FRIDA Agent (agent/RMS_core.js)"
        RPC["rpc.exports"]
        Monitor["api_monitor_Android/iOS"]
    end

    UI <--> |"HTTP / Socket.io"| Routes
    Routes <--> |"RPC Calls"| RPC
    RPC <--> |"Instrumentation"| Target["Target Mobile App"]
    
    %% Mapping features to code entities
    Routes -.-> |"/dump"| LC
    Routes -.-> |"/api_monitor"| Monitor
    Routes -.-> |"/console_output"| Logs
```
Sources: [rms.js:31-62](), [rms.js:70-86](), [agent/RMS_core.js:18-84]()

## 1. Class and Method Dumping
This feature allows users to enumerate and inspect all classes and methods loaded in the target application's memory. It serves as the discovery phase of the analysis.

*   **Capabilities**: List loaded classes, filter via regex or string matching, and dump method signatures (including arguments and overloads).
*   **Key Code Entities**: The server uses the `loadclasses` and `loadmethods` RPC exports from the agent.
*   **For details, see [Class and Method Dumping](#3.1)**.

Sources: [rms.js:689-720](), [agent/RMS_core.js:24-41]()

## 2. Method Hooking
Method Hooking enables interception of method calls at runtime to analyze behavior or modify execution flow.

*   **Capabilities**: Real-time argument/return value logging, call stack correlation, and "Massive Hooking" of entire classes.
*   **Templates**: RMS uses specific templates like `template_massive_hook_Android` and `template_hook_lab_iOS` to generate Frida scripts dynamically.
*   **For details, see [Method Hooking](#3.2)**.

Sources: [rms.js:138-162](), [rms.js:164-201](), [rms.js:203-236]()

## 3. Heap Search
The Heap Search feature finds live instances of classes in the application's memory heap, allowing interaction with existing objects without re-instantiating them.

*   **Capabilities**: Search for instances via `Java.choose` (Android) or `ObjC.choose` (iOS) and call methods on those live objects.
*   **Key Code Entities**: Handled by the `heapsearchtemplate` RPC export.
*   **For details, see [Heap Search](#3.3)**.

Sources: [rms.js:265-296](), [agent/RMS_core.js:60-65]()

## 4. API Monitoring
API Monitoring provides visibility into system-level API calls made by the application, categorized into functional groups like "Crypto" or "Network".

*   **Capabilities**: Monitor 20+ categories of Android APIs and native `libc.so` functions (`open`, `read`, `write`).
*   **Configuration**: Behavior is driven by `config/api_monitor.json`.
*   **For details, see [API Monitoring](#3.4)**.

Sources: [rms.js:22](), [agent/RMS_core.js:66-71](), [agent/RMS_core.js:520-560]()

## 5. File Manager
The File Manager (BETA) provides a web-based interface to browse the application's private sandbox and download files.

*   **Capabilities**: Access internal data directories, list files, and download files using `frida-fs`.
*   **Key Code Entities**: Uses `listfilesatpath` and `downloadfileatpath` RPC exports.
*   **For details, see [File Manager](#3.5)**.

Sources: [agent/RMS_core_BETA.js:25](), [agent/RMS_core_BETA.js:83-94](), [rms.js:1167-1200]()

## 6. Console Output
The Console Output is the central telemetry hub where all instrumentation results are streamed in real-time.

*   **Categories**: Output is segmented into `Call_Stack`, `Hook_Stack`, `Heap_Search`, and `API_Monitor`.
*   **Correlation**: Uses `call_count` to link method calls with their corresponding return values and stacks.
*   **For details, see [Console Output](#3.6)**.

Sources: [rms.js:51-60](), [rms.js:1473-1510]()

## Platform Compatibility Matrix

The following table describes the availability of features across the two supported mobile operating systems.

| Feature | Android | iOS | Code Implementation |
| :--- | :---: | :---: | :--- |
| **Class/Method Dumping** | ✅ | ✅ | `load_classes_Android` / `load_classes_iOS` |
| **Method Hooking** | ✅ | ✅ | `hook_classes_and_methods_Android` / `iOS` |
| **Heap Search** | ✅ | ✅ | `heap_search_template_Android` / `iOS` |
| **API Monitoring** | ✅ | ⚠️ | `api_monitor_Android` (Comprehensive) |
| **File Manager** | ✅ | ✅ | `list_files_at_path_Android` / `iOS` |
| **Static Analysis** | ❌ | ✅ | `Static_Analysis_iOS` route |

Sources: [agent/RMS_core.js:18-84](), [rms.js:42](), [rms.js:657-684]()

## Feature Interaction Flow
This diagram illustrates the sequence of events when a user triggers a feature (e.g., Hooking) from the UI.

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant S as "rms.js (Server)"
    participant A as "RMS_core.js (Agent)"
    participant T as "Target App"

    UI->>S: POST /hook_lab (className, method)
    S->>S: Select Template (e.g., template_hook_lab_Android)
    S->>A: rpc.exports.loadcustomfridascript(script)
    A->>T: Interceptor.attach / Java.use
    T-->>A: Method Executed
    A->>S: send({ "[Hook_Stack]": data })
    S->>S: Update global_console_output
    S->>UI: Socket.io emit('message')
```
Sources: [rms.js:203-236](), [rms.js:1515-1550](), [agent/RMS_core.js:42-47]()

---

# Page: Class and Method Dumping

# Class and Method Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_2_Dump.gif](DEMO/Android/DEMO_2_Dump.gif)
- [DEMO/Android/DEMO_6_Diff_Classes.gif](DEMO/Android/DEMO_6_Diff_Classes.gif)
- [DEMO/iOS/DEMO_2_Dump.gif](DEMO/iOS/DEMO_2_Dump.gif)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [rms.js](rms.js)
- [views/templates/diff_classes.html](views/templates/diff_classes.html)
- [views/templates/dump.html](views/templates/dump.html)

</details>



Class and Method Dumping is a core feature of Runtime Mobile Security (RMS) that allows you to extract and analyze all classes and methods loaded in memory during the execution of a target mobile application. This feature serves as the foundation for many other RMS capabilities including method hooking, heap searching, and API monitoring.

For information about how to hook the discovered methods, see [Method Hooking](#3.2).

## Overview

The Class and Method Dumping feature allows security researchers and developers to:

1. List all classes loaded into memory by the target application.
2. Filter classes using custom search criteria (Regex, Case Sensitivity, Whole Word).
3. View all methods available for each class, including overloads and signatures.
4. Distinguish between application-specific classes and system classes using a baseline from a persistence process.
5. Track newly loaded classes through differential analysis (`diff_classes`).

This functionality is essential for understanding application structure and identifying potential security vulnerabilities without requiring access to the application's source code.

Sources: [rms.js:31-62](), [agent/RMS_core.js:1-13]()

## Architecture

The Class and Method Dumping feature involves multiple components working together in a coordinated process flow, primarily utilizing Frida's `rpc.exports` to bridge the Node.js server and the mobile device.

### Component Diagram: Natural Language to Code Entity Space

This diagram maps high-level dumping operations to the specific functions and routes in the codebase.

```mermaid
flowchart TB
    subgraph "Web Interface (Nunjucks)"
        UI_Dump["dump.html"]
        UI_Diff["diff_classes.html"]
    end

    subgraph "RMS Server (rms.js)"
        Route_Dump["GET /dump"]
        Route_Diff["GET /diff_classes"]
        API_Var["var api (Agent Proxy)"]
    end

    subgraph "Frida Agent (RMS_core.js)"
        RPC_LC["rpc.exports.loadclasses"]
        RPC_LCF["rpc.exports.loadclasseswithfilter"]
        RPC_LM["rpc.exports.loadmethods"]
        Android_Logic["load_classes_Android()"]
        iOS_Logic["load_classes_iOS()"]
    end

    UI_Dump -->|"choice=1 (Load Classes)"| Route_Dump
    UI_Dump -->|"choice=2 (Load Methods)"| Route_Dump
    UI_Diff -->|"choice=1/2 (Snapshot)"| Route_Diff
    
    Route_Dump --> API_Var
    Route_Diff --> API_Var

    API_Var -->|"calls"| RPC_LC
    API_Var -->|"calls"| RPC_LCF
    API_Var -->|"calls"| RPC_LM

    RPC_LC --> Android_Logic
    RPC_LC --> iOS_Logic
```

Sources: [rms.js:692-757](), [rms.js:841-898](), [agent/RMS_core.js:18-41]()

### Data Flow: Class Enumeration

```mermaid
sequenceDiagram
    participant User
    participant Server as rms.js
    participant Agent as RMS_core.js
    participant Frida as Frida (Java/ObjC Bridge)
    
    User->>Server: GET /dump?choice=1&filter=com.app
    Server->>Agent: loadclasseswithfilter("com.app", ...)
    
    alt is Android
        Agent->>Frida: Java.enumerateLoadedClasses()
        Frida-->>Agent: className
        Agent->>Agent: apply filter (Regex/Case/Whole)
    else is iOS
        Agent->>Frida: ObjC.classes
        Frida-->>Agent: className
    end

    Agent-->>Server: Array of filtered classes
    Server->>Server: Filter out system_classes
    Server-->>User: Render dump.html with loaded_classes
```

Sources: [rms.js:712-739](), [agent/RMS_core.js:114-162](), [agent/RMS_core.js:312-358]()

## Implementation Details

### Class Dumping Logic

The server manages several global arrays to track class state:
- `loaded_classes`: Currently active application classes [rms.js:33]().
- `system_classes`: Classes found in the persistence/system process [rms.js:34]().
- `current_loaded_classes` & `new_loaded_classes`: Used for the Diff feature [rms.js:47-48]().

On Android, the agent filters out `androidx` packages by default to reduce noise [agent/RMS_core.js:104-105]().

### Method Dumping and Parsing

When `loadmethods` is called, the agent performs complex string parsing to generate a UI-friendly representation of method signatures.

**Android Method Parsing [agent/RMS_core.js:183-255]():**
1. Uses `jClass.class.getDeclaredMethods()` to get raw method objects.
2. Removes Generics using Regex: `m.replace(/<.*?>/g, "")`.
3. Strips "throws" declarations and access modifiers.
4. Converts parameter types to Smali notation (e.g., `int[]` becomes `[I`) to ensure Frida's `overload()` function can correctly identify the target method.

**iOS Method Parsing [agent/RMS_core.js:370-394]():**
1. Iterates through `ObjC.classes[className].$ownMethods`.
2. Extracts the method name for display in the UI.

### Differential Class Analysis (`/diff_classes`)

This feature allows users to identify classes that are loaded dynamically (e.g., via `DexClassLoader` or dynamic library loading) after specific user interactions.

1. **Snapshot 1**: User clicks "Load Classes" on the left panel. Server calls `api.loadclasses()` and stores results in `current_loaded_classes` [rms.js:841-869]().
2. **Snapshot 2**: User interacts with the app and clicks "Load Classes" on the right panel. Server calls `api.loadclasses()` and stores results in `new_loaded_classes` [rms.js:870-898]().
3. **Display**: The UI uses `diff_classes.html` to show the two lists side-by-side in CodeMirror editors [views/templates/diff_classes.html:37-61]().

## Usage Guide

### Filter Options

The `/dump` route supports advanced filtering via a modal interface [views/templates/dump.html:12-61]().

| Option | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Regex** | Uses `className.search(filter)` in the agent. | [agent/RMS_core.js:132]() |
| **Case Sensitive** | Toggles `.toLowerCase()` on both filter and class name. | [agent/RMS_core.js:123-124]() |
| **Whole Word** | Uses `className == f.trim()` comparison. | [agent/RMS_core.js:145]() |
| **Comma Separated** | Splits the filter string: `filter.split(",")` to check multiple prefixes. | [agent/RMS_core.js:140]() |

### Persistence Process (System Class Filtering)

To provide a clean list of application classes, RMS first attaches to a "Persistence Process" (e.g., `com.android.systemui` or `SpringBoard`) to populate the `system_classes` array [rms.js:535-554](). 

When the target app is dumped, the server performs a subtraction:
```javascript
loaded_classes = loaded_classes.filter(function(x) { 
    return system_classes.indexOf(x) < 0; 
});
```
[rms.js:730-733]()

## Limitations

1. **Performance**: Hooking or dumping methods for more than 500 classes simultaneously can crash the target application due to memory overhead [views/templates/dump.html:59]().
2. **Swift Visibility**: On iOS, only classes and methods exposed to the Objective-C runtime are visible to `ObjC.classes` [agent/RMS_core.js:312-322]().
3. **Android Generic Stripping**: The agent aggressively removes Java generics from method signatures to simplify the UI, which may occasionally obscure complex type information [agent/RMS_core.js:190-192]().

Sources:
- `rms.js`: [rms.js:31-62](), [rms.js:692-757](), [rms.js:841-898]()
- `agent/RMS_core.js`: [agent/RMS_core.js:18-84](), [agent/RMS_core.js:93-162](), [agent/RMS_core.js:180-255]()
- `views/templates/dump.html`: [views/templates/dump.html:12-61]()
- `views/templates/diff_classes.html`: [views/templates/diff_classes.html:37-61]()

---

# Page: Method Hooking

# Method Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_3_Massive_Hook.gif](DEMO/Android/DEMO_3_Massive_Hook.gif)
- [DEMO/Android/DEMO_5_Hook_Hack.gif](DEMO/Android/DEMO_5_Hook_Hack.gif)
- [DEMO/iOS/DEMO_5_Hook_Hack.gif](DEMO/iOS/DEMO_5_Hook_Hack.gif)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [rms.js](rms.js)
- [views/templates/hook_lab.html](views/templates/hook_lab.html)

</details>



Method hooking is a core feature of Runtime Mobile Security (RMS) that enables dynamic interception and modification of methods in Android and iOS applications at runtime. This capability is essential for security researchers, penetration testers, and reverse engineers who need to analyze application behavior, bypass security controls, or modify functionality without changing the application's source code.

## 1. Method Hooking Overview

Method hooking in RMS allows you to intercept calls to specific methods, inspect arguments, modify input parameters, and view or alter return values.

### Method Hooking Data Flow
The following diagram illustrates how a hook request moves from the Web Interface through the Node.js server to the Frida Agent and back as telemetry.

```mermaid
flowchart TD
    subgraph "Web Interface (Nunjucks/jQuery)"
        UI["hook_lab.html"] -- "POST /load_frida_script" --> Server
    end

    subgraph "RMS Server (rms.js)"
        Server["Express Route: /load_frida_script"] -- "rpc.exports.loadcustomfridascript" --> Agent
        Templates["Template Strings (template_hook_lab_Android/iOS)"] -.-> Server
    end
    
    subgraph "Mobile Device (Frida Agent)"
        Agent["RMS_core.js"] -- "Java.perform / Interceptor.attach" --> Target["Target Method"]
        Target -- "send([Hook_Stack])" --> Socket["Socket.io"]
    end

    Socket -- "Namespace: /console" --> Console["Console Output UI"]
```
Sources: [rms.js:1093-1110](), [rms.js:203-233](), [agent/RMS_core.js:42-47]()

## 2. Hook Lab (/hook_lab)

The Hook Lab is the primary interface for targeted method manipulation. It allows users to select a specific class, view its methods, and generate a customizable Frida script.

### Workflow:
1. **Class Selection**: Users select a class from the loaded classes list.
2. **Method Discovery**: The server calls `rpc.exports.loadmethods` [agent/RMS_core.js:36-41]().
3. **Template Generation**: RMS generates a platform-specific template using `generate_hook_template_Android` or `generate_hook_template_iOS` [agent/RMS_core.js:54-59]().
4. **Execution**: The script is injected into the target process via `loadcustomfridascript` [agent/RMS_core.js:42-47]().

Sources: [views/templates/hook_lab.html:102-139](), [rms.js:905-930]()

## 3. Platform-Specific Hook Templates

RMS maintains hardcoded templates in `rms.js` that are dynamically populated with class names, method names, and overloads.

### 3.1 Android (Java) Hooking
Android hooks utilize `Java.use()` to override the `.implementation` of a method.

| Component | Implementation | Source |
|-----------|----------------|--------|
| **Entry Point** | `Java.perform(function() { ... })` | [rms.js:204-204]() |
| **Class Access** | `var hookclass = Java.use("{className}");` | [rms.js:208-208]() |
| **Overload** | `hookclass.{classMethod}.{overload}implementation` | [rms.js:211-211]() |
| **Original Call** | `var ret = this.{classMethod}({args});` | [rms.js:213-213]() |
| **Caller Info** | `Java.use('java.lang.Exception').$new().getStackTrace()` | [rms.js:219-219]() |

### 3.2 iOS (Objective-C) Hooking
iOS hooks use `Interceptor.attach` on the implementation pointer of an Objective-C method.

| Component | Implementation | Source |
|-----------|----------------|--------|
| **Method Lookup** | `eval('ObjC.classes["' + classname + '"]["' + classmethod + '"]')` | [rms.js:169-169]() |
| **Interception** | `Interceptor.attach(hook.implementation, { ... })` | [rms.js:171-171]() |
| **Argument Log** | `new ObjC.Object(args[2 + i]).toString()` | [rms.js:183-183]() |
| **Return Value** | `onLeave: function (retval) { ... }` | [rms.js:191-191]() |

Sources: [rms.js:138-162](), [rms.js:164-201]()

## 4. Hook Hack (Massive Hook)

The "Hook Hack" feature allows for the mass-instrumentation of all methods within selected classes.

- **Logic**: It iterates through `loaded_classes` and `loaded_methods` to build a single massive Frida script [rms.js:758-795]().
- **Telemetry**: Every call sends a message prefixed with `[Call_Stack]` or `[Hook_Stack]` [rms.js:146-150]().
- **Call Stack Correlation**: If the "Include StackTrace" option is selected, the server replaces the `{{stacktrace}}` placeholder with platform-specific backtracing code [rms.js:768-777]().

```mermaid
flowchart LR
    A["User selects Classes"] --> B["Server iterates loaded_methods"]
    B --> C["Template: template_massive_hook_Android/iOS"]
    C --> D["Placeholder Replacement: {className}, {classMethod}, etc."]
    D --> E["Final Script Injection"]
```
Sources: [rms.js:138-162](), [rms.js:758-795]()

## 5. Argument and Return Value Handling

RMS handles the complexity of method signatures and overloads automatically during the parsing phase in the agent.

### Android Overload Handling
The agent's `load_methods_Android` function parses method signatures to generate the correct `.overload(...)` string required by Frida for Java methods.
- It converts array notation (e.g., `byte[]`) to Smali notation (e.g., `[B`) [agent/RMS_core.js:215-225]().
- It generates the argument list for the implementation function (e.g., `arg0, arg1`) [agent/RMS_core.js:235-240]().

### iOS Argument Access
Since Objective-C methods pass `self` and `_cmd` as the first two arguments, RMS starts indexing custom arguments from `args[2]` [rms.js:183-183]().

Sources: [agent/RMS_core.js:164-245](), [rms.js:178-188]()

## 6. Call Stack Correlation

To provide context on how a method was reached, RMS integrates stack trace capture into its hooks.

- **Android Implementation**: Uses `android.util.Log.getStackTraceString` or `java.lang.Exception` to generate a trace [rms.js:219-224]().
- **iOS Implementation**: Uses `Thread.backtrace` with `Backtracer.ACCURATE` to resolve symbols [rms.js:255-257]().
- **Correlation**: The `call_count` variable in `rms.js` is incremented on every call to correlate log entries across different console views [rms.js:59-60]().

Sources: [rms.js:59-60](), [rms.js:219-224](), [rms.js:255-257]()

---

# Page: Heap Search

# Heap Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_4_Heap_Search.gif](DEMO/Android/DEMO_4_Heap_Search.gif)
- [DEMO/iOS/DEMO_4_Heap_Search.gif](DEMO/iOS/DEMO_4_Heap_Search.gif)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [rms.js](rms.js)
- [views/templates/api_monitor.html](views/templates/api_monitor.html)
- [views/templates/console_output.html](views/templates/console_output.html)
- [views/templates/heap_search.html](views/templates/heap_search.html)

</details>



This document explains the Heap Search feature of Runtime Mobile Security (RMS), which allows you to search for and interact with objects in a mobile application's memory heap at runtime. Heap Search provides a powerful way to examine and manipulate objects that exist in memory, making it invaluable for security researchers, penetration testers, and reverse engineers.

For related functionality, see also [Method Hooking](3.2) for intercepting method calls, and [Class and Method Dumping](3.1) for enumerating available classes.

## 1. Overview of Heap Search

Heap Search enables you to identify instances of specific classes that exist in the application's memory and invoke methods on those objects. This allows you to:

- Locate sensitive information stored in memory.
- Test security controls by manipulating object state.
- Examine internal application data structures.
- Call methods on live objects without modifying application code.

### Heap Search Architecture

The process begins in the web interface where a user selects a class and method. The server then generates a platform-specific script using pre-defined templates and injects it into the target process via the Frida agent.

```mermaid
flowchart TD
    subgraph "Web Interface (views/templates/heap_search.html)"
        UserInput["User selects class/method"]
        Results["CodeMirror Console Display"]
    end
    
    subgraph "RMS Server (rms.js)"
        Route["/heap_search Route"]
        TemplateGen["heapsearchtemplate RPC"]
        ScriptProcessor["eval_script_and_redirect"]
    end
    
    subgraph "FRIDA Agent (RMS_core.js)"
        JavaJSBridge["Java.choose (Android)"]
        ObjCJSBridge["ObjC.choose (iOS)"]
        HeapSearcher["heap_search_template_Android/iOS"]
    end
    
    subgraph "Mobile Application"
        AppHeap["Application Heap"]
        Objects["Live Instances"]
    end
    
    UserInput --> Route
    Route --> TemplateGen
    TemplateGen --> |"Generate Script"| ScriptProcessor
    ScriptProcessor --> |"Inject via rpc.exports"| HeapSearcher
    HeapSearcher --> |"Scan Memory"| AppHeap
    AppHeap --> |"Find Instances"| Objects
    Objects --> |"Invoke Method"| HeapSearcher
    HeapSearcher --> |"send([Heap_Search])"| Results
```

Sources: [rms.js:265-311](), [rms.js:314-354](), [views/templates/heap_search.html:107-133](), [agent/RMS_core.js:60-65]()

## 2. Technical Implementation

RMS implements Heap Search functionality differently for Android and iOS, using platform-specific FRIDA APIs via the `rpc.exports` interface.

### 2.1 Android Implementation

For Android, RMS utilizes `Java.choose(className, callbacks)`. This Frida API scans the Java heap for live instances of the specified class. For every instance found, the `onMatch` callback is triggered, allowing RMS to execute the requested method on that specific object instance.

```mermaid
sequenceDiagram
    participant UI as "heap_search.html"
    participant RMS as "rms.js"
    participant Agent as "RMS_core.js"
    participant Java as "Frida Java Bridge"
    participant Heap as "Android JVM Heap"
    
    UI->>RMS: POST /eval_script_and_redirect
    RMS->>Agent: loadcustomfridascript(script)
    Agent->>Java: Java.perform()
    Java->>Heap: Java.choose(targetClass)
    loop For each Instance
        Heap-->>Java: onMatch(instance)
        Java->>Java: instance.targetMethod(args)
        Java-->>Agent: return value
        Agent-->>RMS: send("[Heap_Search] ...")
    end
    RMS-->>UI: Socket.io emit('heap_search')
```

The template `template_heap_search_Android` in `rms.js` wraps this logic, ensuring that any exceptions during method invocation are caught and reported to the console so the search can continue for other instances.

Sources: [rms.js:265-311](), [agent/RMS_core.js:61-62](), [agent/RMS_core.js:287-315]()

### 2.2 iOS Implementation

For iOS, the agent uses `ObjC.choose(ObjC.classes[className], callbacks)`. This scans the Objective-C runtime heap for allocated instances.

```mermaid
sequenceDiagram
    participant UI as "heap_search.html"
    participant RMS as "rms.js"
    participant Agent as "RMS_core.js"
    participant ObjC as "Frida ObjC Bridge"
    participant Heap as "iOS Native Heap"
    
    UI->>RMS: POST /eval_script_and_redirect
    RMS->>Agent: loadcustomfridascript(script)
    Agent->>ObjC: ObjC.choose(className)
    loop For each Instance
        Heap-->>ObjC: onMatch(instance)
        ObjC->>ObjC: instance[methodName]()
        ObjC-->>Agent: return value
        Agent-->>RMS: send("[Heap_Search] ...")
    end
    RMS-->>UI: Socket.io emit('heap_search')
```

The iOS template `template_heap_search_iOS` performs similar formatting to the Android version, identifying instances and reporting the output of the called method.

Sources: [rms.js:314-354](), [agent/RMS_core.js:63-64](), [agent/RMS_core.js:517-542]()

## 3. Using the Heap Search Interface

The Heap Search interface provides a way to select classes and methods, customize scripts, and view results in real-time.

### 3.1 Selecting Classes and Methods

Users interact with the `ModalFilterView` to choose a target. The interface provides several filtering buttons to narrow down the `loaded_classes` and `loaded_methods` arrays:
- **Executed ✅**: Shows methods that have already been hooked and triggered.
- **Native**: Filters for methods implemented in native code.
- **Boolean**: Filters for methods that return boolean values.

Sources: [views/templates/heap_search.html:23-100](), [rms.js:1025-1040]()

### 3.2 Running the Search

1. **Selection**: User selects a class from the table [views/templates/heap_search.html:81-83]().
2. **Template Generation**: The server populates the `hooktable` textarea with the generated Frida script [views/templates/heap_search.html:130-131]().
3. **Execution**: User clicks "Run Heap Search", which triggers the `/eval_script_and_redirect` route [views/templates/heap_search.html:107-119]().
4. **Monitoring**: The `heap_search_console` textarea updates in real-time via a Socket.io connection listening for the `heap_search` event [views/templates/heap_search.html:184-189]().

Sources: [views/templates/heap_search.html:107-133](), [rms.js:630-645]()

## 4. Heap Search Output Format

The output is tagged with `[Heap_Search]` so the server can route the message to the correct UI component.

**Success Pattern:**
```text
[Heap_Search]
[*] Heap Search - START
Instance Found: <instance_handle>
Calling method: 
   Class: {className}
   Method: {classMethod}
-->Output: {returnValue}
[*] Heap Search - END
```

**Failure Pattern:**
```text
[Heap_Search]
[*] Heap Search - START
Instance NOT Found or Exception while calling the method
   Class: {className}
   Method: {classMethod}
-->Exception: {error_message}
[*] Heap Search - END
```

Sources: [rms.js:280-304](), [rms.js:327-349]()

## 5. Troubleshooting

| Issue | Potential Cause | Reference |
| :--- | :--- | :--- |
| **No instances found** | The class hasn't been instantiated yet by the app. | [rms.js:296]() |
| **Script Error** | Incorrect method arguments or signature in the template. | [rms.js:288]() |
| **App Crash** | Calling a method on a sensitive object at the wrong state. | [rms.js:300]() |
| **Socket Timeout** | Frida script taking too long to scan a massive heap. | [rms.js:116-122]() |

Sources: [rms.js:294-306](), [rms.js:339-351]()

---

# Page: API Monitoring

# API Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_10_API_Monitor.png](DEMO/Android/DEMO_10_API_Monitor.png)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [config/api_monitor.json](config/api_monitor.json)
- [rms.js](rms.js)

</details>



API Monitoring is a core feature of RMS (Runtime Mobile Security) that allows users to observe and log API calls made by mobile applications during runtime. This functionality is essential for understanding application behavior, identifying sensitive data handling, detecting security vulnerabilities, and performing dynamic analysis of mobile applications without needing to modify their source code.

## Purpose and Architecture

API Monitoring intercepts calls to predefined system APIs and logs relevant information such as method parameters, return values, and stack traces. This helps researchers and security professionals understand how an application interacts with the underlying system.

### System Architecture Overview

```mermaid
flowchart TD
    User["User"] --> |"Selects API Categories"| WebUI["Web Interface"]
    WebUI --> |"POST /api_monitor"| RMS_JS["rms.js"]
    API_JSON["config/api_monitor.json"] --> RMS_JS
    RMS_JS --> |"rpc.exports.apimonitor()"| Agent["agent/compiled_RMS_core.js"]
    Agent --> |"Java.use() / Interceptor.attach()"| TargetApp["Target Application"]
    TargetApp --> |"send([API_Monitor])"| RMS_JS
    RMS_JS --> |"io.emit('api_monitor')"| SocketIO["Socket.io Telemetry"]
    SocketIO --> User
```

Sources: [rms.js:602-623](), [agent/RMS_core.js:66-71](), [agent/RMS_core.js:487-529]()

## Configuration System

The API Monitoring feature relies on a configuration file `config/api_monitor.json` [rms.js:22]() that defines which APIs to monitor. This configuration is organized into 20 categories [config/api_monitor.json:1-300](), making it easier for users to select groups of related APIs.

### Configuration Structure

```mermaid
classDiagram
    class APIMonitorConfig {
        +String Category
        +String HookType
        +List hooks
    }
    
    class HookEntry {
        +String clazz
        +String method
        +Number target
    }
    
    APIMonitorConfig "1" -- "*" HookEntry : contains
```

Each category in the configuration defines:
- **Category**: The group name (e.g., "Crypto", "Device Info", "Dex Class Loader") [config/api_monitor.json:2,180,312]().
- **HookType**: Either `Java` for Dalvik/ART methods or `Native` for exported functions [config/api_monitor.json:3,517]().
- **hooks**: A list of objects specifying the `clazz` (class name or library) and `method` (function name) [config/api_monitor.json:4-7]().

Sources: [rms.js:22](), [rms.js:423](), [rms.js:609-612](), [config/api_monitor.json:1-300]()

## Monitoring Process Flow

The API monitoring process follows a specific sequence from user selection to data display:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as /api_monitor Route
    participant RMS as rms.js
    participant Agent as RMS_core.js (Frida)
    
    User->>WebUI: Select Categories (checkboxes)
    WebUI->>RMS: POST request with categories
    RMS->>RMS: Filter config/api_monitor.json
    RMS->>Agent: api.apimonitor(selected_hooks)
    Agent->>Agent: api_monitor_Android(hooks)
    Note over Agent: Dynamic Hooking logic
    Agent-->>RMS: send("[API_Monitor] Data")
    RMS-->>User: Socket.io Stream
```

Sources: [rms.js:602-623](), [agent/RMS_core.js:487-529]()

## Platform-Specific Implementation

RMS implements API monitoring primarily for Android. The iOS implementation is currently a placeholder [agent/RMS_core.js:907-910]().

### Android Implementation

The system supports two types of hooks for Android:

1. **Java Dynamic Hooks**: Intercept calls to Java methods.
2. **Native Hooks**: Intercept calls to native functions in `libc.so`.

```mermaid
flowchart TD
    Start["api_monitor_Android(api_to_monitor)"] --> Loop["For Each Category"]
    Loop --> TypeCheck{"HookType?"}
    
    TypeCheck -->|"Java"| JavaHook["javadynamichook(clazz, method)"]
    TypeCheck -->|"Native"| NativeHook["nativedynamichook(clazz, method)"]
    
    JavaHook --> JUse["Java.use(clazz)"]
    JUse --> JImpl["Replace .implementation"]
    JImpl --> JLog["send('[API_Monitor]...')"]
    
    NativeHook --> NFind["Module.findExportByName('libc.so', method)"]
    NFind --> NAttach["Interceptor.attach()"]
    NAttach --> NLog["send('[API_Monitor]...')"]
```

#### Java API Monitoring
The function `javadynamichook(clazz, method)` [agent/RMS_core.js:548-595]() uses Frida's `Java.use()` to access the target class. It iterates through all `overloads` of the target method [agent/RMS_core.js:555]() and wraps them. The wrapper:
- Captures input arguments using `eval(args)` [agent/RMS_core.js:578]().
- Executes the original method via `this[method].apply(this, arguments)` [agent/RMS_core.js:573]().
- Captures the return value.
- Identifies the caller using a dummy Exception stack trace: `Java.use('java.lang.Exception').$new().getStackTrace()[1]` [agent/RMS_core.js:580]().

#### Native API Monitoring
The function `nativedynamichook(clazz, method)` [agent/RMS_core.js:531-546]() focuses on `libc.so` functions like `open`, `read`, and `write`. It uses `Interceptor.attach()` on exports found via `Module.findExportByName` [agent/RMS_core.js:532](). To reduce noise, it filters for paths containing the `target_package` or common sensitive directories like `/data/data/` [agent/RMS_core.js:535-536]().

Sources: [agent/RMS_core.js:531-595]()

## Telemetry and Display

Data captured by the Frida agent is sent back to the Node.js server using the `send()` function with an `[API_Monitor]` prefix [agent/RMS_core.js:541,586]().

In `rms.js`, the message handler identifies this prefix and:
1. Appends the data to the `api_monitor_console_output` global variable [rms.js:1066]().
2. Emits the data to the web frontend via `io.emit('api_monitor', ...)` [rms.js:1067]().

The web interface displays this in the "API Monitor" console, which can be accessed via the `/api_monitor` route [rms.js:591-600]().

Sources: [rms.js:1064-1068](), [agent/RMS_core.js:531-595]()

## Using API Monitoring

To use the API Monitoring feature:
1. Navigate to the **API Monitor** tab in the sidebar.
2. Select the desired categories (e.g., "Crypto", "Device Data", "IPC") from the list of 20 available categories.
3. Click **Monitor APIs**. RMS will dynamically inject the hooks into the running process.
4. View the real-time telemetry in the console.

### API Categories (Examples)
| Category | Hook Type | Target Examples |
| :--- | :--- | :--- |
| **Crypto** | Java | `javax.crypto.Cipher`, `getInstance`, `init` |
| **Device Info** | Java | `TelephonyManager.getDeviceId`, `WifiInfo.getMacAddress` |
| **File System** | Native | `open`, `read`, `write` (libc.so) |
| **Dex Class Loader**| Java | `dalvik.system.DexFile.loadDex` |
| **Network** | Java | `java.net.URL.openConnection` |

Sources: [config/api_monitor.json:1-300](), [rms.js:602-623]()

## Limitations

- **Platform**: Currently fully implemented for Android only [agent/RMS_core.js:907]().
- **Performance**: Hooking a high volume of frequently called methods (like `libc.so` read/write) can significantly slow down the target application.
- **Scope**: Monitoring is limited to the APIs defined in `api_monitor.json`, though this file can be manually extended by the user.

Sources: [agent/RMS_core.js:531-546](), [agent/RMS_core.js:907-910]()

---

# Page: File Manager

# File Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_11_File_Manager.png](DEMO/Android/DEMO_11_File_Manager.png)
- [DEMO/iOS/DEMO_11_File_Manager.gif](DEMO/iOS/DEMO_11_File_Manager.gif)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [rms.js](rms.js)
- [views/templates/file_manager.html](views/templates/file_manager.html)

</details>



The File Manager is a specialized module in Runtime Mobile Security (RMS) designed to provide researchers with a graphical interface for exploring the application's sandbox and internal filesystem on both Android and iOS devices.

## Overview and Implementation

The File Manager operates via the `/file_manager` route in the Node.js server. It leverages Frida's RPC mechanism to bridge the web interface with the mobile device's filesystem. 

### Data Flow Architecture

The following diagram illustrates the interaction between the Express.js backend and the Frida agent exports.

```mermaid
sequenceDiagram
    participant UI as "views/templates/file_manager.html"
    participant SRV as "rms.js (/file_manager)"
    participant AGENT as "agent/RMS_core.js"
    participant OS as "Mobile OS Filesystem"

    UI->>SRV: GET /file_manager?path=/data/...
    SRV->>AGENT: rpc.exports.getappenvinfo()
    AGENT-->>SRV: Return JSON {filesDirectory, cacheDirectory, ...}
    SRV->>AGENT: rpc.exports.listfilesatpath(path)
    AGENT->>OS: List Directory Contents
    OS-->>AGENT: File Stats (size, isDir, mtime)
    AGENT-->>SRV: Array of file objects
    SRV->>UI: Render Nunjucks template with file list
```
Sources: [rms.js:32-43](), [agent/RMS_core.js:18-84](), [views/templates/file_manager.html:25-83]()

## Core RPC Functions

The File Manager relies on two primary functions exported by the Frida agent to discover paths and retrieve directory listings.

### Path Discovery: `getappenvinfo`
This function identifies the sandbox boundaries of the target application.
- **Android**: Uses `Context` methods like `getFilesDir()`, `getCacheDir()`, and `getExternalCacheDir()` [agent/RMS_core.js:73-74]().
- **iOS**: Uses `NSFileManager` and `NSBundle` to resolve the `mainDirectory`, `BundlePath`, and `LibraryDirectory` [agent/RMS_core.js:76]().

### Directory Listing: `listfilesatpath(path)`
This function enumerates files at a specific absolute path.
- **Implementation**: It wraps platform-specific logic (`list_files_at_path_Android` and `list_files_at_path_iOS`) to return metadata including `size`, `lastModified`, and `isDirectory` [agent/RMS_core.js:78-83]().

Sources: [agent/RMS_core.js:11-12](), [agent/RMS_core.js:72-83](), [views/templates/file_manager.html:28-81]()

## Path Resolution Table

The UI dynamically renders links to standard application directories based on the detected `mobile_OS`.

| Directory Type | Android Path Source | iOS Path Source |
| :--- | :--- | :--- |
| **Main Sandbox** | `mainDirectory` | `mainDirectory` |
| **Data/Files** | `filesDirectory` | `DocumentDirectory` |
| **Cache** | `cacheDirectory` | `CachesDirectory` |
| **Code/Bundle** | `packageCodePath` | `BundlePath` |
| **Support** | `obbDir` | `LibraryDirectory` |

Sources: [views/templates/file_manager.html:28-81](), [agent/RMS_core.js:72-83]()

## File Download Capability (BETA)

RMS includes a `BETA` mode that enables direct file downloads using the `frida-fs` library. This is implemented in a separate agent file, `agent/RMS_core_BETA.js`.

### Technical Detail: `frida-fs` Integration
In the BETA version, the agent imports `frida-fs` to read file buffers directly from the device memory and stream them back to the server.

```mermaid
flowchart LR
    subgraph "RMS_core_BETA.js"
        Export["rpc.exports.downloadfileatpath(path)"]
        FS["const fs = require('frida-fs')"]
        AndroidImpl["download_file_at_path_Android(path)"]
        iOSImpl["download_file_at_path_iOS(path)"]
    end

    Export --> AndroidImpl
    Export --> iOSImpl
    AndroidImpl -.-> FS
    iOSImpl -.-> FS
    FS -- "Read Buffer" --> Device["Device Storage"]
```

When `BETA` is set to `true` in `rms.js` [rms.js:12](), the UI reveals a "Download" button in the file table [views/templates/file_manager.html:175-187]().

Sources: [agent/RMS_core_BETA.js:25-29](), [agent/RMS_core_BETA.js:89-94](), [rms.js:12]()

## Manual Extraction Helpers

For non-BETA users, the File Manager provides utility functions to generate terminal commands for manual file retrieval.

- **Android (ADB)**: The UI generates `adb pull` commands for the selected file [views/templates/file_manager.html:161-170]().
- **iOS (SCP/Path)**: The UI displays the absolute path for use with `scp` or `sftp` [views/templates/file_manager.html:98]().

### JavaScript UI Helpers
The template includes embedded scripts to facilitate these actions:
- `show_adb_command(path, file, os)`: Displays the command in an alert or modal [views/templates/file_manager.html:162]().
- `copy_adb_command(path, file, os)`: Copies the string to the system clipboard [views/templates/file_manager.html:167]().

Sources: [views/templates/file_manager.html:159-174](), [views/templates/file_manager.html:206-236]()

## Security and Permissions

File access is governed by the permissions of the `frida-server` running on the device.
1. **Sandbox Restrictions**: On non-rooted/non-jailbroken devices, the File Manager is restricted to the application's own sandbox.
2. **Root/Jailbreak**: If `frida-server` runs as root, the File Manager can traverse system directories outside the app container.
3. **Hidden Files**: The agent detects hidden files (e.g., `.dotfiles`) and flags them in the UI with a ❗️ symbol [views/templates/file_manager.html:147-151]().

Sources: [agent/RMS_core.js:78-83](), [views/templates/file_manager.html:146-152]()

---

# Page: Console Output

# Console Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rms.js](rms.js)

</details>



The Console Output feature in Runtime Mobile Security (RMS) serves as the central telemetry hub, providing real-time visibility into the internal operations of a target mobile application. It aggregates data from method hooks, heap searches, API monitoring, and custom script execution into a unified interface.

## 3.6.1 Overview

The Console Output system is designed to handle high-frequency data streams from the Frida agent. It categorizes incoming telemetry to help researchers distinguish between raw method execution flow, detailed parameter inspection, and general script logs.

```mermaid
flowchart TD
    subgraph "Target Mobile App (Frida Agent)"
        A1["template_massive_hook_Android"]
        A2["template_massive_hook_iOS"]
        A3["heapsearchtemplate"]
        A4["api_monitor.json hooks"]
        A5["Custom Scripts"]
    end
    
    subgraph "RMS Server (rms.js)"
        M1["script.on('message', onMessage)"]
        
        subgraph "Telemetry Storage"
            V1["calls_console_output"]
            V2["hooks_console_output"]
            V3["heap_console_output"]
            V4["api_monitor_console_output"]
            V5["global_console_output"]
        end
        
        S1["Socket.io Namespace: /console"]
    end
    
    subgraph "Web Interface"
        W1["/console_output Route"]
        W2["Real-time UI Updates"]
    end
    
    A1 & A2 & A3 & A4 & A5 -- "send({type: 'send', payload: '...'})" --> M1
    M1 -- "Regex Match [Call_Stack]" --> V1
    M1 -- "Regex Match [Hook_Stack]" --> V2
    M1 -- "Regex Match [Heap_Search]" --> V3
    M1 -- "Regex Match [API_Monitor]" --> V4
    M1 -- "Default / No Match" --> V5
    
    V1 & V2 & V3 & V4 & V5 -- "io.emit('update')" --> S1
    S1 -- "WebSocket Push" --> W2
    W1 -- "HTTP GET (Initial Load)" --> V1 & V2 & V3 & V4 & V5
```

Sources: [rms.js:51-56](), [rms.js:1244-1255](), [rms.js:134-162](), [rms.js:164-201]()

## 3.6.2 Log Categories and Correlation

RMS uses specific string prefixes (tags) in the `send()` calls within the Frida agent to route data to the correct buffer.

| Category Tag | Variable in `rms.js` | Purpose |
|:---|:---|:---|
| `[Call_Stack]` | `calls_console_output` | Lightweight log of method execution. Used to track "what" was called. [rms.js:51]() |
| `[Hook_Stack]` | `hooks_console_output` | Detailed log including Input (Arguments), Output (Return Value), and Caller. [rms.js:52]() |
| `[Heap_Search]`| `heap_console_output` | Results from `Java.choose` or `ObjC.choose` operations. [rms.js:53]() |
| `[API_Monitor]`| `api_monitor_console_output` | Telemetry from predefined security-sensitive APIs. [rms.js:55]() |
| N/A (Default) | `global_console_output` | Catch-all for `console.log` or `send()` without tags. [rms.js:54]() |

### The Call Count Mechanism
To correlate execution frequency, RMS implements a tracking mechanism in `rms.js`:
- `call_count`: A global integer incremented every time a `[Call_Stack]` message is received [rms.js:59]().
- `call_count_stack`: An object mapping `methodSignature` to the number of times it has been invoked [rms.js:60]().
- `methods_hooked_and_executed`: An array that tracks unique methods that have successfully fired their hooks [rms.js:61]().

Sources: [rms.js:51-61](), [rms.js:1245-1255]()

## 3.6.3 Implementation and Data Flow

The data flow starts in the Frida agent templates and ends in the browser via Socket.io.

### 1. Agent-Side Generation
Templates for Android and iOS wrap method implementations to send two distinct messages:
- **Immediate Notification**: A `[Call_Stack]` message is sent immediately upon entering the method [rms.js:146]().
- **Post-Execution Telemetry**: After the original method returns, a `[Hook_Stack]` message is sent containing the `ret` value and `eval(args)` [rms.js:157]().

### 2. Server-Side Routing (`onMessage`)
The `onMessage` function in `rms.js` acts as the dispatcher. It parses the incoming payload string:
- It increments the `call_count` for every message containing `[Call_Stack]` [rms.js:1245]().
- It uses `indexOf` checks to append the message to the corresponding global string variable (e.g., `calls_console_output += message`) [rms.js:1246-1255]().

### 3. Frontend Delivery
The `/console_output` route renders the `console_output.html` template, passing the current state of all console variables [rms.js:1230-1240](). For real-time updates, the server utilizes `socket.io` to emit events whenever new data arrives [rms.js:70-73]().

Sources: [rms.js:138-162](), [rms.js:1244-1258](), [rms.js:1230-1240]()

## 3.6.4 Log Management: Saving and Resetting

RMS provides persistence and cleanup utilities for the console buffers.

### Saving Logs
The `/save_console_logs` route performs the following:
1. Generates a timestamp using `node-datetime` [rms.js:1265]().
2. Creates a directory at `./console_logs` if it doesn't exist [rms.js:1268]().
3. Writes five separate `.txt` files (one for each category) using `fs.writeFileSync` [rms.js:1274-1314]().
4. Filenames follow the convention: `LOG_{PACKAGE}_{CATEGORY}_{TIMESTAMP}.txt`.

### Resetting Logs
The `/reset_console_logs` route clears the server-side state:
- All console output strings are reset to empty strings (`""`) [rms.js:1328-1333]().
- `call_count` is reset to `0` [rms.js:1335]().
- `call_count_stack` and `methods_hooked_and_executed` are cleared [rms.js:1336-1337]().

```mermaid
flowchart LR
    subgraph "Log Persistence"
        R1["Route: /save_console_logs"]
        D1["Directory: ./console_logs"]
        F1["fs.writeFileSync()"]
    end
    
    subgraph "State Reset"
        R2["Route: /reset_console_logs"]
        V1["Global Vars = ''"]
        C1["call_count = 0"]
    end
    
    R1 --> D1 --> F1
    R2 --> V1 & C1
```

Sources: [rms.js:1263-1319](), [rms.js:1326-1341](), [rms.js:24]()

## 3.6.5 Interpretation of Data

### Hook Stack Format (Android Example)
The output for an Android hook typically includes:
- **Class/Method**: The target identity [rms.js:151-152]().
- **Called by**: The immediate caller obtained via `java.lang.Exception().getStackTrace()` [rms.js:153]().
- **Input**: The string representation of arguments [rms.js:154]().
- **Output**: The return value of the method [rms.js:155]().
- **StackTrace**: (Optional) The full execution path if the `{stacktrace}` placeholder was active [rms.js:156]().

### API Monitor Format
Messages tagged with `[API_Monitor]` are generated by the logic in `agent/RMS_core.js`. They highlight security-relevant actions like file I/O, crypto operations, or network requests, allowing the researcher to see high-level app behavior without manual hooking.

Sources: [rms.js:150-157](), [rms.js:588](), [rms.js:1253]()

---

# Page: Custom Scripts

# Custom Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_7_Custom_Script.gif](DEMO/Android/DEMO_7_Custom_Script.gif)
- [DEMO/iOS/DEMO_7_Custom_Script.gif](DEMO/iOS/DEMO_7_Custom_Script.gif)
- [rms.js](rms.js)
- [views/templates/load_frida_script.html](views/templates/load_frida_script.html)

</details>



Custom Scripts is a core feature in Runtime Mobile Security (RMS) that allows users to dynamically inject and execute custom Frida scripts on target applications. This system enables security researchers to extend RMS's built-in capabilities with specialized analysis tools, such as advanced SSL pinning bypasses, root detection evasion, and memory dumpers.

This page provides a high-level overview of the custom script infrastructure. For detailed documentation on platform-specific scripts, see [Android Custom Scripts](#4.1) and [iOS Custom Scripts](#4.2). To learn how to develop your own extensions, see [Creating Custom Scripts](#4.3).

## System Architecture

The Custom Scripts system bridges the Node.js backend with the Frida instrumentation engine. Scripts are stored locally and loaded into the web interface for editing and execution.

### Logic Flow: Web to Device
The following diagram illustrates how a script moves from the local file system to the target process.

```mermaid
graph LR
    subgraph "RMS Server (Node.js)"
        FS["custom_scripts/ directory"] -- "fs.readdirSync" --> Route["/load_frida_script (GET)"]
        Route -- "Render" --> UI["load_frida_script.html"]
        UI -- "POST script content" --> Exec["/load_frida_script (POST)"]
    end

    subgraph "Mobile Device"
        Exec -- "api.loadcustomfridascript" --> Agent["compiled_RMS_core.js"]
        Agent -- "Frida.evaluate" --> Target["Target App Process"]
    end

    style FS stroke-dasharray: 5 5
    style Target stroke-width:4px
```
**Custom Script Injection Pipeline**

Sources: [rms.js:23-23](), [rms.js:1010-1035](), [views/templates/load_frida_script.html:29-56]()

## Directory Structure and Discovery

RMS automatically discovers scripts placed in the `custom_scripts/` directory. This path is defined globally in the server as `CUSTOM_SCRIPTS_PATH`.

*   **Path:** `custom_scripts/` [rms.js:23-23]()
*   **Discovery:** The server reads this directory to populate the sidebar in the "Load Script" view [rms.js:1014-1020]().
*   **Format:** Scripts must be standard JavaScript (`.js`) files [views/templates/load_frida_script.html:54-54]().

### Code Entity Mapping
This diagram maps the natural language concepts to the specific code variables and routes used in the implementation.

```mermaid
classDiagram
    class RMSServer {
        +CUSTOM_SCRIPTS_PATH
        +load_frida_script(req, res)
    }
    class WebUI {
        +textarea#hooktable
        +form[action='/load_frida_script']
    }
    class FridaRPC {
        +loadcustomfridascript(script)
    }

    RMSServer --|> WebUI : Renders list of .js files
    WebUI --|> RMSServer : Submits script via POST
    RMSServer --|> FridaRPC : Calls RPC export
```
**Mapping UI Components to Server Logic**

Sources: [rms.js:23-23](), [rms.js:1010-1035](), [views/templates/load_frida_script.html:30-32]()

## Loading and Execution

The primary interface for managing these scripts is the `/load_frida_script` route.

1.  **Selection:** Users select a script from the `custom_scripts` folder displayed in the web UI [views/templates/load_frida_script.html:46-51]().
2.  **Editing:** The script content is loaded into a CodeMirror editor (identified as `#hooktable`) for on-the-fly modifications [views/templates/load_frida_script.html:74-79]().
3.  **Deployment:** Clicking "Run Custom Frida Script" triggers a POST request to the server [views/templates/load_frida_script.html:32-32]().
4.  **Execution:** The server invokes the `loadcustomfridascript` RPC method on the Frida agent to inject the code into the target application's memory [rms.js:1052-1052]().

## Script Capabilities by Platform

RMS categorizes custom scripts into Android and iOS directories to handle platform-specific APIs (Java vs. ObjC).

### Android Capabilities
Android scripts typically leverage the `Java` object to interact with the ART runtime. Key capabilities include:
*   **Bypasses:** SSL Pinning (OkHttp, TrustManager), Root Detection, and Debugger Detection.
*   **Extraction:** DEX dumping, memory unpacking, and KeyStore credential interception.
*   **Analysis:** Native library export enumeration and JNI hooking.
*   For details, see [Android Custom Scripts](#4.1).

### iOS Capabilities
iOS scripts utilize the `ObjC` and `Interceptor` APIs. Key capabilities include:
*   **Privacy:** Bypassing Jailbreak detection, Touch ID, and Keychain access constraints.
*   **Data Mining:** Dumping `NSUserDefaults`, cookies, and the UI hierarchy.
*   **Traffic:** SSL Pinning bypasses for `libboringssl`.
*   For details, see [iOS Custom Scripts](#4.2).

## Extension Points

The system is designed to be extensible. Developers can create new scripts using the following patterns:
*   **Templates:** Using placeholders like `{className}` and `{classMethod}` which the RMS engine can dynamically populate [rms.js:140-141]().
*   **Messaging:** Using the `send()` function to pipe data back to the RMS Global Console [rms.js:157-157]().
*   **RPC Exports:** Adding new functions to the `rpc.exports` block in the agent to create permanent new features.
*   For details, see [Creating Custom Scripts](#4.3).

Sources: [rms.js:138-162](), [rms.js:1010-1060](), [views/templates/load_frida_script.html:1-95]()

---

# Page: Android Custom Scripts

# Android Custom Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/Android/DEMO_8_FS_monitor.png](DEMO/Android/DEMO_8_FS_monitor.png)
- [DEMO/Android/DEMO_9_Stetho.gif](DEMO/Android/DEMO_9_Stetho.gif)
- [custom_scripts/Android/debugger_conneted_bypass.js](custom_scripts/Android/debugger_conneted_bypass.js)
- [custom_scripts/Android/dex_classes_enumeration.js](custom_scripts/Android/dex_classes_enumeration.js)
- [custom_scripts/Android/dex_dump_unpacker.js](custom_scripts/Android/dex_dump_unpacker.js)
- [custom_scripts/Android/emulator_detection_bypass.js](custom_scripts/Android/emulator_detection_bypass.js)
- [custom_scripts/Android/enum_all_native_lib_exports.js](custom_scripts/Android/enum_all_native_lib_exports.js)
- [custom_scripts/Android/enum_native_lib_exports.js](custom_scripts/Android/enum_native_lib_exports.js)
- [custom_scripts/Android/file_system_monitor.js](custom_scripts/Android/file_system_monitor.js)
- [custom_scripts/Android/fingerprint_bypass_1.js](custom_scripts/Android/fingerprint_bypass_1.js)
- [custom_scripts/Android/fingerprint_bypass_2.js](custom_scripts/Android/fingerprint_bypass_2.js)
- [custom_scripts/Android/flag_secure_bypass_.js](custom_scripts/Android/flag_secure_bypass_.js)
- [custom_scripts/Android/get_android_id.js](custom_scripts/Android/get_android_id.js)
- [custom_scripts/Android/get_app_env_info.js](custom_scripts/Android/get_app_env_info.js)
- [custom_scripts/Android/hook_JNI_by_address.js](custom_scripts/Android/hook_JNI_by_address.js)
- [custom_scripts/Android/intercept_crypto.js](custom_scripts/Android/intercept_crypto.js)
- [custom_scripts/Android/load_stetho.js](custom_scripts/Android/load_stetho.js)
- [custom_scripts/Android/native_hook_template.js](custom_scripts/Android/native_hook_template.js)
- [custom_scripts/Android/root_detection_bypass.js](custom_scripts/Android/root_detection_bypass.js)
- [custom_scripts/Android/ssl_pinning_multi_bypass.js](custom_scripts/Android/ssl_pinning_multi_bypass.js)
- [custom_scripts/Android/ssl_pinning_okhttp3_bypass.js](custom_scripts/Android/ssl_pinning_okhttp3_bypass.js)
- [custom_scripts/Android/ssl_pinning_uni_bypass_1.js](custom_scripts/Android/ssl_pinning_uni_bypass_1.js)
- [custom_scripts/Android/ssl_pinning_uni_bypass_2.js](custom_scripts/Android/ssl_pinning_uni_bypass_2.js)
- [custom_scripts/Android/ssl_pinning_uni_bypass_CA.js](custom_scripts/Android/ssl_pinning_uni_bypass_CA.js)
- [custom_scripts/Android/strings_compare.js](custom_scripts/Android/strings_compare.js)
- [custom_scripts/Android/system_exit_bypass.js](custom_scripts/Android/system_exit_bypass.js)
- [custom_scripts/Android/tracer_cipher.js](custom_scripts/Android/tracer_cipher.js)
- [custom_scripts/Android/tracer_keystore.js](custom_scripts/Android/tracer_keystore.js)
- [custom_scripts/Android/tracer_secretkeyfactory.js](custom_scripts/Android/tracer_secretkeyfactory.js)
- [custom_scripts/iOS/custom_keyboard_support_check.js](custom_scripts/iOS/custom_keyboard_support_check.js)

</details>



This page documents the Android custom scripts included with RMS (Runtime Mobile Security). These scripts leverage Frida to perform specialized analysis, bypass security controls, and instrument the Android runtime.

## Overview and Purpose

Android custom scripts in RMS are pre-written Frida JavaScript files that perform specific security analysis tasks. They extend the core functionality of RMS by providing ready-to-use tools for common scenarios like SSL pinning bypass, root detection removal, and cryptographic tracing.

```mermaid
flowchart TB
    subgraph "RMS UI & Server"
        WebInterface["Web Interface"]
        RMSCore["RMS Core Server"]
        LoadScriptView["/load_frida_script Route"]
    end
    
    subgraph "Custom Scripts Categories"
        Bypasses["Security Bypasses"]
        Tracers["Crypto & Logic Tracers"]
        Enumeration["System Enumeration"]
        Native["Native/JNI Hooking"]
        
        Bypasses --> SSL["SSL Pinning (OkHttp3, Uni)"]
        Bypasses --> Root["Root/Emulator Detection"]
        Tracers --> Crypto["Cipher/KeyStore Tracers"]
        Enumeration["DEX/Native Lib Enumeration"]
        Native --> JNI["JNI Hook by Address"]
    end
    
    subgraph "Android Runtime (ART)"
        JavaLayer["Java World (Dalvik/ART)"]
        NativeLayer["Native World (libc.so/libart.so)"]
    end
    
    WebInterface --> LoadScriptView
    LoadScriptView --> Bypasses & Tracers & Enumeration & Native
    RMSCore --> JavaLayer
    RMSCore --> NativeLayer
```
Sources: [custom_scripts/Android/ssl_pinning_okhttp3_bypass.js:1-6](), [custom_scripts/Android/root_detection_bypass.js:1-6](), [custom_scripts/Android/tracer_cipher.js:1-5]()

## Security Control Bypasses

### SSL Pinning Bypasses
RMS provides multiple variants to handle different implementation patterns:
*   **OkHttp3 Bypass**: Specifically targets `okhttp3.CertificatePinner`. It hooks multiple overloads of the `check` method to return `true` regardless of certificate validity [custom_scripts/Android/ssl_pinning_okhttp3_bypass.js:11-58]().
*   **Universal Bypasses**: Scripts like `ssl_pinning_uni_bypass_1.js` and `ssl_pinning_uni_bypass_CA.js` target lower-level Java networking APIs and TrustManagers to accept arbitrary certificates.
*   **Multi Bypass**: A combined script attempting several techniques simultaneously for high success rates.

### Root and Environment Detection
*   **Root Detection Bypass**: Intercepts calls to `PackageManager.getPackageInfo` to hide known root apps (e.g., SuperSU, Magisk) and hooks `java.io.File.exists` to deny the existence of binaries like `/system/xbin/su` [custom_scripts/Android/root_detection_bypass.js:9-114](). It also fakes system properties like `ro.build.selinux` [custom_scripts/Android/root_detection_bypass.js:45-50]().
*   **Emulator & Debugger Bypass**: Scripts like `emulator_detection_bypass.js` and `debugger_conneted_bypass.js` modify the return values of environment checks to make the app believe it is running on a physical, non-debugged device.
*   **System.exit() Bypass**: Prevents applications from self-terminating when security checks fail by hooking `java.lang.System.exit` and nullifying its implementation [custom_scripts/Android/system_exit_bypass.js:8-15]().

## Enumeration and Unpacking

### DEX Dump Unpacker
**File:** `dex_dump_unpacker.js`
This script defeats Java-based packers by intercepting DEX loading at the native level within the Android Runtime (ART).

| Android Version | Native Hook Point | Module |
| :--- | :--- | :--- |
| Android 4 | `dexFileParse` | `libdvm.so` / `libart.so` |
| Android 5-9 | `OpenMemory` or `OpenCommon` | `libart.so` |
| Android 10+ | `OpenCommon` | `libdexfile.so` |

The script reads the DEX size from the header (offset `0x20` for DEX, `0x1C` for ODEX) and writes the memory buffer to the application's data directory [custom_scripts/Android/dex_dump_unpacker.js:158-175]().
Sources: [custom_scripts/Android/dex_dump_unpacker.js:42-88]()

### Native Library Enumeration
*   **All Exports**: `enum_all_native_lib_exports.js` iterates through the app's `lib/` folder using `context.getApplicationContext().getFilesDir().getParent() + "/lib"` and lists every exported symbol using `Process.getModuleByName(libName).enumerateExports()` [custom_scripts/Android/enum_all_native_lib_exports.js:10-38]().
*   **Specific Lib**: `enum_native_lib_exports.js` allows targeted enumeration of a single `.so` file [custom_scripts/Android/enum_native_lib_exports.js:9-25]().

## Monitoring and Tracing

### File System Monitor
**File:** `file_system_monitor.js`
Uses `Interceptor.attach` on `libc.so` exports to track low-level file operations. It monitors:
*   `open`, `close`, `read`, `write`, `unlink`, `remove`
It explicitly filters out noise from `/dev/ashmem` and `/proc/` to focus on application data access [custom_scripts/Android/file_system_monitor.js:10-81]().

### Crypto Tracers
These scripts provide visibility into the application's cryptographic operations:
*   **Cipher Tracer**: Hooks `javax.crypto.Cipher` to log transformation strings, keys, and IVs.
*   **KeyStore Tracer**: Monitors interactions with the Android KeyStore system.
*   **SecretKeyFactory**: Intercepts key derivation processes.

## Advanced Instrumentation

### JNI Hooking
**File:** `hook_JNI_by_address.js`
Demonstrates how to hook native functions that are not exported by name. It hooks `dlopen` to detect when the target library is loaded, then calculates the absolute address using the module base and a provided offset [custom_scripts/Android/hook_JNI_by_address.js:12-32]().

### Stetho Integration
**File:** `load_stetho.js`
Dynamically loads and initializes Facebook's Stetho library into the target process. This allows developers to use Chrome DevTools to inspect SQLite databases and network traffic even if Stetho wasn't included in the original build.

## Script Metadata and Usage

The following table maps common analysis goals to specific scripts:

| Goal | Script File | Key Code Entities |
| :--- | :--- | :--- |
| **Bypass Fingerprint** | `fingerprint_bypass_1.js` | `android.hardware.fingerprint.FingerprintManager` |
| **Capture Strings** | `strings_compare.js` | `java.lang.String.equals` |
| **Bypass FLAG_SECURE** | `flag_secure_bypass_.js` | `android.view.Window.setFlags` |
| **Get Device ID** | `get_android_id.js` | `android.provider.Settings$Secure` |
| **Enumerate Classes** | `dex_classes_enumeration.js` | `dalvik.system.DexFile` |

Sources: [custom_scripts/Android/dex_classes_enumeration.js:10-18](), [custom_scripts/Android/system_exit_bypass.js:9-12](), [custom_scripts/Android/file_system_monitor.js:11-13]()

### Execution Logic Diagram

```mermaid
sequenceDiagram
    participant JS as "Custom Script (.js)"
    participant Java as "Java Runtime (ART)"
    participant Native as "Native Runtime (libc)"
    participant RMS as "RMS Console"

    Note over JS: Java.perform() wrapper
    JS->>Java: Java.use('android.app.ActivityThread')
    JS->>Native: Interceptor.attach(Module.findExportByName('libc.so', 'open'))
    
    Java-->>JS: Object Instance/Class handle
    Native-->>JS: onEnter(args) callback
    
    JS->>RMS: send(JSON.stringify(data))
    RMS-->>User: Display in Web UI
```
Sources: [custom_scripts/Android/enum_all_native_lib_exports.js:8-10](), [custom_scripts/Android/file_system_monitor.js:9-11](), [custom_scripts/Android/dex_dump_unpacker.js:26-27]()

---

# Page: iOS Custom Scripts

# iOS Custom Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO/iOS/DEMO_12_Static_Analysis.gif](DEMO/iOS/DEMO_12_Static_Analysis.gif)
- [custom_scripts/iOS/dump-NSUserDefaults.js](custom_scripts/iOS/dump-NSUserDefaults.js)
- [custom_scripts/iOS/dump_UI.js](custom_scripts/iOS/dump_UI.js)
- [custom_scripts/iOS/dump_cookies.js](custom_scripts/iOS/dump_cookies.js)
- [custom_scripts/iOS/dump_data_protection_keys.js](custom_scripts/iOS/dump_data_protection_keys.js)
- [custom_scripts/iOS/dump_decrypted_app.js](custom_scripts/iOS/dump_decrypted_app.js)
- [custom_scripts/iOS/dump_keychain.js](custom_scripts/iOS/dump_keychain.js)
- [custom_scripts/iOS/get_app_env_info.js](custom_scripts/iOS/get_app_env_info.js)
- [custom_scripts/iOS/intercept_crypto.js](custom_scripts/iOS/intercept_crypto.js)
- [custom_scripts/iOS/jailbreak_detection_bypass.js](custom_scripts/iOS/jailbreak_detection_bypass.js)
- [custom_scripts/iOS/pasteboard_monitor.js](custom_scripts/iOS/pasteboard_monitor.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_10.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_10.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_11.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_11.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js)
- [custom_scripts/iOS/static_analysis.js](custom_scripts/iOS/static_analysis.js)
- [custom_scripts/iOS/touch_ID_bypass.js](custom_scripts/iOS/touch_ID_bypass.js)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the custom scripts available in RMS (Runtime Mobile Security) specifically for iOS applications. These scripts leverage FRIDA's dynamic instrumentation capabilities to perform specialized security testing, monitoring, and analysis tasks on iOS applications at runtime.

The scripts cover a wide range of security assessments, including SSL pinning bypasses for multiple iOS versions, jailbreak detection evasion, sensitive data dumping (Keychain, Cookies, NSUserDefaults), and cryptographic interception.

## iOS Custom Scripts Architecture

The following diagram illustrates the relationship between the RMS Web Interface, the underlying Frida scripts, and the iOS system libraries they target.

```mermaid
graph TD
    subgraph "RMS Web Layer"
        UI["Web Interface"] -- "load_frida_script" --> CSM["Custom Script Manager"]
    end

    subgraph "Frida Agent Space"
        CSM -- "Injects" --> Script["iOS Custom Script"]
    end

    subgraph "iOS System Entities"
        Script -- "Intercepts" --> LibBoring["libboringssl.dylib"]
        Script -- "Dumps" --> Keychain["Security.framework (Keychain)"]
        Script -- "Hooks" --> LibSystem["libSystem.B.dylib (CommonCrypto)"]
        Script -- "Queries" --> ObjC["ObjC Runtime (NSUserDefaults/UIWindow)"]
    end

    [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js:23-28]()
    [custom_scripts/iOS/dump_keychain.js:183-185]()
    [custom_scripts/iOS/intercept_crypto.js:8-10]()
    [custom_scripts/iOS/dump-NSUserDefaults.js:11-12]()
```
Sources: [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js](), [custom_scripts/iOS/dump_keychain.js](), [custom_scripts/iOS/intercept_crypto.js](), [custom_scripts/iOS/dump-NSUserDefaults.js]()

## Detailed Script Documentation

### SSL Pinning Bypasses (iOS 10 - 13)

RMS provides version-specific scripts to bypass certificate pinning by targeting the underlying networking libraries.

| iOS Version | Target Library | Key Function Targeted |
|-------------|----------------|-----------------------|
| iOS 10 | `tls_helper_create_peer_trust` | `tls_helper_create_peer_trust` [custom_scripts/iOS/ssl_pinning_bypass_iOS_10.js:8-11]() |
| iOS 11 | `nw_tls_create_peer_trust` | `nw_tls_create_peer_trust` [custom_scripts/iOS/ssl_pinning_bypass_iOS_11.js:9-12]() |
| iOS 12 | `libboringssl.dylib` | `SSL_CTX_set_custom_verify` [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js:21-24]() |
| iOS 13 | `libboringssl.dylib` | `SSL_set_custom_verify` [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js:25-28]() |

**Implementation Logic (iOS 12/13):**
The scripts use `Interceptor.replace` to swap the legitimate verification callback with a `NativeCallback` that always returns `SSL_VERIFY_NONE` (0) [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js:39-51](). They also stub `SSL_get_psk_identity` to return a dummy string [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js:53-55]().

### Jailbreak Detection Bypass

**Purpose:** Evades common checks used by apps to detect if a device is jailbroken.

**Implementation Details:**
- **File System Checks:** Intercepts `open`, `stat`, and `stat64` calls. If the app attempts to access known jailbreak paths (e.g., `/Applications/Cydia.app`, `/bin/bash`), the script modifies the path to a non-existent one like `/QZQZ...` [custom_scripts/iOS/jailbreak_detection_bypass.js:45-99]().
- **Environment Variables:** Hooks `getenv` to return NULL if the app looks for `DYLD_INSERT_LIBRARIES` [custom_scripts/iOS/jailbreak_detection_bypass.js:105-135]().
- **Class Methods:** Hooks `NSFileManager`'s `fileExistsAtPath:` and `UIApplication`'s `canOpenURL:` to return false/negative when jailbreak-related strings or URLs (like `cydia://`) are detected [custom_scripts/iOS/jailbreak_detection_bypass.js:157-209]().

Sources: [custom_scripts/iOS/jailbreak_detection_bypass.js:8-38](), [custom_scripts/iOS/jailbreak_detection_bypass.js:45-209]()

### Sensitive Data Dumping

#### Keychain Dumping
Targets `Security.framework` and uses `SecItemCopyMatching` to query all keychain classes (`kSecClassGenericPassword`, `kSecClassInternetPassword`, etc.) [custom_scripts/iOS/dump_keychain.js:177-207](). It decodes attributes and access control flags to provide a human-readable summary of stored credentials.
Sources: [custom_scripts/iOS/dump_keychain.js:177-214]()

#### Data Protection Keys
Iterates through the application's Home directory using `NSFileManager` and `NSProcessInfo` [custom_scripts/iOS/dump_data_protection_keys.js:22-26](). For each file, it queries the `NSFileProtectionKey` attribute to determine the protection class (e.g., `NSFileProtectionComplete`) [custom_scripts/iOS/dump_data_protection_keys.js:28-33]().
Sources: [custom_scripts/iOS/dump_data_protection_keys.js:9-66]()

#### NSUserDefaults
Accesses `ObjC.classes.NSUserDefaults` and invokes `dictionaryRepresentation()` to dump all persistent key-value pairs used for app settings [custom_scripts/iOS/dump-NSUserDefaults.js:11-13]().
Sources: [custom_scripts/iOS/dump-NSUserDefaults.js:11-13]()

### Cryptographic Interception

**Purpose:** Intercepts calls to `CommonCrypto` to view plaintext data, keys, and IVs.

**Implementation Details:**
The script attaches to functions in `libSystem.B.dylib` [custom_scripts/iOS/intercept_crypto.js:8-10]():
- `CCCrypt`: Captures the `CCOperation` (Encrypt/Decrypt), `CCAlgorithm` (AES, DES, etc.), Key, IV, and Data In/Out [custom_scripts/iOS/intercept_crypto.js:10-63]().
- `CCCryptorUpdate` / `CCCryptorFinal`: Monitors multi-part cryptographic operations [custom_scripts/iOS/intercept_crypto.js:97-148]().
- `CC_SHA1_Update` / `CC_SHA1_Final`: Intercepts hashing operations to view data before it is hashed [custom_scripts/iOS/intercept_crypto.js:151-192]().

Sources: [custom_scripts/iOS/intercept_crypto.js:8-192]()

### Application Analysis Utilities

#### Decrypted App Dumping
This advanced script facilitates the dumping of the decrypted application binary from memory. It searches for the Mach-O header, identifies the `LC_ENCRYPTION_INFO` load command, and reads the decrypted segments from memory to reconstruct the binary on disk [custom_scripts/iOS/dump_decrypted_app.js:216-271]().
Sources: [custom_scripts/iOS/dump_decrypted_app.js:193-271]()

#### UI and Interaction Monitoring
- **Dump UI:** Uses `UIWindow.keyWindow().recursiveDescription()` to print the entire view hierarchy [custom_scripts/iOS/dump_UI.js:10-11]().
- **Pasteboard Monitor:** Uses `setInterval` to poll `UIPasteboard.generalPasteboard().string()` every 2 seconds, logging any changes to the system clipboard [custom_scripts/iOS/pasteboard_monitor.js:8-25]().
- **Cookie Dumping:** (Available via `dump_cookies.js`) Extracts `NSHTTPCookieStorage` data to analyze session tokens and tracking cookies.

## Script Execution Flow

The following diagram shows the data flow when a user executes a script like `intercept_crypto.js`.

```mermaid
sequenceDiagram
    participant Web as "RMS Web Interface"
    participant Agent as "Frida Agent (RMS_core.js)"
    participant Lib as "libSystem.B.dylib"
    participant App as "Target App Logic"

    Web->>Agent: Request "intercept_crypto.js"
    Agent->>Lib: Interceptor.attach("CCCrypt")
    App->>Lib: Calls CCCrypt(key, data, ...)
    Lib-->>Agent: onEnter(args)
    Agent-->>Web: send({ "Key": "...", "Data": "..." })
    Lib->>App: Returns Encrypted Data
    App-->>Web: Console logs results
```
Sources: [custom_scripts/iOS/intercept_crypto.js:10-47](), [agent/RMS_core.js:100-120]()

## Usage Summary Table

| Feature | Script File | Target |
|---------|-------------|--------|
| **Touch ID Bypass** | `touch_ID_bypass.js` | `LAContext` evaluatePolicy |
| **Static Analysis** | `static_analysis.js` | Binary Metadata |
| **Custom Keyboard Check** | `custom_keyboard_support_check.js` | `application:shouldAllowExtensionPointIdentifier:` |
| **Dumping UI** | `dump_UI.js` | `UIWindow` |
| **Pasteboard Monitor** | `pasteboard_monitor.js` | `UIPasteboard` |

Sources: [custom_scripts/iOS/dump_UI.js](), [custom_scripts/iOS/pasteboard_monitor.js](), [custom_scripts/iOS/touch_ID_bypass.js]()

---

# Page: Creating Custom Scripts

# Creating Custom Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [custom_scripts/Android/dex_classes_enumeration.js](custom_scripts/Android/dex_classes_enumeration.js)
- [custom_scripts/Android/enum_all_native_lib_exports.js](custom_scripts/Android/enum_all_native_lib_exports.js)
- [custom_scripts/Android/enum_native_lib_exports.js](custom_scripts/Android/enum_native_lib_exports.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js)
- [rms.js](rms.js)

</details>



This document provides a technical guide for developing custom scripts to extend the functionality of Runtime Mobile Security (RMS). Custom scripts allow researchers to implement specialized analysis, monitoring, and bypass capabilities beyond the built-in features.

## Script Infrastructure and Conventions

RMS identifies custom scripts based on their location within the project structure. The system automatically scans the `custom_scripts/` directory and populates the web interface based on the platform-specific subdirectories.

### Directory Convention
- **Android Scripts**: Must be placed in `custom_scripts/Android/` [rms.js:23]().
- **iOS Scripts**: Must be placed in `custom_scripts/iOS/` [rms.js:23]().

### Script Header Template
Every script should include a metadata header to ensure clarity within the RMS console and community sharing.
```javascript
/************************************************************************
 * Name: [Descriptive Name]
 * OS: [Android/iOS]
 * Author: [Your Handle]
 * Source: [URL]
 * Info: [Brief explanation of what the script hooks or bypasses]
 *************************************************************************/
```
Sources: [custom_scripts/Android/enum_native_lib_exports.js:1-6](), [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js:1-9]()

---

## Technical Interfaces

RMS interacts with custom scripts through two primary mechanisms: the RPC export `loadcustomfridascript` and the Express route `/eval_script_and_redirect`.

### Data Flow: Script Loading and Execution

The following diagram illustrates how a custom script moves from the filesystem to the target process memory.

```mermaid
sequenceDiagram
    participant Web as "Web Interface (/load_frida_script)"
    participant Server as "RMS Server (rms.js)"
    participant Agent as "FRIDA Agent (RMS_core.js)"
    participant Target as "Target Application"

    Web->>Server: POST /load_frida_script {script_name}
    Server->>Server: Read file from CUSTOM_SCRIPTS_PATH
    Server->>Agent: rpc.exports.loadcustomfridascript(content)
    Agent->>Target: Java.perform() / ObjC.available
    Target-->>Web: send() data to Socket.io Console
```
Sources: [rms.js:23](), [agent/RMS_core.js:42-47](), [rms.js:116-122]()

### The loadcustomfridascript Interface
The core agent exports a specific function to handle the injection of custom logic. This function acts as a dispatcher based on the detected Mobile OS.

- **Definition**: [agent/RMS_core.js:42-47]()
- **Android implementation**: Calls `load_frida_custom_script_Android(frida_script)` which typically wraps the script in a `Java.perform()` block.
- **iOS implementation**: Calls `load_frida_custom_script_iOS(frida_script)` which checks for `ObjC.available`.

---

## Template Placeholder System

When using the **Hook Lab** to generate scripts, RMS utilizes a placeholder system to dynamically inject class and method metadata into the script body before execution.

| Placeholder | Description | Example Replacement |
| :--- | :--- | :--- |
| `{className}` | The full name of the target class | `com.example.app.Login` |
| `{classMethod}` | The name of the method to hook | `checkPassword` |
| `{overload}` | The Frida overload signature | `overload('java.lang.String')` |
| `{args}` | The argument list for the function | `arg0, arg1` |
| `{methodSignature}`| The human-readable signature | `checkPassword(String)` |

Sources: [rms.js:140-145](), [rms.js:205-211]()

---

## Implementation Patterns

### Android Pattern: Java.perform()
Android scripts must be wrapped in `Java.perform()` to ensure the thread is attached to the VM and the class loader is ready.

```javascript
Java.perform(function () {
    send("Script Started");
    var TargetClass = Java.use("com.target.package.ClassName");
    TargetClass.targetMethod.implementation = function (arg0) {
        send("Intercepted: " + arg0);
        return this.targetMethod(arg0);
    };
});
```
Sources: [custom_scripts/Android/enum_all_native_lib_exports.js:8-10](), [custom_scripts/Android/dex_classes_enumeration.js:8-11]()

### iOS Pattern: NativeFunction and Interceptor
For iOS, especially when bypassing SSL pinning in `libboringssl.dylib`, scripts use `NativeFunction` to map C functions and `Interceptor.replace` to redirect them.

```javascript
var lib = Process.getModuleByName("libboringssl.dylib");
var funcPtr = lib.findExportByName("SSL_set_custom_verify");

var nativeFunc = new NativeFunction(funcPtr, 'void', ['pointer', 'int', 'pointer']);

Interceptor.replace(funcPtr, new NativeCallback(function(ssl, mode, callback) {
    send("[+] Bypassing Verification");
    nativeFunc(ssl, 0, callback); // Force SSL_VERIFY_NONE
}, 'void', ['pointer', 'int', 'pointer']));
```
Sources: [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js:23-51](), [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js:19-47]()

---

## Best Practices for Portability

To ensure custom scripts work seamlessly within the RMS ecosystem:

1.  **Use `send()` for Output**: Do not use `console.log()`. RMS captures `send()` messages and routes them to specific console tabs (Call_Stack, Hook_Stack, etc.) via Socket.io [rms.js:146-157]().
2.  **JSON Stringification**: When sending complex objects or native arrays, use `JSON.stringify(obj, null, 1)` to ensure the RMS web console renders them legibly [custom_scripts/Android/enum_native_lib_exports.js:35]().
3.  **Module Initialization**: On iOS, always ensure a library is initialized before attempting to find exports [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js:12-17]().
4.  **Error Handling**: Wrap logic in `try-catch` blocks to prevent the entire Frida agent from crashing if a single hook fails [rms.js:168-197]().

### Code Entity Association

The following diagram maps the logical script actions to the specific code entities in the RMS codebase.

```mermaid
graph LR
    subgraph "Natural Language"
        A["Inject Script"]
        B["Log Result"]
        C["Replace Method"]
    end

    subgraph "Code Entity Space"
        A --> D["rpc.exports.loadcustomfridascript"]
        B --> E["send()"]
        C --> F["implementation / Interceptor.replace"]
    end

    D --- G["agent/RMS_core.js"]
    E --- H["Socket.io /console namespace"]
    F --- I["Frida Bridge (Java/ObjC)"]
```
Sources: [agent/RMS_core.js:18-84](), [rms.js:116-122](), [rms.js:145-160]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/api_monitor.json](config/api_monitor.json)
- [config/config.json](config/config.json)
- [rms.js](rms.js)

</details>



This page documents the configuration system for Runtime Mobile Security (RMS). The configuration system allows you to customize how RMS connects to devices, define system packages, and set up API monitoring. Understanding and correctly configuring these settings is essential for successful mobile application analysis with RMS.

For detailed technical specifications, see the child pages:
* **[System Configuration](#5.1)**: Deep dive into `config.json`, `api_monitor.json`, and the `/config` route logic.
* **[Development Setup](#5.2)**: Guide for building the agent, contribution workflows, and linting.

## 1. Configuration Overview

The RMS configuration system consists of two primary JSON files that control different aspects of the tool's functionality. These files are located in the `config/` directory and are referenced globally within the server logic.

| Configuration File | Code Variable | Purpose |
|:---|:---|:---|
| `config/config.json` | `CONFIG_FILE_PATH` | Connection types (USB/Remote/ID) and System Packages. |
| `config/api_monitor.json` | `API_MONITOR_FILE_PATH` | Definitions for API categories and method hooks. |

```mermaid
graph TD
    subgraph "Configuration Files"
        CFG["config.json"]
        AM["api_monitor.json"]
    end
    
    subgraph "RMS Server (rms.js)"
        START["startServer()"]
        LOAD_CFG["Load CONFIG_FILE_PATH"]
        LOAD_AM["Load API_MONITOR_FILE_PATH"]
    end

    CFG --> LOAD_CFG
    AM --> LOAD_AM
    START --> LOAD_CFG
    
    subgraph "Code Entities"
        D_TYPE["device_type"]
        S_PKG["system_package"]
        A_CAT["API Categories"]
    end

    LOAD_CFG --> D_TYPE
    LOAD_CFG --> S_PKG
    LOAD_AM --> A_CAT
```

Sources: [rms.js:21-22](), [rms.js:94-129]()

## 2. System Configuration

The system configuration determines the environment RMS interacts with. This is primarily managed via `config/config.json` and can be updated dynamically through the web interface.

### 2.1 Device Connection
RMS supports three connection modes defined in `FRIDA_DEVICE_OPTIONS`:
* **USB**: Default connection to a physical device.
* **Remote**: Connection via `IP:PORT` for networked devices or emulators.
* **ID**: Connection via a specific device serial number.

### 2.2 System Packages
To differentiate between application code and system overhead, RMS attaches to a "System Package" to cache pre-loaded classes.
* **Android Default**: `com.android.systemui` [config/config.json:3]()
* **iOS Default**: `SpringBoard` [config/config.json:4]()

For details on modifying these via the UI or CLI, see [System Configuration](#5.1).

Sources: [rms.js:13-18](), [config/config.json:1-9]()

## 3. API Monitor Configuration

The API Monitor is a specialized sub-system for Android that uses `config/api_monitor.json` to define instrumentation targets.

### 3.1 Structure of api_monitor.json
The file is an array of objects, each representing a category (e.g., "Device Info", "Crypto", "Network"). Each category contains a list of hooks specifying the `clazz` and `method`.

```mermaid
classDiagram
    class ApiMonitorConfig {
        +String Category
        +String HookType
        +List hooks
    }
    class Hook {
        +String clazz
        +String method
        +Int target
    }
    ApiMonitorConfig "1" --* "n" Hook : contains
```

### 3.2 Key Categories
* **Device Info**: Hooks `TelephonyManager` and `WifiInfo`. [config/api_monitor.json:2-82]()
* **Commands Execution**: Hooks `java.lang.Runtime.exec`. [config/api_monitor.json:167-178]()
* **Dex Class Loader**: Tracks dynamic code loading via `BaseDexClassLoader`. [config/api_monitor.json:180-207]()

For details on adding custom categories, see [System Configuration](#5.1).

Sources: [config/api_monitor.json:1-300]()

## 4. Development & Build Configuration

For developers modifying the codebase, RMS utilizes a modern build pipeline to manage the Frida agent and ensure code quality.

### 4.1 Agent Compilation
The Frida agent is written in `agent/RMS_core.js` but must be compiled into `agent/compiled_RMS_core.js` using `frida-compile`. This process resolves dependencies and prepares the script for injection.

### 4.2 Tooling and Linting
* **npm scripts**: Commands like `npm run compile` and `npm run watch` automate the build process.
* **DeepSource**: Configuration in `.deepsource.toml` ensures code quality for both the Node.js server and Python utility scripts.

For a complete guide on setting up the environment and the contribution workflow, see [Development Setup](#5.2).

Sources: [rms.js:20](), [package.json:1-20]() (implied by file structure)

---

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/api_monitor.json](config/api_monitor.json)
- [config/config.json](config/config.json)
- [rms.js](rms.js)
- [views/templates/config.html](views/templates/config.html)

</details>



This document provides detailed technical information about configuring the Runtime Mobile Security (RMS) system. It covers the `config.json` structure, the `api_monitor.json` definition, port settings, and the mechanisms for process persistence selection.

## Overview of Configuration in RMS

RMS configuration is handled through a combination of static JSON files, command-line arguments, and dynamic updates via the `/config` route. These settings dictate how the Node.js server interacts with the Frida instrumentation engine and the target mobile device.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        JSON["config/config.json"]
        API_JSON["config/api_monitor.json"]
        CLI["Command Line (--port)"]
    end

    subgraph "RMS Server (rms.js)"
        Init["startServer()"]
        RouteConfig["app.post('/config')"]
        LoadAPI["fs.readFileSync(API_MONITOR_FILE_PATH)"]
    end

    JSON --> Init
    CLI --> Init
    API_JSON --> LoadAPI
    RouteConfig --> JSON
```
Sources: [rms.js:20-25](), [rms.js:94-114](), [rms.js:363-380]()

## Core Configuration Files

### 1. config.json
Located at `config/config.json`, this file defines the global environment for device connectivity and system-level hooks.

| Parameter | Type | Description |
|-----------|------|-------------|
| `device_type` | String | Connection mode: `USB`, `Remote`, or `ID`. |
| `system_package_Android` | String | Persistent process used to pre-cache classes on Android (default: `com.android.systemui`). |
| `system_package_iOS` | String | Persistent process used to pre-cache classes on iOS (default: `SpringBoard`). |
| `device_args` | Object | Contains `host` (for Remote) and `id` (for specific device serials). |

Sources: [config/config.json:1-9](), [rms.js:13-18]()

### 2. api_monitor.json
This file defines the categories and specific Java methods/Native functions that RMS monitors. It contains an array of objects, each representing a functional category (e.g., "Crypto", "Device Info").

**Structure Example:**
```json
{
  "Category": "Device Info",
  "HookType": "Java",
  "hooks": [
    { "clazz": "android.telephony.TelephonyManager", "method": "getDeviceId" }
  ]
}
```
Sources: [config/api_monitor.json:1-82](), [rms.js:22]()

## Port and Server Settings

The RMS server initialization in `rms.js` looks for the `--port` flag in `process.argv`. If absent, it defaults to port `5491`.

```javascript
const PORT_INTERFACE = process.argv.includes('--port') ? process.argv[process.argv.indexOf('--port') + 1] : 5491;
server.listen(PORT_INTERFACE, () => { ... });
```

**Implementation Detail:**
- The server uses `express` and `http.createServer`.
- `socket.io` is attached to the server instance to handle real-time telemetry from the Frida agent.

Sources: [rms.js:64-73](), [rms.js:99-101]()

## Device Connectivity Logic

RMS implements a factory-like pattern to resolve the Frida device based on the `device_type` defined in the configuration.

```mermaid
flowchart LR
    subgraph "rms.js: startServer()"
        GetDev["frida.getDeviceManager()"]
        Type{device_type?}
    end

    subgraph "Frida API"
        USB["getUsbDevice()"]
        Remote["addRemoteDevice(host)"]
        ID["getDevice(id)"]
    end

    Type -- "USB" --> USB
    Type -- "Remote" --> Remote
    Type -- "ID" --> ID
```
Sources: [rms.js:13-18](), [views/templates/config.html:127-157]()

## The /config Route and Persistence

The `/config` route handles both the display of current settings (GET) and the persistence of new settings (POST). When a user updates the configuration via the web interface, the server performs a synchronous write to the filesystem.

### Persistence Process Selection
The `system_package_Android` and `system_package_iOS` settings are critical for the "Diff Classes" feature. RMS attaches to these persistent processes to establish a baseline of "already loaded" classes.

- **Data Flow:**
    1. User submits form at `/config`.
    2. `rms.js` receives `req.body`.
    3. `fs.writeFileSync(CONFIG_FILE_PATH, ...)` updates the local JSON.
    4. Variables `system_package_Android` and `system_package_iOS` are updated in the global scope of `rms.js`.

Sources: [rms.js:363-441](), [views/templates/config.html:42-50]()

## API Monitor Categories

The `api_monitor.json` includes over 20 categories of sensitive APIs. These are loaded into memory and used to dynamically generate hooks when the user activates the API Monitor feature.

| Category | Hook Type | Key Classes/Functions |
|----------|-----------|-----------------------|
| **Device Info** | Java | `TelephonyManager`, `WifiInfo` |
| **Crypto** | Java | `javax.crypto.Cipher`, `Signature` |
| **Network** | Java | `java.net.URL`, `WebView` |
| **File System** | Native | `open`, `read`, `write` (libc.so) |
| **Database** | Java | `SQLiteDatabase` |

Sources: [config/api_monitor.json:2-82](), [config/api_monitor.json:303-340]() (truncated in source but present in logic)

## Troubleshooting Configuration

| Issue | Root Cause | Resolution |
|-------|------------|------------|
| Port Conflict | Port 5491 or 5000 is in use. | Use `--port <new_port>` flag. |
| Device Not Found | `device_type` mismatch in `config.json`. | Verify `frida-ps -U` works, then check `config.json`. |
| Diff Classes Empty | System package process not running. | Change `system_package` to a known running process (e.g., `com.android.phone`). |

Sources: [views/templates/config.html:26-32](), [rms.js:99]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deepsource.toml](.deepsource.toml)
- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [Dockerfile/Dockerfile](Dockerfile/Dockerfile)
- [Dockerfile/README.md](Dockerfile/README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This guide provides technical instructions for setting up a development environment for the Runtime Mobile Security (RMS) framework. It covers the build pipeline, repository structure, and configuration required for developers who want to contribute to or modify the RMS codebase.

## Prerequisites

Development requires Node.js and the Frida toolchain. The system uses `frida-compile` to bundle the agent scripts.

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | ^18.19.130 | Server-side runtime [package.json:38]() |
| npm | Latest | Package management and build scripts |
| frida-compile | ^16.1.8 | Agent bundling [package.json:39]() |
| DeepSource | 3.x.x | Python linting and JS StandardJS [ .deepsource.toml:1-16]() |

Sources: [package.json:36-40](), [.deepsource.toml:1-16]()

## Build Pipeline and NPM Scripts

RMS utilizes a specific build pipeline to transform the modular Frida agent code into a single executable script that can be injected into target processes.

### Agent Compilation
The core logic resides in `agent/RMS_core.js`. However, the RMS server (`rms.js`) loads the bundled version from `agent/compiled_RMS_core.js`. Developers must use the following scripts defined in `package.json`:

*   **`npm run compile`**: Runs `frida-compile agent/RMS_core.js -o agent/compiled_RMS_core.js -c`. This performs a one-time bundle of the agent [package.json:12]().
*   **`npm run watch`**: Runs `frida-compile` with the `-w` flag. This is the recommended command during development as it automatically recompiles the agent whenever `agent/RMS_core.js` or its dependencies are modified [package.json:13]().
*   **`npm run prepare`**: Automatically triggers the compile script during `npm install` to ensure the environment is ready [package.json:11]().

### Distribution Configuration
*   **.npmignore**: Prevents development artifacts like `node_modules/`, `__pycache__`, `.vscode`, and the legacy `mobilesecurity.py` from being included in the published npm package [.npmignore:1-11]().
*   **.gitattributes**: Uses Linguist overrides to ensure `.js` files are correctly detected as the primary language while marking `.py`, `.html`, and `.css` as non-detectable for repository statistics [.gitattributes:1-4]().

Sources: [package.json:10-14](), [.npmignore:1-11](), [.gitattributes:1-4]()

## Project Entity Map

The following diagram maps the primary system components to their corresponding files and directories in the codebase.

```mermaid
graph TD
    subgraph "Node.js Server Space"
        Server["rms.js (Entry Point)"]
        Pkg["package.json (Build Scripts)"]
    end

    subgraph "Frida Agent Space"
        Source["agent/RMS_core.js (Source)"]
        Compiled["agent/compiled_RMS_core.js (Bundle)"]
        Source -- "frida-compile" --> Compiled
    end

    subgraph "Web Interface Space"
        Views["views/templates/ (Nunjucks)"]
        Static["views/static/ (Assets)"]
    end

    subgraph "Configuration Space"
        Conf["config/config.json"]
        Monitor["config/api_monitor.json"]
    end

    Server -- "Loads" --> Compiled
    Server -- "Serves" --> Views
    Server -- "Reads" --> Conf
    Server -- "Reads" --> Monitor
```

Sources: [package.json:5-14](), [rms.js:5-28](), [.gitignore:10]()

## Docker Development Environment

For developers who prefer a containerized environment, RMS provides a Dockerfile based on Kali Linux.

### Build and Run
The Dockerfile installs `nodejs`, `npm`, and the `rms-runtime-mobile-security` package globally [Dockerfile/Dockerfile:1-3]().

*   **Build**: `docker build -t runtimemobilesecurity .` [Dockerfile/README.md:1]()
*   **Run (Linux/iPhone)**: To access physical devices from within the container, you must share the host's PID namespace and the usbmuxd socket [Dockerfile/README.md:3]():
    ```bash
    sudo docker run --rm -it --pid=host -v /var/run:/var/run -p 5491:5491 runtimemobilesecurity
    ```

Sources: [Dockerfile/Dockerfile:1-6](), [Dockerfile/README.md:1-4]()

## Code Quality and Linting

RMS uses **DeepSource** for automated code analysis. The configuration is defined in `.deepsource.toml`.

*   **JavaScript**: Configured for the `nodejs` environment using the `standard` (StandardJS) style guide [.deepsource.toml:3-9]().
*   **Python**: Configured for `3.x.x` runtimes to maintain the legacy scripts and utility tools [.deepsource.toml:11-16]().

Sources: [.deepsource.toml:1-16]()

## Development Workflow Data Flow

This diagram illustrates the flow of data from the developer's source code changes through the build system to the target device.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Build as frida-compile (npm run watch)
    participant Server as Node.js Server (rms.js)
    participant Device as Mobile Device (frida-server)

    Dev->>Dev: Edits agent/RMS_core.js
    Build->>Build: Detects change
    Build->>Dev: Bundles to agent/compiled_RMS_core.js
    Dev->>Server: node rms.js
    Server->>Server: Reads agent/compiled_RMS_core.js
    Server->>Device: Injects compiled agent into Target App
    Device->>Server: Streams events via Socket.io
    Server->>Dev: Displays logs in Web UI
```

Sources: [package.json:10-14](), [rms.js:450-463](), [Dockerfile/README.md:3]()

## Key File Manifest

| File Path | Role |
|-----------|------|
| `rms.js` | Main application logic, HTTP routes, and Frida session management [rms.js:1-10]() |
| `agent/RMS_core.js` | Primary source for Frida instrumentation logic [package.json:12]() |
| `package.json` | Dependency management and build script definitions [package.json:1-52]() |
| `.deepsource.toml` | Linting and code quality rules [.deepsource.toml:1-16]() |
| `.gitignore` | Excludes `node_modules/`, `console_logs/`, and the `compiled_RMS_core.js` from version control [.gitignore:1-10]() |

Sources: [package.json:1-52](), [rms.js:1-10](), [.gitignore:1-10](), [.deepsource.toml:1-16]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [README.md](README.md)
- [mobilesecurity.py](mobilesecurity.py)
- [rms.js](rms.js)

</details>



This page provides technical solutions to common issues encountered when using RMS (Runtime Mobile Security) and answers frequently asked questions regarding its Node.js implementation and Frida integration.

## Connection and Device Management

RMS relies on a stable connection between the Node.js server and the `frida-server` running on the mobile device. 

### Device Detection Failures
**Issue**: The web interface fails to detect a connected device or shows "No device found".

**Solutions**:
1.  **Smoke Test**: Run `frida-ps -U` from your terminal. If this command does not return a process list, the issue is with your Frida setup, not RMS [README.md:43-55]().
2.  **Execution Order**: Ensure `frida-server` is running on the mobile device **before** launching the RMS server [README.md:83-83]().
3.  **Single Device Limitation**: RMS is currently designed to detect and interact with only **one** device at a time. Ensure only one mobile device is connected to your computer [README.md:84-84](), [README.md:114-114]().
4.  **Process Restart**: If detection fails, kill the RMS process and restart it [README.md:85-85]().

### Port Conflicts (macOS Ventura)
**Issue**: RMS fails to start or the web interface is inaccessible on port 5000.

**Solution**: Since macOS Ventura, port 5000 is used by the Control Center. RMS now defaults to port **5491** [README.md:74-75](), [rms.js:99-99](). You can override this using the `--port` flag:
```bash
rms --port 9000
```
Sources: [README.md:74-75](), [rms.js:99-99]()

## Browser and Socket Compatibility

```mermaid
graph TD
    subgraph "Web Interface Layer"
    Chrome["Google Chrome (Recommended)"]
    Safari["Safari (Known Issues)"]
    end

    subgraph "Communication Layer"
    SIO["Socket.io (rms.js:9)"]
    end

    subgraph "Server Layer"
    RMS["RMS Server (rms.js)"]
    end

    Chrome -- "Full Support" --> SIO
    Safari -- "Socket failures" --> SIO
    SIO <--> RMS
```

**Issue**: Logs are not appearing in the web console or the interface feels unresponsive.

**Solution**:
-   **Use Google Chrome**: Chrome is the only fully supported browser [README.md:79-79]().
-   **Safari Issues**: WebSockets/Sockets are known to fail on Safari, preventing real-time log streaming [README.md:113-113]().

Sources: [README.md:79-79](), [README.md:113-113](), [rms.js:9-9]()

## Frida Agent and Instrumentation Issues

### Agent Changes Not Reflecting
**Issue**: You have modified `agent/RMS_core.js` but the behavior in the app remains unchanged.

**Solution**: The RMS server loads the compiled version of the agent located at `agent/compiled_RMS_core.js` [rms.js:20-20](). You must recompile after any changes:
```bash
npm run compile
# OR
frida-compile agent/RMS_core.js -o agent/compiled_RMS_core.js
```
Sources: [README.md:97-97](), [rms.js:20-20]()

### Complex Method Loading Failures
**Issue**: RMS fails to dump or load methods for specific complex classes.

**Solution**: Use the filter functionality to narrow the scope of the dump. Large classes with hundreds of overloads can sometimes cause timeouts or memory issues in the Frida bridge [README.md:112-112]().

### System Package Warnings
**Issue**: Error or warning regarding `com.android.systemui` or `SpringBoard`.

**Solution**: RMS attempts to attach to these "persistence processes" to cache loaded classes before the target app starts [README.md:121-122](). If these fail, you can modify the `system_package_Android` or `system_package_iOS` settings in the Config tab or `config/config.json` [rms.js:21-21]().

Sources: [README.md:121-122](), [rms.js:21-21]()

## FAQ

### General
*   **Can I use RMS on Windows/Linux?** Yes, while tested primarily on macOS, it is compatible with Windows and Linux with minor adjustments [README.md:109-109]().
*   **Is there a Python version?** The Python version is deprecated. `mobilesecurity.py` now serves only as a redirect to the Node.js version [mobilesecurity.py:1-19]().

### Customization
*   **How do I add my own scripts?** Place `.js` files in the `custom_scripts/` directory [rms.js:23-23](). They will appear in the "Load Custom Script" section of the web interface.
*   **How do I change the default target device type?** Edit `config/config.json`. Options include `USB`, `Remote`, or `ID` [rms.js:13-18]().

## Reporting Bugs

If your issue is not covered here, please use the GitHub Issue templates:
1.  **Bug Reports**: Include your OS, Browser, Device, Frida version, and Console Logs [ .github/ISSUE_TEMPLATE/bug_report.md:10-35]().
2.  **Feature Requests**: Describe the problem and your proposed solution [ .github/ISSUE_TEMPLATE/feature_request.md:10-15]().

Sources: [ .github/ISSUE_TEMPLATE/bug_report.md:1-43](), [ .github/ISSUE_TEMPLATE/feature_request.md:1-21]()

---

# Page: Python to Node.js Migration

# Python to Node.js Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deepsource.toml](.deepsource.toml)
- [.gitattributes](.gitattributes)
- [.npmignore](.npmignore)
- [README.md](README.md)
- [mobilesecurity.py](mobilesecurity.py)
- [package.json](package.json)

</details>



This document provides guidance for users transitioning from the legacy Python version of Runtime Mobile Security (RMS) to the current Node.js implementation. It covers installation differences, architectural changes, and steps to ensure a smooth migration.

## Migration Overview

RMS has undergone a complete rewrite from Python to Node.js. The original `mobilesecurity.py` entry point now serves exclusively as a redirection script, informing users that the Python mode is no longer supported and providing instructions for the new npm-based installation [mobilesecurity.py:1-19]().

### Architectural Evolution

The migration involves a shift from a synchronous Flask-based backend to an asynchronous Node.js environment using Express and Socket.io.

**Natural Language to Code Entity Space: Architecture Transition**
```mermaid
flowchart LR
    subgraph "Legacy Python Version"
        PythonRuntime["Python 3.x Interpreter"]
        PyFrida["frida-python Bindings"]
        PyWebServer["Flask (Python)"]
        EntryPy["mobilesecurity.py"]
    end
    
    subgraph "Current Node.js Version"
        NodeRuntime["Node.js 18+ Runtime"]
        NodeFrida["frida (npm package)"]
        NodeWebServer["Express.js (rms.js)"]
        SocketIO["socket.io (Real-time)"]
        EntryJS["rms.js"]
    end
    
    User["RMS User"] --> EntryPy
    EntryPy --> |"Redirects User"| EntryJS
    
    EntryJS --> NodeFrida
    EntryJS --> NodeWebServer
```
Sources: [mobilesecurity.py:6-11](), [package.json:41-51](), [rms.js:1-10]()

## Installation Differences

### Legacy Python Installation
The legacy version required manual cloning of the repository and installation of dependencies via `pip`. It often suffered from environment conflicts between Python 2 and 3.

### New npm-based Installation
The Node.js version is distributed as a global npm package, simplifying the setup process significantly [package.json:6-9]().

1. **Global Install**:
   ```bash
   npm install -g rms-runtime-mobile-security
   ```
   *Source: [mobilesecurity.py:10](), [README.md:65]()*

2. **Execution**:
   The package registers two binary aliases: `rms` and `RMS-Runtime-Mobile-Security` [package.json:6-9]().
   ```bash
   rms
   ```

3. **Port Change (5000 → 5491)**:
   The default port was changed from `5000` to `5491`. This was necessary because macOS Ventura uses port `5000` for the AirPlay Receiver (Control Center), which caused conflicts for mobile security researchers on macOS [README.md:74-75]().

Sources: [package.json:1-10](), [README.md:63-75](), [mobilesecurity.py:9-11]()

## Key Technical Changes

### Server-Side Stack
- **Web Framework**: Replaced Flask with **Express** [package.json:43]().
- **Templating Engine**: Replaced Jinja2 with **Nunjucks** [package.json:49]().
- **Communication**: Integrated **Socket.io** to handle real-time log streaming to the web interface, replacing the polling or standard HTTP methods used previously [package.json:50]().

### Agent Compilation Pipeline
Unlike the Python version which often loaded raw JS strings, the Node.js version uses a build pipeline. The source agent `agent/RMS_core.js` is compiled into `agent/compiled_RMS_core.js` using `frida-compile` [package.json:10-14](). This allows for modularity and the use of external dependencies like `frida-fs`, `frida-java-bridge`, and `frida-objc-bridge` [package.json:45-47]().

**Natural Language to Code Entity Space: Build & Runtime Flow**
```mermaid
flowchart TD
    subgraph "Development/Build Phase"
        Src["agent/RMS_core.js"] -- "npm run compile" --> Comp["frida-compile"]
        Comp --> Out["agent/compiled_RMS_core.js"]
    end

    subgraph "Execution Phase (rms.js)"
        Server["rms.js (Express Server)"]
        Frida["frida-node Bindings"]
        TargetApp["Target Mobile App"]
        
        Server -- "Reads" --> Out
        Server -- "Injects via" --> Frida
        Frida -- "Attaches to" --> TargetApp
    end
```
Sources: [package.json:10-14](), [README.md:97](), [rms.js:5-20]()

## Feature Parity and Improvements

| Feature | Python Version | Node.js Version | Implementation Change |
| :--- | :--- | :--- | :--- |
| **Default Port** | 5000 | 5491 | Updated for macOS Ventura compatibility [README.md:75]() |
| **Real-time Logs** | Limited | High Performance | Uses `socket.io` for console streaming [package.json:50]() |
| **File Manager** | Basic | Advanced (BETA) | Uses `frida-fs` for device filesystem access [package.json:45]() |
| **API Monitor** | Static | Dynamic | Improved JSON-based configuration [README.md:144-154]() |
| **Installation** | Git/Pip | NPM Global | `npm install -g rms-runtime-mobile-security` [package.json:1-9]() |

## Migration Steps for Users

1. **Remove Old Files**: The file `mobilesecurity.py` is now deprecated and only prints a migration message [mobilesecurity.py:1-19](). You can safely delete the old repository folder.
2. **Update Node.js**: Ensure you are using Node.js 18+ [package.json:38]().
3. **Install via NPM**: Use the command `npm install -g rms-runtime-mobile-security` [README.md:65]().
4. **Check Frida Server**: Ensure your `frida-server` on the mobile device matches the version used by the Node.js bindings (currently `^17.5.1`) [package.json:44]().
5. **Launch**: Run `rms` and navigate to `http://127.0.0.1:5491` [README.md:70-71]().

## Custom Scripts Compatibility
The custom scripts located in `custom_scripts/` remain compatible because the underlying Frida JavaScript API has not changed. However, the Node.js version now uses `frida-compile` for its core agent, so if you are modifying `agent/RMS_core.js`, you **must** run `npm run compile` to see changes [package.json:12](), [README.md:97]().

Sources: [package.json:10-14](), [README.md:86-98](), [mobilesecurity.py:1-19]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile/Dockerfile](Dockerfile/Dockerfile)
- [Dockerfile/README.md](Dockerfile/README.md)
- [README.md](README.md)
- [agent/RMS_core.js](agent/RMS_core.js)
- [agent/RMS_core_BETA.js](agent/RMS_core_BETA.js)
- [custom_scripts/Android/dex_classes_enumeration.js](custom_scripts/Android/dex_classes_enumeration.js)
- [custom_scripts/Android/enum_all_native_lib_exports.js](custom_scripts/Android/enum_all_native_lib_exports.js)
- [custom_scripts/Android/enum_native_lib_exports.js](custom_scripts/Android/enum_native_lib_exports.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js)
- [custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js](custom_scripts/iOS/ssl_pinning_bypass_iOS_13.js)
- [mobilesecurity.py](mobilesecurity.py)
- [package.json](package.json)
- [rms.js](rms.js)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and abbreviations used within the Runtime Mobile Security (RMS) project. It serves as a reference for onboarding engineers and security researchers to understand how high-level concepts map to specific code entities.

## Core System Terms

### RMS (Runtime Mobile Security)
The name of the overall system. It is a Node.js-powered web interface designed to orchestrate Frida for the manipulation of Android and iOS applications at runtime [package.json:2-4]().
*   **Implementation**: The entry point is `rms.js` [rms.js:1-5]().

### Frida
The dynamic instrumentation toolkit that powers RMS. RMS uses the `frida` Node.js bindings to interact with mobile devices [package.json:44]().
*   **Code Pointer**: `const frida = await import('frida');` [rms.js:96]().

### Agent
The JavaScript code injected into the target mobile process. In RMS, the source agent is located at `agent/RMS_core.js` [rms.js:20](). It contains the logic for class dumping, method hooking, and API monitoring.

### compiled_RMS_core.js
The production version of the Frida agent. Because the agent uses modern JS features and imports (like `frida-java-bridge`), it must be bundled into a single file using `frida-compile` [package.json:12]().
*   **Source**: `agent/RMS_core.js` [rms.js:20]().
*   **Output**: `agent/compiled_RMS_core.js` [rms.js:20]().

### rpc.exports
The mechanism Frida uses to expose JavaScript functions from the agent to the Node.js controller. RMS defines a large set of exported APIs to allow the web interface to trigger actions on the device [agent/RMS_core.js:18-84]().
*   **Key Exports**: `loadclasses`, `loadmethods`, `apimonitor`, `getappenvinfo` [agent/RMS_core.js:24-83]().

### Persistence Process
A system-level process that RMS attaches to initially to gather environmental information and classes already loaded in memory before the target app starts.
*   **Android**: `com.android.systemui` [README.md:122]().
*   **iOS**: `SpringBoard` [README.md:122]().

---

## Technical Mapping: Web to Agent

The following diagram bridges the "Natural Language Space" (UI features) to the "Code Entity Space" (specific RPC functions and variables).

**UI Feature to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Web Interface (UI Space)"
        UI_Classes["Class Explorer"]
        UI_Methods["Method Explorer"]
        UI_HookLab["Hook Lab"]
        UI_Monitor["API Monitor"]
    end

    subgraph "Frida Agent (Code Entity Space)"
        RPC_LC["rpc.exports.loadclasses"]
        RPC_LM["rpc.exports.loadmethods"]
        RPC_HT["rpc.exports.generatehooktemplate"]
        RPC_AM["rpc.exports.apimonitor"]
    end

    UI_Classes --> RPC_LC
    UI_Methods --> RPC_LM
    UI_HookLab --> RPC_HT
    UI_Monitor --> RPC_AM

    subgraph "Agent Internal Functions"
        LC_And["load_classes_Android()"]
        LC_iOS["load_classes_iOS()"]
    end

    RPC_LC --> LC_And
    RPC_LC --> LC_iOS
```
**Sources**: [agent/RMS_core.js:18-84](), [agent/RMS_core.js:93-112]().

---

## Hooking & Instrumentation Jargon

### Hook Lab
A feature in RMS that allows users to generate and refine custom hooks for specific methods. It uses `generatehooktemplate` to create a JS snippet based on the selected class and method [agent/RMS_core.js:54-59]().

### Hook Hack (Massive Hook)
An RMS feature for hooking multiple methods or classes simultaneously. It utilizes `template_massive_hook_Android` or `template_massive_hook_iOS` to wrap logic around every selected method [rms.js:138-201]().

### Java.perform
A Frida-Java-Bridge function that ensures the current thread is attached to the Java VM and provides a scope for interacting with Java objects [agent/RMS_core.js:96-110]().

### ObjC
The Frida-ObjC-Bridge object used for interacting with the Objective-C runtime on iOS. It is used to enumerate classes and attach interceptors to method implementations [agent/RMS_core.js:16]().

### Smali Notation
A human-readable version of Android's Dex bytecode. RMS uses Smali-style descriptors (e.g., `Ljava/lang/String;`) when parsing method arguments for Android hooks [agent/RMS_core.js:216-225]().

### Interceptor
A Frida-Gum module used to intercept function calls at the native level. RMS uses `Interceptor.attach` for iOS method hooking [rms.js:171]() and for replacing native functions in SSL pinning bypasses [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js:44]().

### send()
The Frida function used to stream data (JSON or strings) from the agent back to the Node.js server [agent/RMS_core.js:177](). RMS uses specific prefixes like `[Call_Stack]` or `[Hook_Stack]` in these messages to categorize logs [rms.js:146-150]().

---

## API & Platform Specifics

### API Monitor
A specialized subsystem that hooks common sensitive APIs (Crypto, File System, Network). It is configured via `api_monitor.json` [rms.js:22]().
*   **Function**: `apimonitor(api_to_monitor)` [agent/RMS_core.js:66-71]().

### SSL Pinning
A security mechanism where an app validates the server's certificate against a "pinned" copy. RMS provides several scripts to bypass this, often targeting `libboringssl.dylib` on iOS [custom_scripts/iOS/ssl_pinning_bypass_iOS_12.js:19-24]().

### usbmuxd
The system service used to coordinate connections to iOS devices over USB. RMS relies on this (via Frida) to detect and communicate with iPhones [README.md:47]().

### DexFile / ActivityThread
Internal Android classes often targeted by custom scripts. `ActivityThread` is used to find the current application context [custom_scripts/Android/enum_all_native_lib_exports.js:10-14]().

---

## Infrastructure Components

### Socket.io
The library used for real-time, bi-directional communication between the RMS Node.js server and the web browser. It is used to stream Frida logs and telemetry [rms.js:9-10]().
*   **Implementation**: `const io = socket_io(server);` [rms.js:70]().

### Nunjucks
The templating engine used by the RMS server to render HTML views [rms.js:5]().
*   **Configuration**: `nunjucks.configure(TEMPLATE_PATH, ...)` [rms.js:83-86]().

### frida-fs
A Frida module that provides a filesystem API for the agent. It is used in the RMS "BETA" agent for file downloads [agent/RMS_core_BETA.js:25]().

### Stetho
A debug bridge for Android applications. RMS includes custom scripts to integrate Stetho for inspecting SQLite databases and network traffic [Overview (Page 1)]().

---

## Data Flow: Native to Web

The following diagram illustrates how a native event (like a method call) travels through the code entities defined in the glossary.

**Telemetry Data Flow**
```mermaid
sequenceDiagram
    participant App as "Target App (Native/VM)"
    participant Agent as "compiled_RMS_core.js (Frida Agent)"
    participant Server as "rms.js (Node.js Server)"
    participant Web as "Web Interface (Socket.io Client)"

    App->>Agent: Triggers Hooked Method
    Note over Agent: Uses Java.perform or Interceptor
    Agent->>Agent: Formats log with [Hook_Stack]
    Agent->>Server: send(log_string)
    Note over Server: rpc.exports handler receives data
    Server->>Web: io.emit('console_output', data)
    Web->>Web: Update UI Terminal
```
**Sources**: [rms.js:116-122](), [rms.js:145-157](), [agent/RMS_core.js:18-84]().