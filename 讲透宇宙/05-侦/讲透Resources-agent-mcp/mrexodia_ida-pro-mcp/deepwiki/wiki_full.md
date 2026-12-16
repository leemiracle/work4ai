# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a high-level introduction to `ida-pro-mcp`, a Model Context Protocol (MCP) server designed to enable LLM-assisted reverse engineering ("vibe reversing") in IDA Pro [README.md:1-8](). The system bridges natural language MCP clients (such as Claude, VS Code, and Cursor) with IDA Pro's powerful binary analysis engine, supporting both interactive GUI workflows and headless automation [README.md:14-42](), [README.md:155-163]().

For detailed installation prerequisites and client configuration generation, see [Installation and Setup](#1.1). For instructions on starting the server, security profiles, and interacting with databases, see [Basic Usage Guide](#1.2).

## Purpose and Scope

The `ida-pro-mcp` project exposes IDA Pro's rich API to AI assistants, allowing LLMs to inspect, analyze, and modify binaries securely. Key capabilities include:

- **Analysis & Disassembly**: Decompiling functions, retrieving disassembly listings, querying cross-references, and examining control flow [README.md:114-120]().
- **Database Modification**: Renaming variables and functions, updating data types, applying patches, and adding comments [README.md:116-119]().
- **Triage & Exploration**: Automated surveys of database segments, imports, strings, and functions [README.md:114-120]().
- **Advanced Operations**: Arbitrary Python execution in the IDA context and debugging controls (protected by `@unsafe` security profiles).

The server supports over 30 MCP clients via standard transport layers (stdio and HTTP/SSE) [README.md:14-44](), [README.md:155-163]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Claude["ClaudeDesktop"]
        VSCode["VSCodeCline"]
        Cursor["CursorIDE"]
        OtherClients["OtherClients"]
    end
    
    subgraph "CodeEntitySpace"
        Server["server.py"]
        IdaPlugin["ida_mcp.py"]
        IdalibSupervisor["idalib_supervisor.py"]
        IdalibServer["idalib_server.py"]
    end
    
    Claude -->|"stdio/http"| Server
    VSCode -->|"stdio/http"| Server
    Cursor -->|"stdio/http"| Server
    OtherClients -->|"stdio/http"| Server
    
    Server -->|"dispatch_proxy"| IdaPlugin
    Server -->|"idalib-mcp"| IdalibSupervisor
    IdalibSupervisor -->|"spawns worker"| IdalibServer
```

**Sources**: [README.md:1-44](), [pyproject.toml:42-46]()

## Architecture Overview

The system utilizes two primary architectural patterns to interact with IDA Pro:

1. **Proxy/Plugin Dual-Process Model (Interactive GUI)**: A lightweight proxy server (`src/ida_pro_mcp/server.py`) handles incoming MCP protocol messages over `stdio` and forwards IDA-specific operations via HTTP JSON-RPC to the IDA plugin loader (`src/ida_pro_mcp/ida_mcp.py`) running inside the IDA Pro GUI [README.md:101-105](), [pyproject.toml:42-43]().
2. **Headless Supervisor/Worker Architecture (Automation)**: For automated environments, `idalib-mcp` (`src/ida_pro_mcp/idalib_supervisor.py`) manages headless worker processes (`src/ida_pro_mcp/idalib_server.py`) using `idalib`, enabling concurrent or isolated database sessions without requiring the IDA Pro graphical interface [README.md:46-55](), [pyproject.toml:44-44]().

For detailed architectural breakdowns, see system architecture and core components.

```mermaid
graph TB
    subgraph "InteractiveMode"
        ProxyProc["server.py"]
        PluginProc["ida_mcp.py"]
        ProxyProc -->|"HTTP JSON-RPC"| PluginProc
    end
    
    subgraph "HeadlessMode"
        Supervisor["idalib_supervisor.py"]
        Worker["idalib_server.py"]
        Supervisor -->|"spawns/manages"| Worker
    end
```

**Sources**: [pyproject.toml:42-44]()

## Installation and Client Support

The project provides automated installation routines to configure supported MCP clients and set up the IDA Pro plugin loader [README.md:101-105](). Running `ida-pro-mcp --install` generates the necessary JSON configuration snippets for clients and deploys plugin files [README.md:101-105]().

For step-by-step installation instructions, environment prerequisites, `uv` configuration, and client-specific setup guides, see [Installation and Setup](#1.1).

**Sources**: [README.md:14-108]()

## Basic Usage

Once installed, the server can be launched either as an interactive companion to the IDA Pro GUI or as a headless supervisor managing database sessions [README.md:46-105](). Users interact with the AI assistant through their preferred MCP client, issuing natural language commands that translate into batch-first API calls against the active IDA database [README.md:14-42](), [README.md:114-125]().

For details on starting the server, selecting security profiles, opening IDBs, and working with tool invocation, see [Basic Usage Guide](#1.2).

**Sources**: [README.md:14-125](), [pyproject.toml:42-46]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/mcp.json](.codex-plugin/mcp.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/logo.png](.github/logo.png)
- [ida-plugin.json](ida-plugin.json)
- [src/ida_pro_mcp/installer.py](src/ida_pro_mcp/installer.py)
- [src/ida_pro_mcp/installer_data.py](src/ida_pro_mcp/installer_data.py)
- [src/ida_pro_mcp/installer_tui.py](src/ida_pro_mcp/installer_tui.py)
- [tests/test_installer_scope_messages.py](tests/test_installer_scope_messages.py)

</details>



This page guides users through the installation and initial configuration of `ida-pro-mcp`. It covers system prerequisites, the automated installation process via `src/ida_pro_mcp/installer.py`, interactive Terminal User Interface (TUI) flows via `src/ida_pro_mcp/installer_tui.py`, configuration mapping via `src/ida_pro_mcp/installer_data.py`, and client configuration generation.

For usage instructions after installation, see [Basic Usage Guide](). For architectural details about the installation system, see [MCP Proxy Server]().

## Prerequisites

The following components must be installed and configured before setting up `ida-pro-mcp`:

### Python Version

**Python 3.11 or higher** is required. IDA Pro ships with Python 3.12 by default in version 9.0+. For older IDA versions, use the `idapyswitch` utility to upgrade the Python interpreter. The installer includes robust logic inside `get_python_executable()` to detect the correct Python binary across virtual environments (checking the `VIRTUAL_ENV` environment variable) and embedded paths [src/ida_pro_mcp/installer.py:57-81]().

### IDA Pro Version

**IDA Pro 8.3 or higher** is required (version 9.0+ recommended). **IDA Free is not supported** because it does not allow third-party plugins.

| IDA Version | Support Status | Notes |
|-------------|----------------|-------|
| 9.0+ | Recommended | Ships with Python 3.12; supports headless `idalib` |
| 8.3-8.4 | Supported | May require `idapyswitch` for Python compatibility |
| 8.2 and below | Not supported | API incompatibilities |
| IDA Free (any) | Not supported | No third-party plugin support |

### Supported MCP Clients

At least one MCP client must be installed. The project supports 30+ clients across Windows, macOS, and Linux. The installer maps these to specific configuration paths and nesting structures using `CLIENT_ALIASES` and `get_global_configs()` [src/ida_pro_mcp/installer_data.py:5-187]().

For clients not auto-detected, use `--config` to generate manual configuration JSON [src/ida_pro_mcp/installer.py:178-207]().

Sources: [src/ida_pro_mcp/installer.py:57-81](), [src/ida_pro_mcp/installer_data.py:5-187]()

## Installation Process and TUI

### Headless vs. GUI Setup
For users utilizing `idalib` (IDA 9.0+) and CLI-oriented workflows like Claude Code or Codex, the headless worker/supervisor model can be configured using `.codex-plugin/mcp.json` or `.claude-plugin/plugin.json` [.codex-plugin/mcp.json:1-28](), [.claude-plugin/plugin.json:1-17]().

For standard GUI operation, execute the automated installation command from your terminal:

```bash
ida-pro-mcp --install
```

This triggers the installation routine in `installer.py`, which handles both IDA plugin deployment and MCP client configuration writes [src/ida_pro_mcp/installer.py:382-411]().

### Interactive TUI Configuration
When executed interactively, `ida-pro-mcp --install` invokes helper functions from `src/ida_pro_mcp/installer_tui.py` to prompt the user for target clients and scopes:
- `interactive_choose()`: Renders a single-selection prompt using ANSI terminal codes and raw key reading [src/ida_pro_mcp/installer_tui.py:99-133]().
- `interactive_select()`: Renders a multi-selection checklist allowing users to target multiple MCP clients simultaneously [src/ida_pro_mcp/installer_tui.py:136-180]().

### Installation Data Flow
The following diagram illustrates how natural language client choices are resolved to precise filesystem paths and configuration schema requirements via `installer_data.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ClientName["Client: 'VS Code'"]
        Platform["OS: Windows/macOS/Linux"]
    end

    subgraph "CodeEntitySpace_installer_data_py"
        Aliases["CLIENT_ALIASES<br/>(Maps 'vscode' to 'VS Code')"]
        GlobalConfigs["get_global_configs()<br/>(Returns OS-specific paths)"]
        SpecialJSON["GLOBAL_SPECIAL_JSON_STRUCTURES<br/>(Defines nesting: 'mcp' -> 'servers')"]
    end

    ClientName --> Aliases
    Platform --> GlobalConfigs
    Aliases --> GlobalConfigs
    GlobalConfigs --> Path["Path: %APPDATA%/Code/User/settings.json"]
    Path --> SpecialJSON
    SpecialJSON --> ConfigUpdate["Atomic Update via<br/>_write_config_file()"]
```

Sources: [src/ida_pro_mcp/installer.py:382-411](), [src/ida_pro_mcp/installer_data.py:5-60](), [src/ida_pro_mcp/installer_tui.py:99-180]()

## IDA Plugin Deployment

The installer deploys the plugin loader and package directory to the standard IDA user plugins directory [src/ida_pro_mcp/installer.py:319-366]().

### File Locations

| Platform | Plugin Directory |
|----------|------------------|
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\plugins\` |
| macOS | `~/.idapro/plugins/` |
| Linux | `~/.idapro/plugins/` |

**Deployed Components:**
- `ida_mcp.py` - Plugin loader script [src/ida_pro_mcp/installer.py:36]()
- `ida_mcp/` - Plugin package directory containing the server and API implementations [src/ida_pro_mcp/installer.py:35]()

### Symlink vs Copy Behavior

To support live development and hot-reloading, the installation routine first attempts to deploy components as symbolic links, falling back to recursive copying if `OSError` is encountered [src/ida_pro_mcp/installer.py:341-366]().

```mermaid
graph TD
    Start["install_ida_plugin()"]
    Start --> CheckSource["Verify source files exist<br/>installer.py:41-48"]
    
    CheckSource -->|"Found"| CreateDir["Create plugins dir<br/>os.makedirs<br/>installer.py:319"]
    
    CreateDir --> CheckLoader["Check loader path<br/>os.path.realpath()<br/>installer.py:331-335"]
    CheckLoader -->|"Needs update"| RemoveOldLoader["Remove old loader<br/>os.remove<br/>installer.py:337-338"]
    
    RemoveOldLoader --> TrySymlinkLoader["os.symlink(loader_source)<br/>installer.py:341"]
    TrySymlinkLoader -->|"OSError"| CopyLoader["shutil.copy()<br/>installer.py:344"]
    
    CheckLoader --> CheckPkg["Check package path<br/>os.path.realpath()<br/>installer.py:348-352"]
    
    CheckPkg -->|"Needs update"| RemoveOldPkg["Remove old package<br/>shutil.rmtree<br/>installer.py:354-360"]
    
    RemoveOldPkg --> TrySymlinkPkg["os.symlink(pkg_source)<br/>installer.py:363"]
    TrySymlinkPkg -->|"OSError"| CopyPkg["shutil.copytree()<br/>installer.py:366"]
```

Sources: [src/ida_pro_mcp/installer.py:35-48](), [src/ida_pro_mcp/installer.py:319-366]()

## MCP Client Configuration

The `generate_mcp_config()` function builds the client-specific JSON or TOML payload required to register `ida-pro-mcp` [src/ida_pro_mcp/installer.py:137-175]().

### Configuration Structures

**stdio Transport (Default):**
The client spawns the server as a local subprocess using the interpreter path resolved by `get_python_executable()` [src/ida_pro_mcp/installer.py:138-154]().
```json
{
  "command": "/path/to/python",
  "args": ["/path/to/server.py"]
}
```

**HTTP / SSE Transports:**
Used for remote or decoupled setups communicating over a TCP endpoint. Transports are normalized via `normalize_transport_url()` [src/ida_pro_mcp/installer.py:114-124]().
```json
{
  "type": "sse",
  "url": "http://127.0.0.1:13337/sse"
}
```

### Environment Forwarding
Because MCP clients often launch subprocesses in a sanitized environment, `copy_python_env()` explicitly forwards critical interpreter configuration variables (`PYTHONHOME`, `PYTHONPATH`, `PYTHONSAFEPATH`, `PYTHONPLATLIBDIR`, `PYTHONPYCACHEPREFIX`, `PYTHONNOUSERSITE`, and `PYTHONUSERBASE`) [src/ida_pro_mcp/installer.py:84-103]().

### Atomic Configuration Updates
All client configuration files are updated atomically. Changes are written to a temporary file via `tempfile` and swapped into place using `os.replace()` to prevent JSON corruption during abrupt process termination [src/ida_pro_mcp/installer.py:241-257]().

Sources: [src/ida_pro_mcp/installer.py:84-175](), [src/ida_pro_mcp/installer.py:241-257]()

## Uninstallation

To remove the deployed plugin components and clean up registered entries from all detected client configuration files, run [src/ida_pro_mcp/installer.py:413-417]():

```bash
ida-pro-mcp --uninstall
```

Sources: [src/ida_pro_mcp/installer.py:413-417]()

---

# Page: Basic Usage Guide

# Basic Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [profiles/readonly.txt](profiles/readonly.txt)
- [profiles/triage.txt](profiles/triage.txt)
- [src/ida_pro_mcp/ida_mcp/profile.py](src/ida_pro_mcp/ida_mcp/profile.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_profile.py](src/ida_pro_mcp/ida_mcp/tests/test_profile.py)

</details>



## Purpose and Scope

This page covers the core operational workflows for `ida-pro-mcp`: starting the MCP server via either the legacy IDA GUI plugin or the modern headless `idalib-mcp` supervisor/worker topology, opening databases, configuring security profiles via whitelist mechanisms, and routing requests from standard MCP clients through the proxy architecture.

---

## Starting the Server

The server can be initiated in two distinct modes: the interactive IDA Pro GUI plugin (`ida_mcp.py`) or the headless backend (`idalib-mcp`) powered by `idalib`.

### GUI Plugin Activation

In interactive IDA sessions, the MCP plugin runs an embedded HTTP/SSE server inside the IDA process [src/ida_pro_mcp/ida_mcp.py:195-235](). 

- **Keyboard Shortcut / Menu**: Triggered via `Ctrl+Alt+M` (Windows/Linux) or `Ctrl+Option+M` (macOS), or through **Edit → Plugins → MCP** [README.md:81]().
- **Startup Logic**: The `MCP.run()` method manages hot-reloading by stopping existing instances, unregistering netnode states, and executing a port-scanning loop from port `13337` upwards [src/ida_pro_mcp/ida_mcp.py:195-235]().

```mermaid
sequenceDiagram
    autonumber
    participant User as "User"
    participant IDA as "IDA Pro (Main Thread)"
    participant Loader as "ida_mcp.py (MCP Class)"
    participant Server as "zeromcp.McpServer"

    User->>IDA: "Press Ctrl+Alt+M"
    IDA->>Loader: "run(arg)"
    Note over Loader: "Check self.mcp running state"
    alt "Server Active"
        Loader->>Server: "stop()"
    end
    loop "Port Search (13337 to 13437)"
        Loader->>Server: "serve(host, port)"
        Server-->>Loader: "Bind Status / OSError"
    end
    Loader->>User: "Print Config URL / config.html"
```

**Sources**: [src/ida_pro_mcp/ida_mcp.py:195-235](), [README.md:81-82]()

### Headless Activation (`idalib-mcp`)

For automated environments or CLI usage, the headless worker model runs independently of the IDA GUI [README.md:163-165](). It requires `idalib` to be activated globally via the environment setup scripts [README.md:57-62]().

---

## Security Profiles and Tool Whitelisting

To restrict the tools exposed to an LLM, `ida-pro-mcp` supports text-based profile files parsed by `src/ida_pro_mcp/ida_mcp/profile.py` [src/ida_pro_mcp/ida_mcp/profile.py:1-5](). Profiles contain one tool name per line, ignoring comments (`#`) and whitespace [src/ida_pro_mcp/ida_mcp/profile.py:11-19]().

### Built-in Profiles

- **Read-Only (`profiles/readonly.txt`)**: Exposes analysis tools that never mutate the IDB (decompilation, disassembly, xrefs, reads) [profiles/readonly.txt:1-5]().
- **Triage (`profiles/triage.txt`)**: A minimal starter set for first-pass binary assessment: enumeration, decompilation, and xref tracking [profiles/triage.txt:1-5]().

### Profile Enforcement

The `apply_profile()` function filters the registered tool dictionary in-place against a parsed whitelist while preserving protected management routines [src/ida_pro_mcp/ida_mcp/profile.py:36-53]().

**Sources**: [src/ida_pro_mcp/ida_mcp/profile.py:1-53](), [profiles/readonly.txt:1-5](), [profiles/triage.txt:1-5]()

---

## Interacting with MCP Clients

The `ida-pro-mcp` executable functions as an MCP proxy (`server.py`) that bridges external MCP clients (such as Claude Code, Cursor, or Cline) to the running IDA server instance [README.md:15-37]().

### Proxy Dispatch and Request Routing

Client JSON-RPC requests hit the proxy server, which dispatches initialization locally and forwards tool calls to the active IDA instance over HTTP [src/ida_pro_mcp/server.py:127-165]().

```mermaid
graph TD
    Client["MCP Client"] -->|"JSON-RPC"| ProxyServer["server.py (dispatch_proxy)"]
    ProxyServer -->|"initialize / notifications"| LocalHandler["Local McpServer Instance"]
    ProxyServer -->|"tools/list & tools/call"| HttpForward["HTTP POST /mcp"]
    HttpForward --> IdaPlugin["ida_mcp.py / idalib_server.py"]
    IdaPlugin --> ProfileFilter["profile.py (apply_profile)"]
    ProfileFilter --> ToolRegistry["rpc.py Registry"]
```

**Sources**: [src/ida_pro_mcp/server.py:90-113](), [src/ida_pro_mcp/server.py:127-165]()

### Transport Modes

1.  **Standard Mode (`stdio`)**: The default communication mode for local IDE integrations and CLI agents [README.md:15-37]().
2.  **HTTP / SSE Mode**: Used for web clients or remote debugging configurations via `--transport` arguments [README.md:160-161]().

**Sources**: [README.md:15-37](), [README.md:160-161]()

---

## Configuration and Management Utilities

The CLI package exposes maintenance flags for setup and verification:
- `ida-pro-mcp --install`: Runs the interactive TUI wizard to configure client JSON files and install plugins [README.md:78-79]().
- `ida-pro-mcp --config`: Prints client-specific JSON configuration snippets [README.md:38]().

**Sources**: [README.md:38](), [README.md:78-79](), [src/ida_pro_mcp/server.py:31-44]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ida_pro_mcp/server.py](src/ida_pro_mcp/server.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the `ida-pro-mcp` system architecture, explaining how the proxy/plugin dual-process model, headless supervisor/worker topology, MCP protocol integration, thread synchronization, and security layers fit together to enable LLM-assisted reverse engineering in IDA Pro.

For detailed technical explanations, see the child pages:
- **Dual-Process Model** ([Dual-Process Model](#2.1)) — Details the proxy server and IDA plugin architecture, why it exists, and HTTP JSON-RPC communication.
- **MCP Protocol Integration** ([MCP Protocol Integration](#2.2)) — Covers transport modes (stdio, streamable-http, SSE), the `zeromcp` library, and schema generation.
- **Thread Synchronization** ([Thread Synchronization](#2.3)) — Explains `@idasync`, `@tool_timeout`, main-thread pumping, and timeout/cancellation handling.
- **Request Flow** ([Request Flow](#2.4)) — Traces a request from an MCP client through proxy/supervisor to the plugin or worker and back.
- **Instance Discovery and Security** ([Instance Discovery and Security](#2.5)) — Covers host-local discovery registry, instance adoption, CORS, and DNS-rebinding guards.

**Sources:** [src/ida_pro_mcp/server.py:1-114](), [README.md:1-55]()

## Architectural Overview

The system separates MCP protocol management from IDA Pro's single-threaded runtime environment using a dual-process model or a headless supervisor/worker topology. This isolates external client connections from internal SDK calls.

### Proxy and IDA Plugin Dual-Process Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace["MCP Client Space"]
        Client[""Claude / Cursor (stdio)""]
    end

    subgraph CodeEntitySpace["Proxy and IDA Plugin Processes"]
        ProxyEntry[""server.py: main()""]
        DispatchProxy[""server.py: dispatch_proxy()""]
        ProxyToIda[""server.py: _proxy_to_ida()""]
        
        PluginLoader[""ida_mcp.py: PLUGIN_ENTRY""]
        HttpHandler[""http.py: IdaMcpHttpRequestHandler""]
        RpcRegistry[""rpc.py: MCP_SERVER""]
        SyncLayer[""sync.py: idasync()""]
        
        Client -->|"stdio JSON-RPC"| DispatchProxy
        DispatchProxy -->|"HTTP POST /mcp"| ProxyToIda
        ProxyToIda -->|"HTTP"| HttpHandler
        HttpHandler --> RpcRegistry
        RpcRegistry --> SyncLayer
        SyncLayer -->|"execute_sync()"| IDACore[""IDA Pro Main Thread""]
    end
```

**Sources:** [src/ida_pro_mcp/server.py:1-167](), [src/ida_pro_mcp/ida_mcp/sync.py:185-212](), [src/ida_pro_mcp/ida_mcp/http.py:96-144]()

### Headless Supervisor and Worker Topology

```mermaid
graph TB
    subgraph ClientSpace["MCP Client"]
        MCPClient[""MCP Client (stdio / SSE)""]
    end

    subgraph SupervisorSpace["Headless Supervisor & Workers"]
        Supervisor[""idalib_supervisor.py: Supervisor""]
        WorkerSession[""idalib_supervisor.py: WorkerSession""]
        SessionMgr[""idalib_session_manager.py: idb_open()""]
        Worker[""idalib_server.py: Worker Process""]
        
        MCPClient -->|"Request"| Supervisor
        Supervisor -->|"Route"| WorkerSession
        WorkerSession -->|"Manage"| SessionMgr
        SessionMgr -->|"Spawn"| Worker
    end
```

**Sources:** [README.md:46-55]()

## Sub-Topic Summary

### Dual-Process Model
The architecture isolates the MCP protocol client handler (running in a standard Python process via `server.py`) from the graphical IDA Pro instance running the `ida_mcp.py` plugin [src/ida_pro_mcp/server.py:1-167](). Communication between them occurs over local HTTP JSON-RPC. For details, see [Dual-Process Model](#2.1).

**Sources:** [src/ida_pro_mcp/server.py:1-167]()

### MCP Protocol Integration
MCP support is implemented using a vendored lightweight library (`zeromcp`) handling transport layers like `stdio`, streamable HTTP, and SSE [src/ida_pro_mcp/ida_mcp/zeromcp/](). It handles JSON-RPC method dispatch and tool registration schemas. For details, see [MCP Protocol Integration](#2.2).

**Sources:** [src/ida_pro_mcp/server.py:127-167]()

### Thread Synchronization
Because IDA Pro's API is strictly single-threaded, all tool executions must be safely bounced onto the main thread. This is managed via the `@idasync` and `@tool_timeout` decorators in `sync.py` [src/ida_pro_mcp/ida_mcp/sync.py:185-212](). For details, see [Thread Synchronization](#2.3).

**Sources:** [src/ida_pro_mcp/ida_mcp/sync.py:185-212]()

### Request Flow
Requests flow from external LLM clients through stdio into `server.py`'s `dispatch_proxy()` [src/ida_pro_mcp/server.py:127-167](), across HTTP to the IDA plugin's `IdaMcpHttpRequestHandler` [src/ida_pro_mcp/ida_mcp/http.py:96-144](), through `rpc.py` dispatch, synchronized via `sync.py`, and executed by API modules. For details, see [Request Flow](#2.4).

**Sources:** [src/ida_pro_mcp/server.py:127-167](), [src/ida_pro_mcp/ida_mcp/http.py:96-144](), [src/ida_pro_mcp/ida_mcp/sync.py:185-212]()

### Instance Discovery and Security
Local instances are tracked using discovery registries (`discovery.py`), protecting endpoints with CORS policies, DNS-rebinding guards (`_host_header_allowed_for_bind`), and unsafe tool gating [src/ida_pro_mcp/ida_mcp/discovery.py](). For details, see [Instance Discovery and Security](#2.5).

**Sources:** [src/ida_pro_mcp/server.py:47-55]()

---

# Page: Dual-Process Model

# Dual-Process Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp.py](src/ida_pro_mcp/ida_mcp.py)
- [src/ida_pro_mcp/server.py](src/ida_pro_mcp/server.py)

</details>



## Purpose and Scope

This document details the dual-process architecture of `ida-pro-mcp`, where a standalone Python proxy server (`server.py`) [src/ida_pro_mcp/server.py:1-211]() communicates with an HTTP-based JSON-RPC server embedded inside the IDA Pro plugin (`ida_mcp.py`) [src/ida_pro_mcp/ida_mcp.py:1-220](). This design decouples Model Context Protocol (MCP) transport handling and client lifecycle management from IDA Pro's specialized runtime environment, ensuring API stability, preventing deadlocks, and allowing multiple client connections.

## Architecture Overview

The system runs across two isolated process spaces:

1. **Proxy Server Process**: A standalone Python process running `server.py` [src/ida_pro_mcp/server.py:1-211](). It terminates standard input/output (stdio) or Server-Sent Events (SSE) connections from MCP clients (such as Claude Desktop or Cursor), manages instance discovery, and acts as an intelligent HTTP gateway.
2. **IDA Pro Process**: Hosts the `MCP` plugin implementation in `ida_mcp.py` [src/ida_pro_mcp/ida_mcp.py:1-220](), running an embedded `McpServer` instance via HTTP to process tool calls and resource reads against active database sessions (`IDB`).

### Process Communication and Dispatch Architecture

The following diagram maps the natural language roles to concrete code entities, illustrating how an MCP request travels from the client through proxy dispatch routines into the IDA Pro plugin environment.

```mermaid
graph TB
    subgraph "Proxy_Process"
        Client["MCPClient"] -->|"stdio/SSE"| ServerMain["server.py: McpServer"]
        ServerMain -->|"dispatch()"| DispatchProxy["server.py: dispatch_proxy()"]
        DispatchProxy -->|"Instance discovery"| Discovery["discovery.py: discover_instances()"]
        DispatchProxy -->|"HTTP POST /mcp"| HTTPClient["server.py: _proxy_to_ida()"]
    end
    
    subgraph "IDA_Pro_Process"
        PluginRun["ida_mcp.py: MCP.run()"] -->|"Register endpoint"| RegInst["discovery.py: register_instance()"]
        PluginRun -->|"Serve requests"| HTTPServer["ida_mcp.py: McpServer"]
        HTTPServer -->|"Route handler"| RequestHandler["server.py: McpHttpRequestHandler"]
        RequestHandler -->|"Dispatch RPC"| ToolsRegistry["rpc.py: McpRpcRegistry"]
    end
    
    HTTPClient -->|"http.client.HTTPConnection"| HTTPServer
```

Sources: [src/ida_pro_mcp/server.py:62-167](), [src/ida_pro_mcp/ida_mcp.py:195-220](), [src/ida_pro_mcp/ida_mcp/discovery.py:54-175]()

## Proxy Server (`server.py`)

The proxy server acts as the primary daemon interacting with external MCP hosts. It intercepts incoming JSON-RPC requests via `dispatch_proxy` [src/ida_pro_mcp/server.py:127-167]() and conditionally routes them.

### `dispatch_proxy` Routing Logic

| JSON-RPC Method | Processing Location | Implementation Details |
| :--- | :--- | :--- |
| `initialize` | Proxy Local | Handled locally via `dispatch_original` [src/ida_pro_mcp/server.py:134-135]() |
| `notifications/*` | Proxy Local | Handled locally via `dispatch_original` [src/ida_pro_mcp/server.py:136-137]() |
| Tool Calls / Resources | IDA Pro Remote | Forwarded via `_proxy_to_ida` over HTTP [src/ida_pro_mcp/server.py:90-114]() |

When forwarding requests, `_proxy_to_ida` establishes an `http.client.HTTPConnection` [src/ida_pro_mcp/server.py:97]() to the target IDA instance, transmitting serialized JSON-RPC payloads along with preservation headers such as `Mcp-Session-Id` and `EXTERNAL_BASE_HEADER` [src/ida_pro_mcp/server.py:76-87]().

Sources: [src/ida_pro_mcp/server.py:76-167]()

## IDA Pro Plugin (`ida_mcp.py`)

The IDA Pro side is initialized via `ida_mcp.py` [src/ida_pro_mcp/ida_mcp.py:1-220](), which integrates into IDA's plugin loading sequence and manages netnode-backed persistence.

### Lifecycle and Hot-Reloading

To support iterative development without restarting IDA Pro, the plugin features an explicit hot-reload mechanism via `unload_package` [src/ida_pro_mcp/ida_mcp.py:83-92](). When the plugin is re-invoked, `unload_package` sweeps `sys.modules` to purge stale package references before re-importing current modules.

```mermaid
stateDiagram-v2
    state "Idle State" as Idle
    state "Reloading Package" as Reloading {
        [*] --> UnloadMods: "unload_package('ida_mcp')"
        UnloadMods --> ClearSys: "Purge sys.modules"
    }
    state "Active Server" as Active {
        [*] --> BindPort: "Bind TCP Port (13337+)"
        BindPort --> RegisterInst: "discovery.register_instance()"
        RegisterInst --> ServeHTTP: "McpServer.serve()"
    }

    Idle --> Reloading: "User triggers MCP.run()"
    Reloading --> Active: "Re-import and initialize"
    Active --> Idle: "Plugin unload / Close database"
```

Sources: [src/ida_pro_mcp/ida_mcp.py:83-92](), [src/ida_pro_mcp/ida_mcp.py:195-220]()

## Communication Protocol and Error Handling

Communication between the proxy and the IDA plugin occurs over HTTP using JSON-RPC 2.0 payloads.

1. **Session Propagation**: `_get_proxy_request_headers` extracts session tokens (`Mcp-Session-Id`) from incoming client requests so that stateful client sessions are maintained across the proxy boundary [src/ida_pro_mcp/server.py:76-87]().
2. **Failure Handling**: If the IDA plugin is not running or unreachable, `dispatch_proxy` catches the connection error and returns a formatted JSON-RPC error response with guidance on how to launch the server inside IDA Pro via shortcut keys (`Ctrl+Alt+M` or `Ctrl+Option+M`) [src/ida_pro_mcp/server.py:141-164]().
3. **Security Boundaries**: Default communication is bound to loopback (`127.0.0.1`) [src/ida_pro_mcp/server.py:57](), and proxied file downloads are safely funneled through `_proxy_output_download` [src/ida_pro_mcp/server.py:116-125]().

Sources: [src/ida_pro_mcp/server.py:57-125](), [src/ida_pro_mcp/server.py:141-164]()

---

# Page: MCP Protocol Integration

# MCP Protocol Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/http.py](src/ida_pro_mcp/ida_mcp/http.py)
- [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py](src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py)
- [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py](src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py)
- [tests/_mcp_spec_support.py](tests/_mcp_spec_support.py)
- [tests/test_jsonrpc_union_params.py](tests/test_jsonrpc_union_params.py)
- [tests/test_mcp_spec_endpoints.py](tests/test_mcp_spec_endpoints.py)
- [tests/test_mcp_spec_envelope.py](tests/test_mcp_spec_envelope.py)
- [tests/test_mcp_spec_schema_generation.py](tests/test_mcp_spec_schema_generation.py)
- [tests/test_mcp_spec_tools_list.py](tests/test_mcp_spec_tools_list.py)

</details>



The Model Context Protocol (MCP) integration in `ida-pro-mcp` is implemented via a dual-process architecture. While the proxy server handles high-level MCP lifecycle and dynamic tool generation, the core protocol logic within IDA Pro is powered by `zeromcp`, a custom lightweight implementation of MCP over JSON-RPC, supporting multiple transport layers including stdio, HTTP, and Server-Sent Events (SSE).

## Transport Layer Implementation

The `zeromcp` library (vendored in `src/ida_pro_mcp/ida_mcp/zeromcp`) provides the foundational transport and protocol logic [src/ida_pro_mcp/ida_mcp/zeromcp/__init__.py:1-11](). It supports traditional MCP stdio communication for local CLI tools and an HTTP/SSE stack for the IDA Pro plugin.

### SSE and HTTP Transport
In the IDA Pro plugin, the MCP server uses `McpHttpRequestHandler` to manage incoming requests. Real-time updates and tool notifications are pushed to clients using Server-Sent Events (SSE).

Title: MCP Transport and Dispatch Flow
```mermaid
graph TD
    subgraph "Code Entity Space: zeromcp/mcp.py"
        Handler["McpHttpRequestHandler"]
        SSEConn["_McpSseConnection"]
        Registry["McpRpcRegistry"]
        Server["McpServer"]
    end

    Client["MCP Client (e.g. Claude Desktop)"] -- "POST /mcp (JSON-RPC)" --> Handler
    Client -- "GET /sse" --> Handler
    Handler -- "Registers session" --> SSEConn
    Handler -- "Dispatches to" --> Registry
    Registry -- "Tool Result" --> Handler
    Handler -- "HTTP 200 OK" --> Client
    
    Server -- "manages" --> Registry
    Registry -.->|"Async Event"| SSEConn
    SSEConn -.->|"event: message"| Client
```

*   **`McpHttpRequestHandler`**: Manages the HTTP lifecycle, including security checks via `_check_api_request` [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:284-303](). It handles POST requests to `/mcp` by reading the JSON-RPC body and dispatching to the RPC registry [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:316-321]().
*   **`_McpSseConnection`**: Encapsulates a single client session, generating a unique `session_id` [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:46-46]() and formatting data into the `event: type\ndata: content\n\n` SSE format [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:60-68]().
*   **CORS Policy**: The plugin implements a configurable CORS policy (unrestricted, local, or direct) via `get_cors_policy` to protect the IDA Pro RPC endpoint [src/ida_pro_mcp/ida_mcp/http.py:80-90]().

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:42-71](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:284-321](), [src/ida_pro_mcp/ida_mcp/http.py:80-109]()

## JSON-RPC Registry and Dispatch

The `McpRpcRegistry` in `zeromcp` is the central dispatcher for all MCP tools and resources. It extends the base JSON-RPC registry with MCP-specific error handling.

| Component | File Reference | Responsibility |
| :--- | :--- | :--- |
| `JsonRpcRegistry` | [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:107-109]() | Base class for method registration and dispatch. |
| `McpRpcRegistry` | [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:32-40]() | Specialized registry that maps `McpToolError` to MCP-specific error code `-32000`. |
| `JsonRpcError` | [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:11-15]() | TypedDict defining the structure of a JSON-RPC error response. |

### Protocol Compliance
The implementation undergoes extensive end-to-end testing to ensure compliance with the MCP specification, including:
*   **Initialization**: Echoing server info and protocol versions [tests/test_mcp_spec_endpoints.py:20-59]().
*   **Discovery**: Listing tools, prompts, and resources with valid JSON schemas [tests/test_mcp_spec_tools_list.py:115-177]().
*   **Envelope**: Correct `jsonrpc: "2.0"` fields and ID echoing [tests/test_mcp_spec_envelope.py:36-58]().

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:32-40](), [tests/test_mcp_spec_endpoints.py:1-59](), [tests/test_mcp_spec_envelope.py:1-58]()

## Output Size Limiting and Truncation
To prevent overwhelming LLM context windows or hitting transport limits, the protocol implementation includes an output limiting system.

1.  **Thresholds**: If a tool response exceeds `OUTPUT_LIMIT_MAX_CHARS`, it is cached in memory.
2.  **Truncation**: The response is replaced with a truncated preview. The truncation logic is verified to ensure `structuredContent` still validates against the tool's `outputSchema` [tests/test_mcp_spec_truncation.py:93-96]().
3.  **Metadata**: Metadata is added to the response via `_meta.ida_mcp`, including a `download_url` derived from headers like `X-Forwarded-Prefix` [tests/test_mcp_spec_truncation.py:161-190]().

Sources: [tests/test_mcp_spec_truncation.py:37-69](), [tests/test_mcp_spec_truncation.py:93-190](), [src/ida_pro_mcp/ida_mcp/http.py:162-190]()

## Multi-Instance Proxying and Discovery

The MCP integration supports an architecture where one IDA instance can act as a gateway to others.

Title: Proxy Request and Base URL Derivation
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["ReverseEngineer"]
        Proxy["McpProxyServer"]
    end

    subgraph "Code Entity Space: zeromcp/mcp.py"
        Derive["_derive_external_base_url()"]
        Normalize["_normalize_external_base_url()"]
        FwdHeader["_parse_forwarded_header()"]
    end

    User -- "POST /mcp" --> Proxy
    Proxy -- "Adds X-Forwarded headers" --> Derive
    Derive -- "Calls" --> FwdHeader
    Derive -- "Calls" --> Normalize
    Normalize -- "Returns sanitized URL" --> User
```

*   **External Base URL**: The system derives the external base URL from headers like `X-Forwarded-Host`, `Forwarded`, or the custom `X-IDA-MCP-External-Base` to ensure `download_url` links are reachable by the client even when behind a proxy [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:200-241]().
*   **Forwarding logic**: The `server.py` component handles the physical proxying of requests to specific IDA instances, ensuring headers like `EXTERNAL_BASE_HEADER` are preserved [tests/test_server_transport.py:70-95]().

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:200-241](), [tests/test_server_transport.py:70-95]()

## Safety and Configuration

The MCP integration includes security measures to prevent unauthorized access and DNS rebinding.

1.  **Host Validation**: `_host_header_allowed_for_bind` rejects Host headers that do not match the loopback address when the server is bound to a loopback host, mitigating DNS rebinding attacks [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:114-127]().
2.  **Origin Policy**: `_origin_allowed_by_policy` validates the `Origin` header against the `cors_allowed_origins` policy, supporting wildcards or specific lists [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:74-84]().
3.  **Tool Filtering**: The `handle_enabled_tools` function dynamically modifies the `McpRpcRegistry` based on user configuration stored in IDA netnodes [src/ida_pro_mcp/ida_mcp/http.py:51-74]().
4.  **CORS Enforcement**: `IdaMcpHttpRequestHandler` updates the server's CORS settings based on the `cors_policy` netnode value (unrestricted, local, or direct) [src/ida_pro_mcp/ida_mcp/http.py:101-109]().

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:74-127](), [src/ida_pro_mcp/ida_mcp/http.py:51-109](), [tests/test_browser_transport_guards.py:64-119]()

---

# Page: Thread Synchronization

# Thread Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/stress_search_cancellation.py](scripts/stress_search_cancellation.py)
- [src/ida_pro_mcp/ida_mcp/mainthread.py](src/ida_pro_mcp/ida_mcp/mainthread.py)
- [src/ida_pro_mcp/ida_mcp/sync.py](src/ida_pro_mcp/ida_mcp/sync.py)
- [src/ida_pro_mcp/worker_lifecycle.py](src/ida_pro_mcp/worker_lifecycle.py)
- [tests/test_mainthread_pump.py](tests/test_mainthread_pump.py)
- [tests/test_worker_lifecycle.py](tests/test_worker_lifecycle.py)

</details>



This page details the thread synchronization architecture that guards IDA Pro's single-threaded API. It covers the decorator system (`@idasync`, `@tool_timeout`), the main-thread pump used in headless (`idalib`) execution modes (`MainThreadPump`), and the timeout/cancellation mechanisms that prevent UI lockups and handle MCP client cancellations.

---

## IDA Pro's Threading Model & Synchronization

IDA Pro's API is strictly single-threaded and must be invoked from the main GUI thread or the dedicated idalib main thread. Background threads (serving HTTP/SSE or stdio transport requests) cannot directly call IDA SDK functions.

To bridge background request threads to the main IDA thread, the synchronization layer uses `idaapi.execute_sync()` [src/ida_pro_mcp/ida_mcp/sync.py:157](), combined with request queues, batch mode management (`idc.batch`), and a re-entrancy call stack guard (`call_stack`) [src/ida_pro_mcp/ida_mcp/sync.py:76]().

### Request Marshaling and Synchronization
Title: Request Marshaling and Synchronization
```mermaid
graph TD
    Client[""MCP Client""]
    BGThread[""Background Thread<br/>(MCP Request)""]
    IdasyncDec[""@idasync Decorator""]
    SyncWrapper[""_sync_wrapper()""]
    ExecuteSync[""idaapi.execute_sync()<br/>(MFF_WRITE)""]
    MainThread[""IDA Main Thread<br/>runned() callback""]
    IDASDK[""IDA SDK APIs""]
    Queue[""queue.Queue()<br/>(res_container)""]

    Client -->|"JSON-RPC Request"| BGThread
    BGThread -->|"Call API Function"| IdasyncDec
    IdasyncDec -->|"Wrap with timeout"| SyncWrapper
    SyncWrapper -->|"Schedule execution"| ExecuteSync
    ExecuteSync -->|"Switch to"| MainThread
    MainThread -->|"Execute"| IDASDK
    IDASDK -->|"Return result"| MainThread
    MainThread -->|"Put result/error"| Queue
    Queue -->|"Get result"| SyncWrapper
    SyncWrapper -->|"Return/Raise"| BGThread
    BGThread -->|"JSON Response"| Client
```
Sources: [src/ida_pro_mcp/ida_mcp/sync.py:96-161]()

---

## The Decorator System (`@idasync` & `@tool_timeout`)

The API exposes decorators in `sync.py` to enforce thread safety, batch execution, and timeout tracking.

### Core Decorator Functions and State
- **`_sync_wrapper`**: Manages re-entrancy via `call_stack` (`queue.LifoQueue`), enables batch mode via `idc.batch(1)`, and dispatches execution via `idaapi.execute_sync()` [src/ida_pro_mcp/ida_mcp/sync.py:96-161]().
- **`get_tool_deadline()`**: Returns the monotonic deadline for the current tool call from thread-local storage (`_deadline_state`), allowing iterative tools to self-monitor [src/ida_pro_mcp/ida_mcp/sync.py:56-64]().
- **`get_pre_call_batch()`**: Exposes the pre-call batch state via `_sync_state` so decorated tools can preserve caller state across deferred asynchronous operations [src/ida_pro_mcp/ida_mcp/sync.py:85-94]().

| Feature | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Call Stack Guard** | `call_stack` | Prevents re-entrant sync calls on the same thread using `queue.LifoQueue` [src/ida_pro_mcp/ida_mcp/sync.py:76]() |
| **Batch Mode State** | `_sync_state` | Tracks pre-call batch settings via `threading.local()` [src/ida_pro_mcp/ida_mcp/sync.py:82-94]() |
| **Tool Deadline** | `_deadline_state` | Stores monotonic deadlines for timeout enforcement [src/ida_pro_mcp/ida_mcp/sync.py:49-64]() |
| **Timeout Configuration** | `_get_tool_timeout_seconds()` | Reads `IDA_MCP_TOOL_TIMEOUT_SEC` env variable (default: `60.0s`) [src/ida_pro_mcp/ida_mcp/sync.py:42-73]() |

Sources: [src/ida_pro_mcp/ida_mcp/sync.py:42-161]()

---

## Headless Main-Thread Pump (`MainThreadPump`)

In headless (`idalib`) execution mode, there is no native IDA GUI event loop. Consequently, `idaapi.execute_sync()` posted from secondary threads is never dispatched. To solve this, `MainThreadPump` in `src/ida_pro_mcp/ida_mcp/mainthread.py` provides a job queue where the main thread parks and drains submitted callables [src/ida_pro_mcp/ida_mcp/mainthread.py:1-7]().

### Main-Thread Pump Architecture
Title: Headless Main-Thread Pump Job Flow
```mermaid
graph TD
    WorkerThread[""Background Worker Thread<br/>(HTTP / RPC Handler)""]
    PumpSubmit[""MainThreadPump.submit()""]
    JobQueue[""queue.Queue[_Job]<br/>(_queue)""]
    MainThreadRun[""MainThreadPump.run()<br/>(IDA Main Thread)""]
    JobRun[""_Job.run()""]
    DoneEvent[""threading.Event<br/>(job.done)""]

    WorkerThread -->|"Submit callable"| PumpSubmit
    PumpSubmit -->|"Enqueue job"| JobQueue
    MainThreadRun -->|"Get job"| JobQueue
    MainThreadRun -->|"Execute"| JobRun
    JobRun -->|"Set done & return"| DoneEvent
    DoneEvent -->|"Unblock waiter"| PumpSubmit
```
Sources: [src/ida_pro_mcp/ida_mcp/mainthread.py:44-154]()

### Key Classes in `mainthread.py`
- **`MainThreadPump`**: Manages the queue of tasks, worker thread identification via `on_main_thread()`, and watchdog timeout handling via `PumpBusyError` [src/ida_pro_mcp/ida_mcp/mainthread.py:44-154]().
- **`_Job`**: Encapsulates a callable, execution label, result storage, error capturing, and completion event [src/ida_pro_mcp/ida_mcp/mainthread.py:22-42]().
- **`PumpBusyError`**: Raised when a job does not reach the main thread before its configured timeout, indicating the IDA main thread is blocked [src/ida_pro_mcp/ida_mcp/mainthread.py:18-20]().

Sources: [src/ida_pro_mcp/ida_mcp/mainthread.py:18-154]()

---

## Timeout, Cancellation, and Error Handling

The synchronization layer defines specific error types and cancellation mechanisms to handle client disconnections, timeouts, and execution errors cleanly.

### Error Classes
- **`IDAError`**: Subclass of `McpToolError` representing general IDA API failures [src/ida_pro_mcp/ida_mcp/sync.py:22-29]().
- **`IDASyncError`**: Raised on synchronization failures, re-entrancy violations, or timeouts [src/ida_pro_mcp/ida_mcp/sync.py:31-33]().
- **`CancelledError`**: Inherits from `RequestCancelledError` to handle requests cancelled via JSON-RPC notifications [src/ida_pro_mcp/ida_mcp/sync.py:13, 35-38]().

Sources: [src/ida_pro_mcp/ida_mcp/sync.py:13-38]()

---

# Page: Request Flow

# Request Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_resources.py](src/ida_pro_mcp/ida_mcp/api_resources.py)
- [src/ida_pro_mcp/ida_mcp/rpc.py](src/ida_pro_mcp/ida_mcp/rpc.py)
- [src/ida_pro_mcp/idalib_supervisor.py](src/ida_pro_mcp/idalib_supervisor.py)
- [src/ida_pro_mcp/server.py](src/ida_pro_mcp/server.py)
- [tests/test_idalib_supervisor.py](tests/test_idalib_supervisor.py)

</details>



This page traces a typical request from an MCP client through the proxy server or headless supervisor, into the IDA Pro plugin or worker process, and back with response data. It covers both the interactive GUI dual-process model and the headless supervisor/worker topology, explaining routing logic, thread synchronization, and error propagation.

For details on the dual-process architecture, see [Dual-Process Model](2.1). For thread synchronization and main-thread pumps, see [Thread Synchronization](2.3).

---

## 1. End-to-End Request Path Overview

Requests originate from an MCP client via `stdio` (or streamable HTTP/SSE) and are handled either by the proxy server (`server.py`) or the headless supervisor (`idalib_supervisor.py`).

### High-Level Architecture Bridge to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Client["MCP Client"]
        Proxy["Proxy Router"]
        Supervisor["Headless Supervisor"]
        Plugin["IDA Pro Plugin"]
        Worker["Worker Subprocess"]
    end

    subgraph "CodeEntitySpace"
        StdioTransport["McpServer.handle_stdio()"]
        DispatchProxy["server.py:dispatch_proxy()"]
        SupervisorDispatch["idalib_supervisor.py:IdalibSupervisor"]
        HttpHandler["server.py:ProxyHttpRequestHandler"]
        WorkerRpc["idalib_supervisor.py:_worker_rpc()"]
    end

    Client --> StdioTransport
    StdioTransport --> DispatchProxy
    DispatchProxy --> HttpHandler
    Client --> SupervisorDispatch
    SupervisorDispatch --> WorkerRpc

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
**Sources:** [src/ida_pro_mcp/server.py:127-140](), [src/ida_pro_mcp/idalib_supervisor.py:1-6]()

---

## 2. Proxy-to-Plugin Flow (GUI Mode)

In the standard GUI plugin setup, `server.py` acts as a smart router that intercepts MCP protocol handshakes locally and proxies tool calls and resource reads to the running IDA instance over HTTP.

### Proxy Routing Sequence

```mermaid
graph TB
    subgraph "Proxy_Process"
        ClientReq["JSON-RPC Request"]
        Dispatch["dispatch_proxy()<br/>server.py:127"]
        Check{"Method Name"}
        Local["dispatch_original()<br/>server.py:135"]
        Forward["_proxy_to_ida()<br/>server.py:90"]
    end

    subgraph "IDA_Plugin_Process"
        HttpSrv["ProxyHttpRequestHandler<br/>server.py:170"]
        Registry["McpRpcRegistry.dispatch()"]
        ToolCall["@tool / @resource"]
    end

    ClientReq --> Dispatch
    Dispatch --> Check
    Check -->|"initialize / notifications/*"| Local
    Check -->|"tools/call / resources/*"| Forward
    Forward -->|"HTTP POST /mcp"| HttpSrv
    HttpSrv --> Registry
    Registry --> ToolCall

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
**Sources:** [src/ida_pro_mcp/server.py:127-167](), [src/ida_pro_mcp/server.py:170-192]()

1. **Client Request Arrival**: The client sends a JSON-RPC payload over `stdio`.
2. **Method Inspection**: `dispatch_proxy` examines `request_obj["method"]` [src/ida_pro_mcp/server.py:127-133]().
3. **Local Handling**: Requests like `initialize` or `notifications/*` are handled locally by `dispatch_original` [src/ida_pro_mcp/server.py:134-137]().
4. **Proxy Forwarding**: All other methods (`tools/call`, `resources/read`) are serialized and posted via `http.client.HTTPConnection` to the IDA instance [src/ida_pro_mcp/server.py:90-114]().
5. **Plugin Dispatch**: `ProxyHttpRequestHandler` receives the POST request on port `13337` and invokes the plugin's `zeromcp` registry [src/ida_pro_mcp/server.py:170-190]().

**Sources:** [src/ida_pro_mcp/server.py:90-192]()

---

## 3. Supervisor-to-Worker Flow (Headless Mode)

When operating in headless mode via `idalib-mcp`, the supervisor process manages isolated `idalib_server` worker subprocesses assigned to specific database sessions.

### Headless Routing Sequence

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Sup as "IdalibSupervisor<br/>idalib_supervisor.py"
    participant Worker as "idalib_server Worker"
    participant IDALib as "idalib Core API"

    Client->>Sup: tools/call (database=session_id, name=decompile, ...)
    Sup->>Sup: Resolve worker session from session_id
    Sup->>Worker: POST /mcp (JSON-RPC tool call)
    Worker->>IDALib: Execute IDAPython function via main-thread pump
    IDALib-->>Worker: Return result data
    Worker-->>Sup: JSON-RPC Response
    Sup-->>Client: Forwarded Tool Result
```
**Sources:** [src/ida_pro_mcp/idalib_supervisor.py:1-5]()

1. **Session Resolution**: Every tool call in headless mode must include a `database` argument containing the session ID [src/ida_pro_mcp/idalib_supervisor.py:32-43]().
2. **Worker Lookup**: `IdalibSupervisor` maps the session ID to an active `WorkerSession` instance [src/ida_pro_mcp/idalib_supervisor.py:183-199]().
3. **RPC Forwarding**: The supervisor issues an HTTP request to the worker's dedicated local TCP port using `_worker_rpc()` [src/ida_pro_mcp/idalib_supervisor.py:49-74]().
4. **Execution & Return**: The worker executes the request against `idalib` and returns the JSON-RPC response back through the supervisor to the client.

**Sources:** [src/ida_pro_mcp/idalib_supervisor.py:32-96]()

---

## 4. Method Dispatch and Output Limiting

Once a request reaches either the plugin or worker registry, it passes through the MCP method dispatch and output interception layers.

### Output Truncation Pipeline

```mermaid
graph TB
    subgraph "RpcLayer"
        ToolExec["Tool Execution"]
        LimitCheck["_limit_output_response()<br/>rpc.py:138"]
        CheckSize{"> 50,000 chars?"}
        Cache["_cache_output()<br/>rpc.py:135"]
        Truncate["_truncate_value()<br/>rpc.py:91"]
        Meta["_build_download_meta()<br/>rpc.py:116"]
    end

    ToolExec --> LimitCheck
    LimitCheck --> CheckSize
    CheckSize -->|"No"| ReturnDirect["Return Response"]
    CheckSize -->|"Yes"| Cache
    Cache --> Truncate
    Truncate --> Meta
    Meta --> ReturnTruncated["Return Preview + Download URL"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
**Sources:** [src/ida_pro_mcp/ida_mcp/rpc.py:138-169]()

If a tool response exceeds `OUTPUT_LIMIT_MAX_CHARS` (50,000 characters), the patched `tools/call` method intercepts the output:
1. The full structured data is cached in `_output_cache` with a generated UUID `output_id` [src/ida_pro_mcp/ida_mcp/rpc.py:150-151]().
2. A schema-preserving preview is generated via `_truncate_value()` [src/ida_pro_mcp/ida_mcp/rpc.py:153]().
3. A download hint and URL (`/output/{output_id}.json`) are injected into `_meta` and returned to the client [src/ida_pro_mcp/ida_mcp/rpc.py:154-168]().

**Sources:** [src/ida_pro_mcp/ida_mcp/rpc.py:138-185]()

---

## 5. Error Propagation

When exceptions occur during request handling, they are mapped to standard JSON-RPC error envelopes.

| Exception / Failure Source | Error Code | Handling Location | Description |
|----------------------------|------------|-------------------|-------------|
| Connection Refused / Timeout | `-32000` | `server.py:dispatch_proxy()` [src/ida_pro_mcp/server.py:148-164]() | Returns a message instructing the operator to start the MCP server via GUI or supervisor. |
| `McpToolError` | `-32603` | `zeromcp/jsonrpc.py` [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:117-150]() | Logical failure raised explicitly by tool implementations. |
| Worker Process Crash | `-32000` | `idalib_supervisor.py` [src/ida_pro_mcp/idalib_supervisor.py:49-74]() | Supervisor detects dead worker and reports process termination. |

**Sources:** [src/ida_pro_mcp/server.py:141-164](), [src/ida_pro_mcp/idalib_supervisor.py:49-74]()

---

# Page: Instance Discovery and Security

# Instance Discovery and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/discovery.py](src/ida_pro_mcp/ida_mcp/discovery.py)
- [src/ida_pro_mcp/ida_mcp/http.py](src/ida_pro_mcp/ida_mcp/http.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis_internals.py](src/ida_pro_mcp/ida_mcp/tests/test_api_analysis_internals.py)
- [src/ida_pro_mcp/ida_mcp/zeromcp/__init__.py](src/ida_pro_mcp/ida_mcp/zeromcp/__init__.py)
- [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py](src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py)
- [tests/test_browser_transport_guards.py](tests/test_browser_transport_guards.py)
- [tests/test_discovery_wildcard_host.py](tests/test_discovery_wildcard_host.py)
- [tests/test_mcp_spec_truncation.py](tests/test_mcp_spec_truncation.py)

</details>



This page documents the host-local discovery registry, instance adoption logic, cross-origin resource sharing (CORS) policies, DNS-rebinding guards, and unsafe tool gating mechanisms implemented across `src/ida_pro_mcp/ida_mcp/discovery.py`, `src/ida_pro_mcp/ida_mcp/http.py`, and `src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py`.

---

## 1. Host-Local Discovery Registry

IDA Pro plugin instances and headless workers register their presence locally so that supervisors and client proxies can discover active debugging sessions without manual port configuration [src/ida_pro_mcp/ida_mcp/discovery.py:1-6](). 

### Registry Implementation
When an instance starts, it writes a JSON metadata file into the user directory under `{ida_user_dir}/mcp/instances/instance_{port}.json` [src/ida_pro_mcp/ida_mcp/discovery.py:41-53](). To prevent race conditions or partial reads, registration utilizes atomic file replacement via temporary files [src/ida_pro_mcp/ida_mcp/discovery.py:71-83]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Plugin["ida_mcp.py / idalib_server.py"] -->|Calls| Reg["discovery.register_instance()"]
    Reg -->|Atomic Write| TempFile["tempfile.mkstemp()"]
    TempFile -->|os.replace()| JSONFile["{ida_user_dir}/mcp/instances/instance_{port}.json"]
    JSONFile -->|Scanned by| Discover["discovery.discover_instances()"]
    Discover -->|Validates| PID["discovery.is_pid_alive()"]
    PID -->|Probes TCP| Probe["discovery.probe_instance()"]
    
    style Plugin fill:#fff,stroke:#000,stroke-width:1px
    style Reg fill:#fff,stroke:#000,stroke-width:1px
    style JSONFile fill:#fff,stroke:#000,stroke-width:1px
    style Discover fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 1: Instance registration and discovery lifecycle.*

Sources: [src/ida_pro_mcp/ida_mcp/discovery.py:41-83](), [src/ida_pro_mcp/ida_mcp/discovery.py:147-197]()

---

## 2. Instance Adoption & Wildcard Mapping

When an instance binds to a wildcard interface (such as `0.0.0.0` or `::`), local consumers cannot directly connect to `0.0.0.0` due to OS networking restrictions (e.g., Winsock returning `WSAEADDRNOTAVAIL`) [src/ida_pro_mcp/ida_mcp/discovery.py:130-137]().

### Connectable Host Translation
The discovery engine resolves wildcard bind addresses to loopback equivalents (`127.0.0.1` or `::1`) during `discover_instances()` parsing [src/ida_pro_mcp/ida_mcp/discovery.py:138-197]() and test suites [tests/test_discovery_wildcard_host.py:25-31]().

```mermaid
sequenceDiagram
    participant Worker as "idalib_server.py"
    participant Disc as "discovery.py"
    participant Client as "Supervisor / Proxy"

    Worker->>Disc: register_instance("0.0.0.0", 13337, pid, ...)
    Note over Disc: Writes instance_13337.json
    Client->>Disc: discover_instances()
    Disc->>Disc: _connectable_host("0.0.0.0")
    Note over Disc: Maps 0.0.0.0 -> 127.0.0.1
    Disc->>Client: Returns InstanceInfo(host="127.0.0.1", port=13337)
    Client->>Worker: probe_instance("127.0.0.1", 13337)
```

*Figure 2: Wildcard host translation data flow.*

Sources: [src/ida_pro_mcp/ida_mcp/discovery.py:130-197](), [tests/test_discovery_wildcard_host.py:25-31]()

---

## 3. CORS Policies

The HTTP server handles cross-origin requests according to configurable security policies stored in IDA netnodes [src/ida_pro_mcp/ida_mcp/http.py:77-91]().

### Policy Modes
*   `unrestricted`: Sets CORS allowed origins header to `*` [src/ida_pro_mcp/ida_mcp/http.py:83-84]()
*   `local`: Restricts origins to `127.0.0.1` and `localhost` [src/ida_pro_mcp/ida_mcp/http.py:85-86]()
*   `direct`: Restricts origins explicitly to the exact server port URL [src/ida_pro_mcp/ida_mcp/http.py:87-88]()

`IdaMcpHttpRequestHandler` dynamically updates the CORS policy on every incoming request based on netnode configuration values [src/ida_pro_mcp/ida_mcp/http.py:96-109]().

Sources: [src/ida_pro_mcp/ida_mcp/http.py:51-109]()

---

## 4. DNS-Rebinding Guards

To protect against browser-based DNS-rebinding attacks where malicious web pages attempt to communicate with local loopback services, `zeromcp` validates both the `Host` and `Origin` headers [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:110-130]().

### Host Header Validation
When the server binds to a loopback address, `_host_header_allowed_for_bind()` inspects the incoming `Host` header to ensure it references a loopback hostname or IP address (`127.0.0.1`, `::1`, or `localhost`) [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:110-130](), [tests/test_browser_transport_guards.py:67-78]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Req["Incoming HTTP Request"] -->|Checks Host Header| HostCheck["_host_header_allowed_for_bind()"]
    HostCheck -->|Loopback Bound?| IsLoop{"_is_loopback_host(bound_host)"}
    IsLoop -->|Yes| ValidateHost["_is_loopback_host(host_name)"]
    IsLoop -->|No| AllowLAN["Allow LAN Host"]
    ValidateHost -->|Rebinding Domain e.g. evil.example| Reject["Reject 403 Invalid Host"]
    ValidateHost -->|Valid Loopback| Allow["Allow Request"]

    style HostCheck fill:#fff,stroke:#000,stroke-width:1px
    style Reject fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 3: DNS-rebinding guard logic flow.*

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:110-130](), [tests/test_browser_transport_guards.py:67-96]()

---

## 5. Unsafe Tool Gating & Security Profiles

Certain tools (such as arbitrary Python execution via `api_python.py` or debugger control via `api_debug.py`) are classified as unsafe and require explicit gating or profile restrictions.

### Tool Enabling and Netnode Persistence
Enabled tools are filtered through `handle_enabled_tools()`, which reads the current tool state from netnode storage (`$ ida_mcp.enabled_tools`) and reconciles them against registered RPC methods [src/ida_pro_mcp/ida_mcp/http.py:51-74](). Users can also export the currently enabled tool configuration as a profile text file via `/profile.txt` [src/ida_pro_mcp/ida_mcp/http.py:146-161]().

Sources: [src/ida_pro_mcp/ida_mcp/http.py:51-74](), [src/ida_pro_mcp/ida_mcp/http.py:146-161]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/__init__.py](src/ida_pro_mcp/ida_mcp/__init__.py)
- [src/ida_pro_mcp/idalib_server.py](src/ida_pro_mcp/idalib_server.py)
- [src/ida_pro_mcp/server.py](src/ida_pro_mcp/server.py)

</details>



The ida-pro-mcp system consists of four major components that work together to bridge MCP clients with IDA Pro's reverse engineering capabilities. This page documents the purpose, structure, and interaction patterns of these components.

For detailed API reference of exposed functions, see [API Reference](#4). For architectural patterns and communication protocols, see [System Architecture](#2).

## Component Overview

| Component | File(s) | Primary Role |
|-----------|---------|--------------|
| **MCP Proxy Server** | `src/ida_pro_mcp/server.py` | Routes MCP requests between clients and IDA Pro plugin; manages installation and configuration [src/ida_pro_mcp/server.py:62-63] |
| **IDA Pro Plugin** | `src/ida_pro_mcp/ida_mcp.py`, `src/ida_pro_mcp/ida_mcp/` | Exposes IDA SDK functionality via HTTP/SSE server; implements RPC registry and API modules [src/ida_pro_mcp/ida_mcp/__init__.py:1-12] |
| **Headless Server** | `src/ida_pro_mcp/idalib_server.py`, `src/ida_pro_mcp/idalib_supervisor.py`, `src/ida_pro_mcp/idalib_session_manager.py` | Runs IDA Pro without GUI using `idapro` (idalib) for automated analysis workflows and multi-session management [src/ida_pro_mcp/idalib_server.py:9-12] |
| **RPC Infrastructure** | `src/ida_pro_mcp/ida_mcp/rpc.py`, `src/ida_pro_mcp/ida_mcp/sync.py` | Provides decorator-based API registration and thread-safe execution layer [src/ida_pro_mcp/ida_mcp/__init__.py:7-9] |

**Component Architecture**
```mermaid
graph TB
    subgraph Clients["MCP Clients"]
        [ClaudeDesktop]
        [VSCodeCline]
        [CursorIDE]
    end
    
    subgraph ProxyLayer["Proxy Layer (server.py)"]
        [ProxyServer]-- "dispatch_proxy()" -->[McpServerInstance]
        [InstallManager]-- "run_install_command()" -->[ConfigGen]
    end
    
    subgraph IDAEnvironment["IDA Pro Environment"]
        [PluginLoader]-- "class MCP(idaapi.plugin_t)" -->[RunMethod]
        
        subgraph PluginPackage["ida_mcp/ Package"]
            [HTTPServer]-- "IdaMcpHttpRequestHandler" -->[Port13337]
            [RPCRegistry]-- "MCP_SERVER" -->[ToolResourceDecorators]
            [SyncLayer]-- "@idasync" -->[SyncWrapper]
            [APIModules]-- "api_core.py, etc." -->[FunctionRegistry]
        end
        
        [IDACore]-- "Main Thread" -->[ExecuteSync]
    end
    
    subgraph HeadlessMode["Headless Mode (idalib_server.py)"]
        [HeadlessServer]-- "idapro.open_database()" -->[IdalibServe]
        [SessionMgr]-- "get_session_manager()" -->[IDASessionManager]
    end
    
    [ClaudeDesktop] --> [ProxyServer]
    [VSCodeCline] --> [ProxyServer]
    [CursorIDE] --> [ProxyServer]
    
    [ProxyServer] -->|"HTTP POST _proxy_to_ida()"| [HTTPServer]
    
    [InstallManager] -.->|"Deploys"| [PluginLoader]
    [InstallManager] -.->|"Configures"| [Clients]
    
    [PluginLoader] -->|"MCP_SERVER.serve()"| [HTTPServer]
    [HTTPServer] --> [RPCRegistry]
    [RPCRegistry] --> [APIModules]
    [APIModules] --> [SyncLayer]
    [SyncLayer] -->|"idaapi.execute_sync()"| [IDACore]
    
    [HeadlessServer] --> [SessionMgr]
    [HeadlessServer] --> [RPCRegistry]
```

Sources: [src/ida_pro_mcp/server.py:62-63](), [src/ida_pro_mcp/server.py:127-167](), [src/ida_pro_mcp/idalib_server.py:9-12](), [src/ida_pro_mcp/ida_mcp/__init__.py:1-12]()

## Request Flow

A typical MCP tool invocation follows this execution path through the system components:

**Request Execution Flow**
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Proxy as "server.py dispatch_proxy()"
    participant HTTP as "ida_mcp/http.py IdaMcpHttpRequestHandler"
    participant Registry as "rpc.py MCP_SERVER.registry"
    participant Sync as "sync.py sync_wrapper()"
    participant IDA as "IDA Pro Main Thread"
    
    Client->>Proxy: "MCP request (stdio/HTTP)"
    
    alt Request is tool/resource call
        Proxy->>HTTP: "POST localhost:13337/mcp"
        HTTP->>Registry: "Dispatch to @tool function"
        Registry->>Sync: "Call sync_wrapper(func, args)"
        IDA->>IDA: "Execute IDA SDK calls"
        Sync-->>Registry: "Return result"
        Registry-->>HTTP: "JSON-RPC response"
        HTTP-->>Proxy: "HTTP response"
        Proxy-->>Client: "MCP result"
    end
```

Sources: [src/ida_pro_mcp/server.py:90-113](), [src/ida_pro_mcp/server.py:127-140](), [src/ida_pro_mcp/idalib_server.py:103-131]()

## MCP Proxy Server
The Proxy Server (`server.py`) is the primary entry point for MCP clients using stdio or transport wrappers. It manages the lifecycle of connections and routes JSON-RPC requests to the appropriate IDA instance via `dispatch_proxy` [src/ida_pro_mcp/server.py:127-167](). It handles automatic plugin installation, client configuration generation [src/ida_pro_mcp/server.py:31-44](), output file proxying [src/ida_pro_mcp/server.py:116-125](), and instance auto-discovery [src/ida_pro_mcp/server.py:46-55]().

For details, see [MCP Proxy Server](#3.1).

Sources: [src/ida_pro_mcp/server.py:31-63](), [src/ida_pro_mcp/server.py:116-167]()

## IDA Pro Plugin
The IDA Pro Plugin (`ida_mcp.py`) runs inside the IDA GUI process. It hosts the `zeromcp` server over HTTP/SSE via `IdaMcpHttpRequestHandler` [src/ida_pro_mcp/ida_mcp/__init__.py:8-45](), manages netnode-backed persistence for configuration, handles hot-reloads of the package, and provisions the configuration UI dialog inside IDA.

For details, see [IDA Pro Plugin](#3.2).

Sources: [src/ida_pro_mcp/ida_mcp/__init__.py:1-45]()

## Headless Server (idalib)
The Headless Server subsystem provides background workers (`idalib_server.py`), supervisor automation (`idalib_supervisor.py`), and session isolation (`idalib_session_manager.py`) built directly on `idalib`. It enables running full MCP tool suites against binary targets without requiring the IDA Pro GUI window, handling idle TTL timeouts and main-thread pumping.

For details, see [Headless Server (idalib)](#3.3), including [Supervisor and Worker Lifecycle](#3.3.1) and [Database Session Management](#3.3.2).

Sources: [src/ida_pro_mcp/idalib_server.py:1-353](), [src/ida_pro_mcp/idalib_server.py:103-164]()

## RPC and Decorator System
The RPC infrastructure handles tool, resource, and unsafe function declarations via decorators (`@tool`, `@resource`, `@unsafe`), maps parameters and validation metadata, dispatches calls via `rpc.py`, and wraps execution with synchronization primitives like `@idasync`.

For details, see [RPC and Decorator System](#3.4).

Sources: [src/ida_pro_mcp/ida_mcp/__init__.py:22-44]()

## Tracing and Diagnostics
The diagnostic layer (`trace.py`) records every tool call into IDB netnodes for auditing and replay, provides the `trace_dump` CLI utility, and exposes health check capabilities.

For details, see [Tracing and Diagnostics](#3.5).

Sources: [src/ida_pro_mcp/ida_mcp/__init__.py:39-49]()

---

# Page: MCP Proxy Server

# MCP Proxy Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/__main__.py](src/ida_pro_mcp/__main__.py)
- [src/ida_pro_mcp/server.py](src/ida_pro_mcp/server.py)

</details>



The MCP Proxy Server (`server.py`) implements a lightweight request-forwarding proxy that sits between MCP clients and the IDA Pro plugin or worker process. It provides core functionality: routing JSON-RPC requests from MCP clients to the IDA HTTP server, proxying raw output files, resolving IDA RPC targets via CLI arguments or auto-discovery, and serving as the entrypoint for client installations and stdio-based MCP transport [src/ida_pro_mcp/server.py:1-201]().

Sources: [src/ida_pro_mcp/server.py:1-201]()

## Proxy Architecture

The proxy server intercepts incoming JSON-RPC traffic using `zeromcp`. It processes `initialize` requests and notifications locally while forwarding all IDA-specific tooling requests via HTTP to the running IDA plugin or headless worker [src/ida_pro_mcp/server.py:127-164]().

### Core Proxy Components

**Diagram: Proxy Server Component Architecture**

```mermaid
graph TB
    subgraph "server.py Proxy Layer"
        McpServer["McpServer<br/>zeromcp.McpServer<br/>mcp = McpServer('ida-pro-mcp')"]
        DispatchProxy["dispatch_proxy()<br/>Request Router<br/>Lines 127-164"]
        DispatchOriginal["dispatch_original<br/>mcp.registry.dispatch<br/>Line 63"]
    end
    
    subgraph "Request Routing Logic"
        InitMethod["method == 'initialize'<br/>Line 134"]
        NotifMethod["method.startswith('notifications/')<br/>Line 136"]
        IDAMethod["All Other Methods<br/>Forward to IDA"]
    end
    
    subgraph "Transport Layer"
        HTTPConn["_proxy_to_ida()<br/>http.client.HTTPConnection<br/>Lines 90-113"]
        ProxyHeaders["_get_proxy_request_headers()<br/>Lines 76-87"]
        ErrorHandler["Exception Handler<br/>Connection Failed Message<br/>Lines 141-164"]
    end
    
    subgraph "External Systems"
        MCPClients["MCP Clients<br/>Claude, Cursor, etc."]
        IDAPlugin["IDA Plugin / Worker<br/>localhost:13337/mcp"]
    end
    
    MCPClients -->|"JSON-RPC via stdio/HTTP"| McpServer
    McpServer --> DispatchProxy
    DispatchProxy --> InitMethod
    DispatchProxy --> NotifMethod
    DispatchProxy --> IDAMethod
    
    IDAMethod --> HTTPConn
    HTTPConn --> ProxyHeaders
    
    InitMethod --> DispatchOriginal
    NotifMethod --> DispatchOriginal
    HTTPConn -->|"POST /mcp"| IDAPlugin
    HTTPConn -->|"ConnectionError"| ErrorHandler
```

Sources: [src/ida_pro_mcp/server.py:62-167]()

### Request Dispatch Flow

The `dispatch_proxy` function [src/ida_pro_mcp/server.py:127-164]() implements request routing:

1. **Parse Request**: Accepts dictionary, string, or bytes, decoding into a `JsonRpcRequest` [src/ida_pro_mcp/server.py:127-132]().
2. **Route Based on Method**:
   - `initialize`: Handled locally via `dispatch_original` to establish the MCP protocol handshake [src/ida_pro_mcp/server.py:134-135]().
   - `notifications/*`: Handled locally [src/ida_pro_mcp/server.py:136-137]().
   - All other requests: Forwarded to IDA via `_proxy_to_ida` [src/ida_pro_mcp/server.py:140]().
3. **Error Handling**: Catches connection and HTTP failures, formatting a friendly error message instructing the user to start the plugin (with platform-specific shortcuts like `Ctrl+Option+M` on macOS and `Ctrl+Alt+M` elsewhere) [src/ida_pro_mcp/server.py:141-164]().

**Diagram: Request Routing and Forwarding**

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Proxy as "dispatch_proxy()<br/>server.py:127"
    participant Local as "dispatch_original<br/>Local Registry"
    participant HTTP as "_proxy_to_ida()<br/>server.py:90"
    participant IDA as "IDA Plugin / Worker<br/>:13337/mcp"
    
    Client->>Proxy: "JSON-RPC Request"
    
    alt method == "initialize"
        Proxy->>Local: "Handle Locally"
        Local-->>Proxy: "Response"
        Proxy-->>Client: "JSON-RPC Response"
    else All other methods
        Proxy->>HTTP: "POST /mcp<br/>JSON body"
        HTTP->>IDA: "Forward Request"
        IDA-->>HTTP: "JSON-RPC Response"
        HTTP-->>Proxy: "Parse Response"
        Proxy-->>Client: "Forward Response"
    end
    
    Note over HTTP,IDA: Connection Failure
    HTTP-->>Proxy: "Exception"
    Proxy-->>Client: "Error: Start plugin<br/>Ctrl+Alt+M (Ctrl+Option+M on macOS)"
```

Sources: [src/ida_pro_mcp/server.py:127-164](), [src/ida_pro_mcp/server.py:90-113]()

## Output File Proxying

The proxy server extends the default HTTP request handler via `ProxyHttpRequestHandler` to support downloading generated artifacts [src/ida_pro_mcp/server.py:170-192](). 

When an MCP tool generates an output file (matched by `_OUTPUT_PATH_RE` checking for `/output/{uuid}.{ext}`), `ProxyHttpRequestHandler.do_GET` intercepts the request, calls `_proxy_output_download(path)` to fetch the asset from the underlying IDA instance, and streams the binary content back to the MCP client [src/ida_pro_mcp/server.py:65-124](), [src/ida_pro_mcp/server.py:170-192]().

Sources: [src/ida_pro_mcp/server.py:65-124](), [src/ida_pro_mcp/server.py:170-192]()

## RPC Target Resolution and CLI Arguments

The proxy server resolves target endpoints dynamically using `--ida-rpc` or through local instance discovery [src/ida_pro_mcp/server.py:197-201]().

### Instance Discovery and Session Identity
- **Session Persistence**: `_get_proxy_request_headers()` extracts transport session identifiers and injects `Mcp-Session-Id` headers alongside `X-IDA-MCP-External-Base` base URLs [src/ida_pro_mcp/server.py:76-87]().
- **Target Resolution**: `_resolve_ida_rpc(args)` connects to explicitly specified endpoints or queries `discover_instances` to automatically locate active IDA Pro server instances [src/ida_pro_mcp/server.py:47-53](), [src/ida_pro_mcp/server.py:197-201]().

Sources: [src/ida_pro_mcp/server.py:47-53](), [src/ida_pro_mcp/server.py:76-87](), [src/ida_pro_mcp/server.py:197-201]()

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp.py](src/ida_pro_mcp/ida_mcp.py)
- [src/ida_pro_mcp/ida_mcp/http.py](src/ida_pro_mcp/ida_mcp/http.py)
- [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py](src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py)

</details>



This page details the IDA Pro plugin implementation that loads and runs the MCP server inside IDA Pro. The plugin consists of a lightweight loader script (`src/ida_pro_mcp/ida_mcp.py`) and a package directory (`src/ida_pro_mcp/ida_mcp/`) containing the actual server implementation. The plugin exposes IDA Pro's analysis capabilities through HTTP and SSE endpoints using the Model Context Protocol.

For information about the proxy server that communicates with this plugin, see [MCP Proxy Server](3.1). For details about thread synchronization, see [Thread Synchronization](2.3). For the available API functions, see [API Reference](4).

## Plugin Architecture

The plugin uses a two-file architecture: a minimal loader script installed directly in IDA's plugins directory, and a complete package directory containing the server implementation. This separation enables hot-reload functionality during development.

### Plugin Files Structure

"IDA Plugin Internal Architecture"
```mermaid
graph TB
    subgraph "IDA_Plugins_Directory"["IDA Plugins Directory"]
        Loader["src/ida_pro_mcp/ida_mcp.py<br/>Loader script"]
        Package["src/ida_pro_mcp/ida_mcp/<br/>Package directory"]
    end
    
    subgraph "ida_mcp_Package"["ida_mcp/ Package"]
        HTTP["src/ida_pro_mcp/ida_mcp/http.py<br/>IdaMcpHttpRequestHandler"]
        RPC["src/ida_pro_mcp/ida_mcp/rpc.py<br/>MCP_SERVER instance"]
        Sync["src/ida_pro_mcp/ida_mcp/sync.py<br/>Thread decorators"]
        API["src/ida_pro_mcp/ida_mcp/api_*.py<br/>Modular API modules"]
        ZeroMCP["src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py<br/>MCP protocol"]
    end
    
    Loader -->|"Imports"| Package
    Package --> HTTP
    Package --> RPC
    Package --> Sync
    Package --> API
    Package --> ZeroMCP
    
    HTTP -->|"Uses"| RPC
    HTTP -->|"Uses"| Sync
    API -->|"Registers with"| RPC
```

Sources: [src/ida_pro_mcp/ida_mcp.py:1-11](), [src/ida_pro_mcp/ida_mcp/http.py:12-18]()

### Plugin Lifecycle

The plugin implements IDA Pro's standard plugin interface through the `MCP` class, which manages server startup, port allocation, and shutdown. It also uses `MCPUIHooks` to defer startup until the IDA UI is fully initialized.

"Plugin Lifecycle State Machine"
```mermaid
stateDiagram-v2
    [*] --> PLUGIN_ENTRY
    PLUGIN_ENTRY --> init: "Return MCP instance"
    init --> HookUI: "self._ui_hooks.hook()"
    HookUI --> ready_to_run: "IDA UI Ready"
    
    ready_to_run --> run: "Autostart or Ctrl+Alt+M"
    run --> StopExisting: "if self.mcp"
    StopExisting --> UnloadPackage: "self.mcp.stop()"
    UnloadPackage --> ImportPackage: "unload_package('ida_mcp')"
    ImportPackage --> TryPorts: "Import MCP_SERVER"
    
    TryPorts --> BindSuccess: "Port range binding"
    TryPorts --> TryNext: "OSError: Address in use"
    TryNext --> TryPorts: "port += 1"
    
    BindSuccess --> Running: "MCP_SERVER.serve()"
    Running --> [*]: "IDA shutdown"
```

Sources: [src/ida_pro_mcp/ida_mcp.py:196-214](), [src/ida_pro_mcp/ida_mcp.py:241-285]()

### Core Plugin Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `MCP` class | [src/ida_pro_mcp/ida_mcp.py:241-346]() | IDA plugin interface, manages lifecycle and config |
| `unload_package()` | [src/ida_pro_mcp/ida_mcp.py:83-92]() | Hot-reload by clearing `sys.modules` |
| `MCP_SERVER` | [src/ida_pro_mcp/ida_mcp/rpc.py:7-13]() | Global `McpServer` instance |
| `IdaMcpHttpRequestHandler` | [src/ida_pro_mcp/ida_mcp/http.py:96-190]() | HTTP request handler with config UI and CORS |
| `McpHttpRequestHandler` | [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:254-345]() | Base HTTP/SSE handler in ZeroMCP |
| `McpServer` | [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:361-385]() | HTTP/SSE server implementation |

Sources: [src/ida_pro_mcp/ida_mcp.py:241-346](), [src/ida_pro_mcp/ida_mcp/http.py:96-190](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:254-385]()

Sources for Plugin Architecture: [src/ida_pro_mcp/ida_mcp.py:1-346](), [src/ida_pro_mcp/ida_mcp/http.py:12-190]()

## Hot-Reload Mechanism

The plugin implements a hot-reload pattern that allows developers to modify API functions and reload them without restarting IDA Pro. This is achieved through the `unload_package()` function.

"Hot-Reload Request Flow"
```mermaid
graph LR
    UserAction["User trigger<br/>(run method)"] --> CheckExisting["if self.mcp"]
    CheckExisting -->|"Server exists"| StopServer["self.mcp.stop()"]
    StopServer --> UnloadModules["unload_package('ida_mcp')"]
    CheckExisting -->|"No server"| UnloadModules
    
    UnloadModules --> IterateModules["for mod in sys.modules"]
    IterateModules --> CheckPrefix["mod == 'ida_mcp' or<br/>mod.startswith('ida_mcp.')"]
    CheckPrefix -->|"Match"| DeleteModule["del sys.modules[mod]"]
    DeleteModule --> IterateModules
    
    CheckPrefix -->|"Complete"| ReImport["Import ida_mcp modules"]
    ReImport --> FreshCode["Fresh code loaded"]
```

**Hot-Reload Process**:
1. Stop existing server if running via `self.mcp.stop()` [src/ida_pro_mcp/ida_mcp.py:302-302]().
2. Remove all `ida_mcp.*` modules from `sys.modules` cache [src/ida_pro_mcp/ida_mcp.py:83-92]().
3. Re-import the package, loading fresh code [src/ida_pro_mcp/ida_mcp.py:307-310]().
4. Start new server with updated code [src/ida_pro_mcp/ida_mcp.py:316-318]().

Sources: [src/ida_pro_mcp/ida_mcp.py:83-92](), [src/ida_pro_mcp/ida_mcp.py:299-318]()

## Port Allocation Strategy

The plugin attempts to bind to ports starting from the configured port (default 13337) up to 100 ports higher, handling "address already in use" errors across different platforms.

"Dynamic Port Binding"
```mermaid
graph TD
    Start["MCP_SERVER.serve()"] --> TryPort["port = BASE_PORT + i"]
    TryPort --> Bind["Bind to host:port"]
    
    Bind -->|"Success"| Success["Print URLs<br/>Set self.mcp<br/>break"]
    
    Bind -->|"OSError"| CheckErrno["errno in<br/>(48, 98, 10048)?"]
    CheckErrno -->|"Address in use"| CheckRetries["port < max_port?"]
    CheckRetries -->|"Yes"| NextPort["port += 1"]
    NextPort --> TryPort
    CheckRetries -->|"No"| PrintError["Print error message"]
```

**Platform-specific error codes handled**:
- macOS/BSD: `errno 48` [src/ida_pro_mcp/ida_mcp.py:325-325]()
- Linux: `errno 98` [src/ida_pro_mcp/ida_mcp.py:325-325]()
- Windows: `errno 10048` [src/ida_pro_mcp/ida_mcp.py:325-325]()

Sources: [src/ida_pro_mcp/ida_mcp.py:312-335]()

## HTTP/SSE Server Implementation

The plugin uses the `zeromcp` library to implement both traditional HTTP and Server-Sent Events (SSE) transports for the MCP protocol.

### Server Endpoints

"Endpoint Routing"
```mermaid
graph TB
    Server["IdaMcpHttpRequestHandler<br/>(IDA Plugin)"]
    
    subgraph "Standard Endpoints (zeromcp/mcp.py)"
        MCP["/mcp<br/>POST: JSON-RPC"]
        SSEGet["/sse<br/>GET: Establish SSE"]
        SSEPost["/sse<br/>POST: Send message"]
    end
    
    subgraph "Custom Endpoints (ida_mcp/http.py)"
        ConfigGet["/config.html<br/>GET: Config UI"]
        ConfigPost["/config<br/>POST: Save config"]
        OutputGet["/output/{id}.{ext}<br/>GET: Download result"]
    end
    
    Server --> MCP
    Server --> SSEGet
    Server --> SSEPost
    Server --> ConfigGet
    Server --> ConfigPost
    Server --> OutputGet
```

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:322-345](), [src/ida_pro_mcp/ida_mcp/http.py:110-144]()

### SSE Connection Management

The SSE transport maintains persistent connections for streaming responses. Each connection is tracked via a session ID generated on connection.

"SSE Transport Sequence"
```mermaid
sequenceDiagram
    participant Client
    participant GET as "GET /sse"
    participant Conn as "_McpSseConnection"
    participant POST as "POST /sse"
    
    Client->>GET: "Establish connection"
    GET->>Conn: "Create session_id (UUID)"
    Conn->>Client: "event: endpoint<br/>data: /mcp?session=UUID"
    
    Client->>POST: "JSON-RPC request to /mcp"
    POST->>Conn: "send_event('message', response)"
    Conn->>Client: "event: message<br/>data: {...}"
```

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:45-75](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:322-345]()

Sources for HTTP/SSE Server Implementation: [src/ida_pro_mcp/ida_mcp/http.py:96-190](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:45-75]()

## Configuration System

The plugin stores configuration in IDA's netnode system, which persists data in the `.idb` file.

### Configuration Storage

"Netnode Persistence"
```mermaid
graph TB
    ConfigUI["/config.html"] -->|"User submits form"| ConfigPost["/config POST"]
    
    ConfigPost --> NetNodeWrite["config_json_set(key, value)"]
    NetNodeWrite --> CreateNode["ida_netnode.netnode('$ ida_mcp.{key}')"]
    CreateNode --> SetBlob["node.setblob(json_blob, 0, 'C')"]
    
    ServerStart["Server starts"] --> NetNodeRead["config_json_get(key, default)"]
    NetNodeRead --> GetNode["ida_netnode.netnode('$ ida_mcp.{key}')"]
    GetNode --> GetBlob["node.getblob(0, 'C')"]
```

Sources: [src/ida_pro_mcp/ida_mcp/http.py:27-49]()

### Tool Management

The `handle_enabled_tools()` function filters the `McpRpcRegistry` based on stored configuration, allowing users to enable or disable specific tools for the LLM.

"Dynamic Tool Filtering"
```mermaid
graph LR
    OriginalTools["ORIGINAL_TOOLS<br/>All registered tools"] --> LoadConfig["config_json_get('enabled_tools')"]
    LoadConfig --> FilterRegistry["Filter registry.methods"]
    FilterRegistry --> EnabledOnly["Only enabled tools visible to MCP Client"]
```

Sources: [src/ida_pro_mcp/ida_mcp/http.py:51-74](), [src/ida_pro_mcp/ida_mcp/http.py:93-93]()

Sources for Configuration System: [src/ida_pro_mcp/ida_mcp/http.py:27-93]()

## Security Features

The plugin implements multiple security layers to protect against unauthorized access, particularly from malicious websites.

### CORS and Host Validation

The server validates both the `Origin` and `Host` headers to prevent CSRF and DNS rebinding:

- `_origin_allowed_by_policy()`: Checks if the incoming request origin is permitted based on the configured CORS policy [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:77-88]().
- `_host_header_allowed_for_bind()`: Ensures the `Host` header matches the local server address to prevent DNS rebinding [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:117-130]().
- `_check_api_request()`: Centralized check in ZeroMCP for Host and Origin policy [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:301-320]().

### Configuration UI Security

The configuration UI sends strict security headers to prevent clickjacking and script injection:
- `X-Frame-Options: DENY` [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:343-343]() (via `_send_html`)
- `Content-Security-Policy`: Restricts frame-ancestors, scripts, and form actions [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:344-344]() (via `_send_html`)

Sources: [src/ida_pro_mcp/ida_mcp/http.py:96-190](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:77-130]()

---

# Page: Headless Server (idalib)

# Headless Server (idalib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/__init__.py](src/ida_pro_mcp/ida_mcp/__init__.py)
- [src/ida_pro_mcp/idalib_server.py](src/ida_pro_mcp/idalib_server.py)
- [src/ida_pro_mcp/idalib_session_manager.py](src/ida_pro_mcp/idalib_session_manager.py)
- [tests/test_idalib_session_manager.py](tests/test_idalib_session_manager.py)

</details>



The Headless Server provides a specialized execution mode for `ida-pro-mcp` that operates without the IDA Pro GUI. By utilizing the `idapro` Python module (`idalib`), it interfaces directly with IDA's analysis engine to enable automated reverse engineering, multi-binary management, and session isolation in server-side, automated, or CI/CD environments.

This page covers the high-level design of `idalib_server.py` workers, their startup sequence, main-thread synchronization, profiles, and signal handling. For deep technical details, refer to the child pages:
- **[Supervisor and Worker Lifecycle](#3.3.1)** — Spawning/adopting workers, `WorkerSession` state, health classification, idle TTL, partial-database cleanup, and tool routing.
- **[Database Session Management](#3.3.2)** — Opening binaries, session registry, `idb_open`/`idb_list`/`idb_close` semantics, and backend modes.

---

## Architecture and Session Management

The headless worker runs as a standalone Python process importing `idapro` [src/ida_pro_mcp/idalib_server.py:10-11](). Because `idalib` permits only one database to be active at a time in the underlying engine, multi-binary management is handled via `IDASessionManager` [src/ida_pro_mcp/idalib_session_manager.py:48-59]().

```mermaid
graph TB
    subgraph "Headless Worker Process [idalib_server.py]"
        MCP_SERVER["MCP_SERVER (McpServer)"]
        DispatchHook["_install_dispatch_hook()"]
        Manager["IDASessionManager<br/>get_session_manager()"]
        Lifecycle["WorkerLifecycle<br/>_LIFECYCLE"]
    end

    subgraph "Session Management [idalib_session_manager.py]"
        Sessions["_sessions (Dict[str, IDASession])"]
        ActiveID["_active_session_id"]
    end

    subgraph "IDA Engine [idapro]"
        Engine["idapro engine"]
        DB["Active Database (IDB)"]
    end

    MCP_SERVER --> DispatchHook
    DispatchHook --> Lifecycle
    DispatchHook --> Manager
    Manager --> Sessions
    Manager --> ActiveID
    ActiveID -.->|"idapro.close_database() / idapro.open_database()"| Engine
    Engine --> DB
```

For detailed multi-binary semantics, database switching, and cache invalidation rules (such as clearing strings caches on session switches), see [Database Session Management](#3.3.2).

Sources: [src/ida_pro_mcp/idalib_server.py:11-23](), [src/ida_pro_mcp/idalib_session_manager.py:46-59]()

---

## Supervisor and Worker Topology

In production usage, headless workers are typically managed by an overarching supervisor process (`idalib_supervisor.py`) that acts as a proxy between MCP clients and multiple worker subprocesses.

```mermaid
graph LR
    subgraph "Supervisor Process [idalib_supervisor.py]"
        Sup["IdalibSupervisor"]
        McpT["MCP Transport"]
        Sessions["WorkerSession map"]
    end

    subgraph "Worker Process A [idalib_server.py]"
        WorkerA["idalib_server --port 10001"]
        DBA["Binary A (IDB)"]
    end

    subgraph "Worker Process B [idalib_server.py]"
        WorkerB["idalib_server --port 10002"]
        DBB["Binary B (IDB)"]
    end

    McpT --> Sup
    Sup -->|JSON-RPC over HTTP| WorkerA
    Sup -->|JSON-RPC over HTTP| WorkerB
    Sup -.->|"subprocess.Popen"| WorkerA
```

For information on worker spawning, dynamic port allocation, health classification, idle TTL termination, and tool routing, see [Supervisor and Worker Lifecycle](#3.3.1).

Sources: [src/ida_pro_mcp/idalib_supervisor.py:1-244](), [src/ida_pro_mcp/idalib_supervisor.py:445-470]()

---

## Initialization, Main-Thread Pump, and Signal Handling

The worker startup sequence initializes `idapro` first, configures request dispatch hooks for idle watchdog tracking, and registers core management tools.

| Step | Entity | Action |
| :--- | :--- | :--- |
| 1 | `idapro` | Initialized via import at top of file before other IDA modules [src/ida_pro_mcp/idalib_server.py:10-11]() |
| 2 | `_install_dispatch_hook` | Wraps the registry dispatcher so every request "touches" the `WorkerLifecycle` watchdog [src/ida_pro_mcp/idalib_server.py:179-190]() |
| 3 | Main-Thread Pump (`_PUMP`) | Ensures database-opening operations and single-threaded API calls are marshaled to the main thread [src/ida_pro_mcp/idalib_server.py:20-21](), [src/ida_pro_mcp/idalib_server.py:119-131]() |
| 4 | `main()` | Parses CLI arguments (`--host`, `--port`, `--unsafe`, `--profile`), sets up logging, and starts the server [src/ida_pro_mcp/idalib_server.py:192-250]() |

Sources: [src/ida_pro_mcp/idalib_server.py:1-250]()

---

# Page: Supervisor and Worker Lifecycle

# Supervisor and Worker Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/mainthread.py](src/ida_pro_mcp/ida_mcp/mainthread.py)
- [src/ida_pro_mcp/idalib_supervisor.py](src/ida_pro_mcp/idalib_supervisor.py)
- [src/ida_pro_mcp/worker_lifecycle.py](src/ida_pro_mcp/worker_lifecycle.py)
- [tests/test_idalib_supervisor.py](tests/test_idalib_supervisor.py)
- [tests/test_mainthread_pump.py](tests/test_mainthread_pump.py)
- [tests/test_worker_lifecycle.py](tests/test_worker_lifecycle.py)

</details>



## Purpose and Scope

This section covers the architecture and implementation of `src/ida_pro_mcp/idalib_supervisor.py`, which serves as the public `idalib-mcp` entry point. The supervisor process acts as an intermediary layer between MCP clients and individual, headless IDA database sessions. By isolating each database session inside a dedicated `idalib_server` worker subprocess, the supervisor prevents multi-database corruption, manages worker lifecycles through idle timeouts and health checks, and correctly routes session-scoped tool calls.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:1-6]()

---

## 1. Worker and Session Architecture

The supervisor manages state using the `WorkerSession` dataclass and associated TypedDict contracts (`IdalibSessionInfo`, `IdalibSessionListInfo`). Each `WorkerSession` instance tracks the process handle, host, port, metadata, and liveness states for a single headless IDA worker.

```mermaid
graph TD
    Supervisor["IdalibSupervisor"] -->|Spawns| WS["WorkerSession"]
    WS -->|Contains| P["subprocess.Popen"]
    WS -->|Maintains| WL["WorkerLifecycle"]
    WS -->|Tracks| SI["IdalibSessionInfo"]
```
Sources: [src/ida_pro_mcp/idalib_supervisor.py:137-199]()

---

## 2. Worker Spawning, Adoption, and Instance Discovery

When an MCP client issues an `idb_open` request, the supervisor spawns a new headless worker subprocess running `idalib_server`. Alternatively, the supervisor can adopt existing running GUI or headless instances via host-local discovery registries implemented in `ida_mcp/discovery.py`.

* **Spawning**: The supervisor initiates a background process running the worker module, allocating a TCP port for JSON-RPC transport.
* **Adoption**: Through `_import_discovery()`, the supervisor queries running instances and wraps them into session structures, allowing unified management of both GUI-attached and headless workers.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:115-135]()

---

## 3. Health Classification and Probing

Because an active IDA analysis locks the main thread, worker responsiveness must be carefully evaluated to distinguish between a fully dead process and a busy analysis job. The supervisor defines several thresholds for TCP connectivity and RPC pings:

* `WORKER_TCP_HEALTH_TIMEOUT_SEC`: Timeout for low-level TCP socket probes.
* `WORKER_RPC_HEALTH_TIMEOUT_SEC`: Timeout for JSON-RPC ping requests.
* `WORKER_WEDGED_GRACE_SEC`: Tolerance duration for a live-but-silent worker before classifying it as wedged.
* `WORKER_OPEN_TIMEOUT_SEC`: Upper bound on binary opening and auto-analysis to prevent infinite hostile-binary loops.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:72-96]()

---

## 4. Idle TTL and Self-Shutdown (`WorkerLifecycle`)

To prevent abandoned worker subprocesses from lingering indefinitely, `src/ida_pro_mcp/worker_lifecycle.py` implements an idle timeout watchdog (`WorkerLifecycle`).

```mermaid
graph TD
    WL["WorkerLifecycle"] -->|PollInterval| CSR["check_shutdown_reason"]
    CSR -->|IdleExceeded| FS["_fire_shutdown"]
    FS -->|Invokes| CB["on_shutdown"]
```
* **Idle TTL**: Workers automatically shut down if no requests are received for `idle_ttl_sec` seconds (default 600.0s).
* **Busy Probes**: A busy probe callback ensures that long-running tool executions do not trigger a false-positive idle shutdown.
* **Clamping**: TTL adjustments enforce a strict minimum threshold (`MIN_IDLE_TTL_SEC`).

Sources: [src/ida_pro_mcp/worker_lifecycle.py:20-100](), [tests/test_worker_lifecycle.py:1-119]()

---

## 5. Partial-Database Cleanup and File Routing

When IDA opens a binary, it creates temporary and partial database files (`.id0`, `.id1`, `.id2`, `.nam`, `.til`). 
* `PARTIAL_DATABASE_EXTENSIONS`: Defines temporary file extensions (`.id0`, `.id1`, `.id2`, `.nam`, `.til`).
* **Cleanup Logic**: If an open or initialization sequence fails mid-flight, `_cleanup_partial_database` purges only newly created partial database parts, leaving pre-existing database states intact.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:87-87](), [tests/test_idalib_supervisor.py:178-199]()

---

## 6. Tool Routing and Request Forwarding

All forwarded tool calls require a valid session context via the `database` argument (`_DATABASE_ARG`). 
* **Management Tools**: `idb_open`, `idb_list`, and `idb_close` (`IDB_MANAGEMENT_TOOLS`) are handled directly by the supervisor.
* **Routing**: All other tool requests are translated into JSON-RPC payloads and forwarded to the target worker process over its assigned TCP port. If the `database` parameter is omitted, the supervisor rejects the request with `_DATABASE_REQUIRED_ERROR`.

Sources: [src/ida_pro_mcp/idalib_supervisor.py:32-57]()

---

# Page: Database Session Management

# Database Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/__init__.py](src/ida_pro_mcp/ida_mcp/__init__.py)
- [src/ida_pro_mcp/idalib_server.py](src/ida_pro_mcp/idalib_server.py)
- [src/ida_pro_mcp/idalib_session_manager.py](src/ida_pro_mcp/idalib_session_manager.py)
- [tests/test_idalib_session_manager.py](tests/test_idalib_session_manager.py)

</details>



## Purpose and Scope

This page details the implementation of database session management in the `ida-pro-mcp` codebase, centered around `src/ida_pro_mcp/idalib_session_manager.py` and its integration within the headless worker server (`src/ida_pro_mcp/idalib_server.py`). Unlike the interactive GUI plugin mode—which operates strictly on whatever database is currently loaded in the IDA Pro desktop workspace—the headless `idalib` worker mode supports multi-binary state management, enabling a single worker process to open, switch between, and close multiple IDA database sessions dynamically [src/ida_pro_mcp/idalib_session_manager.py:1-6]().

Sources: [src/ida_pro_mcp/idalib_session_manager.py:1-6](), [src/ida_pro_mcp/idalib_server.py:1-29]()

---

## Architectural Role & Backend Modes

In headless mode, IDA Pro is loaded as a Python library (`idalib`) rather than an interactive application. Because `idalib` binds to a single active database instance at any given time, the session manager acts as a virtualization layer. It maintains a registry of loaded binaries and swaps the active database in the underlying `idapro` module on demand [src/ida_pro_mcp/idalib_session_manager.py:48-59]().

```mermaid
graph TD
    Client["MCPClient"] -->|"JSON-RPC idb_open/idb_list"| Server["idalib_server.py"]
    Server -->|"Main-Thread Pump _PUMP.submit"| SessionManager["IDASessionManager"]
    SessionManager -->|"idapro.open_database"| Idalib["idalib / idapro"]
    SessionManager -->|"ida_auto.auto_wait"| Analysis["ida_auto"]
    SessionManager -->|"invalidate_strings_cache"| Caches["api_core.py"]

    style Client fill:#fff,stroke:#000,stroke-width:1px
    style Server fill:#fff,stroke:#000,stroke-width:1px
    style SessionManager fill:#fff,stroke:#000,stroke-width:1px
    style Idalib fill:#fff,stroke:#000,stroke-width:1px
    style Analysis fill:#fff,stroke:#000,stroke-width:1px
    style Caches fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/ida_pro_mcp/idalib_session_manager.py:48-107](), [src/ida_pro_mcp/idalib_server.py:102-165]()

---

## Core Data Structures

Session state is encapsulated by two primary classes defined in `src/ida_pro_mcp/idalib_session_manager.py`:

1. **`IDASession`**: A dataclass representing an individual opened binary database. It records identifiers, file paths, timestamps, analysis status, and custom metadata [src/ida_pro_mcp/idalib_session_manager.py:24-45]().
2. **`IDASessionManager`**: A thread-safe coordinator protected by a reentrant lock (`threading.RLock`) that tracks all known sessions and the currently active session ID (`_active_session_id`) [src/ida_pro_mcp/idalib_session_manager.py:48-59]().

| Field / Attribute | Type | Description |
| :--- | :--- | :--- |
| `session_id` | `str` | Unique short UUID (8 characters) or custom identifier [src/ida_pro_mcp/idalib_session_manager.py:28](), [src/ida_pro_mcp/idalib_session_manager.py:82]() |
| `input_path` | `Path` | Resolved filesystem path to the binary [src/ida_pro_mcp/idalib_session_manager.py:29](), [src/ida_pro_mcp/idalib_session_manager.py:69]() |
| `created_at` | `datetime` | Timestamp when the session was created [src/ida_pro_mcp/idalib_session_manager.py:30]() |
| `last_accessed` | `datetime` | Timestamp when the session was last activated or opened [src/ida_pro_mcp/idalib_session_manager.py:31]() |
| `is_analyzing` | `bool` | Flag indicating whether auto-analysis is currently running [src/ida_pro_mcp/idalib_session_manager.py:32]() |
| `metadata` | `Dict[str, Any]` | Extensible dictionary for session attributes [src/ida_pro_mcp/idalib_session_manager.py:33]() |

Sources: [src/ida_pro_mcp/idalib_session_manager.py:24-60]()

---

## Session Lifecycle and Semantics

The session manager implements methods covering the full lifecycle of database sessions: opening, listing, activating, and closing.

### Opening Binaries (`open_binary`)
When `IDASessionManager.open_binary()` is invoked:
1. It checks if the binary path is already open. If so, it updates `last_accessed` and returns the existing `session_id` [src/ida_pro_mcp/idalib_session_manager.py:74-79]().
2. If new, it closes any currently active database (`_close_active_database`) and invokes `idapro.open_database()` [src/ida_pro_mcp/idalib_session_manager.py:86](), [src/ida_pro_mcp/idalib_session_manager.py:172-177]().
3. If `run_auto_analysis` is enabled, it blocks on `ida_auto.auto_wait()` to ensure complete disassembly and function identification before returning [src/ida_pro_mcp/idalib_session_manager.py:98-104]().

### Session Activation and Switching (`activate_session`)
When switching between open sessions via `activate_session()`, the manager updates the underlying `idalib` context to point to the requested session's file path [src/ida_pro_mcp/idalib_session_manager.py:126-134](), [src/ida_pro_mcp/idalib_session_manager.py:162-170](). 

Crucially, whenever an active database is replaced, closed, or switched away from, the manager calls `invalidate_strings_cache()` from `api_core.py`. This regression safeguard ensures that process-global string caches do not leak results from a previously loaded binary into queries for the newly activated binary [src/ida_pro_mcp/idalib_session_manager.py:19](), [tests/test_idalib_session_manager.py:3-5]().

Sources: [src/ida_pro_mcp/idalib_session_manager.py:62-181](), [tests/test_idalib_session_manager.py:1-146]()

---

## MCP Tool Integration

Session operations are exposed to MCP clients as tool endpoints defined in `src/ida_pro_mcp/idalib_server.py`:

```mermaid
graph TD
    ToolCall["MCP tools/call"] -->|"Dispatch"| IdbOpen["idb_open"]
    ToolCall -->|"Dispatch"| IdbList["idb_list"]
    
    IdbOpen -->|"Check Main Thread via _PUMP"| PumpCheck["_PUMP.active and not _PUMP.on_main_thread()"]
    PumpCheck -->|True| ThreadSubmit["_PUMP.submit(idb_open)"]
    PumpCheck -->|False| MgrOpen["IDASessionManager.open_binary"]
    
    MgrOpen -->|"activate_session"| Activate["Activate Session"]
    MgrOpen -->|"server_warmup"| Warmup["Build Caches & Init Hex-Rays"]
    Warmup --> ReturnOpen["Return IdalibOpenResult"]

    IdbList --> MgrList["IDASessionManager.list_sessions"]
    MgrList --> ReturnList["Return IdalibListResult"]

    style ToolCall fill:#fff,stroke:#000,stroke-width:1px
    style IdbOpen fill:#fff,stroke:#000,stroke-width:1px
    style IdbList fill:#fff,stroke:#000,stroke-width:1px
    style PumpCheck fill:#fff,stroke:#000,stroke-width:1px
    style ThreadSubmit fill:#fff,stroke:#000,stroke-width:1px
    style MgrOpen fill:#fff,stroke:#000,stroke-width:1px
    style Activate fill:#fff,stroke:#000,stroke-width:1px
    style Warmup fill:#fff,stroke:#000,stroke-width:1px
    style ReturnOpen fill:#fff,stroke:#000,stroke-width:1px
    style MgrList fill:#fff,stroke:#000,stroke-width:1px
    style ReturnList fill:#fff,stroke:#000,stroke-width:1px
```

- **`idb_open`**: Opens a binary, runs auto-analysis, initializes optional Hex-Rays decompiler and core symbol caches, and registers the instance with the host-local discovery registry [src/ida_pro_mcp/idalib_server.py:102-165]().
- **`idb_list`**: Queries `IDASessionManager.list_sessions()` to return all active sessions and their active status flags [src/ida_pro_mcp/idalib_server.py:167-177]().

Sources: [src/ida_pro_mcp/idalib_server.py:102-177]()

---

## Code-to-System Mapping

The following diagram bridges natural language operations to the concrete code entities implementing session management:

```mermaid
graph LR
    NLOpen["Open Binary Request"] --> CodeOpen["idalib_server.py:idb_open()"]
    CodeOpen --> CodeMgrOpen["idalib_session_manager.py:IDASessionManager.open_binary()"]
    CodeMgrOpen --> CodeIdapro["idapro.open_database()"]
    CodeMgrOpen --> CodeAuto["ida_auto.auto_wait()"]

    NLList["List Sessions Request"] --> CodeList["idalib_server.py:idb_list()"]
    CodeList --> CodeMgrList["idalib_session_manager.py:IDASessionManager.list_sessions()"]

    NLSwitch["Switch / Activate Session"] --> CodeActivate["idalib_session_manager.py:IDASessionManager.activate_session()"]
    CodeActivate --> CodeInvalidate["api_core.py:invalidate_strings_cache()"]

    style NLOpen fill:#fff,stroke:#000,stroke-width:1px
    style CodeOpen fill:#fff,stroke:#000,stroke-width:1px
    style CodeMgrOpen fill:#fff,stroke:#000,stroke-width:1px
    style CodeIdapro fill:#fff,stroke:#000,stroke-width:1px
    style CodeAuto fill:#fff,stroke:#000,stroke-width:1px
    style NLList fill:#fff,stroke:#000,stroke-width:1px
    style CodeList fill:#fff,stroke:#000,stroke-width:1px
    style CodeMgrList fill:#fff,stroke:#000,stroke-width:1px
    style NLSwitch fill:#fff,stroke:#000,stroke-width:1px
    style CodeActivate fill:#fff,stroke:#000,stroke-width:1px
    style CodeInvalidate fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/ida_pro_mcp/idalib_session_manager.py:62-135](), [src/ida_pro_mcp/idalib_server.py:102-177]()

---

# Page: RPC and Decorator System

# RPC and Decorator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_resources.py](src/ida_pro_mcp/ida_mcp/api_resources.py)
- [src/ida_pro_mcp/ida_mcp/rpc.py](src/ida_pro_mcp/ida_mcp/rpc.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_tool_metadata.py](src/ida_pro_mcp/ida_mcp/tests/test_tool_metadata.py)

</details>



## Purpose and Scope

This document explains the decorator-based RPC registration and thread synchronization system that forms the foundation of the `ida-pro-mcp` API architecture. It covers how functions are registered as MCP tools and resources, how thread safety and timeouts are enforced through synchronization decorators, and how the underlying `zeromcp` JSON-RPC registry dispatches requests and limits output sizes.

The system bridges the gap between the multi-threaded HTTP/SSE server environment and IDA Pro's single-threaded, main-thread-only SDK constraints.

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:1-225](), [src/ida_pro_mcp/ida_mcp/api_resources.py:1-36]()

---

## Core Infrastructure Components

The RPC system consists of three primary layers that work together to provide a safe, declarative API registration mechanism:

| Component | Entity in Code | Primary Responsibility |
| :--- | :--- | :--- |
| **RPC Registry** | `JsonRpcRegistry` | Low-level JSON-RPC method storage and dispatch [src/ida_pro_mcp/ida_mcp/rpc.py:4-10]() |
| **MCP Server** | `MCP_SERVER` (`McpServer`) | High-level server instance managing tools, extensions, and resources [src/ida_pro_mcp/ida_mcp/rpc.py:14]() |
| **Output Limiter** | `_limit_output_response()` | Intercepts `tools/call` execution to truncate large outputs and provide side-channel download links [src/ida_pro_mcp/ida_mcp/rpc.py:138-185]() |

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:4-15](), [src/ida_pro_mcp/ida_mcp/rpc.py:138-185]()

---

## Registration Decorators and Metadata

### The MCP_SERVER Instance

The system uses a global `McpServer` instance initialized in `rpc.py` to maintain registries of all exposed tools, unsafe sets, and extension groups:

```python
MCP_UNSAFE: set[str] = set()
MCP_EXTENSIONS: dict[str, set[str]] = {}
MCP_SERVER = McpServer("ida-pro-mcp", extensions=MCP_EXTENSIONS)
```

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:12-14]()

### Decorator Definitions

1. **`@tool`**: Registers a function as an MCP tool, introspecting type hints to generate schemas [src/ida_pro_mcp/ida_mcp/rpc.py:193-194]().
2. **`@resource`**: Registers a function as a URI-addressable browsable resource [src/ida_pro_mcp/ida_mcp/rpc.py:197-198]().
3. **`@unsafe`**: Adds the function name to the `MCP_UNSAFE` tracking set, gating privileged capabilities [src/ida_pro_mcp/ida_mcp/rpc.py:201-203]().
4. **`@ext`**: Groups tools into optional extension categories (such as debugger operations) that require explicit query parameters to be enabled [src/ida_pro_mcp/ida_mcp/rpc.py:206-220]().

**Diagram 1: Natural Language Space to Code Entity Space (Registration)**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Tool["Expose_a_tool_to_the_LLM"]
        NL_Res["Expose_IDB_data_as_a_URI"]
        NL_Ext["Group_under_debugger_tools"]
        NL_Unsafe["Mark_as_dangerous_operation"]
    end

    subgraph "CodeEntitySpace"
        Dec_Tool["tool_in_rpc.py"]
        Dec_Res["resource_in_rpc.py"]
        Dec_Ext["ext_in_rpc.py"]
        Dec_Unsafe["unsafe_in_rpc.py"]
        Server["MCP_SERVER_in_rpc.py"]
    end

    NL_Tool --> Dec_Tool
    NL_Res --> Dec_Res
    NL_Ext --> Dec_Ext
    NL_Unsafe --> Dec_Unsafe

    Dec_Tool --> Server
    Dec_Res --> Server
    Dec_Ext --> Server
    Dec_Unsafe --> Server
```

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:193-220]()

---

## Thread Synchronization and Timeouts

Because IDA Pro's API is single-threaded, tool functions are wrapped with synchronization primitives (`@idasync`) to ensure safe execution on the main thread. Timeouts are configured using `@tool_timeout`, which sets execution deadlines and interfaces with cancellation handlers.

Sources: [src/ida_pro_mcp/ida_mcp/api_resources.py:34-36]()

---

## Request Dispatch and Flow

When a client invokes a tool or requests a resource, the request passes through the `zeromcp` registry dispatch layer, is synchronized onto IDA's main thread, and its response is processed through output size limits before returning to the caller.

**Diagram 2: Code Entity Request Flow**

```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant Server as "MCP_SERVER_in_rpc.py"
    participant Registry as "McpRpcRegistry"
    participant IDA as "IDAMainThread"
    participant Impl as "APIImplementation"

    Client->>Server: "tools/call_request"
    Server->>Registry: "dispatch(request)"
    Registry->>IDA: "execute_sync(MFF_WRITE)"
    activate IDA
    IDA->>Impl: "Execute_Function_Logic"
    Impl-->>IDA: "Return_Data"
    IDA-->>Registry: "Raw_Result"
    deactivate IDA
    Registry->>Server: "_limit_output_response"
    Server-->>Client: "JSON_RPC_Response"
```

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:138-185]()

---

## Output Size Limiting and Truncation

To protect LLM context windows from memory exhaustion when queries return massive dumps (such as large segment lists or entire function decompilations), `rpc.py` patches `tools/call` to enforce output size limits:

1. **Threshold Check**: If serialized responses exceed `OUTPUT_LIMIT_MAX_CHARS` (50,000 characters), output limiting activates [src/ida_pro_mcp/ida_mcp/rpc.py:20, 146-148]().
2. **Caching**: The full structured payload is stored in an in-memory LRU cache (`_output_cache`) keyed by a generated UUID [src/ida_pro_mcp/ida_mcp/rpc.py:21-22, 131-136]().
3. **Preview Generation**: `_truncate_value()` generates a schema-preserving preview that truncates deep strings and lists while retaining structural validity [src/ida_pro_mcp/ida_mcp/rpc.py:91-113]().
4. **Download Side-Channel**: A download hint and metadata are attached to the response, allowing operators to fetch the complete JSON payload via a side-channel curl command [src/ida_pro_mcp/ida_mcp/rpc.py:116-124, 154-169]().

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:20-185]()

---

# Page: Tracing and Diagnostics

# Tracing and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_core.py](src/ida_pro_mcp/ida_mcp/api_core.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_trace.py](src/ida_pro_mcp/ida_mcp/tests/test_trace.py)
- [src/ida_pro_mcp/ida_mcp/trace.py](src/ida_pro_mcp/ida_mcp/trace.py)
- [src/ida_pro_mcp/trace_dump.py](src/ida_pro_mcp/trace_dump.py)

</details>



This page covers the tracing and diagnostics infrastructure of `ida-pro-mcp`, detailing the always-on tool-call tracing system backed by IDA Pro netnodes (`trace.py`), the offline command-line export utility (`trace_dump.py`), and the runtime health diagnostics API (`server_health` in `api_core.py`).

---

## 3.5.1 Tool-Call Tracing Architecture (`trace.py`)

The tracing subsystem is always enabled during server execution, recording every MCP tool invocation directly into the target database (`.idb` / `.i64`) using an append-only gzipped log structure managed via IDA netnodes [src/ida_pro_mcp/ida_mcp/trace.py:1-12](). 

The trace data is stored inside a dedicated netnode named `$ ida_mcp.trace` [src/ida_pro_mcp/ida_mcp/trace.py:26](). The storage format relies on three primary netnode tags:
- `META` (`_TAG_META`): Stores metadata including the format version, next chunk index, next segment ID, and total recorded events [src/ida_pro_mcp/ida_mcp/trace.py:5-6], [src/ida_pro_mcp/ida_mcp/trace.py:33-36].
- `INDEX` (`_TAG_INDEX`): Maps segment IDs to their starting chunk offsets [src/ida_pro_mcp/ida_mcp/trace.py:6].
- `DATA` (`_TAG_DATA`): Holds the compressed binary blobs containing JSON-serialized execution records [src/ida_pro_mcp/ida_mcp/trace.py:6-7].

To prevent large memory allocations and optimize netnode storage limits, records are accumulated in memory using `NetnodeBackend` and flushed either when record count thresholds (`batch_records`) or byte size limits (`batch_bytes`) are reached [src/ida_pro_mcp/ida_mcp/trace.py:102-128](). Each flushed batch is compressed via `gzip` [src/ida_pro_mcp/ida_mcp/trace.py:139]() before being written to the netnode via `_netnode_flush_segment` [src/ida_pro_mcp/ida_mcp/trace.py:51-78]().

Sources: [src/ida_pro_mcp/ida_mcp/trace.py:1-216]()

---

## 3.5.2 Data Flow and Netnode Storage

All database mutations performed by the tracing layer—including blob allocation and metadata counter updates—are strictly synchronized to IDA's main thread using the `@idasync` decorator [src/ida_pro_mcp/ida_mcp/trace.py:9](), [src/ida_pro_mcp/ida_mcp/trace.py:50]().

```mermaid
graph TD
  ClientCall[""MCP Client Tool Call""] --> RecordBuild[""NetnodeBackend.append(record)""]
  RecordBuild --> BufferCheck{""Batch Limit Reached?""}
  BufferCheck -- No --> BufferHold[""Store in In-Memory Buffer""]
  BufferCheck -- Yes --> FlushTrigger[""NetnodeBackend.flush()""]
  FlushTrigger --> GzipCompress[""gzip.compress(payload)""]
  GzipCompress --> MainThreadSync[""@idasync _netnode_flush_segment()""]
  MainThreadSync --> NetnodeBlob[""ida_netnode.netnode.setblob()""]
  NetnodeBlob --> MetaUpdate[""Update META & INDEX Tags""]
```
Sources: [src/ida_pro_mcp/ida_mcp/trace.py:50-153]()

To ensure that `getblob()` calls self-terminate correctly when reading back segments, the storage engine implements a "gap trick": an empty supval chunk is left unpopulated between adjacent data blobs, providing a reliable boundary marker [src/ida_pro_mcp/ida_mcp/trace.py:8-9], [src/ida_pro_mcp/ida_mcp/trace.py:69](). Additionally, database save hooks (`IDB_Hooks`) are configured to defer flushing during database saves (`savebase`) to prevent reentrant deadlocks or corruption of GUI state, while flushing safely on database close (`closebase`) [src/ida_pro_mcp/ida_mcp/trace.py:178-211]().

Sources: [src/ida_pro_mcp/ida_mcp/trace.py:8-9], [src/ida_pro_mcp/ida_mcp/trace.py:50-211]()

---

## 3.5.3 The `trace_dump` CLI Utility

The repository includes a standalone command-line script, `trace_dump.py`, which allows developers and automated agents to export the trace log from a closed IDB file without needing a running MCP server or GUI instance [src/ida_pro_mcp/trace_dump.py:1-12]().

```mermaid
graph TD
  CLIInvocation[""trace_dump.py CLI Execution""] --> OpenDB[""idapro.open_database(idb_path)""]
  OpenDB --> IterRecords[""iter_idb_records()""]
  IterRecords --> DecompressBlobs[""NetnodeBackend.iter_records()""]
  DecompressBlobs --> FormatJSONL[""Serialize to JSONL Stream""]
  FormatJSONL --> CloseDB[""idapro.close_database()""]
  CloseDB --> Exit[""Return Status Code 0""]
```
Sources: [src/ida_pro_mcp/trace_dump.py:1-55](), [src/ida_pro_mcp/ida_mcp/trace.py:154-168]()

The utility initializes `idalib` via the `idapro` module, opens the specified database read-only (`run_auto_analysis=False`), iterates over all stored trace segments using `iter_idb_records()`, and outputs the records as newline-delimited JSON (JSONL) to either `stdout` or an output file path [src/ida_pro_mcp/trace_dump.py:13-52]().

Sources: [src/ida_pro_mcp/trace_dump.py:1-55]()

---

## 3.5.4 Diagnostics and Health Monitoring (`server_health`)

Runtime diagnostics are exposed via the `server_health` tool implemented in `api_core.py` [src/ida_pro_mcp/ida_mcp/api_core.py:49-63](). This tool provides insight into the operational status of the server worker, loaded module properties, analysis progress, and cache readiness.

```mermaid
graph TD
  HealthRequest[""MCP server_health Request""] --> CoreAPI[""api_core.py""]
  CoreAPI --> UptimeCheck[""Calculate Uptime from _server_started_at""]
  CoreAPI --> AnalysisCheck[""Query ida_auto.is_aborted() / auto state""]
  CoreAPI --> HexRaysCheck[""Verify ida_hexrays.init_hexrays_plugin()""]
  CoreAPI --> StringsCacheCheck[""Check _get_strings_cache() Status & Size""]
  UptimeCheck --> BuildResult[""Construct ServerHealthResult TypedDict""]
  AnalysisCheck --> BuildResult
  HexRaysCheck --> BuildResult
  StringsCacheCheck --> BuildResult
  BuildResult --> ClientResponse[""Return JSON Health Envelope""]
```
Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:49-63](), [src/ida_pro_mcp/ida_mcp/api_core.py:146-180]()

The `ServerHealthResult` TypedDict captures the following telemetry attributes:

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `status` | `str` | Current operational state (e.g., `"ok"`, `"busy"`) [src/ida_pro_mcp/ida_mcp/api_core.py:50]() |
| `uptime_sec` | `float` | Seconds elapsed since server initialization [src/ida_pro_mcp/ida_mcp/api_core.py:51]() |
| `idb_path` | `str \| None` | File path of the currently open database [src/ida_pro_mcp/ida_mcp/api_core.py:52]() |
| `hexrays_ready` | `bool` | Indicates whether the Hex-Rays decompiler is available [src/ida_pro_mcp/ida_mcp/api_core.py:57]() |
| `strings_cache_ready` | `bool` | Indicates whether the ASCII/UTF-16 string cache is built [src/ida_pro_mcp/ida_mcp/api_core.py:58]() |
| `strings_cache_size` | `int` | Total number of cached string entries [src/ida_pro_mcp/ida_mcp/api_core.py:59]() |
| `busy_tool` | `str` | Name of the tool currently executing (if busy) [src/ida_pro_mcp/ida_mcp/api_core.py:60]() |
| `queued_calls` | `int` | Number of RPC requests awaiting main-thread dispatch [src/ida_pro_mcp/ida_mcp/api_core.py:62]() |

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:49-63]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive high-level reference for all API functions exposed by the `ida-pro-mcp` server. Each function is registered via the `@tool` decorator and accessible through the Model Context Protocol (MCP). The API is organized into functional modules, each implementing a cohesive set of operations.

For architectural details about how these APIs are implemented, see [Core Components](#3). For guidance on adding new functions, see [Adding New Functionality](#5.4).

---

## API Module Organization

The following diagram maps the logical API categories to their actual implementation modules and key function names. The system exposes a large set of tools and resource endpoints [src/ida_pro_mcp/ida_mcp/api_resources.py:36-36]().

### API Functional Areas

```mermaid
graph TB
    subgraph Infrastructure["Infrastructure (rpc.py, sync.py, utils.py)"]
        tool["@tool decorator<br/>rpc.py:82-98"]
        idasync["@idasync decorator<br/>sync.py:121-145"]
        unsafe["@unsafe decorator<br/>rpc.py:148-159"]
        types["TypedDict definitions<br/>utils.py:49-220"]
    end
    
    subgraph CoreAPI["api_core.py"]
        idb_meta["idb_meta()"]
        lookup_funcs["lookup_funcs()"]
        list_funcs["list_funcs()"]
        list_globals["list_globals()"]
        imports["_collect_imports()"]
        strings["_get_strings_cache()"]
    end
    
    subgraph AnalysisAPI["api_analysis.py & api_survey.py"]
        decompile["decompile_function_safe()"]
        disasm["get_assembly_lines()"]
        xrefs_to["get_all_xrefs()"]
        callees["get_callees()"]
        survey["survey_binary()"]
        find_bytes["find_bytes()"]
    end
    
    subgraph MemoryAPI["api_memory.py"]
        get_bytes["get_bytes()"]
        patch["patch()"]
    end
    
    subgraph TypesAPI["api_types.py"]
        structs["structs()"]
        apply_types["apply_types()"]
    end
    
    subgraph ModifyAPI["api_modify.py"]
        set_comments["set_comments()"]
        patch_asm["patch_asm()"]
        rename["rename()"]
    end
    
    subgraph DebugAPI["api_debug.py (@unsafe)"]
        dbg_regs["dbg_regs()"]
        dbg_start["dbg_start()"]
    end
    
    subgraph PythonAPI["api_python.py (@unsafe)"]
        py_eval["py_eval()"]
    end
    
    subgraph SigMakerAPI["api_sigmaker.py"]
        sigmaker["sigmaker tools"]
    end
    
    subgraph ResourcesAPI["api_resources.py"]
        resource_handlers["URI patterns<br/>ida://idb/*<br/>ida://function/*"]
    end
    
    tool --> CoreAPI
    tool --> AnalysisAPI
    tool --> MemoryAPI
    tool --> TypesAPI
    tool --> ModifyAPI
    tool --> DebugAPI
    tool --> PythonAPI
    tool --> SigMakerAPI
    
    idasync --> CoreAPI
    idasync --> AnalysisAPI
    idasync --> MemoryAPI
    idasync --> TypesAPI
    idasync --> ModifyAPI
    
    unsafe --> DebugAPI
    unsafe --> PythonAPI
```

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:82-159](), [src/ida_pro_mcp/ida_mcp/sync.py:121-145](), [src/ida_pro_mcp/ida_mcp/utils.py:49-220](), [src/ida_pro_mcp/ida_mcp/api_resources.py:36-36](), [src/ida_pro_mcp/ida_mcp/__init__.py:23-41]()

---

## Detailed API Documentation

The API reference is divided into specialized child pages. Each page provides function signatures, parameter descriptions, and return type schemas.

### 4.1 [API Overview and Structure](#4.1)
Covers the foundational patterns used across all modules:
*   **Decorator System:** How `@tool`, `@idasync`, and `@unsafe` interact to provide thread-safe, discoverable RPC endpoints [src/ida_pro_mcp/ida_mcp/rpc.py:82-159]().
*   **Batch Processing:** Pattern for accepting multiple inputs (e.g., `RenameBatch`) to minimize RPC round-trips [src/ida_pro_mcp/ida_mcp/utils.py:137-158]().
*   **Type System:** Extensive use of `TypedDict` for strict API contracts, such as `MemoryRead`, `RenameBatch`, and `EntityQuery` [src/ida_pro_mcp/ida_mcp/utils.py:49-218]().
*   **Error Handling:** The `IDAError` hierarchy for reporting IDA-specific failures [src/ida_pro_mcp/ida_mcp/utils.py:31-31]().

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:82-159](), [src/ida_pro_mcp/ida_mcp/utils.py:31-218]()

### 4.2 [Core IDB Operations](#4.2)
Documented in `api_core.py`:
*   **Metadata:** `idb_meta` for binary information, architecture, and server health.
*   **Enumeration:** Generic entity queries via `list_entities` for functions, globals, imports, and strings [src/ida_pro_mcp/ida_mcp/utils.py:203-218]().
*   **Fast Access:** The `fast_str` caching subsystem for high-performance string lookups.

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:1-100](), [src/ida_pro_mcp/ida_mcp/utils.py:203-218]()

### 4.3 [Analysis and Disassembly](#4.3)
Documented in `api_analysis.py` and `api_survey.py`:
*   **Code Generation:** `decompile` (leveraging Hex-Rays) and `disasm` for assembly listings.
*   **Navigation:** Cross-references (`xrefs`), callers, and callees for control flow mapping.
*   **Binary Triage:** The `survey_binary` tool in `api_survey.py` for rapid initial analysis of unknown binaries.

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-150](), [src/ida_pro_mcp/ida_mcp/api_survey.py:1-100]()

### 4.4 [Memory and Modification](#4.4)
Covers database mutation and memory access:
*   **Memory:** `api_memory.py` for reading/writing raw bytes, integers, and strings via `MemoryRead` and `MemoryPatch` [src/ida_pro_mcp/ida_mcp/utils.py:50-62]().
*   **Modification:** `api_modify.py` for `rename` operations, `set_comments`, and `patch_asm` [src/ida_pro_mcp/ida_mcp/utils.py:82-112]().
*   **Stack:** `api_stack.py` for stack frame variable management via `StackRename` [src/ida_pro_mcp/ida_mcp/utils.py:129-135]().
*   **Composite:** `api_composite.py` for aggregated analysis tasks.

Sources: [src/ida_pro_mcp/ida_mcp/api_memory.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_modify.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_stack.py:1-100](), [src/ida_pro_mcp/ida_mcp/utils.py:50-135]()

### 4.5 [Debugging Operations](#4.5)
Documented in `api_debug.py`:
*   **Execution Control:** Tools for debugger control, breakpoints, and stepping.
*   **State Inspection:** Accessing registers, memory inspection, and call stacks.
*   **Safety:** These operations are marked `@unsafe` as they can modify the state of the debugged process [src/ida_pro_mcp/ida_mcp/rpc.py:148-159]().

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:1-100](), [src/ida_pro_mcp/ida_mcp/rpc.py:148-159]()

### 4.6 [Python Execution and Resources](#4.6)
Covers advanced integration:
*   **Scripting:** `api_python.py` for arbitrary IDAPython code execution via `py_eval`.
*   **Resources:** `api_resources.py` implementing URI-based resource endpoints (e.g., `ida://idb/functions`) for direct context retrieval [src/ida_pro_mcp/ida_mcp/api_resources.py:36-36]().
*   **Types:** `api_types.py` for C-style type management, struct queries, and type inference.

Sources: [src/ida_pro_mcp/ida_mcp/api_python.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_resources.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_types.py:1-100]()

### 4.7 [Signature Generation (SigMaker)](#4.7)
Covers signature generation tools:
*   **Byte Signatures:** `api_sigmaker.py` and `_sigmaker.py` utilities for generating unique byte patterns from function disassembly.
*   **Uniqueness Search:** Finding collisions and ensuring signature distinctness across the database.

Sources: [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:1-100](), [src/ida_pro_mcp/ida_mcp/_sigmaker.py:1-100]()

---

## Bridge: Natural Language to Code Entities

The following diagrams associate common reverse engineering tasks (Natural Language Space) with the specific code entities (Code Entity Space) that perform them.

### Task: Binary Exploration

```mermaid
graph LR
    subgraph Tasks["Natural Language Space"]
        T1["'What is this file?'"]
        T2["'Where is the main logic?'"]
        T3["'Find all occurrences of admin'"]
    end

    subgraph Entities["Code Entity Space"]
        E1["idb_meta()<br/>api_core.py"]
        E2["survey_binary()<br/>api_survey.py"]
        E3["_get_strings_cache()<br/>api_core.py"]
    end

    T1 --> E1
    T2 --> E2
    T3 --> E3
```

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:1-100](), [src/ida_pro_mcp/ida_mcp/api_survey.py:1-100]()

### Task: Code Analysis & Modification

```mermaid
graph LR
    subgraph Tasks["Natural Language Space"]
        T4["'Show me the C code'"]
        T5["'Rename this to parse_config'"]
        T6["'Who calls this function?'"]
    end

    subgraph Entities["Code Entity Space"]
        E4["decompile_function_safe()<br/>api_analysis.py"]
        E5["RenameBatch<br/>utils.py"]
        E6["get_callers()<br/>api_analysis.py"]
    end

    T4 --> E4
    T5 --> E5
    T6 --> E6
```

Sources: [src/ida_pro_mcp/ida_mcp/utils.py:107-154](), [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-150]()

---

# Page: API Overview and Structure

# API Overview and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/utils.py](src/ida_pro_mcp/ida_mcp/utils.py)
- [tests/test_output_schema.py](tests/test_output_schema.py)

</details>



This page explains the organizational structure of ida-pro-mcp's API system, including the decorator pattern used for RPC registration, the `TypedDict`-based type system for API contracts, batch processing patterns, pagination cursors, output schema envelopes, and helper utilities. This provides the foundation for understanding the specific API functions documented in the following sections.

## Module Organization

The API system is organized into two layers: infrastructure modules that provide the decorator, type, and synchronization systems, and API modules that implement specific reverse engineering functionality. All API modules are imported in the package initialization to register their tools and resources [src/ida_pro_mcp/ida_mcp/__init__.py:22-42]().

### Infrastructure Layer

| Module | Location | Purpose |
|--------|----------|---------|
| `rpc.py` | [src/ida_pro_mcp/ida_mcp/rpc.py]() | Defines `@tool`, `@resource`, `@unsafe`, and `@ext` decorators and the `MCP_SERVER` registry [src/ida_pro_mcp/ida_mcp/rpc.py:142-172](). |
| `sync.py` | [src/ida_pro_mcp/ida_mcp/sync.py]() | Provides `@idasync` thread safety decorator and `IDAError` exceptions [src/ida_pro_mcp/ida_mcp/sync.py:30-42](). |
| `utils.py` | [src/ida_pro_mcp/ida_mcp/utils.py]() | Defines `TypedDict` contracts and shared helper functions for IDA data extraction [src/ida_pro_mcp/ida_mcp/utils.py:50-220](). |
| `compat.py` | [src/ida_pro_mcp/ida_mcp/compat.py]() | Provides a compatibility layer for IDA 8.x and 9.x API differences [src/ida_pro_mcp/ida_mcp/compat.py:1-12](). |

**Diagram: Infrastructure and API Module Organization**

```mermaid
graph TB
    subgraph Infrastructure["Infrastructure Layer (src/ida_pro_mcp/ida_mcp/)"]
        rpc["rpc.py<br/>MCP_SERVER<br/>@tool, @resource, @unsafe, @ext"]
        sync["sync.py<br/>@idasync<br/>IDAError"]
        utils["utils.py<br/>TypedDict definitions<br/>Helper functions"]
        compat["compat.py<br/>IDA_GE_90/85/84<br/>API fallbacks"]
    end
    
    subgraph CoreAPI["Core API Modules"]
        core["api_core.py<br/>idb_meta<br/>lookup_funcs"]
        analysis["api_analysis.py<br/>decompile<br/>disasm"]
        memory["api_memory.py<br/>get_bytes<br/>patch"]
    end
    
    subgraph ModAPI["Modification API Modules"]
        modify["api_modify.py<br/>set_comments<br/>rename_batch"]
        types["api_types.py<br/>structs<br/>apply_types"]
        stack["api_stack.py<br/>stack_frame"]
    end
    
    subgraph AdvAPI["Advanced API Modules"]
        debug["api_debug.py<br/>breakpoints<br/>registers"]
        python["api_python.py<br/>py_eval"]
        survey["api_survey.py<br/>binary_survey"]
        composite["api_composite.py<br/>analyze_function"]
        resources["api_resources.py<br/>24+ URI endpoints"]
    end
    
    rpc -.registers.-> CoreAPI
    rpc -.registers.-> ModAPI
    rpc -.registers.-> AdvAPI
    sync -.synchronizes.-> CoreAPI
    sync -.synchronizes.-> ModAPI
    sync -.synchronizes.-> AdvAPI
    utils -.defines_types.-> CoreAPI
    utils -.defines_types.-> ModAPI
    utils -.defines_types.-> AdvAPI
    compat -.abstracts_IDA.-> CoreAPI
```

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:1-15](), [src/ida_pro_mcp/ida_mcp/utils.py:1-31](), [src/ida_pro_mcp/ida_mcp/compat.py:1-12]()

### API Module Categories

The API modules fall into functional categories based on their access patterns:

*   **Read-Only/Standard APIs**: Use `@tool` and `@idasync`. Includes `api_core.py`, `api_analysis.py`, `api_survey.py`, and `api_composite.py`.
*   **Read-Write APIs**: Use `@tool` and `@idasync`. Includes `api_memory.py`, `api_modify.py`, `api_types.py`, and `api_stack.py`.
*   **Unsafe APIs**: Use `@unsafe` in addition to `@tool`. Includes `api_debug.py` (debugger control) and `api_python.py` (arbitrary code execution) [src/ida_pro_mcp/ida_mcp/rpc.py:154-157]().
*   **Extension APIs**: Use `@ext(group)` to group specialized tools (e.g., `dbg` for debugger) which are hidden by default unless the group is enabled [src/ida_pro_mcp/ida_mcp/rpc.py:159-172]().
*   **Resources**: Use `@resource` to expose browsable IDB state via URIs (e.g., `ida://idb/metadata`) [src/ida_pro_mcp/ida_mcp/api_resources.py:34-36]().

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:142-172](), [src/ida_pro_mcp/ida_mcp/api_resources.py:1-26]()

## Decorator System and Request Flow

The API uses a decorator chain pattern to handle RPC registration, thread synchronization, and security.

### MCP_SERVER Instance

The global `MCP_SERVER` instance is the central registry for all tools and resources. It is initialized in `rpc.py` and manages the `McpRpcRegistry` [src/ida_pro_mcp/ida_mcp/rpc.py:14]().

**Diagram: Request Flow from Natural Language Space to Code Entity Space**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Client["LLM / MCP Client"]
    end

    subgraph "Code Entity Space"
        Registry["MCP_SERVER<br/>(rpc.py)"]
        ToolDec["@tool<br/>(rpc.py)"]
        UnsafeDec["@unsafe<br/>(rpc.py)"]
        SyncDec["@idasync<br/>(sync.py)"]
        TargetFunc["API Function<br/>(e.g. api_analysis.decompile)"]
    end

    Client -- "JSON-RPC Call" --> Registry
    Registry -- "Dispatch" --> ToolDec
    ToolDec --> UnsafeDec
    UnsafeDec -- "Check MCP_UNSAFE" --> SyncDec
    SyncDec -- "Main Thread Queue" --> TargetFunc
```

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:142-157](), [src/ida_pro_mcp/ida_mcp/sync.py:30-42]()

### Decorator Types

1.  **`@tool`**: Registers the function in the `MCP_SERVER` registry. The function's docstring becomes the tool's description for the LLM [src/ida_pro_mcp/ida_mcp/rpc.py:146-147]().
2.  **`@idasync`**: Ensures the function executes on IDA's main thread. This is critical as IDA Pro's SDK is not thread-safe [src/ida_pro_mcp/ida_mcp/sync.py:30-42]().
3.  **`@unsafe`**: Marks high-risk operations. These are tracked in the `MCP_UNSAFE` set and are restricted unless explicitly enabled [src/ida_pro_mcp/ida_mcp/rpc.py:154-157]().
4.  **`@resource(uri)`**: Registers a URI pattern for the MCP Resource system, allowing the LLM to "read" specific IDB entities like `ida://idb/metadata` [src/ida_pro_mcp/ida_mcp/rpc.py:150-151]().
5.  **`@ext(group)`**: Groups tools into extensions. These tools are hidden from the LLM unless the extension group is requested [src/ida_pro_mcp/ida_mcp/rpc.py:159-172]().

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:142-172]()

## TypedDict Contracts and Batch-First Design

The project utilizes Python `TypedDict` and `Annotated` types to define strict API contracts. This allows for automatic generation of JSON schemas that MCP clients and LLMs use to understand required parameters.

### Input Type Definitions

Common input structures are defined in `utils.py` to ensure consistency across the API:

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `MemoryRead` | Reading raw bytes | `addr`, `size` [src/ida_pro_mcp/ida_mcp/utils.py:50-55]() |
| `RenameBatch` | Bulk renaming of entities | `func`, `data`, `local`, `stack`, `stop_on_error`, `dry_run` [src/ida_pro_mcp/ida_mcp/utils.py:137-158]() |
| `XrefQuery` | Querying cross-references | `addr`, `direction`, `count`, `include_fn` [src/ida_pro_mcp/ida_mcp/utils.py:167-179]() |
| `ListQuery` | Pagination and filtering | `filter`, `offset`, `count` [src/ida_pro_mcp/ida_mcp/utils.py:181-187]() |
| `EntityQuery` | Generic entity search with pagination/projection | `kind`, `filter`, `regex`, `min_addr`, `max_addr`, `segment` [src/ida_pro_mcp/ida_mcp/utils.py:203-218]() |

### Batch-First Design & Pagination Cursors

APIs are designed around batching and cursor/offset pagination to avoid overwhelming LLM context windows and to minimize round-trips:
*   **Batch Operations**: Operations such as `RenameBatch` accept lists of renaming tasks across functions, global data, local variables, and stack variables, allowing comprehensive refactoring passes in a single RPC call [src/ida_pro_mcp/ida_mcp/utils.py:137-158]().
*   **Pagination Cursors**: List-based and entity-query tools utilize `offset` and `count` parameters (`ListQuery`, `EntityQuery`) to page through large IDB listings (e.g., functions, strings, imports) [src/ida_pro_mcp/ida_mcp/utils.py:181-218]().

Sources: [src/ida_pro_mcp/ida_mcp/utils.py:50-218]()

## Output Schema Generation and Error Envelopes

To maintain strict compliance with MCP specifications and ensure structured data consistency, `rpc.py` and `tests/test_output_schema.py` govern how tool outputs are serialized and validated.

### Output Envelopes and Object-Like Schemas
*   **Object & Union-of-Objects Preservation**: When an API function returns a `TypedDict` or a union of `TypedDict`s (`anyOf`), the output schema generator checks whether the schema is object-like using `_schema_is_object_like` [tests/test_output_schema.py:80-126](). If so, the returned dictionary is returned directly as structured content without being wrapped in an artificial `{"result": ...}` envelope [tests/test_output_schema.py:128-152]().
*   **Primitive and List Wrapping**: Primitive return types (like `int` or `str`) and list return types are automatically wrapped in a `{"result": ...}` envelope to satisfy MCP schema typing constraints [tests/test_output_schema.py:165-187]().

### Truncation and Caching
*   **`OUTPUT_LIMIT_MAX_CHARS`**: Results exceeding 50,000 characters are cached and replaced with a preview and download link [src/ida_pro_mcp/ida_mcp/rpc.py:20-22]().
*   **`_truncate_value`**: Recursively truncates strings and lists for the preview payload [src/ida_pro_mcp/ida_mcp/rpc.py:49-69]().
*   **`_cache_output`**: Stores full results in a 100-item LRU cache for retrieval via the HTTP server [src/ida_pro_mcp/ida_mcp/rpc.py:87-91]().

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:20-138](), [tests/test_output_schema.py:1-192]()

## Error Handling and Compatibility

### Error Envelopes & Exceptions
The API uses specialized exceptions to communicate failures back to the MCP client:
*   **`IDAError`**: The standard exception for API-level failures (e.g., address resolution errors or invalid IDA states) [src/ida_pro_mcp/ida_mcp/sync.py:31]().
*   **`McpToolError`**: Generic error for tool execution failures [src/ida_pro_mcp/ida_mcp/rpc.py:7]().

### Compatibility Layer
The `compat.py` module abstracts IDA version differences, ensuring the API works across IDA 8.4, 8.5, and 9.x [src/ida_pro_mcp/ida_mcp/compat.py:1-12](). It resolves entry-point APIs that moved between modules [src/ida_pro_mcp/ida_mcp/compat.py:109-130]() and provides wrappers for `inf` structure changes [src/ida_pro_mcp/ida_mcp/compat.py:179-208]().

Sources: [src/ida_pro_mcp/ida_mcp/sync.py:30-42](), [src/ida_pro_mcp/ida_mcp/rpc.py:4-10](), [src/ida_pro_mcp/ida_mcp/compat.py:39-77]()

---

# Page: Core IDB Operations

# Core IDB Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_core.py](src/ida_pro_mcp/ida_mcp/api_core.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_core.py](src/ida_pro_mcp/ida_mcp/tests/test_api_core.py)

</details>



This page documents the `api_core.py` module, which provides fundamental read-only and administrative operations for querying and managing IDA Pro database (IDB) files. These functions expose server health, warmup diagnostics, database saving, function lookups, generic entity queries, listings, imports, text/regex searching, and the strings cache subsystem. All operations are decorated with `@tool` and `@idasync` to ensure thread-safe execution on IDA Pro's main thread.

For analysis operations like decompilation and disassembly, see page 4.3. For memory and modification operations, see page 4.4.

---

## Server Health, Warmup, and Database Persistence

The module provides diagnostic and lifecycle utilities to check the state of the worker/plugin server, run warmup steps, and persist database modifications back to disk.

### Server Health and Warmup Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CheckHealth["Client requests server health"]
        WarmupServer["Client requests server warmup"]
        SaveIDB["Client requests database save"]
    end

    subgraph "CodeEntitySpace"
        SH["server_health()<br/>src/ida_pro_mcp/ida_mcp/api_core.py"]
        SW["server_warmup()<br/>src/ida_pro_mcp/ida_mcp/api_core.py"]
        IS["idb_save()<br/>src/ida_pro_mcp/ida_mcp/api_core.py"]
        HR["Hex-Rays Decompiler Check<br/>ida_hexrays.init_hexrays_plugin()"]
        SC["Strings Cache Init<br/>_get_strings_cache()"]
        IDAStore["ida_loader.save_database()"]
    end

    CheckHealth --> SH
    WarmupServer --> SW
    SaveIDB --> IS
    SW --> HR
    SW --> SC
    IS --> IDAStore
```

*   **`server_health()`**: Returns a `ServerHealthResult` TypedDict containing runtime status, uptime, IDB path, module name, input path, image base, auto-analysis state, Hex-Rays readiness, and strings cache metrics [src/ida_pro_mcp/ida_mcp/api_core.py:49-63]().
*   **`server_warmup()`**: Executes initialization steps including Hex-Rays verification, strings cache generation, and type library checks, measuring execution time per step [src/ida_pro_mcp/ida_mcp/api_core.py:65-76]().
*   **`idb_save()`**: Invokes `ida_loader.save_database()` to flush in-memory modifications back to the underlying IDB file path [src/ida_pro_mcp/ida_mcp/api_core.py:114-118]().

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:49-118]()

---

## Strings Cache Subsystem

To mitigate the performance overhead of scanning large binaries with `idautils.Strings()`, `api_core.py` implements an internal string caching layer that indexes both C-style ASCII and UTF-16 wide strings.

### Strings Cache Architecture

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        StringQuery["Search or list strings"]
    end

    subgraph "CodeEntitySpace"
        CacheCheck{"_strings_cache is None?"}
        InitStrings["idautils.Strings()<br/>strings.setup(strtypes=[0, 1])"]
        BuildCache["Store list of (ea, text) tuples"]
        ReturnCache["Return _strings_cache"]
        Invalidate["invalidate_strings_cache()<br/>Resets _strings_cache = None"]
    end

    StringQuery --> CacheCheck
    CacheCheck -->|Yes| InitStrings
    InitStrings --> BuildCache
    BuildCache --> ReturnCache
    CacheCheck -->|No| ReturnCache
    Invalidate -.->|Clears| CacheCheck
```

*   **`_get_strings_cache()`**: Lazily initializes `_strings_cache` on first access. It configures `idautils.Strings()` with `strtypes=[0, 1]` to capture both ASCII/UTF-8 and UTF-16 wide-character strings (critical for Unreal Engine and Windows binaries) [src/ida_pro_mcp/ida_mcp/api_core.py:151-165]().
*   **`invalidate_strings_cache()`**: Clears `_strings_cache` (setting it to `None`), which must be invoked whenever database modifications alter string data [src/ida_pro_mcp/ida_mcp/api_core.py:168-172]().
*   **`init_caches()`**: Pre-warms the cache during plugin or worker initialization [src/ida_pro_mcp/ida_mcp/api_core.py:174-180]().

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:146-180]()

---

## Function Operations and Entity Queries

The module provides robust function lookups, paginated listings, and generic entity querying.

### Function Lookup Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        QueryInput["Query functions by address, name, or wildcard"]
    end

    subgraph "CodeEntitySpace"
        LF["lookup_funcs(queries)<br/>src/ida_pro_mcp/ida_mcp/api_core.py"]
        ParseQuery["_parse_func_query(q)<br/>Detects 0x... or sub_..."]
        NameEA["idaapi.get_name_ea()"]
        GetFunc["get_function() helper"]
        AllFuncs["idautils.Functions()"]
    end

    QueryInput --> LF
    LF --> ParseQuery
    ParseQuery -->|Fast path match| GetFunc
    ParseQuery -->|BADADDR| NameEA
    NameEA --> GetFunc
    LF -->|Query is '*' or empty| AllFuncs
    AllFuncs --> GetFunc
```

*   **`lookup_funcs()`**: Accepts single queries or batch lists. It utilizes `_parse_func_query()` for fast-path resolution of hexadecimal addresses and `sub_` prefixed IDA auto-names, falling back to `idaapi.get_name_ea()` [src/ida_pro_mcp/ida_mcp/api_core.py:187-206]().
*   **`entity_query()`**: Provides generic, paginated querying across different entity kinds (`functions`, `globals`, `strings`, `imports`, `segments`) with filtering and sorting support [src/ida_pro_mcp/ida_mcp/api_core.py:101-107]().

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:1-262]()

---

## Globals, Imports, Segments, and Local Types

Additional core listing tools extract symbol tables, external references, memory map segments, and type definitions:

| Tool Function | Description | Underlying IDA API | Return TypedDict |
|---------------|-------------|--------------------|------------------|
| `list_globals()` | Enumerates data variables (non-function named addresses) | `idautils.Names()`, `idaapi.get_func()` | `Global` |
| `imports()` / `imports_query()` | Enumerates imported symbols across modules | `ida_nalt.enum_import_names()`, `get_import_module_qty()` | `Import` |
| `segments()` | Enumerates memory segments and permissions | `ida_segment.get_segm_qty()`, `idaapi.getnseg()` | Segment dict |
| `local_types()` | Enumerates UDTs and typedefs in the TIL library | `ida_typeinf.get_ordinal_limit()`, `get_numbered_type()` | Type declaration string |

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:1-262]()

---

## Text Search and Regex Matching

The module supplies powerful search routines over disassembled text, comments, and regular expressions.

*   **`search_text()`**: Searches IDB lines for matching disasm text or comments, returning structured hits with address, function name, segment, and line matches [src/ida_pro_mcp/ida_mcp/api_core.py:127-144]().
*   **`find_regex()`**: Executes regular expression matching against cached strings or binary content, returning match counts and pagination cursors [src/ida_pro_mcp/ida_mcp/api_core.py:120-125]().

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:120-145]()

---

## Number Conversion

*   **`int_convert()`**: Converts numeric inputs between decimal, hexadecimal, binary, and ASCII representations with automatic size inference and overflow checking [src/ida_pro_mcp/ida_mcp/api_core.py:84-88]().

Sources: [src/ida_pro_mcp/ida_mcp/api_core.py:84-88]()

---

# Page: Analysis and Disassembly

# Analysis and Disassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_analysis.py](src/ida_pro_mcp/ida_mcp/api_analysis.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis.py](src/ida_pro_mcp/ida_mcp/tests/test_api_analysis.py)

</details>



This page documents the analysis and disassembly capabilities provided by `api_analysis.py`, `api_composite.py`, and `api_survey.py`. These modules expose comprehensive code analysis functions through the MCP interface, ranging from low-level instruction decoding to high-level binary triage [src/ida_pro_mcp/ida_mcp/api_analysis.py:16-19](), [src/ida_pro_mcp/ida_mcp/api_composite.py:8-15](), [src/ida_pro_mcp/ida_mcp/api_survey.py:1-20]().

## Overview

The analysis subsystem is organized into functional layers:

| Category | Module | Key Functions |
|----------|-----------|---------------|
| **Low-Level Analysis** | `api_analysis.py` | `decompile`, `disasm`, `xrefs_to`, `basic_blocks`, `find_bytes`, `insn_query` |
| **Aggregated Analysis** | `api_composite.py` | `analyze_function`, `analyze_component`, `trace_data_flow` |
| **Binary Triage** | `api_survey.py` | `survey_binary` |

All functions are decorated with `@tool` and `@idasync` (or the read-only equivalent), ensuring thread-safe execution on IDA's main thread and automatic registration in the MCP tool registry [src/ida_pro_mcp/ida_mcp/rpc.py:1-50](), [src/ida_pro_mcp/ida_mcp/sync.py:1-30]().

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:16-19](), [src/ida_pro_mcp/ida_mcp/api_composite.py:8-15](), [src/ida_pro_mcp/ida_mcp/api_survey.py:1-20]()

## Module Architecture

The following diagram shows how the analysis modules bridge Natural Language Space (MCP Tools) to Code Entity Space (IDA SDK).

**Diagram: Analysis API Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space (MCP Tools)"
        T_SURVEY["survey_binary"]
        T_ANALYZE_FUNC["analyze_function"]
        T_DECOMPILE["decompile"]
        T_XREFS["xrefs_to"]
        T_INSN_QUERY["insn_query"]
    end
    
    subgraph "Code Entity Space (ida_mcp)"
        M_SURVEY["api_survey.py"]
        M_COMPOSITE["api_composite.py"]
        M_ANALYSIS["api_analysis.py"]
        U_UTILS["utils.py"]
    end

    subgraph "IDA SDK Entities"
        SDK_HEXRAYS["ida_hexrays.cfunc_t"]
        SDK_FUNC["ida_funcs.func_t"]
        SDK_XREF["idautils.XrefsTo"]
        SDK_FLOW["idaapi.FlowChart"]
        SDK_UA["ida_ua.insn_t"]
    end
    
    T_SURVEY --> M_SURVEY
    T_ANALYZE_FUNC --> M_COMPOSITE
    T_DECOMPILE --> M_ANALYSIS
    T_XREFS --> M_ANALYSIS
    T_INSN_QUERY --> M_ANALYSIS
    
    M_SURVEY --> U_UTILS
    M_COMPOSITE --> M_ANALYSIS
    M_ANALYSIS --> U_UTILS
    
    U_UTILS --> SDK_HEXRAYS
    M_ANALYSIS --> SDK_FUNC
    M_ANALYSIS --> SDK_XREF
    M_ANALYSIS --> SDK_FLOW
    M_ANALYSIS --> SDK_UA
```

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:4-18](), [src/ida_pro_mcp/ida_mcp/api_composite.py:10-24](), [src/ida_pro_mcp/ida_mcp/api_survey.py:12-14]()

## Binary Triage: api_survey.py

The `survey_binary` tool is designed for initial "triage" of a binary. In a single call, it aggregates metadata, imports (categorized by capability), entrypoints, and "interesting" strings and functions.

### Implementation Details
- **Import Classification**: Uses regex patterns in `_IMPORT_CATEGORIES` to categorize imports into `crypto`, `network`, `process`, `registry`, and `file_io` [src/ida_pro_mcp/ida_mcp/api_survey.py:109-115]().
- **Function Classification**: The `_classify_func` helper labels functions as `thunk`, `wrapper`, `leaf`, `dispatcher`, or `complex` based on size and callee counts [src/ida_pro_mcp/ida_mcp/api_survey.py:256-281]().
- **Performance Caps**: Limits iteration to `_MAX_FUNC_ITER` (10,000) and `_MAX_STRING_ITER` (5,000) to ensure the tool returns within the MCP timeout [src/ida_pro_mcp/ida_mcp/api_survey.py:98-102]().
- **Interesting Strings**: `_build_interesting_strings` identifies strings with high cross-reference counts (up to `_MAX_XREFS_PER_STRING`) [src/ida_pro_mcp/ida_mcp/api_survey.py:225-247]().
- **Metadata**: Collects MD5 and SHA256 hashes of the input file by reading the file at `ida_nalt.get_input_file_path()` [src/ida_pro_mcp/ida_mcp/api_survey.py:136-153]().

Sources: [src/ida_pro_mcp/ida_mcp/api_survey.py:1-281]()

## Aggregated Analysis: api_composite.py

The `analyze_function` and `analyze_component` tools reduce LLM "chattiness" by combining multiple analysis steps into a single request.

### analyze_function
This tool performs a "compact" analysis of a function via `_analyze_function_internal` [src/ida_pro_mcp/ida_mcp/api_composite.py:211-218](). It includes:
- **Capped Decompilation**: Returns up to 100 lines of pseudocode via `_cap_decompile` [src/ida_pro_mcp/ida_mcp/api_composite.py:27](), [src/ida_pro_mcp/ida_mcp/api_composite.py:179-190]().
- **Filtered Constants**: `_filter_constants` excludes "boring" constants like 0, 1, or -1 [src/ida_pro_mcp/ida_mcp/api_composite.py:32](), [src/ida_pro_mcp/ida_mcp/api_composite.py:165-177]().
- **Metadata**: Prototype, size, callers, callees, and cyclomatic complexity (calculated via `_basic_block_info`) [src/ida_pro_mcp/ida_mcp/api_composite.py:146-163]().

### trace_data_flow
Traces data flow through cross-references and call graphs to identify potential origins or sinks of data. It returns a list of nodes and edges representing the flow [src/ida_pro_mcp/ida_mcp/api_composite.py:105-127]().

Sources: [src/ida_pro_mcp/ida_mcp/api_composite.py:1-218]()

## Core Analysis Functions: api_analysis.py

### decompile
The `decompile` function retrieves Hex-Rays pseudocode. It uses `decompile_function_safe` from `utils.py` to handle decompiler failures gracefully [src/ida_pro_mcp/ida_mcp/api_analysis.py:27]().

**Implementation Flow:**
```mermaid
flowchart TD
    A["decompile(addrs)"] --> B["normalize_list_input"]
    B --> C["For each address"]
    C --> D["parse_address"]
    D --> E["decompile_function_safe"]
    E --> F{"Decompilation OK?"}
    F -->|"No"| G["Return error dict"]
    F -->|"Yes"| H["Format with line/address comments"]
    H --> I["Return success dict"]
```
Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-50](), [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis.py:43-182]()

### disasm
The `disasm` function retrieves assembly instructions with cursor-based pagination support via `ResultCursor` [src/ida_pro_mcp/ida_mcp/api_analysis.py:53-78](). It handles both function code and arbitrary addresses.

**Signature:**
```python
@tool
@idasync
def disasm(
    addrs: Annotated[list[str] | str, "Function addresses or names"],
    max_instructions: Annotated[int, "Max instructions to return (default 5000)"] = 5000,
    offset: Annotated[int, "Instruction offset for pagination"] = 0,
) -> list[DisasmResult]
```
Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:18-20](), [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis.py:184-220]()

### Cross-References (xrefs_to)
Finds all cross-references to specified addresses, distinguishing between code and data references. It uses `get_all_xrefs` from `utils.py` to traverse the IDB [src/ida_pro_mcp/ida_mcp/api_analysis.py:32]().

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:32](), [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis.py:1-35]()

### Control Flow: basic_blocks
Retrieves control flow graph basic blocks for functions using `idaapi.FlowChart` [src/ida_pro_mcp/ida_mcp/api_analysis.py:43]().

**BasicBlock Structure:**
- `start_ea`: Block start address (hex)
- `end_ea`: Block end address (hex)
- `succs`: List of successor block start addresses
- `preds`: List of predecessor block start addresses

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:43](), [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis.py:30]()

## Pattern Matching and Search

### find_bytes
Searches for byte patterns in the binary, supporting wildcards (`??`). It uses `compat.raw_bin_search` to ensure compatibility across IDA versions [src/ida_pro_mcp/ida_mcp/api_analysis.py:50]().

**Example Pattern:** `"48 8B 05 ?? ?? ?? ??"` (mov rax, [rip+offset])

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:50](), [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis.py:29]()

### insn_query
Provides advanced instruction-level searching. It can filter by mnemonic, operands (`op0`, `op1`, `op2`), or segments [src/ida_pro_mcp/ida_mcp/api_analysis.py:247-261](). It uses `InsnPattern` to define the search criteria [src/ida_pro_mcp/ida_mcp/api_analysis.py:46]().

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:46](), [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis.py:26]()

### search
Unified search across multiple types: `string`, `immediate`, `data_ref`, and `code_ref` [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-50]().
- **String Search**: Uses `_get_strings_cache` from `api_core.py` to speed up repeated queries [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-50]().
- **Immediate Search**: Scans instructions for specific numeric values, resolving them to the start of the instruction using `_value_candidates_for_immediate` [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-50]().

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:1-50]()

## Comparison: Disassembly vs. Decompilation

| Feature | Disassembly (`disasm`) | Decompilation (`decompile`) |
|---------|------------------------|-----------------------------|
| **Abstraction** | Low (Instructions) | High (C-like) |
| **Prerequisites** | None | Hex-Rays License |
| **Variables** | Registers/Stack Offsets | Named Variables |
| **Control Flow** | Jumps/Labels | if/while/for Loops |

Sources: [src/ida_pro_mcp/ida_mcp/api_analysis.py:53-78]()

---

# Page: Memory and Modification

# Memory and Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_composite.py](src/ida_pro_mcp/ida_mcp/api_composite.py)
- [src/ida_pro_mcp/ida_mcp/api_memory.py](src/ida_pro_mcp/ida_mcp/api_memory.py)
- [src/ida_pro_mcp/ida_mcp/api_modify.py](src/ida_pro_mcp/ida_mcp/api_modify.py)
- [src/ida_pro_mcp/ida_mcp/api_python.py](src/ida_pro_mcp/ida_mcp/api_python.py)
- [src/ida_pro_mcp/ida_mcp/api_stack.py](src/ida_pro_mcp/ida_mcp/api_stack.py)
- [src/ida_pro_mcp/ida_mcp/api_survey.py](src/ida_pro_mcp/ida_mcp/api_survey.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_typed_fixture.py](src/ida_pro_mcp/ida_mcp/tests/test_typed_fixture.py)

</details>



This document covers memory operations and database modifications exposed through four API modules: `api_memory.py` for reading and writing memory, `api_modify.py` for comments, assembly patching, and renaming, `api_stack.py` for stack frame variable management, and `api_composite.py` for aggregated analysis. These functions enable AI assistants to inspect and modify both binary memory data and IDA Pro analysis metadata.

For read-only analysis operations, see page 4.2 (Analysis and Disassembly) and page 4.3 (Core IDB Operations). For type system operations, see page 4.6.

Sources: [src/ida_pro_mcp/ida_mcp/api_memory.py:1-25](), [src/ida_pro_mcp/ida_mcp/api_modify.py:1-33](), [src/ida_pro_mcp/ida_mcp/api_stack.py:1-6](), [src/ida_pro_mcp/ida_mcp/api_composite.py:1-25]()

## Overview and Module Structure

Memory and modification operations are partitioned across specialized modules within the `ida_pro_mcp.ida_mcp` package. Each tool function is registered using the `@tool` decorator and guarded by `@idasync` to ensure thread-safe execution on IDA's main thread.

| Module | Primary Decorator | Key Operations |
|--------|------------------|----------------|
| `api_memory.py` | `@tool`, `@idasync` | `get_bytes`, `get_int`, `get_string`, `get_global_value`, `patch`, `put_int` |
| `api_modify.py` | `@tool`, `@idasync` | `add_bookmark`, `set_comments`, `append_comments`, `patch_asm`, `rename` |
| `api_stack.py` | `@tool`, `@idasync` | `stack_frame`, `declare_stack`, `delete_stack` |
| `api_composite.py` | `@tool`, `@idasync` | `analyze_function`, `analyze_component`, `diff_before_after`, `trace_data_flow` |

Title: "MemoryAndModificationArchitecture"
```mermaid
graph TB
    subgraph "api_memory.py"
        MemoryRead["MemoryRead"] --> get_bytes["get_bytes"]
        IntRead["IntRead"] --> get_int["get_int"]
        StringRead["StringRead"] --> get_string["get_string"]
        GlobalValueResult["GlobalValueResult"] --> get_global_value["get_global_value"]
    end
    
    subgraph "api_modify.py"
        CommentOp["CommentOp"] --> set_comments["set_comments"]
        CommentAppendOp["CommentAppendOp"] --> append_comments["append_comments"]
        AsmPatchOp["AsmPatchOp"] --> patch_asm["patch_asm"]
        RenameBatch["RenameBatch"] --> rename["rename"]
        BookmarkResult["BookmarkResult"] --> add_bookmark["add_bookmark"]
    end
    
    subgraph "api_stack.py"
        StackVarDecl["StackVarDecl"] --> declare_stack["declare_stack"]
        StackVarDelete["StackVarDelete"] --> delete_stack["delete_stack"]
        StackFrameResult["StackFrameResult"] --> stack_frame["stack_frame"]
    end

    subgraph "api_composite.py"
        CompositeAnalysis["CompositeAnalysis"] --> analyze_function["analyze_function"]
    end
    
    get_bytes --> ida_bytes_get_bytes["ida_bytes.get_bytes"]
    set_comments --> ida_hexrays_decompile_checked["decompile_checked"]
    patch_asm --> idautils_Assemble["idautils.Assemble"]
    rename --> idaapi_set_name["idaapi.set_name"]
    stack_frame --> get_stack_frame_variables_internal["get_stack_frame_variables_internal"]
    add_bookmark --> idc_put_bookmark["idc.put_bookmark"]
```

Sources: [src/ida_pro_mcp/ida_mcp/api_memory.py:70-226](), [src/ida_pro_mcp/ida_mcp/api_modify.py:114-300](), [src/ida_pro_mcp/ida_mcp/api_stack.py:44-113](), [src/ida_pro_mcp/ida_mcp/api_composite.py:35-128]()

## Memory Reading Operations (api_memory.py)

The `api_memory.py` module provides robust memory inspection routines capable of handling batch requests and cross-segment BSS states safely.

### Typed Integer Reads and Parsing

The `get_int` tool decodes fixed-size integers from specific addresses according to explicit type signatures (e.g., `i8`, `u16le`, `i64be`) [src/ida_pro_mcp/ida_mcp/api_memory.py:131-161](). Input parsing is delegated to `_parse_int_class`, which extracts bit width, sign, and byte order [src/ida_pro_mcp/ida_mcp/api_memory.py:93-110]().

| Type Identifier (`ty`) | Bit Width | Signedness | Endianness |
|------------------------|-----------|------------|------------|
| `u8`                   | 8         | Unsigned   | N/A        |
| `i16le`                | 16        | Signed     | Little     |
| `u32be`                | 32        | Unsigned   | Big        |
| `i64le`                | 64        | Signed     | Little     |

Sources: [src/ida_pro_mcp/ida_mcp/api_memory.py:93-161]()

### Byte Arrays, Strings, and Global Values

- **`get_bytes`**: Reads raw byte regions using `read_bytes_bss_safe` and formats them into space-separated hexadecimal strings (`0x00`) [src/ida_pro_mcp/ida_mcp/api_memory.py:72-90]().
- **`get_string`**: Extracts null-terminated string literals using `idaapi.get_strlit_contents` and decodes them to UTF-8 [src/ida_pro_mcp/ida_mcp/api_memory.py:166-187]().
- **`get_global_value`**: Resolves global symbols or addresses and leverages `get_global_variable_value_internal` to inspect type structures or raw bytes [src/ida_pro_mcp/ida_mcp/api_memory.py:190-250]().

Title: "GlobalValueLookupFlow"
```mermaid
flowchart TD
    QueryInput["QueryInput"] --> looks_like_address["looks_like_address"]
    looks_like_address -->|Yes| parse_address["parse_address"]
    looks_like_address -->|No| get_name_ea["idaapi.get_name_ea"]
    parse_address --> get_global_variable_value_internal["get_global_variable_value_internal"]
    get_name_ea --> get_global_variable_value_internal
    get_global_variable_value_internal --> get_tinfo["ida_nalt.get_tinfo"]
    get_tinfo --> get_size["tif.get_size"]
    get_size -->|Size_1_2_4_8| read_int_bss_safe["read_int_bss_safe"]
    get_size -->|Array_Or_String| get_strlit_contents["idaapi.get_strlit_contents"]
```

Sources: [src/ida_pro_mcp/ida_mcp/api_memory.py:70-250]()

## Modification and Patching Operations (api_modify.py)

The `api_modify.py` module manages database mutations, comments, assembly patching, entity renaming, and bookmarks.

### Comment Management and Hex-Rays Integration

`set_comments` and `append_comments` update disassembly comments via `idaapi.set_cmt` and synchronize changes with the Hex-Rays decompiler [src/ida_pro_mcp/ida_mcp/api_modify.py:164-252](). When setting decompiler comments, the function decompiles the target function, maps statement addresses using `cfunc.get_eamap()`, and applies user comments via `cfunc.set_user_cmt()` and `cfunc.save_user_cmts()` [src/ida_pro_mcp/ida_mcp/api_modify.py:186-235]().

Sources: [src/ida_pro_mcp/ida_mcp/api_modify.py:164-252]()

### Unified Renaming Architecture

The `rename` tool accepts a batched payload (`RenameBatch`) and delegates execution to specialized internal handlers based on entity scope [src/ida_pro_mcp/ida_mcp/api_modify.py:57-88]().

| Entity Scope | Handler Function | Underlying IDA API |
|--------------|------------------|--------------------|
| `func`       | `_rename_funcs`  | `idaapi.set_name(ea, name)` [src/ida_pro_mcp/ida_mcp/api_modify.py:356-379]() |
| `data`       | `_rename_globals`| `idaapi.set_name(ea, name)` [src/ida_pro_mcp/ida_mcp/api_modify.py:382-400]() |
| `local`      | `_rename_locals` | `ida_hexrays.rename_lvar` [src/ida_pro_mcp/ida_mcp/api_modify.py:403-432]() |
| `stack`      | `_rename_stack`  | `ida_frame.define_stkvar` [src/ida_pro_mcp/ida_mcp/api_modify.py:435-490]() |

Sources: [src/ida_pro_mcp/ida_mcp/api_modify.py:57-88], [src/ida_pro_mcp/ida_mcp/api_modify.py:356-490]()

## Stack Frame Operations (api_stack.py)

The `api_stack.py` module exposes operations for inspecting and mutating function stack frames.

- **`stack_frame`**: Resolves function addresses and invokes `get_stack_frame_variables_internal` to retrieve structured local variable and argument definitions [src/ida_pro_mcp/ida_mcp/api_stack.py:44-61]().
- **`declare_stack`**: Defines new stack variables using `ida_frame.define_stkvar()` after validating the function frame and type definition [src/ida_pro_mcp/ida_mcp/api_stack.py:66-106]().
- **`delete_stack`**: Locates stack frame members via `tinfo_get_udm()`, verifies they are neither special frame members nor arguments, and removes them using `ida_frame.delete_frame_members()` [src/ida_pro_mcp/ida_mcp/api_stack.py:111-183]().

Sources: [src/ida_pro_mcp/ida_mcp/api_stack.py:44-183]()

## Aggregated Analysis (api_composite.py)

The `api_composite.py` module reduces LLM round-trip overhead by combining function metadata, CFG metrics, decompile output, references, strings, and constants into single composite payloads [src/ida_pro_mcp/ida_mcp/api_composite.py:1-128]().

Title: "AggregatedFunctionAnalysisFlow"
```mermaid
graph TD
    analyze_function["analyze_function"] --> _analyze_function_internal["_analyze_function_internal"]
    _analyze_function_internal --> get_prototype["get_prototype"]
    _analyze_function_internal --> decompile_function_safe["decompile_function_safe"]
    _analyze_function_internal --> extract_function_strings["extract_function_strings"]
    _analyze_function_internal --> _filter_constants["_filter_constants"]
    _analyze_function_internal --> get_callers["get_callers"]
    _analyze_function_internal --> get_callees["get_callees"]
    _analyze_function_internal --> _basic_block_info["_basic_block_info"]
```

Sources: [src/ida_pro_mcp/ida_mcp/api_composite.py:1-198]()

---

# Page: Debugging Operations

# Debugging Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_debug.py](src/ida_pro_mcp/ida_mcp/api_debug.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_debug.py](src/ida_pro_mcp/ida_mcp/tests/test_api_debug.py)

</details>



This page documents the debugging operations API module [src/ida_pro_mcp/ida_mcp/api_debug.py](). This module provides comprehensive debugger control functionality, including process control, breakpoint management, register inspection, call stack analysis, and debugger memory operations. All functions in this module are marked with the `@unsafe` decorator and require explicit enablement via the `--unsafe` flag, as they can execute arbitrary code paths and modify program state.

**Security Note**: Debugging operations are disabled by default. To enable them, MCP clients must be configured with `--unsafe` in their command-line arguments. See [4.1]() for API structure overview and [3.1]() for server configuration details.

For Python code execution capabilities, see [4.6](). For non-debugging memory operations, see [4.4]().

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:1-9](), [src/ida_pro_mcp/ida_mcp/rpc.py:112-126]()

## Module Architecture

The debugging API integrates with IDA Pro's debugging subsystem through the `ida_dbg`, `ida_idd`, and `idaapi` modules. All operations execute on IDA's main thread through the decorator chain and verify debugger state before execution.

### Debugging API Component Mapping

Title: "Debugging API Request Flow and Component Mapping"
```mermaid
graph TB
    Client["MCP Client<br/>JSON-RPC Request"]
    
    subgraph "Decorator Chain"
        Tool["@tool<br/>rpc.py"]
        IdaSync["@idasync<br/>sync.py"]
        Unsafe["@unsafe<br/>rpc.py"]
    end
    
    subgraph "api_debug.py Functions"
        Control["dbg_start<br/>dbg_exit<br/>dbg_continue<br/>dbg_step_into<br/>dbg_step_over<br/>dbg_run_to"]
        Breakpoints["dbg_bps<br/>dbg_add_bp<br/>dbg_delete_bp<br/>dbg_enable_bp"]
        Registers["dbg_regs<br/>dbg_regs_thread<br/>dbg_regs_cur<br/>dbg_gpregs_thread<br/>dbg_current_gpregs<br/>dbg_regs_for_thread<br/>dbg_current_regs"]
        Memory["dbg_read_mem<br/>dbg_write_mem"]
        Stack["dbg_callstack"]
    end
    
    subgraph "Helper Functions"
        Ensure["dbg_ensure_active<br/>dbg_ensure_suspended"]
        RegHelpers["_get_registers_for_thread<br/>_get_registers_general_for_thread<br/>_get_registers_specific_for_thread"]
        ListBps["list_breakpoints<br/>Enumerates breakpoints"]
    end
    
    subgraph "IDA Debugging APIs"
        IDADbg["ida_dbg module<br/>get_ip_val<br/>get_thread_qty<br/>get_reg_vals<br/>collect_stack_trace<br/>add_bpt/del_bpt/enable_bpt<br/>get_bpt_qty/getn_bpt"]
        IDAIdd["ida_idd module<br/>get_dbg<br/>debugger_t<br/>regvals_t/regval_t<br/>call_stack_t<br/>modinfo_t"]
        IdaApi["idaapi module<br/>start_process<br/>exit_process<br/>continue_process<br/>step_into/step_over<br/>run_to<br/>dbg_read_memory<br/>dbg_write_memory<br/>BPT_SOFT<br/>BADADDR"]
    end
    
    Client --> Tool
    Tool --> IdaSync
    IdaSync --> Unsafe
    Unsafe --> Control
    Unsafe --> Breakpoints
    Unsafe --> Registers
    Unsafe --> Memory
    Unsafe --> Stack
    
    Control --> Ensure
    Breakpoints --> Ensure
    Breakpoints --> ListBps
    Registers --> Ensure
    Registers --> RegHelpers
    Memory --> Ensure
    Stack --> Ensure
    
    Control --> IdaApi
    Breakpoints --> IDADbg
    Breakpoints --> IdaApi
    Registers --> IDADbg
    Registers --> IDAIdd
    Memory --> IdaApi
    Stack --> IDADbg
    Stack --> IDAIdd
    
    Ensure --> IDAIdd
    Ensure --> IDADbg
    RegHelpers --> IDADbg
    RegHelpers --> IDAIdd
    ListBps --> IDADbg
```

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:14-36](), [src/ida_pro_mcp/ida_mcp/api_debug.py:145-164](), [src/ida_pro_mcp/ida_mcp/api_debug.py:263-277]()

### Type System

The debugging API uses TypedDicts to define request and response structures:

| Type | Purpose | Source |
|------|---------|--------|
| `DebugControlResult` | Result of execution control | [src/ida_pro_mcp/ida_mcp/api_debug.py:39-48]() |
| `BreakpointResult` | Result of BP operation | [src/ida_pro_mcp/ida_mcp/api_debug.py:50-56]() |
| `ThreadRegistersResult` | Register data for a thread | [src/ida_pro_mcp/ida_mcp/api_debug.py:58-62]() |
| `StackFrameInfo` | Single call stack frame | [src/ida_pro_mcp/ida_mcp/api_debug.py:64-68]() |
| `DebugMemoryReadResult` | Live memory read data | [src/ida_pro_mcp/ida_mcp/api_debug.py:70-75]() |
| `DebugMemoryWriteResult` | Result of memory write | [src/ida_pro_mcp/ida_mcp/api_debug.py:77-82]() |

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:39-82]()

## Debugger Control Operations

Debugger control functions manage the debugging session lifecycle. A key feature is the batch-mode management during startup to prevent IDA dialogs from blocking execution.

### Control State Transitions

Title: "Debugger Execution State Transitions"
```mermaid
graph TB
    Start["dbg_start"]
    Exit["dbg_exit"]
    Continue["dbg_continue"]
    RunTo["dbg_run_to"]
    StepInto["dbg_step_into"]
    StepOver["dbg_step_over"]
    
    subgraph "Debugger State"
        NotRunning["not_running"]
        Running["running"]
        Suspended["suspended"]
    end
    
    subgraph "IDA API Calls"
        StartProcess["idaapi.start_process"]
        ExitProcess["idaapi.exit_process"]
        ContinueProc["idaapi.continue_process"]
        RunToAPI["idaapi.run_to"]
        StepIntoAPI["idaapi.step_into"]
        StepOverAPI["idaapi.step_over"]
    end
    
    NotRunning -->|"dbg_start"| Start
    Start -->|"_arm_dbg_start_batch_hook"| StartProcess
    StartProcess -->|"Success"| Suspended
    
    Running -->|"dbg_exit"| Exit
    Exit --> ExitProcess
    ExitProcess --> NotRunning
    
    Suspended -->|"dbg_continue"| Continue
    Continue --> ContinueProc
    ContinueProc --> Running
    
    Suspended -->|"dbg_run_to(addr)"| RunTo
    RunTo --> RunToAPI
    RunToAPI --> Suspended
    
    Suspended -->|"dbg_step_into"| StepInto
    StepInto --> StepIntoAPI
    StepIntoAPI --> Suspended
    
    Suspended -->|"dbg_step_over"| StepOver
    StepOver --> StepOverAPI
    StepOverAPI --> Suspended
```

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:280-455](), [src/ida_pro_mcp/ida_mcp/tests/test_api_debug.py:52-195]()

### Functions

* **`dbg_start()`** [src/ida_pro_mcp/ida_mcp/api_debug.py:326-370]()
  - Starts the debugger session.
  - If no breakpoints exist, adds software breakpoints at all entry points via `ida_entry.get_entry_qty()`.
  - Uses `_DbgStartBatchHook` [src/ida_pro_mcp/ida_mcp/api_debug.py:280-323]() to set IDA to batch mode during startup, preventing blocking UI dialogs.
  - The hook captures the *pre-call* batch state to ensure headless workflows remain in batch mode after startup [src/ida_pro_mcp/ida_mcp/tests/test_api_debug.py:131-167]().
  - Returns: `DebugControlResult` with current state and IP.

* **`dbg_exit()`** [src/ida_pro_mcp/ida_mcp/api_debug.py:377-385]()
  - Terminates active debugger session via `idaapi.exit_process()`.

* **`dbg_continue()`** [src/ida_pro_mcp/ida_mcp/api_debug.py:392-402]()
  - Resumes execution via `idaapi.continue_process()`.

* **`dbg_run_to(addr)`** [src/ida_pro_mcp/ida_mcp/api_debug.py:409-421]()
  - Runs debuggee until `addr` via `idaapi.run_to()`.

* **`dbg_step_into()`** [src/ida_pro_mcp/ida_mcp/api_debug.py:428-438]()
  - Single steps into calls via `idaapi.step_into()`.

* **`dbg_step_over()`** [src/ida_pro_mcp/ida_mcp/api_debug.py:445-455]()
  - Single steps over calls via `idaapi.step_over()`.

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:280-455](), [src/ida_pro_mcp/ida_mcp/tests/test_api_debug.py:52-195]()

## Breakpoint Management

Breakpoint operations manage software breakpoints. The module supports conditional breakpoints and specific scripting languages (IDC/Python).

### Breakpoint Operations

* **`dbg_bps()`** [src/ida_pro_mcp/ida_mcp/api_debug.py:467-469]()
  - Lists all breakpoints via `list_breakpoints()`.

* **`dbg_add_bp(addrs, condition, language)`** [src/ida_pro_mcp/ida_mcp/api_debug.py:476-512]()
  - Adds breakpoints at one or more addresses.
  - If `condition` is provided, it sets the breakpoint condition and the specified `language` [src/ida_pro_mcp/ida_mcp/api_debug.py:249-260]().

* **`dbg_delete_bp(addrs)`** [src/ida_pro_mcp/ida_mcp/api_debug.py:518-538]()
  - Deletes breakpoints at specified addresses via `ida_dbg.del_bpt()`.

* **`dbg_enable_bp(items)`** [src/ida_pro_mcp/ida_mcp/api_debug.py:544-572]()
  - Enables or disables breakpoints based on a list of `BreakpointOp` items.

* **`dbg_set_bp_condition(items)`** [src/ida_pro_mcp/ida_mcp/api_debug.py:578-615]()
  - Sets or clears conditions for breakpoints using `BreakpointConditionOp`.

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:467-615](), [src/ida_pro_mcp/ida_mcp/tests/test_api_debug.py:19-50]()

## Register Inspection

Registers are retrieved by thread. The system differentiates between General Purpose (GP) registers and the full register set.

### Register Retrieval Pipeline

Title: "Register Retrieval and Formatting Pipeline"
```mermaid
graph TB
    subgraph "api_debug.py Helpers"
        GetAll["_get_registers_for_thread<br/>tid"]
        GetGP["_get_registers_general_for_thread<br/>tid"]
        GetSpec["_get_registers_specific_for_thread<br/>tid, names"]
    end
    
    subgraph "IDA Pro Kernel"
        GetRegVals["ida_dbg.get_reg_vals"]
        DbgRegs["dbg.regs(index)"]
        PyVal["rv.pyval(dtype)"]
    end
    
    GetAll --> GetRegVals
    GetRegVals --> DbgRegs
    DbgRegs --> PyVal
    PyVal -->|"Format to Hex/String"| GetAll
    
    GetGP --> GetAll
    GetGP -->|"Filter GP set"| ResultGP["ThreadRegisters"]
    
    GetSpec --> GetAll
    GetSpec -->|"Filter by names"| ResultSpec["ThreadRegisters"]
```

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:88-115](), [src/ida_pro_mcp/ida_mcp/api_debug.py:166-224]()

### Register Functions

* **`dbg_regs()`**: All registers for all threads [src/ida_pro_mcp/ida_mcp/api_debug.py:626-633]().
* **`dbg_regs_thread(tids)`**: All registers for specific threads [src/ida_pro_mcp/ida_mcp/api_debug.py:639-666]().
* **`dbg_regs_cur()`**: All registers for the current thread [src/ida_pro_mcp/ida_mcp/api_debug.py:672-676]().
* **`dbg_gpregs_thread(tids)`**: GP registers for specific threads [src/ida_pro_mcp/ida_mcp/api_debug.py:682-709]().
* **`dbg_current_gpregs()`**: GP registers for current thread [src/ida_pro_mcp/ida_mcp/api_debug.py:715-719]().

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:623-719]()

## Call Stack and Memory

* **`dbg_callstack()`** [src/ida_pro_mcp/ida_mcp/api_debug.py:764-804]()
  - Collects a stack trace for the current thread using `ida_dbg.collect_stack_trace()`.
  - Symbolicates frames using `ida_name.get_nice_colored_name()` and identifies modules via `ida_dbg.get_module_info()`.

* **`dbg_read_mem(regions)`** [src/ida_pro_mcp/ida_mcp/api_debug.py:815-852]()
  - Reads memory from the live process via `idaapi.dbg_read_memory()`.

* **`dbg_write_mem(regions)`** [src/ida_pro_mcp/ida_mcp/api_debug.py:858-883]()
  - Patches live process memory via `idaapi.dbg_write_memory()`.

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:764-883]()

## State Validation

The module enforces strict state requirements:
* **`dbg_ensure_active()`**: Ensures the debugger is initialized and attached [src/ida_pro_mcp/ida_mcp/api_debug.py:145-154]().
* **`dbg_ensure_suspended()`**: Ensures the process is paused before inspection [src/ida_pro_mcp/ida_mcp/api_debug.py:157-163]().

Sources: [src/ida_pro_mcp/ida_mcp/api_debug.py:145-163]()

---

# Page: Python Execution and Resources

# Python Execution and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_python.py](src/ida_pro_mcp/ida_mcp/api_python.py)
- [src/ida_pro_mcp/ida_mcp/api_resources.py](src/ida_pro_mcp/ida_mcp/api_resources.py)
- [src/ida_pro_mcp/ida_mcp/api_stack.py](src/ida_pro_mcp/ida_mcp/api_stack.py)
- [src/ida_pro_mcp/ida_mcp/api_types.py](src/ida_pro_mcp/ida_mcp/api_types.py)
- [src/ida_pro_mcp/ida_mcp/rpc.py](src/ida_pro_mcp/ida_mcp/rpc.py)

</details>



This page documents the arbitrary Python execution capabilities provided by `api_python.py`, the read-only browsable URI resources implemented in `api_resources.py`, and the type management system spanning `api_types.py` and `api_stack.py`. These modules bridge high-level LLM interactions with raw IDAPython execution, structured IDB state querying, and C/type library manipulations.

---

## Python Execution Architecture (`api_python.py`)

The `api_python.py` module exposes the `py_eval` tool, allowing arbitrary Python code evaluation inside IDA Pro's runtime context [src/ida_pro_mcp/ida_mcp/api_python.py:116-122](). Because this exposes direct access to the IDA SDK and host environment, execution requires the `@unsafe` security gate [src/ida_pro_mcp/ida_mcp/rpc.py:201-204]() and must run on IDA's main thread via `@idasync` [src/ida_pro_mcp/ida_mcp/api_python.py:114]().

### Execution Context and Namespaces

The global environment is constructed per call by `_make_exec_globals`, which populates standard builtins alongside all available `ida_*` modules (such as `ida_bytes`, `ida_hexrays`, `ida_funcs`, `ida_typeinf`) using safe lazy imports [src/ida_pro_mcp/ida_mcp/api_python.py:33-96](). 

Locals maintain persistence across calls using a Jupyter-like session dictionary (`_persisted_locals`), allowing variables and imports defined in earlier calls to remain accessible unless `new_locals=True` is supplied [src/ida_pro_mcp/ida_mcp/api_python.py:105-121]().

### Diagram: Python Execution and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["Execute custom IDAPython code"]
        NL2["Retain local variables across calls"]
    end

    subgraph "CodeEntitySpace"
        PE["py_eval() [api_python.py:116]"]
        MEG["_make_exec_globals() [api_python.py:33]"]
        PL["_persisted_locals [api_python.py:105]"]
        AST["ast.parse() [api_python.py:154]"]
    end

    NL1 --> PE
    NL2 --> PL
    PE --> MEG
    PE --> PL
    PE --> AST
```

**Sources:** [src/ida_pro_mcp/ida_mcp/api_python.py:33-122](), [src/ida_pro_mcp/ida_mcp/rpc.py:201-204]()

### AST Parsing and Jupyter-Style Returns

`py_eval` parses code via `ast.parse` to implement a Jupyter-style evaluation strategy [src/ida_pro_mcp/ida_mcp/api_python.py:152-190]():
1. **Single Expression**: Evaluated directly via `eval()` and returned in the `"result"` field [src/ida_pro_mcp/ida_mcp/api_python.py:168-170]().
2. **Multiple Statements**: If the final statement is an `ast.Expr`, preceding statements are executed via `exec()` and the last expression is evaluated and returned [src/ida_pro_mcp/ida_mcp/api_python.py:171-186]().
3. **Standard Statements**: Plain statements execute via `exec()`, updating `_persisted_locals` [src/ida_pro_mcp/ida_mcp/api_python.py:187-190]().

Standard output and standard error are intercepted using `io.StringIO` during execution and returned alongside the evaluation result in a `PythonExecResult` TypedDict [src/ida_pro_mcp/ida_mcp/api_python.py:99-143]().

**Sources:** [src/ida_pro_mcp/ida_mcp/api_python.py:99-190]()

---

## URI Resource System (`api_resources.py`)

Resources represent browsable, read-only IDB state conforming to the Model Context Protocol resource specification [src/ida_pro_mcp/ida_mcp/api_resources.py:1-5](). They are registered using the `@resource` decorator [src/ida_pro_mcp/ida_mcp/rpc.py:197-198]() and synchronized via `@idasync` [src/ida_pro_mcp/ida_mcp/api_resources.py:35]().

### Diagram: Resource Mapping to Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        R1["Query IDB Metadata"]
        R2["Inspect Segments"]
        R3["Check UI Cursor"]
        R4["List Local Types"]
    end

    subgraph "CodeEntitySpace"
        IM["idb_metadata_resource() [api_resources.py:34]"]
        IS["idb_segments_resource() [api_resources.py:70]"]
        CR["cursor_resource() [api_resources.py:117]"]
        TR["types_resource() [api_resources.py:155]"]
    end

    R1 --> IM
    R2 --> IS
    R3 --> CR
    R4 --> TR
```

**Sources:** [src/ida_pro_mcp/ida_mcp/api_resources.py:34-165](), [src/ida_pro_mcp/ida_mcp/rpc.py:197-198]()

### Key Resource Endpoints

- **`ida://idb/metadata`**: Collects file paths, image bases, and computes MD5, SHA256, and CRC32 hashes of the input file [src/ida_pro_mcp/ida_mcp/api_resources.py:34-67]().
- **`ida://idb/segments`**: Iterates over `idautils.Segments()` to extract segment names, address ranges, sizes, and permissions (`rwx`) [src/ida_pro_mcp/ida_mcp/api_resources.py:70-95]().
- **`ida://cursor`**: Resolves the current screen effective address (`screen_ea`) and wrapping function name [src/ida_pro_mcp/ida_mcp/api_resources.py:117-135]().
- **`ida://struct/{name}`**: Resolves user-defined types (UDTs) via `ida_typeinf.tinfo_t` and returns structured member offsets and sizes [src/ida_pro_mcp/ida_mcp/api_resources.py:191-218]().

**Sources:** [src/ida_pro_mcp/ida_mcp/api_resources.py:34-218]()

---

## Type Management and Stack Operations (`api_types.py`, `api_stack.py`)

Type management tools allow LLMs to declare C structures, manipulate enums idempotently, and manage function stack frames.

### C Type Declarations and Enums

- **`declare_type`**: Takes C type declaration strings and parses them into IDA's local type library using `parse_decls_ctypes` with flags `PT_SIL | PT_EMPTY | PT_TYP` [src/ida_pro_mcp/ida_mcp/api_types.py:158-182]().
- **`enum_upsert`**: Provides an idempotent mechanism to create or extend enums [src/ida_pro_mcp/ida_mcp/api_types.py:185-228](). It checks existing enum definitions using `idc.get_enum`, creates missing enums via `idc.add_enum`, and inserts new members without destructive overwrites [src/ida_pro_mcp/ida_mcp/api_types.py:209-255]().

### Stack Frame Management (`api_stack.py`)

The `api_stack.py` module manages function stack variables:
- **`stack_frame`**: Inspects stack variables for specified function addresses [src/ida_pro_mcp/ida_stack.py:44-61]().
- **`declare_stack`**: Defines stack variables using `ida_frame.define_stkvar` [src/ida_pro_mcp/ida_stack.py:64-106]().
- **`delete_stack`**: Removes stack frame members while validating that target variables are not special frame members or function arguments [src/ida_pro_mcp/ida_stack.py:111-183]().

**Sources:** [src/ida_pro_mcp/ida_mcp/api_types.py:158-255](), [src/ida_pro_mcp/ida_mcp/api_stack.py:44-183]()

---

# Page: Signature Generation (SigMaker)

# Signature Generation (SigMaker)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [src/ida_pro_mcp/ida_mcp/_sigmaker.py](src/ida_pro_mcp/ida_mcp/_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/api_sigmaker.py](src/ida_pro_mcp/ida_mcp/api_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/tests/__init__.py](src/ida_pro_mcp/ida_mcp/tests/__init__.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py](src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py)

</details>



### Purpose and Scope
The signature generation and scanning subsystem (`api_sigmaker.py` and `_sigmaker.py`) provides robust binary pattern creation, multi-format signature export, and fast uniqueness verification for IDA Pro MCP [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:1-10](). It wraps a heavily stripped, headless-safe vendored version of the `ida-sigmaker` engine [src/ida_pro_mcp/ida_mcp/_sigmaker.py:1-35](), stripping out all modal UI forms, progress dialogs, and clipboard code to enable automated LLM-driven reverse engineering.

Sources: `src/ida_pro_mcp/ida_mcp/api_sigmaker.py`, `src/ida_pro_mcp/ida_mcp/_sigmaker.py`

---

### Subsystem Architecture & Data Flow

When an MCP client requests signature generation, the call passes through the decorator chain (`@tool` and `@idasync`) into `api_sigmaker.py` functions, which resolve addresses, build configuration objects, and invoke the underlying `_sigmaker.py` engine classes.

```mermaid
graph TD
    subgraph "MCP Client Space"
        A["ClientRequest"] --> B["make_signature"]
        A --> C["make_signature_for_function"]
        A --> D["make_signature_for_range"]
        A --> E["find_xref_signatures"]
    end

    subgraph "API Layer [src/ida_pro_mcp/ida_mcp/api_sigmaker.py]"
        B --> F["_resolve_addr"]
        C --> F
        D --> F
        E --> F
        F --> G["_make_config"]
    end

    subgraph "Engine Layer [src/ida_pro_mcp/ida_mcp/_sigmaker.py]"
        G --> H["_sm.SignatureMaker"]
        H --> I["_sm.SignatureSearcher"]
        I --> J["idaapi.bin_search or simd_scan"]
    end

    subgraph "Output Formatting"
        H --> K["_format_sig"]
        K --> L["MakeSigResult TypedDict"]
    end

    Sources: ["src/ida_pro_mcp/ida_mcp/api_sigmaker.py:112-250()", "src/ida_pro_mcp/ida_mcp/_sigmaker.py:1-50()"]
```

Sources: `src/ida_pro_mcp/ida_mcp/api_sigmaker.py`, `src/ida_pro_mcp/ida_mcp/_sigmaker.py`

---

### Core API Tools and Data Structures

The `api_sigmaker.py` module exposes four primary MCP tools backed by `TypedDict` output contracts:

*   `make_signature`: Generates the shortest unique byte signature starting at arbitrary memory addresses or symbol names [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:112-166]().
*   `make_signature_for_function`: Resolves input addresses/names to function boundaries and generates a unique entry point signature [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:169-230]().
*   `make_signature_for_range`: Creates a fixed-range byte signature over specified start and end addresses [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:233-280]().
*   `find_xref_signatures`: Discovers cross-reference-based composite signatures for data or function references [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:283-347]().

```mermaid
graph TD
    subgraph "Tool Entrypoints [src/ida_pro_mcp/ida_mcp/api_sigmaker.py]"
        T1["make_signature"] --> R1["MakeSigResult"]
        T2["make_signature_for_function"] --> R2["MakeSigForFunctionResult"]
        T3["make_signature_for_range"] --> R1
        T4["find_xref_signatures"] --> R3["XrefSigResult"]
    end

    subgraph "Normalization & Parsing"
        U1["normalize_list_input"] --> T1
        U2["parse_address / _resolve_addr"] --> T1
    end

    Sources: ["src/ida_pro_mcp/ida_mcp/api_sigmaker.py:81-166()"]
```

Sources: `src/ida_pro_mcp/ida_mcp/api_sigmaker.py`

---

### Signature Formats and Wildcard Policies

The engine supports multiple output representations governed by `_resolve_format()` and `_make_config()` [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:34-59]().

| Format Alias | Output Style Example | Description |
| :--- | :--- | :--- |
| `ida` | `48 8B 05 ? ? ? ? C3` | IDA Pro standard space-separated hex bytes with `?` wildcards [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:26-31]() |
| `x64dbg` | `48:8B05********C3` | x64dbg memory pattern format with colon/asterisk notation [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:26-31]() |
| `mask` | `bytes + mask string` | Raw byte array paired with a mask string [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:26-31]() |
| `bitmask` | Bitmask representation | Detailed bitwise masking structure [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:26-31]() |

#### Wildcard Handling
When `wildcard_operands` is enabled, instruction operands subject to relocation or variance are masked out. Per upstream v1.8.0 updates ported into `_sigmaker.py`, `WildcardPolicy.for_x86` avoids wildcarding immediate literals baked directly into instruction encodings since they remain stable between builds, ensuring maximum signature uniqueness [src/ida_pro_mcp/ida_mcp/_sigmaker.py:16-19]().

Sources: `src/ida_pro_mcp/ida_mcp/api_sigmaker.py`, `src/ida_pro_mcp/ida_mcp/_sigmaker.py`

---

### Uniqueness Verification and Performance Optimizations

To guarantee that generated signatures point to a single location across the entire IDB, `SignatureSearcher.is_unique()` performs scanning operations with key optimizations [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:150]():

1.  **Early-Exit Bailing**: `SignatureSearcher.is_unique` bails out immediately upon encountering the second match instead of enumerating every match in the binary. This optimization drastically speeds up execution on large binaries where short, common instruction prefixes might otherwise match millions of positions [src/ida_pro_mcp/ida_mcp/_sigmaker.py:17-20]().
2.  **Optional SIMD Acceleration**: The engine checks for a compiled `_speedups` (`simd_scan`) module. When present, byte scanning leverages vectorized routines; otherwise, it falls back transparently to `idaapi.bin_search` [src/ida_pro_mcp/ida_mcp/_sigmaker.py:25-29]().
3.  **Cancellation Polling**: Long scan loops poll IDA's cancellation state (`_user_canceled()`) every `_CANCEL_POLL_STRIDE` (65,536 matches) to remain responsive without incurring excessive overhead from pumping the event loop [src/ida_pro_mcp/ida_mcp/_sigmaker.py:98-121]().

Sources: `src/ida_pro_mcp/ida_mcp/_sigmaker.py`, `src/ida_pro_mcp/ida_mcp/api_sigmaker.py`

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [pyproject.toml](pyproject.toml)
- [src/ida_pro_mcp/ida_mcp/_sigmaker.py](src/ida_pro_mcp/ida_mcp/_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/api_sigmaker.py](src/ida_pro_mcp/ida_mcp/api_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/tests/__init__.py](src/ida_pro_mcp/ida_mcp/tests/__init__.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py](src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py)

</details>



This document provides high-level technical information for developers who want to understand, modify, or extend the `ida-pro-mcp` codebase. It outlines project organization, dependencies, core extension patterns, development environments, and testing methodologies. 

As a parent overview, this page summarizes the development ecosystem and links to dedicated child pages for deep dives into specific topics.

## System Architecture for Developers

The `ida-pro-mcp` system implements a multi-component architecture bridging AI assistants with IDA Pro through the Model Context Protocol (MCP). The architecture supports both a GUI proxy/plugin model and a headless supervisor/worker topology using `idalib`.

**Code Entity Mapping: Development Overview**
```mermaid
graph TB
    subgraph "Entry Points [pyproject.toml]"
        Server["ida-pro-mcp<br/>(ida_pro_mcp.server:main)"]
        Idalib["idalib-mcp<br/>(ida_pro_mcp.idalib_supervisor:main)"]
        Test["ida-mcp-test<br/>(ida_pro_mcp.test:main)"]
    end
    
    subgraph "Core Infrastructure [src/ida_pro_mcp/]"
        RPC["rpc.py<br/>MCP Registry"]
        Sync["sync.py<br/>@idasync / @tool_timeout"]
        Compat["compat.py<br/>Cross-Version Bridge"]
    end
    
    subgraph "API Modules [src/ida_pro_mcp/ida_mcp/]"
        Core["api_core.py"]
        Analysis["api_analysis.py"]
        Modify["api_modify.py"]
        Sigmaker["api_sigmaker.py"]
    end
    
    Server --> RPC
    Idalib --> RPC
    Test --> Core
    RPC --> Sync
    Sync --> Core
    Sync --> Analysis
    Compat --> Core
    
    classDef entry fill:#ffffff,stroke:#333,stroke-width:2px
    classDef infra fill:#ffffff,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    classDef api fill:#ffffff,stroke:#333,stroke-width:1px
    
    class Server,Idalib,Test entry
    class RPC,Sync,Compat infra
    class Core,Analysis,Modify,Sigmaker api
```
**Sources:** [pyproject.toml:42-46](), [src/ida_pro_mcp/server.py:1-10](), [src/ida_pro_mcp/idalib_supervisor.py:1-10]()

---

## 5.1 Project Structure
The repository is organized into a proxy server package (`src/ida_pro_mcp/`) that delegates to either an IDA GUI plugin (`src/ida_pro_mcp/ida_mcp/`) or a headless supervisor/worker architecture (`idalib_supervisor.py`, `idalib_server.py`). Additional directories include support profiles, developer docs, and test fixtures.

For repository layout, module roles, and the IDAPython skills reference docs, see [Project Structure](#5.1).
**Sources:** [pyproject.toml:1-60](), [CLAUDE.md:1-25]()

---

## 5.2 Dependencies
Dependency management relies on `uv` and `pyproject.toml`, maintaining locked versions for reproducible builds. Key runtime dependencies include `idapro` (for headless SDK access) and `tomli-w`, alongside vendored MCP transport components (`zeromcp`).

For uv-based dependency management and key packages, see [Dependencies](#5.2).
**Sources:** [pyproject.toml:21-32](), [src/ida_pro_mcp/ida_mcp/zeromcp/README.md:1-10]()

---

## 5.3 Decorator Pattern and Type System
Exposing tools to LLMs relies on a strict decorator chain (`@tool` → `@idasync`/`@tool_timeout` → `@unsafe`) to ensure thread safety against IDA's single-threaded API. API contracts are formalized via `TypedDict` annotations, while `compat.py` bridges differences between IDA 8.x and 9.x SDK versions.

For details on the decorator chain, TypedDict contracts, and cross-version abstraction, see [Decorator Pattern and Type System](#5.3).
**Sources:** [src/ida_pro_mcp/ida_mcp/compat.py:1-200](), [CLAUDE.md:26-69]()

---

## 5.4 Adding New Functionality
Adding new tools or resources follows standard conventions: batch-first designs, robust input normalization via `utils.py`, and structured docstrings that serve as LLM tool descriptions. Modern modules like `api_survey.py` and `api_sigmaker.py` provide clear examples of compound analysis tools.

For a step-by-step guide to adding API tools and resources, see [Adding New Functionality](#5.4).
**Sources:** [CLAUDE.md:41-57](), [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:112-166]()

---

## 5.5 Building and Packaging
Distribution is managed via standard `setuptools` build configurations, helper scripts like `uv-package.sh`, and plugin definition files (`ida-plugin.json`) required by IDA Pro to load the extension properly.

For build config, packaging scripts, and release processes, see [Building and Packaging](#5.5).
**Sources:** [pyproject.toml:38-40](), [CLAUDE.md:86-90]()

---

## 5.6 Development Environment
Setting up an effective development loop involves symlink-based plugin installation, hot-reload capabilities, the MCP Inspector for interactive protocol debugging, and local linting/type-checking configurations.

For symlink installation, hot-reload, and the MCP Inspector, see [Development Environment](#5.6).
**Sources:** [CLAUDE.md:70-91]()

---

## 5.7 Testing Infrastructure
The project includes a custom test harness (`framework.py`, `ida-mcp-test`) that runs suite-based regressions against standardized fixtures (`crackme03.elf`, `typed_fixture.elf`). Tests validate semantic round-trips and error handling across both GUI and headless modes.

For the custom test framework, runner options, and pytest suites, see [Testing Infrastructure](#5.7).
**Sources:** [CLAUDE.md:92-127](), [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py:1-61]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [profiles/readonly.txt](profiles/readonly.txt)
- [profiles/triage.txt](profiles/triage.txt)
- [skills/idapython/SKILL.md](skills/idapython/SKILL.md)
- [src/ida_pro_mcp/ida_mcp/_sigmaker.py](src/ida_pro_mcp/ida_mcp/_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/api_sigmaker.py](src/ida_pro_mcp/ida_mcp/api_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/profile.py](src/ida_pro_mcp/ida_mcp/profile.py)
- [src/ida_pro_mcp/ida_mcp/tests/__init__.py](src/ida_pro_mcp/ida_mcp/tests/__init__.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py](src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_profile.py](src/ida_pro_mcp/ida_mcp/tests/test_profile.py)

</details>



This document details the repository layout, module organization, directory roles (including `profiles/`, `skills/`, and test infrastructure), and the internal boundaries of the `ida-pro-mcp` codebase. The codebase implements a dual-process architecture where an MCP proxy server (`server.py`) or headless supervisor (`idalib_supervisor.py`) interfaces with IDA Pro via an HTTP/JSON-RPC transport layer.

## Repository Layout

The project follows a standard modern Python package structure under `src/`:

```
ida-pro-mcp/
├── pyproject.toml           # Package metadata, dependencies, and build hooks [pyproject.toml:1-60]()
├── README.md                # High-level user guide and instructions
├── profiles/                # Tool selection profiles (triage, readonly) [profiles/triage.txt:1-20]()
├── skills/
│   └── idapython/           # Reference documentation and module routers for IDAPython [skills/idapython/SKILL.md:1-154]()
├── tests/                   # Integration and fixture binaries (ELF/PE)
└── src/
    └── ida_pro_mcp/         # Main package root
        ├── __init__.py      # Package marker
        ├── server.py        # MCP proxy server and client installation system [pyproject.toml:43]()
        ├── idalib_server.py # Headless idalib worker server [pyproject.toml:44]()
        ├── idalib_supervisor.py # Multi-session headless supervisor daemon
        ├── test.py          # Headless test runner entry point [pyproject.toml:45]()
        ├── ida_mcp.py       # IDA Pro GUI plugin loader script
        └── ida_mcp/         # IDA-side plugin and API implementation package
            ├── __init__.py
            ├── http.py      # HTTP/SSE server implementation
            ├── rpc.py       # RPC decorator (@tool, @unsafe) and registry
            ├── sync.py      # Thread-safety synchronization decorator (@idasync)
            ├── profile.py   # Profile parsing and registry filtering [src/ida_pro_mcp/ida_mcp/profile.py:1-53]()
            ├── utils.py     # Batch normalization, pagination, and TypedDict contracts
            ├── api_core.py      # Core IDB metadata, functions, listings, strings
            ├── api_analysis.py  # Decompilation, disassembly, cross-references, pattern search
            ├── api_memory.py    # Memory reads, integers, strings, and patching
            ├── api_types.py     # Structures, type inference, and type application
            ├── api_modify.py    # Comments, renaming, and assembly patching
            ├── api_stack.py     # Stack frame layout and local variables
            ├── api_sigmaker.py  # Unique signature generation and scanning tools [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:1-166]()
            ├── _sigmaker.py     # Vendored core signature engine (upstream v1.8.0) [src/ida_pro_mcp/ida_mcp/_sigmaker.py:1-194]()
            ├── api_debug.py     # Debugger control (@unsafe)
            ├── api_python.py    # Arbitrary Python evaluation (@unsafe)
            ├── api_resources.py # URI-based resource providers (`ida://`)
            ├── trace.py         # IDB netnode call-trace logging and diagnostics
            ├── zeromcp/         # Vendored lightweight MCP protocol implementation
            │   ├── __init__.py
            │   └── mcp.py       # JSON-RPC transport and schema handlers
            └── tests/           # In-IDA API functional test suite [src/ida_pro_mcp/ida_mcp/tests/__init__.py:1-21]()
                ├── framework.py # Test decorator (@test) and assertion helpers
                ├── test_api_core.py
                ├── test_api_analysis.py
                ├── test_api_sigmaker.py [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py:1-61]()
                └── test_profile.py [src/ida_pro_mcp/ida_mcp/tests/test_profile.py:1-161]()
```

Sources: [pyproject.toml:1-60](), [src/ida_pro_mcp/ida_mcp/profile.py:1-53](), [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:1-166](), [src/ida_pro_mcp/ida_mcp/_sigmaker.py:1-194](), [src/ida_pro_mcp/ida_mcp/tests/__init__.py:1-21](), [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py:1-61](), [src/ida_pro_mcp/ida_mcp/tests/test_profile.py:1-161](), [profiles/triage.txt:1-20](), [profiles/readonly.txt:1-52](), [skills/idapython/SKILL.md:1-154]()

---

## Core Module Roles and Organization

The package separates server-side protocol forwarding from IDA-side execution modules. 

### Proxy and Headless Servers
- `src/ida_pro_mcp/server.py`: Acts as the standard MCP proxy server [CLAUDE.md:10](). It handles stdio communication with MCP clients, manages auto-installation across 30+ client configurations, and forwards tool calls over HTTP JSON-RPC.
- `src/ida_pro_mcp/idalib_server.py`: Serves as the headless worker node when running under `idalib` [CLAUDE.md:11]().
- `src/ida_pro_mcp/idalib_supervisor.py`: Orchestrates multi-session headless workers, managing database lifecycles, health checks, and idle TTL cleanup.

### IDA Plugin and API Modules (`src/ida_pro_mcp/ida_mcp/`)
- `ida_mcp.py`: The entrypoint deployed into IDA Pro's `plugins/` directory. It coordinates hot-reloading by clearing `sys.modules` and initializing `ida_mcp/__init__.py`.
- `rpc.py`: Implements the `@tool` decorator registry (`MCP_SERVER`) mapping Python functions to MCP tool schemas [src/ida_pro_mcp/ida_mcp/tests/test_profile.py:8-18]().
- `sync.py`: Implements `@idasync` to guarantee that all IDA SDK calls execute on the main thread via `execute_sync()` [CLAUDE.md:28-39]().
- `api_*.py`: Modularized feature implementation files (`api_core.py`, `api_analysis.py`, `api_memory.py`, `api_types.py`, `api_modify.py`, `api_stack.py`, `api_sigmaker.py`, `api_debug.py`, `api_python.py`, `api_resources.py`) [CLAUDE.md:14-24]().

### Signature Engine Integration
- `api_sigmaker.py`: Exposes MCP tools like `make_signature` and `make_signature_for_function` using the vendored engine [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:114-190]().
- `_sigmaker.py`: A self-contained, stripped-down copy of `ida-sigmaker` (upstream v1.8.0) with interactive GUI forms removed [src/ida_pro_mcp/ida_mcp/_sigmaker.py:1-34](). It includes optimized wildcard policies and short-circuiting uniqueness checks [src/ida_pro_mcp/ida_mcp/_sigmaker.py:13-21]().

**Title**: "ComponentToCodeMapping"
```mermaid
graph TB
    subgraph "ProxyLayer [src/ida_pro_mcp/]"
        server["server.py"]
        supervisor["idalib_supervisor.py"]
        worker["idalib_server.py"]
    end
    
    subgraph "IDAPlugin [src/ida_pro_mcp/ida_mcp/]"
        loader["ida_mcp.py"]
        rpc["rpc.py"]
        sync["sync.py"]
        sig["api_sigmaker.py"]
        core["api_core.py"]
    end
    
    server -->|"HTTP POST"| loader
    supervisor -->|"Spawns"| worker
    worker --> rpc
    loader --> rpc
    rpc --> sync
    sync -->|"@idasync"| core
    sync -->|"@idasync"| sig
```
Sources: [CLAUDE.md:10-24](), [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:114-190](), [src/ida_pro_mcp/ida_mcp/_sigmaker.py:1-34]()

---

## Profiles (`profiles/`)

Profiles whitelist specific MCP tools by name to limit exposure or resource usage when interacting with smaller LLMs or read-only pipelines [src/ida_pro_mcp/ida_mcp/profile.py:1-5]().
- `profiles/readonly.txt`: Whitelists analysis, metadata reading, types, memory reads, and stack queries while omitting mutations, patching, debugging, and execution tools [profiles/readonly.txt:1-52]().
- `profiles/triage.txt`: A minimal subset for rapid first-pass binary exploration (`list_funcs`, `decompile`, `xrefs_to`, `get_string`) [profiles/triage.txt:1-20]().
- `src/ida_pro_mcp/ida_mcp/profile.py`: Implements file parsing (`parse_profile()`, `load_profile()`), deterministic serialization (`dump_profile()`), and live registry filtering (`apply_profile()`) [src/ida_pro_mcp/ida_mcp/profile.py:11-53]().

**Title**: "ProfileFilteringFlow"
```mermaid
graph LR
    file["profiles/readonly.txt"] -->|"load_profile()"| parser["parse_profile()"]
    parser -->|"Whitelist Set"| filter["apply_profile()"]
    registry["MCP_SERVER.tools"] --> filter
    filter -->|"Active Tool Registry"| server["McpServer"]
```
Sources: [src/ida_pro_mcp/ida_mcp/profile.py:11-53](), [profiles/readonly.txt:1-52](), [profiles/triage.txt:1-20]()

---

## Skills and Reference Documentation (`skills/`)

The repository includes structured reference materials designed to guide both human developers and LLM agents interacting with IDAPython APIs.
- `skills/idapython/SKILL.md`: Serves as the primary reference for modern `ida_*` modules (avoiding legacy `idc`), covering module routers (`ida_bytes`, `ida_funcs`, `ida_hexrays`, `ida_typeinf`, `ida_xref`), code patterns, and critical thread-safety rules [skills/idapython/SKILL.md:1-154]().

Sources: [skills/idapython/SKILL.md:1-154]()

---

## Testing Infrastructure (`tests/` and `src/ida_pro_mcp/ida_mcp/tests/`)

The testing framework verifies API correctness headlessly using dedicated fixture binaries.
- `src/ida_pro_mcp/test.py`: Headless test runner entry point executing suites against target IDBs [pyproject.toml:45]().
- `src/ida_pro_mcp/ida_mcp/tests/framework.py`: Provides the `@test` decorator, test skip controls, and semantic assertions (`assert_is_list`, `assert_ok`) [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py:12-31]().
- `tests/crackme03.elf` & `tests/typed_fixture.elf`: Primary regression test fixtures for general analysis and typed globals/structures [CLAUDE.md:117-119]().

Sources: [pyproject.toml:42-46](), [CLAUDE.md:110-120](), [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py:12-31]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [pyproject.toml](pyproject.toml)
- [src/ida_pro_mcp/__init__.py](src/ida_pro_mcp/__init__.py)
- [src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py](src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py)
- [uv.lock](uv.lock)

</details>



This document details the dependency management approach in `ida-pro-mcp`, which follows a minimalist philosophy to ensure compatibility with IDA Pro's internal Python environment. The project minimizes runtime dependencies to reduce conflicts with other IDA plugins and uses `uv` for robust dependency resolution and locking.

## Dependency Management System

The `ida-pro-mcp` project uses `uv` as its package manager and dependency resolver. The dependency information is tracked in two primary files:

- `pyproject.toml` [pyproject.toml:1-47]() — Defines high-level dependency requirements, project metadata, and entry points (`ida_pro_mcp.server:main`, `ida_pro_mcp.idalib_supervisor:main`, etc.).
- `uv.lock` [uv.lock:1-67]() — Contains the complete resolved dependency tree with exact versions and SHA256 hashes for reproducible builds.

The project requires **Python 3.11 or higher** [pyproject.toml:6](), [uv.lock:3](), matching the Python version bundled with modern IDA Pro releases (8.3+).

Sources: [pyproject.toml:1-47](), [uv.lock:1-67]()

## Core Runtime Dependencies

The project maintains a minimal footprint with only two direct runtime dependencies to avoid dependency conflicts within the IDA Pro process.

Title: "Runtime Dependency Graph bridging natural names to code packages"
```mermaid
graph TB
    subgraph "Project Config [pyproject.toml:21-24]"
        IdaProMCP["ida_pro_mcp package"]
    end
    
    subgraph "Runtime Dependencies [pyproject.toml:22-23]"
        IdaProPkg["idapro >= 0.0.9"]
        TomliWPkg["tomli-w >= 1.0.0"]
    end
    
    subgraph "Internal Vendors [src/ida_pro_mcp/ida_mcp/zeromcp]"
        ZeroMCP["zeromcp library"]
    end
    
    IdaProMCP --> IdaProPkg
    IdaProMCP --> TomliWPkg
    IdaProMCP -. "vendored transport" .-> ZeroMCP
```

### idapro Package
The `idapro` package (required version `>=0.0.9`) provides type stubs for the IDA Pro SDK [pyproject.toml:22]().
- **Role**: Enables IDE autocomplete, static analysis, and type checking for `idaapi` and `ida_*` modules without requiring a live IDA installation.
- **Implementation**: During runtime inside IDA, the plugin uses the actual SDK modules provided by IDA; these stubs are primarily for development environment support and CI static checks via `pyright` [pyproject.toml:48-50]().

### tomli-w Package
The `tomli-w` package (required version `>=1.0.0`) is a pure-Python TOML writer [pyproject.toml:23]().
- **Role**: Used by the installation logic in `server.py` to modify or generate MCP client configuration files (like `claude_desktop_config.json` or TOML-based client configs).
- **Key Function**: Facilitates the `--install` CLI command by programmatically adding the server entry to the user's configuration.

Sources: [pyproject.toml:21-24](), [pyproject.toml:48-50]()

## Vendored Dependencies

### zeromcp Library
Instead of relying on an external package for the Model Context Protocol (MCP) transport and server mapping, `ida-pro-mcp` vendors the `zeromcp` library internally within the `src/ida_pro_mcp/ida_mcp/zeromcp/` directory.

Title: "ZeroMCP Integration Flow bridging server modules to rpc dispatch"
```mermaid
graph LR
    subgraph "Vendored Package [src/ida_pro_mcp/ida_mcp/zeromcp]"
        MCPModule["mcp.py"]
        ServerModule["server.py"]
        TransportModule["transport.py"]
    end
    
    subgraph "Core Server Code [src/ida_pro_mcp/ida_mcp]"
        RPCModule["rpc.py"]
        PluginModule["ida_mcp.py"]
    end
    
    MCPModule --> RPCModule
    ServerModule --> PluginModule
    TransportModule --> PluginModule
```

**Rationale for Vendoring**:
1. **Zero-Config Installation**: Users do not need to install additional packages into IDA's Python environment, which is often restricted or difficult to manage.
2. **Stability**: Protects the project from breaking changes in upstream MCP libraries.
3. **Customization**: Allows the project to exclude zeromcp files from linting rules via `tool.ruff` [pyproject.toml:51-52]() and test coverage metrics via `tool.coverage.run` [pyproject.toml:54-60]().

Sources: [pyproject.toml:51-60]()

## Development and Build Dependencies

### Development Groups
The project defines a `dev` dependency group for testing and quality assurance [pyproject.toml:26-32]().

| Dependency | Version | Purpose |
|------------|---------|---------|
| `coverage` | >=7.13.4 | Measures test coverage across fixtures [pyproject.toml:28](), configured via `tool.coverage.run` [pyproject.toml:54-60](). |
| `jsonschema`| >=4.0 | Validates MCP protocol messages and output schemas in test modes [pyproject.toml:29](), [src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py:18](). |
| `mcp`      | >=1.0 | Official MCP Python SDK for testing and reference [pyproject.toml:30](), used by `_McpMode` in `src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py:86`(). |
| `pytest`   | >=9.0.3 | Primary test runner [pyproject.toml:31](). |

### Build System
The project uses `setuptools` as the build backend [pyproject.toml:38-40](). Entry points are defined under `[project.scripts]` [pyproject.toml:42-47]():
- `ida-pro-mcp = "ida_pro_mcp.server:main"` [pyproject.toml:43]()
- `idalib-mcp = "ida_pro_mcp.idalib_supervisor:main"` [pyproject.toml:44]()
- `ida-mcp-test = "ida_pro_mcp.test:main"` [pyproject.toml:45]()
- `ida-mcp-trace-dump = "ida_pro_mcp.trace_dump:main"` [pyproject.toml:46]()

Sources: [pyproject.toml:26-47](), [src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py:18-92]()

## Dependency Lock and Integrity

The `uv.lock` file ensures that every developer and CI runner uses the exact same versions of every dependency. It includes detailed metadata for each package:

- **Source**: Points to the PyPI registry [uv.lock:8]().
- **Integrity**: Contains SHA256 hashes for both source distributions (`sdist`) and platform-specific wheels [uv.lock:9-12]().
- **Platform Coverage**: Includes wheels for `macosx` [uv.lock:54-55](), `manylinux` [uv.lock:56-60](), `musllinux` [uv.lock:61-63](), and `win32/amd64/arm64` [uv.lock:64-66]().

Sources: [uv.lock:1-67]()

## Testing Infrastructure Dependencies

The testing framework leverages the official `mcp` SDK to validate protocol conformance against the vendored `zeromcp` implementation.

Title: "Testing Infrastructure Architecture bridging test harness to client session"
```mermaid
graph TB
    subgraph "Test Harness Module [src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py]"
        McpModeCls["_McpMode"]
        AsyncHarness["_AsyncHarness"]
    end
    
    subgraph "Official MCP SDK"
        ClientSessionCls["mcp.ClientSession"]
        StreamableHttpClient["mcp.client.streamable_http.streamablehttp_client"]
    end
    
    subgraph "Validation Engine"
        JsonSchemaValidator["jsonschema.Draft202012Validator"]
    end
    
    McpModeCls --> AsyncHarness
    McpModeCls --> ClientSessionCls
    McpModeCls --> StreamableHttpClient
    McpModeCls --> JsonSchemaValidator
```

- **MCP Mode**: The `_McpMode` class in `src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py` uses the official `mcp.ClientSession` [src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py:91-92]() and `mcp.client.streamable_http` [src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py:89]() to perform end-to-end validation of the server.
- **Validation**: It uses `jsonschema.Draft202012Validator` to ensure that tool outputs match the structured schemas advertised by the server [src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py:152-154]().

Sources: [src/ida_pro_mcp/ida_mcp/tests/mcp_mode.py:85-154]()

---

# Page: Decorator Pattern and Type System

# Decorator Pattern and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/idalib-tests.yml](.github/workflows/idalib-tests.yml)
- [.gitignore](.gitignore)
- [src/ida_pro_mcp/ida_mcp/compat.py](src/ida_pro_mcp/ida_mcp/compat.py)
- [src/ida_pro_mcp/ida_mcp/sync.py](src/ida_pro_mcp/ida_mcp/sync.py)
- [src/ida_pro_mcp/ida_mcp/utils.py](src/ida_pro_mcp/ida_mcp/utils.py)

</details>



This page documents the decorator-based architecture and `TypedDict` type system that form the foundation of `ida-pro-mcp`'s API. The decorator chain (`@tool` → `@idasync`/`@tool_timeout` → `@unsafe`) provides function registration, thread safety, execution limits, and security controls, while `TypedDict` definitions in `src/ida_pro_mcp/ida_mcp/utils.py` create strongly-typed contracts between MCP clients and IDA Pro.

## Decorator Chain Architecture

The `ida-pro-mcp` API uses a multi-layer decorator chain that wraps every exposed function. Each decorator layer serves a distinct purpose in the request processing pipeline, from registration to thread-safe execution on the IDA main thread.

### Logic Flow Diagram

The following diagram bridges the Natural Language concepts of "Tool Registration" and "Thread Safety" to the specific code entities in `rpc.py` and `sync.py`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        Client["MCP Client Request"]
        Registry["Tool Registry"]
        Safety["Thread Safety & Timeout"]
        Security["Security Policy"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (src/ida_pro_mcp/ida_mcp/)"]
        ToolDec["@tool<br/>(rpc.py)"]
        SyncDec["@idasync<br/>(sync.py)"]
        TimeoutDec["@tool_timeout<br/>(sync.py)"]
        UnsafeDec["@unsafe<br/>(rpc.py)"]
        
        McpServer["McpServer.tool()<br/>(rpc.py)"]
        SyncWrapper["sync_wrapper()<br/>(sync.py)"]
        ExecSync["idaapi.execute_sync()<br/>(IDA SDK)"]
    end

    Client --> ToolDec
    ToolDec -->|Registers with| McpServer
    McpServer --> SyncDec
    SyncDec --> TimeoutDec
    TimeoutDec -->|Configures| SyncWrapper
    SyncWrapper -->|Marshals to| ExecSync
    UnsafeDec -->|Marks in| UnsafeSet["MCP_UNSAFE set<br/>(rpc.py)"]
```
**Sources:** [src/ida_pro_mcp/ida_mcp/rpc.py:146-157](), [src/ida_pro_mcp/ida_mcp/sync.py:162-230]()

### Decorator Application Order

Decorators are applied bottom-to-top in Python. For the attributes (like timeouts) to be correctly captured by the synchronization wrapper, the order is critical.

1.  **`@tool`**: Top layer. Registers the function in the server registry [src/ida_pro_mcp/ida_mcp/rpc.py:146-147]().
2.  **`@idasync`**: Middle layer. Handles the `idaapi.execute_sync` call and manages the result queue [src/ida_pro_mcp/ida_mcp/sync.py:96-161]().
3.  **`@tool_timeout(seconds)`**: Inner layer. Sets the timeout configuration attribute on the function object [src/ida_pro_mcp/ida_mcp/sync.py:253-270]().
4.  **`@unsafe`**: Optional layer. Marks the function name as unsafe for security filtering [src/ida_pro_mcp/ida_mcp/rpc.py:154-156]().

**Example Pattern:**
```python
@tool
@idasync
@tool_timeout(90.0)  # Overrides default 60s
def complex_analysis_op(addr: str):
    pass
```
**Sources:** [src/ida_pro_mcp/ida_mcp/sync.py:96-184](), [src/ida_pro_mcp/ida_mcp/rpc.py:146-156]()

## Thread Synchronization and Timeouts

IDA Pro's SDK is single-threaded. The `sync.py` module provides the machinery to marshal calls from the MCP server threads (which handle incoming JSON-RPC) to the IDA main thread.

### Implementation Detail: `sync_wrapper`

The synchronization engine uses `_sync_wrapper` and `sync_wrapper` in `src/ida_pro_mcp/ida_mcp/sync.py` to handle thread dispatching safely [src/ida_pro_mcp/ida_mcp/sync.py:96-184](). It performs the following operations:
1. **Re-entry Guard**: Uses `call_stack` (`queue.LifoQueue`) to detect and prevent recursive calls to `@idasync` functions on the same thread [src/ida_pro_mcp/ida_mcp/sync.py:76-131]().
2. **Batch Mode Control**: Enables IDA batch mode (`idc.batch(1)`) during execution and restores the previous batch state afterwards [src/ida_pro_mcp/ida_mcp/sync.py:134-147]().
3. **Main Thread Marshaling**: Wraps execution inside `idaapi.execute_sync(runned, idaapi.MFF_WRITE)` [src/ida_pro_mcp/ida_mcp/sync.py:157]().
4. **Deadline Tracking**: Exposes thread-local deadline states via `get_tool_deadline()` to allow long-running operations to self-monitor [src/ida_pro_mcp/ida_mcp/sync.py:56-63]().

**Sources:** [src/ida_pro_mcp/ida_mcp/sync.py:56-161]()

## TypedDict Type System

The system uses `typing.TypedDict` and `typing.Annotated` in `src/ida_pro_mcp/ida_mcp/utils.py` to define strict API contracts. These definitions serve as documentation for LLMs and validation layers.

### Contract Mapping Diagram

This diagram shows how `TypedDict` structures in `utils.py` bridge the gap between "Natural Language Queries" and "IDA Data Structures".

```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserQuery["'List functions starting with sub_'"]
        PatchReq["'Patch 0x401000 with NOPs'"]
    end

    subgraph "TypeSystem" ["Type System (src/ida_pro_mcp/ida_mcp/utils.py)"]
        ListQuery["ListQuery<br/>{filter: str, offset: int, count: int}"]
        MemoryPatch["MemoryPatch<br/>{addr: str, data: str}"]
        FunctionQuery["FunctionQuery<br/>{filter: str, min_size: int}"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        ApiCore["api_core.py"]
        ApiModify["api_modify.py"]
        IdaFuncs["ida_funcs.get_func()"]
    end

    UserQuery --> ListQuery
    PatchReq --> MemoryPatch
    
    ListQuery --> ApiCore
    MemoryPatch --> ApiModify
    
    ApiCore -->|Returns| FunctionQuery
    FunctionQuery -.->|Maps to| IdaFuncs
```
**Sources:** [src/ida_pro_mcp/ida_mcp/utils.py:50-203]()

### Key Data Structures

| Class Name | Purpose | File Pointer |
| :--- | :--- | :--- |
| `MemoryRead` | Request structure for reading raw bytes. | [src/ida_pro_mcp/ida_mcp/utils.py:50-55]() |
| `RenameBatch` | Batch structure for renaming multiple entity types. | [src/ida_pro_mcp/ida_mcp/utils.py:137-158]() |
| `XrefQuery` | Standardized query for cross-references. | [src/ida_pro_mcp/ida_mcp/utils.py:167-179]() |
| `FunctionQuery` | Paginated query for searching functions. | [src/ida_pro_mcp/ida_mcp/utils.py:189-201]() |

**Sources:** [src/ida_pro_mcp/ida_mcp/utils.py:50-211]()

## Compatibility Layer (`compat.py`)

The `src/ida_pro_mcp/ida_mcp/compat.py` module abstracts version-specific changes in the IDA Pro SDK, ensuring the API behaves consistently across versions 8.4 through 9.3. It includes kernel version parsing [src/ida_pro_mcp/ida_mcp/compat.py:30-36]() and a strict API verification check that rejects broken initial releases of IDA 9.0 lacking required Python bindings [src/ida_pro_mcp/ida_mcp/compat.py:39-76]().

### Abstracted APIs

| Function | IDA 9.0+ Behavior | Legacy Behavior |
| :--- | :--- | :--- |
| `get_entry_qty()` | Uses `ida_entry.get_entry_qty()` [src/ida_pro_mcp/ida_mcp/compat.py:116-140]() | Uses `ida_nalt.get_entry_qty()` [src/ida_pro_mcp/ida_mcp/compat.py:121]() |
| `inf_get_min_ea()` | Uses `ida_ida.inf_get_min_ea()` [src/ida_pro_mcp/ida_mcp/compat.py:180-181]() | Uses `idaapi.get_inf_structure().min_ea` [src/ida_pro_mcp/ida_mcp/compat.py:182]() |
| `get_ordinal_limit()` | Uses `ida_typeinf.get_ordinal_limit()` [src/ida_pro_mcp/ida_mcp/compat.py:160-166]() | Uses `ida_typeinf.get_ordinal_qty()` [src/ida_pro_mcp/ida_mcp/compat.py:167-171]() |

**Sources:** [src/ida_pro_mcp/ida_mcp/compat.py:30-214]()

## Security and Extensions

The system uses specific decorators to control tool visibility and security:
1. **`@unsafe`**: Marks a function name in the `MCP_UNSAFE` set [src/ida_pro_mcp/ida_mcp/rpc.py:154-156](). Used for sensitive operations like arbitrary code execution or debugger controls.
2. **`@ext(group)`**: Groups tools into extensions for modular loading [src/ida_pro_mcp/ida_mcp/rpc.py:159-172]().
3. **`@resource(uri)`**: Registers read-only URI resources distinct from MCP tools [src/ida_pro_mcp/ida_mcp/rpc.py:150-151]().

**Sources:** [src/ida_pro_mcp/ida_mcp/rpc.py:142-172]()

---

# Page: Adding New Functionality

# Adding New Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/api_composite.py](src/ida_pro_mcp/ida_mcp/api_composite.py)
- [src/ida_pro_mcp/ida_mcp/api_resources.py](src/ida_pro_mcp/ida_mcp/api_resources.py)
- [src/ida_pro_mcp/ida_mcp/api_survey.py](src/ida_pro_mcp/ida_mcp/api_survey.py)
- [src/ida_pro_mcp/ida_mcp/rpc.py](src/ida_pro_mcp/ida_mcp/rpc.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_typed_fixture.py](src/ida_pro_mcp/ida_mcp/tests/test_typed_fixture.py)

</details>



This page provides a comprehensive technical guide for extending `ida-pro-mcp` by adding new API tools and resources. It emphasizes modern architectural patterns found in `src/ida_pro_mcp/ida_mcp/api_survey.py` and `src/ida_pro_mcp/ida_mcp/api_composite.py`, covering module organization, decorator patterns, strict typing via `TypedDict`, batch normalization, output truncation safety, and test-driven development.

Sources: [src/ida_pro_mcp/ida_mcp/api_survey.py:1-15](), [src/ida_pro_mcp/ida_mcp/api_composite.py:1-24]()

---

## 1. Module Organization and Architectural Patterns

Functionality within `ida-pro-mcp` is split across dedicated functional modules in `src/ida_pro_mcp/ida_mcp/api_*.py`. When introducing a new feature, you must choose whether it belongs as an MCP **Tool** (state-modifying or computationally expensive action) or an MCP **Resource** (read-only browsable state).

### Architectural Overview: Natural Language to Code Entities

The following diagram bridges the high-level intent of adding new capabilities to the exact code modules and functions that implement them.

```mermaid
flowchart TD
    Intent["Natural Language Intent:\nAdd Binary Analysis Tool"] --> ChooseMod["Choose Module:\napi_composite.py\nor api_survey.py"]
    ChooseMod --> ImplInt["Implement Internal Worker:\n_analyze_function_internal()\n_build_interesting_strings()"]
    ImplInt --> Decorate["Apply Decorators:\n@tool\n@idasync\n@tool_timeout"]
    Decorate --> Registry["RPC Registry:\nrpc.py:MCP_SERVER"]
    Registry --> Client["Exposed to MCP Client"]

    ResourceIntent["Natural Language Intent:\nExpose Read-Only IDB State"] --> ResMod["Choose Module:\napi_resources.py"]
    ResMod --> ResDecorate["Apply Decorators:\n@resource('ida://...')\n@idasync"]
    ResDecorate --> ResRegistry["RPC Registry:\nrpc.py:MCP_SERVER"]
    ResRegistry --> ResClient["Browsable via MCP URI"]
```

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:193-198](), [src/ida_pro_mcp/ida_mcp/api_composite.py:8-11](), [src/ida_pro_mcp/ida_mcp/api_survey.py:10-14](), [src/ida_pro_mcp/ida_mcp/api_resources.py:16-17]()

### Key API Modules

| Module Path | Primary Responsibility | Key Decorators Used |
| :--- | :--- | :--- |
| `src/ida_pro_mcp/ida_mcp/api_core.py` | Basic IDB metadata, function lookups, strings cache | `@tool`, `@idasync` |
| `src/ida_pro_mcp/ida_mcp/api_analysis.py` | Decompilation, disassembly, cross-references | `@tool`, `@idasync`, `@tool_timeout` |
| `src/ida_pro_mcp/ida_mcp/api_composite.py` | Aggregated multi-source analysis (compact summaries) | `@tool`, `@idasync`, `@tool_timeout` |
| `src/ida_pro_mcp/ida_mcp/api_survey.py` | Complete binary triage in a single call | `@tool`, `@idasync`, `@tool_timeout` |
| `src/ida_pro_mcp/ida_mcp/api_resources.py` | Read-only state URIs (metadata, segments, types) | `@resource`, `@idasync` |
| `src/ida_pro_mcp/ida_mcp/api_modify.py` | Database mutations (renaming, comments, patching) | `@tool`, `@idasync` |

Sources: [src/ida_pro_mcp/ida_mcp/api_composite.py:1-24](), [src/ida_pro_mcp/ida_mcp/api_survey.py:1-15](), [src/ida_pro_mcp/ida_mcp/api_resources.py:1-28]()

---

## 2. Decorator Stack and Thread Synchronization

Because IDA Pro's underlying API (`idc`, `idaapi`, `idautils`) is strictly single-threaded and unsafe to call from background worker threads, every tool and resource interacting with IDA databases must follow a strict decorator ordering.

### Decorator Stack Architecture

```mermaid
flowchart TD
    ClientReq["Incoming JSON-RPC Request"] --> ToolDec["@tool / @resource\n[src/ida_pro_mcp/ida_mcp/rpc.py:193-198]"]
    ToolDec --> AsyncDec["@idasync\n[src/ida_pro_mcp/ida_mcp/sync.py:33-36]"]
    AsyncDec --> TimeoutDec["@tool_timeout(seconds)\n[src/ida_pro_mcp/ida_mcp/sync.py:9-11]"]
    TimeoutDec --> UnsafeDec["@unsafe (Optional)\n[src/ida_pro_mcp/ida_mcp/rpc.py:201-203]"]
    UnsafeDec --> Exec["Main-Thread Pump Execution\n[idaapi.execute_sync()]"]
```

### Decorator Reference

- **`@tool`**: Registers the Python function into `MCP_SERVER`, generating JSON-RPC tool schemas automatically from type annotations and docstrings [src/ida_pro_mcp/ida_mcp/rpc.py:193-194]().
- **`@resource(uri)`**: Registers a read-only URI resource handler [src/ida_pro_mcp/ida_mcp/rpc.py:197-198]().
- **`@idasync`**: Intercepts execution and dispatches the call onto IDA's main-thread event loop using `idaapi.execute_sync`, preventing race conditions and crashes [src/ida_pro_mcp/ida_mcp/sync.py:33-36]().
- **`@tool_timeout(seconds)`**: Wraps execution in a watchdog timer to abort runaway or hanging analysis tasks (default 60s) [src/ida_pro_mcp/ida_mcp/sync.py:9-11]().
- **`@unsafe`**: Flags a tool as destructive or exposing privileged debugger/eval capabilities, requiring the operator to pass `--unsafe` at startup [src/ida_pro_mcp/ida_mcp/rpc.py:201-203]().
- **`@ext(group)`**: Groups specialized tools (such as debugger operations under `dbg`) so they remain hidden unless enabled via query parameters [src/ida_pro_mcp/ida_mcp/rpc.py:206-220]().

Sources: [src/ida_pro_mcp/ida_mcp/rpc.py:193-220](), [src/ida_pro_mcp/ida_mcp/sync.py:1-40]()

---

## 3. Step-by-Step Implementation Guide

To illustrate how to build new functionality, we examine modern reference patterns found in `api_survey.py` and `api_composite.py`.

### Step 1: Define TypedDict API Contracts
Always define strict return types using `TypedDict` (`total=False` where fields are optional or subject to error returns). This guarantees reliable schema serialization for LLM consumers.

```python
class AnalyzeFunctionResult(TypedDict, total=False):
    addr: str
    name: str
    prototype: str | None
    size: int
    decompiled: str | None
    decompile_error: str | None
    error: str | None
```
Sources: [src/ida_pro_mcp/ida_mcp/api_composite.py:40-57]()

### Step 2: Write Internal Helpers
Keep the `@tool`-decorated entrypoint clean by decoupling the core logic into an internal helper function (e.g., `_analyze_function_internal`) that executes within the `@idasync` context without dealing with raw protocol serialization [src/ida_pro_mcp/ida_mcp/api_composite.py:212-244]().

```python
def _resolve_addr(addr: str) -> int:
    """Resolve address or name to ea. Raises IDAError on failure."""
    import idaapi
    try:
        return parse_address(addr)
    except IDAError:
        ea = idaapi.get_name_ea(idaapi.BADADDR, addr)
        if ea == idaapi.BADADDR:
            raise IDAError(f"Address/name not found: {addr!r}")
        return ea
```
Sources: [src/ida_pro_mcp/ida_mcp/api_composite.py:134-145]()

### Step 3: Implement Performance Caps and Truncation
For tasks that process large amounts of data (such as searching strings or analyzing callgraphs across thousands of functions), implement defensive performance caps and pagination, similar to `api_survey.py`:

```python
# Max strings to process in triage/survey tasks
_MAX_STRING_ITER = 5_000
_MAX_XREFS_PER_STRING = 200
```
Sources: [src/ida_pro_mcp/ida_mcp/api_survey.py:101-105]()

Furthermore, responses exceeding `OUTPUT_LIMIT_MAX_CHARS` (50,000 characters) are automatically intercepted by `rpc.py` to cache the payload, return a truncated preview, and provide a curl download link (`/output/<id>.json`) [src/ida_pro_mcp/ida_mcp/rpc.py:20-24, 138-169]().

### Step 4: Decorate and Expose the Tool
Expose the function using the standard decorator chain, utilizing `Annotated` for descriptive parameter documentation:

```python
@tool
@idasync
@tool_timeout(30.0)
def analyze_function(
    addr: Annotated[str, "Function address or name"],
    include_asm: Annotated[bool, "Include disassembly output"] = False,
) -> AnalyzeFunctionResult:
    """Perform compact multi-source analysis of a function in one call."""
    ea = _resolve_addr(addr)
    return _analyze_function_internal(ea, include_asm=include_asm)
```
Sources: [src/ida_pro_mcp/ida_mcp/api_composite.py:8-11, 246-261]()

---

## 4. Testing New Functionality

Every new tool or resource must be accompanied by integration tests using the custom test framework located under `src/ida_pro_mcp/ida_mcp/tests/`.

### Writing Binary-Specific Tests

Tests make use of pre-packaged test binaries like `typed_fixture.elf` to ensure deterministic execution results.

```python
from ..framework import test, assert_is_list, assert_ok
from ..api_composite import analyze_function

@test(binary="typed_fixture.elf")
def test_analyze_function_composite():
    """analyze_function successfully aggregates metadata, strings, and decompilation."""
    result = analyze_function(addr="0x1013ef0")
    assert "error" not in result
    assert result["name"] == "main"
    assert isinstance(result.get("decompiled"), str)
```
Sources: [src/ida_pro_mcp/ida_mcp/tests/test_typed_fixture.py:1-56]()

### Running Tests
Execute the test suite locally against the headless runner:
```bash
uv run ida-mcp-test
```
Sources: [CLAUDE.md:93-102]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/logo.png](.github/logo.png)
- [.python-version](.python-version)
- [ida-plugin.json](ida-plugin.json)
- [pyproject.toml](pyproject.toml)
- [uv-package.sh](uv-package.sh)

</details>



This document covers the build system, packaging workflow, plugin metadata descriptors, and release procedures for the `ida-pro-mcp` project. It explains how the system transforms source code into distributable packages using `uv`, `setuptools`, and IDA Pro plugin manifests.

## Build System Overview

The project utilizes `uv` as its primary package manager and `setuptools` as the build backend specified in `pyproject.toml` [pyproject.toml:38-40](). The build pipeline manages dependency resolution, script entry point definitions, and the creation of standard distribution artifacts (`.whl` and `.tar.gz`). The codebase targets Python 3.11 and above [pyproject.toml:6](), [.python-version:1]().

### Build Pipeline Architecture

The following diagram illustrates the data flow from source configuration and packaging scripts to the final distribution artifacts.

**Figure 1: Build and Packaging Data Flow**
```mermaid
graph TD
    subgraph "Input_Space"
        PYPROJ["pyproject.toml"]
        SRC["src/ida_pro_mcp/"]
        PLUGIN_JSON["ida-plugin.json"]
    end

    subgraph "Process_Space_uv-package.sh"
        GEN_DOCS["uv_run_ida-pro-mcp_--generate-docs"]
        RM_DIST["rm_-rf_dist"]
        UV_BUILD["uv_build"]
        UV_PUBLISH["uv_publish"]
    end

    subgraph "Output_Space"
        WHEEL["dist/*.whl"]
        SDIST["dist/*.tar.gz"]
        PYPI["PyPI_Package_Registry"]
    end

    PYPROJ --> UV_BUILD
    SRC --> GEN_DOCS
    GEN_DOCS --> RM_DIST
    RM_DIST --> UV_BUILD
    UV_BUILD --> WHEEL
    UV_BUILD --> SDIST
    WHEEL --> UV_PUBLISH
    SDIST --> UV_PUBLISH
    UV_PUBLISH --> PYPI
    PLUGIN_JSON --> WHEEL
```
Sources: [pyproject.toml:38-40](), [uv-package.sh:1-5](), [ida-plugin.json:1-11]()

## Dependency Management

Dependencies are strictly defined to guarantee compatibility with IDA Pro's embedded Python runtime environment (3.11+) [pyproject.toml:6]().

### Core Dependencies
Runtime requirements declared under `[project]` include:
*   `idapro >= 0.0.9`: Supplies `idalib` headless engine capabilities and core IDA Pro programmatic bindings [pyproject.toml:22]().
*   `tomli-w >= 1.0.0`: Serializes and modifies TOML configuration files during client installation routines [pyproject.toml:23]().

### Development Dependencies
Development, linting, and testing utilities are isolated within the `[dependency-groups]` dev scope:
*   `coverage >= 7.13.4`: Measures statement and branch coverage across the API test suite [pyproject.toml:28]().
*   `jsonschema >= 4.0`: Validates MCP protocol payloads and schemas [pyproject.toml:29]().
*   `mcp >= 1.0`: Official Model Context Protocol Python SDK utilized for client-server protocol conformance tests [pyproject.toml:30]().
*   `pytest >= 9.0.3`: Core test runner framework [pyproject.toml:31]().

Sources: [pyproject.toml:21-32]()

## IDA Plugin Descriptor (`ida-plugin.json`)

To integrate natively into IDA Pro's plugin subsystem, the package ships with an `ida-plugin.json` descriptor file adhering to version 1 of the metadata specification [ida-plugin.json:1-2](). 

The descriptor defines plugin metadata, categories, target IDA versions (`>=8.3`), version strings (`2.0.0`), and points directly to the GUI plugin loader entry point (`src/ida_pro_mcp/ida_mcp.py`) [ida-plugin.json:3-11]().

Sources: [ida-plugin.json:1-11]()

## Packaging Script (`uv-package.sh`)

The `uv-package.sh` automation script streamlines the release process by cleaning stale artifacts, refreshing documentation, building distributions, and uploading them [uv-package.sh:1-5]().

| Step | Command | Description |
| :--- | :--- | :--- |
| 1. Documentation | `uv run ida-pro-mcp --generate-docs` | Invokes the server entrypoint to regenerate tool documentation [uv-package.sh:2](). |
| 2. Cleanup | `rm -rf dist` | Clears previous build outputs in `dist/` [uv-package.sh:3](). |
| 3. Build | `uv build` | Executes `setuptools` to package source distributions and binary wheels [uv-package.sh:4](). |
| 4. Publish | `uv publish` | Uploads release candidates to PyPI or target indices [uv-package.sh:5](). |

Sources: [uv-package.sh:1-5]()

## Entry Points and Command Mapping

Command-line utilities are registered via `[project.scripts]` in `pyproject.toml`, mapping executable commands directly to internal module functions [pyproject.toml:42-46]().

**Figure 2: Command-to-Code Mapping**
```mermaid
graph LR
    subgraph "CLI_Commands"
        CMD_MAIN["ida-pro-mcp"]
        CMD_IDALIB["idalib-mcp"]
        CMD_TEST["ida-mcp-test"]
        CMD_TRACE["ida-mcp-trace-dump"]
    end

    subgraph "Code_Entities"
        SRV_MAIN["ida_pro_mcp.server:main"]
        IDALIB_MAIN["ida_pro_mcp.idalib_supervisor:main"]
        TEST_MAIN["ida_pro_mcp.test:main"]
        TRACE_MAIN["ida_pro_mcp.trace_dump:main"]
    end

    CMD_MAIN -- "executes" --> SRV_MAIN
    CMD_IDALIB -- "executes" --> IDALIB_MAIN
    CMD_TEST -- "executes" --> TEST_MAIN
    CMD_TRACE -- "executes" --> TRACE_MAIN
```
Sources: [pyproject.toml:42-46]()

*   `ida-pro-mcp`: Launches the MCP proxy server interacting with the GUI instance [pyproject.toml:43]().
*   `idalib-mcp`: Initiates the headless supervisor managing `idalib` background worker sessions [pyproject.toml:44]().
*   `ida-mcp-test`: Runs the in-database API test suite [pyproject.toml:45]().
*   `ida-mcp-trace-dump`: Extracts and formats execution trace data stored in IDB netnodes [pyproject.toml:46]().

Sources: [pyproject.toml:42-46]()

## Release Process and Quality Gates

Releasing a new version requires meeting strict static analysis, type checking, and test configuration standards:
1.  **Version Bump**: Update the version string in `pyproject.toml` (e.g., `2.0.0`) [pyproject.toml:3]() and `ida-plugin.json` [ida-plugin.json:10]().
2.  **Static Analysis via Pyright**: Ensure type checking passes against `src/ida_pro_mcp` [pyproject.toml:48-49]().
3.  **Linter Verification via Ruff**: Lint source code while excluding vendored internal libraries like `zeromcp` [pyproject.toml:51-52]().
4.  **Coverage Configuration**: Ensure coverage collection targets `src/ida_pro_mcp/*` while properly omitting internal test harnesses and vendored protocols [pyproject.toml:54-60]().

Sources: [pyproject.toml:1-60](), [ida-plugin.json:1-11](), [uv-package.sh:1-5]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [skills/idapython/SKILL.md](skills/idapython/SKILL.md)
- [src/ida_pro_mcp/ida_mcp/_sigmaker.py](src/ida_pro_mcp/ida_mcp/_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/api_sigmaker.py](src/ida_pro_mcp/ida_mcp/api_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/tests/__init__.py](src/ida_pro_mcp/ida_mcp/tests/__init__.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py](src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py)

</details>



This page provides comprehensive technical guidance for developers working on the `ida-pro-mcp` codebase. It covers development installation using symlinks for hot-reload workflows, MCP Inspector integration, code quality and type-checking standards, and the IDAPython skills reference documentation.

## Development Installation

The development installation process uses symbolic links instead of file copying, enabling live-reload of code changes without restarting IDA Pro.

### Symlink Installation Command

The environment is configured via the CLI installation hook [CLAUDE.md:88-88]():

```bash
uv run ida-pro-mcp --install
```

The installation logic attempts to create symlinks linking the repository's plugin sources directly into the local IDA user plugin directory.

Title: "Plugin Installation Flow"
```mermaid
flowchart TD
    Start[""install_ida_plugin()""]
    CheckLoader[""Loader symlink already correct?""]
    CheckPkg{"'Package symlink already correct?'"}
    TrySymlinkLoader[""os.symlink() loader_source -> loader_destination""]
    TrySymlinkPkg[""os.symlink() pkg_source -> pkg_destination""]
    CopyLoader[""shutil.copy() fallback""]
    CopyPkg[""shutil.copytree() fallback""]
    Done[""Installation complete""]
    
    Start --> CheckLoader
    CheckLoader -->|"realpath != source"| TrySymlinkLoader
    CheckLoader -->|"already correct"| CheckPkg
    TrySymlinkLoader -->|"OSError"| CopyLoader
    TrySymlinkLoader -->|"success"| CheckPkg
    CopyLoader --> CheckPkg
    
    CheckPkg -->|"realpath != source"| TrySymlinkPkg
    CheckPkg -->|"already correct"| Done
    TrySymlinkPkg -->|"OSError"| CopyPkg
    TrySymlinkPkg -->|"success"| Done
    CopyPkg --> Done
```
Sources: [src/ida_pro_mcp/ida_mcp.py:1-5](), [CLAUDE.md:86-90]()

### Platform-Specific Considerations
On Windows, symlink creation requires Developer Mode enabled or Administrator privileges. On Unix-like systems (Linux/macOS), symbolic links are created without administrative constraints. If symlink creation encounters an `OSError`, the installer falls back to standard file copying, which bypasses live hot-reloading.

## Hot-Reload Mechanism

The hot-reload architecture allows Python module updates to take effect immediately within an active IDA Pro session.

### Module Unloading System

When the IDA plugin is re-invoked (via hotkey `Ctrl-Alt-M`), it stops active server listeners and purges cached packages from `sys.modules`.

Title: "Hot-Reload Implementation Flow"
```mermaid
flowchart LR
    Hotkey[""User presses Ctrl-Alt-M""]
    Run[""MCP.run()""]
    Stop[""Stop existing server self.mcp.stop()""]
    Unload[""unload_package('ida_mcp')""]
    SysModules[""sys.modules iteration""]
    Import[""Fresh package import""]
    Serve[""MCP_SERVER.serve()""]
    
    Hotkey --> Run
    Run --> Stop
    Stop --> Unload
    Unload -->|"delete all ida_mcp.* entries"| SysModules
    SysModules --> Import
    Import -->|"re-import modules"| Serve
```
Sources: [src/ida_pro_mcp/ida_mcp.py:33-42](), [src/ida_pro_mcp/ida_mcp.py:139-214]()

**Key Development Workflow**:
1. Modify API files located in `src/ida_pro_mcp/ida_mcp/api_*.py` [CLAUDE.md:14-25]().
2. Save changes to disk.
3. Press `Ctrl-Alt-M` inside IDA Pro to execute the reload hook.

## MCP Inspector Integration

Developers can interactively test and debug MCP server tools and resource endpoints using the official Model Context Protocol Inspector tool [CLAUDE.md:81-84]().

```bash
uv run mcp dev src/ida_pro_mcp/server.py
```

The MCP Inspector runs a web-based UI connected via stdio to the server entrypoint, allowing inspection of tool schemas, argument payloads, execution traces, and resource contents.

Sources: [CLAUDE.md:81-84]()

## Linting and Type-Checking Standards

The codebase relies on strict static analysis rules and type annotations to ensure correctness across different IDA versions and Python runtimes (Python 3.11+) [CLAUDE.md:154-154]().

### API Contracts and Type Hints
- **TypedDict Contracts**: All tool responses use explicit `TypedDict` structures (e.g., `MakeSigResult`, `MakeSigForFunctionResult`) [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:81-105]() to enforce output schemas.
- **Annotated Descriptions**: Tool parameters are documented using `Annotated[type, description]` so that the MCP server auto-generates accurate descriptions for LLM clients [CLAUDE.md:41-51]().
- **Thread Synchronization**: SDK calls running outside the main thread must be guarded with `@idasync` or `@tool_timeout` decorators [CLAUDE.md:28-39]().

Sources: [CLAUDE.md:26-69](), [src/ida_pro_mcp/ida_mcp/api_sigmaker.py:80-132]()

## IDAPython Skills Reference

The project includes an integrated reference document for modern IDAPython scripting patterns at `skills/idapython/SKILL.md`. This reference guides developers and automated agents in constructing safe queries.

### Core Rules from the Skills Reference
1. **Modern API Over Legacy**: Prefer modern `ida_*` modules (`ida_bytes`, `ida_funcs`, `ida_hexrays`, `ida_typeinf`, `ida_name`) and avoid legacy `idc` functions [skills/idapython/SKILL.md:8-9]().
2. **Analysis Synchronization**: Always call `ida_auto.auto_wait()` before parsing analysis results [skills/idapython/SKILL.md:113-116]().
3. **Thread Safety**: IDA SDK calls must execute on the main thread via `@idasync` [skills/idapython/SKILL.md:134-134]().
4. **64-bit Readiness**: Always handle addresses as 64-bit capable `ea_t` types [skills/idapython/SKILL.md:135-135]().

### Module Routing Summary
| Task | Module | Key Interfaces |
|------|--------|----------------|
| Bytes / Memory | `ida_bytes` | `get_bytes`, `patch_bytes`, `get_flags` [skills/idapython/SKILL.md:14-14]() |
| Functions | `ida_funcs` | `func_t`, `get_func`, `get_func_name` [skills/idapython/SKILL.md:15-15]() |
| Decompiler | `ida_hexrays` | `decompile`, `cfunc_t`, `lvar_t`, ctree visitors [skills/idapython/SKILL.md:18-18]() |
| Type System | `ida_typeinf` | `tinfo_t`, `apply_tinfo`, `parse_decl` [skills/idapython/SKILL.md:17-17]() |

Sources: [skills/idapython/SKILL.md:1-154]()

## Testing Infrastructure

Developers verify implementations using the headless test runner framework [CLAUDE.md:92-101]() backed by `idalib`:

```bash
uv run ida-mcp-test tests/crackme03.elf -q
uv run ida-mcp-test tests/typed_fixture.elf -c api_analysis
```

Tests use semantic assertions and round-trip verification (such as generating signatures via `api_sigmaker.py` and scanning them back with `api_analysis.py` to confirm uniqueness) [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py:40-60]().

Sources: [CLAUDE.md:92-132](), [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py:1-60]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/idalib-tests.yml](.github/workflows/idalib-tests.yml)
- [.gitignore](.gitignore)
- [devdocs/test-framework.md](devdocs/test-framework.md)
- [src/ida_pro_mcp/ida_mcp/compat.py](src/ida_pro_mcp/ida_mcp/compat.py)
- [src/ida_pro_mcp/ida_mcp/framework.py](src/ida_pro_mcp/ida_mcp/framework.py)
- [src/ida_pro_mcp/test.py](src/ida_pro_mcp/test.py)
- [tests/binary_info.py](tests/binary_info.py)
- [tests/crackme03.elf](tests/crackme03.elf)

</details>



Testing Infrastructure (Section 5.7) provides a high-level overview of the specialized testing architecture used in `ida-pro-mcp`. This infrastructure ensures the correctness and reliability of Model Context Protocol (MCP) tools within IDA Pro's single-threaded execution model, leveraging a custom test framework (`framework.py`), a standalone runner (`test.py`), containerized CI workflows, and coverage-guided methodologies.

For detailed technical breakdowns of specific test suites, refer to the child pages:
- [In-IDA API Test Suites](#5.7.1) — Covers core, analysis, modify, types, stack/memory, python, and composite API test suites.
- [Protocol and Transport Tests](#5.7.2) — Covers MCP spec conformance, HTTP end-to-end, transport guards, and supervisor/worker behavior.

---

## Custom Test Framework & Standalone Runner

The testing system relies on a lightweight custom framework (`framework.py`) designed to operate seamlessly within both interactive IDA sessions and headless environments. Tests are registered using the `@test` decorator [src/ida_pro_mcp/ida_mcp/framework.py:67-115]() and executed via the standalone CLI runner `ida-mcp-test` (`test.py`), which initializes `idalib` and loads target binaries [src/ida_pro_mcp/test.py:24-106]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Stand-alone Test Runner"] --> B["Test Discovery & Registration"]
    end

    subgraph "Code Entity Space"
        B --> C["test.py:main()"]
        C --> D["ida_pro_mcp.ida_mcp.framework:test()"]
        D --> E["ida_pro_mcp.ida_mcp.framework:run_tests()"]
    end

    subgraph "Execution Target"
        E --> F["idapro:open_database()"]
        F --> G["ida_auto:auto_wait()"]
    end
```
**Sources:** [src/ida_pro_mcp/ida_mcp/framework.py:67-115](), [src/ida_pro_mcp/test.py:24-106]()

---

## In-IDA API Test Suites

The core functionality of IDA MCP tools is verified through a series of modules under `src/ida_pro_mcp/ida_mcp/tests/` and inline test definitions. These suites exercise database metadata queries, binary disassembly, decompilation, memory reads, patching, type management, and composite tool workflows against fixture binaries like `crackme03.elf` and `typed_fixture.elf`.

For comprehensive details on individual API test groups, see [In-IDA API Test Suites](#5.7.1).

**Sources:** [.github/workflows/idalib-tests.yml:50-53](), [src/ida_pro_mcp/test.py:113-124]()

---

## Protocol and Transport Tests

Transport and protocol compliance are validated using `pytest` suites located in the top-level `tests/` directory. These tests ensure robust handling of MCP specification compliance, HTTP end-to-end routing, transport security guards, payload truncation, instance discovery, and `IdalibSupervisor` worker lifecycle management.

For details on transport guards, client/server roundtrips, and supervisor test suites, see [Protocol and Transport Tests](#5.7.2).

**Sources:** [src/ida_pro_mcp/test.py:80-84](), [.github/workflows/idalib-tests.yml:1-53]()

---

## CI Workflow and Coverage Methodology

Automated validation is orchestrated via GitHub Actions workflows (`idalib-tests.yml`) running inside containerized IDA Pro environments across a matrix of versions (`9.0` through `9.3`) [.github/workflows/idalib-tests.yml:29-37](). Furthermore, developers utilize the `coverage` tool in conjunction with `ida-mcp-test` to measure execution thoroughness across API modules [src/ida_pro_mcp/test.py:8-12]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["GitHub Actions CI"] --> B["Containerized Matrix Execution"]
    end

    subgraph "Code Entity Space"
        B --> C[".github/workflows/idalib-tests.yml"]
        C --> D["ghcr.io/mrexodia/ida-docker/ida"]
        D --> E["src/ida_pro_mcp/test.py"]
    end

    subgraph "Coverage Workflow"
        E --> F["coverage run -m ida_pro_mcp.test"]
        F --> G["coverage report --show-missing"]
    end
```
**Sources:** [.github/workflows/idalib-tests.yml:29-53](), [src/ida_pro_mcp/test.py:8-12]()

---

# Page: In-IDA API Test Suites

# In-IDA API Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py](src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py](src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py](src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py](src/ida_pro_mcp/ida_mcp/tests/test_api_python.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py](src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py](src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py](src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py](src/ida_pro_mcp/ida_mcp/tests/test_api_types.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_discovery.py](src/ida_pro_mcp/ida_mcp/tests/test_discovery.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_installer.py](src/ida_pro_mcp/ida_mcp/tests/test_installer.py)

</details>



## Overview and Scope

The `src/ida_pro_mcp/ida_mcp/tests/` directory houses the in-IDA test suites for `ida-pro-mcp`. These suites execute inside the running IDA Pro environment or through `idalib` worker instances to validate core database querying, memory operations, structural modification, type management, stack frame parsing, arbitrary Python code execution, composite analysis workflows, MCP resources, and binary survey routines.

Tests utilize a custom test framework decorator (`@test`) and assertion helpers defined in `src/ida_pro_mcp/ida_mcp/framework.py` [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:3-23](). Test definitions target specific binary fixtures such as `crackme03.elf` and `typed_fixture.elf` to ensure deterministic execution paths across different instruction sets and architectural layouts [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:28-35]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:1-36`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:1-26`

---

## Memory and Modification API Test Suites

Memory and modification tests validate low-level byte and integer accessors alongside database mutation functions like patching, commenting, and renaming.

### Memory Operations (`test_api_memory.py`)
`test_api_memory.py` exercises read and write functions against mapped segments and global symbols [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:1-25](). Key test assertions include:
- `test_get_bytes_reads_valid_region`: Verifies `get_bytes` returns hex strings matching requested sizes across valid segments [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:37-50]().
- `test_patch_roundtrip_changes_and_restores_bytes`: Modifies bytes using `patch` and asserts original values are correctly restored via `get_bytes` [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:112-136]().
- `test_put_int_roundtrip_u64`: Asserts integer serialization and deserialization via `put_int` and `get_int` [src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:161-184]().

### Modification Operations (`test_api_modify.py`)
`test_api_modify.py` tests comment persistence, instruction assembly patching, and function renaming [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:1-23](). Key test cases include:
- `test_set_comment_roundtrip`: Uses `set_comments` to write and remove disassembly comments [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:49-68]().
- `test_append_comment_function_dedupes`: Validates deduplication logic in `append_comments` for function scopes [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:90-113]().
- `test_patch_asm_roundtrip`: Assembles instructions via `patch_asm` and verifies modified opcode bytes [src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:163-181]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:1-204`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:1-197`

---

## Types and Stack Frame Test Suites

Type parsing and stack frame manipulations are validated against structured fixtures containing defined local variables and C-like structures.

### Type Management (`test_api_types.py`)
`test_api_types.py` ensures local type declarations, struct lookups, and member resolution function correctly [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:1-26](). Important validations include:
- `test_declare_type_creates_searchable_struct`: Declares custom struct strings via `declare_type` and locates them using `search_structs` [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:75-84]().
- `test_read_struct_wrapper_values`: Reads typed global struct contents from `typed_fixture.elf` [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:115-125]().
- `test_read_struct_bss_members_are_zero`: Asserts that unloaded BSS members return zero values cleanly without unmapped memory faults [src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:209-220]().

### Stack Frame Inspection (`test_api_stack.py`)
`test_api_stack.py` verifies function stack frame layouts, local variable additions, and deletions [src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:1-16](). Key validations include:
- `test_stack_frame_main_contains_expected_members`: Asserts standard frame entries such as `__return_address` and `__saved_registers` exist in `stack_frame` output [src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:23-36]().
- `test_declare_delete_stack_roundtrip`: Adds and removes stack variables using `declare_stack` and `delete_stack` [src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:52-70]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:1-220`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:1-147`

---

## Python Execution and Composite Analysis Test Suites

Higher-level abstractions, arbitrary execution capabilities, and multi-function composite analysis are covered under `test_api_python.py` and `test_api_composite.py`.

### Python API Execution (`test_api_python.py`)
`test_api_python.py` validates sandboxed evaluation and file execution interfaces [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:1-10](). Key test suites verify:
- `test_py_eval_expression_result`: Evaluates inline expressions and captures results via `py_eval` [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:23-29]().
- `test_py_eval_stdout_capture`: Separates standard output and standard error streams during execution [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:40-46]().
- `test_py_exec_file_runs_script_and_captures_stdout`: Executes temporary python scripts via `py_exec_file` with shared globals and `__main__` guards [src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:76-84]().

### Composite Analysis (`test_api_composite.py`)
`test_api_composite.py` tests batched and aggregated analysis helpers like `analyze_function` and `analyze_component` [src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py:1-25](). Key test patterns verify:
- `test_analyze_function_returns_required_keys`: Asserts presence of name, prototype, decompiled pseudocode, strings, and cross-references [src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py:33-57]().
- `test_analyze_function_basic_blocks_structure`: Validates block counts and cyclomatic complexity computations [src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py:73-86]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_python.py:1-128`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_composite.py:1-225`

---

## Resources and Survey Test Suites

MCP resource serialization and database survey routines are tested in `test_api_resources.py` and `test_api_survey.py`.

### Resources Inspection (`test_api_resources.py`)
`test_api_resources.py` tests MCP resource endpoints including metadata, segments, entrypoints, and structure name resolvers [src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py:1-23](). Key assertions include:
- `test_resource_idb_metadata`: Validates path, module hash calculations (`md5`, `sha256`), and base addresses [src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py:31-41]().
- `test_resource_idb_segments`: Asserts non-empty segment definitions with sorted memory boundaries [src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py:44-54]().

### Survey Diagnostics (`test_api_survey.py`)
`test_api_survey.py` exercises `survey_binary` to ensure automated triage extraction functions correctly across metadata, statistics, interesting strings, and import categorization [src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py:1-16](). Key validations include:
- `test_survey_binary_returns_required_keys`: Checks top-level diagnostic keys [src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py:24-29]().
- `test_survey_binary_interesting_strings_structure`: Verifies sorting order by cross-reference counts [src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py:105-119]().

Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_resources.py:1-177`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_survey.py:1-205`

---

## Test Infrastructure Mapping

The following diagrams illustrate the relationship between the test suites and the underlying IDA API implementation modules, bridging natural language test concepts to concrete code entities.

Diagram 1: Test Suite to API Module Mapping (Code Entity Space)

```mermaid
graph TD
    TestRunner["TestRunnerFramework"] --> MemoryTest["test_api_memory.py"]
    TestRunner --> ModifyTest["test_api_modify.py"]
    TestRunner --> TypesTest["test_api_types.py"]
    TestRunner --> StackTest["test_api_stack.py"]
    TestRunner --> PythonTest["test_api_python.py"]
    TestRunner --> CompositeTest["test_api_composite.py"]
    TestRunner --> ResourceTest["test_api_resources.py"]
    TestRunner --> SurveyTest["test_api_survey.py"]

    MemoryTest --> ApiMemory["api_memory.py"]
    ModifyTest --> ApiModify["api_modify.py"]
    TypesTest --> ApiTypes["api_types.py"]
    StackTest --> ApiStack["api_stack.py"]
    PythonTest --> ApiPython["api_python.py"]
    CompositeTest --> ApiComposite["api_composite.py"]
    ResourceTest --> ApiResources["api_resources.py"]
    SurveyTest --> ApiSurvey["api_survey.py"]
```
Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_memory.py:1-30`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:1-25`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:1-27`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_stack.py:1-17`

Diagram 2: Test Fixture Execution Data Flow

```mermaid
graph TD
    FixtureLoader["framework.py"] --> BinarySelection["Binary Selection"]
    BinarySelection --> Crackme["crackme03.elf"]
    BinarySelection --> TypedFixture["typed_fixture.elf"]
    Crackme --> TestExecution["Test Execution Engine"]
    TypedFixture --> TestExecution
    TestExecution --> AssertionCheck["Assertion Validation"]
    AssertionCheck --> ReportResult["Test Result Report"]
```
Sources:
- `src/ida_pro_mcp/ida_mcp/tests/test_api_modify.py:28-35`
- `src/ida_pro_mcp/ida_mcp/tests/test_api_types.py:31-40`

---

# Page: Protocol and Transport Tests

# Protocol and Transport Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_pro_mcp/ida_mcp/tests/test_api_analysis_internals.py](src/ida_pro_mcp/ida_mcp/tests/test_api_analysis_internals.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_http.py](src/ida_pro_mcp/ida_mcp/tests/test_http.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_server.py](src/ida_pro_mcp/ida_mcp/tests/test_server.py)
- [src/ida_pro_mcp/ida_mcp/zeromcp/__init__.py](src/ida_pro_mcp/ida_mcp/zeromcp/__init__.py)
- [tests/_mcp_spec_support.py](tests/_mcp_spec_support.py)
- [tests/test_browser_transport_guards.py](tests/test_browser_transport_guards.py)
- [tests/test_mcp_spec_endpoints.py](tests/test_mcp_spec_endpoints.py)
- [tests/test_mcp_spec_envelope.py](tests/test_mcp_spec_envelope.py)
- [tests/test_mcp_spec_http_e2e.py](tests/test_mcp_spec_http_e2e.py)
- [tests/test_mcp_spec_schema_generation.py](tests/test_mcp_spec_schema_generation.py)
- [tests/test_mcp_spec_tools_list.py](tests/test_mcp_spec_tools_list.py)
- [tests/test_mcp_spec_truncation.py](tests/test_mcp_spec_truncation.py)
- [tests/test_no_protocol_stdout_prints.py](tests/test_no_protocol_stdout_prints.py)
- [tests/test_server_transport.py](tests/test_server_transport.py)

</details>



This wiki page covers section 5.7.2 of the documentation, detailing the test suites located under `tests/` and `src/ida_pro_mcp/ida_mcp/tests/` that validate Model Context Protocol (MCP) spec conformance, HTTP end-to-end integration, browser transport security guards, payload truncation invariants, instance discovery, and supervisor/proxy routing behavior.

---

## 1. MCP Specification Conformance and Wire Validation

The test suite enforces rigorous adherence to the JSON-RPC 2.0 and Model Context Protocol specifications. Using the `jsonschema` library with Draft 2020-12 validators, conformance tests verify that wire formats for `tools/list`, `tools/call`, initialization, and resource listing conform strictly to expected schemas [tests/_mcp_spec_support.py:28-170]().

The test suite validates output schema shapes, ensuring that primitive return types (e.g., `int`, `str`, `bool`) and union-of-TypedDict types correctly project root `type: "object"` definitions on the wire [tests/test_mcp_spec_schema_generation.py:90-196]().

```mermaid
title "MCP Specification Conformance Verification"
graph TD
    A["McpServer"] -->| "tools/list" | B["_mcp_spec_support.py:call_rpc"]
    B --> C["tools/test_mcp_spec_tools_list.py"]
    C --> D["Draft202012Validator"]
    D -->| "TOOL_SCHEMA" | E["JSON Schema Validation"]
    D -->| "TOOLS_LIST_RESULT_SCHEMA" | E
    D -->| "CALL_TOOL_RESULT_SCHEMA" | E
```
Sources: `tests/_mcp_spec_support.py:28-170()`, `tests/test_mcp_spec_tools_list.py:115-178()`, `tests/test_mcp_spec_schema_generation.py:90-196()`

---

## 2. HTTP End-to-End and Session Management

End-to-end tests instantiate real HTTP servers on local ports via `McpHttpTestServer` [tests/_mcp_spec_support.py:191-207]() to test streamable HTTP semantics, initialize handshakes, ping loops, and session tracking.

When an MCP client connects over HTTP, the server issues an `Mcp-Session-Id` header during the `initialize` handshake [src/ida_pro_mcp/ida_mcp/tests/test_server.py:79-108](). HTTP session registries enforce maximum capacity constraints and expire stale sessions based on time-to-live (`http_session_ttl_sec`) [tests/test_mcp_spec_http_e2e.py:119-135]().

```mermaid
title "HTTP Transport and Session Architecture"
classDiagram
    class McpHttpTestServer {
        +McpServer server
        +int port
        +str base_url
        +__enter__()
        +__exit__()
        +post_jsonrpc()
    }
    class McpServer {
        +dict _http_sessions
        +int http_session_max_count
        +float http_session_ttl_sec
        +serve(host, port)
        +has_http_session(session_id)
        +register_http_session(session_id)
    }
    class McpHttpRequestHandler {
        +_check_api_request()
        +handle_post()
    }
    McpHttpTestServer --> McpServer : "wraps"
    McpServer --> McpHttpRequestHandler : "dispatches"
```
Sources: `tests/_mcp_spec_support.py:191-207()`, `tests/test_mcp_spec_http_e2e.py:87-135()`, `src/ida_pro_mcp/ida_mcp/tests/test_server.py:79-108()`

---

## 3. Transport Security and Browser Guards

To prevent DNS rebinding attacks and unauthorized cross-origin browser requests (e.g., rogue web pages interacting with local IDA Pro instances), the transport layer implements strict Host header verification and CORS origin validation [tests/test_browser_transport_guards.py:1-224]().

The helper `_host_header_allowed_for_bind()` rejects non-loopback domains when bound to loopback addresses [tests/test_browser_transport_guards.py:67-78](). Additionally, `_check_api_request()` intercepts incoming HTTP requests in `McpHttpRequestHandler`, returning HTTP 403 on invalid hosts or origins [tests/test_browser_transport_guards.py:89-146]().

```mermaid
title "Browser Transport Guard Verification Flow"
graph TD
    A["Incoming HTTP Request"] --> B["McpHttpRequestHandler._check_api_request"]
    B --> C{"Host Header Valid?"}
    C -- "No" --> D["HTTP 403 Invalid Host"]
    C -- "Yes" --> E{"Origin Policy Check"}
    E -- "Cross-Origin / Invalid" --> F["HTTP 403 Invalid Origin"]
    E -- "Allowed / None" --> G["Proceed to JSON-RPC Dispatch"]
```
Sources: `tests/test_browser_transport_guards.py:1-225()`

---

## 4. Output Truncation Middleware Invariants

When tool responses exceed character thresholds, truncation middleware intercepts the payload [tests/test_mcp_spec_truncation.py:40-51](). Tests guarantee that:
1. Truncated `structuredContent` continues to validate successfully against the tool's original `outputSchema` [tests/test_mcp_spec_truncation.py:75-78]().
2. Truncation metadata (such as `output_truncated` flags and `download_url`) is placed strictly under `_meta`, preventing leakage into `structuredContent` [tests/test_mcp_spec_truncation.py:72-74]().
3. Download URLs correctly respect proxy prefix forwarding headers (`X-Forwarded-Prefix`, `Forwarded`) [tests/test_mcp_spec_truncation.py:136-186]().

Sources: `tests/test_mcp_spec_truncation.py:1-299()`

---

## 5. Proxy Transport and Error Propagation

Proxy routing tests under `tests/test_server_transport.py` verify that client requests directed through the top-level stdio proxy (`server.py`) correctly forward session IDs, extension query parameters (`?ext=dbg`), and external base headers (`X-IDA-MCP-External-Base`) [tests/test_server_transport.py:70-94]().

Furthermore, `dispatch_proxy()` ensures that post-send errors (such as read timeouts, connection refusions, and `HTTP 503 Service Unavailable` responses) are captured, wrapped in JSON-RPC error envelopes, and explicitly *not* retried automatically to prevent cascading failures [tests/test_server_transport.py:114-150]().

Sources: `tests/test_server_transport.py:1-153()`, `src/ida_pro_mcp/ida_mcp/tests/test_server.py:79-181()`

---

## 6. Decorator and Extension Gating Tests

The decorator test suite evaluates real runtime registries (`MCP_SERVER`, `MCP_UNSAFE`, and `MCP_EXTENSIONS`) populated at import time [src/ida_pro_mcp/ida_mcp/tests/test_http.py:1-104](). 
- Verifies that unsafe operations (like `py_eval`, `py_exec_file`, and debugger sub-tools) are correctly registered in `MCP_UNSAFE` and are distinct from safe core analysis routines [src/ida_pro_mcp/ida_mcp/tests/test_http.py:22-38]().
- Ensures extension groups (such as `dbg`) remain hidden from `tools/list` unless explicitly requested via query parameters [src/ida_pro_mcp/ida_mcp/tests/test_http.py:61-86]().

Sources: `src/ida_pro_mcp/ida_mcp/tests/test_http.py:1-105()`

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CLAUDE.md](CLAUDE.md)
- [LICENSE](LICENSE)
- [src/ida_pro_mcp/ida_mcp/_sigmaker.py](src/ida_pro_mcp/ida_mcp/_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/api_sigmaker.py](src/ida_pro_mcp/ida_mcp/api_sigmaker.py)
- [src/ida_pro_mcp/ida_mcp/tests/__init__.py](src/ida_pro_mcp/ida_mcp/tests/__init__.py)
- [src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py](src/ida_pro_mcp/ida_mcp/tests/test_api_sigmaker.py)

</details>



This page outlines the contribution guidelines for the `ida-pro-mcp` project, covering code style conventions, decorator patterns, testing requirements, development workflows, and the submission process.

---

## Code Style and Conventions

The project follows strict Python coding standards tailored for high-performance reverse engineering and MCP protocol compliance. All code must target **Python 3.11+** and run cleanly under modern IDA Pro versions (8.3+, 9.0 recommended) [CLAUDE.md:154-155]().

### Thread Safety and Decorators
Because IDA Pro's internal APIs and Hex-Rays decompiler are strictly single-threaded, all tool functions that interact with the IDB or SDK must execute on the main thread via synchronization decorators [CLAUDE.md:28-29]().

```python
from .rpc import tool, unsafe
from .sync import idasync

@tool
@idasync
def my_tool(addrs: str) -> list[dict]:
    ...

@unsafe
@tool
@idasync
def dangerous_op(addr: str) -> None:
    ...
```

- `@tool`: Registers the function as an exposed MCP tool [CLAUDE.md:32]().
- `@idasync`: Schedules the execution on IDA's main-thread pump [CLAUDE.md:33]().
- `@unsafe`: Gates destructive actions, low-priority tests, or debugger commands behind security profile flags [CLAUDE.md:58-68]().

### API Conventions
- **Batch-First Design**: Design APIs to accept comma-separated strings or lists of addresses/names to minimize RPC round-trips [CLAUDE.md:41-43]().
- **Type Annotations**: Provide full type hints using `Annotated[...]` with clear string descriptions [CLAUDE.md:44](). The docstring automatically serves as the MCP tool description seen by LLM clients [CLAUDE.md:45]().
- **Normalization Helpers**: Use `parse_address()`, `normalize_list_input()`, and `normalize_dict_list()` imported from `utils.py` [CLAUDE.md:53-56]().

Sources: [CLAUDE.md:26-69]()

---

## Development Workflow

Contributions begin with a local clone and `uv`-based dependency management. The development server supports live reloading and direct integration with MCP clients.

```mermaid
graph TD
    Fork["Fork Repository GitHub"] --> Clone["git clone mrexodia/ida-pro-mcp"]
    Clone --> Install["uv pip install -e ."]
    Install --> Symlink["uv run ida-pro-mcp --install"]
    Symlink --> ServerPy["server.py dispatch_proxy"]
    ServerPy --> Inspector["uv run mcp dev src/ida_pro_mcp/server.py"]
    
    Symlink --> PluginLink["Plugin Symlink plugins/"]
    PluginLink --> HotReload["IDA Pro Hot Reload Ctrl+Alt+M"]
```

**Diagram: Development Setup and Execution Flow**

### Useful Development Commands
- Run the proxy server: `uv run ida-pro-mcp` [CLAUDE.md:74]()
- Run over SSE transport: `uv run ida-pro-mcp --transport http://127.0.0.1:8744/sse` [CLAUDE.md:75]()
- Run headless server via `idalib`: `uv run idalib-mcp path/to/binary` [CLAUDE.md:76]()
- Start MCP Inspector for debugging schemas: `uv run mcp dev src/ida_pro_mcp/server.py` [CLAUDE.md:82-84]()
- Install/uninstall plugin integration: `uv run ida-pro-mcp --install` / `--uninstall` [CLAUDE.md:88-89]()

Sources: [CLAUDE.md:70-90]()

---

## Adding New Functionality

New tools and resources should be placed in their respective modules under `src/ida_pro_mcp/ida_mcp/` [CLAUDE.md:14-25](). High-priority modules include `api_analysis.py`, `api_types.py`, and `api_modify.py` [CLAUDE.md:136-144]().

```mermaid
graph TB
    Module["api_analysis.py or api_types.py"] --> Decorate["Apply @tool & @idasync"]
    Decorate --> Annotate["Annotate Parameters Annotated[str, ...]"]
    Annotate --> Logic["Call SDK idautils / ida_funcs"]
    Logic --> TestScript["src/ida_pro_mcp/ida_mcp/tests/ framework.py"]
    TestScript --> Runner["uv run ida-mcp-test tests/crackme03.elf"]
    Runner --> Coverage["uv run coverage run -m ida_pro_mcp.test"]
```

**Diagram: Feature Implementation and Testing Pipeline**

### Module Responsibility Map
- `api_core.py`: IDB metadata, functions, strings, imports [CLAUDE.md:15]()
- `api_analysis.py`: Decompilation, disassembly, xrefs, path/pattern search [CLAUDE.md:16]()
- `api_memory.py`: Byte/integer reads, patching [CLAUDE.md:17]()
- `api_types.py`: Structures, type inference, UDT application [CLAUDE.md:18]()
- `api_modify.py`: Comments, renaming, assembly modifications [CLAUDE.md:19]()
- `api_stack.py`: Stack frame offsets and layout operations [CLAUDE.md:20]()
- `api_sigmaker.py`: Unique byte signatures via `_sigmaker.py` [CLAUDE.md:21]()
- `api_python.py`: Arbitrary Python execution inside IDA context [CLAUDE.md:23]()
- `api_resources.py`: URI-addressable `ida://` MCP resources [CLAUDE.md:24]()

Sources: [CLAUDE.md:14-25](), [CLAUDE.md:134-151]()

---

## Testing Requirements

The project includes a custom headless test runner (`ida-mcp-test` backed by `framework.py`) that executes suites across standard regression binaries [CLAUDE.md:92-120]().

### Running Test Suites
```bash
# Run all tests against crackme03.elf
uv run ida-mcp-test tests/crackme03.elf -q

# Run specific API module tests
uv run ida-mcp-test tests/crackme03.elf -c api_analysis

# Run tests matching a pattern
uv run ida-mcp-test tests/typed_fixture.elf -p "*stack*"
```

### Test Expectations & Coverage
- **Semantic Assertions**: Avoid weak assertions like `assert result is not None`. Validate structural keys, values, and round-trips [CLAUDE.md:121-123]().
- **Mutating Round-Trips**: For modification APIs (e.g., renaming or commenting), write round-trip tests verifying that subsequent reads return the expected state [CLAUDE.md:123]().
- **Coverage Measurement**:
  ```bash
  uv run coverage erase
  uv run coverage run -m ida_pro_mcp.test tests/crackme03.elf -q
  uv run coverage run --append -m ida_pro_mcp.test tests/typed_fixture.elf -q
  uv run coverage report --show-missing
  ```
  [CLAUDE.md:111-115]()

Sources: [CLAUDE.md:92-132]()

---

## Submission Process

### Contribution Checklist
1. **Linting & Formatting**: Ensure code adheres to project standards and passes `ruff` checks.
2. **Type Checking**: Verify all signatures and TypedDict contracts.
3. **Headless Tests**: Confirm that all test suites pass successfully on `crackme03.elf` and `typed_fixture.elf` [CLAUDE.md:118-119]().
4. **Documentation**: Verify that newly added tools feature complete docstrings and `Annotated` type definitions [CLAUDE.md:44-45]().

### Licensing
Contributions to `ida-pro-mcp` are licensed under the **MIT License**. By opening a pull request, you agree to license your code under the terms specified in the repository license [LICENSE:1-21]().

Sources: [LICENSE:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ida_pro_mcp/ida_mcp/utils.py](src/ida_pro_mcp/ida_mcp/utils.py)
- [src/ida_pro_mcp/idalib_supervisor.py](src/ida_pro_mcp/idalib_supervisor.py)
- [tests/test_idalib_supervisor.py](tests/test_idalib_supervisor.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the `ida-pro-mcp` project. It serves as a technical reference for onboarding engineers to understand the mapping between high-level reverse engineering concepts and their specific implementations in the code.

## Core Concepts & Architecture

### MCP (Model Context Protocol)
A standard protocol that allows AI models (LLMs) to interact with external tools and data sources. In this project, `ida-pro-mcp` acts as an MCP server, exposing IDA Pro's analysis capabilities to clients like Claude, Cursor, or VS Code.
- **Implementation**: Handled via the `zeromcp` library [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:1-25]().
- **Transport**: Supports `stdio` (standard input/output), `HTTP`, and `SSE` (Server-Sent Events) [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:42-71]().

### IDA Pro
A proprietary binary analysis and reverse engineering platform. The codebase interfaces with IDA Pro either via its UI plugin (`ida_mcp.py`) or headlessly via `idalib` [README.md:18-44]().

### idalib
The headless library version of IDA Pro (available in IDA 9.0+). It allows running IDA analysis without a GUI.
- **Implementation**: `idalib_server.py` initializes a session and starts an MCP server [src/ida_pro_mcp/idalib_server.py:171-205]().
- **Session Management**: Managed via `IDASessionManager` which handles multiple binary states for the headless worker [src/ida_pro_mcp/idalib_session_manager.py:46-58]().

### zeromcp
A custom, lightweight implementation of the MCP protocol used within the project to avoid heavy dependencies inside the IDA Python environment.
- **Location**: `src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py` [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:1-20]().

### Supervisor & Worker
In the headless supervisor/worker topology (`idalib-mcp`), the supervisor (`idalib_supervisor.py`) acts as the primary MCP server communicating with clients, while workers (`idalib_server.py`) run as isolated subprocesses handling individual database sessions [src/ida_pro_mcp/idalib_supervisor.py:1-6]().

### Adoption
The mechanism by which the supervisor discovers and incorporates existing GUI or headless IDA Pro instances rather than spawning a new process [src/ida_pro_mcp/idalib_supervisor.py:128-135]().

### Idle TTL
A time-to-live threshold that determines when an idle worker session should be automatically reaped and cleaned up to free system resources [src/ida_pro_mcp/idalib_supervisor.py:80-86]().

### Dual-Process Model & dispatch_proxy
The architecture consists of two primary processes to circumvent IDA Pro's single-threaded nature and Python environment constraints:
1. **Proxy Server**: A standalone process (`server.py`) that communicates with the MCP client and forwards requests to IDA.
2. **IDA Plugin**: A process running inside IDA Pro (`ida_mcp.py`) that executes the actual analysis via IDAPython.
- **dispatch_proxy**: A mechanism in the proxy server that routes incoming MCP tool calls to the appropriate backend (either a running IDA instance or a headless `idalib` session).

### vibe reversing
A colloquial term for LLM-assisted reverse engineering where the researcher uses natural language to guide the tool, focusing on high-level semantics ("vibes") rather than manual instruction-by-instruction analysis [README.md:3-5]().

**Tool Request Data Flow**
```mermaid
graph TD
    Client["MCPClient"] -- "JSON-RPC" --> Proxy["ServerProxy"]
    Proxy -- "HTTP POST" --> IDAPlugin["IdaPlugin"]
    IDAPlugin --> Registry["McpRpcRegistry"]
    Registry --> Sync["idasync"]
    Sync --> IDASDK["IDASDK"]
```
Sources: [src/ida_pro_mcp/ida_mcp/sync.py:162-171](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:32-40](), [src/ida_pro_mcp/idalib_server.py:95-109]()

---

## Threading, Synchronization & Execution

### @idasync
A critical decorator used to ensure that IDAPython functions are executed on IDA's main thread. IDA's SDK is generally not thread-safe for write operations.
- **Function**: `idasync` is a wrapper around `sync_wrapper` [src/ida_pro_mcp/ida_mcp/sync.py:162-171]().
- **Mechanism**: Uses `idaapi.execute_sync` with `MFF_WRITE` [src/ida_pro_mcp/ida_mcp/sync.py:146]().

### Main-Thread Pump
The execution queue and pumping mechanism inside IDA that dispatches deferred tasks onto the single-threaded GUI or headless main thread [src/ida_pro_mcp/idalib_server.py:171-205]().

### BSS-safe reads
Memory read operations designed to query uninitialized data sections (.bss) safely without triggering faults or invalid memory exceptions in the IDA database [src/ida_pro_mcp/ida_mcp/utils.py:50-80]().

### Tool Timeout / Profiler-based Timeout
A mechanism used to specify a maximum execution time for a tool. It uses a Python profiler to interrupt long-running IDA operations by raising an exception if the deadline is exceeded.
- **Implementation**: Managed within `sync_wrapper` [src/ida_pro_mcp/ida_mcp/sync.py:162-182]().
- **Mechanism**: Monitors `time.monotonic()` against a deadline. It also triggers `ida_kernwin.set_cancelled()` to interrupt native IDA SDK calls like `find_bytes` [src/ida_pro_mcp/ida_mcp/sync.py:193-200]().

Sources: [src/ida_pro_mcp/ida_mcp/sync.py:146-200](), [src/ida_pro_mcp/idalib_server.py:171-205]()

---

## IDA Pro Domain & Analysis Terms

### EA (Effective Address)
A standard IDA term for a memory address. In the codebase, these are often passed as strings (hex or decimal) and parsed using utility functions [src/ida_pro_mcp/ida_mcp/utils.py:50-70]().

### IDB (IDA Database)
The database file where IDA stores all analysis information, names, comments, and types.
- **Persistence**: Settings like enabled tools are stored in the IDB via netnodes [src/ida_pro_mcp/ida_mcp/http.py:27-49]().

### TIL (Type Information Library)
A binary file containing type definitions (structs, enums, function prototypes).

### UDT (User Defined Type)
Refers to structures or unions defined by the user in the IDB.

### netnode
An IDA SDK concept for persistent storage within the IDB. This project uses netnodes to store plugin configurations like CORS policies and enabled tools.
- **Implementation**: `ida_netnode.netnode` used in `config_json_get` and `config_json_set` [src/ida_pro_mcp/ida_mcp/http.py:28-48]().

### xref (Cross-Reference)
A link between two locations in the IDB (e.g., "Function A calls Function B" or "Instruction X reads Global Y").
- **Query Type**: `XrefQuery` TypedDict [src/ida_pro_mcp/ida_mcp/utils.py:167-179]().

### FLIRT / Lumina
FLIRT (Fast Library Identification and Recognition Technology) and Lumina server technologies for identifying library functions in IDA Pro, recommended to improve LLM accuracy [README.md:153-154]().

### Sigmaker
A tool and module (`api_sigmaker.py`) used to generate robust byte signatures for functions, supporting uniqueness searches and multiple signature formats [README.md:152]().

Sources: [src/ida_pro_mcp/ida_mcp/http.py:27-49](), [src/ida_pro_mcp/ida_mcp/utils.py:50-179]()

---

## API Design & Communication

### JsonRpcRegistry & McpServer
The central registry where MCP tools are registered (`JsonRpcRegistry`), mapping JSON-RPC method names to Python functions, wrapped by `McpServer` for transport handling [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:107-115]().

### TypedDict
Used extensively to define the "schema" for MCP tool parameters. This allows the LLM to understand the required and optional arguments for each tool [src/ida_pro_mcp/ida_mcp/utils.py:50-218]().

### Batch APIs
Functions designed to process multiple items in a single request to reduce RPC overhead and synchronization latency (e.g. `RenameBatch`) [src/ida_pro_mcp/ida_mcp/utils.py:137-158]().

### Cursor Pagination
Used in listing tools to handle large databases without overwhelming the LLM's context window via `offset` and `count` parameters [src/ida_pro_mcp/ida_mcp/utils.py:181-187]().

### CORS Policies
Security settings for the HTTP/SSE server to control which origins can connect to the IDA plugin (`unrestricted`, `local`, `direct`) [src/ida_pro_mcp/ida_mcp/http.py:80-91]().

### Profiles
Text files containing lists of enabled tool names to restrict LLM capabilities for specific tasks (e.g., read-only assessment) [profiles/readonly.txt:1-52]().

Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:107-115](), [src/ida_pro_mcp/ida_mcp/utils.py:50-218](), [src/ida_pro_mcp/ida_mcp/http.py:80-91]()

---

## Technical Mapping

**Concept to Code Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Term_Sync["ThreadSafety"]
        Term_Headless["HeadlessIDA"]
        Term_Sessions["SessionManagement"]
        Term_Cancellation["RequestCancellation"]
        Term_Profiles["ToolWhitelisting"]
    end

    subgraph "CodeEntitySpace"
        Entity_Sync["idasync"]
        Entity_Headless["IdalibServer"]
        Entity_Sessions["IDASessionManager"]
        Entity_Cancel["cancel_request"]
        Entity_Profiles["apply_profile"]
    end

    Term_Sync --> Entity_Sync
    Term_Headless --> Entity_Headless
    Term_Sessions --> Entity_Sessions
    Term_Cancellation --> Entity_Cancel
    Term_Profiles --> Entity_Profiles
```
Sources: [src/ida_pro_mcp/ida_mcp/sync.py:162](), [src/ida_pro_mcp/idalib_server.py:171](), [src/ida_pro_mcp/idalib_session_manager.py:46](), [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:47](), [src/ida_pro_mcp/ida_mcp/profile.py:21]()

**RPC and HTTP Communication Mapping**
```mermaid
graph LR
    subgraph "ProtocolSpace"
        JSONRPC["JSONRPC20"]
        SSE["ServerSentEvents"]
        CORS["CORS"]
        Types["TypeSafety"]
    end

    subgraph "ImplementationSpace"
        Registry["JsonRpcRegistry"]
        Handler["IdaMcpHttpRequestHandler"]
        McpServer["McpServer"]
        TypedDicts["TypedDict"]
    end

    JSONRPC --> Registry
    SSE --> McpServer
    CORS --> Handler
    Types --> TypedDicts
```
Sources: [src/ida_pro_mcp/ida_mcp/zeromcp/jsonrpc.py:107](), [src/ida_pro_mcp/ida_mcp/http.py:96](), [src/ida_pro_mcp/ida_mcp/zeromcp/mcp.py:42](), [src/ida_pro_mcp/ida_mcp/utils.py:50]()