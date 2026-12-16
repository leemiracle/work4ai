# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/PluginEntry.cpp](src/PluginEntry.cpp)

</details>



The **x64dbg-mcp** plugin is a Model Context Protocol (MCP) server implementation for the x64dbg and x32dbg debuggers [README.md:1-7](). It exposes the internal state and control mechanisms of the debugger through a standardized JSON-RPC 2.0 interface [README.md:5-16](). This allows external applications, such as AI agents (e.g., Claude), IDEs, or custom scripts, to perform complex debugging tasks, binary analysis, and automated unpacking programmatically.

The plugin bridges the gap between high-level natural language reasoning and low-level debugger execution by providing a rich set of tools, resources, and workflow prompts.

### Key Capabilities

*   **69 Tools**: AI-invokable functions for execution control, memory manipulation, register access, breakpoint management, and advanced PE unpacking [README.md:19-29]().
*   **15 Resources**: Read-only context providers for debugger state, memory maps, thread lists, and disassembly [README.md:31-34]().
*   **10 Prompts**: Pre-defined workflow templates for common tasks like crash analysis, vulnerability hunting, and binary unpacking [README.md:36-40]().
*   **Dual-Architecture Support**: Native support for both `x64` (x64dbg) and `x86` (x32dbg) through architecture-aware register handling and SDK integration [CHANGELOG.md:74-83]().

### High-Level Architecture

The system is structured into layers that transition from the external communication protocols down to the x64dbg SDK calls.

**Natural Language to Code Entity Mapping**
The following diagram illustrates how external MCP requests are routed through the system's core components.

```mermaid
graph TD
    subgraph "External Space (MCP Client)"
        Client["AI Agent / IDE"]
    end

    subgraph "Communication Layer"
        HttpServer["MCP::MCPHttpServer"]
        SSE["Server-Sent Events (SSE)"]
    end

    subgraph "Core Infrastructure"
        Dispatcher["MCP::MethodDispatcher"]
        ToolReg["MCP::MCPToolRegistry"]
        Perms["MCP::PermissionChecker"]
    end

    subgraph "Business & Handler Layer"
        Handler["MCP::DebugHandler / MCP::DumpHandler"]
        Manager["MCP::DebugController / MCP::DumpManager"]
    end

    Client -->|POST /message| HttpServer
    HttpServer -->|JSON-RPC| Dispatcher
    Dispatcher -->|Validate| Perms
    Dispatcher -->|Lookup| ToolReg
    Dispatcher -->|Invoke| Handler
    Handler -->|Execute| Manager
    Manager -->|SDK Calls| x64dbg["x64dbg Engine"]
```
Sources: [src/PluginEntry.cpp:1-22](), [README.md:11-30](), [CHANGELOG.md:138-144]()

### Major Subsystems

#### 1. Core Infrastructure
The core layer manages the lifecycle of the plugin and the dispatching of requests. The `MethodDispatcher` [src/PluginEntry.cpp:3]() acts as the central hub, routing JSON-RPC calls to the appropriate handlers after verifying permissions via the `PermissionChecker` [src/PluginEntry.cpp:4]().

#### 2. Business Logic & Handlers
Functionality is divided into specialized managers (e.g., `DumpManager`, `MemoryManager`) that interact directly with the x64dbg SDK [CHANGELOG.md:111-112](). Handlers (e.g., `DumpHandler`, `RegisterHandler`) act as adapters, translating JSON parameters into manager calls [src/PluginEntry.cpp:9-20]().

#### 3. Communication Layer
The plugin primarily uses an HTTP server with Server-Sent Events (SSE) via `MCPHttpServer` [src/PluginEntry.cpp:46]() to maintain a persistent, bidirectional link with MCP clients [README.md:17]().

**System Component Interaction**
This diagram maps the logical flow of a "Dump Module" request to the specific code entities involved.

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as MCP::MCPHttpServer
    participant D as MCP::MethodDispatcher
    participant H as MCP::DumpHandler
    participant M as MCP::DumpManager
    participant X as x64dbg SDK

    C->>S: POST /message (dump.module)
    S->>D: Dispatch("dump.module", params)
    D->>H: HandleRequest(params)
    H->>M: DumpModule(moduleBase)
    M->>X: DbgMemRead / ScyllaRebuildImports
    X-->>M: Raw Data / Success
    M-->>H: DumpResult
    H-->>D: JSON Response
    D-->>S: JSON-RPC Result
    S-->>C: HTTP 200 OK
```
Sources: [src/PluginEntry.cpp:21](), [CHANGELOG.md:85-112](), [README.md:27-29]()

### Detailed Documentation Sections

*   **[Getting Started](#1.1)**: Instructions for building the plugin using `build.bat` or `CMake`, and installing the resulting `.dp64` or `.dp32` files into the x64dbg `plugins` directory.
*   **[Configuration Reference](#1.2)**: Details on managing `config.json`, including server settings (address/port) and the permission-based access control system.

Sources: [README.md:78-115](), [README.md:168-196](), [src/PluginEntry.cpp:71-92]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.bat](build.bat)
- [docs/QUICKSTART_CN.md](docs/QUICKSTART_CN.md)
- [examples/dump_demo.py](examples/dump_demo.py)
- [vcpkg.json](vcpkg.json)

</details>



This page provides a technical guide for building, installing, and performing the initial configuration of the x64dbg-mcp plugin. It covers the environment setup, the build pipeline using CMake and vcpkg, and the manual or automated deployment into the x64dbg environment.

## Prerequisites

To build and run the x64dbg-mcp plugin, the following environment is required:

*   **Operating System**: Windows 10/11 (x64 or x86) [docs/QUICKSTART_CN.md:9-9]().
*   **Debugger**: x64dbg or x32dbg [docs/QUICKSTART_CN.md:10-10]().
*   **Compiler**: Visual Studio 2022 with "Desktop development with C++" workload [docs/QUICKSTART_CN.md:11-11]().
*   **Build Tools**: CMake 3.15 or higher [CMakeLists.txt:1-1](), [docs/QUICKSTART_CN.md:12-12]().
*   **Package Manager**: vcpkg (required for `nlohmann_json` dependency) [CMakeLists.txt:45-46](), [docs/QUICKSTART_CN.md:13-13]().

Sources: [CMakeLists.txt:1-46](), [docs/QUICKSTART_CN.md:9-13]()

## Build System Architecture

The build process is managed by CMake and orchestrated via a `build.bat` script. The project uses a bundled version of the x64dbg Plugin SDK located in `include/x64dbg-pluginsdk` [CMakeLists.txt:25-25]().

### Build Configuration Logic
The build system supports two primary architectures:
1.  **x64**: Produces `.dp64` artifacts for x64dbg [CMakeLists.txt:179-179]().
2.  **x86**: Produces `.dp32` artifacts for x32dbg [CMakeLists.txt:184-184]().

### Build Flow Diagram

"Build Process and Artifact Generation"
```mermaid
graph TD
    subgraph "Input Space"
        A["vcpkg.json"] -- "Defines Dependencies" --> B["vcpkg"]
        C["CMakeLists.txt"] -- "Configures Build" --> D["CMake"]
        E["src/"] -- "Source Code" --> F["MSVC Compiler"]
    end

    subgraph "Logic Space"
        B -- "Provides" --> G["nlohmann_json"]
        D -- "Generates" --> H["Visual Studio Solution"]
        H -- "Invokes" --> F
    end

    subgraph "Artifact Space"
        F -- "Link x64bridge.lib" --> I["x64dbg_mcp.dp64"]
        F -- "Link x32bridge.lib" --> J["x32dbg_mcp.dp32"]
    end

    [".dp64"] --> K["x64/plugins/"]
    [".dp32"] --> L["x32/plugins/"]
```
Sources: [CMakeLists.txt:109-151](), [CMakeLists.txt:175-185](), [vcpkg.json:1-7](), [build.bat:87-145]()

## Building from Source

### 1. Dependency Setup
The project relies on `vcpkg` for managing the `nlohmann_json` library [vcpkg.json:4-6](). Ensure `VCPKG_ROOT` is set in your environment or defaults to `C:\vcpkg` [build.bat:46-46]().

### 2. Using the Build Script
The `build.bat` script automates the CMake configuration and compilation phases.

| Option | Description |
| :--- | :--- |
| `--clean` | Deletes `build_x64`, `build_x86`, and `dist` directories before building [build.bat:68-72](). |
| `--x64-only` | Builds only the 64-bit version of the plugin [build.bat:20-22](). |
| `--x86-only` | Builds only the 32-bit version of the plugin [build.bat:23-25](). |
| `--debug` | Compiles with debug symbols and `Debug` configuration [build.bat:26-27](). |
| `--release` | Compiles with optimizations (Default) [build.bat:28-29](). |

**Example Command:**
```powershell
# Clean build for both architectures in Release mode
.\build.bat --clean
```
Sources: [build.bat:15-37](), [build.bat:68-72]()

### 3. Output Artifacts
After a successful build, the resulting plugin files are copied to the `dist/` directory [build.bat:108-109]():
*   **x64**: `dist\x64dbg_mcp.dp64`
*   **x86**: `dist\x32dbg_mcp.dp32`

Sources: [build.bat:107-111](), [build.bat:137-141]()

## Installation

Installation involves placing the binary and the configuration file into the correct x64dbg subdirectories.

### Directory Structure
The plugin expects its configuration file to reside in a specific sub-folder within the x64dbg `plugins` directory.

| Architecture | Plugin Destination | Config Destination |
| :--- | :--- | :--- |
| **x64** | `x64dbg\x64\plugins\x64dbg_mcp.dp64` | `x64dbg\x64\plugins\x64dbg-mcp\config.json` |
| **x86** | `x64dbg\x32\plugins\x32dbg_mcp.dp32` | `x64dbg\x32\plugins\x32dbg-mcp\config.json` |

### Manual Installation Steps
1.  Copy the generated `.dp64` or `.dp32` from `dist/` to the x64dbg `plugins` folder [docs/QUICKSTART_CN.md:101-104]().
2.  Create a directory named `x64dbg-mcp` (for x64) or `x32dbg-mcp` (for x86) inside the `plugins` folder [docs/QUICKSTART_CN.md:107-112]().
3.  Copy `config.json` from the project root into this new directory [docs/QUICKSTART_CN.md:108-112]().

Sources: [docs/QUICKSTART_CN.md:95-113](), [CMakeLists.txt:175-185]()

## First-Run Configuration

Once installed, the plugin must be started manually within the x64dbg UI or configured to auto-start.

### Starting the Server
1.  Launch **x64dbg**.
2.  Navigate to the top menu: **Plugins** -> **MCP Server** -> **Start MCP HTTP Server** [docs/QUICKSTART_CN.md:119-119]().
3.  The server will bind to the address and port specified in `config.json` (Default: `127.0.0.1:3000`) [docs/QUICKSTART_CN.md:120-120]().

### Verifying Connection
You can verify the server is running by visiting `http://127.0.0.1:3000` in a web browser or using a simple Python script to call the `system.info` method [docs/QUICKSTART_CN.md:181-183]().

"First Run Data Flow"
```mermaid
sequenceDiagram
    participant U as User
    participant X as x64dbg UI
    participant P as PluginEntry
    participant S as MCPHttpServer
    participant C as ConfigManager

    U->>X: Click "Start MCP HTTP Server"
    X->>P: Trigger Menu Callback
    P->>C: Load config.json
    C-->>P: server.address, server.port
    P->>S: Start(address, port)
    S->>S: WinSock Bind & Listen
    S-->>U: Server Ready on Port 3000
```
Sources: [docs/QUICKSTART_CN.md:115-121](), [src/PluginEntry.cpp:105-105](), [src/communication/MCPHttpServer.cpp:64-64]()

## Troubleshooting

### Common Build Issues
*   **vcpkg not found**: Ensure `VCPKG_ROOT` is correctly set or vcpkg is installed at `C:\vcpkg` [build.bat:46-50]().
*   **Missing SDK Headers**: The build requires `_plugins.h` in `include/x64dbg-pluginsdk/`. If missing, verify the submodule or manual download [CMakeLists.txt:38-43]().

### Runtime Issues
*   **Plugin fails to load**: Ensure the file extension matches the x64dbg architecture (`.dp64` for 64-bit, `.dp32` for 32-bit) [docs/QUICKSTART_CN.md:269-273]().
*   **Port Conflict**: If the server fails to start, check if another process is using port 3000 or modify `config.json` [docs/QUICKSTART_CN.md:274-279]().

Sources: [docs/QUICKSTART_CN.md:250-285](), [build.bat:45-51]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [src/core/ConfigManager.cpp](src/core/ConfigManager.cpp)
- [src/core/ConfigManager.h](src/core/ConfigManager.h)
- [src/ui/ConfigEditor.cpp](src/ui/ConfigEditor.cpp)
- [src/ui/ConfigEditor.h](src/ui/ConfigEditor.h)
- [src/ui/resource.h](src/ui/resource.h)

</details>



The `x64dbg-mcp` plugin utilizes a centralized configuration system based on a `config.json` file. This configuration governs the server's network identity, security permissions for sensitive debugger operations, logging verbosity, and runtime feature toggles.

## ConfigManager Singleton

The `ConfigManager` class [src/core/ConfigManager.h:13-92]() is the central authority for configuration data. It implements the Singleton pattern and provides thread-safe access to settings using a `std::shared_mutex` [src/core/ConfigManager.h:90]().

### Data Flow and Lifecycle
1.  **Initialization**: Upon plugin load, the `ConfigManager` attempts to `Load()` the JSON file from the plugin directory [src/core/ConfigManager.cpp:86-130]().
2.  **Fallback**: If no file is found, `CreateDefaultConfig()` generates a hardcoded baseline [src/core/ConfigManager.cpp:14-55]() and persists it via `CreateConfigFile()` [src/core/ConfigManager.cpp:57-84]().
3.  **Access**: Components retrieve values using the `Get<T>(key, default)` template method [src/core/ConfigManager.h:96-108](), which supports nested keys using dot notation (e.g., `server.port`).
4.  **Persistence**: The `Save()` method [src/core/ConfigManager.cpp:132-153]() serializes the current in-memory `nlohmann::json` object back to disk with a 2-space indentation [src/core/ConfigManager.cpp:144]().

### Configuration Access Diagram
The following diagram illustrates how the `ConfigManager` acts as a bridge between the physical `config.json` file and the various functional subsystems.

**ConfigManager Architecture**
```mermaid
graph TD
    subgraph "File System"
        "JSON_FILE"["config.json"]
    end

    subgraph "Core Entity: ConfigManager"
        "CM_INST"["ConfigManager::Instance()"]
        "CM_JSON"["m_config (nlohmann::json)"]
        "CM_MUTEX"["m_mutex (std::shared_mutex)"]
        "CM_LOAD"["Load(filePath)"]
        "CM_GET"["Get<T>(key, default)"]
    end

    subgraph "Subsystems (Natural Language Space)"
        "NET"["Network Server"]
        "SEC"["Permission Checker"]
        "LOG"["Logger"]
    end

    "JSON_FILE" -- "Read/Write" --> "CM_LOAD"
    "CM_LOAD" --> "CM_JSON"
    "CM_GET" -- "Thread-Safe Access" --> "CM_JSON"
    "CM_MUTEX" -- "Guards" --> "CM_JSON"
    
    "NET" -- "GetServerPort()" --> "CM_GET"
    "SEC" -- "IsMemoryWriteAllowed()" --> "CM_GET"
    "LOG" -- "GetLogLevel()" --> "CM_GET"
```
Sources: [src/core/ConfigManager.h:13-92](), [src/core/ConfigManager.cpp:9-55](), [src/core/ConfigManager.cpp:86-130]()

---

## JSON Schema Reference

The following table details every key available in `config.json`.

| Category | Key | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Server** | `server.address` | string | `"127.0.0.1"` | Bind address for the HTTP/SSE server [src/core/ConfigManager.cpp:20](). |
| | `server.port` | integer | `3000` | TCP port for incoming MCP client connections [src/core/ConfigManager.cpp:21](). |
| **Permissions**| `permissions.allow_memory_write` | bool | `true` | Enables `memory.write` and PE fixing during dumps [src/core/ConfigManager.cpp:24](). |
| | `permissions.allow_register_write` | bool | `true` | Enables `register.set` operations [src/core/ConfigManager.cpp:25](). |
| | `permissions.allow_script_execution`| bool | `true` | Enables execution of x64dbg scripts [src/core/ConfigManager.cpp:26](). |
| | `permissions.allowed_methods` | array | `["debug.*", ...]` | Wildcard list of allowed JSON-RPC method patterns [src/core/ConfigManager.cpp:28-33](). |
| **Logging** | `logging.enabled` | bool | `true` | Globally enable/disable plugin logging [src/core/ConfigManager.cpp:36](). |
| | `logging.level` | string | `"info"` | Log verbosity: `debug`, `info`, `warning`, `error` [src/core/ConfigManager.cpp:37](). |
| | `logging.file` | string | `"x64dbg_mcp.log"`| Output filename in the plugin directory [src/core/ConfigManager.cpp:38](). |
| **Timeout** | `timeout.request_timeout_ms` | integer | `30000` | Global timeout for MCP requests [src/core/ConfigManager.cpp:43](). |
| | `timeout.step_timeout_ms` | integer | `10000` | Timeout for debugger stepping operations [src/core/ConfigManager.cpp:44](). |
| **Features** | `features.enable_batch_requests` | bool | `true` | Support for JSON-RPC batch arrays [src/core/ConfigManager.cpp:51](). |
| | `features.auto_start_mcp_on_plugin_load`| bool | `false` | Start server immediately when x64dbg opens [src/core/ConfigManager.cpp:52](). |

Sources: [config.json:1-48](), [src/core/ConfigManager.cpp:14-55]()

---

## ConfigEditor GUI

The `ConfigEditor` provides a Win32-based graphical interface for modifying `config.json` without leaving x64dbg. It is invoked via the plugin menu.

### Implementation Details
- **Entry Point**: `ConfigEditor::Show` [src/ui/ConfigEditor.cpp:18-74]() loads the existing configuration and initializes the modal dialog using `DialogBoxParamA` [src/ui/ConfigEditor.cpp:55]().
- **Dialog Procedure**: `DialogProc` [src/ui/ConfigEditor.cpp:76-148]() handles UI events.
- **Method Management**: The UI includes a specialized list box for managing the `allowed_methods` array, allowing users to add/remove method wildcards dynamically [src/ui/ConfigEditor.cpp:114-137]().
- **Data Sync**: 
    - `LoadConfigToControls` [src/ui/ConfigEditor.cpp:150-205]() populates Win32 controls (Edit, Checkbox, ComboBox) from the JSON object.
    - `GetConfigFromControls` [src/ui/ConfigEditor.cpp:244-307]() scrapes the UI state back into a JSON object for saving.

### UI to Code Mapping
The following diagram maps the visual components of the ConfigEditor to their internal identifiers and the JSON keys they modify.

**ConfigEditor UI Mapping**
```mermaid
graph LR
    subgraph "ConfigEditor GUI (Win32)"
        "UI_ADDR"["Server Address (Edit)"]
        "UI_PORT"["Server Port (Edit)"]
        "UI_MEM_W"["Allow Memory Write (Checkbox)"]
        "UI_METH_L"["Allowed Methods (ListBox)"]
        "UI_SAVE"["Save Button"]
    end

    subgraph "Code Entity Space"
        "ID_ADDR"["IDC_SERVER_ADDRESS"]
        "ID_PORT"["IDC_SERVER_PORT"]
        "ID_MEM_W"["IDC_ALLOW_MEMORY_WRITE"]
        "ID_METH_L"["IDC_METHODS_LIST"]
        "FN_SAVE"["ConfigEditor::SaveConfig"]
    end

    subgraph "JSON Schema"
        "K_ADDR"["server.address"]
        "K_PORT"["server.port"]
        "K_MEM_W"["permissions.allow_memory_write"]
        "K_METH"["permissions.allowed_methods"]
    end

    "UI_ADDR" --- "ID_ADDR" --> "K_ADDR"
    "UI_PORT" --- "ID_PORT" --> "K_PORT"
    "UI_MEM_W" --- "ID_MEM_W" --> "K_MEM_W"
    "UI_METH_L" --- "ID_METH_L" --> "K_METH"
    "UI_SAVE" --- "FN_SAVE"
```
Sources: [src/ui/ConfigEditor.h:23-48](), [src/ui/resource.h:9-30](), [src/ui/ConfigEditor.cpp:150-307]()

## Permission Logic
The configuration values under the `permissions` key are consumed by the `PermissionChecker` (see Architecture 2.2.3). 

- **Wildcard Matching**: The `allowed_methods` array uses the `StringUtils::WildcardMatch` utility to validate incoming JSON-RPC `method` strings [src/core/ConfigManager.cpp:28-33](). For example, `debug.*` allows all methods starting with "debug.".
- **Gating**: Methods like `memory.write` perform a runtime check against `ConfigManager::IsMemoryWriteAllowed()` [src/core/ConfigManager.cpp:213-215](). If `false`, the handler throws a `PermissionDeniedException`.

Sources: [src/core/ConfigManager.cpp:213-223](), [src/core/ConfigManager.h:55-57]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PluginEntry.cpp](src/PluginEntry.cpp)
- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)

</details>



The **x64dbg-mcp** plugin follows a strictly layered architecture designed to bridge the gap between modern AI-driven Model Context Protocol (MCP) clients and the low-level x64dbg debugger SDK. The system transforms high-level JSON-RPC requests into precise debugger actions, ensuring thread safety and permission validation at every step.

### Layered Hierarchy

The architecture is divided into five primary layers:

1.  **Plugin Entry & Lifecycle**: Manages the integration with the x64dbg plugin system, handling exports like `pluginit` and `plugsetup`.
2.  **Communication Layer**: Handles external connectivity via HTTP/SSE or raw TCP.
3.  **Core Infrastructure**: Provides the "brain" of the plugin, including the JSON-RPC dispatcher, permission checking, and MCP registries.
4.  **Handler Layer**: Translates JSON-RPC parameters into C++ types and delegates to the business logic.
5.  **Business Logic Layer**: Wraps the x64dbg SDK (`_dbgfunctions.h`, etc.) into high-level manager classes.

### Request Flow Diagram

The following diagram illustrates how a request (e.g., `memory.read`) flows from an external MCP client through the system to the x64dbg engine and back.

**Data Flow: Client Request to Debugger Execution**
```mermaid
graph TD
    subgraph "External Space"
        Client["MCP Client (Claude/VSCode)"]
    end

    subgraph "Communication Layer"
        HTTPServer["MCPHttpServer (POST /message)"]
        SSE["SSE Stream (Notifications)"]
    end

    subgraph "Core Infrastructure"
        Parser["JSONRPCParser"]
        Dispatcher["MethodDispatcher"]
        Perms["PermissionChecker"]
    end

    subgraph "Handler Layer"
        MemHandler["MemoryHandler::Read"]
    end

    subgraph "Business Logic Layer"
        MemMgr["MemoryManager::Read"]
        SDK["x64dbg SDK (DbgMemRead)"]
    end

    Client -->|JSON-RPC| HTTPServer
    HTTPServer --> Parser
    Parser --> Dispatcher
    Dispatcher -->|Check| Perms
    Dispatcher --> MemHandler
    MemHandler --> MemMgr
    MemMgr --> SDK
    SDK --> MemMgr
    MemMgr -->|Bytes| MemHandler
    MemHandler -->|Hex String| Dispatcher
    Dispatcher --> HTTPServer
    HTTPServer -->|JSON Response| Client
```
**Sources:** [src/communication/MCPHttpServer.cpp:1-50](), [src/core/MethodDispatcher.cpp:31-54](), [src/handlers/MemoryHandler.cpp:10-30]()

### Component Mapping

This diagram maps high-level architectural concepts to the specific code entities that implement them.

**Architecture to Code Mapping**
```mermaid
classDiagram
    class "Plugin Entry" {
        PluginEntry.cpp
        pluginit()
        plugsetup()
    }
    class "Core Infrastructure" {
        MethodDispatcher
        PermissionChecker
        MCPToolRegistry
    }
    class "Business Logic" {
        DebugController
        MemoryManager
        DumpManager
    }
    class "Communication" {
        MCPHttpServer
        TCPServer
    }

    "Plugin Entry" ..> "Communication" : Starts/Stops
    "Communication" ..> "Core Infrastructure" : Dispatches to
    "Core Infrastructure" ..> "Business Logic" : Handlers call
```
**Sources:** [src/PluginEntry.cpp:94-124](), [src/core/MethodDispatcher.cpp:74-108](), [src/business/DebugController.cpp:1-20]()

---

### Subsystems

