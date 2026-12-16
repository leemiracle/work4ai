<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/house · page 7 Configuration and Device Management · fetched 2026-11-16 -->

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

