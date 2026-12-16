<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/house · page 3 System Architecture · fetched 2026-11-16 -->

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

