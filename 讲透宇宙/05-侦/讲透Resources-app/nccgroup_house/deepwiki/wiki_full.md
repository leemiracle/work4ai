# Page: Overview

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

# Page: What is House

# What is House

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This document explains House's core purpose as a dynamic mobile analysis tool, its fundamental architecture, and key capabilities for Android application security assessment.

For installation and setup instructions, see [Installation and Dependencies](#2.1). For detailed usage of specific features, see [User Interface Guide](#6).

## Overview and Purpose

House is a runtime mobile application analysis toolkit that provides a web-based interface for dynamic analysis of Android applications. It serves as a user-friendly wrapper around the Frida dynamic instrumentation framework, designed to simplify the process of hooking, tracing, and intercepting functions in mobile applications during runtime.

**Core Definition**: House acts as a bridge between security researchers and Frida's powerful instrumentation capabilities, providing an intuitive web interface that generates and manages JavaScript instrumentation scripts automatically.

Sources: [README.md:14-17](), [app.py:143-155]()

## Primary Capabilities

House provides four main categories of dynamic analysis functionality:

| Capability | Description | Primary Use Case |
|------------|-------------|------------------|
| **Enumeration** | Discover loaded classes, methods, and system information | Reconnaissance and attack surface mapping |
| **Function Hooking** | Trace function calls and monitor execution flow | Understanding application behavior and data flow |
| **Function Interception** | Modify function arguments and return values in real-time | Testing input validation and business logic |
| **Monitoring** | Continuously monitor key system operations (File I/O, IPC, etc.) | Detecting sensitive operations and data access |

Sources: [README.md:94-140](), [app.py:44-76]()

## Architecture Overview

House implements a multi-layered architecture that separates the web interface, analysis engine, and target device communication:

### System Component Relationships

```mermaid
graph TB
    subgraph "Web Interface"
        Browser["Web Browser Client"]
        WebGUI["Flask Web Application"]
    end
    
    subgraph "Analysis Engine"
        AppPy["app.py<br/>HTTP Routes & Entry Point"]
        HouseSock["houseSock.py<br/>SocketIO Event Handlers"]
        HouseGlobal["houseGlobal.py<br/>Global State Management"]
        HouseUtil["houseUtil.py<br/>Script Generation & Device Management"]
    end
    
    subgraph "Configuration & Storage"
        ConfigFiles["./config/<br/>JSON Configuration Files"]
        CacheDir["./cache/<br/>Generated Scripts & Logs"]
        ScriptTemplates["./scripts/<br/>Jinja2 Templates"]
    end
    
    subgraph "Target Environment"
        AndroidDevice["Rooted Android Device"]
        FridaServer["frida-server Process"]
        TargetApp["Target Mobile Application"]
    end
    
    Browser <--> WebGUI
    WebGUI <--> AppPy
    AppPy <--> HouseSock
    HouseSock <--> HouseGlobal
    HouseSock <--> HouseUtil
    
    HouseGlobal <--> ConfigFiles
    HouseUtil <--> CacheDir
    HouseUtil <--> ScriptTemplates
    
    HouseUtil <--> AndroidDevice
    AndroidDevice <--> FridaServer
    FridaServer <--> TargetApp
```

Sources: [app.py:23-26](), [app.py:36-141]()

### Request Processing Flow

```mermaid
graph LR
    subgraph "User Actions"
        UserEnum["Enumeration Request"]
        UserHook["Hook Setup"]
        UserIntercept["Function Interception"]
        UserMonitor["Monitoring Control"]
    end
    
    subgraph "Flask Routes"
        RouteEnum["/enum_script"]
        RouteHook["/hook"]
        RouteLoad["/load_script"]
        RouteMonitor["/monitor"]
    end
    
    subgraph "SocketIO Events"
        EventEnum["enum_*"]
        EventHook["hook_*"]
        EventIntercept["intercept_*"]
        EventMonitor["monitor_*"]
    end
    
    subgraph "Core Processing"
        BuildEnum["build_enum_script()"]
        BuildHook["build_hook_script()"]
        LoadScript["load_script()"]
        UpdateConf["update_conf()"]
    end
    
    subgraph "Frida Integration"
        ScriptInject["Script Injection"]
        MessageHandle["onMessage() Callbacks"]
        DeviceComm["Device Communication"]
    end
    
    UserEnum --> RouteEnum
    UserEnum --> EventEnum
    UserHook --> RouteHook
    UserHook --> EventHook
    UserIntercept --> EventIntercept
    UserMonitor --> EventMonitor
    
    RouteEnum --> BuildEnum
    RouteHook --> BuildHook
    RouteLoad --> LoadScript
    EventEnum --> BuildEnum
    EventHook --> BuildHook
    
    BuildEnum --> ScriptInject
    BuildHook --> ScriptInject
    LoadScript --> ScriptInject
    
    ScriptInject --> MessageHandle
    MessageHandle --> DeviceComm
    DeviceComm --> UpdateConf
```

Sources: [app.py:104-141](), [app.py:44-90]()

## Technical Foundation

### Core Dependencies

House is built on several key technologies that enable its dynamic analysis capabilities:

- **Flask**: Web framework providing HTTP routes and template rendering
- **SocketIO**: Real-time bidirectional communication between browser and server
- **Frida**: Dynamic instrumentation toolkit for runtime code manipulation
- **Jinja2**: Template engine for generating customized JavaScript instrumentation scripts
- **Python 3**: Primary runtime environment with extensive library ecosystem

### Script Generation System

House's core innovation is its automatic script generation system that transforms user configurations into executable Frida JavaScript code:

1. **Template Processing**: Jinja2 templates in `./scripts/` directory define instrumentation patterns
2. **Configuration Merging**: User inputs combine with configuration files in `./config/`
3. **Script Generation**: `houseUtil.py` renders templates with specific parameters
4. **Caching**: Generated scripts are stored in `./cache/current/` for debugging and reuse
5. **Deployment**: Scripts are injected into target processes via `frida-python` library

Sources: [app.py:156-188](), [app.py:104-109]()

### Real-time Communication Model

House implements a dual-channel communication architecture:

- **HTTP Routes**: Synchronous requests for configuration, script retrieval, and status checks
- **SocketIO Events**: Asynchronous real-time communication for live analysis data and user interactions

This design enables immediate feedback from instrumented applications while maintaining traditional web application patterns for configuration management.

Sources: [app.py:36-90]()

## Use Cases and Applications

### Security Assessment Workflows

House facilitates several common mobile application security assessment workflows:

1. **API Discovery**: Enumerate loaded classes and methods to identify entry points
2. **Data Flow Analysis**: Hook functions to trace sensitive data movement through the application
3. **Input Validation Testing**: Intercept functions to modify arguments and test edge cases
4. **Bypass Testing**: Modify return values to bypass authentication or authorization checks
5. **Behavioral Analysis**: Monitor system calls and file operations to understand application behavior

### Target Environment Requirements

House requires a controlled testing environment with:

- Rooted Android device with USB debugging enabled
- `frida-server` binary running on the target device with appropriate privileges
- USB connection between analysis workstation and target device
- Target application installed and accessible on the device

Sources: [README.md:143-158]()

## Integration Points

House integrates with the broader mobile security testing ecosystem through:

- **Frida Scripts**: Generated scripts are compatible with standard Frida tooling
- **Configuration Export**: JSON configuration files can be shared and version controlled
- **Script History**: Previous analysis sessions are cached and can be replayed
- **Log Export**: Analysis results can be extracted for reporting and further analysis

Sources: [app.py:74-90](), [README.md:47]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gifs/start.gif](gifs/start.gif)
- [houseSock.py](houseSock.py)

</details>



This document outlines the core capabilities of House as a dynamic mobile analysis tool. House provides a comprehensive suite of features for runtime analysis of Android applications through Frida instrumentation, accessible via a web-based interface with real-time communication.

