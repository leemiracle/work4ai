<!-- source: DeepWiki mcp.deepwiki.com · repo m0bilesecurity/RMS-Runtime-Mobile-Security · page 5 Configuration · fetched 2026-11-16 -->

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

