<!-- source: DeepWiki mcp.deepwiki.com · repo m0bilesecurity/RMS-Runtime-Mobile-Security · page 2 Core Components · fetched 2026-11-16 -->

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