For detailed usage instructions of these features through the web interface, see [User Interface Guide](#6). For technical implementation details of the underlying systems, see [Core Components](#4) and [Scripting System](#5).

## Dynamic Function Hooking and Tracing

House provides comprehensive function hooking capabilities that allow security researchers to intercept and trace method calls in real-time. The system supports both traditional hooking and dynamic class loading scenarios.

### Standard Function Hooking

The hooking system generates JavaScript code from templates and deploys it via Frida to intercept target methods. Users can configure multiple hooks simultaneously through the web interface.

```mermaid
graph TD
    WebUI["Web Interface Hook Config"] --> SocketGenScript["houseSock.gen_script()"]
    WebUI --> SocketGenMini["houseSock.gen_script_mini()"]
    
    SocketGenScript --> HooksListUpdate["house_global.hooks_list update"]
    SocketGenMini --> HooksListUpdate
    
    HooksListUpdate --> BuildHook["houseUtil.build_hook_script()"]
    HooksListUpdate --> BuildMini["houseUtil.build_hook_mini_script()"]
    
    BuildHook --> HookTemplate["scripts/hook/tpl.js template"]
    BuildMini --> MiniTemplate["scripts/hook/hook_mini.js template"]
    
    HookTemplate --> ScriptCache["./cache/hooks_cache"]
    MiniTemplate --> ScriptCache
    
    ScriptCache --> LoadScript["houseSock.loadHookScript()"]
    LoadScript --> FridaScript["frida.create_script()"]
    FridaScript --> AndroidApp["Target Android Application"]
    
    AndroidApp --> Messages["Real-time Hook Messages"]
    Messages --> SocketEmit["socketio.emit('new_hook_message')"]
```

**Standard Hooking Features:**
- Multi-function tracing with configurable hook lists
- Real-time message capture and display
- Hook history management and script caching
- Support for constructor method hooking using `$init` syntax

**Mini Script Option:**
- Lightweight hooking for reduced overhead
- Streamlined output for performance-critical scenarios

Sources: [houseSock.py:239-257](), [houseSock.py:289-306](), [README.md:104-116]()

### Dynamic Class Loading Support

House supports hooking functions in dynamically loaded DEX/JAR files, a critical capability for modern Android applications that load code at runtime.

```mermaid
graph LR
    DyLoadConfig["Dynamic Load Configuration"] --> DyLoadScript["scripts/hook/hook_dyload_frag.js"]
    DyLoadScript --> ClassLoaderEnum["ClassLoader Enumeration"]
    ClassLoaderEnum --> RuntimeHook["Runtime Hook Injection"]
    RuntimeHook --> DexJarHooks["DEX/JAR Function Hooks"]
    DexJarHooks --> RealTimeTrace["Real-time Trace Data"]
```

**Dynamic Loading Features:**
- ClassLoader enumeration and monitoring
- Runtime hook injection into loaded classes
- Support for both DEX and JAR file analysis
- Frida version 12.8.3+ requirement for optimal functionality

Sources: [README.md:50-56](), [README.md:108-112]()

## Class and Method Enumeration

House provides comprehensive enumeration capabilities for discovering application structure and available attack surfaces.

### Enumeration Types

```mermaid
graph TB
    EnumConfig["houseSock.setEnumConfig()"] --> EnumOptions["Enumeration Options"]
    
    EnumOptions --> LoadedClasses["Enumerate Loaded Classes"]
    EnumOptions --> DexClasses["Enumerate DEX Classes"]
    EnumOptions --> Methods["Enumerate Class Methods"]
    EnumOptions --> Environment["Environment Information"]
    
    LoadedClasses --> EnumScript["scripts/enum/enum_skl.js"]
    DexClasses --> EnumScript
    Methods --> EnumScript
    Environment --> EnvScript["scripts/enum/env.js"]
    
    EnumScript --> ScriptGen["houseUtil script generation"]
    EnvScript --> ScriptGen
    ScriptGen --> FridaExec["Frida Script Execution"]
    FridaExec --> Results["Enumeration Results"]
    Results --> WebDisplay["Web Interface Display"]
```

**Enumeration Capabilities:**
- **Loaded Classes**: Enumerate all currently loaded classes in the application
- **DEX Classes**: Discover all classes defined in the application's DEX files
- **Method Discovery**: List all methods within specified classes with signatures
- **Environment Info**: System and application environment details

**Configuration Options:**
- Pattern-based class filtering using `house_global.enum_class_pattern`
- Specific class targeting via `house_global.enum_class`
- Configurable enumeration scope through `house_global.enum_option`

Sources: [houseSock.py:123-136](), [houseSock.py:308-324](), [houseSock.py:325-334](), [README.md:93-103]()

## Function Interception and REPL

House provides sophisticated interception capabilities that allow researchers to modify function arguments and return values in real-time, along with an interactive REPL environment.

### Interception Workflow

```mermaid
sequenceDiagram
    participant WebUI as "Web Interface"
    participant Socket as "houseSock.py"
    participant Util as "houseUtil.py"
    participant Frida as "Frida Script"
    participant App as "Target App"
    
    WebUI->>Socket: doInspect(classname, methodname)
    Socket->>Util: prepare_script_fragment("inspect")
    Util->>Frida: Load inspection script
    Frida->>App: Hook method execution
    App-->>Frida: Method called with arguments
    Frida-->>Socket: Method signature and overloads
    Socket-->>WebUI: Display overload options
    
    WebUI->>Socket: genIntercept(intercept_index)
    Socket->>Util: prepare_script_fragment("intercept")
    Util-->>Socket: Generated intercept script
    Socket-->>WebUI: Display intercept script
    
    WebUI->>Socket: load_intercept_script(script)
    Socket->>Frida: Deploy intercept script
    Frida->>App: Intercept method calls
    App-->>Frida: Runtime interception
    Frida-->>Socket: Interception data
    Socket-->>WebUI: Real-time intercept UI
    
    WebUI->>Socket: intercept_param(modified_args)
    Socket->>Frida: Post modified arguments
    Frida->>App: Continue with modified args
```

**Interception Features:**
- **Method Inspection**: Automatic discovery of method signatures and overloads
- **Argument Modification**: Real-time modification of method arguments
- **Return Value Control**: Dynamic return value manipulation
- **Overload Selection**: Support for overloaded method targeting

### Interactive REPL Environment

The REPL (Read-Eval-Print Loop) provides a JavaScript execution environment for advanced analysis scenarios.

**Built-in REPL Functions:**
- `inspectObject(obj)`: Uses Java reflection to inspect object fields
- `setRetval(ret)`: Sets method return values with automatic type casting
- `getStackTrace()`: Prints current execution stack trace
- Custom JavaScript execution for complex analysis scenarios

**REPL Communication:**
- Real-time JavaScript code execution via `intercept_repl` option
- Integration with interception workflow for dynamic behavior modification
- Error handling and exception reporting

Sources: [houseSock.py:391-417](), [houseSock.py:432-457](), [houseSock.py:474-487](), [README.md:118-138]()

## Real-time Monitoring System

House includes a comprehensive monitoring system that tracks key application operations including file I/O, network communication, and inter-process communication.

### Monitoring Categories

```mermaid
graph TD
    MonitorConfig["houseSock.loadMonitor()"] --> MonitorSettings["house_global.monitor_conf"]
    
    MonitorSettings --> FileIO["SWITCH_FILEIO"]
    MonitorSettings --> HTTP["SWITCH_HTTP"] 
    MonitorSettings --> Misc["SWITCH_MISC"]
    MonitorSettings --> WebView["SWITCH_WEBVIEW"]
    MonitorSettings --> SQL["SWITCH_SQL"]
    MonitorSettings --> IPC["SWITCH_IPC"]
    
    FileIO --> MonitorScript["scripts/monitor/monitor_hook.json"]
    HTTP --> MonitorScript
    Misc --> MonitorScript
    WebView --> MonitorScript
    SQL --> MonitorScript
    IPC --> MonitorScript
    
    MonitorScript --> TemplateGen["Template-based Script Generation"]
    TemplateGen --> FridaHooks["Frida Hook Deployment"]
    FridaHooks --> RuntimeMon["Runtime Monitoring"]
    RuntimeMon --> MonitorQueue["house_global.monitor_queue"]
    MonitorQueue --> WebRefresh["Auto-refresh Web Display"]
```

**Monitoring Capabilities:**
- **File I/O Operations**: Track file system access, read/write operations
- **HTTP Communications**: Monitor network requests and responses
- **WebView Activity**: Track WebView interactions and JavaScript execution
- **SQL Database Operations**: Monitor database queries and transactions
- **Inter-Process Communication**: Track IPC mechanisms and message passing
- **Miscellaneous Operations**: Additional system call monitoring

**Real-time Features:**
- Automatic refresh capability via `house_global.monitor_refresh`
- Queued message system for efficient updates
- Selective monitoring category control
- Message clearing and history management

Sources: [houseSock.py:356-365](), [houseSock.py:380-389](), [houseSock.py:138-144](), [README.md:78-85]()

## Sideloading and Preload Capabilities

House supports sideloading external tools and libraries into target applications, with built-in support for popular analysis tools.

### Stetho Integration

```mermaid
graph LR
    StethoLoad["houseSock.loadStetho()"] --> PreloadStetho["houseUtil.preload_stetho_script()"]
    PreloadStetho --> StethoScript["Stetho Library Injection"]
    StethoScript --> TargetApp["Target Application"]
    TargetApp --> ChromeDevTools["Chrome DevTools Integration"]
    ChromeDevTools --> UIInspection["UI/Storage/Network Inspection"]
```

**Stetho Features:**
- Automatic Stetho library injection
- Chrome DevTools integration for UI inspection
- Storage and database examination capabilities
- Network traffic analysis through DevTools

### Preload System

The preload system allows injection of various analysis tools and modifications:

**Preload Options:**
- `PRELOAD_STETHO`: Stetho library integration
- `PRELOAD_SSLSTRIP`: SSL/TLS manipulation capabilities  
- `PRELOAD_SETPROXY`: Proxy configuration injection

**Preload Management:**
- Dynamic loading and unloading via `runpreload` and `endpreload` events
- Configuration persistence through `house_global.preload_conf`
- Error handling and status reporting

Sources: [houseSock.py:336-343](), [houseSock.py:345-353](), [houseSock.py:368-377](), [README.md:87-91]()

## Script Management and History

House provides comprehensive script lifecycle management with persistent storage and history tracking.

### Script Lifecycle Management

```mermaid
graph TB
    ScriptGen["Script Generation"] --> ScriptCache["./cache/ Storage"]
    ScriptCache --> ScriptTypes["Script Type Separation"]
    
    ScriptTypes --> HookCache["./cache/hook/"]
    ScriptTypes --> EnumCache["./cache/enum/"]
    ScriptTypes --> InterceptCache["./cache/intercept/"]
    
    HookCache --> HistoryMgmt["History Management"]
    EnumCache --> HistoryMgmt
    InterceptCache --> HistoryMgmt
    
    HistoryMgmt --> ScriptRetrieval["houseSock.get_history_script()"]
    HistoryMgmt --> ScriptSaving["houseSock.save_script()"]
    HistoryMgmt --> ScriptDeletion["houseSock.deleteScript()"]
    
    ScriptRetrieval --> WebDisplay["Web Interface Display"]
    ScriptSaving --> PersistentStorage["Persistent Script Storage"]
    ScriptDeletion --> CleanupMgmt["Cleanup Management"]
```

**Script Management Features:**
- **Categorized Storage**: Separate directories for hooks, enumeration, and interception scripts
- **History Tracking**: Complete history of generated and executed scripts
- **Script Editing**: Modify and save custom scripts through web interface
- **Template System**: Jinja2-based script generation from templates

**History Operations:**
- View script history via `get_enum_history`, `get_hooks_history`, `get_intercept_history`
- Retrieve specific scripts using file path references
- Save modified scripts with automatic categorization
- Delete unwanted scripts with safety checks

Sources: [houseSock.py:146-165](), [houseSock.py:168-178](), [houseSock.py:180-210](), [houseSock.py:211-237]()

## Device and Session Management

House manages complex state around connected devices, active Frida sessions, and concurrent script execution.

### Device Management Flow

```mermaid
graph TD
    DeviceRefresh["houseSock.refresh_device()"] --> GetDevice["houseUtil.getDevice()"]
    GetDevice --> FridaEnum["frida.enumerate_devices()"]
    FridaEnum --> USBDevices["USB Device Detection"]
    
    USBDevices --> DeviceSelect["houseSock.set_device_id()"]
    DeviceSelect --> CleanupScripts["unload_script()"]
    CleanupScripts --> SetDevice["houseUtil.setDevice()"]
    SetDevice --> DeviceGlobal["house_global.device"]
    
    DeviceGlobal --> SessionMgmt["Session Management"]
    SessionMgmt --> PackageSet["houseSock.setPackage()"]
    PackageSet --> PackageGlobal["house_global.package_name"]
    
    PackageGlobal --> ScriptExecution["Multi-script Execution"]
    ScriptExecution --> MainScript["house_global.script"]
    ScriptExecution --> MonitorScript["house_global.monitor_script"]
    ScriptExecution --> StethoScript["house_global.stetho_script"]
    ScriptExecution --> PreloadScript["house_global.preload_script"]
```

**Device Management Features:**
- **USB Device Detection**: Automatic detection of connected Android devices
- **Device Switching**: Clean device switching with script cleanup
- **Session Persistence**: Maintain state across device connections
- **Multi-device Support**: Handle multiple connected devices with selection

**Session State Management:**
- **Global State**: Centralized state management through `house_global`
- **Script Coordination**: Multiple concurrent script types (main, monitor, stetho, preload)
- **Package Context**: Application-specific context and configuration
- **Connection Health**: Device connection monitoring and error handling

Sources: [houseSock.py:87-91](), [houseSock.py:106-113](), [houseSock.py:115-121]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipfile](Pipfile)
- [README.md](README.md)
- [app.py](app.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation, setup, and initial usage of House. It provides step-by-step instructions to get House running and connected to an Android device for dynamic analysis.

For detailed information about House's capabilities and features, see [Overview](#1). For advanced configuration options, see [Configuration and Device Management](#7).

## Prerequisites

Before installing House, ensure you have the following:

1. **Python Environment**: Python 3.x with pip3 installed
2. **Android Device**: A rooted Android device with USB debugging enabled  
3. **Frida Server**: Frida server running on the target Android device
4. **USB Connection**: The Android device connected via USB to your computer

The most critical requirement is having frida-server running on your rooted Android device, as this is how House communicates with and instruments target applications.

Sources: [README.md:144-147]()

## Installation Methods

House supports multiple installation approaches depending on your preferred Python environment management.

### Method 1: Using Pipenv (Recommended)

```bash
git clone https://github.com/nccgroup/house
cd house
pip3 install -r requirements.txt
pip3 install pipenv
pipenv --python=/usr/bin/python3 install
pipenv --python=/usr/bin/python3 shell
python3 app.py <PORT>
```

### Method 2: Using virtualenv

```bash
mkvirtualenv --python=/usr/local/bin/python3 house
workon house
pip install -r requirements.txt
python app.py <PORT>
```

### Method 3: macOS Specific

```bash
git clone https://github.com/nccgroup/house
cd house
pip3 install -r requirements.txt
pip3 install pipenv
pipenv --python=/usr/local/bin/python3 install
pipenv --python=/usr/local/bin/python3 shell
python3 app.py <PORT>
```

Sources: [README.md:20-43](), [requirements.txt:1-8](), [Pipfile:8-16]()

## Core Dependencies

House requires several key Python packages for operation:

| Package | Purpose |
|---------|---------|
| `flask` | Web application framework and HTTP server |
| `flask-socketio` | Real-time WebSocket communication |
| `frida` | Dynamic instrumentation toolkit |
| `jinja2` | Template engine for script generation |
| `colored` | Terminal output formatting |
| `flask-login` | User session management |
| `ipython` | Interactive Python shell features |

Sources: [requirements.txt:1-8](), [Pipfile:8-16]()

## Starting House

### Application Startup Flow

```mermaid
graph TD
    A["python3 app.py PORT"] --> B["app.py main()"]
    B --> C["init_conf()"]
    B --> D["init_cache()"]
    B --> E["init_settings()"]
    E --> F["socketio.run()"]
    F --> G["Flask + SocketIO Server"]
    G --> H["http://127.0.0.1:PORT"]
    
    C --> I["Load ./config/hook_conf.json"]
    C --> J["Load ./config/enum_conf.json"]  
    C --> K["Load ./config/intercept_conf.json"]
    C --> L["Load ./config/monitor_conf.json"]
```

**House Application Startup Process**

The main entry point for House is the `app.py` file. When started, it performs several initialization steps:

1. **Configuration Initialization**: Loads settings from `./config/` directory JSON files
2. **Cache Setup**: Prepares the `./cache/` directory for generated Frida scripts
3. **Device Detection**: Attempts to connect to USB-connected Android device via `frida.get_usb_device()`
4. **Web Server Launch**: Starts Flask application with SocketIO support on specified port

Sources: [app.py:142-198](), [app.py:156-186]()

### Command Line Usage

```bash
python3 app.py [PORT]
```

- If no port is specified, House defaults to port 8000
- The application binds only to localhost (127.0.0.1) for security  
- Access the web interface at `http://127.0.0.1:PORT`
- DNS rebinding protection restricts access to localhost only

Sources: [app.py:189-194](), [app.py:36-42]()

## Device Connection Flow

```mermaid
sequenceDiagram
    participant User
    participant app_py["app.py"]
    participant frida_python["frida-python"]
    participant AndroidDevice["Android Device"]
    participant frida_server["frida-server"]
    
    User->>app_py: "python3 app.py PORT"
    app_py->>frida_python: "frida.get_usb_device()"
    frida_python->>AndroidDevice: "USB Device Enumeration"
    AndroidDevice->>frida_server: "Check Server Status"
    frida_server-->>AndroidDevice: "Server Running"
    AndroidDevice-->>frida_python: "Device Available"
    frida_python-->>app_py: "Device Object"
    app_py-->>User: "Device Info in Web Interface"
    
    Note over User,frida_server: "Verify with: frida-ps -U"
```

**Device Connection and Verification Process**

Sources: [app.py:123](), [README.md:67-68]()

## Web Interface Access and Routes

House exposes several HTTP routes for different functionalities:

```mermaid
graph LR
    A["Browser Request"] --> B["app.py Flask Routes"]
    
    B --> C["/"]
    B --> D["/messages"]
    B --> E["/monitor"]
    B --> F["/enum_messages"]
    B --> G["/hook_conf"]
    B --> H["/monitor_conf"]
    
    C --> I["Main Interface"]
    D --> J["Hook Messages JSON"]
    E --> K["Monitor Messages JSON"]
    F --> L["Enumeration Output"]
    G --> M["Hook Configuration"]
    H --> N["Monitor Configuration"]
```

**House HTTP Route Structure**

Key routes include:
- `/`: Main web interface with DNS rebinding protection
- `/messages`: Returns `house_global.messages` as JSON
- `/hook_conf`: Returns current hook configuration  
- `/enum_messages`: Returns enumeration results
- `/script`: Debug route for viewing generated scripts

Sources: [app.py:36-76]()

## First-Time Setup Verification

After starting House, verify the setup by checking:

1. **Web Interface Access**: Navigate to `http://127.0.0.1:PORT` in your browser
2. **Device Recognition**: Confirm that device information appears on the main page
3. **Frida Connection**: Verify that `frida-ps -U` shows processes on your device
4. **Application Detection**: Check that target applications are visible for analysis

If device information doesn't appear, try clicking the "Refresh" button or restart both House and frida-server on the device.

Sources: [README.md:72-76]()

## Configuration File Structure

House uses a structured configuration system in the `./config/` directory:

```mermaid
graph TD
    A["House Startup"] --> B["Configuration Loading"]
    
    B --> C["./config/hook_conf.json"]
    B --> D["./config/enum_conf.json"] 
    B --> E["./config/intercept_conf.json"]
    B --> F["./config/monitor_conf.json"]
    
    C --> G["house_global.hook_conf"]
    D --> H["house_global.enum_conf"]
    E --> I["house_global.inspect_conf"]
    F --> J["house_global.monitor_conf"]
    
    G --> K["Hook Settings Storage"]
    H --> L["Enumeration Preferences"]
    I --> M["Interception Rules"]
    J --> N["Monitoring Parameters"]
```

**Configuration Loading and Global State Management**

These JSON configuration files are automatically loaded during startup and stored in the `house_global` object for runtime access throughout the application.

Sources: [app.py:158-186]()

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Cannot get device | frida-server not running or USB issues | Restart frida-server and House |
| Timeout errors | Multiple USB devices connected | Use single device, restart target app |
| Frida version mismatch | Client/server version differences | Update to matching versions (≥12.8.3) |
| Connection refused | Port conflicts or firewall | Try different port, check localhost access |
| Script loading errors | Invalid configuration files | Check JSON syntax in ./config/ files |

The application includes error handling for configuration loading, displaying error messages when JSON files are malformed.

Sources: [README.md:150-157](), [app.py:164-179]()

## Next Steps

Once House is successfully running and connected to your device:

1. **Explore the Interface**: Familiarize yourself with the web GUI components
2. **Try Enumeration**: Start with class and method enumeration features  
3. **Set Up Hooks**: Practice setting up basic function hooks
4. **Review Monitoring**: Enable monitoring for common operations

For detailed usage instructions, see [Basic Usage](#2.2). For comprehensive feature documentation, see [User Interface Guide](#6).

Sources: [README.md:59-139]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipfile](Pipfile)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive installation instructions for House, including all required dependencies, system requirements, and environment setup procedures. It covers Python package dependencies, device requirements, and multiple installation methods to get House running on your system.

For information about basic usage after installation, see [Basic Usage](#2.2). For device-specific setup and connection details, see [Device Setup and Connection](#7.1).

## System Requirements

House requires the following system components to function properly:

### Hardware Requirements
- **Host System**: Linux, macOS, or Windows system with Python 3.x support
- **Target Device**: Rooted Android device with USB debugging enabled
- **USB Connection**: Reliable USB cable for device communication

### Software Requirements
- **Python**: Python 3.x (tested with Python 3.6+)
- **Frida Server**: Running on the target Android device
- **USB Debugging**: Enabled on the target device
- **ADB**: Android Debug Bridge for device communication

### Version Compatibility
House has specific version requirements for optimal functionality:

| Component | Version Requirement | Notes |
|-----------|-------------------|-------|
| Frida | >= 12.8.3 | Required for dynamic dex/jar hooking |
| frida-python | Must match frida-server | Version mismatch causes connection issues |
| flask-socketio | 4.3.2 | Pinned version for stability |

**Sources**: [README.md:56](), [README.md:146-147](), [requirements.txt:6]()

## Python Dependencies

House relies on several Python packages for its core functionality. The dependency management is handled through both `requirements.txt` and `Pipfile` for different installation methods.

### Core Dependencies

```mermaid
graph TB
    subgraph "Web Framework Layer"
        Flask["flask<br/>Main web application framework"]
        SocketIO["flask-socketio==4.3.2<br/>Real-time communication"]
        Login["flask-login<br/>User authentication"]
    end
    
    subgraph "Dynamic Analysis Layer"
        Frida["frida<br/>Dynamic instrumentation"]
        Jinja2["jinja2<br/>Script template rendering"]
    end
    
    subgraph "Utility Layer"
        Requests["requests<br/>HTTP client functionality"]
        Colored["colored<br/>Terminal output formatting"]
        IPython["ipython<br/>REPL functionality"]
    end
    
    subgraph "House Core Modules"
        AppPy["app.py"]
        HouseSock["houseSock.py"]
        HouseUtil["houseUtil.py"]
    end
    
    Flask --> AppPy
    SocketIO --> HouseSock
    Login --> AppPy
    Frida --> HouseUtil
    Jinja2 --> HouseUtil
    Requests --> HouseUtil
    Colored --> AppPy
    IPython --> HouseSock
```

### Dependency Details

| Package | Purpose | Used By |
|---------|---------|---------|
| `flask` | Main web application framework | [app.py]() |
| `flask-socketio` | Real-time WebSocket communication | [houseSock.py]() |
| `flask-login` | User session management | [app.py]() |
| `frida` | Dynamic instrumentation engine | [houseUtil.py]() |
| `jinja2` | Template rendering for scripts | [houseUtil.py]() |
| `requests` | HTTP client for external requests | [houseUtil.py]() |
| `colored` | Terminal output formatting | [houseStatic.py]() |
| `ipython` | Interactive REPL functionality | [houseSock.py]() |

**Sources**: [Pipfile:8-16](), [requirements.txt:1-8]()

## Installation Methods

House supports multiple installation approaches to accommodate different development environments and preferences.

### Method 1: Using Pipenv (Recommended)

Pipenv provides isolated virtual environments and dependency management:

```bash
git clone https://github.com/nccgroup/house
cd house
pip3 install -r requirements.txt
pip3 install pipenv
pipenv --python=/usr/bin/python3 install
pipenv --python=/usr/bin/python3 shell
python3 app.py <PORT>
```

### Method 2: Using virtualenv

Traditional virtual environment approach:

```bash
mkvirtualenv --python=/usr/local/bin/python3 house
workon house
pip install -r requirements.txt
python app.py <PORT>
```

### Method 3: macOS Specific

For macOS systems with Homebrew Python:

```bash
git clone https://github.com/nccgroup/house
cd house
pip3 install -r requirements.txt
pip3 install pipenv
pipenv --python=/usr/local/bin/python3 install
pipenv --python=/usr/local/bin/python3 shell
python3 app.py <PORT>
```

By default, House binds to `http://127.0.0.1:8000` when no port is specified.

**Sources**: [README.md:20-43]()

## Installation Flow Diagram

```mermaid
flowchart TD
    Start["Start Installation"] --> Clone["git clone https://github.com/nccgroup/house"]
    Clone --> CDHouse["cd house"]
    CDHouse --> ChooseMethod{"Choose Installation Method"}
    
    ChooseMethod -->|Pipenv| InstallPipenv["pip3 install pipenv"]
    ChooseMethod -->|virtualenv| CreateVenv["mkvirtualenv house"]
    ChooseMethod -->|Direct| InstallReqs["pip3 install -r requirements.txt"]
    
    InstallPipenv --> PipenvInstall["pipenv install"]
    PipenvInstall --> PipenvShell["pipenv shell"]
    
    CreateVenv --> WorkonVenv["workon house"]
    WorkonVenv --> VenvInstall["pip install -r requirements.txt"]
    
    InstallReqs --> DirectRun["python3 app.py PORT"]
    PipenvShell --> PipenvRun["python3 app.py PORT"]
    VenvInstall --> VenvRun["python app.py PORT"]
    
    DirectRun --> Verify["Verify Installation"]
    PipenvRun --> Verify
    VenvRun --> Verify
    
    Verify --> Success["House Running on http://127.0.0.1:PORT"]
```

**Sources**: [README.md:20-43]()

## Device Setup Requirements

House requires specific device configuration for dynamic analysis capabilities:

### Android Device Prerequisites

```mermaid
graph LR
    subgraph "Android Device Requirements"
        Root["Rooted Android Device"]
        USB["USB Debugging Enabled"]
        FridaServer["frida-server Running"]
    end
    
    subgraph "Host System Requirements"
        ADB["ADB Available"]
        FridaPython["frida-python Installed"]
        HouseApp["House Application"]
    end
    
    subgraph "Connection Verification"
        FridaPS["frida-ps -U"]
        DeviceEnum["Device Enumeration"]
        SessionEst["Session Establishment"]
    end
    
    Root --> FridaServer
    USB --> ADB
    FridaServer --> FridaPS
    ADB --> DeviceEnum
    FridaPython --> SessionEst
    HouseApp --> SessionEst
```

### Setup Checklist

1. **Root Access**: Device must be rooted to install frida-server
2. **USB Debugging**: Enable in Developer Options
3. **Frida Server**: Download and run frida-server on device
4. **Version Matching**: Ensure frida-python and frida-server versions match
5. **Single Device**: Use only one USB device to avoid conflicts

### Verification Commands

```bash
# Verify device connection
adb devices

# Verify frida-server is running
frida-ps -U

# Check frida version compatibility
frida --version
```

**Sources**: [README.md:66-68](), [README.md:146-147]()

## Troubleshooting Common Issues

### Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Cannot get device | Multiple USB devices | Use single device, restart frida-server |
| Timeout error | Multiple USB devices | Restart target application |
| Frida error | Version mismatch | Match frida-python and frida-server versions |
| Import errors | Missing dependencies | Reinstall using requirements.txt |

### Dependency Conflicts

```mermaid
graph TD
    subgraph "Common Dependency Issues"
        VersionMismatch["Frida Version Mismatch"]
        SocketIOVersion["flask-socketio Version Issues"]
        PythonVersion["Python Version Compatibility"]
    end
    
    subgraph "Resolution Steps"
        CheckVersions["Check frida --version vs frida-server"]
        PinSocketIO["Use flask-socketio==4.3.2"]
        UsePython3["Ensure Python 3.x"]
    end
    
    VersionMismatch --> CheckVersions
    SocketIOVersion --> PinSocketIO
    PythonVersion --> UsePython3
    
    CheckVersions --> Reinstall["Reinstall matching versions"]
    PinSocketIO --> ForceInstall["pip install flask-socketio==4.3.2"]
    UsePython3 --> UpdatePython["Update to Python 3.6+"]
```

**Sources**: [README.md:150-157]()

## Verification Steps

After successful installation, verify House is working correctly:

1. **Start House**: Run `python3 app.py <PORT>`
2. **Open Browser**: Navigate to `http://127.0.0.1:<PORT>`
3. **Check Device Info**: Verify device information displays on the page
4. **Test Connection**: Click `Refresh` button if device info is missing
5. **Verify Frida**: Ensure frida-server responds to commands

If verification fails:
- Restart both frida-server and House application
- Check USB connection and device authorization
- Verify frida version compatibility
- Review console output for error messages

**Sources**: [README.md:70-76](), [README.md:150-151]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This page covers the fundamental steps for starting House, connecting to Android devices, and performing basic dynamic analysis tasks. It focuses on the core workflow from application startup through device connection and initial analysis operations.

For detailed information about specific analysis features, see [Enumeration Features](#6.1), [Function Hooking and Tracing](#6.2), and [Function Interception and REPL](#6.3). For device setup requirements, see [Device Setup and Connection](#7.1).

## Starting the House Application

House is started by running the main Flask application through `app.py`. The application accepts an optional port parameter and defaults to port 8000.

```bash
python3 app.py <PORT>
```

When started, House performs several initialization steps before serving the web interface:

**Application Startup Flow**

```mermaid
graph TD
    Start["python3 app.py"] --> Main["main()"]
    Main --> InitConf["init_conf()"]
    Main --> InitCache["init_cache()"]
    Main --> LoadConfigs["Load Configuration Files"]
    LoadConfigs --> HookConf["Load hook_conf.json"]
    LoadConfigs --> EnumConf["Load enum_conf.json"] 
    LoadConfigs --> InterceptConf["Load intercept_conf.json"]
    LoadConfigs --> MonitorConf["Load monitor_conf.json"]
    Main --> InitSettings["init_settings()"]
    InitSettings --> StartServer["socketio.run(app, host, port)"]
    StartServer --> WebInterface["Web Interface Available"]
```

The application initializes global state, loads configuration files from the `./config/` directory, and starts both the Flask HTTP server and SocketIO WebSocket server for real-time communication.

Sources: [app.py:142-203](), [README.md:65-76]()

## Accessing the Web Interface

Once started, House serves a web interface that provides access to all analysis features. The application binds to localhost by default and includes DNS rebinding protection.

**Web Interface Access Flow**

```mermaid
graph LR
    Browser["Web Browser"] --> LocalhostCheck["127.0.0.1 Check"]
    LocalhostCheck --> HelloRoute["@app.route('/')"]
    HelloRoute --> RefreshFunction["refresh()"]
    RefreshFunction --> DeviceInfo["Device Information Display"]
    
    Browser --> APIRoutes["HTTP API Routes"]
    APIRoutes --> Messages["/messages"]
    APIRoutes --> Monitor["/monitor"] 
    APIRoutes --> EnumMessages["/enum_messages"]
    APIRoutes --> HookConf["/hook_conf"]
```

The main interface is accessed at `http://127.0.0.1:8000` (or the specified port). The root route includes security protection that only allows local connections to prevent DNS rebinding attacks.

Sources: [app.py:36-42](), [README.md:44](), [README.md:72]()

## Device Connection and Detection

House automatically detects connected Android devices through Frida's USB device enumeration. The device detection and connection process is managed through several key functions:

**Device Connection Workflow**

```mermaid
graph TD
    USBDevice["Android Device via USB"] --> FridaServer["frida-server Running"]
    FridaServer --> FridaDetection["frida.get_usb_device()"]
    FridaDetection --> DeviceGlobal["house_global.device"]
    DeviceGlobal --> WebDisplay["Device Info in Web Interface"]
    
    WebInterface["Web Interface"] --> RefreshButton["Refresh Button"]
    RefreshButton --> DeviceCheck["Device Detection Check"]
    DeviceCheck --> UpdateDisplay["Update Device Display"]
```

The device connection is established through `frida.get_usb_device()` calls throughout the application, with the device object stored in the global state as `house_global.device`. If device information is not displayed, users can click the Refresh button to re-attempt device detection.

Sources: [app.py:123](), [app.py:136](), [README.md:67-68](), [README.md:74-76]()

## Basic Analysis Workflow

House provides several primary analysis capabilities that follow a common pattern of script generation, deployment, and real-time feedback. The basic workflow involves selecting analysis types and target applications:

| Analysis Type | Purpose | Configuration Route | Script Generation |
|---------------|---------|-------------------|------------------|
| Enumeration | Discover classes, methods, environment | `/enum_script` | `build_enum_script()` |
| Function Hooking | Trace function calls and parameters | `/hook_script` | Template-based generation |
| Monitoring | Track system operations (File I/O, IPC) | `/monitor_conf` | JSON-configured hooks |
| Interception | Modify function arguments and returns | Interactive REPL | Dynamic script injection |

**Core Analysis Flow**

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Flask as "Flask Routes"
    participant SocketIO as "SocketIO Events"
    participant Global as "house_global"
    participant Frida as "Frida Scripts"
    participant Device as "Android Device"
    
    User->>Flask: "Select Analysis Type"
    Flask->>Global: "Update Configuration"
    User->>SocketIO: "Real-time Requests"
    SocketIO->>Global: "Generate Scripts"
    Global->>Frida: "Load Generated Scripts"
    Frida->>Device: "Inject into Target App"
    Device-->>Frida: "Runtime Messages"
    Frida-->>SocketIO: "onMessage() Callbacks"
    SocketIO-->>User: "Real-time Results"
```

The workflow involves HTTP routes for configuration management and SocketIO events for real-time script execution and result streaming.

Sources: [app.py:44-71](), [app.py:104-108](), [app.py:121-132](), [app.py:134-140]()

## Common Initial Tasks

### Package Selection and Enumeration

Before performing analysis, users typically need to identify target applications and their internal structure:

1. **Load Enumeration**: Discover all loaded classes in the target application
2. **Dex Enumeration**: Examine classes within DEX files  
3. **Method Enumeration**: List methods within specific classes

The enumeration system uses the `/enum_script` route to generate appropriate Frida scripts based on the selected enumeration option and target class patterns.

### Function Hook Setup

Function hooking involves specifying target classes and methods through the web interface:

1. Select target class and method names
2. Configure hook parameters through the `/hook` POST route
3. Generate hook scripts via `/hook_script` or `/hook_script_mini` routes
4. Deploy scripts to the target application

The hook configuration is managed through `house_global.hooks_list` and persisted in configuration files.

### Real-time Monitoring

The monitoring feature provides automated tracking of common mobile application operations:

1. Load monitor configuration from `/monitor_conf`
2. Generate monitoring scripts based on JSON templates
3. Enable auto-refresh functionality via `/AutoRefresh`
4. View results through `/monitor` endpoint

Sources: [app.py:60-66](), [app.py:78-102](), [app.py:114-132](), [README.md:78-84](), [README.md:93-115]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [houseGlobal.py](houseGlobal.py)
- [houseSock.py](houseSock.py)
- [houseUtil.py](houseUtil.py)

</details>



This document provides an overview of House's system architecture, covering the core components, their interactions, and the request processing pipeline. House is a dynamic mobile analysis tool that bridges web-based user interfaces with low-level Android application instrumentation through the Frida framework.

For information about specific user interface features, see [User Interface Guide](#6). For details about script templates and generation, see [Scripting System](#5). For device setup procedures, see [Device Setup and Connection](#7.1).

## Architecture Overview

House implements a layered architecture with clear separation between the web interface, backend processing, and mobile instrumentation layers. The system maintains persistent state through a global state manager and provides real-time communication via WebSocket connections.

```mermaid
graph TB
    subgraph "Web Interface Layer"
        Browser["Web Browser Client"]
        WebGUI["House Web GUI<br/>(HTML Templates)"]
    end
    
    subgraph "Python Backend Core"
        FlaskApp["app.py<br/>Flask Application"]
        SocketHandler["houseSock.py<br/>SocketIO Event Handlers"] 
        GlobalState["houseGlobal.py<br/>house_global State Manager"]
        UtilCore["houseUtil.py<br/>Core Utilities"]
    end
    
    subgraph "Configuration Management"
        ConfigFiles["./config/<br/>JSON Configuration Files"]
        CacheDir["./cache/<br/>Generated Scripts & Logs"]
        ScriptTemplates["./scripts/<br/>Jinja2 Templates"]
    end
    
    subgraph "Frida Integration"
        FridaPython["frida-python Library"]
        DeviceManager["device_manager"]
        SessionObjects["session objects"]
    end
    
    subgraph "Target Environment" 
        AndroidDevice["Android Device"]
        FridaServer["frida-server"]
        TargetApp["Target Application Process"]
    end
    
    Browser <--> WebGUI
    WebGUI <--> FlaskApp
    FlaskApp <--> SocketHandler
    SocketHandler <--> GlobalState
    SocketHandler <--> UtilCore
    
    GlobalState <--> ConfigFiles
    UtilCore <--> CacheDir
    UtilCore <--> ScriptTemplates
    
    UtilCore <--> FridaPython
    FridaPython <--> DeviceManager
    DeviceManager <--> SessionObjects
    SessionObjects <--> AndroidDevice
    AndroidDevice <--> FridaServer
    FridaServer <--> TargetApp
```

Sources: [app.py:23-26](), [houseGlobal.py:29-86](), [houseSock.py:23-27](), [houseUtil.py:23-24]()

## Core Component Interactions

The system's core components interact through a well-defined request-response pattern where HTTP routes and SocketIO events flow through global state management to script generation and device communication.

```mermaid
graph LR
    subgraph "Request Entry Points"
        HTTPRoutes["app.py HTTP Routes<br/>/@app.route"]
        SocketEvents["houseSock.py SocketIO Events<br/>@socketio.on"]
    end
    
    subgraph "State Management"
        HouseGlobalInstance["house_global instance<br/>(houseGlobal class)"]
        ConfigUpdate["update_conf()<br/>JSON persistence"]
    end
    
    subgraph "Script Processing"
        ScriptGeneration["Script Generation Functions<br/>build_hook_script()<br/>build_enum_script()<br/>build_monitor_script()"]
        TemplateRendering["Jinja2 Template Rendering<br/>render() function"]
        ScriptCaching["cache_script()<br/>./cache/current/"]
    end
    
    subgraph "Device Communication"
        DeviceManagement["getDevice()<br/>setDevice()"]
        ScriptExecution["load_script()<br/>session.create_script()"]
        MessageHandling["onMessage()<br/>onMonitorMessage()"]
    end
    
    HTTPRoutes --> HouseGlobalInstance
    SocketEvents --> HouseGlobalInstance
    HouseGlobalInstance --> ConfigUpdate
    HouseGlobalInstance --> ScriptGeneration
    ScriptGeneration --> TemplateRendering
    TemplateRendering --> ScriptCaching
    ScriptCaching --> DeviceManagement
    DeviceManagement --> ScriptExecution
    ScriptExecution --> MessageHandling
    MessageHandling --> SocketEvents
```

Sources: [app.py:36-141](), [houseSock.py:59-488](), [houseUtil.py:117-142](), [houseUtil.py:573-703]()

## Request Processing Pipeline

House processes user requests through a pipeline that handles both HTTP and WebSocket communications, with different paths for different types of analysis operations.

```mermaid
sequenceDiagram
    participant Browser
    participant "app.py" as Flask
    participant "houseSock.py" as Socket
    participant "house_global" as State
    participant "houseUtil.py" as Utils
    participant "Frida" as FridaLib
    participant "Android Device" as Device
    
    Note over Browser,Device: Hook Script Generation Flow
    Browser->>Socket: "@socketio.on('gen_script')"
    Socket->>State: "house_global.hooks_list = message"
    State->>Utils: "build_hook_script()"
    Utils->>Utils: "prepare_script_fragment()"
    Utils->>Utils: "render('./scripts/hook/hook_tpl.js')"
    Utils->>State: "house_global.hook_script = result"
    Socket->>Browser: "emit('update_hooks')"
    
    Note over Browser,Device: Script Loading Flow  
    Browser->>Socket: "@socketio.on('loadHookScript')"
    Socket->>Utils: "load_script()"
    Utils->>Utils: "getDevice()"
    Utils->>FridaLib: "device.attach(packagename)"
    FridaLib->>State: "house_global.session = session"
    Utils->>FridaLib: "session.create_script()"
    FridaLib->>Device: "Script injection"
    Device-->>Utils: "onMessage() callbacks"
    Utils-->>Socket: "socketio.emit()"
    Socket-->>Browser: "Real-time updates"
```

Sources: [houseSock.py:239-247](), [houseSock.py:289-306](), [houseUtil.py:823-866](), [houseUtil.py:317-459]()

## Script Management Architecture

House manages multiple types of scripts with different lifecycles and purposes. The script management system handles generation, caching, loading, and message processing for various analysis scenarios.

```mermaid
graph TD
    subgraph "Script Types in house_global"
        MainScript["script<br/>(main analysis script)"]
        HookScript["hook_script<br/>hook_script_mini"]
        EnumScript["enum_script_to_load"]
        MonitorScript["monitor_script"]
        InterceptScript["intercept_script"]
        PreloadScript["preload_script"]
        StethoScript["stetho_script_object"]
    end
    
    subgraph "Script Generation Pipeline"
        TemplateFiles["./scripts/ Templates<br/>hook_tpl.js<br/>enum_skl.js<br/>monitor_tpl.js"]
        GenerationFunctions["build_hook_script()<br/>build_enum_script()<br/>build_monitor_script()"]
        JinjaRendering["render() with context"]
        CacheStorage["./cache/current/<br/>hook_script.js<br/>enum_script.js<br/>monitor_script.js"]
    end
    
    subgraph "Script Object Lifecycle"
        SessionCreation["session.create_script()"]
        MessageBinding["script.on('message', handler)"]
        ScriptLoading["script.load()"]
        MessageProcessing["onMessage()<br/>onMonitorMessage()"]
        ScriptUnloading["script.unload()"]
    end
    
    TemplateFiles --> GenerationFunctions
    GenerationFunctions --> JinjaRendering
    JinjaRendering --> MainScript
    JinjaRendering --> CacheStorage
    MainScript --> SessionCreation
    SessionCreation --> MessageBinding
    MessageBinding --> ScriptLoading
    ScriptLoading --> MessageProcessing
    MessageProcessing --> ScriptUnloading
```

Sources: [houseGlobal.py:31-46](), [houseUtil.py:573-649](), [houseUtil.py:823-866](), [houseUtil.py:916-934]()

## Global State Management

The `house_global` instance serves as the central state repository, managing device connections, script objects, configuration data, and message queues.

| State Category | Key Attributes | Purpose |
|----------------|----------------|---------|
| Device Management | `device`, `device_manager`, `session` | Frida device connections and sessions |
| Script Objects | `script`, `monitor_script_object`, `stetho_script_object` | Active Frida script instances |
| Configuration | `hook_conf`, `enum_conf`, `monitor_conf`, `preload_conf` | Analysis configuration data |
| Message Queues | `messages`, `monitor_message`, `enum_messages` | Real-time analysis results |
| Script Content | `hook_script`, `enum_script_to_load`, `monitor_script` | Generated JavaScript code |

```mermaid
graph TB
    subgraph "houseGlobal Class Structure"
        DeviceState["Device State<br/>device: Device<br/>session: Session<br/>device_manager: DeviceManager"]
        ScriptState["Script Objects<br/>script: Script<br/>monitor_script_object: Script<br/>stetho_script_object: Script<br/>preload_script_object: Script"]
        ConfigState["Configuration Objects<br/>hook_conf: dict<br/>enum_conf: dict<br/>monitor_conf: dict<br/>preload_conf: dict"]
        MessageState["Message Queues<br/>messages: list<br/>monitor_message: dict<br/>enum_messages: list<br/>monitor_queue: set"]
        PackageState["Target Package<br/>packagename: str<br/>hooks_list: list"]
    end
    
    subgraph "Persistence Layer"
        ConfigFiles["JSON Configuration Files<br/>./config/hook_conf.json<br/>./config/enum_conf.json<br/>./config/monitor_conf.json"]
        CacheFiles["Cache Files<br/>./cache/current/<br/>./cache/log/"]
    end
    
    ConfigState <--> ConfigFiles
    ScriptState <--> CacheFiles
    MessageState <--> CacheFiles
```

Sources: [houseGlobal.py:29-83](), [houseUtil.py:117-142](), [houseUtil.py:153-177]()

## Device Communication Layer

House communicates with Android devices through the Frida framework, managing device enumeration, process attachment, and script injection with proper error handling and process lifecycle management.

```mermaid
graph TB
    subgraph "Device Discovery"
        GetDevice["getDevice()<br/>frida.get_device_manager()"]
        EnumerateDevices["device_manager.enumerate_devices()"]
        DeviceSelection["Device Selection Logic<br/>remote_device_list filtering"]
    end
    
    subgraph "Process Management"
        ProcessAttach["Process Attachment<br/>device.attach(packagename)"]
        ProcessSpawn["Process Spawning<br/>device.spawn([packagename])"]
        ProcessResume["device.resume(pid)"]
        ExceptionHandling["ProcessNotFoundError handling"]
    end
    
    subgraph "Script Injection"
        ScriptCreation["session.create_script(js_code)"]
        MessageBinding["script.on('message', callback)"]
        ScriptLoad["script.load()"]
        MessagePost["script.post(data)"]
    end
    
    subgraph "Message Processing"
        OnMessage["onMessage(message, data)"]
        OnMonitorMessage["onMonitorMessage(message, data)"]
        SocketEmit["socketio.emit() to browser"]
        StateUpdate["house_global state updates"]
    end
    
    GetDevice --> EnumerateDevices
    EnumerateDevices --> DeviceSelection
    DeviceSelection --> ProcessAttach
    ProcessAttach --> ExceptionHandling
    ExceptionHandling --> ProcessSpawn
    ProcessSpawn --> ProcessResume
    ProcessAttach --> ScriptCreation
    ScriptCreation --> MessageBinding
    MessageBinding --> ScriptLoad
    ScriptLoad --> OnMessage
    OnMessage --> SocketEmit
    OnMessage --> StateUpdate
```

Sources: [houseUtil.py:221-260](), [houseUtil.py:823-866](), [houseUtil.py:317-459](), [houseUtil.py:262-315]()

---

# Page: Core Application Flow

# Core Application Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [houseGlobal.py](houseGlobal.py)
- [houseSock.py](houseSock.py)

</details>



This document explains how House's Flask application, SocketIO communication layer, and global state management work together to provide a unified web-based interface for dynamic mobile analysis. It covers the initialization sequence, request processing pipeline, and the coordination between HTTP routes and real-time WebSocket events.

For information about the script generation and deployment process, see [Script Management System](#3.3). For details about the SocketIO event system and message handling, see [Real-time Communication](#3.2).

## Application Initialization and Startup

House follows a structured initialization sequence that sets up the Flask application, SocketIO server, global state management, and configuration loading.

### Initialization Flow

```mermaid
flowchart TD
    A["main()"] --> B["init_conf()"]
    B --> C["init_cache()"]
    C --> D["Load Configuration Files"]
    D --> E["hook_conf.json"]
    D --> F["enum_conf.json"]
    D --> G["intercept_conf.json"]
    D --> H["monitor_conf.json"]
    E --> I["init_settings()"]
    F --> I
    G --> I
    H --> I
    I --> J["socketio.run(app)"]
    J --> K["Flask Server Running"]
    
    subgraph "Global State"
        L["house_global = houseGlobal()"]
        M["app = Flask(__name__)"]
        N["socketio = SocketIO(app)"]
    end
    
    L --> A
    M --> A
    N --> A
```

**Application Startup Sequence**

The application starts through the `main()` function in [app.py:142-203](), which executes the following initialization steps:

1. **Configuration Initialization**: Calls `init_conf()` and `init_cache()` to prepare directories and configuration files
2. **Configuration Loading**: Loads JSON configuration files for different analysis types:
   - `hook_conf.json` for function hooking settings
   - `enum_conf.json` for enumeration parameters
   - `intercept_conf.json` for function interception configuration
   - `monitor_conf.json` for monitoring switches and settings
3. **Settings Initialization**: Calls `init_settings()` to prepare the runtime environment
4. **Server Launch**: Starts the SocketIO server with Flask app on `127.0.0.1:8000` (or specified port)

Sources: [app.py:142-203](), [houseGlobal.py:29-96]()

### Global State Management Architecture

House uses a centralized global state management pattern through the `houseGlobal` class that maintains all application state.

```mermaid
classDiagram
    class houseGlobal {
        +session: Session
        +device: Device
        +packagename: str
        +script: Script
        +stetho_script_object: Script
        +monitor_script_object: Script
        +preload_script_object: Script
        +messages: list
        +monitor_message: dict
        +enum_messages: list
        +hooks_list: list
        +hook_conf: dict
        +enum_conf: dict
        +inspect_conf: dict
        +monitor_conf: dict
        +preload_conf: dict
    }
    
    class Flask_App {
        +route() methods
        +template rendering
    }
    
    class SocketIO_Server {
        +event handlers
        +real-time communication
    }
    
    houseGlobal ||--|| Flask_App : "shared state"
    houseGlobal ||--|| SocketIO_Server : "shared state"
    Flask_App ||--|| SocketIO_Server : "same process"
```

The `house_global` instance serves as the single source of truth for:
- **Device Management**: Current Frida device and session objects
- **Script State**: Active scripts for different analysis types (main, monitor, stetho, preload)
- **Configuration**: User settings for hooking, enumeration, monitoring, and interception
- **Message Queues**: Real-time messages from instrumented applications
- **Analysis Results**: Hook messages, enumeration results, and intercept data

Sources: [houseGlobal.py:29-86]()

## Request Processing Architecture

House implements a dual-channel request processing system using both HTTP routes and SocketIO events to handle different types of user interactions.

### HTTP Routes vs SocketIO Events

```mermaid
flowchart LR
    subgraph "Client Browser"
        A["HTTP Requests"]
        B["SocketIO Events"]
    end
    
    subgraph "Flask Application"
        C["@app.route handlers"]
        D["@socketio.on handlers"]
    end
    
    subgraph "Processing Layer"
        E["house_global state"]
        F["houseUtil functions"]
        G["Configuration files"]
    end
    
    subgraph "Backend Services"
        H["Frida Scripts"]
        I["Android Device"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    H --> I
    
    I -.->|"Real-time feedback"| D
    D -.->|"SocketIO emit"| B
```

**HTTP Routes** ([app.py:36-141]()) handle:
- Configuration retrieval (`/hook_conf`, `/monitor_conf`, `/preload_conf`)
- Message polling (`/messages`, `/monitor`, `/enum_messages`)
- Script content access (`/script`, `/hook_script`, `/enum_script`)
- Basic operations (`/hook_clear`, `/package`)
- Debug endpoints for development

**SocketIO Events** ([houseSock.py:59-488]()) handle:
- Real-time device management (`refresh_device`, `set_device_id`)
- Interactive script loading (`loadHookScript`, `loadEnumScript`)
- Configuration updates (`setEnumConfig`, `genIntercept`)
- Live monitoring (`get_monitor_message`, `loadMonitor`)
- Authentication and session management

Sources: [app.py:36-141](), [houseSock.py:59-488]()

## Authentication and Session Management

House implements a token-based authentication system for SocketIO connections while allowing local HTTP access without authentication.

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client as "Web Browser"
    participant Flask as "Flask App"
    participant SocketIO as "SocketIO Handler"
    participant Auth as "Authentication System"
    
    Client->>Flask: "HTTP GET /"
    Flask->>Flask: "Check remote_addr == 127.0.0.1"
    Flask->>Client: "Return page with random_token"
    
    Client->>SocketIO: "connect to /eventBus"
    SocketIO->>Client: "emit('log', 'Connected')"
    
    Client->>SocketIO: "authentication event with uuid"
    SocketIO->>Auth: "hmac.compare_digest(uuid, random_token)"
    Auth->>SocketIO: "Authentication result"
    
    alt Authentication Success
        SocketIO->>Auth: "login_user(User(uuid))"
        SocketIO->>Client: "emit('authenticated..')"
    else Authentication Failed
        SocketIO->>Client: "emit('auth_failed..')"
    end
```

**Authentication Components**:

1. **Random Token Generation**: Each session gets a unique UUID token [houseGlobal.py:96]()
2. **Local Access Control**: HTTP routes only accept connections from `127.0.0.1` [app.py:38-42]()
3. **SocketIO Authentication**: Uses HMAC token comparison for WebSocket connections [houseSock.py:64-72]()
4. **Decorator Protection**: `@authenticated_only` decorator protects sensitive SocketIO events [houseSock.py:50-57]()

Sources: [houseGlobal.py:96](), [app.py:38-42](), [houseSock.py:50-72]()

## Configuration and State Coordination

House coordinates between multiple configuration sources and maintains consistency across HTTP and SocketIO interfaces.

### Configuration Management Flow

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        A["./config/hook_conf.json"]
        B["./config/enum_conf.json"]
        C["./config/intercept_conf.json"]
        D["./config/monitor_conf.json"]
    end
    
    subgraph "Global State"
        E["house_global.hook_conf"]
        F["house_global.enum_conf"]
        G["house_global.inspect_conf"]
        H["house_global.monitor_conf"]
        I["house_global.preload_conf"]
    end
    
    subgraph "Access Points"
        J["HTTP: /hook_conf"]
        K["HTTP: /monitor_conf"]
        L["SocketIO: setEnumConfig"]
        M["SocketIO: genIntercept"]
    end
    
    subgraph "Persistence"
        N["update_conf()"]
        O["Cache files"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> J
    H --> K
    F --> L
    G --> M
    
    L --> N
    M --> N
    N --> O
```

**Configuration Coordination**:

1. **Startup Loading**: Configuration files are loaded during initialization [app.py:158-186]()
2. **Runtime Updates**: SocketIO events can modify configuration in real-time
3. **HTTP Access**: Routes provide read access to current configuration state
4. **Persistence**: `update_conf()` function saves changes back to JSON files
5. **State Consistency**: All interfaces read from the same `house_global` instance

The system ensures that configuration changes made through SocketIO events are immediately reflected in HTTP route responses and persisted to disk for future sessions.

Sources: [app.py:158-186](), [houseSock.py:123-136](), [houseSock.py:432-441]()

## Error Handling and Message Flow

House implements a comprehensive error handling system that captures exceptions from different layers and provides feedback through both HTTP and SocketIO channels.

### Error Propagation Pattern

```mermaid
flowchart TD
    subgraph "Execution Layers"
        A["SocketIO Event Handler"]
        B["houseUtil Functions"]
        C["Frida Script Loading"]
        D["Android Device Communication"]
    end
    
    subgraph "Error Capture Points"
        E["try/catch in SocketIO handlers"]
        F["Exception objects in house_global"]
        G["Error messages in queues"]
    end
    
    subgraph "User Feedback"
        H["SocketIO emit error events"]
        I["HTTP error responses"]
        J["UI error displays"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D -.->|"Exception"| C
    C -.->|"Exception"| B
    B -.->|"Exception"| A
    
    A --> E
    E --> F
    F --> G
    G --> H
    G --> I
    H --> J
    I --> J
```

**Error Handling Examples**:
- Script loading failures are caught and emitted as SocketIO events [houseSock.py:298-306]()
- Device communication errors are stored in global state variables
- HTTP routes return error messages when operations fail [app.py:88-89]()
- Exception details are preserved for debugging while user-friendly messages are displayed

Sources: [houseSock.py:298-306](), [houseSock.py:317-323](), [app.py:88-89]()

---

# Page: Real-time Communication

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseGlobal.py](houseGlobal.py)
- [houseSock.py](houseSock.py)

</details>



This document covers House's real-time communication system, which enables bidirectional communication between the web interface and the Python backend. The system is built on SocketIO and provides authenticated real-time updates for dynamic analysis operations, script execution results, and device monitoring.

For information about the overall system architecture, see [System Architecture](#3). For details about script management and execution, see [Script Management System](#3.3).

## SocketIO Architecture

House implements real-time communication using Flask-SocketIO, which provides WebSocket-based bidirectional communication between the browser client and Python server. The system is initialized in the global application context and manages multiple concurrent analysis sessions.

```mermaid
graph TB
    Browser["Browser Client"]
    
    subgraph "Flask Application Layer"
        FlaskApp["app (Flask instance)"]
        SocketIOServer["socketio (SocketIO instance)"]
    end
    
    subgraph "Global State Management"
        HouseGlobal["house_global (houseGlobal instance)"]
        GlobalState["Global State Variables<br/>• session<br/>• device<br/>• script objects<br/>• messages"]
    end
    
    subgraph "Authentication Layer"
        LoginManager["login_manager (LoginManager)"]
        SessionUser["session_user (User instance)"]
        RandomToken["random_token (UUID)"]
    end
    
    subgraph "Event Handler Layer"
        AuthDecorator["@authenticated_only decorator"]
        EventHandlers["SocketIO Event Handlers<br/>• sock_connect<br/>• sock_auth<br/>• device management<br/>• script operations"]
    end
    
    Browser <--> SocketIOServer
    SocketIOServer --> FlaskApp
    SocketIOServer --> EventHandlers
    EventHandlers --> AuthDecorator
    AuthDecorator --> SessionUser
    SessionUser --> LoginManager
    LoginManager --> RandomToken
    EventHandlers --> HouseGlobal
    HouseGlobal --> GlobalState
```

**SocketIO Initialization and Configuration**

The SocketIO server is configured with Flask integration and operates in synchronous mode for reliable message delivery during analysis operations.

Sources: [houseGlobal.py:88-96]()

## Authentication System

House implements a token-based authentication system for SocketIO connections. Each server instance generates a unique UUID token that clients must provide to establish authenticated connections.

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant SocketIO as "SocketIO Server"
    participant Auth as "Authentication System"
    participant LoginMgr as "login_manager"
    
    Client->>SocketIO: "connect to /eventBus"
    SocketIO->>Client: "emit('log', 'Connected')"
    
    Client->>SocketIO: "emit('authentication', {uuid: token})"
    SocketIO->>Auth: "sock_auth(msg)"
    Auth->>Auth: "hmac.compare_digest(uuid, random_token)"
    
    alt "Valid Token"
        Auth->>LoginMgr: "login_user(User(uuid))"
        Auth->>Client: "emit('authenticated..')"
    else "Invalid Token"
        Auth->>Client: "emit('auth_failed..')"
    end
    
    Note over Client,LoginMgr: "All subsequent events require authentication"
```

**Authentication Components**

| Component | Purpose | Location |
|-----------|---------|----------|
| `User` class | Represents authenticated session user | [houseSock.py:33-39]() |
| `session_user` | Global user instance with random token | [houseSock.py:41]() |
| `random_token` | UUID-based authentication token | [houseGlobal.py:96]() |
| `authenticated_only` | Decorator for protected event handlers | [houseSock.py:50-57]() |
| `sock_auth` | Authentication event handler | [houseSock.py:63-72]() |

Sources: [houseSock.py:33-72](), [houseGlobal.py:91-96]()

## Event Handler Categories

House organizes SocketIO event handlers into functional categories, each responsible for different aspects of the dynamic analysis workflow. All event handlers except connection and authentication require the `@authenticated_only` decorator.

```mermaid
graph LR
    subgraph "Device Management Events"
        RefreshDevice["refresh_device"]
        SetDeviceId["set_device_id"]
        SetPackage["setPackage"]
    end
    
    subgraph "Script Operation Events"
        LoadHookScript["loadHookScript"]
        LoadEnumScript["loadEnumScript"]
        GenScript["gen_script"]
        UnloadScript["unload_script"]
    end
    
    subgraph "Analysis Events"
        DoInspect["doInspect"]
        GenIntercept["genIntercept"]
        LoadIntercept["load_intercept_script"]
        InterceptParam["intercept_param"]
    end
    
    subgraph "Monitoring Events"
        LoadMonitor["loadMonitor"]
        UnloadMonitor["unloadMonitor"]
        GetMonitorMessage["get_monitor_message"]
        EnableAutoRefresh["enableAutoRefresh"]
    end
    
    subgraph "Configuration Events"
        SetEnumConfig["setEnumConfig"]
        RunPreload["runpreload"]
        EndPreload["endpreload"]
    end
    
    subgraph "History and Cache Events"
        GetEnumHistory["get_enum_history"]
        GetHooksHistory["get_hooks_history"]
        SaveScript["save_script"]
        DeleteScript["deleteScript"]
    end
```

**Event Handler Function Mapping**

| Event Name | Handler Function | Purpose |
|------------|------------------|---------|
| `refresh_device` | `refresh_device()` | Enumerate available Frida devices |
| `set_device_id` | `set_device(msg)` | Select target device for analysis |
| `loadHookScript` | `doLoadHook(message)` | Load and execute hook script |
| `loadEnumScript` | `doLoadEnum(message)` | Load and execute enumeration script |
| `doInspect` | `doInspect(message)` | Inspect class methods and signatures |
| `genIntercept` | `genIntercept(message)` | Generate interception script |
| `loadMonitor` | `doloadMonitor(monitor_message)` | Start monitoring with configuration |
| `get_monitor_message` | `get_monitor_message()` | Retrieve monitoring results |

Sources: [houseSock.py:87-488]()

## Message Flow Patterns

House implements several distinct message flow patterns for different types of real-time communication, each optimized for specific use cases in dynamic analysis.

```mermaid
graph TB
    subgraph "Request-Response Pattern"
        ClientReq["Client Request<br/>(get_enum_history)"]
        ServerProc["Server Processing<br/>(make_tree, render_template)"]
        ServerResp["Server Response<br/>(emit update_enum_history)"]
        
        ClientReq --> ServerProc
        ServerProc --> ServerResp
    end
    
    subgraph "Script Execution Pattern"
        ScriptLoad["Script Load Request<br/>(loadHookScript)"]
        ScriptGen["Script Generation<br/>(build_hook_script)"]
        FridaExec["Frida Execution<br/>(load_script)"]
        ResultStream["Result Streaming<br/>(onMessage callbacks)"]
        
        ScriptLoad --> ScriptGen
        ScriptGen --> FridaExec
        FridaExec --> ResultStream
    end
    
    subgraph "Real-time Update Pattern"
        MonitorStart["Monitor Start<br/>(loadMonitor)"]
        ContinuousData["Continuous Data<br/>(house_global.monitor_message)"]
        AutoRefresh["Auto Refresh<br/>(monitor_refresh flag)"]
        ClientUpdate["Client Updates<br/>(emit update_monitor_message)"]
        
        MonitorStart --> ContinuousData
        ContinuousData --> AutoRefresh
        AutoRefresh --> ClientUpdate
    end
    
    subgraph "Interactive Pattern"
        InterceptTrigger["Intercept Trigger<br/>(method call in target app)"]
        ServerNotify["Server Notification<br/>(emit new_intercept)"]
        UserInput["User Input<br/>(intercept_param)"]
        ScriptPost["Script Post<br/>(script.post)"]
        
        InterceptTrigger --> ServerNotify
        ServerNotify --> UserInput
        UserInput --> ScriptPost
    end
```

**Message Flow Implementation Details**

The system uses different approaches for handling various types of real-time data:

- **Synchronous Operations**: Device selection, configuration updates
- **Asynchronous Script Execution**: Hook loading, enumeration with callback-based result handling  
- **Continuous Monitoring**: Auto-refresh mechanisms for monitoring data
- **Interactive Sessions**: Intercept-modify-continue workflows with user input

Sources: [houseSock.py:146-488]()

## Real-time Data Updates

House maintains several categories of real-time data that are continuously updated and synchronized between the server and client through SocketIO events.

```mermaid
graph TB
    subgraph "Global State Data Sources"
        Messages["house_global.messages<br/>(Hook Results)"]
        MonitorMsg["house_global.monitor_message<br/>(Monitoring Data)"]
        EnumMsg["house_global.enum_messages<br/>(Enumeration Results)"]
        InterceptState["house_global.new_intercept<br/>(Intercept Status)"]
    end
    
    subgraph "Real-time Update Mechanisms"
        HookUpdates["Hook Message Updates<br/>emit('new_hook_message')"]
        MonitorUpdates["Monitor Updates<br/>emit('update_monitor_message')"]
        EnumUpdates["Enumeration Updates<br/>emit('update_enum_messages')"]
        InterceptUpdates["Intercept Updates<br/>emit('new_intercept')"]
    end
    
    subgraph "Client State Synchronization"
        AutoRefresh["Auto Refresh Logic<br/>(monitor_refresh flag)"]
        MessageQueues["Message Queues<br/>(monitor_queue set)"]
        StateFlags["State Flags<br/>(new_hookmsg, new_intercept)"]
    end
    
    Messages --> HookUpdates
    MonitorMsg --> MonitorUpdates
    EnumMsg --> EnumUpdates
    InterceptState --> InterceptUpdates
    
    HookUpdates --> AutoRefresh
    MonitorUpdates --> MessageQueues
    EnumUpdates --> StateFlags
    InterceptUpdates --> StateFlags
```

**Real-time Data Categories**

| Data Type | Global Variable | Update Event | Purpose |
|-----------|----------------|--------------|---------|
| Hook Messages | `house_global.messages` | `new_hook_message` | Function call traces and results |
| Monitor Data | `house_global.monitor_message` | `update_monitor_message` | File I/O, HTTP, SQL monitoring |
| Enumeration Results | `house_global.enum_messages` | `update_enum_messages` | Class and method discovery |
| Intercept Events | `house_global.new_intercept_msg` | `new_intercept` | Function interception triggers |
| Environment Info | `house_global.env_conf` | `update_env_info` | Application environment data |

**Update Frequency Control**

House implements automatic refresh control for high-frequency monitoring data:

- `enableAutoRefresh`: Enables continuous monitoring updates
- `diableAutoRefresh`: Disables automatic updates to reduce overhead  
- `monitor_queue`: Tracks new monitoring events since last client update
- Message clearing functions: `clear_hookMessage`, `clear_monitorMessage`, `clear_EnumMessage`

Sources: [houseGlobal.py:50-84](), [houseSock.py:76-84](), [houseSock.py:138-283]()

---

# Page: Script Management System

# Script Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseGlobal.py](houseGlobal.py)
- [houseStatic.py](houseStatic.py)
- [houseUtil.py](houseUtil.py)

</details>



## Purpose and Scope

The Script Management System is responsible for generating, caching, loading, and managing JavaScript code that gets injected into target Android applications via Frida. This system handles multiple types of analysis scripts including hooks, monitors, enumeration, and interception scripts, converting Jinja2 templates into executable JavaScript code based on user configurations.

For information about how these scripts are triggered via the web interface, see [Real-time Communication](#3.2). For details about the JavaScript templates themselves, see [Scripting System](#5).

## Script Lifecycle Overview

The script management system follows a well-defined lifecycle from template to deployment:

```mermaid
graph TD
    A["User Configuration"] --> B["Template Selection"]
    B --> C["Context Building"]
    C --> D["Jinja2 Rendering"]
    D --> E["Script Caching"]
    E --> F["Frida Deployment"]
    F --> G["Message Handling"]
    G --> H["Script Unloading"]
    
    I["./config/*.json"] --> A
    J["./scripts/*.js"] --> B
    K["houseUtil.prepare_*_fragment()"] --> C
    L["houseUtil.render()"] --> D
    M["./cache/current/*.js"] --> E
    N["house_global.session.create_script()"] --> F
    O["onMessage()"] --> G
    P["unload_script()"] --> H
```

**Sources:** [houseUtil.py:461-465](), [houseUtil.py:823-867](), [houseUtil.py:916-935]()

## Script Types and Management

House manages five distinct types of scripts, each with its own lifecycle and purpose:

| Script Type | Global Variable | Object Reference | Purpose |
|-------------|----------------|------------------|---------|
| Main Hook | `hook_script` | `script` | Primary method hooking and tracing |
| Monitor | `monitor_script` | `monitor_script_object` | System call and API monitoring |
| Enumeration | `enum_script_to_load` | N/A | Class and method discovery |
| Intercept | `intercept_script` | N/A | Method interception and REPL |
| Preload | `preload_script` | `preload_script_object` | SSL stripping and Stetho injection |
| Stetho | N/A | `stetho_script_object` | Chrome DevTools integration |

```mermaid
graph TB
    subgraph "Script Objects in house_global"
        A["script"]
        B["monitor_script_object"] 
        C["stetho_script_object"]
        D["preload_script_object"]
    end
    
    subgraph "Generated Script Content"
        E["hook_script"]
        F["monitor_script"]
        G["preload_script"]
        H["enum_script_to_load"]
        I["intercept_script"]
    end
    
    subgraph "Builder Functions"
        J["build_hook_script()"]
        K["build_monitor_script()"] 
        L["build_enum_script()"]
        M["run_preload_script()"]
    end
    
    J --> E
    K --> F
    L --> H
    M --> G
    
    E --> A
    F --> B
    G --> D
```

**Sources:** [houseGlobal.py:36-46](), [houseUtil.py:574-612](), [houseUtil.py:661-692](), [houseUtil.py:694-703]()

## Template Rendering System

The script generation process uses Jinja2 templating to create customized JavaScript code:

```mermaid
graph LR
    subgraph "Template Files"
        A["./scripts/hook/hook_tpl.js"]
        B["./scripts/enum/enum_skl.js"]
        C["./scripts/monitor/monitor_tpl.js"]
        D["./scripts/intercept/intercept.js"]
    end
    
    subgraph "Context Building"
        E["prepare_script_fragment()"]
        F["prepare_monitor_fragment()"]
        G["Configuration Data"]
    end
    
    subgraph "Rendering Engine"
        H["render()"]
        I["jinja2.Environment"]
    end
    
    subgraph "Generated Scripts"
        J["JavaScript Code"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    
    E --> H
    F --> H
    G --> H
    
    H --> I
    I --> J
```

The `render()` function creates a Jinja2 environment and processes templates with context data:

```mermaid
sequenceDiagram
    participant U as "User Request"
    participant B as "build_*_script()"
    participant P as "prepare_*_fragment()"
    participant R as "render()"
    participant J as "Jinja2"
    participant C as "cache_script()"
    
    U->>B: Script Generation Request
    B->>P: Build Context for Each Target
    P->>R: Template Path + Context
    R->>J: Load Template + Render
    J->>R: Generated JavaScript
    R->>B: Script Fragment
    B->>C: Complete Script
    C->>U: Cached Script Ready
```

**Sources:** [houseUtil.py:461-465](), [houseUtil.py:468-500](), [houseUtil.py:502-521]()

## Script Fragment System

House uses a fragment-based approach for building complex scripts, particularly for hooking:

```mermaid
graph TD
    subgraph "Hook Configuration"
        A["house_global.hook_conf['hooks_list']"]
    end
    
    subgraph "Fragment Types"
        B["Basic Java Hooks"]
        C["Native Library Hooks"] 
        D["Dynamic Load Hooks"]
    end
    
    subgraph "Fragment Templates"
        E["./scripts/hook/hook_frag.js"]
        F["./scripts/hook/native_hook_frag.js"]
        G["./scripts/hook/hook_dyload_frag.js"]
    end
    
    subgraph "Assembly Process"
        H["build_hook_script()"]
        I["build_dyload_script()"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    C --> F
    D --> G
    
    E --> H
    F --> H
    G --> I
    I --> H
```

Dynamic loading support allows hooking classes that aren't loaded at startup:

**Sources:** [houseUtil.py:574-612](), [houseUtil.py:536-556](), [houseUtil.py:522-535]()

## Caching and Persistence System

Scripts are cached in the filesystem for persistence and debugging:

```mermaid
graph TB
    subgraph "Cache Directories"
        A["./cache/current/"]
        B["./cache/hook/"]
        C["./cache/enum/"]
        D["./cache/log/"]
    end
    
    subgraph "Cache Files"
        E["enum_script.js"]
        F["hook_script.js"] 
        G["hook_script_mini.js"]
        H["intercept_script.js"]
        I["monitor_script.js"]
        J["preload_script.js"]
    end
    
    subgraph "Cache Functions"
        K["cache_script()"]
        L["init_cache()"]
    end
    
    A --> E
    A --> F
    A --> G  
    A --> H
    A --> I
    A --> J
    
    K --> A
    L --> A
    L --> B
    L --> C
    L --> D
```

The `cache_script()` function handles different script types with a switch-based approach:

**Sources:** [houseUtil.py:153-177](), [houseUtil.py:56-80]()

## Configuration Management

Script generation relies on configuration files that persist user settings:

| Configuration File | Purpose | Associated Scripts |
|-------------------|---------|-------------------|
| `hook_conf.json` | Method hooks and targets | Hook scripts |
| `enum_conf.json` | Class enumeration settings | Enumeration scripts |
| `intercept_conf.json` | Method interception targets | Intercept scripts |
| `monitor_conf.json` | Monitoring switches | Monitor scripts |
| `preload_conf.json` | Preload module settings | Preload scripts |
| `env_conf.json` | Environment information | Environment scripts |

```mermaid
graph LR
    subgraph "Configuration Files"
        A["./config/hook_conf.json"]
        B["./config/enum_conf.json"] 
        C["./config/monitor_conf.json"]
        D["./config/preload_conf.json"]
    end
    
    subgraph "Global Configuration Objects"
        E["house_global.hook_conf"]
        F["house_global.enum_conf"]
        G["house_global.monitor_conf"] 
        H["house_global.preload_conf"]
    end
    
    subgraph "Management Functions"
        I["init_conf()"]
        J["update_conf()"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    I --> A
    I --> B
    I --> C
    I --> D
    
    J --> A
    J --> B
    J --> C
    J --> D
```

**Sources:** [houseUtil.py:31-54](), [houseUtil.py:117-142](), [houseGlobal.py:67-82]()

## Script Loading and Deployment

The deployment system handles process attachment, script injection, and message routing:

```mermaid
sequenceDiagram
    participant C as "Client Request"
    participant L as "load_script()"
    participant D as "house_global.device"
    participant S as "house_global.session"
    participant F as "Frida Script Object"
    participant T as "Target Process"
    
    C->>L: Load Script Request
    L->>D: get_process() or spawn()
    D->>S: attach(package_name)
    S->>F: create_script(script_content)
    F->>F: on('message', onMessage)
    F->>F: load()
    F->>T: Inject JavaScript
    T->>F: Runtime Messages
    F->>L: onMessage Callback
    L->>C: Emit to SocketIO
```

The system handles different deployment scenarios:
- **Attach to running process**: Uses `device.get_process()` and `device.attach()`
- **Spawn new process**: Uses `device.spawn()` for apps not currently running  
- **Spawn gating**: Uses `device.enable_spawn_gating()` for startup hooking

**Sources:** [houseUtil.py:823-867](), [houseUtil.py:869-908](), [houseUtil.py:743-804]()

## Message Handling System

Scripts communicate back to House through a structured message system:

```mermaid
graph TD
    subgraph "Message Types"
        A["Hook Messages (-hoo00ook-)"]
        B["Enumeration Messages (-enumMmMmMmMm-)"]
        C["Intercept Messages (-t1m3f0rm1tm-)"]
        D["Environment Messages (t3llm3mor3ab0ut1t)"]
        E["Monitor Messages (JSON payload)"]
    end
    
    subgraph "Message Handlers"
        F["onMessage()"]
        G["onMonitorMessage()"]
    end
    
    subgraph "Processing Functions"
        H["Parse JSON payload"]
        I["Escape HTML content"]
        J["Store in global arrays"]
        K["Emit to SocketIO"]
    end
    
    A --> F
    B --> F
    C --> F  
    D --> F
    E --> G
    
    F --> H
    G --> H
    H --> I
    I --> J
    J --> K
```

Message parsing uses delimiter strings to identify different message types and extract structured data for display in the web interface.

**Sources:** [houseUtil.py:317-459](), [houseUtil.py:262-315]()

## Script State Management

The global state system tracks active scripts and their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Unloaded
    Unloaded --> Generated: build_*_script()
    Generated --> Cached: cache_script()
    Cached --> Loading: load_script()
    Loading --> Loaded: script.load()
    Loaded --> Active: Message handling
    Active --> Unloading: unload_script()
    Unloading --> Unloaded: script.unload()
    
    Active --> Active: onMessage callbacks
```

The `unload_script()` function properly cleans up different script types and handles the transition back to unloaded state.

**Sources:** [houseUtil.py:916-935](), [houseGlobal.py:29-86]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [houseGlobal.py](houseGlobal.py)
- [houseSock.py](houseSock.py)
- [houseStatic.py](houseStatic.py)
- [houseUtil.py](houseUtil.py)

</details>



This document provides detailed documentation of the main Python modules that constitute House's backend architecture. These core components handle web serving, real-time communication, global state management, device interaction, and utility functions that enable dynamic mobile analysis.

For information about the web user interface, see [User Interface Guide](#6). For system architecture concepts, see [System Architecture](#3).

## Overview

House's backend is structured around five primary Python modules that work together to provide a complete dynamic analysis platform:

```mermaid
graph TB
    subgraph "Core Python Modules"
        app["app.py<br/>Flask Application"]
        houseGlobal["houseGlobal.py<br/>Global State"]
        houseSock["houseSock.py<br/>SocketIO Events"]
        houseUtil["houseUtil.py<br/>Utilities & Logic"]
        houseStatic["houseStatic.py<br/>Constants & Imports"]
    end
    
    subgraph "External Dependencies"
        Flask["Flask Framework"]
        SocketIO["Flask-SocketIO"]
        Frida["frida-python"]
        Jinja2["Jinja2 Templates"]
    end
    
    app --> houseGlobal
    app --> houseSock
    app --> houseUtil
    app --> houseStatic
    houseSock --> houseGlobal
    houseSock --> houseUtil
    houseUtil --> houseGlobal
    houseUtil --> houseStatic
    
    app --> Flask
    houseSock --> SocketIO
    houseUtil --> Frida
    houseUtil --> Jinja2
```

**Sources:** [app.py:23-26](), [houseGlobal.py:23-27](), [houseSock.py:23-31](), [houseUtil.py:23-28](), [houseStatic.py:23-44]()

## Component Responsibilities

| Component | Primary Responsibilities | Key Classes/Objects |
|-----------|-------------------------|-------------------|
| `app.py` | HTTP routes, Flask server initialization, main entry point | Flask routes, `main()` function |
| `houseGlobal.py` | Global state management, application configuration | `houseGlobal` class, `house_global` instance |
| `houseSock.py` | Real-time WebSocket communication, user authentication | SocketIO event handlers, `User` class |
| `houseUtil.py` | Device management, script generation, Frida integration | Utility functions, script builders |
| `houseStatic.py` | System constants, shared imports, enums | Constants, color definitions, `dynamicHookOption` |

**Sources:** [app.py:36-203](), [houseGlobal.py:29-114](), [houseSock.py:33-488](), [houseUtil.py:31-935](), [houseStatic.py:42-54]()

## Global State Architecture

The `houseGlobal` class serves as the central state repository for the entire application:

```mermaid
classDiagram
    class houseGlobal {
        +session: Session
        +device: Device
        +packagename: string
        +script: Script
        +monitor_script_object: Script
        +preload_script_object: Script
        +stetho_script_object: Script
        +messages: list
        +monitor_message: dict
        +enum_messages: list
        +hooks_list: list
        +hook_conf: dict
        +enum_conf: dict
        +inspect_conf: dict
        +monitor_conf: dict
        +preload_conf: dict
    }
    
    class Flask_App {
        +route handlers
        +jinja_env
        +config
    }
    
    class SocketIO_Instance {
        +event handlers
        +emit methods
        +namespace support
    }
    
    houseGlobal ||--|| Flask_App : "house_global.app"
    houseGlobal ||--|| SocketIO_Instance : "house_global.socketio"
    houseGlobal --> "1..*" Script : "manages"
```

**Sources:** [houseGlobal.py:29-85](), [houseGlobal.py:88-96]()

## Request Processing Flow

House handles both HTTP requests and real-time SocketIO events through a coordinated flow:

```mermaid
sequenceDiagram
    participant Browser
    participant app_py as "app.py Routes"
    participant houseSock_py as "houseSock.py Events"
    participant house_global as "house_global State"
    participant houseUtil_py as "houseUtil.py Functions"
    participant Frida
    
    Browser->>app_py: "HTTP GET /hook_conf"
    app_py->>house_global: "house_global.hook_conf"
    house_global-->>app_py: "JSON response"
    app_py-->>Browser: "Configuration data"
    
    Browser->>houseSock_py: "SocketIO 'loadHookScript'"
    houseSock_py->>house_global: "house_global.script_to_load = script"
    houseSock_py->>houseUtil_py: "load_script()"
    houseUtil_py->>house_global: "house_global.device.attach()"
    houseUtil_py->>Frida: "create_script(), load()"
    Frida-->>houseUtil_py: "onMessage callback"
    houseUtil_py->>houseSock_py: "socketio.emit()"
    houseSock_py-->>Browser: "Real-time updates"
```

**Sources:** [app.py:60-90](), [houseSock.py:289-306](), [houseUtil.py:823-866]()

## Script Generation Pipeline

House's script generation system transforms user configurations into executable JavaScript for Frida injection:

```mermaid
graph LR
    subgraph "Configuration Sources"
        hook_conf["house_global.hook_conf"]
        enum_conf["house_global.enum_conf"] 
        monitor_conf["house_global.monitor_conf"]
    end
    
    subgraph "Template System"
        jinja_templates["./scripts/ Templates"]
        render_func["houseUtil.render()"]
    end
    
    subgraph "Script Builders"
        build_hook_script["build_hook_script()"]
        build_enum_script["build_enum_script()"]
        build_monitor_script["build_monitor_script()"]
        prepare_script_fragment["prepare_script_fragment()"]
    end
    
    subgraph "Output Cache"
        cache_current["./cache/current/"]
        cache_script_func["cache_script()"]
    end
    
    hook_conf --> build_hook_script
    enum_conf --> build_enum_script
    monitor_conf --> build_monitor_script
    
    build_hook_script --> prepare_script_fragment
    prepare_script_fragment --> render_func
    render_func --> jinja_templates
    
    build_hook_script --> cache_script_func
    build_enum_script --> cache_script_func
    build_monitor_script --> cache_script_func
    
    cache_script_func --> cache_current
```

**Sources:** [houseUtil.py:574-611](), [houseUtil.py:461-499](), [houseUtil.py:661-691](), [houseUtil.py:153-176]()

## Device Management System

The device management subsystem handles Frida device enumeration, selection, and session management:

```mermaid
graph TB
    subgraph "Device Discovery"
        getDevice["getDevice()"]
        device_manager["house_global.device_manager"]
        enumerate_devices["frida.enumerate_devices()"]
    end
    
    subgraph "Device Selection"
        device_dict["house_global.device_dict"]
        setDevice["setDevice(id)"]
        selected_device["house_global.device"]
    end
    
    subgraph "Session Management"
        session_obj["house_global.session"]
        attach_process["device.attach(packagename)"]
        spawn_process["device.spawn([packagename])"]
        script_objects["Script Objects"]
    end
    
    getDevice --> device_manager
    device_manager --> enumerate_devices
    enumerate_devices --> device_dict
    device_dict --> setDevice
    setDevice --> selected_device
    
    selected_device --> attach_process
    selected_device --> spawn_process
    attach_process --> session_obj
    spawn_process --> session_obj
    session_obj --> script_objects
```

**Sources:** [houseUtil.py:221-259](), [houseUtil.py:210-218](), [houseUtil.py:823-866]()

## Authentication and Security

House implements a token-based authentication system for SocketIO connections:

```mermaid
graph LR
    subgraph "Authentication Flow"
        random_token["random_token = uuid4().hex"]
        User_class["User(UserMixin)"]
        session_user["session_user = User(random_token)"]
        authenticated_only["@authenticated_only decorator"]
    end
    
    subgraph "SocketIO Events"
        connect_event["'connect' event"]
        auth_event["'authentication' event"]
        protected_events["Protected SocketIO events"]
    end
    
    random_token --> User_class
    User_class --> session_user
    session_user --> auth_event
    auth_event --> authenticated_only
    authenticated_only --> protected_events
```

**Sources:** [houseGlobal.py:96](), [houseSock.py:33-57](), [houseSock.py:63-72]()

## Configuration Management

House maintains persistent configuration through JSON files that are synchronized with the global state:

| Configuration File | Purpose | Global State Property |
|-------------------|---------|----------------------|
| `hook_conf.json` | Hook targets and settings | `house_global.hook_conf` |
| `enum_conf.json` | Enumeration parameters | `house_global.enum_conf` |
| `intercept_conf.json` | Interception configuration | `house_global.inspect_conf` |
| `monitor_conf.json` | Monitoring switches | `house_global.monitor_conf` |
| `preload_conf.json` | Preload module settings | `house_global.preload_conf` |

The `update_conf()` function synchronizes in-memory state with persistent storage, while `init_conf()` ensures all configuration files exist with default values.

**Sources:** [houseUtil.py:31-53](), [houseUtil.py:117-141]()

This modular architecture enables House to maintain clean separation of concerns while providing the flexibility needed for complex dynamic analysis workflows. Each component has well-defined responsibilities and interfaces, making the system maintainable and extensible.

---

# Page: Flask Application (app.py)

# Flask Application (app.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [houseGlobal.py](houseGlobal.py)

</details>



This document covers the main Flask application entry point for House, located in `app.py`. This module serves as the primary HTTP server and coordinates between the web interface, SocketIO communication system, and the core House functionality.

For information about SocketIO event handling and real-time communication, see [4.3](#4.3). For details about global state management, see [4.2](#4.2). For utility functions and device management, see [4.4](#4.4).

## Application Structure and Imports

The Flask application imports and coordinates several House modules to provide a unified interface for dynamic mobile analysis. The application structure is built around Flask with SocketIO extensions for real-time communication.

```mermaid
graph TD
    A["app.py"] --> B["houseGlobal.house_global"]
    A --> C["houseGlobal.app"]
    A --> D["houseGlobal.socketio"]
    A --> E["houseStatic.*"]
    A --> F["houseUtil.*"]
    A --> G["houseSock.*"]
    
    H["Flask Application Instance"] --> C
    I["SocketIO Instance"] --> D
    J["Global State"] --> B
    
    K["Static Constants"] --> E
    L["Utility Functions"] --> F
    M["Socket Event Handlers"] --> G
```

**Module Dependencies and Initialization**

Sources: [app.py:23-33]()

The application imports all necessary components and sets up logging to suppress werkzeug debug messages, keeping the console output clean for House operations.

## HTTP Routes and Endpoints

The Flask application provides multiple HTTP endpoints for accessing House's functionality, including configuration retrieval, script debugging, and basic operations.

```mermaid
graph LR
    subgraph "Configuration Routes"
        A["/hook_conf"] --> B["house_global.hook_conf"]
        C["/monitor_conf"] --> D["house_global.monitor_conf"] 
        E["/preload_conf"] --> F["house_global.preload_conf"]
    end
    
    subgraph "Message Routes"
        G["/messages"] --> H["house_global.messages"]
        I["/monitor"] --> J["house_global.monitor_message"]
        K["/enum_messages"] --> L["house_global.enum_messages"]
    end
    
    subgraph "Script Debug Routes"
        M["/script"] --> N["house_global.script_to_load"]
        O["/hook_script"] --> P["./cache/current/hook_script.js"]
        Q["/hook_script_mini"] --> R["./cache/current/hook_script_mini.js"]
        S["/enum_script"] --> T["build_enum_script()"]
    end
    
    subgraph "Action Routes"
        U["/hook"] --> V["POST: Add hook to hooks_list"]
        W["/load_script"] --> X["POST: Load custom script"]
        Y["/hook_clear"] --> Z["Clear hooks_list"]
    end
```

**Configuration and State Access Routes**

| Route | Method | Purpose | Returns |
|-------|--------|---------|---------|
| `/hook_conf` | GET | Hook configuration | JSON of `house_global.hook_conf` |
| `/monitor_conf` | GET | Monitor configuration | JSON of `house_global.monitor_conf` |
| `/preload_conf` | GET | Preload configuration | JSON of `house_global.preload_conf` |
| `/messages` | GET | Hook messages | JSON of `house_global.messages` |
| `/monitor` | GET | Monitor messages | JSON of `house_global.monitor_message` |
| `/enum_messages` | GET | Enumeration output | Concatenated `house_global.enum_messages` |

Sources: [app.py:44-71]()

**Script Debugging and Development Routes**

The application provides several endpoints for accessing generated scripts, primarily used for debugging and development purposes.

Sources: [app.py:74-109]()

**Action Routes for Dynamic Operations**

The POST routes handle user actions that modify the application state or trigger operations:

- `/hook` - Adds new hooks to the active configuration
- `/load_script` - Loads custom JavaScript for execution
- `/hook_clear` - Clears all configured hooks

Sources: [app.py:114-141]()

## Application Initialization Process

The `main()` function handles the complete initialization sequence for House, including configuration loading, cache setup, and server startup.

```mermaid
sequenceDiagram
    participant M as "main()"
    participant C as "Configuration System"
    participant G as "house_global"
    participant S as "Flask Server"
    
    M->>M: "Print House banner"
    M->>C: "init_conf()"
    M->>C: "init_cache()" 
    
    alt "packagename is empty"
        M->>C: "Load hook_conf.json"
        C->>G: "Update hook_conf"
        M->>C: "Load enum_conf.json"
        C->>G: "Update enum_conf"
    end
    
    M->>C: "Load intercept_conf.json"
    C->>G: "Update inspect_conf"
    M->>C: "Load monitor_conf.json"
    C->>G: "Update monitor_conf"
    
    M->>M: "init_settings()"
    M->>M: "Parse command line args"
    M->>S: "socketio.run(app, host, port)"
```

**Configuration Loading Sequence**

The initialization process loads multiple JSON configuration files from the `./config/` directory:

- `hook_conf.json` - Hook configurations
- `enum_conf.json` - Enumeration settings  
- `intercept_conf.json` - Function interception settings
- `monitor_conf.json` - Monitoring options

Sources: [app.py:156-187]()

**Server Startup Configuration**

The application starts with the following default settings:
- Host: `127.0.0.1` (localhost only for security)
- Port: `8000` (configurable via command line argument)
- Debug mode: disabled
- Template auto-reload: enabled

Sources: [app.py:188-198]()

## Security and Access Control

The application implements basic security measures to prevent unauthorized access and DNS rebinding attacks.

```mermaid
graph TD
    A["HTTP Request"] --> B{"`remote_addr == 127.0.0.1`"}
    B -->|"Yes"| C["refresh()"]
    B -->|"No"| D["Return empty string"]
    
    E["Root Route /"] --> B
    F["DNS Rebinding Protection"] --> B
```

**Local Access Only**

The root route (`/`) implements a simple DNS rebinding protection by only allowing requests from `127.0.0.1`, ensuring the application can only be accessed locally.

Sources: [app.py:36-42]()

## Integration with House Modules  

The Flask application serves as the central coordinator between different House components, managing the flow of data and operations.

```mermaid
graph TB
    subgraph "HTTP Layer"
        A["app.py Routes"]
    end
    
    subgraph "State Management"
        B["houseGlobal"]
        C["house_global instance"]
    end
    
    subgraph "Real-time Communication"
        D["houseSock.py"]
        E["SocketIO Events"]
    end
    
    subgraph "Core Functionality"
        F["houseUtil.py"]
        G["Device Management"]
        H["Script Generation"]
    end
    
    subgraph "Static Resources"
        I["houseStatic.py"]
        J["Constants & Helpers"]
    end
    
    A --> C
    A --> F
    E --> C
    E --> F
    F --> C
    
    A -.->|"Imports"| I
    A -.->|"Imports"| D
    
    style A fill:#ffeeee
    style C fill:#eeffee
    style E fill:#eeeeff
```

**Cross-Module Dependencies**

The Flask application depends on:
- `houseGlobal` for shared state and Flask/SocketIO instances
- `houseUtil` for core functionality like script generation and device management
- `houseSock` for SocketIO event handlers
- `houseStatic` for constants and utility functions

Sources: [app.py:23-28]()

The application serves as the primary interface that connects the web frontend with House's dynamic analysis capabilities, coordinating HTTP requests, real-time communication, and backend operations through a unified Flask-based architecture.

---

# Page: Global State Management (houseGlobal.py)

# Global State Management (houseGlobal.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseGlobal.py](houseGlobal.py)

</details>



This document covers the central state management system in House, implemented through the `houseGlobal` class. This module serves as the primary data store for application state, device connections, script management, and inter-component communication across the entire House system.

For information about how this global state integrates with SocketIO communication, see [SocketIO Communication (houseSock.py)](#4.3). For details about utility functions that manipulate this state, see [Utility Functions (houseUtil.py)](#4.4).

## Purpose and Architecture

The `houseGlobal.py` module implements a centralized state management pattern where a single `houseGlobal` instance maintains all application state. This design enables different components (Flask routes, SocketIO handlers, utility functions) to share data consistently without complex parameter passing.

### Core State Management Pattern

```mermaid
graph TB
    subgraph "Global State Instance"
        A["house_global"]
        B["houseGlobal()"]
        A --> B
    end
    
    subgraph "Flask Application Stack"
        C["app"]
        D["socketio"]
        E["login_manager"]
        F["thread_lock"]
        G["random_token"]
    end
    
    subgraph "State Categories"
        H["Device & Session State"]
        I["Script Management State"]
        J["Configuration State"]
        K["Message & Queue State"]
    end
    
    subgraph "Consumer Components"
        L["app.py HTTP Routes"]
        M["houseSock.py SocketIO Handlers"]
        N["houseUtil.py Functions"]
    end
    
    B --> H
    B --> I
    B --> J
    B --> K
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    L --> A
    M --> A
    N --> A
```

*Sources: [houseGlobal.py:29-96]()*

## houseGlobal Class Structure

The `houseGlobal` class [houseGlobal.py:29-84]() initializes all state variables to default values in its constructor. The class is instantiated once as `house_global` [houseGlobal.py:86]() and imported throughout the codebase.

### Device and Session Management

| Attribute | Type | Purpose |
|-----------|------|---------|
| `session` | Object | Active Frida session connection |
| `device_manager` | Object | Frida device manager instance |
| `device_dict` | Dict | Available devices mapping |
| `device` | Object | Currently selected device |
| `packagename` | String | Target application package name |
| `spawn` | Object | Experimental spawn functionality |

*Sources: [houseGlobal.py:31-35,83]()*

### Script Object Management

```mermaid
graph LR
    subgraph "Script Instances"
        A["script"]
        B["stetho_script_object"]
        C["monitor_script_object"] 
        D["preload_script_object"]
    end
    
    subgraph "Script Content"
        E["script_to_load"]
        F["hook_script"]
        G["hook_script_mini"]
        H["intercept_script"]
        I["monitor_script"]
        J["preload_script"]
        K["enum_script_to_load"]
    end
    
    subgraph "Script Targets"
        L["Frida Session"]
        M["Target Application"]
    end
    
    A --> L
    B --> L
    C --> L
    D --> L
    
    E --> A
    F --> A
    G --> A
    H --> A
    I --> C
    J --> D
    K --> A
    
    L --> M
```

The state management distinguishes between script objects (actual Frida script instances) and script content (JavaScript code strings). This separation allows for dynamic script generation and reloading.

*Sources: [houseGlobal.py:36-46]()*

### Configuration Management

The global state maintains several configuration dictionaries that control different aspects of the analysis:

#### Hook Configuration
- `hook_conf`: Settings for function hooking operations
- `hooks_list`: List of currently active hooks

#### Enumeration Configuration  
- `enum_conf`: Settings for class/method enumeration
- `enum_class`: Target class for enumeration
- `enum_class_pattern`: Pattern matching for enumeration
- `enum_option`: Enumeration type selection

#### Monitor Configuration
```mermaid
graph TB
    subgraph "monitor_conf Dictionary"
        A["SWITCH_FILEIO"]
        B["SWITCH_HTTP"] 
        C["SWITCH_WEBVIEW"]
        D["SWITCH_SQL"]
        E["SWITCH_IPC"]
        F["SWITCH_MISC"]
        G["SWITCH_SHAREDPREFERENCES"]
    end
    
    subgraph "monitor_message Categories"
        H["FILEIO Array"]
        I["HTTP Array"]
        J["WEBVIEW Array"] 
        K["SQL Array"]
        L["IPC Array"]
        M["MISC Array"]
        N["SHAREDPREFERENCES Array"]
    end
    
    A --> H
    B --> I
    C --> J
    D --> K
    E --> L
    F --> M
    G --> N
```

*Sources: [houseGlobal.py:67-79]()*

#### Environment and Preload Configuration
- `env_conf`: Application environment paths
- `preload_conf`: Preload options for Stetho, SSL stripping, and proxy settings
- `inspect_conf`: Method inspection parameters

*Sources: [houseGlobal.py:69-81]()*

## Message Queue and State Flags

### Real-time Communication State

The global state manages message queues and flags that coordinate real-time communication between the backend and frontend:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `messages` | List | General message queue |
| `enum_messages` | List | Enumeration result messages |
| `monitor_message` | Dict | Categorized monitoring messages |
| `monitor_queue` | Set | Unique monitoring events |

### Operation State Flags

| Flag | Purpose |
|------|---------|
| `new_hookmsg` | Indicates new hook messages available |
| `new_inspect` | Signals new inspection results |
| `new_intercept` | Flags new interception events |
| `new_repl_signal` | REPL interaction state |

*Sources: [houseGlobal.py:52-65]()*

## Flask Application Integration

The module initializes core Flask components that integrate with the global state:

```mermaid
graph TB
    subgraph "Flask Stack Initialization"
        A["app = Flask(__name__)"]
        B["socketio = SocketIO(app)"]
        C["login_manager = flask_login.LoginManager()"]
        D["login_manager.init_app(app)"]
    end
    
    subgraph "Threading and Security"
        E["thread_lock = Lock()"]
        F["random_token = uuid.uuid4().hex"]
    end
    
    subgraph "Global Variables"
        G["thread = None"]
        H["async_mode = None"]
    end
    
    A --> B
    C --> D
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

The `thread_lock` provides synchronization for multi-threaded operations, while `random_token` serves as a security mechanism for session management.

*Sources: [houseGlobal.py:88-96]()*

## State Access Pattern

Components throughout House access global state by importing the `house_global` instance:

```python
from houseGlobal import house_global

# Typical usage patterns:
house_global.device = selected_device
house_global.packagename = target_package
house_global.new_hookmsg = True
```

This centralized access pattern ensures all components operate on the same state without complex dependency injection or parameter passing between modules.

*Sources: [houseGlobal.py:86]()*

## Legacy Template System

The module contains commented code [houseGlobal.py:99-111]() that previously loaded HTML templates directly into global variables. This functionality has been replaced by Flask's template system, but the comments remain as documentation of the previous architecture.

*Sources: [houseGlobal.py:99-111]()*

---

# Page: SocketIO Communication (houseSock.py)

# SocketIO Communication (houseSock.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseGlobal.py](houseGlobal.py)
- [houseSock.py](houseSock.py)

</details>



The `houseSock.py` module serves as the real-time communication layer between House's web interface and the core analysis engine. It implements WebSocket-based event handling using Flask-SocketIO, providing authenticated bidirectional communication for device management, script operations, and live analysis feedback.

For information about the global state management that this module interfaces with, see [Global State Management](#4.2). For details about the utility functions called by these event handlers, see [Utility Functions](#4.4).

## Authentication System

House implements a token-based authentication system for SocketIO connections using Flask-Login integration. The authentication flow requires clients to authenticate with a UUID token before accessing protected event handlers.

### Authentication Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `User` class | UserMixin implementation for Flask-Login | [houseSock.py:33-39]() |
| `session_user` | Global user instance with random token | [houseSock.py:41]() |
| `authenticated_only` decorator | Protects event handlers from unauthenticated access | [houseSock.py:50-57]() |
| `random_token` | Generated UUID for session authentication | [houseGlobal.py:96]() |

The authentication process begins when clients connect to the `/eventBus` namespace and must provide the correct UUID token through the `authentication` event.

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Socket as "socketio (/eventBus)"
    participant Auth as "Authentication System"
    participant Handler as "Event Handlers"
    
    Client->>Socket: connect()
    Socket->>Client: emit('log', 'Connected')
    
    Client->>Socket: emit('authentication', {uuid: token})
    Socket->>Auth: sock_auth(msg)
    Auth->>Auth: hmac.compare_digest(uuid, random_token)
    
    alt Valid Token
        Auth->>Client: emit('authenticated..')
        Auth->>Auth: login_user(User(uuid))
    else Invalid Token
        Auth->>Client: emit('auth_failed..')
    end
    
    Client->>Socket: emit('protected_event', data)
    Socket->>Handler: @authenticated_only decorator
    
    alt Authenticated
        Handler->>Handler: Execute event handler
        Handler->>Client: emit response
    else Not Authenticated
        Handler->>Client: disconnect()
    end
```

Sources: [houseSock.py:59-73](), [houseSock.py:50-57](), [houseGlobal.py:96]()

## Event Handler Architecture

The SocketIO communication system organizes event handlers into functional categories, each responsible for different aspects of the mobile analysis workflow. All protected handlers use the `@authenticated_only` decorator to ensure secure access.

### Event Handler Categories

```mermaid
graph TB
    subgraph "Authentication Events"
        connect["sock_connect()"]
        auth["sock_auth(msg)"]
    end
    
    subgraph "Device Management Events"
        refresh_device["refresh_device()"]
        set_device_id["set_device(msg)"]
        setPackage["setpkg(msg)"]
    end
    
    subgraph "Script Operation Events"
        gen_script["gen_script(message)"]
        loadHookScript["doLoadHook(message)"]
        loadEnumScript["doLoadEnum(message)"]
        unload_script["doUnload()"]
    end
    
    subgraph "Analysis Events"
        doEnv["doEnv()"]
        doInspect["doInspect(message)"]
        genIntercept["genIntercept(message)"]
        intercept_param["sock_intercept(message)"]
    end
    
    subgraph "Monitoring Events"
        loadMonitor["doloadMonitor(monitor_message)"]
        unloadMonitor["dounloadMonitor()"]
        get_monitor_message["get_monitor_message()"]
        enableAutoRefresh["enableAutoRefresh()"]
    end
    
    subgraph "History Management Events"
        get_enum_history["get_enum_history()"]
        get_hooks_history["hooks_history()"]
        save_script["save_script(save_script_data)"]
        deleteScript["deleteScript(data)"]
    end
    
    subgraph "Global State"
        house_global["house_global object"]
    end
    
    Device Management Events --> house_global
    Script Operation Events --> house_global
    Analysis Events --> house_global
    Monitoring Events --> house_global
    History Management Events --> house_global
```

Sources: [houseSock.py:87-488]()

## Device and Package Management

Device management events handle the connection and configuration of target Android devices for analysis. These events coordinate with the Frida device management system through utility functions.

### Device Management Event Flow

```mermaid
sequenceDiagram
    participant Client as "Web Interface"
    participant Socket as "houseSock Event Handlers"
    participant Util as "houseUtil Functions"
    participant Global as "house_global State"
    participant Frida as "Frida Device Manager"
    
    Client->>Socket: emit('refresh_device')
    Socket->>Util: getDevice()
    Util->>Frida: frida.enumerate_devices()
    Frida->>Util: device_list
    Util->>Global: update device_dict
    
    Client->>Socket: emit('set_device_id', {id: device_id})
    Socket->>Socket: unload_script()
    Socket->>Util: setDevice(device_id)
    Util->>Global: house_global.device = selected_device
    
    Client->>Socket: emit('setPackage', {packagename: pkg})
    Socket->>Global: house_global.package_name = pkg
    Socket->>Util: setPackage(pkg)
    Socket->>Client: emit('update_package', {data: pkg})
```

The device management system maintains state in `house_global.device` and `house_global.package_name`, ensuring that script operations target the correct device and application.

Sources: [houseSock.py:87-121](), [houseGlobal.py:31-35]()

## Script Generation and Loading

Script-related events handle the generation, caching, and loading of JavaScript instrumentation code. The system supports multiple script types including hooks, enumeration, monitoring, and interception scripts.

### Hook Script Management

| Event Handler | Purpose | Key Operations |
|---------------|---------|----------------|
| `gen_script()` | Generate hook script from configuration | Updates `hooks_list`, calls `build_hook_script()` | 
| `gen_script_mini()` | Generate minimal hook script | Updates `hooks_list`, calls `build_hook_mini_script()` |
| `doLoadHook()` | Load and execute hook script | Caches script, calls `load_script()` |

### Enumeration Script Management

```mermaid
flowchart TD
    Client["Web Client"] --> setEnumConfig["setEnumConfig event"]
    setEnumConfig --> UpdateConfig["Update house_global.enum_*"]
    UpdateConfig --> BuildScript["Build enumeration script"]
    
    Client --> doLoadEnum["loadEnumScript event"]
    doLoadEnum --> CacheScript["cache_script('enum_cache', script)"]
    CacheScript --> LoadScript["load_script()"]
    LoadScript --> FridaExecution["Execute on target device"]
    
    Client --> doEnv["doEnv event"]
    doEnv --> BuildEnvScript["build_env_script()"]
    BuildEnvScript --> LoadEnvScript["load_script()"]
    
    UpdateConfig --> house_global_enum_conf["house_global.enum_conf"]
    house_global_enum_conf --> update_conf["update_conf()"]
```

The enumeration system uses configuration objects stored in `house_global.enum_conf` to customize script generation based on user-specified classes, patterns, and options.

Sources: [houseSock.py:123-136](), [houseSock.py:308-324](), [houseSock.py:325-334]()

## Monitoring and Real-time Feedback

The monitoring system provides real-time analysis of application behavior across multiple categories including file I/O, HTTP traffic, SQL operations, and IPC communication.

### Monitor Configuration Structure

```mermaid
graph LR
    subgraph "Monitor Configuration"
        monitor_conf["house_global.monitor_conf"]
        FILEIO["SWITCH_FILEIO"]
        HTTP["SWITCH_HTTP"] 
        SQL["SWITCH_SQL"]
        IPC["SWITCH_IPC"]
        WEBVIEW["SWITCH_WEBVIEW"]
        MISC["SWITCH_MISC"]
        SHAREDPREFS["SWITCH_SHAREDPREFERENCES"]
    end
    
    subgraph "Monitor Message Storage"
        monitor_message["house_global.monitor_message"]
        FILEIO_msgs["FILEIO: []"]
        HTTP_msgs["HTTP: []"]
        SQL_msgs["SQL: []"]
        IPC_msgs["IPC: []"]
        WEBVIEW_msgs["WEBVIEW: []"]
        MISC_msgs["MISC: []"]
        SHAREDPREFS_msgs["SHAREDPREFERENCES: []"]
    end
    
    subgraph "Real-time Updates"
        monitor_queue["house_global.monitor_queue"]
        auto_refresh["house_global.monitor_refresh"]
    end
    
    monitor_conf --> FILEIO
    monitor_conf --> HTTP
    monitor_conf --> SQL
    monitor_conf --> IPC
    monitor_conf --> WEBVIEW
    monitor_conf --> MISC
    monitor_conf --> SHAREDPREFS
    
    monitor_message --> FILEIO_msgs
    monitor_message --> HTTP_msgs
    monitor_message --> SQL_msgs
    monitor_message --> IPC_msgs
    monitor_message --> WEBVIEW_msgs
    monitor_message --> MISC_msgs
    monitor_message --> SHAREDPREFS_msgs
```

The monitoring events `loadMonitor()` and `unloadMonitor()` manage the lifecycle of monitoring scripts, while `get_monitor_message()` provides real-time updates to the web interface through the message queue system.

Sources: [houseSock.py:356-389](), [houseGlobal.py:53](), [houseGlobal.py:71-79]()

## Interception and Dynamic Analysis

The interception system enables real-time function call interception with parameter modification and REPL interaction capabilities.

### Interception Workflow

```mermaid
sequenceDiagram
    participant Client as "Web Interface"
    participant Socket as "houseSock Handlers"
    participant Util as "Script Generation"
    participant Global as "house_global State"
    participant Target as "Target Application"
    
    Client->>Socket: emit('doInspect', {classname, methodname})
    Socket->>Global: Update inspect_conf
    Socket->>Util: prepare_script_fragment(class, method, "inspect")
    Util->>Socket: Generated inspection script
    Socket->>Socket: load_script()
    Socket->>Target: Inject inspection script
    Target->>Global: Update inspect_result
    
    Client->>Socket: emit('genIntercept', {intercept_index})
    Socket->>Global: Update inspect_conf.overloadIndex
    Socket->>Util: prepare_script_fragment(class, method, "intercept", index)
    Util->>Socket: Generated intercept script
    Socket->>Client: emit('update_intercept_script', {script})
    
    Client->>Socket: emit('load_intercept_script', {script})
    Socket->>Socket: load_script()
    Socket->>Target: Inject intercept script
    
    Client->>Socket: emit('intercept_param', {option, data, time})
    Socket->>Target: script.post({type: 'input', payload, time, option})
```

The interception system maintains state in `house_global.inspect_conf` and supports both parameter interception (`intercept_param`) and REPL interaction (`intercept_repl`) modes.

Sources: [houseSock.py:391-488](), [houseGlobal.py:69]()

## History and Cache Management

History management events provide persistent storage and retrieval of generated scripts, analysis results, and configuration data across different analysis categories.

### Cache Directory Structure

| Cache Type | Directory | Event Handlers |
|------------|-----------|----------------|
| Enumeration | `./cache/enum/` | `get_enum_history()`, `save_script()` |
| Hooks | `./cache/hook/` | `get_hooks_history()`, `save_script()` |
| Interception | `./cache/intercept/` | `get_intercept_history()`, `save_script()` |

The history system uses the `make_tree()` utility function to generate hierarchical HTML representations of cached files, which are then rendered using Jinja2 templates for display in the web interface.

Sources: [houseSock.py:146-210](), [houseSock.py:211-237]()

---

# Page: Utility Functions (houseUtil.py)

# Utility Functions (houseUtil.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseStatic.py](houseStatic.py)
- [houseUtil.py](houseUtil.py)

</details>



The `houseUtil.py` module serves as the core utility layer for House, providing essential functions for device management, script generation, configuration handling, and Frida integration. This module acts as the primary interface between House's web-based frontend and the underlying Frida instrumentation framework, handling the generation and deployment of JavaScript code to target Android applications.

This page covers the utility functions and their interactions with the global state system. For information about the global state management itself, see [Global State Management (houseGlobal.py)](#4.2). For details about the SocketIO communication layer, see [SocketIO Communication (houseSock.py)](#4.3).

## Core Functionality Overview

The `houseUtil.py` module provides several key functional areas that work together to enable dynamic mobile analysis:

### System Initialization and Configuration Management

```mermaid
graph TD
    A["init_conf()"] --> B["./config/ JSON Files"]
    C["init_cache()"] --> D["./cache/ Directory Structure"]
    E["init_settings()"] --> F["house_global State"]
    
    B --> G["hook_conf.json"]
    B --> H["enum_conf.json"]
    B --> I["intercept_conf.json"]
    B --> J["monitor_conf.json"]
    B --> K["preload_conf.json"]
    B --> L["env_conf.json"]
    
    D --> M["./cache/hook/"]
    D --> N["./cache/enum/"]
    D --> O["./cache/current/"]
    D --> P["./cache/log/"]
    
    F --> Q["packagename"]
    F --> R["hooks_list"]
    F --> S["enum_class"]
    
    T["update_conf()"] --> B
    F --> T
```

**System Configuration Flow**

The module manages House's configuration through a structured initialization process. The `init_conf()` function creates default JSON configuration files for different analysis types, while `init_cache()` establishes the directory structure for generated scripts and logs.

Sources: [houseUtil.py:31-54](), [houseUtil.py:56-80](), [houseUtil.py:117-142](), [houseUtil.py:144-151]()

### Device Management and Frida Integration

```mermaid
graph TD
    A["getDevice()"] --> B["frida.get_device_manager()"]
    B --> C["enumerate_devices()"]
    C --> D["Filter Remote Devices"]
    D --> E{{"Device Count"}}
    
    E -->|"1 Device"| F["Auto-select Device"]
    E -->|"Multiple"| G["Emit select_device Event"]
    E -->|"None"| H["Exception: No device Found"]
    
    F --> I["house_global.device"]
    G --> J["User Selection"]
    J --> K["setDevice(id)"]
    K --> I
    
    I --> L["device.get_process()"]
    I --> M["device.spawn()"]
    I --> N["device.attach()"]
    
    L --> O["house_global.session"]
    M --> O
    N --> O
```

**Device Selection and Session Management**

The device management system automatically discovers connected Android devices through Frida's device manager, handles device selection logic, and maintains active sessions for script injection.

Sources: [houseUtil.py:221-260](), [houseUtil.py:210-218]()

## Script Generation Pipeline

The script generation system is the core of House's dynamic analysis capabilities, transforming user configurations into executable Frida JavaScript code.

### Template-Based Script Generation

```mermaid
graph LR
    A["User Configuration"] --> B["prepare_script_fragment()"]
    C["./scripts/ Templates"] --> B
    B --> D["render() Jinja2"]
    D --> E["Generated JS Fragment"]
    
    F["Hook Templates"] --> G["./scripts/hook/hook_frag.js"]
    H["Monitor Templates"] --> I["./scripts/monitor/monitor_frag.js"]
    J["Native Templates"] --> K["./scripts/hook/native_hook_frag.js"]
    
    G --> B
    I --> L["prepare_monitor_fragment()"]
    K --> M["prepare_native_script_fragment()"]
    
    L --> D
    M --> D
    
    E --> N["build_hook_script()"]
    E --> O["build_monitor_script()"]
    E --> P["build_enum_script()"]
    
    N --> Q["cache_script()"]
    O --> Q
    P --> Q
    
    Q --> R["./cache/current/"]
```

**Script Generation Architecture**

The system uses Jinja2 templates to generate JavaScript code fragments that are then assembled into complete Frida scripts. Each script type (hooks, monitors, enumeration) has dedicated generation functions that handle specific requirements.

Sources: [houseUtil.py:461-466](), [houseUtil.py:468-500](), [houseUtil.py:502-521](), [houseUtil.py:522-535]()

### Dynamic Loading and Hook Management

```mermaid
graph TD
    A["hooks_list Configuration"] --> B["build_hook_script()"]
    B --> C{{"Hook Type Detection"}}
    
    C -->|"Native (.so)"| D["prepare_native_script_fragment()"]
    C -->|"Dynamic Load"| E["build_dyload_script()"]
    C -->|"Standard Java"| F["prepare_script_fragment()"]
    
    D --> G["Native Hook Fragment"]
    E --> H["Dynamic Load Fragment"]
    F --> I["Standard Hook Fragment"]
    
    G --> J["hook_tpl.js Template"]
    H --> J
    I --> J
    
    J --> K["render() with Context"]
    K --> L["Complete Hook Script"]
    L --> M["cache_script('hooks_cache')"]
    
    N["dy_dic Dictionary"] --> E
    O["dyload_path"] --> N
    P["clazz_name, method_name"] --> N
    Q["overload_type, instruction"] --> N
    R["dynamicHookOption"] --> N
```

**Hook Script Generation Process**

The hook script generation process handles three different types of hooks: standard Java method hooks, native library hooks, and dynamic loading hooks. The system maintains a dictionary structure for dynamic loading scenarios to group hooks by their loading path.

Sources: [houseUtil.py:574-612](), [houseUtil.py:614-650](), [houseUtil.py:536-556]()

## Script Lifecycle Management

### Script Loading and Execution

```mermaid
sequenceDiagram
    participant U as "User Request"
    participant H as "houseUtil"
    participant F as "Frida Device"
    participant S as "Target Session"
    participant A as "Android App"
    
    U->>H: "load_script()"
    H->>H: "getDevice()"
    H->>F: "get_process(packagename)"
    
    alt Process Found
        F-->>H: "Process PID"
        H->>F: "attach(packagename)"
    else Process Not Found
        F-->>H: "ProcessNotFoundError"
        H->>F: "spawn([packagename])"
        F-->>H: "Spawn PID"
        H->>F: "attach(pid)"
    end
    
    F-->>H: "Session Object"
    H->>S: "create_script(script_to_load)"
    S-->>H: "Script Object"
    H->>S: "script.on('message', onMessage)"
    H->>S: "script.load()"
    S->>A: "JavaScript Injection"
    
    opt If Spawned
        H->>F: "device.resume(pid)"
    end
```

**Script Loading Sequence**

The script loading process handles both attached and spawned processes, with automatic fallback to spawning if the target process is not currently running. The system sets up message handlers before loading scripts to capture runtime data.

Sources: [houseUtil.py:823-867](), [houseUtil.py:869-908](), [houseUtil.py:916-935]()

### Message Processing System

```mermaid
graph TD
    A["Frida Script Messages"] --> B["onMessage()"]
    C["Monitor Script Messages"] --> D["onMonitorMessage()"]
    
    B --> E{{"Message Type"}}
    D --> F{{"Message Type"}}
    
    E -->|"'send'"| G["Extract Payload"]
    E -->|"'error'"| H["Handle Error"]
    
    F -->|"'send'"| I["Extract Monitor Payload"]
    F -->|"'error'"| J["Handle Monitor Error"]
    
    G --> K{{"Message Content Detection"}}
    
    K -->|"'t3llm3mor3ab0ut1t'"| L["Environment Info"]
    K -->|"'-hoo00ook-'"| M["Hook Results"]
    K -->|"'-enumMmMmMmMm-'"| N["Enumeration Results"]
    K -->|"'-t1m3f0rm1tm-'"| O["Intercept Messages"]
    K -->|"'-whatisth1smeth0d-'"| P["Method Inspection"]
    K -->|"'-can1hav3ash3ll-'"| Q["REPL Messages"]
    
    L --> R["socketio.emit('update_env_info')"]
    M --> S["socketio.emit('new_hook_message')"]
    N --> T["socketio.emit('update_enum_messages')"]
    O --> U["socketio.emit('new_intercept')"]
    P --> V["socketio.emit('update_inspect_result')"]
    Q --> W["socketio.emit('new_repl')"]
    
    I --> X["Parse Monitor JSON"]
    X --> Y["Categorize by monitor_type"]
    Y --> Z["house_global.monitor_message"]
```

**Message Processing Architecture**

The message processing system uses string markers to identify different types of messages from injected JavaScript code. Each message type triggers specific processing logic and corresponding SocketIO events to update the web interface in real-time.

Sources: [houseUtil.py:317-459](), [houseUtil.py:262-315]()

## Configuration and State Management

### Configuration File Structure

| Configuration File | Purpose | Key Fields |
|-------------------|---------|------------|
| `hook_conf.json` | Hook definitions | `packagename`, `hooks_list` |
| `enum_conf.json` | Enumeration settings | `packagename`, `enum_option`, `class_pattern`, `class_to_find` |
| `intercept_conf.json` | Interception targets | `classname`, `methodname`, `overloadIndex` |
| `monitor_conf.json` | Monitor switches | `SWITCH_FILEIO`, `SWITCH_HTTP`, `SWITCH_MISC`, etc. |
| `preload_conf.json` | Preload options | `PRELOAD_STETHO`, `PRELOAD_SSLSTRIP`, `PRELOAD_SETPROXY` |
| `env_conf.json` | Environment data | `filesDirectory`, `packageCodePath`, `applicationName` |

The configuration system maintains persistent settings across House sessions and provides a structured way to manage different analysis scenarios.

Sources: [houseUtil.py:34-53]()

### Cache Management System

```mermaid
graph TD
    A["cache_script()"] --> B{{"Script Type"}}
    
    B -->|"'enum_cache'"| C["./cache/current/enum_script.js"]
    B -->|"'env_cache'"| D["./cache/current/env_script.js"]
    B -->|"'hooks_cache'"| E["./cache/current/hook_script.js"]
    B -->|"'hooks_cache_mini'"| F["./cache/current/hook_script_mini.js"]
    B -->|"'intercept_cache'"| G["./cache/current/intercept_script.js"]
    B -->|"'monitor_cache'"| H["./cache/current/monitor_script.js"]
    B -->|"'preload_cache'"| I["./cache/current/preload_script.js"]
    
    J["Generated Scripts"] --> A
    K["Template Rendering"] --> J
    L["User Configuration"] --> K
    
    M["./cache/log/message.json"] --> N["Hook Messages"]
    O["./cache/log/monitor.json"] --> P["Monitor Messages"]
    
    Q["make_tree()"] --> R["File System Navigation"]
    R --> S["Directory Tree Structure"]
```

**Caching and File Management**

The caching system stores generated JavaScript code and maintains logs of analysis results. The `make_tree()` function provides file system navigation capabilities for the web interface.

Sources: [houseUtil.py:153-177](), [houseUtil.py:82-93]()

## Specialized Script Types

### Monitor Script Generation

The monitoring system builds scripts from a configuration file that defines different monitoring categories:

```mermaid
graph TD
    A["./scripts/monitor/monitor_hook.json"] --> B["Monitor Configuration"]
    B --> C["house_global.monitor_conf"]
    C --> D{{"Monitor Switches"}}
    
    D -->|"SWITCH_FILEIO=1"| E["File I/O Monitoring"]
    D -->|"SWITCH_HTTP=1"| F["HTTP Monitoring"]
    D -->|"SWITCH_WEBVIEW=1"| G["WebView Monitoring"]
    D -->|"SWITCH_SQL=1"| H["SQL Monitoring"]
    D -->|"SWITCH_IPC=1"| I["IPC Monitoring"]
    D -->|"SWITCH_MISC=1"| J["Miscellaneous Monitoring"]
    
    E --> K["prepare_monitor_fragment()"]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["monitor_tpl.js Template"]
    L --> M["Complete Monitor Script"]
    M --> N["cache_script('monitor_cache')"]
```

**Monitor Script Configuration**

Monitor scripts are generated based on user-selected monitoring categories, with each category corresponding to specific Android API monitoring hooks.

Sources: [houseUtil.py:661-692]()

### Preload and Sideloading

```mermaid
graph TD
    A["run_preload_script()"] --> B{{"Preload Options"}}
    
    B -->|"PRELOAD_STETHO=1"| C["Spawn Process"]
    B -->|"Other Options"| D["Attach Process"]
    
    C --> E["device.spawn()"]
    D --> F["device.attach()"]
    
    E --> G["get_application_name()"]
    F --> G
    
    G --> H["preload.js Template"]
    H --> I["Rendered Preload Script"]
    I --> J["create_script()"]
    J --> K["script.load()"]
    
    L["preload_stetho_script()"] --> M["sideload_stetho.js"]
    M --> N["Stetho Integration"]
    
    O["application_name Context"] --> H
    P["PRELOAD_SSLSTRIP"] --> H
    Q["PRELOAD_SETPROXY"] --> H
```

**Preload Script Management**

The preload system handles special initialization scripts that must be loaded before the main application starts, including Stetho debugging integration and SSL certificate bypassing.

Sources: [houseUtil.py:705-741](), [houseUtil.py:743-804]()

---

# Page: Constants and Helpers (houseStatic.py)

# Constants and Helpers (houseStatic.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseStatic.py](houseStatic.py)

</details>



This document covers the `houseStatic.py` module, which serves as the central repository for system-wide constants, imports, and utility definitions used throughout the House dynamic analysis platform. This module acts as a foundational layer that provides shared dependencies, styling constants, and enumeration types to other core components.

For information about how these constants are used in script generation, see [Script Generation and Templates](#5.3). For details on global state management that utilizes these imports, see [Global State Management (houseGlobal.py)](#4.2).

## Module Purpose and Architecture

The `houseStatic.py` module centralizes common dependencies and constants to avoid duplication across the House codebase. It manages third-party library imports, defines consistent terminal output styling, establishes string delimiters for parsing, and provides enumeration types for configuration options.

```mermaid
graph TB
    subgraph "houseStatic.py Exports"
        Imports["Third-party Library Imports<br/>frida, jinja2, flask, requests"]
        Colors["Terminal Color Constants<br/>Error, Info, MightBeImportant"]
        Delimiters["String Delimiters<br/>linebreak, codeblock, delimiter"]
        Enums["Enumeration Types<br/>dynamicHookOption"]
    end
    
    subgraph "Core Components Dependencies"
        AppPy["app.py<br/>Flask Application"]
        HouseUtil["houseUtil.py<br/>Utility Functions"]
        HouseSock["houseSock.py<br/>SocketIO Communication"]
        HouseGlobal["houseGlobal.py<br/>Global State"]
    end
    
    subgraph "Script System Dependencies"
        ScriptGen["Script Generation"]
        TemplateRender["Jinja2 Template Rendering"]
        FridaIntegration["Frida Integration"]
    end
    
    Imports --> AppPy
    Imports --> HouseUtil
    Imports --> HouseSock
    Imports --> HouseGlobal
    
    Colors --> HouseUtil
    Delimiters --> ScriptGen
    Enums --> HouseUtil
    
    Imports --> ScriptGen
    Imports --> TemplateRender
    Imports --> FridaIntegration
```

**Module Dependencies Managed by houseStatic.py**

Sources: [houseStatic.py:23-40]()

## Import Management

The module manages imports for all major third-party dependencies used throughout House, providing a single point of control for external library access.

### Core Library Imports

| Library | Purpose | Usage Context |
|---------|---------|---------------|
| `frida` | Dynamic instrumentation framework | Device communication and script injection |
| `jinja2` | Template engine | JavaScript script generation from templates |
| `flask` | Web framework | HTTP server and route handling |
| `requests` | HTTP client library | External API communication |
| `colored` | Terminal color formatting | Console output styling |

### Python Version Compatibility

The module handles Python version compatibility, particularly for HTML escaping functionality:

```mermaid
graph LR
    VersionCheck["sys.version_info >= (3, 8)"]
    ModernPython["import html as cgi"]
    LegacyPython["import cgi"]
    
    VersionCheck -->|True| ModernPython
    VersionCheck -->|False| LegacyPython
```

**Python Version Handling Logic**

This ensures consistent HTML escaping functionality across different Python versions by importing the appropriate module based on the runtime version.

Sources: [houseStatic.py:37-41]()

## Terminal Output Styling

The module defines standardized color constants for consistent terminal output formatting across the House application.

### Color Constant Definitions

```mermaid
graph TB
    subgraph "Terminal Styling Constants"
        Error["Error<br/>Red + Bold<br/>colored.fg('red') + colored.attr('bold')"]
        Info["Info<br/>Green + Bold<br/>colored.fg('green') + colored.attr('bold')"]
        Important["MightBeImportant<br/>Blue + Bold<br/>colored.fg('blue') + colored.attr('bold')"]
    end
    
    subgraph "Usage in Core Modules"
        HouseUtil_Error["houseUtil.py Error Messages"]
        HouseUtil_Info["houseUtil.py Info Messages"]
        HouseUtil_Debug["houseUtil.py Debug Output"]
    end
    
    Error --> HouseUtil_Error
    Info --> HouseUtil_Info
    Important --> HouseUtil_Debug
```

**Terminal Color Constants and Their Applications**

These constants provide semantic meaning to different types of console output, making it easier for users to quickly identify the importance and context of messages during House operations.

Sources: [houseStatic.py:42-44]()

## String Constants and Delimiters

The module defines special string constants used as delimiters and markers throughout the House system, particularly in script generation and output parsing.

### Delimiter Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `linebreak` | `"h0us3l1nebr3ak"` | Line break marker in generated scripts |
| `codeblock` | `"h0us3bl0ck"` | Code block delimiter |
| `delimiter` | `"h4oar3ud0ing"` | General-purpose delimiter |

```mermaid
graph LR
    subgraph "String Delimiters"
        LineBreak["linebreak<br/>'h0us3l1nebr3ak'"]
        CodeBlock["codeblock<br/>'h0us3bl0ck'"]
        Delimiter["delimiter<br/>'h4oar3ud0ing'"]
    end
    
    subgraph "Usage Context"
        ScriptParsing["Script Output Parsing"]
        TemplateProcessing["Template Processing"]
        MessageFormatting["Message Formatting"]
    end
    
    LineBreak --> ScriptParsing
    CodeBlock --> TemplateProcessing
    Delimiter --> MessageFormatting
```

**String Delimiter Usage Flow**

These unique strings are designed to avoid conflicts with normal text content while providing reliable markers for parsing and formatting operations in the House system.

Sources: [houseStatic.py:46-48]()

## Enumeration Definitions

The module defines enumeration types that provide type-safe configuration options for various House operations.

### dynamicHookOption Enumeration

The `dynamicHookOption` enum controls the behavior of dynamic hooking operations in House:

```mermaid
graph TB
    subgraph "dynamicHookOption Enum Values"
        OnlyNew["only_new<br/>Value: 'new'<br/>Hook only newly loaded classes"]
        OnlyExisting["only_existing<br/>Value: 'existing'<br/>Hook only pre-existing classes"]
        Both["both<br/>Value: 'all'<br/>Hook both new and existing classes"]
    end
    
    subgraph "Hook Strategy Selection"
        UserChoice["User Configuration"]
        HookBehavior["Dynamic Hook Behavior"]
    end
    
    UserChoice --> OnlyNew
    UserChoice --> OnlyExisting
    UserChoice --> Both
    
    OnlyNew --> HookBehavior
    OnlyExisting --> HookBehavior
    Both --> HookBehavior
```

**Dynamic Hook Option Configuration Flow**

This enumeration ensures type safety and provides clear semantic meaning for different dynamic hooking strategies available in House.

| Enum Value | String Value | Behavior |
|------------|--------------|----------|
| `dynamicHookOption.only_new` | `"new"` | Hook only classes loaded after instrumentation begins |
| `dynamicHookOption.only_existing` | `"existing"` | Hook only classes that existed before instrumentation |
| `dynamicHookOption.both` | `"all"` | Hook both existing and newly loaded classes |

Sources: [houseStatic.py:50-53]()

## Integration with Core Components

The `houseStatic.py` module serves as a dependency hub for other core House components, providing centralized access to external libraries and shared constants.

```mermaid
graph TB
    subgraph "houseStatic.py Centralized Dependencies"
        StaticImports["Library Imports<br/>frida, flask, jinja2, requests"]
        StaticConstants["System Constants<br/>Colors, Delimiters, Enums"]
    end
    
    subgraph "Core Component Usage"
        AppFlask["app.py<br/>Uses flask imports"]
        UtilFrida["houseUtil.py<br/>Uses frida, jinja2, color constants"]
        SockFlask["houseSock.py<br/>Uses flask imports"]
        GlobalConfig["houseGlobal.py<br/>Uses json, os imports"]
    end
    
    subgraph "Script System Usage"
        ScriptTemplates["Script Templates<br/>Use delimiter constants"]
        ScriptGeneration["Script Generation<br/>Uses jinja2 imports"]
    end
    
    StaticImports --> AppFlask
    StaticImports --> UtilFrida
    StaticImports --> SockFlask
    StaticImports --> GlobalConfig
    StaticImports --> ScriptGeneration
    
    StaticConstants --> UtilFrida
    StaticConstants --> ScriptTemplates
```

**houseStatic.py Integration Architecture**

This centralized approach to dependency management ensures consistent library versions across the House platform and provides a single location for managing external dependencies and system-wide constants.

Sources: [houseStatic.py:1-53]()

---

# Page: Scripting System

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseUtil.py](houseUtil.py)
- [scripts/enum/enum_skl.js](scripts/enum/enum_skl.js)
- [scripts/enum/env.js](scripts/enum/env.js)
- [scripts/hook/hook_dyload_frag.js](scripts/hook/hook_dyload_frag.js)

</details>



This document covers House's JavaScript template system, script generation pipeline, and Frida instrumentation capabilities. The scripting system is responsible for generating dynamic analysis scripts that are injected into target Android applications to perform hooking, enumeration, monitoring, and interception tasks.

For information about how scripts are loaded and executed in the target process, see [Core Components](#4). For details on using the scripting features through the web interface, see [User Interface Guide](#6).

## Script Types Overview

House supports several categories of JavaScript instrumentation scripts, each serving different analysis purposes:

| Script Type | Purpose | Template Location | Cache Location |
|-------------|---------|-------------------|----------------|
| Hook Scripts | Method hooking and tracing | `scripts/hook/` | `cache/current/hook_script.js` |
| Enumeration Scripts | Class/method discovery | `scripts/enum/` | `cache/current/enum_script.js` |
| Environment Scripts | Application context gathering | `scripts/enum/env.js` | `cache/current/env_script.js` |
| Monitor Scripts | API call monitoring | `scripts/monitor/` | `cache/current/monitor_script.js` |
| Intercept Scripts | Interactive function interception | `scripts/intercept/` | `cache/current/intercept_script.js` |
| Preload Scripts | Early instrumentation | `scripts/misc/` | `cache/current/preload_script.js` |

### Script Generation Architecture

```mermaid
graph TD
    A["User Request"] --> B["houseUtil.prepare_script_fragment()"]
    A --> C["houseUtil.build_hook_script()"]
    A --> D["houseUtil.build_enum_script()"]
    A --> E["houseUtil.build_monitor_script()"]
    
    B --> F["Template Selection"]
    C --> F
    D --> F
    E --> F
    
    F --> G["scripts/hook/hook_frag.js"]
    F --> H["scripts/enum/enum_skl.js"]
    F --> I["scripts/monitor/monitor_frag.js"]
    F --> J["scripts/intercept/intercept.js"]
    
    G --> K["render() Jinja2 Processing"]
    H --> K
    I --> K
    J --> K
    
    K --> L["Generated JavaScript"]
    L --> M["cache_script()"]
    M --> N["cache/current/*.js"]
    
    N --> O["Frida Script Loading"]
    O --> P["Target Android Process"]
```

Sources: [houseUtil.py:461-499](), [houseUtil.py:574-612](), [houseUtil.py:661-703](), [houseUtil.py:153-176]()

## Template System

House uses Jinja2 templating to generate JavaScript code dynamically based on user configuration and target application characteristics.

### Core Template Rendering

The `render()` function provides the foundation for all script generation:

```mermaid
graph LR
    A["Template Path"] --> B["render()"]
    C["Context Dictionary"] --> B
    B --> D["jinja2.Environment"]
    D --> E["FileSystemLoader"]
    E --> F["get_template()"]
    F --> G["template.render()"]
    G --> H["Generated JavaScript"]
```

The render function accepts a template path and context dictionary, then uses Jinja2 to process template variables and generate final JavaScript code.

Sources: [houseUtil.py:461-465]()

### Template Context Variables

Different script types use specific context variables for template rendering:

| Script Type | Key Context Variables | Description |
|-------------|----------------------|-------------|
| Hook Scripts | `clazz_name`, `method_name`, `overloadIndex` | Target class and method information |
| Monitor Scripts | `monitor_type`, `instruction` | Monitoring category and custom instructions |
| Environment Scripts | `packageName` | Target application package name |
| Enumeration Scripts | `option`, `class_to_find`, `class_pattern` | Enumeration type and search criteria |
| Dynamic Loading Scripts | `dyload_path`, `dynamicHookOption` | Dynamic class loader path and options |

Sources: [houseUtil.py:470-479](), [houseUtil.py:503-510](), [houseUtil.py:698-700]()

## Enumeration Scripts

The enumeration system discovers classes, methods, and system information from the target application.

### Enumeration Template Structure

```mermaid
graph TD
    A["scripts/enum/enum_skl.js"] --> B["enumAllClasses()"]
    A --> C["enumClassLoaders()"]
    A --> D["enumDexClasses()"]
    A --> E["findClasses()"]
    A --> F["enumMethods()"]
    A --> G["enumLibSo()"]
    
    B --> H["Java.enumerateLoadedClassesSync()"]
    C --> I["Java.enumerateClassLoadersSync()"]
    D --> J["DexFile.entries()"]
    E --> K["Pattern Matching"]
    F --> L["getDeclaredMethods()"]
    G --> M["Module.enumerateExportsSync()"]
    
    H --> N["Class List Output"]
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```

The enumeration template supports multiple discovery modes controlled by Jinja2 conditional blocks:

- `enumAllClasses`: Lists all loaded Java classes
- `enumClassLoaders`: Discovers available class loaders  
- `enumDexClasses`: Extracts classes from DEX files
- `findClasses`: Pattern-based class searching
- `enumClassMethods`: Method enumeration for specific classes
- `enumLibSo`: Native library export enumeration

Sources: [scripts/enum/enum_skl.js:2-71](), [scripts/enum/enum_skl.js:80-128]()

### Environment Information Gathering

The environment script collects application context data:

```mermaid
graph LR
    A["scripts/enum/env.js"] --> B["ActivityThread.currentApplication()"]
    B --> C["getApplicationContext()"]
    C --> D["Context Methods"]
    
    D --> E["getFilesDir()"]
    D --> F["getCacheDir()"] 
    D --> G["getExternalCacheDir()"]
    D --> H["getPackageCodePath()"]
    
    E --> I["Environment Data JSON"]
    F --> I
    G --> I
    H --> I
    
    I --> J["env_signature + JSON"]
    J --> K["send() to House"]
```

Sources: [scripts/enum/env.js:5-32]()

## Hook Script Generation

Hook scripts enable method interception and argument/return value logging.

### Hook Script Build Pipeline

```mermaid
graph TD
    A["build_hook_script()"] --> B["hooks_list Configuration"]
    B --> C["Script Type Classification"]
    
    C --> D["Native Hook (.so)"]
    C --> E["Dynamic Loading Hook"]
    C --> F["Standard Java Hook"]
    
    D --> G["prepare_native_script_fragment()"]
    E --> H["build_dyload_script()"]
    F --> I["prepare_script_fragment()"]
    
    G --> J["Native Hook Code"]
    H --> K["Dynamic Loading Code"]
    I --> L["Java Hook Code"]
    
    J --> M["Template Rendering"]
    K --> M
    L --> M
    
    M --> N["scripts/hook/hook_tpl.js"]
    N --> O["Final Hook Script"]
    O --> P["cache/current/hook_script.js"]
```

The hook script builder processes the `hooks_list` configuration and generates appropriate script fragments based on target type (native libraries, dynamic classes, or standard Java classes).

Sources: [houseUtil.py:574-612](), [houseUtil.py:468-499](), [houseUtil.py:522-534](), [houseUtil.py:536-555]()

### Dynamic Loading Hook System

House supports hooking dynamically loaded classes through specialized templates:

```mermaid
graph LR
    A["build_dyload_script()"] --> B["Dynamic Path Dictionary"]
    B --> C["Target Array Processing"]
    C --> D["prepare_script_fragment()"]
    D --> E["Hook Fragment Generation"]
    
    E --> F["scripts/hook/hook_dyload_frag.js"]
    F --> G["DexClassLoader Hook"]
    G --> H["Class Loader Enumeration"]
    H --> I["Java.ClassFactory.get()"]
    I --> J["Dynamic Hook Injection"]
```

The dynamic loading system handles three modes:
- `existing`: Hook existing class loader instances
- `new`: Intercept new class loading operations  
- Default: Enumerate and hook all matching loaders

Sources: [houseUtil.py:536-555](), [scripts/hook/hook_dyload_frag.js:1-57]()

## Monitor Scripts

Monitor scripts provide automated API call monitoring across different categories.

### Monitor Script Configuration

```mermaid
graph TD
    A["build_monitor_script()"] --> B["scripts/monitor/monitor_hook.json"]
    B --> C["Monitor Configuration Switches"]
    
    C --> D["SWITCH_FILEIO"]
    C --> E["SWITCH_HTTP"]
    C --> F["SWITCH_WEBVIEW"]
    C --> G["SWITCH_SQL"]
    C --> H["SWITCH_IPC"]
    C --> I["SWITCH_MISC"]
    
    D --> J{"Enabled?"}
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J -->|Yes| K["prepare_monitor_fragment()"]
    J -->|No| L["Skip"]
    
    K --> M["scripts/monitor/monitor_frag.js"]
    M --> N["scripts/monitor/monitor_tpl.js"]
    N --> O["Final Monitor Script"]
```

Monitor scripts are built by processing the monitor configuration switches and generating fragments for each enabled monitoring category.

Sources: [houseUtil.py:661-691](), [houseUtil.py:502-520]()

## Script Caching and Deployment

### Cache Management

```mermaid
graph LR
    A["cache_script()"] --> B["Script Type Detection"]
    
    B --> C["enum_cache"]
    B --> D["hooks_cache"]
    B --> E["monitor_cache"]
    B --> F["intercept_cache"]
    B --> G["preload_cache"]
    
    C --> H["cache/current/enum_script.js"]
    D --> I["cache/current/hook_script.js"]
    E --> J["cache/current/monitor_script.js"]
    F --> K["cache/current/intercept_script.js"]
    G --> L["cache/current/preload_script.js"]
```

Generated scripts are cached in the `cache/current/` directory with specific filenames based on script type.

Sources: [houseUtil.py:153-176]()

### Script Loading and Execution

```mermaid
sequenceDiagram
    participant HU as "houseUtil"
    participant FS as "Frida Session"
    participant TP as "Target Process"
    
    HU->>HU: "Generate Script"
    HU->>HU: "cache_script()"
    HU->>FS: "session.create_script()"
    FS->>FS: "script.on('message', onMessage)"
    FS->>FS: "script.load()"
    FS->>TP: "Inject JavaScript"
    TP-->>FS: "Runtime Messages"
    FS-->>HU: "onMessage() Callback"
    HU-->>HU: "Process & Forward Messages"
```

Scripts are loaded into the target process through Frida's session management, with message handling callbacks processing runtime output.

Sources: [houseUtil.py:823-866](), [houseUtil.py:317-459]()

## Configuration Integration

### Configuration File Processing

The scripting system integrates with House's configuration management through JSON files:

| Configuration File | Purpose | Key Fields |
|-------------------|---------|------------|
| `config/hook_conf.json` | Hook targets | `packagename`, `hooks_list` |
| `config/enum_conf.json` | Enumeration settings | `enum_option`, `class_pattern`, `class_to_find` |
| `config/monitor_conf.json` | Monitor switches | `SWITCH_FILEIO`, `SWITCH_HTTP`, etc. |
| `config/intercept_conf.json` | Intercept targets | `classname`, `methodname`, `overloadIndex` |
| `config/preload_conf.json` | Preload options | `PRELOAD_STETHO`, `PRELOAD_SSLSTRIP` |

The `update_conf()` function synchronizes in-memory state with configuration files, ensuring script generation uses current settings.

Sources: [houseUtil.py:117-142](), [houseUtil.py:31-53]()

---

# Page: Enumeration Scripts

# Enumeration Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/enum/enum_skl.js](scripts/enum/enum_skl.js)
- [scripts/enum/env.js](scripts/enum/env.js)

</details>



This document covers House's enumeration scripting system, which provides comprehensive discovery and information gathering capabilities for Android applications. The enumeration scripts allow users to discover classes, methods, libraries, and environment information from target applications through Frida-based dynamic instrumentation.

For information about script generation and template processing, see [Script Generation and Templates](#5.3). For dynamic hooking capabilities, see [Dynamic Hooking](#5.2).

## Overview

House's enumeration system consists of JavaScript templates that are dynamically generated and injected into target Android applications. The system provides two main enumeration capabilities:

1. **Structural Enumeration** - Discovery of Java classes, methods, class loaders, and native library exports
2. **Environment Enumeration** - Extraction of application context information, file paths, and system details

The enumeration scripts operate within the target application's runtime environment using Frida's Java API and return structured results to the House web interface.

## Core Enumeration Functions

The main enumeration capabilities are implemented in a template-based JavaScript file that provides several core functions:

```mermaid
graph TB
    subgraph "Enumeration Functions"
        A[enumAllClasses] --> B["Returns all loaded Java classes"]
        C[enumClassLoaders] --> D["Returns all class loaders"]
        E[enumDexClasses] --> F["Returns classes from DEX file"]
        G[findClasses] --> H["Returns classes matching pattern"]
        I[enumMethods] --> J["Returns methods in target class"]
        K[enumLibSo] --> L["Returns native library exports"]
    end
    
    subgraph "Frida APIs Used"
        M["Java.enumerateLoadedClassesSync()"]
        N["Java.enumerateClassLoadersSync()"]
        O["DexFile.$new()"]
        P["Java.use()"]
        Q["Module.enumerateExportsSync()"]
    end
    
    A --> M
    C --> N
    E --> O
    I --> P
    K --> Q
```

**Core Enumeration Function Architecture**

Sources: [scripts/enum/enum_skl.js:2-71]()

### Class Discovery Functions

The system provides multiple approaches to class discovery:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `enumAllClasses` | Lists all loaded Java classes | None | Array of class names |
| `enumClassLoaders` | Lists all class loaders | None | Array of class loader objects |
| `enumDexClasses` | Lists classes from APK DEX file | APK path | Array of class names from DEX |
| `findClasses` | Searches classes by pattern | Regex pattern | Matching class names |

The class enumeration functions utilize Frida's Java API to introspect the runtime environment. The `enumAllClasses` function converts internal class notation to standard dot notation by replacing forward slashes with periods [scripts/enum/enum_skl.js:8]().

### Method and Library Analysis

For deeper analysis, the system provides:

- **Method Enumeration**: The `enumMethods` function uses Java reflection to retrieve declared methods from a specified class [scripts/enum/enum_skl.js:56-62]()
- **Native Library Analysis**: The `enumLibSo` function enumerates exported symbols from native libraries, returning symbol names and memory addresses [scripts/enum/enum_skl.js:64-71]()

Sources: [scripts/enum/enum_skl.js:56-71]()

## Template-Based Script Generation

The enumeration script uses Jinja2 templating to generate context-specific code based on user requests:

```mermaid
graph LR
    subgraph "Template Options"
        A["enumAllClasses"]
        B["enumClassLoaders"]
        C["enumDexClasses"]
        D["findClasses"]
        E["enumClassMethods"]
        F["enumLibSo"]
    end
    
    subgraph "Template Variables"
        G["option"]
        H["apk_path"]
        I["class_pattern"]
        J["class_to_find"]
    end
    
    subgraph "Generated Code Blocks"
        K["Conditional execution blocks"]
        L["Parameter substitution"]
        M["Result formatting"]
    end
    
    A --> K
    B --> K
    C --> K
    D --> K
    E --> K
    F --> K
    
    G --> L
    H --> L
    I --> L
    J --> L
    
    K --> M
    L --> M
```

**Template Processing Flow**

The script template contains conditional Jinja2 blocks that generate different enumeration code based on the `option` parameter:

- **Class Enumeration**: When `option == "enumAllClasses"`, the template generates code to call `enumAllClasses()` and format results [scripts/enum/enum_skl.js:80-86]()
- **Pattern Matching**: When `option == "findClasses"`, the template substitutes the `class_pattern` variable into a regex search [scripts/enum/enum_skl.js:103-107]()
- **Method Discovery**: When `option == "enumClassMethods"`, the template uses the `class_to_find` parameter to enumerate methods [scripts/enum/enum_skl.js:109-115]()

Sources: [scripts/enum/enum_skl.js:80-128]()

## Environment Information Gathering

The environment enumeration script provides application context discovery:

```mermaid
graph TB
    subgraph "Environment Data Collection"
        A["ActivityThread.currentApplication()"] --> B["Application Context"]
        B --> C["File System Paths"]
        B --> D["Package Information"]
        B --> E["Application Class Name"]
    end
    
    subgraph "Extracted Information"
        F["filesDirectory"]
        G["cacheDirectory"]
        H["externalCacheDirectory"]
        I["codeCacheDirectory"]
        J["obbDir"]
        K["packageCodePath"]
        L["applicationName"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    D --> K
    E --> L
```

**Environment Information Architecture**

The environment script extracts comprehensive application context information by accessing the Android `ActivityThread` and `Application` objects. The script builds a structured data object containing file system paths, cache directories, and application metadata [scripts/enum/env.js:17-26]().

The environment enumeration includes error handling for cases where the application context is not yet available, logging "Hooked too early, no context yet!" when the script executes before the application is fully initialized [scripts/enum/env.js:30]().

Sources: [scripts/enum/env.js:5-32]()

## Result Communication Protocol

Both enumeration scripts use signature-based communication to send results back to the House system:

| Script Type | Signature | Purpose |
|-------------|-----------|---------|
| Structural Enumeration | `-enumMmMmMmMm-` | Identifies enumeration results |
| Environment Enumeration | `t3llm3mor3ab0ut1t` | Identifies environment data |

The scripts use Frida's `send()` function to transmit results, with signatures prepended to enable the House system to categorize and process different types of enumeration data [scripts/enum/enum_skl.js:129](), [scripts/enum/env.js:28]().

The structural enumeration script formats results as newline-separated strings, with JSON serialization for complex data types. The environment script sends results as a JSON-serialized object containing all extracted application context information.

Sources: [scripts/enum/enum_skl.js:129](), [scripts/enum/env.js:28]()

---

# Page: Dynamic Hooking

# Dynamic Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseUtil.py](houseUtil.py)
- [scripts/hook/hook_dyload_frag.js](scripts/hook/hook_dyload_frag.js)

</details>



This document covers House's dynamic hooking capabilities, which enable instrumentation of classes and methods that are loaded at runtime via dynamic class loaders like `DexClassLoader`. This extends House's static hooking capabilities to handle dynamically loaded code such as plugins, modules, or code loaded from external DEX files.

For information about standard method hooking, see [Function Hooking and Tracing](#6.2). For script generation and templates, see [Script Generation and Templates](#5.3).

## Overview

Dynamic hooking in House addresses the challenge of instrumenting code that is not available at initial application startup. Many Android applications load additional code at runtime using mechanisms like `DexClassLoader`, `PathClassLoader`, or plugin frameworks. House's dynamic hooking system monitors these class loading operations and applies hooks to target methods as they become available.

The system works by:
1. Intercepting class loader operations
2. Detecting when target classes are loaded from specified paths
3. Applying hooks to methods within those dynamically loaded classes
4. Managing class loader contexts to ensure proper instrumentation

## Dynamic Hooking Architecture

```mermaid
graph TB
    subgraph "Hook Configuration"
        HooksList["hooks_list"]
        DyloadPath["dyload_path"]
        DynamicHookOption["dynamicHookOption"]
    end
    
    subgraph "Script Generation"
        BuildHookScript["build_hook_script()"]
        BuildDyloadScript["build_dyload_script()"]
        PrepareScriptFragment["prepare_script_fragment()"]
    end
    
    subgraph "Template Rendering"
        DyloadFragTemplate["hook_dyload_frag.js"]
        HookFragTemplate["hook_frag.js"]
        JinjaRender["render()"]
    end
    
    subgraph "Target Environment"
        DexClassLoader["DexClassLoader"]
        ClassLoaderEnum["Java.enumerateClassLoaders()"]
        LoadClass["loadClass.overload()"]
        TargetClasses["Dynamically Loaded Classes"]
    end
    
    HooksList --> BuildHookScript
    BuildHookScript --> BuildDyloadScript
    BuildDyloadScript --> PrepareScriptFragment
    PrepareScriptFragment --> JinjaRender
    JinjaRender --> DyloadFragTemplate
    JinjaRender --> HookFragTemplate
    
    DyloadFragTemplate --> DexClassLoader
    DexClassLoader --> ClassLoaderEnum
    DexClassLoader --> LoadClass
    ClassLoaderEnum --> TargetClasses
    LoadClass --> TargetClasses
    
    DyloadPath --> BuildDyloadScript
    DynamicHookOption --> DyloadFragTemplate
    
    style BuildHookScript fill:#e1f5fe
    style BuildDyloadScript fill:#e8f5e8
    style DyloadFragTemplate fill:#fff3e0
```

**Dynamic Hooking Script Generation Flow**

Sources: [houseUtil.py:574-612](), [houseUtil.py:536-556](), [scripts/hook/hook_dyload_frag.js:1-57]()

## Script Generation System

The dynamic hooking system generates JavaScript code through a multi-stage process that combines configuration data with template rendering.

### Hook Configuration Structure

Dynamic hooks are configured as part of the main `hooks_list` in `house_global.hook_conf`. Each hook entry can include:

| Field | Type | Description |
|-------|------|-------------|
| `classname` | string | Target class name to hook |
| `methodname` | string | Target method name to hook |
| `dyload_path` | string | Path identifier for the dynamic class loader |
| `dynamicHookOption` | string | Hooking strategy (`existing`, `new`, or default) |
| `overload_type` | string | Method overload specification |
| `instruction` | string | Custom instrumentation code |

### Script Building Process

The `build_hook_script()` function processes hook configurations and separates them into different categories:

```mermaid
flowchart TD
    StartBuild["build_hook_script()"] --> ProcessHooks["Process hooks_list entries"]
    ProcessHooks --> CheckType{"Check hook type"}
    
    CheckType -->|".so in classname"| NativeScript["Add to nativescript"]
    CheckType -->|"dyload_path exists"| DyloadDict["Add to dy_dic[dyload_path]"]
    CheckType -->|"regular hook"| BasicScript["Add to basicscript"]
    
    DyloadDict --> BuildDyload["build_dyload_script(dy_dic)"]
    BuildDyload --> RenderTemplate["render('hook_tpl.js', context)"]
    BasicScript --> RenderTemplate
    NativeScript --> RenderTemplate
    
    RenderTemplate --> CacheScript["cache_script('hooks_cache')"]
    
    style StartBuild fill:#e3f2fd
    style BuildDyload fill:#e8f5e8
    style RenderTemplate fill:#fff3e0
```

**Hook Script Building Process**

Sources: [houseUtil.py:574-612](), [houseUtil.py:536-556]()

## DexClassLoader Interception Methods

House provides three different strategies for intercepting dynamically loaded classes, controlled by the `dynamicHookOption` parameter:

### Default Strategy (Enumeration + Interception)

The default approach combines class loader enumeration with method interception:

```javascript
Java.enumerateClassLoaders({
    onMatch: function (loader) {
        if (String(loader).includes("{{dyload_path}}")) {
            var orig_cl = Java.classFactory.loader;
            Java.classFactory.loader = loader;
            {{hook_frag_script}}
            Java.classFactory.loader = orig_cl
        }
    },
    onComplete: function () {}
});

DexClassLoader.loadClass.overload('java.lang.String').implementation = function () {
    var ret_class = this.loadClass.apply(this, arguments);
    if (String(this).includes("{{dyload_path}}")) {
        var active_classloader = ret_class.getClassLoader();
        var factory = Java.ClassFactory.get(active_classloader)
        {{hook_frag_script}}
    }
    return ret_class
};
```

### Existing ClassLoader Strategy

For existing class loaders that have already loaded the target classes:

```javascript
Java.enumerateClassLoaders({
    onMatch: function (loader) {
        if (String(loader).includes("{{dyload_path}}")) {
            var factory = Java.ClassFactory.get(active_classloader)
            {{hook_frag_script}}
        }
    },
    onComplete: function () {}
});
```

### New ClassLoader Strategy

For intercepting new class loading operations:

```javascript
DexClassLoader.loadClass.overload('java.lang.String').implementation = function () {
    var ret_class = this.loadClass.apply(this, arguments);
    if (String(this).includes("{{dyload_path}}")) {
        var active_classloader = ret_class.getClassLoader();
        var factory = Java.ClassFactory.get(active_classloader)
        {{hook_frag_script}}
    }
    return ret_class
};
```

Sources: [scripts/hook/hook_dyload_frag.js:1-57]()

## Dynamic Hook Fragment Generation

The `build_dyload_script()` function creates the complete dynamic hooking script by processing dictionary entries that group hooks by their `dyload_path`:

```mermaid
graph LR
    subgraph "Input Structure"
        DyDic["dy_dic = {<br/>dyload_path: [<br/>[clazz_name, method_name, overload_type, instruction, dynamicHookOption]<br/>]<br/>}"]
    end
    
    subgraph "Processing Loop"
        IteratePaths["for dyload_path, target_array in dy_dic.items()"]
        IterateTargets["for target in target_array"]
        PrepareFragment["prepare_script_fragment(clazz_name, method_name, 'hook', is_dynamic=True)"]
    end
    
    subgraph "Template Context"
        Context["context = {<br/>'dyload_path': dyload_path,<br/>'hook_frag_script': hook_frag_script,<br/>'dynamicHookOption': dynamicHookOption<br/>}"]
    end
    
    subgraph "Output"
        RenderDyload["render('hook_dyload_frag.js', context)"]
        FinalScript["Complete dynamic hooking script"]
    end
    
    DyDic --> IteratePaths
    IteratePaths --> IterateTargets
    IterateTargets --> PrepareFragment
    PrepareFragment --> Context
    Context --> RenderDyload
    RenderDyload --> FinalScript
    
    style DyDic fill:#e8f5e8
    style Context fill:#fff3e0
    style FinalScript fill:#e3f2fd
```

**Dynamic Hook Script Generation**

The function supports both regular and mini hook variants by passing the `is_mini` parameter, which affects the template selection and hook fragment generation.

Sources: [houseUtil.py:536-556]()

## Integration with Main Hooking System

Dynamic hooks are integrated into House's main hooking architecture through the configuration and script generation systems:

### Configuration Management

Dynamic hook configurations are stored alongside regular hooks in `house_global.hook_conf['hooks_list']`. The `update_conf()` function persists these configurations to `./config/hook_conf.json`.

### Script Loading and Execution

The generated dynamic hooking scripts are included in the main hook script template and loaded together with other hooks through the `load_script()` function. The system manages script lifecycle including:

- Script generation and caching via `cache_script()`
- Loading through Frida's `create_script()` and `load()` methods
- Message handling through `onMessage()` callbacks
- Cleanup through `unload_script()` operations

### Real-time Updates

Dynamic hooks benefit from House's real-time update system:
- Configuration changes trigger script regeneration
- New hooks can be added or removed without restarting the target application
- Hook results are delivered through the same SocketIO event system used for regular hooks

Sources: [houseUtil.py:117-142](), [houseUtil.py:823-867](), [houseUtil.py:153-177]()

## Usage Scenarios

Dynamic hooking is particularly useful for:

1. **Plugin-based Applications**: Hooking code in application plugins loaded at runtime
2. **Modular Applications**: Instrumenting modules loaded through custom class loaders
3. **Dynamic Code Loading**: Analyzing code downloaded and executed at runtime
4. **Obfuscated Applications**: Targeting code that uses dynamic loading as an anti-analysis technique

The system provides flexibility to handle various dynamic loading patterns while maintaining the same hook configuration and management interface as standard hooks.

Sources: [houseUtil.py:574-612](), [houseUtil.py:614-650](), [scripts/hook/hook_dyload_frag.js:1-57]()

---

# Page: Script Generation and Templates

# Script Generation and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseStatic.py](houseStatic.py)
- [houseUtil.py](houseUtil.py)

</details>



This document covers House's script generation and templating system, which dynamically creates Frida JavaScript code from Jinja2 templates. The system transforms user configurations into executable instrumentation scripts that are deployed to target Android applications.

For information about how these generated scripts are deployed and managed, see [Script Management System](#3.3). For details about specific script functionality like enumeration and hooking, see [Enumeration Scripts](#5.1) and [Dynamic Hooking](#5.2).

## Template System Overview

House uses Jinja2 templating to generate customized Frida JavaScript code based on user configurations and target application requirements. The templating system separates script logic from configuration data, enabling dynamic generation of instrumentation code.

```mermaid
graph TB
    subgraph "Template Sources"
        HookTpl["./scripts/hook/hook_tpl.js<br/>Main Hook Template"]
        HookFrag["./scripts/hook/hook_frag.js<br/>Hook Fragment Template"]
        MonitorTpl["./scripts/monitor/monitor_tpl.js<br/>Monitor Template"]
        EnumSkl["./scripts/enum/enum_skl.js<br/>Enumeration Template"]
        InterceptTpl["./scripts/intercept/intercept.js<br/>Intercept Template"]
    end
    
    subgraph "Configuration Sources"
        HookConf["house_global.hook_conf<br/>Hook Configuration"]
        MonitorConf["house_global.monitor_conf<br/>Monitor Configuration"] 
        EnumConf["house_global.enum_conf<br/>Enumeration Configuration"]
        PackageName["house_global.packagename<br/>Target Package"]
    end
    
    subgraph "Generation Functions"
        RenderFunc["render()<br/>Jinja2 Renderer"]
        BuildHook["build_hook_script()<br/>Hook Script Builder"]
        BuildMonitor["build_monitor_script()<br/>Monitor Script Builder"]
        BuildEnum["build_enum_script()<br/>Enum Script Builder"]
    end
    
    subgraph "Generated Scripts"
        CacheHook["./cache/current/hook_script.js"]
        CacheMonitor["./cache/current/monitor_script.js"]
        CacheEnum["./cache/current/enum_script.js"]
        CacheIntercept["./cache/current/intercept_script.js"]
    end
    
    HookTpl --> RenderFunc
    HookFrag --> RenderFunc
    MonitorTpl --> RenderFunc
    EnumSkl --> RenderFunc
    InterceptTpl --> RenderFunc
    
    HookConf --> BuildHook
    MonitorConf --> BuildMonitor
    EnumConf --> BuildEnum
    PackageName --> BuildHook
    PackageName --> BuildMonitor
    PackageName --> BuildEnum
    
    RenderFunc --> BuildHook
    RenderFunc --> BuildMonitor  
    RenderFunc --> BuildEnum
    
    BuildHook --> CacheHook
    BuildMonitor --> CacheMonitor
    BuildEnum --> CacheEnum
```

*Sources: [houseUtil.py:461-466](), [houseUtil.py:574-612](), [houseUtil.py:661-692](), [houseUtil.py:694-703]()*

## Core Rendering Engine

The `render()` function provides the foundation for all template processing in House. It creates a Jinja2 environment and renders templates with provided context data.

```mermaid
graph LR
    subgraph "Template Rendering Process"
        TemplPath["tpl_path<br/>Template File Path"]
        Context["context<br/>Template Variables"]
        
        TemplPath --> JinjaEnv["jinja2.Environment<br/>FileSystemLoader"]
        Context --> JinjaEnv
        
        JinjaEnv --> GetTemplate["get_template()<br/>Load Template"]
        GetTemplate --> RenderTemplate["render(context)<br/>Generate Script"]
        
        RenderTemplate --> GeneratedJS["Generated JavaScript<br/>Frida Script"]
    end
```

The rendering process follows this pattern:
1. Split template path into directory and filename
2. Create Jinja2 environment with FileSystemLoader
3. Load template file
4. Render with provided context variables
5. Return generated JavaScript code

*Sources: [houseUtil.py:461-466]()*

## Script Fragment Generation

House generates different types of script fragments based on the target instrumentation type. The `prepare_script_fragment()` function creates code snippets for individual hooks or intercepts.

| Script Type | Template Path | Purpose |
|-------------|---------------|---------|
| `inspect` | `./scripts/intercept/inspect.js` | Method signature inspection |
| `intercept` | `./scripts/intercept/intercept.js` | Function interception and REPL |
| `hookmini` | `./scripts/hook/hook_mini_frag.js` | Minimal hook fragment |
| `hook` | `./scripts/hook/hook_frag.js` | Full hook fragment |

### Context Variables for Script Fragments

Each script fragment receives a context dictionary containing:

- `clazz_name`: Target class name
- `method_name`: Target method name  
- `clazz_hook`: Generated hook variable name
- `method_hook`: Generated method hook variable name
- `overloadIndex`: Method overload index
- `overload_type`: Overload signature information
- `instruction`: Additional hook instructions
- `is_dynamic`: Dynamic loading flag

*Sources: [houseUtil.py:468-500](), [houseUtil.py:470-479]()*

## Script Builder Functions

House provides specialized builder functions for different script types, each handling specific instrumentation requirements.

```mermaid
graph TB
    subgraph "Hook Script Building"
        HooksList["house_global.hook_conf['hooks_list']<br/>Hook Configurations"]
        
        HooksList --> ProcessEntries["Process Hook Entries"]
        ProcessEntries --> BasicScript["Basic Java Hooks<br/>prepare_script_fragment()"]
        ProcessEntries --> NativeScript["Native Library Hooks<br/>prepare_native_script_fragment()"]
        ProcessEntries --> DyloadScript["Dynamic Loading Hooks<br/>build_dyload_script()"]
        
        BasicScript --> CombineScripts["Combine Script Fragments"]
        NativeScript --> CombineScripts
        DyloadScript --> CombineScripts
        
        CombineScripts --> HookTpl["render('./scripts/hook/hook_tpl.js')"]
        HookTpl --> CacheHook["cache_script('hooks_cache')"]
    end
    
    subgraph "Monitor Script Building"
        MonitorConf["./scripts/monitor/monitor_hook.json<br/>Monitor Configuration"]
        MonitorSwitches["house_global.monitor_conf<br/>Switch Settings"]
        
        MonitorConf --> FilterTypes["Filter by SWITCH_* Settings"]
        MonitorSwitches --> FilterTypes
        FilterTypes --> MonitorFrags["prepare_monitor_fragment()"]
        MonitorFrags --> MonitorTpl["render('./scripts/monitor/monitor_tpl.js')"]
        MonitorTpl --> CacheMonitor["cache_script('monitor_cache')"]
    end
```

*Sources: [houseUtil.py:574-612](), [houseUtil.py:661-692]()*

## Dynamic Loading Script Generation

The `build_dyload_script()` function handles complex scenarios where classes are loaded dynamically at runtime. It groups hooks by their dynamic loading path and generates appropriate loading scripts.

### Dynamic Loading Process

1. **Group by Loading Path**: Hooks are organized by `dyload_path`
2. **Generate Hook Fragments**: Each target method gets a hook fragment
3. **Apply Dynamic Hook Options**: Supports `only_new`, `only_existing`, or `both` modes
4. **Render Loading Template**: Uses `hook_dyload_frag.js` or `hook_dyload_frag_mini.js`

```mermaid
graph LR
    subgraph "Dynamic Loading Data Structure"
        DyDic["dy_dic<br/>{dyload_path: [[clazz_name, method_name, overload_type, instruction, dyload_loadClassFlag]]}"]
        
        DyDic --> ProcessPath["For each dyload_path"]
        ProcessPath --> ProcessTargets["For each target array"]
        ProcessTargets --> GenFragment["prepare_script_fragment(is_dynamic=True)"]
        GenFragment --> RenderDyload["render('scripts/hook/hook_dyload_frag.js')"]
    end
```

The dynamic hook options are defined in `houseStatic.py`:

```python
class dynamicHookOption(Enum):
    only_new = "new"
    only_existing = "existing"  
    both = "all"
```

*Sources: [houseUtil.py:536-556](), [houseStatic.py:50-54]()*

## Script Caching System

Generated scripts are cached to the `./cache/current/` directory to improve performance and enable script reuse. The `cache_script()` function handles different script types.

| Cache Option | File Path | Description |
|--------------|-----------|-------------|
| `enum_cache` | `./cache/current/enum_script.js` | Enumeration scripts |
| `env_cache` | `./cache/current/env_script.js` | Environment scripts |
| `hooks_cache` | `./cache/current/hook_script.js` | Hook scripts |
| `hooks_cache_mini` | `./cache/current/hook_script_mini.js` | Mini hook scripts |
| `intercept_cache` | `./cache/current/intercept_script.js` | Intercept scripts |
| `monitor_cache` | `./cache/current/monitor_script.js` | Monitor scripts |
| `preload_cache` | `./cache/current/preload_script.js` | Preload scripts |

### Cache Initialization

The `init_cache()` function ensures all necessary cache directories and files exist:

```mermaid
graph TB
    subgraph "Cache Directory Structure"
        CacheRoot["./cache/"]
        CacheRoot --> HookDir["./cache/hook/"]
        CacheRoot --> EnumDir["./cache/enum/"]
        CacheRoot --> InterceptDir["./cache/intercept/"]
        CacheRoot --> CurrentDir["./cache/current/"]
        CacheRoot --> LogDir["./cache/log/"]
        
        CurrentDir --> EnumJS["enum_script.js"]
        CurrentDir --> HookJS["hook_script.js"]
        LogDir --> MessageJSON["message.json"]
        LogDir --> MonitorJSON["monitor.json"]
    end
```

*Sources: [houseUtil.py:153-177](), [houseUtil.py:56-80]()*

## Template Context Generation

Different script types require specific context variables for proper template rendering. House builds these contexts based on application state and user configurations.

### Environment Script Context
- `packageName`: Target application package name

### Hook Script Context  
- `scripts`: Combined basic hook fragments
- `native_scripts`: Native library hook fragments
- `dyloadscript`: Dynamic loading hook scripts

### Monitor Script Context
- `scripts`: Combined monitor fragments filtered by switch settings

### Preload Script Context
- `application_name`: Application name from environment configuration
- `PRELOAD_STETHO`: Stetho sideloading flag
- `PRELOAD_SSLSTRIP`: SSL strip flag  
- `PRELOAD_SETPROXY`: Proxy setting flag

*Sources: [houseUtil.py:652-659](), [houseUtil.py:606-608](), [houseUtil.py:687-688](), [houseUtil.py:749-757]()*

---

# Page: User Interface Guide

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gifs/monitor.png](gifs/monitor.png)
- [houseSock.py](houseSock.py)

</details>



This document provides a comprehensive guide to using House's web-based user interface for dynamic mobile analysis. It covers the web GUI's features, workflows, and technical implementation details for interacting with Android applications through Frida instrumentation.

For information about the underlying system architecture and core components, see [System Architecture](#3). For details about script generation and templates, see [Scripting System](#5).

## Web Interface Architecture

House implements a real-time web interface using Flask as the HTTP server and SocketIO for bidirectional communication. The interface provides immediate feedback from instrumented Android applications through WebSocket connections.

```mermaid
graph TB
    subgraph "Browser Client"
        WebUI["Web Interface"]
        JSClient["JavaScript Client"]
    end
    
    subgraph "Flask Application"
        AppPy["app.py HTTP Routes"]
        SocketHandler["houseSock.py Event Handlers"]
    end
    
    subgraph "Real-time Communication"
        SocketIO["SocketIO /eventBus"]
        Auth["Authentication System"]
    end
    
    subgraph "Backend Processing"
        HouseUtil["houseUtil.py Script Management"]
        GlobalState["houseGlobal.py State Management"]
    end
    
    WebUI --> JSClient
    JSClient <--> SocketIO
    SocketIO --> Auth
    Auth --> SocketHandler
    SocketHandler --> HouseUtil
    SocketHandler --> GlobalState
    AppPy --> GlobalState
```

**SocketIO Event Flow Architecture**

```mermaid
graph LR
    subgraph "Authentication Events"
        Connect["connect"]
        Auth["authentication"]
    end
    
    subgraph "Device Management Events"
        RefreshDev["refresh_device"]
        SetDevice["set_device_id"]
        SetPkg["setPackage"]
    end
    
    subgraph "Enumeration Events"
        SetEnum["setEnumConfig"]
        DoEnv["doEnv"]
        LoadEnum["loadEnumScript"]
    end
    
    subgraph "Hooking Events"
        GenScript["gen_script"]
        GenMini["gen_script_mini"]
        LoadHook["loadHookScript"]
        UnloadScript["unload_script"]
    end
    
    subgraph "Interception Events"
        DoInspect["doInspect"]
        GenIntercept["genIntercept"]
        LoadIntercept["load_intercept_script"]
        InterceptParam["intercept_param"]
    end
    
    subgraph "Monitoring Events"
        LoadMonitor["loadMonitor"]
        UnloadMonitor["unloadMonitor"]
        GetMonMsg["get_monitor_message"]
    end
    
    Connect --> Auth
    Auth --> RefreshDev
    RefreshDev --> SetEnum
    SetEnum --> GenScript
    GenScript --> DoInspect
    DoInspect --> LoadMonitor
```

Sources: [houseSock.py:59-488](), [app.py](), [houseGlobal.py]()

## User Authentication and Session Management

The web interface uses a token-based authentication system through SocketIO. Each session requires authentication before accessing analysis features.

| Authentication Component | Implementation | Purpose |
|--------------------------|----------------|---------|
| `User` class | [houseSock.py:33-40]() | User session representation |
| `session_user` | [houseSock.py:41]() | Global session user instance |
| `authenticated_only` decorator | [houseSock.py:50-57]() | Protects SocketIO events |
| `random_token` | [houseGlobal.py]() | Session authentication token |

**Authentication Flow**

```mermaid
sequenceDiagram
    participant Browser
    participant SocketIO
    participant Auth["Authentication System"]
    participant Session["Session Management"]
    
    Browser->>SocketIO: "connect" event
    SocketIO->>Browser: "Connected" log message
    Browser->>SocketIO: "authentication" with uuid
    SocketIO->>Auth: hmac.compare_digest(uuid, random_token)
    Auth-->>SocketIO: Authentication result
    alt Authentication Success
        SocketIO->>Session: login_user(User(uuid))
        SocketIO->>Browser: "authenticated.." event
    else Authentication Failed
        SocketIO->>Browser: "auth_failed.." event
    end
```

Sources: [houseSock.py:59-73](), [houseGlobal.py]()

## Device Management Interface

The device management section handles Android device detection, selection, and package configuration through dedicated SocketIO events.

**Device Management Workflow**

```mermaid
graph TD
    RefreshDevice["refresh_device Event"] --> GetDevice["houseUtil.getDevice()"]
    GetDevice --> FridaEnum["frida.enumerate_devices()"]
    FridaEnum --> UpdateGlobal["house_global.device Update"]
    
    SetDeviceId["set_device_id Event"] --> UnloadScripts["unload_script()"]
    UnloadScripts --> SetDevice["houseUtil.setDevice(device_id)"]
    SetDevice --> UpdateDeviceState["Device State Update"]
    
    SetPackage["setPackage Event"] --> UpdatePkgName["house_global.package_name"]
    UpdatePkgName --> SetPkgUtil["houseUtil.setPackage()"]
    SetPkgUtil --> EmitUpdate["emit('update_package')"]
```

**Key Device Management Events**

| Event Name | Parameters | Function | Purpose |
|------------|------------|----------|---------|
| `refresh_device` | None | [houseSock.py:87-91]() | Refresh connected device list |
| `set_device_id` | `{id: device_id}` | [houseSock.py:106-113]() | Select target device |
| `setPackage` | `{packagename: pkg}` | [houseSock.py:115-121]() | Set target package name |

Sources: [houseSock.py:87-121](), [houseUtil.py]()

## Enumeration Interface Operations

The enumeration interface discovers classes, methods, and system information from target applications through configurable scripts and templates.

**Enumeration Configuration Flow**

```mermaid
graph TB
    SetEnumConfig["setEnumConfig Event"] --> ParseOptions["Parse enum_option, class_to_find, class_pattern"]
    ParseOptions --> UpdateGlobal["Update house_global enum settings"]
    UpdateGlobal --> UpdateConf["houseUtil.update_conf()"]
    UpdateConf --> EmitDone["emit('EnumConfigDone')"]
    
    DoEnv["doEnv Event"] --> BuildEnvScript["houseUtil.build_env_script()"]
    BuildEnvScript --> LoadScript["houseUtil.load_script()"]
    LoadScript --> EmitEnvInfo["emit('update_env_info')"]
    
    LoadEnumScript["loadEnumScript Event"] --> CacheScript["houseUtil.cache_script('enum_cache')"]
    CacheScript --> LoadEnum["houseUtil.load_script()"]
    LoadEnum --> UpdateEnumMsg["emit('update_enum_messages')"]
```

**Enumeration Event Parameters**

| Event | Parameters | Global State Updated | Purpose |
|-------|------------|---------------------|---------|
| `setEnumConfig` | `option`, `class_to_find`, `class_pattern` | `house_global.enum_class`, `house_global.enum_class_pattern`, `house_global.enum_option` | Configure enumeration settings |
| `doEnv` | None | `house_global.script_to_load` | Load environment enumeration script |
| `loadEnumScript` | `{script: js_code}` | `house_global.enum_script_to_load` | Execute custom enumeration script |

Sources: [houseSock.py:123-136](), [houseSock.py:325-334](), [houseSock.py:308-323]()

## Function Hooking and Tracing System

The hooking interface enables dynamic instrumentation of target application methods with support for both full and mini script generation modes.

**Hook Script Generation Process**

```mermaid
graph TB
    GenScript["gen_script Event"] --> UpdateHooksList["house_global.hooks_list = message.hooks_list"]
    UpdateHooksList --> UpdateConf1["houseUtil.update_conf()"]
    UpdateConf1 --> BuildHookScript["houseUtil.build_hook_script()"]
    BuildHookScript --> EmitHooks["emit('update_hooks')"]
    
    GenScriptMini["gen_script_mini Event"] --> UpdateHooksListMini["house_global.hooks_list = message.hooks_list"]
    UpdateHooksListMini --> UpdateConf2["houseUtil.update_conf()"]
    UpdateConf2 --> BuildMiniScript["houseUtil.build_hook_mini_script()"]
    BuildMiniScript --> EmitHooksMini["emit('update_hooks_mini')"]
    
    LoadHookScript["loadHookScript Event"] --> CacheHookScript["houseUtil.cache_script('hooks_cache')"]
    CacheHookScript --> LoadScript["houseUtil.load_script()"]
    LoadScript --> EmitHookMsg["emit('new_hook_message')"]
```

**Hook Management Events**

| Event Name | Parameters | Cache Location | Script Type |
|------------|------------|----------------|-------------|
| `gen_script` | `{hooks_list: []}` | N/A | Full hook script with detailed output |
| `gen_script_mini` | `{hooks_list: []}` | N/A | Minimal hook script with reduced output |
| `loadHookScript` | `{script: js_code}` | `./cache/hooks_cache` | Custom JavaScript hook script |
| `unload_script` | None | N/A | Unload all active scripts |
| `clear_hookMessage` | None | N/A | Clear hook message history |

Sources: [houseSock.py:239-247](), [houseSock.py:249-257](), [houseSock.py:289-306](), [houseSock.py:259-263](), [houseSock.py:265-269]()

## Function Interception and REPL Interface

The interception system provides dynamic function argument modification and JavaScript REPL capabilities for advanced analysis scenarios.

**Function Interception Workflow**

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant Sock as "houseSock.py"
    participant Util as "houseUtil.py"
    participant Frida as "Frida Script"
    participant Target as "Target App"
    
    UI->>Sock: "doInspect" event {ins_classname, ins_methodname}
    Sock->>Util: prepare_script_fragment(classname, methodname, "inspect")
    Util->>Sock: Generated inspection script
    Sock->>Util: load_script()
    Util->>Frida: Deploy inspection script
    Frida->>Target: Hook target method
    Target-->>Frida: Method call intercepted
    Frida-->>Sock: Inspection results
    Sock-->>UI: emit("update_inspect_result")
    
    UI->>Sock: "genIntercept" event {intercept_index}
    Sock->>Util: prepare_script_fragment(classname, methodname, "intercept", overloadIndex)
    Util->>Sock: Generated intercept script
    Sock-->>UI: emit("update_intercept_script")
    
    UI->>Sock: "intercept_param" event {option, data, time}
    Sock->>Frida: script.post({type: 'input', payload, time, option})
    Frida->>Target: Modified parameters forwarded
```

**Interception Event Details**

| Event | Parameters | Configuration File | Purpose |
|-------|------------|-------------------|---------|
| `doInspect` | `ins_classname`, `ins_methodname` | `./config/inspect_conf.json` | Inspect method signatures and overloads |
| `fetchInspect` | None | `./config/inspect_cache.html` | Retrieve cached inspection results |
| `genIntercept` | `intercept_index` | `./config/intercept_conf.json` | Generate interception script for specific overload |
| `load_intercept_script` | `{script: js_code}` | `./cache/intercept_cache` | Load custom interception script |
| `intercept_param` | `option`, `data`, `time` | N/A | Send modified parameters or REPL commands |
| `quitRepl` | None | N/A | Exit REPL mode |

Sources: [houseSock.py:391-417](), [houseSock.py:432-457](), [houseSock.py:460-471](), [houseSock.py:474-488](), [houseSock.py:284-287]()

## Monitoring and Dynamic Loading Features

The monitoring system provides real-time observation of key application operations including file I/O, IPC, HTTP requests, and SQL operations.

**Monitoring Configuration System**

```mermaid
graph TB
    LoadMonitor["loadMonitor Event"] --> ParseMonSettings["Parse monitor_settings"]
    ParseMonSettings --> UpdateMonConf["house_global.monitor_conf"]
    UpdateMonConf --> UpdateConf["houseUtil.update_conf()"]
    UpdateConf --> LoadMonitorScript["houseUtil.loadMonitor()"]
    LoadMonitorScript --> EmitResult["emit('doloadMonitor')"]
    
    GetMonMsg["get_monitor_message Event"] --> EmitMonMsg["emit('update_monitor_message')"]
    EmitMonMsg --> ClearQueue["house_global.monitor_queue = set()"]
    
    UnloadMonitor["unloadMonitor Event"] --> ResetMonConf["Reset monitor_conf to all 0"]
    ResetMonConf --> UnloadMonScript["unload_script('monitor')"]
```

**Dynamic Loading Events**

| Event | Parameters | Configuration | Purpose |
|-------|------------|---------------|---------|
| `loadMonitor` | `{monitor_settings: {}}` | Monitor configuration switches | Load monitoring scripts for various operations |
| `unloadMonitor` | None | Reset all switches to 0 | Unload monitoring scripts |
| `get_monitor_message` | None | N/A | Retrieve monitoring messages and clear queue |
| `clear_monitorMessage` | `{monitor_type: string}` | N/A | Clear specific monitor message type |
| `loadStetho` | None | N/A | Load Stetho debugging interface |
| `runpreload` | `{preload_settings: {}}` | Preload configuration | Execute preload scripts |
| `endpreload` | None | Reset preload configuration | Unload preload scripts |

**Sideloading and Preload System**

```mermaid
graph LR
    LoadStetho["loadStetho Event"] --> PreloadStetho["houseUtil.preload_stetho_script()"]
    PreloadStetho --> StethoEmit["emit('sideload_stetho_error')"]
    
    RunPreload["runpreload Event"] --> UpdatePreloadConf["house_global.preload_conf"]
    UpdatePreloadConf --> RunPreloadScript["houseUtil.run_preload_script()"]
    RunPreloadScript --> PreloadEmit["emit('runpreload')"]
    
    EndPreload["endpreload Event"] --> ResetPreloadConf["Reset preload_conf"]
    ResetPreloadConf --> UnloadPreload["unload_script('preload')"]
```

Sources: [houseSock.py:356-366](), [houseSock.py:380-389](), [houseSock.py:138-144](), [houseSock.py:336-343](), [houseSock.py:345-353](), [houseSock.py:368-377]()

## Script History and Management Interface

House provides comprehensive script history management across all analysis types with save, load, and delete operations.

**History Management System**

| History Type | Event | Cache Directory | Template |
|--------------|-------|-----------------|----------|
| Enumeration | `get_enum_history` | `./cache/enum` | `history.html` |
| Hooks | `get_hooks_history` | `./cache/hook` | `history.html` |
| Interception | `get_intercept_history` | `./cache/intercept` | `history.html` |

**Script Management Operations**

```mermaid
graph TB
    GetHistory["get_*_history Event"] --> MakeTree["houseUtil.make_tree(path, type)"]
    MakeTree --> RenderTemplate["render_template('history.html', tree)"]
    RenderTemplate --> EmitHistory["emit('update_*_history')"]
    
    GetHistoryScript["get_history_script Event"] --> ReadFile["Read script file from filepath"]
    ReadFile --> EmitScriptContent["emit('update_script_content')"]
    
    SaveScript["save_script Event"] --> ValidateOption["Validate option (hook/enum/intercept)"]
    ValidateOption --> WriteFile["Write to ./cache/{option}/{filename}"]
    
    DeleteScript["deleteScript Event"] --> ValidatePath["Validate path starts with ./cache/"]
    ValidatePath --> RemoveFile["os.remove(filename)"]
    RemoveFile --> EmitRefresh["emit('refresh_history_script')"]
```

**Script Management Event Parameters**

| Event | Required Parameters | Optional Parameters | File Operations |
|-------|-------------------|-------------------|-----------------|
| `get_history_script` | `filepath`, `option` | None | Read script file |
| `save_script` | `option`, `script` | `filename` | Write to cache directory |
| `deleteScript` | `path` | None | Delete script file |

Sources: [houseSock.py:146-165](), [houseSock.py:168-178](), [houseSock.py:180-210](), [houseSock.py:211-237]()

---

# Page: Enumeration Features

# Enumeration Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gifs/enum_dex.gif](gifs/enum_dex.gif)
- [gifs/enum_history_script.gif](gifs/enum_history_script.gif)
- [gifs/enum_load.gif](gifs/enum_load.gif)
- [gifs/enum_method1.gif](gifs/enum_method1.gif)
- [gifs/enum_method2.gif](gifs/enum_method2.gif)

</details>



This document covers House's enumeration capabilities accessible through the web interface, including class discovery, method inspection, and environment analysis. For technical details about enumeration script implementation, see [Enumeration Scripts](#5.1). For function hooking workflows that build upon enumeration results, see [Function Hooking and Tracing](#6.2).

## Overview

House provides comprehensive enumeration features that allow security researchers to discover and inspect Android application internals in real-time. These features operate by generating and injecting JavaScript enumeration scripts via Frida, with results displayed through the web interface.

```mermaid
graph TB
    WebUI["Web Interface"] --> SocketIO["houseSock.py Events"]
    SocketIO --> ScriptGen["houseUtil.py Script Generation"]
    ScriptGen --> Templates["scripts/enum/ Templates"]
    ScriptGen --> FridaScript["Generated JavaScript"]
    FridaScript --> AndroidApp["Target Android App"]
    AndroidApp --> Results["Enumeration Results"]
    Results --> WebUI
    
    subgraph "Enumeration Types"
        LoadedClasses["Loaded Classes"]
        DexClasses["DEX File Classes"] 
        Methods["Class Methods"]
        Environment["System Environment"]
    end
```

**Sources:** README.md:93-103, System Architecture Overview diagram

## Class Enumeration

### Loaded Classes Discovery

The loaded classes enumeration feature discovers all classes currently loaded in the target application's memory. This provides a real-time view of what code is active and available for analysis.

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant houseSock
    participant houseUtil
    participant Frida
    participant Android
    
    User->>WebUI: "Click Enumerate Loaded Classes"
    WebUI->>houseSock: "SocketIO enum_loaded event"
    houseSock->>houseUtil: "Generate enumeration script"
    houseUtil->>Frida: "Inject enum script"
    Frida->>Android: "Java.enumerateLoadedClasses()"
    Android-->>Frida: "Class list results"
    Frida-->>houseUtil: "onMessage callback"
    houseUtil-->>houseSock: "Emit results"
    houseSock-->>WebUI: "Display class list"
    WebUI-->>User: "Show enumerated classes"
```

**Sources:** README.md:94-95, gifs/enum_load.gif

### DEX File Class Analysis

DEX file enumeration examines classes defined in the application's DEX files, including those not currently loaded into memory. This provides comprehensive coverage of all available application code.

| Feature | Loaded Classes | DEX Classes |
|---------|---------------|-------------|
| Scope | Runtime memory | Entire DEX file |
| Performance | Fast | Slower |
| Coverage | Active code only | All defined classes |
| Use Case | Runtime analysis | Static code discovery |

**Sources:** README.md:96-97, gifs/enum_dex.gif

## Method Enumeration

### Class Method Discovery

Once classes are identified through enumeration, House can inspect individual classes to discover their methods, constructors, and fields. This feature operates on user-selected classes from previous enumeration results.

```mermaid
graph LR
    ClassList["Enumerated Classes"] --> ClassSelection["User Selects Class"]
    ClassSelection --> MethodEnum["Method Enumeration"]
    MethodEnum --> MethodList["Method Details"]
    
    subgraph "Method Information"
        Constructors["$init Methods"]
        PublicMethods["Public Methods"]
        PrivateMethods["Private Methods"]
        Parameters["Parameter Types"]
        ReturnTypes["Return Types"]
    end
    
    MethodList --> Constructors
    MethodList --> PublicMethods
    MethodList --> PrivateMethods
    MethodList --> Parameters
    MethodList --> ReturnTypes
```

The method enumeration process leverages Frida's reflection capabilities to introspect Java classes and extract detailed method signatures including parameter types and return values.

**Sources:** README.md:98-100, gifs/enum_method1.gif, gifs/enum_method2.gif

## Environment Enumeration

House includes environment enumeration capabilities that gather system information, runtime properties, and application context details. This provides essential context for understanding the target application's operating environment.

**Sources:** scripts/enum/env.js template reference from Script Generation and Deployment System diagram

## Script History Management

### History Tracking

All enumeration operations generate scripts that are tracked in House's history system. This allows researchers to:

- Review previously executed enumeration scripts
- Re-run enumeration operations
- Build upon previous discoveries
- Maintain audit trails of analysis activities

```mermaid
graph TB
    EnumAction["Enumeration Action"] --> ScriptGen["Script Generation"]
    ScriptGen --> ScriptExec["Script Execution"]
    ScriptExec --> HistoryStore["History Storage"]
    ScriptExec --> ResultsDisplay["Results Display"]
    
    HistoryStore --> HistoryView["History Management Interface"]
    HistoryView --> ScriptReplay["Script Re-execution"]
    HistoryView --> ScriptAnalysis["Historical Analysis"]
    
    subgraph "Storage Locations"
        CacheDir["./cache/current/"]
        ConfigFiles["./config/ JSON Files"]
    end
    
    HistoryStore --> CacheDir
    HistoryStore --> ConfigFiles
```

### History Interface Operations

The history management interface provides several key operations:

- **Script Review**: Examine previously generated enumeration scripts
- **Result Replay**: Re-display results from previous enumeration runs  
- **Script Modification**: Edit and re-run modified enumeration scripts
- **Batch Operations**: Execute multiple related enumeration scripts

**Sources:** README.md:101-102, gifs/enum_history_script.gif

## Integration with Analysis Workflow

Enumeration features serve as the foundation for House's broader analysis capabilities. The typical workflow proceeds from enumeration to more targeted analysis:

```mermaid
flowchart TD
    Start["Start Analysis"] --> EnumClasses["Enumerate Classes"]
    EnumClasses --> SelectTarget["Select Target Classes"]
    SelectTarget --> EnumMethods["Enumerate Methods"]
    EnumMethods --> AnalyzeResults["Analyze Method Signatures"]
    AnalyzeResults --> NextStep{"Choose Next Step"}
    
    NextStep --> Hooking["Function Hooking"]
    NextStep --> Interception["Function Interception"]
    NextStep --> Monitoring["Runtime Monitoring"]
    NextStep --> MoreEnum["Additional Enumeration"]
    
    Hooking --> HookingPage["See Function Hooking Guide"]
    Interception --> InterceptionPage["See Function Interception Guide"]
    Monitoring --> MonitoringPage["See Dynamic Loading Guide"]
    MoreEnum --> EnumClasses
```

This enumeration-driven workflow enables systematic analysis of Android applications, starting with broad discovery and narrowing to specific targets for detailed inspection.

**Sources:** Script Generation and Deployment System diagram, Real-time Communication Architecture diagram

---

# Page: Function Hooking and Tracing

# Function Hooking and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gifs/hook.gif](gifs/hook.gif)
- [gifs/hook_history_script.gif](gifs/hook_history_script.gif)

</details>



This document covers House's function hooking and tracing capabilities through the web interface. It explains how to set up hooks on Android application methods, trace function execution in real-time, and manage hook configurations and history. For information about the underlying script generation system, see [Script Generation and Templates](#5.3). For function interception and argument modification, see [Function Interception and REPL](#6.3).

## Overview

Function hooking and tracing in House allows users to dynamically instrument Android applications to monitor method calls, arguments, and return values without modifying the target application. The system supports hooking methods in both statically loaded classes and dynamically loaded dex/jar files.

### Key Capabilities

| Feature | Description |
|---------|-------------|
| **Multiple Function Tracing** | Hook multiple methods simultaneously across different classes |
| **Dynamic Loading Support** | Hook functions in dynamically loaded dex/jar files |
| **Mini Script Option** | Generate lightweight hook scripts for better performance |
| **Real-time Results** | View function call traces as they occur |
| **Hook History Management** | Save, load, and manage hook configurations |
| **Template-based Generation** | Automatic JavaScript hook script generation from templates |

Sources: [README.md:104-116]()

## Function Hooking Workflow

The function hooking process in House follows a structured workflow from method selection to real-time tracing results.

### Hook Setup and Execution Flow

```mermaid
flowchart TD
    A["User Web Interface"] --> B["Select Target Methods"]
    B --> C["Configure Hook Options"]
    C --> D["houseSock.py SocketIO Handler"]
    D --> E["houseUtil.py Script Generation"]
    E --> F["scripts/hook/tpl.js Template Processing"]
    F --> G["Generated Hook Script in cache/"]
    G --> H["frida-python Script Injection"]
    H --> I["Target Android Application"]
    I --> J["Runtime Hook Execution"]
    J --> K["Real-time Results via SocketIO"]
    K --> A
    
    style D fill:#e1f5fe
    style E fill:#f3e5f5
    style I fill:#ffebee
```

**Hook Setup Flow**: Users select methods through the web interface, which triggers script generation from templates via `houseUtil.py`, followed by Frida injection and real-time result streaming back to the interface.

Sources: System architecture diagrams, [README.md:105-106]()

### Script Generation and Template System

```mermaid
graph TB
    subgraph "Template Sources"
        A["scripts/hook/tpl.js<br/>Main Hook Template"]
        B["scripts/hook/hook_dyload_frag.js<br/>Dynamic Loading Fragment"]
    end
    
    subgraph "Configuration Inputs"
        C["User Method Selection"]
        D["Hook Options<br/>(Mini Script, etc.)"]
        E["house_global State"]
    end
    
    subgraph "Script Generation Engine"
        F["houseUtil.py<br/>Template Rendering"]
        G["Jinja2 Processing"]
        H["Configuration Merging"]
    end
    
    subgraph "Output and Deployment"
        I["cache/ Generated Scripts"]
        J["frida-python Loading"]
        K["Target Process Injection"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    
    style F fill:#fff3e0
    style I fill:#e8f5e8
```

**Template Processing**: Hook scripts are generated by processing JavaScript templates with user-specific configurations, supporting both standard hooks and dynamic loading scenarios.

Sources: System architecture diagrams, [README.md:108-112]()

## User Interface Components

### Hook Configuration Interface

The hooking interface provides several key configuration options:

| Configuration | Purpose |
|---------------|---------|
| **Target Class** | Specify the Java class containing methods to hook |
| **Method Selection** | Choose specific methods or use pattern matching |
| **Mini Script Option** | Generate lightweight scripts for better performance |
| **Dynamic Loading** | Enable hooking for dynamically loaded dex/jar files |
| **Constructor Hooking** | Use `$init` as method name for constructor hooks |

### Real-time Tracing Display

Hook execution results are displayed in real-time through the web interface, showing:

- Method invocation timestamps
- Argument values and types
- Return values
- Stack trace information (when enabled)
- Execution context

Sources: [README.md:139](), [README.md:104-116]()

## Hook Management Features

### History and Script Management

```mermaid
sequenceDiagram
    participant UI as "Web Interface"
    participant Sock as "houseSock.py"
    participant Util as "houseUtil.py"
    participant Cache as "cache/ Directory"
    participant Global as "house_global State"
    
    UI->>Sock: "Save Hook Configuration"
    Sock->>Util: "Process Hook Setup"
    Util->>Cache: "Store Generated Script"
    Util->>Global: "Update Hook History"
    Global-->>UI: "Configuration Saved"
    
    UI->>Sock: "Load Previous Hook"
    Sock->>Global: "Retrieve Hook History"
    Global->>Cache: "Load Saved Script"
    Cache-->>Util: "Script Retrieved"
    Util-->>UI: "Hook Configuration Loaded"
```

**History Management**: Users can save hook configurations and generated scripts for reuse, with persistent storage in the cache directory and state management through `house_global`.

Sources: [README.md:115](), System architecture diagrams

### Dynamic Loading Support

House supports hooking functions in dynamically loaded dex/jar files, a capability that requires Frida version 12.8.3 or higher:

```mermaid
graph LR
    subgraph "Target Application"
        A["Main Application Process"]
        B["Dynamically Loaded<br/>dex/jar Files"]
    end
    
    subgraph "Hook Script Components"
        C["scripts/hook/hook_dyload_frag.js<br/>Dynamic Loading Fragment"]
        D["Generated Hook Script"]
    end
    
    subgraph "Runtime Hooking"
        E["Frida Hook Installation"]
        F["Dynamic Class Monitoring"]
        G["Method Interception"]
    end
    
    A --> B
    C --> D
    D --> E
    E --> F
    F --> G
    G --> A
    G --> B
    
    style B fill:#fff8e1
    style C fill:#f1f8e9
```

**Dynamic Loading Hooks**: Specialized script fragments handle hooking in dynamically loaded code, monitoring class loading events and installing hooks as new classes become available.

Sources: [README.md:50-51](), [README.md:56](), [README.md:108-109]()

## Performance Considerations

### Mini Script Option

The Mini Script option generates lightweight hook scripts optimized for performance:

- Reduced JavaScript payload size
- Faster script injection and execution
- Lower memory footprint in target application
- Suitable for high-frequency method calls

### Hook Management Best Practices

| Practice | Benefit |
|----------|---------|
| **Selective Method Hooking** | Avoid hooking too many methods simultaneously |
| **Use Mini Scripts** | For performance-critical scenarios |
| **Regular History Cleanup** | Prevent cache directory bloat |
| **Monitor Resource Usage** | Watch target application performance impact |

Sources: [README.md:52-53](), [README.md:111-112]()

---

# Page: Function Interception and REPL

# Function Interception and REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gifs/int1.gif](gifs/int1.gif)
- [gifs/int2.gif](gifs/int2.gif)
- [gifs/int3.gif](gifs/int3.gif)

</details>



This document covers House's interactive function interception capabilities and the integrated Read-Eval-Print Loop (REPL) interface. Function interception allows security researchers to dynamically modify function arguments, return values, and behavior during runtime analysis of Android applications. The REPL provides an interactive JavaScript environment for advanced customization when House's automatic argument parsing is insufficient.

For information about setting up basic function hooks and tracing, see [Function Hooking and Tracing](#6.2). For details on script generation and templates, see [Script Generation and Templates](#5.3).

## Function Interception Overview

Function interception in House enables real-time modification of function calls as they occur in the target Android application. Unlike basic hooking which only observes function calls, interception allows researchers to:

- Modify function arguments before they are processed
- Change return values dynamically
- Execute custom JavaScript logic within the function context
- Use an interactive REPL for complex scenarios

## Function Interception Flow

```mermaid
sequenceDiagram
    participant "Web Interface" as Web
    participant "houseSock.py" as Sock
    participant "houseUtil.py" as Util
    participant "Frida Script" as Script
    participant "Target App" as App
    participant "REPL Interface" as REPL

    Web->>Sock: "Request function interception"
    Sock->>Util: "Generate intercept script"
    Util->>Script: "Inject intercept hooks"
    Script->>App: "Hook target function"
    
    App->>Script: "Function called"
    Script->>REPL: "Present arguments for modification"
    REPL->>Script: "Modified arguments/logic"
    Script->>App: "Continue with modifications"
    Script->>Sock: "Send results"
    Sock->>Web: "Display intercept results"
```

Sources: [README.md:118-140]()

## REPL Interface Components

The REPL (Read-Eval-Print Loop) interface provides an interactive JavaScript environment embedded within the function interception flow. When House encounters complex argument types or when researchers need custom logic, the REPL allows dynamic script execution.

### REPL Architecture

```mermaid
graph TD
    subgraph "REPL Environment"
        A["JavaScript Context"]
        B["Built-in Functions"]
        C["Function Arguments"]
        D["Return Value Handling"]
    end
    
    subgraph "Built-in REPL Functions"
        E["inspectObject()"]
        F["setRetval()"]
        G["getStackTrace()"]
    end
    
    subgraph "User Interface"
        H["REPL Input Field"]
        I["Execution Results"]
        J["Argument Display"]
    end
    
    A --> B
    B --> E
    B --> F
    B --> G
    C --> A
    A --> D
    H --> A
    A --> I
    C --> J
```

Sources: [README.md:131-137]()

## Built-in REPL Functions

House provides several built-in functions within the REPL context to facilitate common analysis tasks:

### Object Inspection

The `inspectObject(obj)` function uses Java reflection to examine object fields and properties:

- Displays all fields within an object
- Shows field types and values
- Handles complex nested objects
- Useful for understanding custom object structures

### Return Value Modification

The `setRetval(ret)` function allows dynamic modification of function return values:

- Accepts a parameter to use as the new return value
- Attempts to cast the parameter to the correct return type
- Uses the original return value's constructor for type conversion
- Enables dynamic behavior modification

### Stack Trace Analysis

The `getStackTrace()` function provides call stack information:

- Prints the current execution stack trace
- Shows the call hierarchy leading to the intercepted function
- Helps understand execution flow and caller context

Sources: [README.md:132-135]()

## Argument Modification Process

Function interception supports both automatic and manual argument modification approaches:

### Automatic Argument Parsing

For standard data types, House automatically parses and presents function arguments in an editable format. This works well for:

- Primitive types (strings, integers, booleans)
- Common Android framework objects
- Simple data structures

### Manual REPL Intervention

When automatic parsing is insufficient, the REPL interface activates:

```mermaid
flowchart TD
    A["Function Called"] --> B["Argument Analysis"]
    B --> C{"Can Auto-Parse Arguments?"}
    C -->|"Yes"| D["Present Editable Arguments"]
    C -->|"No"| E["Activate REPL Interface"]
    
    D --> F["User Modifies Arguments"]
    E --> G["User Writes Custom JavaScript"]
    
    F --> H["Apply Modifications"]
    G --> H
    H --> I["Continue Function Execution"]
    I --> J["Return Results"]
```

Sources: [README.md:123-129]()

## Integration with House Architecture

Function interception integrates with House's core architecture through several key components:

### Script Generation and Injection

The interception functionality leverages House's script generation system:

- Templates in `scripts/` directory provide base interception logic
- `houseUtil.py` generates customized scripts based on target functions
- Scripts are injected via Frida into the target application process

### Real-time Communication

Interception results flow through House's real-time communication system:

- `houseSock.py` handles WebSocket events for interception requests
- Real-time updates sent to web interface during function execution
- REPL interactions transmitted bidirectionally via SocketIO

### State Management

Function interception state is managed through House's global state system:

- `houseGlobal.py` maintains active interception sessions
- Tracks which functions are currently being intercepted
- Manages REPL session state and context

```mermaid
graph LR
    subgraph "House Core"
        A["houseGlobal.py"]
        B["houseUtil.py"] 
        C["houseSock.py"]
    end
    
    subgraph "Script System"
        D["Interception Templates"]
        E["Generated Scripts"]
        F["Frida Injection"]
    end
    
    subgraph "User Interface"
        G["Intercept Controls"]
        H["REPL Interface"]
        I["Results Display"]
    end
    
    A --> B
    B --> D
    D --> E
    E --> F
    C --> G
    C --> H
    F --> I
    I --> C
```

Sources: [README.md:118-140]()

## Constructor Method Interception

House supports interception of constructor methods with special handling:

- Use `$init` as the method name when targeting constructors
- Constructor interception allows modification of object initialization
- Enables analysis of object creation patterns and dependencies

This capability is particularly useful for understanding how critical objects are instantiated and what parameters affect their behavior.

Sources: [README.md:139]()

---

# Page: Dynamic Loading and Monitoring

# Dynamic Loading and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gifs/dyload.gif](gifs/dyload.gif)
- [gifs/dyload_mini.gif](gifs/dyload_mini.gif)
- [gifs/monitor.png](gifs/monitor.png)
- [gifs/sideload_stetho.png](gifs/sideload_stetho.png)

</details>



This document covers House's dynamic class loading and monitoring capabilities through the web interface. It explains how to hook functions in dynamically loaded dex/jar files, use the monitoring system to track key operations, and leverage sideloading features for enhanced analysis.

For information about basic function hooking and tracing, see [Function Hooking and Tracing](#6.2). For interactive function modification, see [Function Interception and REPL](#6.3).

## Overview

House provides advanced dynamic analysis capabilities that extend beyond static application analysis. The dynamic loading and monitoring features allow analysts to:

- Hook functions in dynamically loaded dex/jar files during runtime
- Monitor key system operations like file I/O and IPC automatically
- Sideload analysis tools like Stetho for enhanced debugging
- Use compact "mini scripts" for focused analysis

## Dynamic Dex/Jar Hooking

House supports hooking functions in classes that are loaded dynamically at runtime, which is essential for analyzing applications that use dynamic class loading, plugin architectures, or obfuscation techniques.

### Hooking Process

```mermaid
flowchart TD
    UI["Web Interface"] --> HouseUtil["houseUtil.py"]
    HouseUtil --> Template["scripts/hook/hook_dyload_frag.js"]
    Template --> Generator["Jinja2 Template Engine"]
    Generator --> Script["Generated Hook Script"]
    Script --> Cache["./cache/current/"]
    Cache --> Frida["frida-python"]
    Frida --> Device["Android Device"]
    Device --> App["Target Application"]
    App --> Results["Runtime Hook Results"]
    Results --> SocketIO["houseSock.py"]
    SocketIO --> UI
```

**Dynamic Hook Script Generation Flow**

The dynamic loading process uses specialized JavaScript templates that can detect and hook classes as they are loaded into the application's runtime environment.

### Script Types

House supports two types of dynamic loading scripts:

| Script Type | Template File | Purpose |
|-------------|---------------|---------|
| Full Dynamic Hook | `scripts/hook/hook_dyload_frag.js` | Complete hooking with detailed logging |
| Mini Script | Optimized template | Lightweight hooking for performance |

### Configuration

Dynamic loading hooks are configured through the same mechanisms as standard hooks but utilize specialized templates designed for runtime class detection.

**Sources:** [README.md:50-56](), system architecture diagrams

## Monitoring System

House's monitoring system provides automated tracking of key Android operations without requiring manual hook setup for each function.

### Monitor Configuration

```mermaid
flowchart LR
    Config["scripts/monitor/monitor_hook.json"] --> HouseUtil["houseUtil.py"]
    HouseUtil --> Template["scripts/monitor/tpl.js"]
    Template --> Generator["Script Generation Engine"]
    Generator --> MonitorScript["Generated Monitor Script"]
    MonitorScript --> Frida["Frida Injection"]
    Frida --> Hooks["Automated Hooks"]
    
    Hooks --> FileIO["File I/O Operations"]
    Hooks --> IPC["Inter-Process Communication"]
    Hooks --> Network["Network Operations"] 
    Hooks --> Storage["Storage Access"]
```

**Monitor Script Generation and Deployment**

### Monitored Operations

The monitoring system automatically instruments the following categories:

- **FILEIO**: File system operations including read, write, and directory access
- **IPC**: Inter-process communication mechanisms
- **Network**: HTTP requests and socket operations  
- **Storage**: Database and SharedPreferences access

### Monitor Interface

The monitoring interface provides real-time visibility into application behavior through the web GUI. Operations are logged with:

- Function signatures and parameters
- Return values and timing information
- Call stack traces when relevant
- Categorized by operation type

**Sources:** [README.md:78-84]()

## Sideloading Capabilities

House supports sideloading external debugging and analysis tools to enhance the analysis environment.

### Stetho Integration

```mermaid
graph TB
    WebUI["House Web Interface"] --> SideloadTab["Preload & Sideload Tab"]
    SideloadTab --> StethoOption["Stetho Sideload"]
    StethoOption --> HouseUtil["houseUtil.py"]
    HouseUtil --> StethoScript["Stetho Injection Script"]
    StethoScript --> Frida["Frida Runtime"]
    Frida --> TargetApp["Target Application"]
    
    TargetApp --> ChromeDevTools["Chrome DevTools Interface"]
    TargetApp --> UIInspection["UI Hierarchy Inspection"]
    TargetApp --> DBAccess["Database Browser"]
    TargetApp --> StorageView["Storage Viewer"]
```

**Stetho Sideloading Architecture**

Stetho sideloading enables:

- **UI Inspection**: Real-time view hierarchy examination
- **Database Access**: Direct SQLite database browsing
- **Network Monitoring**: HTTP request/response inspection
- **Storage Analysis**: SharedPreferences and file system access

### Future Sideload Features

The sideloading system is designed to support additional tools:

- SSL certificate pinning bypass
- Custom debugging interfaces
- Third-party analysis frameworks

**Sources:** [README.md:87-91]()

## Script Management

### Script Generation Pipeline

```mermaid
flowchart TD
    UserAction["User Interface Action"] --> ScriptType{"Script Type?"}
    
    ScriptType -->|Dynamic Hook| DyloadTemplate["hook_dyload_frag.js"]
    ScriptType -->|Monitor| MonitorTemplate["monitor/tpl.js"] 
    ScriptType -->|Sideload| SideloadScript["Sideload Script"]
    
    DyloadTemplate --> HouseUtil["houseUtil.py"]
    MonitorTemplate --> HouseUtil
    SideloadScript --> HouseUtil
    
    HouseUtil --> ConfigData["Configuration Data"]
    HouseUtil --> Jinja2["Jinja2 Rendering"]
    Jinja2 --> GeneratedScript["Generated JavaScript"]
    GeneratedScript --> Cache["./cache/current/"]
    
    Cache --> FridaPython["frida-python"]
    FridaPython --> DeviceSession["Device Session"]
    DeviceSession --> ScriptInjection["Script Injection"]
```

**Complete Script Generation and Deployment Pipeline**

### Global State Management

The dynamic loading and monitoring features integrate with House's global state through `houseGlobal.py`:

- **Device Management**: Active device and session tracking
- **Script State**: Loaded script references and status
- **Configuration**: Template parameters and user preferences
- **Real-time Updates**: SocketIO event coordination via `houseSock.py`

### Mini Script Mode

Mini scripts provide a performance-optimized alternative for scenarios requiring minimal overhead:

- Reduced logging verbosity
- Focused on specific function signatures
- Lower memory footprint
- Faster execution for high-frequency hooks

**Sources:** [README.md:52-53](), system architecture diagrams

## Requirements and Compatibility

### Frida Version Requirements

Dynamic dex/jar hooking requires Frida version 12.8.3 or higher for proper functionality. Earlier versions may not support runtime class detection mechanisms.

### Device Configuration

- Rooted Android device with `frida-server` running
- USB debugging enabled
- Sufficient device resources for script injection

### Performance Considerations

- Dynamic loading hooks may impact application performance
- Monitor scripts generate significant logging data
- Sideloaded tools add additional memory overhead

**Sources:** [README.md:56]()

---

# Page: Configuration and Device Management

# Configuration and Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [houseGlobal.py](houseGlobal.py)
- [houseUtil.py](houseUtil.py)

</details>



This document covers House's configuration system and device management capabilities. The configuration system manages persistent settings through JSON files, while the device management system handles Android device discovery, connection, and session management via Frida. Together, these systems enable House to maintain state across sessions and connect to target Android devices for dynamic analysis.

For detailed device setup procedures, see [Device Setup and Connection](#7.1). For in-depth configuration file documentation, see [Configuration Files](#7.2).

## Configuration System Architecture

House uses a JSON-based configuration system that persists user settings, analysis configurations, and application state. The system is centered around the `houseGlobal` class which maintains runtime state, while utility functions handle file I/O and initialization.

**Configuration System Components**

```mermaid
graph TB
    subgraph "Runtime State"
        houseGlobal["houseGlobal class"]
        hook_conf["hook_conf dict"]
        enum_conf["enum_conf dict"] 
        inspect_conf["inspect_conf dict"]
        env_conf["env_conf dict"]
        monitor_conf["monitor_conf dict"]
        preload_conf["preload_conf dict"]
    end
    
    subgraph "Configuration Files"
        hook_json["./config/hook_conf.json"]
        enum_json["./config/enum_conf.json"]
        intercept_json["./config/intercept_conf.json"]
        env_json["./config/env_conf.json"]
        monitor_json["./config/monitor_conf.json"]
        preload_json["./config/preload_conf.json"]
    end
    
    subgraph "Management Functions"
        init_conf["init_conf()"]
        update_conf["update_conf()"]
        init_settings["init_settings()"]
    end
    
    houseGlobal --> hook_conf
    houseGlobal --> enum_conf
    houseGlobal --> inspect_conf
    houseGlobal --> env_conf
    houseGlobal --> monitor_conf
    houseGlobal --> preload_conf
    
    init_conf --> hook_json
    init_conf --> enum_json
    init_conf --> intercept_json
    init_conf --> env_json
    init_conf --> monitor_json
    init_conf --> preload_json
    
    update_conf --> hook_json
    update_conf --> enum_json
    update_conf --> intercept_json
    update_conf --> monitor_json
    update_conf --> preload_json
    
    hook_conf --> hook_json
    enum_conf --> enum_json
    inspect_conf --> intercept_json
    env_conf --> env_json
    monitor_conf --> monitor_json
    preload_conf --> preload_json
```

Sources: [houseGlobal.py:29-86](), [houseUtil.py:31-54](), [houseUtil.py:117-142]()

## Device Management System

The device management system handles Android device discovery, connection establishment, and session lifecycle management through Frida. It supports multiple devices and provides user selection interfaces when multiple devices are detected.

**Device Management Flow**

```mermaid
graph TB
    subgraph "Device Detection"
        getDevice["getDevice()"]
        device_manager["frida.get_device_manager()"]
        enumerate_devices["enumerate_devices()"]
        remote_filter["Filter remote devices"]
    end
    
    subgraph "Global State"
        house_global_device["house_global.device"]
        house_global_session["house_global.session"]
        device_dict["house_global.device_dict"]
    end
    
    subgraph "Device Selection"
        single_device["Single Device Found"]
        multiple_devices["Multiple Devices Found"]
        setDevice["setDevice(id)"]
        user_selection["User Selection Interface"]
    end
    
    subgraph "Session Management"
        attach_process["device.attach(packagename)"]
        spawn_process["device.spawn([packagename])"]
        create_script["session.create_script()"]
        script_load["script.load()"]
    end
    
    getDevice --> device_manager
    device_manager --> enumerate_devices
    enumerate_devices --> remote_filter
    
    remote_filter --> single_device
    remote_filter --> multiple_devices
    
    single_device --> house_global_device
    multiple_devices --> device_dict
    multiple_devices --> user_selection
    user_selection --> setDevice
    setDevice --> house_global_device
    
    house_global_device --> attach_process
    house_global_device --> spawn_process
    attach_process --> house_global_session
    spawn_process --> house_global_session
    house_global_session --> create_script
    create_script --> script_load
```

Sources: [houseUtil.py:221-260](), [houseUtil.py:210-219](), [houseGlobal.py:31-40]()

## Configuration Categories

House manages six primary configuration categories, each stored in separate JSON files and corresponding runtime dictionaries:

| Configuration Type | Runtime Dict | JSON File | Purpose |
|-------------------|--------------|-----------|---------|
| Hook Configuration | `hook_conf` | `hook_conf.json` | Function hooking targets and parameters |
| Enumeration Configuration | `enum_conf` | `enum_conf.json` | Class and method enumeration settings |
| Intercept Configuration | `inspect_conf` | `intercept_conf.json` | Function interception and inspection settings |
| Environment Configuration | `env_conf` | `env_conf.json` | Application environment information |
| Monitor Configuration | `monitor_conf` | `monitor_conf.json` | Runtime monitoring feature toggles |
| Preload Configuration | `preload_conf` | `preload_conf.json` | Script preloading and sideloading options |

Sources: [houseGlobal.py:67-82](), [houseUtil.py:34-53]()

## Configuration Initialization and Management

The configuration system follows a specific initialization and update cycle managed by utility functions:

### Initialization Process

1. **Directory Creation**: `init_conf()` creates the `./config` directory if it doesn't exist
2. **Default File Creation**: Creates JSON files with default values if they don't exist
3. **Cache Setup**: `init_cache()` creates cache directories for generated scripts
4. **Settings Loading**: `init_settings()` loads saved configurations into runtime state

### Update Process

1. **Runtime Updates**: User actions modify configuration dictionaries in `house_global`
2. **Persistence**: `update_conf()` writes runtime state back to JSON files
3. **Cross-Configuration Updates**: Package name changes propagate across related configurations

Sources: [houseUtil.py:31-54](), [houseUtil.py:56-80](), [houseUtil.py:117-142](), [houseUtil.py:144-151]()

## Device Connection States

House manages different device connection states and handles transitions between them:

```mermaid
stateDiagram-v2
    [*] --> NoDevice: "Application Start"
    NoDevice --> DeviceDetection: "getDevice() called"
    DeviceDetection --> SingleDevice: "One remote device found"
    DeviceDetection --> MultipleDevices: "Multiple remote devices found"
    DeviceDetection --> NoDevice: "No remote devices found"
    MultipleDevices --> DeviceSelected: "setDevice(id) called"
    SingleDevice --> DeviceSelected: "Auto-select device"
    DeviceSelected --> SessionActive: "Process attached/spawned"
    SessionActive --> ScriptLoaded: "Script created and loaded"
    ScriptLoaded --> SessionClosed: "unload_script() called"
    SessionClosed --> DeviceSelected: "Reconnect available"
    DeviceSelected --> NoDevice: "Device disconnected"
```

Sources: [houseUtil.py:221-260](), [houseUtil.py:823-867](), [houseUtil.py:916-935]()

## Configuration File Structure

Each configuration file follows a specific JSON schema:

- **hook_conf.json**: Contains `packagename` and `hooks_list` array with hook definitions
- **enum_conf.json**: Contains enumeration options, class patterns, and target specifications
- **intercept_conf.json**: Contains class name, method name, and overload index for interception
- **env_conf.json**: Contains application environment paths and metadata
- **monitor_conf.json**: Contains boolean switches for different monitoring categories
- **preload_conf.json**: Contains boolean flags for preloading different capabilities

The `update_conf()` function ensures consistency by propagating the current package name across all relevant configuration files when changes occur.

Sources: [houseUtil.py:117-142](), [houseUtil.py:34-53]()

---

# Page: Device Setup and Connection

# Device Setup and Connection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [houseUtil.py](houseUtil.py)

</details>



This document covers the setup and connection process for Android devices with House, including device prerequisites, detection mechanisms, and connection establishment. For information about configuring House's behavior after device connection, see [Configuration Files](#7.2).

## Prerequisites and Setup Requirements

House requires a rooted Android device with `frida-server` running to perform dynamic analysis. The device must be connected via USB and properly configured for debugging.

### Android Device Requirements

| Requirement | Description |
|-------------|-------------|
| **Root Access** | Device must be rooted to allow Frida instrumentation |
| **USB Debugging** | ADB debugging must be enabled |
| **Frida Server** | `frida-server` binary must be running on the device |
| **Version Compatibility** | Local `frida-python` version must match `frida-server` version |

### Verification Steps

Before starting House, verify the connection using Frida's command-line tools:

```bash
frida-ps -U
```

This command should list running processes on the USB-connected device, confirming that both the device connection and Frida server are working correctly.

**Sources:** [README.md:66-68](), [README.md:144-148]()

## Device Detection and Enumeration

House automatically detects connected devices when started and provides mechanisms for handling multiple device scenarios.

### Device Detection Flow

```mermaid
flowchart TD
    A["getDevice()"] --> B["device_manager.enumerate_devices()"]
    B --> C{"Filter Non-local Devices"}
    C --> D["remote_device_list"]
    D --> E{"Device Count?"}
    E -->|1 Device| F["Auto-select Single Device"]
    E -->|Multiple| G["Emit select_device Event"]
    E -->|0 Devices| H["Raise Exception"]
    
    F --> I["Update house_global.device"]
    G --> J["User Selection Required"]
    J --> K["setDevice(id)"]
    K --> I
    
    I --> L["Emit update_device"]
    H --> M["Emit update_device with None"]
    
    style A fill:#f9f9f9
    style I fill:#e6ffe6
    style H fill:#ffe6e6
```

The `getDevice()` function in `houseUtil.py` handles the complete device detection workflow, filtering out local and TCP devices to focus on USB-connected Android devices.

**Sources:** [houseUtil.py:221-260]()

### Device Management State

House maintains device state through several global variables managed in `houseGlobal.py`:

| Variable | Purpose |
|----------|---------|
| `house_global.device` | Currently selected Frida device object |
| `house_global.device_manager` | Frida DeviceManager instance |
| `house_global.device_dict` | Dictionary of available devices for selection |
| `house_global.session` | Active Frida session with target process |

**Sources:** [houseUtil.py:224-249]()

## Device Selection and Management

When multiple devices are detected, House provides a web-based interface for device selection through SocketIO communication.

### Multiple Device Handling

```mermaid
sequenceDiagram
    participant houseUtil as "houseUtil.getDevice()"
    participant socketio as "SocketIO"
    participant browser as "Web Browser"
    participant global as "house_global"
    
    houseUtil->>houseUtil: "Enumerate devices"
    houseUtil->>houseUtil: "Filter remote devices"
    
    alt Multiple Devices Found
        houseUtil->>socketio: "emit('select_device')"
        socketio->>browser: "Device selection UI"
        browser->>socketio: "User device selection"
        socketio->>houseUtil: "setDevice(id)"
        houseUtil->>global: "Update house_global.device"
    else Single Device
        houseUtil->>global: "Auto-assign device"
    end
    
    houseUtil->>socketio: "emit('update_device')"
    socketio->>browser: "Display selected device"
```

The device selection process involves several key functions:

- `getDevice()`: Primary device detection and enumeration
- `setDevice(id)`: Sets the active device based on user selection  
- SocketIO events: `select_device`, `show_selected_device`, `update_device`

**Sources:** [houseUtil.py:210-219](), [houseUtil.py:237-249]()

## Connection Establishment Process

Once a device is selected, House establishes connections for different types of analysis operations.

### Session Management

```mermaid
flowchart TD
    A["Device Selected"] --> B{"Target Process Running?"}
    B -->|Yes| C["device.attach(packagename)"]
    B -->|No| D["device.spawn([packagename])"]
    D --> E["device.attach(pid)"]
    
    C --> F["Create Session"]
    E --> F
    F --> G["session.create_script()"]
    G --> H["script.on('message', callback)"]
    H --> I["script.load()"]
    
    I --> J{"Process Spawned?"}
    J -->|Yes| K["device.resume(pid)"]
    J -->|No| L["Continue"]
    
    K --> M["Active Session"]
    L --> M
    
    style A fill:#f9f9f9
    style M fill:#e6ffe6
    style F fill:#ffffcc
```

House manages different types of script sessions:

| Session Type | Global Variable | Purpose |
|--------------|----------------|---------|
| **Main Script** | `house_global.script` | Primary hooking and enumeration |
| **Monitor Script** | `house_global.monitor_script_object` | System call monitoring |
| **Preload Script** | `house_global.preload_script_object` | Early instrumentation |
| **Stetho Script** | `house_global.stetho_script_object` | UI debugging integration |

**Sources:** [houseUtil.py:823-867](), [houseUtil.py:869-908](), [houseUtil.py:743-803]()

## Connection Error Handling

House implements robust error handling for common device connection issues.

### Common Connection Issues

| Issue | Symptom | Resolution |
|-------|---------|------------|
| **No Device Found** | "No device Found!" exception | Check USB connection and frida-server |
| **Process Not Found** | `ProcessNotFoundError` | House spawns target process automatically |
| **Version Mismatch** | Frida errors during script loading | Ensure frida-python matches frida-server version |
| **Multiple USB Devices** | Timeout errors | Disconnect extra devices or use device selection |

### Error Recovery Mechanisms

The `load_script()` function demonstrates House's error recovery patterns:

1. **Process Detection**: Attempts to attach to running process
2. **Spawn Fallback**: Spawns process if not found
3. **Spawn Gating**: Optional advanced spawning for early instrumentation
4. **Session Cleanup**: Automatic cleanup of failed connections

```javascript
// Example error handling pattern from load_script()
try:
    pid = house_global.device.get_process(house_global.packagename).pid
    house_global.session = house_global.device.attach(house_global.packagename)
except ProcessNotFoundError:
    pid = house_global.device.spawn([house_global.packagename])
    house_global.session = house_global.device.attach(pid)
    pending = True
```

**Sources:** [houseUtil.py:832-846](), [houseUtil.py:882-889](), [README.md:149-157]()

## Device State Management

House maintains device connectivity through several utility functions that handle state transitions and cleanup.

### Key Management Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `getDevice()` | Device detection and enumeration | [houseUtil.py:221-260]() |
| `setDevice(id)` | Device selection and assignment | [houseUtil.py:210-219]() |
| `unload_script(type)` | Session cleanup and script unloading | [houseUtil.py:916-935]() |
| `load_script()` | Session establishment and script loading | [houseUtil.py:823-867]() |

### Cleanup and Resource Management

House automatically manages resource cleanup when switching devices or terminating sessions:

```mermaid
flowchart LR
    A["unload_script()"] --> B{"Script Type?"}
    B -->|main| C["script.unload()"]
    B -->|monitor| D["monitor_script_object.unload()"]
    B -->|stetho| E["stetho_script_object.unload()"]
    B -->|preload| F["preload_script_object.unload()"]
    
    C --> G["Session Cleanup"]
    D --> G
    E --> G
    F --> G
```

This cleanup process ensures proper resource management when switching between different analysis modes or reconnecting to devices.

**Sources:** [houseUtil.py:916-935]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [houseGlobal.py](houseGlobal.py)
- [houseUtil.py](houseUtil.py)

</details>



This document covers House's configuration management system, including JSON configuration files, their structure, initialization process, and how they interact with the global application state. The configuration system manages settings for hooking, enumeration, monitoring, interception, environment detection, and preloading functionality.

For information about device setup and connection management, see [Device Setup and Connection](#7.1). For details about the global state management system that coordinates with these configuration files, see [Global State Management](#4.2).

## Configuration System Overview

House uses a JSON-based configuration system that persists user settings and application state across sessions. The configuration files are stored in the `./config/` directory and work in conjunction with the global state manager to maintain consistent application behavior.

**Configuration File Structure**

```mermaid
graph TB
    subgraph config_dir["./config/ Directory"]
        hook_conf["hook_conf.json<br/>Package name, hooks list"]
        enum_conf["enum_conf.json<br/>Package name, class patterns"]
        intercept_conf["intercept_conf.json<br/>Class, method, overload info"]
        env_conf["env_conf.json<br/>Application environment data"]
        monitor_conf["monitor_conf.json<br/>Monitoring switches"]
        preload_conf["preload_conf.json<br/>Preload options"]
    end
    
    subgraph global_state["houseGlobal State Objects"]
        hook_conf_obj["house_global.hook_conf"]
        enum_conf_obj["house_global.enum_conf"]
        inspect_conf_obj["house_global.inspect_conf"]
        env_conf_obj["house_global.env_conf"]
        monitor_conf_obj["house_global.monitor_conf"]
        preload_conf_obj["house_global.preload_conf"]
    end
    
    hook_conf <--> hook_conf_obj
    enum_conf <--> enum_conf_obj
    intercept_conf <--> inspect_conf_obj
    env_conf <--> env_conf_obj
    monitor_conf <--> monitor_conf_obj
    preload_conf <--> preload_conf_obj
```

Sources: [houseUtil.py:31-54](), [houseGlobal.py:67-81]()

## Configuration File Types

### Hook Configuration (`hook_conf.json`)

Stores hooking configuration including the target package name and list of methods to hook.

**Default Structure:**
```json
{
  "packagename": "",
  "hooks_list": []
}
```

**Runtime Structure:**
| Field | Type | Description |
|-------|------|-------------|
| `packagename` | string | Target Android package identifier |
| `hooks_list` | array | List of hook objects containing classname, methodname, overload info |

### Enumeration Configuration (`enum_conf.json`)

Manages class enumeration and discovery settings.

**Default Structure:**
```json
{
  "packagename": "",
  "enum_option": "",
  "class_pattern": "",
  "class_to_find": ""
}
```

**Runtime Fields:**
| Field | Type | Description |
|-------|------|-------------|
| `packagename` | string | Target package for enumeration |
| `enum_option` | string | Enumeration mode (classes, methods, etc.) |
| `class_pattern` | string | Pattern for filtering classes |
| `class_to_find` | string | Specific class to enumerate |

### Interception Configuration (`intercept_conf.json`)

Configures method interception and REPL functionality.

**Default Structure:**
```json
{
  "classname": "",
  "packagename": "",
  "methodname": "",
  "overloadIndex": 0
}
```

### Environment Configuration (`env_conf.json`)

Stores Android application environment information discovered during runtime.

**Default Structure:**
```json
{
  "filesDirectory": "",
  "cacheDirectory": "",
  "externalCacheDirectory": "",
  "codeCacheDirectory": "",
  "packageCodePath": ""
}
```

### Monitor Configuration (`monitor_conf.json`)

Controls which monitoring features are enabled.

**Default Structure:**
```json
{
  "SWITCH_FILEIO": 0,
  "SWITCH_HTTP": 0,
  "SWITCH_MISC": 0,
  "SWITCH_WEBVIEW": 0,
  "SWITCH_SQL": 0,
  "SWITCH_IPC": 0
}
```

### Preload Configuration (`preload_conf.json`)

Manages preloading options for analysis tools.

**Default Structure:**
```json
{
  "PRELOAD_STETHO": 0,
  "PRELOAD_SSLSTRIP": 1,
  "PRELOAD_SETPROXY": 0
}
```

Sources: [houseUtil.py:34-53]()

## Configuration Lifecycle

**Configuration Initialization Process**

```mermaid
sequenceDiagram
    participant App as "Application Startup"
    participant init_conf as "init_conf()"
    participant init_cache as "init_cache()"
    participant FileSystem as "File System"
    participant GlobalState as "house_global"
    
    App->>init_conf: "Initialize configuration"
    init_conf->>FileSystem: "Check ./config/ exists"
    alt config directory missing
        init_conf->>FileSystem: "Create ./config/ directory"
    end
    
    loop for each config file
        init_conf->>FileSystem: "Check config file exists"
        alt file missing
            init_conf->>FileSystem: "Create with default JSON"
        end
    end
    
    App->>init_cache: "Initialize cache directories"
    init_cache->>FileSystem: "Create ./cache/ subdirectories"
    
    App->>GlobalState: "Load configuration into memory"
```

Sources: [houseUtil.py:31-80]()

**Configuration Update Flow**

```mermaid
graph LR
    subgraph user_interaction["User Interaction"]
        WebUI["Web Interface"]
        SocketIO["SocketIO Events"]
    end
    
    subgraph memory_state["In-Memory State"]
        house_global["house_global objects"]
        packagename["house_global.packagename"]
        hooks_list["house_global.hooks_list"]
        enum_class["house_global.enum_class"]
    end
    
    subgraph persistence["Persistence Layer"]
        update_conf["update_conf()"]
        json_write["JSON file writes"]
        config_files["Configuration Files"]
    end
    
    WebUI --> house_global
    SocketIO --> house_global
    house_global --> packagename
    house_global --> hooks_list
    house_global --> enum_class
    
    packagename --> update_conf
    hooks_list --> update_conf
    enum_class --> update_conf
    
    update_conf --> json_write
    json_write --> config_files
```

Sources: [houseUtil.py:117-142]()

## Configuration Storage Locations

### Primary Configuration Directory

The main configuration files are stored in `./config/` relative to the House application root:

| File | Purpose | Key Functions |
|------|---------|---------------|
| `hook_conf.json` | Hook definitions | `build_hook_script()`, `build_hook_mini_script()` |
| `enum_conf.json` | Enumeration settings | `build_enum_script()` |
| `intercept_conf.json` | Interception config | Method inspection and REPL |
| `env_conf.json` | Environment data | `get_apk_path()`, `get_application_name()` |
| `monitor_conf.json` | Monitor switches | `build_monitor_script()` |
| `preload_conf.json` | Preload options | `run_preload_script()` |

### Cache Directory Structure

Configuration-related cache files are stored in `./cache/`:

```mermaid
graph TB
    subgraph cache_root["./cache/"]
        subgraph current["current/"]
            enum_script["enum_script.js"]
            hook_script["hook_script.js"]
            hook_script_mini["hook_script_mini.js"]
            intercept_script["intercept_script.js"]
            monitor_script["monitor_script.js"]
            preload_script["preload_script.js"]
        end
        
        subgraph log["log/"]
            message_json["message.json"]
            monitor_json["monitor.json"]
        end
        
        subgraph hook["hook/"]
            hook_cache["Generated hook scripts"]
        end
        
        subgraph enum["enum/"]
            enum_cache["Generated enum scripts"]
        end
        
        subgraph intercept["intercept/"]
            intercept_cache["Generated intercept scripts"]
        end
    end
```

Sources: [houseUtil.py:56-80]()

## Configuration Data Flow and Functions

### Configuration Loading Functions

| Function | Purpose | Configuration Files Used |
|----------|---------|--------------------------|
| `init_settings()` | Load config into global state | `hook_conf.json`, `enum_conf.json` |
| `get_apk_path()` | Extract APK path | `env_conf.json` |
| `get_application_name()` | Extract app name | `env_conf.json` |
| `getPackage()` | Get current package | `hook_conf.json` |
| `setPackage()` | Set target package | Updates multiple configs |

### Configuration Persistence Functions

The `update_conf()` function coordinates writing in-memory state to configuration files:

```mermaid
graph TB
    subgraph memory["Memory State"]
        packagename["house_global.packagename"]
        hooks_list["house_global.hooks_list"]
        enum_class["house_global.enum_class"]
        monitor_conf["house_global.monitor_conf"]
        preload_conf["house_global.preload_conf"]
    end
    
    subgraph update_process["update_conf() Process"]
        sync_package["Sync package to all configs"]
        sync_enum["Sync enum settings"]
        sync_hooks["Sync hooks list"]
        write_files["Write JSON files"]
    end
    
    subgraph files["Configuration Files"]
        hook_json["hook_conf.json"]
        enum_json["enum_conf.json"]
        intercept_json["intercept_conf.json"]
        monitor_json["monitor_conf.json"]
        preload_json["preload_conf.json"]
    end
    
    packagename --> sync_package
    hooks_list --> sync_hooks
    enum_class --> sync_enum
    monitor_conf --> write_files
    preload_conf --> write_files
    
    sync_package --> write_files
    sync_hooks --> write_files
    sync_enum --> write_files
    
    write_files --> hook_json
    write_files --> enum_json
    write_files --> intercept_json
    write_files --> monitor_json
    write_files --> preload_json
```

### Configuration Script Generation

Configuration files drive JavaScript script generation through template rendering:

| Configuration | Template | Output Script | Cache Function |
|---------------|----------|---------------|----------------|
| `hook_conf` | `./scripts/hook/hook_tpl.js` | Hook script | `cache_script("hooks_cache")` |
| `enum_conf` | `./scripts/enum/enum_skl.js` | Enumeration script | `cache_script("enum_cache")` |
| `monitor_conf` | `./scripts/monitor/monitor_tpl.js` | Monitor script | `cache_script("monitor_cache")` |
| `preload_conf` | `./scripts/misc/preload.js` | Preload script | `cache_script("preload_cache")` |

Sources: [houseUtil.py:117-142](), [houseUtil.py:153-177](), [houseUtil.py:574-691]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [__init__.py](__init__.py)
- [houseStatic.py](houseStatic.py)

</details>



This document provides information for developers who want to contribute to House or extend its functionality. It covers the development environment setup, codebase structure, contribution guidelines, and key extension points within the system.

For information about House's overall system architecture, see [System Architecture](#3). For details about specific components and their APIs, see [Core Components](#4).

## Development Environment Setup

House requires a Python development environment with specific dependencies for dynamic mobile analysis. The development setup involves configuring both the Python backend and the Android device connection infrastructure.

### Prerequisites

House is built as a Flask web application with real-time communication capabilities. The core dependencies include:

| Component | Purpose | Location |
|-----------|---------|----------|
| Flask | Web application framework | [houseStatic.py:34]() |
| SocketIO | Real-time communication | Referenced in core modules |
| Frida | Dynamic instrumentation library | [houseStatic.py:27]() |
| Jinja2 | Template engine for script generation | [houseStatic.py:32]() |
| Colored | Terminal output formatting | [houseStatic.py:23-25]() |

The `.gitignore` configuration shows that the following directories are excluded from version control:
- `cache/` - Generated scripts and temporary files
- `config/` - User-specific configuration files
- `__pycache__/` - Python bytecode cache

### Development Workflow

```mermaid
graph TD
    A["Developer Clone Repository"] --> B["Setup Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Configure Android Device"]
    D --> E["Start Development Server"]
    E --> F["Make Code Changes"]
    F --> G["Test Changes"]
    G --> H["Submit Pull Request"]
    
    G --> I["Debug Issues"]
    I --> F
    
    H --> J["Code Review"]
    J --> K["Merge to Main"]
    
    K --> L["Update Documentation"]
```

**Development Workflow for House Contributors**

*Sources: .gitignore, AUTHORS, LICENSE*

## Code Architecture for Contributors

Understanding House's modular architecture is essential for effective contribution. The system follows a clear separation of concerns with well-defined interfaces between components.

### Core Module Dependencies

```mermaid
graph TB
    A["houseStatic.py"] --> B["System Constants & Imports"]
    A --> C["Error Handling Classes"]
    A --> D["dynamicHookOption Enum"]
    
    E["app.py"] --> A
    F["houseGlobal.py"] --> A
    G["houseSock.py"] --> A
    H["houseUtil.py"] --> A
    
    E --> I["Flask Routes & HTTP Handlers"]
    F --> J["Global State Management"]
    G --> K["SocketIO Event Handlers"]
    H --> L["Frida Integration & Script Management"]
    
    M["./scripts/"] --> N["Jinja2 Templates"]
    H --> N
    
    O["./cache/"] --> P["Generated Scripts"]
    H --> P
    
    Q["./config/"] --> R["JSON Configuration"]
    F --> R
```

**Module Dependency Graph for Development**

The `houseStatic.py` module serves as the foundation, providing shared constants and imports used throughout the system. Key constants include:

- `linebreak = "h0us3l1nebr3ak"` - Used for message formatting
- `codeblock = "h0us3bl0ck"` - Code block delimiter
- `delimiter = "h4oar3ud0ing"` - General delimiter for parsing

*Sources: houseStatic.py:46-48*

### Extension Points

```mermaid
graph LR
    A["Custom Scripts"] --> B["./scripts/ Templates"]
    C["New Frida Hooks"] --> D["houseUtil.py Functions"]
    E["UI Extensions"] --> F["Flask Routes in app.py"]
    G["Protocol Extensions"] --> H["SocketIO Events in houseSock.py"]
    
    I["Configuration Extensions"] --> J["./config/ JSON Files"]
    K["Custom Analysis"] --> L["dynamicHookOption Extensions"]
    
    B --> M["Script Generation Pipeline"]
    D --> N["Frida Integration Layer"]
    F --> O["Web Interface"]
    H --> P["Real-time Communication"]
```

**Key Extension Points for Developers**

*Sources: houseStatic.py:50-53*

## Contributing Guidelines

House is maintained under the MIT License by NCC Group, with contributions welcome from the community.

### Current Maintainers

According to the project's `AUTHORS` file:

| Role | Contributors |
|------|-------------|
| Creators | Hao Ke |
| Maintainers | Hao Ke |
| Contributors | (List available for additions) |

*Sources: AUTHORS:1-12*

### License Information

House is licensed under the MIT License (Copyright 2018 NCC Group). This allows for:

- Commercial and private use
- Modification and distribution
- Sublicensing
- No warranty or liability from original authors

The full license text is available in [LICENSE:1-21]().

*Sources: LICENSE:1-21*

### Code Style and Standards

The codebase follows several conventions visible in the existing modules:

1. **Import Organization**: Standard library imports, third-party imports, then local imports (as seen in `houseStatic.py`)
2. **Error Handling**: Standardized error formatting using the `colored` library
3. **Configuration Management**: JSON-based configuration with clear separation from code
4. **Template Usage**: Jinja2 templates for dynamic script generation

*Sources: houseStatic.py:23-41*

### Development Setup Commands

The `.gitignore` file indicates that certain files should be created locally during development:

```bash
# These directories will be created during development
mkdir cache/
mkdir config/

# Python cache files are automatically generated
# Backup files (*.bak, *.bak.js) are ignored
```

*Sources: .gitignore:7-11*

### Testing and Debugging

The system includes built-in debugging support through colored output formatting:

- `Error` - Red bold text for error messages
- `Info` - Green bold text for informational messages  
- `MightBeImportant` - Blue bold text for important notices

These constants are defined in [houseStatic.py:42-44]() and can be imported by test modules.

*Sources: houseStatic.py:42-44*

### Version Compatibility

House includes version-specific compatibility handling, particularly for HTML escaping:

```python
if sys.version_info >= (3, 8):
    import html as cgi
else:
    import cgi
```

Contributors should maintain this compatibility when making changes that affect different Python versions.

*Sources: houseStatic.py:37-40*

## Development Tools Integration

The project structure supports integration with common development tools:

- **IDE Support**: `.idea` files are gitignored for JetBrains IDEs
- **Package Management**: `Pipfile.lock` is ignored, suggesting Pipenv usage
- **Cross-platform**: `.DS_Store` files are ignored for macOS compatibility

*Sources: .gitignore:2-6*

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [__init__.py](__init__.py)
- [houseStatic.py](houseStatic.py)

</details>



This document provides a comprehensive overview of House's codebase organization, directory structure, and key components. It serves as a guide for developers who want to understand how the project is organized and how different parts of the system interact.

For information about specific core components and their functionality, see [Core Components](#4). For details about the scripting system architecture, see [Scripting System](#5).

## Overview

House follows a modular Python architecture with clear separation between the web interface, core logic, script generation, and configuration management. The project structure is designed to support dynamic mobile analysis workflows while maintaining clean boundaries between different system concerns.

## Directory Structure

### Top-Level Organization

```mermaid
graph TB
    subgraph "Project Root"
        AppPy["app.py"]
        HouseGlobal["houseGlobal.py"]
        HouseSock["houseSock.py"] 
        HouseUtil["houseUtil.py"]
        HouseStatic["houseStatic.py"]
        InitPy["__init__.py"]
    end
    
    subgraph "Configuration"
        ConfigDir["config/"]
        GitIgnore[".gitignore"]
    end
    
    subgraph "Generated Content"
        CacheDir["cache/"]
    end
    
    subgraph "Script Templates"
        ScriptsDir["scripts/"]
    end
    
    subgraph "Web Interface"
        StaticDir["static/"]
        TemplatesDir["templates/"]
    end
    
    AppPy --> HouseGlobal
    AppPy --> HouseSock
    HouseSock --> HouseUtil
    HouseUtil --> HouseStatic
    HouseUtil --> ConfigDir
    HouseUtil --> CacheDir
    HouseUtil --> ScriptsDir
```

**Directory Structure Overview**
The project maintains a flat structure for core Python modules while organizing supporting files into logical subdirectories.

Sources: [.gitignore:1-12](), [__init__.py:1](), [houseStatic.py:1-54]()

### Excluded Directories and Files

The following directories and files are excluded from version control:

| Directory/Pattern | Purpose | Contents |
|-------------------|---------|----------|
| `cache/` | Generated script storage | Rendered JavaScript files, execution logs |
| `config/` | Configuration files | JSON configuration files, user settings |
| `__pycache__/` | Python bytecode | Compiled Python files |
| `*.pyc` | Python bytecode | Individual compiled Python files |
| `*.bak`, `*.bak.js` | Backup files | Temporary backup files |
| `*.dev` | Development files | Development-specific configurations |

Sources: [.gitignore:1-12]()

## Core Python Modules

### Module Dependencies and Relationships

```mermaid
graph TB
    subgraph "Entry Point"
        AppPy["app.py<br/>Flask Application"]
    end
    
    subgraph "Communication Layer"
        HouseSock["houseSock.py<br/>SocketIO Events"]
    end
    
    subgraph "State Management"
        HouseGlobal["houseGlobal.py<br/>Global State"]
    end
    
    subgraph "Core Logic"
        HouseUtil["houseUtil.py<br/>Utilities & Frida"]
    end
    
    subgraph "Constants & Imports"
        HouseStatic["houseStatic.py<br/>Static Definitions"]
    end
    
    AppPy --> HouseSock
    AppPy --> HouseGlobal
    HouseSock --> HouseGlobal
    HouseSock --> HouseUtil
    HouseUtil --> HouseStatic
    HouseUtil --> HouseGlobal
```

**Core Module Architecture**
Each module has a specific responsibility within the overall system architecture.

Sources: Based on system architecture overview from context

### Static Definitions and Dependencies

The `houseStatic.py` module centralizes all external dependencies and system constants:

```mermaid
graph LR
    subgraph "External Libraries"
        Frida["frida"]
        Flask["flask"]
        Jinja2["jinja2"]
        Requests["requests"]
        Colored["colored"]
    end
    
    subgraph "houseStatic.py"
        Imports["Import Statements"]
        Constants["System Constants"]
        Enums["Enum Definitions"]
    end
    
    subgraph "System Constants"
        Error["Error (red + bold)"]
        Info["Info (green + bold)"]
        MightBeImportant["MightBeImportant (blue + bold)"]
        Linebreak["linebreak = 'h0us3l1nebr3ak'"]
        Codeblock["codeblock = 'h0us3bl0ck'"]
        Delimiter["delimiter = 'h4oar3ud0ing'"]
    end
    
    subgraph "Enums"
        DynamicHookOption["dynamicHookOption"]
        OnlyNew["only_new = 'new'"]
        OnlyExisting["only_existing = 'existing'"]
        Both["both = 'all'"]
    end
    
    Frida --> Imports
    Flask --> Imports
    Jinja2 --> Imports
    Requests --> Imports
    Colored --> Imports
    
    Imports --> Constants
    Constants --> Error
    Constants --> Info
    Constants --> MightBeImportant
    Constants --> Linebreak
    Constants --> Codeblock
    Constants --> Delimiter
    
    Imports --> Enums
    Enums --> DynamicHookOption
    DynamicHookOption --> OnlyNew
    DynamicHookOption --> OnlyExisting
    DynamicHookOption --> Both
```

**Static Definitions Structure**
The static module provides centralized imports, colored output constants, and enumeration types used throughout the system.

Sources: [houseStatic.py:23-54]()

## Configuration and Data Management

### Configuration System Structure

```mermaid
graph TB
    subgraph "Configuration Directory"
        ConfigDir["config/"]
        ConfigFiles["*.json files"]
    end
    
    subgraph "Cache Directory"
        CacheDir["cache/"]
        CurrentDir["current/"]
        GeneratedScripts["Generated JavaScript"]
        LogFiles["Execution logs"]
    end
    
    subgraph "Core Modules"
        HouseGlobal["houseGlobal.py"]
        HouseUtil["houseUtil.py"]
    end
    
    ConfigDir --> ConfigFiles
    CacheDir --> CurrentDir
    CurrentDir --> GeneratedScripts
    CurrentDir --> LogFiles
    
    HouseGlobal --> ConfigDir
    HouseUtil --> ConfigDir
    HouseUtil --> CacheDir
```

**Configuration and Data Flow**
Configuration files are read by global state management while generated scripts and logs are managed through the cache directory.

Sources: [.gitignore:7-8]()

### String Processing Constants

The system uses specific delimiter constants for parsing and formatting:

| Constant | Value | Purpose |
|----------|-------|---------|
| `linebreak` | `"h0us3l1nebr3ak"` | Line break marker in output |
| `codeblock` | `"h0us3bl0ck"` | Code block delimiter |
| `delimiter` | `"h4oar3ud0ing"` | General delimiter for parsing |

Sources: [houseStatic.py:46-48]()

## Development Environment Setup

### Python Version Compatibility

The codebase includes compatibility handling for different Python versions:

```mermaid
graph LR
    subgraph "Python Version Check"
        VersionCheck["sys.version_info >= (3, 8)"]
    end
    
    subgraph "Python 3.8+"
        HtmlImport["import html as cgi"]
    end
    
    subgraph "Python < 3.8"
        CgiImport["import cgi"]
    end
    
    VersionCheck --> HtmlImport
    VersionCheck --> CgiImport
```

**Version Compatibility Handling**
The system adapts imports based on Python version to maintain compatibility across different environments.

Sources: [houseStatic.py:37-40]()

### Color-Coded Output System

House implements a color-coded output system for different message types:

| Output Type | Color Scheme | Usage |
|-------------|--------------|-------|
| `Error` | Red + Bold | Error messages and critical issues |
| `Info` | Green + Bold | Informational messages and status updates |
| `MightBeImportant` | Blue + Bold | Important notices and warnings |

Sources: [houseStatic.py:42-44]()

## Dynamic Hook Configuration

### Hook Option Enumeration

The system defines a `dynamicHookOption` enum for controlling hook behavior:

```mermaid
graph TB
    subgraph "dynamicHookOption Enum"
        EnumClass["dynamicHookOption(Enum)"]
    end
    
    subgraph "Hook Options"
        OnlyNew["only_new = 'new'"]
        OnlyExisting["only_existing = 'existing'"]
        Both["both = 'all'"]
    end
    
    EnumClass --> OnlyNew
    EnumClass --> OnlyExisting
    EnumClass --> Both
```

**Dynamic Hook Options**
These options control whether hooks target only new classes, only existing classes, or both types during runtime analysis.

Sources: [houseStatic.py:50-53]()

## Module Integration Pattern

The project follows a hierarchical import and dependency pattern where each module builds upon the previous layer:

1. **Static Layer** (`houseStatic.py`) - Provides base imports and constants
2. **Global State Layer** (`houseGlobal.py`) - Manages application state
3. **Utility Layer** (`houseUtil.py`) - Implements core functionality  
4. **Communication Layer** (`houseSock.py`) - Handles real-time communication
5. **Application Layer** (`app.py`) - Provides web interface and coordinates all components

This structure ensures clean separation of concerns while maintaining clear dependency relationships between components.

Sources: [houseStatic.py:1-54](), [__init__.py:1](), [.gitignore:1-12]()

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)

</details>



This document covers the licensing terms, copyright information, author credits, and contribution guidelines for the House dynamic mobile analysis platform. This information is essential for developers using, modifying, or contributing to the House codebase.

For information about the overall project structure and development setup, see [Project Structure](#8.1). For general development and contributing information beyond licensing, refer to the parent section [Development and Contributing](#8).

## License Information

House is licensed under the MIT License, which is a permissive open-source license that allows for broad usage rights. The complete license text is maintained in the project root.

### MIT License Terms

The House project is released under the MIT License, which grants users the following permissions:

| Permission | Description |
|------------|-------------|
| **Use** | Use the software for any purpose |
| **Copy** | Make copies of the software |
| **Modify** | Modify the source code |
| **Distribute** | Distribute copies of the software |
| **Sublicense** | Include in proprietary software |
| **Sell** | Sell copies of the software |

The license requires that the copyright notice and license text be included in all copies or substantial portions of the software.

**Sources:** [LICENSE:1-21]()

### License Requirements

```mermaid
graph TD
    A["MIT License Requirements"] --> B["Include Copyright Notice"]
    A --> C["Include License Text"]
    A --> D["No Warranty Provided"]
    
    B --> E["In Source Code"]
    B --> F["In Binary Distributions"]
    B --> G["In Documentation"]
    
    C --> H["Full MIT License Text"]
    C --> I["In All Copies"]
    C --> J["In Substantial Portions"]
    
    D --> K["Software 'AS IS'"]
    D --> L["No Liability Claims"]
    D --> M["No Warranty Claims"]
```

**Sources:** [LICENSE:5-21]()

## Copyright and Ownership

### Primary Copyright Holder

The House project is copyrighted by NCC Group as of 2018. This copyright applies to the entire codebase and associated documentation.

```mermaid
graph LR
    A["House Project"] --> B["Copyright © 2018"]
    B --> C["NCC Group"]
    C --> D["All Rights Reserved"]
    C --> E["MIT License Granted"]
    
    E --> F["Broad Usage Rights"]
    E --> G["Modification Rights"]
    E --> H["Distribution Rights"]
    
    D --> I["Original Copyright Retained"]
    D --> J["Attribution Required"]
```

**Sources:** [LICENSE:3]()

### Intellectual Property Structure

| Component | Copyright Holder | License | Year |
|-----------|------------------|---------|------|
| **Core Codebase** | NCC Group | MIT | 2018 |
| **Web Interface** | NCC Group | MIT | 2018 |
| **JavaScript Templates** | NCC Group | MIT | 2018 |
| **Documentation** | NCC Group | MIT | 2018 |

**Sources:** [LICENSE:1-3]()

## Authors and Contributors

### Project Leadership

The House project maintains clear attribution for its creators and maintainers through the AUTHORS file.

```mermaid
graph TD
    A["House Project Team"] --> B["Creators"]
    A --> C["Maintainers"]
    A --> D["Contributors"]
    
    B --> E["Hao Ke"]
    C --> F["Hao Ke"]
    D --> G["Open for Contributions"]
    
    E --> H["Original Author"]
    E --> I["Project Vision"]
    
    F --> J["Ongoing Maintenance"]
    F --> K["Code Review"]
    F --> L["Release Management"]
```

**Sources:** [AUTHORS:1-12]()

### Role Definitions

| Role | Individual | Responsibilities |
|------|------------|------------------|
| **Creator** | Hao Ke | Original project development and architecture |
| **Maintainer** | Hao Ke | Ongoing maintenance, code review, and releases |
| **Contributors** | Open | Community contributions and enhancements |

**Sources:** [AUTHORS:1-12]()

### Attribution Requirements

When using or modifying House, proper attribution must be maintained:

1. **Copyright Notice**: Include the original copyright notice
2. **License Text**: Include the full MIT license text
3. **Authors File**: Preserve the AUTHORS file in distributions
4. **Modification Credits**: Add contributor information for significant modifications

## Contributing Guidelines

### Contribution Process

Contributors to House should follow these guidelines to ensure proper attribution and legal compliance:

```mermaid
graph TD
    A["Contribution Process"] --> B["Code Changes"]
    A --> C["Documentation Updates"]
    A --> D["Bug Reports"]
    
    B --> E["Fork Repository"]
    B --> F["Make Changes"]
    B --> G["Submit Pull Request"]
    
    C --> H["Update Wiki Pages"]
    C --> I["Update README"]
    C --> J["Update AUTHORS if Significant"]
    
    D --> K["File GitHub Issues"]
    D --> L["Provide Reproduction Steps"]
    D --> M["Include System Information"]
    
    G --> N["Code Review by Maintainer"]
    N --> O["Merge to Main Branch"]
    O --> P["Update AUTHORS File"]
```

**Sources:** [AUTHORS:11-12]()

### Contributor Attribution

Significant contributors should be added to the AUTHORS file following this structure:

```
Contributors:
-------------
- [Your Name]
```

### Legal Compliance

All contributions must comply with the MIT License terms:

| Requirement | Description | Implementation |
|-------------|-------------|----------------|
| **License Compatibility** | Contributions must be MIT-compatible | Review all dependencies |
| **Copyright Clear** | Contributors must have rights to contribute | Verify no conflicting licenses |
| **Attribution Preserved** | Original attribution must remain | Do not remove existing credits |
| **License Propagation** | MIT license terms apply to contributions | Automatic under MIT terms |

## Dependency Licensing

House integrates with several third-party components that have their own licensing terms:

```mermaid
graph TD
    A["House MIT License"] --> B["Third-Party Dependencies"]
    
    B --> C["Frida"]
    B --> D["Flask"]
    B --> E["SocketIO"]
    B --> F["Jinja2"]
    
    C --> G["MIT Compatible"]
    D --> H["BSD License"]
    E --> I["MIT License"]
    F --> J["BSD License"]
    
    G --> K["Legal Compliance"]
    H --> K
    I --> K
    J --> K
```

### License Compatibility Matrix

| Dependency | License | Compatibility | Notes |
|------------|---------|---------------|-------|
| **Frida** | wxWindows Library Licence | Compatible | Dynamic analysis framework |
| **Flask** | BSD-3-Clause | Compatible | Web framework |
| **SocketIO** | MIT | Compatible | Real-time communication |
| **Jinja2** | BSD-3-Clause | Compatible | Template engine |

**Sources:** [LICENSE:1-21]()

## Legal Notices

### Disclaimer

The House project is provided "AS IS" without warranty of any kind. Users and contributors should be aware of the warranty disclaimer in the MIT License.

### Liability Limitations

The MIT License explicitly limits liability for the authors and copyright holders. This applies to all uses of the House project, including:

- Security analysis activities
- Mobile application testing
- Dynamic instrumentation operations
- Any damages resulting from software use

**Sources:** [LICENSE:14-21]()