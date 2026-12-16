<!-- source: DeepWiki mcp.deepwiki.com · repo m0bilesecurity/RMS-Runtime-Mobile-Security · page 1 Overview · fetched 2026-11-16 -->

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