#### 2.1 Plugin Entry Point and Lifecycle
The entry point manages the plugin's visibility within x64dbg. It initializes the `ConfigManager` [src/PluginEntry.cpp:104-105](), sets up the UI menus [src/PluginEntry.cpp:51-58](), and hooks into debugger events like `CB_Breakpoint` and `CB_Exception` [src/PluginEntry.cpp:149-185](). It is responsible for starting the `MCPHttpServer` either manually via the menu or automatically based on configuration.

For details, see [Plugin Entry Point and Lifecycle](#2.1).

#### 2.2 Core Infrastructure
The core layer contains the logic for routing and validation. The `MethodDispatcher` [src/core/MethodDispatcher.cpp:9-12]() maintains a registry of all available JSON-RPC methods. Before any method is executed, the `PermissionChecker` [src/core/MethodDispatcher.cpp:36-38]() verifies that the operation is allowed under the current security policy (e.g., blocking memory writes or script execution). This layer also manages the `MCPToolRegistry`, which exposes the plugin's capabilities to LLMs in a standardized format.

For details, see [Core Infrastructure](#2.2).

#### Communication Layer
This layer abstracts the transport mechanism. The primary transport is `MCPHttpServer` [src/communication/MCPHttpServer.cpp](), which provides an HTTP POST endpoint for requests and a Server-Sent Events (SSE) stream for asynchronous debugger notifications (like hitting a breakpoint). A legacy `TCPServer` is also available for raw socket communication.

#### Business Logic Layer
The business layer consists of singleton "Managers" that encapsulate x64dbg SDK complexity. For example, `MemoryManager` [src/business/MemoryManager.cpp]() handles hex/base64 encoding and address parsing, while `DumpManager` [src/business/DumpManager.cpp]() implements complex multi-step workflows like OEP detection and PE import fixing.

#### Handler Layer
Handlers act as the "glue" between the JSON-RPC interface and the Business Managers. Each handler class (e.g., `DebugHandler`, `RegisterHandler`) defines a set of static methods that validate incoming JSON `params` [src/core/MethodDispatcher.cpp:138-144](), call the appropriate Manager, and package the return value into a JSON object.

---
**Sources:**
- [src/PluginEntry.cpp:1-200]()
- [src/core/MethodDispatcher.cpp:1-150]()
- [src/core/PermissionChecker.cpp:1-50]()
- [src/communication/MCPHttpServer.cpp:1-100]()

---

# Page: Plugin Entry Point and Lifecycle

# Plugin Entry Point and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PluginEntry.cpp](src/PluginEntry.cpp)
- [src/handlers/EventCallbackHandler.cpp](src/handlers/EventCallbackHandler.cpp)
- [src/handlers/EventCallbackHandler.h](src/handlers/EventCallbackHandler.h)

</details>



This page describes the initialization, execution, and termination phases of the x64dbg-mcp plugin. It details how the plugin integrates with the x64dbg host process, sets up its internal services (HTTP/SSE server, Method Dispatcher), and handles debugger events.

## Plugin Exports and x64dbg Integration

The plugin follows the standard x64dbg plugin architecture, exporting three primary lifecycle functions in `PluginEntry.cpp`. These functions are called by the x64dbg loader to manage the plugin's state.

### Exported Functions

| Function | Role | Implementation Detail |
| :--- | :--- | :--- |
| `pluginit` | **Initialization** | Sets the plugin version and display name. Initializes the `Logger`. [src/PluginEntry.cpp:258-275]() |
| `plugsetup` | **Setup** | Initializes the UI (menus), registers all MCP handlers, and triggers the auto-start logic. [src/PluginEntry.cpp:277-336]() |
| `plugstop` | **Cleanup** | Stops the HTTP server and performs final cleanup of registries. [src/PluginEntry.cpp:338-350]() |

### Initialization Pipeline

The initialization process is strictly ordered to ensure dependencies (like configuration and permissions) are available before the server starts or methods are registered.

**Plugin Initialization Sequence**
```mermaid
graph TD
    subgraph "pluginit Phase"
    A["pluginit()"] --> B["Logger::Init()"]
    end

    subgraph "plugsetup Phase"
    C["plugsetup()"] --> D["Setup UI / Menus"]
    D --> E["ConfigManager::Load()"]
    E --> F["PermissionChecker::Initialize()"]
    F --> G["RegisterAllMethods()"]
    G --> H["EventCallbackHandler::Initialize()"]
    H --> I{"Auto-start enabled?"}
    I -- "Yes" --> J["StartMcpHttpServer()"]
    I -- "No" --> K["Wait for User UI Action"]
    end
```
**Sources:** [src/PluginEntry.cpp:258-336](), [src/PluginEntry.cpp:104-124]()

## Event Callback System

The plugin monitors debugger state changes by registering for x64dbg callbacks. These events are captured in `PluginEntry.cpp` and forwarded to the `EventCallbackHandler` for processing and broadcasting to connected MCP clients (e.g., via SSE).

### Supported Debugger Events

| Callback Type | x64dbg Event | MCP Action |
| :--- | :--- | :--- |
| `CB_Breakpoint` | Breakpoint hit | Broadcasts `BreakpointEvent` with address and hit count. [src/PluginEntry.cpp:149-166]() |
| `CB_Exception` | CPU Exception | Broadcasts `ExceptionEvent` with code and first-chance flag. [src/PluginEntry.cpp:171-185]() |
| `CB_LoadDll` | Module Loaded | Broadcasts `ModuleEvent` with name, base, and size. [src/PluginEntry.cpp:190-219]() |
| `CB_UnloadDll` | Module Unloaded | Broadcasts `ModuleEvent` indicating removal. [src/PluginEntry.cpp:224-237]() |
| `CB_InitDebug` | Debug Session Start | Logs session start. [src/PluginEntry.cpp:135-137]() |

### Data Flow: x64dbg to MCP Client
The following diagram illustrates how a hardware event (like a breakpoint) travels from the debugger engine to an external LLM client.

**Event Propagation Flow**
```mermaid
sequenceDiagram
    participant X as "x64dbg Engine"
    participant PE as "PluginEntry.cpp (CB_Breakpoint)"
    participant ECH as "EventCallbackHandler"
    participant MHS as "MCPHttpServer"
    participant C as "MCP Client (SSE)"

    X->>PE: Trigger Callback
    PE->>PE: DbgValFromString("cip")
    PE->>ECH: OnBreakpoint(address)
    ECH->>ECH: ToJson()
    ECH->>MHS: BroadcastNotification(json)
    MHS->>C: SSE "message" event
```
**Sources:** [src/PluginEntry.cpp:149-166](), [src/handlers/EventCallbackHandler.cpp:60-82](), [src/handlers/EventCallbackHandler.cpp:119-125]()

## Control Flow Models

The plugin operates under two distinct control models: **UI-Driven** (local user interaction) and **RPC-Driven** (remote MCP client interaction).

### UI-Driven Control
The user interacts with the x64dbg menu to manage the plugin's lifecycle manually.
- **Start/Stop Server**: Manually toggles `g_mcpHttpServer`. [src/PluginEntry.cpp:94-124]()
- **Edit Config**: Opens the `ConfigEditor` dialog. [src/PluginEntry.cpp:543-545]()
- **Auto-Start Toggle**: Updates the `kAutoStartConfigKey` in `ConfigManager`. [src/PluginEntry.cpp:126-129]()

### RPC-Driven Control
Once the `MCPHttpServer` is running, control flow is primarily driven by incoming JSON-RPC requests.
1. **Request Reception**: `MCPHttpServer` receives a POST request on `/message`.
2. **Dispatching**: The `MethodDispatcher` identifies the target handler (e.g., `debug.step_into`).
3. **Execution**: The handler calls the relevant `Business Logic` manager (e.g., `DebugController`).
4. **Response**: The result is serialized and returned via HTTP.

**System Entity Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Entry["Entry Point"]
    Config["Configuration"]
    Dispatch["Request Router"]
    Events["Event System"]
    end

    subgraph "Code Entity Space"
    Entry -- "implements" --> PE["PluginEntry.cpp"]
    Config -- "managed by" --> CM["ConfigManager.h"]
    Dispatch -- "handled by" --> MD["MethodDispatcher.h"]
    Events -- "processed by" --> ECH["EventCallbackHandler.h"]
    end
```
**Sources:** [src/PluginEntry.cpp:3-22](), [src/core/MethodDispatcher.h:1-20](), [src/handlers/EventCallbackHandler.h:75-125]()

## Server Lifecycle Management

The `g_mcpHttpServer` (a `std::unique_ptr<MCP::MCPHttpServer>`) is the primary communication bridge. Its lifecycle is tied to the plugin's load/unload cycle but can be independently restarted.

- **Start Sequence**:
    1. Check if already running. [src/PluginEntry.cpp:99-102]()
    2. Reload configuration from `GetActiveConfigPath()`. [src/PluginEntry.cpp:107-109]()
    3. Initialize `PermissionChecker` with current config. [src/PluginEntry.cpp:111]()
    4. Bind to address/port and start the listener thread. [src/PluginEntry.cpp:116-120]()
- **Stop Sequence**:
    1. Signal the server loop to terminate.
    2. Close the listening socket.
    3. Join the server thread. [src/PluginEntry.cpp:338-350]()

**Sources:** [src/PluginEntry.cpp:94-124](), [src/PluginEntry.cpp:46](), [src/communication/MCPHttpServer.h:1-30]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/ThreadManager.h](src/business/ThreadManager.h)
- [src/communication/ConnectionManager.h](src/communication/ConnectionManager.h)
- [src/communication/TCPServer.h](src/communication/TCPServer.h)
- [src/core/Logger.cpp](src/core/Logger.cpp)
- [src/core/Logger.h](src/core/Logger.h)
- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)
- [src/core/PermissionChecker.cpp](src/core/PermissionChecker.cpp)
- [src/core/ServerManager.cpp](src/core/ServerManager.cpp)
- [src/core/ServerManager.h](src/core/ServerManager.h)
- [src/handlers/BreakpointHandler.cpp](src/handlers/BreakpointHandler.cpp)

</details>



The `core/` layer serves as the backbone of the x64dbg-mcp plugin. it provides the essential mechanics for request parsing, method dispatching, security enforcement, and error handling. This layer ensures that regardless of the transport method (HTTP/SSE or TCP), every request is validated, authorized, and routed to the correct business logic handler.

### Request Processing Flow

The core infrastructure operates as a pipeline. When a raw message arrives from a client, it is processed through several stages before reaching the debugger's internal logic.

**Core Component Interaction**
```mermaid
graph TD
    subgraph "Communication Layer"
        [ServerManager] --> |"Raw Message"| [JSONRPCParser]
    end

    subgraph "Core Infrastructure"
        [JSONRPCParser] --> |"JSONRPCRequest"| [MethodDispatcher]
        [MethodDispatcher] --> [PermissionChecker]
        [PermissionChecker] --> |"IsAllowed?"| [MethodDispatcher]
        [MethodDispatcher] --> |"ExecuteMethod"| [Handlers]
        [Handlers] --> |"Result/Exception"| [MethodDispatcher]
        [MethodDispatcher] --> [ResponseBuilder]
    end

    subgraph "Support Services"
        [MethodDispatcher] -.-> [Logger]
        [Handlers] -.-> [Exceptions]
    end

    [ResponseBuilder] --> |"JSONRPCResponse"| [ServerManager]
```
**Sources:** [src/core/ServerManager.cpp:168-193](), [src/core/MethodDispatcher.cpp:31-54]()

---

### Key Components

#### MethodDispatcher and JSON-RPC Pipeline
The `MethodDispatcher` is a singleton responsible for the lifecycle of an MCP request. It maintains a registry of available methods (e.g., `debug.run`, `memory.read`) and their corresponding C++ handlers. It handles the transition from a generic JSON-RPC request to a specific function call, while managing batch requests and providing built-in system introspection methods like `system.info` and `system.methods`.

For details, see [MethodDispatcher and JSON-RPC Pipeline](#2.2.1).

#### MCP Registries: Tools, Resources, and Prompts
The plugin exposes functionality to LLMs through three primary MCP primitives. These registries manage the metadata and schemas required for the Model Context Protocol:
*   **Tools:** Executable functions (e.g., setting breakpoints).
*   **Resources:** Static or dynamic data sources (e.g., current register state).
*   **Prompts:** Pre-defined templates for complex tasks (e.g., "Analyze this crash").

For details, see [MCP Registries: Tools, Resources, and Prompts](#2.2.2).

#### Permission System and Security
The `PermissionChecker` acts as a gatekeeper for every dispatched method. It references the `ConfigManager` to determine if a specific method (or wildcard pattern) is allowed and checks fine-grained permissions for sensitive operations such as memory writes or script execution.

For details, see [Permission System and Security](#2.2.3).

---

### Infrastructure Services

#### Logging System
The `Logger` class provides a thread-safe, multi-level logging mechanism (Trace, Debug, Info, Warning, Error, Critical). It supports both file output and x64dbg console output, using a custom string formatting engine to handle complex types and hex values.

*   **Initialization:** Configured during `ServerManager::Initialize` via the plugin's `config.json` [src/core/ServerManager.cpp:35-50]().
*   **Macros:** Developers use macros like `LOG_DEBUG` or `LOG_ERROR` for convenience [src/core/Logger.h:212-226]().

#### Exception Hierarchy
The system uses a structured exception hierarchy derived from `MCPException`. This allows the `MethodDispatcher` to catch specific errors and translate them into standardized JSON-RPC error codes (e.g., `MethodNotFoundException` maps to `-32601`) [src/core/MethodDispatcher.cpp:46-53]().

| Exception Class | JSON-RPC Error Code | Usage |
| :--- | :--- | :--- |
| `ParseErrorException` | -32700 | Invalid JSON received by the server [src/core/ServerManager.cpp:182-184]() |
| `InvalidParamsException`| -32602 | Missing or malformed method arguments [src/core/MethodDispatcher.cpp:143]() |
| `MethodNotFoundException`| -32601 | Request for a method not in the registry [src/core/MethodDispatcher.cpp:128-130]() |
| `PermissionDeniedException`| -32003 (Custom) | Method blocked by `PermissionChecker` [src/core/MethodDispatcher.cpp:36-38]() |

#### Server Management
The `ServerManager` coordinates the initialization and shutdown of the infrastructure. It links the `TCPServer` (or HTTP server) to the `MethodDispatcher` and handles the low-level event of a message being received from a client [src/core/ServerManager.cpp:11-14]().

**Sources:** [src/core/Logger.h:16-23](), [src/core/MethodDispatcher.cpp:74-108](), [src/core/PermissionChecker.cpp:11-14](), [src/core/ServerManager.h:18-59]()

---

# Page: MethodDispatcher and JSON-RPC Pipeline

# MethodDispatcher and JSON-RPC Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MCPToolRegistry.cpp](src/core/MCPToolRegistry.cpp)
- [src/core/MCPToolRegistry.h](src/core/MCPToolRegistry.h)
- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)

</details>



The `MethodDispatcher` and its associated JSON-RPC pipeline form the central nervous system of the x64dbg-mcp plugin. This subsystem is responsible for receiving raw JSON requests from various transports (HTTP, SSE, or TCP), validating their structure, enforcing security permissions, and routing them to the appropriate business logic handlers.

### MethodDispatcher Architecture

The `MethodDispatcher` is implemented as a thread-safe singleton [src/core/MethodDispatcher.cpp:9-12](). It maintains a registry of string-based method names mapped to `MethodHandler` functional objects [src/core/MethodDispatcher.h:20-22]().

#### Key Lifecycle Methods
*   **`RegisterMethod`**: Associates a JSON-RPC method name (e.g., `debug.run`) with a C++ lambda or function pointer [src/core/MethodDispatcher.cpp:14-18]().
*   **`Dispatch`**: The primary entry point for a single `JSONRPCRequest`. It handles the entire execution flow from permission checking to exception translation [src/core/MethodDispatcher.cpp:31-54]().
*   **`DispatchBatch`**: Iterates through a collection of requests, aggregating responses for non-notification calls [src/core/MethodDispatcher.cpp:56-72]().
*   **`ExecuteMethod`**: The internal execution engine that performs the final lookup in the handler map and invokes the handler within a try-catch block to catch `json::exception` or standard exceptions [src/core/MethodDispatcher.cpp:123-147]().

#### Data Flow: Request to Response
The following diagram illustrates the path a request takes through the dispatcher:

**JSON-RPC Dispatch Pipeline**
```mermaid
graph TD
    A["Transport (HTTP/TCP)"] --> B["JSONRPCParser::Parse"]
    B --> C["RequestValidator::Validate"]
    C --> D["MethodDispatcher::Dispatch"]
    D --> E["PermissionChecker::IsMethodAllowed"]
    E -- "Denied" --> F["ResponseBuilder::CreateErrorResponse"]
    E -- "Allowed" --> G["MethodDispatcher::ExecuteMethod"]
    G --> H["Registered MethodHandler (Lambda)"]
    H -- "Success" --> I["ResponseBuilder::CreateSuccessResponse"]
    H -- "Throws MCPException" --> J["ResponseBuilder::CreateErrorResponseFromMCPException"]
    I --> K["JSONRPCResponse"]
    J --> K
    F --> K
    K --> L["Transport (Send String)"]
```
**Sources:** [src/core/MethodDispatcher.cpp:31-54](), [src/core/ResponseBuilder.h:15-35](), [src/core/PermissionChecker.h:18-20]()

---

### Built-in System Methods

The `MethodDispatcher` provides a set of core "system" methods that allow clients to introspect the server's state and capabilities. These are registered during the `RegisterDefaultMethods` phase [src/core/MethodDispatcher.cpp:74-108]().

| Method | Description | Return Data |
| :--- | :--- | :--- |
| `system.info` | Provides server identity and capabilities. | Name, version, protocol version, and capability flags (debug, memory, etc.) [src/core/MethodDispatcher.cpp:78-92](). |
| `system.methods` | Lists all currently registered JSON-RPC methods. | A string array of method names [src/core/MethodDispatcher.cpp:94-97](). |
| `system.ping` | Simple connectivity check. | `{"pong": true}` [src/core/MethodDispatcher.cpp:100-102](). |

**Sources:** [src/core/MethodDispatcher.cpp:74-108]()

---

### Security and Permission Checking

Before any method is executed, the `MethodDispatcher` queries the `PermissionChecker` singleton [src/core/MethodDispatcher.cpp:36-38](). 

If `PermissionChecker::Instance().IsMethodAllowed(request.method)` returns `false`, the dispatcher immediately halts execution and throws a `PermissionDeniedException`. This exception is caught within the `Dispatch` method and converted into a standard JSON-RPC error response via the `ResponseBuilder` [src/core/MethodDispatcher.cpp:46-48]().

**Sources:** [src/core/MethodDispatcher.cpp:34-54](), [src/core/PermissionChecker.h:18-20]()

---

### JSON-RPC Support Classes

The pipeline relies on several utility classes to ensure compliance with the JSON-RPC 2.0 specification.

#### JSONRPCParser and RequestValidator
The `JSONRPCParser` (and associated validator) ensures that incoming payloads contain the required `jsonrpc`, `method`, and `id` fields. It distinguishes between:
*   **Requests**: Require an `id` and expect a response.
*   **Notifications**: Do not have an `id` and do not trigger a response in `DispatchBatch` [src/core/MethodDispatcher.cpp:66-68]().

#### ResponseBuilder
This class standardizes the creation of success and error objects. It maps C++ exceptions to specific JSON-RPC error codes:
*   **`MCPException`**: Mapped to specific codes defined in the exception hierarchy [src/core/MethodDispatcher.cpp:48]().
*   **`std::exception`**: Mapped to generic Internal Error (-32603) [src/core/MethodDispatcher.cpp:52]().
*   **`MethodNotFoundException`**: Mapped to -32601 [src/core/MethodDispatcher.cpp:129]().
*   **`InvalidParamsException`**: Mapped to -32602 [src/core/MethodDispatcher.cpp:143]().

**Sources:** [src/core/MethodDispatcher.cpp:46-53](), [src/core/MethodDispatcher.cpp:123-147]()

---

### Batch Request Handling

The `MethodDispatcher::DispatchBatch` method allows clients to send multiple requests in a single JSON array. 

1.  The dispatcher iterates through the `std::vector<JSONRPCRequest>` [src/core/MethodDispatcher.cpp:64]().
2.  Each request is processed via the standard `Dispatch` logic.
3.  If a request is a notification (no ID), it is executed but its result is discarded [src/core/MethodDispatcher.cpp:66-68]().
4.  All other responses are collected into a `std::vector<JSONRPCResponse>` and returned to the transport layer for serialization [src/core/MethodDispatcher.cpp:71]().

**Sources:** [src/core/MethodDispatcher.cpp:56-72]()

---

### Code Entity Mapping

The following diagram maps the logical JSON-RPC concepts to the specific C++ classes and files implementing them.

**Entity Mapping: JSON-RPC to Code**
```mermaid
classDiagram
    class JSON_RPC_Protocol {
        <<Interface>>
        +method_name
        +params
        +id
    }
    
    class MethodDispatcher {
        <<Singleton>>
        -m_handlers: map~string, MethodHandler~
        +RegisterMethod(method, handler)
        +Dispatch(request) JSONRPCResponse
        +ExecuteMethod(method, params) json
    }
    
    class ResponseBuilder {
        <<Static>>
        +CreateSuccessResponse(id, result)
        +CreateErrorResponseFromMCPException(id, ex)
    }
    
    class PermissionChecker {
        <<Singleton>>
        +IsMethodAllowed(method) bool
    }

    JSON_RPC_Protocol ..> MethodDispatcher : "Processed by"
    MethodDispatcher --> PermissionChecker : "Validates via"
    MethodDispatcher --> ResponseBuilder : "Constructs output with"
    
    style MethodDispatcher fill:transparent,stroke-dasharray: 5 5
```
**Sources:** [src/core/MethodDispatcher.h:11-45](), [src/core/ResponseBuilder.h:10-35](), [src/core/PermissionChecker.h:10-25]()

---

# Page: MCP Registries: Tools, Resources, and Prompts

# MCP Registries: Tools, Resources, and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/MemoryManager.cpp](src/business/MemoryManager.cpp)
- [src/core/MCPPromptRegistry.cpp](src/core/MCPPromptRegistry.cpp)
- [src/core/MCPPromptRegistry.h](src/core/MCPPromptRegistry.h)
- [src/core/MCPResourceRegistry.cpp](src/core/MCPResourceRegistry.cpp)
- [src/core/MCPResourceRegistry.h](src/core/MCPResourceRegistry.h)
- [src/core/MCPToolRegistry.cpp](src/core/MCPToolRegistry.cpp)
- [src/core/MCPToolRegistry.h](src/core/MCPToolRegistry.h)
- [src/handlers/MemoryHandler.cpp](src/handlers/MemoryHandler.cpp)
- [src/handlers/ScriptHandler.cpp](src/handlers/ScriptHandler.cpp)
- [src/handlers/ScriptHandler.h](src/handlers/ScriptHandler.h)
- [src/ui/ConfigEditor.rc](src/ui/ConfigEditor.rc)

</details>



The x64dbg-mcp plugin implements the Model Context Protocol (MCP) by exposing three primary building blocks to LLM clients: **Tools**, **Resources**, and **Prompts**. These registries act as the bridge between the standardized MCP interface and the internal debugger logic, allowing AI models to discover capabilities, read debugger state, and follow complex troubleshooting workflows.

## MCPToolRegistry

The `MCPToolRegistry` manages the active capabilities (tools) that an LLM can invoke. Each tool is defined by a schema that describes its purpose and expected parameters, which the LLM uses to generate valid calls.

### Tool Definition and Validation
Tools are defined using the `MCPToolDefinition` struct [src/core/MCPToolRegistry.h:30-49](). This struct maps a user-friendly MCP tool name (e.g., `debug_step_into`) to an internal JSON-RPC method (e.g., `debug.step_into`).

Key functions in the tool lifecycle include:
*   **`ToMCPFormat`**: Converts the internal definition into a JSON schema compliant with the MCP specification [src/core/MCPToolRegistry.cpp:28-50]().
*   **`ValidateArguments`**: Performs strict type and requirement checking on arguments provided by the LLM before they are dispatched to handlers [src/core/MCPToolRegistry.cpp:52-103](). It supports types like `string`, `number`, `integer`, `boolean`, `object`, and `array` [src/core/MCPToolRegistry.cpp:67-84]().
*   **`RegisterDefaultTools`**: Populates the registry with the 60+ available debugger operations, categorized into Debug Control, Registers, Memory, Breakpoints, and Unpacking [src/core/MCPToolRegistry.cpp:151-249]().

### Tool Data Flow
The following diagram illustrates how a tool request from an LLM is validated and transformed into a debugger action.

**LLM Tool Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Prompt: 'Step into the next instruction'"]
    end

    subgraph "MCP Registry Layer"
        B["MCPToolRegistry::FindTool('debug_step_into')"]
        C["MCPToolDefinition::ValidateArguments(params)"]
        D["MCPToolDefinition::TransformToJSONRPC(mcpArgs)"]
    end

    subgraph "Code Entity Space"
        E["MethodDispatcher::Dispatch('debug.step_into')"]
        F["DebugHandler::step_into()"]
        G["DebugController::StepInto()"]
        H["DbgCmdExec('stepinto')"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```
**Sources:** [src/core/MCPToolRegistry.cpp:131-137](), [src/core/MCPToolRegistry.cpp:52-103](), [src/core/MCPToolRegistry.cpp:105-108](), [src/handlers/MemoryHandler.cpp:13-23]()

---

## MCPResourceRegistry

The `MCPResourceRegistry` provides passive, read-only data sources. Unlike tools, which perform actions, resources provide context about the current state of the debugged process.

### Direct Resources vs. Templates
The registry supports two types of resources:
1.  **Direct Resources**: Static URIs that point to specific debugger states, such as `debugger://state/current` or `debugger://registers/all` [src/core/MCPResourceRegistry.cpp:65-119]().
2.  **Resource Templates**: Dynamic URIs using parameters, such as `memory://{address}/{size}` or `module://{module_name}/info` [src/core/MCPResourceRegistry.cpp:122-185]().

### Implementation of ReadResource
When a client requests a resource via `ReadResource(uri)`, the registry often internally dispatches a JSON-RPC call to the corresponding handler to fetch the data [src/core/MCPResourceRegistry.cpp:232-247](). For example, reading `debugger://registers/all` triggers a call to `register.list` [src/core/MCPResourceRegistry.cpp:240-247]().

**Resource Resolution Logic**
| URI Type | Example | Internal Mechanism |
| :--- | :--- | :--- |
| **Static** | `debugger://modules/list` | Calls `MethodDispatcher::Dispatch("symbol.modules")` |
| **Template** | `memory://0x401000/64` | Parses URI, calls `MemoryHandler::Read` with address/size |
| **Direct** | `debugger://stack/trace` | Calls `MethodDispatcher::Dispatch("stack.get")` |

**Sources:** [src/core/MCPResourceRegistry.h:25-48](), [src/core/MCPResourceRegistry.cpp:232-250]()

---

## MCPPromptRegistry

The `MCPPromptRegistry` manages pre-built instruction templates that guide LLMs through complex debugging workflows. These templates help the model understand how to combine multiple tools and resources to solve a specific problem.

### Default Prompt Templates
The registry includes several expert-level workflows in `RegisterDefaultPrompts` [src/core/MCPPromptRegistry.cpp:161-170]():
*   **`analyze-crash`**: Instructs the model to examine `debugger://state/current`, registers, and stack traces to identify root causes [src/core/MCPPromptRegistry.cpp:38-48]().
*   **`unpack-binary`**: Guides the model through OEP detection, memory dumping, and PE rebuilding using `dump_detect_oep` and `dump_auto_unpack` [src/core/MCPPromptRegistry.cpp:70-80]().
*   **`find-vulnerability`**: Directs the model to search for buffer overflows or use-after-free patterns using disassembly and memory analysis [src/core/MCPPromptRegistry.cpp:49-58]().

### Workflow Generation
When a client calls `GetPrompt`, the registry retrieves the `MCPPromptDefinition` and fills its template with provided arguments (e.g., a specific `crash_address`) [src/core/MCPPromptRegistry.cpp:34-158]().

**Workflow Generation Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P["User: 'Analyze crash at 0x401234'"]
    end

    subgraph "MCP Registry Layer"
        R["MCPPromptRegistry::GetPrompt('analyze-crash')"]
        T["MCPPromptDefinition::GeneratePrompt(args)"]
    end

    subgraph "Code Entity Space"
        M["MCPPromptMessage { role: 'user', content: '...' }"]
        S["Resource: debugger://state/current"]
        L["Tool: disassembly_at"]
    end

    P --> R
    R --> T
    T --> M
    M -.-> S
    M -.-> L
```
**Sources:** [src/core/MCPPromptRegistry.h:36-48](), [src/core/MCPPromptRegistry.cpp:34-48](), [src/core/MCPPromptRegistry.cpp:102-110]()

---

## Summary of Registry Capabilities

| Registry | Primary Class | Data Entity | Key Function |
| :--- | :--- | :--- | :--- |
| **Tools** | `MCPToolRegistry` | `MCPToolDefinition` | `ValidateArguments` |
| **Resources** | `MCPResourceRegistry` | `MCPResourceDefinition` | `ReadResource` |
| **Prompts** | `MCPPromptRegistry` | `MCPPromptDefinition` | `GeneratePrompt` |

**Sources:** [src/core/MCPToolRegistry.h:54-90](), [src/core/MCPResourceRegistry.h:67-118](), [src/core/MCPPromptRegistry.h:72-108]()

---

# Page: Permission System and Security

# Permission System and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)
- [src/core/PermissionChecker.cpp](src/core/PermissionChecker.cpp)
- [src/core/ServerManager.cpp](src/core/ServerManager.cpp)
- [src/core/ServerManager.h](src/core/ServerManager.h)
- [src/handlers/BreakpointHandler.cpp](src/handlers/BreakpointHandler.cpp)
- [src/utils/StringUtils.h](src/utils/StringUtils.h)

</details>



The x64dbg-mcp plugin implements a multi-layered security model designed to protect the host debugger and the debugged process from unauthorized or accidental destructive operations. This system is centered around the `PermissionChecker` singleton, which validates every incoming JSON-RPC request before it reaches the business logic handlers.

## PermissionChecker Architecture

The `PermissionChecker` acts as a gatekeeper within the `MethodDispatcher` pipeline. It evaluates permissions based on two criteria: method-level access (via wildcard patterns) and capability-level access (fine-grained write permissions).

### Key Functions and Data Flow

1.  **Initialization**: During `ServerManager::Initialize`, the `PermissionChecker::Initialize` function is called [src/core/ServerManager.cpp:52-52](). It loads allowed method patterns from the `permissions.allowed_methods` configuration key [src/core/PermissionChecker.cpp:24-24]().
2.  **Method Validation**: When `MethodDispatcher::Dispatch` receives a request, it calls `IsMethodAllowed` [src/core/MethodDispatcher.cpp:36-36](). If this returns `false`, a `PermissionDeniedException` is thrown [src/core/MethodDispatcher.cpp:37-37]().
3.  **Propagation**: The `PermissionDeniedException` is caught by the `MethodDispatcher`, which uses `ResponseBuilder` to generate a JSON-RPC error response with the appropriate error code and message [src/core/MethodDispatcher.cpp:46-48]().

### Security Model Overview
The following diagram illustrates how a request from a client is gated by the security infrastructure before execution.

**Security Gating Pipeline**
```mermaid
graph TD
    subgraph "Client Space"
        A["MCP Client Request"]
    end

    subgraph "Core Infrastructure"
        B["MethodDispatcher::Dispatch"]
        C["PermissionChecker::IsMethodAllowed"]
        D["PermissionChecker::MatchesPattern"]
        E["StringUtils::WildcardMatch"]
    end

    subgraph "Business Layer"
        F["MethodHandler (e.g., BreakpointHandler::Set)"]
        G["Capability Check (e.g., IsBreakpointModificationAllowed)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E -- "Match Result" --> C
    C -- "Allowed" --> F
    C -- "Denied" --> H["Throw PermissionDeniedException"]
    F --> G
    G -- "Allowed" --> I["Execute SDK Operation"]
    G -- "Denied" --> H
```
Sources: [src/core/MethodDispatcher.cpp:31-54](), [src/core/PermissionChecker.cpp:59-74](), [src/core/PermissionChecker.cpp:123-129](), [src/utils/StringUtils.h:215-241]().

## Wildcard Matching for Methods

The system supports flexible method filtering using wildcard patterns (`*` and `?`). This allows administrators to restrict clients to specific subsets of functionality (e.g., read-only access to symbols and disassembly).

*   **Implementation**: Patterns are stored in a `std::set<std::string>` called `m_allowedMethods` [src/core/PermissionChecker.cpp:19-34]().
*   **Logic**: The `MatchesPattern` function handles the comparison [src/core/PermissionChecker.cpp:123-129]().
    *   If the pattern is exactly `*`, all methods are allowed [src/core/PermissionChecker.cpp:124-126]().
    *   Otherwise, it delegates to `StringUtils::WildcardMatch` [src/core/PermissionChecker.cpp:128-128]().
*   **Performance**: The system first checks for an exact match in the set before iterating through patterns to ensure high-performance dispatching [src/core/PermissionChecker.cpp:62-70]().

Sources: [src/core/PermissionChecker.cpp:59-74](), [src/utils/StringUtils.h:215-241]().

## Fine-Grained Capability Checks

Beyond method names, the system enforces specific permissions for sensitive debugger operations. These are often checked inside the `Handler` layer before invoking the `Business` managers.

| Permission Check | Configuration Key | Usage Context |
| :--- | :--- | :--- |
| `IsMemoryWriteAllowed` | `permissions.allow_memory_write` | Gating `memory.write`, `memory.allocate` |
| `IsRegisterWriteAllowed` | `permissions.allow_register_write` | Gating `register.set` |
| `IsScriptExecutionAllowed` | `permissions.allow_script_execution` | Gating `script.execute` |
| `IsBreakpointModificationAllowed`| `permissions.allow_breakpoint_modification` | Gating `breakpoint.set`, `breakpoint.delete` |

### Implementation Example: Breakpoint Modification
In `BreakpointHandler::Set`, the handler explicitly verifies the capability before proceeding:
```cpp
if (!PermissionChecker::Instance().IsBreakpointModificationAllowed()) {
    throw PermissionDeniedException("Setting breakpoint requires write permission");
}
```
[src/handlers/BreakpointHandler.cpp:28-30]()

## Exception Propagation and Error Handling

Security violations are handled through a specialized exception hierarchy.

1.  **Throwing**: When a check fails, the system throws a `PermissionDeniedException` [src/core/MethodDispatcher.cpp:37-37]().
2.  **Catching**: The `MethodDispatcher::Dispatch` catch block intercepts `MCPException` types [src/core/MethodDispatcher.cpp:46-46]().
3.  **Reporting**: The `ResponseBuilder::CreateErrorResponseFromMCPException` converts the exception into a standard JSON-RPC 2.0 error object [src/core/MethodDispatcher.cpp:48-48]().

**Permission System Entity Mapping**
```mermaid
classDiagram
    class PermissionChecker {
        +Instance() PermissionChecker$
        +Initialize()
        +IsMethodAllowed(method: string) bool
        +IsMemoryWriteAllowed() bool
        +IsBreakpointModificationAllowed() bool
        -m_allowedMethods: set<string>
        -MatchesPattern(pattern: string, method: string) bool
    }

    class MethodDispatcher {
        +Dispatch(request: JSONRPCRequest) JSONRPCResponse
    }

    class ConfigManager {
        +IsMemoryWriteAllowed() bool
        +Get(key: string, default: T) T
    }

    class BreakpointHandler {
        +Set(params: json) json
    }

    MethodDispatcher ..> PermissionChecker : "calls IsMethodAllowed"
    PermissionChecker ..> ConfigManager : "queries settings"
    BreakpointHandler ..> PermissionChecker : "calls IsBreakpointModificationAllowed"
    PermissionChecker ..> StringUtils : "uses WildcardMatch"
```
Sources: [src/core/PermissionChecker.cpp:11-14](), [src/core/MethodDispatcher.cpp:36-37](), [src/handlers/BreakpointHandler.cpp:28-30](), [src/core/ConfigManager.cpp:1-50]().

## Security Configuration

The security model is primarily configured via `config.json`. If the configuration fails to load, `PermissionChecker` falls back to a safe default state defined in `ConfigManager::GetDefaultConfig` to prevent accidental "allow-all" scenarios [src/core/PermissionChecker.cpp:41-56]().

*   **Default Behavior**: By default, `permissions.allow_breakpoint_modification` is `true` [src/core/PermissionChecker.cpp:89-89](), but general write access (`permissions.allow_write`) defaults to `false` [src/core/PermissionChecker.cpp:95-95]().
*   **Compatibility**: The `CanWrite()` method provides backward compatibility, returning `true` if the legacy `allow_write` is enabled OR if any specific write capability is granted [src/core/PermissionChecker.cpp:92-103]().

Sources: [src/core/PermissionChecker.cpp:16-57](), [src/core/PermissionChecker.cpp:92-103]().

---

# Page: Communication Layer

# Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/communication/MCPHttpServer.cpp](src/communication/MCPHttpServer.cpp)
- [src/communication/MCPHttpServer.h](src/communication/MCPHttpServer.h)

</details>



The **Communication Layer** is the external-facing boundary of the x64dbg-mcp plugin. It provides the transport mechanisms necessary for Model Context Protocol (MCP) clients—such as AI agents (Claude Desktop), IDEs, or custom scripts—to interact with the debugger. This layer abstracts the underlying network protocols (HTTP/SSE or TCP) and translates incoming requests into a format understood by the internal [MethodDispatcher and JSON-RPC Pipeline](#2.2.1).

## Architecture Overview

The communication system is designed to support multiple concurrent transport methods. While the **HTTP/SSE** transport is the modern standard for MCP integration, a legacy **TCP** path is maintained for specialized low-level tooling. Both transports converge at the `MethodDispatcher`, ensuring that the business logic remains transport-agnostic.

### Communication Data Flow
The following diagram illustrates how external requests move from the network into the core plugin logic.

**Diagram: Request Transport Pipeline**
```mermaid
graph TD
    subgraph "External Space (MCP Clients)"
        ClientA["Claude Desktop (HTTP/SSE)"]
        ClientB["Python Script (TCP)"]
    end

    subgraph "Communication Layer (Code Entity Space)"
        HTTPServer["MCPHttpServer"]
        TCPServer["TCPServer"]
        ConnMgr["ConnectionManager"]
        
        HTTPServer -->|HandleMCPMethod| Dispatcher
        TCPServer -->|ProcessClientReceive| ConnMgr
        ConnMgr -->|Dispatch| Dispatcher
    end

    subgraph "Core Layer"
        Dispatcher["MethodDispatcher::Dispatch"]
    end

    ClientA -.->|POST /message| HTTPServer
    ClientB -.->|JSON-RPC over TCP| TCPServer
```
Sources: [src/communication/MCPHttpServer.h:23-32](), [src/communication/MCPHttpServer.cpp:74-75]()

## Transport Implementations

The plugin currently supports two primary communication channels:

### 1. HTTP and SSE (Server-Sent Events)
The `MCPHttpServer` is the primary interface for modern MCP clients. It implements a specialized HTTP server using WinSock that supports:
*   **Standard HTTP Endpoints**: Handles `POST /message` for incoming JSON-RPC requests [src/communication/MCPHttpServer.h:29-30]().
*   **SSE (Server-Sent Events)**: Provides a persistent `GET /sse` connection for streaming notifications and responses from the debugger to the client [src/communication/MCPHttpServer.h:29]().
*   **Concurrency**: Uses a task-based threading model (`m_clientTasks`) to handle multiple simultaneous connections without blocking the x64dbg UI thread [src/communication/MCPHttpServer.h:99-101]().

For detailed implementation specifics, see [HTTP and SSE Server (MCPHttpServer)](#3.1).

### 2. TCP and Connection Management
The `TCPServer` and `ConnectionManager` provide a raw socket interface. This path is optimized for performance and low-overhead communication:
*   **Connection Lifecycle**: Manages client lifetimes via `ClientContext` and `ClientId`.
*   **Framing**: Uses `MessageTransport` to handle the framing of JSON-RPC messages over a stream-oriented TCP connection.
*   **Broadcasting**: Supports broadcasting messages to all connected TCP clients simultaneously.

For details on the TCP stack, see [TCP Server and Connection Manager](#3.2).

## Bridging to Core Logic

Regardless of the transport used, all messages are eventually parsed into JSON-RPC 2.0 structures. The communication layer performs the following hand-off:

| Step | Component | Action |
| :--- | :--- | :--- |
| **Parsing** | `JSONRPCParser` | Converts raw buffers into `nlohmann::json` objects. |
| **Routing** | `MCPHttpServer::HandleMCPMethod` | Identifies if the method is a tool call, resource read, or prompt request. |
| **Dispatching** | `MethodDispatcher` | Executes the registered handler associated with the method name. |
| **Response** | `ResponseBuilder` | Wraps the handler output into a valid JSON-RPC response. |

**Diagram: Entity Association Map**
```mermaid
graph LR
    subgraph "Network Entities"
        Socket["SOCKET (WinSock2)"]
        HTTP["HTTP POST/GET"]
        SSE["SSE Stream"]
    end

    subgraph "Communication Classes"
        Server["MCPHttpServer"]
        Loop["ServerLoop()"]
        Handler["HandleHttpRequest()"]
    end

    subgraph "Dispatch Logic"
        Dispatcher["MethodDispatcher"]
        Registry["MCPToolRegistry"]
    end

    Socket --> Server
    Server --> Loop
    Loop --> Handler
    Handler -->|JSON-RPC| Dispatcher
    Dispatcher --> Registry
```
Sources: [src/communication/MCPHttpServer.cpp:58-75](), [src/communication/MCPHttpServer.h:58-74]()

## Security and Limits
To ensure debugger stability, the communication layer enforces several constraints:
*   **Payload Limits**: A maximum request size defined by `kMaxHttpRequestSize` (default 1MB) prevents memory exhaustion attacks [src/communication/MCPHttpServer.cpp:32]().
*   **Thread Safety**: Access to active client sockets and task lists is protected by `std::mutex` (e.g., `m_activeClientSocketsMutex`, `m_sseSendMutex`) [src/communication/MCPHttpServer.h:101-106]().
*   **Address Binding**: Supports binding to specific interfaces (e.g., `127.0.0.1`) to prevent unauthorized remote access [src/communication/MCPHttpServer.cpp:148-152]().

Sources: [src/communication/MCPHttpServer.cpp:31-32](), [src/communication/MCPHttpServer.h:95-110]()

---

# Page: HTTP and SSE Server (MCPHttpServer)

# HTTP and SSE Server (MCPHttpServer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/communication/MCPHttpServer.cpp](src/communication/MCPHttpServer.cpp)
- [src/communication/MCPHttpServer.h](src/communication/MCPHttpServer.h)

</details>



The `MCPHttpServer` class provides a high-level communication layer that implements the Model Context Protocol (MCP) over HTTP, utilizing Server-Sent Events (SSE) for asynchronous notifications. This implementation allows modern MCP clients, such as Claude Desktop or VSCode, to interact with x64dbg through a standard web-based transport.

## Overview and Lifecycle

The server operates as a multi-threaded WinSock-based HTTP server. It manages its own lifecycle through a dedicated background thread and maintains a pool of client tasks.

### WinSock Setup and Start/Stop
The server initialization and teardown follow standard Windows Sockets patterns:

*   **Start**: The `Start` method initializes WinSock, resolves the host address, creates a non-blocking listener socket, and spawns the `ServerLoop` thread [[src/communication/MCPHttpServer.cpp:216-221](), [src/communication/MCPHttpServer.h:38-38]()].
*   **Stop**: The `Stop` method sets the `m_running` flag to false, closes the `m_listenSocket` to break the `accept` block, and joins the server thread. It also cleans up all active client sockets [[src/communication/MCPHttpServer.cpp:223-225](), [src/communication/MCPHttpServer.h:41-41]()].
*   **ServerLoop**: A continuous loop that calls `accept` on the listener socket. For every new connection, it offloads the work to `HandleClient` via a `std::future` stored in `m_clientTasks` [[src/communication/MCPHttpServer.h:59-62]()].

### Socket and Task Management
The server maintains several collections to track state and ensure thread safety:
*   `m_activeClientSockets`: Tracks all currently connected sockets [[src/communication/MCPHttpServer.h:102-103]()].
*   `m_sseClientSockets`: Specifically tracks sockets that have upgraded to an SSE stream [[src/communication/MCPHttpServer.h:104-105]()].
*   `m_clientTasks`: A vector of `std::future<void>` objects representing asynchronous client handling routines. The server periodically calls `CleanupFinishedClientTasks` to prune completed futures [[src/communication/MCPHttpServer.h:93-101]()].

**Sources:** [src/communication/MCPHttpServer.h:32-111](), [src/communication/MCPHttpServer.cpp:216-225]()

---

## Request Handling Pipeline

Incoming data is processed through a multi-stage pipeline that transitions from raw bytes to structured JSON-RPC calls.

### HandleClient and HTTP Routing
The `HandleClient` function manages the initial read of the HTTP request. It enforces a maximum request size defined by `kMaxHttpRequestSize` (1 MB) to prevent memory exhaustion [[src/communication/MCPHttpServer.cpp:32-32](), [src/communication/MCPHttpServer.cpp:88-107]()].

The server routes requests based on the HTTP method and path:

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/` | `GET` | Basic health check / Welcome message |
| `/sse` | `GET` | Upgrades the connection to an SSE stream for server-to-client notifications |
| `/message` | `POST` | Receives JSON-RPC messages from the client |

### JSON-RPC Dispatch Chain
When a POST request hits `/message`, the body is parsed as a JSON-RPC 2.0 request. The server then dispatches the call through `HandleMCPMethod` [[src/communication/MCPHttpServer.h:73-74]()].

**Logic Flow for `/message`:**
1.  **Parse**: `ParseHttpRequest` extracts the method and body [[src/communication/MCPHttpServer.h:83-84]()].
2.  **Validate**: `ParseJsonRpcRequest` ensures the payload is valid JSON-RPC [[src/communication/MCPHttpServer.h:77-78]()].
3.  **Dispatch**: The `MethodDispatcher` singleton is called to execute the actual debugger logic [[src/communication/MCPHttpServer.cpp:11-11]()].
4.  **Respond**: The result is wrapped in an HTTP 200 OK response via `SendHttpResponse` [[src/communication/MCPHttpServer.h:87-88]()].

### Data Flow: Request to Dispatcher
The following diagram illustrates how a network packet is transformed into a method call within the x64dbg-mcp core.

**Title: MCPHttpServer Dispatch Pipeline**
```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as MCPHttpServer::ServerLoop
    participant H as MCPHttpServer::HandleClient
    participant R as MCPHttpServer::HandlePostMessage
    participant D as MethodDispatcher

    C->>S: TCP Connection (SYN)
    S->>H: std::async(HandleClient)
    C->>H: POST /message (JSON-RPC)
    H->>R: HandlePostMessage(body)
    Note over R: Parse JSON-RPC 2.0
    R->>D: MethodDispatcher::Dispatch(method, params)
    D-->>R: JSON Response
    R-->>C: HTTP 200 OK (JSON Body)
```

**Sources:** [src/communication/MCPHttpServer.h:58-91](), [src/communication/MCPHttpServer.cpp:88-146]()

---

## SSE (Server-Sent Events) Implementation

SSE is used to provide a persistent "push" channel from the debugger to the client. This is essential for notifications like breakpoint hits or log messages.

### Connection and Keepalives
When a client requests `GET /sse`, the server sends a `200 OK` with `Content-Type: text/event-stream`. The socket is then added to `m_sseClientSockets` and enters a long-polling state [[src/communication/MCPHttpServer.h:68-68](), [src/communication/MCPHttpServer.h:104-105]()].

To prevent intermediate proxies or firewalls from dropping the connection, the server sends periodic "ping" events (keepalives) through the `SendSSEEvent` mechanism [[src/communication/MCPHttpServer.h:91-91]()].

### BroadcastNotification
The static method `BroadcastNotification` allows other parts of the plugin (e.g., the `BreakpointManager`) to send events to all connected MCP clients without knowing the details of the transport layer [[src/communication/MCPHttpServer.h:48-48]()].

1.  It retrieves the `s_activeInstance` [[src/communication/MCPHttpServer.cpp:214-214]()].
2.  It serializes the notification to JSON-RPC format.
3.  It calls `BroadcastSSEEvent`, which iterates through `m_sseClientSockets` and transmits the data formatted as `data: <json>\n\n` [[src/communication/MCPHttpServer.h:92-92]()].

**Sources:** [src/communication/MCPHttpServer.h:87-92](), [src/communication/MCPHttpServer.cpp:227-242]()

---

## MCP Method Routing

The server handles specific MCP-standard methods by delegating to the internal registries.

### Core MCP Methods
The `HandleMCPMethod` function acts as the internal router for standard MCP lifecycle methods:

| MCP Method | Registry / Action | Description |
| :--- | :--- | :--- |
| `initialize` | Internal | Returns server capabilities and version. |
| `tools/list` | `MCPToolRegistry` | Lists all 69+ available debugger tools. |
| `tools/call` | `CallMCPTool` | Executes a specific tool (e.g., `memory.read`). |
| `resources/list` | `MCPResourceRegistry` | Lists available debugger resources. |
| `resources/read` | `MCPResourceRegistry` | Reads a specific resource URI. |
| `prompts/list` | `MCPPromptRegistry` | Lists available AI prompt templates. |
| `prompts/get` | `MCPPromptRegistry` | Retrieves a specific prompt with arguments. |

### Implementation Mapping
The following diagram bridges the high-level MCP concepts to the specific registry classes and handling functions in the code.

**Title: MCP Concepts to Code Entity Mapping**
```mermaid
graph TD
    subgraph "MCP Protocol Space"
        T[tools/list]
        TC[tools/call]
        R[resources/read]
        P[prompts/get]
    end

    subgraph "Code Entity Space (MCPHttpServer.cpp)"
        HM[HandleMCPMethod]
        CT[CallMCPTool]
    end

    subgraph "Registry Space (Core)"
        TR[MCPToolRegistry]
        RR[MCPResourceRegistry]
        PR[MCPPromptRegistry]
    end

    T --> HM
    TC --> CT
    R --> HM
    P --> HM

    HM --> TR
    HM --> RR
    HM --> PR
    CT --> TR
```

**Sources:** [src/communication/MCPHttpServer.h:73-81](), [src/communication/MCPHttpServer.cpp:11-15]()

---

## Safety and Limits

The server implements several safeguards to ensure stability within the x64dbg process:

1.  **kMaxHttpRequestSize**: Hard limit of 1,048,576 bytes per request to prevent OOM attacks [[src/communication/MCPHttpServer.cpp:32-32]()].
2.  **Non-blocking Listen**: The listener socket is configured to allow the server to shut down gracefully even if no clients are connecting [[src/communication/MCPHttpServer.cpp:217-217]()].
3.  **Thread Safety**: 
    *   `m_sseSendMutex`: Ensures that multiple threads (e.g., a breakpoint hit and a log message) do not mangle the SSE stream [[src/communication/MCPHttpServer.h:106-106]()].
    *   `s_activeInstanceMutex`: Protects the singleton pointer used for broadcasting [[src/communication/MCPHttpServer.h:109-110]()].
4.  **Socket Shutdown**: During `Stop()`, `shutdown(SD_BOTH)` is called on all active sockets before closing to ensure buffers are flushed and the remote end is notified [[src/communication/MCPHttpServer.cpp:223-225]()].

**Sources:** [src/communication/MCPHttpServer.h:95-111](), [src/communication/MCPHttpServer.cpp:31-48]()

---

# Page: TCP Server and Connection Manager

# TCP Server and Connection Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/ThreadManager.h](src/business/ThreadManager.h)
- [src/communication/ConnectionManager.cpp](src/communication/ConnectionManager.cpp)
- [src/communication/ConnectionManager.h](src/communication/ConnectionManager.h)
- [src/communication/TCPServer.cpp](src/communication/TCPServer.cpp)
- [src/communication/TCPServer.h](src/communication/TCPServer.h)
- [src/core/Logger.cpp](src/core/Logger.cpp)
- [src/handlers/DisassemblyHandler.cpp](src/handlers/DisassemblyHandler.cpp)

</details>



The TCP Server and Connection Manager provide a lower-level transport layer for the x64dbg-mcp plugin. While the primary communication method is via HTTP and SSE, the TCP transport serves as a robust alternative for raw socket-based interaction. This subsystem handles the lifecycle of listening sockets, client connection state, and message framing/dispatching using a multi-threaded architecture.

### TCPServer Implementation

The `TCPServer` class encapsulates the WinSock listening logic and the initial acceptance of incoming connections. It manages a dedicated thread for accepting new sockets and spawns individual threads for receiving data from each connected client.

*   **Initialization**: The server initializes WinSock via `InitializeWSA` and sets up a listening socket using `AF_INET`, `SOCK_STREAM`, and `IPPROTO_TCP` [src/communication/TCPServer.cpp:34-38]().
*   **Accept Loop**: The `AcceptThread` method runs a continuous loop calling `accept()`. Upon a successful connection, it checks the `server.max_connections` configuration to enforce limits [src/communication/TCPServer.cpp:161-185]().
*   **Client Threads**: For every accepted client, the server adds the client to the `ConnectionManager` and starts a `ClientReceiveThread` to handle incoming data [src/communication/TCPServer.cpp:188-194]().
*   **Shutdown**: The `Stop()` method closes the listening socket, disconnects all active clients via the `ConnectionManager`, and joins all associated threads [src/communication/TCPServer.cpp:96-132]().

**TCP Server Connection Flow**

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant TS as TCPServer
    participant CM as ConnectionManager
    participant RT as ClientReceiveThread
    
    TS->>TS: "Start(address, port)"
    TS->>OS: "socket() / bind() / listen()"
    TS->>TS: "spawn AcceptThread()"
    
    loop Accept Loop
        OS->>TS: "accept() returns clientSocket"
        TS->>CM: "AddClient(clientSocket, ...)"
        CM-->>TS: "returns ClientId"
        TS->>TS: "spawn ClientReceiveThread(ClientId)"
        TS->>RT: "ProcessClientReceive(ClientId)"
    end
```

Sources: [src/communication/TCPServer.h:15-83](), [src/communication/TCPServer.cpp:24-94](), [src/communication/TCPServer.cpp:154-198]()

---

### Connection Manager and Client Context

The `ConnectionManager` is responsible for maintaining the state of all active TCP clients. It uses a thread-safe mapping of `ClientId` to `ClientContext` objects.

#### ClientContext
The `ClientContext` struct stores the essential state for an individual connection:
*   `id`: A unique `uint64_t` identifier [src/communication/ConnectionManager.h:24]().
*   `socket`: The raw `SOCKET` handle [src/communication/ConnectionManager.h:25]().
*   `receiveBuffer`: A `std::vector<uint8_t>` used to accumulate partial data for message framing [src/communication/ConnectionManager.h:28]().
*   `connected`: An atomic boolean indicating the connection health [src/communication/ConnectionManager.h:29]().

#### Key Operations
| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `AddClient` | Registers a new socket. | Generates a new `ClientId` and wraps the socket in a `ClientContext` [src/communication/ConnectionManager.cpp:23-35](). |
| `RemoveClient` | Closes a socket and cleans up. | Removes the client from the map and calls `closesocket()` [src/communication/ConnectionManager.cpp:37-55](). |
| `SendMessage` | Sends data to a specific client. | Encodes the string via `MessageTransport` and handles partial sends in a loop [src/communication/ConnectionManager.cpp:57-98](). |
| `BroadcastMessage` | Sends data to all clients. | Iterates through all IDs in the client map and calls `SendMessage` [src/communication/ConnectionManager.cpp:100-107](). |
| `ProcessClientReceive` | Reads data from the socket. | Calls `recv()`, appends to the buffer, and attempts to decode messages [src/communication/ConnectionManager.cpp:109-170](). |

**Thread Safety and Code Entities**

```mermaid
graph TD
    subgraph "ConnectionManager Class"
        CM["ConnectionManager"] --> MUTEX["m_mutex (std::mutex)"]
        CM --> MAP["m_clients (std::unordered_map)"]
        CM --> CB_MSG["m_messageCallback"]
        CM --> CB_CONN["m_connectionCallback"]
    end

    MAP --> CC1["ClientContext (ID: 1)"]
    MAP --> CC2["ClientContext (ID: 2)"]
    
    CC1 --> SOCK1["SOCKET handle"]
    CC1 --> BUF1["receiveBuffer (std::vector)"]
    
    style MUTEX stroke-dasharray: 5 5
```

Sources: [src/communication/ConnectionManager.h:18-124](), [src/communication/ConnectionManager.cpp:23-55](), [src/communication/ConnectionManager.cpp:172-204]()

---

### Message Transport and Framing

Because TCP is a stream-oriented protocol, the system uses a framing mechanism (implemented in `MessageTransport`) to delimit individual JSON-RPC messages.

*   **Encoding**: When `SendMessage` is called, the raw string is passed to `MessageTransport::Encode()`. This adds the necessary headers (typically a length prefix) to the message [src/communication/ConnectionManager.cpp:65]().
*   **Decoding**: In `ProcessClientReceive`, data is read into the `receiveBuffer`. `MessageTransport::Decode()` is then called repeatedly to extract complete messages from the stream [src/communication/ConnectionManager.cpp:129-143]().
*   **Callback Dispatch**: Once a full message is decoded, the `m_messageCallback` (if set) is invoked. This callback usually links the transport layer back to the `MethodDispatcher` [src/communication/ConnectionManager.cpp:155-161]().

**Data Flow: Socket to Dispatcher**

1.  `TCPServer::ClientReceiveThread` calls `ConnectionManager::ProcessClientReceive`.
2.  `recv()` populates `ClientContext::receiveBuffer`.
3.  `MessageTransport::Decode` identifies a complete frame.
4.  `ConnectionManager` invokes the `MessageCallback`.
5.  The callback (configured in `TCPServer::SetMessageHandler`) forwards the JSON string to the `MethodDispatcher`.

Sources: [src/communication/ConnectionManager.cpp:109-170](), [src/communication/TCPServer.cpp:200-210](), [src/communication/TCPServer.cpp:134-136]()

---

### Thread Safety and Concurrency

The TCP transport layer is designed for multi-threaded operation within the x64dbg environment:
1.  **Client Map Protection**: Access to `m_clients` in `ConnectionManager` is guarded by `m_mutex` [src/communication/ConnectionManager.cpp:26](), [src/communication/ConnectionManager.cpp:41]().
2.  **WSA Lifecycle**: WinSock initialization and cleanup are protected by a static `s_wsaMutex` to prevent race conditions during plugin loading/unloading [src/communication/TCPServer.cpp:213-231]().
3.  **Thread Tracking**: The `TCPServer` maintains a list of active threads in `m_clientThreads`, which is protected by `m_clientThreadsMutex` to ensure safe cleanup during server shutdown [src/communication/TCPServer.cpp:122-129]().

Sources: [src/communication/ConnectionManager.cpp:25-30](), [src/communication/TCPServer.cpp:9-10](), [src/communication/TCPServer.cpp:192-194]()

---

# Page: Business Logic Layer

# Business Logic Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/business/DebugController.cpp](src/business/DebugController.cpp)
- [src/core/X64DBGBridge.h](src/core/X64DBGBridge.h)

</details>



The **Business Logic Layer** serves as the core engine of the x64dbg-mcp plugin. It consists of a suite of singleton manager classes located in the `src/business/` directory. These managers abstract the low-level x64dbg SDK calls into high-level, thread-safe operations that are consumed by the [Handler Layer](#5).

By encapsulating the debugger's state and operations, this layer ensures that complex tasks—such as PE unpacking, multi-step execution, or memory searching—are decoupled from the communication and JSON-RPC parsing logic.

### Architectural Role

The Business Logic Layer sits between the raw x64dbg SDK and the MCP Handlers. It utilizes `X64DBGBridge.h` to maintain compatibility across x64 and x86 architectures while providing a consistent API to the rest of the system.

```mermaid
graph TD
    subgraph "Handler Layer"
        H["Handlers (e.g., DebugHandler)"]
    end

    subgraph "Business Logic Layer (Singletons)"
        DC["DebugController"]
        MM["MemoryManager"]
        BM["BreakpointManager"]
        DM["DumpManager"]
        TR["ThreadManager"]
        SR["SymbolResolver"]
    end

    subgraph "SDK Abstraction"
        Bridge["X64DBGBridge.h"]
        SDK["x64dbg SDK (DbgCmdExec, etc.)"]
    end

    H --> DC
    H --> MM
    H --> BM
    H --> DM
    
    DC --> Bridge
    MM --> Bridge
    BM --> Bridge
    DM --> Bridge
    Bridge --> SDK
```
Sources: [src/business/DebugController.cpp:1-23](), [src/core/X64DBGBridge.h:1-20]()

### Key Manager Components

| Manager | Responsibility | Primary SDK Interactions |
| :--- | :--- | :--- |
| `DebugController` | Execution flow (Run, Step, Pause) | `DbgCmdExec`, `DbgIsDebugging`, `DbgIsPaused` |
| `MemoryManager` | Read/Write/Search/Alloc operations | `DbgMemRead`, `DbgMemWrite`, `VirtualAllocEx` |
| `BreakpointManager` | Software, Hardware, and Memory BPs | `DbgSetBreakpoint`, `DbgSetHardwareBreakpoint` |
| `RegisterManager` | CPU state management (GPR/SSE/AVX) | `DbgGetRegDump`, `DbgSetRegister` |
| `DumpManager` | PE Reconstruction and Unpacking | `Scylla`, `DbgMemRead`, `PE File I/O` |
| `SymbolResolver` | Name-to-Address and Module info | `DbgGetSymbolAt`, `DbgGetAddrFromName` |

### Execution Control Flow

The `DebugController` is the primary interface for controlling the target process. It wraps standard commands like `run`, `sti` (Step Into), and `sto` (Step Over) while adding robust error handling and timeout-based synchronization.

```mermaid
sequenceDiagram
    participant H as DebugHandler
    participant DC as DebugController
    participant SDK as x64dbg Engine

    H->>DC: StepInto()
    DC->>SDK: DbgCmdExec("sti")
    loop WaitForPause
        DC->>SDK: DbgIsPaused()
    end
    Note over DC: sleep_for(20ms) for<br/>Register Sync
    DC->>SDK: DbgValFromString("cip")
    SDK-->>DC: Current IP
    DC-->>H: uint64_t Address
```
Sources: [src/business/DebugController.cpp:81-100](), [src/business/DebugController.cpp:183-193]()

### Detailed Subsystems

#### [Debug Control and Execution](#4.1)
The `DebugController` manages the debugger lifecycle. It provides the `GetState()` method to distinguish between `Stopped`, `Running`, and `Paused` states [src/business/DebugController.cpp:13-23](). It also implements `WaitForPause` [src/business/DebugController.cpp:195-213]() to ensure synchronous-like behavior for LLM tools that expect the debugger to be ready before returning a result.

#### [Memory, Register, and Stack Managers](#4.2)
These managers handle data retrieval and modification. The `MemoryManager` supports various encodings (Hex, Base64) for transferring binary data over JSON-RPC. The `RegisterManager` provides access to over 50 registers across different architectures.

#### [Breakpoint Manager](#4.3)
`BreakpointManager` provides a unified interface for managing `BRIDGEBP` structures [src/core/X64DBGBridge.h:214-224](). It handles software INT3 breakpoints, hardware DRx registers, and memory page protection breakpoints.

#### [Disassembly Engine and Symbol Resolver](#4.4)
The `DisassemblyEngine` uses `DbgDisasmFastAt` to populate `BASIC_INSTRUCTION_INFO` [src/core/X64DBGBridge.h:136-149](), providing mnemonics and control flow metadata (isBranch, isCall). The `SymbolResolver` maps these addresses back to human-readable labels and module exports.

#### [Thread Manager](#4.5)
The `ThreadManager` facilitates multi-threaded debugging by allowing clients to enumerate active threads and switch the execution context (active thread) before performing register or stack operations.

#### [Dump Manager and PE Unpacking](#4.6)
The most complex business logic component, `DumpManager`, handles automated unpacking. It implements heuristics for OEP (Original Entry Point) detection and orchestrates the reconstruction of PE headers and import tables (via Scylla integration) after a process has been dumped from memory.

---
Sources: [src/business/DebugController.cpp:1-216](), [src/core/X64DBGBridge.h:1-234]()

---

# Page: Debug Control and Execution

# Debug Control and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/business/DebugController.cpp](src/business/DebugController.cpp)
- [src/core/X64DBGBridge.h](src/core/X64DBGBridge.h)

</details>



The **Debug Control and Execution** subsystem provides the primary interface for managing the target process's lifecycle and execution flow within x64dbg. It encapsulates low-level debugger commands into a high-level API, handling state transitions, execution stepping, and synchronization between the MCP server and the x64dbg engine.

## DebugController Singleton

The `DebugController` class acts as the central manager for execution control. It translates abstract requests (like "Step Over") into specific x64dbg command strings and manages the necessary waiting periods to ensure the debugger has reached a stable state before returning a result to the caller.

### Execution Flow and Command Wrapping

The controller primarily interacts with the debugger via `DbgCmdExec`, a core x64dbg SDK function [src/business/DebugController.cpp:183-193](). Most operations follow a pattern of validating the current state, issuing a command, and optionally waiting for the debugger to enter a "Paused" state.

| Method | x64dbg Command | Description |
| :--- | :--- | :--- |
| `Run()` | `run` | Resumes execution of the target [src/business/DebugController.cpp:35-42](). |
| `Stop()` | `stop` | Terminates the current debugging session [src/business/DebugController.cpp:165-173](). |
| `Restart()` | `restart` | Restarts the target process [src/business/DebugController.cpp:156-163](). |
| `StepInto()` | `sti` | Steps into the next instruction [src/business/DebugController.cpp:81-100](). |
| `StepOver()` | `sto` | Steps over the next instruction [src/business/DebugController.cpp:102-121](). |
| `StepOut()` | `rtr` | Executes until the current function returns [src/business/DebugController.cpp:123-142](). |
| `RunToAddress()` | `rtu <addr>` | Executes until the specified address is reached [src/business/DebugController.cpp:144-154](). |

### State Management

`DebugController` provides real-time state detection by wrapping `DbgIsDebugging()` and `DbgIsRunning()` [src/business/DebugController.cpp:13-23]().

**Debug States:**
1.  **Stopped**: No process is currently being debugged (`!DbgIsDebugging()`).
2.  **Running**: Target is executing (`DbgIsDebugging() && DbgIsRunning()`).
3.  **Paused**: Target is hit by a breakpoint or exception (`DbgIsDebugging() && !DbgIsRunning()`).

**Sources:** [src/business/DebugController.cpp:8-23](), [src/business/DebugController.cpp:175-181]()

---

## Debugger Synchronization (WaitForPause)

Because x64dbg commands are often asynchronous, the `DebugController` implements a blocking `WaitForPause` mechanism. This is critical for MCP tools that expect a result (like the new Instruction Pointer) only after the execution step has completed.

### Pause Logic Implementation

The `Pause()` method employs a multi-stage approach to interrupt execution:
1.  **Async Break**: It first attempts to use the Windows API `DebugBreakProcess` on the target process handle [src/business/DebugController.cpp:56-67](). This is more reliable for interrupting tight loops than command-only pauses.
2.  **Command Fallback**: If `DebugBreakProcess` fails or is unavailable, it issues the `pause` command [src/business/DebugController.cpp:69-72]().
3.  **Spin Wait**: It then enters `WaitForPause`, which polls `IsPaused()` every 10ms until a timeout (default 5000ms) is reached [src/business/DebugController.cpp:195-213]().

### Instruction Pointer Retrieval
After a successful pause or step, the controller retrieves the current instruction pointer using `DbgValFromString("cip")`, which automatically resolves to `EIP` on x86 or `RIP` on x64 [src/business/DebugController.cpp:25-33]().

**Sources:** [src/business/DebugController.cpp:44-79](), [src/business/DebugController.cpp:195-213]()

---

## X64DBGBridge SDK Abstraction

To support cross-architecture builds (x86/x64) and to allow the project to compile even when the full x64dbg SDK is not present (e.g., during CI or static analysis), the project uses `X64DBGBridge.h`.

### Compile-Time Guards
The bridge uses `XDBG_SDK_AVAILABLE` to toggle between real SDK headers and mock implementations [src/core/X64DBGBridge.h:12-26]().

*   **x64 vs x86**: The `duint` type (the standard x64dbg unsigned integer) is dynamically defined based on `XDBG_ARCH_X64` [src/core/X64DBGBridge.h:32-36]().
*   **Mocking**: If the SDK is missing, the bridge defines inline stubs for critical functions like `DbgIsDebugging()`, `DbgCmdExec()`, and `DbgMemRead()`, returning default failure values [src/core/X64DBGBridge.h:99-109]().

### Bridge Architecture
The following diagram illustrates how `DebugController` sits between the MCP handlers and the actual x64dbg SDK.

**Diagram: Execution Control Abstraction**
```mermaid
graph TD
    subgraph "Handler Layer"
        "DebugHandler"["DebugHandler"]
    end

    subgraph "Business Layer"
        "DebugController"["DebugController::Instance()"]
    end

    subgraph "Abstraction Layer (X64DBGBridge.h)"
        "XDBG_SDK_AVAILABLE"{"XDBG_SDK_AVAILABLE?"}
        "RealSDK"["_plugins.h / _dbgfunctions.h"]
        "MockSDK"["Inline Stub Functions"]
    end

    subgraph "x64dbg Engine"
        "DbgCmdExec"["DbgCmdExec()"]
        "DbgIsDebugging"["DbgIsDebugging()"]
    end

    "DebugHandler" -->|"calls"| "DebugController"
    "DebugController" -->|"uses"| "XDBG_SDK_AVAILABLE"
    "XDBG_SDK_AVAILABLE" -- "Yes" --> "RealSDK"
    "XDBG_SDK_AVAILABLE" -- "No" --> "MockSDK"
    "RealSDK" --> "DbgCmdExec"
    "RealSDK" --> "DbgIsDebugging"
```
**Sources:** [src/core/X64DBGBridge.h:1-112](), [src/business/DebugController.cpp:1-4]()

---

## Data Flow: Stepping Operation

This diagram maps the sequence of events when an MCP client requests a `step_into` operation.

**Diagram: StepInto Data Flow**
```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Handler as DebugHandler
    participant Controller as DebugController
    participant SDK as x64dbg SDK

    Client->>Handler: tools/call (debug.step_into)
    Handler->>Controller: StepInto()
    Note over Controller: Check if IsPaused()
    Controller->>SDK: DbgCmdExec("sti")
    loop WaitForPause
        Controller->>SDK: DbgIsPaused()
    end
    Note over Controller: sleep_for(20ms) for UI sync
    Controller->>SDK: DbgValFromString("cip")
    SDK-->>Controller: 0x7FF71234
    Controller-->>Handler: 0x7FF71234
    Handler-->>Client: JSON Response (new_ip: 0x7FF71234)
```

### Key Implementation Details
*   **Synchronization Delay**: A small sleep (`20ms`) is included after execution commands to allow the x64dbg GUI and internal register caches to synchronize [src/business/DebugController.cpp:97]().
*   **Error Handling**: If a command fails or a timeout occurs during `WaitForPause`, the controller throws specialized exceptions such as `DebuggerNotPausedException` or `OperationTimeoutException` [src/business/DebugController.cpp:83, 93]().

**Sources:** [src/business/DebugController.cpp:81-100](), [src/business/DebugController.cpp:195-213](), [src/core/Exceptions.h:1-20]()

---

# Page: Memory, Register, and Stack Managers

# Memory, Register, and Stack Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/MemoryManager.cpp](src/business/MemoryManager.cpp)
- [src/business/RegisterManager.cpp](src/business/RegisterManager.cpp)
- [src/business/StackManager.cpp](src/business/StackManager.cpp)
- [src/core/MCPPromptRegistry.cpp](src/core/MCPPromptRegistry.cpp)
- [src/core/MCPResourceRegistry.cpp](src/core/MCPResourceRegistry.cpp)
- [src/handlers/MemoryHandler.cpp](src/handlers/MemoryHandler.cpp)
- [src/handlers/ScriptHandler.cpp](src/handlers/ScriptHandler.cpp)
- [src/handlers/ScriptHandler.h](src/handlers/ScriptHandler.h)
- [src/ui/ConfigEditor.rc](src/ui/ConfigEditor.rc)

</details>



This section covers the core business logic managers responsible for interacting with the debugged process's volatile state. These managers wrap the x64dbg SDK to provide high-level operations for memory manipulation, register state management, and call stack analysis.

## MemoryManager

The `MemoryManager` is a singleton class that provides a robust interface for reading, writing, searching, and managing memory regions within the debugged process. It abstracts the underlying x64dbg memory APIs and handles edge cases like cross-page boundary reads.

### Key Capabilities
*   **Memory I/O**: Implements `Read` and `Write` operations using `DbgMemRead` and `DbgMemWrite` [src/business/MemoryManager.cpp:39-101]().
*   **Chunked Reading**: If a full memory read fails, the manager attempts a chunked read (4KB blocks) to retrieve as much valid data as possible [src/business/MemoryManager.cpp:47-66]().
*   **Pattern Searching**: Supports hex pattern searching with wildcards (e.g., `48 83 EC ?? 48`) across committed memory regions [src/business/MemoryManager.cpp:110-150]().
*   **Region Management**: Provides `Allocate` and `Free` functionality wrapping `VirtualAllocEx` and `VirtualFreeEx` via the x64dbg bridge [src/handlers/MemoryHandler.cpp:214-230]().
*   **Memory Map**: Enumerates all memory regions, including base addresses, sizes, and protection constants (e.g., `PAGE_READWRITE`) [src/business/MemoryManager.cpp:159-172]().

### Data Encoding and Parsing
The `MemoryHandler` acts as the translation layer between JSON-RPC requests and the `MemoryManager`. It utilizes `StringUtils::ParseAddress` to convert hexadecimal or decimal strings into `uint64_t` addresses [src/handlers/MemoryHandler.cpp:39-40](). Data is exchanged in three formats:
1.  **Hex**: Standard hexadecimal string representation.
2.  **Base64**: Efficient binary encoding for large transfers.
3.  **ASCII**: Raw string data for text-based memory operations.

### Memory Operations Flow
The following diagram illustrates the flow of a memory read request from the MCP client to the x64dbg engine.

**Title: Memory Read Request Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM / MCP Client"] -- "memory.read(address, size)" --> B["JSON-RPC Request"]
    end

    subgraph "Code Entity Space"
        B --> C["MemoryHandler::Read"]
        C --> D["StringUtils::ParseAddress"]
        C --> E["MemoryManager::Read"]
        E --> F["DbgMemRead (x64dbg SDK)"]
        F -- "Raw Bytes" --> E
        E -- "std::vector<uint8_t>" --> C
        C --> G["MemoryHandler::EncodeData"]
        G -- "Hex/Base64 String" --> H["JSON-RPC Response"]
    end
```
Sources: [src/handlers/MemoryHandler.cpp:25-53](), [src/business/MemoryManager.cpp:16-42](), [src/utils/StringUtils.h:1-20]()

---

## RegisterManager

The `RegisterManager` handles access to CPU state. It supports over 50 registers across x86 and x64 architectures, including General Purpose Registers (GPRs), segment registers, and instruction pointers.

### Register Mapping and Architecture
The manager maintains a size map initialized based on the target architecture [src/business/RegisterManager.cpp:19-73]().
*   **x64 Specific**: `rax` through `r15`, `rip`, `rsp`, `rbp`, etc. (8 bytes) [src/business/RegisterManager.cpp:22-46]().
*   **x86/Universal**: `eax`, `ebx`, `ecx`, `edx`, `esi`, `edi`, `ebp`, `esp`, `eip` (4 bytes) and segment registers like `cs`, `ds`, `fs` (2 bytes) [src/business/RegisterManager.cpp:49-72]().
*   **Aliases**: Supports `cip` (Current Instruction Pointer) and `csp` (Current Stack Pointer) which map to the appropriate architecture-specific register [src/business/RegisterManager.cpp:44-45]().

### Register Access
*   **Get/Set**: Uses `DbgValFromString` and `DbgValToString` to interact with the debugger's register values [src/business/RegisterManager.cpp:87-105]().
*   **Batch Retrieval**: `ListAllRegisters` utilizes the `REGDUMP` structure via `DbgGetRegDumpEx` to capture the entire CPU context in a single call [src/business/RegisterManager.cpp:136-172]().

**Title: Register Management Mapping**
```mermaid
graph LR
    subgraph "Register Categories"
        GPR["General Purpose (RAX, EAX, etc.)"]
        SEG["Segments (CS, DS, FS, etc.)"]
        FLG["Flags (RFLAGS, EFLAGS)"]
    end

    subgraph "RegisterManager Entities"
        RM["RegisterManager::Instance"]
        MAP["m_registerSizes Map"]
        VAL["DbgValFromString / DbgValToString"]
        DUMP["DbgGetRegDumpEx"]
    end

    GPR --> RM
    SEG --> RM
    FLG --> RM
    RM --> MAP
    RM --> VAL
    RM --> DUMP
```
Sources: [src/business/RegisterManager.cpp:10-172](), [src/business/RegisterManager.h:1-30]()

---

## StackManager

The `StackManager` provides tools for analyzing the call stack of the debugged process. It is essential for understanding execution flow and identifying the source of crashes.

### Stack Trace Capture
The manager implements a manual stack walking algorithm (`GetStackTraceManual`) to ensure compatibility even when high-level SDK functions are unavailable [src/business/StackManager.cpp:58-155]().
1.  **Context Retrieval**: Obtains current `RSP`/`ESP`, `RBP`/`EBP`, and `RIP`/`EIP` from `RegisterManager` [src/business/StackManager.cpp:65-75]().
2.  **Frame Traversal**: Iteratively reads the saved Base Pointer and Return Address from the stack memory using `Script::Memory::Read` [src/business/StackManager.cpp:107-116]().
3.  **Symbol Resolution**: For every frame, it attempts to resolve the return address to a human-readable symbol (e.g., `ntdll.dll!LdrLoadDll + 0x40`) using `SymbolResolver` [src/business/StackManager.cpp:226-235]().
4.  **Validation**: Performs sanity checks to ensure the pointers reside within the thread's stack boundaries and the return addresses are valid executable memory [src/business/StackManager.cpp:119-128]().

### Implementation Details
*   **IsAddressOnStack**: Heuristically determines if an address is within the stack range by comparing it against the current stack pointer and a typical 1MB stack size [src/business/StackManager.cpp:205-224]().
*   **ReadStackFrame**: Allows reading raw data from a specific stack frame, useful for inspecting local variables or function arguments [src/business/StackManager.cpp:157-179]().

### Sources
*   **MemoryManager**: [src/business/MemoryManager.cpp:1-150](), [src/handlers/MemoryHandler.cpp:13-91]()
*   **RegisterManager**: [src/business/RegisterManager.cpp:1-172]()
*   **StackManager**: [src/business/StackManager.cpp:1-235]()
*   **Utilities**: [src/utils/StringUtils.h:1-20]()

---

# Page: Breakpoint Manager

# Breakpoint Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/BreakpointManager.cpp](src/business/BreakpointManager.cpp)
- [src/core/PermissionChecker.cpp](src/core/PermissionChecker.cpp)
- [src/core/ServerManager.cpp](src/core/ServerManager.cpp)
- [src/core/ServerManager.h](src/core/ServerManager.h)
- [src/handlers/BreakpointHandler.cpp](src/handlers/BreakpointHandler.cpp)

</details>



The Breakpoint Manager is a core business logic component of the x64dbg-mcp plugin that provides a unified interface for managing software, hardware, and memory breakpoints. It abstracts the underlying x64dbg SDK calls into a high-level API that supports conditional logic, hit counting, and logging.

## Architecture and Data Flow

The Breakpoint Manager operates as a singleton within the business logic layer, bridging incoming JSON-RPC requests from the `BreakpointHandler` to the low-level `Script::Debug` and `Dbg` functions provided by the x64dbg SDK.

### Breakpoint Request Pipeline

The following diagram illustrates how a breakpoint request flows from the MCP client through the system:

**Breakpoint Set Flow**
```mermaid
graph TD
    Client["MCP Client"] -- "JSON-RPC (breakpoint.set)" --> HttpServer["MCPHttpServer"]
    HttpServer -- "Dispatch" --> Dispatcher["MethodDispatcher"]
    Dispatcher -- "Check Permission" --> Perms["PermissionChecker"]
    Perms -- "IsBreakpointModificationAllowed" --> Dispatcher
    Dispatcher -- "Call" --> Handler["BreakpointHandler::Set"]
    Handler -- "Parse Params" --> Utils["StringUtils::ParseAddress"]
    Handler -- "Delegate" --> Manager["BreakpointManager::Instance()"]
    Manager -- "Check Debug State" --> DebugCtrl["DebugController::IsDebugging"]
    Manager -- "SDK Call" --> SDK["Script::Debug::SetBreakpoint"]
    SDK -- "Modify Debuggee" --> Engine["x64dbg Engine"]
```
Sources: [src/handlers/BreakpointHandler.cpp:26-83](), [src/business/BreakpointManager.cpp:19-38](), [src/core/PermissionChecker.cpp:88-90]()

## Core Data Structures

The manager utilizes specific enums and structures to define breakpoint characteristics across different architectures (x86/x64).

### BreakpointType Enum
Defines the fundamental nature of the breakpoint:
* `Software`: Standard INT3 (0xCC) instruction replacement.
* `Hardware`: CPU debug register based (DR0-DR3).
* `Memory`: Page protection based (simulated via hardware breakpoints in the current implementation).

### Hardware Conditions and Sizes
Hardware breakpoints require specific conditions and sizes defined in the following enums:

| Condition | Description | SDK Mapping |
| :--- | :--- | :--- |
| `Execute` | Break on instruction execution | `Script::Debug::HardwareExecute` |
| `Write` | Break on memory write | `Script::Debug::HardwareWrite` |
| `ReadWrite` | Break on memory read or write | `Script::Debug::HardwareAccess` |

| Size | Description |
| :--- | :--- |
| `Byte1` | 1-byte monitor |
| `Byte2` | 2-byte monitor |
| `Byte4` | 4-byte monitor |
| `Byte8` | 8-byte monitor (x64 only) |

Sources: [src/handlers/BreakpointHandler.cpp:52-72](), [src/business/BreakpointManager.cpp:55-67]()

## Functional Implementation

### Software Breakpoints (INT3)
Software breakpoints are managed via `BreakpointManager::SetSoftwareBreakpoint`. The implementation verifies the debugger is active before calling `Script::Debug::SetBreakpoint(address)` [src/business/BreakpointManager.cpp:19-38]().

### Hardware Breakpoints (DR0-DR3)
Hardware breakpoints are set using `BreakpointManager::SetHardwareBreakpoint`. This function maps MCP-specific `HardwareBreakpointCondition` enums to x64dbg SDK types and utilizes `Script::Debug::SetHardwareBreakpoint(address, hwType)` [src/business/BreakpointManager.cpp:40-80]().

### Memory Breakpoints
Currently, memory breakpoints are implemented as a specialized case of hardware write breakpoints. `SetMemoryBreakpoint` delegates to the hardware breakpoint logic with the `HardwareWrite` condition [src/business/BreakpointManager.cpp:82-102]().

### Breakpoint Modification and State
The manager provides several utility functions for lifecycle management:
* **Delete**: `DeleteBreakpoint` supports filtering by type or deleting all breakpoints at a specific address. It checks for existence using `DbgGetBpxTypeAt` before attempting removal [src/business/BreakpointManager.cpp:104-183]().
* **Enable/Disable**: Toggles the active state of a breakpoint. `EnableBreakpoint` currently re-sets the breakpoint as a workaround for SDK limitations [src/business/BreakpointManager.cpp:185-210]().
* **Conditionals**: `SetCondition` allows attaching x64dbg expressions to breakpoints. These expressions are evaluated by the debugger engine when the breakpoint is hit [src/handlers/BreakpointHandler.cpp:21]().

## Security and Permissions

Breakpoint operations are gated by the `PermissionChecker`. Specifically, the method `IsBreakpointModificationAllowed()` checks the configuration key `permissions.allow_breakpoint_modification` (defaulting to `true`) [src/core/PermissionChecker.cpp:88-90]().

If a client attempts to set or delete a breakpoint without this permission, the `BreakpointHandler` throws a `PermissionDeniedException` [src/handlers/BreakpointHandler.cpp:28-30]().

## Class and Function Mapping

The following diagram bridges the high-level MCP commands to the specific C++ entities within the codebase.

**Code Entity Map**
```mermaid
classDiagram
    class BreakpointHandler {
        +RegisterMethods()
        +Set(params)
        +Delete(params)
        +List(params)
    }
    class BreakpointManager {
        <<Singleton>>
        +SetSoftwareBreakpoint(addr, name)
        +SetHardwareBreakpoint(addr, cond, size, name)
        +DeleteBreakpoint(addr, type)
        +SetCondition(addr, expr)
    }
    class Script_Debug {
        <<SDK>>
        +SetBreakpoint(addr)
        +SetHardwareBreakpoint(addr, type)
        +DeleteBreakpoint(addr)
    }
    
    BreakpointHandler ..> BreakpointManager : "Delegates to"
    BreakpointManager ..> Script_Debug : "Wraps"
    BreakpointManager ..> DebugController : "Checks State"
```
Sources: [src/handlers/BreakpointHandler.cpp:10-24](), [src/business/BreakpointManager.cpp:14-17](), [src/business/BreakpointManager.cpp:27](), [src/business/BreakpointManager.cpp:69]()

## Summary of Exposed Methods

The `BreakpointHandler` registers the following methods with the `MethodDispatcher`:

| MCP Method | Handler Function | Purpose |
| :--- | :--- | :--- |
| `breakpoint.set` | `Set` | Creates a new SW, HW, or Memory breakpoint. |
| `breakpoint.delete` | `Delete` | Removes a breakpoint at a specific address. |
| `breakpoint.enable` | `Enable` | Enables an existing breakpoint. |
| `breakpoint.disable` | `Disable` | Disables an existing breakpoint. |
| `breakpoint.list` | `List` | Returns a list of all current breakpoints. |
| `breakpoint.set_condition` | `SetCondition` | Attaches a conditional expression to a breakpoint. |
| `breakpoint.set_log` | `SetLog` | Configures a log message to trigger on hit. |

Sources: [src/handlers/BreakpointHandler.cpp:13-23]()

---

# Page: Disassembly Engine and Symbol Resolver

# Disassembly Engine and Symbol Resolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/SymbolResolver.cpp](src/business/SymbolResolver.cpp)
- [src/communication/ConnectionManager.cpp](src/communication/ConnectionManager.cpp)
- [src/handlers/DisassemblyHandler.cpp](src/handlers/DisassemblyHandler.cpp)

</details>



The Disassembly Engine and Symbol Resolver provide the core analytical capabilities for inspecting code and metadata within the debugged process. These components wrap the x64dbg SDK to provide structured access to machine instructions, function boundaries, and symbolic information (labels, comments, and module exports/imports).

## Disassembly Engine

The `DisassemblyEngine` is a singleton class responsible for converting raw machine code into human-readable instructions and structural metadata. It heavily utilizes the x64dbg `DbgDisasmFastAt` and `DbgGetCommentAt` APIs to provide a rich view of the code.

### Instruction Representation

Every disassembled instruction is returned as an `InstructionInfo` struct, which contains both the textual representation and semantic flags.

| Field | Type | Description |
| :--- | :--- | :--- |
| `address` | `uint64_t` | The virtual address of the instruction. |
| `bytes` | `std::vector<uint8_t>` | The raw opcode bytes. |
| `mnemonic` | `std::string` | The instruction mnemonic (e.g., `mov`, `jmp`). |
| `operands` | `std::string` | The instruction operands. |
| `full` | `std::string` | The complete instruction string. |
| `size` | `uint32_t` | Length of the instruction in bytes. |
| `isBranch` | `bool` | True if the instruction is a conditional or unconditional jump. |
| `isCall` | `bool` | True if the instruction is a `CALL`. |
| `isRet` | `bool` | True if the instruction is a `RET`. |
| `branchTarget` | `optional<uint64_t>` | The destination address for branches/calls if resolvable. |

Sources: [src/business/DisassemblyEngine.h:15-32]()

### Key Methods

*   **`DisassembleAt(uint64_t address)`**: Disassembles a single instruction at the specified address. It populates branch flags and attempts to resolve branch targets using `DbgGetBranchTarget` [src/business/DisassemblyEngine.cpp:30-75]().
*   **`DisassembleRange(uint64_t address, size_t count)`**: Iteratively calls `DisassembleAt` to provide a sequence of instructions starting from a base address [src/business/DisassemblyEngine.cpp:77-90]().
*   **`DisassembleFunction(uint64_t address)`**: Attempts to disassemble an entire function. It uses `Script::Function::Get` to find the function's start and end boundaries, then disassembles the resulting range [src/business/DisassemblyEngine.cpp:92-120]().

### Data Flow: Disassembly Request

This diagram shows how a `disassembly.at` request flows from the handler through the business logic to the x64dbg SDK.

**Disassembly Request Flow**
```mermaid
sequenceDiagram
    participant H as DisassemblyHandler
    participant E as DisassemblyEngine
    participant SDK as x64dbg SDK
    
    H->>E: DisassembleAt(address)
    E->>SDK: DbgDisasmFastAt(address, BASIC_INSTRUCTION_INFO*)
    SDK-->>E: Instruction Text & Size
    E->>SDK: DbgGetCommentAt(address)
    SDK-->>E: Comment String
    E->>E: Populate InstructionInfo
    E-->>H: InstructionInfo Struct
    H->>H: InstructionToJson()
```
Sources: [src/handlers/DisassemblyHandler.cpp:21-50](), [src/business/DisassemblyEngine.cpp:30-75]()

## Symbol Resolver

The `SymbolResolver` manages the mapping between virtual addresses and human-readable names. It handles modules, exports, imports, labels, and comments.

### Symbol and Module Metadata

The resolver uses the `SymbolType` enum and `ModuleInfo` struct to categorize process metadata:
*   **`SymbolType`**: `Function`, `Import`, `Export`, `Label` [src/business/SymbolResolver.h:15-21]().
*   **`ModuleInfo`**: Contains `name`, `path`, `base`, `size`, and `entry` point [src/business/SymbolResolver.h:35-42]().

### Core Capabilities

1.  **Name Resolution**: `GetAddressFromSymbol` uses `DbgEval` to convert a string (like `ntdll.dll:NtMapViewOfSection` or a local label) into a `uint64_t` address [src/business/SymbolResolver.cpp:62-77]().
2.  **Address to Name**: `GetSymbolFromAddress` uses `DbgGetSymbolInfoAt`. If no direct symbol exists, it calculates a `Module+Offset` string (e.g., `user32.dll+0x1234`) [src/business/SymbolResolver.cpp:25-60]().
3.  **Symbol Enumeration**: `EnumerateSymbols` leverages `Script::Symbol::GetList` to retrieve all symbols for a specific module, filtered by `SymbolType` [src/business/SymbolResolver.cpp:122-190]().
4.  **Structural Analysis**: `GetFunctionStart` wraps `Script::Function::Get` to identify the entry point of the function containing a given address [src/business/SymbolResolver.cpp:315-330]().

### Integration with x64dbg SDK

The `SymbolResolver` acts as a high-level wrapper around several x64dbg sub-APIs:
*   **Labels**: Uses `Script::Label::Set` and `Script::Label::Get` [src/business/SymbolResolver.cpp:255-275]().
*   **Comments**: Uses `DbgSetCommentAt` and `DbgGetCommentAt` [src/business/SymbolResolver.cpp:280-300]().
*   **Modules**: Uses `Script::Module::GetList` and `Script::Module::InfoFromAddr` [src/business/SymbolResolver.cpp:216-250]().

## Code Entity Mapping

The following diagram maps the logical MCP operations to the specific C++ classes and the underlying x64dbg SDK functions they invoke.

**MCP to x64dbg SDK Mapping**
```mermaid
graph TD
    subgraph "MCP Handler Layer"
        DH["DisassemblyHandler"]
        SH["SymbolHandler"]
    end

    subgraph "MCP Business Layer (Code Entities)"
        DE["DisassemblyEngine::Instance()"]
        SR["SymbolResolver::Instance()"]
    end

    subgraph "x64dbg SDK (Internal)"
        DFA["DbgDisasmFastAt"]
        DGS["DbgGetSymbolInfoAt"]
        DEVAL["DbgEval"]
        SML["Script::Module::GetList"]
        SFL["Script::Function::Get"]
    end

    DH -- "calls" --> DE
    SH -- "calls" --> SR

    DE -- "invokes" --> DFA
    SR -- "invokes" --> DGS
    SR -- "invokes" --> DEVAL
    SR -- "invokes" --> SML
    SR -- "invokes" --> SFL
```
Sources: [src/handlers/DisassemblyHandler.cpp:13-19](), [src/handlers/SymbolHandler.cpp:194-204](), [src/business/DisassemblyEngine.cpp:30-40](), [src/business/SymbolResolver.cpp:25-100]()

## JSON-RPC Interface

The `DisassemblyHandler` and `SymbolHandler` serialize the results from the business layer into JSON-RPC responses.

### Disassembly Methods
*   `disassembly.at`: Returns a specific number of instructions starting at an address.
*   `disassembly.range`: Returns instructions between a start and end address.
*   `disassembly.function`: Automatically finds the function start for an address and disassembles the entire block.

### Symbol Methods
*   `symbol.resolve`: Resolves a name to an address.
*   `symbol.from_address`: Resolves an address to a name.
*   `symbol.list`: Lists symbols for a specific module.
*   `symbol.modules`: Lists all loaded modules in the process.
*   `symbol.set_label`: Applies a user-defined label to an address.

Sources: [src/handlers/DisassemblyHandler.cpp:13-19](), [src/handlers/SymbolHandler.cpp:194-204]()

---

# Page: Thread Manager

# Thread Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/ThreadManager.cpp](src/business/ThreadManager.cpp)
- [src/handlers/ThreadHandler.cpp](src/handlers/ThreadHandler.cpp)

</details>



The **Thread Manager** subsystem provides the capabilities to inspect, manipulate, and navigate the execution threads of the debugged process. It acts as a bridge between the x64dbg thread APIs and the MCP interface, allowing clients to perform operations such as listing active threads, switching the debugger's active context, and managing thread execution states (suspend/resume).

## Thread Management Architecture

The system is divided into a business logic layer (`ThreadManager`) that interacts with the x64dbg SDK and a handler layer (`ThreadHandler`) that exposes these functions via JSON-RPC.

### Data Flow: Thread Information Retrieval
When a client requests thread information, the `ThreadManager` queries the debugger for a `THREADLIST`, iterates through each thread to capture its basic info (ID, Handle, TEB), and then attempts to retrieve a full CPU context (`CONTEXT`) to extract registers like `RIP`, `RSP`, and `RBP`.

### System Entity Mapping
The following diagram illustrates how the logical thread operations map to specific code entities and x64dbg SDK functions.

**Thread Management Entity Map**
```mermaid
graph TD
    subgraph "MCP Handler Layer"
        TH["ThreadHandler"]
    end

    subgraph "MCP Business Layer"
        TM["ThreadManager"]
        TI["ThreadInfo (Struct)"]
    end

    subgraph "x64dbg SDK / Windows API"
        DGT["DbgGetThreadList"]
        DCE["DbgCmdExecDirect"]
        GTC["GetThreadContext (WinAPI)"]
        SWT["switchthread (Command)"]
    end

    TH -- "calls" --> TM
    TM -- "populates" --> TI
    TM -- "queries" --> DGT
    TM -- "executes" --> DCE
    TM -- "context" --> GTC
    DCE -- "triggers" --> SWT
```
Sources: [src/business/ThreadManager.cpp:19-109](), [src/handlers/ThreadHandler.cpp:10-23](), [src/business/ThreadManager.cpp:173-181]()

## ThreadManager Implementation

The `ThreadManager` class is a singleton responsible for the heavy lifting of thread data extraction and state modification.

### Key Functions
- **GetThreadList()**: Retrieves all active threads. It uses `DbgGetThreadList` to get basic info and `GetThreadContext` to fetch register values for each thread [src/business/ThreadManager.cpp:19-109]().
- **SwitchThread(uint32_t threadId)**: Changes the debugger's focus to a specific thread. It issues a `switchthread` command via `DbgCmdExecDirect` and polls `GetCurrentThreadId` to ensure the switch completed successfully [src/business/ThreadManager.cpp:158-200]().
- **Suspend/Resume**: Sends the `suspendthread` or `resumethread` commands to the debugger engine [src/business/ThreadManager.cpp:202-212]().

### Thread Context Capture
For every thread listed, the manager attempts to capture a snapshot of the core registers to provide the client with immediate execution context:
- **x64**: Captures `Rip`, `Rsp`, and `Rbp` [src/business/ThreadManager.cpp:65-70]().
- **x86**: Captures `Eip`, `Esp`, and `Ebp` [src/business/ThreadManager.cpp:71-76]().

Sources: [src/business/ThreadManager.cpp:14-17](), [src/business/ThreadManager.cpp:158-200]()

## ThreadHandler and JSON-RPC Interface

The `ThreadHandler` maps incoming JSON-RPC methods to `ThreadManager` calls. It is responsible for parameter validation and formatting the internal `ThreadInfo` struct into a JSON response.

### Exposed Methods
| JSON-RPC Method | Description | Parameters |
| :--- | :--- | :--- |
| `thread.list` | Returns an array of all active threads. | None |
| `thread.get_current` | Returns details for the current active thread. | None |
| `thread.switch` | Switches the debugger context to a new thread. | `thread_id` (uint32) |
| `thread.suspend` | Suspends execution of a specific thread. | `thread_id` (uint32) |
| `thread.resume` | Resumes execution of a specific thread. | `thread_id` (uint32) |

### Request Processing Logic
The handler ensures that required parameters like `thread_id` are present before calling the business layer. If a thread is not found, it allows the `ResourceNotFoundException` to propagate, which is then converted to a JSON-RPC error [src/handlers/ThreadHandler.cpp:53-67]().

Sources: [src/handlers/ThreadHandler.cpp:14-20](), [src/handlers/ThreadHandler.cpp:167-185]()

## Async Task Management (ThreadPool)

While the `ThreadManager` handles debugged process threads, the plugin uses a internal `ThreadPool` utility for managing its own asynchronous tasks (such as background memory scanning or long-running HTTP/SSE requests).

**ThreadPool Execution Flow**
```mermaid
sequenceDiagram
    participant C as Caller
    participant TP as ThreadPool
    participant W as Worker Thread
    participant Q as Task Queue

    C->>TP: Enqueue(TaskFunction)
    TP->>Q: push(Task)
    TP-->>C: return (future/void)
    
    loop Worker Loop
        W->>Q: pop()
        activate W
        Q-->>W: Task
        W->>W: Execute Task
        deactivate W
    end
```
Sources: [src/utils/ThreadPool.h](), [src/communication/MCPHttpServer.cpp]() (implied usage in task management).

## Error Handling and Safety
- **Debugger State**: Most thread operations check `DbgIsDebugging()` and throw a `DebuggerNotRunningException` if the process is not active [src/business/ThreadManager.cpp:22-24]().
- **Memory Safety**: `GetThreadList` uses a `cleanupThreadList` lambda to ensure that memory allocated by the Bridge (via `DbgGetThreadList`) is freed using `BridgeFree`, even if an exception occurs during processing [src/business/ThreadManager.cpp:31-36]().
- **Switch Validation**: The `SwitchThread` function includes a polling loop (up to 500ms) to verify that the debugger has actually completed the context switch before returning success to the client [src/business/ThreadManager.cpp:183-195]().

Sources: [src/business/ThreadManager.cpp:31-36](), [src/business/ThreadManager.cpp:183-195]()

---

# Page: Dump Manager and PE Unpacking

# Dump Manager and PE Unpacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/DumpManager.cpp](src/business/DumpManager.cpp)
- [src/business/DumpManager.h](src/business/DumpManager.h)
- [src/handlers/DumpHandler.cpp](src/handlers/DumpHandler.cpp)
- [src/handlers/DumpHandler.h](src/handlers/DumpHandler.h)

</details>



The `DumpManager` and its associated `DumpHandler` provide a high-level API for extracting process memory into valid PE files. This subsystem handles the complexities of memory alignment, Original Entry Point (OEP) detection, and PE header reconstruction, which are essential for malware analysis and reverse engineering of packed executables.

### Dump Pipeline

The dumping process follows a structured pipeline managed by `DumpManager::DumpModule` [src/business/DumpManager.cpp:104-109](). The pipeline transitions through several stages defined in `DumpProgress::Stage` [src/business/DumpManager.h:29-38]().

#### Pipeline Stages
1.  **Preparing**: Resolves the module base address and validates the target [src/business/DumpManager.h:30]().
2.  **ReadingMemory**: Reads the module's memory from the debugged process, either as a full image or mapped sections [src/business/DumpManager.h:31]().
3.  **FixingImports**: Reconstructs the Import Address Table (IAT) using internal logic or Scylla-style reconstruction [src/business/DumpManager.h:32]().
4.  **FixingRelocations**: Adjusts relocation tables if the module is dumped at a different base than its preferred one [src/business/DumpManager.h:33]().
5.  **FixingPEHeaders**: Rebuilds NT headers, aligns sections, and updates the Entry Point [src/business/DumpManager.h:34]().
6.  **Writing**: Flushes the processed buffer to the local filesystem [src/business/DumpManager.h:35]().

#### Data Structures
*   **`DumpOptions`**: Controls pipeline behavior, such as whether to `fixImports`, `rebuildPE`, or `autoDetectOEP` [src/business/DumpManager.h:13-23]().
*   **`DumpResult`**: Contains the final status, the path to the `filePath`, and the `newEP` (New Entry Point) [src/business/DumpManager.h:49-57]().
*   **`ProgressCallback`**: A `std::function` allowing callers to receive real-time updates on the dump status [src/business/DumpManager.h:89]().

**Sources:** [src/business/DumpManager.h:13-89](), [src/business/DumpManager.cpp:104-109]()

---

### PE Unpacking and OEP Detection

The `AutoUnpackAndDump` method implements an iterative loop to handle multi-layered packers [src/business/DumpManager.cpp:134-140](). It attempts to find the OEP and dump the module in a single operation.

#### Packer Detection Heuristics
The `AnalyzeModule` and `IsPacked` functions use several heuristics to identify protected binaries [src/business/DumpManager.cpp:147-223]():
*   **Section Names**: Heuristics check for known packer section names like `.upx`, `.vmp`, or `.aspack`.
*   **Suspicious Scores**: Calculates a score based on high entropy in code sections, non-standard section names, and suspicious entry point locations.

#### OEP Detection Strategies
`DumpManager::DetectOEP` supports multiple strategies to find the transition from packer code to original code [src/business/DumpManager.h:155]():
*   **`entropy`**: Scans for sections with high entropy transitions [src/business/DumpManager.cpp:229]().
*   **`code_analysis`**: Analyzes instruction patterns (e.g., "tail jumps" like `jmp eax` or `push/ret` combinations) [src/business/DumpManager.h:138]().
*   **`api_calls`**: Monitors calls to common OEP-adjacent APIs like `GetVersion` or `GetCommandLine` [src/business/DumpManager.h:138]().
*   **`tls`**: Checks Thread Local Storage callbacks which often execute before the main entry point [src/business/DumpManager.h:138]().
*   **`entrypoint`**: Uses the current instruction pointer as the OEP.

**Sources:** [src/business/DumpManager.h:134-231](), [src/business/DumpManager.cpp:134-223]()

---

### PE Reconstruction Logic

Once memory is read, it must be converted back into a valid disk format. This is handled by several specialized functions:

| Function | Purpose |
| :--- | :--- |
| `AlignPESections` | Corrects section alignments to ensure the file is valid on disk [src/business/DumpManager.h:235](). |
| `RebuildPEHeaders` | Updates `SizeOfImage`, `AddressOfEntryPoint`, and section headers [src/business/DumpManager.h:189-190](). |
| `FixImportTable` | Standard IAT reconstruction [src/business/DumpManager.h:170](). |
| `ScyllaRebuildImports` | Advanced import reconstruction that resolves API pointers to their source DLLs [src/business/DumpManager.h:198](). |
| `FixPEChecksum` | Recalculates the PE header checksum to pass integrity checks [src/business/DumpManager.h:234](). |

#### Execution Context
The `EnsureExecutionInModuleContext` utility (used internally) ensures that memory reads and OEP detection occur while the debugger is focused on the correct thread and process context, preventing cross-process memory leaks or invalid reads.

**Sources:** [src/business/DumpManager.h:170-235]()

---

### Entity Mapping: Handlers to Business Logic

The following diagram illustrates how the `DumpHandler` translates JSON-RPC requests into `DumpManager` operations.

**Dump System Flow**
```mermaid
graph TD
    subgraph "Handler Layer (DumpHandler.cpp)"
        A["dump.module"] --> B["DumpHandler::DumpModule"]
        C["dump.auto_unpack"] --> D["DumpHandler::AutoUnpackAndDump"]
    end

    subgraph "Business Layer (DumpManager.cpp)"
        B --> E["DumpManager::DumpModule"]
        D --> F["DumpManager::AutoUnpackAndDump"]
        
        E --> G["ReadModuleLayout"]
        E --> H["FixImportTable"]
        E --> I["RebuildPEHeaders"]
        
        F --> J["DetectOEP"]
        J --> K["DetectOEPByEntropy"]
        J --> L["DetectOEPByPattern"]
        F --> E
    end

    subgraph "Data Entities"
        M["DumpOptions"]
        N["DumpResult"]
        O["ModuleLayout"]
    end

    E -.-> M
    E -.-> N
    G -.-> O
```
**Sources:** [src/handlers/DumpHandler.cpp:13-164](), [src/business/DumpManager.cpp:69-134]()

---

### PE Analysis and Region Mapping

The system provides tools to inspect the memory layout before performing a dump. `GetDumpableRegions` returns a list of `MemoryRegionDump` structures [src/business/DumpManager.h:162]().

**Module Analysis Data Flow**
```mermaid
graph LR
    subgraph "Code Entities"
        DH["DumpHandler::AnalyzeModule"]
        DM["DumpManager::AnalyzeModule"]
        IP["DumpManager::IsPacked"]
        MI["ModuleDumpInfo"]
    end

    DH -- "params: module" --> DM
    DM -- "checks entropy/sections" --> IP
    IP -- "populates" --> MI
    MI -- "JSON Serialized" --> DH
```

| Field | Description | Source |
| :--- | :--- | :--- |
| `isPacked` | Boolean heuristic result | [src/business/DumpManager.h:68]() |
| `packerId` | String identifying the packer (e.g., "UPX") | [src/business/DumpManager.h:69]() |
| `baseAddress` | Resolved base of the module | [src/business/DumpManager.h:65]() |

**Sources:** [src/handlers/DumpHandler.cpp:166-184](), [src/business/DumpManager.h:62-81](), [src/business/DumpManager.cpp:147-223]()

---

# Page: Handler Layer

# Handler Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PluginEntry.cpp](src/PluginEntry.cpp)
- [src/handlers/EventCallbackHandler.cpp](src/handlers/EventCallbackHandler.cpp)

</details>



The **Handler Layer** (located in `src/handlers/`) serves as the mediation tier between the [Core Infrastructure](#2.2) and the [Business Logic Layer](#4). These classes are thin adapters responsible for translating JSON-RPC requests into concrete debugger actions and serializing the results back to the client.

### Role and Responsibilities

Each handler typically follows a standardized execution pipeline for every incoming request:
1.  **Parameter Validation**: Extracting and validating types from the `nlohmann::json` request object.
2.  **Permission Checking**: Consulting the `PermissionChecker` to ensure the requested operation (e.g., `memory.write`) is allowed by the current configuration [src/core/PermissionChecker.h:18-25]().
3.  **Business Delegation**: Calling the appropriate singleton manager (e.g., `DebugController`, `MemoryManager`) to perform the work.
4.  **Result Serialization**: Converting C++ structs and data buffers into JSON responses.

### Request Flow Overview

The following diagram illustrates how handlers bridge the gap between the communication layer and the x64dbg SDK.

**Handler Request Pipeline**
```mermaid
graph TD
    subgraph "Communication Layer"
        A["MCPHttpServer / TCPServer"] --> B["MethodDispatcher"]
    end

    subgraph "Handler Layer (src/handlers/)"
        B --> C["Handler::HandleMethod"]
        C --> D{"Validate JSON & Permissions"}
        D -- "Denied" --> E["Throw PermissionDeniedException"]
        D -- "Allowed" --> F["Call Business Manager"]
    end

    subgraph "Business Layer (src/business/)"
        F --> G["Manager Singleton"]
        G --> H["x64dbg SDK / Win32 API"]
    end

    H --> G
    G --> F
    F --> I["Serialize to JSON"]
    I --> B
```
Sources: [src/core/MethodDispatcher.cpp:85-110](), [src/core/PermissionChecker.cpp:35-50]()

### Handler Groups

The x64dbg-mcp plugin organizes its 60+ tools into several specialized handler groups.

| Handler Class | Namespace | Key Responsibility |
| :--- | :--- | :--- |
| `DebugHandler` | `debug.*` | Controls execution flow (run, pause, step). |
| `RegisterHandler` | `register.*` | Accesses and modifies CPU registers. |
| `MemoryHandler` | `memory.*` | Handles memory I/O with various encodings. |
| `BreakpointHandler` | `breakpoint.*` | Manages SW/HW/Memory breakpoints. |
| `DisassemblyHandler` | `disassembly.*` | Provides instruction decoding and analysis. |
| `DumpHandler` | `dump.*` | PE reconstruction and unpacking logic. |
| `ScriptHandler` | `script.*` | Executes x64dbg scripts and batch commands. |
| `EventCallbackHandler`| N/A | Broadcasts debugger events via SSE. |

### Event Notification System

The `EventCallbackHandler` is a unique component that does not primarily respond to RPC calls but instead listens for x64dbg events (breakpoints, exceptions, module loads) and broadcasts them to connected clients via Server-Sent Events (SSE).

**Code Entity Mapping: Event Dispatch**
```mermaid
graph LR
    subgraph "x64dbg Callbacks (src/PluginEntry.cpp)"
        CB1["CB_Breakpoint"]
        CB2["CB_Exception"]
        CB3["CB_LoadDll"]
    end

    subgraph "EventCallbackHandler (src/handlers/)"
        ECH["EventCallbackHandler::Instance()"]
        CB1 -->|"OnBreakpoint()"| ECH
        CB2 -->|"OnException()"| ECH
        CB3 -->|"OnModuleLoad()"| ECH
    end

    subgraph "Transport"
        ECH -->|"BroadcastEvent()"| SSE["MCPHttpServer (SSE)"]
    end
```
Sources: [src/PluginEntry.cpp:149-220](), [src/handlers/EventCallbackHandler.cpp:60-112]()

---

### Detailed Handler Documentation

For specific implementation details and supported JSON-RPC methods, refer to the following child pages:

#### [Debug, Register, and State Handlers](#5.1)
Covers the core execution controls (`debug.run`, `debug.step_into`) and register access. It also details the `ContextHandler` which facilitates snapshot-based state comparisons.

#### [Memory, Script, and Stack Handlers](#5.2)
Details the memory manipulation tools, including hex/base64 encoding logic and permission gating for write operations. Explains the script execution engine for running native x64dbg commands.

#### [Disassembly, Symbol, Module, and Thread Handlers](#5.3)
Focuses on static and dynamic analysis tools, including symbol resolution (name to address), module enumeration, and multi-thread context management.

#### [Dump and Breakpoint Handlers](#5.4)
Explains the complex PE dumping and reconstruction pipeline (`dump.auto_unpack`) and the comprehensive breakpoint management system (Software, Hardware, and Memory).

Sources: [src/PluginEntry.cpp:9-20]()

---

# Page: Debug, Register, and State Handlers

# Debug, Register, and State Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/business/DebugController.cpp](src/business/DebugController.cpp)
- [src/business/RegisterManager.cpp](src/business/RegisterManager.cpp)
- [src/handlers/ContextHandler.cpp](src/handlers/ContextHandler.cpp)
- [src/handlers/ContextHandler.h](src/handlers/ContextHandler.h)

</details>



This section covers the handlers and business logic responsible for controlling the debugger's execution state, inspecting/modifying CPU registers, and capturing point-in-time snapshots of the debugged process. These components form the core of the MCP's interaction with the x64dbg engine.

## Debug Control and Execution

The `DebugController` class acts as the primary interface for x64dbg execution commands. It wraps low-level SDK functions like `DbgCmdExec` to provide a synchronous-like API for asynchronous debugger operations.

### Execution Flow and Synchronization
Most execution commands (Step, Run, Pause) in x64dbg are asynchronous. The `DebugController` implements a `WaitForPause` mechanism to ensure that the MCP client only receives a response once the debugger has reached a stable state.

| Method | x64dbg Command | Description |
| :--- | :--- | :--- |
| `Run` | `run` | Resumes execution of the debugged process [src/business/DebugController.cpp:35-42](). |
| `Pause` | `pause` | Interrupts execution. Uses `DebugBreakProcess` for a forced break [src/business/DebugController.cpp:44-79](). |
| `StepInto` | `sti` | Single steps into the next instruction [src/business/DebugController.cpp:81-100](). |
| `StepOver` | `sto` | Steps over the current instruction (skips calls) [src/business/DebugController.cpp:102-121](). |
| `StepOut` | `rtr` | Executes until the current function returns [src/business/DebugController.cpp:123-142](). |
| `RunTo` | `rtu <addr>` | Executes until the specified address is reached [src/business/DebugController.cpp:144-154](). |

**Execution State Machine Diagram**
This diagram shows how `DebugController` methods transition the debugger between states defined in the `DebugState` enum [src/business/DebugController.cpp:13-23]().

```mermaid
graph TD
    "Stopped[DebugState::Stopped]" -- "DbgIsDebugging()" --> "Paused[DebugState::Paused]"
    "Paused" -- "DebugController::Run()" --> "Running[DebugState::Running]"
    "Running" -- "DebugController::Pause()" --> "Paused"
    "Paused" -- "DebugController::StepInto()" --> "Paused"
    "Paused" -- "DebugController::StepOver()" --> "Paused"
    "Running" -- "DebugController::Stop()" --> "Stopped"
    "Stopped" -- "DebugController::Restart()" --> "Paused"
    
    subgraph "Code Entities"
    "DebugController::GetState()"
    "DebugController::WaitForPause()"
    "DbgIsRunning()"
    end
```
Sources: [src/business/DebugController.cpp:8-23](), [src/business/DebugController.cpp:175-181](), [src/business/DebugController.cpp:195-213]()

## Register Management

The `RegisterManager` provides access to the CPU register file. It handles architecture-specific differences between x86 and x64 and provides normalized access to registers.

### Register Mapping and Access
The manager maintains a internal map of register sizes to validate requests [src/business/RegisterManager.cpp:19-73](). It uses `DbgValFromString` and `DbgValToString` for individual access, and `DbgGetRegDumpEx` for bulk retrieval [src/business/RegisterManager.cpp:87-138]().

**Register Handler Data Flow**
This diagram maps the MCP tool calls to the underlying `RegisterManager` logic.

```mermaid
graph LR
    "MCP Client" -- "register.get({name: 'rax'})" --> "RegisterHandler::Get"
    "RegisterHandler::Get" -- "Validate" --> "RegisterManager::GetRegister"
    "RegisterManager::GetRegister" -- "SDK Call" --> "DbgValFromString('rax')"
    
    "MCP Client" -- "register.list" --> "RegisterHandler::List"
    "RegisterHandler::List" --> "RegisterManager::ListAllRegisters"
    "RegisterManager::ListAllRegisters" -- "Bulk Fetch" --> "DbgGetRegDumpEx"
    "DbgGetRegDumpEx" -- "Populate" --> "REGDUMP Struct"
```
Sources: [src/business/RegisterManager.cpp:75-91](), [src/business/RegisterManager.cpp:127-160]()

### Supported Registers
- **x64 GPRs**: rax, rbx, rcx, rdx, rsi, rdi, rbp, rsp, r8-r15 [src/business/RegisterManager.cpp:22-37]().
- **x86 GPRs**: eax, ebx, ecx, edx, esi, edi, ebp, esp [src/business/RegisterManager.cpp:49-56]().
- **Instruction Pointers**: rip/eip (aliased as `cip`) [src/business/RegisterManager.cpp:40-44]().
- **Segments**: cs, ds, es, fs, gs, ss [src/business/RegisterManager.cpp:67-72]().

## Context and Snapshotting

The `ContextHandler` provides higher-level state management by capturing snapshots of the entire debugger context. This is used by AI agents to understand the "scene" after a breakpoint or step.

### Snapshot Capture Pipeline
When `getSnapshot` is called, the handler aggregates data from multiple other handlers to build a comprehensive JSON object [src/handlers/ContextHandler.cpp:16-85]().

| Component | Logic | Source |
| :--- | :--- | :--- |
| **Registers** | Calls `RegisterHandler::List` | [src/handlers/ContextHandler.cpp:170-173]() |
| **State** | Checks `DbgIsDebugging` and `DbgIsRunning` | [src/handlers/ContextHandler.cpp:54-57]() |
| **Stack** | Placeholder for `stack.get_trace` | [src/handlers/ContextHandler.cpp:192-196]() |
| **Threads** | Placeholder for `thread.list` | [src/handlers/ContextHandler.cpp:186-190]() |

### State Comparison
The `compareSnapshots` method allows clients to submit two previously captured snapshots and receive a diff [src/handlers/ContextHandler.cpp:113-168](). It specifically identifies:
1. **Register Changes**: Iterates through the `registers` object and identifies mismatched values [src/handlers/ContextHandler.cpp:127-144]().
2. **State Changes**: Identifies if the debugger transitioned from Paused to Running or vice-versa [src/handlers/ContextHandler.cpp:147-154]().

**Snapshot Comparison Logic**
```mermaid
graph TD
    "params['snapshot1']" --> "CompareLoop"
    "params['snapshot2']" --> "CompareLoop"
    "CompareLoop" -- "Iterate Keys" --> "Val1 != Val2?"
    "Val1 != Val2?" -- "Yes" --> "Add to differences['registers']"
    "Val1 != Val2?" -- "No" --> "Next Key"
    "CompareLoop" --> "Result JSON"
```
Sources: [src/handlers/ContextHandler.cpp:122-161]()

## Key Files Summary

| File | Role |
| :--- | :--- |
| `src/business/DebugController.cpp` | Core execution logic; wraps x64dbg commands with timeout-based waiting. |
| `src/business/RegisterManager.cpp` | Architecture-aware register access; handles x86/x64 register maps. |
| `src/handlers/ContextHandler.cpp` | Aggregates state into snapshots; implements comparison logic for state tracking. |
| `src/handlers/DebugHandler.cpp` | (Inferred) Entry point for `debug.*` JSON-RPC methods. |
| `src/handlers/RegisterHandler.cpp` | (Inferred) Entry point for `register.*` JSON-RPC methods. |

Sources: [src/business/DebugController.cpp:1-11](), [src/business/RegisterManager.cpp:1-17](), [src/handlers/ContextHandler.cpp:1-9]()

---

# Page: Memory, Script, and Stack Handlers

# Memory, Script, and Stack Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MCPPromptRegistry.cpp](src/core/MCPPromptRegistry.cpp)
- [src/handlers/MemoryHandler.cpp](src/handlers/MemoryHandler.cpp)
- [src/handlers/ScriptHandler.cpp](src/handlers/ScriptHandler.cpp)
- [src/handlers/ScriptHandler.h](src/handlers/ScriptHandler.h)
- [src/handlers/StackHandler.cpp](src/handlers/StackHandler.cpp)

</details>



This page details the implementation of the `MemoryHandler`, `ScriptHandler`, and `StackHandler` classes. These handlers serve as the primary interface between the JSON-RPC dispatcher and the underlying business logic managers, providing capabilities for direct memory manipulation, x64dbg script execution, and deep stack analysis.

## Memory Handler

The `MemoryHandler` [src/handlers/MemoryHandler.cpp:11-137]() manages all operations related to the debugged process's address space. It provides methods for reading, writing, searching, and allocating memory.

### Data Flow and Encoding
The handler supports multiple data encodings to facilitate communication with different MCP clients:
*   **Hex**: Standard hexadecimal string representation.
*   **Base64**: Binary-to-text encoding for efficient transfer of larger buffers.
*   **ASCII**: Direct string representation.

### Permission Gating
Crucially, all operations that modify the process memory (`memory.write`, `memory.allocate`, `memory.free`) are gated by the `PermissionChecker` [src/handlers/MemoryHandler.cpp:57-59](). If `IsMemoryWriteAllowed()` returns false, the handler throws a `PermissionDeniedException`.

### Memory Management Pipeline
The following diagram illustrates the flow of a `memory.read` and `memory.write` request:

**Memory Operation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM / Client Request"] -- "JSON-RPC" --> B["MethodDispatcher"]
    end

    subgraph "Code Entity Space"
        B -- "Dispatch" --> C["MemoryHandler::Read / Write"]
        C -- "Validate" --> D["PermissionChecker::IsMemoryWriteAllowed"]
        C -- "Parse" --> E["StringUtils::ParseAddress"]
        C -- "Delegate" --> F["MemoryManager::Read / Write"]
        F -- "SDK Call" --> G["DbgMemRead / DbgMemWrite"]
        G -- "Return Data" --> F
        F -- "Raw Bytes" --> C
        C -- "Encode" --> H["MemoryHandler::EncodeData / DecodeData"]
        H -- "JSON Response" --> B
    end
```
Sources: [src/handlers/MemoryHandler.cpp:13-91](), [src/core/PermissionChecker.h:1-20](), [src/utils/StringUtils.h:1-30]()

### Registered Methods
| Method | Description | Parameters |
| :--- | :--- | :--- |
| `memory.read` | Reads memory at address | `address`, `size`, `encoding` |
| `memory.write` | Writes data to address | `address`, `data`, `encoding` |
| `memory.search` | Searches for a pattern | `pattern`, `start`, `end`, `max_results` |
| `memory.get_info` | Gets page protection/info | `address` |
| `memory.enumerate` | Lists all memory regions | N/A |
| `memory.allocate` | Allocates new memory | `size` |
| `memory.free` | Frees allocated memory | `address` |

Sources: [src/handlers/MemoryHandler.cpp:16-22]()

---

## Script Handler

The `ScriptHandler` [src/handlers/ScriptHandler.cpp:15-180]() allows MCP clients to execute native x64dbg script commands (e.g., `mov eax, 1`, `bp GetProcAddress`).

### Execution and State Management
*   **Single Execution**: `script.execute` runs a single command via `DbgCmdExec` [src/handlers/ScriptHandler.cpp:34]().
*   **Batch Execution**: `script.execute_batch` processes an array of commands. It supports a `stop_on_error` flag [src/handlers/ScriptHandler.cpp:89-92]() which halts the sequence if a command fails.
*   **Result Persistence**: Results are protected by `resultMutex` [src/handlers/ScriptHandler.cpp:13](). The handler stores `lastResult` and `lastSuccess` to allow asynchronous retrieval via `script.get_last_result` [src/handlers/ScriptHandler.cpp:159-179]().

### Script Execution Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Client Command"] -- "script.execute" --> B["ScriptHandler"]
    end

    subgraph "Code Entity Space"
        B -- "Check" --> C["PermissionChecker::IsScriptExecutionAllowed"]
        C -- "Allowed" --> D["DbgCmdExec(command)"]
        D -- "Status" --> E["std::lock_guard<std::mutex> lock(resultMutex)"]
        E -- "Update" --> F["ScriptHandler::lastResult / lastSuccess"]
        F -- "Response" --> G["JSON: success/output"]
    end
```
Sources: [src/handlers/ScriptHandler.cpp:15-65](), [src/handlers/ScriptHandler.h:21-23]()

---

## Stack Handler

The `StackHandler` [src/handlers/StackHandler.cpp:10-137]() provides deep visibility into the call stack, facilitating crash analysis and execution flow reconstruction.

### Key Capabilities
*   **Stack Tracing**: `stack.get_trace` retrieves a list of `StackFrame` objects, which include the instruction pointer, return address, and associated comments [src/handlers/StackHandler.cpp:24-47]().
*   **Pointer Retrieval**: `stack.get_pointers` returns the current `RSP` (Stack Pointer) and `RBP` (Base Pointer) [src/handlers/StackHandler.cpp:85-99]().
*   **Address Validation**: `stack.is_on_stack` checks if a specific memory address resides within the current thread's stack boundaries [src/handlers/StackHandler.cpp:101-120]().

### Stack Frame Formatting
The handler converts internal `StackFrame` structures into JSON objects containing:
*   `address`: Current location in the frame.
*   `from`/`to`: The call source and destination.
*   `is_user`: Boolean indicating if the frame is in user code vs. system code.
*   `party`: The module ownership (User/System/Unknown).

Sources: [src/handlers/StackHandler.cpp:122-135]()

---

## Prompt Integration

The handlers described above are frequently invoked by the **MCP Prompt System** to automate complex debugging tasks. For example, the `analyze-crash` prompt template instructs the LLM to use `stack.get_trace` and `memory.read` to investigate the root cause of an exception.

| Prompt Name | Handlers/Tools Used | Purpose |
| :--- | :--- | :--- |
| `analyze-crash` | `stack.get_trace`, `memory.read` | Automated crash triage [src/core/MCPPromptRegistry.cpp:38-48]() |
| `unpack-binary` | `memory.search`, `memory.get_info` | OEP detection and dumping [src/core/MCPPromptRegistry.cpp:70-80]() |
| `compare-execution` | `memory.read`, `register.get` | State diffing between snapshots [src/core/MCPPromptRegistry.cpp:96-104]() |

Sources: [src/core/MCPPromptRegistry.cpp:34-158]()

---

# Page: Disassembly, Symbol, Module, and Thread Handlers

# Disassembly, Symbol, Module, and Thread Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/communication/ConnectionManager.cpp](src/communication/ConnectionManager.cpp)
- [src/handlers/DisassemblyHandler.cpp](src/handlers/DisassemblyHandler.cpp)
- [src/handlers/ModuleHandler.cpp](src/handlers/ModuleHandler.cpp)
- [src/handlers/ThreadHandler.cpp](src/handlers/ThreadHandler.cpp)

</details>



This section covers the handlers responsible for inspecting and manipulating the static and dynamic structural elements of a debugged process. These handlers bridge the gap between raw memory/registers and the high-level semantic understanding of the code provided by x64dbg.

## Disassembly Handler

The `DisassemblyHandler` provides methods to convert machine code at specific addresses into human-readable instructions. It leverages the `DisassemblyEngine` to perform the actual decoding and metadata extraction.

### Implementation Details
The handler supports three primary modes of operation:
1.  **Single/Sequential (`disassembly.at`)**: Retrieves a specific number of instructions starting from a given address [src/handlers/DisassemblyHandler.cpp:21-50]().
2.  **Range-based (`disassembly.range`)**: Retrieves all instructions within a memory boundary [src/handlers/DisassemblyHandler.cpp:52-118]().
3.  **Functional (`disassembly.function`)**: Automatically identifies function boundaries using the `SymbolResolver` and disassembles the entire block [src/handlers/DisassemblyHandler.cpp:120-157]().

### Instruction Serialization
The `InstructionToJson` helper function converts internal `InstructionInfo` structures into a standardized JSON format used by MCP clients [src/handlers/DisassemblyHandler.cpp:159-190]().

| Field | Description |
| :--- | :--- |
| `address` | Hexadecimal string of the instruction location. |
| `bytes` | Hexadecimal representation of the raw opcode bytes. |
| `mnemonic` | The instruction mnemonic (e.g., `mov`, `jmp`). |
| `operands` | String representation of instruction operands. |
| `is_branch` | Boolean flag indicating if the instruction changes control flow. |
| `branch_target` | The destination address for branch instructions, if resolvable. |

**Sources:** [src/handlers/DisassemblyHandler.cpp:13-190](), [src/business/DisassemblyEngine.h:1-20]()

---

## Symbol and Module Handlers

These handlers manage the resolution of names to addresses and the enumeration of loaded binary artifacts.

### Symbol Resolution Data Flow
The `SymbolHandler` interacts with the `SymbolResolver` to query the x64dbg symbol database. It supports resolving specific names, searching via wildcards, and managing user-defined metadata like labels and comments.

**Symbol to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (MCP Client)"
        A["'symbol.resolve' request"]
        B["'symbol.set_label' request"]
    end

    subgraph "Code Entity Space (Plugin Handlers)"
        C["SymbolHandler::Resolve"]
        D["SymbolHandler::SetLabel"]
        E["SymbolResolver::Instance()"]
    end

    subgraph "x64dbg SDK"
        F["DbgGetSymbolAt"]
        G["DbgSetLabelAt"]
    end

    A --> C
    B --> D
    C --> E
    D --> E
    E --> F
    E --> G
```
**Sources:** [src/handlers/DisassemblyHandler.cpp:194-204](), [src/business/SymbolResolver.h:1-30]()

### Module Management
The `ModuleHandler` provides a view of the process's address space by listing loaded DLLs and the main executable. It includes a fallback resolution mechanism `ResolveModuleByQueryFallback` that allows finding modules by partial name, path, or base address using wildcard matching [src/handlers/ModuleHandler.cpp:83-102]().

Key methods include:
*   `module.list`: Returns an array of all loaded modules with their base addresses, sizes, and entry points [src/handlers/ModuleHandler.cpp:116-149]().
*   `module.get`: Retrieves detailed information for a specific module identified by name or address [src/handlers/ModuleHandler.cpp:151-198]().

**Sources:** [src/handlers/ModuleHandler.cpp:106-213](), [src/utils/StringUtils.h:1-50]()

---

## Thread Handler

The `ThreadHandler` manages the execution contexts of the debugged process. It allows clients to inspect the thread list, switch the debugger's active context, and control thread execution states.

### Thread Operations
The handler delegates requests to the `ThreadManager` singleton. Every thread info object returned includes the current instruction pointer (`rip`/`eip`), stack pointer (`rsp`/`esp`), and base pointer (`rbp`/`ebp`) to provide immediate context for the AI or remote client [src/handlers/ThreadHandler.cpp:167-185]().

| Method | Code Entity | Role |
| :--- | :--- | :--- |
| `thread.list` | `ThreadHandler::ListThreads` | Enumerates all threads via `ThreadManager::GetThreadList` [src/handlers/ThreadHandler.cpp:25-42](). |
| `thread.switch` | `ThreadHandler::SwitchThread` | Changes the active thread context in x64dbg [src/handlers/ThreadHandler.cpp:69-105](). |
| `thread.suspend` | `ThreadHandler::SuspendThread` | Pauses execution of a specific thread [src/handlers/ThreadHandler.cpp:107-129](). |
| `thread.resume` | `ThreadHandler::ResumeThread` | Resumes a previously suspended thread [src/handlers/ThreadHandler.cpp:131-153](). |

### Context Switching Workflow
When `thread.switch` is called, the system records the `previous_id`, attempts the switch via the SDK, and then verifies the `current_id` to ensure the operation was successful before returning the status to the client [src/handlers/ThreadHandler.cpp:81-104]().

**Thread Management Architecture**
```mermaid
graph LR
    subgraph "MCP JSON-RPC"
        Req["{'method': 'thread.switch', 'params': {'thread_id': 1234}}"]
    end

    subgraph "Handler Layer"
        TH["ThreadHandler::SwitchThread"]
    end

    subgraph "Business Layer"
        TM["ThreadManager::Instance()"]
    end

    subgraph "x64dbg Core"
        SDK["Thread APIs"]
    end

    Req --> TH
    TH --> TM
    TM --> SDK
```
**Sources:** [src/handlers/ThreadHandler.cpp:10-165](), [src/business/ThreadManager.h:1-25]()

---

## Technical Summary Table

| Handler | Primary Business Dependency | Key SDK Headers |
| :--- | :--- | :--- |
| `DisassemblyHandler` | `DisassemblyEngine` | `_dbgfunctions.h` |
| `SymbolHandler` | `SymbolResolver` | `bridgelist.h` |
| `ModuleHandler` | `Script::Module` (SDK) | `_scriptapi_module.h` |
| `ThreadHandler` | `ThreadManager` | `_dbgfunctions.h` |

**Sources:** [src/handlers/DisassemblyHandler.cpp:1-7](), [src/handlers/ModuleHandler.cpp:6-12](), [src/handlers/ThreadHandler.cpp:1-6]()

---

# Page: Dump and Breakpoint Handlers

# Dump and Breakpoint Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/business/BreakpointManager.cpp](src/business/BreakpointManager.cpp)
- [src/core/PermissionChecker.cpp](src/core/PermissionChecker.cpp)
- [src/core/ServerManager.cpp](src/core/ServerManager.cpp)
- [src/core/ServerManager.h](src/core/ServerManager.h)
- [src/handlers/BreakpointHandler.cpp](src/handlers/BreakpointHandler.cpp)
- [src/handlers/DumpHandler.cpp](src/handlers/DumpHandler.cpp)
- [src/handlers/DumpHandler.h](src/handlers/DumpHandler.h)

</details>



This section covers the implementation and technical details of the `DumpHandler` and `BreakpointHandler` classes. These handlers serve as the bridge between JSON-RPC requests from MCP clients and the underlying business logic for PE file manipulation and debug control.

## Overview

The handlers follow a standardized execution pattern to ensure security and stability:
1.  **Parameter Validation**: Ensures required JSON fields (e.g., `address`, `module`, `output_path`) are present and of the correct type [src/handlers/DumpHandler.cpp:33-40](), [src/handlers/BreakpointHandler.cpp:33-38]().
2.  **Permission Check**: Consults the `PermissionChecker` to verify if the client has authorization for the requested operation (e.g., `IsMemoryWriteAllowed` for dumping or `IsBreakpointModificationAllowed` for setting breakpoints) [src/handlers/DumpHandler.cpp:28-30](), [src/handlers/BreakpointHandler.cpp:28-30]().
3.  **Manager Delegation**: Calls the appropriate singleton manager (`DumpManager` or `BreakpointManager`) to perform the actual debugger operations [src/handlers/DumpHandler.cpp:88](), [src/handlers/BreakpointHandler.cpp:46-51]().
4.  **JSON Serialization**: Converts the internal C++ result structures into JSON responses for the client [src/handlers/DumpHandler.cpp:90](), [src/handlers/BreakpointHandler.cpp:92-101]().

## Dump Handler

The `DumpHandler` provides tools for extracting modules from memory, repairing PE headers, and automated unpacking.

### Registered Methods
| Method | Description |
| :--- | :--- |
| `dump.module` | Dumps a specific module by name or base address with optional PE fixing [src/handlers/DumpHandler.cpp:16](). |
| `dump.memory_region` | Dumps a raw memory range to a file [src/handlers/DumpHandler.cpp:17](). |
| `dump.auto_unpack` | Iteratively attempts to find OEP and dump a packed module [src/handlers/DumpHandler.cpp:18](). |
| `dump.analyze_module` | Checks if a module is likely packed and returns metadata [src/handlers/DumpHandler.cpp:19](). |
| `dump.detect_oep` | Uses heuristics (entropy, analysis) to locate the Original Entry Point [src/handlers/DumpHandler.cpp:20](). |
| `dump.fix_imports` | Repairs the Import Address Table (IAT) in a memory buffer [src/handlers/DumpHandler.cpp:22](). |

### PE Dump Workflow
The `DumpModule` method supports complex configuration via a `DumpOptions` struct. It can automatically detect OEP, fix relocations, and remove integrity checks during the dump process [src/handlers/DumpHandler.cpp:64-70]().

**Data Flow: Dump Request**
```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        A["Client Request: 'dump.module'"]
    end

    subgraph "Code Entity Space (Plugin)"
        B["DumpHandler::DumpModule"]
        C["PermissionChecker::IsMemoryWriteAllowed"]
        D["DumpManager::DumpModule"]
        E["Scylla / PE Engine"]
    end

    A --> B
    B --> C
    C -- "Allowed" --> D
    D --> E
    E -- "Success" --> B
    B -- "JSON Response" --> A
```
Sources: [src/handlers/DumpHandler.cpp:16-24](), [src/handlers/DumpHandler.cpp:26-91]()

## Breakpoint Handler

The `BreakpointHandler` manages the lifecycle of software, hardware, and memory breakpoints within the debuggee.

### Registered Methods
| Method | Description |
| :--- | :--- |
| `breakpoint.set` | Sets a breakpoint (Software, Hardware, or Memory) [src/handlers/BreakpointHandler.cpp:13](). |
| `breakpoint.delete` | Removes a breakpoint at a specific address [src/handlers/BreakpointHandler.cpp:14](). |
| `breakpoint.enable` / `disable` | Changes the active state of a breakpoint [src/handlers/BreakpointHandler.cpp:15-16](). |
| `breakpoint.list` | Returns all currently set breakpoints [src/handlers/BreakpointHandler.cpp:18](). |
| `breakpoint.set_condition` | Sets a boolean expression for conditional breaking [src/handlers/BreakpointHandler.cpp:21](). |
| `breakpoint.set_log` | Configures a log message to trigger when hit [src/handlers/BreakpointHandler.cpp:22](). |

### Implementation Details
*   **Hardware Breakpoints**: Supports conditions such as `execute`, `write`, and `readwrite` (access), with sizes of 1, 2, 4, or 8 bytes [src/handlers/BreakpointHandler.cpp:54-69]().
*   **Memory Breakpoints**: Currently implemented as hardware write breakpoints via the `BreakpointManager` [src/business/BreakpointManager.cpp:91-94]().
*   **Validation**: Addresses are parsed from hex strings using `StringUtils::ParseAddress` before being passed to the manager [src/handlers/BreakpointHandler.cpp:41]().

**Entity Mapping: Breakpoint Logic**
```mermaid
graph LR
    subgraph "JSON-RPC Method"
        M1["'breakpoint.set'"]
        M2["'breakpoint.delete'"]
    end

    subgraph "Handler Logic (DumpHandler.cpp)"
        H1["BreakpointHandler::Set"]
        H2["BreakpointHandler::Delete"]
    end

    subgraph "Business Logic (BreakpointManager.cpp)"
        B1["BreakpointManager::SetSoftwareBreakpoint"]
        B2["BreakpointManager::SetHardwareBreakpoint"]
        B3["BreakpointManager::DeleteBreakpoint"]
    end

    subgraph "x64dbg SDK"
        S1["Script::Debug::SetBreakpoint"]
        S2["Script::Debug::SetHardwareBreakpoint"]
        S3["DbgGetBpxTypeAt"]
    end

    M1 --> H1
    M2 --> H2
    H1 --> B1
    H1 --> B2
    H2 --> B3
    B1 --> S1
    B2 --> S2
    B3 --> S3
```
Sources: [src/handlers/BreakpointHandler.cpp:10-24](), [src/business/BreakpointManager.cpp:19-38](), [src/business/BreakpointManager.cpp:40-80](), [src/business/BreakpointManager.cpp:104-183]()

## Permission and Security
Both handlers strictly enforce the permission model defined in `config.json`. If a client attempts to modify breakpoints or dump memory without the `permissions.allow_breakpoint_modification` or `permissions.memory_write` flags set to `true`, the handlers throw a `PermissionDeniedException`, which the `MethodDispatcher` translates into a JSON-RPC error [src/handlers/BreakpointHandler.cpp:28-30](), [src/core/PermissionChecker.cpp:88-90]().

Sources: [src/core/PermissionChecker.cpp:76-90](), [src/core/ServerManager.cpp:168-193]()

---

# Page: Utilities and SDK Integration

# Utilities and SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/X64DBGBridge.h](src/core/X64DBGBridge.h)
- [src/utils/StringUtils.h](src/utils/StringUtils.h)

</details>



The **Utilities and SDK Integration** layer provides the foundational cross-cutting concerns required for the x64dbg-mcp plugin to operate. This layer is divided into two primary domains: a robust header-only utility library for string and thread management, and a sophisticated bridge layer that abstracts the x64dbg Plugin SDK to support multiple architectures and headless compilation modes.

### System Architecture Overview

The following diagram illustrates how the utility and SDK layers bridge the gap between high-level business logic and the low-level x64dbg debugger core.

**Utility and SDK Integration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["String Manipulation"]
        B["Async Task Execution"]
        C["Debugger SDK Access"]
    end

    subgraph "Code Entity Space (src/utils/ & src/core/)"
        A --> U1["MCP::StringUtils"]
        B --> U2["MCP::ThreadPool"]
        C --> B1["X64DBGBridge.h"]
        
        subgraph "Bridge Components"
            B1 --> B1a["XDBG_SDK_AVAILABLE (Guard)"]
            B1 --> B1b["XDBG_ARCH_X64 (Typedefs)"]
            B1 --> B1c["XDBGHelper (Static Utils)"]
        end
    end

    U1 -.-> |"Used by"| B1
    U2 -.-> |"Used by"| BusinessLogic["Business Layer Managers"]
    B1 -.-> |"Wraps"| X64DBG["x64dbg/x32dbg SDK"]
```
Sources: [src/utils/StringUtils.h:12-13](), [src/core/X64DBGBridge.h:1-20](), [src/core/X64DBGBridge.h:234-239]()

---

### StringUtils and ThreadPool

The plugin relies heavily on `MCP::StringUtils` for data transformation between the debugger's raw bytes and the JSON-RPC interface's text-based requirements. This header-only library provides critical functions for address parsing, hex encoding, and UTF-8 validation.

Additionally, the `ThreadPool` class manages asynchronous execution for long-running debugger tasks (such as memory scanning or PE unpacking), ensuring the main debugger thread remains responsive.

| Component | Key Functions / Responsibilities |
| :--- | :--- |
| **Address Parsing** | `ParseAddress` handles hex (0x) and decimal auto-detection [src/utils/StringUtils.h:173-192](). |
| **Data Encoding** | `HexToBytes` and `BytesToHex` for memory data transmission [src/utils/StringUtils.h:108-156](). |
| **Pattern Matching** | `WildcardMatch` and `WildcardMatchUtf8` for symbol and permission filtering [src/utils/StringUtils.h:215-250](). |
| **Concurrency** | `ThreadPool` manages worker threads and task queues via the `Enqueue` template. |

For implementation details and API signatures, see **[StringUtils and ThreadPool](#6.1)**.

Sources: [src/utils/StringUtils.h:13-156](), [src/utils/StringUtils.h:173-250]()

---

### x64dbg Plugin SDK Integration

The integration layer, centered around `X64DBGBridge.h`, serves as a hardware abstraction layer for the plugin. It allows the codebase to remain consistent regardless of whether it is targeting x64 (dp64) or x86 (dp32).

#### Key Integration Features:
*   **Architecture Abstraction**: Uses `XDBG_ARCH_X64` to define the `duint` type (uint64_t vs uint32_t) ensuring pointer-size compatibility [src/core/X64DBGBridge.h:32-36]().
*   **Conditional Compilation**: The `XDBG_SDK_AVAILABLE` macro allows the project to be compiled even without the full SDK headers, using mock stub implementations for testing and CI [src/core/X64DBGBridge.h:12-25]().
*   **SDK Wrapping**: Consolidates headers like `_plugins.h`, `_dbgfunctions.h`, and `_scriptapi_*.h` into a single include point [src/core/X64DBGBridge.h:14-20]().

**SDK Bridge Entity Relationship**
```mermaid
classDiagram
    class X64DBGBridge {
        <<header>>
        +XDBG_SDK_AVAILABLE
        +XDBG_ARCH_X64
    }
    class XDBGHelper {
        +IsSDKAvailable() bool
    }
    class duint {
        <<typedef>>
        uint64_t / uint32_t
    }
    class MockStubs {
        +DbgMemRead()
        +DbgCmdExec()
        +DbgSetBreakpoint()
    }

    X64DBGBridge <|-- XDBGHelper
    X64DBGBridge o-- duint
    X64DBGBridge ..> MockStubs : "Fallback if SDK missing"
```
Sources: [src/core/X64DBGBridge.h:12-36](), [src/core/X64DBGBridge.h:98-122](), [src/core/X64DBGBridge.h:234-240]()

For details on the bundled third-party libraries (Jansson, LZ4, XEDParse) and the SDK structure, see **[x64dbg Plugin SDK Integration](#6.2)**.

---

### Sub-pages
*   **[StringUtils and ThreadPool](#6.1)**: Deep dive into string manipulation, UTF-8 fixing, and async task management.
*   **[x64dbg Plugin SDK Integration](#6.2)**: Technical reference for the bridge layer, architecture-specific types, and SDK mock stubs.

---

# Page: StringUtils and ThreadPool

# StringUtils and ThreadPool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/StringUtils.h](src/utils/StringUtils.h)

</details>



This page documents the core utility libraries used throughout the x64dbg-mcp plugin for string manipulation and asynchronous task execution. These utilities provide the foundational data processing capabilities required for handling debugger addresses, memory dumps, and multi-threaded communication.

## StringUtils

The `MCP::StringUtils` namespace is a header-only library providing robust string manipulation, encoding, and parsing functions. It is designed to handle the specific needs of a debugger plugin, such as hexadecimal address parsing and UTF-8 validation.

### Core String Manipulation
These functions provide standard string operations with a focus on safety and performance.

| Function | Description |
| :--- | :--- |
| `ToLower` / `ToUpper` | Converts a string to lower or upper case using `std::transform` [src/utils/StringUtils.h:20-35](). |
| `Trim` | Removes leading and trailing whitespace characters [src/utils/StringUtils.h:40-46](). |
| `Split` | Tokenizes a string based on a delimiter into a `std::vector<std::string>` [src/utils/StringUtils.h:51-59](). |
| `Join` | Concatenates a vector of strings with a specified delimiter [src/utils/StringUtils.h:64-73](). |
| `ReplaceAll` | Replaces all occurrences of a substring within a target string [src/utils/StringUtils.h:94-103](). |

### Address and Hex Processing
A critical component for debugger integration, these functions handle the translation between human-readable strings and raw memory data.

*   **`ParseAddress`**: Automatically detects the base of an input string. It checks for "0x" prefixes to identify hexadecimal or attempts hex parsing if all characters are valid hex digits [src/utils/StringUtils.h:173-192]().
*   **`FormatAddress`**: Converts a `uint64_t` to a 16-character padded uppercase hexadecimal string, optionally prefixed with "0x" [src/utils/StringUtils.h:161-168]().
*   **`HexToBytes`**: Converts hex strings to `uint8_t` vectors, handling "0x" prefixes, spaces, and odd-length strings [src/utils/StringUtils.h:108-132]().
*   **`BytesToHex`**: Encodes raw byte arrays into hexadecimal strings [src/utils/StringUtils.h:137-156]().

### Pattern Matching and Encoding
*   **`WildcardMatch`**: Implements a non-recursive wildcard matching algorithm supporting `*` (any sequence) and `?` (any single character) [src/utils/StringUtils.h:215-241]().
*   **`WildcardMatchUtf8`**: A Windows-specific implementation that converts strings to Wide characters before matching to ensure Unicode-aware `?` matching [src/utils/StringUtils.h:246-255]().
*   **`ToBase64` / `FromBase64`**: Handles Base64 encoding/decoding, primarily used for transferring binary memory content over JSON-RPC [src/utils/StringUtils.h:298-310]().
*   **`IsValidUtf8`**: Validates string encoding to prevent crashes or mojibake during JSON serialization [src/utils/StringUtils.h:260-272]().

### Logic Flow: Address Parsing
The following diagram illustrates how `ParseAddress` identifies the numerical base of a string.

**Address Parsing Logic**
```mermaid
graph TD
    "InputString"["Input String"] --> "Trim"["Trim()"]
    "Trim" --> "CheckEmpty"{"Is Empty?"}
    "CheckEmpty" -- "Yes" --> "ThrowError"["throw std::invalid_argument"]
    "CheckEmpty" -- "No" --> "CheckPrefix"{"Starts with 0x?"}
    "CheckPrefix" -- "Yes" --> "Base16"["Set Base = 16, Remove Prefix"]
    "CheckPrefix" -- "No" --> "CheckHex"{"Is All Hex Digits?"}
    "CheckHex" -- "Yes" --> "Base16_2"["Set Base = 16"]
    "CheckHex" -- "No" --> "Base10"["Set Base = 10"]
    "Base16" --> "stoull"["std::stoull(str, base)"]
    "Base16_2" --> "stoull"
    "Base10" --> "stoull"
    "stoull" --> "ReturnAddress"["Return uint64_t"]
```
Sources: [src/utils/StringUtils.h:173-192]()

---

## ThreadPool

The `ThreadPool` class provides a fixed-size pool of worker threads to handle asynchronous tasks, such as processing multiple HTTP requests or performing heavy background analysis (e.g., OEP detection).

### Architecture and Lifecycle
The pool maintains a `std::queue` of tasks and a `std::vector` of worker threads.

*   **Initialization**: The constructor spawns a specified number of threads. Each thread runs a loop that waits on a `std::condition_variable` until a task is available [src/utils/ThreadPool.h:21-48]().
*   **Task Enqueueing**: The `Enqueue` method is a template function that accepts any callable. It wraps the task in a `std::packaged_task` and returns a `std::future`, allowing the caller to retrieve the result or handle exceptions asynchronously [src/utils/ThreadPool.h:55-80]().
*   **Shutdown**: The destructor sets a `stop` flag and notifies all threads to finish their current task and exit [src/utils/ThreadPool.h:85-98]().

### ThreadPool Entity Mapping
This diagram maps the logical components of the thread pool to the specific code entities in `ThreadPool.h`.

**ThreadPool Component Map**
```mermaid
classDiagram
    class ThreadPool {
        -std::vector~std::thread~ workers
        -std::queue~std::function~ tasks
        -std::mutex queue_mutex
        -std::condition_variable condition
        -bool stop
        +ThreadPool(size_t threads)
        +Enqueue(F&& f, Args&&... args)
        +~ThreadPool()
    }

    ThreadPool "1" *-- "n" "WorkerThread" : manages
    "WorkerThread" ..> "tasks" : consumes
    "Enqueue" ..> "tasks" : produces
    "condition" ..> "WorkerThread" : signals
```
Sources: [src/utils/ThreadPool.h:14-100]()

### Key Methods

| Member | Description |
| :--- | :--- |
| `workers` | Stores the `std::thread` objects [src/utils/ThreadPool.h:17](). |
| `tasks` | A `std::queue` of type-erased `std::function<void()>` tasks [src/utils/ThreadPool.h:18](). |
| `Enqueue` | Uses `std::make_shared<std::packaged_task<...>>` to allow tasks with arbitrary return types [src/utils/ThreadPool.h:55-73](). |
| `stop` | A boolean flag used to signal threads to terminate during destruction [src/utils/ThreadPool.h:20](). |

### Usage in MCP
The `ThreadPool` is utilized by the `MCPHttpServer` to handle incoming connections without blocking the main x64dbg UI thread. When a request arrives, the server enqueues a `HandleClient` task into the pool.

**Data Flow: Task Execution**
```mermaid
sequenceDiagram
    participant C as Caller (e.g. MCPHttpServer)
    participant TP as ThreadPool::Enqueue
    participant Q as Task Queue
    participant W as Worker Thread
    
    C->>TP: Enqueue(Function, Args)
    TP->>Q: Push Wrapped Task
    TP->>W: condition.notify_one()
    TP-->>C: Return std::future
    W->>Q: Pop Task
    W->>W: Execute Function
    W-->>C: Set value in future
```
Sources: [src/utils/ThreadPool.h:32-46](), [src/utils/ThreadPool.h:55-80]()

---

# Page: x64dbg Plugin SDK Integration

# x64dbg Plugin SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/core/X64DBGBridge.h](src/core/X64DBGBridge.h)

</details>



This page documents the integration layer between the x64dbg-mcp plugin and the underlying x64dbg/x32dbg Plugin SDK. It covers the bundled headers, library management for cross-architecture support, and the abstraction bridge that allows the codebase to remain portable across x64 and x86 targets.

## SDK Directory Structure

The plugin bundles the necessary SDK components within the `include/x64dbg-pluginsdk/` directory. This ensures that the project can be built without requiring users to manually download and configure the x64dbg SDK environment.

### Bundled Headers
The SDK includes the standard x64dbg headers required for plugin development:
*   `_plugins.h`: Core plugin definitions and export macros.
*   `_dbgfunctions.h`: Prototypes for debugger-specific functions (e.g., `DbgMemRead`, `DbgCmdExec`).
*   `bridgemain.h`: Communication bridge between the debugger core and the plugin.
*   `_scriptapi_*.h`: High-level API headers for debug, memory, module, and function operations.

### Third-Party Libraries
The SDK directory also contains bundled third-party dependencies used by x64dbg that are exposed to plugins:
*   **XEDParse**: An assembler library for converting mnemonics to machine code.
*   **jansson**: A C library for encoding, decoding, and manipulating JSON data.
*   **lz4**: A lossless compression algorithm library.

### Architecture-Specific Libraries (.lib)
The integration supports both x64 and x86 architectures through specific import libraries:
*   **x64**: `x64bridge.lib` and `x64dbg.lib`.
*   **x86**: `x32bridge.lib` and `x32dbg.lib`.

Sources: [CMakeLists.txt:25-35](), [src/core/X64DBGBridge.h:14-20]()

## Build System Integration

The `CMakeLists.txt` file manages the selection of the correct SDK path and libraries based on the `XDBG_ARCH` cache variable.

### Architecture Selection Logic
The build system defines preprocessor macros to guide the compilation of architecture-specific code:
*   If `XDBG_ARCH` is "x64", `XDBG_ARCH_X64` is defined [CMakeLists.txt:128]().
*   If `XDBG_ARCH` is "x86", `XDBG_ARCH_X86` is defined [CMakeLists.txt:131]().

### Library Linking
The following diagram illustrates how the build system maps the target architecture to the corresponding SDK library files.

**Architecture to Library Mapping**
```mermaid
graph TD
    subgraph "CMake Configuration"
        A["XDBG_ARCH Variable"] --> B{"Check Value"}
        B -- "x64" --> C["Define XDBG_ARCH_X64"]
        B -- "x86" --> D["Define XDBG_ARCH_X86"]
        
        C --> E["Set XDBG_BRIDGE_LIB = x64bridge.lib"]
        C --> F["Set XDBG_MAIN_LIB = x64dbg.lib"]
        
        D --> G["Set XDBG_BRIDGE_LIB = x32bridge.lib"]
        D --> H["Set XDBG_MAIN_LIB = x32dbg.lib"]
    end

    subgraph "Target Linking"
        E & F & G & H --> I["target_link_libraries(x64dbg_mcp)"]
    end
```
Sources: [CMakeLists.txt:18-20](), [CMakeLists.txt:127-151]()

## X64DBGBridge.h: The Abstraction Layer

The `X64DBGBridge.h` header acts as a central adapter for the x64dbg SDK. It provides a unified interface for the rest of the plugin, handling type definitions and providing mock implementations for testing or SDK-less environments.

### The XDBG_SDK_AVAILABLE Guard
The plugin uses the `XDBG_SDK_AVAILABLE` macro to determine whether to include actual SDK headers or use internal stubs. This is defined by default in the main build configuration [CMakeLists.txt:126]().

### Type Abstraction (`duint`)
To maintain cross-architecture compatibility, the bridge defines the `duint` (debugger unsigned integer) type, which represents a register-sized pointer:
*   **x64**: `typedef uint64_t duint;` [src/core/X64DBGBridge.h:33]()
*   **x86**: `typedef uint32_t duint;` [src/core/X64DBGBridge.h:35]()

### Mock Stub Implementations
When `XDBG_SDK_AVAILABLE` is not defined, the bridge provides inline mock implementations for core SDK functions to allow the codebase to compile in standalone mode. This includes:
*   **Debug Control**: `DbgIsDebugging`, `DbgIsPaused`, `DbgCmdExec` [src/core/X64DBGBridge.h:99-101]().
*   **Memory Operations**: `DbgMemRead`, `DbgMemWrite` [src/core/X64DBGBridge.h:107-108]().
*   **Breakpoint Management**: `DbgSetBreakpoint`, `DbgDeleteBreakpoint` [src/core/X64DBGBridge.h:114-115]().

### Data Structure Mapping
The bridge ensures that essential SDK structures are available regardless of the environment.

| Structure Name | Purpose | Key Members |
| :--- | :--- | :--- |
| `REGDUMP` | CPU Register state | `rax/eax`, `rip/eip`, `eflags` [src/core/X64DBGBridge.h:170-184]() |
| `BASIC_INSTRUCTION_INFO` | Disassembly data | `instruction`, `size`, `iscall`, `isret` [src/core/X64DBGBridge.h:136-147]() |
| `MODULEINFO` | Module metadata | `base`, `size`, `entry`, `path` [src/core/X64DBGBridge.h:205-211]() |
| `BRIDGEBP` | Breakpoint info | `addr`, `enabled`, `hitCount`, `typeEx` [src/core/X64DBGBridge.h:214-224]() |

Sources: [src/core/X64DBGBridge.h:11-226]()

## XDBGHelper Utility

The `MCP::XDBGHelper` class provides static utility methods to check the status of the SDK integration at runtime.

### Key Methods
*   `IsSDKAvailable()`: Returns `true` if the plugin was compiled with the actual x64dbg SDK headers [src/core/X64DBGBridge.h:239-244]().

**SDK Availability Data Flow**
```mermaid
graph LR
    subgraph "Compile Time"
        A["CMakeLists.txt"] -- "target_compile_definitions" --> B["XDBG_SDK_AVAILABLE"]
    end

    subgraph "X64DBGBridge.h"
        B -- "Defined" --> C["Include _plugins.h, etc."]
        B -- "Not Defined" --> D["Define Mock Stubs"]
    end

    subgraph "Runtime Logic"
        E["XDBGHelper::IsSDKAvailable()"] -- "Returns" --> F{"Boolean Value"}
        F -- "true" --> G["Call Actual Dbg* APIs"]
        F -- "false" --> H["Safe Fallback / Error"]
    end
```
Sources: [src/core/X64DBGBridge.h:234-245](), [CMakeLists.txt:126]()

---

# Page: Client Integration and Examples

# Client Integration and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_CN.md](docs/README_CN.md)
- [examples/dump_demo.py](examples/dump_demo.py)
- [src/communication/MCPHttpServer.cpp](src/communication/MCPHttpServer.cpp)

</details>



This page provides a technical guide for external clients—such as AI agents, IDEs, and Python scripts—to integrate with the x64dbg-mcp server. It details the communication protocols, message formats, and provides concrete implementation examples.

## Communication Flow

The x64dbg-mcp server primarily uses a hybrid **HTTP + SSE (Server-Sent Events)** transport mechanism to facilitate both request-response cycles and real-time debugger notifications.

### Connection Lifecycle

1.  **Handshake**: The client initiates a connection to the configured address (default `127.0.0.1:3000`) [docs/README_CN.md:205-206]().
2.  **SSE Subscription**: To receive asynchronous events (like breakpoints or exceptions), the client opens a GET request to `/sse` [src/communication/MCPHttpServer.cpp:263-267]().
3.  **JSON-RPC Requests**: The client sends debugger commands via POST requests to `/rpc` (or `/message` depending on the client implementation) [src/communication/MCPHttpServer.cpp:254-258]().
4.  **Keep-Alive**: The server sends periodic ping comments over the SSE stream to prevent socket timeouts [src/communication/MCPHttpServer.cpp:320-325]().

### Protocol Stack Diagram
The following diagram illustrates how a Python client interacts with the internal C++ components of the plugin.

**Client-to-Server Data Flow**
```mermaid
sequenceDiagram
    participant C as Python/AI Client
    participant S as MCPHttpServer
    participant D as MethodDispatcher
    participant H as Handler (e.g., DebugHandler)
    participant B as Business Logic (e.g., DebugController)

    Note over C, S: HTTP POST /rpc
    C->>S: JSON-RPC 2.0 Request
    S->>D: Dispatch(json_request)
    D->>H: Invoke Method (params)
    H->>B: Execute SDK Call
    B-->>H: Return Data
    H-->>D: Serialize Response
    D-->>S: JSON Result
    S-->>C: HTTP 200 OK (JSON)

    Note over C, S: SSE GET /sse
    C->>S: Establish Stream
    S-->>C: event: message\ndata: { "method": "notifications/initialized" }
```
**Sources:** [src/communication/MCPHttpServer.cpp:245-260](), [src/core/MethodDispatcher.cpp:45-60](), [docs/README_CN.md:236-280]()

---

## JSON-RPC 2.0 Format

All interactions follow the JSON-RPC 2.0 specification.

### Request Format
Requests must include `jsonrpc`, `method`, `params`, and a unique `id`.
```json
{
  "jsonrpc": "2.0",
  "method": "memory.read",
  "params": {
    "address": "0x401000",
    "size": 16,
    "encoding": "hex"
  },
  "id": 1
}
```

### Response Format
Successful responses return a `result` object, while failures return an `error` object with a code and message.
```json
{
  "jsonrpc": "2.0",
  "result": {
    "data": "48895C240848896C2410",
    "address": "0x401000",
    "size": 16
  },
  "id": 1
}
```
**Sources:** [src/core/JSONRPCParser.cpp:15-30](), [docs/README_CN.md:246-251]()

---

## Python Integration Examples

The repository provides reference implementations in Python to demonstrate complex workflows like automated unpacking and state analysis.

### Automated Unpacking (dump_demo.py)
The `X64DBGDumpClient` class in `examples/dump_demo.py` demonstrates how to orchestrate multiple MCP tools to perform binary de-obfuscation.

| Function | MCP Tool Called | Description |
| :--- | :--- | :--- |
| `analyze_module` | `dump.analyze_module` | Checks for packers and calculates entropy [examples/dump_demo.py:159-183](). |
| `detect_oep` | `dump.detect_oep` | Uses heuristics to find the Original Entry Point [examples/dump_demo.py:185-206](). |
| `auto_unpack` | `dump.auto_unpack` | Executes an iterative loop to reach OEP and dump the module [examples/dump_demo.py:125-157](). |

### Code Entity Mapping
This diagram maps the Python helper methods to the underlying C++ Handlers and Business Logic managers.

**Dump Pipeline Mapping**
```mermaid
graph LR
    subgraph "Python Client (examples/dump_demo.py)"
        PY_AU["auto_unpack()"]
        PY_DM["dump_module()"]
    end

    subgraph "C++ Handler Layer (handlers/)"
        H_DUMP["DumpHandler"]
    end

    subgraph "C++ Business Layer (business/)"
        B_DUMP["DumpManager"]
        B_PE["PEAnalyzer"]
    end

    PY_AU -- "RPC: dump.auto_unpack" --> H_DUMP
    PY_DM -- "RPC: dump.module" --> H_DUMP
    H_DUMP -- "calls" --> B_DUMP
    B_DUMP -- "uses" --> B_PE
```
**Sources:** [examples/dump_demo.py:11-157](), [src/handlers/DumpHandler.cpp:10-50](), [src/business/DumpManager.cpp:20-100]()

---

## AI Agent Integration (Claude / VSCode)

The MCP server is designed to be consumed by LLMs to provide "agentic" debugging capabilities.

### Claude Desktop Integration
To use x64dbg-mcp with Claude, add the following to your `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "x64dbg": {
      "url": "http://127.0.0.1:3000/sse",
      "transport": "sse"
    }
  }
}
```
**Sources:** [docs/README_CN.md:282-295]()

### Integration Workflow
1.  **Initialization**: The agent calls `initialize` to negotiate capabilities [docs/README_CN.md:274]().
2.  **Tool Discovery**: The agent calls `tools/list` to see the 69 available debugger functions [docs/README_CN.md:12]().
3.  **Context Injection**: The agent uses `prompts/get` (e.g., `crash_analysis`) to receive a pre-defined set of instructions and initial commands for the specific debugging task [docs/README_CN.md:14, 36-41]().

## Integration Tips

1.  **Address Parsing**: The server is flexible with address formats. You can send addresses as hex strings (`"0x401000"`), decimal strings (`"4198400"`), or even module-relative offsets if supported by the specific tool [src/utils/StringUtils.h:150-180]().
2.  **Encoding**: For large memory reads, use `base64` encoding in the `params` to reduce JSON overhead and avoid UTF-8 character escaping issues [src/handlers/MemoryHandler.cpp:45-60]().
3.  **Timeout Management**: Long-running operations like `dump.auto_unpack` may exceed standard HTTP timeouts. Ensure your client handles long-lived connections or check the `config.json` `timeout` settings [docs/README_CN.md:209-230]().
4.  **Permission Gating**: If a request returns an error code related to permissions, check the `permissions` block in `config.json`. Operations like `memory.write` or `script.execute` are often disabled by default for security [docs/README_CN.md:218-223]().

**Sources:** [src/communication/MCPHttpServer.cpp:100-140](), [src/core/PermissionChecker.cpp:20-45](), [examples/dump_demo.py:29-35]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/PluginEntry.cpp](src/PluginEntry.cpp)
- [src/business/DumpManager.cpp](src/business/DumpManager.cpp)
- [src/communication/ConnectionManager.cpp](src/communication/ConnectionManager.cpp)
- [src/communication/MCPHttpServer.cpp](src/communication/MCPHttpServer.cpp)
- [src/core/ConfigManager.cpp](src/core/ConfigManager.cpp)
- [src/core/MCPPromptRegistry.cpp](src/core/MCPPromptRegistry.cpp)
- [src/core/MethodDispatcher.cpp](src/core/MethodDispatcher.cpp)
- [src/handlers/DisassemblyHandler.cpp](src/handlers/DisassemblyHandler.cpp)
- [src/handlers/DumpHandler.cpp](src/handlers/DumpHandler.cpp)
- [src/handlers/MemoryHandler.cpp](src/handlers/MemoryHandler.cpp)
- [src/handlers/ScriptHandler.cpp](src/handlers/ScriptHandler.cpp)
- [src/handlers/ScriptHandler.h](src/handlers/ScriptHandler.h)

</details>



This page provides a comprehensive reference of domain-specific terms, architectural concepts, and technical abbreviations used throughout the `x64dbg-mcp` codebase. It is intended to bridge the gap between high-level debugger concepts and their concrete implementations.

## Core MCP Concepts

### MCP (Model Context Protocol)
The open standard used to connect AI models (like Claude) to external tools and data sources. In this project, the plugin acts as an **MCP Server**, and the AI/IDE acts as the **MCP Client**.
*   **Implementation**: `MCPHttpServer` provides the transport layer [src/communication/MCPHttpServer.cpp:216-221]().

### Tool
An executable function exposed to the LLM. Tools are defined with a JSON schema describing their parameters.
*   **Registry**: `MCPToolRegistry` [src/PluginEntry.cpp:5]().
*   **Definition**: `MCPToolDefinition` and `MCPToolParameter`.

### Resource
Static or dynamic data that the LLM can read (e.g., current registers, memory regions). Resources are identified by URIs like `debugger://state/current`.
*   **Registry**: `MCPResourceRegistry` [src/PluginEntry.cpp:6]().

### Prompt
Pre-defined templates that guide the LLM in performing complex tasks like "analyze-crash" or "unpack-binary".
*   **Registry**: `MCPPromptRegistry` [src/core/MCPPromptRegistry.cpp:6]().
*   **Logic**: `GeneratePrompt` function [src/core/MCPPromptRegistry.cpp:34-158]().

## Architectural Components

### Method Dispatcher
The central routing hub that receives JSON-RPC requests and maps them to the appropriate C++ handler functions. It also enforces the permission model.
*   **Class**: `MethodDispatcher` [src/core/MethodDispatcher.cpp:9-12]().
*   **Key Function**: `Dispatch` [src/core/MethodDispatcher.cpp:31-54]().

### Permission Checker
A security singleton that validates whether a requested operation (like writing to memory or executing a script) is allowed based on the user's `config.json`.
*   **Class**: `PermissionChecker` [src/core/PermissionChecker.cpp]().
*   **Key Functions**: `IsMethodAllowed` [src/core/MethodDispatcher.cpp:36-38](), `IsMemoryWriteAllowed` [src/core/ConfigManager.cpp:213-215]().

### SSE (Server-Sent Events)
The primary transport mechanism for real-time notifications from the debugger to the client (e.g., "breakpoint hit").
*   **Implementation**: `MCPHttpServer::BroadcastNotification` [src/communication/MCPHttpServer.cpp:227-243]().

## Code Entity Mapping

The following diagram illustrates the relationship between the Natural Language Space (the concepts an engineer thinks about) and the Code Entity Space (the actual classes and files).

### System Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSON-RPC Request"]
        B["Security Policy"]
        C["Debugger Command"]
        D["Event Notification"]
    end

    subgraph "Code Entity Space"
        A1["JSONRPCParser"]
        A2["MethodDispatcher"]
        B1["PermissionChecker"]
        B2["ConfigManager"]
        C1["DbgCmdExec"]
        C2["DebugController"]
        D1["EventCallbackHandler"]
        D2["MCPHttpServer::BroadcastNotification"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --- B2
    C --- C2
    C2 --- C1
    D --- D1
    D1 --- D2
```
**Sources:** [src/core/MethodDispatcher.cpp:31-54](), [src/core/ConfigManager.cpp:9-12](), [src/handlers/ScriptHandler.cpp:34](), [src/communication/MCPHttpServer.cpp:227-243]().

### Request Flow Entity Map
```mermaid
sequenceDiagram
    participant Client as "MCP Client (External)"
    participant Server as "MCPHttpServer"
    participant Dispatcher as "MethodDispatcher"
    participant Handler as "DumpHandler / MemoryHandler"
    participant Manager as "DumpManager / MemoryManager"
    participant SDK as "x64dbg SDK (DbgMemRead/Write)"

    Client->>Server: POST /message (JSON-RPC)
    Server->>Dispatcher: Dispatch(request)
    Dispatcher->>Handler: ExecuteMethod(params)
    Handler->>Manager: DumpModule / Read
    Manager->>SDK: DbgMemRead
    SDK-->>Manager: raw bytes
    Manager-->>Handler: processed data
    Handler-->>Dispatcher: nlohmann::json
    Dispatcher-->>Server: JSONRPCResponse
    Server-->>Client: HTTP 200 OK
```
**Sources:** [src/communication/MCPHttpServer.cpp:216-221](), [src/core/MethodDispatcher.cpp:123-147](), [src/handlers/DumpHandler.cpp:88](), [src/business/DumpManager.cpp:73]().

## Domain-Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OEP** | Original Entry Point. The actual start of a program's code after a packer has finished decompressing it. | `DumpManager::DetectOEP` [src/business/DumpManager.cpp](), `DumpHandler::DetectOEP` [src/handlers/DumpHandler.cpp:20]() |
| **Batch Request** | Multiple JSON-RPC requests sent in a single array to reduce latency. | `MethodDispatcher::DispatchBatch` [src/core/MethodDispatcher.cpp:56-72]() |
| **Context Snapshot** | A captured state of registers and basic memory at a specific point in time for comparison later. | `ContextHandler::get_snapshot` [src/PluginEntry.cpp:19]() |
| **Script Command** | A native x64dbg command (e.g., `asm`, `bp`, `mov`) executed via the plugin. | `ScriptHandler::execute` [src/handlers/ScriptHandler.cpp:15-65]() |
| **Module Query** | A string used to find a module by name, path, or base address, supporting wildcards. | `ModuleMatchesQuery` [src/business/DumpManager.cpp:174-218]() |

## Technical Abbreviations

*   **JSON-RPC**: A stateless, light-weight remote procedure call (RPC) protocol.
*   **SSE**: Server-Sent Events.
*   **PE**: Portable Executable (Windows binary format).
*   **RVA**: Relative Virtual Address (offset from the module base).
*   **GPR**: General Purpose Registers (RAX, RBX, etc.).
*   **duint**: Debugger Unsigned Integer (size-agnostic address type in x64dbg SDK).

**Sources:** [src/core/MethodDispatcher.cpp:31-54](), [src/business/DumpManager.cpp:38](), [src/handlers/RegisterHandler.h](), [src/utils/StringUtils.h]().