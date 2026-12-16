<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/house · page 4 Core Components · fetched 2026-11-16 -->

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

