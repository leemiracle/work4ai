<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/house · page 6 User Interface Guide · fetched 2026-11-16 -->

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

