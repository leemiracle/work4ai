<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/house · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [Pipfile](Pipfile)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of House, a dynamic mobile application analysis toolkit. It covers the system's purpose, architecture, core components, and key capabilities for security researchers and developers.

For detailed installation and setup instructions, see [Getting Started](#2). For in-depth technical documentation of individual components, see [Core Components](#4). For usage instructions and feature guides, see [User Interface Guide](#6).

## What is House

House is a runtime mobile application analysis toolkit with a Web GUI, powered by Frida and written in Python. It is designed to help security researchers assess mobile applications by implementing dynamic function hooking and intercepting, with the goal of making Frida script writing as simple as possible.

The system enables researchers to:
- Dynamically hook and trace function calls in Android applications
- Enumerate classes, methods, and system information
- Intercept function arguments and modify return values
- Monitor key system operations (file I/O, IPC, network)
- Generate and manage Frida scripts through a user-friendly web interface

Sources: [README.md:1-177]()

## System Architecture

House follows a layered web application architecture that bridges web-based user interfaces with low-level mobile application instrumentation.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Web Interface Layer"
        WebBrowser["Web Browser"]
        WebGUI["House Web GUI"]
    end
    
    subgraph "Python Backend"
        FlaskApp["app.py<br/>Flask Application"]
        SocketIOHandler["houseSock.py<br/>SocketIO Events"]
        GlobalState["houseGlobal.py<br/>Global State"]
        UtilityCore["houseUtil.py<br/>Core Utilities"]
        StaticConstants["houseStatic.py<br/>Constants"]
    end
    
    subgraph "Configuration System"
        ConfigFiles["config/<br/>JSON Configuration"]
        CacheDir["cache/<br/>Generated Scripts"]
        ScriptTemplates["scripts/<br/>Jinja2 Templates"]
    end
    
    subgraph "Mobile Target"
        AndroidDev["Android Device"]
        FridaServer["frida-server"]
        TargetApp["Target Application"]
    end
    
    subgraph "Instrumentation Layer"
        FridaPython["frida-python"]
        GeneratedJS["Generated JavaScript<br/>Hook Scripts"]
    end
    
    WebBrowser <--> WebGUI
    WebGUI <--> FlaskApp
    FlaskApp <--> SocketIOHandler
    SocketIOHandler <--> GlobalState
    SocketIOHandler <--> UtilityCore
    UtilityCore <--> StaticConstants
    
    GlobalState <--> ConfigFiles
    UtilityCore <--> CacheDir
    UtilityCore <--> ScriptTemplates
    
    UtilityCore <--> FridaPython
    FridaPython <--> AndroidDev
    AndroidDev <--> FridaServer
    FridaServer <--> TargetApp
    
    UtilityCore --> GeneratedJS
    GeneratedJS --> FridaServer
```

Sources: [README.md:14-17](), [Pipfile:8-16]()

### Core Component Interaction

```mermaid
graph LR
    subgraph "Request Processing"
        UserAction["User Action"]
        HTTPRoutes["app.py HTTP Routes"]
        SocketIOEvents["houseSock.py Events"]
        StateManager["houseGlobal State"]
        ScriptGenerator["houseUtil Script Gen"]
    end
    
    subgraph "Script Deployment"
        FridaInjection["frida-python Injection"]
        DeviceConnection["USB/Device Connection"]
        TargetProcess["Android App Process"]
    end
    
    subgraph "Configuration Sources"
        ConfigJSON["config/ JSON Files"]
        ScriptCache["cache/ Generated Scripts"]
        JinjaTemplates["scripts/ Templates"]
    end
    
    UserAction --> HTTPRoutes
    UserAction --> SocketIOEvents
    HTTPRoutes --> StateManager
    SocketIOEvents --> StateManager
    StateManager --> ScriptGenerator
    
    ConfigJSON --> ScriptGenerator
    JinjaTemplates --> ScriptGenerator
    ScriptGenerator --> ScriptCache
    
    ScriptGenerator --> FridaInjection
    FridaInjection --> DeviceConnection
    DeviceConnection --> TargetProcess
    
    TargetProcess -.->|"Real-time Results"| SocketIOEvents
    SocketIOEvents -.->|"Updates"| UserAction
```

Sources: [README.md:14-17](), [Pipfile:9-16]()

## Core Technology Stack

House is built on several key technologies that enable its dynamic analysis capabilities:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Web Framework | Flask | HTTP server and routing |
| Real-time Communication | Flask-SocketIO | WebSocket-based real-time updates |
| Dynamic Instrumentation | Frida | Runtime code injection and hooking |
| Template Engine | Jinja2 | JavaScript script generation |
| Device Communication | frida-python | Python bindings for Frida |
| Authentication | Flask-Login | User session management |

The system uses Python 3 as its primary runtime environment with dependencies managed through `Pipfile` for pipenv-based virtual environments.

Sources: [Pipfile:8-16](), [README.md:20-43]()

## Key Capabilities

### Dynamic Function Analysis

House provides comprehensive dynamic analysis capabilities through multiple analysis modes:

- **Enumeration**: Discover loaded classes, methods, and system information
- **Function Hooking**: Trace function calls with argument and return value logging  
- **Function Interception**: Modify function arguments and return values at runtime
- **Monitoring**: Track key system operations (file I/O, IPC, network activity)
- **Dynamic Loading**: Hook functions in dynamically loaded DEX/JAR files

### Script Generation System

```mermaid
graph TD
    subgraph "Script Types"
        HookScripts["Hook Scripts<br/>scripts/hook/tpl.js"]
        EnumScripts["Enumeration Scripts<br/>scripts/enum/enum_skl.js"]
        MonitorScripts["Monitor Scripts<br/>scripts/monitor/tpl.js"]
        DyloadScripts["Dynamic Load Scripts<br/>scripts/hook/hook_dyload_frag.js"]
    end
    
    subgraph "Generation Pipeline"
        houseUtilGen["houseUtil.py Generation"]
        JinjaRendering["Jinja2 Template Rendering"]
        ConfigBasedGen["Configuration-based Generation"]
    end
    
    subgraph "Deployment"
        CacheStorage["cache/current/ Storage"]
        FridaLoading["frida-python Loading"]
        ProcessInjection["Target Process Injection"]
    end
    
    HookScripts --> houseUtilGen
    EnumScripts --> houseUtilGen
    MonitorScripts --> houseUtilGen
    DyloadScripts --> houseUtilGen
    
    houseUtilGen --> JinjaRendering
    JinjaRendering --> ConfigBasedGen
    ConfigBasedGen --> CacheStorage
    
    CacheStorage --> FridaLoading
    FridaLoading --> ProcessInjection
```

Sources: [README.md:78-84](), [README.md:94-139]()

## Device Requirements and Setup

House requires specific prerequisites for proper operation:

### Prerequisites
- Rooted Android device with USB debugging enabled
- `frida-server` running on the target device
- Local `frida-python` version matching `frida-server` version
- Single USB device connection (multiple devices may cause timeout issues)

### Verification
Device connectivity can be verified using `frida-ps -U` command before starting House.

Sources: [README.md:144-157]()

## Development Context

House is developed and maintained by NCC Group under the MIT License. The project was created by Hao Ke and draws inspiration from several open-source projects including Frida, Objection, Inspeckage, and 0xdea/frida-scripts.

The system is designed to lower the barrier to entry for Frida-based mobile application security testing by providing a user-friendly web interface for complex dynamic analysis tasks.

Sources: [AUTHORS:1-12](), [LICENSE:1-21](), [README.md:159-174]()

---

